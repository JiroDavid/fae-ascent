"""Caldera lava lake crust (ForgeVibe.LavaLakeBasin under the great crucible): replaces the 16 flat Crust boxes with
a broken-edge basalt shore shelf following the lake outline and a Voronoi field of crust floes, packed at the shore,
drifting and open toward the middle, clear around the pour, plus hot cores on the open molten.
Same look as the canal kit (art/forge_lava_kit.py, whose helpers it uses).

Frame: Blender origin = lake centre at the molten top (Roblox y 249.5). Roblox offset (dx, dz) -> Blender (-dx, dz).
The outline is ForgeLavaLake.radius(theta) with theta from Roblox +X toward +Z; the shoreline (terrain at the
molten level) sits at about 0.72 of it.
Objects: LakeCrust1..4 (quadrants, baked colour maps), LakeHot (Neon cores).

blender.exe -b --factory-startup --python art/forge_lava_lake.py -- [--nobake] [--norender]
"""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Vector

ART = r"E:\Roblox Games\anime-fighter\art"
OUT = ART + r"\out\forge_lava_lake"
sys.path.insert(0, ART)
import forge_lava_kit as flk  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
DO_BAKE = "--nobake" not in argv
DO_RENDER = "--norender" not in argv

BASE_R = 46.0
SPLASH = Vector((0.0, 10.0, 0.0))          # Roblox (0, +10) from the centre
MOUTH = math.atan2(24.3, -41.3)             # canal mouth direction, Roblox angle


def radius(t):
    return BASE_R * (1 + 0.12 * math.sin(3 * t + 1) + 0.07 * math.sin(5 * t + 2.3) + 0.05 * math.sin(7 * t + 0.4))


def at(t, f):
    """Blender point at Roblox angle t and fraction f of the outline radius."""
    r = radius(t) * f
    return Vector((-math.cos(t) * r, math.sin(t) * r, 0.0))


def angle_of(p):
    """Roblox angle of a Blender point."""
    return math.atan2(p.y, -p.x) % (2 * math.pi)


def gap_to(a, b):
    return abs(math.atan2(math.sin(a - b), math.cos(a - b)))


