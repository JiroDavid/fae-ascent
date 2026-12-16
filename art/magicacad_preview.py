"""Magic Academy previews on the island and foundation, everything in world coordinates.
blender.exe -b --factory-startup --python art/magicacad_preview.py -- [shot ...] [--cut]
Needs out/foundation_island_ref.blend, out/foundation_baked.blend and out/magicacad_baked.blend."""
import math
import os
import sys

import bpy
from mathutils import Vector

ART = r"E:\Roblox Games\anime-fighter\art"
OUT = ART + r"\out\preview"
os.makedirs(OUT, exist_ok=True)
args = [x for x in sys.argv[sys.argv.index("--") + 1:] if not x.startswith("--")] if "--" in sys.argv else []
CX, CY, FZ, YAW = 294.0, 107.8, 137.6, math.radians(-22.0)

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


CUT = "--cut" in sys.argv
load(ART + r"\out\foundation_island_ref.blend")
load(ART + r"\out\foundation_baked.blend")
load(ART + r"\out\magicacad_baked.blend", ("_Roof", "Body_Roofs", "Props_Spires") if CUT else ())
for o in scene.objects:
    if o.name.startswith("AsterPlots"):
        o.hide_render = True
    if CUT and o.name.startswith("MagicAcad") and o.name.split("_")[1] in ("Stone", "Body"):
        if "Interior" not in o.name and "Base" not in o.name and "Garden" not in o.name and "Grounds" not in o.name:
            pass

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
    c, s = math.cos(YAW), math.sin(YAW)
    return Vector((CX + c * x - s * y, CY + s * x + c * y, FZ + z))


# name: (eye, look-at, lens) in compound-local studs (gate towards -y)
SHOTS = {
    "aerial": ((150, -230, 170), (0, 0, 10), 30),
    "front": ((30, -150, 30), (0, -20, 30), 30),
    "court": ((-8, -48, 9), (8, 40, 22), 20),
    "back": ((-150, 190, 120), (0, 20, 20), 30),
    "top": ((0.01, 0, 420), (0, 0, 0), 32),
    "hall_in": ((0, 27.5, 8.0), (0, 58, 8.0), 16),
    "library_in": ((40, 13, 8.0), (52, 34, 12.0), 16),
    "potions_in": ((54, -29, 7.5), (60, -6, 4.0), 16),
    "dorm_in": ((-54, -56, 7.5), (-60, -33, 4.0), 16),
    "lecture_in": ((-48, 25, 9.0), (-48, 58, 6.0), 16),
    "obs_in": ((47.5, 52.5, 6.0), (57, 61, 9.0), 16),
    "common_in": ((-53, -19, 7.0), (-64, -28, 4.0), 16),
}

for name, (e, c, lens) in SHOTS.items():
    if args and name not in args:
        continue
    e, c = at(*e), at(*c)
    camera.lens = lens
    eye.location = e
    eye.rotation_euler = (c - e).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = OUT + "\\magicacad_" + name + ".png"
    bpy.ops.render.render(write_still=True)
    print("shot", name)
