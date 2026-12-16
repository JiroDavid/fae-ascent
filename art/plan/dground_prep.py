"""Density pass job 6 (ground cover, planting, street furniture, the three lower stair flights): the 2D layout.
Needs a python3 with shapely 2.1 or newer:  python3 art/plan/dground_prep.py  ->  art/plan/dground_layout.json
(read by art/dground.py and art/dgreen.py in headless Blender, which have no shapely).

What it works out, all in Blender world x, y (Roblox = -x, z, y):
- the three lower flights from density_plots.json proposed_foundation_fixes as treads, landings, low walls and newel posts,
  with the rise and tread checks. The Chapel flight turns once (a landing over Chapel Walk, then south into Chapel Crescent):
  a straight 2.8-tread flight would end in front of the doors of #58 and #62.
- every ground cover layer from density_zones.json, cut by the layers above it, the house plots (old and new), the tower
  bases, existing streets, stairs, squares, terraces, walls, the plaza podium and the island rock, then split into tiles;
- the small paving pieces laid on top: flagstones, herringbone bricks, kerb stones, lane apron flags, stepping flags;
- every tree, bush, flower bed, tuft and furniture spot, moved off anything it would stand in."""
import json
import math
import os
import random
import sys

import shapely
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fterrain as T  # noqa: E402

LAY = json.load(open(os.path.join(HERE, "foundation_layout.json")))
OLD = json.load(open(os.path.join(HERE, "plots.json")))["plots"]
DP = json.load(open(os.path.join(HERE, "density_plots.json")))
DZ = json.load(open(os.path.join(HERE, "density_zones.json")))
OUT = os.path.join(HERE, "dground_layout.json")
rng = random.Random(606)
PLAZA_C = (-300.0, -25.0)
TILE = 48.0
CHECKS = []


def note(s):
    print(s)
    CHECKS.append(s)


def polys(g):
    """Polygons of any geometry, slivers dropped."""
    if g.is_empty:
        return []
    if g.geom_type == "Polygon":
        out = [g]
    elif hasattr(g, "geoms"):
        out = [p for q in g.geoms for p in polys(q)]
    else:
        out = []
    return [p for p in out if p.area > 0.3]


def clean(g):
    g = shapely.set_precision(g.buffer(0), 0.002)
    return unary_union(polys(g)) if not g.is_empty else g


def ring_xy(r):
    return [[round(x, 3), round(y, 3)] for x, y in list(r.coords)[:-1]]


def tris_of(p):
    out = []
    for t in shapely.constrained_delaunay_triangles(p).geoms:
        c = list(t.exterior.coords)[:3]
        if t.area > 1e-7:
            out.append([round(v, 4) for q in c for v in q])
    return out


def strip(pts, w):
    return LineString(pts).buffer(w / 2, cap_style="flat", join_style="mitre", mitre_limit=3.0)


def h(x, y):
    return T.h(x, y)


def seed_of(name):
    return sum((i + 1) * ord(c) for i, c in enumerate(name)) % 100003


# -- 1. the three lower flights -------------------------------------------------------------------------------------------------
HALF, W_IN, W_OUT = 7.4, 7.0, 7.95          # tread half width; low wall band from the stair axis
STAIRS = {"boxes": [], "walls": [], "posts": [], "zone": {}}
FOOT = []                                      # footprints for cutting the cover


def P(a, d, s, t):
    n = (-d[1], d[0])
    return (a[0] + d[0] * s + n[0] * t, a[1] + d[1] * s + n[1] * t)


def rect(a, d, s0, s1, t0, t1):
    return [P(a, d, s0, t0), P(a, d, s1, t0), P(a, d, s1, t1), P(a, d, s0, t1)]


def lo_under(poly, step=1.0):
    return T.span(poly, step)[0]


def walk_top_max(poly, a, d, half_walk=7.0):
    """Highest Chapel/South Walk surface (terrain + 0.45) under a tread, inside the walk's width."""
    pts = Polygon(poly)
    best = -1e9
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    x = min(xs)
    while x <= max(xs) + 1e-6:
        y = min(ys)
        while y <= max(ys) + 1e-6:
            if pts.buffer(0.01).contains(Point(x, y)):
                best = max(best, h(x, y) + 0.45)
            y += 0.5
        x += 0.5
    return best


def tread(name, zone, poly, top, bot):
    STAIRS["boxes"].append({"name": name, "zone": zone, "poly": [[round(x, 4), round(y, 4)] for x, y in poly], "top": round(top, 4),
                            "bot": round(bot, 4)})
    FOOT.append(Polygon(poly))


def wall(zone, a, d, s0, s1, band, tops, bot):
    """Low wall along the run a + d*s between s0 and s1, across t in band, top line through the (s, z) points in tops."""
    prof = [(s0, bot), (s1, bot)] + [(s, z) for s, z in sorted(tops, reverse=True)]
    STAIRS["walls"].append({"zone": zone, "a": a, "d": d, "band": band, "prof": [[round(s, 4), round(z, 4)] for s, z in prof]})
    FOOT.append(Polygon(rect(a, d, s0, s1, band[0], band[1])))


def post(zone, c, size, bot, top):
    STAIRS["posts"].append({"zone": zone, "c": [round(c[0], 4), round(c[1], 4)], "size": size, "bot": round(bot, 3), "top": round(top, 3)})
    FOOT.append(Point(c).buffer(size * 0.75, 8))


def top_at(prof_pts, s):
    pts = sorted(prof_pts)
    for (s0, z0), (s1, z1) in zip(pts, pts[1:]):
        if s0 - 1e-6 <= s <= s1 + 1e-6:
            return z0 + (z1 - z0) * (s - s0) / (s1 - s0 or 1)
    return pts[0][1] if s < pts[0][0] else pts[-1][1]