def lake_floes(meshes, H, seed, r=2.3):
    rng = random.Random(seed)
    R = BASE_R * 1.25
    sites = []
    tries = 0
    while tries < 30000 and len(sites) < 900:
        tries += 1
        s = Vector((rng.uniform(-R, R), rng.uniform(-R, R), 0))
        t = angle_of(s)
        f = s.length / radius(t)
        if f > 0.74 or f < 0.12:
            continue
        rr = r * rng.uniform(0.8, 1.25) * (1.6 - 0.75 * min(1.0, f / 0.7))   # small floes inward, big slabs ashore
        if all((s - q).length > rr for q in sites):
            sites.append(s)
    made = 0
    for i, s in enumerate(sites):
        poly = [(-R, -R), (R, -R), (R, R), (-R, R)]
        for j, q in enumerate(sites):
            if i == j or (s - q).length > 4 * r * 1.6:
                continue
            poly = flk.clip(poly, ((s.x + q.x) / 2, (s.y + q.y) / 2), (q.x - s.x, q.y - s.y))
            if len(poly) < 3:
                break
        if len(poly) < 3:
            continue
        t = angle_of(s)
        f = s.length / radius(t)
        if (s - SPLASH).length < 13 or f > 0.68:
            continue
        shore = min(1.0, max(0.0, (f - 0.3) / 0.4))            # 0 middle, 1 shore
        if rng.random() > 0.25 + 0.75 * shore:
            if H is not None and rng.random() < 0.5 * (1 - shore):
                c = [Vector((p[0], p[1], 0)) for p in poly]
                flk.hot_patch(H, flk.jag_poly(c, rng, rng.uniform(0.3, 0.5), bumps=1, amp=0.4), rng)
            continue
        g = 0.12 + 0.9 * (1 - shore) ** 1.4 + rng.uniform(-0.04, 0.08)
        clamped = []
        for p in poly:
            v = Vector((p[0], p[1], 0))
            tv = angle_of(v)
            lim = radius(tv) * 0.8
            if v.length > lim:
                v = v.normalized() * lim
            clamped.append((v.x, v.y))
        poly = clamped
        inset = []
        for p in poly:
            d = math.hypot(p[0] - s.x, p[1] - s.y)
            k = max(0.0, 1 - g / max(d, 1e-6))
            inset.append(Vector((s.x + (p[0] - s.x) * k, s.y + (p[1] - s.y) * k, 0)))
        area = 0.5 * abs(sum(inset[k].x * inset[(k + 1) % len(inset)].y - inset[(k + 1) % len(inset)].x * inset[k].y
                             for k in range(len(inset))))
        if area < 0.4:
            continue
        q = int(t // (math.pi / 2)) % 4
        out = flk.jag_poly(inset, rng, 1.0, bumps=1, amp=0.16)
        flk.plate(meshes[q], H, out, rng.uniform(0.18, 0.34) + 0.12 * shore, seed * 1000 + made)
        made += 1
    return made


def shore(meshes):
    """Broken-edge shelf along the shoreline, one stretch per quadrant, open at the canal mouth."""
    Rm = BASE_R

    def path(s):
        t = s / Rm
        p = at(t, 0.8)
        return p, (-p).normalized()

    for q in range(4):
        t0, t1 = q * math.pi / 2, (q + 1) * math.pi / 2
        # split the quadrant at the mouth gap
        spans = [(t0, t1)]
        if gap_to((t0 + t1) / 2, MOUTH) < math.pi / 4 + 0.36:
            spans = [(t0, MOUTH - 0.36), (MOUTH + 0.36, t1)]
        for k, (a, b) in enumerate(spans):
            if b - a > 0.05:
                flk.bank(meshes[q], path, a * Rm, b * Rm, 700 + q * 10 + k, 4.0, 1.6, crack=(3.0, 6.0), gap=(0.2, 0.45),
                         top=0.6, cols=(0.0, 0.25, 0.5, 0.75, 1.0), step=0.8)


def main():
    os.makedirs(OUT, exist_ok=True)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.scene.unit_settings.system = "NONE"
    flk.init_mats()
    meshes = [flk.Mesh() for _ in range(4)]
    H = flk.Mesh()
    shore(meshes)
    n = lake_floes(meshes, H, 81)
    objs = [m.finish("LakeCrust%d" % (i + 1)) for i, m in enumerate(meshes)] + [H.finish("LakeHot")]
    import kit_check
    rep = {}
    for o in objs:
        kit_check.degenerate(o, fix=True)
        r = kit_check.report(o, grounded=False, alone=False)
        rep[o.name] = {k: r[k] for k in ("ok", "tris", "inside_out", "coplanar_pairs", "zero_area_faces")}
        if r["coplanar_pairs"] or r["inside_out"]:
            print("ISSUE", o.name, r["coplanar_top"][:2])
    info = {}
    if DO_BAKE:
        import kit_bake
        kit_bake.FX["rock"] = (0.85, 0.06, (3.2, 4.0, 0.26))
        kit_bake.FX["glow"] = (0.12, 0.0, (2.0, 2.0, 0.12))
        kit_bake.FX["crust"] = (0.7, 0.05, (4.0, 4.0, 0.22))
        for o in objs[:4]:
            info[o.name] = kit_bake.bake(o, OUT + "\\" + o.name + ".png", res=1024, ao_distance=1.2, bevel_radius=0.08)
    for o in bpy.data.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=OUT + r"\ForgeLakeCrust.fbx", use_selection=True, object_types={'MESH'},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS',
                             axis_forward='-Z', axis_up='Y', bake_space_transform=True, use_mesh_modifiers=True,
                             mesh_smooth_type='FACE', use_triangles=True, colors_type='NONE', add_leaf_bones=False,
                             bake_anim=False, path_mode='COPY', embed_textures=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + r"\forge_lava_lake.blend")
    cen = {}
    for o in objs:
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        cen[o.name] = [round(v, 4) for v in (lo + hi) / 2]
    with open(OUT + r"\meta.json", "w") as f:
        json.dump({"floes": n, "checks": rep, "bake": info, "centres": cen}, f, indent=1)
    print("META", n, json.dumps(rep))
    if DO_RENDER:
        render(objs)


def render(objs):
    sc = bpy.context.scene
    bpy.ops.mesh.primitive_circle_add(vertices=72, radius=1.0, fill_type="NGON", location=(0, 0, -0.05))
    disc = bpy.context.object
    for v in disc.data.vertices:
        t = angle_of(v.co) if v.co.length > 1e-6 else 0
        v.co = at(t, 0.86) if v.co.length > 1e-6 else v.co
    disc.data.materials.append(flk.mat("molten", flk.MOLTEN, emit=2.2))
    for o in objs[4:]:
        o.data.materials.clear()
        o.data.materials.append(flk.mat("hot", flk.HOT, emit=3.5))
    # banks: a ring sloping up from the shoreline
    import bmesh
    bm = bmesh.new()
    inner, outer = [], []
    for k in range(96):
        t = k / 96 * 2 * math.pi
        inner.append(bm.verts.new(at(t, 0.74) + Vector((0, 0, -0.3))))
        outer.append(bm.verts.new(at(t, 1.2) + Vector((0, 0, 7.0))))
    for k in range(96):
        j = (k + 1) % 96
        bm.faces.new((inner[k], inner[j], outer[j], outer[k]))
    me = bpy.data.meshes.new("ring")
    bm.to_mesh(me)
    ring = bpy.data.objects.new("ring", me)
    sc.collection.objects.link(ring)
    ring.data.materials.append(flk.mat("rock", "3A3234"))
    world = bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.05, 0.04, 0.04, 1)
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(50), 0, math.radians(30)))
    bpy.context.object.data.energy = 1.5
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 32
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.view_settings.view_transform = "Standard"
    cam_d = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    def shot(fname, loc, target, lens=30):
        cam.location = loc
        cam_d.lens = lens
        cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = OUT + "\\" + fname
        bpy.ops.render.render(write_still=True)

    shot("lake_top.png", (0, -70, 60), (0, 0, 0), 28)
    shot("lake_close.png", (-20, -30, 10), (-8, 0, 0), 30)


main()
