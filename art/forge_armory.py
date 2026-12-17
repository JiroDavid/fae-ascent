"""Forge cavern city: the Sword Armory. A long low basalt hall under a heavy slate roof, big iron-strapped double door,
crossed-blade emblem over it, glowing blade slits, plus a loose Sword Rack and Whetstone. Origin: hall centre on the floor, front is -Y.
blender.exe -b --factory-startup --python art/forge_armory.py
"""
import math
import sys

import bpy
from mathutils import Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
sys.path.insert(0, ART)
import forge_smithy as fs
from forge_foundry import Piece2
from forge_smithy import OUT, tilt_x, tilt_y, M_STONE, M_STONE2, M_COBBLE, M_SLATE, M_TIMBER, M_IRON, M_EMBER

fs.rng.seed(4410)
ST, S2, CO, SL, TI, IR = range(6)
MATS6 = [M_STONE, M_STONE2, M_COBBLE, M_SLATE, M_TIMBER, M_IRON]
W, D, H = 30.0, 17.0, 10.0
FY = -D / 2


def build_body():
    p = Piece2("Forge_Armory_Body", MATS6)
    p.block((0, 0, 0.9), (W + 3.0, D + 3.0, 1.8), CO, chip=0.1, cuts=3)
    p.block((0, 0, 1.8 + (H - 1.8) / 2), (W, D, H - 1.8), ST, chip=0.16, cuts=3, bevel=0.1)
    for z in (4.6, 8.0):
        p.block((0, 0, z), (W + 0.8, D + 0.8, 0.6), S2, chip=0.05, cuts=3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for k in range(4):
                p.block((sx * (W / 2 + 0.05), sy * (D / 2 + 0.05), 2.6 + k * 2.0), (1.8, 1.8, 1.7), S2, chip=0.07, cuts=1, corner_break=0.4)
    # slate roof prism, ridge along X
    p.prism([(-D / 2 - 1.6, H - 0.2), (D / 2 + 1.6, H - 0.2), (D / 2 + 1.6, H + 0.4), (0.0, H + 6.4), (-D / 2 - 1.6, H + 0.4)], -W / 2 - 1.2, W / 2 + 1.2, SL)
    p.block((0, 0, H + 6.6), (W + 2.8, 1.2, 0.9), S2, chip=0.05, cuts=3, bevel=0.08)
    for k in range(9):
        x = -W / 2 + 1.2 + k * (W - 2.4) / 8
        p.block((x, FY - 1.9, H + 0.1), (0.7, 0.7, 0.7), TI, chip=0.02, cuts=0, bevel=0.03)
    # front door, double leaf in a heavy frame
    for sx in (-1, 1):
        p.block((sx * 3.6, FY - 0.3, 4.9), (1.6, 1.4, 6.6), S2, chip=0.08, cuts=2)
    p.block((0, FY - 0.3, 8.5), (8.8, 1.4, 1.5), S2, chip=0.08, cuts=2)
    for sx in (-1, 1):
        p.block((sx * 1.55, FY - 0.15, 4.5), (2.9, 0.6, 5.4), TI, chip=0.03, cuts=2, bevel=0.05)
        for z in (2.6, 4.5, 6.4):
            p.block((sx * 1.55, FY - 0.55, z), (2.9, 0.3, 0.35), IR, chip=0.0, cuts=0, bevel=0.03)
    p.block((0, FY - 0.55, 4.5), (0.4, 0.3, 5.4), IR, chip=0.0, cuts=0, bevel=0.03)
    # stepped threshold
    p.block((0, FY - 1.9, 0.9), (10.0, 2.6, 0.5), CO, chip=0.05, cuts=2)
    # pediment over the door carrying the crossed blades
    p.block((0, FY - 0.9, 11.0), (9.6, 1.8, 3.8), S2, chip=0.08, cuts=2)
    p.block((0, FY - 0.9, 13.1), (10.4, 2.2, 0.7), ST, chip=0.05, cuts=2)
    for s_ in (-1, 1):
        p.block((0, FY - 2.0, 11.2), (0.5, 0.35, 3.8), IR, chip=0.0, cuts=0, bevel=0.03, rot=tilt_y(s_ * 0.7))
    p.block((0, FY - 2.05, 11.2), (0.9, 0.4, 0.9), S2, chip=0.03, cuts=1, bevel=0.05)
    # side windows (dark recess) and buttress pairs
    for sx in (-1, 1):
        for k, x in enumerate((-10.5, 10.5)):
            p.block((x, FY - 0.2, 5.0), (2.2, 0.9, 3.6), S2, chip=0.05, cuts=1)
    for x in (-5.5, 5.5, -13.2, 13.2):
        p.block((x, FY - 1.2, 3.9), (1.5, 1.6, 4.2), ST, chip=0.1, cuts=1, corner_break=0.3)
    # chimney
    p.block((10.0, 3.0, H + 5.6), (3.0, 3.0, 5.0), ST, chip=0.12, cuts=2)
    p.block((10.0, 3.0, H + 8.4), (3.6, 3.6, 0.8), S2, chip=0.04, cuts=1)
    return p.done()


def build_glow():
    p = Piece2("Forge_Armory_Glow", [M_EMBER])
    for x in (-10.5, 10.5):
        p.block((x, FY - 0.7, 5.0), (0.7, 0.2, 3.0), 0, chip=0, cuts=0, bevel=0)
    for s_ in (-1, 1):
        p.block((0, FY - 2.25, 11.2), (0.3, 0.12, 3.4), 0, chip=0, cuts=0, bevel=0, rot=tilt_y(s_ * 0.7))
    p.block((10.0, 3.0, H + 8.9), (2.2, 2.2, 0.25), 0, chip=0, cuts=0, bevel=0)
    return p.done()


def build_rack():
    p = Piece2("Forge_Armory_Rack", MATS6)
    cx, cy = -13.0, FY - 6.0
    p.block((cx, cy, 0.4), (9.0, 2.4, 0.8), CO, chip=0.05, cuts=2)
    for sx in (-1, 1):
        p.block((cx + sx * 4.2, cy, 3.6), (0.7, 0.9, 6.4), TI, chip=0.03, cuts=1)
    p.block((cx, cy, 6.6), (9.4, 0.9, 0.7), TI, chip=0.03, cuts=2)
    p.block((cx, cy, 3.0), (8.6, 0.8, 0.6), TI, chip=0.03, cuts=2)
    for k in range(4):
        x = cx - 3.0 + k * 2.0
        lean = (k - 1.5) * 0.04
        p.block((x, cy, 3.6), (0.4, 0.22, 5.8), IR, chip=0.0, cuts=0, bevel=0.03, rot=tilt_y(lean))
        p.block((x, cy, 6.3), (1.4, 0.3, 0.3), IR, chip=0.0, cuts=0, bevel=0.03)
        p.block((x, cy, 7.4), (0.35, 0.3, 1.5), TI, chip=0.0, cuts=0, bevel=0.03)
    return p.done()


def build_stone():
    p = Piece2("Forge_Armory_Whetstone", MATS6)
    cx, cy = 12.0, FY - 5.5
    p.block((cx, cy, 1.1), (3.4, 2.4, 2.2), ST, chip=0.08, cuts=2)
    p.drum((cx, cy, 3.6), 1.6, 1.6, 0.6, S2, seg=10, chip=0.02, bevel=0.05)
    p.block((cx + 2.6, cy, 3.0), (0.4, 0.4, 2.4), IR, chip=0.0, cuts=0, bevel=0.03)
    return p.done()


def run():
    objs = [build_body(), build_glow(), build_rack(), build_stone()]
    print("tris", {o.name: sum(len(q.vertices) - 2 for q in o.data.polygons) for o in objs})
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
        s.render.filepath = OUT + "\\forge_armory_" + name + ".png"
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + r"\forge_armory_raw.blend")


if __name__ == "__main__":
    run()
