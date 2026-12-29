"""paints one island twice: <id>.png, the inked sheet of the big map, and <id>_ground.png, the bare ground of the minimap.
usage: mapsheet.py land.json folder. land.json comes from tools/mapsheet.luau"""
import json
import math
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

SIZE = 1024
OVER = 3  # painted larger and shrunk, so every line is smooth
land = json.load(open(sys.argv[1]))
view, box, cell = land["view"], land["box"], land["cell"]
kinds = np.array([list(row) for row in land["rows"]])
heights = np.array(land["heights"], float)
rng = np.random.default_rng(7)
NAMES = {"g": "grass", "m": "moss", "s": "sand", "r": "rock", "p": "path", "l": "lava", "w": "water"}


def sampler(x0, z0, step_x, step_z, wide, tall):
    """turns a grid of the chart into the pixels of a picture, smooth between the cells"""
    u = (x0 + (np.arange(wide) + 0.5) * step_x - box["x"]) / cell - 0.5
    v = (z0 + (np.arange(tall) + 0.5) * step_z - box["z"]) / cell - 0.5
    at = np.meshgrid(v, u, indexing="ij")

    def sample(grid, outside=0.0, order=1):
        return nd.map_coordinates(grid, at, order=order, cval=outside, mode="constant")

    return sample


def soft(mask, sigma):
    return nd.gaussian_filter(mask.astype(float), sigma)