def straight_flight(name, zone, a, d, z0, s_top, first, depth, n, foot_ground, cover_nub, walk):
    """first: s where my first tread starts. cover_nub: True when my first tread keeps the existing last level (z0).
    n: treads below z0. Returns the run's summary."""
    s = s_top
    surf = [("existing end", z0, None)]
    tops = []
    if cover_nub:
        t0 = rect(a, d, s, first, -HALF, HALF)
        bot = walk_top_max(t0, a, d) + 0.03
        tread(name + " T0", zone, t0, z0, bot)
        tops.append((s, first, z0))
        s = first
    s_foot = s + depth * n
    foot = P(a, d, s_foot, 0)
    g = min(foot_ground(P(a, d, s_foot + ds, t)) for t in (-HALF, -HALF / 2, 0.0, HALF / 2, HALF) for ds in (0.0, 0.6))
    r = (z0 - g) / (n + 1)
    lo = lo_under(rect(a, d, s, s_foot, -HALF, HALF))
    for k in range(1, n + 1):
        s0 = s + depth * (k - 1)
        s1 = s0 + depth
        zt = z0 - k * r
        box_s0 = s0 - 0.3 if (k == 1 and not cover_nub) else s0
        tread(f"{name} T{k}", zone, rect(a, d, box_s0, s1, -HALF, HALF), zt, lo - 3.0)
        tops.append((s0, s1, zt))
    for prev, cur in zip([(None, None, z0)] + tops, tops):
        surf.append(("tread", cur[2], cur[1] - cur[0]))
    surf.append(("ground", g, None))
    return {"name": name, "r": r, "g": g, "s_foot": s_foot, "tops": tops, "lo": lo, "foot": foot}


def foot_post(zone, a, d, s_foot, g, lo, sign):
    c = P(a, d, s_foot - 0.6, sign * (W_IN + W_OUT) / 2)
    post(zone, c, 1.45, lo - 3.0, g + 4.3)


def side_walls(zone, a, d, s_wall0, z_start, run, extra=()):
    for sign in (-1, 1):
        band = (W_IN, W_OUT) if sign > 0 else (-W_OUT, -W_IN)
        tops = [(s_wall0, z_start), (run["s_foot"] - 0.6, run["g"] + 3.2)]
        wall(zone, a, d, s_wall0, run["s_foot"] - 0.6, band, tops, run["lo"] - 3.0)
        foot_post(zone, a, d, run["s_foot"], run["g"], run["lo"], sign)


def flight_checks(name, z_exist, run, first_depth):
    seq = [z_exist] + [t[2] for t in run["tops"]] + [run["g"]]
    rises = [round(seq[i] - seq[i + 1], 3) for i in range(len(seq) - 1)]
    depths = [round(t[1] - t[0], 3) for t in run["tops"]]
    meet = f"level with it ({abs(rises[0]):.3f})" if rises[0] < 0.01 else f"one riser of {rises[0]:.3f} below it"
    note(f"{name}: {len([r for r in rises if r > 0.001])} rises {min(r for r in rises if r > 0.001):.3f}..{max(rises):.3f}, treads "
         f"{min(depths):.2f}..{max(depths):.2f} (first {first_depth}), first tread {meet} at the existing end, foot {run['g']:.2f}"
         f" at {run['foot'][0]:.1f}, {run['foot'][1]:.1f}")
    assert max(rises) <= 1.25 + 1e-6, rises


fix = {f["name"]: f for f in DP["proposed_foundation_fixes"]}
walks = {w["name"]: w for w in LAY["walks"]}

# North: the existing stair ends with a 0.5 deep tread at 159.754 (s 19.597..20.1). My first tread carries that level on 2.5
# more (3.0 together), then 14 treads of 3.0 down to a cobble foot pad that joins Weavers Lane and Chapel Walk.
wn = walks["Plaza North Steps"]
aN, dN = tuple(wn["a"]), (0.0, -1.0)
zN = wn["treads"][-1][2]
runN = straight_flight("North", "Z4", aN, dN, zN, 20.1, 22.6, 3.0, 14, lambda p: h(*p) + 0.2, True, "Chapel Walk")
side_walls("Z4", aN, dN, 20.16, zN + 3.4, runN)
flight_checks("Plaza North Steps lower flight", zN, runN, "2.5 + the existing 0.5 = 3.0")

# South: the existing last tread is a full one (160.908, s 17.587..20.1); 16 treads of 2.9 down to South Walk.
ws = walks["Plaza South Steps"]
aS, dS = tuple(ws["a"]), (0.0, 1.0)
zS = ws["treads"][-1][2]
runS = straight_flight("South", "Z1", aS, dS, zS, 20.1, 20.1, 2.9, 16, lambda p: h(*p) + 0.45, False, "South Walk")
side_walls("Z1", aS, dS, 20.2, zS + 3.41, runS)
flight_checks("Plaza South Steps lower flight", zS, runS, "2.9")

# Chapel: existing first tread 0.5 deep at 156.737 (x -140..-139.5). Run 1 west: my first tread carries the level 2.3 on
# (2.8 together) and 3 treads of 2.8; a landing over Chapel Walk; run 2 south: 11 treads of 2.8 to a flagstone pad.
wc = walks["Chapel Steps"]
zC = wc["treads"][0][2]
aC, dC = (-140.0, -262.0), (-1.0, 0.0)
XC = -161.2                                   # run 2 axis
a2, d2 = (XC, -262.0 + HALF), (0.0, 1.0)      # run 2 starts at the landing's south edge
pad_c = (XC, -254.6 + 2.8 * 11 + 2.5)
pad_poly = rect(a2, d2, 2.8 * 11, 2.8 * 11 + 5.0, -7.6, 7.6)
gC = max(h(x, y) for x, y in pad_poly + [pad_c]) + 0.25
rC = (zC - gC) / 16
t0 = rect(aC, dC, 0.0, 2.3, -HALF, HALF)
tread("Chapel T0", "Z5", t0, zC, walk_top_max(t0, aC, dC) + 0.03)
lo1 = lo_under(rect(aC, dC, 0, 28.6, -HALF, HALF))
tops1 = []
for k in range(1, 4):
    s0 = 2.3 + 2.8 * (k - 1)
    tread(f"Chapel T{k}", "Z5", rect(aC, dC, s0, s0 + 2.8, -HALF, HALF), zC - k * rC, lo1 - 3.0)
    tops1.append((s0, s0 + 2.8, zC - k * rC))
zL = zC - 4 * rC
land = [(-150.7, -262 - HALF), (XC - HALF, -262 - HALF), (XC - HALF, -262 + HALF), (-150.7, -262 + HALF)]
tread("Chapel landing", "Z5", land, zL, lo1 - 3.0)
lo2 = lo_under(rect(a2, d2, 0, 2.8 * 11 + 5, -HALF, HALF))
tops2 = []
for j in range(1, 12):
    s0 = 2.8 * (j - 1)
    tread(f"Chapel T{4 + j}", "Z5", rect(a2, d2, s0, s0 + 2.8, -HALF, HALF), zL - j * rC, lo2 - 3.0)
    tops2.append((s0, s0 + 2.8, zL - j * rC))
