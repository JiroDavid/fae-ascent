"""Shared by dground.py and dgreen.py (density pass job 6): mesh groups that roll over before 15000 triangles, closed
primitives, and the City of Aster palette as linear colours. World coordinates throughout (Blender x, y, z; Roblox = -x, z, y)."""
import json
import math
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
sys.path.insert(0, ART + r"\plan")
import fterrain as T  # noqa: E402

exec(open(ART + r"\city_palette.py").read(), globals())
LAYOUT = json.load(open(ART + r"\plan\dground_layout.json"))
PI = math.pi


def hexc(h):
    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (lin(int(h[0:2], 16) / 255), lin(int(h[2:4], 16) / 255), lin(int(h[4:6], 16) / 255), 1.0)


def tints(*codes):
    return [hexc(c) for c in codes]


def shade(col, k):
    """A darker or lighter tint of one palette colour (same family)."""
    return (min(col[0] * k, 1.0), min(col[1] * k, 1.0), min(col[2] * k, 1.0), 1.0)


STONE = tints(*CITY_STONE)
STONE_D = tints(*CITY_STONE_DARK)
TRIM = tints(*CITY_TRIM)
PAVE = tints(*CITY_PAVE)
TERRA = tints(*CITY_TERRA)
TEAL = tints(*CITY_TEAL)
TEAL_D = tints(*CITY_TEAL_DARK)
TIMBER = tints(*CITY_TIMBER)
TIMBER_D = tints(*CITY_TIMBER_DARK)
LAWN = tints(*CITY_LAWN)
PLASTER = tints(*CITY_PLASTER)
NAVY, GOLD, WINE, IRON = hexc(CITY_NAVY), hexc(CITY_GOLD), hexc(CITY_WINE), hexc(CITY_IRON)
WATER = TEAL[3]
CRYSTAL = TEAL[1]


class Group:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.col = self.bm.loops.layers.float_color.new("col")
        self.tris = 0

    def add(self, verts, faces, colour, cols=None):
        vs = [self.bm.verts.new(v) for v in verts]
        fs = []
        for k, f in enumerate(faces):
            try:
                face = self.bm.faces.new([vs[i] for i in f])
            except ValueError:
                continue
            fs.append((face, cols[k] if cols else colour))
        bmesh.ops.recalc_face_normals(self.bm, faces=[f for f, _ in fs])
        for f, c in fs:
            for loop in f.loops:
                loop[self.col] = c
        self.tris += sum(len(f) - 2 for f in faces)

    def build(self, coll):
        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        obj = bpy.data.objects.new(self.name, mesh)
        coll.objects.link(obj)
        return obj


class Bins:
    """One mesh per (zone, kind), a new one before it would pass the triangle limit; never merged across zones."""
    LIMIT = 11000

    def __init__(self, prefix):
        self.prefix, self.parts = prefix, {}

    def get(self, zone, kind, tris=0):
        lst = self.parts.setdefault((zone, kind), [])
        if not lst or (lst[-1].tris + tris > self.LIMIT and lst[-1].tris > 0):
            lst.append(Group(f"{self.prefix}_{zone}_{kind}_{len(lst) + 1}"))
        return lst[-1]

    def publish(self):
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        coll = bpy.data.collections.get("fae_kit") or bpy.data.collections.new("fae_kit")
        if coll.name not in bpy.context.scene.collection.children:
            bpy.context.scene.collection.children.link(coll)
        made, total = [], 0
        for key in sorted(self.parts):
            for g in self.parts[key]:
                if not g.bm.faces:
                    g.bm.free()
                    continue
                counted = g.tris
                o = g.build(coll)
                o.data.calc_loop_triangles()
                t = len(o.data.loop_triangles)
                if t > counted + 50:
                    print("TRIS more than counted", o.name, counted, t, len(o.data.polygons), max(len(p.vertices) for p in o.data.polygons))
                assert t < 15000, (o.name, t)
                total += t
                made.append(o)
        return made, total


