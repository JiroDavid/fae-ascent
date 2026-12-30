"""Leaf cards for the Warden's post and the Redroot forest: a ragged spray of leaves on forked twigs, the stem at the
bottom middle, painted in its own colour (no engine tint needed). Two pictures, dark olive and autumn gold.
/mnt/e/tools/fae-py/bin/python3 art/warden_leaf_tex.py"""

import math
import os
import random

from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "warden", "tex")
S = 1024
SETS = {
    "olive": ((46, 58, 26), (66, 78, 32), (84, 92, 36), (102, 102, 40), (58, 66, 30)),
    "gold": ((150, 104, 30), (176, 128, 36), (194, 150, 48), (148, 78, 30), (122, 108, 34)),
}
WOOD = (62, 46, 32)


def leaf(d, at, angle, length, colour):
    c, s = math.cos(angle), math.sin(angle)

    def p(u, v):
        return (at[0] + c * u - s * v, at[1] + s * u + c * v)

    half = [(t * length, math.sin(math.pi * t ** 0.8) * length * 0.26) for t in (0, 0.18, 0.4, 0.62, 0.82, 1.0)]
    d.polygon([p(u, v) for u, v in half] + [p(u, -v) for u, v in half[-2:0:-1]], fill=(*colour, 255))
    d.polygon([p(u, v) for u, v in half] + [p(length * 0.5, 0)], fill=(*[int(k * 0.82) for k in colour], 255))
    d.line([p(0, 0), p(length * 0.85, 0)], fill=(*[min(255, int(k * 1.14)) for k in colour], 255), width=2)


def spray(colours, seed):
    r = random.Random(seed)
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    root = (S / 2, S - 8)
    twigs = []

    def twig(start, angle, length, width, depth):
        end = (start[0] + math.cos(angle) * length, start[1] + math.sin(angle) * length)
        mid = ((start[0] + end[0]) / 2 + r.uniform(-24, 24), (start[1] + end[1]) / 2 + r.uniform(-24, 24))
        twigs.append((start, mid, end, width))
        if depth:
            for t, side in ((0.5, -1), (0.62, 1), (1.0, r.choice((-0.3, 0.3)))):
                a = (start[0] + (end[0] - start[0]) * t, start[1] + (end[1] - start[1]) * t)
                twig(a, angle + side * r.uniform(0.45, 0.9), length * r.uniform(0.5, 0.75), max(3, width * 0.55), depth - 1)

    # uneven fan: one long arm, two short, so the outline is never round
    for angle, length in ((-math.pi / 2 - 0.12, 470), (-math.pi / 2 - 0.95, 340), (-math.pi / 2 + 0.8, 300)):
        twig(root, angle, length, 18, 2)
    leaves = []
    for start, mid, end, width in twigs:
        if width > 12:
            continue
        for k in range(r.randint(32, 37)):
            t = r.uniform(0.1, 1.08)
            a = (start[0] + (end[0] - start[0]) * t, start[1] + (end[1] - start[1]) * t)
            heading = math.atan2(end[1] - start[1], end[0] - start[0])
            a = (a[0] + r.uniform(-26, 26), a[1] + r.uniform(-26, 26))
            leaves.append((a, heading + r.choice((-1, 1)) * r.uniform(0.3, 1.3), r.uniform(40, 65)))
    for start, mid, end, width in twigs:
        d.line([start, mid, end], fill=(*WOOD, 255), width=int(width), joint="curve")
    r.shuffle(leaves)
    for i, (at, angle, length) in enumerate(leaves):
        colour = r.choice(colours)
        shade = 0.72 + 0.34 * i / len(leaves)
        leaf(d, at, angle, length, tuple(min(255, int(k * shade)) for k in colour))
    # colour under the transparent part, or the edges would ring pale in the engine
    flat = Image.new("RGBA", (S, S), (*colours[1], 0))
    flat.alpha_composite(im)
    flat.putalpha(im.getchannel("A"))
    rgb = Image.new("RGB", (S, S), colours[1])
    rgb.paste(im, (0, 0), im)
    out = Image.merge("RGBA", (*rgb.split(), im.getchannel("A")))
    # channel by channel: resizing RGBA as one blacks the clear pixels, and the engine's mips drag that into the leaf edges
    return Image.merge("RGBA", [c.resize((512, 512), Image.LANCZOS) for c in out.split()])


os.makedirs(OUT, exist_ok=True)
for name, colours in SETS.items():
    spray(colours, 11 if name == "olive" else 23).save(os.path.join(OUT, f"warden_leaf_{name}.png"))
    print("leaf", name)
# the engine needs a roughness map, or a card seen edge on mirrors the pale sky
Image.new("RGB", (64, 64), (255, 255, 255)).save(os.path.join(OUT, "warden_leaf_rough.png"))
