"""Elderwood Apothecary v2: hollow, walk in through the front door. Origin bottom centre, front -Y.
blender.exe -b --factory-startup --python art/elder_apothecary_inside.py"""
import math
import sys

import bpy
from mathutils import Vector

ART = r"E:\Roblox Games\anime-fighter\art"
sys.path.insert(0, ART)
import elder_village as ev
from elder_village import P3, OUT, MATS, OK, BK, CR, PL, LF, L2, GD, M_GLOW, timber_wall, tilt_x

W, D = 18.0, 14.0
T = 1.2
FL = 1.6
ZTOP = 8.6
H = ZTOP - FL
ZW = FL + H / 2
FY = -D / 2
DX, DW = 4.5, 3.6
WALLS = [
    ("west", (-(W / 2 - T / 2), 0, ZW), (T, D, H)),
    ("east", ((W / 2 - T / 2), 0, ZW), (T, D, H)),
    ("back", (0, D / 2 - T / 2, ZW), (W, T, H)),
]
x0, x1 = -W / 2 + T, DX - DW / 2
x2, x3 = DX + DW / 2, W / 2 - T
WALLS += [("frontL", ((x0 + x1) / 2, FY + T / 2, ZW), (x1 - x0, T, H)), ("frontR", ((x2 + x3) / 2, FY + T / 2, ZW), (x3 - x2, T, H)),
          ("lintel", (DX, FY + T / 2, 8.0), (DW, T, 1.2)), ("floor", (0, 0, 0.8), (W + 1.4, D + 1.4, 1.6))]


def build_body():
    p = P3("Elder_ApoIn_Body", MATS)
    p.block((0, 0, 0.8), (W + 1.4, D + 1.4, 1.6), PL, chip=0.08, cuts=2)
    for name, c, s in WALLS[:6]:
        p.block(c, s, CR, chip=0.06, cuts=2, bevel=0.08)
    p.block((0, 0, 8.6 + 0.3), (W + 0.8, D + 0.8, 0.8), OK, chip=0.03, cuts=2)
    for sy, face in ((-1, -D / 2), (1, D / 2)):
        timber_wall(p, 0, 0, face, W, 1.6, 8.6, 6, side=sy)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.block((sx * (W / 2 + 0.1), sy * (D / 2 + 0.1), 5.0), (0.9, 0.9, 7.6), BK, chip=0.03, cuts=1)
    for sx in (-1, 1):
        p.block((DX + sx * (DW / 2 + 0.2), -D / 2 - 0.2, 4.6), (0.6, 0.8, 6.0), BK, chip=0.02, cuts=1, bevel=0.05)
    p.block((DX, -D / 2 - 0.3, 7.7), (DW + 1.2, 0.6, 0.7), GD, chip=0.0, cuts=0, bevel=0.05)
    p.disc((-4.2, -D / 2 - 0.2, 5.4), 2.4, 0.6, GD, seg=16)
    p.disc((-4.2, -D / 2 - 0.35, 5.4), 1.9, 0.5, BK, seg=16)
    for sx in (-1, 1):
        p.block((DX + sx * 2.6, -D / 2 - 2.6, 3.6), (0.7, 0.7, 7.2), OK, chip=0.03, cuts=1)
    p.block((DX, -D / 2 - 2.6, 7.4), (6.4, 0.7, 0.7), OK, chip=0.03, cuts=1)
    p.block((DX, -D / 2 - 1.2, 8.2), (7.4, 3.6, 0.6), LF, chip=0.04, cuts=1, rot=tilt_x(-0.28), bevel=0.06)
    pts = p.gable_roof(0, 0, 8.9, W + 2.4, D / 2, 5.2, LF, GD)
    p.prism([(-D / 2, 8.8), (D / 2, 8.8), (0.0, 13.6)], -W / 2 + 0.3, W / 2 - 0.3, CR)
    p.block((0, 0, 8.4), (W - 2.0, D - 2.0, 0.6), OK, chip=0.03, cuts=1)
    p.block((-6.0, 3.8, 12.5), (2.6, 2.6, 8.6), PL, chip=0.08, cuts=2)
    p.block((-6.0, 3.8, 17.1), (3.2, 3.2, 0.7), PL, chip=0.05, cuts=1)
    return p.done()


