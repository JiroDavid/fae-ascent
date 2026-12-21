"""Forge foundry chimney: a dwarven furnace house with a tall ashlar stack, to replace the primitive FChimney landmarks
(a Slate box base, a 96-stud Slate column, metal rings and bars). All five chimneys share one shape at different sizes
(width / height 0.2), so the mesh is modelled at the largest one (22.8 x 110) and scaled uniformly per chimney.

Objects (origin at the old model pivot: the floor top at the stack centre; the furnace faces Blender -Y = Roblox -Z):
  ChimneyBase   furnace house: battered plinth, block walls with ember seams, a framed furnace mouth, coping trim
  ChimneyStack  plinth, tapering ashlar shaft with long-and-short corner quoins, string courses, corbelled crown
  ChimneyMetal  bronze bands, a chevron frieze on the front face, flue collar
  ChimneyMouth  furnace mouth glow, ChimneyFlue flue throat glow (Neon in Roblox, untextured)
Placement scales the house in width only (its height and furnace stay) and the stack in width and height above the
plinth, so the base pieces and the stack pieces are separate objects.
Orientation: Blender (x, y, z) -> Roblox (-x, z, y).

blender.exe -b --factory-startup --python art/forge_chimney.py -- [--nobake] [--norender]
"""
import json
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
OUT = ART + r"\out\forge_chimney"
sys.path.insert(0, ART)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
DO_BAKE = "--nobake" not in argv
DO_RENDER = "--norender" not in argv

import forge_terrace_kit as tk  # noqa: E402

BLOCK, MORTAR = tk.BLOCK, tk.MORTAR
mat, box, Mesh = tk.mat, tk.box, tk.Mesh
BRONZE = ["7A5232", "8A5E38"]
GLOW = "FF7A2A"

HB = 10.2          # half width of the furnace house walls
WALL_H = 8.0
S0, S1 = 6.35, 5.75  # half width of the shaft at its foot and at its top
Z0, Z1 = 11.2, 103.0
COURSE = 3.2


def rough(rng, x0, x1, y0, y1, z0, z1, jit=0.05, bev=0.07):
    t = box(x0, x1, y0, y1, z0, z1)
    for v in t.verts:
        v.co += Vector((rng.uniform(-jit, jit), rng.uniform(-jit, jit), rng.uniform(-jit, jit) * 0.5))
    bmesh.ops.bevel(t, geom=list(t.edges), offset=bev, segments=1, affect="EDGES", clamp_overlap=True)
    return t


def rot(t, k):
    bmesh.ops.transform(t, matrix=Matrix.Rotation(k * math.pi / 2, 4, "Z"), verts=list(t.verts))
    return t


