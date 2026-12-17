"""Moonmere lantern post: slate foot, dark timber post, curled bracket with a hanging cyan lantern. Origin bottom centre, front -Y.
blender.exe -b --factory-startup --python art/moon_lantern_post.py"""
import math
import sys

import bpy
from mathutils import Vector

ART = r"E:\Roblox Games\anime-fighter\art"
sys.path.insert(0, ART)
import moon_village as mv
from moon_village import P3, OUT, MATS, LI, L2, IN, NV, SV, WD, M_CYAN


def build_body():
    p = P3("Moon_LanternPost_Body", MATS)
    p.drum((0, 0, 0.35), 1.0, 1.15, 0.7, SV, seg=8, chip=0.02, bevel=0.05)
    p.block((0, 0, 4.0), (0.55, 0.55, 7.0), WD, chip=0.02, cuts=1, bevel=0.05)
    p.block((0, 0, 7.6), (0.9, 0.9, 0.35), NV, chip=0.0, cuts=0, bevel=0.04)
    p.block((0.9, 0, 7.25), (1.8, 0.35, 0.35), WD, chip=0.0, cuts=0, bevel=0.03)
    p.block((1.75, 0, 6.8), (0.3, 0.3, 0.9), WD, chip=0.0, cuts=0, bevel=0.03)
    p.block((1.8, 0, 6.15), (1.5, 1.5, 0.25), SV, chip=0.0, cuts=0, bevel=0.05)
    p.block((1.8, 0, 4.85), (1.5, 1.5, 0.25), SV, chip=0.0, cuts=0, bevel=0.05)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.block((1.8 + sx * 0.66, sy * 0.66, 5.5), (0.15, 0.15, 1.35), NV, chip=0.0, cuts=0, bevel=0.0)
    p.block((1.8, 0, 6.5), (0.7, 0.7, 0.35), NV, chip=0.0, cuts=0, bevel=0.03)
    return p.done()


def build_glow():
    p = P3("Moon_LanternPost_Glow", [M_CYAN])
    p.block((1.8, 0, 5.5), (1.0, 1.0, 1.1), 0, chip=0, cuts=0, bevel=0)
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
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.2, 0.22, 0.4, 1)
    s.world = w
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 2.6
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
    s.collection.objects.link(sun)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 40
    s.collection.objects.link(cam)
    s.camera = cam
    loc, tgt = (-6, -16, 7), (0.8, 0, 4)
    cam.location = loc
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = OUT + "\\moon_lantern_post.png"
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + r"\moon_lanternpost_raw.blend")


run()
