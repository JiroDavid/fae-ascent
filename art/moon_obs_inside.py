"""Moonmere Observatory v2: hollow 14-sided tower you can enter, with a central telescope and star charts. Origin bottom centre, front -Y.
blender.exe -b --factory-startup --python art/moon_obs_inside.py"""
import math
import sys

import bpy
from mathutils import Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
sys.path.insert(0, ART)
import moon_village as mv
from moon_village import P3, OUT, MATS, LI, L2, IN, NV, SV, WD, M_CYAN, M_VIOLET, crescent, tilt_x

N = 14
STEP = 360.0 / N
FL = 1.8
ZT = 15.0
HZ = ZT - FL
AP = 6.7
TH = 1.2
RC = AP + TH / 2
SEG = 2 * (AP + TH) * math.tan(math.radians(STEP / 2)) + 0.3


def zrot(a):
    return Matrix.Rotation(a - math.pi / 2, 4, "Z")


def ang(k):
    return math.radians(-90 + STEP * k)


def build_body():
    p = P3("Moon_ObsIn_Body", MATS)
    p.drum((0, 0, 0.9), 11.0, 11.0, 1.8, L2, seg=14, chip=0.08, bevel=0.06)
    for k in range(N):
        a = ang(k)
        if k == 0:
            p.block((0, -RC, (ZT + 7.0) / 2), (SEG, TH, ZT - 7.0), LI, chip=0.1, cuts=1, bevel=0.06, rot=zrot(a))
            continue
        p.block((math.cos(a) * RC, math.sin(a) * RC, FL + HZ / 2), (SEG, TH, HZ), LI, chip=0.1, cuts=2, bevel=0.06, rot=zrot(a))
    for z, r in ((10.4, 8.4), (14.4, 8.1)):
        p.drum((0, 0, z), r, r, 0.7, SV, seg=14, chip=0.03, bevel=0.05)
    p.drum((0, 0, 15.3), 9.2, 9.2, 1.0, NV, seg=14, chip=0.03, bevel=0.06)
    rr = [8.8, 8.6, 7.6, 6.0, 3.6, 1.4]
    z = 15.8
    for i in range(5):
        h = 1.9
        p.drum((0, 0, z + h / 2), rr[i], rr[i + 1] + 0.2, h, IN if i % 2 == 0 else NV, seg=14, chip=0.04, bevel=0.05)
        z += h - 0.15
    p.block((0, 0, z + 1.4), (0.4, 0.4, 3.0), SV, chip=0.0, cuts=0, bevel=0.03)
    crescent(p, 0, 0, z + 4.2, 1.3, SV)
    p.block((0, -6.6, 20.0), (3.0, 1.2, 6.2), NV, chip=0.02, cuts=1, bevel=0.05, rot=tilt_x(0.55))
    for sx in (-1, 1):
        p.block((sx * 3.4, -9.0, 2.4), (0.6, 0.6, 3.6), SV, chip=0.0, cuts=0, bevel=0.03)
        p.block((sx * 3.4, -9.0, 4.4), (1.0, 1.0, 0.7), NV, chip=0.02, cuts=1, bevel=0.04)
    for sx in (-1, 1):
        p.block((sx * 2.2, -RC - 0.5, 3.6), (0.8, 1.1, 5.4), NV, chip=0.02, cuts=1, bevel=0.05)
    p.block((0, -RC - 0.5, 7.6), (4.8, 1.2, 0.7), SV, chip=0.0, cuts=0, bevel=0.05)
    for k in range(3):
        p.block((0, -9.4 - k * 1.2, 1.4 - k * 0.4), (6.0 - k * 0.5, 1.6, 1.2 - k * 0.4), L2, chip=0.05, cuts=1)
    for k in range(4):
        a = math.radians(40 + k * 80)
        rot = Matrix.Rotation(a - math.pi / 2, 4, "Z")
        p.block((math.cos(a) * 8.15, math.sin(a) * 8.15, 10.6), (1.4, 0.5, 3.2), NV, chip=0.0, cuts=0, bevel=0.04, rot=rot)
    return p.done()


