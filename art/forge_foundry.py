"""Forge cavern city: the Foundry. A round stone furnace tower with a flared stack, glowing tapping mouth, buttresses,
a quench trough, plus loose Bellows, Cart and Crane pieces. Origin: tower centre on the floor, front is -Y.
blender.exe -b --factory-startup --python art/forge_foundry.py
"""
import math
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

ART = r"E:\Roblox Games\anime-fighter\art"
sys.path.insert(0, ART)
import forge_smithy as fs
from forge_smithy import Piece, new_obj, mat, tilt_x, tilt_y, OUT, M_STONE, M_STONE2, M_COBBLE, M_SLATE, M_TIMBER, M_IRON, M_EMBER

fs.rng.seed(1203)
ST, S2, CO, SL, TI, IR = range(6)
MATS6 = [M_STONE, M_STONE2, M_COBBLE, M_SLATE, M_TIMBER, M_IRON]


class Piece2(Piece):
    def drum(self, centre, r1, r2, h, mi, seg=12, chip=0.12, bevel=0.1, twist=0.0):
        t = bmesh.new()
        bmesh.ops.create_cone(t, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=h)
        bmesh.ops.subdivide_edges(t, edges=list(t.edges), cuts=1, use_grid_fill=True)
        off = Vector((fs.rng.uniform(0, 60), fs.rng.uniform(0, 60), fs.rng.uniform(0, 60)))
        for v in t.verts:
            p = v.co.copy()
            n = noise.noise(p * 0.5 + off) * 0.6 + noise.noise(p * 1.9 + off) * 0.4
            rad = Vector((p.x, p.y, 0))
            if rad.length > 0.01:
                p += rad.normalized() * n * chip * 2.0
            p.z += n * chip * 0.5
            v.co = p + Vector(centre)
        if bevel:
            bmesh.ops.bevel(t, geom=list(t.edges), offset=bevel, segments=1, affect="EDGES", clamp_overlap=True)
        me = bpy.data.meshes.new("t")
        t.to_mesh(me)
        t.free()
        n0 = len(self.bm.faces)
        self.bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        self.bm.faces.ensure_lookup_table()
        for f in self.bm.faces[n0:]:
            f.material_index = mi


def build_tower():
    p = Piece2("Forge_Foundry_Tower", MATS6)
    p.drum((0, 0, 1.0), 12.5, 12.5, 2.0, CO, seg=14, chip=0.1)                   # plinth
    p.drum((0, 0, 9.0), 9.0, 8.4, 14.0, ST, seg=14, chip=0.18)                    # furnace drum
    for z, r in ((5.2, 9.5), (10.5, 9.1), (15.4, 8.9)):
        p.drum((0, 0, z), r, r, 0.9, S2, seg=14, chip=0.06, bevel=0.07)           # coursing bands
    p.drum((0, 0, 21.5), 8.3, 5.4, 12.0, ST, seg=12, chip=0.16)                   # taper
    p.drum((0, 0, 28.4), 5.8, 5.8, 1.1, S2, seg=12, chip=0.06, bevel=0.07)
    p.drum((0, 0, 33.2), 4.0, 3.2, 9.0, ST, seg=10, chip=0.14)                    # stack
    p.drum((0, 0, 38.4), 5.0, 5.0, 1.4, S2, seg=10, chip=0.06, bevel=0.08)        # crown
    for k in range(6):
        a = k / 6.0 * math.tau
        p.block((math.cos(a) * 4.5, math.sin(a) * 4.5, 39.6), (1.2, 1.2, 1.5), ST, chip=0.05, cuts=1)

    # buttresses leaning into the drum
    for a in (45, 135, 225, 315):
        r = math.radians(a)
        rot = Matrix.Rotation(r - math.pi / 2, 4, "Z") @ tilt_x(0.0)
        p.block((math.cos(r) * 10.6, math.sin(r) * 10.6, 8.5), (3.0, 3.6, 13.0), ST, chip=0.12, cuts=1, rot=rot, corner_break=0.4)
        p.block((math.cos(r) * 10.9, math.sin(r) * 10.9, 14.9), (2.2, 3.0, 2.4), S2, chip=0.08, cuts=1, rot=rot)

    # tapping mouth on the front (-Y)
    fy = -9.2
    for sx in (-1, 1):
        p.block((sx * 4.0, fy - 0.2, 5.8), (2.0, 2.2, 7.4), S2, chip=0.1, cuts=2)
    p.block((0, fy - 0.2, 9.9), (10.4, 2.4, 1.6), S2, chip=0.1, cuts=2)
    p.block((0, fy - 0.1, 3.3), (8.2, 2.0, 0.8), CO, chip=0.08, cuts=2)
    for k in (-2, -1, 0, 1, 2):
        p.block((k * 1.3, fy - 0.8, 6.4), (0.32, 0.4, 5.6), IR, chip=0.0, cuts=0, bevel=0.03)
    p.block((0, fy - 0.8, 8.2), (6.6, 0.4, 0.4), IR, chip=0.0, cuts=0, bevel=0.03)
    p.block((0, fy - 0.8, 4.6), (6.6, 0.4, 0.4), IR, chip=0.0, cuts=0, bevel=0.03)

    # pent roof over the mouth on timber posts
    for sx in (-1, 1):
        p.block((sx * 6.8, fy - 3.4, 5.2), (0.9, 0.9, 8.4), TI, chip=0.04, cuts=1)
    p.block((0, fy - 1.6, 10.6), (15.0, 0.9, 0.9), TI, chip=0.04, cuts=2)
    p.block((0, fy - 3.8, 10.6), (15.0, 0.9, 0.9), TI, chip=0.04, cuts=2)
    p.block((0, fy - 2.6, 11.5), (16.4, 5.8, 0.8), SL, chip=0.08, cuts=2, rot=tilt_x(-0.35), bevel=0.08)

    # tapping spout to the quench trough
    p.block((0, fy - 4.6, 3.6), (2.0, 5.0, 0.7), IR, chip=0.0, cuts=1, rot=tilt_x(0.12), bevel=0.05)
    p.block((0, fy - 8.6, 1.0), (7.0, 4.2, 2.0), ST, chip=0.1, cuts=2, bevel=0.1)
    p.block((0, fy - 8.6, 2.2), (7.6, 4.8, 0.5), S2, chip=0.05, cuts=2)
    return p.done()


