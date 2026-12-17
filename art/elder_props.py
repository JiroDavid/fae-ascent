"""Elderwood loose props from the concept sheet: wind chime arch, hanging planter post, herb drying rack.
  blender.exe -b --factory-startup --python art/elder_props.py -- chimes|planter|rack
Each writes out/elder_<name>_raw.blend (origin bottom centre, front -Y); export with forge_export.py as Elder_<Name>."""
import math
import sys

import bpy
from mathutils import Vector

ART = r"E:\Roblox Games\anime-fighter\art"
sys.path.insert(0, ART)
import elder_village as ev
from elder_village import P3, MATS, OUT, M_GLOW, OK, BK, CR, PL, LF, L2, GD


def build_chimes():
    p = P3("Elder_Chimes_Body", MATS)
    for sx in (-1, 1):
        p.block((sx * 3.4, 0, 0.3), (1.4, 1.4, 0.6), PL, chip=0.03, cuts=1, bevel=0.05)
        p.block((sx * 3.4, 0, 3.6), (0.6, 0.6, 6.6), BK, chip=0.03, cuts=1, bevel=0.05)
        p.block((sx * 3.4, 0, 7.0), (0.9, 0.9, 0.35), GD, chip=0.0, cuts=0, bevel=0.04)
    p.block((0, 0, 7.45), (8.6, 0.7, 0.55), OK, chip=0.04, cuts=2, bevel=0.06)
    p.block((0, 0, 7.85), (9.4, 0.5, 0.25), GD, chip=0.0, cuts=0, bevel=0.03)
    lengths = [2.4, 3.2, 4.0, 3.4, 2.6, 3.6, 2.2]
    for k, ln in enumerate(lengths):
        x = -2.7 + k * 0.9
        p.block((x, 0, 7.0), (0.07, 0.07, 0.8), BK, chip=0.0, cuts=0, bevel=0.0)
        p.drum((x, 0, 6.6 - ln / 2), 0.2, 0.2, ln, GD if k % 2 == 0 else OK, seg=8, chip=0.0, bevel=0.03)
    p.block((0, -0.7, 6.2), (0.07, 0.07, 2.4), BK, chip=0.0, cuts=0, bevel=0.0)
    p.block((0, -0.7, 4.8), (0.8, 0.8, 0.14), GD, chip=0.0, cuts=0, bevel=0.0)
    p.block((0, -0.7, 5.4), (0.8, 0.8, 0.14), GD, chip=0.0, cuts=0, bevel=0.0)
    return p.done()


def build_chimes_glow():
    p = P3("Elder_Chimes_Glow", [M_GLOW])
    p.block((0, -0.7, 5.1), (0.55, 0.55, 0.55), 0, chip=0, cuts=0, bevel=0)
    return p.done()


def build_planter():
    p = P3("Elder_Planter_Body", MATS)
    p.block((0, 0, 0.3), (1.6, 1.6, 0.6), PL, chip=0.03, cuts=1, bevel=0.05)
    p.block((0, 0, 3.3), (0.6, 0.6, 6.0), BK, chip=0.03, cuts=1, bevel=0.05)
    p.block((0.9, 0, 6.3), (2.2, 0.45, 0.45), OK, chip=0.03, cuts=1, bevel=0.05)
    p.block((-0.9, 0, 5.2), (2.2, 0.4, 0.4), OK, chip=0.03, cuts=1, bevel=0.05)
    p.block((0, 0, 6.5), (1.0, 0.9, 0.3), GD, chip=0.0, cuts=0, bevel=0.03)
    for (x, z) in ((1.8, 6.3), (-1.8, 5.2)):
        for sx in (-1, 1):
            p.block((x + sx * 0.5, 0, z - 0.8), (0.07, 0.07, 1.6), BK, chip=0.0, cuts=0, bevel=0.0)
        p.drum((x, 0, z - 1.9), 1.0, 0.55, 0.9, OK, seg=10, chip=0.03, bevel=0.04)
        p.disc((x, 0, z - 1.35), 0.8, 0.45, LF, axis="Z", seg=9, chip=0.05, bevel=0.05)
        p.disc((x + 0.15, 0.05, z - 1.05), 0.5, 0.4, L2, axis="Z", seg=8, chip=0.05, bevel=0.05)
        for k in range(4):
            a = k * math.tau / 4 + 0.4
            ln = 1.1 + (k % 2) * 0.6
            p.block((x + math.cos(a) * 1.0, math.sin(a) * 1.0, z - 1.9 - ln / 2), (0.22, 0.22, ln), L2 if k % 2 else LF, chip=0.02, cuts=1, bevel=0.03)
    return p.done()


