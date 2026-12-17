"""Forge landing: the Quay Forge. An open slate-roofed shed on stout posts over a stone hearth and chimney, so the first
thing a visitor sees on arrival is a working forge. Loose pieces: Anvil, Barrel, Crates, Lantern. Origin: shed centre on the ground, front is -Y.
blender.exe -b --factory-startup --python art/forge_quay.py"""
import math
import sys

import bpy
from mathutils import Vector

ART = r"E:\Roblox Games\anime-fighter\art"
sys.path.insert(0, ART)
import forge_smithy as fs
from forge_foundry import Piece2
from forge_smithy import OUT, tilt_x, tilt_y, M_STONE, M_STONE2, M_COBBLE, M_SLATE, M_TIMBER, M_IRON, M_EMBER

fs.rng.seed(5521)
ST, S2, CO, SL, TI, IR = range(6)
MATS6 = [M_STONE, M_STONE2, M_COBBLE, M_SLATE, M_TIMBER, M_IRON]
W, D = 18.0, 14.0


def build_body():
    p = Piece2("Forge_Quay_Body", MATS6)
    p.block((0, 0, 0.5), (W + 2.0, D + 2.0, 1.0), CO, chip=0.08, cuts=3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.block((sx * (W / 2 - 0.6), sy * (D / 2 - 0.6), 5.5), (1.2, 1.2, 9.0), TI, chip=0.04, cuts=1)
            p.block((sx * (W / 2 - 0.6), sy * (D / 2 - 0.6), 1.3), (2.0, 2.0, 0.8), S2, chip=0.05, cuts=1)
    for sy in (-1, 1):
        p.block((0, sy * (D / 2 - 0.6), 9.6), (W, 1.0, 1.0), TI, chip=0.03, cuts=2)
    for sx in (-1, 1):
        p.block((sx * (W / 2 - 0.6), 0, 9.6), (1.0, D, 1.0), TI, chip=0.03, cuts=2)
    p.prism([(-D / 2 - 1.6, 10.0), (D / 2 + 1.6, 10.0), (D / 2 + 1.6, 10.6), (0.0, 15.4), (-D / 2 - 1.6, 10.6)], -W / 2 - 1.0, W / 2 + 1.0, SL)
    p.block((0, 0, 15.6), (W + 2.4, 1.0, 0.8), S2, chip=0.05, cuts=2)
    # back wall and hearth with chimney
    p.block((0, D / 2 - 0.5, 4.5), (W - 1.0, 1.0, 7.0), ST, chip=0.12, cuts=3)
    p.block((0, D / 2 - 2.0, 2.0), (7.0, 3.4, 4.0), ST, chip=0.1, cuts=2)
    p.block((0, D / 2 - 2.0, 4.2), (7.8, 3.8, 0.7), S2, chip=0.05, cuts=2)
    p.block((0, D / 2 - 1.6, 9.5), (3.6, 2.6, 11.0), ST, chip=0.1, cuts=2)
    p.block((0, D / 2 - 1.6, 15.4), (4.4, 3.4, 0.9), S2, chip=0.05, cuts=2)
    p.block((0, D / 2 - 1.6, 17.0), (3.0, 2.4, 2.4), ST, chip=0.08, cuts=1)
    # work counter
    p.block((-4.5, -1.0, 1.9), (7.0, 2.2, 0.7), TI, chip=0.03, cuts=2)
    for sx in (-1, 1):
        p.block((-4.5 + sx * 3.0, -1.0, 0.9), (0.8, 1.8, 1.6), TI, chip=0.03, cuts=0)
    return p.done()


def build_glow():
    p = Piece2("Forge_Quay_Glow", [M_EMBER])
    p.block((0, D / 2 - 3.6, 3.4), (4.4, 0.25, 1.8), 0, chip=0, cuts=0, bevel=0)
    p.block((0, D / 2 - 1.6, 18.4), (2.0, 1.4, 0.25), 0, chip=0, cuts=0, bevel=0)
    return p.done()


def build_anvil():
    p = Piece2("Forge_Quay_Anvil", MATS6)
    x, y = 2.6, -1.0
    p.block((x, y, 0.9), (2.4, 2.0, 1.8), TI, chip=0.03, cuts=1)
    p.block((x, y, 2.2), (3.0, 1.4, 0.9), IR, chip=0.02, cuts=1, bevel=0.05)
    p.block((x + 2.0, y, 2.2), (1.6, 0.8, 0.5), IR, chip=0.0, cuts=0, bevel=0.04)
    p.block((x, y, 3.0), (3.2, 1.5, 0.6), IR, chip=0.02, cuts=1, bevel=0.05)
    return p.done()


def build_props():
    p = Piece2("Forge_Quay_Props", MATS6)
    p.drum((-7.0, 3.5, 1.7), 1.5, 1.5, 2.8, TI, seg=10, chip=0.03, bevel=0.05)
    p.drum((-7.0, 3.5, 3.15), 1.62, 1.62, 0.3, IR, seg=10, chip=0.0, bevel=0.03)
    for k, (x, y, z) in enumerate(((12.5, -4.0, 1.0), (14.2, -3.4, 1.0), (13.2, -4.2, 2.9), (12.8, -1.8, 1.0))):
        p.block((x, y, z), (1.8, 1.8, 1.8), TI, chip=0.04, cuts=1, bevel=0.05)
        p.block((x, y, z), (1.9, 0.3, 1.9), IR, chip=0.0, cuts=0, bevel=0.03)
    return p.done()


def build_lantern():
    p = Piece2("Forge_Quay_Lantern", MATS6)
    for sx in (-1, 1):
        x = sx * 6.0
        p.block((x, -D / 2 - 3.0, 3.5), (0.7, 0.7, 7.0), IR, chip=0.0, cuts=1, bevel=0.04)
        p.block((x, -D / 2 - 3.0, 7.3), (1.6, 1.6, 0.8), S2, chip=0.03, cuts=1)
    return p.done()


def build_lantern_glow():
    p = Piece2("Forge_Quay_LanternGlow", [M_EMBER])
    for sx in (-1, 1):
        p.block((sx * 6.0, -D / 2 - 3.0, 6.4), (0.9, 0.9, 1.0), 0, chip=0, cuts=0, bevel=0)
    return p.done()


def run():
    objs = [build_body(), build_glow(), build_anvil(), build_props(), build_lantern(), build_lantern_glow()]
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
    for name, (loc, tgt) in {"front": ((-18, -48, 24), (0, 0, 7)), "back": ((24, 48, 24), (0, 0, 7))}.items():
        cam.location = loc
        cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        s.render.filepath = OUT + "\\forge_quay_" + name + ".png"
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + r"\forge_quay_raw.blend")


if __name__ == "__main__":
    run()
