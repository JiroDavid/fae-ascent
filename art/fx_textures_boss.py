"""The effect textures of the bosses and enemies (Data/BossFx.TEXTURES): white and grey on alpha, the code tints them.
Run:  /mnt/e/tools/fae-py/bin/python art/fx_textures_boss.py
Writes art/out/fx/*.png and art/out/fx/_sheet.jpg (every picture on dark and on light). Seeded, so a rerun is the same."""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "fx")
TAU = math.tau
SS = 3


def rng(seed):
    return np.random.default_rng(seed)


def smooth(a, b, x):
    span = np.asarray(b - a, dtype=float)
    t = np.clip((x - a) / np.where(span == 0, 1e-9, span), 0, 1)
    return t * t * (3 - 2 * t)


def grid(w, h=None):
    """pixel centres, -1..1 across and down"""
    h = h or w
    x = (np.arange(w) + 0.5) / w * 2 - 1
    y = (np.arange(h) + 0.5) / h * 2 - 1
    return np.meshgrid(x, y)


def noise(w, h, nx, ny, seed):
    """value noise 0..1 that repeats across both edges"""
    g = rng(seed).random((ny, nx))
    x = np.arange(w) / w * nx
    y = np.arange(h) / h * ny
    x0, y0 = x.astype(int), y.astype(int)
    fx, fy = smooth(0, 1, x - x0), smooth(0, 1, y - y0)
    x1, y1 = (x0 + 1) % nx, (y0 + 1) % ny
    top = g[y0][:, x0] * (1 - fx) + g[y0][:, x1] * fx
    bottom = g[y1][:, x0] * (1 - fx) + g[y1][:, x1] * fx
    return top * (1 - fy)[:, None] + bottom * fy[:, None]


def fbm(w, h, n, seed, octaves=4):
    out, amp, total = 0, 1.0, 0
    for i in range(octaves):
        out = out + noise(w, h, max(1, n[0] * 2**i), max(1, n[1] * 2**i), seed + i) * amp
        total += amp
        amp *= 0.55
    return out / total


def mask(w, h, draw):
    """draws in white on black at full size, returns 0..1"""
    im = Image.new("L", (w, h), 0)
    draw(ImageDraw.Draw(im))
    return np.asarray(im, dtype=float) / 255


def blur(a, r):
    if r <= 0:
        return a
    im = Image.fromarray(a.astype(np.float32), mode="F")
    pad = int(r * 3) + 1
    big = np.pad(np.asarray(im), pad, mode="edge")
    # a float image has no gaussian in PIL, so three box passes by cumulative sums
    k = max(1, int(round(r)))
    for _ in range(3):
        for axis in (0, 1):
            c = np.cumsum(np.pad(big, [(k + 1, k) if i == axis else (0, 0) for i in range(2)], mode="edge"), axis=axis, dtype=float)
            hi = [slice(None)] * 2
            lo = [slice(None)] * 2
            hi[axis], lo[axis] = slice(2 * k + 1, None), slice(None, -(2 * k + 1))
            big = (c[tuple(hi)] - c[tuple(lo)]) / (2 * k + 1)
    return big[pad:-pad, pad:-pad]


def finish(grey, alpha, ss=SS):
    """down to size. Colour is averaged by coverage and carried on under the clear pixels, so no edge goes dark"""
    h, w = alpha.shape
    w2, h2 = w // ss, h // ss

    def down(a):
        return a.reshape(h2, ss, w2, ss).mean(axis=(1, 3))

    a = down(alpha)
    p = down(grey * alpha)
    colour = np.where(a > 1e-3, p / np.maximum(a, 1e-3), 0)
    known = a > 1e-3
    for r in (2, 6, 18, 60):
        if known.all():
            break
        wsum = blur(known.astype(float), r)
        spread = blur(np.where(known, colour, 0), r) / np.maximum(wsum, 1e-6)
        take = ~known & (wsum > 1e-4)
        colour = np.where(take, spread, colour)
        known = known | take
    colour = np.where(known, colour, grey.mean())
    g = np.round(np.clip(colour, 0, 1) * 255).astype(np.uint8)
    al = np.round(np.clip(a, 0, 1) * 255).astype(np.uint8)
    al[al < 3] = 0
    return Image.fromarray(np.dstack([g, g, g, al]), "RGBA")


def border(alpha, share=0.02):
    """nothing may touch the edge of a picture, or it shows as a straight line in the air"""
    h, w = alpha.shape
    x, y = grid(w, h)
    return alpha * smooth(1.0, 1.0 - share * 2, np.abs(x)) * smooth(1.0, 1.0 - share * 2, np.abs(y))


