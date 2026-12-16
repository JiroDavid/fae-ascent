"""Density job 1 row houses (rows1) previews on the island and foundation, everything in world coordinates.
blender.exe -b --factory-startup --python art/preview_rows1.py -- [shot ...]
Needs out/foundation_island_ref.blend, out/foundation_baked.blend and out/rows1_baked.blend."""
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
CUT = "--cut" in sys.argv
load(ART + r"\out\rows1_baked.blend", ("_Roof",) if CUT else ())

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
    "rowA_west": (42, (-4, -17, 9), (0, 0, 15), 13),
    "rowA_east": (45, (6, -62, 30), (0, 0, 14), 20),
    "rowB": (48, (2, -16, 9), (2, 0, 14), 12),
    "rowN": (98, (0, -64, 32), (0, 0, 13), 19),
    "weaver_in": (41, (8.0, -5.5, 8.5), (-10, 4, 4.0), 16),
    "printer_up": (97, (8.0, -4.5, 21.5), (-8, 4, 17.0), 16),
}

for name, (pid, e, c, lens) in SHOTS.items():
    if args and name not in args:
        continue
    e, c = at(pid, *e), at(pid, *c)
    camera.lens = lens
    eye.location = e
    eye.rotation_euler = (c - e).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = OUT + "\\rows1_" + name + ".png"
    bpy.ops.render.render(write_still=True)
    print("shot", name)
