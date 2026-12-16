"""Rocks, crystals, glowing plants and basalt for the homeland islands. No textures: Roblox materials and colour
are set when placing. Headless: blender.exe -b --factory-startup --python art/islekit.py"""
import json
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

OUT = r"E:\Roblox Games\anime-fighter\art\out"
rng = random.Random(5)
TAU = math.tau

bpy.ops.wm.read_factory_settings(use_empty=True)
made = []


def finish(name, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    made.append(obj)
    if len(mesh.polygons) > 12000:
        mod = obj.modifiers.new("cut", "DECIMATE")
        mod.ratio = 12000 / len(mesh.polygons)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mod.name)


def rock(name, size, seed, strata=0.0, taper=0.0, subdiv=5):
    """A faceted boulder: icosphere pushed by layered noise, then cut by random planes for flat faces."""
    gen = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1)
    offset = Vector((seed * 3.1, seed * 1.7, seed * 5.3))
    planes = []
    for _ in range(16):
        n = Vector((gen.uniform(-1, 1), gen.uniform(-1, 1), gen.uniform(-0.6, 1))).normalized()
        planes.append((n, gen.uniform(0.68, 0.95)))
    for v in bm.verts:
        d = v.co.normalized()
        r = 1 + 0.38 * noise.noise(d * 1.6 + offset) + 0.17 * noise.noise(d * 4.2 + offset) + 0.07 * noise.noise(d * 11 + offset)
        p = d * r
        for n, at in planes:
            over = p.dot(n) - at
            if over > 0:
                p -= n * over * 0.9
        if strata:
            band = math.sin(p.z * 17 + noise.noise(d * 2 + offset) * 3)
            p.x *= 1 + strata * band
            p.y *= 1 + strata * band
        k = 1 - taper * max(0.0, min(1.0, (p.z + 1) / 2))
        v.co = Vector((p.x * k * size[0] / 2, p.y * k * size[1] / 2, p.z * size[2] / 2))
    finish(name, bm)


def prism(bm, base, axis, radius, length, sides, point, twist=0.0):
    axis = axis.normalized()
    u = axis.orthogonal().normalized()
    w = axis.cross(u)

    def ring(t, r):
        return [bm.verts.new(base + axis * length * t + (u * math.cos(TAU * i / sides + twist) + w * math.sin(TAU * i / sides + twist)) * r)
                for i in range(sides)]

    low, mid = ring(0, radius * 0.82), ring(1 - point, radius)
    tip = bm.verts.new(base + axis * length)
    for i in range(sides):
        j = (i + 1) % sides
        bm.faces.new((low[i], low[j], mid[j], mid[i]))
        bm.faces.new((mid[i], mid[j], tip))
    bm.faces.new(list(reversed(low)))


def crystals(name, count, height, seed):
    gen = random.Random(seed)
    bm = bmesh.new()
    prism(bm, Vector((0, 0, -1)), Vector((0.05, 0, 1)), height * 0.14, height, 6, 0.24)
    for i in range(count):
        a = i * 2.399 + gen.uniform(-0.3, 0.3)
        lean = gen.uniform(0.25, 0.95)
        h = height * gen.uniform(0.28, 0.66)
        base = Vector((math.cos(a), math.sin(a), 0)) * height * gen.uniform(0.08, 0.2) + Vector((0, 0, -1))
        prism(bm, base, Vector((math.cos(a) * lean, math.sin(a) * lean, 1)), h * 0.14, h, 6, 0.26, gen.random())
    finish(name, bm)


def mushrooms(prefix, height, seed, count):
    gen = random.Random(seed)
    stems, caps = bmesh.new(), bmesh.new()
    for i in range(count):
        a = i * 2.399
        d = 0 if i == 0 else height * gen.uniform(0.3, 0.65)
        h = height * (1 if i == 0 else gen.uniform(0.3, 0.65))
        base = Vector((math.cos(a) * d, math.sin(a) * d, -0.5))
        lean = Vector((math.cos(a) * 0.18, math.sin(a) * 0.18, 1)).normalized()
        loops = []
        for k in range(9):
            t = k / 8
            c = base + lean * h * t + Vector((math.sin(t * 3) * h * 0.04, 0, 0))
            r = h * (0.085 - 0.04 * t + 0.05 * max(0, 0.2 - t) * 3)
            loops.append([stems.verts.new(c + Vector((math.cos(TAU * j / 12) * r, math.sin(TAU * j / 12) * r, 0))) for j in range(12)])
        for k in range(8):
            for j in range(12):
                stems.faces.new((loops[k][j], loops[k][(j + 1) % 12], loops[k + 1][(j + 1) % 12], loops[k + 1][j]))
        top, radius = base + lean * h, h * gen.uniform(0.34, 0.46)
        rings = []
        for k, (rr, zz) in enumerate(((0.12, -0.02), (0.62, -0.08), (0.98, -0.12), (1.0, -0.06), (0.82, 0.12), (0.52, 0.25), (0.2, 0.32))):
            rings.append([caps.verts.new(top + Vector((math.cos(TAU * j / 20) * radius * rr * (1 + 0.04 * math.sin(j * 5)),
                                                       math.sin(TAU * j / 20) * radius * rr * (1 + 0.04 * math.sin(j * 5)), radius * zz))) for j in range(20)])
        for k in range(len(rings) - 1):
            for j in range(20):
                caps.faces.new((rings[k][j], rings[k][(j + 1) % 20], rings[k + 1][(j + 1) % 20], rings[k + 1][j]))
        caps.faces.new(rings[-1])
    finish(prefix + "_Stem", stems)
    finish(prefix + "_Glow", caps)


