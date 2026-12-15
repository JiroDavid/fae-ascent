"""Tier 2 small buildings previews (apothecary, tailor, stables, barracks) on the island and foundation, in world coordinates.
blender.exe -b --factory-startup --python art/preview_smallshops.py -- [shot ...]
Needs out/foundation_island_ref.blend, out/foundation_baked.blend and out/smallshops_baked.blend."""
import json
import math
import os
import sys

import bpy

ART = r"E:\Roblox Games\anime-fighter\art"
OUT = ART + r"\out\preview"
os.makedirs(OUT, exist_ok=True)
args = [x for x in sys.argv[sys.argv.index("--") + 1:] if not x.startswith("--")] if "--" in sys.argv else []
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
load(ART + r"\out\smallshops_baked.blend")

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
    from mathutils import Vector
    p = PLOTS[pid]
    c, s = math.cos(p["yaw"]), math.sin(p["yaw"])
    return Vector((p["centre"][0] + c * x - s * y, p["centre"][1] + s * x + c * y, p["floor"] + z))


# name: (plot, eye, look-at, lens), in plot-local studs (front door towards -y)
SHOTS = {
    "apothecary": (14, (36, -64, 30), (0, 0, 19), 30),
    "tailor": (16, (-40, -66, 28), (0, 0, 14), 30),
    "stables": (27, (52, -62, 36), (2, 0, 9), 30),
    "barracks": (26, (-46, -74, 42), (0, -6, 13), 30),
    "apothecary_in": (14, (-8.6, -3.3, 8.5), (4.5, 10.5, 8.0), 16),
    "tailor_in": (16, (13.6, -3.6, 9.0), (-8.0, 9.0, 5.5), 16),
    "stables_in": (27, (5.6, -5.6, 9.0), (-18.0, 8.0, 5.5), 16),
    "barracks_in": (26, (0.0, 0.8, 11.0), (0.0, 22.0, 6.0), 16),
}

for name, (pid, e, c, lens) in SHOTS.items():
    if args and name not in args:
        continue
    e, c = at(pid, *e), at(pid, *c)
    camera.lens = lens
    eye.location = e
    eye.rotation_euler = (c - e).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = OUT + "\\smallshops_" + name + ".png"
    bpy.ops.render.render(write_still=True)
    print("shot", name)
