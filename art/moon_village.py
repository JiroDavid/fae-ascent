"""Moonmere village: moonlit palette (pale lilac stone, indigo curved roofs, silver trim, cyan and violet glow).
  blender.exe -b --factory-startup --python art/moon_village.py -- library|emporium|pier
Writes out/moon_<name>_raw.blend; bake and export with art/forge_export.py (pieces named *_Glow* stay flat colour).
Origin: bottom centre of the main building, front is -Y."""
import math
import sys

import bpy
from mathutils import Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
sys.path.insert(0, ART)
import forge_smithy as fs
from elder_village import P3
from forge_smithy import OUT, mat, tilt_x

fs.rng.seed(3319)
LILAC, LILAC2, INDIGO, NAVY, SILVER, WOODM, CYAN, VIOLET = "B7B2D8", "8480B0", "3D4290", "272B62", "CBD5E8", "5C5170", "7FE7FF", "D08CFF"
MATS = [mat("plain", LILAC), mat("plain", LILAC2), mat("plain", INDIGO), mat("plain", NAVY), mat("metal", SILVER), mat("wood", WOODM)]
LI, L2, IN, NV, SV, WD = range(6)
M_CYAN, M_VIOLET = mat("plain", CYAN), mat("plain", VIOLET)


def crescent(p, cx, cy, cz, r, mi, n=9, thick=0.6):
    for k in range(n):
        a = math.radians(115 + 130 * k / (n - 1))
        p.block((cx + math.cos(a) * r, cy, cz + math.sin(a) * r), (thick * 1.5, thick, thick * 1.7), mi, chip=0.0, cuts=0, bevel=0.05, rot=Matrix.Rotation(-(a - math.pi / 2), 4, "Y"))


def build_library():
    p = P3("Moon_Library_Body", MATS)
    p.block((0, 0, 0.9), (13.6, 13.6, 1.8), L2, chip=0.08, cuts=2)
    p.drum((0, 0, 12.0), 6.2, 5.6, 20.4, LI, seg=12, chip=0.12)
    for z, r in ((5.0, 6.6), (11.0, 6.2), (17.0, 5.9)):
        p.drum((0, 0, z), r, r, 0.7, SV, seg=12, chip=0.03, bevel=0.05)
    p.drum((0, 0, 22.9), 7.4, 7.4, 1.0, NV, seg=12, chip=0.03, bevel=0.06)
    for z, r, h in ((24.2, 6.8, 1.8), (26.0, 5.8, 1.8), (27.8, 4.4, 1.8), (29.5, 2.8, 1.6)):
        p.drum((0, 0, z), r, r * 0.9, h, IN, seg=12, chip=0.05, bevel=0.07)
    p.block((0, 0, 32.2), (0.35, 0.35, 3.2), SV, chip=0.0, cuts=0, bevel=0.03)
    crescent(p, 0, 0, 34.6, 1.5, SV)
    # attached reading hall on the front
    p.block((0, -9.5, 3.6), (14.0, 8.0, 7.2), LI, chip=0.1, cuts=2, bevel=0.08)
    p.block((0, -9.5, 7.6), (15.0, 9.0, 0.7), NV, chip=0.04, cuts=2)
    p.gable_roof(0, -9.5, 7.8, 15.4, 4.5, 3.8, IN, SV, over=1.4)
    # entrance: arched door frame
    p.block((0, -13.7, 3.0), (4.4, 0.8, 5.4), NV, chip=0.02, cuts=1, bevel=0.05)
    p.block((0, -13.9, 2.7), (3.4, 0.5, 4.6), WD, chip=0.02, cuts=1, bevel=0.05)
    p.block((0, -13.7, 5.8), (5.0, 0.8, 0.7), SV, chip=0.0, cuts=0, bevel=0.05)
    for sx in (-1, 1):
        p.block((sx * 5.2, -13.7, 3.4), (2.0, 0.7, 3.2), NV, chip=0.02, cuts=1, bevel=0.05)
    # tall slit windows in the tower (frames)
    for k in range(5):
        a = math.radians(40 + k * 55)
        rot = Matrix.Rotation(a - math.pi / 2, 4, "Z")
        for z in (9.0, 15.0, 20.0):
            p.block((math.cos(a) * 6.0, math.sin(a) * 6.0, z), (1.3, 0.5, 3.0), NV, chip=0.0, cuts=0, bevel=0.04, rot=rot)
    return p.done()


