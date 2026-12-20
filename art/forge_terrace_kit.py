"""Forge terrace wall facings: stacked basalt blocks with recessed ember-lit mortar seams, to replace the vertically
stretched StoneDark slab of the FWall retaining walls (ForgeVibe.Walls), whose ashlar turned into tall plain smears.

Pieces (pivot at the bottom centre, front face toward Blender -Y on the plane y = -D/2, back flat, D = 3.4):
  TerraceFaceA  10.4 wide x 6 tall: regular courses of hewn blocks, staggered joints
  TerraceFaceB  10.4 x 6: mixed bond, a deep plinth course, big and small blocks, a few proud and sunk stones
  TerraceFaceC  10.4 x 12: cyclopean, tall skewed blocks with slanted joints, wedge stones filling the gaps
Placement stacks them to the wall height (ForgeTerrace.luau). Orientation: Blender (x, y, z) -> Roblox (-x, z, y).

blender.exe -b --factory-startup --python art/forge_terrace_kit.py -- [--nobake] [--norender]
"""
import json
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector, noise

ART = r"E:\Roblox Games\anime-fighter\art"
OUT = ART + r"\out\forge_terrace"
sys.path.insert(0, ART)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
DO_BAKE = "--nobake" not in argv
DO_RENDER = "--norender" not in argv

W, D = 10.4, 3.4
BLOCK = ["3A3335", "433A3A", "322C2E", "4A403E", "3E3634"]
MORTAR = ["6A2812", "7C3214"]


def srgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def lin(c):
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)


MATS = {}


def mat(kind, h):
    key = "%s_%s" % (kind, h)
    if key not in MATS:
        m = bpy.data.materials.new(key)
        m.use_nodes = True
        n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        n.inputs["Base Color"].default_value = (*lin(srgb(h)), 1)
        n.inputs["Roughness"].default_value = 0.92
        MATS[key] = m
    return MATS[key]


