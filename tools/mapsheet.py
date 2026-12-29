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


# what stands in the wild: the bare ground there, what is built, and a second colour
PLACES = {
    "thorn_golem": ((206, 192, 164), (176, 162, 140), (128, 128, 96)),
    "bramble_witch": ((150, 128, 100), (98, 84, 66), (142, 62, 72)),
    "slime": ((200, 186, 156), (150, 142, 126), (104, 190, 164)),
    "boar": ((134, 104, 78), (110, 84, 64), (168, 70, 66)),
    "wolf": ((176, 164, 138), (150, 150, 146), (96, 172, 174)),
    "spitter": ((150, 134, 98), (116, 86, 62), (148, 68, 80)),
    "wendigo": ((172, 152, 122), (222, 214, 198), (150, 72, 56)),
    "oni": ((188, 166, 130), (104, 80, 62), (56, 74, 112)),
}


def patch(img, sample_at, place, strength):
    """trodden ground with a ragged edge. sample_at gives the pixel of a place in the world and the studs of a pixel"""
    (x, y), step = sample_at(place["x"], place["z"])
    r = place["r"] / step
    m = int(r * 1.5) + 2
    x0, y0, x1, y1 = max(int(x) - m, 0), max(int(y) - m, 0), min(int(x) + m, img.shape[1]), min(int(y) + m, img.shape[0])
    v, u = np.mgrid[y0:y1, x0:x1]
    turn = np.arctan2(v - y, u - x)
    phase = place["x"] % 7
    edge = r * (1 + 0.07 * np.sin(3 * turn + phase) + 0.05 * np.sin(5 * turn + 2 * phase) + 0.03 * np.sin(11 * turn))
    far = np.hypot(u - x, v - y)
    cover = np.clip((edge - far) / (r * 0.22) + 0.5, 0, 1) * strength
    tone = np.array(PLACES[place["kind"]][0], float)
    img[y0:y1, x0:x1] += (tone - img[y0:y1, x0:x1]) * cover[..., None]


def hull(points):
    points = sorted(set(map(tuple, points)))
    out = []
    for run in (points, points[::-1]):
        half = []
        for p in run:
            while len(half) > 1 and (half[-1][0] - half[-2][0]) * (p[1] - half[-2][1]) - (half[-1][1] - half[-2][1]) * (p[0] - half[-2][0]) <= 0:
                half.pop()
            half.append(p)
        out += half[:-1]
    return out


def plan(pen, spot, place, line, colour):
    """what is solid there, seen from above and true to size; what bridges a gate overhead lies on top"""
    shapes = [hull([spot(*c) for c in s["corners"]]) for s in sorted(place["plan"], key=lambda s: s["low"])]
    for shape in shapes:
        pen.polygon([(x + line * 1.6, y + line * 2) for x, y in shape], fill=(*land["INK"], 70))
    for shape in shapes:
        pen.line(shape + shape[:2], fill=(*mix(colour, land["INK"], 0.8), 255), width=max(1, round(line * 2)), joint="curve")
    for shape in shapes:
        pen.polygon(shape, fill=(*colour, 255))