tread("Chapel foot pad", "Z5", pad_poly, gC, lo2 - 2.0)
STAIRS["pad"] = {"poly": [[round(x, 3), round(y, 3)] for x, y in pad_poly], "top": round(gC, 3)}
s_foot2 = 2.8 * 11
# north wall (run 1 and the landing), south wall (run 1 to the corner), west wall (landing and run 2), east wall (run 2)
wall("Z5", aC, dC, 0.06, 28.2, (W_IN, W_OUT),
     [(0.06, zC + 3.4), (10.7, zL + 3.4), (28.2, zL + 3.4)], lo1 - 3.0)
wall("Z5", aC, dC, 0.06, 13.25, (-W_OUT, -W_IN), [(0.06, zC + 3.4), (10.7, zL + 3.4), (13.25, zL + 3.4)], lo1 - 3.0)
aW = (XC, -269.95)
wall("Z5", aW, d2, 0.0, (s_foot2 - 0.6) + (-254.6 + 269.95), (W_IN, W_OUT),
     [(0.0, zL + 3.4), (-254.6 + 269.95, zL + 3.4), ((s_foot2 - 0.6) + (-254.6 + 269.95), gC + 3.2)], min(lo1, lo2) - 3.0)
aE = (XC, -254.05)
wall("Z5", aE, d2, 0.0, s_foot2 - 0.6 - 0.55, (-W_OUT, -W_IN),
     [(0.0, zL + 3.4 - (0.55 / (s_foot2 - 0.6)) * (zL - gC + 0.2)), (s_foot2 - 0.6 - 0.55, gC + 3.2)], lo2 - 3.0)
for sign in (-1, 1):
    post("Z5", P(a2, d2, s_foot2 - 0.6, sign * (W_IN + W_OUT) / 2), 1.45, lo2 - 3.0, gC + 4.3)
seqC = [zC, zC] + [t[2] for t in tops1] + [zL] + [t[2] for t in tops2] + [gC]
risesC = [round(seqC[i] - seqC[i + 1], 3) for i in range(len(seqC) - 1)]
note(f"Chapel Steps lower flight (turns once): {len([r for r in risesC if r > 0.001])} rises {min(r for r in risesC if r > 0.001):.3f}.."
     f"{max(risesC):.3f}, treads 2.80 (first 2.3 + the existing 0.5 = 2.8), landing {zL:.2f}, foot pad {gC:.2f} at {pad_c[0]:.1f}, {pad_c[1]:.1f}")
assert max(risesC) <= 1.25
STAIRS["runs"] = {"North": {"a": aN, "d": dN, "s": [20.1, runN["s_foot"] + 1.5], "z_exist": zN},
                  "South": {"a": aS, "d": dS, "s": [17.6, runS["s_foot"] + 1.5], "z_exist": zS},
                  "Chapel1": {"a": aC, "d": dC, "s": [-2.0, 18.0], "z_exist": zC},
                  "Chapel2": {"a": [XC, -262.0], "d": d2, "s": [0.0, 7.4 + s_foot2 + 4.0], "z_exist": zL}}
STAIR_FOOT = unary_union(FOOT).buffer(0.05)

# -- 2. what is already there ---------------------------------------------------------------------------------------------------
obst = []
for p in OLD:
    obst.append(Point(p["centre"]).buffer(p["round"], 48) if p.get("round") else Polygon(p["corners"]))
for s in LAY["streets"]:
    obst.append(strip(s["pts"], s["w"] + 0.3))
for w in LAY["walks"] + LAY["wallstairs"]:
    obst.append(strip([w["a"], w["b"]], w["w"] + (3.0 if w.get("rails") else 0.4)))
for a in LAY["areas"]:
    obst.append(Polygon(a["poly"]))
for t in LAY["terraces"]:
    if t.get("poly"):
        obst.append(Polygon(t["poly"]))
for w in LAY["walls"] + LAY["links"]:
    obst.append(LineString(w["pts"]).buffer(w["T"] / 2 + 0.6, cap_style="flat"))
for t in LAY["towers"]:
    obst.append(Point(t["x"], t["y"]).buffer(t["r"] * (1.42 if t["shape"] == "square" else 1.0) + 0.6, 24))
obst.append(Point(PLAZA_C).buffer(190.25, 360))
EXIST = unary_union(obst).buffer(0.15, join_style="mitre")
PLOTS = unary_union([Polygon(p["corners"]) for p in DP["plots"]])
TOWERS = unary_union([Point(t["centre"]).buffer(t["base_radius"] + 0.05, 64) for t in DP["towers"]])

ZONES = {z["id"]: Polygon(z["poly"]) for z in DZ["jiro_zones"]}
ALLZ = unary_union(list(ZONES.values()))
minx, miny, maxx, maxy = ALLZ.buffer(30).bounds
cells = []
yy = math.floor(miny / 2) * 2
while yy <= maxy:
    xx = math.floor(minx / 2) * 2
    while xx <= maxx:
        if T.kind(xx, yy) in (0, 3, 4):
            cells.append(box(xx - 1, yy - 1, xx + 1, yy + 1))
        xx += 2
    yy += 2
ROCK = unary_union(cells).buffer(1.2, quad_segs=2).simplify(0.25) if cells else Polygon()
print("rock cells", len(cells))

# the wall fountain stands in the podium wall west of the north steps: keep the cover off its basin
WF = next(f for f in DZ["furniture"] if f["kind"] == "wall fountain")
wf_ang = math.atan2(WF["at"][1] - PLAZA_C[1], WF["at"][0] - PLAZA_C[0])
WF_POS = (PLAZA_C[0] + math.cos(wf_ang) * 190.0, PLAZA_C[1] + math.sin(wf_ang) * 190.0)
wf_out = (math.cos(wf_ang), math.sin(wf_ang))
wf_side = (-wf_out[1], wf_out[0])
WF_FOOT = Polygon([(WF_POS[0] + wf_out[0] * u + wf_side[0] * v, WF_POS[1] + wf_out[1] * u + wf_side[1] * v)
                   for u, v in ((-1, -4.2), (3.3, -4.2), (3.3, 4.2), (-1, 4.2))])

SQUARE = {s["name"]: s for s in DP["squares"]}
COURT = SQUARE["Lamplighters Court"]
court_poly = Polygon(COURT["poly"])
east_x = COURT["poly"][1][0]
COURT_EAST = box(east_x, -136.0, east_x + 5.6, -124.0)
# steep ground (the podium foot, terrace rims, cliff edges): no draped cover where the island rises over 1.0 inside 2 studs
steep = []
yy = math.floor(miny / 2) * 2
while yy <= maxy:
    xx = math.floor(minx / 2) * 2
    while xx <= maxx:
        zs = (h(xx, yy), h(xx + 2, yy), h(xx, yy + 2), h(xx + 2, yy + 2), h(xx + 1, yy + 1))
        if max(zs) - min(zs) > 1.0:
            steep.append(box(xx, yy, xx + 2, yy + 2))
        xx += 2
    yy += 2
