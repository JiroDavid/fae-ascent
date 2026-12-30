"""Redroot's five texture sets, all tiling in U (the grounds in both directions). Run with numpy and Pillow:
/mnt/e/tools/fae-py/bin/python3 art/redroot_tex.py [--only edge,crust,flesh,growth,props]
Writes art/out/redroot/tex/redroot_<set>_{color,normal,rough,rough_wet}.png (props also _metal).
Micro detail from Poly Haven, CC0: https://polyhaven.com/a/brown_mud_leaves_01 and https://polyhaven.com/a/forrest_ground_01"""

import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "redroot", "tex")
SRC = os.path.join(HERE, "out", "tex", "pbr", "src")
N = 1024


def rgb(r, g, b):
    return np.array((r, g, b), np.float32) / 255


WINE_DEEP, WINE, RAW, BONE = rgb(58, 18, 24), rgb(128, 42, 52), rgb(172, 54, 48), rgb(226, 214, 192)
SOIL, STRAW, SICK, DEAD = rgb(84, 66, 48), rgb(164, 148, 110), rgb(112, 114, 74), rgb(114, 96, 76)


def blur(a, sigma):
    fy = np.fft.fftfreq(a.shape[0])[:, None]
    fx = np.fft.fftfreq(a.shape[1])[None, :]
    g = np.exp(-2 * (np.pi * sigma) ** 2 * (fx**2 + fy**2))
    return np.real(np.fft.ifft2(np.fft.fft2(a) * g)).astype(np.float32)


def noise(rng, sx, sy=None, shape=(N, N)):
    """tiling gaussian noise, about -2..2; sx and sy are the grain along u and v in pixels"""
    sy = sx if sy is None else sy
    fy = np.fft.fftfreq(shape[0])[:, None]
    fx = np.fft.fftfreq(shape[1])[None, :]
    g = np.exp(-2 * np.pi**2 * ((sx * fx) ** 2 + (sy * fy) ** 2))
    n = np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal(shape)) * g))
    return ((n - n.mean()) / n.std()).astype(np.float32)


def ss(lo, hi, x):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    t = np.clip(t, 0, 1)
    if np.ndim(t) == 2:
        t = t[..., None]
    return a * (1 - t) + b * t


def warp(a, dx, dy):
    h, w = a.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    xs, ys = x + dx, y + dy
    x0, y0 = np.floor(xs).astype(int), np.floor(ys).astype(int)
    fx, fy = xs - x0, ys - y0
    if a.ndim == 3:
        fx, fy = fx[..., None], fy[..., None]
    x0, y0 = x0 % w, y0 % h
    x1, y1 = (x0 + 1) % w, (y0 + 1) % h
    return ((a[y0, x0] * (1 - fx) + a[y0, x1] * fx) * (1 - fy) + (a[y1, x0] * (1 - fx) + a[y1, x1] * fx) * fy).astype(np.float32)


def cells(rng, count, shape=(N, N)):
    """wrapping Worley: distance to the nearest and second nearest point, and the nearest one's number"""
    h, w = shape
    pts = rng.random((count, 2)) * (w, h)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    f1, f2 = np.full(shape, 1e9, np.float32), np.full(shape, 1e9, np.float32)
    who = np.zeros(shape, int)
    for i, (px, py) in enumerate(pts):
        dx = np.abs(x - px)
        dy = np.abs(y - py)
        d = np.hypot(np.minimum(dx, w - dx), np.minimum(dy, h - dy))
        closer = d < f1
        f2 = np.where(closer, f1, np.minimum(f2, d))
        who = np.where(closer, i, who)
        f1 = np.where(closer, d, f1)
    return f1, f2, who


