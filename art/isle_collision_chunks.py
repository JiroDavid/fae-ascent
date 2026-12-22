"""Collision chunks for the Aster island sections whose convex-decomposition hull floats above the streets.
A section mesh is about 300 x 650 studs, and Roblox's PreciseConvexDecomposition of one whole section bridges the street
channels by up to 4 studs, so players walked on air over Main Street, Forge Lane and Garden Lane. This cuts the same faces
into a grid of small pieces (faces assigned by their centre, nothing re-shaped) so each piece gets its own decomposition
that hugs the rock. Studio keeps the original section for rendering (CanCollide off) and uses the pieces, invisible, to
collide.
blender -b art/out/isle_baked.blend --python art/isle_collision_chunks.py -- IslandTest_Sec18[,IslandTest_Sec14,...] [cell]
writes art/out/isle_col_<names>.fbx and art/out/isle_col_<names>.json (piece name -> Studio centre and size).
"""
import bpy, bmesh, sys, os, json
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
NAMES = ARGS[0].split(",")
CELL = float(ARGS[1]) if len(ARGS) > 1 else 24.0
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

coll = bpy.data.collections.new("chunks")
bpy.context.scene.collection.children.link(coll)
made = []
for name in NAMES:
    src = bpy.data.objects[name]
    bm = bmesh.new()
    bm.from_mesh(src.data)
    bm.transform(src.matrix_world)
    bm.faces.ensure_lookup_table()
    lo = Vector((min(v.co.x for v in bm.verts), min(v.co.y for v in bm.verts), 0))
    cells = {}
    for f in bm.faces:
        c = f.calc_center_median()
        key = (int((c.x - lo.x) // CELL), int((c.y - lo.y) // CELL))
        cells.setdefault(key, []).append(f)
    short = name.replace("IslandTest_", "")
    for (i, j), faces in sorted(cells.items()):
        nb = bmesh.new()
        vmap = {}
        for f in faces:
            vs = []
            for v in f.verts:
                if v.index not in vmap:
                    vmap[v.index] = nb.verts.new(v.co)
                vs.append(vmap[v.index])
            try:
                nb.faces.new(vs)
            except ValueError:
                pass
        me = bpy.data.meshes.new(f"{short}_C{i}_{j}")
        nb.to_mesh(me)
        nb.free()
        ob = bpy.data.objects.new(me.name, me)
        coll.objects.link(ob)
        made.append(ob)
    bm.free()
    print("SECTION", name, "pieces", len(cells))

data = {}
for ob in made:
    vs = [v.co for v in ob.data.vertices]
    lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    c, d = (lo + hi) / 2, hi - lo
    # Blender (x, y, z) -> Studio (-x, z, y), the same mapping the section meshes were exported with
    data[ob.name] = [round(-c.x, 3), round(c.z, 3), round(c.y, 3), round(d.x, 3), round(d.z, 3), round(d.y, 3)]

tag = "_".join(n.replace("IslandTest_", "") for n in NAMES)
bpy.ops.object.select_all(action="DESELECT")
for ob in made:
    ob.select_set(True)
bpy.context.view_layer.objects.active = made[0]
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, f"isle_col_{tag}.fbx"), use_selection=True, object_types={"MESH"},
                         global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
                         axis_forward="-Z", axis_up="Y", bake_space_transform=True, mesh_smooth_type="FACE",
                         use_triangles=True, add_leaf_bones=False, bake_anim=False)
json.dump(data, open(os.path.join(OUT, f"isle_col_{tag}.json"), "w"))
print("EXPORTED", len(made))
