"""Guild Hall previews on the island and foundation, everything in world coordinates.
blender.exe -b --factory-startup --python art/preview_guild.py -- [shot ...]
Needs out/foundation_island_ref.blend, out/foundation_baked.blend and out/guildhall_baked.blend."""
import json
import os
import sys

import bpy
from mathutils import Vector

ART = r"E:\Roblox Games\anime-fighter\art"
OUT = ART + r"\out\preview"
os.makedirs(OUT, exist_ok=True)
args = [x for x in sys.argv[sys.argv.index("--") + 1:] if not x.startswith("--")] if "--" in sys.argv else []
PLOT = next(p for p in json.load(open(ART + r"\plan\plots.json"))["plots"] if p["id"] == 3)
CX, CY, FZ = PLOT["centre"][0], PLOT["centre"][1], PLOT["floor"]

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
load(ART + r"\out\guildhall_baked.blend")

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


def at(x, y, z):
    return Vector((CX + x, CY + y, FZ + z))


# name: (eye, look-at, lens), in plot-local studs (front door towards -y)
SHOTS = {
    "front": (at(95, -125, 62), at(0, 0, 30), 32),
    "back": (at(-90, 120, 55), at(0, 2, 28), 32),
    "door": (at(9, -52, 7), at(0, -17, 8), 28),
    "top": (at(0.01, -6, 230), at(0, 0, 0), 35),
    "interior": (at(19, -7.5, 7.0), at(-14, 13, 8.5), 18),
}

for name, (e, c, lens) in SHOTS.items():
    if args and name not in args:
        continue
    camera.lens = lens
    eye.location = e
    eye.rotation_euler = (c - e).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = OUT + "\\guildhall_" + name + ".png"
    bpy.ops.render.render(write_still=True)
    print("shot", name)
