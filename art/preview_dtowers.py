"""Slim tower previews on the island and foundation, everything in world coordinates.
blender.exe -b --factory-startup --python art/preview_dtowers.py -- <frames dir> [shot ...]
Renders one frame per tower (T1..T8) and two T1 interiors into the frames dir; montage them with PIL afterwards.
Needs out/foundation_island_ref.blend, out/foundation_baked.blend and out/dtowers_baked.blend."""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

ART = r"E:\Roblox Games\anime-fighter\art"
args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]
want = args[1:]
os.makedirs(OUT, exist_ok=True)
TOWERS = {t["id"]: t for t in json.load(open(ART + r"\plan\density_plots.json"))["towers"]}
DOORS = {"T1": 50.0, "T2": 166.0, "T3": -70.0, "T4": -102.0, "T5": 180.0, "T6": -159.0, "T7": -28.0, "T8": -156.0}

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
scene = bpy.context.scene


def load(path, skip=()):
    with bpy.data.libraries.load(path) as (src, dst):
        dst.objects = list(src.objects)
    for o in dst.objects:
        if o is None or o.type != "MESH" or any(k in o.name for k in skip):
            continue
        scene.collection.objects.link(o)
        if o.data.color_attributes:
            o.data.color_attributes.active_color_index = 0


load(ART + r"\out\foundation_island_ref.blend")
load(ART + r"\out\foundation_baked.blend")
load(ART + r"\out\dtowers_baked.blend")

scene.render.engine = "BLENDER_WORKBENCH"
shading = scene.display.shading
shading.light, shading.color_type = "STUDIO", "VERTEX"
shading.show_cavity, shading.cavity_type = True, "BOTH"
shading.show_shadows, shading.shadow_intensity = True, 0.25
shading.background_type = "VIEWPORT"
shading.background_color = (0.55, 0.68, 0.82)
scene.view_settings.view_transform = "Standard"
camera = bpy.data.cameras.new("eye")
camera.clip_start, camera.clip_end = 0.2, 20000
eye = bpy.data.objects.new("eye", camera)
scene.collection.objects.link(eye)
scene.camera = eye


def centre(name):
    o = bpy.data.objects[name]
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return sum(pts, Vector()) / 8


def shoot(name, e, c, lens, w, h):
    scene.render.resolution_x, scene.render.resolution_y = w, h
    camera.lens = lens
    eye.location = e
    eye.rotation_euler = (c - e).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, "dtowers_" + name + ".png")
    bpy.ops.render.render(write_still=True)
    print("shot", name)


for tid, t in TOWERS.items():
    if want and tid not in want:
        continue
    a = math.radians(DOORS[tid] + 28)
    H = t["height_above_floor"]
    base = Vector((t["centre"][0], t["centre"][1], t["floor"]))
    e = base + Vector((math.cos(a) * 78, math.sin(a) * 78, H * 0.42 + 4))
    shoot(tid, e, base + Vector((0, 0, H * 0.47)), 34, 960, 1080)

if not want or "in" in want:
    from mathutils import Matrix
    n1, n2, n3, n4 = (centre(f"T1_NPC_{k}") for k in (1, 2, 3, 4))
    c = Vector((TOWERS["T1"]["centre"][0], TOWERS["T1"]["centre"][1], n1.z))
    u = (n1 - c).normalized()
    look = Matrix.Rotation(math.radians(38), 3, "Z") @ (-u)
    shoot("T1_hall", c + u * 6.4 + Vector((0, 0, 4.6)), c + look * 7.0 + Vector((0, 0, 3.2)), 12, 1600, 1000)
    cr = Vector((c.x, c.y, n2.z))
    d = Vector((n4.x - cr.x, n4.y - cr.y, 0)).normalized()
    e = cr + (Matrix.Rotation(math.radians(125), 3, "Z") @ d) * 6.0 + Vector((0, 0, 6.6))
    shoot("T1_room", e, Vector((n4.x, n4.y, n4.z + 1.5)), 14, 1600, 1000)