def build_library_glow():
    p = P3("Moon_Library_Glow", [M_CYAN])
    for k in range(5):
        a = math.radians(40 + k * 55)
        rot = Matrix.Rotation(a - math.pi / 2, 4, "Z")
        for z in (9.0, 15.0, 20.0):
            p.block((math.cos(a) * 6.25, math.sin(a) * 6.25, z), (0.8, 0.3, 2.4), 0, chip=0, cuts=0, bevel=0, rot=rot)
    p.block((0, -14.2, 3.0), (2.6, 0.2, 3.6), 0, chip=0, cuts=0, bevel=0)
    p.drum((0, 0, 34.6), 0.7, 0.7, 0.7, 0, seg=8, chip=0, bevel=0)
    return p.done()


def build_library_props():
    p = P3("Moon_Library_Globe", MATS)
    x, y = 8.5, -13.5
    p.block((x, y, 0.5), (2.2, 2.2, 1.0), L2, chip=0.04, cuts=1)
    p.drum((x, y, 1.4), 0.5, 0.8, 1.0, SV, seg=8, chip=0.0, bevel=0.03)
    p.drum((x, y, 3.0), 1.6, 1.6, 2.4, SV, seg=10, chip=0.0, bevel=0.1)
    p.drum((x, y, 3.0), 1.9, 1.9, 0.3, NV, seg=10, chip=0.0, bevel=0.04)
    return p.done()


def build_library_lanterns():
    p = P3("Moon_Library_Lantern", MATS)
    for sx in (-1, 1):
        x = sx * 7.2
        p.block((x, -14.4, 2.0), (0.5, 0.5, 4.0), NV, chip=0.0, cuts=0, bevel=0.03)
        p.block((x, -14.4, 4.4), (1.2, 1.2, 1.4), SV, chip=0.0, cuts=0, bevel=0.06)
    return p.done()


def build_emporium():
    p = P3("Moon_Emporium_Body", MATS)
    W, D = 24.0, 14.0
    p.block((0, 0, 0.9), (W + 1.6, D + 1.6, 1.8), L2, chip=0.08, cuts=2)
    p.block((0, 0, 1.8 + 4.0), (W, D, 8.0), LI, chip=0.08, cuts=2, bevel=0.09)
    for z in (5.0, 9.8):
        p.block((0, -D / 2 - 0.1, z), (W + 0.6, 0.5, 0.6), SV, chip=0.02, cuts=2)
    p.block((0, 0, 10.0), (W + 1.2, D + 1.2, 0.9), NV, chip=0.04, cuts=2)
    # second storey set back
    p.block((0, 0, 10.4 + 3.0), (W - 6.0, D - 3.0, 6.0), LI, chip=0.08, cuts=2, bevel=0.09)
    p.gable_roof(0, 0, 16.6, W - 3.0, (D - 3.0) / 2, 4.8, IN, SV, over=2.4)
    p.gable_roof(0, 0, 10.2, W + 2.6, D / 2, 3.6, IN, SV, over=2.4)
    # facade: big crescent window, two doors flanked by silver columns
    for sx in (-1, 1):
        p.block((sx * 4.5, -D / 2 - 0.3, 4.6), (3.0, 0.6, 5.6), NV, chip=0.02, cuts=1, bevel=0.05)
        p.block((sx * 4.5, -D / 2 - 0.5, 4.2), (2.4, 0.4, 4.6), WD, chip=0.02, cuts=1, bevel=0.05)
    for sx in (-1, 0, 1):
        p.drum((sx * 9.2 + (0 if sx else 0), -D / 2 - 1.0, 5.4), 0.55, 0.55, 7.2, SV, seg=8, chip=0.0, bevel=0.03) if sx != 0 else None
    p.drum((0, -D / 2 - 1.0, 5.4), 0.55, 0.55, 7.2, SV, seg=8, chip=0.0, bevel=0.03)
    p.disc((0, -D / 2 - 0.4, 13.0), 2.6, 0.6, NV, seg=16)
    crescent(p, 0, -D / 2 - 0.9, 13.0, 3.3, SV, n=11, thick=0.7)
    # side wings of shelves (low annexes)
    for sx in (-1, 1):
        p.block((sx * (W / 2 + 3.5), 1.0, 2.4 + 1.5), (7.0, 9.0, 5.0), L2, chip=0.08, cuts=2)
        p.block((sx * (W / 2 + 3.5), 1.0, 7.0), (8.0, 10.0, 0.8), NV, chip=0.04, cuts=2)
    return p.done()


