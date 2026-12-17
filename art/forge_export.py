"""Bakes and exports a Forge kit from a raw .blend: every mesh except *_Glow is baked, each piece gets its own origin at its
bounds centre so the importer keeps the layout, then all meshes are exported as one FBX.
blender.exe -b --factory-startup --python art/forge_export.py -- raw.blend Name   (writes out/<Name>.fbx)"""
import sys

import bpy
from mathutils import Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
OUT = ART + r"\out"
sys.path.insert(0, ART)
import kit_bake

raw, name = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.open_mainfile(filepath=OUT + "\\" + raw)
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
for o in meshes:
    if not o.name.endswith("_Glow"):
        bpy.context.view_layer.objects.active = o
        print(o.name, kit_bake.bake(o, OUT + "\\" + name + "_" + o.name + ".png"))
for o in meshes:
    pts = [Vector(c) for c in o.bound_box]
    centre = sum(pts, Vector()) / 8.0
    o.data.transform(Matrix.Translation(-centre))
    o.location = centre
for o in bpy.data.objects:
    o.select_set(o.type == "MESH")
bpy.ops.export_scene.fbx(filepath=OUT + "\\" + name + ".fbx", use_selection=True, object_types={"MESH"},
                         global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
                         axis_forward="-Z", axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True,
                         mesh_smooth_type="FACE", use_triangles=True, colors_type="NONE", add_leaf_bones=False,
                         bake_anim=False, path_mode="COPY", embed_textures=True)
print("EXPORTED", [o.name for o in meshes])
