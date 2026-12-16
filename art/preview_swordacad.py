"""Sword Academy previews on the island and foundation, everything in world coordinates.
blender.exe -b --factory-startup --python art/preview_swordacad.py -- [shot ...] [--cut]
Needs out/foundation_island_ref.blend, out/foundation_baked.blend and out/swordacad_baked.blend."""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
OUT = ART + r"\out\preview"
os.makedirs(OUT, exist_ok=True)
args = [x for x in sys.argv[sys.argv.index("--") + 1:] if not x.startswith("--")] if "--" in sys.argv else []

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
load(ART + r"\out\swordacad_baked.blend", ("_Roof", "_Banner") if CUT else ())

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

MA = Matrix.Translation((851.0, 15.0, 113.5)) @ Matrix.Rotation(-math.pi / 2, 4, "Z")


def at(x, y, z, cx=0.0, cy=0.0, yaw=0.0):
    """Compound-local point (or a part's local point when its frame cx, cy, yaw is given)."""
    return MA @ (Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(yaw, 4, "Z") @ Vector((x, y, z)))


P = math.pi
# name: (eye, look-at, lens) in compound-local studs (gate towards -y), or with a part frame
SHOTS = {
    "aerial": (at(-150, -150, 150), at(0, 5, 0), 28),
    "gate": (at(-45, -150, 50), at(0, -40, 8), 30),
    "yard": (at(30, -75, 32), at(-5, 30, 6), 24),
    "hall": (at(6, 14, 26), at(0, 62, 16), 26),
    "north": (at(10, -40, 26), at(-35, 0, 10), 22),
    "south": (at(-12, -50, 24), at(35, -20, 8), 22),
    "hall_in": (at(24, -8, 9, 0, 64.5, 0), at(-14, 6, 6, 0, 64.5, 0), 16),
    "barracks_up": (at(20, -6, 14.3 + 8.5, -35.8, -12, P / 2), at(-12, 5, 14.3 + 3, -35.8, -12, P / 2), 16),
    "mess_in": (at(8, -7, 8.5, 35.8, 35, -P / 2), at(-12, 4, 4, 35.8, 35, -P / 2), 16),
    "armoury_in": (at(-12, -7, 9, -35.8, 31, P / 2), at(12, 4, 4, -35.8, 31, P / 2), 16),
    "stables_in": (at(-12, -8, 7, 35.8, -62, -P / 2), at(10, 6, 3, 35.8, -62, -P / 2), 16),
    "trainees_in": (at(16, -6, 8.5, 35.8, -3, -P / 2), at(-14, 5, 4, 35.8, -3, -P / 2), 16),
}

for name, (e, c, lens) in SHOTS.items():
    if args and name not in args:
        continue
    camera.lens = lens
    eye.location = e
    eye.rotation_euler = (c - e).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = OUT + "\\swordacad_" + name + ".png"
    bpy.ops.render.render(write_still=True)
    print("shot", name)