def build_emporium_glow():
    p = P3("Moon_Emporium_Glow", [M_CYAN])
    p.disc((0, -7.8, 13.0), 2.0, 0.3, 0)
    for sx in (-1, 1):
        for z in (14.2,):
            p.block((sx * 5.5, -7.4, z), (1.4, 0.3, 2.2), 0, chip=0, cuts=0, bevel=0)
    for k in range(4):
        p.block((-9 + k * 6, -7.4, 8.0), (1.2, 0.3, 1.4), 0, chip=0, cuts=0, bevel=0)
    return p.done()


def build_emporium_crystals():
    p = P3("Moon_Emporium_GlowViolet", [M_VIOLET])
    for k, (x, y, s) in enumerate(((-13.5, -10.5, 1.0), (-12.0, -11.2, 0.7), (-14.4, -9.4, 0.6), (13.5, -10.5, 1.0), (12.2, -11.4, 0.65))):
        p.block((x, y, 1.2 * s + 0.6), (0.9 * s, 0.9 * s, 3.4 * s), 0, chip=0, cuts=0, bevel=0, rot=Matrix.Rotation(0.2 * (k - 2), 4, "X") @ Matrix.Rotation(0.3 * k, 4, "Z"))
    return p.done()


def build_emporium_stall():
    p = P3("Moon_Emporium_Stall", MATS)
    x, y = 0.0, -12.0
    p.block((x, y, 1.6), (5.4, 2.4, 0.5), WD, chip=0.03, cuts=2)
    for sx in (-1, 1):
        p.block((x + sx * 2.4, y, 0.8), (0.5, 2.2, 1.6), WD, chip=0.03, cuts=1)
        p.block((x + sx * 2.4, y + 0.9, 3.4), (0.4, 0.4, 3.6), NV, chip=0.0, cuts=0, bevel=0.03)
    p.block((x, y + 0.9, 5.3), (6.0, 3.0, 0.5), IN, chip=0.03, cuts=1, rot=tilt_x(0.18), bevel=0.05)
    for k in range(3):
        p.drum((x - 1.6 + k * 1.6, y, 2.4), 0.4, 0.4, 0.8, SV, seg=8, chip=0.0, bevel=0.03)
    return p.done()


def build_pier():
    p = P3("Moon_Pier_Body", MATS)
    W, D = 20.0, 12.0
    for sx in range(-4, 5):
        for sy in (-1, 0, 1):
            p.block((sx * 2.4, sy * 5.0, 1.0), (0.9, 0.9, 2.0 + (sy == 0) * 0.0), WD, chip=0.03, cuts=1)
    p.block((0, 0, 2.2), (W + 2.0, D + 6.0, 0.6), WD, chip=0.04, cuts=3)
    p.block((0, 0, 2.6 + 3.0), (W - 4.0, D - 2.0, 6.0), LI, chip=0.08, cuts=2, bevel=0.09)
    p.block((0, 0, 8.8), (W - 3.0, D - 1.0, 0.8), NV, chip=0.04, cuts=2)
    p.gable_roof(0, 0, 9.0, W - 1.0, (D - 1.0) / 2, 5.2, IN, SV, over=2.2)
    p.disc((0, -D / 2 + 0.4, 5.6), 2.2, 0.6, SV, seg=16)
    p.disc((0, -D / 2 + 0.2, 5.6), 1.7, 0.6, WD, seg=16)
    for sx in (-1, 1):
        p.block((sx * 6.2, -D / 2 + 0.2, 5.4), (2.2, 0.5, 2.4), NV, chip=0.02, cuts=1, bevel=0.05)
    for sy in (-1, 1):
        for k in range(-4, 5):
            p.block((k * 2.4, sy * 8.2 + (-1.0 if sy < 0 else 0.0), 3.2), (0.3, 0.3, 1.6), SV, chip=0.0, cuts=0, bevel=0.02)
        p.block((0, sy * 8.2 + (-1.0 if sy < 0 else 0.0), 4.0), (W + 1.0, 0.3, 0.3), SV, chip=0.0, cuts=1, bevel=0.02)
    return p.done()


