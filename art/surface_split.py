"""Aster surfaces pass (2026-12-20): every structural mesh of a baked Aster set is cut into one mesh per surface kind
(stone, plaster, timber, roof tile, metal, cloth) so Studio can give each a real material (Limestone, ClayRoofTiles, Wood ...)
and a palette tint instead of one flat atlas texel. Objects with a single kind are not exported: Studio recolours them in place.
Run: blender -b <set>_baked.blend -P surface_split.py -- <SetName>
Writes art/out/surf_<set>.fbx (pieces only) and art/out/surf_<set>.json (recolours, pieces with offsets in Roblox axes)."""
import colorsys
import json
import os
import re
import sys

import bmesh
import bpy
from mathutils import Vector

ART = r"E:\Roblox Games\anime-fighter\art"
sys.path.insert(0, ART)
from surface_classify import family  # noqa: E402

SET = sys.argv[sys.argv.index("--") + 1]
# --only <prefix>: split just the objects whose name starts with prefix (a building missed by an earlier run)
ONLY = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
OUT = os.path.join(ART, "out")
SKIP = re.compile(r"(_Props(?!_Spires|_Tracery)|NPC|Seat|_Bed|Counter|Glow|Water|Floor|Plots|Boat|Bench|Lamp(?!maker|Keeper)|Trough|Fence|Banner|Leaves|Petal|Bark|Green|Tip|Crown)")
ROOFY = re.compile(r"(Roof|Spire|Dome|Turret|Cone)")
MERGE = 0.006

# kind: (material, variant, brightness gain, saturation gain), tuned at eye level in Studio on Rows1
MAT = {
    "stone": ("Limestone", "", 1.3, 1.0),
    "trim": ("Limestone", "", 1.3, 1.0),
    "stonedark": ("Sandstone", "", 1.3, 1.0),
    "plaster": ("Sandstone", "", 1.3, 1.1),
    "paint": ("Sandstone", "", 1.3, 1.0),
    "terra": ("ClayRoofTiles", "", 1.4, 1.0),
    "orange": ("ClayRoofTiles", "", 1.4, 1.0),
    "teal": ("RoofShingles", "", 1.3, 1.0),
    "greenroof": ("RoofShingles", "", 1.3, 1.0),
    "brownroof": ("RoofShingles", "", 1.35, 1.0),
    "timber": ("Wood", "", 1.55, 1.0),
    "timberdark": ("Wood", "", 1.55, 1.0),
    "floor": ("WoodPlanks", "", 1.55, 1.0),
    "navy": ("Fabric", "", 1.3, 1.0),
    "wine": ("Fabric", "", 1.3, 1.0),
    "gold": ("Metal", "", 1.35, 1.0),
    "iron": ("Metal", "", 1.6, 1.0),
    "lawn": ("Grass", "", 1.2, 1.0),
    "misc": ("Sandstone", "", 1.3, 1.0),
    "steel": ("Metal", "", 1.3, 0.12),
    "steeledge": ("Metal", "", 1.3, 0.08),
    "steelfuller": ("Metal", "", 1.15, 0.15),
}
# the Oath Blade was painted in stone swatches (aster_monument.py STEEL = STONE[2]) and read tan; above its base slab it is steel
STEEL_OF = {"stone": "steel", "trim": "steeledge", "stonedark": "steelfuller"}

img = next(i for i in bpy.data.images if i.name.endswith("Palette") and i.size[0] > 0)
W, H = img.size
PX = list(img.pixels)


def texel(u, v):
    x, y = min(W - 1, max(0, int(u * W))), min(H - 1, max(0, int(v * H)))
    i = (y * W + x) * 4
    return (PX[i], PX[i + 1], PX[i + 2])


FAM = {}


def kind(obj_name, rgb, nz):
    if rgb not in FAM:
        FAM[rgb] = family(rgb)[0]
    f = FAM[rgb]
    roofy = bool(ROOFY.search(obj_name))
    if f in ("terra", "orange", "teal", "greenroof") and not roofy:
        if f == "teal":
            return "teal"
        return "paint"
    if f in ("timber", "timberdark"):
        if roofy and nz > 0.2:
            return "brownroof"
        if nz > 0.7:
            return "floor"
    return f


def rbx(v):
    return [round(-v.x, 4), round(v.z, 4), round(v.y, 4)]


