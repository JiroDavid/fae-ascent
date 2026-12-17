import bpy
OUT = r"E:\Roblox Games\anime-fighter\art\out\Forge_Stairs.fbx"
bpy.ops.wm.open_mainfile(filepath=r"E:\Roblox Games\anime-fighter\art\out\forge_stairs_baked.blend")
bpy.ops.object.select_all(action='DESELECT')
names = []
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith("Forge_Stair") or (o.type == 'MESH' and o.name.startswith("Boulder")):
        o.select_set(True)
        names.append(o.name)
print("EXPORTING", names)
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, object_types={'MESH'},
  global_scale=1.0, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS',
  axis_forward='-Z', axis_up='Y', bake_space_transform=True, use_mesh_modifiers=True,
  mesh_smooth_type='FACE', use_triangles=True, colors_type='NONE', add_leaf_bones=False,
  bake_anim=False, path_mode='COPY', embed_textures=True)
for o in bpy.data.objects:
    if o.type == 'MESH' and o.select_get():
        print(o.name, len(o.data.polygons) * 1, "polys", [round(v, 2) for v in o.dimensions])
