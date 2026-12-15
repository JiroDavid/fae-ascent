"""Civic set previews on the island and foundation, everything in world coordinates.
blender.exe -b --factory-startup --python art/preview_civic.py -- [shot ...]
Needs out/foundation_island_ref.blend, out/foundation_baked.blend and out/civic_baked.blend."""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
OUT = ART + r"\out\preview"
os.makedirs(OUT, exist_ok=True)
args = [x for x in sys.argv[sys.argv.index("--") + 1:] if not x.startswith("--")] if "--" in sys.argv else []
PLOTS = {p["id"]: p for p in json.load(open(ART + r"\plan\plots.json"))["plots"]}

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
scene = bpy.context.scene


def load(path, skip=()):
    with bpy.data.libraries.load(path) as (src, dst):
        dst.objects = list(src.objects)
    for o in dst.objects:
        if o is None or o.type != "MESH" or any(o.name.startswith(k) for k in skip):
            continue
        scene.collection.objects.link(o)
        if o.data.color_attributes:
            o.data.color_attributes.active_color_index = 0


load(ART + r"\out\foundation_island_ref.blend")
load(ART + r"\out\foundation_baked.blend")
load(ART + r"\out\civic_baked.blend", ("Town_NPC", "Records_NPC", "Exchange_NPC"))

scene.render.engine = "BLENDER_WORKBENCH"
shading = scene.display.shading
shading.light, shading.color_type = "STUDIO", "VERTEX"
shading.show_cavity, shading.cavity_type = True, "BOTH"
shading.show_shadows, shading.shadow_intensity = True, 0.25
shading.background_type = "VIEWPORT"
shading.background_color = (0.55, 0.68, 0.82)
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x, scene.render.resolution_y = 1600, 900
camera = bpy.data.cameras.new("eye")
camera.clip_start, camera.clip_end = 0.3, 20000
eye = bpy.data.objects.new("eye", camera)
scene.collection.objects.link(eye)
scene.camera = eye


def at(pid, x, y, z):
    p = PLOTS[pid]
    v = Matrix.Rotation(p["yaw"], 3, "Z") @ Vector((x, y, z))
    return Vector((p["centre"][0], p["centre"][1], p["floor"])) + v


# name: (plot, eye, look-at, lens), in plot-local studs (front door towards -y)
SHOTS = {
    "town_front": (11, (85, -115, 60), (0, 0, 28), 30),
    "town_interior": (11, (22, -12, 9.0), (-18, 12, 9.0), 16),
    "records_front": (13, (70, -95, 45), (0, 0, 22), 30),
    "records_interior": (13, (12, -12, 8.0), (-6, 16, 13.0), 16),
    "exchange_front": (15, (70, -90, 42), (0, 0, 18), 30),
    "exchange_interior": (15, (-20, -7.5, 11.0), (6, 14, 5.0), 15),
    "town_back": (11, (-80, 110, 55), (0, 0, 28), 30),
}

for name, (pid, e, c, lens) in SHOTS.items():
    if args and name not in args:
        continue
    camera.lens = lens
    e, c = at(pid, *e), at(pid, *c)
    eye.location = e
    eye.rotation_euler = (c - e).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = OUT + "\\civic_" + name + ".png"
    bpy.ops.render.render(write_still=True)
    print("shot", name)