def veins(rng, roots, width, shape=(N, N), flow=(0.0, 1.0), wander=0.07, forks=4, reach=520, ymargin=None):
    """River-like veins: a thick source that surfaces out of the ground, forks into thinner ones, and every end tapers
    to nothing. A branch stops short of any other vein, so there are no loops or crossings.
    Returns height 0..1 (round in section) and the radius at each pixel."""
    h, w = shape
    height, size = np.zeros(shape, np.float32), np.zeros(shape, np.float32)
    owner = np.full(shape, -1, np.int32)
    home = math.atan2(flow[1], flow[0])

    def stamp(p, r, vid, up):
        r = max(r, 0.7)
        k = int(r) + 2
        xs = np.arange(int(p[0]) - k, int(p[0]) + k + 1)
        ys = np.arange(int(p[1]) - k, int(p[1]) + k + 1)
        d2 = ((xs[None, :] - p[0]) ** 2 + (ys[:, None] - p[1]) ** 2) / (r * r)
        v = np.sqrt(np.clip(1 - d2, 0, 1)) * min(1.0, 0.15 + r / width) * up
        ix = np.ix_(ys % h, xs % w)
        height[ix] = np.maximum(height[ix], v)
        size[ix] = np.where(d2 < 1, np.maximum(size[ix], r * up), size[ix])
        owner[ix] = np.where((d2 < 1) & (owner[ix] < 0), vid, owner[ix])

    live, parent = [], {}
    grid = int(math.ceil(math.sqrt(roots)))
    for i in range(roots):
        p = np.array(((i % grid + rng.uniform(0.15, 0.85)) * w / grid, (i // grid + rng.uniform(0.15, 0.85)) * h / grid))
        a = home + rng.uniform(-0.45, 0.45)
        live.append(dict(p=p, a=a, r0=width * rng.uniform(0.75, 1.0), s=0.0, L=reach * rng.uniform(0.75, 1.2), id=i,
                         born=0.0, turn=0.0, next=rng.uniform(0.12, 0.28), side=rng.choice((-1, 1)), root=True))
        parent[i] = -1
    nid = roots
    while live:
        v = live.pop(0)
        step = 2.0
        t = v["s"] / v["L"]
        if t >= 1:
            continue
        r = v["r0"] * (1 - t) ** 0.8
        v["turn"] = v["turn"] * 0.93 + rng.normal(0, wander) * 0.28
        v["a"] += v["turn"] * 0.22 + 0.006 * math.sin(home - v["a"])
        p = v["p"] + np.array((math.cos(v["a"]), math.sin(v["a"]))) * step
        ahead = p + np.array((math.cos(v["a"]), math.sin(v["a"]))) * (r + 8)
        o = owner[int(ahead[1]) % h, int(ahead[0]) % w]
        if o >= 0 and o != v["id"] and not (o == parent[v["id"]] and v["s"] < v["born"]):
            # runs out before it touches: a short tapering tail
            v["L"] = min(v["L"], v["s"] + r * 2.5)
        if ymargin is not None and not (ymargin < p[1] % h < h - ymargin):
            v["a"] = -v["a"]
            continue
        up = float(ss(0, 110, v["s"])) if v["root"] else 1.0
        stamp(p, r, v["id"], max(up, 0.02))
        v["p"], v["s"] = p, v["s"] + step
        if forks and t > v["next"] and r > 2.4:
            v["next"] += rng.uniform(0.12, 0.24)
            v["side"] = -v["side"]
            ang = v["side"] * rng.uniform(0.55, 0.95)
            parent[nid] = v["id"]
            live.append(dict(p=p.copy(), a=v["a"] + ang, r0=r * rng.uniform(0.52, 0.68), s=0.0,
                             L=(v["L"] - v["s"]) * rng.uniform(0.5, 0.85), id=nid, born=r * 3 + 12, turn=-ang * 0.01,
                             next=rng.uniform(0.2, 0.4), side=v["side"], root=False))
            nid += 1
            v["a"] -= ang * 0.16
        live.append(v)
    return height, size


def normal_from(height, strength):
    """height in pixels; OpenGL tangent space, green up the image"""
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) / 2 * strength
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) / 2 * strength
    n = np.stack([-dx, dy, np.ones_like(dx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n * 0.5 + 0.5


def photo(asset, key, shape=(N, N)):
    im = Image.open(os.path.join(SRC, f"{asset}_{key}.jpg"))
    if im.mode.startswith("I"):
        im = Image.fromarray((np.asarray(im) / 257).astype(np.uint8))
    return np.asarray(im.convert("RGB").resize((shape[1], shape[0]), Image.LANCZOS), np.float32) / 255


def lum(a):
    return a @ np.array((0.3, 0.59, 0.11), np.float32)


def save(name, a):
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, name + ".png"))


def wet_rough(rng, rough, height, share):
    low = -blur(height, 4)
    low = (low - low.mean()) / (low.std() + 1e-6) + 0.9 * noise(rng, 40)
    edge = np.quantile(low, 1 - share)
    pool = ss(edge - 0.35, edge + 0.3, low)
    return rough * 0.75 * (1 - pool) + 0.13 * pool


def cool(colour, keep, tone=(1.04, 0.98, 0.95)):
    """pulls a set toward cold brown-grey; keep is how much of the wine stays"""
    grey = lum(colour)[..., None] * np.array(tone, np.float32)
    return grey * (1 - keep) + colour * keep


def finish(rng, name, colour, height, rough, strength=1.0, share=0.4, metal=None):
    # crevices hold shade
    cav = np.clip((height - blur(height, 7)) / 6, -1, 1)
    colour = colour * (1 + 0.28 * cav)[..., None]
    save(f"redroot_{name}_color", colour)
    save(f"redroot_{name}_normal", normal_from(height, strength))
    save(f"redroot_{name}_rough", rough)
    save(f"redroot_{name}_rough_wet", wet_rough(rng, rough, height, share))
    if metal is not None:
        save(f"redroot_{name}_metal", metal)
    print("set", name)


def paint_veins(colour, height, rough, vh, vs, rise, rng, gloss=0.55):
    """lays roots over a surface: a damp stain round them, brown bark flanks, a little wine along the crown"""
    body = ss(0.02, 0.16, vh)
    halo = np.clip(blur(body, 11) * 2.2, 0, 1) * (1 - body)
    colour = mix(colour, colour * np.array((0.66, 0.58, 0.55), np.float32), halo)
    crown = ss(0.55, 1.0, vh / (vh.max() + 1e-6) + 0.35 * ss(3, 10, vs) * vh)
    tone = mix(rgb(36, 22, 20), rgb(82, 50, 40), ss(0.05, 0.6, vh))
    tone = mix(tone, rgb(98, 42, 40), crown * np.clip(0.2 + 0.25 * noise(rng, 30, shape=vh.shape), 0, 1))
    grain = noise(rng, 2.0, shape=vh.shape)
    tone = tone * (1 + 0.16 * grain)[..., None]
    colour = mix(colour, tone, body)
    lift = blur(vh * np.maximum(vs, 3), 1.2) * rise
    height = height * (1 - 0.7 * body) + np.maximum(lift, 0) + 2 * body + body * grain * 0.8
    rough = rough * (1 - body) + gloss * body
    return colour, height, rough


def blades(rng, count, length, colours, patch):
    comb = noise(rng, 100) * 1.4
    """dead grass laid over the ground, drawn blade by blade with wrapping"""
    im = Image.new("RGBA", (N * 2, N * 2), (0, 0, 0, 0))
    hm = Image.new("L", (N * 2, N * 2), 0)
    d, dh = ImageDraw.Draw(im), ImageDraw.Draw(hm)
    done = 0
    centres = rng.random((count // 14, 2)) * N
    for cx, cy in centres:
        if patch[int(cy), int(cx)] < rng.random():
            continue
        base = colours[rng.integers(len(colours))]
        lean = math.pi / 2 + comb[int(cy), int(cx)] + rng.normal(0, 0.25)
        for _ in range(14):
            a = lean + rng.normal(0, 0.32)
            ln = length * rng.uniform(0.45, 1.25)
            x, y = cx + rng.normal(0, 13), cy + rng.normal(0, 13)
            bend = rng.normal(0, 0.5)
            pts = [(x, y)]
            for k in range(1, 4):
                a2 = a + bend * k / 3
                pts.append((pts[-1][0] + math.cos(a2) * ln / 3, pts[-1][1] + math.sin(a2) * ln / 3))
            tone = base * rng.uniform(0.72, 1.18)
            col = tuple(int(c * 255) for c in np.clip(tone, 0, 1)) + (255,)
            level = int(rng.uniform(70, 255))
            for ox in (-N, 0, N):
                for oy in (-N, 0, N):
                    q = [((px + ox) * 2, (py + oy) * 2) for px, py in pts]
                    if max(p[0] for p in q) < 0 or min(p[0] for p in q) > N * 2 or max(p[1] for p in q) < 0 or min(p[1] for p in q) > N * 2:
                        continue
                    for k in range(3):
                        wid = max(1, int(round((4.6 - k * 1.6))))
                        d.line([q[k], q[k + 1]], fill=col, width=wid)
                        dh.line([q[k], q[k + 1]], fill=level, width=wid)
            done += 1
    a = np.asarray(im.resize((N, N), Image.LANCZOS), np.float32) / 255
    h = np.asarray(hm.resize((N, N), Image.LANCZOS), np.float32) / 255
    return a[..., :3], a[..., 3], h


def ground_edge():
    rng = np.random.default_rng(11)
    p = photo("forrest_ground_01", "Diffuse")
    soil = SOIL * (0.55 + 1.1 * lum(p))[..., None] + (p - lum(p)[..., None]) * 0.25
    height = blur(lum(p), 1.0) * 6 + noise(rng, 50) * 3
    rough = 0.9 - 0.08 * ss(0, 1.5, noise(rng, 30))
    patch = ss(-1.1, 0.5, noise(rng, 75))
    under, ua, uh = blades(rng, 9000, 34, [DEAD * 0.8, SICK * 0.7, SOIL * 1.2], patch)
    colour = mix(soil, under / np.maximum(ua, 1e-3)[..., None], ua)
    height += uh * 5
    top, ta, th = blades(rng, 7500, 46, [STRAW, STRAW * 0.88, SICK, DEAD], ss(-0.6, 0.9, noise(rng, 90)))
    colour = colour * (1 - 0.35 * np.clip(blur(ta, 5) * 1.4, 0, 1) * (1 - ta))[..., None]
    colour = mix(colour, top / np.maximum(ta, 1e-3)[..., None], ta)
    height += th * 7
    vh, vs = veins(rng, 4, 9, reach=600)
    # the grass lies over the thinner ends
    vh = vh * (1 - 0.75 * ta * ss(9, 4, vs))
    colour, height, rough = paint_veins(colour, height, rough, vh, vs, 0.8, rng, 0.3)
    finish(rng, "edge", colour, height, rough, 0.75, 0.25)


def ground_crust():
    rng = np.random.default_rng(23)
    p = photo("brown_mud_leaves_01", "Diffuse")
    base = mix(rgb(62, 34, 32), rgb(104, 62, 52), ss(-1.2, 1.4, noise(rng, 45)))
    base = base * (0.55 + 1.2 * lum(p))[..., None]
    f1, f2, who = cells(rng, 110)
    dx, dy = noise(rng, 14) * 9, noise(rng, 14) * 9
    edge = warp(f2 - f1, dx, dy)
    idx = warp(who.astype(np.float32), dx, dy).astype(int) % 110
    tone = rng.uniform(0.82, 1.15, 110)[idx]
    plate = ss(1.0, 11.0, edge)
    crack = 1 - ss(0.0, 4.0, edge)
    colour = base * (tone * (0.72 + 0.28 * plate))[..., None]
    # red flesh shows in the cracks
    colour = mix(colour, mix(WINE_DEEP, WINE, ss(-0.3, 1.5, noise(rng, 70))), crack * 0.9)
    height = plate * 8 + blur(lum(p), 0.8) * 7 + noise(rng, 30) * 2.5 + plate * noise(rng, 7) * 0.8
    rough = 0.82 * (1 - crack) + 0.28 * crack
    vh, vs = veins(rng, 4, 20, reach=760)
    colour, height, rough = paint_veins(colour, height, rough, vh, vs, 0.75, rng, 0.2)
    finish(rng, "crust", cool(colour, 0.52), height, rough, 0.8, 0.35)


def flesh_folds(rng, shape=(N, N)):
    """long creases that pull toward one another, like skin drawn tight over something"""
    dx = noise(rng, 90, shape=shape) * 38 + noise(rng, 22, shape=shape) * 7
    dy = noise(rng, 90, shape=shape) * 26
    big = warp(noise(rng, 30, 110, shape=shape), dx, dy)
    mid = warp(noise(rng, 12, 44, shape=shape), dx * 1.3, dy)
    crease = np.exp(-(big / 0.22) ** 2)
    fine = np.exp(-(mid / 0.2) ** 2)
    return crease, fine, dx, dy


def ground_flesh():
    """a felted mat of roots over dark mould: lumps, pits and many fine roots, sap deep in a few hollows; matte, no ripples"""
    rng = np.random.default_rng(37)
    lump = noise(rng, 26)
    crumb = noise(rng, 6)
    grain = noise(rng, 2.0)
    colour = mix(rgb(34, 23, 20), rgb(70, 49, 39), ss(-1.3, 1.5, lump * 0.7 + crumb * 0.5))
    colour = mix(colour, rgb(70, 34, 36), ss(0.5, 1.9, noise(rng, 55)) * 0.6)
    colour = colour * (1 + 0.14 * grain)[..., None]
    pit = ss(1.2, 2.2, noise(rng, 9))
    colour = mix(colour, rgb(18, 11, 10), pit * 0.8)
    height = lump * 4 + crumb * 1.8 + grain * 0.6 - pit * 4
    rough = np.clip(0.8 + 0.06 * noise(rng, 25), 0.5, 0.9)
    for count, width, rise, flow in ((8, 6, 0.9, (1.0, 0.4)), (7, 8, 1.0, (-0.3, 1.0)), (5, 14, 0.8, (-1.0, -0.6))):
        vh, vs = veins(rng, count, width, flow=flow, wander=0.16, reach=520)
        colour, height, rough = paint_veins(colour, height, rough, vh, vs, rise, rng, 0.72)
    colour = mix(colour, rgb(120, 40, 26), ss(1.5, 2.4, noise(rng, 14)) * pit * 0.9)
    finish(rng, "flesh", cool(colour, 0.8), height, rough, 0.8, 0.12)


def strip_noise(rng, sx, sy, h):
    return noise(rng, sx, sy, shape=(h, N))


def growth():
    """top half: the skin of veins and roots (fibres along u). bottom half: sac membrane with capillaries"""
    rng = np.random.default_rng(41)
    h = N // 2
    dy = strip_noise(rng, 90, 30, h) * 14
    dx = np.zeros_like(dy)
    fib = warp(strip_noise(rng, 70, 5, h), dx, dy)
    cord = warp(strip_noise(rng, 160, 16, h), dx, dy)
    strand = warp(strip_noise(rng, 110, 2.2, h), dx, dy)
    groove = np.exp(-(fib / 0.25) ** 2)
    colour = mix(rgb(62, 26, 30), rgb(116, 50, 54), ss(-1.2, 1.2, cord))
    colour = mix(colour, rgb(100, 44, 42), ss(0.8, 2.0, warp(strip_noise(rng, 60, 40, h), dx, dy)))
    colour = mix(colour, rgb(124, 92, 80), ss(0.2, 1.6, strip_noise(rng, 110, 60, h)) * 0.75)
    colour = mix(colour, WINE_DEEP, groove * 0.75)
    colour = colour * (1 + 0.14 * strand)[..., None]
    colour = mix(lum(colour)[..., None] * np.array((1.06, 0.97, 0.92), np.float32), colour, 0.62)
    colour = colour * (1 + 0.1 * strip_noise(rng, 2, 1.2, h))[..., None]
    height = cord * 6 - groove * 4 + fib * 1.6 + strand * 1.3
    rough = np.clip(0.7 + 0.1 * strip_noise(rng, 30, 20, h) - 0.1 * ss(0.5, 1.5, cord), 0.45, 0.85)

    # the lower half: dried husk, leathery, ribbed along its length
    blot = strip_noise(rng, 60, 24, h)
    lines = strip_noise(rng, 120, 3.0, h)
    skin = mix(rgb(66, 40, 34), rgb(120, 84, 62), ss(-1.0, 1.6, blot))
    skin = mix(skin, rgb(92, 34, 40), ss(0.3, 1.8, strip_noise(rng, 70, 40, h)) * 0.8)
    skin = mix(skin, rgb(36, 22, 20), np.exp(-(lines / 0.22) ** 2) * 0.7)
    skin = skin * (1 + 0.14 * strip_noise(rng, 3, 2, h))[..., None]
    sheight = lines * 2.2 + strip_noise(rng, 14, 14, h) * 1.4 + strip_noise(rng, 3, 3, h) * 0.6
    srough = np.clip(0.68 + 0.07 * strip_noise(rng, 20, 20, h), 0.4, 0.85)
    finish(rng, "growth", np.concatenate([colour, skin]), np.concatenate([height, sheight]), np.concatenate([rough, srough]), 0.7, 0.4)


# the props sheet, top to bottom: name, share of the height. Every strip tiles in u.
STRIPS = (("bone", 0.30), ("canvas", 0.25), ("straw", 0.20), ("steel", 0.13), ("wood", 0.12))


def props():
    rng = np.random.default_rng(53)
    out = {k: [] for k in ("colour", "height", "rough", "metal")}
    y = 0
    for i, (name, share) in enumerate(STRIPS):
        h = N - y if i == len(STRIPS) - 1 else int(N * share)
        y += h
        sn = lambda sx, sy: strip_noise(rng, sx, sy, h)
        v = np.linspace(0, 1, h)[:, None] * np.ones((1, N))
        metal = np.zeros((h, N), np.float32)
        if name == "bone":
            dy = sn(120, 40) * 10
            grain = warp(sn(90, 3), dy * 0, dy)
            colour = mix(rgb(152, 136, 112), rgb(190, 176, 150), ss(-1.0, 1.2, sn(60, 30)))
            colour = mix(colour, rgb(96, 84, 72), ss(0.3, 1.9, sn(70, 35)) * 0.75)
            colour = mix(colour, rgb(150, 116, 88), ss(0.6, 2.0, sn(40, 25)) * 0.7)
            colour = mix(colour, rgb(150, 122, 96), np.exp(-(grain / 0.08) ** 2) * ss(0.6, 1.8, sn(80, 50)) * 0.7)
            pit = np.maximum(ss(1.7, 2.4, sn(2.5, 2.5)), ss(1.0, 1.8, sn(4, 3)) * ss(0.4, 1.4, sn(50, 40)))
            crack = np.exp(-(warp(sn(110, 7), dy * 0, sn(14, 10) * 7) / 0.07) ** 2) * ss(-0.3, 0.9, sn(60, 40))
            colour = mix(colour, rgb(58, 40, 34), crack * 0.9)
            colour = mix(colour, rgb(110, 82, 64), pit)
            height = -np.exp(-(grain / 0.08) ** 2) * 0.8 - crack * 3 - pit * 3 + sn(14, 14) * 1.6 + sn(4, 4) * 0.5
            rough = 0.52 + 0.08 * sn(20, 20)
        elif name == "canvas":
            yy, xx = np.mgrid[0:h, 0:N]
            weave = np.sin(xx * math.tau / 6) * np.sin(yy * math.tau / 6)
            colour = mix(rgb(150, 136, 112), rgb(180, 166, 138), ss(-1.2, 1.2, sn(60, 55)))
            colour = mix(colour, rgb(92, 76, 60), ss(0.3, 1.9, sn(38, 34)) * 0.75)
            colour = mix(colour, rgb(96, 48, 44), ss(1.4, 2.5, sn(30, 26)) * 0.7)
            # sewn breadths: a lapped seam with a row of stitches either side, both ways
            across = np.minimum(np.abs(yy - h * 0.34), np.abs(yy - h * 0.7))
            down = np.abs((xx % 128) - 64.0)
            lap = np.maximum(np.exp(-(across / 3.0) ** 2), np.exp(-(down / 3.0) ** 2))
            stitch = np.maximum(np.exp(-((across - 8) / 1.6) ** 2) * ((xx % 17) < 9), np.exp(-((down - 8) / 1.6) ** 2) * ((yy % 17) < 9))
            colour = mix(colour, rgb(78, 66, 52), lap * 0.6)
            colour = mix(colour, rgb(62, 50, 40), stitch * 0.85)
            colour = colour * (1 + 0.04 * sn(3, 3))[..., None]
            height = sn(3, 3) * 0.35 + lap * 5 - stitch * 2 + sn(26, 24) * 2.5
            rough = 0.9 + 0.03 * sn(20, 20)
        elif name == "straw":
            fib = sn(60, 2.0)
            colour = mix(rgb(104, 98, 82), rgb(164, 154, 126), ss(-1.3, 1.3, fib))
            colour = mix(colour, rgb(108, 108, 84), ss(0.3, 1.9, sn(90, 12)) * 0.6)
            colour = colour * (0.82 + 0.3 * v)[..., None]
            height = fib * 2.0
            rough = 0.86 + 0.04 * sn(30, 6)
        elif name == "steel":
            brush = sn(140, 1.0)
            colour = mix(rgb(132, 134, 136), rgb(188, 188, 184), ss(-1.5, 1.5, sn(70, 14)))
            colour = colour * (1 + 0.07 * brush)[..., None]
            stain = ss(0.4, 1.7, sn(30, 20))
            colour = mix(colour, rgb(112, 112, 100), stain * 0.55)
            height = brush * 0.25 - ss(1.9, 2.5, sn(3, 3)) * 2
            rough = 0.45 + 0.08 * brush + 0.3 * stain
            metal = 1.0 - 0.7 * stain
        else:
            fib = sn(120, 2.6)
            colour = mix(rgb(78, 54, 36), rgb(124, 92, 60), ss(-1.2, 1.2, fib))
            colour = mix(colour, rgb(56, 40, 30), np.exp(-(sn(70, 5) / 0.2) ** 2) * 0.8)
            height = fib * 2.2
            rough = 0.75 + 0.06 * sn(20, 6)
        for k, a in (("colour", colour), ("height", height), ("rough", rough), ("metal", metal)):
            out[k].append(np.asarray(a, np.float32))
    c, hgt, r, m = (np.concatenate(out[k]) for k in ("colour", "height", "rough", "metal"))
    finish(rng, "props", c, hgt, np.clip(r, 0.05, 1), 0.7, 0.2, metal=m)


def main():
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    for name, fn in (("edge", ground_edge), ("crust", ground_crust), ("flesh", ground_flesh), ("growth", growth), ("props", props)):
        if not only or name in only:
            fn()
    # each set twice side by side and twice down, so a seam would show
    tiles = []
    for name in ("edge", "crust", "flesh", "growth", "props"):
        p = os.path.join(OUT, f"redroot_{name}_color.png")
        if os.path.exists(p):
            tiles.append(Image.open(p).resize((512, 512)))
    sheet = Image.new("RGB", (512 * len(tiles), 512))
    for i, t in enumerate(tiles):
        sheet.paste(t, (i * 512, 0))
    sheet.save(os.path.join(OUT, "preview.jpg"), quality=90)


if __name__ == "__main__":
    main()
