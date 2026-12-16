"""Density pass job 5 (rows5) previews on the island and foundation with the Guild Hall, Cathedral and civic halls beside
them, everything in world coordinates. blender.exe -b --factory-startup --python art/preview_rows5.py -- [shot ...]
Needs out/foundation_island_ref.blend, out/foundation_baked.blend and out/rows5_baked.blend."""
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
PLOTS = {p["id"]: p for p in json.load(open(ART + r"\plan\density_plots.json"))["plots"]}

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
for extra in ("guildhall", "cathedral", "civic"):
    load(ART + "\\out\\" + extra + "_baked.blend")
load(ART + r"\out\rows5_baked.blend", ("_NPC_",))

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


def at(pid, x, y, z):
    """Plot-local studs (front door towards -y); quarter-turn yaws snapped as rows5_lib does, row K keeps its exact yaw."""
    p = PLOTS[pid]
    q = round(p["yaw"] / (math.pi / 2)) * (math.pi / 2)
    yaw = q if abs(p["yaw"] - q) < 0.01 else p["yaw"]
    c, s = math.cos(yaw), math.sin(yaw)
    return Vector((p["centre"][0] + c * x - s * y, p["centre"][1] + s * x + c * y, p["floor"] + z))


# name: (plot, eye, look-at, lens), in plot-local studs
SHOTS = {
    "rowK_west": (85, (26, -24, 7), (-16, 0, 13), 20),
    "rowK_east": (88, (-24, -24, 7), (16, 0, 13), 20),
    "rowL_a": (89, (-22, -22, 7), (16, 0, 12), 20),
    "rowL_b": (92, (22, -22, 7), (-16, 0, 12), 20),
    "rowM_a": (93, (24, -22, 7), (-16, 0, 12), 20),
    "rowM_b": (96, (-22, -22, 7), (16, 0, 12), 20),
    "in87": (87, (8.0, -5.8, 8.5), (-8.0, 6.0, 4.5), 16),
    "in93": (93, (6.5, -5.8, 8.5), (-9.0, 6.0, 4.5), 16),
}

for name, (pid, e, c, lens) in SHOTS.items():
    if args and name not in args:
        continue
    e, c = at(pid, *e), at(pid, *c)
    camera.lens = lens
    eye.location = e
    eye.rotation_euler = (c - e).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = OUT + "\\rows5_" + name + ".png"
    bpy.ops.render.render(write_still=True)
    print("shot", name)