# ---------------------------------------------------------------- small things


def dust_scale():
    n = 256 * SS
    c = n / 2

    def shape(d):
        pts = [(0.0, 0.86), (-0.14, 0.58), (-0.44, 0.08), (-0.54, -0.34), (-0.5, -0.56), (-0.36, -0.64), (-0.24, -0.54),
               (-0.14, -0.7), (0.02, -0.76), (0.16, -0.66), (0.22, -0.54), (0.34, -0.65), (0.48, -0.56), (0.52, -0.34),
               (0.42, 0.1), (0.14, 0.6)]
        d.polygon([(c + x * c, c + y * c) for x, y in pts], fill=255)

    m = blur(mask(n, n, shape), 2 * SS)
    x, y = grid(n)
    ang = np.arctan2(x, 0.95 - y)
    ridges = 0.5 + 0.5 * np.cos(ang * 34 + fbm(n, n, (6, 6), 5) * 2)
    grey = 0.76 + 0.1 * ridges + 0.12 * (-y) + 0.22 * (fbm(n, n, (11, 11), 3) - 0.5)
    alpha = m * (0.88 + 0.12 * ridges) * (0.85 + 0.15 * fbm(n, n, (20, 20), 9))
    return finish(grey, border(alpha))


def spore():
    n = 256 * SS
    c = n / 2
    r = rng(11)
    hairs = [(i / 17 * TAU + r.uniform(-0.12, 0.12), r.uniform(0.55, 0.86), r.uniform(-0.25, 0.25)) for i in range(17)]

    def draw(d):
        for a, far, bend in hairs:
            pts = [(c + math.cos(a + bend * t) * far * t * c, c + math.sin(a + bend * t) * far * t * c)
                   for t in np.linspace(0.18, 1, 12)]
            d.line(pts, fill=190, width=int(2.2 * SS), joint="curve")
            x, y = pts[-1]
            k = 4.2 * SS
            d.ellipse([x - k, y - k, x + k, y + k], fill=255)

    lines = blur(mask(n, n, draw), SS)
    x, y = grid(n)
    d = np.hypot(x, y)
    core = smooth(0.27, 0.16, d)
    halo = np.exp(-((d / 0.33) ** 2)) * 0.55
    alpha = np.clip(np.maximum.reduce([core, halo, lines * 0.9]), 0, 1)
    grey = 0.82 + 0.18 * smooth(0.3, 0.0, np.hypot(x + 0.07, y + 0.07)) - 0.12 * core * fbm(n, n, (16, 16), 4)
    return finish(grey, border(alpha))


def leaf():
    """one leaf of the cut the approved card is made of: pointed oval, a light midrib. The card itself is a whole clump"""
    n = 256 * SS
    x, y = grid(n)
    t = np.clip((0.82 - y) / 1.66, 0, 1)
    half = 0.5 * np.sin(np.pi * t**0.85) ** 0.9 * (1 - 0.18 * t)
    bend = 0.06 * np.sin(np.pi * t)
    u = x - bend
    body = smooth(-0.012, 0.012, half - np.abs(u)) * ((y < 0.82) & (y > -0.84))
    rib = smooth(0.026, 0.008, np.abs(u)) * (t > 0.02)
    vein = smooth(0.8, 1.0, np.cos((y + np.abs(u) * 1.15) * 21)) * smooth(0.02, 0.08, np.abs(u))
    vein = vein * smooth(half * 0.92, half * 0.55, np.abs(u))
    grey = np.where(u < 0, 0.78, 0.64) + 0.2 * rib + 0.1 * vein + 0.08 * (fbm(n, n, (10, 10), 7) - 0.5)
    stem = smooth(0.03, 0.015, np.abs(x + (y - 0.82) * 0.25)) * ((y >= 0.8) & (y < 0.96))
    alpha = np.maximum(body, stem)
    return finish(np.where(alpha > body, 0.62, grey), border(alpha))


def ember():
    n = 256 * SS
    x, y = grid(n)
    a = np.arctan2(y, x)
    u, v = x * 0.8 + y * 0.6, y * 0.8 - x * 0.6
    d = np.hypot(u * 0.72, v * 1.45)
    ragged = 0.22 + 0.025 * np.sin(a * 3 + 1.3) + 0.16 * (fbm(n, n, (11, 11), 21) - 0.5)
    core = smooth(ragged + 0.05, ragged - 0.05, d)
    glow = np.exp(-((np.hypot(u * 0.9, v * 1.2) / 0.34) ** 2)) * 0.6
    alpha = np.clip(core + glow * (1 - core), 0, 1)
    grey = 0.7 + 0.3 * smooth(0.3, 0.0, d) - 0.18 * core * (fbm(n, n, (14, 14), 22) - 0.3)
    return finish(grey, border(alpha, 0.04))


