"""East side filler houses (job H) in TRUE WORLD COORDINATES, split into five sets so each FBX stays small and each build fits the time limit:
out/eastfill1.fbx .. out/eastfill5.fbx (west to east), each inserted at the world origin.
The lots come from plan/eastfill_lots.json (made by plan/eastfill_plan.py from plan/east_layout3.json): one house per lot,
the design that best fits its footprint (sixteen handcrafted designs in eastfill_designs.py, mirrored and varied per lot,
never the same design as a neighbour), the door on the side nearest a road. Roof by kind: red = CITY_TERRA (neutral NPC
housing and shops), orange = CITY_ORANGE (swordsmen, red crossed-swords banners), brown = CITY_TIMBER (unclaimed, no marks).
Mesh groups per house EF<id> (each rolls over to a new mesh before 15000 triangles):
  EF<id>_Stone_*  EF<id>_Body_*                  collide    walls, plinths, floors, steps, frames, decks, furniture bodies
  EF<id>_Roof*  EF<id>_Props*  EF<id>_Glow*         no collide; EF<id>_Props_<name>_Banner are flat banners
  EF<id>_Seat_<n>  seat top 2.2 over its floor     EF<id>_Bed_<n>  beds and bunk tiers     EF<id>_Counter_<n>  tables, counters
  EF<id>_NPC_<n>   0.5 stud standing spots (no collide)
blender.exe -b --factory-startup --python art/build.py -- eastfill1 [only=12,40,...]"""
import math
import sys

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\craft_lib.py").read(), globals())
exec(open(ART + r"\craft_props.py").read(), globals())
exec(open(ART + r"\craft_build.py").read(), globals())
exec(open(ART + r"\housesb_lib.py").read(), globals())
exec(open(ART + r"\eastfill_lib.py").read(), globals())
exec(open(ART + r"\eastfill_designs.py").read(), globals())

SET = next(a for a in sys.argv if a.startswith("eastfill"))
ONLY = next(([int(v) for v in a[5:].split(",")] for a in sys.argv if a.startswith("only=")), None)
LOTS_HERE = [lot for lot in LOTS if (lot["set"] == SET if ONLY is None else lot["id"] in ONLY)]
FITS = []
import time
_t0 = time.time()
for lot in LOTS_HERE:
    DESIGNS[lot["design"]](lot)
    defight()
    facefix()
    defight(90, 0.09)
    facefix(10, 0.08)
    trifix()
    lo = local_bounds()
    lim_x, lim_y = lot["w"] / 2, lot["d"] / 2
    bad = lo[0] < -lim_x + 0.2 or lo[3] > lim_x - 0.2 or lo[1] < -lim_y + 0.2 or lo[4] > lim_y - 0.2
    print(f"FIT {A.name} {lot['design']} {lot['kind']} local x {lo[0]:.2f}..{lo[3]:.2f} y {lo[1]:.2f}..{lo[4]:.2f} z {lo[2]:.2f}..{lo[5]:.2f}"
          f" (lot x +-{lim_x} y +-{lim_y}){' OUTSIDE' if bad else ''} t={time.time() - _t0:.0f}s")
    if bad:
        inv = M.inverted()
        for gname, g in A.groups():
            for v in g.bm.verts:
                q = inv @ v.co
                if q.x < -lim_x + 0.2 or q.x > lim_x - 0.2 or q.y < -lim_y + 0.2 or q.y > lim_y - 0.2:
                    print("   OUT", gname, round(q.x, 2), round(q.y, 2), round(q.z, 2))
                    break
    # the house's own oriented box, in world x, y: centre, size, yaw
    c = M @ Vector(((lo[0] + lo[3]) / 2, (lo[1] + lo[4]) / 2, 0))
    FITS.append(f"FITBOX {lot['id']} {c.x:.3f} {c.y:.3f} {lo[3] - lo[0]:.3f} {lo[4] - lo[1]:.3f} {lot['yaw']:.3f} {lot['floor'] + lo[2]:.3f} {lot['floor'] + lo[5]:.3f}")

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
for _f in FITS:
    print(_f)
print(f"{SET.upper()} {_count} meshes, {_total} triangles, houses {len(_per)}, max per house {max(_per.values())}, min {min(_per.values())}")
print("PERHOUSE", sorted(_per.items()))
