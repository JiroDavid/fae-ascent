"""Writes the mesh centre (bounding box middle, Blender coords) of every Forge lava kit object to
art/out/forge_lava/centres.json, read into ForgeLava.CENTRES. Run after forge_lava_kit.py (it saves the .blend
before the preview layout moves the pieces).
blender.exe -b "E:\\Roblox Games\\anime-fighter\\art\\out\\forge_lava\\forge_lava_kit.blend" --python art/forge_lava_centres.py"""
import json

import bpy
from mathutils import Vector

OUT = r"E:\Roblox Games\anime-fighter\art\out\forge_lava\centres.json"
res = {}
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith("Lava"):
        continue
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c = (lo + hi) / 2
    res[o.name] = {"centre": [round(c.x, 4), round(c.y, 4), round(c.z, 4)],
                   "size": [round(v, 4) for v in (hi - lo)]}
with open(OUT, "w") as f:
    json.dump(res, f, indent=1)
print("CENTRES", len(res))
