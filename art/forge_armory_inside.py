"""Forge Sword Armory v2: a HOLLOW hall you can walk into, with a counter, sword wall, hearth, anvil, barrels and stools.
Same exterior look as forge_armory.py. Origin: hall centre on the floor, front is -Y. Doorway 5.6 wide at the front.
Collision for the walls is added in Studio as plain blocks from the WALLS table below (printed at the end).
blender.exe -b --factory-startup --python art/forge_armory_inside.py"""
import math
import sys

import bpy
from mathutils import Vector

ART = r"E:\Roblox Games\anime-fighter\art"
sys.path.insert(0, ART)
import forge_smithy as fs
from forge_foundry import Piece2
from forge_smithy import OUT, tilt_x, tilt_y, M_STONE, M_STONE2, M_COBBLE, M_SLATE, M_TIMBER, M_IRON, M_EMBER

fs.rng.seed(6610)
ST, S2, CO, SL, TI, IR = range(6)
MATS6 = [M_STONE, M_STONE2, M_COBBLE, M_SLATE, M_TIMBER, M_IRON]
W, D, H = 30.0, 17.0, 10.0
FY = -D / 2
T = 1.6
FLOOR = 1.8
DOOR = 5.6
ZW = (H + FLOOR) / 2
HW = H - FLOOR
WALLS = [
    ("west", (-(W / 2 - T / 2), 0, ZW), (T, D, HW)),
    ("east", ((W / 2 - T / 2), 0, ZW), (T, D, HW)),
    ("back", (0, D / 2 - T / 2, ZW), (W, T, HW)),
    ("frontL", (-(DOOR / 2 + (W / 2 - DOOR / 2) / 2), FY + T / 2, ZW), (W / 2 - DOOR / 2, T, HW)),
    ("frontR", ((DOOR / 2 + (W / 2 - DOOR / 2) / 2), FY + T / 2, ZW), (W / 2 - DOOR / 2, T, HW)),
    ("lintel", (0, FY + T / 2, 8.9), (DOOR, T, 2.2)),
    ("floor", (0, 0, 0.9), (W + 3.0, D + 3.0, 1.8)),
]


