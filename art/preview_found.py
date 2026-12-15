"""Foundation previews: island + plaza + foundation set in world coordinates.
blender.exe -b --factory-startup --python art/preview_found.py -- [tag] [shot ...]
Needs out/foundation_island_ref.blend (plan/bake_terrain.py), out/plaza_baked.blend and out/foundation_baked.blend."""
import os
import sys

import bpy
from mathutils import Vector

ART = r"E:\Roblox Games\anime-fighter\art"
OUT = ART + r"\out\preview"
os.makedirs(OUT, exist_ok=True)
args = [x for x in sys.argv[sys.argv.index("--") + 1:] if not x.startswith("--")] if "--" in sys.argv else []
tag = args[0] if args else "foundation"
PLAZA_AT = Vector((-300.0, -25.0, 173.0815))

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
load(ART + r"\out\plaza_baked.blend", PLAZA_AT)
load(ART + r"\out\foundation_baked.blend")

me = bpy.data.meshes.new("sea")
me.from_pydata([(-4000, -4000, 0.0), (4000, -4000, 0.0), (4000, 4000, 0.0), (-4000, 4000, 0.0)], [], [(0, 1, 2, 3)])
col = me.color_attributes.new("col", "FLOAT_COLOR", "CORNER")
for d in col.data:
    d.color = (0.09, 0.22, 0.33, 1.0)
sea = bpy.data.objects.new("sea", me)
scene.collection.objects.link(sea)

scene.render.engine = "BLENDER_WORKBENCH"
shading = scene.display.shading
shading.light, shading.color_type = "STUDIO", "VERTEX"
shading.show_cavity, shading.cavity_type = True, "BOTH"
shading.show_shadows, shading.shadow_intensity = False, 0.3
shading.background_type = "VIEWPORT"
shading.background_color = (0.55, 0.68, 0.82)
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x, scene.render.resolution_y = 1600, 900
camera = bpy.data.cameras.new("eye")
camera.clip_start, camera.clip_end = 0.5, 30000
eye = bpy.data.objects.new("eye", camera)
scene.collection.objects.link(eye)
scene.camera = eye

# name: (look-at point, direction from the point to the camera, distance, lens). Map north is -Y; east is +X.
SHOTS = {
    "overview": ((250, -20, 120), (0.55, 0.95, 0.8), 2900, 38),
    "castle": ((-770, -20, 225), (0.75, 0.8, 0.62), 720, 35),
    "gate": ((903, -300, 112), (0.45, -1.0, 0.42), 330, 35),
    "harbour": ((1080, 230, 60), (0.15, 1.0, 0.55), 760, 35),
    "street": ((520, -110, 130), None, None, 24),
    "plots": ((420, -140, 125), (0.12, 0.35, 1.0), 520, 35),
}
import json  # noqa: E402
LAYOUT = json.load(open(ART + r"\plan\foundation_layout.json"))
_main = next(st for st in LAYOUT["streets"] if st["name"] == "Main Street")["pts"]
_k = len(_main) // 3
STREET_EYE = (_main[_k][0], _main[_k][1] + 6, 0)
SHOTS["street"] = ((_main[_k + 90][0], _main[_k + 90][1], 0), None, None, 24)

for name, (centre, direction, dist, lens) in SHOTS.items():
    if len(args) > 1 and name not in args[1:]:
        continue
    camera.lens = lens
    if direction is None:
        sys.path.insert(0, ART + r"\plan")
        import fterrain as T
        e = Vector((STREET_EYE[0], STREET_EYE[1], T.h(STREET_EYE[0], STREET_EYE[1]) + 6.5))
        c = Vector((centre[0], centre[1], T.h(centre[0], centre[1]) + 5.0))
        eye.location = e
        d = (e - c).normalized()
    else:
        d = Vector(direction).normalized()
        eye.location = Vector(centre) + d * dist
    eye.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = OUT + "\\" + tag + "_" + name + ".png"
    bpy.ops.render.render(write_still=True)
    print("shot", name)
