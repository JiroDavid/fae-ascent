"""The whole environment kit: house variants and street and nature props, one object origin per asset."""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
SRC = open(ART + r"\house.py").read()

HOUSES = {
    "HouseA": {"floors": 2},
    "HouseB": {"floors": 1, "rise": 10.0, "roof": ["B4503F", "C65D48", "A04436", "D06E52", "AA4A3C"], "shutter": "3E6FA0"},
    "HouseC": {"floors": 3, "rise": 8.0, "roof": ["4F8A5B", "5C9A66", "437A50", "68A86E", "4A8256"], "shutter": "9A4B4B",
               "plaster": "EFDAC0"},
}

houses = {}
base = None
for name, spec in HOUSES.items():
    ns = {"__name__": "house", "P": spec}
    exec(SRC, ns)
    houses[name] = [ns["body"], ns["roof"], ns["glow"]]
    base = ns

Group, hexc, STONE, LEAF, FLOWER = base["Group"], base["hexc"], base["STONE"], base["LEAF"], base["FLOWER"]
TIMBER, TIMBER_DARK, METAL, DOOR, GLOW = base["TIMBER"], base["TIMBER_DARK"], base["METAL"], base["DOOR"], base["GLOW"]
rng = random.Random(11)


def tube(g, z0, z1, r0, r1, colour, n=10, cx=0.0, cy=0.0):
    verts = [(cx + math.cos(2 * math.pi * i / n) * r, cy + math.sin(2 * math.pi * i / n) * r, z) for z, r in ((z0, r0), (z1, r1)) for i in range(n)]
    faces = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    faces += [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    g.add(verts, faces, colour)


def tuft(g, p, normal, size, colour):
    """One pointed leaf, drooping along the surface. A closed tetrahedron, so it has no backface."""
    n = normal.normalized()
    down = Vector((rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), -1.0))
    t = down - n * down.dot(n)
    t = t.normalized() if t.length > 0.05 else n.orthogonal().normalized()
    side = n.cross(t).normalized() * size * 0.42
    verts = [p - t * size * 0.35 + n * size * 0.3, p + side, p + t * size * 0.85 + n * size * 0.28, p - side]
    g.add(verts, [(0, 1, 2), (0, 2, 3), (0, 3, 1), (1, 3, 2)], colour)


def shade(colour, k):
    return (min(colour[0] * k, 1.0), min(colour[1] * k, 1.0), min(colour[2] * k, 1.0), 1.0)


def clump(g, centre, radius, colours, squash=0.82, leaves=1.0, others=()):
    """A soft ball of leaves: a smooth core covered in pointed tufts, lighter towards the top."""
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=2, radius=radius * 0.9)
    tmp.verts.ensure_lookup_table()
    c = Vector(centre)
    verts = []
    for v in tmp.verts:
        k = 1 + rng.uniform(-0.06, 0.08)
        verts.append(c + Vector((v.co.x * k, v.co.y * k, v.co.z * k * squash)))
    faces = [tuple(v.index for v in f.verts) for f in tmp.faces]
    tmp.free()
    colour = rng.choice(colours)
    g.bm.faces.ensure_lookup_table()
    start = len(g.bm.faces)
    g.add(verts, faces, colour)
    g.bm.faces.ensure_lookup_table()
    for i in range(start, len(g.bm.faces)):
        g.bm.faces[i].smooth = True
    count = int(radius * radius * 11 * leaves)
    for i in range(count):
        z = 1 - 2 * (i + 0.5) / count
        a = i * 2.39996
        r = math.sqrt(1 - z * z)
        n = Vector((math.cos(a) * r, math.sin(a) * r, z))
        p = c + Vector((n.x, n.y, n.z * squash)) * radius * 0.9
        # leaves buried inside a neighbouring clump are never seen
        if p.z < 0 or any((p - Vector(o)).length < s * 0.78 for o, s in others):
            continue
        tuft(g, p, n, rng.uniform(0.75, 1.05) * min(1.0, 0.45 + radius * 0.2), shade(colour, 1.0 + 0.3 * z + rng.uniform(-0.08, 0.08)))