def build_inside():
    p = P3("Moon_ObsIn_Interior", MATS)
    bz = FL
    p.drum((0, 0, bz + 0.05), 6.6, 6.6, 0.12, SV, seg=14, chip=0.02, bevel=0.0)
    p.drum((0, 0, bz + 0.15), 3.6, 3.6, 0.1, NV, seg=14, chip=0.0, bevel=0.0)
    # central telescope plinth and tube pointing at the dome slit
    p.drum((0, 0.5, bz + 1.2), 1.9, 1.9, 2.4, L2, seg=10, chip=0.04, bevel=0.06)
    p.drum((0, 0.5, bz + 2.7), 1.5, 1.5, 0.6, SV, seg=10, chip=0.02, bevel=0.05)
    for k in range(3):
        a = k * math.tau / 3 + 0.3
        p.block((math.cos(a) * 0.9, 0.5 + math.sin(a) * 0.9, bz + 5.3), (0.35, 0.35, 4.6), WD, chip=0.0, cuts=0, bevel=0.03, rot=Matrix.Rotation(0.12, 4, "X" if k else "Y"))
    p.block((0, 0.5, bz + 7.4), (1.0, 7.0, 1.0), SV, chip=0.0, cuts=1, bevel=0.06, rot=tilt_x(-0.9))
    p.block((0, 0.5 + 2.6, bz + 9.9), (1.5, 0.9, 1.5), NV, chip=0.0, cuts=0, bevel=0.05, rot=tilt_x(-0.9))
    # chart table and bookshelves on the west and east inner wall
    p.block((-3.8, -3.0, bz + 1.5), (3.0, 3.0, 0.4), WD, chip=0.03, cuts=2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.block((-3.8 + sx * 1.2, -3.0 + sy * 1.2, bz + 0.7), (0.4, 0.4, 1.4), WD, chip=0.02, cuts=0)
    p.block((-3.8, -3.0, bz + 1.8), (2.2, 1.8, 0.2), IN, chip=0.01, cuts=0, bevel=0.02)
    for k in (4, 5, 6, 8, 9, 10):
        a = ang(k)
        r = AP - 0.6
        for z0 in (3.2, 5.6, 8.0):
            p.block((math.cos(a) * r, math.sin(a) * r, z0), (SEG - 0.8, 0.8, 0.3), WD, chip=0.03, cuts=1, rot=zrot(a))
        ca, sa = math.cos(a + math.pi / 2), math.sin(a + math.pi / 2)
        for z0 in (3.2, 5.6, 8.0):
            for j in range(3):
                off = (j - 1) * 0.9
                p.block((math.cos(a) * (r - 0.05) + ca * off, math.sin(a) * (r - 0.05) + sa * off, z0 + 0.7), (0.5, 0.5, 1.0 + (j % 2) * 0.2), IN if j % 2 else L2, chip=0.02, cuts=0, bevel=0.03, rot=zrot(a))
    for x in (-5.0, 0.0, 5.0):
        p.block((x, 0, 14.5), (0.8, 2 * AP - 0.6, 0.6), WD, chip=0.03, cuts=1)
    return p.done()


def build_stools():
    p = P3("Moon_ObsIn_Stools", MATS)
    for x, y in ((-5.6, -2.6), (-2.4, -4.6)):
        p.drum((x, y, FL + 1.2), 0.8, 0.7, 0.3, IN, seg=8, chip=0.02, bevel=0.03)
        p.drum((x, y, FL + 0.55), 0.25, 0.25, 1.1, SV, seg=6, chip=0.0, bevel=0.02)
    return p.done()


def build_glow():
    p = P3("Moon_ObsIn_Glow", [M_CYAN])
    p.block((0, -7.3, 20.0), (1.7, 0.2, 5.0), 0, chip=0, cuts=0, bevel=0, rot=tilt_x(0.55))
    for k in range(4):
        a = math.radians(40 + k * 80)
        rot = Matrix.Rotation(a - math.pi / 2, 4, "Z")
        p.block((math.cos(a) * 8.4, math.sin(a) * 8.4, 10.6), (0.8, 0.15, 2.4), 0, chip=0, cuts=0, bevel=0, rot=rot)
    p.block((0, 0.5 + 3.0, FL + 10.3), (0.8, 0.5, 0.5), 0, chip=0, cuts=0, bevel=0, rot=tilt_x(-0.9))
    for x in (-4.0, 4.0):
        p.block((x, -2.0, 14.0), (0.8, 0.8, 0.8), 0, chip=0, cuts=0, bevel=0)
    return p.done()


def build_violet():
    p = P3("Moon_ObsIn_GlowViolet", [M_VIOLET])
    for k in range(7):
        a = math.radians(30 + k * 25)
        p.block((math.cos(a) * (AP - 0.3), math.sin(a) * (AP - 0.3), 12.4 + (k % 3) * 0.5), (0.4, 0.15, 0.4), 0, chip=0, cuts=0, bevel=0, rot=zrot(a))
    return p.done()


def run():
    objs = [build_body(), build_inside(), build_stools(), build_glow(), build_violet(), mv.build_obs_telescope(), mv.build_obs_bench()]
    print("tris", {o.name: sum(len(q.vertices) - 2 for q in o.data.polygons) for o in objs})
    vs = [v.co for v in objs[0].data.vertices]
    print("BODYBB", min(v.x for v in vs), max(v.x for v in vs), min(v.y for v in vs), max(v.y for v in vs), min(v.z for v in vs), max(v.z for v in vs))
    print("SEG", SEG, "RC", RC)
    s = bpy.context.scene
    try:
        s.render.engine = "BLENDER_EEVEE"
    except TypeError:
        s.render.engine = "BLENDER_EEVEE_NEXT"
    s.render.resolution_x, s.render.resolution_y = 1000, 1000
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
    cam.data.lens = 28
    s.collection.objects.link(cam)
    s.camera = cam
    loc, tgt = (-30, -56, 30), (0, 0, 12)
    cam.location = loc
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = OUT + "\\moon_obsin_front.png"
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + r"\moon_obsin_raw.blend")


run()