STEEP = unary_union(steep).buffer(1.0, quad_segs=2).simplify(0.25) if steep else Polygon()
print("steep cells", len(steep))
BLOCK = unary_union([EXIST, PLOTS, TOWERS, ROCK, STEEP, STAIR_FOOT, WF_FOOT, COURT_EAST])

# -- 3. the cover layers ------------------------------------------------------------------------------------------------------
LANE_CORE = {ln["name"]: ln["width"] for ln in DP["lanes"]}
ZONE_OF = {}
items = []
for c in DZ["cover"]:
    if "poly" in c:
        g = Polygon(c["poly"]).buffer(0)
    else:
        g = strip(c["line"], c["width"])
    ZONE_OF[c["name"]] = c["zone"].split("/")[0]
    items.append({"type": c["type"], "name": c["name"], "zone": c["zone"], "order": c["order"], "geom": g, "line": c.get("line")})
for s in DP["squares"]:
    ZONE_OF[s["name"]] = s["zone"]
# door paths: a dirt path from every door to its lane, 5 wide (the lane covers whatever part of it lies on the lane)
for p in DP["plots"]:
    f = p["front"]
    dx, dy = p["door"]
    reach = p["door_to_path"] + 2.5
    side = (-f[1], f[0])
    g = Polygon([(dx + side[0] * s * 2.5 + f[0] * u, dy + side[1] * s * 2.5 + f[1] * u) for s, u in ((-1, 0), (1, 0), (1, reach), (-1, reach))])
    items.append({"type": "F", "name": f"Door path #{p['id']}", "zone": p["zone"], "order": 1, "geom": g, "line": None})
# the cobble pad at the foot of the north flight, where it meets Weavers Lane, Spindle Link and Chapel Walk
items.append({"type": "B", "name": "North Steps foot", "zone": "Z4", "order": 4, "geom": box(-308.5, -272.5, -286.0, -262.0), "line": None})
# the chapel flight foot: dirt paths to the Chapel Tower apron and on to the podium foot path
items.append({"type": "F", "name": "Chapel flight path", "zone": "Z5", "order": 1,
              "geom": strip([(XC - 4.0, -218.6), (-170.0, -214.0), (-182.0, -200.0), (-189.0, -188.0)], 4.5), "line": None})
# tree wells as their own top layer (a hole in the lane with a kerb ring and soil)
for t in DZ["tree_wells"]:
    if court_poly.buffer(1.0).contains(Point(t["at"])):
        continue            # the court stands above the ground: its trees get raised planters (dgreen)
    items.append({"type": "W", "name": "tree well", "zone": ZONE_OF.get(t.get("lane") or t.get("square"), "Z1"), "order": 6,
                  "geom": Point(t["at"]).buffer(t["r"], 20), "line": None, "src": t})


def zone_split(g, zone):
    """A cover item that spans several zones goes to the zone each part lies in (never merged across zones)."""
    if "/" not in zone:
        return [(zone, g)]
    out = []
    rest = g
    for zid in zone.split("/"):
        part = g.intersection(ZONES[zid].buffer(8))
        rest = rest.difference(ZONES[zid].buffer(8))
        out.append((zid, part))
    if not rest.is_empty:
        out.append((zone.split("/")[0], rest))
    return out


covered = BLOCK
REG = []    # (type, zone, name, geom)
for order in (6, 5, 4, 3, 2, 1, 0):
    layer = [it for it in items if it["order"] == order]
    byz = {}
    for it in layer:
        for zid, g in zone_split(it["geom"], it["zone"]):
            byz.setdefault((it["type"], zid), []).append((it, g))
    for (typ, zid), lst in sorted(byz.items()):
        for it, g in lst:
            gg = clean(g.difference(covered))
            if gg.is_empty:
                continue
            REG.append((typ, zid, it["name"], gg, it))
            covered = unary_union([covered, gg])
print("regions", len(REG))

# -- 4. regions -> draped grids and laid pieces --------------------------------------------------------------------------------
GRID = []     # {"kind", "zone", "off", "pitch", "bump", "tris"}
PIECES = []   # {"kind", "zone", "top", "bot", "flat": bool, "ring", "tris"}


def tiles(g):
    x0, y0, x1, y1 = g.bounds
    out = []
    for i in range(math.floor(x0 / TILE), math.floor(x1 / TILE) + 1):
        for j in range(math.floor(y0 / TILE), math.floor(y1 / TILE) + 1):
            part = clean(g.intersection(box(i * TILE, j * TILE, (i + 1) * TILE, (j + 1) * TILE)))
            out += polys(part)
    return out


def thick(t):
    """False for a hair-thin triangle left where two cut layers meet: it would only add a wall on top of its neighbour's."""
    pts = [(t[0], t[1]), (t[2], t[3]), (t[4], t[5])]
    area2 = abs((pts[1][0] - pts[0][0]) * (pts[2][1] - pts[0][1]) - (pts[2][0] - pts[0][0]) * (pts[1][1] - pts[0][1]))
    longest = max(math.dist(pts[i], pts[i - 1]) for i in range(3))
    return area2 / longest > 0.012


def grid(kind, zone, g, off, pitch, bump=0.0, tile=True):
    """A draped region on a world grid of the given pitch: whole cells by index, cut cells as small triangles."""
    g = clean(g.buffer(-0.04, join_style="mitre").buffer(0.04, join_style="mitre").intersection(g))
    if g.is_empty:
        return
    for p in (tiles(g) if tile else polys(g)):
        x0, y0, x1, y1 = p.bounds
        ids, boxes = [], []
        for i in range(math.floor(x0 / pitch), math.floor(x1 / pitch) + 1):
            for j in range(math.floor(y0 / pitch), math.floor(y1 / pitch) + 1):
                ids.append((i, j))
                boxes.append(box(i * pitch, j * pitch, (i + 1) * pitch, (j + 1) * pitch))
        if not boxes:
            continue
        inter = shapely.intersection(boxes, p, grid_size=0.0005)
        full, tr = [], []
        for (i, j), q in zip(ids, inter):
            if q.is_empty or q.area < 1e-5:
                continue
            if abs(q.area - pitch * pitch) < 1e-4:
                full += [i, j]
                continue
            for part in polys(q) if q.area > 0.3 else [x for x in (q.geoms if hasattr(q, "geoms") else [q]) if x.geom_type == "Polygon" and x.area > 1e-4]:
                tr += [t for t in tris_of(part) if thick(t)]
        if full or tr:
            GRID.append({"kind": kind, "zone": zone, "off": off, "pitch": pitch, "bump": bump, "full": full, "tris": tr})


