"""THE SWORD ACADEMY of the City of Aster, in TRUE WORLD COORDINATES: one FBX (out/swordacad.fbx), insert at the world origin.
Copied from Jiro's design sheet (NEW/academies_design_sheet.png, right half): a curtain-walled fortress with square corner
bastions and a twin-towered gatehouse, the main training hall with heavy dormer gables at the back of the yard, an armoury with
a forge chimney and an open arms shed, half-timbered barracks, trainee quarters, the master's house, a mess hall, the stables
with a paddock, and a sand sparring ground with an octagonal duelling ring, a fenced practice ring, straw quintains, archery
butts, sword racks and a great sword monument. Orange roofs (CITY_ORANGE), red banners with crossed swords.

Compound frame (MA): origin Blender (851, 15) on the terrace floor z 113.5, turned -90 degrees, so
  local -Y = world WEST: the MAIN GATE, facing the Lantern Garden      local +Y = world EAST (sea side): the Training Hall
  local +X = world SOUTH: the small gate towards Main Street, the Stables (#27) stay outside this wall
  local -X = world NORTH (Harbour Road side): Master's House, Barracks, Armoury and Forge
Footprint 188 x 125 studs (Blender x 757..945, y -47.7..77.7). Every part is built in its own frame (front towards local -Y).
Colours only from city_palette.py. Mesh groups per part (each rolls to a new mesh before 15000 triangles):
  SwordAcad_<Part>_Stone_* / _Body_*  collide      walls, floors, steps, stairs, decks, frames, fences
  SwordAcad_<Part>_Roof* / _Props* / _Glow*   no collide;  SwordAcad_<Part>_Props_<name>_Banner  swappable banners
  SwordAcad_<Part>_Seat_<n>  _Bed_<n>  _Counter_<n>  _Stall_<n>  _Station_<n>  _NPC_<n> (0.5 stud markers, no collide)"""
import math
import sys

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\craft_lib.py").read(), globals())
exec(open(ART + r"\craft_props.py").read(), globals())
exec(open(ART + r"\craft_build.py").read(), globals())
exec(open(ART + r"\housesb_lib.py").read(), globals())
exec(open(ART + r"\swordacad_lib.py").read(), globals())
exec(open(ART + r"\swordacad_build.py").read(), globals())

PARTS = ["walls", "gate", "southgate", "yard", "hall", "barracks", "master", "armoury", "stables", "trainees", "mess"]
ONLY = next((a[5:].split(",") for a in sys.argv if a.startswith("only=")), PARTS)
for key in PARTS:
    if key not in ONLY:
        continue
    globals()["build_" + key]()
    if key == "yard":
        _all = A.groups
        A.groups = lambda: [(n, g) for n, g in _all() if "Stone_Base" not in n]
    defight()
    facefix()

ASSETS = BUILT
publish(ASSETS, 0)
SOLIDS = None
_total, _count, _per = 0, 0, {}
for _o in bpy.data.collections["fae_kit"].objects:
    _o.data.calc_loop_triangles()
    _t = len(_o.data.loop_triangles)
    _total += _t
    _count += 1
    _k = _o.name.split("_")[1]
    _per[_k] = _per.get(_k, 0) + _t
    assert _t < 15000, (_o.name, _t)
_lo = [min((_o.matrix_world @ Vector(c))[i] for _o in bpy.data.collections["fae_kit"].objects for c in _o.bound_box) for i in range(3)]
_hi = [max((_o.matrix_world @ Vector(c))[i] for _o in bpy.data.collections["fae_kit"].objects for c in _o.bound_box) for i in range(3)]
print("SWORDACAD bounds", [round(v, 2) for v in _lo], [round(v, 2) for v in _hi])
print(f"SWORDACAD {_count} meshes, {_total} triangles, per part {_per}")
