"""Social set previews (tavern, inn, general store) on the island and foundation, everything in world coordinates.
blender.exe -b --factory-startup --python art/preview_social.py -- [shot ...]
Needs out/foundation_island_ref.blend, out/foundation_baked.blend and out/social_baked.blend."""
import json
import os
import sys

import bpy
from mathutils import Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
OUT = ART + r"\out\preview"
os.makedirs(OUT, exist_ok=True)
args = [x for x in sys.argv[sys.argv.index("--") + 1:] if not x.startswith("--")] if "--" in sys.argv else []
PLOTS = {p["id"]: p for p in json.load(open(ART + r"\plan\plots.json"))["plots"]}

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
load(ART + r"\out\social_baked.blend")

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


def frame_of(pid):
    p = PLOTS[pid]
    return Matrix.Translation((p["centre"][0], p["centre"][1], p["floor"])) @ Matrix.Rotation(p["yaw"], 4, "Z")


# name: (plot, eye, look-at, lens), in plot-local studs (front door towards -y)
SHOTS = {
    "tavern": (12, (52, -78, 44), (0, 0, 16), 30),
    "tavern_in": (12, (-3.5, -13.5, 7.5), (16, 11, 5.5), 16),
    "inn": (17, (-58, -82, 44), (0, 0, 18), 30),
    "inn_in": (17, (17, -12.5, 9.5), (-22, 8, 8.0), 16),
    "store": (18, (40, -58, 30), (0, 0, 14), 30),
    "store_in": (18, (-15, -9.5, 7.5), (12, 6, 4.5), 16),
}

for name, (pid, e, c, lens) in SHOTS.items():
    if args and name not in args:
        continue
    m = frame_of(pid)
    e, c = m @ Vector(e), m @ Vector(c)
    camera.lens = lens
    eye.location = e
    eye.rotation_euler = (c - e).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = OUT + "\\social_" + name + ".png"
    bpy.ops.render.render(write_still=True)
    print("shot", name)