def coin():
    """the Assayer's: a rim, a ring of beads and a balance"""
    n = 256 * SS
    c = n / 2
    x, y = grid(n)
    d = np.hypot(x, y)

    def emblem(dr):
        def p(a, b):
            return (c + a * c, c + b * c)

        w = int(0.055 * c)
        dr.line([p(0, -0.42), p(0, 0.36)], fill=255, width=w)
        dr.line([p(-0.4, -0.28), p(0.4, -0.28)], fill=255, width=w)
        for side in (-1, 1):
            dr.line([p(side * 0.4, -0.28), p(side * 0.52, 0.04)], fill=255, width=w // 2)
            dr.line([p(side * 0.4, -0.28), p(side * 0.28, 0.04)], fill=255, width=w // 2)
            dr.chord([p(side * 0.4 - 0.15, -0.1), p(side * 0.4 + 0.15, 0.18)], 0, 180, fill=255)
        dr.polygon([p(-0.2, 0.46), p(0.2, 0.46), p(0.08, 0.34), p(-0.08, 0.34)], fill=255)
        dr.ellipse([p(-0.07, -0.5), p(0.07, -0.36)], fill=255)
        for i in range(28):
            a = i / 28 * TAU
            k = 0.03
            dr.ellipse([p(math.cos(a) * 0.68 - k, math.sin(a) * 0.68 - k), p(math.cos(a) * 0.68 + k, math.sin(a) * 0.68 + k)],
                       fill=255)

    e = blur(mask(n, n, emblem), SS)
    lit = blur(np.roll(np.roll(e, 3 * SS, 0), 3 * SS, 1), SS)
    disc = smooth(0.95, 0.93, d)
    rim = smooth(0.76, 0.8, d)
    groove = smooth(0.035, 0.015, np.abs(d - 0.77))
    grey = 0.62 + 0.2 * rim - 0.2 * groove + 0.25 * e - 0.18 * np.clip(lit - e, 0, 1)
    grey = grey + 0.14 * (-x - y) * 0.5 + 0.1 * (fbm(n, n, (18, 18), 31) - 0.5)
    return finish(np.clip(grey, 0, 1), disc)


# ---------------------------------------------------------------- strips that repeat from left to right


def silk():
    w, h = 1024 * SS, 256 * SS
    x = (np.arange(w) + 0.5) / w
    y = (np.arange(h) + 0.5) / h
    yy = y[:, None]
    alpha = np.zeros((h, w))
    grey = np.full((h, w), 0.9)
    r = rng(41)
    for i, (at, wide, strength) in enumerate([(0.5, 0.022, 1.0), (0.36, 0.009, 0.7), (0.63, 0.01, 0.75), (0.44, 0.005, 0.5),
                                              (0.71, 0.005, 0.4)]):
        k1, k2 = r.integers(1, 4), r.integers(4, 9)
        line = at + 0.05 * np.sin(TAU * (k1 * x + r.random())) + 0.016 * np.sin(TAU * (k2 * x + r.random()))
        dist = np.abs(yy - line[None, :])
        core = np.exp(-((dist / (wide * 0.6)) ** 2))
        soft = np.exp(-((dist / (wide * 2.4)) ** 2)) * 0.28
        a = np.clip(core + soft, 0, 1) * strength
        grey = np.where(a > alpha, 0.85 + 0.15 * core, grey)
        alpha = np.maximum(alpha, a)
        if i < 3:
            for bx in r.random(5):
                dx = np.minimum(np.abs(x - bx), 1 - np.abs(x - bx)) * 4
                by = line[int(bx * w)]
                bead = np.exp(-((dx[None, :] ** 2 + (yy - by) ** 2) / (wide * 1.1) ** 2))
                alpha = np.maximum(alpha, bead * strength)
    return finish(grey, alpha * smooth(0.02, 0.12, y)[:, None] * smooth(0.98, 0.88, y)[:, None])


def chalk():
    w, h = 1024 * SS, 256 * SS
    y = ((np.arange(h) + 0.5) / h)[:, None]
    wander = fbm(w, h, (6, 2), 51) - 0.5
    ragged = fbm(w, h, (48, 12), 57) - 0.5
    d = np.abs(y - 0.5 - 0.05 * wander) + 0.11 * ragged
    body = smooth(0.27, 0.19, d)
    grain = noise(w, h, 170, 44, 61)
    fine = noise(w, h, 380, 96, 63)
    tooth = smooth(0.16, 0.66, grain * 0.6 + fine * 0.4)
    streak = fbm(w, h, (5, 46), 67)
    alpha = body * np.clip(tooth * (0.55 + 0.8 * streak), 0, 1)
    dust = smooth(0.82, 0.93, noise(w, h, 260, 64, 71)) * smooth(0.42, 0.25, d) * 0.6
    alpha = np.maximum(alpha, dust)
    grey = 0.8 + 0.2 * streak
    return finish(np.clip(grey, 0, 1), alpha * smooth(0.02, 0.1, y) * smooth(0.98, 0.9, y))


# ---------------------------------------------------------------- floor cracks


def crack_lines(seed, arms, reach):
    """segments in -1..1: (a, b, width share, distance of b along its way from the middle)"""
    r = rng(seed)
    out = []

    def walk(at, way, long, wide, gone, depth):
        steps = max(2, int(long / 0.085))
        for i in range(steps):
            way2 = way + r.uniform(-0.55, 0.55)
            step = long / steps * r.uniform(0.8, 1.2)
            to = (at[0] + math.cos(way2) * step, at[1] + math.sin(way2) * step)
            if math.hypot(*to) > reach:
                return
            gone += step
            share = wide * (1 - 0.85 * (i / steps))
            out.append((at, to, share, gone))
            if depth < 2 and r.random() < 0.3:
                walk(to, way2 + r.choice([-1, 1]) * r.uniform(0.6, 1.2), long * r.uniform(0.25, 0.45), share * 0.6, gone,
                     depth + 1)
            at = to

    start = r.uniform(0, TAU)
    for i in range(arms):
        way = start + i * TAU / arms + r.uniform(-0.3, 0.3)
        walk((math.cos(way) * 0.05, math.sin(way) * 0.05), way, reach * r.uniform(0.65, 1.0), 1.0, 0.05, 0)
    return out


def crack_picture(size, seed, arms, wide, upto=9.0, ss=SS):
    n = size * ss
    c = n / 2
    lines = crack_lines(seed, arms, 0.93)
    r = rng(seed + 100)

    def main(d):
        for a, b, share, gone in lines:
            if gone > upto:
                continue
            w = max(1, int(share * wide * c * min(1.0, 0.35 + (upto - gone) * 3)))
            d.line([(c + a[0] * c, c + a[1] * c), (c + b[0] * c, c + b[1] * c)], fill=255, width=w)
            d.ellipse([c + b[0] * c - w / 2, c + b[1] * c - w / 2, c + b[0] * c + w / 2, c + b[1] * c + w / 2], fill=255)

    def middle(d):
        pts = []
        for i in range(11):
            a = i / 11 * TAU
            k = wide * r.uniform(0.6, 2.2) * min(1.0, upto * 4)
            pts.append((c + math.cos(a) * k * c, c + math.sin(a) * k * c))
        d.polygon(pts, fill=255)
        # chips that broke off along the arms
        for a, b, share, gone in lines:
            if gone <= upto and r.random() < 0.2:
                px, py = b[0] + r.uniform(-0.05, 0.05), b[1] + r.uniform(-0.05, 0.05)
                k = wide * r.uniform(0.15, 0.5) * share
                d.polygon([(c + (px + math.cos(t) * k) * c, c + (py + math.sin(t) * k) * c)
                           for t in (r.uniform(0, 2), r.uniform(2, 4), r.uniform(4, 6))], fill=255)

    core = np.maximum(mask(n, n, main), mask(n, n, middle))
    core = blur(core, ss * 0.7)
    # the lip on the far side of a break from the light catches it: the break moved a little down and right
    off = max(1, int(n * 0.0055))
    lip = np.clip(np.roll(np.roll(core, off, 0), off, 1) - core, 0, 1)
    shade = blur(core, max(1, int(n * 0.012)))
    alpha = np.clip(core * 0.95 + lip * 0.9 + shade * (1 - core) * (1 - lip) * 0.45, 0, 1)
    grey = 0.1 + 0.1 * fbm(n, n, (24, 24), seed)
    grey = np.where(lip > 0.3, 1.0, grey)
    return finish(grey, border(alpha), ss)


def crack_small():
    return crack_picture(256, 81, 4, 0.085)


def crack_mid():
    return crack_picture(512, 83, 6, 0.06)


def crack_large():
    return crack_picture(1024, 87, 8, 0.048, ss=2)


def crack_open():
    """the large crack tearing outwards in sixteen steps; the last cell is the whole of it"""
    sheet = Image.new("RGBA", (1024, 1024), (255, 255, 255, 0))
    longest = max(g for *_, g in crack_lines(87, 8, 0.93))
    for i in range(16):
        upto = 9.0 if i == 15 else 0.06 + (longest * 1.02) * ((i + 1) / 16) ** 0.8
        sheet.paste(crack_picture(256, 87, 8, 0.048, upto), (i % 4 * 256, i // 4 * 256))
    return sheet


# ---------------------------------------------------------------- the slash


def slash():
    n = 512 * SS
    x, y = grid(n)
    d = np.hypot(x, y)
    a = np.arctan2(y, x)
    # from its thin tail to its heavy head, clockwise over the top
    start, sweep = math.radians(150), math.radians(215)
    t = ((a - start) % TAU) / sweep
    inside = t <= 1
    t = np.clip(t, 0, 1)
    wide = 0.3 * np.sin(np.pi * t**1.5 * 0.96) ** 0.8 + 0.004
    outer = 0.86 - 0.04 * (1 - t)
    v = (outer - d) / np.maximum(wide, 1e-3)  # 0 at the hard outer edge, 1 at the frayed inner one
    along = (np.clip(t, 0, 0.999) * 1024).astype(int)
    across = (np.clip(d, 0, 0.999) * 2048).astype(int) % 2048
    hairs = fbm(1024, 2048, (3, 150), 91, 3)[across, along]
    breaks = fbm(1024, 2048, (26, 60), 93, 3)[across, along]
    body = smooth(-0.04, 0.03, v) * smooth(1.05, 0.7, v)
    dry = np.clip((hairs - 0.5) * 3.6 + 1.25 - 1.7 * np.clip(v, 0, 1) * (1.15 - t) + (breaks - 0.5) * 1.6 * (1 - t), 0, 1)
    edge = smooth(0.16, 0.02, np.abs(v - 0.06))
    alpha = body * np.maximum(dry, edge * smooth(0.05, 0.35, t)) * inside * smooth(0.0, 0.18, t) * smooth(1.0, 0.95, t)
    grey = 0.68 + 0.32 * np.maximum(edge, smooth(0.5, 0.75, hairs))
    return finish(np.clip(grey, 0, 1), border(alpha))


# ---------------------------------------------------------------- flipbooks


def smoke_flip():
    """sixteen moments of one cloud: it swells, breaks up and thins. Lit from the upper left"""
    cell = 256
    n = cell * SS
    sheet = Image.new("RGBA", (cell * 4, cell * 4), (200, 200, 200, 0))
    r = rng(101)
    lobes = [(0.0, 0.0, 0.6)] + [(math.cos(a) * r.uniform(0.32, 0.5), math.sin(a) * r.uniform(0.26, 0.44), r.uniform(0.28, 0.42))
                                 for a in np.linspace(0, TAU, 8)[:-1]]
    x, y = grid(n)
    n1 = fbm(n, n, (7, 7), 103, 5)
    n2 = fbm(n, n, (5, 5), 107, 4)
    light = np.array([-0.55, -0.65, 0.52])
    light /= np.linalg.norm(light)
    for f in range(16):
        t = f / 15
        grow = 0.62 + 0.38 * smooth(0, 1, t**0.6)
        spread = 0.8 + 0.28 * t
        shift = int(n * 0.1 * t)
        a1, a2 = np.roll(n1, -shift, 0), np.roll(n2, shift, 1)
        wx = x + (a2 - 0.5) * 0.22
        wy = y + (a1 - 0.5) * 0.22 + 0.06 * t
        height = np.zeros((n, n))
        for lx, ly, lr in lobes:
            rr = lr * grow
            d2 = (wx - lx * spread) ** 2 + (wy - ly * spread) ** 2
            height = np.maximum(height, np.sqrt(np.clip(rr * rr - d2, 0, None)))
        height = height + (a1 - 0.5) * 0.16 * (height > 0)
        soft = blur(height, 3 * SS)
        gy, gx = np.gradient(soft)
        scale = n / 2 * 0.85
        nz = 1 / np.sqrt((gx * scale) ** 2 + (gy * scale) ** 2 + 1)
        lambert = np.clip((-gx * scale * light[0] - gy * scale * light[1] + light[2]) * nz, 0, 1)
        grey = 0.5 + 0.5 * lambert**0.8 + 0.06 * (a2 - 0.5)
        body = smooth(0.0, 0.34, blur(height, 5 * SS))
        erode = smooth(t * 0.46 - 0.12, t * 0.46 + 0.2, a2 * 0.55 + a1 * 0.45)
        alpha = body * erode * (1 - 0.8 * t**1.5) * (0.9 + 0.2 * (a1 - 0.5))
        alpha = alpha * smooth(0.99, 0.82, np.hypot(x, y))
        sheet.paste(finish(np.clip(grey, 0, 1), alpha), (f % 4 * cell, f // 4 * cell))
    return sheet


def splash_flip():
    """a crown of water thrown up from the middle of the floor line and falling back, seen from the side"""
    cell = 256
    n = cell * SS
    sheet = Image.new("RGBA", (cell * 4, cell * 4), (230, 230, 230, 0))
    r = rng(111)
    drops = [(r.uniform(-1, 1), r.uniform(0.55, 1.0), r.uniform(0.006, 0.02), r.uniform(0, 0.12)) for _ in range(110)]
    spikes = [(-0.95 + i * 0.19 + r.uniform(-0.05, 0.05), r.uniform(0.55, 1.0)) for i in range(11)]
    base = n * 0.82

    def px(a):
        return n / 2 + a * n / 2

    for f in range(16):
        t = (f + 0.6) / 16
        rise = math.sin(min(t / 0.62, 1) * math.pi) ** 0.8
        spread = 0.2 + 0.5 * t**0.55

        def crown(d):
            if t > 0.62:
                return
            for at, tall in spikes:
                x0 = px(at * spread)
                top = base - rise * tall * n * 0.34 * (1 - 0.35 * at * at)
                tip = px(at * spread * 1.3)
                half = n * 0.035 * (1 - t)
                d.polygon([(x0 - half, base), (tip - half * 0.2, top), (tip + half * 0.2, top), (x0 + half, base)], fill=255)
                k = half * 0.28 + SS
                d.ellipse([tip - k, top - k, tip + k, top + k], fill=255)
            d.ellipse([px(-spread), base - n * 0.04 * (1 - t), px(spread), base + n * 0.03], fill=255)

        def flying(d):
            for side, up, size, late in drops:
                s = t - late
                if s <= 0:
                    continue
                ax = side * (0.14 + 0.74 * s)
                h = up * (2.3 * s - 2.35 * s * s)
                if h < -0.02:
                    continue
                cx, cy = px(ax), base - h * n * 0.95
                k = size * n * (1 - 0.6 * t)
                vx, vy = side * 0.74 * n / 2, -up * (2.3 - 4.7 * s) * n * 0.95
                long = math.hypot(vx, vy) or 1
                tail = k * 5.0
                d.line([(cx - vx / long * tail, cy - vy / long * tail), (cx, cy)], fill=190, width=max(1, int(k * 1.3)))
                d.ellipse([cx - k, cy - k, cx + k, cy + k], fill=255)

        def rings(d):
            for late in (0.0, 0.22):
                s = t - late
                if s <= 0:
                    continue
                wide = 0.15 + 0.75 * s**0.6
                d.ellipse([px(-wide), base - wide * n * 0.07, px(wide), base + wide * n * 0.07], outline=int(230 * (1 - s)),
                          width=max(1, int(3.5 * SS * (1 - s))))

        sheetm = blur(mask(n, n, crown), SS)
        alpha = np.maximum.reduce([sheetm * (0.82 - 0.3 * t), blur(mask(n, n, flying), SS * 0.8), blur(mask(n, n, rings), SS)])
        inner = blur(sheetm, 4 * SS)
        grey = 1.0 - 0.3 * smooth(0.6, 1.0, inner)
        fade = 1 - smooth(0.7, 1.0, t) * 0.8
        sheet.paste(finish(grey, border(alpha * fade, 0.03)), (f % 4 * cell, f // 4 * cell))
    return sheet


# ---------------------------------------------------------------- thrown things, four of each so no two look alike


def four(draw):
    sheet = Image.new("RGBA", (512, 512), (200, 200, 200, 0))
    for i in range(4):
        sheet.paste(draw(i), (i % 2 * 256, i // 2 * 256))
    return sheet


def facets(seed, points, soft=1.0):
    """an angular solid: the outline cut into faces around an off-centre point, each lit by where it faces"""
    n = 256 * SS
    c = n / 2
    r = rng(seed)
    pts = [(c + x * c, c + y * c) for x, y in points]
    peak = (c + r.uniform(-0.15, 0.1) * c, c + r.uniform(-0.18, 0.05) * c)
    alpha = blur(mask(n, n, lambda d: d.polygon(pts, fill=255)), SS * soft)
    shade = Image.new("L", (n, n), 150)
    d = ImageDraw.Draw(shade)
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        way = math.atan2((a[1] + b[1]) / 2 - peak[1], (a[0] + b[0]) / 2 - peak[0])
        lit = 0.62 + 0.36 * math.cos(way + 2.3)
        d.polygon([a, b, peak], fill=int(lit * 255))
    grey = np.asarray(shade, dtype=float) / 255 + 0.16 * (fbm(n, n, (20, 20), seed) - 0.5)
    return finish(np.clip(grey, 0, 1), border(alpha))


def chip():
    def one(i):
        r = rng(200 + i)
        k = 6 + i % 2
        pts = []
        for j in range(k):
            a = j / k * TAU + r.uniform(-0.3, 0.3)
            far = r.uniform(0.42, 0.84)
            pts.append((math.cos(a) * far, math.sin(a) * far * (0.72 if i % 2 else 0.9)))
        return facets(210 + i, pts, 0.8)

    return four(one)


def splinter():
    def one(i):
        n = 256 * SS
        x, y = grid(n)
        r = rng(220 + i)
        lean, bend = r.uniform(-0.12, 0.12), r.uniform(-0.1, 0.1)
        u = x - y * lean - bend * np.sin((y + 1) * 1.6)
        t = np.clip((y + 0.86) / 1.72, 0, 1)
        jag = fbm(n, n, (3, 26), 230 + i) - 0.5
        half = (0.05 + 0.1 * r.uniform(0.6, 1.3) * np.sin(np.pi * t**r.uniform(0.6, 1.5))) * np.clip(1 - t**6, 0, 1)
        alpha = smooth(-0.015, 0.015, half - np.abs(u) + 0.07 * jag * (half > 0.03)) * (np.abs(y) < 0.86)
        grain = fbm(n, n, (40, 4), 240 + i)
        grey = np.where(u < 0, 0.82, 0.55) + 0.34 * (grain - 0.5)
        return finish(np.clip(grey, 0, 1), border(alpha))

    return four(one)


def bristle():
    def one(i):
        n = 256 * SS
        c = n / 2
        r = rng(250 + i)

        def hairs(d):
            for k in range(3):
                lean = (k - 1) * 0.22 + r.uniform(-0.08, 0.08)
                curl = r.uniform(-0.3, 0.3)
                pts = [(c + (lean * t + curl * t * t) * c, c + (0.8 - 1.55 * t) * c) for t in np.linspace(0, 1, 18)]
                for j in range(17):
                    d.line([pts[j], pts[j + 1]], fill=255, width=max(1, int((1 - j / 17) * 8 * SS)))

        alpha = blur(mask(n, n, hairs), SS * 0.7)
        grey = 0.7 + 0.3 * fbm(n, n, (30, 30), 260 + i)
        return finish(grey, border(alpha))

    return four(one)


def drop():
    n = 256 * SS
    x, y = grid(n)
    t = np.clip((y + 0.82) / 1.08, 0, 1)
    body = np.where(y < 0.26, 0.34 * t**1.6, np.sqrt(np.clip(0.34**2 - (y - 0.26) ** 2, 0, None)))
    alpha = smooth(-0.015, 0.015, body - np.abs(x)) * ((y > -0.82) & (y < 0.6))
    edge = smooth(0.0, 0.14, body - np.abs(x))
    spot = np.exp(-(((x + 0.12) / 0.07) ** 2 + ((y - 0.18) / 0.12) ** 2))
    grey = 0.9 - 0.28 * edge + 0.5 * spot
    return finish(np.clip(grey, 0, 1), border(alpha * (0.95 - 0.35 * edge + 0.35 * spot)))


def cloth():
    """a torn strip of bandage, sixteen moments of one wave running down it"""
    cell = 256
    n = cell * SS
    sheet = Image.new("RGBA", (cell * 4, cell * 4), (210, 210, 210, 0))
    x, y = grid(n)
    weave = 0.5 + 0.25 * np.sin(x * 150) + 0.25 * np.sin(y * 150)
    stain = fbm(n, n, (6, 9), 271)
    tear = fbm(n, n, (26, 26), 273) - 0.5
    for f in range(16):
        phase = f / 16 * TAU
        t = np.clip((y + 0.84) / 1.68, 0, 1)
        swing = 0.2 * t * np.sin(t * 5.2 - phase) + 0.05 * np.sin(t * 11 - phase * 2)
        twist = 0.62 + 0.38 * np.abs(np.cos(t * 3.4 - phase * 0.5))
        u = x - swing
        half = 0.13 * twist * (1 - 0.35 * t)
        ragged = half - np.abs(u) + 0.075 * tear
        alpha = smooth(-0.012, 0.012, ragged) * smooth(0.0, 0.02, 0.84 + 0.12 * tear - np.abs(y))
        slope = np.cos(t * 5.2 - phase)
        grey = 0.66 + 0.22 * slope + 0.1 * (weave - 0.5) + 0.22 * (stain - 0.5) - 0.12 * smooth(0.6, 1.0, np.abs(u) / half)
        sheet.paste(finish(np.clip(grey, 0, 1), border(alpha)), (f % 4 * cell, f // 4 * cell))
    return sheet


def dust_ring():
    """seen from above: a broken ring of dust, to run outwards along the floor"""
    n = 512 * SS
    x, y = grid(n)
    d = np.hypot(x, y)
    a = (np.arctan2(y, x) / TAU) % 1
    along = (a * 1023.99).astype(int)
    across = (np.clip(d, 0, 0.999) * 511).astype(int)
    puffs = fbm(1024, 512, (16, 9), 281, 4)[across, along]
    fine = fbm(n, n, (30, 30), 283)
    centre = 0.7 + 0.14 * (puffs - 0.5)
    wide = 0.07 + 0.2 * puffs
    band = np.exp(-(((d - centre) / wide) ** 2))
    tail = np.exp(-(((d - centre + 0.2) / 0.22) ** 2)) * 0.35
    alpha = np.clip((band + tail) * smooth(0.22, 0.75, puffs * 0.7 + fine * 0.3) * 1.15, 0, 1)
    grey = 0.62 + 0.38 * smooth(centre - 0.12, centre + 0.1, d) * fine + 0.12 * (fine - 0.5)
    return finish(np.clip(grey, 0, 1), alpha * smooth(0.99, 0.88, d))


PICTURES = {
    "chip_2x2": chip,
    "splinter_2x2": splinter,
    "bristle_2x2": bristle,
    "drop": drop,
    "cloth_4x4": cloth,
    "dust_ring": dust_ring,
    "dust_scale": dust_scale,
    "spore": spore,
    "leaf": leaf,
    "ember": ember,
    "coin": coin,
    "silk_strand": silk,
    "chalk_stroke": chalk,
    "crack_small": crack_small,
    "crack_mid": crack_mid,
    "crack_large": crack_large,
    "crack_open_4x4": crack_open,
    "slash_arc": slash,
    "smoke_puff_4x4": smoke_flip,
    "water_splash_4x4": splash_flip,
}


def sheet(made):
    tile, pad, label = 300, 10, 18
    cols = 2
    rows = math.ceil(len(made) / cols)
    out = Image.new("RGB", (cols * (tile * 2 + pad * 3), rows * (tile + label + pad) + pad), (120, 120, 120))
    d = ImageDraw.Draw(out)
    for i, (name, im) in enumerate(made.items()):
        x0 = i % cols * (tile * 2 + pad * 3) + pad
        y0 = i // cols * (tile + label + pad) + pad
        d.text((x0, y0 + 2), f"{name}  {im.width}x{im.height}", fill=(255, 255, 255))
        small = im.copy()
        small.thumbnail((tile, tile), Image.Resampling.LANCZOS)
        for j, back in enumerate([(28, 30, 36), (222, 216, 202)]):
            # tinted dark on the light side, as the code would over a pale floor
            shown = small
            if j == 1:
                g = small.getchannel("R")
                tinted = [g.point(lambda v, k=k: v * k // 255) for k in (92, 70, 52)]
                shown = Image.merge("RGBA", tinted + [small.getchannel("A")])
            card = Image.new("RGBA", (tile, tile), back + (255,))
            card.alpha_composite(shown, ((tile - small.width) // 2, (tile - small.height) // 2))
            out.paste(card.convert("RGB"), (x0 + j * (tile + pad), y0 + label))
    out.save(os.path.join(OUT, "_sheet.jpg"), quality=90)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    made = {}
    for name, draw in PICTURES.items():
        made[name] = draw()
        made[name].save(os.path.join(OUT, f"fx_{name}.png"), optimize=True)
        print(name, made[name].size)
    sheet(made)
    # which way a beam lays its picture is not settled: the turned ones are there if a strand runs across
    for name in ("silk_strand", "chalk_stroke"):
        made[name].transpose(Image.Transpose.ROTATE_90).save(os.path.join(OUT, f"fx_{name}_v.png"), optimize=True)
