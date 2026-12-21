"""Forge watchtower: a block-built gatehouse foot with an iron-strapped door, a tall ashlar shaft with long-and-short
quoins and framed glowing slit windows, and a crown of stepped corbels, a crenellated parapet and a hipped pavilion roof
over a brazier. Replaces the primitive FTower models (Slate box wall and shaft with painted course lines).

Objects (origin at the old model pivot: the foot of the wall at its centre; the door faces Blender -Y = Roblox -Z):
  TowerBase        foot, 14 tall, with the door (scaled in width only)
  TowerShaft       shaft from 14 to 70 (stretched in height per tower), TowerShaftMetal bronze bands,
  TowerWindows     window glow (Neon)
  TowerCrown       corbels, parapet, merlons, pavilion roof (scaled uniformly, set on the shaft top)
  TowerCrownMetal  roof hip ribs, finial, brazier bowl; TowerFire brazier fire (Neon)
Orientation: Blender (x, y, z) -> Roblox (-x, z, y).

blender.exe -b --factory-startup --python art/forge_tower.py -- [--nobake] [--norender]
"""
import json
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector

ART = r"E:\Roblox Games\anime-fighter\art"
OUT = ART + r"\out\forge_tower"
sys.path.insert(0, ART)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
DO_BAKE = "--nobake" not in argv
DO_RENDER = "--norender" not in argv

import forge_terrace_kit as tk  # noqa: E402
import forge_chimney as fc  # noqa: E402

BLOCK, MORTAR = tk.BLOCK, tk.MORTAR
mat, box, Mesh = tk.mat, tk.box, tk.Mesh
rough, rot = fc.rough, fc.rot
BRONZE = fc.BRONZE
GLOW = "FF8A30"

HB = 10.2
BASE_H = 14.0
SH = 9.15
Z1 = 70.0
COURSE = 3.5


def tower_base():
    rng = random.Random(701)
    M = Mesh()
    M.add(box(-HB - 1.0, HB + 1.0, -HB - 1.0, HB + 1.0, -3.2, 0.02), mat("rock", BLOCK[2]))
    M.add(box(-HB + 0.35, HB - 0.35, -HB + 0.35, HB - 0.35, 0.5, BASE_H + 0.4), mat("rock", "241E20"))
    for k in range(4):
        pl = HB + 0.6 if k % 2 == 0 else HB - 1.0
        x = -pl
        while x < pl - 0.1:
            x1 = min(x + rng.uniform(3.6, 5.2), pl)
            if pl - x1 < 1.6:
                x1 = pl
            t = rough(rng, x + 0.08, x1 - 0.08, -HB - 0.7, -HB + 0.9, 0.0, 1.8, 0.05, 0.12)
            for v in t.verts:
                if v.co.y < -HB + 0.2:
                    v.co.y += (v.co.z / 1.8) * 0.55
            M.add(rot(t, k), mat("rock", BLOCK[(k + 3) % len(BLOCK)]))
            x = x1
        lim = HB + 0.02 if k % 2 == 0 else HB - 1.2
        z = 1.8
        for ri, rh in enumerate((2.2, 2.0, 2.1, 1.9, 2.0, 2.0)):
            x = -lim + (rng.uniform(0.5, 1.4) if ri % 2 else -rng.uniform(0.0, 0.4))
            while x < lim - 0.05:
                x1 = min(x + rng.uniform(2.6, 4.2), lim)
                if lim - x1 < 1.2:
                    x1 = lim
                xa = max(x, -lim)
                spans = [(xa, x1)]
                if k == 0 and z < 6.4 and xa < 2.75 and x1 > -2.75:  # the door
                    spans = [(xa, min(x1, -2.75)), (max(xa, 2.75), x1)]
                for sa, sb in spans:
                    if sb - sa > 0.6:
                        pr = rng.choice((0.0, 0.0, 0.05, 0.1))
                        M.add(rot(rough(rng, sa + 0.07, sb - 0.07, -HB - pr, -HB + 1.1, z + 0.07, z + rh - 0.07, 0.05, 0.09), k),
                              mat("rock", BLOCK[rng.randrange(len(BLOCK))]))
                x = x1
            z += rh
    # a string course closing the foot
    for k in range(4):
        e = HB + 0.4 if k % 2 == 0 else HB - 1.32
        M.add(rot(rough(rng, -e, e, -HB - 0.4, -HB + 1.3, BASE_H, BASE_H + 0.6, 0.03, 0.1), k), mat("rock", BLOCK[2]))
    # door: jambs, a stepped lintel, a recessed plank door with bronze straps
    f = -HB - 0.6
    for x0, x1, z0, z1 in ((-3.0, -1.8, 1.8, 6.4), (1.8, 3.0, 1.8, 6.4), (-3.3, 3.3, 6.3, 7.4), (-2.2, 2.2, 7.3, 8.0)):
        M.add(rough(rng, x0, x1, f, -HB + 1.0, z0, z1, 0.04, 0.1), mat("rock", BLOCK[0]))
    M.add(box(-1.82, 1.82, -HB + 0.36, -HB + 0.6, 1.8, 6.32), mat("wood", "3A2618"))
    for zz in (2.6, 4.2, 5.6):
        M.add(box(-1.7, 1.7, -HB + 0.18, -HB + 0.36, zz, zz + 0.32), mat("metal", BRONZE[0]))
    M.add(rough(rng, -2.6, 2.6, -HB - 1.6, -HB + 0.2, 0.0, 1.8, 0.03, 0.1), mat("rock", BLOCK[1]))  # door step
    return M.finish("TowerBase")