def tree(colours):
    g = Group("x")
    bark = hexc("7A5238")
    tube(g, 0, 4.5, 1.35, 0.75, bark)
    tube(g, 4.5, 9.5, 0.75, 0.55, bark)
    for a in (0.3, 2.4, 4.4):
        g.beam((0, 0, 6.0), (math.cos(a) * 3.2, math.sin(a) * 3.2, 9.6), 0.45, 0.45, bark, (0, 0, 1))
        g.beam((0, 0, 0.9), (math.cos(a + 1) * 2.1, math.sin(a + 1) * 2.1, 0.05), 0.6, 0.6, bark, (0, 0, 1))
    balls = [((0, 0, 13.0), 4.3)]
    for i in range(7):
        a = i * 0.9
        balls.append(((math.cos(a) * 3.3, math.sin(a) * 3.3, 10.6 + (i % 3) * 1.1), rng.uniform(2.3, 3.0)))
    balls.append(((0.8, -0.4, 16.0), 2.6))
    for i, (c, r) in enumerate(balls):
        clump(g, c, r, colours, others=balls[:i] + balls[i + 1:])
    return [g]


def pine():
    g = Group("x")
    tube(g, 0, 4, 0.9, 0.7, hexc("6E4A34"))
    greens = [hexc(c) for c in ("2F6B4A", "3A7A50", "46895A", "559A62")]
    for i in range(4):
        z, r = 3.0 + i * 3.1, 5.6 - i * 1.15
        n = 14
        rim = [(math.cos(2 * math.pi * k / n) * r * (1 if k % 2 else 0.78), math.sin(2 * math.pi * k / n) * r * (1 if k % 2 else 0.78), z - (0.5 if k % 2 else 0)) for k in range(n)]
        verts = rim + [(0, 0, z + 5.0), (0, 0, z + 0.6)]
        faces = [(k, (k + 1) % n, n) for k in range(n)] + [((k + 1) % n, k, n + 1) for k in range(n)]
        g.add(verts, faces, greens[i])
        for row in range(5):
            f = row / 5
            count = int(34 * (1 - f * 0.75))
            for k in range(count):
                a = 2 * math.pi * (k + 0.5 * (row % 2)) / count
                rr = r * (1 - f) * 0.9
                p = Vector((math.cos(a) * rr, math.sin(a) * rr, z + 5.0 * f + 0.05))
                n = Vector((math.cos(a) * 5.0, math.sin(a) * 5.0, r))
                tuft(g, p, n, 1.25 - f * 0.55, shade(greens[i], 1.0 + 0.25 * f + rng.uniform(-0.1, 0.1)))
    return [g]


def lamp():
    body, glow = Group("x"), Group("x")
    tube(body, 0, 0.7, 1.1, 0.8, STONE[0], 8)
    tube(body, 0.7, 8.6, 0.28, 0.22, METAL, 8)
    for z in (1.2, 6.9, 8.4):
        tube(body, z, z + 0.25, 0.45, 0.45, METAL, 8)
    for a in (0, math.pi):
        body.beam((0, 0, 7.2), (math.cos(a) * 1.0, 0, 8.6), 0.14, 0.14, METAL, (0, 1, 0))
    glow.box((0, 0, 9.55), (1.05, 1.05, 1.5), GLOW, bevel=0.0)
    for x in (-0.58, 0.58):
        for y in (-0.58, 0.58):
            body.box((x, y, 9.55), (0.14, 0.14, 1.6), METAL)
    body.box((0, 0, 8.72), (1.45, 1.45, 0.2), METAL)
    tube(body, 10.3, 11.1, 1.15, 0.2, METAL, 4)
    body.blob((0, 0, 11.35), 0.28, hexc("E8B64A"))
    return [body, glow]


