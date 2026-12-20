"""Forge caldera kerb: a hewn basalt parapet with ember-lit seams and a heavy coping, to replace the 42 plain Slate
boxes (LakeKerb) and 11 cap blocks (KerbCap) that ForgeLavaLake lays along the crater rim.

Pieces (pivot at the kerb foot line, the old box bottom; length along Blender X; plaza side toward Blender -Y):
  KerbA     6.8 long x 2.6 wide x 3.2 tall: two courses and a coping row
  KerbB     8.4 long: one tall plinth course, a course of small stones and a long coping
  KerbC     8.4 long, worn: a coping stone slipped down, a split block, rubble at the foot
  KerbPost  3.6 square x 5.2 tall: three stacked drums with a pyramidal cap stone
Every piece runs 2.5 below the foot into the ground so slopes never show a gap. Placement scales the length to each old
box (ForgeLava.lakeKerb). Orientation: Blender (x, y, z) -> Roblox (-x, z, y).

blender.exe -b --factory-startup --python art/forge_lake_kerb.py -- [--nobake] [--norender]
"""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Vector

ART = r"E:\Roblox Games\anime-fighter\art"
OUT = ART + r"\out\forge_lake_kerb"
sys.path.insert(0, ART)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
DO_BAKE = "--nobake" not in argv
DO_RENDER = "--norender" not in argv

import forge_terrace_kit as tk  # noqa: E402

D = 2.6
FOOT = -2.5
H = 3.2
COPE = 0.75
tk.D = D
BLOCK, MORTAR = tk.BLOCK, tk.MORTAR
mat, box, block, Mesh = tk.mat, tk.box, tk.block, tk.Mesh


def core(M, L, top, mortar):
    """Rock core and foot, with an ember mortar bed just behind the block faces on both sides."""
    M.add(box(-L / 2 - 0.1, L / 2 + 0.1, -D / 2 - 0.15, D / 2 + 0.15, FOOT, 0.25), mat("rock", BLOCK[2]))
    M.add(box(-L / 2 + 0.02, L / 2 - 0.02, -D / 2 + 0.3, D / 2 - 0.3, 0.25, top), mat("rock", BLOCK[2]))
    M.add(box(-L / 2 + 0.13, L / 2 - 0.13, -D / 2 + 0.22, -D / 2 + 0.3, 0.27, top - 0.03), mat("glow", mortar))
    M.add(box(-L / 2 + 0.13, L / 2 - 0.13, D / 2 - 0.3, D / 2 - 0.22, 0.27, top - 0.03), mat("glow", mortar))


def course(M, rng, L, z0, z1, bw, gap=0.15, through=True, prouds=(0.0, 0.0, 0.05, 0.1, -0.05)):
    x = -L / 2 - rng.uniform(0.0, 0.5)
    n = 0
    while x < L / 2 - 0.05:
        x1 = min(x + rng.uniform(*bw), L / 2 + 0.02)
        if L / 2 - x1 < 0.8:
            x1 = L / 2 + 0.02
        xa = max(x, -L / 2 - 0.02)
        if x1 - xa > 0.5:
            pr = rng.choice(prouds)
            depth = D + pr + rng.uniform(-0.04, 0.1) if through else rng.uniform(1.0, 1.2)
            M.add(block(rng, xa + gap / 2, x1 - gap / 2, z0 + gap / 2, z1 - gap / 2, depth, pr),
                  mat("rock", BLOCK[rng.randrange(len(BLOCK))]))
            n += 1
        x = x1
    return n


def coping(M, rng, L, z0, bw, slip=None):
    """Coping slabs a little wider than the wall; slip=(index, drop, tilt) lets one slab sag."""
    x = -L / 2 - rng.uniform(0.0, 0.3)
    k = 0
    while x < L / 2 - 0.05:
        x1 = min(x + rng.uniform(*bw), L / 2 + 0.02)
        if L / 2 - x1 < 1.0:
            x1 = L / 2 + 0.02
        xa = max(x, -L / 2 - 0.02)
        dz = 0.0
        if slip and slip[0] == k:
            dz = -slip[1]
        z = z0 + dz
        t = block(rng, xa + 0.07, x1 - 0.07, z + 0.05, z + COPE + rng.uniform(-0.06, 0.06), D + 0.4 + rng.uniform(0, 0.12),
                  0.2, chip=0.1)
        if slip and slip[0] == k:
            for v in t.verts:
                v.co.z += (v.co.x - (xa + x1) / 2) * slip[2]
        M.add(t, mat("rock", BLOCK[(k * 3 + 1) % len(BLOCK)]))
        x = x1
        k += 1