def base():
    rng = random.Random(601)
    M = Mesh()
    # floor plinth running into the ground, battered skirt, core, ember mortar bed
    M.add(box(-HB - 1.1, HB + 1.1, -HB - 1.3, HB + 1.3, -3.0, 0.02), mat("rock", BLOCK[2]))
    M.add(box(-HB + 0.35, HB - 0.35, -HB + 0.35, HB - 0.35, 0.5, WALL_H), mat("rock", BLOCK[2]))
    for k in range(4):
        M.add(rot(box(-HB + 0.45, HB - 0.45, -HB + 0.27, -HB + 0.35, 1.7, WALL_H - 0.3), k), mat("glow", MORTAR[0]))
    tk.D = HB * 2
    for k in range(4):
        # a battered course of long sloping plinth stones
        # even sides run to the corners, odd sides stop inside them so no two stones share a face
        pl = HB + 0.6 if k % 2 == 0 else HB - 1.0
        x = -pl
        while x < pl - 0.1:
            x1 = min(x + rng.uniform(3.6, 5.2), pl)
            if pl - x1 < 1.6:
                x1 = pl
            t = rough(rng, x + 0.08, x1 - 0.08, -HB - 0.7, -HB + 0.9, 0.0, 1.7, 0.05, 0.12)
            for v in t.verts:  # lean the face back toward the top
                if v.co.y < -HB + 0.2:
                    v.co.y += (v.co.z / 1.7) * 0.55
            M.add(rot(t, k), mat("rock", BLOCK[(k + 3) % len(BLOCK)]))
            x = x1
        z = 1.7
        lim = HB + 0.02 if k % 2 == 0 else HB - 1.35
        for ri, rh in enumerate((2.2, 2.0, 2.1)):
            x = -lim + (rng.uniform(0.4, 1.2) if ri % 2 else -rng.uniform(0.0, 0.4))
            while x < lim - 0.05:
                x1 = min(x + rng.uniform(2.8, 4.2), lim)
                if lim - x1 < 1.2:
                    x1 = lim
                xa = max(x, -lim)
                # the furnace mouth on the front leaves a hole in the coursing
                spans = [(xa, x1)]
                if k == 0 and z < 5.0 and xa < 2.45 and x1 > -2.45:
                    spans = [(xa, min(x1, -2.45)), (max(xa, 2.45), x1)]
                for sa, sb in spans:
                    if sb - sa > 0.6:
                        t = tk.block(rng, sa + 0.08, sb - 0.08, z + 0.08, z + rh - 0.08, rng.uniform(1.0, 1.3),
                                     rng.choice((0.0, 0.0, 0.06, 0.12)))
                        M.add(rot(t, k), mat("rock", BLOCK[rng.randrange(len(BLOCK))]))
                x = x1
            z += rh
    # furnace frame: jambs, lintel and sill, proud of the wall
    f = -HB - 0.55
    for x0, x1, z0, z1 in ((-2.6, -1.5, 1.7, 5.1), (1.5, 2.6, 1.7, 5.1), (-2.9, 2.9, 5.0, 6.2), (-2.2, 2.2, 1.55, 1.95)):
        M.add(rough(rng, x0, x1, f, -HB + 1.0, z0, z1, 0.04, 0.09), mat("rock", BLOCK[0]))
    M.add(box(-1.55, 1.55, -HB + 0.36, -HB + 1.0, 1.9, 5.0), mat("rock", "1E1A1B"))  # furnace throat back
    for x in (-2.0, 2.0):  # furnace door hinges
        M.add(box(x - 0.18, x + 0.18, -HB - 0.95, -HB - 0.5, 2.1, 4.7), mat("metal", BRONZE[0]))
    # coping trim
    tk.D = HB * 2 + 0.9
    for k in range(4):
        cl = HB + 0.45 if k % 2 == 0 else HB - 2.2
        x = -cl
        while x < cl - 0.1:
            x1 = min(x + rng.uniform(3.6, 5.0), cl)
            if cl - x1 < 1.4:
                x1 = cl
            M.add(rot(rough(rng, x + 0.06, x1 - 0.06, -HB - 0.45, -HB + 2.15, WALL_H, WALL_H + 0.8, 0.04, 0.1), k),
                  mat("rock", BLOCK[(k * 2 + 1) % len(BLOCK)]))
            x = x1
    M.add(box(-HB + 2.0, HB - 2.0, -HB + 2.0, HB - 2.0, WALL_H, WALL_H + 0.6), mat("rock", BLOCK[2]))
    return M.finish("ChimneyBase")


def half(z):
    return S0 + (S1 - S0) * (z - Z0) / (Z1 - Z0)