def build_pier_glow():
    p = P3("Moon_Pier_Glow", [M_CYAN])
    p.disc((0, -6.25, 5.6), 1.35, 0.3, 0)
    for sx in (-1, 1):
        p.block((sx * 6.2, -6.35, 5.4), (1.5, 0.3, 1.7), 0, chip=0, cuts=0, bevel=0)
    return p.done()


def build_pier_boat():
    p = P3("Moon_Pier_Boat", MATS)
    x, y = 0.0, -11.5
    p.block((x, y, 1.2), (7.0, 2.4, 0.5), WD, chip=0.04, cuts=2)
    for sy in (-1, 1):
        p.block((x, y + sy * 1.1, 1.8), (6.4, 0.3, 1.3), IN, chip=0.04, cuts=1, bevel=0.05)
    p.block((x + 3.8, y, 1.9), (0.8, 0.5, 1.2), IN, chip=0.04, cuts=1, bevel=0.05)
    p.block((x, y, 4.0), (0.3, 0.3, 4.4), SV, chip=0.0, cuts=0, bevel=0.03)
    return p.done()


def build_obs():
    p = P3("Moon_Obs_Body", MATS)
    p.drum((0, 0, 0.9), 11.0, 11.0, 1.8, L2, seg=14, chip=0.08, bevel=0.06)
    p.drum((0, 0, 8.4), 8.4, 7.8, 13.2, LI, seg=14, chip=0.12)
    for z, r in ((4.8, 8.9), (10.4, 8.4), (14.4, 8.1)):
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
    # dome slit frame on the front (-Y)
    p.block((0, -6.6, 20.0), (3.0, 1.2, 6.2), NV, chip=0.02, cuts=1, bevel=0.05, rot=tilt_x(0.55))
    for sx in (-1, 1):
        p.block((sx * 3.4, -9.0, 2.4), (0.6, 0.6, 3.6), SV, chip=0.0, cuts=0, bevel=0.03)
        p.block((sx * 3.4, -9.0, 4.4), (1.0, 1.0, 0.7), NV, chip=0.02, cuts=1, bevel=0.04)
    # door, stairs and window frames
    p.block((0, -8.4, 3.6), (4.2, 1.0, 5.4), NV, chip=0.02, cuts=1, bevel=0.05)
    p.block((0, -8.7, 3.3), (3.2, 0.6, 4.6), WD, chip=0.02, cuts=1, bevel=0.05)
    p.block((0, -8.5, 6.5), (4.8, 1.0, 0.7), SV, chip=0.0, cuts=0, bevel=0.05)
    for k in range(3):
        p.block((0, -9.4 - k * 1.2, 1.4 - k * 0.4), (6.0 - k * 0.5, 1.6, 1.2 - k * 0.4), L2, chip=0.05, cuts=1)
    for k in range(4):
        a = math.radians(40 + k * 80)
        rot = Matrix.Rotation(a - math.pi / 2, 4, "Z")
        p.block((math.cos(a) * 8.3, math.sin(a) * 8.3, 10.6), (1.4, 0.5, 3.2), NV, chip=0.0, cuts=0, bevel=0.04, rot=rot)
    return p.done()


def build_obs_glow():
    p = P3("Moon_Obs_Glow", [M_CYAN])
    p.block((0, -7.3, 20.0), (1.7, 0.2, 5.0), 0, chip=0, cuts=0, bevel=0, rot=tilt_x(0.55))
    for k in range(4):
        a = math.radians(40 + k * 80)
        rot = Matrix.Rotation(a - math.pi / 2, 4, "Z")
        p.block((math.cos(a) * 8.65, math.sin(a) * 8.65, 10.6), (0.8, 0.15, 2.4), 0, chip=0, cuts=0, bevel=0, rot=rot)
    return p.done()


