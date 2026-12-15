"""Previews of the tier 3 houses set A on the island and foundation, everything in world coordinates.
blender.exe -b --factory-startup --python art/preview_housesa.py -- [shot ...] [--dir=<folder>] [--small]
Needs out/foundation_island_ref.blend, out/foundation_baked.blend and out/housesa_baked.blend."""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

ART = r"E:\Roblox Games\anime-fighter\art"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
args = [x for x in argv if not x.startswith("--")]
OUT = next((x[6:] for x in argv if x.startswith("--dir=")), ART + r"\out\preview")
os.makedirs(OUT, exist_ok=True)
PLOTS = {p["id"]: p for p in json.load(open(ART + r"\plan\plots.json"))["plots"]}

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
scene = bpy.context.scene


def load(path):
    with bpy.data.libraries.load(path) as (src, dst):
        dst.objects = list(src.objects)
    for o in dst.objects:
        if o is None or o.type != "MESH":
            continue
        scene.collection.objects.link(o)
        if o.data.color_attributes:
            o.data.color_attributes.active_color_index = 0


load(ART + r"\out\foundation_island_ref.blend")
load(ART + r"\out\foundation_baked.blend")
load(ART + r"\out\housesa_baked.blend")

scene.render.engine = "BLENDER_WORKBENCH"
shading = scene.display.shading
shading.light, shading.color_type = "STUDIO", "VERTEX"
shading.show_cavity, shading.cavity_type = True, "BOTH"
shading.show_shadows, shading.shadow_intensity = True, 0.25
shading.background_type = "VIEWPORT"
shading.background_color = (0.55, 0.68, 0.82)
scene.view_settings.view_transform = "Standard"
small = "--small" in argv
scene.render.resolution_x, scene.render.resolution_y = (960, 540) if small else (1600, 900)
camera = bpy.data.cameras.new("eye")
camera.clip_start, camera.clip_end = 0.3, 20000
eye = bpy.data.objects.new("eye", camera)
scene.collection.objects.link(eye)
scene.camera = eye


def at(pid, x, y, z):
    p = PLOTS[pid]
    c, s = math.cos(p["yaw"]), math.sin(p["yaw"])
    return Vector((p["centre"][0] + c * x - s * y, p["centre"][1] + s * x + c * y, p["floor"] + z))


# name: (plot, eye, look-at, lens), in plot-local studs (front door towards -y)
SHOTS = {
    "herbalist": (28, (40, -58, 34), (0, 0, 12), 30),
    "herbalist_in": (28, (10.5, -7.0, 8.0), (-10, 6, 5), 16),
    "herbalist_loft": (28, (10.5, -3.0, 21.0), (-8, 4, 17), 16),
    "scholar": (29, (-42, -58, 34), (0, 0, 14), 30),
    "scholar_in": (29, (10.5, -7.0, 8.0), (-9, 8, 6), 16),
    "tower": (30, (44, -54, 36), (0, 0, 16), 30),
    "tower_in": (30, (-12.0, -7.5, 8.0), (8, 8, 7), 16),
    "twin": (31, (40, -60, 34), (0, 0, 13), 30),
    "twin_in": (31, (19.5, -7.0, 8.0), (-12, 8, 6), 16),
    "wine": (32, (-42, -58, 32), (0, 0, 13), 30),
    "wine_in": (32, (-13.0, -7.5, 8.0), (10, 8, 6), 16),
    "adventurer": (33, (40, -52, 30), (0, 0, 11), 30),
    "adventurer_in": (33, (8.5, -8.2, 7.0), (-9, 6, 9), 16),
    "bakery": (34, (-40, -56, 32), (0, 0, 12), 30),
    "bakery_in": (34, (10.0, -6.0, 8.0), (-6, 9, 6), 16),
}

for name, (pid, e, c, lens) in SHOTS.items():
    if args and name not in args:
        continue
    e, c = at(pid, *e), at(pid, *c)
    camera.lens = lens
    eye.location = e
    eye.rotation_euler = (c - e).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = OUT + "\\housesa_" + name + ".png"
    bpy.ops.render.render(write_still=True)
    print("shot", name)
