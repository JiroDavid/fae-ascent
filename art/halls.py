"""Enterable hall shells (48 x 40, walls 20 high, door to -Y) and furniture. Origins at floor centre."""
import math
import random

import bpy
from mathutils import Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
ns = {"__name__": "house", "P": {"floors": 2}}
exec(open(ART + r"\house.py").read(), ns)
Group, hexc = ns["Group"], ns["hexc"]
TIMBER, TIMBER_DARK, METAL, DOOR, GLOW = ns["TIMBER"], ns["TIMBER_DARK"], ns["METAL"], ns["DOOR"], ns["GLOW"]
STONE, LEAF, FLOWER = ns["STONE"], ns["LEAF"], ns["FLOWER"]
rng = random.Random(31)

W, D, H, T = 48.0, 40.0, 20.0, 1.6
PLASTER = hexc("F6E6C8")
INNER = hexc("EBD7B4")
PLANK = [hexc(c) for c in ("A86B42", "B5784B", "9C623C", "AD7046")]
PAPER = hexc("F4E7C6")
GOLD = hexc("E8B64A")
RED = hexc("B4503F")
CLOTH = hexc("3F6FB0")
ROOFS = {
    "HallRoof": ("3D72B8", "4683C4", "3565A6", "5292CC"),
    "HallRoofR": ("B4503F", "C65D48", "A04436", "D06E52"),
    "HallRoofG": ("4F8A5B", "5C9A66", "437A50", "68A86E"),
}


def use(body, glow):
    """house.py's window() draws into its own globals, so point them at this asset."""
    ns["body"], ns["glow"] = body, glow


