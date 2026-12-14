"""The carved stone minotaur head over the world tree gate, facing -Y. Coordinates are relative to its middle.
Exec'd by spire.py, which calls minotaur(collection, origin)."""
import math
import random

import bmesh
import bpy
from mathutils import Vector, noise

TAU = math.tau
SCALE = 1.35


def srgb(h):
    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return Vector([lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)])


STONES = [srgb(c) for c in ("76727A", "6A6670", "838089", "716C6E")]
DEEP, CARVE = srgb("26232B"), srgb("3A363E")
HORN, HORN_TIP = srgb("8D877A"), srgb("4E4A45")
IRON, MOSS, VINE = srgb("4A464C"), srgb("49622F"), srgb("3F5A2C")
EERIE = srgb("D58CFF")


class Sculpt:
    def __init__(self, seed):
        self.bm = bmesh.new()
        self.col = self.bm.loops.layers.float_color.new("col")
        self.rng = random.Random(seed)

    def paint(self, faces, colour, moss=True):
        for f in faces:
            f.normal_update()
            c = colour * self.rng.uniform(0.9, 1.08)
            p = f.calc_center_median()
            if moss and f.normal.z > 0.35 and noise.noise(p * 0.07) > -0.1:
                c = c.lerp(MOSS, min(1.0, f.normal.z * 0.9))
            for loop in f.loops:
                loop[self.col] = (c.x, c.y, c.z, 1.0)

    def hull(self, points, colour=None, bevel=1.1, moss=True):
        """One chiselled block: the convex shell of the points, edges knocked off."""
        before = set(self.bm.faces)
        verts = [self.bm.verts.new(p) for p in points]
        made = bmesh.ops.convex_hull(self.bm, input=verts)
        unused = [v for v in made.get("geom_interior", []) if isinstance(v, bmesh.types.BMVert) and v.is_valid]
        if unused:
            bmesh.ops.delete(self.bm, geom=list(set(unused)), context="VERTS")
        faces = [f for f in self.bm.faces if f not in before]
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)
        if bevel:
            edges = list({e for f in faces for e in f.edges})
            bmesh.ops.bevel(self.bm, geom=edges, offset=bevel, segments=1, affect="EDGES", profile=0.5)
            faces = [f for f in self.bm.faces if f not in before]
        self.paint(faces, colour if colour is not None else self.rng.choice(STONES), moss)

    def pair(self, points, colour=None, bevel=1.1, moss=True):
        colour = colour if colour is not None else self.rng.choice(STONES)
        for s in (1, -1):
            self.hull([(s * x, y, z) for x, y, z in points], colour, bevel, moss)

    def tube(self, pts, radii, colour, n=8, moss=True):
        pts = [Vector(p) for p in pts]
        u = Vector((0.13, 1.0, 0.31))
        rings = []
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            u = (u - t * u.dot(t)).normalized()
            v = t.cross(u)
            rings.append([self.bm.verts.new(p + (u * math.cos(TAU * k / n) + v * math.sin(TAU * k / n)) * radii[i]) for k in range(n)])
        faces = [self.bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])) for a, b in zip(rings, rings[1:]) for k in range(n)]
        faces += [self.bm.faces.new(list(reversed(rings[0]))), self.bm.faces.new(rings[-1])]
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)
        self.paint(faces, colour, moss)

    def finish(self, name, coll, origin):
        for v in self.bm.verts:
            v.co = v.co * SCALE + origin
        mesh = bpy.data.meshes.new(name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        obj = bpy.data.objects.new(name, mesh)
        coll.objects.link(obj)
        return obj


def curve(keys, steps):
    keys = [Vector(k) for k in keys]
    ends = [keys[0] * 2 - keys[1]] + keys + [keys[-1] * 2 - keys[-2]]
    out = []
    for i in range(steps + 1):
        f = i / steps * (len(keys) - 1)
        j = min(int(f), len(keys) - 2)
        t = f - j
        p0, p1, p2, p3 = ends[j:j + 4]
        out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    return out


def mirrored(points):
    return points + [(-x, y, z) for x, y, z in points if x]


def head(g):
    g.hull(mirrored([(38, 0, 28), (44, 0, 0), (30, 0, -30), (20, 32, 30), (30, 32, -30), (0, -20, 36), (24, -20, 30), (34, -18, -8), (22, -24, -30), (0, -28, 0)]))
    # forehead: a diamond boss between two plates
    g.hull(mirrored([(0, -40, 40), (11, -32, 26), (0, -45, 18), (0, -18, 48), (14, -20, 34), (0, -30, 10)]), STONES[2])
    g.pair([(4, -34, 18), (12, -31, 40), (30, -18, 38), (38, -14, 22), (20, -31, 18), (20, -10, 46), (6, -22, 36)])
    # brows that dive to the middle: the scowl
    g.pair([(2, -47, 4), (3, -38, 18), (22, -47, 16), (40, -32, 31), (46, -16, 36), (44, -30, 20), (20, -26, 24), (10, -48, 8)], STONES[2], 1.4)
    g.pair([(5, -35, 9), (36, -28, 22), (34, -30, -2), (10, -38, -5), (20, -18, 6)], DEEP, 0, False)
    g.pair([(22, -32, -5), (40, -26, 3), (48, -4, -8), (38, -18, -32), (20, -38, -24), (24, -4, -36), (42, -2, 16)])
    g.pair([(36, -22, -6), (46, -8, 4), (50, 2, -14), (38, -16, -24)], STONES[1])
    # long broad muzzle
    g.hull(mirrored([(9, -45, 9), (15, -40, -4), (15, -64, -24), (8, -66, -17), (20, -24, -18), (0, -52, 9), (0, -68, -16)]), STONES[0])
    g.pair([(3, -52, -2), (10, -50, -4), (13, -62, -20), (4, -66, -18), (4, -44, -6)], STONES[2], 0.7)
    g.hull(mirrored([(24, -56, -26), (28, -48, -44), (18, -70, -28), (20, -68, -50), (20, -30, -30), (22, -34, -52), (0, -73, -26), (0, -72, -50)]), STONES[1], 1.6)
    g.pair([(8, -68, -28), (24, -64, -28), (30, -52, -42), (22, -74, -42), (11, -74, -45), (20, -50, -24)], STONES[2], 1.3)
    g.pair([(13, -76, -34), (20, -74.5, -34), (21, -74.5, -40), (15, -76.5, -42), (16, -66, -37)], DEEP, 0, False)
    # closed, turned-down mouth and a heavy chin
    g.pair([(0, -74, -49), (16, -72, -52), (25, -52, -58), (24, -50, -54), (15, -70, -48), (0, -66, -53)], DEEP, 0, False)
    g.hull(mirrored([(17, -64, -56), (13, -56, -70), (22, -30, -56), (15, -24, -68), (0, -70, -57), (0, -60, -72), (20, -44, -53)]), STONES[0], 1.6)
    g.pair([(20, -32, -32), (38, -12, -28), (32, -6, -56), (18, -32, -60), (22, -2, -40)], STONES[3])
    g.hull(mirrored([(36, 20, -20), (28, 32, -72), (24, -8, -64), (32, 8, -8), (0, 36, -40), (0, -14, -70)]), STONES[1])
    # pointed ears
    g.pair([(40, -8, 3), (46, 8, 12), (78, -2, -8), (50, -13, -13), (44, 8, -14)])
    g.pair([(47, -12, 1), (68, -7, -6), (52, -15, -9), (56, -4, -3)], CARVE, 0, False)
    # a crown of chips
    for x, z, tx, tz in ((0, 42, 0, 68), (13, 42, 18, 62), (26, 40, 34, 56), (37, 33, 50, 42)):
        for s in (1, -1) if x else (1,):
            g.hull([(s * (x - 4), -20, z - 3), (s * (x + 5), -18, z - 4), (s * x, -10, z - 2), (s * x, -24, z - 4), (s * tx, -22, tz)], STONES[3], 0.5)
    # carved lines on the cheeks
    for s in (1, -1):
        for a, b in (((24, -39, -8), (36, -29, -14)), ((36, -29, -14), (30, -33, -24)), ((8, -39, 34), (20, -34, 31)), ((20, -34, 31), (22, -35, 22))):
            g.tube([(s * a[0], a[1], a[2]), (s * b[0], b[1], b[2])], [1.1, 1.1], CARVE, 4, False)


def key_band(g, path, radii, first, last, repeats=6):
    """A raised meander carved round the horn between two collars."""
    def at(t, angle, lift):
        i = min(int(t), len(path) - 2)
        f = t - i
        p = path[i].lerp(path[i + 1], f)
        axis = (path[i + 1] - path[i]).normalized()
        u = axis.orthogonal().normalized()
        v = axis.cross(u)
        r = radii[i] * (1 - f) + radii[i + 1] * f + lift
        return p + (u * math.cos(angle) + v * math.sin(angle)) * r

    for edge in (first, last):
        ends = [path[edge].lerp(path[edge - 1], 0.5), path[edge].lerp(path[edge + 1], 0.5)]
        g.tube(ends, [radii[edge] + 2.4] * 2, STONES[3], 8, False)
    low, high = first + 1.0, last - 1.0
    key = ((0.0, 0.0), (1.0, 0.0), (1.0, 0.7), (0.4, 0.7), (0.4, 0.35), (0.65, 0.35))
    for k in range(repeats):
        start = TAU * k / repeats
        pts = [at(low + (high - low) * h, start + TAU / repeats * w * 0.95, 0.9) for h, w in key]
        for a, b in zip(pts, pts[1:]):
            g.tube([a, b], [0.9, 0.9], CARVE, 4, False)


def horn_path(s):
    return curve([(s * 28, 2, 30), (s * 60, 0, 37), (s * 100, -4, 34), (s * 138, -10, 40), (s * 165, -18, 63), (s * 172, -26, 100)], 40)


def horns(g):
    radii = [16 * (1 - i / 40) ** 0.6 + 0.5 for i in range(41)]
    for s in (-1, 1):
        path = horn_path(s)
        g.tube(path[:28], radii[:28], HORN, 9)
        g.tube(path[27:34], radii[27:34], HORN.lerp(HORN_TIP, 0.4), 9)
        g.tube(path[33:], radii[33:], HORN_TIP, 9)
        g.tube(path[:3], [radii[0] + 4] * 3, STONES[1], 9)
        key_band(g, path, radii, 8, 16)
        key_band(g, path, radii, 22, 28)


def dressing(g, rng):
    """The ring through the nose and the creepers the tree has hung on him."""
    ring = [(math.cos(TAU * i / 24) * 17, -77 + math.sin(TAU * i / 24) * 2, -57 + math.sin(TAU * i / 24) * 17) for i in range(25)]
    g.tube(ring, [3.6] * 25, IRON, 8, False)
    for s in (-1, 1):
        path = horn_path(s)
        # wound round the horn
        for start, turns in ((5, 2), (19, 2.5)):
            coil = []
            for i in range(30):
                t = start + i / 29 * 7
                p = path[int(t)].lerp(path[int(t) + 1], t - int(t))
                a = i / 29 * turns * TAU
                r = 16 * (1 - t / 40) ** 0.6 + 2.2
                coil.append(p + Vector((0, math.cos(a) * r, math.sin(a) * r)))
            g.tube(coil, [1.4] * 30, VINE, 5, False)
        for at, drop in ((9, 34), (15, 62), (21, 40), (27, 74), (32, 36)):
            top = path[at] - Vector((0, 8, 6))
            hang = curve([top, top + Vector((s * rng.uniform(-6, 6), -3, -drop * 0.5)), top + Vector((s * rng.uniform(-9, 9), 0, -drop))], 7)
            g.tube(hang, [1.7 - i * 0.15 for i in range(8)], VINE, 5, False)
            for p in hang[1::2]:
                leaf = p + Vector((rng.uniform(-4, 4), -2, 0))
                g.hull([leaf + Vector(v) for v in ((-4, 0, 0), (0, -1.5, 2.2), (4, 0, 0), (0, 0, -2.6), (0, 1.5, 0))], MOSS, 0, False)


def eyes(g):
    g.pair([(8, -40, 0), (15, -44, 8), (34, -36, 16), (28, -39, 5), (16, -43, -2), (20, -32, 6)], EERIE, 0, False)


def minotaur(coll, origin):
    origin = Vector(origin)
    made = []
    for name, seed, build in (
        ("Minotaur_Body", 3, head),
        ("MinotaurHorn_Body", 5, horns),
        ("MinotaurGear_Body", 7, lambda g: dressing(g, random.Random(9))),
        ("MinotaurGlow_Body", 11, eyes),
    ):
        g = Sculpt(seed)
        build(g)
        made.append(g.finish(name, coll, origin))
    return made