class Mesh:
    def __init__(self):
        self.bm = bmesh.new()
        self.mats = []

    def mi(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def add(self, t, m):
        """Merge bmesh t into this mesh with material m."""
        idx = self.mi(m)
        vm = {v: self.bm.verts.new(v.co) for v in t.verts}
        for f in t.faces:
            try:
                nf = self.bm.faces.new([vm[v] for v in f.verts])
                nf.material_index = idx
            except ValueError:
                pass
        t.free()

    def finish(self, name):
        bm = self.bm
        bmesh.ops.triangulate(bm, faces=bm.faces, quad_method="BEAUTY", ngon_method="BEAUTY")
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob


def block(rng, x0, x1, z0, z1, depth, proud=0.0, skew=(0.0, 0.0), chip=0.06):
    """A hewn block: front face corners (x0..x1 at the bottom, shifted by skew at the top), depth behind the front
    plane, roughened face, broken corners, bevelled."""
    t = bmesh.new()
    bmesh.ops.create_cube(t, size=1.0)
    bmesh.ops.subdivide_edges(t, edges=list(t.edges), cuts=1, use_grid_fill=True)
    off = Vector((rng.uniform(0, 60), rng.uniform(0, 60), rng.uniform(0, 60)))
    y_front = -D / 2 - proud
    bulge = rng.uniform(0.03, 0.1)
    for v in t.verts:
        u, w, h = v.co.x + 0.5, v.co.y + 0.5, v.co.z + 0.5     # 0..1
        xl = x0 + skew[0] * h
        xr = x1 + skew[1] * h
        x = xl + (xr - xl) * u
        z = z0 + (z1 - z0) * h
        y = y_front + depth * w
        p = Vector((x, y, z))
        if w < 0.01:   # front face: pillowed and pitted
            edge = min(u, 1 - u, h, 1 - h) * 2
            p.y -= bulge * min(1.0, edge * 2.2)
            p.y += noise.noise(p * 0.9 + off) * 0.1 + noise.noise(p * 2.6 + off) * 0.05
            p.z += noise.noise(p * 1.7 + off) * 0.04
        p += Vector((rng.uniform(-chip, chip), 0, rng.uniform(-chip, chip))) * 0.5
        corner = (u < 0.01 or u > 0.99) and (h < 0.01 or h > 0.99) and w < 0.01
        if corner and rng.random() < 0.5:
            p.y += rng.uniform(0.1, 0.28)
            p.x += (0.5 - u) * rng.uniform(0.05, 0.2)
            p.z += (0.5 - h) * rng.uniform(0.05, 0.2)
        v.co = p
    bmesh.ops.bevel(t, geom=list(t.edges), offset=0.07, segments=1, affect="EDGES", clamp_overlap=True)
    return t


def box(x0, x1, y0, y1, z0, z1):
    t = bmesh.new()
    bmesh.ops.create_cube(t, size=1.0)
    for v in t.verts:
        v.co = Vector((x0 + (v.co.x + 0.5) * (x1 - x0), y0 + (v.co.y + 0.5) * (y1 - y0), z0 + (v.co.z + 0.5) * (z1 - z0)))
    return t


def core(M, H, mortar):
    """Rock core behind the blocks, and a thin ember mortar bed on its front, 0.22 behind the block faces."""
    M.add(box(-W / 2, W / 2, -D / 2 + 0.3, D / 2, 0, H), mat("rock", BLOCK[2]))
    M.add(box(-W / 2 + 0.03, W / 2 - 0.03, -D / 2 + 0.22, -D / 2 + 0.3, 0.03, H - 0.03), mat("glow", mortar))


def courses(M, rng, H, rows, bw, gap=0.16, z_start=0.0, prouds=0.12):
    z = z_start
    blocks = 0
    for ri, rh in enumerate(rows):
        x = -W / 2 + (rng.uniform(0.3, 1.2) if ri % 2 else 0) - (0 if ri % 2 else rng.uniform(0.0, 0.6))
        while x < W / 2 - 0.05:
            w = rng.uniform(*bw)
            x1 = min(x + w, W / 2 + 0.02)
            if W / 2 - x1 < 0.9:
                x1 = W / 2 + 0.02
            xa = max(x, -W / 2 - 0.02)
            if x1 - xa > 0.5:
                pr = rng.choice((0.0, 0.0, 0.05, prouds, -0.06))
                M.add(block(rng, xa + gap / 2, x1 - gap / 2, z + gap / 2, z + rh - gap / 2, rng.uniform(1.0, 1.4), pr),
                      mat("rock", BLOCK[rng.randrange(len(BLOCK))]))
                blocks += 1
            x = x1
        z += rh
    return blocks


def face_a():
    rng = random.Random(101)
    M = Mesh()
    core(M, 6.0, MORTAR[0])
    rows = [1.6, 1.4, 1.5, 1.5]
    courses(M, rng, 6.0, rows, (2.0, 3.0))
    return M.finish("TerraceFaceA")


def face_b():
    rng = random.Random(202)
    M = Mesh()
    core(M, 6.0, MORTAR[1])
    # deep plinth course of long stones, then mixed small and large with a few proud ones
    courses(M, rng, 6.0, [1.9], (2.8, 4.2), prouds=0.2)
    courses(M, rng, 6.0, [1.0, 1.0], (0.9, 1.8), z_start=1.9, gap=0.14)
    courses(M, rng, 6.0, [2.1], (1.8, 3.4), z_start=3.9, prouds=0.18)
    return M.finish("TerraceFaceB")


def face_c():
    rng = random.Random(303)
    M = Mesh()
    H = 12.0
    core(M, H, MORTAR[0])
    z = 0.0
    rows = [3.2, 2.6, 3.4, 2.8]
    for ri, rh in enumerate(rows):
        xs = [-W / 2 - 0.02]
        while xs[-1] < W / 2 - 1.2:
            xs.append(xs[-1] + rng.uniform(1.8, 3.4))
        xs[-1] = W / 2 + 0.02
        # slanted joints: each inner joint leans, the next block follows it
        lean = [0.0] + [rng.uniform(-0.6, 0.6) for _ in xs[1:-1]] + [0.0]
        for k in range(len(xs) - 1):
            g = 0.18
            M.add(block(rng, xs[k] + g / 2, xs[k + 1] - g / 2, z + g / 2, z + rh - g / 2, rng.uniform(1.1, 1.6),
                        rng.choice((0.0, 0.06, 0.16, -0.05)), skew=(lean[k], lean[k + 1]), chip=0.09),
                  mat("rock", BLOCK[rng.randrange(len(BLOCK))]))
        # small wedge stones tucked into a few joints
        for k in range(1, len(xs) - 1):
            if False:
                zc = z + rng.uniform(0.25, 0.7) * rh
                xc = xs[k] + lean[k] * (zc - z) / rh
                M.add(block(rng, xc - 0.28, xc + 0.28, zc - 0.3, zc + 0.3, 0.6, 0.05), mat("rock", BLOCK[0]))
        z += rh
    return M.finish("TerraceFaceC")


def main():
    os.makedirs(OUT, exist_ok=True)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.scene.unit_settings.system = "NONE"
    objs = [face_a(), face_b(), face_c()]
    import kit_check
    rep = {}
    for o in objs:
        kit_check.degenerate(o, fix=True)
        r = kit_check.report(o, grounded=False, alone=False)
        rep[o.name] = {k: r[k] for k in ("ok", "tris", "inside_out", "coplanar_pairs", "zero_area_faces")}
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
    bpy.ops.export_scene.fbx(filepath=OUT + r"\ForgeTerraceKit.fbx", use_selection=True, object_types={'MESH'},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS',
                             axis_forward='-Z', axis_up='Y', bake_space_transform=True, use_mesh_modifiers=True,
                             mesh_smooth_type='FACE', use_triangles=True, colors_type='NONE', add_leaf_bones=False,
                             bake_anim=False, path_mode='COPY', embed_textures=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + r"\forge_terrace_kit.blend")
    cen = {}
    for o in objs:
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        cen[o.name] = {"centre": [round(v, 4) for v in (lo + hi) / 2], "size": [round(v, 4) for v in hi - lo],
                       "front_y": round(lo.y, 4)}
    with open(OUT + r"\meta.json", "w") as f:
        json.dump({"checks": rep, "bake": info, "centres": cen}, f, indent=1)
    print("META", json.dumps(rep))
    if DO_RENDER:
        render(objs)


def render(objs):
    sc = bpy.context.scene
    # a terrace: C at the bottom, A and B stacked on it, with a ground strip, side by side for the sheet
    for i, o in enumerate(objs):
        o.location = ((i - 1) * 11.2, 0, 0)
    for i, (src, z) in enumerate(((objs[0], 12.0), (objs[1], 12.0), (objs[0], 18.0))):
        dup = src.copy()
        dup.data = src.data
        dup.location = (-11.2 + i * 11.2, 6.0 + 0 * i, 0)
        sc.collection.objects.link(dup)
    stack = []
    for k, (src, z) in enumerate(((objs[2], 0), (objs[0], 12), (objs[1], 18))):
        dup = src.copy()
        dup.location = (0, 14, z)
        sc.collection.objects.link(dup)
        stack.append(dup)
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
    g = bpy.context.object
    g.data.materials.append(mat("rock", "2A2426"))
    world = bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.35, 0.3, 0.28, 1)
    bg.inputs["Strength"].default_value = 0.6
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(55), 0, math.radians(-25)))
    bpy.context.object.data.energy = 3.0
    bpy.context.object.data.color = (1.0, 0.88, 0.75)
    bpy.ops.object.light_add(type="POINT", location=(0, 8, 2))
    bpy.context.object.data.energy = 600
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

    shot("sheet.png", (6, -26, 7), (0, 0, 4.5), 35)
    shot("close.png", (-7, -9, 4), (-11.2, 0, 3), 35)


if __name__ == "__main__":
    main()
