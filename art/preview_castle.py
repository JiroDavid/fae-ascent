"""Aster Castle previews on the island, plaza and foundation, everything in world coordinates.
blender.exe -b --factory-startup --python art/preview_castle.py -- [shot ...]
Needs out/foundation_island_ref.blend, out/plaza_baked.blend, out/foundation_baked.blend and out/castle_baked.blend."""
import json
import os
import sys

import bpy
from mathutils import Vector

ART = r"E:\Roblox Games\anime-fighter\art"
OUT = ART + r"\out\preview"
os.makedirs(OUT, exist_ok=True)
args = [x for x in sys.argv[sys.argv.index("--") + 1:] if not x.startswith("--")] if "--" in sys.argv else []
PLOT = next(p for p in json.load(open(ART + r"\plan\plots.json"))["plots"] if p["id"] == 1)
CX, CY, FZ = PLOT["centre"][0], PLOT["centre"][1], PLOT["floor"]

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
scene = bpy.context.scene


def load(path, at=None):
    with bpy.data.libraries.load(path) as (src, dst):
        dst.objects = list(src.objects)
    for o in dst.objects:
        if o is None or o.type != "MESH":
            continue
        scene.collection.objects.link(o)
        if at is not None:
            o.location = at
        if o.data.color_attributes:
            o.data.color_attributes.active_color_index = 0


load(ART + r"\out\foundation_island_ref.blend")
load(ART + r"\out\plaza_baked.blend", Vector((-300.0, -25.0, 173.0815)))
load(ART + r"\out\foundation_baked.blend")
load(ART + r"\out\castle_baked.blend")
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
    """Plot-local studs (front, the door side, towards -y) to world."""
    return Vector((CX - y, CY + x, FZ + z))


SHOTS = {
    "front": (at(115, -232, 72), at(-4, -12, 62), 27),
    "portal": (at(15, -104, 12), at(0, -66, 27), 30),
    "skyline": (at(14, -470, -44), at(0, -20, 70), 46),
    "back": (at(-140, 225, 92), at(0, 10, 62), 28),
    "top": (at(0.01, 0, 470), at(0, 0, 0), 36),
    "hall": (at(-21, -47.5, 12.5), at(12, -19, 15), 16),
    "window": (at(31, -74, 27), at(22, -52, 24), 34),
}

for name, (e, c, lens) in SHOTS.items():
    if args and name not in args:
        continue
    camera.lens = lens
    eye.location = e
    eye.rotation_euler = (c - e).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = OUT + "\\castle2_" + name + ".png"
    bpy.ops.render.render(write_still=True)
    print("shot", name)
