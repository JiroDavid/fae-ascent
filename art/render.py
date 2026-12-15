"""Look at models before they ship. blender.exe -b --factory-startup --python art/render.py -- <set> [names...]
Writes art/out/preview/<name>.png, one three-quarter view per asset."""
import math
import os
import sys

import bpy
from mathutils import Vector

ART = r"E:\Roblox Games\anime-fighter\art"
OUT = ART + r"\out\preview"
os.makedirs(OUT, exist_ok=True)
args = sys.argv[sys.argv.index("--") + 1:]
exec(open(ART + "\\" + args[0] + ".py").read(), {"__name__": args[0]})
wanted = args[1:]

scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
shading = scene.display.shading
shading.light, shading.color_type = "STUDIO", "TEXTURE" if args[0] == "flora" else "VERTEX"
shading.show_cavity, shading.cavity_type = True, "BOTH"
shading.show_shadows, shading.shadow_intensity = True, 0.4
shading.background_type = "VIEWPORT"
shading.background_color = (0.62, 0.74, 0.9)
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x, scene.render.resolution_y = 1100, 900
camera = bpy.data.cameras.new("eye")
camera.lens = 65
camera.clip_end = 20000
eye = bpy.data.objects.new("eye", camera)
scene.collection.objects.link(eye)
scene.camera = eye

assets = {}
for obj in bpy.data.collections["fae_kit"].objects:
    if obj.data.color_attributes:
        obj.data.color_attributes.active_color_index = 0
    assets.setdefault(obj.name.rsplit("_", 1)[0], []).append(obj)
bpy.context.view_layer.update()

for name, objs in assets.items():
    if wanted and name not in wanted:
        continue
    for obj in bpy.data.collections["fae_kit"].objects:
        obj.hide_render = obj not in objs
    points = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    low = Vector(min(p[i] for p in points) for i in range(3))
    high = Vector(max(p[i] for p in points) for i in range(3))
    centre, radius = (low + high) / 2, (high - low).length / 2
    direction = Vector((0.62, -1.0, 0.42)).normalized()
    eye.location = centre + direction * radius * 4.1
    eye.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = OUT + "\\" + name + ".png"
    bpy.ops.render.render(write_still=True)
    print("shot", name)
