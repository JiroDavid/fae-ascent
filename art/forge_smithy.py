"""Forge cavern city: the Smithy. Hewn basalt hall, steep slate roof, glowing forge window, tall chimney, open lean-to shed.
Separate pieces (all share the building origin: bottom centre of the hall, front is -Y):
  Forge_Smithy_Body, Forge_Smithy_Shed, Forge_Smithy_Glow (flat ember), Forge_Smithy_Anvil, Forge_Smithy_Rack,
  Forge_Smithy_Trough, Forge_Smithy_Sign.
blender.exe -b --factory-startup --python art/forge_smithy.py
"""
import math
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

ART = r"E:\Roblox Games\anime-fighter\art"
OUT = ART + r"\out"
sys.path.insert(0, ART)
rng = random.Random(907)

STONE = "3B3338"
STONE2 = "443A3D"
COBBLE = "5A463E"
SLATE = "2B2730"
TIMBER = "3A2A22"
IRON = "2A2A30"
EMBER = "FF6A1F"


def srgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def lin(c):
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system = "NONE"
MATS = {}


def mat(kind, h):
    key = kind + "_" + h
    if key not in MATS:
        m = bpy.data.materials.new(key)
        m.use_nodes = True
        n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        n.inputs["Base Color"].default_value = (*lin(srgb(h)), 1)
        n.inputs["Roughness"].default_value = 0.9
        MATS[key] = m
    return MATS[key]


M_STONE, M_STONE2, M_COBBLE = mat("plain", STONE), mat("plain", STONE2), mat("plain", COBBLE)
M_SLATE, M_TIMBER, M_IRON, M_EMBER = mat("plain", SLATE), mat("wood", TIMBER), mat("metal", IRON), mat("plain", EMBER)


def new_obj(name, bm, mats):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = False
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


class Piece:
    def __init__(self, name, mats):
        self.name, self.mats, self.bm = name, mats, bmesh.new()

    def block(self, centre, size, mi, chip=0.08, cuts=1, rot=None, bevel=0.08, corner_break=0.0):
        """A hewn block merged into this piece. rot: 3x3 or 4x4 rotation about its own centre."""
        t = bmesh.new()
        bmesh.ops.create_cube(t, size=1.0)
        if cuts:
            bmesh.ops.subdivide_edges(t, edges=list(t.edges), cuts=cuts, use_grid_fill=True)
        sx, sy, sz = size
        off = Vector((rng.uniform(0, 60), rng.uniform(0, 60), rng.uniform(0, 60)))
        r = rot.to_3x3() if rot is not None else Matrix.Identity(3)
        for v in t.verts:
            p = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
            n = noise.noise(p * 0.6 + off) * 0.6 + noise.noise(p * 2.1 + off) * 0.4
            if chip:
                p += v.co.normalized() * n * chip * 2.0
            if corner_break and abs(v.co.x) > 0.49 and abs(v.co.y) > 0.49 and abs(v.co.z) > 0.49 and rng.random() < corner_break:
                p -= v.co.normalized() * rng.uniform(0.1, 0.35)
            v.co = r @ p + Vector(centre)
        if bevel:
            bmesh.ops.bevel(t, geom=list(t.edges), offset=bevel, segments=1, affect="EDGES", clamp_overlap=True)
        me = bpy.data.meshes.new("t")
        t.to_mesh(me)
        t.free()
        n0 = len(self.bm.faces)
        self.bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        self.bm.faces.ensure_lookup_table()
        for f in self.bm.faces[n0:]:
            f.material_index = mi

    def prism(self, profile, x0, x1, mi):
        """Closed prism: a (y,z) profile polygon extruded along X."""
        a = [self.bm.verts.new((x0, y, z)) for y, z in profile]
        b = [self.bm.verts.new((x1, y, z)) for y, z in profile]
        n0 = len(self.bm.faces)
        self.bm.faces.new(list(reversed(a)))
        self.bm.faces.new(b)
        for i in range(len(profile)):
            j = (i + 1) % len(profile)
            self.bm.faces.new((a[i], a[j], b[j], b[i]))
        self.bm.faces.ensure_lookup_table()
        fs = self.bm.faces[n0:]
        bmesh.ops.recalc_face_normals(self.bm, faces=list(self.bm.faces))
        for f in fs:
            f.material_index = mi

    def done(self):
        return new_obj(self.name, self.bm, self.mats)


