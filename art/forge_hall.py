"""Forge cavern city: the Ember Hall (tavern and guild hall). Stone ground floor, jettied timber upper floor, crow-stepped
stone gables, a conical-roofed corner tower, porch, glowing windows. Loose: Barrel_A, Barrel_B, Table, Brazier, Sign, Glow.
Origin: bottom centre of the hall, front is -Y.
blender.exe -b --factory-startup --python art/forge_hall.py
"""
import math
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
sys.path.insert(0, ART)
import forge_smithy as fs
from forge_foundry import Piece2
from forge_smithy import OUT, tilt_x, M_STONE, M_STONE2, M_COBBLE, M_SLATE, M_TIMBER, M_IRON, M_EMBER

fs.rng.seed(5521)
ST, S2, CO, SL, TI, IR = range(6)
MATS6 = [M_STONE, M_STONE2, M_COBBLE, M_SLATE, M_TIMBER, M_IRON]
W, D = 34.0, 20.0
HALF = D / 2
H1 = 9.0           # ground storey top
H2 = 16.5          # upper storey top (wall plate)
RISE = 11.0


def build_hall():
    p = Piece2("Forge_Hall_Body", MATS6)
    p.block((0, 0, 1.0), (W + 1.8, D + 1.8, 2.0), CO, chip=0.1, cuts=2)
    p.block((0, 0, 2.0 + 3.5), (W, D, 7.0), ST, chip=0.14, cuts=2, bevel=0.1)               # ground storey
    p.block((0, -0.6, H1 + 3.75), (W + 1.6, D + 1.8, 7.5), CO, chip=0.08, cuts=2, bevel=0.1)  # jettied upper floor
    for z in (4.6, 7.4):
        for sy in (-1, 1):
            p.block((0, sy * (HALF + 0.1), z), (W + 0.4, 0.5, 0.5), S2, chip=0.05, cuts=2)
    # upper floor timber frame, standing proud of the jettied wall (front face y -11.5, back face y 10.3)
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
            p.block((sx * (W / 2 + 0.2), sy * (HALF + 0.2), 5.6), (1.2, 1.2, 7.4), TI, chip=0.04, cuts=1)  # corner posts
    # jetty brackets
    for k in range(-3, 4):
        p.block((k * 4.4, -HALF - 0.15, H1 - 0.2), (0.7, 1.4, 1.4), TI, chip=0.03, cuts=0, bevel=0.04, rot=tilt_x(0.5))

    # porch (front centre)
    for sx in (-1, 1):
        p.block((sx * 4.4, -HALF - 2.6, 5.0), (1.5, 1.5, 6.0), ST, chip=0.1, cuts=1)
    p.block((0, -HALF - 2.6, 8.4), (11.0, 1.6, 1.0), TI, chip=0.04, cuts=2)
    p.block((0, -HALF - 1.4, 9.4), (11.6, 3.6, 0.8), SL, chip=0.06, cuts=2, rot=tilt_x(-0.22), bevel=0.07)
    p.block((0, -HALF - 0.1, 2.0 + 3.5), (6.4, 0.8, 7.0), S2, chip=0.03, cuts=1)             # door frame
    for sx in (-1, 1):
        p.block((sx * 1.55, -HALF - 0.55, 2.0 + 3.2), (2.8, 0.4, 6.2), TI, chip=0.02, cuts=1, bevel=0.05)
    for z in (3.4, 6.2):
        p.block((0, -HALF - 0.85, z), (5.6, 0.25, 0.35), IR, chip=0.0, cuts=0, bevel=0.03)
    # ground-floor windows (frames; glow is a separate piece)
    for wx in (-11.5, -7.2, 7.2, 11.5):
        p.block((wx, -HALF - 0.1, 5.6), (2.8, 0.7, 4.0), S2, chip=0.04, cuts=1)
        p.block((wx, -HALF - 0.15, 7.8), (3.4, 0.9, 0.7), ST, chip=0.06, cuts=1)
    # crow-stepped stone gables
    for sx in (-1, 1):
        n = 7
        for k in range(n):
            wdt = (D - 1.0) * (1 - k / (n + 0.5))
            p.block((sx * (W / 2 - 0.1), -0.6, H2 + 0.3 + k * 1.5), (1.4, wdt, 1.6), ST, chip=0.07, cuts=1, bevel=0.06)
    # roof slabs behind the crow steps
    ang = math.atan2(RISE, HALF)
    slope = math.hypot(HALF, RISE) + 2.2
    for sy in (-1, 1):
        cy = sy * (HALF / 2 + 0.5) - 0.6
        cz = H2 + RISE / 2 - 0.2
        p.block((0, cy, cz), (W - 1.0, slope, 1.0), SL, chip=0.1, cuts=2, rot=tilt_x(-sy * ang), bevel=0.1)
    p.block((0, -0.6, H2 + RISE + 0.25), (W - 0.6, 1.5, 1.0), TI, chip=0.04, cuts=2)
    # squat chimney
    p.block((-8.0, 3.0, H2 + 6.0), (4.0, 4.0, 11.0), ST, chip=0.12, cuts=2)
    p.block((-8.0, 3.0, H2 + 11.8), (5.0, 5.0, 1.0), S2, chip=0.06, cuts=1)

    # corner tower
    tx, ty = 18.4, 6.0
    p.drum((tx, ty, 14.0), 5.4, 5.0, 24.0, ST, seg=10, chip=0.15)
    for z, r in ((7.0, 5.8), (14.0, 5.6), (21.0, 5.5)):
        p.drum((tx, ty, z), r, r, 0.8, S2, seg=10, chip=0.05, bevel=0.06)
    p.drum((tx, ty, 26.6), 6.4, 6.4, 1.2, TI, seg=10, chip=0.05, bevel=0.07)
    p.drum((tx, ty, 32.6), 6.4, 0.4, 10.8, SL, seg=10, chip=0.12, bevel=0.07)
    p.block((tx, ty, 38.6), (0.5, 0.5, 3.0), IR, chip=0.0, cuts=0, bevel=0.03)
    for k in range(3):
        a = math.radians(60 + k * 50)
        p.block((tx + math.cos(a) * 5.35, ty + math.sin(a) * 5.35, 18.0 + k * 2.0), (1.4, 0.4, 3.2), TI, chip=0.02, cuts=0, bevel=0.04, rot=Matrix.Rotation(a - math.pi / 2, 4, "Z"))  # shuttered slits
    return p.done()


