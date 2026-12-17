"""Moonmere Pier House v2: hollow fisher cabin on stilts with a front door, bunk, table, stove and nets. Origin bottom centre, front -Y.
blender.exe -b --factory-startup --python art/moon_pier_inside.py"""
import math
import sys

import bpy
from mathutils import Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
sys.path.insert(0, ART)
import moon_village as mv
from moon_village import P3, OUT, MATS, LI, L2, IN, NV, SV, WD, M_CYAN, M_VIOLET, tilt_x

W, D = 20.0, 12.0
HW, HD = W - 4.0, D - 2.0
T = 1.2
FL = 2.5
ZT = 8.6
HZ = ZT - FL
ZW = FL + HZ / 2
DX, DWD = 5.2, 3.4
WALLS = [
    ("west", (-(HW / 2 - T / 2), 0, ZW), (T, HD, HZ)),
    ("east", ((HW / 2 - T / 2), 0, ZW), (T, HD, HZ)),
    ("back", (0, HD / 2 - T / 2, ZW), (HW, T, HZ)),
]
a0, a1 = -HW / 2 + T, DX - DWD / 2
b0, b1 = DX + DWD / 2, HW / 2 - T
WALLS += [("frontL", ((a0 + a1) / 2, -HD / 2 + T / 2, ZW), (a1 - a0, T, HZ)), ("frontR", ((b0 + b1) / 2, -HD / 2 + T / 2, ZW), (b1 - b0, T, HZ)),
          ("lintel", (DX, -HD / 2 + T / 2, 8.1), (DWD, T, 1.0)), ("deck", (0, 0, 2.2), (W + 2.0, D + 6.0, 0.6)),
          ("roof", (0, 0, 11.5), (W + 2.0, D + 2.0, 5.5))]


def build_body():
    p = P3("Moon_PierIn_Body", MATS)
    for sx in range(-4, 5):
        for sy in (-1, 0, 1):
            p.block((sx * 2.4, sy * 5.0, 1.0), (0.9, 0.9, 2.0), WD, chip=0.03, cuts=1)
    p.block((0, 0, 2.2), (W + 2.0, D + 6.0, 0.6), WD, chip=0.04, cuts=3)
    for name, c, s in WALLS[:5]:
        p.block(c, s, LI, chip=0.08, cuts=2, bevel=0.09)
    p.block((0, 0, 8.8), (W - 3.0, D - 1.0, 0.8), NV, chip=0.04, cuts=2)
    p.gable_roof(0, 0, 9.0, W - 1.0, (D - 1.0) / 2, 5.2, IN, SV, over=2.2)
    p.disc((-2.0, -HD / 2 + 0.4, 5.6), 2.0, 0.6, SV, seg=16)
    p.disc((-2.0, -HD / 2 + 0.2, 5.6), 1.55, 0.6, WD, seg=16)
    p.block((-6.2, -HD / 2 + 0.2, 5.4), (2.2, 0.5, 2.4), NV, chip=0.02, cuts=1, bevel=0.05)
    for sx in (-1, 1):
        p.block((DX + sx * (DWD / 2 + 0.4), -HD / 2 - 0.1, 5.5), (0.7, 0.9, 6.0), NV, chip=0.02, cuts=1, bevel=0.05)
    p.block((DX, -HD / 2 - 0.1, 8.5), (DWD + 1.8, 0.9, 0.7), SV, chip=0.0, cuts=0, bevel=0.05)
    for sy in (-1, 1):
        ry = sy * 8.2 + (-1.0 if sy < 0 else 0.0)
        for k in range(-4, 5):
            if sy < 0 and 3.0 < k * 2.4 < 7.5:
                continue
            p.block((k * 2.4, ry, 3.2), (0.3, 0.3, 1.6), SV, chip=0.0, cuts=0, bevel=0.02)
        if sy < 0:
            p.block((-4.1, ry, 4.0), (14.2, 0.3, 0.3), SV, chip=0.0, cuts=1, bevel=0.02)
            p.block((9.55, ry, 4.0), (4.2, 0.3, 0.3), SV, chip=0.0, cuts=1, bevel=0.02)
        else:
            p.block((0, ry, 4.0), (W + 1.0, 0.3, 0.3), SV, chip=0.0, cuts=1, bevel=0.02)
    return p.done()


