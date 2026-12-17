"""Forge cavern gate: two square basalt towers, a stone arch between them with an ember portcullis glow, braziers.
Separate pieces so the opening stays clear: Forge_Gate_TowerL, _TowerR, _Arch, _Glow, _BrazierL, _BrazierR.
Origin: gate centre on the road, front (outside) is -Y.
blender.exe -b --factory-startup --python art/forge_gate.py"""
import math
import sys

import bpy
from mathutils import Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
sys.path.insert(0, ART)
import forge_smithy as fs
from forge_foundry import Piece2
from forge_smithy import OUT, M_STONE, M_STONE2, M_COBBLE, M_SLATE, M_TIMBER, M_IRON, M_EMBER

fs.rng.seed(7002)
ST, S2, CO, SL, TI, IR = range(6)
MATS6 = [M_STONE, M_STONE2, M_COBBLE, M_SLATE, M_TIMBER, M_IRON]
OPEN = 7.0


def tower(name, sx):
    p = Piece2(name, MATS6)
    cx = sx * (OPEN + 4.5)
    p.block((cx, 0, 1.0), (10.6, 10.6, 2.0), CO, chip=0.1, cuts=2)
    p.block((cx, 0, 13.0), (9.0, 9.0, 22.0), ST, chip=0.15, cuts=2, bevel=0.1)
    for z in (6.0, 12.0, 18.0):
        p.block((cx, 0, z), (9.8, 9.8, 0.7), S2, chip=0.05, cuts=2)
    for k in range(3):
        for sy in (-1, 1):
            p.block((cx - 3.0 + k * 3.0, sy * 4.6, 24.6), (2.0, 1.4, 2.2), ST, chip=0.06, cuts=1)
    for sxx in (-1, 1):
        p.block((cx + sxx * 4.6, 0, 24.6), (1.4, 2.0, 2.2), ST, chip=0.06, cuts=1)
    p.block((cx, 0, 23.6), (10.2, 10.2, 1.2), S2, chip=0.05, cuts=2)
    for sy in (-1, 1):
        p.block((cx, sy * 4.6, 16.0), (1.4, 0.5, 3.6), IR, chip=0.0, cuts=0, bevel=0.04)    # slit surrounds
    p.block((cx, 0, 27.6), (0.4, 0.4, 3.0), IR, chip=0.0, cuts=0, bevel=0.03)
    return p.done()


def arch():
    p = Piece2("Forge_Gate_Arch", MATS6)
    zc, r = 14.0, OPEN + 0.6
    n = 13
    for k in range(n):
        a = math.pi * k / (n - 1)
        x, z = math.cos(a) * r, zc + math.sin(a) * r
        p.block((x, 0, z), (2.0, 3.6, 2.4), ST if k != n // 2 else S2, chip=0.08, cuts=1, bevel=0.07, rot=Matrix.Rotation(a - math.pi / 2, 4, "Y"))
    p.block((0, 0, 25.0), (2 * (OPEN + 9.0), 4.0, 5.0), ST, chip=0.12, cuts=2, bevel=0.09)
    p.block((0, -2.2, 23.4), (2 * (OPEN + 3.0), 0.7, 0.8), S2, chip=0.04, cuts=2)
    for sx in (-1, 1):
        p.block((sx * (OPEN + 0.6), 0, 7.0), (1.6, 3.4, 13.4), S2, chip=0.08, cuts=1, bevel=0.06)
    return p.done()


def glow():
    p = Piece2("Forge_Gate_Glow", [M_EMBER])
    for k in range(7):
        p.block((-4.8 + k * 1.6, -2.3, 19.2), (0.3, 0.2, 2.4), 0, chip=0, cuts=0, bevel=0)
    p.block((0, -2.35, 25.0), (7.0, 0.2, 0.5), 0, chip=0, cuts=0, bevel=0)
    return p.done()


def brazier(name, sx):
    p = Piece2(name, MATS6)
    x, y = sx * 4.4, -6.5
    p.block((x, y, 1.3), (1.4, 1.4, 2.6), S2, chip=0.05, cuts=1)
    p.drum((x, y, 3.0), 1.6, 1.0, 1.2, IR, seg=8, chip=0.02, bevel=0.04)
    return p.done()


def run():
    objs = [tower("Forge_Gate_TowerL", -1), tower("Forge_Gate_TowerR", 1), arch(), glow(), brazier("Forge_Gate_BrazierL", -1), brazier("Forge_Gate_BrazierR", 1)]
    print("tris", {o.name: sum(len(q.vertices) - 2 for q in o.data.polygons) for o in objs})
    import math as m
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
    sun.rotation_euler = (m.radians(50), m.radians(10), m.radians(-35))
    s.collection.objects.link(sun)
    fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "SUN"))
    fill.data.energy = 1.2
    fill.rotation_euler = (m.radians(60), 0, m.radians(140))
    s.collection.objects.link(fill)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 24
    s.collection.objects.link(cam)
    s.camera = cam
    cam.location = (-18, -52, 22)
    cam.rotation_euler = (Vector((0, 0, 13)) - Vector(cam.location)).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = OUT + r"\forge_gate_front.png"
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + r"\forge_gate_raw.blend")


run()