def bbox(obj_mw, verts):
    pts = [obj_mw @ v.co for v in verts]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


col = bpy.data.collections["fae_kit"]
surf = bpy.data.collections.new("surf_kit")
bpy.context.scene.collection.children.link(surf)
report = {"set": SET, "recolour": {}, "split": {}, "skipped": []}
pieces_n = 0
for obj in list(col.objects):
    if ONLY and not obj.name.startswith(ONLY):
        continue
    if obj.type != "MESH" or SKIP.search(obj.name):
        report["skipped"].append(obj.name)
        continue
    me = obj.data
    uv = me.uv_layers.active
    groups = {}
    zmin = min((obj.matrix_world @ v.co).z for v in me.vertices) if me.vertices else 0.0
    for p in me.polygons:
        rgb = tuple(round(c, 4) for c in texel(*uv.data[p.loop_indices[0]].uv))
        nz = (obj.matrix_world.to_3x3() @ p.normal).normalized().z
        k = kind(obj.name, rgb, nz)
        if obj.name == "Monument_Blade" and k in STEEL_OF and (obj.matrix_world @ p.center).z - zmin > 0.7:
            k = STEEL_OF[k]
        g = groups.setdefault(k, {"faces": [], "area": 0.0, "rgb": [0.0, 0.0, 0.0]})
        g["faces"].append(p.index)
        g["area"] += p.area
        for i in range(3):
            g["rgb"][i] += rgb[i] * p.area
    total = sum(g["area"] for g in groups.values()) or 1.0
    for k in sorted(groups, key=lambda k: groups[k]["area"]):
        if len(groups) > 1 and groups[k]["area"] / total < MERGE:
            big = max((x for x in groups if x != k), key=lambda x: groups[x]["area"])
            for key in ("faces",):
                groups[big][key] += groups[k][key]
            groups[big]["area"] += groups[k]["area"]
            del groups[k]

    def entry(k, g):
        mat, var, gain, sat = MAT[k]
        a = g["area"] or 1.0
        h, s_, v = colorsys.rgb_to_hsv(*[g["rgb"][i] / a for i in range(3)])
        c = colorsys.hsv_to_rgb(h, min(1.0, s_ * sat), min(1.0, v * gain))
        return {"material": mat, "variant": var, "color": "%02X%02X%02X" % tuple(int(round(v * 255)) for v in c), "kind": k}

    if len(groups) == 1:
        k, g = next(iter(groups.items()))
        report["recolour"][obj.name] = entry(k, g)
        continue
    lo, hi = bbox(obj.matrix_world, me.vertices)
    centre = (lo + hi) / 2
    rec = {"size": rbx(hi - lo), "pieces": []}
    rec["size"] = [abs(v) for v in rec["size"]]
    for k, g in groups.items():
        bm = bmesh.new()
        bm.from_mesh(me)
        keep = set(g["faces"])
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in keep], context="FACES")
        nm = obj.name + "__" + k
        md = bpy.data.meshes.new(nm)
        bm.to_mesh(md)
        bm.free()
        o2 = bpy.data.objects.new(nm, md)
        o2.matrix_world = obj.matrix_world.copy()
        surf.objects.link(o2)
        plo, phi = bbox(o2.matrix_world, md.vertices)
        e = entry(k, g)
        e["name"] = nm
        e["offset"] = rbx((plo + phi) / 2 - centre)
        e["size"] = [abs(v) for v in rbx(phi - plo)]
        rec["pieces"].append(e)
        pieces_n += 1
    report["split"][obj.name] = rec

print("SURF", SET, "recolour", len(report["recolour"]), "split", len(report["split"]), "pieces", pieces_n, "skipped", len(report["skipped"]))
kinds = {}
for r in report["recolour"].values():
    kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
for r in report["split"].values():
    for p in r["pieces"]:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
print("KINDS", json.dumps(kinds))
with open(os.path.join(OUT, "surf_" + SET + ".json"), "w") as f:
    json.dump(report, f)
if pieces_n and "--nofbx" not in sys.argv:
    bpy.ops.object.select_all(action="DESELECT")
    for o in surf.objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = surf.objects[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "surf_" + SET + ".fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False, path_mode="AUTO",
                             embed_textures=False)
    print("EXPORTED", os.path.join(OUT, "surf_" + SET + ".fbx"))