def grain(shape, size):
    small = rng.standard_normal((shape[0] // size + 3, shape[1] // size + 3))
    big = nd.zoom(small, size, order=3)[: shape[0], : shape[1]]
    return big / big.std()


def shore(sample):
    """over a half is land. The coast is rounded, a pier is a few cells wide and keeps its edges"""
    coast = sample(soft((kinds != "~") & (kinds != "w"), 1.0), order=3)
    return np.maximum(coast, sample(soft(kinds == "p", 0.5), order=3))


def colours(sample, tones):
    """every pixel gets the kind that is strongest there, so borders run in curves and not in steps"""
    letters = [k for k in NAMES if k != "w" and (kinds == k).any()]
    # what somebody laid is sharp, what grew or fell runs into the next
    fields = np.stack([sample(soft(kinds == k, 0.5 if k in "pl" else 1.3), order=3) for k in letters])
    best = fields.argmax(0)
    table = np.array([tones[NAMES[k]] for k in letters], float)
    return table[best], best, letters


def light(sample, amount, low, high):
    # height under the sea is the sea, and a cliff of the shore must not darken half a street
    smooth = nd.gaussian_filter(heights, 1.15)
    slope = 2 * smooth - np.roll(smooth, 2, 1) - np.roll(smooth, 2, 0)
    return np.clip(sample(slope) * amount, low, high)


def ink(img, amount, colour):
    img += (np.array(colour, float) - img) * np.clip(amount, 0, 1)[..., None]


def shrink(img, wide, tall):
    return Image.fromarray(np.clip(img, 0, 255).astype("uint8")).resize((wide, tall), Image.LANCZOS)


def corners(x, y, w, d, turn):
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return [(x + a * w / 2 * c - b * d / 2 * s, y + a * w / 2 * s + b * d / 2 * c) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def mix(a, b, t):
    return tuple(int(round(p + (q - p) * t)) for p, q in zip(a, b))


def sheet():
    n = SIZE * OVER
    step = view["span"] * 2 / n
    x0, z0 = view["x"] - view["span"], view["z"] - view["span"]
    sample = sampler(x0, z0, step, step, n, n)
    tones, INK = land["paper"], tuple(land["INK"])
    dry = shore(sample)
    dry += grain((n, n), 14) * 0.018  # the hand that draws the shore is not a ruler
    ground = dry > 0.5
    # specks of less than a hut are noise of the sampling
    lump, count = nd.label(ground)
    sizes = nd.sum_labels(ground, lump, np.arange(count + 1))
    ground &= sizes[lump] * step * step > 300

    base, best, letters = colours(sample, tones)
    glow = best == letters.index("l") if "l" in letters else np.zeros((n, n), bool)
    base += (light(sample, 3.0, -38, 24) * ~glow)[..., None]
    base += (grain((n, n), 40) * 1.6 + grain((n, n), 5) * 1.5)[..., None]

    # contour lines of the surveyor, faint, and gone where a cliff would put them on top of each other
    relief = sample(nd.gaussian_filter(heights, 1.3), order=1)
    dz, dx = np.gradient(relief)
    steep = np.hypot(dx, dz) + 1e-6
    for every, width, strength in ((20, 0.42, 0.13), (100, 0.7, 0.2)):
        off = np.abs((relief + every / 2) % every - every / 2) / steep
        line = np.clip(width * OVER - off + 0.5, 0, 1) * strength
        line *= np.clip(every / 9 / (steep * OVER) - 1, 0, 1)
        ink(base, line, INK)
    # streets get a thin edge
    if "p" in letters:
        street = best == letters.index("p")
        inner = nd.distance_transform_edt(street)
        ink(base, (street & (inner <= 0.45 * OVER)) * 0.3, INK)

    # the sea: paper, and lines that follow the shore and fade as they leave it
    far = nd.distance_transform_edt(~ground) / OVER
    sea = np.empty((n, n, 3))
    sea[:] = land["PAPER"]
    sea += (grain((n, n), 60) * 0.9 + grain((n, n), 5) * 1.0)[..., None]
    wobble = far + grain((n, n), 36) * 0.35
    for k, at in enumerate((4.5, 9.5, 15.5, 22.5)):
        ink(sea, np.clip(1.0 - np.abs(wobble - at) / 0.75, 0, 1) * (1 - k * 0.2), np.array(land["WAVE"]) - 34)
    ink(sea, np.clip(1 - far / 7, 0, 1) * 0.28, np.array(land["WAVE"]) - 26)

    img = np.where(ground[..., None], base, sea)
    inside = nd.distance_transform_edt(ground) / OVER
    ink(img, np.clip(1 - inside / 5, 0, 1) * ground * 0.2, INK)

    # crowns and roofs, true to size and turn
    art = Image.fromarray(np.clip(img, 0, 255).astype("uint8")).convert("RGB")
    pen = ImageDraw.Draw(art, "RGBA")

    def spot(x, z):
        return (x - x0) / step, (z - z0) / step

    trees = sorted(land["trees"], key=lambda t: (t["z"], t["x"]))
    leaf = tuple(tones["tree"])
    for tree in trees:
        if tree["crown"] == "giant":
            continue
        x, y = spot(tree["x"], tree["z"])
        r = max(tree["r"] * 0.9 / step, 1.5 * OVER)
        tone = tones.get("blossom", leaf) if tree["crown"] == "blossom" else leaf
        if tree["crown"] == "conifer":
            tone = mix(tone, (40, 70, 66), 0.2)
        elif tree["crown"] == "ember":
            tone = mix(tone, (186, 96, 46), 0.45)
        elif tree["crown"] == "dead":
            tone = mix(tone, INK, 0.35)
        tone = mix(tone, (255, 246, 214) if rng.random() < 0.5 else INK, rng.random() * 0.12)
        pen.ellipse((x - r * 0.82, y - r * 0.78, x + r * 1.2, y + r * 1.24), fill=(*INK, 60))
        # a crown as a surveyor inks it: a few lobes, and the light on one side
        lobes, phase, size = 5 + int(r * step > 22) * 2, rng.random() * 6, 0.09 if tree["crown"] != "conifer" else 0.15
        ring = [(math.cos(k / 36 * math.tau), math.sin(k / 36 * math.tau), 1 - size + size * abs(math.sin(k / 72 * math.tau * lobes + phase)) * 1.6) for k in range(36)]
        line = [(x + c * r * f, y + q * r * f) for c, q, f in ring]
        pen.polygon(line, fill=(*tone, 255))
        pen.polygon([(x - r * 0.2 + c * r * f * 0.66, y - r * 0.22 + q * r * f * 0.66) for c, q, f in ring], fill=(*mix(tone, (255, 248, 206), 0.13), 255))
        pen.line(line + line[:1], fill=(*mix(tone, INK, 0.66), 255), width=max(1, round(0.5 * OVER)), joint="curve")
    for house in sorted(land["houses"], key=lambda h: (h["great"], h["z"])):
        x, y = spot(house["x"], house["z"])
        w, d, turn = house["w"] / step, house["d"] / step, house["turn"]
        tone = tuple(tones["roof"])
        if house["great"]:
            tone = mix(tone, INK, 0.25)
        if d > w:
            w, d, turn = d, w, turn + 90
        shade = corners(x + 1.1 * OVER, y + 1.3 * OVER, w, d, turn)
        pen.polygon(shade, fill=(*INK, 90))
        a, b, c, e = corners(x, y, w, d, turn)
        mid1, mid2 = ((a[0] + e[0]) / 2, (a[1] + e[1]) / 2), ((b[0] + c[0]) / 2, (b[1] + c[1]) / 2)
        # the side of the roof that looks to the light at the top left
        for side in ((a, b, mid2, mid1), (mid1, mid2, c, e)):
            sx, sy = sum(p[0] for p in side) / 4 - x, sum(p[1] for p in side) / 4 - y
            lit = -(sx + sy) / (abs(sx) + abs(sy) + 1e-6)
            pen.polygon(side, fill=(*(mix(tone, (255, 238, 206), 0.24 * lit) if lit > 0 else mix(tone, INK, -0.26 * lit)), 255))
        pen.line((mid1, mid2), fill=(*mix(tone, INK, 0.5), 255), width=max(1, round(0.4 * OVER)))
        pen.line((a, b, c, e, a), fill=(*mix(tone, INK, 0.8), 255), width=round(0.6 * OVER), joint="curve")
    for tree in trees:
        if tree["crown"] == "giant":
            x, y = spot(tree["x"], tree["z"])
            r = tree["r"] * 0.95 / step
            ring = [(x + math.cos(a / 40 * math.tau) * r * (1 + 0.05 * math.sin(a * 1.9 + x)), y + math.sin(a / 40 * math.tau) * r * (1 + 0.05 * math.sin(a * 1.9 + x))) for a in range(40)]
            pen.polygon(ring, fill=(*mix(leaf, (30, 70, 40), 0.25), 66))
            pen.line(ring + ring[:1], fill=(*mix(leaf, INK, 0.6), 150), width=round(0.6 * OVER), joint="curve")

    img = np.asarray(art).astype(float)
    # the shore last, a firm line that presses harder in some places
    press = 1.05 + grain((n, n), 50) * 0.22
    edge = np.where(ground, inside, far)
    ink(img, np.clip(press - edge + 0.5, 0, 1) * 0.95, INK)
    return shrink(img, SIZE, SIZE)


def ground():
    wide = SIZE
    tall = round(SIZE * box["d"] / box["w"])
    over = 2
    n, m = wide * over, tall * over
    sample = sampler(box["x"], box["z"], box["w"] / n, box["d"] / m, n, m)
    img, _, _ = colours(sample, land["ground"])
    img += light(sample, 1.6, -26, 20)[..., None]
    img += (grain((m, n), 9) * 1.6)[..., None]
    wet = sample(soft(kinds == "w", 0.55), order=3)
    sea = sample(soft(kinds == "~", 0.55), 1.0, order=3)
    dry = shore(sample) > 0.5
    out = np.where(dry[..., None], img, np.where((wet > sea)[..., None], land["ground"]["water"], land["SEA"]))
    # a pale line of surf outside and a dark foot inside, or the shore is lost at this size
    far = nd.distance_transform_edt(~dry) / over
    ink(out, np.clip(1.6 - far, 0, 1) * ~dry * 0.45, (226, 238, 236))
    ink(out, np.clip(1.4 - nd.distance_transform_edt(dry) / over, 0, 1) * dry * 0.3, (40, 40, 36))
    return shrink(out, wide, tall)


for name, picture in ((view["id"], sheet()), (view["id"] + "_ground", ground())):
    picture.save(f"{sys.argv[2]}/{name}.png", optimize=True)
    print(name, picture.size)
