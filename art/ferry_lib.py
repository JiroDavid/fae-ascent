"""Shape helpers for art/ferry.py. A Piece holds one mesh per material (named <Piece>__<Material>), the way the
dockside kit does, plus the solids a player can touch: plain boxes, exact in Roblox where a wrapped mesh is not."""
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "out", "tex")

# kind: (preview texture, studs per tile, how strong the texture shows, Roblox material, material variant)
# a variant multiplies its own dark picture, the engine's own materials take the colour nearly as given
KINDS = {
    "plank": ("plank", 11.2, "raw", "WoodPlanks", "FA_plank"),
    "wood": ("plank", 9.0, 0.75, "WoodPlanks", ""),
    "grain": ("bark", 5.0, 0.6, "Wood", ""),
    "bark": ("bark", 9.6, "raw", "Wood", "FA_bark"),
    "limestone": ("stone", 9.0, 0.35, "Limestone", ""),
    "slate": ("slate", 8.0, 0.8, "Slate", ""),
    "basalt": ("rock", 9.0, 0.8, "Basalt", ""),
    "rope": ("bark", 1.6, 0.6, "Fabric", ""),
    "cloth": (None, 0, 0, "Fabric", ""),
    "metal": (None, 0, 0, "Metal", ""),
    "smooth": (None, 0, 0, "SmoothPlastic", ""),
    "neon": (None, 0, 0, "Neon", ""),
}
AVERAGE = {"plank": (96, 75, 57), "bark": (95, 86, 64), "stone": (77, 66, 48), "slate": (144, 134, 117), "rock": (131, 105, 80)}


def linear(c):
    return [(v / 255) ** 2.2 for v in c] + [1]


