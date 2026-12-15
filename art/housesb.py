"""Tier 3 houses of the City of Aster, set B, in TRUE WORLD COORDINATES: one FBX (out/housesb.fbx), insert at the world origin.
  #35 Carpenter's House     Carpenter_*      stone and jettied half timber, dormers, a great outside chimney, a workshop lean-to
  #36 Garden Villa          Villa_*          limestone villa, an arcaded loggia with a balcony, a round teal-capped tower, a pergola garden
  #37 Captain's House       Captain_*        cross-gabled, an oriel bay over the door, a widow's walk with a telescope, a flagstaff
  #38 Merchant's Townhouse  Townhouse_*      tall and narrow, two jetties, a steep street gable with a crane beam, a shop awning
  #39 Fisherman's Cottage   Fisherman_*      long low timber cottage with a catslide roof, a net shed, a boat, drying racks
  #40 Keeper's Cottage      KeeperCottage_*  thick stone cottage by the Lighthouse with a round lantern tower and a mana beacon
Colours come only from city_palette.py. Each house is built in its plot's local frame (origin at the plot centre on the plot
floor, front door towards local -Y) and placed by plots.json.
Mesh groups (each rolls over to a new mesh before 15000 triangles):
  <B>_Stone_*  <B>_Body_*        collide     walls, footings, floors, steps, stairs, decks, frames, railings
  <B>_Roof*  <B>_Props*  <B>_Glow*   no collide
  <B>_Seat_<n>   chairs, stools, benches (seat top 2.2 over their floor)     <B>_Bed_<n>   beds
  <B>_Counter_<n>  tables, worktops, counters that matter to game code     <B>_NPC_<n>   0.5 stud standing spots, no collide"""
import math
import sys

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\craft_lib.py").read(), globals())
exec(open(ART + r"\craft_props.py").read(), globals())
exec(open(ART + r"\craft_build.py").read(), globals())
exec(open(ART + r"\housesb_lib.py").read(), globals())
exec(open(ART + r"\housesb_build.py").read(), globals())

ONLY = next((a[5:].split(",") for a in sys.argv if a.startswith("only=")), ["carpenter", "villa", "captain", "townhouse", "fisherman", "keeper"])
FITS = []
for key in ("carpenter", "villa", "captain", "townhouse", "fisherman", "keeper"):
    if key not in ONLY:
        continue
    globals()[key]()
    defight()
    facefix()
    lo = local_bounds()
    p = PLOTS[A.plot]
    c = M @ Vector(((lo[0] + lo[3]) / 2, (lo[1] + lo[4]) / 2, 0))
    w, d = lo[3] - lo[0], lo[4] - lo[1]
    print(f"FIT {A.name} plot {A.plot} local x {lo[0]:.2f}..{lo[3]:.2f} y {lo[1]:.2f}..{lo[4]:.2f} z {lo[2]:.2f}..{lo[5]:.2f}"
          f" (limits x +-{p['w'] / 2 - 2} y +-{p['d'] / 2 - 2} top {p['max_height']})")
    FITS.append(f"FITBOX {A.plot} {c.x - w / 2:.3f} {c.y - d / 2:.3f} {c.x + w / 2:.3f} {c.y + d / 2:.3f} {p['floor'] + lo[2]:.3f} "
                f"{p['floor'] + lo[5]:.3f} {math.degrees(p['yaw']):.3f}")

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
for _f in FITS:
    print(_f)
print(f"HOUSESB {_count} meshes, {_total} triangles, per building {_per}")