def build_body():
    p = Piece2("Forge_ArmoryIn_Body", MATS6)
    p.block((0, 0, 0.9), (W + 3.0, D + 3.0, 1.8), CO, chip=0.1, cuts=3)
    for name, c, s in WALLS[:6]:
        p.block(c, s, ST, chip=0.14, cuts=2, bevel=0.08)
    for z in (4.6, 8.0):
        fw = W / 2 - DOOR / 2 - 0.8
        for sx in (-1, 1):
            p.block((sx * (DOOR / 2 + 0.8 + fw / 2 + 0.4), FY - 0.25, z), (fw + 0.8, 0.5, 0.6), S2, chip=0.05, cuts=2)
        p.block((0, D / 2 + 0.25, z), (W + 0.8, 0.5, 0.6), S2, chip=0.05, cuts=3)
        for sx in (-1, 1):
            p.block((sx * (W / 2 + 0.25), 0, z), (0.5, D + 0.8, 0.6), S2, chip=0.05, cuts=3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for k in range(4):
                p.block((sx * (W / 2 + 0.05), sy * (D / 2 + 0.05), 2.6 + k * 2.0), (1.8, 1.8, 1.7), S2, chip=0.07, cuts=1, corner_break=0.4)
    p.prism([(-D / 2 - 1.6, H - 0.2), (D / 2 + 1.6, H - 0.2), (D / 2 + 1.6, H + 0.4), (0.0, H + 6.4), (-D / 2 - 1.6, H + 0.4)], -W / 2 - 1.2, W / 2 + 1.2, SL)
    p.block((0, 0, H + 6.6), (W + 2.8, 1.2, 0.9), S2, chip=0.05, cuts=3, bevel=0.08)
    for k in range(9):
        x = -W / 2 + 1.2 + k * (W - 2.4) / 8
        p.block((x, FY - 1.9, H + 0.1), (0.7, 0.7, 0.7), TI, chip=0.02, cuts=0, bevel=0.03)
    for sx in (-1, 1):
        p.block((sx * (DOOR / 2 + 0.8), FY - 0.3, 4.9), (1.6, 1.4, 6.6), S2, chip=0.08, cuts=2)
    p.block((0, FY - 0.3, 8.5), (DOOR + 3.2, 1.4, 1.5), S2, chip=0.08, cuts=2)
    p.block((0, FY - 1.9, 0.625), (10.0, 2.6, 1.25), CO, chip=0.04, cuts=2)
    p.block((0, FY - 4.2, 0.35), (9.0, 2.2, 0.7), CO, chip=0.04, cuts=2)
    p.block((0, FY - 0.9, 11.0), (9.6, 1.8, 3.8), S2, chip=0.08, cuts=2)
    p.block((0, FY - 0.9, 13.1), (10.4, 2.2, 0.7), ST, chip=0.05, cuts=2)
    for s_ in (-1, 1):
        p.block((0, FY - 2.0, 11.2), (0.5, 0.35, 3.8), IR, chip=0.0, cuts=0, bevel=0.03, rot=tilt_y(s_ * 0.7))
    p.block((0, FY - 2.05, 11.2), (0.9, 0.4, 0.9), S2, chip=0.03, cuts=1, bevel=0.05)
    for x in (-5.5, 5.5, -13.2, 13.2):
        p.block((x, FY - 1.2, 3.9), (1.5, 1.6, 4.2), ST, chip=0.1, cuts=1, corner_break=0.3)
    p.block((10.0, 3.0, H + 5.6), (3.0, 3.0, 5.0), ST, chip=0.12, cuts=2)
    p.block((10.0, 3.0, H + 8.4), (3.6, 3.6, 0.8), S2, chip=0.04, cuts=1)
    return p.done()


def build_inside():
    p = Piece2("Forge_ArmoryIn_Interior", MATS6)
    bz = FLOOR
    p.block((0, 0, bz + 0.05), (W - 3.4, D - 3.4, 0.12), CO, chip=0.04, cuts=3)
    p.block((0, -1.0, bz + 0.2), (9.0, 7.0, 0.1), IR, chip=0.0, cuts=0, bevel=0.0)
    # counter, across the room two thirds back
    p.block((-4.0, 1.5, bz + 1.4), (12.0, 2.2, 2.8), TI, chip=0.04, cuts=3)
    p.block((-4.0, 1.5, bz + 2.9), (12.8, 2.8, 0.4), S2, chip=0.04, cuts=3)
    p.block((-10.6, 1.5, bz + 1.4), (2.2, 2.2, 2.8), TI, chip=0.04, cuts=1)
    # sword wall on the back
    p.block((-2.0, D / 2 - T - 0.2, 5.6), (22.0, 0.4, 4.6), TI, chip=0.03, cuts=3)
    for k in range(9):
        x = -11.0 + k * 2.5
        p.block((x, D / 2 - T - 0.6, 5.8), (0.4, 0.22, 4.2), IR, chip=0.0, cuts=0, bevel=0.03, rot=tilt_y((k % 3 - 1) * 0.06))
        p.block((x, D / 2 - T - 0.6, 7.2), (1.4, 0.3, 0.3), IR, chip=0.0, cuts=0, bevel=0.03)
        p.block((x, D / 2 - T - 0.6, 8.0), (0.36, 0.3, 1.2), TI, chip=0.0, cuts=0, bevel=0.03)
    # shelf and shields on the west wall
    p.block((-(W / 2 - T - 0.5), -1.0, 5.0), (0.9, 9.0, 0.4), TI, chip=0.03, cuts=2)
    for k in range(4):
        p.block((-(W / 2 - T - 0.25), -4.5 + k * 2.6, 6.8), (0.3, 1.8, 1.8), SL, chip=0.03, cuts=1, bevel=0.06)
        p.block((-(W / 2 - T - 0.3), -4.5 + k * 2.6, 6.8), (0.3, 0.7, 0.7), IR, chip=0.0, cuts=0, bevel=0.03)
    # hearth under the chimney (east back corner)
    hx, hy = 10.0, D / 2 - T - 1.6
    p.block((hx, hy, bz + 1.6), (5.2, 2.6, 3.2), ST, chip=0.1, cuts=2)
    p.block((hx, hy, bz + 3.4), (5.8, 3.0, 0.5), S2, chip=0.05, cuts=2)
    p.block((hx, hy - 0.2, bz + 5.2), (3.4, 2.0, 3.2), ST, chip=0.08, cuts=2)
    # anvil and workbench
    p.block((6.0, -3.2, bz + 0.9), (2.4, 2.0, 1.8), TI, chip=0.03, cuts=1)
    p.block((6.0, -3.2, bz + 2.2), (3.2, 1.4, 0.9), IR, chip=0.02, cuts=1, bevel=0.05)
    p.block((8.0, -3.2, bz + 2.2), (1.6, 0.8, 0.5), IR, chip=0.0, cuts=0, bevel=0.04)
    p.block((6.0, -3.2, bz + 3.0), (3.4, 1.5, 0.6), IR, chip=0.02, cuts=1, bevel=0.05)
    p.block((-8.5, -5.5, bz + 1.6), (6.0, 2.6, 0.5), TI, chip=0.03, cuts=2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.block((-8.5 + sx * 2.6, -5.5 + sy * 1.0, bz + 0.8), (0.5, 0.5, 1.6), TI, chip=0.02, cuts=0)
    p.block((-8.5, -5.5, bz + 2.1), (4.5, 0.5, 0.25), IR, chip=0.0, cuts=0, bevel=0.03)
    # barrels and crates
    for k, (x, y) in enumerate(((-11.5, 5.0), (-9.6, 5.6), (11.6, -5.5))):
        p.drum((x, y, bz + 1.4), 1.3, 1.3, 2.8, TI, seg=10, chip=0.03, bevel=0.05)
        p.drum((x, y, bz + 2.5), 1.4, 1.4, 0.25, IR, seg=10, chip=0.0, bevel=0.03)
    p.block((12.2, 5.4, bz + 0.9), (1.8, 1.8, 1.8), TI, chip=0.04, cuts=1, bevel=0.05)
    return p.done()


def build_stools():
    p = Piece2("Forge_ArmoryIn_Stools", MATS6)
    for k, (x, y) in enumerate(((-1.5, -3.5), (1.8, -4.4), (-5.0, -3.0))):
        p.drum((x, y, FLOOR + 1.05), 0.95, 0.85, 0.3, TI, seg=8, chip=0.02, bevel=0.03)
        p.drum((x, y, FLOOR + 0.5), 0.3, 0.3, 1.0, IR, seg=6, chip=0.0, bevel=0.02)
    return p.done()


def build_glow():
    p = Piece2("Forge_ArmoryIn_Glow", [M_EMBER])
    for s_ in (-1, 1):
        p.block((0, FY - 2.25, 11.2), (0.3, 0.12, 3.4), 0, chip=0, cuts=0, bevel=0, rot=tilt_y(s_ * 0.7))
    p.block((10.0, 3.0, H + 8.9), (2.2, 2.2, 0.25), 0, chip=0, cuts=0, bevel=0)
    hx, hy = 10.0, D / 2 - T - 1.6
    p.block((hx, hy - 1.35, FLOOR + 5.0), (2.4, 0.15, 1.4), 0, chip=0, cuts=0, bevel=0)
    p.block((hx, hy - 1.35, FLOOR + 2.4), (2.8, 0.15, 1.0), 0, chip=0, cuts=0, bevel=0)
    for x in (-8.0, 0.0, 8.0):
        p.block((x, -1.5, 9.1), (0.8, 0.8, 1.0), 0, chip=0, cuts=0, bevel=0)
    for x in (-10.5, 10.5):
        p.block((x, FY + 0.2, 5.0), (0.7, 0.2, 3.0), 0, chip=0, cuts=0, bevel=0)
    return p.done()


def build_lanterns():
    p = Piece2("Forge_ArmoryIn_Lanterns", MATS6)
    for x in (-8.0, 0.0, 8.0):
        p.block((x, -1.5, 9.8), (0.18, 0.18, 1.2), IR, chip=0.0, cuts=0, bevel=0.0)
        p.block((x, -1.5, 8.5), (1.3, 1.3, 0.3), IR, chip=0.0, cuts=0, bevel=0.03)
        p.block((x, -1.5, 9.5), (1.3, 1.3, 0.25), IR, chip=0.0, cuts=0, bevel=0.03)
    return p.done()


def build_rack():
    p = Piece2("Forge_ArmoryIn_Rack", MATS6)
    cx, cy = -13.0, FY - 6.0
    p.block((cx, cy, 0.4), (9.0, 2.4, 0.8), CO, chip=0.05, cuts=2)
    for sx in (-1, 1):
        p.block((cx + sx * 4.2, cy, 3.6), (0.7, 0.9, 6.4), TI, chip=0.03, cuts=1)
    p.block((cx, cy, 6.6), (9.4, 0.9, 0.7), TI, chip=0.03, cuts=2)
    p.block((cx, cy, 3.0), (8.6, 0.8, 0.6), TI, chip=0.03, cuts=2)
    for k in range(4):
        x = cx - 3.0 + k * 2.0
        p.block((x, cy, 3.6), (0.4, 0.22, 5.8), IR, chip=0.0, cuts=0, bevel=0.03, rot=tilt_y((k - 1.5) * 0.04))
        p.block((x, cy, 6.3), (1.4, 0.3, 0.3), IR, chip=0.0, cuts=0, bevel=0.03)
        p.block((x, cy, 7.4), (0.35, 0.3, 1.5), TI, chip=0.0, cuts=0, bevel=0.03)
    return p.done()


def build_stone():
    p = Piece2("Forge_ArmoryIn_Whetstone", MATS6)
    cx, cy = 12.0, FY - 5.5
    p.block((cx, cy, 1.1), (3.4, 2.4, 2.2), ST, chip=0.08, cuts=2)
    p.drum((cx, cy, 3.6), 1.6, 1.6, 0.6, S2, seg=10, chip=0.02, bevel=0.05)
    p.block((cx + 2.6, cy, 3.0), (0.4, 0.4, 2.4), IR, chip=0.0, cuts=0, bevel=0.03)
    return p.done()


def run():
    objs = [build_body(), build_inside(), build_stools(), build_glow(), build_lanterns(), build_rack(), build_stone()]
    print("tris", {o.name: sum(len(q.vertices) - 2 for q in o.data.polygons) for o in objs})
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
    fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "SUN"))
    fill.data.energy = 1.2
    fill.rotation_euler = (math.radians(60), 0, math.radians(140))
    s.collection.objects.link(fill)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 24
    s.collection.objects.link(cam)
    s.camera = cam
    for name, (loc, tgt) in {"front": ((-20, -60, 28), (0, -2, 7)), "back": ((28, 60, 30), (0, 0, 7))}.items():
        cam.location = loc
        cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        s.render.filepath = OUT + "\\forge_armoryin_" + name + ".png"
        bpy.ops.render.render(write_still=True)
    cam.data.lens = 18
    for name, (loc, tgt) in {"in_a": ((-1, -12.8, 5.2), (1, 6, 4.6)), "in_b": ((-1, 4.5, 6.0), (4, -10, 3.0))}.items():
        cam.location = loc
        cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        s.render.filepath = OUT + "\\forge_armoryin_" + name + ".png"
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + r"\forge_armoryin_raw.blend")


if __name__ == "__main__":
    run()
