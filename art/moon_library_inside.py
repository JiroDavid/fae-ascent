"""Moonmere Scroll Library v2: hollow round tower plus reading hall you can walk into. Origin bottom centre of the tower, front -Y.
blender.exe -b --factory-startup --python art/moon_library_inside.py"""
import math
import sys

import bpy
from mathutils import Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
sys.path.insert(0, ART)
import moon_village as mv
from moon_village import P3, OUT, MATS, LI, L2, IN, NV, SV, WD, M_CYAN, M_VIOLET, crescent

FL = 1.8
ZT = 22.9
AP = 5.0
TH = 1.2
SEG = 2 * AP * math.tan(math.radians(15)) + 0.5
HZ = ZT - FL
HW, HD = 14.0, 8.0
HY = -9.5
HT = 1.0
RING = []
for k in range(12):
    a = math.radians(-90 + 30 * k)
    RING.append((k, a))


def zrot(a):
    return Matrix.Rotation(a - math.pi / 2, 4, "Z")


def build_body():
    p = P3("Moon_LibIn_Body", MATS)
    p.block((0, 0, 0.9), (13.6, 13.6, 1.8), L2, chip=0.08, cuts=2)
    p.block((0, HY, 0.9), (HW + 1.2, HD + 1.2, 1.8), L2, chip=0.08, cuts=2)
    for k, a in RING:
        r = AP + TH / 2
        if k == 0:
            p.block((0, -r, (ZT + 7.3) / 2 + 0.0), (SEG, TH, ZT - 7.3), LI, chip=0.1, cuts=1, bevel=0.06, rot=zrot(a))
            continue
        p.block((math.cos(a) * r, math.sin(a) * r, FL + HZ / 2), (SEG, TH, HZ), LI, chip=0.1, cuts=2, bevel=0.06, rot=zrot(a))
    for z, r in ((5.0, 6.6), (11.0, 6.2), (17.0, 5.9)):
        p.drum((0, 0, z), r, r, 0.7, SV, seg=12, chip=0.03, bevel=0.05)
    p.drum((0, 0, 22.9), 7.4, 7.4, 1.0, NV, seg=12, chip=0.03, bevel=0.06)
    for z, r, h in ((24.2, 6.8, 1.8), (26.0, 5.8, 1.8), (27.8, 4.4, 1.8), (29.5, 2.8, 1.6)):
        p.drum((0, 0, z), r, r * 0.9, h, IN, seg=12, chip=0.05, bevel=0.07)
    p.block((0, 0, 32.2), (0.35, 0.35, 3.2), SV, chip=0.0, cuts=0, bevel=0.03)
    crescent(p, 0, 0, 34.6, 1.5, SV)
    # reading hall: hollow
    hz0, hz1 = FL, 7.2
    hh = hz1 - hz0
    zc = (hz0 + hz1) / 2
    for sx in (-1, 1):
        p.block((sx * (HW / 2 - HT / 2), HY, zc), (HT, HD, hh), LI, chip=0.1, cuts=2, bevel=0.08)
    fy = HY - HD / 2 + HT / 2
    DWD = 3.8
    sw = HW / 2 - DWD / 2
    for sx in (-1, 1):
        p.block((sx * (DWD / 2 + sw / 2), fy, zc), (sw, HT, hh), LI, chip=0.1, cuts=2, bevel=0.08)
    p.block((0, fy, 6.6), (DWD, HT, 1.2), LI, chip=0.1, cuts=1, bevel=0.08)
    p.block((0, HY, 7.6), (HW + 1.0, HD + 1.0, 0.7), NV, chip=0.04, cuts=2)
    p.gable_roof(0, HY, 7.8, 15.4, 4.5, 3.8, IN, SV, over=1.4)
    p.block((0, -13.7, 3.0), (4.4, 0.8, 5.4 + 0.0), NV, chip=0.02, cuts=1, bevel=0.05) if False else None
    for sx in (-1, 1):
        p.block((sx * (DWD / 2 + 0.3), -13.9, 3.6), (0.6, 0.9, 5.6), NV, chip=0.02, cuts=1, bevel=0.05)
    p.block((0, -13.7, 6.9), (5.0, 0.8, 0.7), SV, chip=0.0, cuts=0, bevel=0.05)
    for sx in (-1, 1):
        p.block((sx * 5.2, -13.7, 3.4), (2.0, 0.7, 3.2), NV, chip=0.02, cuts=1, bevel=0.05)
    for k in range(5):
        a = math.radians(40 + k * 55)
        rot = Matrix.Rotation(a - math.pi / 2, 4, "Z")
        for z in (9.0, 15.0, 20.0):
            p.block((math.cos(a) * 6.3, math.sin(a) * 6.3, z), (1.3, 0.5, 3.0), NV, chip=0.0, cuts=0, bevel=0.04, rot=rot)
    return p.done()