def piece(kind, zone, p, top, bot, flat=False):
    """A small closed paving piece: its top follows the terrain at top (or stands flat at top when flat)."""
    for q in polys(p):
        if q.interiors:
            q = Polygon(q.exterior)
        q = shapely.set_precision(q, 0.002)
        if q.is_empty or q.area < 0.25:
            continue
        q = shapely.segmentize(q, 2.2) if q.length > 9 else q
        PIECES.append({"kind": kind, "zone": zone, "top": round(top, 3), "bot": round(bot, 3), "flat": flat, "ring": ring_xy(q.exterior),
                       "tris": tris_of(q)})


def kerb_ring(kind, zone, region, base, width, seg, top, bot, gap=0.09, flat=False):
    """Kerb stones laid round the inside of base's outline, clipped to region."""
    band = clean(region.intersection(base.difference(base.buffer(-width, join_style="mitre"))))
    placed = Polygon()
    for poly in polys(base):
        for ringl in [poly.exterior] + list(poly.interiors):
            L = ringl.length
            n = max(3, round(L / seg))
            pts = [ringl.interpolate(L * k / n) for k in range(n + 1)]
            for k in range(n):
                a, b = pts[k], pts[k + 1]
                dx, dy = b.x - a.x, b.y - a.y
                ln = math.hypot(dx, dy) or 1
                nx, ny = -dy / ln, dx / ln
                cell = Polygon([(a.x - nx * 3, a.y - ny * 3), (b.x - nx * 3, b.y - ny * 3), (b.x + nx * 3, b.y + ny * 3), (a.x + nx * 3, a.y + ny * 3)])
                stone = clean(band.intersection(cell).difference(placed))
                for sp in polys(stone):
                    sp2 = sp.buffer(-gap / 2, join_style="mitre")
                    if sp2.area > 0.12:
                        piece(kind, zone, sp2, top, bot, flat)
                placed = unary_union([placed, stone])
    return band


def flags_in(kind, zone, region, axis_deg, rows, lens, top, bot, joint=0.17, seed=1, flat=False):
    r = random.Random(seed)
    ca, sa = math.cos(math.radians(axis_deg)), math.sin(math.radians(axis_deg))
    loc = shapely.affinity.rotate(region, -axis_deg, origin=(0, 0))
    x0, y0, x1, y1 = loc.bounds
    y = y0 - r.uniform(0, 1.0)
    while y < y1:
        hgt = r.choice(rows)
        x = x0 - r.uniform(0, 2.5)
        while x < x1:
            ln = r.uniform(*lens)
            cell = box(x, y, x + ln, y + hgt)
            x += ln
            part = loc.intersection(cell)
            for q in polys(part):
                q = q.buffer(-joint / 2, join_style="mitre")
                if q.area > 0.35:
                    piece(kind, zone, shapely.affinity.rotate(q, axis_deg, origin=(0, 0)), top, bot, flat)
        y += hgt


def herringbone(kind, zone, region, top, bot, u=0.95, joint=0.12):
    x0, y0, x1, y1 = region.bounds
    out = []
    for k in range(math.floor(min(x0, y0) / u) - 40, math.ceil(max(x1, y1) / u) + 40):
        for m in range(math.floor((x0 - y1) / (4 * u)) - 3, math.ceil((x1 - y0) / (4 * u)) + 3):
            bx, by = (k + 2 * m) * u, (k - 2 * m) * u
            if bx < x0 - 4 or bx > x1 + 4 or by < y0 - 4 or by > y1 + 4:
                continue
            for b in (box(bx, by, bx + 2 * u, by + u), box(bx + 2 * u, by - u, bx + 3 * u, by + u)):
                if not b.intersects(region):
                    continue
                q = region.intersection(b)
                for qq in polys(q):
                    qq = qq.buffer(-joint / 2, join_style="mitre")
                    if qq.area > 0.3:
                        out.append(qq)
    for q in out:
        piece(kind, zone, q, top, bot)


STEPS_PLACED = []


def stepping(zone, region, spacing, rad, seed):
    r = random.Random(seed)
    for poly in polys(region):
        mrr = poly.minimum_rotated_rectangle
        c = list(mrr.exterior.coords)
        e1 = math.dist(c[0], c[1])
        e2 = math.dist(c[1], c[2])
        a, b = ((c[0], c[1]), (c[3], c[2])) if e1 >= e2 else ((c[1], c[2]), (c[0], c[3]))
        mid0 = ((a[0][0] + b[0][0]) / 2, (a[0][1] + b[0][1]) / 2)
        mid1 = ((a[1][0] + b[1][0]) / 2, (a[1][1] + b[1][1]) / 2)
        L = math.dist(mid0, mid1)
        n = int(L / spacing)
        for k in range(n):
            t = (k + 0.5 + r.uniform(-0.15, 0.15)) / max(n, 1)
            px = mid0[0] + (mid1[0] - mid0[0]) * t + r.uniform(-0.4, 0.4)
            py = mid0[1] + (mid1[1] - mid0[1]) * t + r.uniform(-0.4, 0.4)
            m = r.randint(5, 7)
            rr = rad * r.uniform(0.8, 1.15)
            ph = r.uniform(0, 6.3)
            stone = Polygon([(px + math.cos(ph + 2 * math.pi * i / m) * rr * r.uniform(0.8, 1.15),
                              py + math.sin(ph + 2 * math.pi * i / m) * rr * r.uniform(0.75, 1.1)) for i in range(m)])
            stone = stone.intersection(poly.buffer(-0.3))
            if stone.area > 0.6 and not any(stone.distance(o) < 0.15 for o in STEPS_PLACED):
                STEPS_PLACED.append(stone)
                piece("StepFlag", zone, stone, 0.27, 0.06)


COURT_X = 30.0          # upper level west of x 30, three steps down to the lower level east of it
court = {}
LANES_BY_NAME = {c["name"]: c for c in DZ["cover"] if c["type"] == "B"}