W, D = 30.0, 24.0          # hall footprint
H = 12.0                   # wall top
RIDGE = 12.0               # ridge rise over the wall top
HALF = D / 2


def tilt_x(a):
    return Matrix.Rotation(a, 4, "X")


def tilt_y(a):
    return Matrix.Rotation(a, 4, "Y")


def build_body():
    p = Piece("Forge_Smithy_Body", [M_STONE, M_COBBLE, M_TIMBER, M_SLATE, M_IRON, M_STONE2])
    ST, CO, TI, SL, IR, S2 = range(6)
    p.block((0, 0, 1.1), (W + 1.6, D + 1.6, 2.2), CO, chip=0.1, cuts=2)
    p.block((0, 0, 2.2 + 5.0), (W, D, 10.0), ST, chip=0.14, cuts=2, bevel=0.1)

    # coursing bands and quoins: relief so the walls read as laid stone
    for z in (5.6, 9.0):
        for sy in (-1, 1):
            p.block((0, sy * (HALF + 0.12), z), (W + 0.4, 0.5, 0.55), S2, chip=0.05, cuts=2)
        for sx in (-1, 1):
            p.block((sx * (W / 2 + 0.12), 0, z), (0.5, D + 0.4, 0.55), S2, chip=0.05, cuts=2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for k in range(5):
                wide = 3.4 if k % 2 == 0 else 2.4
                p.block((sx * (W / 2 - 0.9 + 0.3), sy * (HALF - 1.0 + 0.3), 2.2 + 1.0 + k * 1.95), (wide, wide * 0.85, 1.7), S2, chip=0.07, cuts=0, corner_break=0.0)

    # timber frame: corner posts, wall plate, sill
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.block((sx * (W / 2 + 0.1), sy * (HALF + 0.1), 7.2), (1.1, 1.1, 10.2), TI, chip=0.04, cuts=1)
    for sy in (-1, 1):
        p.block((0, sy * (HALF + 0.35), H - 0.1), (W + 1.4, 1.2, 0.95), TI, chip=0.04, cuts=2)
    for sx in (-1, 1):
        p.block((sx * (W / 2 + 0.35), 0, H - 0.1), (1.2, D + 1.4, 0.95), TI, chip=0.04, cuts=2)

    # front door (left) and forge window (right)
    dx, wx = -6.0, 6.5
    p.block((dx, -HALF - 0.1, 2.2 + 3.6), (5.4, 0.7, 7.6), TI, chip=0.03, cuts=1)        # frame
    p.block((dx, -HALF - 0.45, 2.2 + 3.4), (4.2, 0.5, 6.8), S2, chip=0.02, cuts=1, bevel=0.05)  # plank door
    for k in range(3):
        p.block((dx, -HALF - 0.8, 2.2 + 1.3 + k * 2.2), (4.4, 0.25, 0.35), IR, chip=0.0, cuts=0, bevel=0.04)  # iron straps
    p.block((dx, -HALF - 0.1, 2.2 + 7.8), (6.6, 1.2, 1.1), ST, chip=0.1, cuts=2)          # stone lintel
    p.block((wx, -HALF - 0.1, 7.4), (7.4, 0.7, 5.6), TI, chip=0.03, cuts=1)              # window frame
    for sx in (-1, 1):
        p.block((wx + sx * 4.2, -HALF - 0.15, 7.4), (1.0, 1.3, 6.2), ST, chip=0.1, cuts=1)  # jambs
    p.block((wx, -HALF - 0.15, 10.5), (9.0, 1.3, 1.0), ST, chip=0.1, cuts=2)
    p.block((wx, -HALF - 0.15, 4.4), (9.0, 1.6, 1.0), ST, chip=0.1, cuts=2)               # sill
    for k in (-1, 0, 1):
        p.block((wx + k * 1.7, -HALF - 0.62, 7.4), (0.3, 0.3, 4.2), IR, chip=0.0, cuts=0, bevel=0.03)  # window bars

    # gable ends (stone) under the open roof
    p.prism([(-HALF, H), (HALF, H), (0.0, H + RIDGE - 1.6)], -W / 2 + 0.3, W / 2 - 0.3, ST)

    # roof: two slabs, courses, ridge beam
    ang = math.atan2(RIDGE, HALF)
    slope = math.hypot(HALF, RIDGE) + 2.6
    for sy in (-1, 1):
        cy = sy * (HALF / 2 + 0.55)
        cz = H + RIDGE / 2 - 0.35
        rot = tilt_x(-sy * ang)
        p.block((0, cy, cz), (W + 3.4, slope, 1.1), SL, chip=0.1, cuts=2, rot=rot, bevel=0.1)
        for k in range(1, 6):
            t = k / 6.0
            y = sy * (HALF - 0.8 - (HALF - 0.8) * t) - sy * 0.35
            z = H + (RIDGE - 0.5) * t - 0.05 + 0.5
            p.block((0, y, z + 0.35), (W + 3.5, 0.55, 0.5), SL, chip=0.04, cuts=1, rot=rot, bevel=0.05)
    p.block((0, 0, H + RIDGE + 0.15), (W + 3.6, 1.8, 1.2), TI, chip=0.04, cuts=2, bevel=0.1)
    for sx in (-1, 1):
        p.block((sx * (W / 2 + 1.7), 0, H + RIDGE - 3.0), (0.8, 1.1, 6.0), TI, chip=0.03, cuts=1, bevel=0.05)  # bargeboard knees

    # chimney through the right slope
    cx, cy = 10.5, 4.5
    p.block((cx, cy, 20.0), (6.0, 6.0, 20.0), ST, chip=0.14, cuts=2, bevel=0.1)
    p.block((cx, cy, 20.0 + 10.8), (7.4, 7.4, 1.6), S2, chip=0.08, cuts=2)
    for z in (17.0, 23.0):
        p.block((cx, cy, z), (6.6, 6.6, 0.7), S2, chip=0.05, cuts=2)
    p.block((cx, cy, 20.0 + 12.1), (6.0, 6.0, 1.2), ST, chip=0.1, cuts=2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.block((cx + sx * 2.7, cy + sy * 2.7, 20.0 + 13.2), (0.9, 0.9, 1.4), S2, chip=0.05, cuts=1)
    return p.done()


def build_shed():
    p = Piece("Forge_Smithy_Shed", [M_COBBLE, M_TIMBER, M_SLATE])
    CO, TI, SL = range(3)
    x0 = -W / 2 - 0.4
    w, d = 9.5, 13.0
    cx, cy = x0 - w / 2, -3.0
    p.block((cx, cy, 0.25), (w + 0.6, d + 0.6, 0.5), CO, chip=0.08, cuts=3)
    for sy in (-1, 1):
        p.block((x0 - w + 0.6, cy + sy * (d / 2 - 0.4), 4.6), (1.0, 1.0, 9.0), TI, chip=0.04, cuts=1)
    for sy in (-1, 1):
        p.block((x0 - 0.2, cy + sy * (d / 2 - 0.4), 5.6), (0.9, 0.9, 10.2), TI, chip=0.04, cuts=1)
    p.block((x0 - w / 2, cy - d / 2 + 0.4, 9.0), (w + 0.6, 0.9, 0.9), TI, chip=0.04, cuts=2)
    p.block((x0 - w / 2, cy + d / 2 - 0.4, 9.0), (w + 0.6, 0.9, 0.9), TI, chip=0.04, cuts=2)
    ang = math.atan2(2.6, w)
    p.block((x0 - w / 2, cy, 9.9 + 1.0), (math.hypot(w, 2.6) + 2.4, d + 2.0, 0.9), SL, chip=0.08, cuts=3, rot=tilt_y(-ang), bevel=0.08)
    return p.done()


def build_glow():
    p = Piece("Forge_Smithy_Glow", [M_EMBER])
    p.block((6.5, -HALF - 0.45, 7.4), (5.6, 0.3, 3.8), 0, chip=0, cuts=0, bevel=0)
    p.block((10.5, 4.5, 20.0 + 12.75), (4.6, 4.6, 0.3), 0, chip=0, cuts=0, bevel=0)
    for k in range(5):
        p.block((-6 + (k - 2) * 1.0, -HALF - 1.2, 2.2 + 8.0), (0.28, 0.2, 0.7 + (k % 2) * 0.3), 0, chip=0, cuts=0, bevel=0)  # ember rune ticks above door
    return p.done()


def build_anvil():
    p = Piece("Forge_Smithy_Anvil", [M_TIMBER, M_IRON])
    TI, IR = range(2)
    ax, ay = -19.5, -5.0
    p.block((ax, ay, 1.4), (2.4, 2.0, 2.8), TI, chip=0.06, cuts=2, bevel=0.12)
    p.block((ax, ay, 3.1), (3.4, 1.3, 0.8), IR, chip=0.02, cuts=1, bevel=0.07)
    p.block((ax, ay, 3.75), (2.6, 1.0, 0.5), IR, chip=0.02, cuts=1, bevel=0.06)
    p.block((ax + 2.1, ay, 3.7), (1.5, 0.8, 0.35), IR, chip=0.02, cuts=1, bevel=0.05, rot=tilt_y(0.18))
    return p.done()


def build_rack():
    p = Piece("Forge_Smithy_Rack", [M_TIMBER, M_IRON])
    TI, IR = range(2)
    rx, ry = -23.2, -1.0
    for sy in (-1, 1):
        p.block((rx, ry + sy * 3.2, 3.4), (0.7, 0.7, 6.8), TI, chip=0.03, cuts=1)
    for z in (2.6, 5.0):
        p.block((rx, ry, z), (0.6, 7.2, 0.6), TI, chip=0.03, cuts=1)
    for k in range(4):
        y = ry - 2.4 + k * 1.6
        p.block((rx + 0.2, y, 3.9), (0.28, 0.5, 5.2), IR, chip=0.01, cuts=1, bevel=0.03)
        p.block((rx + 0.2, y, 1.1), (0.5, 1.4, 0.35), IR, chip=0.01, cuts=0, bevel=0.03)
    return p.done()


def build_trough():
    p = Piece("Forge_Smithy_Trough", [M_STONE, M_IRON])
    ST, IR = range(2)
    tx, ty = -19.5, -9.2
    p.block((tx, ty, 0.9), (5.0, 2.2, 1.8), ST, chip=0.1, cuts=2, bevel=0.1)
    p.block((tx, ty, 2.0), (5.4, 2.6, 0.4), ST, chip=0.06, cuts=2)
    p.block((tx + 3.4, ty, 1.0), (0.4, 0.4, 1.5), IR, chip=0.0, cuts=0, bevel=0.04)
    return p.done()


def build_sign():
    p = Piece("Forge_Smithy_Sign", [M_TIMBER, M_IRON, M_STONE2])
    TI, IR, S2 = range(3)
    sx, sy = -13.9, -HALF - 1.0
    p.block((sx, sy - 0.8, 9.4), (0.5, 3.4, 0.5), IR, chip=0.0, cuts=1, bevel=0.05)
    p.block((sx, sy - 2.3, 8.3), (0.3, 0.3, 2.2), IR, chip=0.0, cuts=0, bevel=0.03)
    p.block((sx, sy - 2.3, 6.2), (0.5, 1.5, 3.6), IR, chip=0.01, cuts=1, bevel=0.05)           # sword blade
    p.block((sx, sy - 2.3, 4.2), (0.5, 3.2, 0.45), IR, chip=0.0, cuts=0, bevel=0.04)           # crossguard
    p.block((sx, sy - 2.3, 3.3), (0.45, 0.5, 1.6), TI, chip=0.02, cuts=0, bevel=0.04)          # grip
    return p.done()


def render(objs):
    s = bpy.context.scene
    try:
        s.render.engine = "BLENDER_EEVEE"
    except TypeError:
        s.render.engine = "BLENDER_EEVEE_NEXT"
    s.render.resolution_x, s.render.resolution_y = 1400, 800
    s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.1, 0.09, 0.11, 1)
    s.world = w
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
    s.collection.objects.link(sun)
    fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "SUN"))
    fill.data.energy = 1.2
    fill.rotation_euler = (math.radians(60), 0, math.radians(140))
    s.collection.objects.link(fill)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 24
    s.collection.objects.link(cam)
    s.camera = cam
    views = {"front": ((-14, -62, 24), (-4, 0, 10)), "back": ((24, 62, 26), (0, 0, 10)), "side": ((70, -10, 22), (0, 0, 10))}
    for name, (loc, tgt) in views.items():
        cam.location = loc
        d = Vector(tgt) - Vector(loc)
        cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        s.render.filepath = OUT + "\\forge_smithy_" + name + ".png"
        bpy.ops.render.render(write_still=True)


def run():
    objs = [build_body(), build_shed(), build_glow(), build_anvil(), build_rack(), build_trough(), build_sign()]
    tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs}
    print("tris", tris, "total", sum(tris.values()))
    render(objs)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + r"\forge_smithy_raw.blend")


if __name__ == "__main__":
    run()