def kerb_a():
    rng = random.Random(501)
    L = 6.8
    M = Mesh()
    core(M, L, H - COPE + 0.1, MORTAR[0])
    course(M, rng, L, 0.0, 1.35, (1.6, 2.6))
    course(M, rng, L, 1.35, H - COPE, (1.2, 2.2))
    coping(M, rng, L, H - COPE, (2.0, 3.0))
    return M.finish("KerbA")


def kerb_b():
    rng = random.Random(502)
    L = 8.4
    M = Mesh()
    core(M, L, H - COPE + 0.1, MORTAR[1])
    course(M, rng, L, 0.0, 1.6, (2.6, 3.8), prouds=(0.0, 0.08, 0.14))
    course(M, rng, L, 1.6, H - COPE, (0.9, 1.6), gap=0.13)
    coping(M, rng, L, H - COPE, (2.8, 4.2))
    return M.finish("KerbB")


def kerb_c():
    rng = random.Random(503)
    L = 8.4
    M = Mesh()
    core(M, L, H - COPE + 0.1, MORTAR[0])
    course(M, rng, L, 0.0, 1.25, (1.8, 2.8))
    # a split block: two halves with a wide glowing crack between
    course(M, rng, L, 1.25, H - COPE, (1.0, 2.0), gap=0.2)
    coping(M, rng, L, H - COPE, (2.2, 3.2), slip=(1, 0.18, 0.06))
    # rubble fallen at the plaza foot
    for k in range(4):
        x = rng.uniform(-L / 2 + 0.8, L / 2 - 0.8)
        s = rng.uniform(0.35, 0.6)
        pr = 0.25 + s * 0.6
        M.add(block(rng, x - s, x + s, -0.2, s * 1.2 - 0.2, pr + 0.12 + 0.05 * k, pr, chip=0.12),
              mat("rock", BLOCK[k % len(BLOCK)]))
    return M.finish("KerbC")


def kerb_post():
    rng = random.Random(504)
    M = Mesh()
    S = 3.6
    M.add(box(-S / 2 - 0.15, S / 2 + 0.15, -S / 2 - 0.15, S / 2 + 0.15, FOOT, 0.25), mat("rock", BLOCK[2]))
    z = 0.0
    for k, (h, w) in enumerate(((1.7, S), (1.4, S - 0.35), (1.1, S - 0.2))):
        old = tk.D
        tk.D = w
        M.add(block(rng, -w / 2, w / 2, z, z + h - 0.06, w, 0.0, chip=0.08), mat("rock", BLOCK[(k * 2) % len(BLOCK)]))
        tk.D = old
        z += h
    # pyramidal cap stone
    import bmesh
    t = bmesh.new()
    c = S / 2 + 0.05
    base = [t.verts.new((x, y, z)) for x, y in ((-c, -c), (c, -c), (c, c), (-c, c))]
    rim = [t.verts.new((x, y, z + 0.35)) for x, y in ((-c, -c), (c, -c), (c, c), (-c, c))]
    tip = t.verts.new((rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1), z + 0.95))
    t.faces.new(list(reversed(base)))
    for i in range(4):
        j = (i + 1) % 4
        t.faces.new([base[i], base[j], rim[j], rim[i]])
        t.faces.new([rim[i], rim[j], tip])
    M.add(t, mat("rock", BLOCK[3]))
    return M.finish("KerbPost")


