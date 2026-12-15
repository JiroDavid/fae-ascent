"""Tier 3 houses set B previews on the island and foundation, everything in world coordinates.
blender.exe -b --factory-startup --python art/preview_housesb.py -- [shot ...]
Needs out/foundation_island_ref.blend, out/foundation_baked.blend and out/housesb_baked.blend."""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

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
        if o is None or o.type != "MESH" or any(k in o.name for k in skip):
            continue
        scene.collection.objects.link(o)
        if o.data.color_attributes:
            o.data.color_attributes.active_color_index = 0


load(ART + r"\out\foundation_island_ref.blend")
load(ART + r"\out\foundation_baked.blend")
CUT = "--cut" in sys.argv
load(ART + r"\out\housesb_baked.blend", ("_Roof",) if CUT else ())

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
    c, s = math.cos(p["yaw"]), math.sin(p["yaw"])
    return Vector((p["centre"][0] + c * x - s * y, p["centre"][1] + s * x + c * y, p["floor"] + z))


# name: (plot, eye, look-at, lens), in plot-local studs (front door towards -y)
SHOTS = {
    "carpenter": (35, (-48, -62, 40), (0, 0, 14), 30),
    "carpenter_in": (35, (6.5, -9.5, 9.0), (-14, 4, 5.0), 16),
    "villa": (36, (50, -66, 40), (0, 0, 12), 30),
    "villa_in": (36, (-6, -5, 9.0), (-16, 12, 5.0), 16),
    "captain": (37, (-46, -56, 36), (0, 0, 14), 30),
    "townhouse": (38, (40, -58, 38), (0, 0, 17), 30),
    "fisherman": (39, (40, -44, 26), (0, 0, 8), 30),
    "keeper": (40, (30, -34, 24), (0, 0, 9), 30),
    "upper": (35, (6.0, -9.0, 22.5), (-14, 2, 18.0), 16),
    "captain_in": (37, (10, -7, 9.0), (-10, 8, 5.0), 16),
    "townhouse_in": (38, (10, -6, 8.5), (-9, 8, 5.0), 16),
    "fisherman_in": (39, (10, -6, 7.5), (-10, 6, 4.0), 16),
    "keeper_in": (40, (6, -3, 6.5), (-8, 3, 3.5), 16),
}

for name, (pid, e, c, lens) in SHOTS.items():
    if args and name not in args:
        continue
    e, c = at(pid, *e), at(pid, *c)
    camera.lens = lens
    eye.location = e
    eye.rotation_euler = (c - e).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = OUT + "\\housesb_" + name + ".png"
    bpy.ops.render.render(write_still=True)
    print("shot", name)
