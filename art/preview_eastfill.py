"""East side filler houses previews on the island and foundation, everything in world coordinates.
blender.exe -b --factory-startup --python art/preview_eastfill.py -- <set>[,<set>...] <shot> [<shot> ...]
A shot is name:lot:eye:look:lens with eye and look as x/y/z in the lot's own frame (front door towards -y), e.g.
  row12:12:-30/-60/40:0/0/12:24     or  in12:12:2/-3/7:-2/6/4:14
Needs out/foundation_island_ref.blend, out/foundation_baked.blend and out/<set>_baked.blend for each set.
--cut hides roofs; --street hides nothing but drops the camera height to street level."""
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
LOTS = {o["id"]: o for o in json.load(open(ART + r"\plan\eastfill_lots.json"))["lots"]}

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
scene = bpy.context.scene
CUT = "--cut" in sys.argv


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
for s in args[0].split(","):
    load(ART + "\\out\\" + s + "_baked.blend", ("_Roof",) if CUT else ())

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


def at(lid, x, y, z):
    p = LOTS[lid]
    a = math.radians(p["yaw"])
    c, s = math.cos(a), math.sin(a)
    return Vector((p["c"][0] + c * x - s * y, p["c"][1] + s * x + c * y, p["floor"] + z))


for shot in args[1:]:
    name, lid, e, c, lens = shot.split(":")
    lid = int(lid)
    e = at(lid, *[float(v) for v in e.split("/")])
    c = at(lid, *[float(v) for v in c.split("/")])
    camera.lens = float(lens)
    eye.location = e
    eye.rotation_euler = (c - e).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = OUT + "\\eastfill_" + name + ".png"
    bpy.ops.render.render(write_still=True)
    print("shot", name)
