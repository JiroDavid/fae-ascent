"""Density pass job 3 (rows3) previews on the island and foundation, everything in world coordinates.
blender.exe -b --factory-startup --python art/preview_rows3.py -- [shot ...]
Needs out/foundation_island_ref.blend, out/foundation_baked.blend and out/rows3_baked.blend."""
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
load(ART + r"\out\rows3_baked.blend", ("_NPC_",))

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
    yaw = round(p["yaw"] / (math.pi / 2)) * (math.pi / 2)
    c, s = math.cos(yaw), math.sin(yaw)
    return Vector((p["centre"][0] + c * x - s * y, p["centre"][1] + s * x + c * y, p["floor"] + z))


# name: (eye, look-at, lens); a tuple with a plot id first is in that plot's local studs (front door towards -y)
SHOTS = {
    "rowF_west": ((-452, 257, 156), (-492, 236, 158), 18),
    "rowF_east": ((-392, 257, 154), (-362, 234, 156), 18),
    "rowH_west": ((-458, 245, 156), (-500, 266, 158), 18),
    "rowH_east": ((-402, 245, 154), (-372, 266, 156), 18),
    "lane": ((-548, 250, 182), (-420, 250, 146), 26),
    "aerial": ((-430, 345, 250), (-435, 250, 150), 28),
    "in63": ((63, 6.0, -5.6, 9.0), (63, -9.0, 6.0, 5.0), 16),
    "in72": ((72, 7.0, -5.6, 9.0), (72, -6.0, 6.0, 5.0), 16),
}

for name, (e, c, lens) in SHOTS.items():
    if args and name not in args:
        continue
    e = at(*e) if len(e) == 4 else Vector(e)
    c = at(*c) if len(c) == 4 else Vector(c)
    camera.lens = lens
    eye.location = e
    eye.rotation_euler = (c - e).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = OUT + "\\rows3_" + name + ".png"
    bpy.ops.render.render(write_still=True)
    print("shot", name)