def tube(g, z0, z1, r0, r1, colour, n=10, cx=0.0, cy=0.0):
    verts = [(cx + math.cos(2 * math.pi * i / n) * r, cy + math.sin(2 * math.pi * i / n) * r, z) for z, r in ((z0, r0), (z1, r1)) for i in range(n)]
    faces = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    faces += [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    g.add(verts, faces, colour)


# -- walls -------------------------------------------------------------------
def wall_dress(body, along, face, out, half, skip=None):
    """Footing or wainscot, rails and posts on one face of a wall. along(u, face_offset, z) -> point."""
    outside = out > 0
    u = -half
    while u < half - 0.01:
        step = rng.uniform(2.2, 3.4) if outside else 2.0
        a, b = u, min(u + step, half)
        u = b
        mid = (a + b) / 2
        if skip and abs(mid) < skip + (b - a) / 2:
            continue
        if outside:
            for z, h in ((0.0, 1.7), (1.7, 1.5)):
                body.box(along(mid, face + 0.2, z + h / 2), along.size(b - a - 0.12, 0.7, h - 0.1), rng.choice(STONE), bevel=0.18)
        else:
            body.box(along(mid, face - 0.1, 2.6), along.size(b - a - 0.1, 0.35, 3.0), rng.choice(PLANK), bevel=0.06)
    shift = face + (0.12 if outside else -0.12)
    for z in (3.6 if outside else 4.3, 11.0, H - 0.4):
        for a, b in ((-half, -skip), (skip, half)) if skip and z < 12 else ((-half, half),):
            body.box(along((a + b) / 2, shift, z), along.size(b - a, 0.5, 0.75), TIMBER, bevel=0.1)
    posts = [-half + 0.5, -half / 3 * 2, -half / 3, 0, half / 3, half / 3 * 2, half - 0.5]
    for u in posts:
        if skip and abs(u) < skip + 1:
            continue
        body.box(along(u, shift, H / 2), along.size(0.8, 0.55, H), TIMBER, bevel=0.1)


class Along:
    def __init__(self, axis, sign):
        self.axis, self.sign = axis, sign

    def __call__(self, u, face, z):
        return (u, self.sign * face, z) if self.axis == "x" else (self.sign * face, u, z)

    def size(self, long, thick, high):
        return (long, thick, high) if self.axis == "x" else (thick, long, high)


def front_wall():
    body, glow = Group("HallFront_Body"), Group("HallFront_Glow")
    use(body, glow)
    y, half, door, spring = -D / 2, W / 2, 5.5, 8.5
    mid = (door + half) / 2
    for s in (-1, 1):
        body.box((s * mid, y + T / 2, H / 2), (half - door, T - 0.3, H), PLASTER, bevel=0.05)
    # the wall above the arch, in slices that follow the curve
    n = 14
    for i in range(n):
        x0, x1 = -door + i * 2 * door / n, -door + (i + 1) * 2 * door / n
        top = spring + math.sqrt(max(0.0, door ** 2 - min(abs(x0), abs(x1)) ** 2)) * 0.9
        body.box(((x0 + x1) / 2, y + T / 2, (top + H) / 2), (x1 - x0 + 0.02, T - 0.3, H - top), PLASTER)
    along = Along("x", 1)
    for face, out in ((y, -1), (y + T, 1)):
        outside = out < 0
        wall_dress(body, Along("x", -1 if outside else -1), -face, 1 if outside else -1, half, skip=door + 0.9)
        for i in range(13):
            a = math.pi * i / 12
            body.box((math.cos(a) * (door + 0.55), face, spring + math.sin(a) * (door + 0.55) * 0.9), (1.6, 0.9, 1.7), rng.choice(STONE), Matrix.Rotation(math.pi / 2 - a, 3, "Y"), 0.24)
        for s in (-1, 1):
            for k in range(5):
                body.box((s * (door + 0.55), face, 1.0 + k * 1.75), (1.5 if k % 2 else 1.2, 0.9, 1.65), rng.choice(STONE), bevel=0.22)
        for x in (-14.5, 14.5):
            ns["window"](x, 7.3, face, 4.2, 5.0, shutters=outside, box=outside, out=out)
        for x in (-19.5, -10, 10, 19.5):
            ns["window"](x, 15.6, face, 3.0, 4.0, shutters=False, box=False, out=out)
    _ = along
    # open door leaves, swung in against the wall
    for s in (-1, 1):
        body.box((s * (door + 2.4), y + T + 0.55, 6.6), (4.6, 0.5, 11), DOOR, bevel=0.2)
        for z in (3.4, 9.6):
            body.box((s * (door + 2.4), y + T + 0.9, z), (4.4, 0.2, 0.5), METAL, bevel=0.06)
    return [body, glow]


def side_walls():
    body, glow = Group("HallSides_Body"), Group("HallSides_Glow")
    use(body, glow)
    half = D / 2 - 0.05
    for s in (-1, 1):
        body.box((s * (W / 2 - T / 2), 0, H / 2), (T - 0.3, D - 2 * T, H), PLASTER)
        for face, out in ((W / 2, 1), (W / 2 - T, -1)):
            outside = out > 0
            wall_dress(body, Along("y", s), face, out, half - (0 if outside else T))
            for c in (-11.0, 0.0, 11.0):
                ns["window"](c, 7.3 if c else 15.6, s * face, 3.4, 4.4, shutters=outside and c != 0, box=outside and c != 0, out=s * out, axis="y")
                if c:
                    ns["window"](c, 15.6, s * face, 3.0, 4.0, shutters=False, box=False, out=s * out, axis="y")
    return [body, glow]


def back_wall():
    body, glow = Group("HallBack_Body"), Group("HallBack_Glow")
    use(body, glow)
    half = W / 2
    body.box((0, D / 2 - T / 2, H / 2), (W, T - 0.3, H), PLASTER)
    for face, out in ((D / 2, 1), (D / 2 - T, -1)):
        outside = out > 0
        wall_dress(body, Along("x", 1), face, out, half)
        for x in (-16, 16):
            ns["window"](x, 15.6, face, 3.4, 4.2, shutters=False, box=False, out=out)
            if outside:
                ns["window"](x, 7.3, face, 3.4, 4.4, shutters=True, box=True, out=out)
    return [body, glow]


def floor():
    body = Group("HallFloor_Body")
    body.box((0, 0, 0.35), (W - 0.6, D - 0.6, 0.7), TIMBER_DARK)
    x = -W / 2 + T
    while x < W / 2 - T - 0.01:
        width = min(2.4, W / 2 - T - x)
        y = -D / 2 + T
        while y < D / 2 - T - 0.01:
            long = min(rng.uniform(7, 13), D / 2 - T - y)
            body.box((x + width / 2, y + long / 2, 0.9), (width - 0.08, long - 0.08, 0.4), rng.choice(PLANK), bevel=0.0)
            y += long
        x += width
    for i in range(5):
        body.box((-4.8 + i * 2.4, -D / 2 + T / 2, 0.9), (2.32, T + 0.2, 0.4), rng.choice(STONE), bevel=0.1)
    for i in range(6):
        body.box((-6.25 + i * 2.5, -D / 2 - 2.0, 0.28), (2.4, 4.0, 0.56), rng.choice(STONE), bevel=0.2)
    return [body]


def roof(name, colours):
    body, tiles = Group(name + "_Body"), Group(name + "_Roof")
    cols = [hexc(c) for c in colours]
    rise, over, side = 14.0, 2.6, 2.0
    eave, ridge = H, H + rise
    half_d, half_w = D / 2 + over, W / 2 + side
    # ceiling boards and beams, seen from inside
    y = -D / 2 + T
    while y < D / 2 - T - 0.01:
        wide = min(2.6, D / 2 - T - y)
        body.box((0, y + wide / 2, H + 0.3), (W - 2 * T, wide - 0.06, 0.45), rng.choice(PLANK))
        y += wide
    for x in (-16, -8, 0, 8, 16):
        body.box((x, 0, H - 0.35), (1.3, D - 2 * T, 0.9), TIMBER_DARK, bevel=0.18)
    for s in (-1, 1):
        x = s * (W / 2 - 0.4)
        body.add([(x - 0.5, -D / 2, H), (x - 0.5, D / 2, H), (x - 0.5, 0, ridge - 1.6), (x + 0.5, -D / 2, H), (x + 0.5, D / 2, H), (x + 0.5, 0, ridge - 1.6)],
                 [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], PLASTER)
        xf = s * (W / 2 + 0.2)
        body.box((xf, 0, H + 0.4), (0.6, D, 0.9), TIMBER, bevel=0.1)
        body.box((xf, 0, H + rise / 2 - 1), (0.55, 0.9, rise - 2), TIMBER, bevel=0.1)
        for q in (-1, 1):
            body.beam((xf, q * 14, H + 0.5), (xf, q * 1, H + 8), 0.8, 0.55, TIMBER, (s, 0, 0))
    for q in (-1, 1):
        tiles.add([(-half_w, q * half_d, eave), (half_w, q * half_d, eave), (half_w, 0, ridge), (-half_w, 0, ridge), (-half_w, q * half_d, eave - 0.7), (half_w, q * half_d, eave - 0.7), (half_w, 0, ridge - 0.7), (-half_w, 0, ridge - 0.7)],
                  [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], cols[2])
        length = math.hypot(half_d, rise)
        slope = Vector((0, -q * half_d, rise)) / length
        normal = Vector((0, q * rise, half_d)) / length
        rows, wide = int(length / 2.25), 2.9
        for r in range(rows):
            x = -half_w - (wide / 2 if r % 2 else 0)
            while x < half_w - 0.05:
                a, b = max(x, -half_w), min(x + wide, half_w)
                x += wide
                if b - a < 0.5:
                    continue
                base = Vector(((a + b) / 2, q * half_d, eave)) + slope * (r * (length - 0.4) / rows)
                w = (b - a) / 2 - 0.06

                def p(sx, along, off):
                    return base + Vector((sx, 0, 0)) + slope * along + normal * off

                deep = length / rows * 1.3
                outline = [(-w, 0.55), (-w * 0.55, 0), (w * 0.55, 0), (w, 0.55), (w, deep), (-w, deep)]
                lift = [0.42, 0.48, 0.48, 0.42, 0.05, 0.05]
                verts = [p(sx, al, off) for (sx, al), off in zip(outline, lift)] + [p(sx, al, off - 0.28) for (sx, al), off in zip(outline, lift)]
                faces = [(0, 1, 2, 3, 4, 5), (11, 10, 9, 8, 7, 6)] + [(k, (k + 1) % 6, (k + 1) % 6 + 6, k + 6) for k in range(6)]
                tiles.add(verts, faces, rng.choice(cols))
        tiles.box((0, q * half_d * 0.99, eave - 0.45), (half_w * 2, 0.5, 0.7), TIMBER, bevel=0.1)
        for s in (-1, 1):
            tiles.beam((s * half_w, q * half_d, eave - 0.1), (s * half_w, 0, ridge - 0.1), 1.1, 0.6, TIMBER, (s, 0, 0))
    count = 22
    for i in range(count):
        tiles.box((-half_w + (i + 0.5) * half_w * 2 / count, 0, ridge + 0.4), (half_w * 2 / count - 0.08, 1.5, 0.8), cols[2], bevel=0.3)
    for s in (-1, 1):
        tiles.blob((s * half_w, 0, ridge + 1.4), 0.75, GOLD)
    return [body, tiles]


# -- furniture ---------------------------------------------------------------
def table():
    g = Group("Table_Body")
    tube(g, 2.55, 2.95, 2.7, 2.8, PLANK[1], 14)
    tube(g, 0.25, 2.55, 0.45, 0.4, TIMBER_DARK, 8)
    tube(g, 0, 0.3, 1.5, 1.2, TIMBER_DARK, 10)
    for a in range(4):
        x, y = math.cos(a * math.pi / 2 + 0.5) * 3.9, math.sin(a * math.pi / 2 + 0.5) * 3.9
        tube(g, 1.35, 1.75, 0.85, 0.9, PLANK[0], 10, x, y)
        for k in range(3):
            b = k * 2.1
            g.beam((x + math.cos(b) * 0.75, y + math.sin(b) * 0.75, 0.0), (x + math.cos(b) * 0.35, y + math.sin(b) * 0.35, 1.4), 0.25, 0.25, TIMBER_DARK, (math.cos(b), math.sin(b), 0), 0.0)
    for x, y in ((-0.9, 0.4), (1.1, -0.6)):
        tube(g, 2.95, 3.65, 0.34, 0.38, DOOR, 8, x, y)
        tube(g, 3.6, 3.72, 0.3, 0.3, PAPER, 8, x, y)
    tube(g, 2.95, 3.1, 0.9, 1.0, PAPER, 12, 0.3, 0.8)
    g.blob((0.3, 0.8, 3.45), 0.55, hexc("C98A45"), 0.7)
    return [g]


def counter():
    g = Group("Counter_Body")
    g.box((0, 0, 1.8), (12, 2.2, 3.6), PLANK[2], bevel=0.15)
    for i in range(6):
        g.box((-5 + i * 2, -1.18, 1.85), (1.7, 0.22, 2.7), PLANK[1], bevel=0.12)
    for x in (-6, -4, -2, 0, 2, 4, 6):
        g.box((x, -1.22, 1.8), (0.3, 0.3, 3.6), TIMBER_DARK, bevel=0.06)
    g.box((0, 0, 3.85), (13, 3.0, 0.45), TIMBER, bevel=0.14)
    g.box((0, -1.25, 0.25), (12.4, 0.4, 0.5), TIMBER_DARK, bevel=0.1)
    return [g]


def shelf(name, books):
    g = Group(name + "_Body")
    for x in (-4.2, 4.2):
        g.box((x, 0, 5), (0.45, 1.8, 10), TIMBER_DARK, bevel=0.1)
    g.box((0, 0.8, 5), (8.4, 0.2, 10), TIMBER_DARK)
    g.box((0, -0.05, 10.2), (9.2, 2.1, 0.5), TIMBER, bevel=0.15)
    colours = [RED, CLOTH, hexc("4F8A5B"), hexc("8C5FA6"), GOLD, hexc("A86B42")]
    for z in (0.3, 2.7, 5.1, 7.5):
        g.box((0, 0, z), (8.0, 1.6, 0.35), TIMBER, bevel=0.06)
        x = -3.8
        while x < 3.5:
            if books:
                w, h = rng.uniform(0.28, 0.55), rng.uniform(1.4, 2.0)
                g.box((x + w / 2, -0.1, z + 0.18 + h / 2), (w - 0.05, 1.2, h), rng.choice(colours), bevel=0.05)
                x += w + (0.6 if rng.random() < 0.06 else 0)
            else:
                kind = rng.randrange(3)
                c = rng.choice(colours)
                if kind == 0:
                    tube(g, z + 0.18, z + 1.2, 0.45, 0.5, c, 8, x + 0.55, -0.1)
                    tube(g, z + 1.2, z + 1.6, 0.2, 0.2, PAPER, 8, x + 0.55, -0.1)
                elif kind == 1:
                    g.blob((x + 0.55, -0.1, z + 0.7), 0.55, c, 0.9)
                    tube(g, z + 1.1, z + 1.5, 0.16, 0.2, TIMBER, 6, x + 0.55, -0.1)
                else:
                    g.box((x + 0.55, -0.1, z + 0.65), (1.0, 1.0, 0.9), PLANK[1], bevel=0.12)
                x += 1.35
    return [g]


def chandelier():
    body, glow = Group("Chandelier_Body"), Group("Chandelier_Glow")
    body.box((0, 0, -1.6), (0.25, 0.25, 3.2), METAL)
    for i in range(16):
        a0, a1 = i * math.pi / 8, (i + 1) * math.pi / 8
        body.beam((math.cos(a0) * 3.4, math.sin(a0) * 3.4, -4), (math.cos(a1) * 3.4, math.sin(a1) * 3.4, -4), 0.4, 0.3, METAL, (math.cos(a0), math.sin(a0), 0), 0.05)
    for i in range(8):
        a = i * math.pi / 4
        x, y = math.cos(a) * 3.4, math.sin(a) * 3.4
        tube(body, -3.85, -3.6, 0.45, 0.5, GOLD, 8, x, y)
        tube(body, -3.6, -2.9, 0.2, 0.2, PAPER, 6, x, y)
        glow.blob((x, y, -2.55), 0.3, GLOW, 1.6)
        if i % 2 == 0:
            body.beam((x, y, -4), (0, 0, -1.2), 0.16, 0.16, METAL, (-y, x, 0), 0.0)
    body.blob((0, 0, -4.2), 0.5, GOLD)
    return [body, glow]


def bed():
    g = Group("Bed_Body")
    for x in (-2.1, 2.1):
        for y in (-3.7, 3.7):
            g.box((x, y, 1.5 if y > 0 else 1.0), (0.55, 0.55, 3.0 if y > 0 else 2.0), TIMBER_DARK, bevel=0.14)
    g.box((0, 0, 1.0), (4.4, 7.4, 0.8), PLANK[0], bevel=0.15)
    g.box((0, 0, 1.75), (4.0, 7.0, 0.8), PAPER, bevel=0.3)
    g.box((0, -0.9, 2.2), (4.15, 5.2, 0.45), RED, bevel=0.22)
    g.box((0, 1.7, 2.3), (4.2, 0.6, 0.4), GOLD, bevel=0.15)
    g.box((0, 2.7, 2.45), (3.2, 1.3, 0.6), hexc("FFFFFF"), bevel=0.3)
    g.box((0, 3.75, 2.4), (4.2, 0.35, 1.5), PLANK[1], bevel=0.12)
    return [g]


def hearth(name, forge):
    body, glow = Group(name + "_Body"), Group(name + "_Glow")

    def stone(x, y, z, sx, sy, sz):
        body.box((x, y, z), (sx - 0.1, sy, sz - 0.1), rng.choice(STONE), bevel=0.2)

    for r in range(5):
        z = 0.55 + r * 1.1
        for x in (-3.4, 3.4):
            stone(x, 0, z, 1.8, 3.0, 1.1)
        if r >= 3:
            for k in range(3):
                stone(-1.66 + k * 1.66, -0.1, z, 1.66, 2.8, 1.1)
    body.box((0, 1.1, 1.8), (5.2, 0.6, 3.6), METAL)
    body.box((0, -0.2, 0.35), (5.4, 3.0, 0.7), STONE[3], bevel=0.15)
    body.box((0, -0.2, 5.8), (9.4, 3.8, 0.6), TIMBER if not forge else STONE[1], bevel=0.15)
    for r in range(11):
        w = max(3.2, 7.2 - r * 0.8)
        for k in range(3):
            stone(-w / 3 + k * w / 3, 0.2, 6.6 + r * 1.15, w / 3, 2.4, 1.15)
    for x, z, s in ((-1.2, 1.3, 1.0), (0.2, 1.7, 1.4), (1.4, 1.2, 0.9), (-0.3, 1.1, 1.2)):
        glow.add([(x - 0.7 * s, -0.4, z - 0.5), (x + 0.7 * s, -0.4, z - 0.5), (x + 0.1, -0.5, z + 1.2 * s), (x, 0.3, z - 0.3)], [(0, 1, 2), (1, 3, 2), (3, 0, 2), (0, 3, 1)], GLOW)
    for x in (-1.2, 0.2, 1.4):
        body.beam((x - 0.9, -0.5, 0.95), (x + 0.9, 0.2, 0.95), 0.45, 0.45, TIMBER_DARK)
    if forge:
        for x in (-3.0, 3.0):
            body.box((x, -2.1, 4.6), (0.25, 0.25, 2.0), METAL)
            body.box((x, -2.1, 3.6), (0.9, 0.5, 0.5), METAL, bevel=0.1)
    else:
        for x, c in ((-2.6, RED), (-1.2, CLOTH), (2.4, GOLD)):
            tube(body, 6.1, 7.1, 0.45, 0.35, c, 8, x, -0.9)
    return [body, glow]


def anvil():
    g = Group("Anvil_Body")
    tube(g, 0, 1.9, 1.35, 1.15, PLANK[2], 10)
    tube(g, 1.9, 2.0, 1.15, 1.1, PLANK[1], 10)
    g.box((0, 0, 2.25), (1.9, 1.3, 0.5), METAL, bevel=0.12)
    g.box((0, 0, 2.75), (1.0, 0.8, 0.6), METAL, bevel=0.1)
    g.box((0.2, 0, 3.3), (2.8, 1.4, 0.65), hexc("565266"), bevel=0.14)
    g.add([(-1.2, -0.6, 3.55), (-1.2, 0.6, 3.55), (-2.7, 0, 3.45), (-1.2, 0, 3.0)], [(0, 1, 2), (0, 2, 3), (1, 3, 2), (0, 3, 1)], hexc("565266"))
    g.beam((0.6, -0.2, 3.75), (1.7, 0.5, 3.75), 0.18, 0.18, DOOR, (0, 0, 1), 0.0)
    g.box((0.5, -0.27, 3.85), (0.5, 0.95, 0.45), METAL, Matrix.Rotation(-0.55, 3, "Z"), 0.1)
    return [g]


def rack():
    g = Group("Rack_Body")
    g.box((0, 0.3, 4.6), (10, 0.35, 7.4), PLANK[2], bevel=0.12)
    for z in (2.6, 6.8):
        g.box((0, 0.0, z), (10.4, 0.5, 0.55), TIMBER_DARK, bevel=0.1)
    steel = hexc("CDD6E4")
    for i in range(5):
        x = -3.8 + i * 1.9
        g.box((x, -0.25, 5.6), (0.42, 0.14, 4.4), steel, bevel=0.05)
        g.add([(x - 0.21, -0.25, 7.8), (x + 0.21, -0.25, 7.8), (x, -0.25, 8.4), (x, -0.1, 7.8)], [(0, 1, 2), (1, 3, 2), (3, 0, 2), (0, 3, 1)], steel)
        g.box((x, -0.3, 3.35), (1.3, 0.35, 0.3), GOLD, bevel=0.08)
        g.box((x, -0.3, 2.6), (0.3, 0.3, 1.2), TIMBER_DARK, bevel=0.06)
        g.blob((x, -0.3, 1.9), 0.25, GOLD)
    return [g]


def notice():
    g = Group("Notice_Body")
    g.box((0, 0.1, 7), (15, 0.35, 8), PLANK[0], bevel=0.1)
    for x in (-7.6, 7.6):
        g.box((x, 0, 7), (0.7, 0.7, 9), TIMBER_DARK, bevel=0.14)
    for z in (2.8, 11.2):
        g.box((0, 0, z), (16, 0.7, 0.7), TIMBER_DARK, bevel=0.14)
    for r in range(2):
        for i in range(5):
            x, z = -5.4 + i * 2.7 + rng.uniform(-0.3, 0.3), 5.2 + r * 3.4 + rng.uniform(-0.25, 0.25)
            turn = Matrix.Rotation(rng.uniform(-0.09, 0.09), 3, "Y")
            g.box((x, -0.13, z), (2.0, 0.08, 2.6), PAPER, turn)
            for k in range(4):
                g.box((x, -0.19, z + 0.6 - k * 0.42), (1.4 - 0.2 * (k % 2), 0.04, 0.1), TIMBER_DARK, turn)
            g.blob((x, -0.2, z + 1.1), 0.18, rng.choice([RED, CLOTH, GOLD]))
    return [g]


def bread():
    g = Group("Bread_Body")
    for x in (-2.6, 0.0, 2.6):
        g.box((x, 0, 0.3), (2.2, 1.6, 0.6), PLANK[1], bevel=0.2)
        for k in range(3):
            g.blob((x - 0.6 + k * 0.6, rng.uniform(-0.3, 0.3), 0.75), 0.5, rng.choice([hexc("C98A45"), hexc("D9A05A"), hexc("B87838")]), 0.7)
    return [g]


def rug():
    g = Group("Rug_Body")
    g.box((0, 0, 0.05), (10, 24, 0.1), RED)
    for x in (-4.3, 4.3):
        g.box((x, 0, 0.11), (0.5, 22.6, 0.06), GOLD)
    for y in (-11.1, 11.1):
        g.box((0, y, 0.11), (9.1, 0.5, 0.06), GOLD)
    for y in (-6, 0, 6):
        g.add([(0, y - 2.4, 0.14), (2.4, y, 0.14), (0, y + 2.4, 0.14), (-2.4, y, 0.14)], [(0, 1, 2, 3)], CLOTH)
    for i in range(14):
        for y in (-12.3, 12.3):
            g.box((-4.6 + i * 0.7, y, 0.05), (0.22, 0.7, 0.06), PAPER)
    return [g]


def plant():
    g = Group("Plant_Body")
    tube(g, 0, 1.7, 0.75, 1.1, hexc("B5673F"), 10)
    tube(g, 1.7, 2.0, 1.25, 1.25, hexc("9A5435"), 10)
    for i in range(26):
        a, k = i * 2.4, 0.2 + 0.9 * ((i * 7) % 10) / 10
        z = 2.3 + (i % 6) * 0.35
        g.add([(0, 0, 1.9), (math.cos(a - 0.35) * k, math.sin(a - 0.35) * k, z), (math.cos(a) * (k + 0.8), math.sin(a) * (k + 0.8), z + 0.5), (math.cos(a + 0.35) * k, math.sin(a + 0.35) * k, z)],
              [(0, 1, 2), (0, 2, 3), (0, 3, 1), (1, 3, 2)], rng.choice(LEAF))
    return [g]


assets = [front_wall(), side_walls(), back_wall(), floor()]
assets += [roof(name, colours) for name, colours in ROOFS.items()]
assets += [table(), counter(), shelf("Shelf", True), shelf("Goods", False), chandelier(), bed(), hearth("Hearth", False), hearth("Forge", True), anvil(), rack(), notice(), bread(), rug(), plant()]

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
coll = bpy.data.collections.get("fae_kit")
if not coll:
    coll = bpy.data.collections.new("fae_kit")
    bpy.context.scene.collection.children.link(coll)

total = {}
for i, groups in enumerate(assets):
    for group in groups:
        obj = group.build(coll)
        # the hall shell stays assembled as one building; furniture is laid out beside it
        obj.location = (0, 0, 0) if i < 5 else ((i % 6) * 70, 0, 0) if i < 7 else (((i - 7) % 7) * 18, -50 - ((i - 7) // 7) * 18, 0)
        obj.data.calc_loop_triangles()
        total[obj.name] = len(obj.data.loop_triangles)
print(total)
