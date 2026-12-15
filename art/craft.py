"""Craft district of the City of Aster: #19 Smithy, #20 Artisans' Workshop, #21 Armoury, in TRUE WORLD COORDINATES:
one FBX (out/craft.fbx), insert at the world origin like foundation.fbx. Each building is built in its plot's local frame
(origin at the plot centre on the plot floor, front door towards local -Y = the plot's door side) and placed by plots.json.
Mesh groups per building (prefix Smithy_, Workshop_, Armoury_; each rolls over to a new mesh before 15000 triangles):
  <B>_Stone_*  <B>_Body_*            collide   walls, plinths, floors, steps, stairs, lofts, frames
  <B>_Roof  <B>_Props  <B>_Glow      no collide; <B>_Props_*_Banner are flat emblem banners
  <B>_Seat_n (seat top 2.2 over the floor), <B>_Counter_n, <B>_Station_n   furniture for game code
  <B>_NPC_n                          0.5 stud standing-spot markers, no collide"""
import json
import math

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\craft_lib.py").read(), globals())
exec(open(ART + r"\craft_props.py").read(), globals())
exec(open(ART + r"\craft_build.py").read(), globals())

smithy()
workshop()
armoury()
ASSETS = BUILT
publish(ASSETS, 0)
SOLIDS = None
_total, _count, _per = 0, 0, {}
for _o in bpy.data.collections["fae_kit"].objects:
    _o.data.calc_loop_triangles()
    _t = len(_o.data.loop_triangles)
    _total += _t
    _count += 1
    _k = _o.name.split("_")[0]
    _per[_k] = _per.get(_k, 0) + _t
    assert _t < 15000, (_o.name, _t)
print(f"CRAFT {_count} meshes, {_total} triangles, per building {_per}")
