"""Forge Smithy v2: hollow hall with the forge, anvil, quench trough, weapon racks and workbench inside. Origin bottom centre, front -Y.
blender.exe -b --factory-startup --python art/forge_smithy_inside.py"""
import math
import sys

import bpy
from mathutils import Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
sys.path.insert(0, ART)
import forge_smithy as fs
from forge_foundry import Piece2 as Piece
from forge_smithy import OUT, tilt_x, tilt_y, M_STONE, M_STONE2, M_COBBLE, M_SLATE, M_TIMBER, M_IRON, M_EMBER

fs.rng.seed(907)
MATS6 = [M_STONE, M_COBBLE, M_TIMBER, M_SLATE, M_IRON, M_STONE2]
ST, CO, TI, SL, IR, S2 = range(6)
W, D, H, RIDGE = 30.0, 24.0, 12.0, 12.0
HALF = D / 2
T = 1.8
FL = 2.2
HW = H - FL
ZW = FL + HW / 2
DX, DW = -6.0, 4.6
WALLS = [
    ("west", (-(W / 2 - T / 2), 0, ZW), (T, D, HW)),
    ("east", ((W / 2 - T / 2), 0, ZW), (T, D, HW)),
    ("back", (0, HALF - T / 2, ZW), (W, T, HW)),
]
a0, a1 = -W / 2 + T, DX - DW / 2
b0, b1 = DX + DW / 2, W / 2 - T
WALLS += [("frontL", ((a0 + a1) / 2, -HALF + T / 2, ZW), (a1 - a0, T, HW)), ("frontR", ((b0 + b1) / 2, -HALF + T / 2, ZW), (b1 - b0, T, HW)),
          ("lintel", (DX, -HALF + T / 2, 10.9), (DW, T, 2.2)), ("floor", (0, 0, 1.1), (W + 1.6, D + 1.6, 2.2)),
          ("roof", (0, 0, H + RIDGE / 2 - 0.5), (W + 3.0, D + 3.0, RIDGE + 1.0))]
HX, HY = 10.5, 4.5