def build_obs_telescope():
    p = P3("Moon_Obs_Telescope", MATS)
    cx, cy = 13.0, -9.0
    p.drum((cx, cy, 0.4), 2.6, 2.6, 0.8, L2, seg=10, chip=0.04, bevel=0.05)
    for k in range(3):
        a = k * math.tau / 3
        p.block((cx + math.cos(a) * 0.9, cy + math.sin(a) * 0.9, 2.4), (0.35, 0.35, 4.2), WD, chip=0.0, cuts=0, bevel=0.03, rot=Matrix.Rotation(0.18, 4, "X" if k else "Y"))
    p.block((cx, cy, 4.6), (0.9, 5.4, 0.9), SV, chip=0.0, cuts=1, bevel=0.06, rot=tilt_x(-0.6))
    p.block((cx, cy - 2.2, 6.2), (1.3, 0.8, 1.3), NV, chip=0.0, cuts=0, bevel=0.05, rot=tilt_x(-0.6))
    return p.done()


def build_obs_bench():
    p = P3("Moon_Obs_Bench", MATS)
    for sx in (-1, 1):
        p.block((sx * 3.0 - 13.0, -9.0, 1.4), (4.4, 1.6, 0.6), WD, chip=0.02, cuts=1)
        p.block((sx * 3.0 - 13.0, -9.0, 0.7), (4.0, 1.2, 0.8), L2, chip=0.02, cuts=0)
    return p.done()


def build_ring():
    p = P3("Moon_Ring_Body", MATS)
    R, zc = 13.0, 15.5
    p.block((-8.5, 0, 1.0), (6.0, 6.0, 2.0), L2, chip=0.08, cuts=2)
    p.block((8.5, 0, 1.0), (6.0, 6.0, 2.0), L2, chip=0.08, cuts=2)
    for sx in (-1, 1):
        p.block((sx * 8.5, 0, 4.0), (4.0, 4.0, 4.0), LI, chip=0.1, cuts=2)
        p.block((sx * 8.5, 0, 6.3), (4.8, 4.8, 0.7), SV, chip=0.03, cuts=1)
    n = 36
    for k in range(n):
        a = math.tau * k / n
        x, z = math.cos(a) * R, zc + math.sin(a) * R
        if z < 6.4:
            continue
        p.block((x, 0, z), (2.4, 2.0, 2.5), SV if k % 3 else NV, chip=0.02, cuts=1, bevel=0.07, rot=Matrix.Rotation(-a, 4, "Y"))
    for k in range(8):
        a = math.radians(30 + k * 17.1)
        p.block((math.cos(a) * (R + 1.6), 0, zc + math.sin(a) * (R + 1.6)), (0.8, 1.0, 0.8), L2, chip=0.0, cuts=0, bevel=0.05)
    p.block((0, 0, zc - R + 0.3), (3.0, 3.6, 0.8), L2, chip=0.05, cuts=1)
    return p.done()


def build_ring_glow():
    p = P3("Moon_Ring_Glow", [M_CYAN])
    R, zc = 11.3, 15.5
    n = 36
    for k in range(n):
        a = math.tau * k / n
        x, z = math.cos(a) * R, zc + math.sin(a) * R
        if z < 6.6:
            continue
        p.block((x, 0, z), (1.3, 0.5, 0.9), 0, chip=0, cuts=0, bevel=0, rot=Matrix.Rotation(-a, 4, "Y"))
    return p.done()


BUILDS = {
"ring": [build_ring, build_ring_glow],
"obs": [build_obs, build_obs_glow, build_obs_telescope, build_obs_bench],
    "library": [build_library, build_library_glow, build_library_props, build_library_lanterns],
    "emporium": [build_emporium, build_emporium_glow, build_emporium_crystals, build_emporium_stall],
    "pier": [build_pier, build_pier_glow, build_pier_boat],
}


def run(name):
    objs = [f() for f in BUILDS[name]]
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
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.12, 0.14, 0.26, 1)
    s.world = w
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 2.6
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
    sun.data.color = (0.8, 0.85, 1.0)
    s.collection.objects.link(sun)
    fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "SUN"))
    fill.data.energy = 1.4
    fill.rotation_euler = (math.radians(60), 0, math.radians(140))
    s.collection.objects.link(fill)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 24
    s.collection.objects.link(cam)
    s.camera = cam
    for vname, (loc, tgt) in {"front": ((-26, -56, 28), (0, 0, 12)), "back": ((30, 54, 30), (0, 0, 12))}.items():
        cam.location = loc
        cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        s.render.filepath = OUT + "\\moon_" + name + "_" + vname + ".png"
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + "\\moon_" + name + "_raw.blend")


if __name__ == "__main__":
    run(sys.argv[sys.argv.index("--") + 1])
