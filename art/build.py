"""Headless build: kit, painted bake, one FBX. blender.exe -b --factory-startup --python art/build.py"""
import bpy

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\kit.py").read(), {"__name__": "kit"})
exec(open(ART + r"\paint.py").read(), {"__name__": "paint"})

bpy.ops.object.select_all(action="DESELECT")
for o in bpy.data.collections["fae_kit"].objects:
    o.select_set(True)
bpy.ops.export_scene.fbx(filepath=ART + r"\out\kit.fbx", use_selection=True, object_types={"MESH"},
                         global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
                         axis_forward="-Z", axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True,
                         mesh_smooth_type="FACE", use_triangles=True, colors_type="NONE", add_leaf_bones=False,
                         bake_anim=False, path_mode="COPY", embed_textures=True)
bpy.ops.wm.save_as_mainfile(filepath=ART + r"\out\kit_baked.blend")
print("DONE")
