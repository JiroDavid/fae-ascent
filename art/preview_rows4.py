"""Density pass job 4 (rows4) previews on the island and foundation, everything in world coordinates.
blender.exe -b --factory-startup --python art/preview_rows4.py -- [shot ...]
Needs out/foundation_island_ref.blend, out/foundation_baked.blend and out/rows4_baked.blend."""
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
PLOTS = {p["id"]: p for p in json.load(open(ART + r"\plan\density_plots.json"))["plots"]}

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
load(ART + r"\out\rows4_baked.blend", ("_NPC_",))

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
    yaw = p["yaw"]
    c, s = math.cos(yaw), math.sin(yaw)
    return Vector((p["centre"][0] + c * x - s * y, p["centre"][1] + s * x + c * y, p["floor"] + z))


# name: (eye, look-at, lens); a tuple with a plot id first is in that plot's local studs (front door towards -y)
SHOTS = {
    "rowG_west": ((-196, 255, 150), (-252, 234, 150), 18),
    "rowG_east": ((-236, 255, 148), (-170, 234, 148), 18),
    "rowI": ((78, -16, -18.5, 8), (78, -16, 0, 11), 12),
    "rowJ": ((82, 16, -18.5, 8), (82, 16, 0, 10), 12),
    "aerial": ((-300, 70, 250), (-300, 195, 140), 26),
    "in69": ((69, 6.0, -5.6, 9.0), (69, -9.0, 6.0, 5.0), 16),
    "in79": ((79, 7.0, -4.4, 9.0), (79, -6.0, 5.0, 5.0), 16),
    "in82": ((82, 6.0, -4.4, 9.0), (82, -7.0, 5.0, 5.0), 16),
}

for name, (e, c, lens) in SHOTS.items():
    if args and name not in args:
        continue
    e = at(*e) if len(e) == 4 else Vector(e)
    c = at(*c) if len(c) == 4 else Vector(c)
    camera.lens = lens
    eye.location = e
    eye.rotation_euler = (c - e).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = OUT + "\\rows4_" + name + ".png"
    bpy.ops.render.render(write_still=True)
    print("shot", name)