def build_inside():
    p = P3("Moon_PierIn_Interior", MATS)
    bz = FL + 0.3
    p.block((0, 0, bz + 0.02), (HW - 2.4, HD - 2.4, 0.08), WD, chip=0.03, cuts=3)
    p.block((0, -0.5, bz + 0.1), (4.4, 5.0, 0.1), NV, chip=0.0, cuts=0, bevel=0.0)
    # bunk bed against the west wall
    p.block((-HW / 2 + T + 1.2, 1.5, bz + 1.0), (2.4, 6.0, 0.5), WD, chip=0.03, cuts=2)
    p.block((-HW / 2 + T + 1.2, 1.5, bz + 3.0), (2.4, 6.0, 0.5), WD, chip=0.03, cuts=2)
    for sy in (-1, 1):
        p.block((-HW / 2 + T + 0.3, 1.5 + sy * 2.8, bz + 2.0), (0.4, 0.4, 4.0), WD, chip=0.02, cuts=0)
        p.block((-HW / 2 + T + 2.1, 1.5 + sy * 2.8, bz + 2.0), (0.4, 0.4, 4.0), WD, chip=0.02, cuts=0)
    p.block((-HW / 2 + T + 1.2, 1.5, bz + 1.4), (2.2, 5.6, 0.5), IN, chip=0.04, cuts=1, bevel=0.06)
    p.block((-HW / 2 + T + 1.2, 1.5, bz + 3.4), (2.2, 5.6, 0.5), L2, chip=0.04, cuts=1, bevel=0.06)
    # table and stools in the middle
    p.block((0.5, 0.5, bz + 1.4), (3.6, 2.2, 0.4), WD, chip=0.03, cuts=2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.block((0.5 + sx * 1.5, 0.5 + sy * 0.8, bz + 0.65), (0.4, 0.4, 1.3), WD, chip=0.02, cuts=0)
    p.drum((0.5, 0.5, bz + 1.9), 0.3, 0.28, 0.6, SV, seg=8, chip=0.0, bevel=0.03)
    # stove in the east back corner
    p.block((HW / 2 - T - 1.4, HD / 2 - T - 1.3, bz + 1.3), (2.4, 2.2, 2.6), L2, chip=0.06, cuts=2)
    p.block((HW / 2 - T - 1.4, HD / 2 - T - 1.3, bz + 5.0), (0.9, 0.9, 5.0), SV, chip=0.0, cuts=1, bevel=0.04)
    # shelf with jars and a hanging net
    p.block((0, HD / 2 - T - 0.4, 6.4), (7.0, 0.8, 0.3), WD, chip=0.03, cuts=2)
    for k in range(6):
        p.drum((-2.5 + k * 1.0, HD / 2 - T - 0.4, 6.9), 0.3, 0.28, 0.7, IN if k % 2 else SV, seg=8, chip=0.0, bevel=0.03)
    for k in range(5):
        p.block((HW / 2 - T - 0.4, -1.5 + k * 0.8, 6.0), (0.15, 0.1, 3.0), SV, chip=0.0, cuts=0, bevel=0.0)
    for z in (4.6, 5.8, 7.0):
        p.block((HW / 2 - T - 0.4, 0.5, z), (0.15, 3.6, 0.1), SV, chip=0.0, cuts=0, bevel=0.0)
    p.block((0, 0, 8.4), (0.6, HD - 2.0, 0.5), WD, chip=0.03, cuts=1)
    return p.done()


def build_stools():
    p = P3("Moon_PierIn_Stools", MATS)
    for x, y in ((-1.7, 2.0), (2.8, 2.0)):
        p.drum((x, y, FL + 0.3 + 1.0), 0.8, 0.7, 0.3, IN, seg=8, chip=0.02, bevel=0.03)
        p.drum((x, y, FL + 0.3 + 0.45), 0.25, 0.25, 0.9, SV, seg=6, chip=0.0, bevel=0.02)
    return p.done()


def build_glow():
    p = P3("Moon_PierIn_Glow", [M_CYAN])
    p.disc((-2.0, -HD / 2 - 0.1, 5.6), 1.25, 0.3, 0)
    p.block((-6.2, -HD / 2 - 0.1, 5.4), (1.5, 0.3, 1.7), 0, chip=0, cuts=0, bevel=0)
    p.block((0.5, 0.5, FL + 0.3 + 2.4), (0.7, 0.7, 0.8), 0, chip=0, cuts=0, bevel=0)
    p.block((0, -2.0, 8.0), (0.6, 0.6, 0.6), 0, chip=0, cuts=0, bevel=0)
    return p.done()


def run():
    objs = [build_body(), build_inside(), build_stools(), build_glow(), mv.build_pier_boat()]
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
    loc, tgt = (-24, -40, 22), (0, -2, 5)
    cam.location = loc
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = OUT + "\\moon_pierin_front.png"
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + r"\moon_pierin_raw.blend")


run()