def build_glow():
    p = Piece2("Forge_Foundry_Glow", MATS6[:1] and [M_EMBER])
    p.block((0, -9.45, 6.2), (7.0, 0.3, 5.6), 0, chip=0, cuts=0, bevel=0)             # mouth
    p.drum((0, 0, 39.2), 3.4, 3.4, 0.3, 0, seg=10, chip=0, bevel=0)                   # stack mouth
    p.block((0, -17.8, 2.3), (6.0, 3.6, 0.25), 0, chip=0, cuts=0, bevel=0)           # molten trough surface
    return p.done()


def build_bellows():
    p = Piece2("Forge_Foundry_Bellows", MATS6)
    bx, by = 13.5, -3.0
    p.block((bx, by, 0.4), (6.5, 4.2, 0.8), TI, chip=0.05, cuts=2)
    for s in (-1, 1):
        p.block((bx, by + s * 1.2, 3.0), (5.6, 0.5, 3.8), TI, chip=0.04, cuts=1, rot=tilt_x(s * 0.12))
    p.block((bx, by, 5.2), (5.6, 2.6, 0.5), TI, chip=0.04, cuts=1)
    p.block((bx - 3.6, by, 2.6), (2.4, 0.7, 0.7), IR, chip=0.0, cuts=0, bevel=0.05)
    p.block((bx, by, 6.2), (0.5, 0.5, 2.0), IR, chip=0.0, cuts=0, bevel=0.04)
    return p.done()


def build_cart():
    p = Piece2("Forge_Foundry_Cart", MATS6)
    cx, cy = -14.0, -5.0
    p.block((cx, cy, 1.9), (4.8, 3.2, 1.6), TI, chip=0.05, cuts=2)
    for s in (-1, 1):
        p.block((cx, cy + s * 1.7, 2.7), (4.9, 0.3, 1.8), IR, chip=0.0, cuts=1, bevel=0.04)
        p.drum((cx + s * 1.6, cy, 1.0), 1.0, 1.0, 0.5, IR, seg=8, chip=0.0, bevel=0.03)
        p.drum((cx - s * 1.6, cy, 1.0), 1.0, 1.0, 0.5, IR, seg=8, chip=0.0, bevel=0.03)
    for k in range(5):
        p.block((cx + (k - 2) * 0.8, cy + ((k * 7) % 3 - 1) * 0.4, 3.0 + (k % 2) * 0.3), (1.2, 1.1, 1.0), ST, chip=0.08, cuts=1, corner_break=0.6)
    p.block((cx + 3.4, cy, 1.9), (2.0, 0.4, 0.4), TI, chip=0.0, cuts=0, bevel=0.03)
    return p.done()


def build_crane():
    p = Piece2("Forge_Foundry_Crane", MATS6)
    kx, ky = 11.0, 12.0
    p.block((kx, ky, 0.4), (3.4, 3.4, 0.8), CO, chip=0.05, cuts=1)
    p.block((kx, ky, 8.0), (1.0, 1.0, 15.0), TI, chip=0.04, cuts=1)
    p.block((kx - 3.8, ky, 15.4), (8.0, 0.9, 0.9), TI, chip=0.04, cuts=2)
    p.block((kx - 2.2, ky, 13.0), (5.2, 0.5, 0.5), TI, chip=0.04, cuts=1, rot=tilt_y(0.8))
    for k in range(5):
        p.block((kx - 7.0, ky, 14.4 - k * 0.8), (0.28, 0.5, 0.55), IR, chip=0.0, cuts=0, bevel=0.04)
    p.block((kx - 7.0, ky, 9.8), (2.4, 2.4, 1.6), IR, chip=0.02, cuts=1, bevel=0.06)
    return p.done()


def run():
    objs = [build_tower(), build_glow(), build_bellows(), build_cart(), build_crane()]
    tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs}
    print("tris", tris, "total", sum(tris.values()))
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
    for name, (loc, tgt) in {"front": ((-22, -70, 30), (0, 0, 18)), "back": ((30, 70, 36), (0, 0, 18))}.items():
        cam.location = loc
        cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        s.render.filepath = OUT + "\\forge_foundry_" + name + ".png"
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + r"\forge_foundry_raw.blend")


if __name__ == "__main__":
    run()