def build_rack():
    p = P3("Elder_Rack_Body", MATS)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.block((sx * 2.6, sy * 0.7, 2.1), (0.35, 0.35, 4.2), BK, chip=0.03, cuts=1, bevel=0.04)
        p.block((sx * 2.6, 0, 4.1), (0.4, 1.8, 0.35), OK, chip=0.03, cuts=1, bevel=0.04)
        p.block((sx * 2.6, 0, 0.2), (0.7, 2.0, 0.4), PL, chip=0.03, cuts=1, bevel=0.04)
    for z in (4.2, 3.0):
        p.block((0, 0, z), (5.8, 0.3, 0.3), OK, chip=0.03, cuts=1, bevel=0.03)
    for k in range(9):
        x = -2.2 + k * 0.55
        top = 4.0 if k % 2 == 0 else 2.8
        p.block((x, 0, top - 0.55), (0.1, 0.1, 0.6), BK, chip=0.0, cuts=0, bevel=0.0)
        mi = (LF, L2, GD)[k % 3]
        p.drum((x, 0, top - 1.3), 0.12, 0.34, 1.0, mi, seg=7, chip=0.02, bevel=0.03)
    p.block((0, 0, 1.0), (4.6, 1.2, 0.3), OK, chip=0.03, cuts=1, bevel=0.04)
    for k in range(5):
        p.block((-1.6 + k * 0.8, 0, 1.4), (0.5, 0.5, 0.5 + (k % 2) * 0.25), L2 if k % 2 else LF, chip=0.03, cuts=1, bevel=0.04)
    return p.done()


def build_lamp():
    p = P3("Elder_Lamp_Body", MATS)
    p.block((0, 0, 0.35), (1.5, 1.5, 0.7), PL, chip=0.03, cuts=1, bevel=0.05)
    p.block((0, 0, 3.4), (0.55, 0.55, 6.2), BK, chip=0.03, cuts=1, bevel=0.05)
    p.block((0, 0, 6.6), (0.9, 0.9, 0.3), GD, chip=0.0, cuts=0, bevel=0.04)
    p.block((0.9, 0, 6.2), (1.8, 0.35, 0.35), OK, chip=0.03, cuts=1, bevel=0.04)
    p.block((1.8, 0, 5.8), (0.08, 0.08, 0.8), BK, chip=0.0, cuts=0, bevel=0.0)
    p.block((1.8, 0, 5.35), (1.3, 1.3, 0.22), GD, chip=0.0, cuts=0, bevel=0.04)
    p.block((1.8, 0, 4.2), (1.3, 1.3, 0.22), GD, chip=0.0, cuts=0, bevel=0.04)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.block((1.8 + sx * 0.58, sy * 0.58, 4.78), (0.13, 0.13, 1.2), OK, chip=0.0, cuts=0, bevel=0.0)
    p.block((1.8, 0, 5.6), (0.6, 0.6, 0.3), LF, chip=0.0, cuts=0, bevel=0.03)
    return p.done()


def build_lamp_glow():
    p = P3("Elder_Lamp_Glow", [M_GLOW])
    p.block((1.8, 0, 4.78), (0.85, 0.85, 1.0), 0, chip=0, cuts=0, bevel=0)
    return p.done()


BUILDS = {"lamp": [build_lamp, build_lamp_glow], "chimes": [build_chimes, build_chimes_glow], "planter": [build_planter], "rack": [build_rack]}


def run(name):
    objs = [f() for f in BUILDS[name]]
    print("tris", {o.name: sum(len(q.vertices) - 2 for q in o.data.polygons) for o in objs})
    vs = [v.co for v in objs[0].data.vertices]
    print("BODYBB", name, min(v.x for v in vs), max(v.x for v in vs), min(v.y for v in vs), max(v.y for v in vs), min(v.z for v in vs), max(v.z for v in vs))
    s = bpy.context.scene
    try:
        s.render.engine = "BLENDER_EEVEE"
    except TypeError:
        s.render.engine = "BLENDER_EEVEE_NEXT"
    s.render.resolution_x, s.render.resolution_y = 900, 800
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
    cam.data.lens = 36
    s.collection.objects.link(cam)
    s.camera = cam
    loc, tgt = (-9, -20, 9), (0, 0, 3.5)
    cam.location = loc
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = OUT + "\\elder_props_" + name + ".png"
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + "\\elder_props_" + name + "_raw.blend")


if __name__ == "__main__":
    run(sys.argv[sys.argv.index("--") + 1])