WINDOWS = [(0, 35.0), (0, 52.0), (1, 43.5), (2, 35.0), (2, 52.0), (3, 43.5)]


def tower_shaft():
    rng = random.Random(702)
    M = Mesh()
    z0 = BASE_H + 0.6
    M.add(box(-SH + 0.35, SH - 0.35, -SH + 0.35, SH - 0.35, z0 - 0.1, Z1 + 0.1), mat("rock", "241E20"))
    z = z0
    n = 0
    while z < Z1 - 0.3:
        h = min(COURSE, Z1 - z)
        long_x = n % 2 == 0
        for cx in (-1, 1):
            for cy in (-1, 1):
                lx, ly = (3.6, 2.1) if long_x else (2.1, 3.6)
                x0, x1 = sorted((cx * SH, cx * (SH - lx)))
                y0, y1 = sorted((cy * SH, cy * (SH - ly)))
                M.add(rough(rng, x0 - cx * 0.14, x1 - cx * 0.14, y0 - cy * 0.14, y1 - cy * 0.14, z + 0.06, z + h - 0.06),
                      mat("rock", BLOCK[(n + cx + cy) % len(BLOCK)]))
        for k in range(4):
            wide = long_x if k % 2 == 0 else not long_x
            a0 = -SH + (3.6 if wide else 2.1) + 0.1
            a1 = SH - (3.6 if wide else 2.1) - 0.1
            cuts = [a0, a1]
            if rng.random() < 0.6:
                m = rng.uniform(a0 + 2.0, a1 - 2.0)
                cuts = [a0, m, a1]
            for s0, s1 in zip(cuts, cuts[1:]):
                M.add(rot(rough(rng, s0 + 0.05, s1 - 0.05, -SH + 0.02, -SH + 0.8, z + 0.1, z + h - 0.1, 0.06, 0.06), k),
                      mat("rock", BLOCK[rng.randrange(len(BLOCK))]))
        z += h
        n += 1
    # window frames, proud of the slabs
    for k, zc in WINDOWS:
        f = -SH - 0.55
        for x0, x1, za, zb in ((-1.6, -0.8, zc - 2.45, zc + 2.3), (0.8, 1.6, zc - 2.45, zc + 2.3),
                               (-1.9, 1.9, zc + 2.2, zc + 3.0), (-1.7, 1.7, zc - 2.75, zc - 2.25)):
            M.add(rot(rough(rng, x0, x1, f, -SH + 0.5, za, zb, 0.03, 0.08), k), mat("rock", BLOCK[0]))
    return M.finish("TowerShaft")