def stall(cloth):
    g = Group("x")
    g.box((0, 0, 1.5), (9, 4, 3.0), DOOR, bevel=0.18)
    g.box((0, -2.05, 1.5), (9.3, 0.25, 2.2), TIMBER, bevel=0.0)
    g.box((0, 0, 3.15), (9.6, 4.6, 0.3), TIMBER, bevel=0.0)
    for x in (-4.4, 4.4):
        for y in (-1.9, 1.9):
            top = 8.7 if y < 0 else 9.5
            g.box((x, y, top / 2), (0.45, 0.45, top), TIMBER_DARK, bevel=0.0)
    stripes = [hexc(cloth), hexc("F7F0E0")]
    for i in range(8):
        x0, x1 = -5.2 + i * 1.3, -3.9 + i * 1.3
        pts = [(-3.3, 8.2), (-1.6, 9.3), (0.4, 9.9), (2.6, 9.6)]
        for (ya, za), (yb, zb) in zip(pts, pts[1:]):
            g.add([(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb), (x0, ya, za - 0.18), (x1, ya, za - 0.18), (x1, yb, zb - 0.18), (x0, yb, zb - 0.18)],
                  [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], stripes[i % 2])
        g.add([(x0, -3.3, 8.2), (x1, -3.3, 8.2), ((x0 + x1) / 2, -3.45, 7.35)], [(0, 1, 2)], stripes[i % 2])
    goods = [hexc(c) for c in ("E4553C", "F5B93A", "7FB04A", "9B5CB0")]
    for i in range(4):
        x = -3.3 + i * 2.2
        g.box((x, -0.6, 3.55), (1.9, 2.2, 0.5), TIMBER, bevel=0.0)
        for k in range(8):
            g.blob((x + (k % 3 - 1) * 0.55, -1.25 + (k // 3) * 0.6, 3.95 + rng.uniform(0, 0.15)), 0.33, goods[i])
    return [g]


def barrel():
    g = Group("x")
    for z0, z1, r0, r1 in ((0, 1.5, 1.0, 1.25), (1.5, 3.0, 1.25, 1.0)):
        tube(g, z0, z1, r0, r1, DOOR, 12)
    for z, r in ((0.45, 1.13), (2.35, 1.13)):
        tube(g, z, z + 0.24, r, r, METAL, 12)
    tube(g, 3.0, 3.06, 0.82, 0.82, TIMBER_DARK, 12)
    return [g]


def crate():
    g = Group("x")
    g.box((0, 0, 1.2), (2.2, 2.2, 2.2), hexc("B07A48"), bevel=0.0)
    for x in (-1.12, 1.12):
        for y in (-1.12, 1.12):
            g.box((x, y, 1.2), (0.34, 0.34, 2.42), TIMBER, bevel=0.0)
    for z in (0.16, 2.24):
        for s in (-1.12, 1.12):
            g.box((0, s, z), (2.2, 0.3, 0.32), TIMBER, bevel=0.0)
            g.box((s, 0, z), (0.3, 2.2, 0.32), TIMBER, bevel=0.0)
    for y in (-1.14, 1.14):
        g.beam((-0.95, y, 0.35), (0.95, y, 2.05), 0.3, 0.14, TIMBER, (0, 1 if y > 0 else -1, 0), 0.0)
    return [g]


def bench():
    g = Group("x")
    for y in (-0.55, 0.0, 0.55):
        g.box((0, y, 1.55), (6.2, 0.45, 0.22), DOOR)
    for z in (2.4, 3.05):
        g.box((0, 0.95, z), (6.2, 0.2, 0.45), DOOR)
    for x in (-2.7, 2.7):
        g.box((x, -0.6, 0.75), (0.3, 0.3, 1.5), METAL)
        g.box((x, 0.85, 1.6), (0.3, 0.3, 3.2), METAL)
        g.box((x, 0.1, 1.35), (0.3, 1.8, 0.2), METAL)
    return [g]


def fence():
    g = Group("x")
    for x in (-5.0, 0.0, 5.0):
        g.box((x, 0, 1.75), (0.65, 0.65, 3.5), TIMBER, bevel=0.14)
        g.box((x, 0, 3.65), (0.85, 0.85, 0.3), TIMBER_DARK, bevel=0.0)
    for z in (1.3, 2.6):
        for a, b in ((-5.0, 0.0), (0.0, 5.0)):
            g.beam((a, 0, z + rng.uniform(-0.12, 0.12)), (b, 0, z + rng.uniform(-0.12, 0.12)), 0.45, 0.25, DOOR)
    return [g]


def bush():
    g = Group("x")
    for c, r in (((0, 0, 1.3), 1.9), ((1.6, 0.4, 0.9), 1.35), ((-1.5, -0.3, 0.9), 1.45), ((0.2, -1.3, 0.8), 1.1)):
        clump(g, c, r, LEAF, leaves=1.6)
    for i in range(9):
        a, k = i * 2.4, 0.6 + (i % 3) * 0.6
        g.blob((math.cos(a) * k * 1.6, math.sin(a) * k, 2.2 + rng.uniform(-0.3, 0.6)), 0.22, rng.choice(FLOWER))
    return [g]


def boulder(g, centre, radius, squash):
    """Flat facets cut at random planes, so it reads as stone and not as a soft ball."""
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=3, radius=radius)
    cuts = [(Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.3, 1))).normalized(), radius * rng.uniform(0.68, 0.86)) for _ in range(9)]
    for v in tmp.verts:
        for n, d in cuts:
            over = v.co.dot(n) - d
            if over > 0:
                v.co -= n * over
    c = Vector(centre)
    tmp.verts.ensure_lookup_table()
    verts = [c + Vector((v.co.x, v.co.y, v.co.z * squash)) for v in tmp.verts]
    faces = [tuple(v.index for v in f.verts) for f in tmp.faces]
    tmp.free()
    g.add(verts, faces, rng.choice(STONE))


