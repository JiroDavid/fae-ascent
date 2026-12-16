"""Collision-only meshes: each building's solid geometry re-cut into small chunks, because Roblox wraps a big
room-shaped mesh in solid blobs but follows a handful of blocks closely. Writes out/colmesh_<set>.fbx.
blender.exe -b --factory-startup --python art/colmesh.py -- <set>:<Prefix>,... [...]"""
import math
import sys

import bmesh
import bpy

ART = r"E:\Roblox Games\anime-fighter\art"
SKIP = ("_Roof", "_Props", "_Glow", "_NPC_", "_Seat_", "_Bed_", "_Stall_", "_Water")
ARGS = sys.argv[sys.argv.index("--") + 1:]
OPT = dict(a.split("=") for a in ARGS if "=" in a)
CHUNK, BLOCKS, TAG = float(OPT.get("chunk", 7)), int(OPT.get("blocks", 10)), OPT.get("tag", "")


def shells(bm):
    seen = set()
    for f in bm.faces:
        if f in seen:
            continue
        seen.add(f)
        group, stack = [f], [f]
        while stack:
            for e in stack.pop().edges:
                for other in e.link_faces:
                    if other not in seen:
                        seen.add(other)
                        group.append(other)
                        stack.append(other)
        yield group


for spec in (a for a in ARGS if "=" not in a):
    name, prefixes = spec.split(":")
    bpy.ops.wm.open_mainfile(filepath=ART + "\\out\\" + name + "_baked.blend")
    coll = bpy.data.collections.new("colmesh")
    bpy.context.scene.collection.children.link(coll)
    made = []
    for prefix in prefixes.split(","):
        cells = {}
        for o in bpy.data.objects:
            if o.type != "MESH" or not o.name.startswith(prefix + "_") or OPT.get("only", "") not in o.name or any(k in o.name for k in SKIP):
                continue
            bm = bmesh.new()
            bm.from_mesh(o.data)
            for faces in shells(bm):
                pts = [o.matrix_world @ v.co for f in faces for v in f.verts]
                mid = [(min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in range(3)]
                key = tuple(math.floor(m / CHUNK) for m in mid)
                cells.setdefault(key, []).append([[tuple(o.matrix_world @ v.co) for v in f.verts] for f in faces])
            bm.free()
        n = 0
        for key in sorted(cells):
            group = cells[key]
            for start in range(0, len(group), BLOCKS):
                verts, faces = [], []
                for shell in group[start:start + BLOCKS]:
                    index = {}
                    for face in shell:
                        ids = []
                        for p in face:
                            if p not in index:
                                index[p] = len(verts)
                                verts.append(p)
                            ids.append(index[p])
                        faces.append(ids)
                n += 1
                me = bpy.data.meshes.new(f"Col_{prefix}_{n}")
                me.from_pydata(verts, [], faces)
                obj = bpy.data.objects.new(me.name, me)
                coll.objects.link(obj)
                made.append(obj)
        print("COLMESH", prefix, n, "chunks")
    bpy.ops.object.select_all(action="DESELECT")
    for o in made:
        o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=ART + "\\out\\colmesh_" + name + TAG + ".fbx", use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
                             axis_forward="-Z", axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True,
                             mesh_smooth_type="FACE", use_triangles=True, colors_type="NONE", add_leaf_bones=False,
                             bake_anim=False)
