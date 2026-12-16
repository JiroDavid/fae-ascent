"""Density pass, job 7: the eight slim towers of the City of Aster in TRUE WORLD COORDINATES, one FBX (out/dtowers.fbx),
insert at the world origin. Positions, radius, height, floor and base from art/plan/density_plots.json (towers).
  T1 Weavers Watch      enterable stair tower: teal cone with a gold star, timber gallery, navy banner
  T2 Bellwright Tower   open belfry with a bell, bell roof, machicolated gallery, sword finial
  T3 Tanners Spire      needle spire with four lucarnes, iron gallery, crystal crown, wine banner
  T4 Southwall Tower    pagoda-like double flared roof, roofed timber gallery, sword weather vane
  T5 Guild Close Tower  enterable stair tower: lantern crown holding a glowing crystal, balustrade gallery, guild banners
  T6 Lamplighter Tower  octagonal glazed lantern stage, shuttered windows, gallery ringed with mana lanterns, orb and spike
  T7 Dyers Tower        helm roof with a gold collar, crosslet slits, gallery hung with dyed cloths, spear pennant
  T8 Chapel Tower       octagonal spire with lucarnes, lancet slits, rose window, balustrade gallery, crystal crown
Colours only from city_palette.py. Each tower is built in its own frame (origin on the base top at the tower centre, the
door towards local -Y) and placed by its entry in density_plots.json.
Mesh groups (each rolls over to a new mesh before 15000 triangles):
  T<n>_Stone_*  T<n>_Body_*        collide     shaft, base, steps, stair, floors, newel, galleries, railings
  T<n>_Roof*  T<n>_Props*  T<n>_Glow*   no collide
  T<n>_Seat_<n>  T<n>_Counter_<n>  T<n>_NPC_<n> (0.5 stud standing spots, no collide) in the two stair towers"""
import math
import sys

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\craft_lib.py").read(), globals())
exec(open(ART + r"\craft_props.py").read(), globals())
exec(open(ART + r"\craft_build.py").read(), globals())
exec(open(ART + r"\housesb_lib.py").read(), globals())
exec(open(ART + r"\dtowers_lib.py").read(), globals())
exec(open(ART + r"\dtowers_build.py").read(), globals())

ALL = ["t1", "t2", "t3", "t4", "t5", "t6", "t7", "t8"]
ONLY = next((a[5:].split(",") for a in sys.argv if a.startswith("only=")), ALL)
DP = json.load(open(ART + r"\plan\density_plots.json"))


def seg_dist(p, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t_ = max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / L)) if L else 0.0
    return math.hypot(p[0] - ax - t_ * dx, p[1] - ay - t_ * dy)


FITS = []
for key in ALL:
    if key not in ONLY:
        continue
    globals()[key]()
    defight()
    facefix()
    if hasattr(A, "walk_args"):
        walk_check(*A.walk_args)
    t = A.t
    c = Vector((t["centre"][0], t["centre"][1], 0))
    r_low, r_all, top = 0.0, 0.0, -1e9
    for _, g in A.groups():
        for v in g.bm.verts:
            d = math.hypot(v.co.x - c.x, v.co.y - c.y)
            r_all = max(r_all, d)
            top = max(top, v.co.z)
            if v.co.z < t["floor"] + 9.0:
                r_low = max(r_low, d)
    house = min(min(seg_dist(t["centre"], q[i - 1], q[i]) for i in range(len(q))) for q in (p["corners"] for p in DP["plots"]))
    lane = min(min(seg_dist(t["centre"], a, b) - ln["width"] / 2 for a, b in zip(ln["pts"], ln["pts"][1:])) for ln in DP["lanes"])
    FITS.append(f"FIT {A.name} footprint radius {r_low:.2f} (base radius {t['base_radius']}), widest {r_all:.2f}, top {top - t['floor']:.2f} "
                f"(limit {t['height_above_floor']}); nearest house edge {house:.1f} (clear {house - r_all:.1f}), nearest lane edge {lane:.1f} "
                f"(clear {lane - r_low:.1f})")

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
for _f in CHECKS + FITS:
    print(_f)
print(f"DTOWERS {_count} meshes, {_total} triangles, per tower {_per}")
