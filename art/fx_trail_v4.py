"""Brush strokes for the blade ribbon (BladeTrail.luau) and the cuts: soft at both sides with fine hairs, the same all
along, so pieces of a ribbon join without a seam. Run with any Python that has PIL:  python3 art/fx_trail_v4.py"""
import math
import os
import random

from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "fx4")
W = 256
random.seed(5)
hairs = [(random.random(), random.uniform(0.006, 0.03), random.uniform(-0.5, 0.45)) for _ in range(26)]


def alpha(v):
    side = max(0.0, 1 - abs(v * 2 - 1))
    soft = side * side * (3 - 2 * side)
    hair = sum(a * math.exp(-(((v - at) / wide) ** 2)) for at, wide, a in hairs)
    return max(0.0, min(1.0, soft * (0.82 + hair)))


img = Image.new("RGBA", (W, W))
for y in range(W):
    a = round(255 * alpha((y + 0.5) / W))
    for x in range(W):
        img.putpixel((x, y), (255, 255, 255, a))
img.save(os.path.join(OUT, "fx4_brush_h.png"))
img.transpose(Image.Transpose.ROTATE_90).save(os.path.join(OUT, "fx4_brush_v.png"))