def material(name, colour, kind):
    key = "%s_%02X%02X%02X_%s" % (name, *colour, kind)
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tex, tile, strength, _, _ = KINDS[kind]
    col = linear(colour)
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = 0.32 if kind == "metal" else 0.85
    b.inputs["Metallic"].default_value = 0.75 if kind == "metal" else 0
    if kind == "neon":
        b.inputs["Emission Color"].default_value = col
        b.inputs["Emission Strength"].default_value = 1.6
    if not tex:
        return m
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    scale = nt.nodes.new("ShaderNodeVectorMath")
    scale.operation = "SCALE"
    scale.inputs["Scale"].default_value = 1 / tile
    nt.links.new(geo.outputs["Position"], scale.inputs[0])
    img = nt.nodes.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(os.path.join(TEX, tex + "_color.jpg"), check_existing=True)
    img.projection, img.projection_blend = "BOX", 0.15
    nt.links.new(scale.outputs[0], img.inputs["Vector"])
    source = img.outputs["Color"]
    if strength != "raw":
        # the picture evened out to its average, so only its grain shows
        even = nt.nodes.new("ShaderNodeVectorMath")
        even.operation = "DIVIDE"
        nt.links.new(source, even.inputs[0])
        even.inputs[1].default_value = linear(AVERAGE[tex])[:3]
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "VECTOR"
        mix.inputs[0].default_value = strength
        mix.inputs[4].default_value = (1, 1, 1)
        nt.links.new(even.outputs[0], mix.inputs[5])
        source = mix.outputs[1]
    times = nt.nodes.new("ShaderNodeVectorMath")
    times.operation = "MULTIPLY"
    nt.links.new(source, times.inputs[0])
    times.inputs[1].default_value = col[:3]
    nt.links.new(times.outputs[0], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.5
    bump.inputs["Distance"].default_value = 0.2
    nt.links.new(img.outputs["Color"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def frame(o, u, v):
    """matrix whose x is u, y is v and z their normal, standing at o"""
    u, v = Vector(u).normalized(), Vector(v)
    n = u.cross(v).normalized()
    v = n.cross(u)
    m = Matrix((u, v, n)).transposed().to_4x4()
    m.translation = Vector(o)
    return m


def turn(rz=0, ry=0, rx=0):
    return Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X")


class Piece:
    def __init__(self, name, loose=False):
        self.name = name
        self.loose = loose
        self.mats = {}
        self.solids = []

    def add(self, mat, verts, faces):
        vs, fs = self.mats.setdefault(mat, ([], []))
        base = len(vs)
        vs += [Vector(v) for v in verts]
        fs += [[i + base for i in f] for f in faces]

    def take(self, mat, bm, m=None):
        bm.verts.index_update()
        self.add(mat, [(m @ v.co if m else v.co.copy()) for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces])
        bm.free()

    def box(self, mat, size, pos, m=None, bevel=0.0, solid=False, taper=None):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        if taper:
            for v in bm.verts:
                if v.co.z > 0:
                    v.co.x *= taper[0]
                    v.co.y *= taper[1]
        if bevel:
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=1, affect="EDGES", profile=0.5)
        at = Matrix.Translation(pos) @ (m or Matrix())
        self.take(mat, bm, at)
        if solid:
            self.solid(size, pos, m)

    def solid(self, size, pos, m=None, shape="box"):
        self.solids.append((shape, tuple(size), Matrix.Translation(pos) @ (m or Matrix())))

    def beam(self, mat, a, b, w, h=None, up=(0, 0, 1), bevel=0.0, solid=False):
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        side = Vector(up).cross(d)
        if side.length < 1e-4:
            side = Vector((1, 0, 0)).cross(d)
        side.normalize()
        m = Matrix((d, side, d.cross(side))).transposed().to_4x4()
        self.box(mat, ((b - a).length, w, h or w), (a + b) / 2, m, bevel, solid)

    def tube(self, mat, points, radii, sides=8, squash=1.0):
        points = [Vector(p) for p in points]
        if not isinstance(radii, (list, tuple)):
            radii = [radii] * len(points)
        verts, faces = [], []
        a = None
        for i, (p, r) in enumerate(zip(points, radii)):
            d = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
            # the ring is carried along the curve, so the tube never twists
            a = d.orthogonal().normalized() if a is None else (a - d * a.dot(d)).normalized()
            b = d.cross(a)
            for k in range(sides):
                t = k / sides * math.tau
                verts.append(p + (a * math.cos(t) + b * math.sin(t) * squash) * r)
        for i in range(len(points) - 1):
            for k in range(sides):
                n = (k + 1) % sides
                faces.append([i * sides + k, i * sides + n, (i + 1) * sides + n, (i + 1) * sides + k])
        faces.append(list(range(sides - 1, -1, -1)))
        faces.append([(len(points) - 1) * sides + k for k in range(sides)])
        self.add(mat, verts, faces)

    def lathe(self, mat, profile, pos=(0, 0, 0), m=None, sides=16, shape=None, closed=False):
        """profile [(radius, height)] turned about z; shape(angle, i) scales the radius. closed joins last to first"""
        at = Matrix.Translation(pos) @ (m or Matrix())
        verts, faces = [], []
        for i, (r, z) in enumerate(profile):
            for k in range(sides):
                t = (k + 0.5) / sides * math.tau
                rr = r * (shape(t, i) if shape else 1)
                verts.append(at @ Vector((math.cos(t) * rr, math.sin(t) * rr, z)))
        rows = len(profile)
        for i in range(rows if closed else rows - 1):
            for k in range(sides):
                n = (k + 1) % sides
                j = (i + 1) % rows
                faces.append([i * sides + k, i * sides + n, j * sides + n, j * sides + k])
        if not closed:
            faces.append(list(range(sides - 1, -1, -1)))
            faces.append([(rows - 1) * sides + k for k in range(sides)])
        self.add(mat, verts, faces)

    def prism(self, mat, outline, thick, m, bevel=0.0):
        """a flat outline [(u, v)] given thickness, centred on the frame's plane"""
        bm = bmesh.new()
        low = [bm.verts.new((u, v, -thick / 2)) for u, v in outline]
        high = [bm.verts.new((u, v, thick / 2)) for u, v in outline]
        n = len(outline)
        caps = [bm.faces.new(low[::-1]), bm.faces.new(high)]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new([low[i], low[j], high[j], high[i]])
        if bevel:
            rim = [e for f in caps for e in f.edges]
            bmesh.ops.bevel(bm, geom=rim, offset=bevel, segments=1, affect="EDGES", profile=0.5)
        # a hollow outline is only cut right when its face knows which way it looks
        bm.normal_update()
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        self.take(mat, bm, m)

    def loft(self, mat, rings, cap=True, ring=True):
        n = len(rings[0])
        verts = [v for r in rings for v in r]
        faces = []
        for i in range(len(rings) - 1):
            for k in range(n if ring else n - 1):
                a, b = i * n + k, i * n + (k + 1) % n
                faces.append([a, b, b + n, a + n])
        if cap:
            faces.append(list(range(n - 1, -1, -1)))
            faces.append([(len(rings) - 1) * n + k for k in range(n)])
        self.add(mat, verts, faces)

    def blade(self, mat, spine, widths, thick, across, side=0.18):
        """a sword blade along the points: six-sided section, flat in the middle and ground to both edges.
        across = the way from edge to edge"""
        spine = [Vector(p) for p in spine]
        core, front, back = [], [], []
        for i, (p, w) in enumerate(zip(spine, widths)):
            d = (spine[min(i + 1, len(spine) - 1)] - spine[max(i - 1, 0)]).normalized()
            u = Vector(across)
            u = (u - d * u.dot(d)).normalized()
            n = d.cross(u)
            t = thick / 2 * min(1, w / max(widths) + 0.15)
            corner = [p + u * w * side + n * t, p - u * w * side + n * t, p - u * w * side - n * t, p + u * w * side - n * t]
            core.append(corner)
            front.append([p + u * w / 2, corner[0], corner[3]])
            back.append([p - u * w / 2, corner[1], corner[2]])
        edge = "Edge" if mat == "Steel" else mat
        self.loft(mat, core)
        self.loft(edge, front)
        self.loft(edge, back)

    def link(self, mat, a, b, size=0.32, wire=0.07):
        """a chain hanging from a to b, every other link turned"""
        a, b = Vector(a), Vector(b)
        d = b - a
        n = max(1, round(d.length / (size * 0.72)))
        step = d / n
        dn = d.normalized()
        s = dn.orthogonal().normalized()
        t = dn.cross(s)
        for i in range(n):
            c = a + step * (i + 0.5)
            w = s if i % 2 else t
            half = step.length * 0.5 + wire
            pts = [c + dn * math.cos(k / 6 * math.tau) * half + w * math.sin(k / 6 * math.tau) * size * 0.3 for k in range(7)]
            self.tube(mat, pts, wire, 4)


def arc(centre, r, a0, a1, n, squash=1.0):
    return [(centre[0] + math.cos(a0 + (a1 - a0) * i / n) * r, centre[1] + math.sin(a0 + (a1 - a0) * i / n) * r * squash) for i in range(n + 1)]


def star(points, outer, inner, turned=math.pi / 2, long=1.0):
    out = []
    for i in range(points * 2):
        a = turned + i * math.pi / points
        r = outer if i % 2 == 0 else inner
        if i % 2 == 0 and i % 4 == 0:
            r *= long
        out.append((math.cos(a) * r, math.sin(a) * r))
    return out


def crescent(r, bite=0.62, n=16):
    """the horns point to +u"""
    a = 0.62
    outer = arc((0, 0), r, a, math.tau - a, n)
    end, start = outer[-1], outer[0]
    cx = r * bite
    a0 = math.atan2(end[1], end[0] - cx)
    a1 = math.atan2(start[1], start[0] - cx)
    rr = math.hypot(end[0] - cx, end[1])
    if a0 > 0:
        a0 -= math.tau
    inner = [(cx + math.cos(a0 + (a1 - math.tau - a0) * i / n) * rr, math.sin(a0 + (a1 - math.tau - a0) * i / n) * rr) for i in range(1, n)]
    return outer + inner


def leaf(length, width, n=6):
    right = [(math.sin((i / n) ** 0.8 * math.pi) * width / 2, i / n * length) for i in range(n + 1)]
    left = [(-u, v) for u, v in right[-2:0:-1]]
    return right + left


def hammer(s):
    return [(-0.12 * s, -0.5 * s), (0.12 * s, -0.5 * s), (0.12 * s, 0.08 * s), (0.42 * s, 0.08 * s), (0.5 * s, 0.18 * s), (0.5 * s, 0.42 * s), (0.42 * s, 0.52 * s),
            (-0.42 * s, 0.52 * s), (-0.5 * s, 0.42 * s), (-0.5 * s, 0.18 * s), (-0.42 * s, 0.08 * s), (-0.12 * s, 0.08 * s)]


def moved(outline, u=0, v=0, s=1.0, a=0.0):
    c, n = math.cos(a), math.sin(a)
    return [(u + (x * c - y * n) * s, v + (x * n + y * c) * s) for x, y in outline]