def build_glow():
    p = Piece2("Forge_Hall_Glow", [M_EMBER])
    for wx in (-11.5, -7.2, 7.2, 11.5):
        p.block((wx, -HALF - 0.5, 5.6), (2.0, 0.25, 3.0), 0, chip=0, cuts=0, bevel=0)
    for k in range(-3, 4, 2):
        p.block((k * 4.4 + 2.2, -12.15, H1 + 4.6), (1.4, 0.25, 2.2), 0, chip=0, cuts=0, bevel=0)
    for a in (35, 85):
        r = math.radians(a)
        p.block((18.4 + math.cos(r) * 5.3, 6.0 + math.sin(r) * 5.3, 22.0), (0.7, 0.3, 2.4), 0, chip=0, cuts=0, bevel=0, rot=Matrix.Rotation(r - math.pi / 2, 4, "Z"))
    return p.done()


def barrel(name, x, y):
    p = Piece2(name, MATS6)
    p.drum((x, y, 1.8), 1.5, 1.5, 3.6, TI, seg=10, chip=0.04, bevel=0.05)
    p.drum((x, y, 1.8), 1.72, 1.72, 3.0, TI, seg=10, chip=0.02, bevel=0.04)
    for z in (0.7, 1.4, 2.2, 2.9):
        p.drum((x, y, z + 0.1), 1.74, 1.74, 0.22, IR, seg=10, chip=0.0, bevel=0.02)
    return p.done()


def build_table():
    p = Piece2("Forge_Hall_Table", MATS6)
    tx, ty = -8.0, -HALF - 6.0
    p.block((tx, ty, 3.0), (7.4, 3.0, 0.5), TI, chip=0.04, cuts=2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.block((tx + sx * 3.2, ty + sy * 1.1, 1.5), (0.6, 0.6, 3.0), TI, chip=0.03, cuts=1)
    for sy in (-1, 1):
        p.block((tx, ty + sy * 2.6, 1.9), (7.0, 1.1, 0.4), TI, chip=0.04, cuts=1)
        for sx in (-1, 1):
            p.block((tx + sx * 2.8, ty + sy * 2.6, 0.9), (0.5, 0.8, 1.8), TI, chip=0.03, cuts=0)
    return p.done()


def build_brazier():
    p = Piece2("Forge_Hall_Brazier", MATS6)
    bx, by = 6.0, -HALF - 5.0
    for k in range(3):
        a = k * math.tau / 3
        p.block((bx + math.cos(a) * 0.9, by + math.sin(a) * 0.9, 1.8), (0.4, 0.4, 3.6), IR, chip=0.0, cuts=0, bevel=0.03, rot=Matrix.Rotation(a, 4, "Z"))
    p.drum((bx, by, 3.8), 1.9, 1.2, 1.2, IR, seg=8, chip=0.02, bevel=0.04)
    p.drum((bx, by, 4.5), 1.4, 1.4, 0.4, IR, seg=8, chip=0.0, bevel=0.03)
    return p.done()


def build_sign():
    p = Piece2("Forge_Hall_Sign", MATS6)
    sx, sy = 8.4, -HALF - 3.4
    p.block((sx, sy, 5.0), (0.7, 0.7, 10.0), TI, chip=0.03, cuts=1)
    p.block((sx - 2.0, sy, 9.6), (4.4, 0.5, 0.5), TI, chip=0.03, cuts=1)
    p.block((sx - 3.6, sy, 8.0), (3.2, 0.4, 2.6), TI, chip=0.03, cuts=1, bevel=0.06)
    p.block((sx - 3.6, sy - 0.3, 8.0), (2.4, 0.3, 0.4), IR, chip=0.0, cuts=0, bevel=0.03, rot=Matrix.Rotation(0.7, 4, "Y"))
    p.block((sx - 3.6, sy - 0.3, 8.0), (2.4, 0.3, 0.4), IR, chip=0.0, cuts=0, bevel=0.03, rot=Matrix.Rotation(-0.7, 4, "Y"))
    return p.done()


def run():
    objs = [build_hall(), build_glow(), barrel("Forge_Hall_BarrelA", -14.0, -HALF - 2.5), barrel("Forge_Hall_BarrelB", -11.6, -HALF - 3.4), build_table(), build_brazier(), build_sign()]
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
    for name, (loc, tgt) in {"front": ((-26, -66, 30), (4, 0, 16)), "back": ((34, 66, 34), (0, 0, 16))}.items():
        cam.location = loc
        cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        s.render.filepath = OUT + "\\forge_hall_" + name + ".png"
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + r"\forge_hall_raw.blend")


run()
