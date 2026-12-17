"""Moonmere Emporium v2: hollow ground floor with two doors, counter, shelves, drinks bar, stools. Origin bottom centre, front -Y.
blender.exe -b --factory-startup --python art/moon_emporium_inside.py"""
import math
import sys

import bpy
from mathutils import Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
sys.path.insert(0, ART)
import moon_village as mv
from moon_village import P3, OUT, MATS, LI, L2, IN, NV, SV, WD, M_CYAN, M_VIOLET, crescent, tilt_x

W, D = 24.0, 14.0
T = 1.4
FL = 1.8
H = 8.0
ZW = FL + H / 2
DW = 3.4
DX = 4.5
FY = -D / 2
WALLS = []
WALLS.append(("west", (-(W / 2 - T / 2), 0, ZW), (T, D, H)))
WALLS.append(("east", ((W / 2 - T / 2), 0, ZW), (T, D, H)))
WALLS.append(("back", (0, D / 2 - T / 2, ZW), (W, T, H)))
xa = -W / 2 + T
segs = [(xa, -DX - DW / 2), (-DX + DW / 2, DX - DW / 2), (DX + DW / 2, W / 2 - T)]
for k, (x0, x1) in enumerate(segs):
    WALLS.append(("front%d" % k, ((x0 + x1) / 2, FY + T / 2, ZW), (x1 - x0, T, H)))
for sx in (-1, 1):
    WALLS.append(("lintel%d" % sx, (sx * DX, FY + T / 2, FL + 6.4 + 0.8), (DW, T, 1.6)))
WALLS.append(("floor", (0, 0, 0.9), (W + 1.6, D + 1.6, 1.8)))
WALLS.append(("upper", (0, 0, 10.4 + 3.0), (W - 6.0, D - 3.0, 6.0)))
WALLS.append(("ceiling", (0, 0, 10.0), (W + 1.2, D + 1.2, 0.9)))


def build_body():
    p = P3("Moon_EmpIn_Body", MATS)
    p.block((0, 0, 0.9), (W + 1.6, D + 1.6, 1.8), L2, chip=0.08, cuts=2)
    for name, c, s in WALLS[:5] + [w for w in WALLS if w[0].startswith("lintel")]:
        p.block(c, s, LI, chip=0.08, cuts=2, bevel=0.08)
    for z in (5.0, 9.8):
        for k, (x0, x1) in enumerate(segs):
            p.block(((x0 + x1) / 2, FY - 0.1, z), (x1 - x0 + 0.6, 0.5, 0.6), SV, chip=0.02, cuts=1)
    p.block((0, 0, 10.0), (W + 1.2, D + 1.2, 0.9), NV, chip=0.04, cuts=2)
    p.block((0, 0, 10.4 + 3.0), (W - 6.0, D - 3.0, 6.0), LI, chip=0.08, cuts=2, bevel=0.09)
    p.gable_roof(0, 0, 16.6, W - 3.0, (D - 3.0) / 2, 4.8, IN, SV, over=2.4)
    p.gable_roof(0, 0, 10.2, W + 2.6, D / 2, 3.6, IN, SV, over=2.4)
    for sx in (-1, 1):
        p.block((sx * DX, FY - 0.3, 4.6 + 3.2), (DW + 0.8, 0.6, 0.8), NV, chip=0.02, cuts=1, bevel=0.05)
        p.block((sx * (DX + DW / 2 + 0.5), FY - 0.4, 5.4), (0.7, 0.8, 7.2), SV, chip=0.0, cuts=0, bevel=0.03)
        p.block((sx * (DX - DW / 2 - 0.5), FY - 0.4, 5.4), (0.7, 0.8, 7.2), SV, chip=0.0, cuts=0, bevel=0.03)
    p.disc((0, -D / 2 - 0.4, 13.0), 2.6, 0.6, NV, seg=16)
    crescent(p, 0, -D / 2 - 0.9, 13.0, 3.3, SV, n=11, thick=0.7)
    for sx in (-1, 1):
        p.block((sx * (W / 2 + 3.5), 1.0, 2.4 + 1.5), (7.0, 9.0, 5.0), L2, chip=0.08, cuts=2)
        p.block((sx * (W / 2 + 3.5), 1.0, 7.0), (8.0, 10.0, 0.8), NV, chip=0.04, cuts=2)
    for sx in (-1, 1):
        p.block((sx * DX, FY - 2.2, 0.5), (DW + 1.6, 2.4, 1.0), L2, chip=0.05, cuts=1)
    return p.done()