def stack():
    rng = random.Random(602)
    M = Mesh()
    # plinth
    M.add(rough(rng, -6.85, 6.85, -6.85, 6.85, WALL_H + 0.5, Z0, 0.04, 0.12), mat("rock", BLOCK[1]))
    # dark core (shows in the joints), built square and tapered with everything else below
    M.add(box(-S0 + 0.35, S0 - 0.35, -S0 + 0.35, S0 - 0.35, Z0 - 0.1, Z1 + 0.5), mat("rock", "241E20"))
    z = Z0
    n = 0
    while z < Z1 - 0.5:
        h = min(COURSE, Z1 - z)
        long_x = n % 2 == 0
        for cx in (-1, 1):
            for cy in (-1, 1):
                # long-and-short quoins, alternating direction every course
                lx, ly = (3.4, 2.0) if long_x else (2.0, 3.4)
                x0, x1 = sorted((cx * S0, cx * (S0 - lx)))
                y0, y1 = sorted((cy * S0, cy * (S0 - ly)))
                M.add(rough(rng, x0 - cx * 0.12, x1 - cx * 0.12, y0 - cy * 0.12, y1 - cy * 0.12, z + 0.06, z + h - 0.06),
                      mat("rock", BLOCK[(n + cx + cy) % len(BLOCK)]))
        # an ashlar slab on each face between the quoins (two in some courses), set 0.12 behind the quoin faces
        for k in range(4):
            a0 = -S0 + (3.4 if (long_x if k % 2 == 0 else not long_x) else 2.0) + 0.1
            a1 = S0 - (3.4 if (long_x if k % 2 == 0 else not long_x) else 2.0) - 0.1
            cuts = [a0, a1]
            if rng.random() < 0.5:
                m = rng.uniform(a0 + 1.6, a1 - 1.6)
                cuts = [a0, m, a1]
            for s0, s1 in zip(cuts, cuts[1:]):
                t = rough(rng, s0 + 0.05, s1 - 0.05, -S0 + 0.02, -S0 + 0.8, z + 0.1, z + h - 0.1, 0.06, 0.06)
                M.add(rot(t, k), mat("rock", BLOCK[rng.randrange(len(BLOCK))]))
        # string courses
        if n in (8, 20):
            for k in range(4):
                e = S0 + 0.3 if k % 2 == 0 else S0 - 0.92
                M.add(rot(rough(rng, -e, e, -S0 - 0.35, -S0 + 0.9, z + h - 0.55, z + h + 0.05, 0.03, 0.08), k),
                      mat("rock", BLOCK[2]))
        z += h
        n += 1
    # corbelled crown: two stepped rings, cap and a raised flue
    zc = Z1
    for out, hh in ((0.45, 0.9), (0.95, 0.9)):
        for k in range(4):
            e = S1 + out if k % 2 == 0 else S1 - 1.22
            M.add(rot(rough(rng, -e, e, -S1 - out, -S1 + 1.2, zc, zc + hh, 0.04, 0.1), k),
                  mat("rock", BLOCK[(k + 1) % len(BLOCK)]))
        zc += hh
    M.add(rough(rng, -S1 - 1.15, S1 + 1.15, -S1 - 1.15, S1 + 1.15, zc, zc + 0.9, 0.03, 0.12), mat("rock", BLOCK[3]))
    zc += 0.9
    # flue box with an open throat (glow sits inside)
    for k in range(4):
        e = 3.2 if k % 2 == 0 else 2.18
        M.add(rot(rough(rng, -e, e, -3.2, -2.2, zc, zc + 2.2, 0.03, 0.08), k), mat("rock", BLOCK[0]))
    ob = M.finish("ChimneyStack")
    for v in ob.data.vertices:  # taper the shaft
        if Z0 - 0.2 < v.co.z < Z1 + 0.6:
            f = half(min(max(v.co.z, Z0), Z1)) / S0
            v.co.x *= f
            v.co.y *= f
    return ob, zc


def metal(zc):
    rng = random.Random(603)
    M = Mesh()
    for zb in (39.5, 83.6):
        hw = half(zb) + 0.18
        for k in range(4):
            e = hw + 0.18 if k % 2 == 0 else hw - 0.42
            M.add(rot(box(-e, e, -hw - 0.18, -hw + 0.4, zb - 0.45, zb + 0.45), k), mat("metal", BRONZE[0]))
    # chevron frieze on the front face, four rows of zigzag bars
    for row in range(4):
        zb = 50.0 + row * 7.0
        hw = half(zb)
        y = -hw - 0.1
        pts = []
        n = 6
        for i in range(n + 1):
            x = -hw + 2.2 + (2 * hw - 4.4) * i / n
            pts.append((x, zb + (0.9 if i % 2 else -0.9)))
        for (xa, za), (xb, zb2) in zip(pts, pts[1:]):
            t = bmesh.new()
            d = Vector((xb - xa, 0, zb2 - za))
            nrm = Vector((-d.z, 0, d.x)).normalized() * 0.22
            a, b = Vector((xa, y, za)), Vector((xb, y, zb2))
            q = [a - nrm, b - nrm, b + nrm, a + nrm]
            fr = [t.verts.new(p) for p in q]
            bk = [t.verts.new(p + Vector((0, 0.45, 0))) for p in q]
            t.faces.new(fr)
            t.faces.new(list(reversed(bk)))
            for i in range(4):
                j = (i + 1) % 4
                t.faces.new([fr[j], fr[i], bk[i], bk[j]])
            M.add(t, mat("metal", BRONZE[1]))
    # flue collar
    for k in range(4):
        e = 3.45 if k % 2 == 0 else 2.0
        M.add(rot(box(-e, e, -3.45, -2.02, zc + 2.2, zc + 2.65), k), mat("metal", BRONZE[0]))
    return M.finish("ChimneyMetal")