def build_inside():
    p = P3("Moon_LibIn_Interior", MATS)
    bz = FL
    p.drum((0, 0, bz + 0.05), 5.0, 5.0, 0.12, SV, seg=12, chip=0.02, bevel=0.0)
    p.block((0, HY, bz + 0.05), (HW - 2.4, HD - 2.4, 0.12), SV, chip=0.04, cuts=3)
    p.block((0, HY, bz + 0.15), (4.0, 7.0, 0.1), NV, chip=0.0, cuts=0, bevel=0.0)
    # bookshelf ring: tall shelves against the tower wall, skipping the front opening
    for k, a in RING:
        if k in (0, 1, 11):
            continue
        r = AP - 0.6
        for z0 in (2.8, 5.6, 8.4):
            p.block((math.cos(a) * r, math.sin(a) * r, z0 + 1.2), (SEG - 0.5, 0.8, 0.3), WD, chip=0.03, cuts=1, rot=zrot(a))
        p.block((math.cos(a) * (r + 0.1), math.sin(a) * (r + 0.1), bz + 4.4), (SEG - 0.5, 0.3, 8.8), NV, chip=0.03, cuts=1, rot=zrot(a))
        for z0 in (2.8, 5.6, 8.4):
            for j in range(4):
                off = (j - 1.5) * 0.7
                ca, sa = math.cos(a + math.pi / 2), math.sin(a + math.pi / 2)
                p.block((math.cos(a) * (r - 0.05) + ca * off, math.sin(a) * (r - 0.05) + sa * off, z0 + 0.3 + 0.6 + (j % 2) * 0.1), (0.4, 0.5, 1.0 + (j % 3) * 0.2), IN if j % 2 else L2, chip=0.02, cuts=0, bevel=0.03, rot=zrot(a))
    # round reading table in the middle
    p.drum((0, 0.4, bz + 1.4), 1.6, 1.4, 0.4, WD, seg=12, chip=0.03, bevel=0.05)
    p.drum((0, 0.4, bz + 0.7), 0.5, 0.7, 1.4, WD, seg=8, chip=0.03, bevel=0.04)
    p.block((0, 0.4, bz + 2.0), (1.4, 1.0, 0.2), IN, chip=0.02, cuts=0, bevel=0.03)
    # hall: long tables and side shelves
    for sx in (-1, 1):
        p.block((sx * (HW / 2 - HT - 0.5), HY + 0.8, bz + 4.2), (0.8, 5.0, 0.3), WD, chip=0.03, cuts=2)
        p.block((sx * (HW / 2 - HT - 0.5), HY + 0.8, bz + 2.4), (0.8, 5.0, 0.3), WD, chip=0.03, cuts=2)
        for j in range(8):
            p.block((sx * (HW / 2 - HT - 0.55), HY - 1.4 + j * 0.62, bz + 2.9 + (j % 2) * 0.1), (0.5, 0.4, 0.9), IN if j % 2 else L2, chip=0.02, cuts=0, bevel=0.03)
            p.block((sx * (HW / 2 - HT - 0.55), HY - 1.4 + j * 0.62, bz + 4.7), (0.5, 0.4, 0.9), L2 if j % 2 else IN, chip=0.02, cuts=0, bevel=0.03)
    p.block((0, HY - 0.4, bz + 1.3), (4.0, 1.6, 0.35), WD, chip=0.03, cuts=2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.block((sx * 1.7, HY - 0.4 + sy * 0.6, bz + 0.6), (0.3, 0.3, 1.2), WD, chip=0.02, cuts=0)
    return p.done()


def build_stools():
    p = P3("Moon_LibIn_Stools", MATS)
    for a_deg in (200, 300, 20):
        a = math.radians(a_deg)
        x, y = math.cos(a) * 3.0, 0.4 + math.sin(a) * 3.0
        p.drum((x, y, FL + 1.2), 0.8, 0.7, 0.3, IN, seg=8, chip=0.02, bevel=0.03)
        p.drum((x, y, FL + 0.55), 0.25, 0.25, 1.1, SV, seg=6, chip=0.0, bevel=0.02)
    return p.done()


def build_glow():
    p = P3("Moon_LibIn_Glow", [M_CYAN])
    for k in range(5):
        a = math.radians(40 + k * 55)
        rot = Matrix.Rotation(a - math.pi / 2, 4, "Z")
        for z in (9.0, 15.0, 20.0):
            p.block((math.cos(a) * 6.55, math.sin(a) * 6.55, z), (0.8, 0.3, 2.4), 0, chip=0, cuts=0, bevel=0, rot=rot)
    p.block((0, -14.45, 3.6), (2.6, 0.2, 3.0), 0, chip=0, cuts=0, bevel=0)
    p.drum((0, 0, 34.6), 0.7, 0.7, 0.7, 0, seg=8, chip=0, bevel=0)
    p.drum((0, 0.4, FL + 2.6), 0.5, 0.5, 0.5, 0, seg=8, chip=0, bevel=0)
    for z in (10.0, 16.0):
        p.drum((0, 0, z), 0.6, 0.6, 0.6, 0, seg=8, chip=0, bevel=0)
    for x in (-3.0, 3.0):
        p.block((x, HY, 6.7), (0.7, 0.7, 0.7), 0, chip=0, cuts=0, bevel=0)
    return p.done()


def run():
    objs = [build_body(), build_inside(), build_stools(), build_glow(), mv.build_library_props(), mv.build_library_lanterns()]
    print("tris", {o.name: sum(len(q.vertices) - 2 for q in o.data.polygons) for o in objs})
    vs = [v.co for v in objs[0].data.vertices]
    print("BODYBB", min(v.x for v in vs), max(v.x for v in vs), min(v.y for v in vs), max(v.y for v in vs), min(v.z for v in vs), max(v.z for v in vs))
    print("SEG", SEG)
    s = bpy.context.scene
    try:
        s.render.engine = "BLENDER_EEVEE"
    except TypeError:
        s.render.engine = "BLENDER_EEVEE_NEXT"
    s.render.resolution_x, s.render.resolution_y = 1000, 1100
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
    loc, tgt = (-30, -70, 36), (0, -3, 16)
    cam.location = loc
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = OUT + "\\moon_libin_front.png"
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + r"\moon_libin_raw.blend")


run()