def sign(pen, x, y, place):
    """a home is a few pixels wide at the size of a sheet, so the surveyor draws a small sign of it"""
    INK = tuple(land["INK"])
    _, built, second = PLACES[place["kind"]]
    u = OVER * 1.0
    thin = max(1, round(0.7 * OVER))
    P = lambda *pts: [(x + a * u, y + b * u) for a, b in pts]

    def shape(points, tone):
        pen.polygon(points, fill=(*tone, 255))
        pen.line(points + points[:2], fill=(*INK, 255), width=thin, joint="curve")

    def disc(a, b, r, tone, flat=1.0):
        shape([(x + (a + r * math.cos(t)) * u, y + (b + r * flat * math.sin(t)) * u) for t in np.linspace(0, math.tau, 25)[:-1]], tone)

    def sword(a, b, long):
        pen.line(P((a, b), (a, b - long)), fill=(*INK, 255), width=round(2.2 * OVER))
        pen.line(P((a, b - 0.4), (a, b - long + 0.4)), fill=(226, 224, 212, 255), width=round(1.0 * OVER))
        pen.line(P((a - 2, b - long * 0.72), (a + 2, b - long * 0.72)), fill=(*INK, 255), width=round(1.1 * OVER))

    kind = place["kind"]
    if kind == "slime":
        disc(0, 1, 7, built, 0.72)
        disc(0, 0.8, 5.2, second, 0.7)
        sword(0, 1, 12)
        disc(7.4, 4.2, 1.7, second)
        disc(-7.6, 3.6, 1.3, second)
    elif kind == "boar":
        disc(0, 1.5, 6.6, built, 0.6)
        disc(0.4, 1.9, 3.8, mix(built, INK, 0.45), 0.5)
        shape(P((-8, -1), (-6.4, -10), (-5.2, -8.6), (-4.4, -10.4), (-4.6, -1)), (206, 176, 136))
        disc(6.6, -2.2, 2.4, second)
        sword(1, 2, 8)
    elif kind == "wolf":
        for a, w, h in ((-5.2, 2, 9), (5.2, 2, 9), (0, 2.4, 13)):
            shape(P((a - w, 3), (a - w * 0.8, 3 - h * 0.75), (a + 0.3, 3 - h), (a + w * 0.8, 3 - h * 0.7), (a + w, 3)), built)
        shape(P((-3.6, 4.6), (-3, 0.4), (0, -1.6), (3, 0.4), (3.6, 4.6)), mix(INK, second, 0.15))
        pen.line(P((0, -7.4), (0, -4)), fill=(*second, 255), width=round(1.1 * OVER))
    elif kind == "spitter":
        for a, b, h in ((-4.6, 3, 8), (4.8, 3.4, 7), (0, 4.6, 11)):
            shape(P((a - 1.2, b), (a - 2.4, b - h * 0.45), (a - 1.6, b - h * 0.8), (a + 1.6, b - h * 0.8), (a + 2.4, b - h * 0.45), (a + 1.2, b)), (112, 132, 82))
            disc(a, b - h * 0.86, 2.5, second, 0.55)
    elif kind == "wendigo":
        x += 6 * u  # it stands on the edge, the shore line would run through the sign
        for i in range(7):
            t = math.radians(40 + 280 * i / 6)
            a, b = 7 * math.cos(t), 1 + 5 * math.sin(t)
            pen.line(P((a, b + 1.4), (a * 0.86, b - 6)), fill=(*INK, 255), width=round(2.3 * OVER))
            pen.line(P((a, b + 1.2), (a * 0.87, b - 5.6)), fill=(*built, 255), width=round(1.2 * OVER))
        shape(P((-1.8, 3.6), (0, -3.4), (1.8, 3.6)), second)
    elif kind == "oni":
        for i in range(8):
            t = math.radians(-100 + 200 * i / 7)
            a, b = 1 + 7 * math.cos(t), 1 + 4.6 * math.sin(t)
            shape(P((a - 1, b + 1.4), (a - 1, b - 3), (a, b - 4.8), (a + 1, b - 3), (a + 1, b + 1.4)), built)
        pen.line(P((-2, 5), (-2, -11)), fill=(*INK, 255), width=round(1.2 * OVER))
        shape(P((-2, -10.6), (3.6, -10.6), (3.6, -3), (0.8, -4.6), (-2, -3)), second)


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

    for place in land["places"]:
        patch(base, lambda x, z: (((x - x0) / step, (z - z0) / step), step), {**place, "r": place["r"] if place["great"] else place["r"] * 1.7}, 0.8)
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

    for place in land["places"]:
        if place["great"]:
            _, built, second = PLACES[place["kind"]]
            plan(pen, spot, place, 0.45 * OVER, built)
            x, y = spot(place["x"], place["z"])
            r = 0.52 * place["r"] / step
            for k in (1, 0.86):
                pen.ellipse((x - r * k, y - r * k, x + r * k, y + r * k), outline=(*mix(second, land["INK"], 0.25), 150), width=max(1, round(0.6 * OVER)))
        else:
            sign(pen, *spot(place["x"], place["z"]), place)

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
    here = lambda x, z: ((x - box["x"]) / box["w"] * n, (z - box["z"]) / box["d"] * m)
    # a shade quieter than on the sheet, players and marks lie on top of it
    for place in land["places"]:
        patch(img, lambda x, z: (here(x, z), box["w"] / n), place, 0.75)
    art = Image.fromarray(np.clip(img, 0, 255).astype("uint8")).convert("RGB")
    pen = ImageDraw.Draw(art, "RGBA")
    for place in land["places"]:
        plan(pen, here, place, 0.3 * over, PLACES[place["kind"]][1])
    img = np.asarray(art).astype(float)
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
