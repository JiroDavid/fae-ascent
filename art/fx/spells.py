# the pictures of the spell effects, white and grey on alpha, to be tinted by the game:
#   fx_splat_ground.png     512  a ragged splash on the floor, with thrown drops (no round edge)
#   fx_wisp_flame_4x4.png  1024  a torn tongue of smoke that rises and comes apart, 16 frames
#   fx_shadow_pool.png      512  a ragged blot with runs, for what lies under Aurel
# run from the project root: /mnt/e/tools/fae-py/bin/python art/fx/spells.py
import os
import numpy as np
from PIL import Image

OUT = "art/out/fx"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)


def noise(n, cells, seed):
    r = np.random.default_rng(seed)
    small = Image.fromarray((r.random((cells, cells)) * 255).astype("uint8"))
    return np.asarray(small.resize((n, n), Image.BICUBIC), dtype=float) / 255


def fbm(n, seed, base=4):
    return (noise(n, base, seed) * 0.55 + noise(n, base * 2, seed + 1) * 0.3 + noise(n, base * 4, seed + 2) * 0.15)


def save(name, grey, alpha):
    g = (np.clip(grey, 0, 1) * 255).astype("uint8")
    a = (np.clip(alpha, 0, 1) * 255).astype("uint8")
    im = Image.fromarray(np.dstack([g, g, g, a]), "RGBA")
    im.save(f"{OUT}/fx_{name}.png")
    return im


def grid(n):
    y, x = np.mgrid[0:n, 0:n] / n * 2 - 1
    return x, y


def splat(n=512):
    x, y = grid(n)
    wx = x + (fbm(n, 11) - 0.5) * 0.5
    wy = y + (fbm(n, 21) - 0.5) * 0.5
    r = np.hypot(wx, wy)
    ang = np.arctan2(wy, wx)
    edge = 0.38 + 0.2 * np.clip(np.sin(ang * 7 + 1.3) * np.sin(ang * 3 + 0.4), 0, 1) + (fbm(n, 31, 8) - 0.5) * 0.3
    a = np.clip((edge - r) * 14, 0, 1)
    for _ in range(46):
        t, d = rng.random() * 6.283, 0.5 + rng.random() * 0.4
        cx, cy, s = np.cos(t) * d, np.sin(t) * d, 0.012 + rng.random() * 0.045
        ux = (wx - cx) * np.cos(t) + (wy - cy) * np.sin(t)
        uy = -(wx - cx) * np.sin(t) + (wy - cy) * np.cos(t)
        a = np.maximum(a, np.clip((1 - np.hypot(ux / 2.2, uy) / s) * 3, 0, 1))
    grey = 0.62 + 0.38 * fbm(n, 41, 12)
    return save("splat_ground", grey, a * (0.75 + 0.25 * fbm(n, 51, 6)))


def wisp(k, n=256):
    t = k / 15
    x, y = grid(n)
    sway = 0.22 * np.sin(y * 3.1 + t * 5) * (1 - (y + 1) / 2)
    X = x - sway + (fbm(n, 61) - 0.5) * (0.3 + 0.5 * t)
    Y = y + t * 0.25 + (fbm(n, 71) - 0.5) * 0.35
    h = np.clip((0.82 - Y) / 1.6, 0, 1)
    wide = 0.6 * np.sin(np.pi * np.clip(h * 0.85 + 0.05, 0, 1)) * (1 - h * 0.55)
    body = np.clip((wide - np.abs(X)) * 6, 0, 1) * ((Y > -0.78) & (Y < 0.82))
    roll = np.roll(fbm(n, 81, 6), -int(t * n * 0.6), axis=0)
    holes = np.clip((roll - (0.18 + 0.45 * t)) * 5, 0, 1)
    a = body * holes * (1 - 0.35 * t)
    grey = 0.55 + 0.45 * np.clip(1 - np.abs(X) / (wide + 1e-3), 0, 1)
    g = (np.clip(grey, 0, 1) * 255).astype("uint8")
    return Image.fromarray(np.dstack([g, g, g, (np.clip(a, 0, 1) * 255).astype("uint8")]), "RGBA")


def pool(n=512):
    x, y = grid(n)
    wx = x + (fbm(n, 91) - 0.5) * 0.7
    wy = y + (fbm(n, 101) - 0.5) * 0.7
    r = np.hypot(wx, wy)
    ang = np.arctan2(wy, wx)
    runs = np.clip(np.sin(ang * 5 + 2) * np.sin(ang * 11), 0, 1) * 0.28
    edge = 0.45 + runs + (fbm(n, 111, 9) - 0.5) * 0.35
    a = np.clip((edge - r) * 4, 0, 1) * (0.55 + 0.45 * fbm(n, 121, 7))
    return save("shadow_pool", 0.5 + 0.5 * fbm(n, 131, 10), a)


splat()
pool()
sheet = Image.new("RGBA", (1024, 1024), (200, 200, 200, 0))
for i in range(16):
    sheet.paste(wisp(i), (i % 4 * 256, i // 4 * 256))
sheet.save(f"{OUT}/fx_wisp_flame_4x4.png")
show = Image.new("RGBA", (1536, 512), (60, 70, 90, 255))
for i, name in enumerate(["splat_ground", "shadow_pool", "wisp_flame_4x4"]):
    show.alpha_composite(Image.open(f"{OUT}/fx_{name}.png").resize((512, 512)), (i * 512, 0))
os.makedirs("art/out/work/spells", exist_ok=True)
show.convert("RGB").save("art/out/work/spells/pictures.jpg")
