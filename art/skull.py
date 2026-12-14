"""The three-eyed demon skull over the world tree gate, facing -Y. Coordinates are relative to its middle.
Exec'd by spire.py, which calls skull(collection, origin)."""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

TAU = math.tau
SCALE = 1.35


def srgb(h):
    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return Vector([lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)])


BONES = [srgb(c) for c in ("B7AF9E", "ADA594", "C1B9A8", "A59E90")]
RIM, AGED = srgb("CFC7B4"), srgb("7E7566")
HOLLOW, DEEP = srgb("3A3330"), srgb("121014")
TOOTH, HORN, HORN_TIP = srgb("D6CCB2"), srgb("9C917E"), srgb("4A433B")
MOSS, VINE = srgb("49622F"), srgb("3F5A2C")
EERIE = srgb("C47BFF")

# socket: centre, radii
SOCKETS = [
    ((-26, -52, 0), (19, 26, 16)),
    ((26, -52, 0), (19, 26, 16)),
    ((0, -56, 44), (13, 20, 14)),
]
NOSE = [((-5, -68, -24), (6.5, 22, 13)), ((5, -68, -24), (6.5, 22, 13))]
TEMPLES = [((-64, -18, -8), (15, 30, 17)), ((64, -18, -8), (15, 30, 17))]


class Sculpt:
    def __init__(self, seed):
        self.bm = bmesh.new()
        self.col = self.bm.loops.layers.float_color.new("col")
        self.rng = random.Random(seed)

    def paint(self, faces, colour, moss=True):
        for f in faces:
            f.normal_update()
            c = colour * self.rng.uniform(0.92, 1.06)
            p = f.calc_center_median()
            if moss and f.normal.z > 0.5 and noise.noise(p * 0.05) > 0.12:
                c = c.lerp(MOSS, 0.75)
            for loop in f.loops:
                loop[self.col] = (c.x, c.y, c.z, 1.0)

    def tube(self, pts, radii, colour, n=8, moss=True, jag=0.0):
        pts = [Vector(p) for p in pts]
        u = Vector((0.13, 1.0, 0.31))
        rings = []
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            u = (u - t * u.dot(t)).normalized()
            v = t.cross(u)
            ring = [p + (u * math.cos(TAU * k / n) + v * math.sin(TAU * k / n)) * radii[i] for k in range(n)]
            if jag and i == len(pts) - 1:
                ring = [q + t * self.rng.uniform(-jag, jag) for q in ring]
            rings.append([self.bm.verts.new(q) for q in ring])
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


def ellipsoid(bm, centre, radii, subdiv=4):
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1, matrix=Matrix.LocRotScale(Vector(centre), None, Vector(radii)))


def inside(p, centre, radii):
    return sum(((p[i] - centre[i]) / radii[i]) ** 2 for i in range(3)) ** 0.5


def temporary(coll, name, bm):
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    return obj


def evaluated(obj):
    """The mesh with its modifiers applied; drops the object."""
    mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(obj)
    return mesh


def bone_mesh(coll):
    """Balls fused into one skull, then the sockets carved out of it."""
    bm = bmesh.new()
    for centre, radii in (
        ((0, -6, 24), (62, 48, 56)),
        ((0, 6, 6), (56, 42, 46)),
        ((-44, -36, -18), (19, 19, 15)),
        ((44, -36, -18), (19, 19, 15)),
        ((-30, -44, 18), (24, 17, 11)),
        ((30, -44, 18), (24, 17, 11)),
        ((0, -40, 14), (16, 18, 18)),
        ((0, -38, -30), (33, 30, 24)),
        ((0, -40, -44), (35, 28, 12)),
    ):
        ellipsoid(bm, centre, radii)
    obj = temporary(coll, "skull_union", bm)
    remesh = obj.modifiers.new("remesh", "REMESH")
    remesh.mode, remesh.voxel_size = "VOXEL", 2.0
    obj = temporary(coll, "skull_bone", bmesh_from(evaluated(obj)))
    cutters = []
    for i, (centre, radii) in enumerate(SOCKETS + NOSE + TEMPLES):
        bm = bmesh.new()
        ellipsoid(bm, centre, radii, 3)
        cutter = temporary(coll, f"cutter{i}", bm)
        carve = obj.modifiers.new(f"carve{i}", "BOOLEAN")
        carve.operation, carve.object, carve.solver = "DIFFERENCE", cutter, "EXACT"
        cutters.append(cutter)
    mesh = evaluated(obj)
    for cutter in cutters:
        bpy.data.objects.remove(cutter)
    mesh.calc_loop_triangles()
    ratio = 8500 / len(mesh.loop_triangles)
    # facets the size of the rest of the tower
    obj = temporary(coll, "skull_slim", bmesh_from(mesh))
    obj.modifiers.new("slim", "DECIMATE").ratio = ratio
    return evaluated(obj)


def bmesh_from(mesh):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bpy.data.meshes.remove(mesh)
    return bm