def build_inside():
    p = P3("Elder_ApoIn_Interior", MATS)
    bz = FL
    p.block((0, 0, bz + 0.05), (W - 2.6, D - 2.6, 0.12), OK, chip=0.04, cuts=3)
    p.block((0, -1.0, bz + 0.15), (6.0, 5.0, 0.1), LF, chip=0.0, cuts=0, bevel=0.0)
    # long counter and scales
    p.block((2.0, 0.8, bz + 1.4), (8.0, 2.0, 2.8), OK, chip=0.04, cuts=2)
    p.block((2.0, 0.8, bz + 2.9), (8.8, 2.6, 0.4), CR, chip=0.03, cuts=2)
    p.block((0.0, 0.8, bz + 3.4), (0.3, 0.3, 0.8), GD, chip=0.0, cuts=0, bevel=0.03)
    p.block((0.0, 0.8, bz + 3.8), (2.2, 0.25, 0.25), GD, chip=0.0, cuts=0, bevel=0.03)
    for sx in (-1, 1):
        p.drum((sx * 1.0, 0.8, bz + 3.4), 0.5, 0.4, 0.2, GD, seg=8, chip=0.0, bevel=0.02)
    for k in range(4):
        p.drum((4.0 + k * 0.9, 0.8, bz + 3.4), 0.3, 0.3, 0.7, LF if k % 2 else L2, seg=8, chip=0.02, bevel=0.03)
    p2 = P3("Elder_ApoIn_Shelves", MATS)
    # shelves with jars, back wall and west wall
    for z in (3.8, 5.8, 7.6):
        p2.block((0, D / 2 - T - 0.5, z), (W - 4.0, 0.9, 0.3), OK, chip=0.03, cuts=2)
        for k in range(10):
            p2.drum((-6.3 + k * 1.4, D / 2 - T - 0.5, z + 0.7), 0.4, 0.35, 0.9 + (k % 3) * 0.2, LF if k % 3 == 0 else (L2 if k % 3 == 1 else GD), seg=8, chip=0.02, bevel=0.03)
    for z in (3.8, 5.8):
        p2.block((-(W / 2 - T - 0.5), -1.0, z), (0.9, 8.0, 0.3), OK, chip=0.03, cuts=2)
        for k in range(5):
            p2.drum((-(W / 2 - T - 0.5), -4.0 + k * 1.5, z + 0.6), 0.35, 0.3, 0.8, LF if k % 2 else GD, seg=8, chip=0.02, bevel=0.03)
    # hanging herb bundles
    for k in range(6):
        x = -6.0 + k * 2.4
        p2.block((x, -2.5, 8.0), (0.1, 0.1, 1.4), BK, chip=0.0, cuts=0, bevel=0.0)
        p2.block((x, -2.5, 6.9), (0.6, 0.6, 1.0), LF if k % 2 else L2, chip=0.04, cuts=1, bevel=0.05)
    p2.done()
    # hearth under the chimney with a cauldron
    p.block((-6.0, 3.8, bz + 1.6), (3.4, 2.4, 3.2), PL, chip=0.08, cuts=2)
    p.drum((-6.0, 3.0, bz + 3.8), 1.0, 1.1, 1.2, BK, seg=10, chip=0.03, bevel=0.04)
    # crates and sacks
    for (x, y) in ((6.8, 4.8), (7.4, 3.0)):
        p.block((x, y, bz + 0.8), (1.6, 1.6, 1.6), OK, chip=0.04, cuts=1, bevel=0.05)
    p.drum((-7.6, -3.0, bz + 1.0), 1.0, 1.0, 2.0, OK, seg=10, chip=0.03, bevel=0.05)
    return p.done()


def build_stools():
    p = P3("Elder_ApoIn_Stools", MATS)
    for x, y in ((3.0, -2.0), (6.0, -1.4)):
        p.drum((x, y, FL + 1.2), 0.8, 0.7, 0.3, OK, seg=8, chip=0.02, bevel=0.03)
        p.drum((x, y, FL + 0.55), 0.25, 0.25, 1.1, BK, seg=6, chip=0.0, bevel=0.02)
    return p.done()


def build_glow():
    p = P3("Elder_ApoIn_Glow", [M_GLOW])
    p.disc((-4.2, -7.5, 5.4), 1.6, 0.3, 0)
    p.block((DX, -9.0, 6.4), (0.5, 0.5, 0.8), 0, chip=0, cuts=0, bevel=0)
    p.block((-6.0, 2.55, FL + 1.3), (2.2, 0.15, 1.2), 0, chip=0, cuts=0, bevel=0)
    for x in (-5.0, 0.0, 5.0):
        p.block((x, 3.0, 8.1), (0.5, 0.5, 0.7), 0, chip=0, cuts=0, bevel=0)
    return p.done()


def build_herbs():
    return ev.build_herbs()


def build_cauldron():
    return ev.build_cauldron()


def build_planter():
    return ev.build_planter()


def run():
    objs = [build_body(), build_inside(), build_stools(), build_glow(), build_herbs(), build_cauldron(), build_planter()]
    print("tris", {o.name: sum(len(q.vertices) - 2 for q in o.data.polygons) for o in objs})
    for o in objs:
        vs = [v.co for v in o.data.vertices]
        print("BB", o.name, round(min(v.x for v in vs), 3), round(max(v.x for v in vs), 3), round(min(v.y for v in vs), 3), round(max(v.y for v in vs), 3), round(min(v.z for v in vs), 3), round(max(v.z for v in vs), 3))
    s = bpy.context.scene
    try:
        s.render.engine = "BLENDER_EEVEE"
    except TypeError:
        s.render.engine = "BLENDER_EEVEE_NEXT"
    s.render.resolution_x, s.render.resolution_y = 1400, 800
    s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.35, 0.42, 0.5, 1)
    s.world = w
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.2
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
    s.collection.objects.link(sun)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 24
    s.collection.objects.link(cam)
    s.camera = cam
    loc, tgt = (-24, -52, 26), (0, 0, 8)
    cam.location = loc
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = OUT + "\\elder_apoin_front.png"
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + r"\elder_apoin_raw.blend")


run()
