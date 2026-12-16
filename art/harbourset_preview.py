"""Magic Academy previews on the island and foundation, everything in world coordinates.
blender.exe -b --factory-startup --python art/harbourset_preview.py -- [shot ...] [--cut]
Needs out/foundation_island_ref.blend, out/foundation_baked.blend and out/harbourset_baked.blend."""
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
load(ART + r"\out\harbourset_baked.blend")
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
    return Vector((x, y, z + 108.0))


SHOTS = {
    "all": ((1010, 260, 90), (900, 100, 8), 26),
    "office": ((885, 135, 30), (860, 100, 14), 30),
    "office_in": ((860, 91, 14.0), (860, 106, 14.0), 16),
    "warehouse": ((940, 150, 30), (912, 100, 12), 30),
    "warehouse_in": ((912, 86, 12.0), (912, 116, 10.0), 16),
    "market": ((990, 125, 30), (968, 64, 10), 30),
    "market_in": ((968, 36, 6.0), (968, 92, 8.0), 16),
    "yard": ((800, 225, 40), (846, 187, 12), 30),
    "yard_top": ((846, 187, 220), (846, 187, 0), 30),
}

for name, (e, c, lens) in SHOTS.items():
    if args and name not in args:
        continue
    e, c = at(*e), at(*c)
    camera.lens = lens
    eye.location = e
    eye.rotation_euler = (c - e).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = OUT + "\\harbourset_" + name + ".png"
    bpy.ops.render.render(write_still=True)
    print("shot", name)