def shaft_metal():
    M = Mesh()
    for zb in (30.7, 48.5):
        for k in range(4):
            e = SH + 0.3 if k % 2 == 0 else SH - 0.42
            M.add(rot(box(-e, e, -SH - 0.3, -SH + 0.4, zb - 0.45, zb + 0.45), k), mat("metal", BRONZE[0]))
    for k, zc in WINDOWS:  # one bar down each slit
        M.add(rot(box(-0.12, 0.12, -SH - 0.5, -SH - 0.3, zc - 2.25, zc + 2.2), k), mat("metal", BRONZE[1]))
    return M.finish("TowerShaftMetal")


def windows():
    M = Mesh()
    for k, zc in WINDOWS:
        M.add(rot(box(-0.8, 0.8, -SH - 0.25, -SH - 0.1, zc - 2.25, zc + 2.2), k), mat("emit", GLOW))
    return M.finish("TowerWindows")


def crown():
    rng = random.Random(703)
    M = Mesh()
    z = Z1
    for out, hh in ((0.5, 0.9), (1.1, 0.9)):
        for k in range(4):
            e = SH + out if k % 2 == 0 else SH - 1.42
            M.add(rot(rough(rng, -e, e, -SH - out, -SH + 1.4, z, z + hh, 0.04, 0.1), k), mat("rock", BLOCK[(k + 1) % len(BLOCK)]))
        z += hh
    P = SH + 1.1
    M.add(box(-P + 0.6, P - 0.6, -P + 0.6, P - 0.6, z - 0.2, z + 0.3), mat("rock", BLOCK[2]))  # roof deck
    # parapet wall and merlons
    for k in range(4):
        e = P if k % 2 == 0 else P - 1.12
        M.add(rot(rough(rng, -e, e, -P, -P + 1.1, z, z + 1.5, 0.04, 0.1), k), mat("rock", BLOCK[3]))
        span = P * 2 - 1.2
        for i in range(5):
            cx = -P + 0.6 + span * (i + 0.5) / 5
            w = 0.9
            if k % 2 == 1 and abs(cx) > P - 1.3:
                continue
            M.add(rot(rough(rng, cx - w, cx + w, -P - 0.02, -P + 1.08, z + 1.5, z + 3.4, 0.05, 0.1), k), mat("rock", BLOCK[rng.randrange(5)]))
    zd = z + 0.3
    # pavilion: four posts and a hipped pyramid roof with a deep eave
    for cx in (-4.2, 4.2):
        for cy in (-4.2, 4.2):
            M.add(rough(rng, cx - 0.6, cx + 0.6, cy - 0.6, cy + 0.6, zd, zd + 4.6, 0.03, 0.1), mat("rock", BLOCK[1]))
    t = bmesh.new()
    E = 6.6
    zr = zd + 4.6
    bot = [t.verts.new((x, y, zr)) for x, y in ((-E, -E), (E, -E), (E, E), (-E, E))]
    rim = [t.verts.new((x, y, zr + 0.5)) for x, y in ((-E, -E), (E, -E), (E, E), (-E, E))]
    apex = t.verts.new((0, 0, zr + 5.6))
    t.faces.new(list(reversed(bot)))
    for i in range(4):
        j = (i + 1) % 4
        t.faces.new([bot[i], bot[j], rim[j], rim[i]])
        t.faces.new([rim[i], rim[j], apex])
    M.add(t, mat("rock", "2E2729"))
    ob = M.finish("TowerCrown")
    return ob, zr