for typ, zid, name, g, it in REG:
    if typ == "D":
        grid("Lawn", zid, g, 0.13, 2.0, 0.05)
    elif typ == "F":
        grid("Dirt", zid, g, 0.16, 3.0, 0.0)
        if name.startswith("Door path") or "alley" in name:
            stepping(zid, g, 2.4, 0.95, seed_of(name))
        else:
            stepping(zid, g, 11.0, 1.0, seed_of(name))
    elif typ == "E":
        inner = clean(g.buffer(-0.62, join_style="mitre"))
        kerb_ring("Kerb", zid, g, g, 0.62, 2.6, 0.55, -0.2)
        grid("Soil", zid, inner, 0.18, 2.5, 0.07)
        it["inner"] = inner
    elif typ == "C":
        border = clean(g.difference(g.buffer(-1.1, join_style="mitre")))
        inner = clean(g.buffer(-1.1, join_style="mitre"))
        kerb_ring("Border", zid, g, g, 1.1, 2.4, 0.34, -0.2)
        grid("Mortar", zid, inner, 0.2, 2.0, 0.0)
        herringbone("Brick", zid, inner, 0.3, 0.1)
    elif typ == "W":
        src = it["src"]
        disc = Point(src["at"]).buffer(src["r"], 20)
        kerb_ring("WellKerb", zid, g, disc, 0.55, 1.7, 0.45, -0.2)
        grid("Soil", zid, clean(g.intersection(Point(src["at"]).buffer(src["r"] - 0.55, 20))), 0.18, 1.0, 0.04, tile=False)
    elif typ == "B":
        cov = LANES_BY_NAME.get(name)
        if cov and name in LANE_CORE:
            core = strip(cov["line"], LANE_CORE[name])
            channel = strip(cov["line"], 1.3)
            apron = clean(g.difference(core))
            chan = clean(g.intersection(channel))
            cob = clean(g.intersection(core).difference(channel))
            grid("Apron", zid, apron, 0.17, 2.0, 0.0)
            ang = math.degrees(math.atan2(cov["line"][1][1] - cov["line"][0][1], cov["line"][1][0] - cov["line"][0][0]))
            flags_in("ApronFlag", zid, apron, ang, (1.0,), (1.6, 2.6), 0.27, 0.08, 0.12, seed_of(name))
            grid("Channel", zid, chan, 0.13, 2.0, 0.0)
            grid("Cobble", zid, cob, 0.19, 1.75, 0.1)
        else:
            grid("Cobble", zid, g, 0.19, 1.75, 0.1)
    elif typ == "A":
        if name == "Lamplighters Court":
            court["region"] = g
            continue
        border = clean(g.difference(g.buffer(-1.2, join_style="mitre")))
        inner = clean(g.buffer(-1.2, join_style="mitre"))
        kerb_ring("SquareKerb", zid, g, g, 1.2, 3.0, 0.34, -0.2)
        grid("FlagBed", zid, inner, 0.2, 2.0, 0.0)
        flags_in("Flag", zid, inner, 0.0, (2.2, 2.8, 3.4), (2.4, 4.6), 0.3, 0.1, 0.17, seed_of(name))

# Lamplighters Court: the ground falls 4.3 to the east, so two flat levels with three steps between and two down to the lawn
cg = court["region"]
upper = clean(cg.intersection(box(-10, -160, COURT_X, -100)))
steps_zone = clean(cg.intersection(box(COURT_X, -160, COURT_X + 5.6, -100)))
lower = clean(cg.intersection(box(COURT_X + 5.6, -160, 60, -100)))
zU = max(T.span(list(p.exterior.coords), 1.0)[1] for p in polys(upper)) + 0.25
zLo = max(T.span(list(p.exterior.coords), 1.0)[1] for p in polys(lower)) + 0.25
rise = (zU - zLo) / 3
lo_c = T.span(COURT["poly"], 1.0)[0]
COURT_OUT = {"zU": round(zU, 3), "zL": round(zLo, 3), "rise": round(rise, 3), "x": COURT_X, "lo": round(lo_c, 3)}
note(f"Lamplighters Court: upper level {zU:.2f} (x < {COURT_X}), lower level {zLo:.2f}, three steps of {rise:.3f}")
assert rise <= 1.25
for p in polys(upper):
    piece("CourtSlab", "Z6", p, zU - 0.1, lo_c - 1.5, flat=True)
    flags_in("CourtFlag", "Z6", clean(p.buffer(-1.0, join_style="mitre")), 0.0, (2.4, 3.0), (2.6, 4.4), zU, zU - 0.25, 0.17, 41, True)
    kerb_ring("CourtKerb", "Z6", p, p, 1.0, 3.0, zU + 0.04, zU - 0.3, 0.09, True)
for k in range(2):
    sx = COURT_X + 2.8 * k
    for p in polys(clean(steps_zone.intersection(box(sx, -160, sx + 2.8, -100)))):
        piece("CourtStep", "Z6", p, zU - (k + 1) * rise, lo_c - 1.5, flat=True)
for p in polys(lower):
    piece("CourtSlab", "Z6", p, zLo - 0.1, lo_c - 1.5, flat=True)
    flags_in("CourtFlag", "Z6", clean(p.buffer(-1.0, join_style="mitre")), 0.0, (2.4, 3.0), (2.6, 4.4), zLo, zLo - 0.25, 0.17, 43, True)
    kerb_ring("CourtKerb", "Z6", p, p, 1.0, 3.0, zLo + 0.04, zLo - 0.3, 0.09, True)
# two steps down from the lower level to the lawn on the east side
ge = h(east_x + 3.0, -130.0) + 0.12
r2 = (zLo - ge) / 3
for k in range(2):
    piece("CourtStep", "Z6", box(east_x + 2.8 * k, -136.0, east_x + 2.8 * (k + 1), -124.0), zLo - (k + 1) * r2, lo_c - 1.5, flat=True)
note(f"Lamplighters Court east steps: 3 rises of {r2:.3f} to the lawn at {ge:.2f}")
COURT_FOOT = unary_union([cg, COURT_EAST])

# -- 5. planting and furniture spots ------------------------------------------------------------------------------------------
PAVED = unary_union([g for typ, zid, name, g, it in REG if typ in "ABCW"] + [COURT_FOOT])
HARD = unary_union([PLOTS.buffer(1.0), TOWERS.buffer(0.5), EXIST, ROCK, STAIR_FOOT.buffer(0.6), WF_FOOT.buffer(0.5)])
LAWN = unary_union([g for typ, zid, name, g, it in REG if typ == "D"])
GARDENS = [(name, zid, it.get("inner"), g) for typ, zid, name, g, it in REG if typ == "E"]
_HB = {}


