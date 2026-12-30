"""The Warden's post: three texture sets, tiling in U (floor and stone in both). Run with numpy and Pillow:
/mnt/e/tools/fae-py/bin/python3 art/warden_tex.py
Writes art/out/warden/tex/warden_<set>_{color,normal,rough}.png (gear also _metal). All painted here, no outside files."""

import os

import numpy as np
from PIL import Image

from redroot_tex import N, blur, cells, mix, noise, normal_from, rgb, ss, warp

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "warden", "tex")


def save(name, a):
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, name + ".png"))


def finish(name, colour, height, rough, strength, metal=None):
    cav = np.clip((height - blur(height, 7)) / 6, -1, 1)
    save(f"warden_{name}_color", colour * (1 + 0.3 * cav)[..., None])
    save(f"warden_{name}_normal", normal_from(height, strength))
    save(f"warden_{name}_rough", rough)
    if metal is not None:
        save(f"warden_{name}_metal", metal)
    print("set", name)


def floor():
    """the face of one weathered slab, 14 studs to a tile. The slabs and their joints are geometry, this is only stone:
    mottle, grit, pits and hairline cracks. A second roughness for the middle that has been paced smooth"""
    rng = np.random.default_rng(5)
    dx, dy = noise(rng, 26) * 9, noise(rng, 26) * 9
    mottle, patch, grit = noise(rng, 34), noise(rng, 110), noise(rng, 1.6)
    colour = mix(rgb(158, 152, 140), rgb(178, 168, 146), ss(-1.2, 1.4, patch))
    colour = colour * (1 + 0.07 * mottle + 0.05 * grit)[..., None]
    pit = ss(1.6, 2.6, noise(rng, 3))
    colour = mix(colour, rgb(104, 98, 86), pit * 0.6)
    crack = np.exp(-(warp(noise(rng, 55), dx * 2, dy * 2) / 0.03) ** 2) * ss(0.8, 1.7, noise(rng, 70))
    colour = mix(colour, rgb(98, 92, 80), crack * 0.8)
    moss = ss(1.6, 2.6, noise(rng, 34)) * ss(-0.5, 1.5, noise(rng, 4))
    colour = mix(colour, rgb(104, 116, 86), moss * 0.55)
    height = mottle * 1.5 + noise(rng, 6) * 0.7 + grit * 0.35 - pit * 2 - crack * 2.5 + moss
    rough = np.clip(0.76 + 0.06 * noise(rng, 40) + 0.1 * moss, 0.55, 0.95)
    finish("floor", colour, blur(height, 0.7), rough, 0.8)
    save("warden_floor_rough_worn", np.clip(0.5 + 0.08 * noise(rng, 50) + 0.06 * pit, 0.35, 0.7))


