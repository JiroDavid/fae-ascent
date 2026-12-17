"""Bakes the Forge Smithy pieces and exports one FBX. Run forge_smithy.py first.
blender.exe -b --factory-startup --python art/forge_smithy_export.py"""
import sys

import bpy

ART = r"E:\Roblox Games\anime-fighter\art"
OUT = ART + r"\out"
sys.path.insert(0, ART)
import kit_bake

bpy.ops.wm.open_mainfile(filepath=OUT + r"\forge_smithy_raw.blend")
bpy.ops.object.select_all(action="DESELECT")
names = []
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    if o.name != "Forge_Smithy_Glow":
        bpy.context.view_layer.objects.active = o
        info = kit_bake.bake(o, OUT + "\\forge_smithy_" + o.name + ".png")
        print(o.name, info)
    o.select_set(True)
    names.append(o.name)
from mathutils import Matrix, Vector
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    pts = [Vector(c) for c in o.bound_box]
    centre = sum(pts, Vector()) / 8.0
    o.data.transform(Matrix.Translation(-centre))
    o.location = centre
for o in bpy.data.objects:
    o.select_set(o.type == "MESH")
bpy.ops.export_scene.fbx(filepath=OUT + r"\Forge_Smithy.fbx", use_selection=True, object_types={"MESH"},
                         global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
                         axis_forward="-Z", axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True,
                         mesh_smooth_type="FACE", use_triangles=True, colors_type="NONE", add_leaf_bones=False,
                         bake_anim=False, path_mode="COPY", embed_textures=True)
print("EXPORTED", names)