def near_hard(q, d):
    if d not in _HB:
        _HB[d] = HARD.buffer(d, 8)
        shapely.prepare(_HB[d])
    return _HB[d].contains(q)


LAWN_IN = LAWN.buffer(-1.5)
shapely.prepare(LAWN_IN)


def zone_at(x, y, default):
    for zid, zp in ZONES.items():
        if zp.contains(Point(x, y)):
            return zid
    return default


def free_spot(x, y, clear, region, taken, tries=200, reach=10.0):
    """The given spot if it is clear, else the nearest clear one in region within reach."""
    def ok(px, py):
        q = Point(px, py)
        if region is not None and not region.contains(q):
            return False
        if near_hard(q, clear):
            return False
        return all(math.dist((px, py), t[:2]) >= t[2] + clear for t in taken)
    if ok(x, y):
        return (x, y), False
    for k in range(tries):
        a = k * 2.399
        d = reach * math.sqrt((k + 1) / tries)
        px, py = x + math.cos(a) * d, y + math.sin(a) * d
        if ok(px, py):
            return (px, py), True
    return None, True


moved, dropped = [], []
TREES = []
taken = []
for t in DZ["lawn_trees"]:
    spot, mv = free_spot(t["at"][0], t["at"][1], 3.0, LAWN_IN, taken, 400, 24.0)
    if spot is None:
        dropped.append(("lawn tree", t["at"]))
        continue
    if mv:
        moved.append(("lawn tree", t["at"], [round(spot[0], 1), round(spot[1], 1)]))
    taken.append((spot[0], spot[1], 3.5))
    TREES.append({"at": [round(spot[0], 3), round(spot[1], 3)], "z": round(h(*spot), 3), "zone": t["zone"], "well": False, "r": t["r"]})
for t in DZ["tree_wells"]:
    zid = ZONE_OF.get(t.get("lane") or t.get("square"), "Z1")
    q = Point(t["at"])
    if court_poly.buffer(1.0).contains(q):
        zc = zU if t["at"][0] < COURT_X else zLo
        TREES.append({"at": t["at"], "z": round(zc, 3), "zone": zid, "well": True, "r": t["r"], "planter": True})
        taken.append((t["at"][0], t["at"][1], 2.5))
        continue
    if STAIR_FOOT.distance(q) < t["r"] + 0.3 or PLOTS.distance(q) < t["r"] * 0.5 or ROCK.distance(q) < 1:
        dropped.append(("tree well", t["at"]))
        continue
    TREES.append({"at": t["at"], "z": round(h(*t["at"]), 3), "zone": zid, "well": True, "r": t["r"]})
    taken.append((t["at"][0], t["at"][1], 2.5))
# a small fruit orchard on the Cliffside Orchard green
for name, zid, inner, g in GARDENS:
    if name == "Cliffside Orchard" and inner is not None:
        x0, y0, x1, y1 = inner.bounds
        k = 0
        for gx in range(int(x0) + 5, int(x1) - 3, 14):
            for gy in range(int(y0) + 5, int(y1) - 3, 13):
                px, py = gx + rng.uniform(-1.5, 1.5), gy + rng.uniform(-1.5, 1.5)
                if inner.buffer(-2.5).contains(Point(px, py)) and not near_hard(Point(px, py), 3.0):
                    TREES.append({"at": [round(px, 3), round(py, 3)], "z": round(h(px, py), 3), "zone": zid, "well": False, "r": 2.5, "fruit": True})
                    taken.append((px, py, 3.0))
                    k += 1
        note(f"Cliffside Orchard: {k} fruit trees")

BEDS = []
for b in DZ["flower_beds"]:
    zid = ZONE_OF.get(b.get("lane") or b.get("square"), zone_at(b["at"][0], b["at"][1], "Z1"))
    hd = math.radians(b["heading_deg"])
    fp = shapely.affinity.rotate(box(-b["size"][0] / 2, -b["size"][1] / 2, b["size"][0] / 2, b["size"][1] / 2), b["heading_deg"], origin=(0, 0))
    fp = shapely.affinity.translate(fp, *b["at"])
    for dx, dy in ((0, 0), (0.8, 0), (-0.8, 0), (0, 0.8), (0, -0.8), (1.6, 0), (-1.6, 0), (0, 1.6), (0, -1.6), (1.2, 1.2), (-1.2, -1.2), (1.2, -1.2), (-1.2, 1.2)):
        fq = shapely.affinity.translate(fp, dx, dy)
        if not (fq.intersects(PLOTS.buffer(0.2)) or fq.intersects(STAIR_FOOT) or fq.intersects(ROCK)):
            break
    else:
        dropped.append(("flower bed", b["at"]))
        continue
    if (dx, dy) != (0, 0):
        moved.append(("flower bed", b["at"], [b["at"][0] + dx, b["at"][1] + dy]))
        fp = fq
        b = dict(b, at=[round(b["at"][0] + dx, 3), round(b["at"][1] + dy, 3)])
    BEDS.append({"at": b["at"], "z": round(max(h(x, y) for x, y in list(fp.exterior.coords)), 3), "zlo": round(min(h(x, y) for x, y in list(fp.exterior.coords)), 3),
                 "size": b["size"], "heading": round(hd, 4), "zone": zid})

FURN = []
for f in DZ["furniture"]:
    zid = ZONE_OF.get(f.get("lane") or f.get("square"), zone_at(f["at"][0], f["at"][1], "Z1"))
    x, y = f["at"]
    if f["kind"] == "wall fountain":
        FURN.append({"kind": f["kind"], "at": [round(WF_POS[0], 3), round(WF_POS[1], 3)], "z": round(h(WF_POS[0] + wf_out[0] * 2, WF_POS[1] + wf_out[1] * 2), 3),
                     "out": [round(wf_out[0], 5), round(wf_out[1], 5)], "zone": "Z4"})
        continue
    q = Point(x, y)
    clear = {"lantern post": 0.9, "bench": 1.6}.get(f["kind"], 2.0)
    if PLOTS.distance(q) < clear or STAIR_FOOT.distance(q) < clear or ROCK.distance(q) < 0.5:
        spot, mv = free_spot(x, y, clear, None, [], 120, 6.0)
        if spot is None:
            dropped.append((f["kind"], f["at"]))
            continue
        moved.append((f["kind"], f["at"], [round(spot[0], 1), round(spot[1], 1)]))
        x, y = spot
    z = h(x, y)
    if court_poly.buffer(0.5).contains(Point(x, y)):
        z = zU if x < COURT_X else zLo
        surf = "court"
    else:
        surf = "ground"
    FURN.append({"kind": f["kind"], "at": [round(x, 3), round(y, 3)], "z": round(z, 3), "surf": surf, "heading": f.get("heading_deg"),
                 "zone": zid, "lane": f.get("lane"), "square": f.get("square")})