def main():
    os.makedirs(OUT, exist_ok=True)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.scene.unit_settings.system = "NONE"
    objs = [kerb_a(), kerb_b(), kerb_c(), kerb_post()]
    import kit_check
    rep = {}
    for o in objs:
        kit_check.degenerate(o, fix=True)
        r = kit_check.report(o, grounded=False, alone=False)
        rep[o.name] = {k: r[k] for k in ("ok", "tris", "inside_out", "coplanar_pairs", "zero_area_faces")}
        if r["coplanar_pairs"]:
            print("COPLANAR", o.name, r["coplanar_top"])
    info = {}
    if DO_BAKE:
        import kit_bake
        kit_bake.FX["rock"] = (0.85, 0.07, (3.0, 4.0, 0.24))
        kit_bake.FX["glow"] = (0.35, 0.0, (1.2, 3.0, 0.35))
        for o in objs:
            info[o.name] = kit_bake.bake(o, OUT + "\\" + o.name + ".png", res=1024, ao_distance=0.9, bevel_radius=0.07)
    for o in bpy.data.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=OUT + r"\ForgeLakeKerb.fbx", use_selection=True, object_types={'MESH'},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS',
                             axis_forward='-Z', axis_up='Y', bake_space_transform=True, use_mesh_modifiers=True,
                             mesh_smooth_type='FACE', use_triangles=True, colors_type='NONE', add_leaf_bones=False,
                             bake_anim=False, path_mode='COPY', embed_textures=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + r"\forge_lake_kerb.blend")
    cen = {}
    for o in objs:
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        cen[o.name] = {"centre": [round(v, 4) for v in (lo + hi) / 2], "size": [round(v, 4) for v in hi - lo]}
    with open(OUT + r"\meta.json", "w") as f:
        json.dump({"checks": rep, "bake": info, "centres": cen}, f, indent=1)
    print("META", json.dumps(rep))
    if DO_RENDER:
        render(objs)


def render(objs):
    sc = bpy.context.scene
    # a curved run of kerb like the crater rim: A B C A with posts, seen from the plaza side
    R = 40.0
    run = [objs[0], objs[1], objs[2], objs[0], objs[1]]
    a = -0.4
    for k, src in enumerate(run):
        L = 6.8 if src.name == "KerbA" else 8.4
        da = L / R
        mid = a + da / 2
        o = src if src.users_collection and k < 3 else src.copy()
        if o is not src:
            sc.collection.objects.link(o)
        o.location = (math.sin(mid) * R, R - math.cos(mid) * R, 0)
        o.rotation_euler = (0, 0, mid)
        if k % 2 == 0:
            p = objs[3].copy() if k else objs[3]
            if k:
                sc.collection.objects.link(p)
            p.location = (math.sin(a) * R, R - math.cos(a) * R, 0)
            p.rotation_euler = (0, 0, a)
        a += da - 0.02
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0.0))
    g = bpy.context.object
    g.data.materials.append(mat("rock", "2A2426"))
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, R + 4, -1.2))
    lava = bpy.context.object
    lm = bpy.data.materials.new("lava")
    lm.use_nodes = True
    bsdf = next(n for n in lm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.25, 0.03, 1)
    bsdf.inputs["Emission Strength"].default_value = 3.0
    lava.data.materials.append(lm)
    world = bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.35, 0.3, 0.28, 1)
    bg.inputs["Strength"].default_value = 0.6
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(55), 0, math.radians(-25)))
    bpy.context.object.data.energy = 3.0
    bpy.context.object.data.color = (1.0, 0.88, 0.75)
    bpy.ops.object.light_add(type="POINT", location=(0, 6, 3))
    bpy.context.object.data.energy = 900
    bpy.context.object.data.color = (1.0, 0.45, 0.15)
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 32
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.view_settings.view_transform = "Standard"
    cam_d = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    def shot(fname, loc, target, lens=35):
        cam.location = loc
        cam_d.lens = lens
        cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = OUT + "\\" + fname
        bpy.ops.render.render(write_still=True)

    shot("sheet.png", (6, -20, 7), (6, 2, 1.5), 32)
    shot("close.png", (2, -6, 4.2), (6, 1, 1.8), 35)
    shot("lakeside.png", (8, 14, 6), (6, 1, 1.5), 32)


if __name__ == "__main__":
    main()