def blade(g, p, lean, height, colour):
    side = Vector((-lean.y, lean.x, 0)).normalized() * 0.12
    back = Vector((lean.x, lean.y, 0)).normalized() * 0.08
    verts = [p - side, p + side, p + back, p + Vector((lean.x * height * 0.45, lean.y * height * 0.45, height))]
    g.add(verts, [(0, 2, 1), (0, 1, 3), (1, 2, 3), (2, 0, 3)], colour)


def rock():
    g = Group("x")
    for c, r, s in (((0, 0, 1.3), 2.4, 0.78), ((2.1, 0.5, 0.65), 1.35, 0.8), ((-1.8, -0.9, 0.45), 0.95, 0.75)):
        boulder(g, c, r, s)
    for k in range(9):
        a = k * 0.71
        base = Vector((math.cos(a) * 2.5, math.sin(a) * 1.9, 0.0))
        for i in range(5):
            lean = Vector((math.cos(a) + rng.uniform(-0.7, 0.7), math.sin(a) + rng.uniform(-0.7, 0.7), 0)).normalized()
            blade(g, base + Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), 0)), lean, rng.uniform(0.6, 1.2), rng.choice(LEAF))
    return [g]


assets = dict(houses)
assets.update({
    "TreeA": tree(LEAF),
    "Blossom": tree([hexc(c) for c in ("F2A0C4", "F8BCD6", "E987B3", "FFD3E4")]),
    "Pine": pine(),
    "Lamp": lamp(),
    "Stall": stall("D9534F"),
    "Barrel": barrel(),
    "Crate": crate(),
    "Bench": bench(),
    "Fence": fence(),
    "Bush": bush(),
    "Rock": rock(),
})

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
coll = bpy.data.collections.get("fae_kit")
if not coll:
    coll = bpy.data.collections.new("fae_kit")
    bpy.context.scene.collection.children.link(coll)

SUFFIX = {1: ["Body"], 2: ["Body", "Glow"], 3: ["Body", "Roof", "Glow"]}
total = {}
for i, (asset, groups) in enumerate(assets.items()):
    for group, part in zip(groups, SUFFIX[len(groups)]):
        group.name = f"{asset}_{part}"
        obj = group.build(coll)
        obj.location = ((i % 5) * 40, (i // 5) * 40, 0)
        obj.data.calc_loop_triangles()
        total[obj.name] = len(obj.data.loop_triangles)
print(total)