# lanterns face across their lane; benches without a heading face the lane centre
lane_lines = {c["name"]: c["line"] for c in DZ["cover"] if c.get("line") and c["type"] == "B"}
for f in FURN:
    if f["kind"] in ("lantern post", "bench") and f.get("heading") is None:
        ln = lane_lines.get(f.get("lane"))
        if ln:
            q = LineString(ln).interpolate(LineString(ln).project(Point(f["at"])))
            f["heading"] = round(math.degrees(math.atan2(q.y - f["at"][1], q.x - f["at"][0])) - 90, 2)
        else:
            f["heading"] = 0.0

# bushes round the lawn trees, along garden edges and in the lawn by the house backs; tufts all over the lawns
BUSH = []
for t in TREES:
    if t["well"] or t.get("fruit"):
        continue
    for k in range(rng.choice((0, 1, 1, 2))):
        a = rng.uniform(0, 6.283)
        d = rng.uniform(3.2, 5.0)
        px, py = t["at"][0] + math.cos(a) * d, t["at"][1] + math.sin(a) * d
        if LAWN_IN.contains(Point(px, py)) and not near_hard(Point(px, py), 1.6):
            BUSH.append({"at": [round(px, 2), round(py, 2)], "z": round(h(px, py), 3), "zone": t["zone"], "r": round(rng.uniform(0.9, 1.7), 2)})
lawn_safe = LAWN_IN
NEARP = PLOTS.buffer(14)
shapely.prepare(NEARP)


def near_plot(q):
    return NEARP.contains(q)


for zid, zp in ZONES.items():
    zl = lawn_safe.intersection(zp)
    shapely.prepare(zl)
    if zl.is_empty:
        continue
    n = int(zl.area / 900)
    x0, y0, x1, y1 = zl.bounds
    k = 0
    while k < n * 40 and sum(1 for b in BUSH if b["zone"] == zid) < n + 12:
        k += 1
        px, py = rng.uniform(x0, x1), rng.uniform(y0, y1)
        q = Point(px, py)
        if not zl.contains(q) or near_hard(q, 1.8) or not near_plot(q):
            continue
        if any(math.dist((px, py), b["at"]) < 4 for b in BUSH) or any(math.dist((px, py), t["at"]) < 3.5 for t in TREES):
            continue
        BUSH.append({"at": [round(px, 2), round(py, 2)], "z": round(h(px, py), 3), "zone": zid, "r": round(rng.uniform(1.0, 1.9), 2)})
TUFT = []
for zid, zp in ZONES.items():
    zl = LAWN.buffer(-0.6).intersection(zp)
    if zl.is_empty:
        continue
    shapely.prepare(zl)
    n = int(zl.area / 55)
    x0, y0, x1, y1 = zl.bounds
    got, tries = 0, 0
    while got < n and tries < n * 6:
        tries += 1
        px, py = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if zl.contains(Point(px, py)):
            TUFT.append([round(px, 2), round(py, 2), round(h(px, py), 3), zid])
            got += 1
PLANT = []       # garden bed plant rows
for name, zid, inner, g in GARDENS:
    if inner is None or inner.is_empty:
        continue
    mrr = inner.minimum_rotated_rectangle
    c = list(mrr.exterior.coords)
    e1, e2 = math.dist(c[0], c[1]), math.dist(c[1], c[2])
    ang = math.atan2(c[1][1] - c[0][1], c[1][0] - c[0][0]) if e1 >= e2 else math.atan2(c[2][1] - c[1][1], c[2][0] - c[1][0])
    ux, uy = math.cos(ang), math.sin(ang)
    vx, vy = -uy, ux
    cx, cy = inner.centroid.x, inner.centroid.y
    L, Wd = max(e1, e2), min(e1, e2)
    kind = "veg" if ("Allotments" in name or rng.random() < 0.45) else ("drying" if "Drying" in name else "flowers")
    rows = max(1, int((Wd - 1.2) / 2.1))
    inner_in = inner.buffer(-0.5)
    shapely.prepare(inner_in)
    for r_ in range(rows):
        v = -Wd / 2 + 0.9 + r_ * (Wd - 1.8) / max(rows - 1, 1) if rows > 1 else 0.0
        u = -L / 2 + 1.0
        while u < L / 2 - 1.0:
            px, py = cx + ux * u + vx * v, cy + uy * u + vy * v
            if inner_in.contains(Point(px, py)) and not near_hard(Point(px, py), 0.6):
                PLANT.append([round(px, 2), round(py, 2), round(h(px, py), 3), zid, kind, r_])
            u += rng.uniform(1.9, 2.6)
note(f"moved {len(moved)} spots off houses, stairs or rock; dropped {len(dropped)}: {dropped}")
for m in moved:
    print("  moved", m)

# -- 6. checks: nothing paved on a plot or in a tower base -----------------------------------------------------------------------
bad = 0
for typ, zid, name, g, it in REG:
    over = g.intersection(PLOTS).area + g.intersection(TOWERS).area
    if over > 0.01:
        bad += 1
        print("ON A PLOT", name, over)
for pc in PIECES:
    if Polygon(pc["ring"]).intersection(PLOTS).area > 0.01:
        bad += 1
note(f"cover on a house plot or tower base: {bad} pieces")
area = {}
for g in GRID:
    pass
for typ, zid, name, g, it in REG:
    area[typ] = area.get(typ, 0) + g.area
note("cover area by type (sq studs): " + ", ".join(f"{k} {v:.0f}" for k, v in sorted(area.items())))

json.dump({"stairs": STAIRS, "grid": GRID, "pieces": PIECES, "court": COURT_OUT, "trees": TREES, "beds": BEDS, "furniture": FURN,
           "bushes": BUSH, "tufts": TUFT, "plants": PLANT, "checks": CHECKS,
           "zones": {k: [[round(x, 2), round(y, 2)] for x, y in list(v.exterior.coords)[:-1]] for k, v in ZONES.items()}},
          open(OUT, "w"))
print("wrote", OUT, "grid regions", len(GRID), "pieces", len(PIECES), "trees", len(TREES), "bushes", len(BUSH), "tufts", len(TUFT),
      "plants", len(PLANT), "beds", len(BEDS), "furniture", len(FURN))
