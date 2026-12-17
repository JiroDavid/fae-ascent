"""Bakes AO, edge wear and grain into the Forge stair kit and renders it again.
blender.exe -b --factory-startup --python art/forge_stairs_bake.py   (run forge_stairs.py first)"""
import math
import sys

import bpy
from mathutils import Vector

ART = r"E:\Roblox Games\anime-fighter\art"
OUT = ART + r"\out"
sys.path.insert(0, ART)
import kit_bake

bpy.ops.wm.open_mainfile(filepath=OUT + r"\forge_stairs_raw.blend")
objs = [o for o in bpy.data.objects if o.type == "MESH" and (o.name in ("Forge_Stair_Flight", "Forge_Stair_Landing") or "_Boulder_" in o.name)]
for o in objs:
    bpy.context.view_layer.objects.active = o
    info = kit_bake.bake(o, OUT + "\\forge_stairs_" + o.name + ".png")
    print(o.name, info)
bpy.ops.wm.save_as_mainfile(filepath=OUT + r"\forge_stairs_baked.blend")
exec(open(ART + r"\forge_stairs.py").read().split("def run():")[0].split("def render():")[0] if False else "")