def box(g, c, size, colour, yaw=0.0, cols=None, rot=None):
    """Closed box; cols: bottom, top, -y, +y, -x, +x."""
    m = rot or Matrix.Rotation(yaw, 3, "Z")
    hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
    c = Vector(c)
    verts = [c + m @ Vector((sx * hx, sy * hy, sz * hz)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    faces = [(0, 2, 6, 4), (1, 5, 7, 3), (0, 4, 5, 1), (2, 3, 7, 6), (0, 1, 3, 2), (4, 6, 7, 5)]
    g.add(verts, faces, colour, cols)


def beam(g, a, b, w, d, colour, up=(0, 0, 1)):
    a, b = Vector(a), Vector(b)
    x = (b - a)
    L = x.length
    x.normalize()
    u = Vector(up)
    if abs(u.dot(x)) > 0.95:
        u = Vector((1, 0, 0)) if abs(x.x) < 0.9 else Vector((0, 1, 0))
    y = u.cross(x).normalized()
    z = x.cross(y)
    m = Matrix((x, y, z)).transposed()
    box(g, (a + b) / 2, (L, w, d), colour, rot=m)


def revolve(g, prof, colour, n=12, cx=0.0, cy=0.0, z=0.0, phase=0.0, cols=None, sx=1.0, sy=1.0, closed=False):
    """Closed solid of revolution: profile (r, z) from the axis round and back to the axis (r=0 ends become poles),
    or a closed ring profile (closed=True) that never touches the axis."""
    verts, idx, poles = [], [], {}
    for j in range(n):
        t = phase + 2 * PI * j / n
        row = []
        for i, (r, pz) in enumerate(prof):
            if r <= 1e-6:
                if i not in poles:
                    poles[i] = len(verts)
                    verts.append((cx, cy, pz + z))
                row.append(poles[i])
            else:
                row.append(len(verts))
                verts.append((cx + r * math.cos(t) * sx, cy + r * math.sin(t) * sy, pz + z))
        idx.append(row)
    faces, fc = [], []
    k = len(prof)
    for j in range(n):
        p, q = idx[j], idx[(j + 1) % n]
        for i in range(k if closed else k - 1):
            i2 = (i + 1) % k
            f = []
            for v in (p[i], p[i2], q[i2], q[i]):
                if v not in f:
                    f.append(v)
            if len(f) >= 3:
                faces.append(tuple(f))
                fc.append(cols[i] if cols else colour)
    g.add(verts, faces, colour, fc)


def prism_xy(g, ring, z0, z1, colour, cols=None):
    """Vertical prism from a convex (x, y) outline."""
    n = len(ring)
    verts = [(x, y, z0) for x, y in ring] + [(x, y, z1) for x, y in ring]
    faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    g.add(verts, faces, colour, cols)


def sweep(g, pts, wide, thick, colour, sides=6):
    rings = []
    for i, p in enumerate(pts):
        p = Vector(p)
        d = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        side = d.cross(Vector((0, 0, 1)))
        side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0))
        up = side.cross(d).normalized()
        rings.append([p + side * math.cos(2 * PI * s / sides) * wide / 2 + up * math.sin(2 * PI * s / sides) * thick / 2 for s in range(sides)])
    verts = [v for r in rings for v in r]
    faces = [(i * sides + s, i * sides + (s + 1) % sides, (i + 1) * sides + (s + 1) % sides, (i + 1) * sides + s) for i in range(len(rings) - 1) for s in range(sides)]
    faces += [tuple(range(sides - 1, -1, -1)), tuple(range((len(rings) - 1) * sides, len(rings) * sides))]
    g.add(verts, faces, colour)


def crystal(g, c, r, hgt, colour, yaw=0.0, sides=6):
    """A mana crystal: a long faceted bipyramid."""
    cx, cy, cz = c
    ring = [(cx + math.cos(yaw + 2 * PI * i / sides) * r, cy + math.sin(yaw + 2 * PI * i / sides) * r, cz) for i in range(sides)]
    verts = ring + [(cx, cy, cz + hgt * 0.65), (cx, cy, cz - hgt * 0.35)]
    faces = [(i, (i + 1) % sides, sides) for i in range(sides)] + [((i + 1) % sides, i, sides + 1) for i in range(sides)]
    g.add(verts, faces, colour)


def star(g, c, r_tip, r_notch, thick, colour, n=5, yaw=0.0):
    """A faceted star standing upright, facing along yaw."""
    cx, cy, cz = c
    fx, fy = math.cos(yaw), math.sin(yaw)
    pts = []
    for i in range(2 * n):
        rr = r_tip if i % 2 == 0 else r_notch
        a = PI / 2 + PI * i / n
        u, w = math.cos(a) * rr, math.sin(a) * rr
        pts.append((cx - fy * u, cy + fx * u, cz + w))
    k = len(pts)
    verts = pts + [(cx + fx * thick, cy + fy * thick, cz), (cx - fx * thick, cy - fy * thick, cz)]
    faces = [(i, (i + 1) % k, k) for i in range(k)] + [((i + 1) % k, i, k + 1) for i in range(k)]
    g.add(verts, faces, colour)


def blob(g, c, r, colour, squash=1.0, sub=1, rnd=None, jitter=0.0, cols=None):
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=sub, radius=r)
    tmp.verts.ensure_lookup_table()
    c = Vector(c)
    verts = []
    for v in tmp.verts:
        k = 1 + (rnd.uniform(-jitter, jitter) if rnd else 0.0)
        verts.append(c + Vector((v.co.x * k, v.co.y * k, v.co.z * k * squash)))
    faces = [tuple(v.index for v in f.verts) for f in tmp.faces]
    tmp.free()
    fc = None
    if cols:
        fc = [cols(sum((verts[i] for i in f), Vector()) / 3) for f in faces]
    g.add(verts, faces, colour, fc)


def h(x, y):
    return T.h(x, y)
