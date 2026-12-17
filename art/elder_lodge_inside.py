"""Elderwood Pet Lodge v2: hollow barn hall with pet pens and hay. Origin bottom centre, front -Y.
blender.exe -b --factory-startup --python art/elder_lodge_inside.py"""
import math
import sys

import bpy
from mathutils import Vector

ART = r"E:\Roblox Games\anime-fighter\art"
sys.path.insert(0, ART)
import elder_village as ev
from elder_village import P3, OUT, MATS, OK, BK, CR, PL, LF, L2, GD, M_GLOW, timber_wall, tilt_x

W, D = 22.0, 14.0
T = 1.2
FL = 1.4
ZTOP = 7.0
H = ZTOP - FL
ZW = FL + H / 2
FY = -D / 2
DW = 5.4
WALLS = [
    ("west", (-(W / 2 - T / 2), 0, ZW), (T, D, H)),
    ("east", ((W / 2 - T / 2), 0, ZW), (T, D, H)),
    ("back", (0, D / 2 - T / 2, ZW), (W, T, H)),
]
xa, xb = -W / 2 + T, -DW / 2
xc, xd = DW / 2, W / 2 - T
WALLS += [("frontL", ((xa + xb) / 2, FY + T / 2, ZW), (xb - xa, T, H)), ("frontR", ((xc + xd) / 2, FY + T / 2, ZW), (xd - xc, T, H)),
          ("lintel", (0, FY + T / 2, 6.6), (DW, T, 0.8)), ("floor", (0, 0, 0.7), (W + 1.4, D + 1.4, 1.4))]


def build_body():
    p = P3("Elder_LodgeIn_Body", MATS)
    p.block((0, 0, 0.7), (W + 1.4, D + 1.4, 1.4), PL, chip=0.08, cuts=2)
    for name, c, s in WALLS[:6]:
        p.block(c, s, CR, chip=0.06, cuts=2, bevel=0.08)
    for sy, face in ((-1, -D / 2), (1, D / 2)):
        timber_wall(p, 0, 0, face, W, 1.4, 7.0, 7, side=sy)
    R = D / 2 + 1.6
    zc = 6.6
    n = 11
    for k in range(n):
        a = -math.radians(86) + math.radians(172) * k / (n - 1)
        y = math.sin(a) * R
        z = zc + math.cos(a) * R * 0.78
        seg = 2 * R * math.sin(math.radians(172) / (n - 1) / 2) * 1.15 + 0.4
        p.block((0, y, z), (W + 2.6, seg, 0.9), LF if k % 2 == 0 else L2, chip=0.05, cuts=1, rot=tilt_x(-a), bevel=0.07)
    p.block((0, 0, zc + R * 0.78 + 0.5), (W + 3.0, 1.0, 0.8), GD, chip=0.03, cuts=1, bevel=0.06)
    p.prism([(-D / 2, 6.8), (D / 2, 6.8), (D / 2 - 0.8, 9.0), (3.0, 11.6), (0.0, 12.2), (-3.0, 11.6), (-D / 2 + 0.8, 9.0)], -W / 2 + 0.3, W / 2 - 0.3, CR)
    p.block((0, 0, 6.9), (W - 2.0, D - 2.0, 0.5), OK, chip=0.03, cuts=1)
    for sx in (-1, 1):
        p.block((sx * (DW / 2 + 0.3), FY - 0.3, 4.2), (0.6, 0.9, 5.6), BK, chip=0.02, cuts=1, bevel=0.05)
    p.block((0, FY - 0.3, 6.9), (DW + 1.2, 0.8, 0.8), GD, chip=0.0, cuts=0, bevel=0.05)
    p.disc((0, -D / 2 - 0.3, 8.9), 1.6, 0.5, GD, seg=14)
    p.disc((0, -D / 2 - 0.45, 8.9), 1.2, 0.5, BK, seg=14)
    for sx in (-1, 1):
        p.block((sx * 6.6, -D / 2 - 0.15, 4.6), (2.6, 0.5, 2.6), OK, chip=0.02, cuts=1, bevel=0.05)
    return p.done()


