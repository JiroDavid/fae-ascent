"""Broken ruins: arches, walls with empty window frames, columns, rubble and carved rune stones."""
import math
import random

import bpy
from mathutils import Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
ns = {"__name__": "house", "P": {"floors": 2}}
exec(open(ART + r"\house.py").read(), ns)
Group, hexc = ns["Group"], ns["hexc"]
rng = random.Random(59)

STONE = [hexc(c) for c in ("B9B3A6", "A9A396", "C6C0B2", "9C978C")]
MOSS = [hexc(c) for c in ("5E8C46", "6FA052", "4F7A3C")]
RUNE = hexc("7FD8FF")


def tube(g, z0, z1, r0, r1, colour, n=12, cx=0.0, cy=0.0):
    verts = [(cx + math.cos(2 * math.pi * i / n) * r, cy + math.sin(2 * math.pi * i / n) * r, z) for z, r in ((z0, r0), (z1, r1)) for i in range(n)]
    faces = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    faces += [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    g.add(verts, faces, colour)


def moss(g, x, y, z, r):
    for _ in range(5):
        g.blob((x + rng.uniform(-r, r), y + rng.uniform(-r, r) * 0.5, z), rng.uniform(0.4, 0.8) * min(r, 1.4), rng.choice(MOSS), 0.45)


def stone(g, at, size, rot=None, bevel=0.3):
    g.box(at, size, rng.choice(STONE), rot, bevel)


def vines(g, x, y, top, length):
    z = top
    while z > top - length:
        g.blob((x + rng.uniform(-0.35, 0.35), y, z), rng.uniform(0.3, 0.55), rng.choice(MOSS), 1.2)
        z -= 0.65


def column(name, height, capital):
    g = Group(name + "_Body")
    stone(g, (0, 0, 0.6), (6, 6, 1.2))
    tube(g, 1.2, 2.0, 2.6, 2.2, STONE[2])
    z = 2.0
    while z < height - 0.1:
        h = min(3.0, height - z)
        tube(g, z + 0.08, z + h, 1.95, 1.9, rng.choice(STONE))
        z += h
    if capital:
        tube(g, height, height + 0.9, 1.9, 2.6, STONE[2])
        stone(g, (0, 0, height + 1.5), (5.6, 5.6, 1.2))
    else:
        # a jagged break
        for k in range(5):
            a = k * 1.3
            stone(g, (math.cos(a) * 0.9, math.sin(a) * 0.9, height + rng.uniform(0.1, 1.0)), (1.6, 1.3, rng.uniform(0.8, 2.2)), Matrix.Rotation(a, 3, "Z"), 0.25)
    moss(g, 0.6, -0.6, height + (2.2 if capital else 0.4), 1.6)
    vines(g, 1.0, -2.0, height - 1, rng.uniform(4, 8))
    for k in range(4):
        a = k * 1.7 + 0.4
        moss(g, math.cos(a) * 3, math.sin(a) * 3, 1.25, 0.9)
    return [g]


def arch():
    """18 studs between pier centres. Whole on one side, the keystone half fallen."""
    g = Group("RuinArch_Body")
    for s in (-1, 1):
        z = 0.0
        while z < 16:
            stone(g, (s * 9 + rng.uniform(-0.12, 0.12), 0, z + 1.0), (3.8, 3.6, 1.95))
            z += 2.0
        stone(g, (s * 9, 0, 16.5), (4.8, 4.4, 1.0))
    n = 15
    for i in range(n):
        if i in (9, 10):
            continue
        a = math.pi - math.pi * (i + 0.5) / n
        sag = 0.55 if i == 8 else 0.0
        stone(g, (math.cos(a) * 9, 0, 17 + math.sin(a) * 9 - sag), (2.2, 3.2, 2.7), Matrix.Rotation(-a + sag * 0.3, 3, "Y"), 0.35)
    for i in (2, 4, 6):
        a = math.pi - math.pi * (i + 0.5) / n
        x, z = math.cos(a) * 9, 17 + math.sin(a) * 9
        moss(g, x, -0.6, z + 1.5, 1.2)
        vines(g, x, -1.6, z - 0.8, rng.uniform(3, 7))
    stone(g, (5.5, -3.5, 0.9), (2.4, 3.0, 1.9), Matrix.Rotation(0.5, 3, "Z") @ Matrix.Rotation(0.3, 3, "X"), 0.35)
    stone(g, (2.6, 2.8, 0.7), (2.2, 2.4, 1.5), Matrix.Rotation(-0.8, 3, "Z"), 0.3)
    return [g]


def wall():
    """22 wide: a gable-end wall with a tall empty window, its top broken away."""
    g = Group("RuinWall_Body")
    row, rows = 2.0, 15
    for r in range(rows):
        z = r * row + row / 2
        x = -11.0 - (1.6 if r % 2 else 0)
        while x < 11:
            w = rng.uniform(2.8, 3.8)
            a, b = max(x, -11.0), min(x + w, 11.0)
            x += w
            mid = (a + b) / 2
            # the broken skyline
            limit = 27 - max(0.0, mid + 2) * 1.35 - max(0.0, -mid - 7) * 2.2 + rng.uniform(-2.2, 2.2)
            if z > limit:
                continue
            half = 0.0
            if 6 < z < 17:
                half = 3.4
            elif 17 <= z < 22.5:
                half = 3.4 * math.sqrt(max(0.0, 1 - ((z - 17) / 5.5) ** 2))
            for s0, s1 in ((a, min(b, -half)), (max(a, half), b)) if half else ((a, b),):
                if s1 - s0 > 0.6:
                    stone(g, ((s0 + s1) / 2, rng.uniform(-0.1, 0.1), z), (s1 - s0 - 0.12, 2.6, row - 0.1), bevel=0.25)
                    if z + row > limit and rng.random() < 0.45:
                        moss(g, (s0 + s1) / 2, -0.4, z + row / 2, 1.0)
    # carved frame of the window, resting on the sill
    stone(g, (0, -0.2, 5.6), (8.6, 3.4, 0.9))
    for s in (-1, 1):
        for k in range(5):
            stone(g, (s * 3.65, -0.1, 7.1 + k * 2.1), (0.8, 3.1, 2.0), bevel=0.2)
    for i in range(9):
        a = math.pi * (i + 0.5) / 9
        if i in (6, 7):
            continue
        stone(g, (math.cos(a) * 3.65, -0.1, 17 + math.sin(a) * 5.75), (0.85, 3.1, 1.85), Matrix.Rotation(math.pi / 2 - a, 3, "Y"), 0.2)
    g.box((0, 0, 11.6), (0.45, 0.6, 11.2), STONE[3], bevel=0.12)
    vines(g, -5.4, -1.5, 22, 11)
    vines(g, 6.5, -1.5, 13, 8)
    for x in (-8, -3, 4, 9):
        stone(g, (x, rng.choice((-3.2, 3.0)), 0.6), (rng.uniform(1.5, 2.6), rng.uniform(1.5, 2.4), 1.2), Matrix.Rotation(rng.uniform(0, 3), 3, "Z"))
    return [g]


def fallen():
    g = Group("RuinFallen_Body")
    for i, (x, turn) in enumerate(((-4.6, 0.04), (-1.4, -0.05), (2.3, 0.2), (6.4, 0.55))):
        m = Matrix.Rotation(turn, 3, "Z") @ Matrix.Rotation(math.pi / 2, 3, "Y")
        verts = [m @ Vector((math.cos(2 * math.pi * k / 12) * 1.9, math.sin(2 * math.pi * k / 12) * 1.9, z)) + Vector((x, i * 0.25, 1.75)) for z in (-1.45, 1.45) for k in range(12)]
        faces = [(k, (k + 1) % 12, (k + 1) % 12 + 12, k + 12) for k in range(12)] + [tuple(range(11, -1, -1)), tuple(range(12, 24))]
        g.add(verts, faces, rng.choice(STONE))
        if i % 2 == 0:
            moss(g, x, 0, 3.6, 1.1)
    stone(g, (-8.2, 1.2, 1.0), (2.6, 4.4, 2.0), Matrix.Rotation(0.3, 3, "Z"))
    return [g]


def rubble():
    g = Group("Rubble_Body")
    for i in range(16):
        a, r = i * 2.4, 0.4 + (i % 5) * 0.85
        size = rng.uniform(0.9, 2.3) * (1 - r / 9)
        stone(g, (math.cos(a) * r, math.sin(a) * r, size * 0.35 + max(0.0, 1.6 - r * 0.6)), (size * 1.3, size, size * 0.8), Matrix.Rotation(a, 3, "Z") @ Matrix.Rotation(rng.uniform(-0.4, 0.4), 3, "X"), 0.2)
    moss(g, 0, 0, 2.4, 1.4)
    return [g]


def rune():
    """A leaning standing stone with glyphs cut into both faces."""
    body, glow = Group("Rune_Body"), Group("Rune_Glow")
    body.prism([(-2.8, 0), (2.8, 0), (2.4, 7), (1.9, 11.4), (0.3, 12.6), (-1.7, 11.0), (-2.5, 6)], -1.0, 1.0, STONE[3], 0.45)
    stone(body, (0, 0, 0.5), (7.4, 3.8, 1.0))
    glyphs = (((0, 8.2), (0, 10.2)), ((-0.9, 9.6), (0, 8.8)), ((0.9, 9.6), (0, 8.8)),
              ((-0.9, 5.2), (0.9, 6.8)), ((0.9, 5.2), (-0.9, 6.8)), ((-1.1, 6.0), (1.1, 6.0)),
              ((0, 2.2), (0, 4.0)), ((0, 4.0), (1.0, 3.2)), ((0, 3.0), (-1.0, 2.2)))
    for y in (-1.02, 1.02):
        for (x0, z0), (x1, z1) in glyphs:
            glow.beam((x0, y, z0), (x1, y, z1), 0.24, 0.16, RUNE, (0, 1 if y > 0 else -1, 0), 0.0)
    moss(body, -0.8, 0, 11.6, 1.0)
    for x in (-3.4, 3.2):
        moss(body, x, rng.uniform(-1.6, 1.6), 0.6, 1.1)
    return [body, glow]


assets = [column("RuinColumn", 9, False), column("RuinPillar", 17, True), arch(), wall(), fallen(), rubble(), rune()]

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
        obj.location = (i * 30, 0, 0)
        obj.data.calc_loop_triangles()
        total[obj.name] = len(obj.data.loop_triangles)
print(total)
