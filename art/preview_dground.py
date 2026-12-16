"""Density pass job 6 (dground + dgreen) previews on the island, foundation and the new houses, in world coordinates.
blender.exe -b --factory-startup --python art/preview_dground.py -- [shot ...]"""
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
for name in ("foundation", "plaza", "cathedral", "civic", "guildhall", "craft", "rows1", "rows2", "rows3", "housesa", "housesb", "smallshops",
             "social", "dtowers", "dground", "dgreen"):
    load(ART + "\\out\\" + name + "_baked.blend", ("_NPC_",))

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

SHOTS = {
    "north_steps": ((-300, -212, 172), (-300, -262, 142), 20),
    "south_steps": ((-334, 248, 152), (-300, 204, 150), 22),
    "chapel_steps": ((-118, -292, 178), (-158, -244, 146), 22),
    "court": ((66, -98, 168), (24, -130, 148), 22),
    "weavers_square": ((-505, -232, 170), (-535, -262, 153), 22),
    "lane": ((-470, -258, 157), (-420, -272, 149), 22),
    "orchard": ((-455, -118, 205), (-508, -168, 150), 24),
    "wall_fountain": ((-312, -238, 149), (-318, -214, 146), 22),
}

for name, (e, c, lens) in SHOTS.items():
    if args and name not in args:
        continue
    e, c = Vector(e), Vector(c)
    camera.lens = lens
    eye.location = e
    eye.rotation_euler = (c - e).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = OUT + "\\dground_" + name + ".png"
    bpy.ops.render.render(write_still=True)
    print("shot", name)
