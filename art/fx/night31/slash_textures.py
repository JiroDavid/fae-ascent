"""Two textures for SlashFx and BladeTrail, white so the beam colour tints them. u runs along the beam (left to right),
v across it. Run:  /mnt/e/tools/fae-py/bin/python3 -B art/fx/night31/slash_textures.py"""
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 512, 128
rng = np.random.default_rng(31)
u = (np.arange(W) + 0.5) / W
v = (np.arange(H) + 0.5) / H


def save(name, a):
    rgba = np.full((H, W, 4), 255, np.uint8)
    rgba[..., 3] = (np.clip(a, 0, 1) * 255).round().astype(np.uint8)
    Image.fromarray(rgba, "RGBA").save(os.path.join(HERE, name))


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


# broken hairs: each a thin line across part of the length, sharp at its head, frayed at its tail
torn = np.zeros((H, W))
for _ in range(70):
    at, wide = rng.uniform(0.08, 0.92), rng.uniform(0.008, 0.035)
    start, long = rng.uniform(0, 1), rng.uniform(0.12, 0.55)
    x = ((u - start) % 1) / long
    along = np.where(x < 1, smooth(x * 3) * smooth((1 - x) * 8), 0)
    across = np.exp(-(((v - at) / wide) ** 2))
    torn = np.maximum(torn, np.outer(across, along) * rng.uniform(0.55, 1))
edge = smooth(v / 0.12) * smooth((1 - v) / 0.12)
save("slash_torn.png", torn * edge[:, None])

# one streak: a needle, pointed at both ends, hottest near its head
half = 0.42 * np.sin(np.pi * u**1.4) ** 0.8
away = np.abs(v[:, None] - 0.5)
line = smooth((half[None, :] - away) / (half[None, :] * 0.7 + 1e-4))
save("speed_line.png", line * (0.35 + 0.65 * smooth(u * 1.4))[None, :])

sheet = Image.new("RGB", (W, H * 2 + 8), (24, 20, 30))
for i, name in enumerate(["slash_torn.png", "speed_line.png"]):
    im = Image.open(os.path.join(HERE, name))
    sheet.paste(im, (0, i * (H + 8)), im)
os.makedirs(os.path.join(HERE, "../../out/work/night31/slashfx"), exist_ok=True)
sheet.save(os.path.join(HERE, "../../out/work/night31/slashfx/textures.png"))
