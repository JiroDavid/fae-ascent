"""Three black and white layout sketches for the Warden's post (plan above, view from the approach below).
/mnt/e/tools/fae-py/bin/python3 art/warden_sketch.py"""

import math
import os

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
W, S = 640, 3.4


def plan(d, ox, title):
    d.text((ox + 16, 12), title, fill=0)
    return lambda x, y: (ox + W / 2 + x * S, 260 - y * S)


def oval(d, at, a, b, **kw):
    d.ellipse([at(-a, b), at(a, -b)], **kw)


def roots(d, at, cx, cy, n, start, end):
    for k in range(n):
        a = start + (end - start) * k / (n - 1)
        pts = [at(cx + math.cos(a + 0.12 * math.sin(i * 1.7 + k)) * (70 - i * 4), cy + math.sin(a + 0.12 * math.sin(i * 1.7 + k)) * (66 - i * 4)) for i in range(6)]
        d.line(pts, fill=60, width=5)


def trees(d, at, spots):
    for x, y, r in spots:
        oval_at = [at(x - r, y + r), at(x + r, y - r)]
        d.ellipse(oval_at, outline=90, width=2)


def view(d, ox, shapes):
    base = 760
    d.line([(ox + 20, base), (ox + W - 20, base)], fill=120, width=2)
    for kind, args, fill in shapes:
        if kind == "poly":
            d.polygon([(ox + x, base - y) for x, y in args], fill=fill, outline=0)
        elif kind == "line":
            d.line([(ox + x, base - y) for x, y in args], fill=fill, width=4)
    d.rectangle([ox + 312, base - 52, ox + 320, base - 34], fill=30)


im = Image.new("L", (W * 3, 800), 235)
d = ImageDraw.Draw(im)

# A: sunken court, stair down from a ledge, beacon tower off centre, redroot one side
at = plan(d, 0, "A  walled court, stair down from a ledge, beacon tower back right, redroot east  (PICKED)")
oval(d, at, 52, 48, fill=200, outline=0, width=6)
oval(d, at, 20, 18, outline=150, width=2)
d.rectangle([at(-6, -50), at(6, -88)], fill=170, outline=0)
d.rectangle([at(-11, -84), at(11, -98)], fill=150, outline=0)
for x in (-9, 9):
    d.rectangle([at(x - 2, -47), at(x + 2, -52)], fill=40)
oval(d, lambda x, y: at(x + 26, y + 58), 9, 9, fill=90, outline=0, width=3)
d.rectangle([at(-3, 49), at(3, 45)], fill=60)
for k in range(10):
    a = k / 10 * math.tau + 0.95
    oval(d, lambda x, y, a=a: at(x + 54 * math.cos(a), y + 50 * math.sin(a)), 1.5, 1.5, fill=20)
roots(d, at, 0, 0, 7, -0.75, 0.75)
trees(d, at, [(-72, 20, 8), (-70, -18, 7), (-60, 52, 9), (-30, 70, 8), (68, -40, 6), (-44, -62, 6)])
view(d, 0, [("poly", [(60, 0), (60, 46), (580, 46), (580, 0)], 180), ("poly", [(410, 46), (420, 330), (470, 330), (482, 46)], 130),
            ("poly", [(408, 330), (445, 372), (484, 330)], 90), ("poly", [(428, 290), (428, 140), (446, 160), (462, 140), (462, 290)], 70),
            ("poly", [(150, 0), (150, 170), (172, 186), (186, 170), (186, 0)], 100), ("poly", [(454, 0), (454, 120), (490, 106), (490, 0)], 100),
            ("line", [(168, 186), (230, 226), (290, 214)], 60), ("line", [(590, 46), (530, 90), (500, 60), (478, 150), (455, 120)], 50)])

# B: round drum on a causeway, the tree of the post in the middle back
at = plan(d, W, "B  round drum, bridge approach, a great dead tree behind him")
oval(d, at, 48, 48, fill=200, outline=0, width=6)
d.rectangle([at(-5, -48), at(5, -90)], fill=170, outline=0)
oval(d, lambda x, y: at(x, y + 60), 11, 11, fill=80)
roots(d, at, 0, 0, 7, 2.4, 3.9)
for k in range(8):
    a = k / 8 * math.tau
    oval(d, lambda x, y, a=a: at(x + 49 * math.cos(a), y + 49 * math.sin(a)), 3, 3, fill=40)
view(d, W, [("poly", [(100, 0), (100, 40), (540, 40), (540, 0)], 180), ("poly", [(290, 40), (300, 200), (260, 290), (310, 240), (320, 340), (335, 240), (390, 300), (342, 200), (350, 40)], 110)])

# C: long hall court between two ruined walls, gatehouse
at = plan(d, W * 2, "C  long court between ruined walls, gatehouse, stone seat at the end")
d.rounded_rectangle([at(-42, 54), at(42, -54)], radius=90, fill=200, outline=0, width=6)
for y in range(-36, 50, 21):
    for x in (-42, 42):
        d.rectangle([at(x - 3, y + 3), at(x + 3, y - 3)], fill=70)
d.rectangle([at(-16, -54), at(16, -66)], fill=110, outline=0)
d.rectangle([at(-10, 62), at(10, 54)], fill=80)
roots(d, at, 0, 0, 6, -0.5, 0.5)
view(d, W * 2, [("poly", [(60, 0), (60, 150), (200, 110), (200, 30), (440, 30), (440, 130), (580, 160), (580, 0)], 160),
                ("poly", [(270, 30), (280, 150), (320, 180), (360, 150), (370, 30)], 100)])
im.save(os.path.join(HERE, "out", "review", "warden", "sketches.png"))