def build_inside():
    p = P3("Elder_LodgeIn_Interior", MATS)
    bz = FL
    p.block((0, 0, bz + 0.05), (W - 2.6, D - 2.6, 0.12), OK, chip=0.04, cuts=3)
    p.block((0, -2.0, bz + 0.15), (4.0, 7.0, 0.1), LF, chip=0.0, cuts=0, bevel=0.0)
    # three pet pens along the back wall, open to the aisle
    for k, cx in enumerate((-6.5, 0.0, 6.5)):
        for sx in (-1, 1):
            p.block((cx + sx * 2.9, 3.6, bz + 1.1), (0.4, 5.0, 2.2), OK, chip=0.03, cuts=1, bevel=0.05)
        p.block((cx, 1.0, bz + 0.5), (5.8, 0.4, 1.0), OK, chip=0.03, cuts=1, bevel=0.05)
        p.block((cx, 4.2, bz + 0.5), (4.2, 3.0, 0.9), GD, chip=0.08, cuts=2, bevel=0.06)
        p.block((cx, D / 2 - T - 0.4, 4.4), (1.6, 0.4, 2.2), BK, chip=0.02, cuts=1)
    # feed trough along the east wall and water barrels
    p.block((W / 2 - T - 1.0, -3.0, bz + 0.8), (1.6, 5.0, 1.6), OK, chip=0.04, cuts=1, bevel=0.06)
    p.block((W / 2 - T - 1.0, -3.0, bz + 1.7), (2.0, 5.4, 0.4), BK, chip=0.03, cuts=1)
    for k, y in enumerate((-5.5, -4.2)):
        p.drum((-(W / 2 - T - 1.0), y, bz + 1.0), 0.9, 0.9, 2.0, OK, seg=10, chip=0.03, bevel=0.05)
    # saddle rack
    p.block((-(W / 2 - T - 0.4), 0.0, bz + 2.4), (0.5, 4.0, 0.4), OK, chip=0.02, cuts=1)
    for k in range(3):
        p.block((-(W / 2 - T - 0.7), -1.2 + k * 1.2, bz + 1.8), (0.8, 0.8, 1.2), BK, chip=0.03, cuts=1, bevel=0.06)
    for x in (-6.0, 0.0, 6.0):
        p.block((x, -2.0, 6.6), (0.6, D - 2.0, 0.5), OK, chip=0.03, cuts=1)
    return p.done()


def build_stools():
    p = P3("Elder_LodgeIn_Stools", MATS)
    for x, y in ((-3.2, -4.0), (3.4, -3.6)):
        p.drum((x, y, FL + 1.2), 0.8, 0.7, 0.3, OK, seg=8, chip=0.02, bevel=0.03)
        p.drum((x, y, FL + 0.55), 0.25, 0.25, 1.1, BK, seg=6, chip=0.0, bevel=0.02)
    return p.done()


def build_glow():
    p = P3("Elder_LodgeIn_Glow", [M_GLOW])
    p.disc((0, -7.55, 8.9), 0.95, 0.3, 0)
    for sx in (-1, 1):
        p.block((sx * 6.6, -7.45, 4.6), (1.8, 0.3, 1.8), 0, chip=0, cuts=0, bevel=0)
    p.block((-3.6, -8.1, 5.6), (0.5, 0.5, 0.8), 0, chip=0, cuts=0, bevel=0)
    p.block((3.6, -8.1, 5.6), (0.5, 0.5, 0.8), 0, chip=0, cuts=0, bevel=0)
    for x in (-6.0, 0.0, 6.0):
        p.block((x, -2.0, 6.0), (0.6, 0.6, 0.8), 0, chip=0, cuts=0, bevel=0)
    return p.done()


def run():
    objs = [build_body(), build_inside(), build_stools(), build_glow(), ev.build_haystack(), ev.build_trough(), ev.build_perch(), ev.build_fence()]
    print("tris", {o.name: sum(len(q.vertices) - 2 for q in o.data.polygons) for o in objs})
    for o in objs[:2]:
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
    s.render.filepath = OUT + "\\elder_lodgein_front.png"
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + r"\elder_lodgein_raw.blend")


run()