def build_inside():
    p = P3("Moon_EmpIn_Interior", MATS)
    bz = FL
    p.block((0, 0, bz + 0.05), (W - 3.0, D - 3.0, 0.12), SV, chip=0.04, cuts=3)
    p.block((0, 0.5, bz + 0.15), (10.0, 6.0, 0.1), NV, chip=0.0, cuts=0, bevel=0.0)
    # drinks bar along the back-left
    p.block((-5.5, 3.6, bz + 1.5), (9.0, 2.2, 3.0), WD, chip=0.04, cuts=2)
    p.block((-5.5, 3.6, bz + 3.1), (9.8, 2.8, 0.4), SV, chip=0.03, cuts=2)
    for k in range(5):
        p.drum((-8.6 + k * 1.5, 3.6, bz + 3.9), 0.35, 0.3, 1.2, SV, seg=8, chip=0.0, bevel=0.03)
    # shelves on back wall and west wall
    for z in (4.6, 6.6, 8.6):
        p.block((5.5, D / 2 - T - 0.5, z), (10.0, 0.9, 0.35), WD, chip=0.03, cuts=2)
    p.block((5.5, D / 2 - T - 0.2, 6.6), (10.4, 0.3, 4.6), NV, chip=0.03, cuts=1)
    for z in (5.0, 7.0, 9.0):
        for k in range(6):
            p.block((1.2 + k * 1.7, D / 2 - T - 0.55, z + 0.1 + (k % 2) * 0.1), (0.8, 0.6, 0.8 + (k * z % 3) * 0.2), IN if k % 2 else L2, chip=0.03, cuts=1, bevel=0.04)
    for z in (4.6, 6.6, 8.6):
        p.block((-(W / 2 - T - 0.5), -3.0, z), (0.9, 7.0, 0.35), WD, chip=0.03, cuts=2)
    # shop counter, mid right
    p.block((5.0, -0.5, bz + 1.4), (9.0, 2.4, 2.8), WD, chip=0.04, cuts=2)
    p.block((5.0, -0.5, bz + 2.9), (9.8, 3.0, 0.4), SV, chip=0.03, cuts=2)
    p.block((5.0, -0.5, bz + 3.6), (2.4, 1.2, 1.0), L2, chip=0.03, cuts=1, bevel=0.04)
    # crates and barrels
    for k, (x, y) in enumerate(((10.0, 4.8), (-10.6, -4.6), (-10.6, -2.6))):
        p.block((x, y, bz + 0.9), (1.8, 1.8, 1.8), WD, chip=0.04, cuts=1, bevel=0.05)
    p.drum((10.2, -5.0, bz + 1.2), 1.1, 1.1, 2.4, WD, seg=10, chip=0.03, bevel=0.05)
    # staircase block to nowhere avoided: ceiling beams
    for x in (-8.0, 0.0, 8.0):
        p.block((x, 0, 9.4), (0.8, D - 1.6, 0.7), WD, chip=0.03, cuts=1)
    return p.done()


def build_stools():
    p = P3("Moon_EmpIn_Stools", MATS)
    for k, (x, y) in enumerate(((-8.0, 1.2), (-5.5, 1.2), (-3.0, 1.2))):
        p.drum((x, y, FL + 1.25), 0.85, 0.75, 0.3, IN, seg=8, chip=0.02, bevel=0.03)
        p.drum((x, y, FL + 0.6), 0.25, 0.25, 1.2, SV, seg=6, chip=0.0, bevel=0.02)
    return p.done()


def build_glow():
    p = P3("Moon_EmpIn_Glow", [M_CYAN])
    p.disc((0, -7.8, 13.0), 2.0, 0.3, 0)
    for sx in (-1, 1):
        p.block((sx * 5.5, -7.4, 14.2), (1.4, 0.3, 2.2), 0, chip=0, cuts=0, bevel=0)
    for x in (-8.0, 0.0, 8.0):
        p.block((x, -3.0, 9.0), (0.9, 0.9, 1.0), 0, chip=0, cuts=0, bevel=0)
    p.block((5.0, -0.5, FL + 4.4), (1.0, 0.6, 0.6), 0, chip=0, cuts=0, bevel=0)
    return p.done()


def build_crystals():
    p = P3("Moon_EmpIn_GlowViolet", [M_VIOLET])
    for k, (x, y, s) in enumerate(((-13.5, -10.5, 1.0), (-12.0, -11.2, 0.7), (-14.4, -9.4, 0.6), (13.5, -10.5, 1.0), (12.2, -11.4, 0.65))):
        p.block((x, y, 1.2 * s + 0.6), (0.9 * s, 0.9 * s, 3.4 * s), 0, chip=0, cuts=0, bevel=0, rot=Matrix.Rotation(0.2 * (k - 2), 4, "X") @ Matrix.Rotation(0.3 * k, 4, "Z"))
    for k in range(5):
        p.block((-8.6 + k * 1.5, 3.6, FL + 3.0 + 1.4), (0.3, 0.3, 0.3), 0, chip=0, cuts=0, bevel=0)
    return p.done()


def run():
    objs = [build_body(), build_inside(), build_stools(), build_glow(), build_crystals()]
    print("tris", {o.name: sum(len(q.vertices) - 2 for q in o.data.polygons) for o in objs})
    vs = [v.co for v in objs[0].data.vertices]
    print("BODYBB", min(v.x for v in vs), max(v.x for v in vs), min(v.y for v in vs), max(v.y for v in vs), min(v.z for v in vs), max(v.z for v in vs))
    s = bpy.context.scene
    try:
        s.render.engine = "BLENDER_EEVEE"
    except TypeError:
        s.render.engine = "BLENDER_EEVEE_NEXT"
    s.render.resolution_x, s.render.resolution_y = 1400, 800
    s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.2, 0.22, 0.4, 1)
    s.world = w
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 2.6
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
    s.collection.objects.link(sun)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 24
    s.collection.objects.link(cam)
    s.camera = cam
    loc, tgt = (-26, -56, 28), (0, 0, 12)
    cam.location = loc
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = OUT + "\\moon_empin_front.png"
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + r"\moon_empin_raw.blend")
    print("WALLS", WALLS)


run()
