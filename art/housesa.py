"""Tier 3 houses of the City of Aster, set A, in TRUE WORLD COORDINATES: one FBX (out/housesa.fbx), insert at the world origin.
  #28 Herbalist's Cottage      Herbalist_*      stone cottage, steep roof with dormers, a glasshouse of glowing herbs, drying racks
  #29 Scholar's House          Scholar_*        jettied gable to the street, an oriel, a round observatory turret with a teal dome
  #30 Tower House              TowerHouse_*     a hall under cross gables and a tall square tower with a teal pyramid and balcony
  #31 Twin-Gable Family House  TwinGable_*      two street gables, a porch carrying a balcony, a central chimney
  #32 Wine Merchant's House    WineMerchant_*   arcaded tasting room, hipped roof, a front gallery, casks and a cellar hatch
  #33 Old Adventurer's House   OldAdventurer_*  broad stout house with a trophy gable, weapon racks and a training yard
  #34 Bakery House             Bakery_*         shopfront with an awning, a domed bread oven and its tall chimney
Colours come only from city_palette.py. Local frame of each: origin at the plot centre on the plot floor, front door towards
local -Y; ground floor FL = 1.5 over the plot floor.
Mesh groups (each rolls over to a new mesh before 15000 triangles):
  <B>_Stone_*  <B>_Body_*              collide    walls, plinths, floors, steps, linings, stairs, lofts, frames
  <B>_Roof*, <B>_Props*, <B>_Glow*     no collide
  <B>_Seat_<n>     one chair, stool or bench each, seat top 2.2 above its floor (no collide, game code makes them sittable)
  <B>_Bed_<n>      beds (no collide)
  <B>_Counter_<n>  counters and tables that matter (collide)
  <B>_NPC_<n>      0.5 stud markers where NPCs stand (no collide, hide in game)"""
import sys

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\craft_lib.py").read(), globals())
exec(open(ART + r"\craft_props.py").read(), globals())
exec(open(ART + r"\craft_build.py").read(), globals())
exec(open(ART + r"\housesa_lib.py").read(), globals())
exec(open(ART + r"\housesa_1.py").read(), globals())
exec(open(ART + r"\housesa_2.py").read(), globals())

HOUSES = (("herbalist", herbalist), ("scholar", scholar), ("tower", tower_house), ("twin", twin_gable),
          ("wine", wine_merchant), ("adventurer", old_adventurer), ("bakery", bakery))
ONLY = next((a[5:].split(",") for a in sys.argv if a.startswith("only=")), [k for k, _ in HOUSES])
for key, fn in HOUSES:
    if key in ONLY:
        fn()
        if "nodefight" not in sys.argv:
            defight(300)
            defight(120)  # a second run starts with fresh shift budgets and frees the pieces the first left stuck
        report_fit()

publish(BUILT, 0)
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
print(f"HOUSESA {_count} meshes, {_total} triangles, per house {_per}")