def glow(zc):
    """Two glow objects: the furnace mouth scales with the house, the flue throat with the stack."""
    M = Mesh()
    M.add(box(-1.5, 1.5, -HB + 0.15, -HB + 0.3, 1.95, 4.95), mat("emit", GLOW))
    mouth = M.finish("ChimneyMouth")
    F = Mesh()
    F.add(box(-2.15, 2.15, -2.15, 2.15, zc + 0.2, zc + 1.6), mat("emit", GLOW))
    return mouth, F.finish("ChimneyFlue")


def main():
    os.makedirs(OUT, exist_ok=True)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.scene.unit_settings.system = "NONE"
    b = base()
    s, zc = stack()
    m = metal(zc)
    g, fl = glow(zc)
    objs = [b, s, m, g, fl]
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
        for o in (b, s, m):
            info[o.name] = kit_bake.bake(o, OUT + "\\" + o.name + ".png", res=1024, ao_distance=1.2, bevel_radius=0.08)
    for o in bpy.data.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=OUT + r"\ForgeChimney.fbx", use_selection=True, object_types={'MESH'},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS',
                             axis_forward='-Z', axis_up='Y', bake_space_transform=True, use_mesh_modifiers=True,
                             mesh_smooth_type='FACE', use_triangles=True, colors_type='NONE', add_leaf_bones=False,
                             bake_anim=False, path_mode='COPY', embed_textures=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + r"\forge_chimney.blend")
    cen = {}
    for o in objs:
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        cen[o.name] = {"centre": [round(v, 4) for v in (lo + hi) / 2], "size": [round(v, 4) for v in hi - lo]}
    with open(OUT + r"\meta.json", "w") as f:
        json.dump({"checks": rep, "bake": info, "centres": cen, "top": zc + 2.65}, f, indent=1)
    print("META", json.dumps(rep))
    if DO_RENDER:
        render(objs)


def render(objs):
    sc = bpy.context.scene
    for o in objs:
        if o.name in ("ChimneyMouth", "ChimneyFlue"):
            m = o.data.materials[0]
            bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            bsdf.inputs["Emission Color"].default_value = (1.0, 0.3, 0.05, 1)
            bsdf.inputs["Emission Strength"].default_value = 4.0
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0))
    bpy.context.object.data.materials.append(mat("rock", "2A2426"))
    world = bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.45, 0.36, 0.32, 1)
    bg.inputs["Strength"].default_value = 0.7
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(50), 0, math.radians(-30)))
    bpy.context.object.data.energy = 3.2
    bpy.context.object.data.color = (1.0, 0.88, 0.75)
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 32
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 1000, 1400
    sc.view_settings.view_transform = "Standard"
    cam_d = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    def shot(fname, loc, target, lens=35, res=(1000, 1400)):
        sc.render.resolution_x, sc.render.resolution_y = res
        cam.location = loc
        cam_d.lens = lens
        cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = OUT + "\\" + fname
        bpy.ops.render.render(write_still=True)

    shot("sheet.png", (60, -110, 40), (0, 0, 52), 30)
    shot("base.png", (14, -30, 9), (0, 0, 5), 35, (1600, 900))
    shot("crown.png", (18, -26, 112), (0, 0, 100), 35, (1600, 900))


if __name__ == "__main__":
    main()