def build_body():
    p = Piece("Forge_SmithyIn_Body", MATS6)
    p.block((0, 0, 1.1), (W + 1.6, D + 1.6, 2.2), CO, chip=0.1, cuts=2)
    for name, c, s in WALLS[:6]:
        p.block(c, s, ST, chip=0.14, cuts=2, bevel=0.1)
    p.block((DX, -HALF + T / 2, 10.9), (DW, T, 2.2), ST, chip=0.1, cuts=1) if False else None
    for z in (5.6, 9.0):
        for sy in (-1, 1):
            if sy == -1:
                for (x0_, x1_) in ((a0, a1), (b0, b1)):
                    p.block(((x0_ + x1_) / 2, -HALF - 0.12, z), (x1_ - x0_ + 0.4, 0.5, 0.55), S2, chip=0.05, cuts=1)
            else:
                p.block((0, HALF + 0.12, z), (W + 0.4, 0.5, 0.55), S2, chip=0.05, cuts=2)
        for sx in (-1, 1):
            p.block((sx * (W / 2 + 0.12), 0, z), (0.5, D + 0.4, 0.55), S2, chip=0.05, cuts=2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for k in range(5):
                wide = 3.4 if k % 2 == 0 else 2.4
                p.block((sx * (W / 2 - 0.9 + 0.3), sy * (HALF - 1.0 + 0.3), 2.2 + 1.0 + k * 1.95), (wide, wide * 0.85, 1.7), S2, chip=0.07, cuts=0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.block((sx * (W / 2 + 0.1), sy * (HALF + 0.1), 7.2), (1.1, 1.1, 10.2), TI, chip=0.04, cuts=1)
    for sy in (-1, 1):
        p.block((0, sy * (HALF + 0.35), H - 0.1), (W + 1.4, 1.2, 0.95), TI, chip=0.04, cuts=2)
    for sx in (-1, 1):
        p.block((sx * (W / 2 + 0.35), 0, H - 0.1), (1.2, D + 1.4, 0.95), TI, chip=0.04, cuts=2)
    wx = 6.5
    for sx in (-1, 1):
        p.block((DX + sx * (DW / 2 + 0.6), -HALF - 0.1, 2.2 + 3.6), (1.2, 0.9, 7.6), TI, chip=0.03, cuts=1)
    p.block((DX, -HALF - 0.1, 2.2 + 7.8), (6.6, 1.2, 1.1), ST, chip=0.1, cuts=2)
    p.block((wx, -HALF - 0.1, 7.4), (7.4, 0.7, 5.6), TI, chip=0.03, cuts=1)
    for sx in (-1, 1):
        p.block((wx + sx * 4.2, -HALF - 0.15, 7.4), (1.0, 1.3, 6.2), ST, chip=0.1, cuts=1)
    p.block((wx, -HALF - 0.15, 10.5), (9.0, 1.3, 1.0), ST, chip=0.1, cuts=2)
    p.block((wx, -HALF - 0.15, 4.4), (9.0, 1.6, 1.0), ST, chip=0.1, cuts=2)
    for k in (-1, 0, 1):
        p.block((wx + k * 1.7, -HALF - 0.62, 7.4), (0.3, 0.3, 4.2), IR, chip=0.0, cuts=0, bevel=0.03)
    p.prism([(-HALF, H), (HALF, H), (0.0, H + RIDGE - 1.6)], -W / 2 + 0.3, W / 2 - 0.3, ST)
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
        p.block((sx * (W / 2 + 1.7), 0, H + RIDGE - 3.0), (0.8, 1.1, 6.0), TI, chip=0.03, cuts=1, bevel=0.05)
    cx, cy = HX, HY
    p.block((cx, cy, 20.0), (6.0, 6.0, 20.0), ST, chip=0.14, cuts=2, bevel=0.1)
    p.block((cx, cy, 20.0 + 10.8), (7.4, 7.4, 1.6), S2, chip=0.08, cuts=2)
    for z in (17.0, 23.0):
        p.block((cx, cy, z), (6.6, 6.6, 0.7), S2, chip=0.05, cuts=2)
    p.block((cx, cy, 20.0 + 12.1), (6.0, 6.0, 1.2), ST, chip=0.1, cuts=2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.block((cx + sx * 2.7, cy + sy * 2.7, 20.0 + 13.2), (0.9, 0.9, 1.4), S2, chip=0.05, cuts=1)
    return p.done()


def build_inside():
    p = Piece("Forge_SmithyIn_Interior", MATS6)
    bz = FL
    p.block((0, 0, bz + 0.05), (W - 3.8, D - 3.8, 0.12), CO, chip=0.05, cuts=3)
    p.block((-2.0, -1.0, bz + 0.15), (8.0, 14.0, 0.1), IR, chip=0.0, cuts=0, bevel=0.0)
    # forge hearth under the chimney, with an open hood
    p.block((HX, HY + 0.6, bz + 1.6), (8.0, 4.6, 3.2), ST, chip=0.12, cuts=3)
    p.block((HX, HY + 0.6, bz + 3.4), (8.6, 5.0, 0.6), S2, chip=0.05, cuts=2)
    p.block((HX, HY + 2.6, bz + 7.0), (6.4, 1.6, 7.6), ST, chip=0.1, cuts=2)
    p.block((HX, HY - 1.2, bz + 7.0), (6.8, 1.2, 0.8), S2, chip=0.05, cuts=2)
    for sx in (-1, 1):
        p.block((HX + sx * 3.2, HY + 0.6, bz + 6.5), (1.0, 4.4, 6.6), ST, chip=0.1, cuts=2)
    # bellows beside the hearth
    p.block((HX - 5.6, HY + 1.0, bz + 1.0), (2.6, 3.0, 2.0), TI, chip=0.04, cuts=2)
    p.block((HX - 5.6, HY + 1.0, bz + 2.3), (2.8, 3.4, 0.5), IR, chip=0.0, cuts=0, bevel=0.04, rot=tilt_y(0.25))
    p.block((HX - 4.2, HY + 0.4, bz + 1.5), (1.6, 0.4, 0.4), IR, chip=0.0, cuts=0, bevel=0.03)
    # central anvil on a block
    p.block((0.0, -1.0, bz + 1.4), (3.0, 2.4, 2.8), TI, chip=0.06, cuts=2, bevel=0.12)
    p.block((0.0, -1.0, bz + 3.1), (4.2, 1.5, 0.9), IR, chip=0.02, cuts=1, bevel=0.07)
    p.block((0.0, -1.0, bz + 3.8), (3.2, 1.2, 0.6), IR, chip=0.02, cuts=1, bevel=0.06)
    p.block((2.6, -1.0, bz + 3.7), (1.8, 0.9, 0.4), IR, chip=0.02, cuts=1, bevel=0.05, rot=tilt_y(0.18))
    # quench trough
    p.block((-3.2, 5.2, bz + 0.9), (6.0, 2.4, 1.8), ST, chip=0.1, cuts=2, bevel=0.1)
    p.block((-3.2, 5.2, bz + 2.0), (6.4, 2.8, 0.4), S2, chip=0.05, cuts=2)
    # workbench along the west wall
    p.block((-W / 2 + T + 1.6, -1.0, bz + 1.6), (2.8, 8.0, 0.5), TI, chip=0.04, cuts=2)
    for sy in (-1, 1):
        p.block((-W / 2 + T + 1.6, -1.0 + sy * 3.4, bz + 0.8), (0.5, 0.6, 1.6), TI, chip=0.03, cuts=0)
        p.block((-W / 2 + T + 1.6, -1.0 + sy * 3.4, bz + 3.6), (0.4, 0.4, 1.2), IR, chip=0.0, cuts=0, bevel=0.03)
    # weapon racks on the back wall
    for rx in (-9.0, -3.0, 3.0):
        p.block((rx, HALF - T - 0.5, 6.0), (4.8, 0.7, 0.5), TI, chip=0.03, cuts=1)
        p.block((rx, HALF - T - 0.5, 4.2), (4.8, 0.7, 0.5), TI, chip=0.03, cuts=1)
        for k in range(4):
            p.block((rx - 1.8 + k * 1.2, HALF - T - 0.9, 5.2), (0.28, 0.2, 4.4), IR, chip=0.0, cuts=0, bevel=0.03)
            p.block((rx - 1.8 + k * 1.2, HALF - T - 0.9, 6.6), (0.9, 0.2, 0.25), IR, chip=0.0, cuts=0, bevel=0.03)
    # coal barrels and tool crates
    for k, (x, y) in enumerate(((-11.5, 7.5), (-9.4, 8.0), (4.5, 8.2))):
        p.drum((x, y, bz + 1.4), 1.3, 1.3, 2.8, TI, seg=10, chip=0.03, bevel=0.05)
        p.drum((x, y, bz + 1.4), 1.45, 1.45, 0.3, IR, seg=10, chip=0.0, bevel=0.03)
    p.block((-11.5, -7.5, bz + 1.0), (2.0, 2.0, 2.0), TI, chip=0.04, cuts=1, bevel=0.05)
    for x in (-8.0, 0.0, 8.0):
        p.block((x, 0, 11.0), (1.0, D - 2.4, 0.9), TI, chip=0.03, cuts=1)
    return p.done()


def build_glow():
    p = Piece("Forge_SmithyIn_Glow", [M_EMBER])
    p.block((6.5, -HALF - 0.45, 7.4), (5.6, 0.3, 3.8), 0, chip=0, cuts=0, bevel=0)
    p.block((HX, HY, 20.0 + 12.75), (4.6, 4.6, 0.3), 0, chip=0, cuts=0, bevel=0)
    for k in range(5):
        p.block((DX + (k - 2) * 1.0, -HALF - 1.2, 2.2 + 8.0), (0.28, 0.2, 0.7 + (k % 2) * 0.3), 0, chip=0, cuts=0, bevel=0)
    p.block((HX, HY + 0.6, FL + 3.75), (6.0, 3.4, 0.2), 0, chip=0, cuts=0, bevel=0)
    for x in (-8.0, 8.0):
        p.block((x, -3.0, 10.4), (0.9, 0.9, 0.9), 0, chip=0, cuts=0, bevel=0)
    return p.done()


def build_stools():
    p = Piece("Forge_SmithyIn_Stools", MATS6)
    for x, y in ((-6.0, 4.0), (-10.0, 2.0), (6.0, -5.0)):
        p.block((x, y, FL + 1.25), (1.8, 1.8, 0.3), TI, chip=0.02, cuts=0, bevel=0.04)
        p.block((x, y, FL + 0.6), (0.6, 0.6, 1.2), IR, chip=0.0, cuts=0, bevel=0.02)
    return p.done()


def run():
    objs = [build_body(), build_inside(), build_glow(), build_stools()]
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
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.1, 0.09, 0.11, 1)
    s.world = w
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
    s.collection.objects.link(sun)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 24
    s.collection.objects.link(cam)
    s.camera = cam
    loc, tgt = (-26, -66, 30), (2, 0, 14)
    cam.location = loc
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = OUT + "\\forge_smithyin_front.png"
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + r"\forge_smithyin_raw.blend")


run()