def head(g, coll):
    mesh = bone_mesh(coll)
    g.bm.from_mesh(mesh)
    bpy.data.meshes.remove(mesh)
    g.col = g.bm.loops.layers.float_color["col"]
    g.bm.normal_update()
    for f in list(g.bm.faces):
        p = f.calc_center_median()
        hole = min(inside(p, c, r) for c, r in SOCKETS + NOSE)
        if hole < 1.12:
            g.paint([f], DEEP if p.y > -34 else HOLLOW, False)
        elif min(inside(p, c, r) for c, r in TEMPLES) < 1.1:
            g.paint([f], AGED, False)
        else:
            tone = BONES[int((noise.noise(p * 0.035) + 1) * 2) % len(BONES)]
            g.paint([f], tone.lerp(AGED, max(0.0, noise.noise(p * 0.08 + Vector((7, 0, 0))))))
    surface = BVHTree.FromBMesh(g.bm)

    def front(x, z):
        hit = surface.ray_cast(Vector((x, -200, z)), Vector((0, 1, 0)))[0]
        return hit.y if hit else -30

    # a raised lip round every socket
    for (cx, _, cz), (rx, _, rz) in SOCKETS:
        ring = [(cx + math.cos(TAU * i / 20) * rx * 1.08, cz + math.sin(TAU * i / 20) * rz * 1.08) for i in range(21)]
        g.tube([(x, front(x, z) - 0.5, z) for x, z in ring], [3.4] * 21, RIM, 6, False)


def teeth(g):
    """The upper row, hanging over the arch; long fangs either side."""
    for i in range(-6, 7):
        x = i * 4.9
        y = -68 + (x / 32) ** 2 * 24
        fang = abs(i) == 3
        length = 30 if fang else 17 - abs(i) * 0.9 + g.rng.uniform(-2, 2)
        width = 4.2 if fang else 2.6
        lean = i * 0.25
        path = curve([(x, y + 4, -46), (x + lean, y - 1, -52 - length * 0.35), (x + lean * 2, y + 2, -50 - length)], 6)
        g.tube(path, [width * (1 - k / 7) + 0.4 for k in range(7)], TOOTH, 6, False)


def horns(g):
    for s in (-1, 1):
        keys = [(s * 46, -4, 40), (s * 88, -8, 28), (s * 122, -16, 46), (s * 128, -24, 88), (s * 110, -30, 120), (s * 86, -34, 136)]
        path = curve(keys, 30)
        radii = [23 * (1 - i / 30) ** 0.55 + 1.2 for i in range(31)]
        snapped = s == -1
        end = 25 if snapped else 30
        g.tube(path[:end - 8], radii[:end - 8], HORN, 10)
        g.tube(path[end - 9:end + 1], radii[end - 9:end + 1], HORN.lerp(HORN_TIP, 0.55), 10, True, 5.0 if snapped else 0.0)
        for i in range(3, end - 2, 3):
            g.tube([path[i], path[i].lerp(path[i + 1], 0.55)], [radii[i] + 1.8, radii[i] + 0.4], AGED, 10, False)


def spikes(g, rng):
    """Old ribs driven out of the trunk round the skull, hung with creepers."""
    for s in (-1, 1):
        for root, mid, tip, r in (
            ((48, 22, 4), (98, 0, 6), (136, -26, -12), 9),
            ((46, 24, -20), (92, -4, -28), (116, -34, -60), 8),
            ((40, 22, -40), (68, -8, -58), (74, -40, -92), 6.5),
            ((54, 30, 26), (92, 20, 22), (120, 6, 12), 6),
        ):
            path = curve([(s * x, y, z) for x, y, z in (root, mid, tip)], 10)
            g.tube(path, [r * (1 - i / 10) ** 0.8 + 0.5 for i in range(11)], AGED.lerp(TOOTH, 0.35), 7)
        for x, y, z, drop in ((100, -14, 0, 44), (120, -22, -4, 30), (88, -20, -30, 56), (112, -18, 44, 70)):
            top = Vector((s * x, y, z))
            hang = curve([top, top + Vector((s * rng.uniform(-5, 5), -4, -drop * 0.5)), top + Vector((s * rng.uniform(-8, 8), -2, -drop))], 7)
            g.tube(hang, [1.6 - i * 0.14 for i in range(8)], VINE, 5, False)


def glow(g):
    """A violet ember far back in each socket."""
    for (cx, _, cz), (rx, _, _) in SOCKETS:
        before = set(g.bm.faces)
        ellipsoid(g.bm, (cx, -30, cz), (rx * 0.3, 3, rx * 0.3), 2)
        g.paint([f for f in g.bm.faces if f not in before], EERIE, False)


def skull(coll, origin):
    origin = Vector(origin)
    made = []
    for name, seed, build in (
        ("Skull_Body", 3, lambda g: head(g, coll)),
        ("SkullTeeth_Body", 4, teeth),
        ("SkullHorn_Body", 5, horns),
        ("SkullSpikes_Body", 7, lambda g: spikes(g, random.Random(9))),
        ("SkullGlow_Body", 11, glow),
    ):
        g = Sculpt(seed)
        build(g)
        made.append(g.finish(name, coll, origin))
    return made
