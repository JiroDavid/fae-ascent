"""Forge Ember Hall v2: hollow tavern ground floor with bar, taps, long tables with benches, hearth, guild board. Origin bottom centre, front -Y.
blender.exe -b --factory-startup --python art/forge_hall_inside.py"""
import math
import sys

import bpy
from mathutils import Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
sys.path.insert(0, ART)
import forge_smithy as fs
from forge_foundry import Piece2
from forge_smithy import OUT, tilt_x, M_STONE, M_STONE2, M_COBBLE, M_SLATE, M_TIMBER, M_IRON, M_EMBER

fs.rng.seed(5522)
ST, S2, CO, SL, TI, IR = range(6)
MATS6 = [M_STONE, M_STONE2, M_COBBLE, M_SLATE, M_TIMBER, M_IRON]
W, D = 34.0, 20.0
HALF = D / 2
H1, H2, RISE = 9.0, 16.5, 11.0
T = 1.6
FL = 2.0
HW = H1 - FL
ZW = FL + HW / 2
DW = 5.4
WALLS = [
    ("west", (-(W / 2 - T / 2), 0, ZW), (T, D, HW)),
    ("east", ((W / 2 - T / 2), 0, ZW), (T, D, HW)),
    ("back", (0, HALF - T / 2, ZW), (W, T, HW)),
]
fx0, fx1 = -W / 2 + T, -DW / 2
fx2, fx3 = DW / 2, W / 2 - T
WALLS += [("frontL", ((fx0 + fx1) / 2, -HALF + T / 2, ZW), (fx1 - fx0, T, HW)), ("frontR", ((fx2 + fx3) / 2, -HALF + T / 2, ZW), (fx3 - fx2, T, HW)),
          ("floor", (0, 0, 1.0), (W + 1.8, D + 1.8, 2.0)),
          ("upper", (0, -0.6, H1 + 3.75), (W + 1.6, D + 1.8, 7.5)), ("roof", (0, -0.6, H2 + RISE / 2 - 0.5), (W, D + 4.4, RISE + 1.0))]
TAB = [(-10.0, -4.5), (-10.0, 1.0), (2.0, -6.0)]
BAR_Y = 4.2


