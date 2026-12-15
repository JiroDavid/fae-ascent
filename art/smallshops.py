"""Tier 2 small buildings of the City of Aster in TRUE WORLD COORDINATES: one FBX (out/smallshops.fbx), insert at the
world origin like foundation.fbx. Colours come only from city_palette.py.
  #14 Apothecary            Apothecary_*  narrow tall limestone shop, timber storey, round herb tower with a teal cone,
                                          bottle windows, potion lantern, herb garden
  #16 Tailor and Outfitter  Tailor_*      podium shop, timber shopfront with display windows and mannequins, striped
                                          awnings, jettied storey, spool gable
  #27 Stables               Stables_*     stone stable block, six stalls, hay loft, cupola, fenced paddock with a wide gate
  #26 Gate Guard Barracks   Barracks_*    stone hall, crenellated tower, crest pediment, bunks and mess, walled drill yard
Local frame of each: origin at the plot centre on the plot floor (plots.json), front door towards local -Y.
Mesh groups (each rolls over to a new mesh before 15000 triangles):
  <B>_Stone_*  <B>_Body_*                 collide    walls, floors, steps, linings, lofts, stalls frames, fences
  <B>_Roof*, <B>_Props*, <B>_Glow*        no collide; <B>_Props_*_Banner are flat emblem banners and flags
  <B>_Seat_<n>   seat top 2.2 over its floor     <B>_Counter_<n>  counters and desks (collide)
  <B>_Bed_<n>    one bunk tier each (no collide) <B>_Stall_<n>    one horse stall each (no collide)
  <B>_Station_<n> work pieces (cauldron, dais, wheel)  <B>_NPC_<n>  0.5 stud standing-spot markers (no collide)
blender.exe -b --factory-startup --python art/build.py -- smallshops [only=apothecary,tailor,stables,barracks]"""
import math
import sys

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\craft_lib.py").read(), globals())
exec(open(ART + r"\craft_props.py").read(), globals())
exec(open(ART + r"\craft_build.py").read(), globals())
exec(open(ART + r"\smallshops_kit.py").read(), globals())
exec(open(ART + r"\smallshops_build.py").read(), globals())

ONLY = next((a[5:].split(",") for a in sys.argv if a.startswith("only=")), ["apothecary", "tailor", "stables", "barracks"])
for key, fn in (("apothecary", apothecary), ("tailor", tailor), ("stables", stables), ("barracks", barracks)):
    if key not in ONLY:
        continue
    fn()
    defight()
    defight(60)
    lo = local_bounds()
    p = PLOTS[A.plot if hasattr(A, "plot") else {"apothecary": 14, "tailor": 16, "stables": 27, "barracks": 26}[key]]
    c = M @ Vector(((lo[0] + lo[3]) / 2, (lo[1] + lo[4]) / 2, 0))
    w, d = lo[3] - lo[0], lo[4] - lo[1]
    print(f"FIT {A.name} plot {p['id']} local x {lo[0]:.2f}..{lo[3]:.2f} y {lo[1]:.2f}..{lo[4]:.2f} z {lo[2]:.2f}..{lo[5]:.2f}"
          f" (limits x +-{p['w'] / 2 - 2} y +-{p['d'] / 2 - 2} top {p['max_height']})")
    print(f"FITBOX {p['id']} {c.x - w / 2:.3f} {c.y - d / 2:.3f} {c.x + w / 2:.3f} {c.y + d / 2:.3f} {p['floor'] + lo[2]:.3f} {p['floor'] + lo[5]:.3f} {math.degrees(p['yaw']):.3f}")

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
print(f"SMALLSHOPS {_count} meshes, {_total} triangles, per building {_per}")