def crown_metal(zr):
    M = Mesh()
    E = 6.6
    for i, (x, y) in enumerate(((-E, -E), (E, -E), (E, E), (-E, E))):
        t = bmesh.new()
        a = Vector((x * 0.97, y * 0.97, zr + 0.5 + 5.1 * 0.03))
        b = Vector((0, 0, zr + 5.6))
        d = (b - a)
        side = Vector((-d.y, d.x, 0)).normalized() * 0.22
        up = d.cross(side).normalized() * 0.12
        q = [a - side, a + side, b + side, b - side]
        fr = [t.verts.new(p + up) for p in q]
        bk = [t.verts.new(p - up * 0.2) for p in q]
        t.faces.new(fr)
        t.faces.new(list(reversed(bk)))
        for k in range(4):
            j = (k + 1) % 4
            t.faces.new([fr[j], fr[k], bk[k], bk[j]])
        M.add(t, mat("metal", BRONZE[0]))
    M.add(box(-0.3, 0.3, -0.3, 0.3, zr + 5.4, zr + 7.0), mat("metal", BRONZE[1]))  # finial
    M.add(box(-0.7, 0.7, -0.7, 0.7, zr + 6.6, zr + 6.9), mat("metal", BRONZE[1]))
    zd = Z1 + 1.8 + 0.3
    M.add(box(-1.5, 1.5, -1.5, 1.5, zd, zd + 0.5), mat("metal", BRONZE[0]))  # brazier foot
    for k in range(4):
        M.add(fc.rot(box(-1.6, 1.6, -1.6, -1.3, zd + 0.5, zd + 1.7), k) if k % 2 == 0 else
              fc.rot(box(-1.28, 1.28, -1.6, -1.3, zd + 0.5, zd + 1.7), k), mat("metal", BRONZE[0]))
    return M.finish("TowerCrownMetal")


def fire():
    M = Mesh()
    zd = Z1 + 1.8 + 0.3
    M.add(box(-1.28, 1.28, -1.28, 1.28, zd + 0.5, zd + 1.5), mat("emit", GLOW))
    t = bmesh.new()
    base = [t.verts.new((x, y, zd + 1.5)) for x, y in ((-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0))]
    tip = t.verts.new((0.1, -0.1, zd + 3.4))
    t.faces.new(list(reversed(base)))
    for i in range(4):
        t.faces.new([base[i], base[(i + 1) % 4], tip])
    M.add(t, mat("emit", GLOW))
    return M.finish("TowerFire")


def main():
    os.makedirs(OUT, exist_ok=True)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.scene.unit_settings.system = "NONE"
    b = tower_base()
    s = tower_shaft()
    sm = shaft_metal()
    w = windows()
    c, zr = crown()
    cm = crown_metal(zr)
    f = fire()
    objs = [b, s, sm, w, c, cm, f]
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
        for o in (b, s, c):
            info[o.name] = kit_bake.bake(o, OUT + "\\" + o.name + ".png", res=1024, ao_distance=1.2, bevel_radius=0.08)
    for o in bpy.data.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=OUT + r"\ForgeTower.fbx", use_selection=True, object_types={'MESH'},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS',
                             axis_forward='-Z', axis_up='Y', bake_space_transform=True, use_mesh_modifiers=True,
                             mesh_smooth_type='FACE', use_triangles=True, colors_type='NONE', add_leaf_bones=False,
                             bake_anim=False, path_mode='COPY', embed_textures=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + r"\forge_tower.blend")
    cen = {}
    for o in objs:
        pts = [o.matrix_world @ Vector(cc) for cc in o.bound_box]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        cen[o.name] = {"centre": [round(v, 4) for v in (lo + hi) / 2], "size": [round(v, 4) for v in hi - lo]}
    with open(OUT + r"\meta.json", "w") as fh:
        json.dump({"checks": rep, "bake": info, "centres": cen, "top": zr + 7.0}, fh, indent=1)
    print("META", json.dumps(rep))
    if DO_RENDER:
        render(objs)


def render(objs):
    sc = bpy.context.scene
    for o in objs:
        if o.name in ("TowerWindows", "TowerFire"):
            m = o.data.materials[0]
            bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            bsdf.inputs["Emission Color"].default_value = (1.0, 0.35, 0.06, 1)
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
    sc.view_settings.view_transform = "Standard"
    cam_d = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    def shot(fname, loc, target, lens=35, res=(1600, 900)):
        sc.render.resolution_x, sc.render.resolution_y = res
        cam.location = loc
        cam_d.lens = lens
        cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = OUT + "\\" + fname
        bpy.ops.render.render(write_still=True)

    shot("sheet.png", (55, -95, 40), (0, 0, 42), 30, (1000, 1400))
    shot("base.png", (16, -32, 10), (0, 0, 6))
    shot("crown.png", (22, -30, 88), (0, 0, 76))


if __name__ == "__main__":
    main()