def build_body():
    p = Piece2("Forge_HallIn_Body", MATS6)
    p.block((0, 0, 1.0), (W + 1.8, D + 1.8, 2.0), CO, chip=0.1, cuts=2)
    for name, c, s in WALLS[:5]:
        p.block(c, s, ST, chip=0.14, cuts=2, bevel=0.1)
    for z in (4.6, 7.4):
        for sx, (a, b) in ((-1, (fx0, fx1)), (1, (fx2, fx3))):
            p.block(((a + b) / 2, -HALF - 0.1, z), (b - a + 0.4, 0.5, 0.5), S2, chip=0.05, cuts=1)
        p.block((0, HALF + 0.1, z), (W + 0.4, 0.5, 0.5), S2, chip=0.05, cuts=2)
    p.block((0, -0.6, H1 + 3.75), (W + 1.6, D + 1.8, 7.5), CO, chip=0.08, cuts=2, bevel=0.1)
    for k in range(-4, 5):
        p.block((k * 3.7, -11.8, H1 + 3.75), (0.7, 0.5, 7.4), TI, chip=0.03, cuts=0, bevel=0.04)
        p.block((k * 3.7, 10.6, H1 + 3.75), (0.7, 0.5, 7.4), TI, chip=0.03, cuts=0, bevel=0.04)
    for z in (H1 + 0.4, H1 + 3.8, H2 - 0.3):
        p.block((0, -11.8, z), (W + 1.8, 0.55, 0.7), TI, chip=0.03, cuts=2)
        p.block((0, 10.6, z), (W + 1.8, 0.55, 0.7), TI, chip=0.03, cuts=2)
    for sx in (-1, 1):
        p.block((sx * (W / 2 + 0.85), -0.6, H1 + 3.75), (0.6, D + 1.9, 7.6), TI, chip=0.03, cuts=1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.block((sx * (W / 2 + 0.2), sy * (HALF + 0.2), 5.6), (1.2, 1.2, 7.4), TI, chip=0.04, cuts=1)
    for k in range(-3, 4):
        p.block((k * 4.4, -HALF - 0.15, H1 - 0.2), (0.7, 1.4, 1.4), TI, chip=0.03, cuts=0, bevel=0.04, rot=tilt_x(0.5))
    # porch and door
    for sx in (-1, 1):
        p.block((sx * 4.4, -HALF - 2.6, 5.0), (1.5, 1.5, 6.0), ST, chip=0.1, cuts=1)
    p.block((0, -HALF - 2.6, 8.4), (11.0, 1.6, 1.0), TI, chip=0.04, cuts=2)
    p.block((0, -HALF - 1.4, 9.4), (11.6, 3.6, 0.8), SL, chip=0.06, cuts=2, rot=tilt_x(-0.22), bevel=0.07)
    for sx in (-1, 1):
        p.block((sx * (DW / 2 + 0.5), -HALF - 0.1, 5.5), (1.0, 0.9, 7.0), S2, chip=0.03, cuts=1)
    for wx in (-11.5, -7.2, 7.2, 11.5):
        p.block((wx, -HALF - 0.1, 5.6), (2.8, 0.7, 4.0), S2, chip=0.04, cuts=1)
        p.block((wx, -HALF - 0.15, 7.8), (3.4, 0.9, 0.7), ST, chip=0.06, cuts=1)
    for sx in (-1, 1):
        n = 7
        for k in range(n):
            wdt = (D - 1.0) * (1 - k / (n + 0.5))
            p.block((sx * (W / 2 - 0.1), -0.6, H2 + 0.3 + k * 1.5), (1.4, wdt, 1.6), ST, chip=0.07, cuts=1, bevel=0.06)
    ang = math.atan2(RISE, HALF)
    slope = math.hypot(HALF, RISE) + 2.2
    for sy in (-1, 1):
        cy = sy * (HALF / 2 + 0.5) - 0.6
        cz = H2 + RISE / 2 - 0.2
        p.block((0, cy, cz), (W - 1.0, slope, 1.0), SL, chip=0.1, cuts=2, rot=tilt_x(-sy * ang), bevel=0.1)
    p.block((0, -0.6, H2 + RISE + 0.25), (W - 0.6, 1.5, 1.0), TI, chip=0.04, cuts=2)
    p.block((-8.0, 3.0, H2 + 6.0), (4.0, 4.0, 11.0), ST, chip=0.12, cuts=2)
    p.block((-8.0, 3.0, H2 + 11.8), (5.0, 5.0, 1.0), S2, chip=0.06, cuts=1)
    tx, ty = 18.4, 6.0
    p.drum((tx, ty, 14.0), 5.4, 5.0, 24.0, ST, seg=10, chip=0.15)
    for z, r in ((7.0, 5.8), (14.0, 5.6), (21.0, 5.5)):
        p.drum((tx, ty, z), r, r, 0.8, S2, seg=10, chip=0.05, bevel=0.06)
    p.drum((tx, ty, 26.6), 6.4, 6.4, 1.2, TI, seg=10, chip=0.05, bevel=0.07)
    p.drum((tx, ty, 32.6), 6.4, 0.4, 10.8, SL, seg=10, chip=0.12, bevel=0.07)
    p.block((tx, ty, 38.6), (0.5, 0.5, 3.0), IR, chip=0.0, cuts=0, bevel=0.03)
    for k in range(3):
        a = math.radians(60 + k * 50)
        p.block((tx + math.cos(a) * 5.35, ty + math.sin(a) * 5.35, 18.0 + k * 2.0), (1.4, 0.4, 3.2), TI, chip=0.02, cuts=0, bevel=0.04, rot=Matrix.Rotation(a - math.pi / 2, 4, "Z"))
    return p.done()


def build_inside():
    p = Piece2("Forge_HallIn_Interior", MATS6)
    bz = FL
    p.block((0, 0, bz + 0.05), (W - 3.4, D - 3.4, 0.12), CO, chip=0.05, cuts=3)
    p.block((0, -2.0, bz + 0.15), (6.0, 14.0, 0.1), IR, chip=0.0, cuts=0, bevel=0.0)
    # bar counter with a stone top and a back bar shelf
    p.block((8.0, BAR_Y, bz + 1.6), (13.0, 2.4, 3.2), TI, chip=0.05, cuts=3)
    p.block((8.0, BAR_Y, bz + 3.3), (13.8, 3.0, 0.4), S2, chip=0.04, cuts=3)
    for k in range(5):
        x = 3.0 + k * 2.4
        p.block((x, BAR_Y - 1.0, bz + 3.9), (0.35, 0.35, 0.6), IR, chip=0.0, cuts=0, bevel=0.03)
        p.drum((x, BAR_Y + 0.3, bz + 3.9), 0.35, 0.3, 0.55, TI, seg=8, chip=0.0, bevel=0.03)
    for z in (5.4, 7.2):
        p.block((5.0, HALF - T - 0.4, z), (16.0, 0.8, 0.35), TI, chip=0.03, cuts=2)
        for k in range(9):
            p.drum((-2.5 + k * 1.8, HALF - T - 0.4, z + 0.5), 0.35, 0.3, 0.55, IR if k % 2 else S2, seg=8, chip=0.0, bevel=0.03)
    for k, (x, y) in enumerate(((11.2, 7.4), (13.4, 7.4), (14.6, 5.6))):
        p.drum((x, y, bz + 1.5), 1.1, 1.1, 3.0, TI, seg=10, chip=0.03, bevel=0.05)
        p.drum((x, y, bz + 1.5), 1.25, 1.25, 0.25, IR, seg=10, chip=0.0, bevel=0.03)
    # hearth against the west back corner
    p.block((-11.0, HALF - T - 1.6, bz + 2.5), (6.0, 3.0, 5.0), ST, chip=0.12, cuts=2)
    p.block((-11.0, HALF - T - 1.6, bz + 5.2), (6.6, 3.4, 0.6), S2, chip=0.05, cuts=2)
    p.block((-11.0, HALF - T - 1.6, bz + 7.0), (3.6, 2.4, 3.0), ST, chip=0.1, cuts=2)
    # guild board on the east wall
    p.block((W / 2 - T - 0.3, -3.0, 6.0), (0.5, 7.0, 3.6), TI, chip=0.03, cuts=2)
    for k in range(5):
        p.block((W / 2 - T - 0.65, -5.6 + k * 1.3, 6.0 + (k % 2) * 0.5), (0.2, 0.9, 1.1), S2, chip=0.02, cuts=0, bevel=0.03)
    p2 = Piece2("Forge_HallIn_Tables", MATS6)
    # tables with benches
    for tx, ty in TAB:
        p2.block((tx, ty, bz + 3.0), (7.4, 2.4, 0.4), TI, chip=0.04, cuts=2)
        for sx in (-1, 1):
            for sy in (-1, 1):
                p2.block((tx + sx * 3.2, ty + sy * 0.9, bz + 1.4), (0.5, 0.5, 2.8), TI, chip=0.03, cuts=1)
        for sy in (-1, 1):
            p2.block((tx, ty + sy * 2.1, bz + 1.5), (6.8, 0.9, 0.35), TI, chip=0.03, cuts=1)
            for sx in (-1, 1):
                p2.block((tx + sx * 2.8, ty + sy * 2.1, bz + 0.7), (0.5, 0.7, 1.4), TI, chip=0.03, cuts=0)
        p2.drum((tx - 1.5, ty, bz + 3.5), 0.3, 0.28, 0.6, IR, seg=8, chip=0.0, bevel=0.03)
        p2.drum((tx + 1.2, ty + 0.4, bz + 3.5), 0.3, 0.28, 0.6, IR, seg=8, chip=0.0, bevel=0.03)
    p2.done()
    for x in (-12.0, -4.0, 4.0, 12.0):
        p.block((x, 0, 8.6), (0.9, D - 2.0, 0.7), TI, chip=0.03, cuts=1)
    return p.done()


def build_glow():
    p = Piece2("Forge_HallIn_Glow", [M_EMBER])
    for wx in (-11.5, -7.2, 7.2, 11.5):
        p.block((wx, -HALF - 0.5, 5.6), (2.0, 0.25, 3.0), 0, chip=0, cuts=0, bevel=0)
    for k in range(-3, 4, 2):
        p.block((k * 4.4 + 2.2, -12.15, H1 + 4.6), (1.4, 0.25, 2.2), 0, chip=0, cuts=0, bevel=0)
    for a in (35, 85):
        r = math.radians(a)
        p.block((18.4 + math.cos(r) * 5.3, 6.0 + math.sin(r) * 5.3, 22.0), (0.7, 0.3, 2.4), 0, chip=0, cuts=0, bevel=0, rot=Matrix.Rotation(r - math.pi / 2, 4, "Z"))
    p.block((-11.0, HALF - T - 3.15, FL + 2.0), (3.6, 0.15, 2.0), 0, chip=0, cuts=0, bevel=0)
    for x in (-8.0, 0.0, 8.0):
        p.block((x, 0, 8.1), (0.9, 0.9, 0.7), 0, chip=0, cuts=0, bevel=0)
    return p.done()


def build_stools():
    p = Piece2("Forge_HallIn_Stools", MATS6)
    for x in (4.0, 6.0, 8.0, 10.0):
        p.drum((x, BAR_Y - 2.2, FL + 1.25), 0.9, 0.8, 0.3, TI, seg=8, chip=0.02, bevel=0.03)
        p.drum((x, BAR_Y - 2.2, FL + 0.6), 0.28, 0.28, 1.2, IR, seg=6, chip=0.0, bevel=0.02)
    return p.done()


def run():
    objs = [build_body(), build_inside(), build_glow(), build_stools()]
    print("tris", {o.name: sum(len(q.vertices) - 2 for q in o.data.polygons) for o in objs})
    vs = [v.co for v in objs[0].data.vertices]
    print("BODYBB", min(v.x for v in vs), max(v.x for v in vs), min(v.y for v in vs), max(v.y for v in vs), min(v.z for v in vs), max(v.z for v in vs))
    print("WALLS", WALLS)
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
    loc, tgt = (-26, -66, 30), (4, 0, 16)
    cam.location = loc
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = OUT + "\\forge_hallin_front.png"
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + r"\forge_hallin_raw.blend")


run()