def stone():
    """coursed ashlar, 12 studs to a tile, 8 courses: weathered faces, rounded arrises, moss and runs of damp"""
    rng = np.random.default_rng(9)
    rows = 8
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    x = x + noise(rng, 8) * 2.5
    y = y + noise(rng, 8) * 2.5
    rh = N / rows
    row = (y // rh).astype(int) % rows
    edge = np.minimum(y % rh, rh - y % rh)
    tone = np.zeros((N, N), np.float32)
    for k in range(rows):
        widths = rng.uniform(0.7, 1.5, 5)
        cuts = (np.cumsum(widths) / widths.sum() * N + rng.uniform(0, N)) % N
        d = np.min([np.minimum(np.abs(x % N - c), N - np.abs(x % N - c)) for c in cuts], axis=0)
        which = np.searchsorted(np.sort(cuts), x % N) % 5
        here = row == k
        edge = np.where(here, np.minimum(edge, d), edge)
        tone = np.where(here, rng.uniform(-1, 1, 5)[which], tone)
    joint = 1 - ss(2.0, 6.0, edge)
    mottle, grit = noise(rng, 24), noise(rng, 1.6)
    colour = mix(rgb(142, 138, 126), rgb(168, 158, 136), ss(-1, 1, tone + noise(rng, 90) * 0.5))
    colour = colour * (1 + 0.08 * tone + 0.09 * mottle + 0.07 * grit)[..., None]
    colour = mix(colour, rgb(98, 94, 82), ss(0.3, 1.8, noise(rng, 12, 110)) * 0.5)
    colour = mix(colour, rgb(64, 58, 48), joint)
    moss = ss(0.9, 2.0, noise(rng, 40) + joint * 1.4 + noise(rng, 5) * 0.35)
    colour = mix(colour, rgb(80, 102, 74), moss * 0.85)
    height = ss(2.0, 16.0, edge) * 6 + tone * 0.9 + mottle * 1.5 + noise(rng, 5) * 0.8 + grit * 0.4 + moss * 2
    rough = np.clip(0.8 + 0.06 * noise(rng, 30) + 0.1 * moss, 0.5, 0.95)
    finish("stone", colour, blur(height, 0.7), rough, 0.9)


STRIPS = (("bronze", 0.22), ("iron", 0.14), ("cloth", 0.40), ("timber", 0.24))


def gear():
    rng = np.random.default_rng(13)
    out = {k: [] for k in ("colour", "height", "rough", "metal")}
    y = 0
    for i, (name, share) in enumerate(STRIPS):
        h = N - y if i == len(STRIPS) - 1 else int(N * share)
        y += h
        shape = (h, N)
        sn = lambda sx, sy: noise(rng, sx, sy, shape=shape)
        metal = np.zeros(shape, np.float32)
        if name == "bronze":
            brush, blot = sn(60, 1.2), sn(26, 22)
            colour = mix(rgb(120, 88, 48), rgb(185, 138, 62), ss(-1.2, 1.4, sn(80, 30)))
            patina = ss(0.5, 1.6, blot + sn(4, 4) * 0.4)
            colour = mix(colour, rgb(94, 127, 114), patina * 0.85)
            colour = colour * (1 + 0.06 * brush)[..., None]
            height = brush * 0.2 + sn(9, 9) * 0.8 + patina * 0.6
            rough = 0.42 + 0.3 * patina + 0.05 * brush
            metal = 1.0 - 0.75 * patina
        elif name == "iron":
            colour = mix(rgb(50, 48, 46), rgb(80, 76, 72), ss(-1.3, 1.3, sn(30, 14)))
            colour = mix(colour, rgb(92, 66, 46), ss(1.0, 2.2, sn(20, 12)) * 0.5)
            height = sn(5, 5) * 1.3
            rough = 0.55 + 0.08 * sn(20, 20)
            metal = np.full(shape, 0.8, np.float32)
        elif name == "cloth":
            warpth, weft = sn(1.2, 14), sn(14, 1.2)
            fold = sn(34, 200)
            colour = mix(rgb(60, 86, 76), rgb(100, 134, 118), ss(-1.6, 1.6, sn(70, 60)))
            colour = colour * (1 + 0.07 * warpth + 0.07 * weft + 0.1 * fold)[..., None]
            colour = mix(colour, rgb(84, 70, 52), ss(0.8, 2.2, sn(40, 60)) * 0.6)
            v = np.linspace(0, 1, h)[:, None] * np.ones((1, N))
            border = ((np.abs(v - 0.09) < 0.03) | (np.abs(v - 0.91) < 0.03)).astype(np.float32)
            colour = mix(colour, rgb(160, 122, 62) * (1 + 0.1 * sn(4, 4))[..., None], border * ss(-1.8, -0.4, sn(12, 8)))
            height = warpth * 0.5 + weft * 0.5 + fold * 1.2 + border
            rough = 0.88 + 0.04 * sn(20, 20)
        else:
            fib = sn(110, 2.4)
            colour = mix(rgb(70, 50, 34), rgb(112, 84, 54), ss(-1.2, 1.2, fib))
            split = np.exp(-(sn(80, 4) / 0.16) ** 2)
            colour = mix(colour, rgb(36, 26, 18), split * 0.85)
            colour = mix(colour, rgb(122, 112, 96), ss(0.8, 2.2, sn(50, 14)) * 0.5)
            height = fib * 2 - split * 3
            rough = 0.8 + 0.05 * sn(20, 6)
        out["colour"].append(colour)
        out["height"].append(height)
        out["rough"].append(rough * np.ones(shape, np.float32))
        out["metal"].append(metal)
    a = {k: np.concatenate(v).astype(np.float32) for k, v in out.items()}
    finish("gear", a["colour"], a["height"], a["rough"], 0.7, a["metal"])


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    floor()
    stone()
    gear()
