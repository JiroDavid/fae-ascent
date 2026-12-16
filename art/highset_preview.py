"""Magic Academy previews on the island and foundation, everything in world coordinates.
blender.exe -b --factory-startup --python art/highset_preview.py -- [shot ...] [--cut]
Needs out/foundation_island_ref.blend, out/foundation_baked.blend and out/highset_baked.blend."""
import math
import os
import sys

import bpy
from mathutils import Vector

ART = r"E:\Roblox Games\anime-fighter\art"
OUT = ART + r"\out\preview"
os.makedirs(OUT, exist_ok=True)
args = [x for x in sys.argv[sys.argv.index("--") + 1:] if not x.startswith("--")] if "--" in sys.argv else []


for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
scene = bpy.context.scene


def load(path, skip=()):
    if not os.path.exists(path):
        return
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
load(ART + r"\out\highset_baked.blend")
for o in scene.objects:
    if o.name.startswith("AsterPlots"):
        o.hide_render = True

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
    return Vector((x, y, z))


SHOTS = {
    "all": ((-500, 60, 380), (-780, -40, 235), 26),
    "gate": ((-590, 0, 262), (-692, -25, 240), 30),
    "gate_in": ((-681, -0.5, 231), (-699, -0.5, 229), 14),
    "barracks": ((-640, -120, 280), (-690, -205, 228), 28),
    "barracks_in": ((-645, -209, 236), (-720, -207, 228), 16),
    "star": ((-890, 250, 300), (-954, 133, 270), 30),
    "star_top": ((-946, 125, 290.5), (-962, 141, 287), 14),
}

for name, (e, c, lens) in SHOTS.items():
    if args and name not in args:
        continue
    e, c = at(*e), at(*c)
    camera.lens = lens
    eye.location = e
    eye.rotation_euler = (c - e).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = OUT + "\\highset_" + name + ".png"
    bpy.ops.render.render(write_still=True)
    print("shot", name)
