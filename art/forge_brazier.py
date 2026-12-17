"""Forge road brazier: three-legged iron bowl on a hewn stone plinth with banked embers and flame spikes (glow).
Origin bottom centre. blender.exe -b --factory-startup --python art/forge_brazier.py ; export with forge_export.py as Forge_Brazier."""
import math
import sys

import bpy
from mathutils import Vector

ART = r"E:\Roblox Games\anime-fighter\art"
sys.path.insert(0, ART)
import forge_foundry as ff
from forge_foundry import Piece2, MATS6, OUT, M_EMBER, ST, S2, CO, SL, TI, IR


def build_body():
    p = Piece2("Forge_Brazier_Body", MATS6)
    p.drum((0, 0, 0.7), 2.1, 2.4, 1.4, S2, seg=8, chip=0.06, bevel=0.07)
    p.drum((0, 0, 1.55), 1.7, 1.9, 0.3, ST, seg=8, chip=0.03, bevel=0.05)
    for k in range(3):
        a = k * math.tau / 3 + 0.3
        p.block((math.cos(a) * 1.0, math.sin(a) * 1.0, 3.0), (0.4, 0.4, 2.9), IR, chip=0.02, cuts=1, bevel=0.04)
    p.drum((0, 0, 4.9), 2.2, 1.3, 1.6, IR, seg=10, chip=0.03, bevel=0.05)
    for k in range(4):
        a = k * math.tau / 4 + 0.8
        p.block((math.cos(a) * 2.2, math.sin(a) * 2.2, 5.7), (0.35, 0.35, 0.7), IR, chip=0.0, cuts=0, bevel=0.03)
    return p.done()


def build_glow():
    p = Piece2("Forge_Brazier_Glow", [M_EMBER])
    p.drum((0, 0, 5.78), 1.95, 1.95, 0.2, 0, seg=10, chip=0.0, bevel=0.0)
    for k, (x, y, h) in enumerate(((0, 0, 1.8), (0.7, 0.4, 1.2), (-0.6, 0.3, 1.4), (0.1, -0.7, 1.0))):
        p.block((x, y, 5.9 + h / 2), (0.5, 0.5, h), 0, chip=0, cuts=0, bevel=0)
    return p.done()


def run():
    objs = [build_body(), build_glow()]
    print("tris", {o.name: sum(len(q.vertices) - 2 for q in o.data.polygons) for o in objs})
    vs = [v.co for v in objs[0].data.vertices]
    print("BODYBB", min(v.x for v in vs), max(v.x for v in vs), min(v.y for v in vs), max(v.y for v in vs), min(v.z for v in vs), max(v.z for v in vs))
    s = bpy.context.scene
    try:
        s.render.engine = "BLENDER_EEVEE"
    except TypeError:
        s.render.engine = "BLENDER_EEVEE_NEXT"
    s.render.resolution_x, s.render.resolution_y = 700, 800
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
    cam.data.lens = 40
    s.collection.objects.link(cam)
    s.camera = cam
    loc, tgt = (-7, -17, 9), (0, 0, 4)
    cam.location = loc
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = OUT + "\\forge_brazier.png"
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + r"\forge_brazier_raw.blend")


run()
