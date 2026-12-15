"""Island previews from several angles. blender.exe -b --factory-startup --python art/preview_isle.py -- [tag]"""
import os
import sys

import bpy
from mathutils import Vector

ART = r"E:\Roblox Games\anime-fighter\art"
OUT = ART + r"\out\preview"
os.makedirs(OUT, exist_ok=True)
args = [x for x in sys.argv[sys.argv.index("--") + 1:] if not x.startswith("--")] if "--" in sys.argv else []
tag = args[0] if args else "isle"
exec(open(ART + r"\isle.py").read(), {"__name__": "isle"})

scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
shading = scene.display.shading
shading.light, shading.color_type = "STUDIO", "VERTEX"
shading.show_cavity, shading.cavity_type = True, "BOTH"
shading.show_shadows, shading.shadow_intensity = "--shadows" in sys.argv, 0.35
shading.background_type = "VIEWPORT"
shading.background_color = (0.25, 0.25, 0.26)
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x, scene.render.resolution_y = 1344, 756
for obj in bpy.data.collections["fae_kit"].objects:
    if obj.data.color_attributes:
        obj.data.color_attributes.active_color_index = 0
camera = bpy.data.cameras.new("eye")
camera.clip_end = 30000
eye = bpy.data.objects.new("eye", camera)
scene.collection.objects.link(eye)
scene.camera = eye

SHOTS = {
    "ref": ((80, 60, 60), (0.24, -1.0, 0.62), 2750, 40),
    "cliff": ((-450, -380, 60), (0.25, -1.0, 0.18), 1250, 35),
    "top": ((80, 0, 80), (0.15, -0.55, 1.0), 3000, 38),
    "steps": ((-480, -20, 200), (0.5, -1.0, 0.9), 700, 40),
    "wide": ((250, 60, 40), (0.3, -1.0, 0.45), 4200, 40),
    "east": ((700, 0, 60), (1.0, -0.55, 0.45), 1900, 40),
}
for name, (centre, direction, dist, lens) in SHOTS.items():
    if len(args) > 1 and name not in args[1:]:
        continue
    camera.lens = lens
    d = Vector(direction).normalized()
    eye.location = Vector(centre) + d * dist
    eye.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = OUT + "\\" + tag + "_" + name + ".png"
    bpy.ops.render.render(write_still=True)
    print("shot", name)