def columns(name, radius, height, seed):
    """A cluster of hexagonal basalt columns, stepped like a causeway."""
    gen = random.Random(seed)
    bm = bmesh.new()
    cell = radius / 3.4
    for q in range(-4, 5):
        for r in range(-4, 5):
            x = cell * 1.5 * q
            y = cell * math.sqrt(3) * (r + q / 2)
            d = math.hypot(x, y)
            if d > radius:
                continue
            h = height * max(0.12, (1 - (d / radius) ** 1.5) + gen.uniform(-0.18, 0.2))
            top = [bm.verts.new((x + math.cos(TAU * i / 6) * cell * 0.97, y + math.sin(TAU * i / 6) * cell * 0.97, h + gen.uniform(-0.25, 0.25))) for i in range(6)]
            low = [bm.verts.new((v.co.x, v.co.y, -4)) for v in top]
            bm.faces.new(top)
            for i in range(6):
                bm.faces.new((low[i], low[(i + 1) % 6], top[(i + 1) % 6], top[i]))
    finish(name, bm)


for i, (size, strata, taper) in enumerate((((14, 12, 10), 0.0, 0.0), ((18, 13, 12), 0.04, 0.1), ((11, 11, 15), 0.0, 0.25))):
    rock(f"Boulder{i + 1}", size, 3 + i, strata, taper)
rock("Stack1", (44, 38, 110), 21, 0.055, 0.45, 6)
rock("Stack2", (60, 48, 76), 34, 0.07, 0.35, 6)
rock("Stack3", (30, 28, 130), 55, 0.04, 0.6, 6)
rock("Cliff1", (90, 40, 62), 71, 0.075, 0.18, 6)
rock("Cliff2", (70, 34, 84), 88, 0.06, 0.22, 6)
crystals("Crystal1_Glow", 9, 26, 2)
crystals("Crystal2_Glow", 14, 16, 8)
crystals("Crystal3_Glow", 6, 46, 13)
mushrooms("Shroom1", 16, 4, 5)
mushrooms("Shroom2", 34, 9, 3)
mushrooms("Shroom3", 7, 12, 7)
columns("Basalt1", 26, 34, 3)
columns("Basalt2", 40, 22, 9)

info = {}
for o in made:
    lo = [min(v.co[i] for v in o.data.vertices) for i in range(3)]
    hi = [max(v.co[i] for v in o.data.vertices) for i in range(3)]
    info[o.name] = {"tris": len(o.data.polygons), "centre": [(lo[i] + hi[i]) / 2 for i in range(3)], "size": [hi[i] - lo[i] for i in range(3)]}
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.fbx(filepath=OUT + r"\islekit.fbx", use_selection=True, apply_unit_scale=True,
                         apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE")
with open(OUT + r"\islekit.json", "w") as f:
    json.dump(info, f, indent=1)

# contact sheet render
for i, o in enumerate(made):
    s = 46 / max(o.dimensions)
    o.scale = (s, s, s)
    o.location = ((i % 6) * 60, -(i // 6) * 75, 0)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type, cam.data.ortho_scale = "ORTHO", 390
cam.location, cam.rotation_euler = (150, -600, 250), (math.radians(68), 0, 0)
bpy.context.scene.collection.objects.link(cam)
bpy.context.scene.camera = cam
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.render.resolution_x, scene.render.resolution_y = 1500, 1000
scene.display.shading.light = "STUDIO"
scene.display.shading.show_cavity = True
scene.render.filepath = OUT + r"\islekit_preview.png"
bpy.ops.render.render(write_still=True)
print("KIT", {n: v["tris"] for n, v in info.items()})
