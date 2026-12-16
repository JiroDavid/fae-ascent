"""Density rows C, D and E (rows2) previews on the island and foundation, everything in world coordinates.
blender.exe -b --factory-startup --python art/preview_rows2.py -- [shot ...]
Needs out/foundation_island_ref.blend, out/foundation_baked.blend and out/rows2_baked.blend."""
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
load(ART + r"\out\rows2_baked.blend", ("_Roof",) if CUT else ())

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
    "rowC": (52, (-8, -70, 34), (0, 0, 12), 24),
    "rowC2": (53, (40, -52, 30), (-10, 0, 12), 24),
    "rowD": (56, (-14, -24, 16), (4, 0, 12), 16),
    "rowE": (60, (12, -24, 16), (-4, 0, 11), 16),
    "rowE2": (59, (-60, -40, 34), (14, 0, 12), 24),
    "glass_in": (51, (6.5, -7.0, 8.5), (-9, 5, 4.5), 16),
    "saddler_in": (55, (6, -7.6, 8.5), (-8, 6, 4.5), 16),
    "rune_up": (61, (-6, -6, 22.0), (10, 6, 17.0), 16),
}

for name, (pid, e, c, lens) in SHOTS.items():
    if args and name not in args:
        continue
    e, c = at(pid, *e), at(pid, *c)
    camera.lens = lens
    eye.location = e
    eye.rotation_euler = (c - e).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = OUT + "\\rows2_" + name + ".png"
    bpy.ops.render.render(write_still=True)
    print("shot", name)
