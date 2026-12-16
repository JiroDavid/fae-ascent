"""City of Aster density pass: infill row houses, slim towers and ground cover for the bare ground Jiro circled.
PLANNING ONLY. Pure Python 3 + PIL, reads the baked terrain (fterrain.py) and the foundation (foundation_layout.json,
plots.json) and writes NEW files only:
    art/plan/density_plots.json   infill plots (id 41+, tier 4), row blocks, slim towers, new lanes and squares
    art/plan/density_zones.json   ground cover polygons (paving A-F), tree wells, flower beds, street furniture
    art/out/preview/density_plan.png   top-down plan of the whole city
    art/out/preview/density_zones.png  close-up of the west and centre with the ground cover
    python3 art/plan/density_plan.py            build, check, draw
    python3 art/plan/density_plan.py --check    only re-run the checks on the saved json
Blender coordinates, 1 unit = 1 stud, plan north = Blender -Y. Roblox position = (-x, floor, y).
Every existing plot, street, stair, square, terrace, wall and tower stays where it is: this file never writes plots.json,
foundation_layout.json or CityPlots.luau."""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fterrain as T  # noqa: E402

LAY = json.load(open(os.path.join(HERE, "foundation_layout.json")))
OLD = json.load(open(os.path.join(HERE, "plots.json")))["plots"]
PREVIEW = os.path.join(HERE, "..", "out", "preview")
OUT_PLOTS = os.path.join(HERE, "density_plots.json")
OUT_ZONES = os.path.join(HERE, "density_zones.json")

PLAZA_C = (-300.0, -25.0)
PLAZA_KEEP = LAY["keepout"][0]["circle"][2]   # 178.1, colonnade keep-out
DISC_EDGE = 190.0                             # the plaza podium drops away here
HOUSE_PLAZA = DISC_EDGE + 4.0                 # houses stand at least 4 off the podium foot
WALL_CLEAR = 6.0                              # from the wall face, same rule as check_fit.py
OLD_PLOT_GAP = 6.0                            # from existing plots, same rule as check_fit.py
MIN_ALLEY = 3.0
DOOR_REACH = 12.0
FONT = "/usr/share/fonts/truetype/dejavu/"


# -- geometry ------------------------------------------------------------------------------------------------------------
def r2(v):
    return round(v, 2)


def rp(p):
    return [r2(p[0]), r2(p[1])]


def rect(cx, cy, w, d, yaw):
    """FL, FR, BR, BL corners; local -y is the front (door) side, as in layout.py."""
    c, s = math.cos(yaw), math.sin(yaw)
    return [(cx + c * x - s * y, cy + s * x + c * y) for x, y in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]


def front_dir(yaw):
    return (math.sin(yaw), -math.cos(yaw))


def yaw_of(front):
    return math.atan2(front[0], -front[1])


def compass(v):
    ang = math.degrees(math.atan2(v[0], -v[1])) % 360
    return ["north", "north-east", "east", "south-east", "south", "south-west", "west", "north-west"][int((ang + 22.5) // 45) % 8]


def dseg(p, a, b):
    return T.dist_seg(p, a, b)


def seg_x(a, b, c, d):
    def orient(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    o1, o2, o3, o4 = orient(a, b, c), orient(a, b, d), orient(c, d, a), orient(c, d, b)
    return (o1 > 0) != (o2 > 0) and (o3 > 0) != (o4 > 0)


def seg_seg(a, b, c, d):
    if seg_x(a, b, c, d):
        return 0.0
    return min(dseg(a, c, d), dseg(b, c, d), dseg(c, a, b), dseg(d, a, b))


def bbox(pts, grow=0.0):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return (min(xs) - grow, min(ys) - grow, max(xs) + grow, max(ys) + grow)


def bb_far(b1, b2, d):
    return b1[0] > b2[2] + d or b2[0] > b1[2] + d or b1[1] > b2[3] + d or b2[1] > b1[3] + d


def poly_poly(P, Q):
    """Distance between two closed polygons; 0 when they touch or overlap."""
    if any(T.inpoly(p, Q) for p in P) or any(T.inpoly(q, P) for q in Q):
        return 0.0
    best = 1e9
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        for j in range(len(Q)):
            best = min(best, seg_seg(a, b, Q[j], Q[(j + 1) % len(Q)]))
    return best


def overlap_area_free(P, Q, tol=0.05):
    """True when two convex polygons only touch (shared party wall) or are apart."""
    for poly in (P, Q):
        for i in range(len(poly)):
            a, b = poly[i], poly[(i + 1) % len(poly)]
            nx, ny = -(b[1] - a[1]), b[0] - a[0]
            ln = math.hypot(nx, ny) or 1
            nx, ny = nx / ln, ny / ln
            pa = [p[0] * nx + p[1] * ny for p in P]
            pb = [q[0] * nx + q[1] * ny for q in Q]
            if max(pa) <= min(pb) + tol or max(pb) <= min(pa) + tol:
                return True
    return False


def poly_line(P, pts):
    """Distance from a polygon to a polyline; 0 when the line enters it."""
    if any(T.inpoly(p, P) for p in pts):
        return 0.0
    best = 1e9
    bp = bbox(P)
    for k in range(len(pts) - 1):
        a, b = pts[k], pts[k + 1]
        if bb_far(bp, bbox([a, b]), best):
            continue
        for i in range(len(P)):
            best = min(best, seg_seg(P[i], P[(i + 1) % len(P)], a, b))
    return best


def poly_point(P, q):
    if T.inpoly(q, P):
        return 0.0
    return min(dseg(q, P[i], P[(i + 1) % len(P)]) for i in range(len(P)))


def circle(cx, cy, r, n=32):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def strip_poly(pts, w):
    """Outline of a straight-segment polyline of width w (mitred joints)."""
    h = w / 2
    left, right = [], []
    for i, p in enumerate(pts):
        if i == 0:
            t = (pts[1][0] - p[0], pts[1][1] - p[1])
        elif i == len(pts) - 1:
            t = (p[0] - pts[i - 1][0], p[1] - pts[i - 1][1])
        else:
            t1 = (p[0] - pts[i - 1][0], p[1] - pts[i - 1][1])
            t2 = (pts[i + 1][0] - p[0], pts[i + 1][1] - p[1])
            l1, l2 = math.hypot(*t1), math.hypot(*t2)
            t = (t1[0] / l1 + t2[0] / l2, t1[1] / l1 + t2[1] / l2)
        ln = math.hypot(*t)
        n = (-t[1] / ln, t[0] / ln)
        k = h
        if 0 < i < len(pts) - 1:
            t1 = (p[0] - pts[i - 1][0], p[1] - pts[i - 1][1])
            l1 = math.hypot(*t1)
            cosv = abs(n[0] * (-t1[1] / l1) + n[1] * (t1[0] / l1))
            k = h / max(cosv, 0.5)
        left.append((p[0] + n[0] * k, p[1] + n[1] * k))
        right.append((p[0] - n[0] * k, p[1] - n[1] * k))
    return left + right[::-1]


def area_of(P):
    return abs(sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P)))) / 2


def length(pts):
    return sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))


def at_len(pts, s):
    for i in range(len(pts) - 1):
        L = math.dist(pts[i], pts[i + 1])
        if s <= L or i == len(pts) - 2:
            t = 0 if L == 0 else min(1.0, s / L)
            a, b = pts[i], pts[i + 1]
            tang = ((b[0] - a[0]) / (L or 1), (b[1] - a[1]) / (L or 1))
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), tang
        s -= L
    return pts[-1], (1.0, 0.0)


def wall_pts(name, x0, x1):
    w = next(v for v in LAY["walls"] + LAY["links"] if v["name"] == name)
    return [tuple(p) for p in w["pts"] if x0 <= p[0] <= x1]


# -- what is already there ---------------------------------------------------------------------------------------------
def old_shape(p):
    if p.get("round"):
        return circle(p["centre"][0], p["centre"][1], p["round"], 40)
    return [tuple(q) for q in p["corners"]]


OLD_SHAPES = [(p["id"], p["name"], old_shape(p), bbox(old_shape(p))) for p in OLD if p["id"] not in (4, 10)]
STREETS = [(s["name"], [tuple(q) for q in s["pts"]], s["w"]) for s in LAY["streets"]]
WALKS = [(w["name"], [tuple(w["a"]), tuple(w["b"])], w["w"]) for w in LAY["walks"] + LAY["wallstairs"]]
AREAS = [(a["name"], [tuple(q) for q in a["poly"]], a["kind"]) for a in LAY["areas"]]
TERR = [(t["name"], [tuple(q) for q in t["poly"]]) for t in LAY["terraces"] if t.get("poly")]
WALLS = [(w["name"], [tuple(q) for q in w["pts"]], w["T"]) for w in LAY["walls"] + LAY["links"]]
TOWERS = [(t["id"], (t["x"], t["y"]), t["r"] * (1.42 if t["shape"] == "square" else 1.0)) for t in LAY["towers"]]
for _n, _pts, _w in STREETS + WALKS + WALLS:
    pass


def terrain_span(P, grow_rock=2.0, step=2.0):
    """lo, hi of the ground under P and whether any rock, sea or plaza podium lies under it (or within grow_rock)."""
    lo, hi, kinds = T.span(P, step)
    bad = bool(kinds & {0, 3, 4})
    if not bad and grow_rock > 0:
        c = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P))
        for p in P:
            v = (p[0] - c[0], p[1] - c[1])
            ln = math.hypot(*v) or 1
            q = (p[0] + v[0] / ln * grow_rock * 1.42, p[1] + v[1] / ln * grow_rock * 1.42)
            if T.kind(*q) in (0, 3, 4):
                bad = True
                break
    return lo, hi, bad


def clearances(P, lanes, squares, towers_new, skip_lane=None):
    """Smallest clearance of footprint P from every kind of thing it must keep off. Returns {kind: (value, what)}."""
    out = {}
    bp = bbox(P)

    def put(k, v, what):
        if k not in out or v < out[k][0]:
            out[k] = (v, what)
    for name, pts, w in WALLS:
        if bb_far(bp, bbox(pts), w / 2 + 40):
            continue
        put("wall", poly_line(P, pts) - w / 2, name)
    for tid, c, r in TOWERS:
        if math.dist(c, ((bp[0] + bp[2]) / 2, (bp[1] + bp[3]) / 2)) > 200:
            continue
        put("wall", poly_point(P, c) - r, f"wall tower {tid}")
    put("plaza", poly_point(P, PLAZA_C) - DISC_EDGE, "plaza podium")
    for pid, name, Q, bq in OLD_SHAPES:
        if bb_far(bp, bq, 60):
            continue
        put("old plot", poly_poly(P, Q), f"#{pid} {name}")
    for name, pts, w in STREETS + WALKS + FIX_WALKS:
        if bb_far(bp, bbox(pts), w / 2 + 40):
            continue
        put("street", poly_line(P, pts) - w / 2, name)
    for name, Q, kind in AREAS:
        if bb_far(bp, bbox(Q), 40):
            continue
        put("square", poly_poly(P, Q), name)
    for name, Q in TERR:
        if bb_far(bp, bbox(Q), 40):
            continue
        put("terrace", poly_poly(P, Q), name)
    for ln in lanes:
        if ln["name"] == skip_lane:
            continue
        put("lane", poly_line(P, ln["pts"]) - ln["w"] / 2, ln["name"])
    for sq in squares:
        put("new square", poly_poly(P, sq["poly"]), sq["name"])
    for t in towers_new:
        put("new tower", poly_point(P, t["centre"]) - t["base_r"], t["id"])
    return out


NEED = {"wall": WALL_CLEAR, "plaza": HOUSE_PLAZA - DISC_EDGE, "old plot": OLD_PLOT_GAP, "street": 1.0, "square": 2.0,
        "terrace": 2.0, "lane": 0.5, "new square": 0.5, "new tower": 2.0}


def nearest_path(p, lanes, squares):
    """Distance from p to the nearest walkable path edge (streets, stairs, squares, new lanes and squares)."""
    best, what = 1e9, ""
    for name, pts, w in STREETS + WALKS:
        if bb_far((p[0], p[1], p[0], p[1]), bbox(pts), w / 2 + 30):
            continue
        d = min(dseg(p, pts[i], pts[i + 1]) for i in range(len(pts) - 1)) - w / 2
        if d < best:
            best, what = d, name
    for name, Q, kind in AREAS:
        if kind != "square":
            continue
        d = poly_point(Q, p)
        if d < best:
            best, what = d, name
    for ln in lanes:
        d = min(dseg(p, ln["pts"][i], ln["pts"][i + 1]) for i in range(len(ln["pts"]) - 1)) - ln["w"] / 2
        if d < best:
            best, what = d, ln["name"]
    for sq in squares:
        d = poly_point(sq["poly"], p)
        if d < best:
            best, what = d, sq["name"]
    return max(0.0, best), what


# -- the plan: Jiro's circled zones, new lanes, squares, row blocks, towers ------------------------------------------------
# Jiro's screenshot (NEW/bare_ground_marked.png) was taken from the north looking south, so its top edge is the SOUTH wall.
# Each zone keeps his wording in "jiro" and gives the real compass position in "where".
ZONES = [
    dict(id="Z1", name="South Wall Quarter", jiro="big strip along the wall above the plaza (top of his picture)",
         where="south of the plaza, between the plaza podium, the south city wall and the rock rim at x -60",
         city=[(-560, 35), (-478, 35), (-470, 100), (-420, 145), (-300, 172), (-180, 145), (-110, 90), (-78, 150), (-50, 240), (-24, 346)],
         wall=("Wall 03 (land)", -560, -24), label_at=(-268, 312)),
    dict(id="Z2", name="Guild Back Corner", jiro="the corner to the right of that strip (his 'NE corner')",
         where="south of the Guild Hall, west of Garden Lane and the Herbalist's Cottage, up to the south wall",
         city=[(-24, 346), (-50, 240), (-78, 150), (-110, 90), (112, 96), (112, 170), (96, 200), (110, 300), (110, 352)],
         wall=("Stepped wall 2", -24, 110), label_at=(-34, 108)),
    dict(id="Z3", name="Castle Mews Pocket", jiro="small pocket on the far left, beside the castle",
         where="on Castle Hill between the castle's north side, the Barracks Yard and the west wall",
         city=[(-1040, -126), (-760, -126), (-760, -160), (-845, -160), (-845, -215), (-880, -232), (-940, -200), (-1010, -160)],
         wall=None),
    dict(id="Z4", name="Weavers Quarter", jiro="big area left of and below the plaza (his 'west and south-west')",
         where="north-west of the plaza: from the castle cliff to Chapel Walk, up to the north wall",
         city=[(-150, -345), (-150, -270), (-300, -270), (-300, -205), (-400, -170), (-460, -120), (-488, -45), (-562, -45),
               (-562, -240), (-600, -300), (-640, -318)],
         wall=("Wall 05 (land)", -640, -150), label_at=(-505, -318)),
    dict(id="Z5", name="Chapel Crescent", jiro="strip under the plaza between the plaza and the cathedral walk (his 'south of the plaza')",
         where="north-east of the plaza, between the plaza podium and Chapel Walk",
         city=[(-293, -255), (-140, -255), (-105, -205), (-92, -130), (-122, -80), (-200, -165), (-293, -205)], wall=None),
    dict(id="Z6", name="Lamplighters Block", jiro="block right of that, beside the plaza (his 'south-east block')",
         where="east of the plaza: between the Plaza East Steps, Main Street, the Cathedral Forecourt and the Town Hall",
         city=[(-108, -215), (60, -215), (60, -240), (102, -240), (102, -45), (-30, -38), (-80, -42), (-110, -120)], wall=None,
         label_at=(-12, -232)),
]

def arc_pts(a0, a1, r, step=6.0):
    n = max(2, int(abs(a1 - a0) / step) + 1)
    return [(PLAZA_C[0] + r * math.cos(math.radians(a0 + (a1 - a0) * k / (n - 1))),
             PLAZA_C[1] + r * math.sin(math.radians(a0 + (a1 - a0) * k / (n - 1)))) for k in range(n)]


RING_R = 197.0   # centre line of the podium ring lanes (10 wide: 192 to 202 from the plaza centre)
LANES = [
    dict(name="Weavers Lane", zone="Z4", w=12, pave="B", pts=[(-300, -262), (-535, -262)],
         joins="Chapel Walk at the foot of the Plaza North Steps"),
    dict(name="Podium Ring North-West", zone="Z4", w=10, pave="B", pts=arc_pts(266, 190, RING_R),
         joins="Spindle Link beside the Plaza North Steps; runs round the podium foot towards the Castle Stair"),
    dict(name="Spindle Link", zone="Z4", w=10, pave="B", pts=[(-314, -224), (-314, -262)], joins="Podium Ring North-West and Weavers Lane"),
    dict(name="Podium Ring South-West", zone="Z1", w=10, pave="B", pts=arc_pts(96, 160, RING_R),
         joins="Well Lane West and Dyers Lane"),
    dict(name="Podium Ring South-East", zone="Z1", w=10, pave="B", pts=arc_pts(84, 30, RING_R), joins="Well Lane East"),
    dict(name="Well Lane West", zone="Z1", w=10, pave="B", pts=[(-318, 172), (-318, 236)], joins="Podium Ring South-West and Tanners Well"),
    dict(name="Well Lane East", zone="Z1", w=10, pave="B", pts=[(-282, 172), (-282, 236)], joins="Podium Ring South-East and Tanners Well"),
    dict(name="Tanners Lane", zone="Z1", w=12, pave="B", pts=[(-525, 250), (-125, 250)], joins="South Walk (extended) at Tanners Well"),
    dict(name="South Walk Link", zone="Z1", w=14, pave="B", pts=[(-300, 223), (-300, 250)], joins="South Walk and the Plaza South Steps"),
    dict(name="Dyers Lane", zone="Z1", w=10, pave="B", pts=[(-525, 250), (-525, 72), (-489, 44)], joins="Tanners Lane and the Podium Ring South"),
    dict(name="Chantry Lane", zone="Z6", w=12, pave="B", pts=[(-22, -45), (-40, -63), (-40, -210)],
         joins="Main Street at the top of the Plaza East Steps and the Cathedral Forecourt"),
    dict(name="Court Passage", zone="Z6", w=10, pave="B", pts=[(-40, -145.5), (0, -145.5)], joins="Chantry Lane and Lamplighters Court"),
    dict(name="Guildside Lane", zone="Z2", w=12, pave="B", pts=[(116, 135), (-45, 135)], joins="Garden Lane"),
    dict(name="Guild Close", zone="Z2", w=10, pave="B", pts=[(40, 135), (40, 316)], joins="Guildside Lane"),
    dict(name="Castle Mews", zone="Z3", w=10, pave="B", pts=[(-750, -140), (-980, -140)], joins="Barracks Lane"),
]

SQUARES = [
    dict(name="Weavers Square", zone="Z4", centre=(-535, -262), w=36, d=36, feature="well"),
    dict(name="Tanners Well", zone="Z1", centre=(-300, 252), w=44, d=34, feature="mini fountain (T1_FOUNTAIN_HERALDRY)"),
    dict(name="Lamplighters Court", zone="Z6", centre=(22, -130), w=48, d=44, feature="mini fountain (T1_FOUNTAIN_HERALDRY)"),
    dict(name="Guild Back Court", zone="Z2", centre=(40, 135), w=30, d=30, feature="market well trough (MARKET_WELL_TROUGH)"),
]

# The plaza podium stands about 20 above the ground round it. The foundation's Plaza North Steps and Plaza South Steps end
# 18 to 19 studs ABOVE the ground at their foot, and the Chapel Steps start 20 above the end of Chapel Walk (see their
# "end_raised"/"start_raised" in foundation_layout.json). Without a lower flight the new quarters cannot be walked to.
# These three lower flights are PROPOSED foundation additions (nothing existing moves; each sits on top of the walk under it).
def _walk(name):
    return next(w for w in LAY["walks"] if w["name"] == name)


FIXES = [
    dict(name="Plaza North Steps lower flight", a=tuple(_walk("Plaza North Steps")["b"]), b=(-300.0, -268.0), w=14.0,
         z_from=_walk("Plaza North Steps")["treads"][-1][2], over="the first 45 studs of Chapel Walk (its north leg)"),
    dict(name="Plaza South Steps lower flight", a=tuple(_walk("Plaza South Steps")["b"]), b=(-300.0, 222.0), w=14.0,
         z_from=_walk("Plaza South Steps")["treads"][-1][2], over="South Walk (all of it)"),
    dict(name="Chapel Steps lower flight", a=tuple(_walk("Chapel Steps")["a"]), b=(-172.0, -262.0), w=14.0,
         z_from=_walk("Chapel Steps")["treads"][0][2], over="the east end of Chapel Walk"),
]
for _fx in FIXES:
    _fx["z_to"] = round(T.h(*_fx["b"]) + 0.45, 3)
    _rise = _fx["z_from"] - _fx["z_to"]
    _L = math.dist(_fx["a"], _fx["b"])
    _fx["steps"] = max(1, math.ceil(_rise / 1.25 - 1e-6))
    while _L / _fx["steps"] >= 3.2 and _rise / (_fx["steps"] + 1) > 0.9:
        _fx["steps"] += 1
    _fx["rise"] = round(_rise / _fx["steps"], 3)
    _fx["tread"] = round(_L / _fx["steps"], 3)
FIX_WALKS = [(f["name"], [f["a"], f["b"]], f["w"]) for f in FIXES]


# row blocks: houses stand along one side of a straight path piece a -> b (points on the path centre line),
# their fronts 'setback' studs off the path edge, doors facing 'face'. sizes (w along the path, d deep, height).
# gaps: studs after each house; 0 = shared party wall, 3 to 6 = alley.
ROWS = [
    dict(block="A", name="Weavers Row", zone="Z4", on="Weavers Lane", a=(-316, -262), b=(-520, -262), face=(0, 1),
         houses=[(30, 26, 36), (26, 24, 30), (32, 28, 38), (26, 24, 28), (30, 26, 34), (28, 24, 30)], gaps=[0, 4, 0, 4, 0]),
    dict(block="B", name="Spindle Row", zone="Z4", on="Weavers Lane", a=(-322, -262), b=(-480, -262), face=(0, -1),
         houses=[(30, 24, 32), (28, 24, 28), (32, 24, 34), (26, 22, 26)], gaps=[0, 4, 0]),
    dict(block="C", name="Podium Row West", zone="Z4", on="Podium Ring North-West", arc=(255, 192), r_front=RING_R + 6,
         houses=[(28, 24, 30), (26, 24, 28), (30, 24, 32), (26, 22, 28)], gaps=[4, 4, 4]),
    dict(block="D", name="Bellwright Row", zone="Z4", on="Chapel Walk", a=(-290, -262), b=(-160, -262), face=(0, 1),
         houses=[(30, 28, 36), (28, 26, 32), (30, 26, 34), (28, 26, 38)], gaps=[4, 0, 4]),
    dict(block="E", name="Chapel Row", zone="Z5", on="Chapel Walk", a=(-288, -262), b=(-160, -262), face=(0, -1),
         houses=[(30, 24, 30), (26, 24, 28), (32, 24, 34), (26, 22, 26)], gaps=[0, 4, 0]),
    dict(block="F", name="Tanners Row", zone="Z1", on="Tanners Lane", a=(-515, 250), b=(-322, 250), face=(0, 1),
         houses=[(32, 26, 34), (28, 24, 30), (30, 26, 36), (34, 26, 32), (28, 24, 28)], gaps=[0, 4, 0, 4]),
    dict(block="G", name="Cobblers Row", zone="Z1", on="Tanners Lane", a=(-276, 250), b=(-128, 250), face=(0, 1),
         houses=[(30, 26, 32), (32, 26, 36), (28, 24, 30), (30, 26, 34)], gaps=[4, 0, 4]),
    dict(block="H", name="Potters Row", zone="Z1", on="Tanners Lane", a=(-515, 250), b=(-322, 250), face=(0, -1),
         houses=[(30, 26, 32), (32, 26, 36), (26, 24, 28), (30, 26, 34), (28, 24, 30)], gaps=[4, 0, 4, 0]),
    dict(block="I", name="Podium Row South-West", zone="Z1", on="Podium Ring South-West", arc=(98, 158), r_front=RING_R + 6,
         houses=[(28, 24, 30), (26, 24, 28), (30, 24, 32), (26, 22, 28)], gaps=[4, 4, 4]),
    dict(block="J", name="Podium Row South-East", zone="Z1", on="Podium Ring South-East", arc=(82, 32), r_front=RING_R + 6,
         houses=[(28, 24, 30), (30, 24, 32), (26, 22, 28), (28, 24, 30)], gaps=[4, 4, 4]),
    dict(block="K", name="Lamplighters Row", zone="Z6", on="Main Street", a=(-14, -25.4), b=(101, -37.2), face=(0, 1),
         houses=[(28, 26, 36), (26, 26, 32), (30, 26, 38), (24, 24, 30)], gaps=[0, 4, 0]),
    dict(block="L", name="Chantry Row", zone="Z6", on="Chantry Lane", a=(-40, -86), b=(-40, -208), face=(-1, 0),
         houses=[(28, 26, 34), (26, 24, 30), (30, 26, 36), (26, 24, 28)], gaps=[0, 11, 0]),
    dict(block="M", name="Guild Close Row", zone="Z2", on="Guild Close", a=(40, 150), b=(40, 314), face=(-1, 0),
         houses=[(30, 26, 34), (26, 24, 30), (30, 26, 32), (28, 24, 28)], gaps=[0, 4, 0]),
    dict(block="N", name="Castle Mews Row", zone="Z3", on="Castle Mews", a=(-862, -140), b=(-980, -140), face=(0, 1),
         houses=[(32, 24, 36), (28, 24, 32), (30, 24, 34)], gaps=[4, 4]),
]

POCKETS = [
    dict(name="Cliffside Orchard", zone="Z4", type="E", poly=[(-552, -236), (-500, -236), (-496, -160), (-520, -128), (-552, -128)],
         note="fruit trees in rough grass under the castle cliff, a dirt path through it, beehives"),
    dict(name="Dyers Drying Green", zone="Z1", type="E", poly=[(-517, 118), (-494, 118), (-494, 214), (-517, 214)],
         note="cloth-drying poles with coloured cloth, herb beds along the edge"),
    dict(name="Coopers Allotments", zone="Z1", type="E", poly=[(-272, 262), (-142, 262), (-142, 292), (-272, 292)],
         note="vegetable plots in rows split by dirt paths, a tool shed and a water butt"),
    dict(name="Guild Allotments", zone="Z2", type="E", poly=[(-36, 152), (22, 152), (22, 220), (4, 220), (-7, 206), (-20, 190), (-32, 172)],
         note="training-ground herb garden for the guild: practice dummies at one end, herb rows"),
]

TOWERS_PLAN = [
    dict(id="T1", name="Weavers Watch", centre=(-560, -292), r=9, h=56, enterable=True, zone="Z4"),
    dict(id="T2", name="Bellwright Tower", centre=(-150, -300), r=8, h=50, enterable=False, zone="Z4"),
    dict(id="T3", name="Tanners Spire", centre=(-330, 297), r=9, h=54, enterable=False, zone="Z1"),
    dict(id="T4", name="Southwall Tower", centre=(-118, 284), r=8, h=48, enterable=False, zone="Z1"),
    dict(id="T5", name="Guild Close Tower", centre=(62, 304), r=9, h=58, enterable=True, zone="Z2"),
    dict(id="T6", name="Lamplighter Tower", centre=(74, -110), r=8, h=50, enterable=False, zone="Z6"),
    dict(id="T7", name="Dyers Tower", centre=(-548, 262), r=8, h=46, enterable=False, zone="Z1"),
    dict(id="T8", name="Chapel Tower", centre=(-180, -208), r=8, h=48, enterable=False, zone="Z5"),
]

# plaza view lines the towers must keep out of: east down Main Street, west up the Castle Stair, and the north/south steps
VIEW_LINES = [
    ("plaza east view (Main Street)", [(-122, -25), (120, -40)], 50),
    ("plaza west view (Castle Stair)", [(-478, -25), (-700, -25)], 60),
    ("plaza north steps axis", [(-300, -203), (-300, -340)], 30),
    ("plaza south steps axis", [(-300, 153), (-300, 330)], 30),
]

TRADES = [
    ("Weaver's House", "loom window: a wide low ground-floor window with a timber lintel"),
    ("Dyer's House", "dyed cloth drying on poles under the eaves"),
    ("Cooper's House", "barrel-hoop sign and a side cart door"),
    ("Chandler's House", "candle shop counter with a fold-down shutter"),
    ("Potter's House", "kiln chimney at the back, pots on the sill"),
    ("Cobbler's House", "boot sign on an iron bracket, low bow window"),
    ("Rope-maker's House", "rope coils on wall pegs, long side passage"),
    ("Scribe's House", "tall narrow house with a study oriel on the upper floor"),
    ("Fletcher's House", "arrow-bundle sign, open loft hatch with a hoist beam"),
    ("Tinker's House", "pots and pans hung from the jetty beam"),
    ("Glass-cutter's House", "small leaded panes and a glowing mana-crystal lamp in the window"),
    ("Bookbinder's House", "stepped gable, books stacked on the window seat"),
    ("Locksmith's House", "iron-studded door and a giant key sign"),
    ("Lamp-maker's House", "three hanging lanterns across the front"),
    ("Saddler's House", "arched cart door, harness on a rail"),
    ("Net-mender's House", "outside stair to the upper door, nets on the rail"),
    ("Mason's House", "stone ground floor with heavy quoins, carved crest"),
    ("Retired Guard's House", "crossed-sword plaque over the door, flower boxes"),
    ("Herb-seller's House", "herb bundles drying under the eaves, green door"),
    ("Baker's Cottage", "bread oven bulging from the side wall, flour sacks"),
    ("Rune-carver's House", "carved rune band round the door frame, faint blue glow"),
    ("Sword-polisher's House", "whetstone wheel under a lean-to, crossed swords sign"),
    ("Crystal-cutter's House", "mana crystals on the window ledge, teal glow"),
    ("Washerwoman's House", "laundry line between upper windows, wash tub at the door"),
    ("Minstrel's House", "balcony with a lute hung on the wall"),
    ("Mapmaker's House", "round attic window, painted map on the shutter"),
    ("Toymaker's House", "carved wooden figures on the sill, bright shutters"),
    ("Tanner's House", "hides stretched on a frame at the side"),
    ("Smith's Widow's House", "old anvil used as a door step, ivy on the wall"),
    ("Brewer's House", "barrel stack and a hop vine over the door"),
    ("Apprentice Mage's House", "crooked chimney with a mana-crystal finial"),
    ("Broom-maker's House", "brooms leaning by the door, thatched porch hood"),
    ("Clockmaker's House", "small clock face in the gable"),
    ("Candle-dipper's House", "wax-dripped shutters, rack of candles"),
    ("Cartwright's House", "spare wheel on the wall, wide timber gate"),
    ("Embroiderer's House", "embroidered banner hung from the upper window"),
    ("Spice-seller's House", "striped awning over a spice counter"),
    ("Fishwife's House", "salt-cod rack, blue painted door"),
    ("Scholar's Lodging", "window-seat bay and book-lined loft"),
    ("Old Adventurer's Lodging", "battered shield and spear crossed over the door"),
    ("Gardener's House", "climbing roses over the whole front"),
    ("Woodcarver's House", "carved bargeboards and a carved bear by the door"),
    ("Bell-founder's House", "small bronze bell under the gable"),
    ("Hatter's House", "hat-shaped sign, bay window with hats"),
    ("Mercenary's Lodging", "sword rack by the door, crossed-sword banner"),
    ("Midwife's House", "lantern over the door kept lit, herb pots"),
    ("Archivist's House", "tall arched upper window, scroll racks"),
    ("Healer's House", "white door with a green crystal sign"),
    ("Jeweller's House", "barred bay window, crystal sign"),
    ("Fiddler's House", "tiny balcony and painted music notes on the shutters"),
    ("Watchman's House", "lantern hook and a watch rattle by the door"),
    ("Stonecutter's House", "rough-cut stone front, chisel sign"),
    ("Wool-merchant's House", "wool bales hoisted to the loft door"),
    ("Mana-lamp Keeper's House", "rack of crystal lamp globes, teal glow at dusk"),
    ("Pie-seller's House", "hatch window counter, steam vent"),
    ("Basket-weaver's House", "baskets stacked to the eaves"),
    ("Printer's House", "broadsheets pinned on the wall"),
    ("Dye-vat House", "coloured vats under a lean-to roof"),
    ("Smokehouse Cottage", "smoke louvre on the ridge"),
    ("Copper-beater's House", "hammered copper pans and a teal copper hood"),
]
ROOFS = ["steep gable to the lane", "side gable with two dormers", "jettied upper floor, gable to the lane", "hipped roof with a small turret corner",
         "cross gable with a bay", "half-hipped roof and a balcony", "stepped stone gable", "gable with an outside stair"]


def offset_line(a, b, face, dist):
    """The straight frontage line parallel to a->b, dist studs off it towards the side opposite to 'face'."""
    u = (b[0] - a[0], b[1] - a[1])
    L = math.hypot(*u)
    u = (u[0] / L, u[1] / L)
    n = (-u[1], u[0])
    if n[0] * face[0] + n[1] * face[1] > 0:
        n = (-n[0], -n[1])
    return (a[0] + n[0] * dist, a[1] + n[1] * dist), (b[0] + n[0] * dist, b[1] + n[1] * dist), u, (-n[0], -n[1])


def path_width(name):
    for ln in LANES:
        if ln["name"] == name:
            return ln["w"]
    for n, pts, w in STREETS + WALKS:
        if n == name:
            return w
    raise KeyError(name)


def house_floor(P, front_mid, f):
    lo, hi, bad = terrain_span(P)
    rec = {"ground_min": r2(lo), "ground_max": r2(hi), "slope": r2(hi - lo)}
    if hi - lo > 3.0:
        tlo, thi, _ = terrain_span(grow_rect(P, 3.0), 0.0)
        rec.update(floor=r2(thi + 0.6), levelled=True, terrace_height=r2(thi + 0.6 - tlo))
    else:
        rec.update(floor=r2(hi + 0.2), levelled=False)
    street_z = T.h(front_mid[0] + f[0] * 2.5, front_mid[1] + f[1] * 2.5)
    rec["front_step_rise"] = r2(rec["floor"] - street_z)
    return rec, bad


def grow_rect(P, g):
    cx = sum(p[0] for p in P) / len(P)
    cy = sum(p[1] for p in P) / len(P)
    a, b = P[0], P[1]
    u = ((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b))
    c = P[2]
    v = ((c[0] - b[0]) / math.dist(b, c), (c[1] - b[1]) / math.dist(b, c))
    out = []
    for p in P:
        su = 1 if (p[0] - cx) * u[0] + (p[1] - cy) * u[1] > 0 else -1
        sv = 1 if (p[0] - cx) * v[0] + (p[1] - cy) * v[1] > 0 else -1
        out.append((p[0] + (u[0] * su + v[0] * sv) * g, p[1] + (u[1] * su + v[1] * sv) * g))
    return out


def row_slots(row):
    """Yields (s, place(s, w, d) -> (cx, cy, yaw, front)) for a straight or an arc row; s is the running distance along the frontage."""
    w_path = path_width(row["on"])
    if "arc" in row:
        a0, a1 = math.radians(row["arc"][0]), math.radians(row["arc"][1])
        sgn = 1 if a1 > a0 else -1
        rf = row["r_front"]
        total = abs(a1 - a0) * rf

        def place(s, w, d):
            am = a0 + sgn * (s + w / 2) / rf
            rad = (math.cos(am), math.sin(am))
            f = (-rad[0], -rad[1])
            return PLAZA_C[0] + rad[0] * (rf + d / 2), PLAZA_C[1] + rad[1] * (rf + d / 2), yaw_of(f), f
        return total, place
    setback = row.get("setback", 1.0)
    fa, fb, u, f = offset_line(row["a"], row["b"], row["face"], w_path / 2 + setback)
    nb = (-f[0], -f[1])

    def place(s, w, d):
        return fa[0] + u[0] * (s + w / 2) + nb[0] * d / 2, fa[1] + u[1] * (s + w / 2) + nb[1] * d / 2, yaw_of(f), f
    return math.dist(fa, fb), place


def place_rows():
    houses, blocks, dropped = [], [], []
    hid = 41
    trade_i = 0
    for row in ROWS:
        L, place = row_slots(row)
        s = 0.0
        mine = []
        k = 0
        while k < len(row["houses"]):
            w, d, h = row["houses"][k]
            placed = False
            while s + w <= L + 0.01:
                cx, cy, yaw, f = place(s, w, d)
                P = rect(cx, cy, w, d, yaw)
                fm = ((P[0][0] + P[1][0]) / 2, (P[0][1] + P[1][1]) / 2)
                lo, hi, bad = terrain_span(P)
                cl = clearances(P, LANES, SQUARES, [], skip_lane=None)
                ok = not bad and all(cl[kk][0] >= NEED[kk] - 1e-6 for kk in cl)
                if ok:
                    for o in houses + mine:
                        if bb_far(bbox(P), bbox(o["poly"]), 4):
                            continue
                        g = poly_poly(P, o["poly"])
                        party = bool(mine) and o is mine[-1] and g < 0.05 and overlap_area_free(P, o["poly"])
                        if not party and g < MIN_ALLEY - 1e-6:
                            ok = False
                            break
                if ok:
                    placed = True
                    break
                s += 2.0
            if not placed:
                dropped.append((row["block"], k, (w, d, h)))
                k += 1
                continue
            trade, facade = TRADES[trade_i % len(TRADES)]
            trade_i += 1
            fl, _ = house_floor(P, fm, f)
            rec = {"id": hid, "poly": P, "block": row["block"], "w": w, "d": d, "h": h, "yaw": yaw, "front": f, "fm": fm,
                   "trade": trade, "facade": facade, "roof": ROOFS[(hid * 3) % len(ROOFS)], "row": row, "floorrec": fl, "clear": cl}
            mine.append(rec)
            hid += 1
            gap = row["gaps"][k] if k < len(row["gaps"]) else 4
            s += w + gap
            k += 1
        houses += mine
        blocks.append({"row": row, "houses": mine})
    return houses, blocks, dropped


for _sq in SQUARES:
    _sq["poly"] = rect(_sq["centre"][0], _sq["centre"][1], _sq["w"], _sq["d"], 0.0)
for _ln in LANES:
    _ln["pts"] = [tuple(p) for p in _ln["pts"]]


def check_towers(houses):
    out = []
    for t in TOWERS_PLAN:
        base_r = t["r"] + 3.0
        C = circle(t["centre"][0], t["centre"][1], base_r, 32)
        lo, hi, bad = terrain_span(C, 1.0)
        cl = clearances(C, LANES, [], [])
        hgap = min((poly_poly(C, h["poly"]) for h in houses), default=99.0)
        view = min((poly_line(C, pts) - w / 2, name) for name, pts, w in VIEW_LINES)
        problems = []
        if bad:
            problems.append("rock or podium under the base")
        for k, (v, what) in cl.items():
            need = {"street": 1.0, "lane": 0.5}.get(k, NEED.get(k, 0))
            if k == "plaza":
                need = 2.0
            if v < need - 1e-6:
                problems.append(f"{k} {v:.1f} from {what} (need {need})")
        if hgap < 2.0:
            problems.append(f"only {hgap:.1f} from a house")
        if view[0] < 0:
            problems.append(f"inside the {view[1]}")
        floor = hi + 2.0
        out.append(dict(t, base_r=base_r, floor=r2(floor), ground_min=r2(lo), ground_max=r2(hi), base_height=r2(floor - lo),
                        clear=cl, house_gap=r2(hgap), view_gap=r2(view[0]), view_line=view[1], problems=problems))
    return out


def zone_poly(z):
    pts = [tuple(p) for p in z["city"]]
    if z.get("wall"):
        name, x0, x1 = z["wall"]
        pts += wall_pts(name, x0, x1)
    return pts



# -- can you walk there? ------------------------------------------------------------------------------------------------
def path_elements(lanes, squares, with_fixes):
    els = []
    for st in LAY["streets"]:
        off = st["off"]
        els.append(dict(name=st["name"], pts=[tuple(q) for q in st["pts"]], w=st["w"], z=lambda p, o=off: T.h(*p) + o))
    for wk in LAY["walks"]:
        a, b, tr = tuple(wk["a"]), tuple(wk["b"]), wk["treads"]

        def zf(p, a=a, b=b, tr=tr):
            L = math.dist(a, b)
            sp = ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / L
            if sp < -0.6 or sp > L + 0.6:
                return None
            sp = max(0.0, min(L, sp))
            return next((t[2] for t in tr if t[0] - 1e-6 <= sp <= t[1] + 1e-6), tr[-1][2])
        els.append(dict(name=wk["name"], pts=[a, b], w=wk["w"], z=zf, stair=True))
    for ar in LAY["areas"]:
        Q = [tuple(q) for q in ar["poly"]]
        els.append(dict(name=ar["name"], poly=Q, z=(lambda p, zz=ar["z"]: zz) if ar.get("flat") else (lambda p, o=ar["off"]: T.h(*p) + o)))
    gh = next(q for q in OLD if q["id"] == 7)
    els.append(dict(name="Castle Gatehouse passage", poly=grow_any([tuple(q) for q in gh["corners"]], 3.0), z=lambda p, zz=gh["floor"]: zz))
    for ln in lanes:
        els.append(dict(name=ln["name"], pts=list(ln["pts"]), w=ln["w"], z=lambda p: T.h(*p) + 0.45))
    for sq in squares:
        els.append(dict(name=sq["name"], poly=list(sq["poly"]), z=lambda p: T.h(*p) + 0.6))
    if with_fixes:
        for fx in FIXES:
            def zf(p, fx=fx):
                a, b = fx["a"], fx["b"]
                L = math.dist(a, b)
                sp = ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / L
                if sp < -0.6 or sp > L + 0.6:
                    return None
                return fx["z_from"] + (fx["z_to"] - fx["z_from"]) * max(0.0, min(1.0, sp / L))
            els.append(dict(name=fx["name"], pts=[fx["a"], fx["b"]], w=fx["w"], z=zf, stair=True))
    for e in els:
        e["bb"] = bbox(e["pts"] if "pts" in e else e["poly"], (e.get("w", 0) / 2) + 2)
    return els


def _samples(e):
    out = []
    if "poly" in e:
        P = e["poly"]
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]
            n = max(1, int(math.dist(a, b) / 2))
            c = (sum(q[0] for q in P) / len(P), sum(q[1] for q in P) / len(P))
            for k in range(n):
                q = (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)
                v = (c[0] - q[0], c[1] - q[1])
                ln = math.hypot(*v) or 1
                out.append((q[0] + v[0] / ln * 0.5, q[1] + v[1] / ln * 0.5))
        return out
    pts = e["pts"]
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        L = math.dist(a, b)
        if L == 0:
            continue
        n = max(1, int(L / 2))
        nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        for k in range(n + 1):
            q = (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)
            for u in (-e["w"] / 2 + 0.5, 0.0, e["w"] / 2 - 0.5):
                out.append((q[0] + nx * u, q[1] + ny * u))
    return out


def _covers(e, p):
    if "poly" in e:
        return T.inpoly(p, e["poly"]) or poly_point(e["poly"], p) < 0.6
    pts = e["pts"]
    return min(dseg(p, pts[i], pts[i + 1]) for i in range(len(pts) - 1)) <= e["w"] / 2 + 0.6


def connectivity(lanes, squares, with_fixes):
    els = path_elements(lanes, squares, with_fixes)
    samples = [_samples(e) for e in els]
    n = len(els)
    adj = {i: set() for i in range(n)}
    for i in range(n):
        for j in range(i + 1, n):
            if bb_far(els[i]["bb"], els[j]["bb"], 0):
                continue
            ok = False
            for a, b in ((i, j), (j, i)):
                for p in samples[a]:
                    if not _covers(els[b], p):
                        continue
                    za, zb = els[a]["z"](p), els[b]["z"](p)
                    if za is not None and zb is not None and abs(za - zb) <= 1.3:
                        ok = True
                        break
                if ok:
                    break
            if ok:
                adj[i].add(j)
                adj[j].add(i)
    start = [i for i, e in enumerate(els) if e["name"] in ("Main Street", "Castle Stair") or (e.get("stair") and "pts" in e and
             math.dist(e["pts"][0], PLAZA_C) < 182 and e["name"].startswith("Plaza"))]
    seen, todo = set(start), list(start)
    while todo:
        k = todo.pop()
        for m in adj[k]:
            if m not in seen:
                seen.add(m)
                todo.append(m)
    return {e["name"] for i, e in enumerate(els) if i in seen}, {e["name"] for e in els}

# -- ground cover -------------------------------------------------------------------------------------------------------
PAVING = {
    "A": dict(name="main flagstone", ref="PAVING_MAIN_HIGHWAY: warm limestone flagstones, bevelled edges, kerb stones", colour="D8CDB8"),
    "B": dict(name="cobble lane", ref="PAVING_ALLEY_COBBLE: tumbled cobbles, packed earth joints, drainage channel", colour="CFC4AE"),
    "C": dict(name="herringbone", ref="PAVING_PLAZA_BORDER: terracotta herringbone inside a limestone border", colour="C9644A"),
    "D": dict(name="grass", ref="GRASS_POCKET_A/C: lawn with clover, tufts and dandelions", colour="9DB27B"),
    "E": dict(name="garden bed", ref="GRASS_POCKET_A: planted bed behind a low limestone kerb, flowers and herbs", colour="7E9A5C"),
    "F": dict(name="dirt footpath", ref="packed brown earth path with a few stepping flags", colour="A88A64"),
}


def house_free(P, houses, skip=None, need=0.5):
    for o in houses:
        if o is skip or bb_far(bbox(P), bbox(o["poly"]), need + 1):
            continue
        if poly_poly(P, o["poly"]) < need:
            return False
    return True


def ground_ok(P, lanes_too=True, extra=(), wall_need=1.0, plot_need=2.0):
    lo, hi, bad = terrain_span(P, 0.0)
    if bad:
        return False
    cl = clearances(P, LANES if lanes_too else [], SQUARES if lanes_too else [], [])
    need = {"wall": wall_need, "plaza": 0.0, "old plot": plot_need, "street": 0.0, "square": 0.5, "terrace": 0.5, "lane": 0.0, "new square": 0.0}
    return all(cl[k][0] >= need.get(k, 0) for k in cl)


def build_cover(houses, blocks, towers):
    cover = []
    for z in ZONES:
        cover.append(dict(type="D", name=f"{z['name']} base lawn", zone=z["id"], order=0, poly=zone_poly(z),
                          note="base layer: everything in the zone not covered by a later layer is grass with clover, tufts and small flowers"))
    # plaza foot path: a ring of dirt path round the podium foot where the zones meet it
    ring = [(PLAZA_C[0] + (DISC_EDGE + 2.5) * math.cos(a), PLAZA_C[1] + (DISC_EDGE + 2.5) * math.sin(a)) for a in
            [2 * math.pi * k / 96 for k in range(97)]]
    cover.append(dict(type="F", name="Podium Foot Path", zone="Z1/Z4/Z5", order=1, line=ring, w=5.0,
                      note="5 wide dirt path round the foot of the plaza podium, with low shrubs against the podium wall"))
    for ln in LANES:
        cover.append(dict(type=ln["pave"], name=ln["name"], zone=ln["zone"], order=4, line=[list(p) for p in ln["pts"]], w=ln["w"] + 2.0,
                          poly=strip_poly(ln["pts"], ln["w"] + 2.0),
                          note=f"{ln['w']:g} wide cobble lane plus a 1 stud flag apron each side up to the house fronts"))
    for sq in SQUARES:
        cover.append(dict(type="A", name=sq["name"], zone=sq["zone"], order=5, poly=sq["poly"],
                          note=f"small square, flagstone with a compass-star inlay, {sq['feature']} in the middle"))
    for t in towers:
        cover.append(dict(type="C", name=f"{t['id']} {t['name']} apron", zone=t["zone"], order=3,
                          poly=circle(t["centre"][0], t["centre"][1], t["base_r"] + 4.0, 32),
                          note="herringbone ring round the tower base, limestone border"))
    for pk in POCKETS:
        P = [tuple(p) for p in pk["poly"]]
        ok = ground_ok(P) and house_free(P, houses, need=2.0) and all(poly_point(P, t["centre"]) > t["base_r"] + 4 for t in towers)
        pk["ok"] = ok
        if ok:
            cover.append(dict(type=pk["type"], name=pk["name"], zone=pk["zone"], order=2, poly=P, note=pk["note"]))
    # alleys between houses and back gardens behind each row
    for b in blocks:
        hs = b["houses"]
        for i in range(len(hs) - 1):
            p, q = hs[i]["poly"], hs[i + 1]["poly"]
            g = poly_poly(p, q)
            if g >= MIN_ALLEY - 0.01:
                poly = [p[1], q[0], q[3], p[2]]
                cover.append(dict(type="F", name=f"Row {b['row']['block']} alley {hs[i]['id']}-{hs[i + 1]['id']}", zone=b["row"]["zone"],
                                  order=1, poly=poly, note=f"{g:.0f} wide dirt alley from the lane to the back gardens, stepping flags"))
        for h in hs:
            P = h["poly"]
            back = (-h["front"][0], -h["front"][1])
            for depth in (12, 10, 8, 6, 4):
                G = [P[3], P[2], (P[2][0] + back[0] * depth, P[2][1] + back[1] * depth), (P[3][0] + back[0] * depth, P[3][1] + back[1] * depth)]
                inner = [(G[0][0] + back[0] * 0.6, G[0][1] + back[1] * 0.6), (G[1][0] + back[0] * 0.6, G[1][1] + back[1] * 0.6), G[2], G[3]]
                if ground_ok(inner) and house_free(inner, houses) and all(poly_point(inner, t["centre"]) > t["base_r"] + 4 for t in towers):
                    cover.append(dict(type="E", name=f"Garden behind #{h['id']}", zone=b["row"]["zone"], order=2, poly=G,
                                      note=f"back garden {depth} deep: vegetable and flower beds, a washing line or bench, low stone kerb"))
                    h["garden"] = depth
                    break
    return cover


def build_furniture(houses, towers, cover):
    doors = [h["fm"] for h in houses]
    items, wells, beds = [], [], []

    def free_spot(c, r, min_door=5.0):
        C = circle(c[0], c[1], r, 12)
        if not ground_ok(C, lanes_too=False):
            return False
        if not house_free(C, houses, need=0.8):
            return False
        if any(math.dist(c, d) < min_door for d in doors):
            return False
        if any(math.dist(c, t["centre"]) < t["base_r"] + r + 2 for t in towers):
            return False
        for ln in LANES:
            if poly_line(C, ln["pts"]) - ln["w"] / 2 < 0.3:
                return False
        for n, pts, w in STREETS + WALKS:
            if bb_far(bbox(C), bbox(pts), w / 2 + 5):
                continue
            if poly_line(C, pts) - w / 2 < 0.3:
                return False
        return True
    for ln in LANES:
        pts = ln["pts"]
        Ltot = length(pts)
        # tree wells and flower beds on open lane sides
        for side in (1, -1):
            s = 6.0
            while s < Ltot - 6:
                p, t = at_len(pts, s)
                nrm = (-t[1] * side, t[0] * side)
                c = (p[0] + nrm[0] * (ln["w"] / 2 + 3.5), p[1] + nrm[1] * (ln["w"] / 2 + 3.5))
                if free_spot(c, 3.0) and all(math.dist(c, q["at"]) >= 20 for q in wells):
                    wells.append(dict(kind="tree well", at=rp(c), z=r2(T.h(*c)), r=3.0, lane=ln["name"],
                                      ref="GRASS_POCKET_B tree-well enclosure: iron ring fence, ferns, young oak or blossom tree"))
                    s += 20
                    continue
                c2 = (p[0] + nrm[0] * (ln["w"] / 2 + 2.2), p[1] + nrm[1] * (ln["w"] / 2 + 2.2))
                if free_spot(c2, 1.8, 4.0) and all(math.dist(c2, q["at"]) >= 12 for q in beds + wells):
                    ang = math.degrees(math.atan2(t[1], t[0]))
                    beds.append(dict(kind="flower bed", at=rp(c2), z=r2(T.h(*c2)), size=[6, 2.4], heading_deg=round(ang, 1), lane=ln["name"],
                                     ref="raised limestone planter with geraniums and lavender"))
                    s += 10
                    continue
                s += 4
        # lantern posts every 26 studs, alternating sides, just inside the lane edge
        s, side = 8.0, 1
        while s < Ltot - 4:
            p, t = at_len(pts, s)
            nrm = (-t[1] * side, t[0] * side)
            c = (p[0] + nrm[0] * (ln["w"] / 2 - 0.8), p[1] + nrm[1] * (ln["w"] / 2 - 0.8))
            if all(math.dist(c, d) >= 3.0 for d in doors):
                items.append(dict(kind="lantern post", at=rp(c), z=r2(T.h(*c)), lane=ln["name"],
                                  ref="STREET_LANTERN_POST with hanging flower basket; mana-crystal flame (teal glow at night)"))
                side = -side
                s += 26
            else:
                s += 3
    for sq in SQUARES:
        cx, cy = sq["centre"]
        hw, hd = sq["w"] / 2, sq["d"] / 2
        kind = "well" if "well" in sq["feature"] and "trough" not in sq["feature"] else ("market trough" if "trough" in sq["feature"] else "mini fountain")
        ref = {"well": "stone well with a timber roof and crank, crossed-sword crest on the rim",
               "mini fountain": "T1_FOUNTAIN_HERALDRY tiered court fountain, star finial, mana crystal set in the top bowl",
               "market trough": "MARKET_WELL_TROUGH pump and trough, worn wood, flower pots"}[kind]
        items.append(dict(kind=kind, at=rp((cx, cy)), z=r2(T.h(cx, cy)), square=sq["name"], ref=ref))
        for dx, dy, hdg in ((0, -hd + 3, 0), (0, hd - 3, 180), (-hw + 3, 0, 90), (hw - 3, 0, 270)):
            c = (cx + dx, cy + dy)
            if free_spot(c, 1.5, 4.0):
                items.append(dict(kind="bench", at=rp(c), z=r2(T.h(*c)), heading_deg=hdg, square=sq["name"],
                                  ref="STONE_BENCH_COURT limestone bench, timber seat, geranium pots at the ends"))
        for dx, dy in ((-hw + 4, -hd + 4), (hw - 4, -hd + 4), (hw - 4, hd - 4), (-hw + 4, hd - 4)):
            c = (cx + dx, cy + dy)
            if free_spot(c, 2.5, 4.0):
                wells.append(dict(kind="tree well", at=rp(c), z=r2(T.h(*c)), r=2.5, square=sq["name"],
                                  ref="GRASS_POCKET_B tree-well enclosure in the square corner"))
    # benches next to some lane tree wells
    for i, tw in enumerate(wells):
        if i % 3 == 0 and "lane" in tw:
            c = (tw["at"][0] + 4.5, tw["at"][1])
            if free_spot(c, 1.2, 4.0):
                items.append(dict(kind="bench", at=rp(c), z=r2(T.h(*c)), heading_deg=0, lane=tw["lane"],
                                  ref="STONE_BENCH_COURT beside the tree well"))
    # single trees in the lawns, on a staggered 24 stud grid, clear of paving, gardens, houses and doors
    paved = [c for c in cover if c["order"] > 0]
    for z in ZONES:
        Z = zone_poly(z)
        bx = bbox(Z)
        row = 0
        y = bx[1] + 10
        while y < bx[3]:
            x = bx[0] + 10 + (12 if row % 2 else 0)
            while x < bx[2]:
                c = (x, y)
                if T.inpoly(c, Z) and free_spot(c, 4.0, 8.0) and all(math.dist(c, q["at"]) >= 14 for q in wells):
                    C = circle(c[0], c[1], 4.0, 10)
                    hit = False
                    for pc in paved:
                        if pc.get("poly"):
                            if poly_poly(C, pc["poly"]) < 1.0:
                                hit = True
                                break
                        elif pc.get("line"):
                            if poly_line(C, pc["line"]) - pc["w"] / 2 < 1.0:
                                hit = True
                                break
                    if not hit:
                        wells.append(dict(kind="lawn tree", at=rp(c), z=r2(T.h(*c)), r=4.0, zone=z["id"],
                                          ref="free-standing tree in the lawn (oak, blossom or the elven pad-leaf tree), ferns and a few flowers at its foot"))
                x += 24
            y += 21
            row += 1
    # wall fountain on the plaza podium wall at the foot of the north steps, a well at the castle mews end
    items.append(dict(kind="wall fountain", at=[-318.0, -213.0], z=r2(T.h(-318, -213)), ref="T2_FOUNTAIN_WALL niche wall fountain set into the plaza podium wall, lion spout, star crest"))
    items.append(dict(kind="well", at=[-991.0, -140.0], z=r2(T.h(-991, -140)), ref="small stone well at the dead end of Castle Mews"))
    return items, wells, beds


# -- free-space analysis on the 2-stud terrain grid --------------------------------------------------------------------
def gp(p):
    return ((p[0] - T.X0) / T.STEP, (p[1] - T.Y0) / T.STEP)


def blank(v=0):
    return Image.new("L", (T.NX, T.NY), v)


def mask_poly(img, P, v=255):
    ImageDraw.Draw(img).polygon([gp(p) for p in P], fill=v)
    return img


def mask_line(img, pts, w, v=255):
    d = ImageDraw.Draw(img)
    px = max(1, int(round(w / T.STEP)))
    d.line([gp(p) for p in pts], fill=v, width=px)
    for p in (pts[0], pts[-1]):
        q = gp(p)
        r = w / T.STEP / 2
        d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=v)
    return img


def mask_circle(img, c, r, v=255):
    q = gp(c)
    rr = r / T.STEP
    ImageDraw.Draw(img).ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=v)
    return img


def count(img, within=None):
    if within is not None:
        img = Image.composite(img, blank(), within)
    return sum(img.histogram()[128:]) * T.STEP * T.STEP


def taken_masks():
    """bare: ground nothing stands on yet; build: where a building may stand (clearances added)."""
    kind = Image.frombytes("L", (T.NX, T.NY), bytes(T._C))
    walk = kind.point(lambda v: 255 if v in (1, 2) else 0)
    used, near = blank(), blank()
    for name, pts, w in WALLS:
        mask_line(used, pts, w)
        mask_line(near, pts, w + 2 * WALL_CLEAR)
    for tid, c, r in TOWERS:
        mask_circle(used, c, r)
        mask_circle(near, c, r + WALL_CLEAR)
    mask_circle(used, PLAZA_C, DISC_EDGE)
    mask_circle(near, PLAZA_C, HOUSE_PLAZA)
    for pid, name, Q, _ in OLD_SHAPES:
        mask_poly(used, Q)
        mask_poly(near, grow_any(Q, OLD_PLOT_GAP))
    for name, pts, w in STREETS + WALKS:
        mask_line(used, pts, w)
        mask_line(near, pts, w + 2)
    for name, Q, k in AREAS:
        mask_poly(used, Q)
        mask_poly(near, grow_any(Q, 2))
    for name, Q in TERR:
        mask_poly(used, Q)
        mask_poly(near, grow_any(Q, 2))
    rock = kind.point(lambda v: 255 if v in (0, 3, 4) else 0)
    bare = Image.composite(blank(), walk, used)
    build = Image.composite(blank(), bare, near)
    build = Image.composite(blank(), build, rock.filter(__import__("PIL.ImageFilter", fromlist=["MaxFilter"]).MaxFilter(3)))
    return bare, build


def grow_any(P, g):
    c = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P))
    out = []
    for p in P:
        v = (p[0] - c[0], p[1] - c[1])
        ln = math.hypot(*v) or 1
        out.append((p[0] + v[0] / ln * g * 1.42, p[1] + v[1] / ln * g * 1.42))
    return out


def zone_report(houses, towers, cover):
    bare, build = taken_masks()
    out = []
    for z in ZONES:
        zm = mask_poly(blank(), zone_poly(z))
        a_bare, a_build = count(bare, zm), count(build, zm)
        hm = blank()
        for h in houses:
            if h["row"]["zone"] == z["id"]:
                mask_poly(hm, h["poly"])
        for t in towers:
            mask_circle(hm, t["centre"], t["base_r"])
        a_house = count(Image.composite(hm, blank(), bare), zm)
        pave, gard = blank(), blank()
        for c in cover:
            if c["order"] == 0:
                continue
            m = pave if c["type"] in "ABCF" else gard
            if c.get("poly"):
                mask_poly(m, c["poly"])
            elif c.get("line"):
                mask_line(m, c["line"], c["w"])
        pave = Image.composite(blank(), pave, hm)
        gard = Image.composite(blank(), gard, Image.composite(blank(255), hm, pave))
        a_pave = count(Image.composite(pave, blank(), bare), zm)
        a_gard = count(Image.composite(gard, blank(), bare), zm)
        out.append(dict(id=z["id"], name=z["name"], jiro=z["jiro"], where=z["where"], poly=[rp(p) for p in zone_poly(z)],
                        bare_area=round(a_bare), buildable_area=round(a_build), houses_and_towers=round(a_house),
                        paving=round(a_pave), gardens=round(a_gard), lawn=round(max(0, a_bare - a_house - a_pave - a_gard)),
                        covered_pct=100 if a_bare else 0,
                        built_pct=round(100 * (a_house + a_pave) / a_bare) if a_bare else 0))
    return out


# -- pictures -----------------------------------------------------------------------------------------------------------
BLOCK_COL = ["E6194B", "3CB44B", "4363D8", "F58231", "911EB4", "42D4F4", "F032E6", "9A6324", "469990", "800000", "808000",
             "000075", "E6BE00", "DC6E9B", "2F8F4F", "7B5BD6", "B5651D", "1F7A8C", "C0392B"]
COVER_COL = {"A": (226, 216, 194), "B": (205, 196, 176), "C": (201, 112, 82), "D": (176, 196, 140), "E": (110, 150, 84), "F": (168, 138, 100)}


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def font(size, bold=False):
    try:
        return ImageFont.truetype(FONT + ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"), size)
    except OSError:
        return ImageFont.load_default()


def terrain_image(x0, y0, x1, y1, S):
    hz = Image.frombytes("F", (T.NX, T.NY), bytes(T._H))
    g = hz.point(lambda v: (v - 60) * 1.15).convert("L")
    kind = Image.frombytes("L", (T.NX, T.NY), bytes(T._C))
    base = Image.merge("RGB", (g.point(lambda v: int(70 + v * 0.55)), g.point(lambda v: int(74 + v * 0.55)), g.point(lambda v: int(70 + v * 0.5))))
    sea = Image.new("RGB", base.size, (58, 92, 138))
    rock = Image.merge("RGB", (g.point(lambda v: int(60 + v * 0.35)), g.point(lambda v: int(52 + v * 0.3)), g.point(lambda v: int(52 + v * 0.3))))
    img = Image.composite(sea, base, kind.point(lambda v: 255 if v == 0 else 0))
    img = Image.composite(rock, img, kind.point(lambda v: 255 if v == 3 else 0))
    a, b = gp((x0, y0)), gp((x1, y1))
    W, H = int((x1 - x0) * S), int((y1 - y0) * S)
    return img.transform((W, H), Image.EXTENT, (a[0], a[1], b[0], b[1]), Image.BILINEAR)


def draw_plan(path, view, S, houses, blocks, towers, cover, items, wells, beds, zones, title, detail):
    x0, y0, x1, y1 = view
    top, legend_h = 96, (330 if detail else 300)
    mapimg = terrain_image(x0, y0, x1, y1, S)
    W, H = mapimg.size
    im = Image.new("RGB", (W, H + top + legend_h), (244, 239, 228))
    im.paste(mapimg, (0, top))
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    def P(p):
        return ((p[0] - x0) * S, (p[1] - y0) * S + top)

    def lw(w):
        return max(1, int(round(w * S)))
    for z in zones:
        d.polygon([P(p) for p in z["poly"]], fill=(255, 235, 120, 40))
    for c in sorted(cover, key=lambda c: c["order"]):
        if c["order"] == 0:
            continue
        col = COVER_COL[c["type"]] + (235,)
        if c.get("poly"):
            d.polygon([P(p) for p in c["poly"]], fill=col)
        elif c.get("line"):
            d.line([P(p) for p in c["line"]], fill=col, width=lw(c["w"]))
    im.paste(Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB"))
    d = ImageDraw.Draw(im)
    for name, pts, w in WALLS:
        d.line([P(p) for p in pts], fill=(40, 38, 40), width=lw(w))
    for tid, c, r in TOWERS:
        q = P(c)
        d.ellipse([q[0] - r * S, q[1] - r * S, q[0] + r * S, q[1] + r * S], fill=(40, 38, 40))
    for name, pts, w in STREETS:
        d.line([P(p) for p in pts], fill=(196, 160, 104), width=lw(w))
    for name, pts, w in WALKS:
        d.line([P(p) for p in pts], fill=(224, 196, 130), width=lw(w))
    for f in FIXES:
        a, b = f["a"], f["b"]
        d.line([P(a), P(b)], fill=(255, 140, 0), width=lw(f["w"]))
        L = math.dist(a, b)
        u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        nrm = (-u[1] * f["w"] / 2, u[0] * f["w"] / 2)
        for k in range(1, f["steps"]):
            m = (a[0] + u[0] * L * k / f["steps"], a[1] + u[1] * L * k / f["steps"])
            d.line([P((m[0] - nrm[0], m[1] - nrm[1])), P((m[0] + nrm[0], m[1] + nrm[1]))], fill=(120, 60, 0), width=1)
    for name, Q, k in AREAS:
        d.polygon([P(p) for p in Q], fill=(222, 214, 190) if k == "square" else (150, 186, 110), outline=(60, 120, 60))
    c = P(PLAZA_C)
    d.ellipse([c[0] - DISC_EDGE * S, c[1] - DISC_EDGE * S, c[0] + DISC_EDGE * S, c[1] + DISC_EDGE * S], fill=(214, 206, 186), outline=(150, 140, 120))
    d.ellipse([c[0] - PLAZA_KEEP * S, c[1] - PLAZA_KEEP * S, c[0] + PLAZA_KEEP * S, c[1] + PLAZA_KEEP * S], outline=(220, 0, 200), width=2)
    d.text((c[0] - 40, c[1] - 8), "CENTRAL PLAZA", fill=(90, 80, 60), font=font(int(max(11, 7 * S)), True))
    for p in OLD:
        Q = old_shape(p)
        if p["id"] in (4, 10):
            continue
        d.polygon([P(q) for q in Q], fill=(150, 150, 150), outline=(70, 70, 70))
        q = P(p["centre"])
        d.text((q[0] - 8, q[1] - 7), str(p["id"]), fill=(40, 40, 40), font=font(int(max(10, 6 * S)), True))
    # Jiro zone outlines
    for z in zones:
        pts = [P(p) for p in z["poly"]] + [P(z["poly"][0])]
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            L = math.dist(a, b)
            n = max(1, int(L / 12))
            for k in range(0, n, 2):
                d.line([(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n),
                        (a[0] + (b[0] - a[0]) * min(n, k + 1) / n, a[1] + (b[1] - a[1]) * min(n, k + 1) / n)], fill=(220, 30, 30), width=3)
    # houses
    bcol = {b["row"]["block"]: hexrgb(BLOCK_COL[i % len(BLOCK_COL)]) for i, b in enumerate(blocks)}
    for h in houses:
        col = bcol[h["block"]]
        d.polygon([P(p) for p in h["poly"]], fill=col, outline=(30, 30, 30))
        a = P(h["fm"])
        e = P((h["fm"][0] + h["front"][0] * 5, h["fm"][1] + h["front"][1] * 5))
        d.line([a, e], fill=(20, 20, 20), width=max(2, int(S)))
        q = P((sum(p[0] for p in h["poly"]) / 4, sum(p[1] for p in h["poly"]) / 4))
        d.text((q[0] - 7 * S / 1.5, q[1] - 6), str(h["id"]), fill=(255, 255, 255), font=font(int(max(9, 6 * S)), True))
    for t in towers:
        q = P(t["centre"])
        rb, r = t["base_r"] * S, t["r"] * S
        d.ellipse([q[0] - rb, q[1] - rb, q[0] + rb, q[1] + rb], fill=(214, 204, 184), outline=(60, 60, 60))
        d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=(52, 151, 159), outline=(20, 80, 86), width=2)
        d.text((q[0] - 8, q[1] - 7), t["id"], fill=(255, 255, 255), font=font(int(max(10, 6 * S)), True))
    if detail:
        for b in beds:
            q = P(b["at"])
            d.rectangle([q[0] - 2.5 * S, q[1] - 1.2 * S, q[0] + 2.5 * S, q[1] + 1.2 * S], fill=(214, 92, 140), outline=(90, 40, 60))
        for w in wells:
            q = P(w["at"])
            r = w["r"] * S
            d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=(60, 130, 60), outline=(20, 50, 20), width=2)
        for it in items:
            q = P(it["at"])
            k = it["kind"]
            if k == "lantern post":
                d.ellipse([q[0] - 2.5, q[1] - 2.5, q[0] + 2.5, q[1] + 2.5], fill=(250, 210, 60), outline=(60, 50, 0))
            elif k == "bench":
                d.rectangle([q[0] - 1.5 * S, q[1] - 0.8 * S, q[0] + 1.5 * S, q[1] + 0.8 * S], fill=(120, 80, 40))
            elif k in ("mini fountain", "wall fountain"):
                d.ellipse([q[0] - 5 * S, q[1] - 5 * S, q[0] + 5 * S, q[1] + 5 * S], fill=(90, 160, 220), outline=(30, 60, 110), width=2)
            else:
                d.rectangle([q[0] - 3 * S, q[1] - 3 * S, q[0] + 3 * S, q[1] + 3 * S], fill=(40, 80, 160), outline=(10, 20, 60))
    # zone labels last so they sit on top
    for z in ZONES:
        cx = sum(p[0] for p in z["city"]) / len(z["city"])
        cy = sum(p[1] for p in z["city"]) / len(z["city"])
        q = P(z.get("label_at", (cx, cy)))
        txt = f"{z['id']} {z['name']}"
        f = font(int(max(12, 7 * S)), True)
        tw = d.textlength(txt, font=f)
        d.rectangle([q[0] - 3, q[1] - 2, q[0] + tw + 3, q[1] + 7 * S + 6], fill=(255, 255, 255))
        d.text((q[0], q[1]), txt, fill=(200, 20, 20), font=f)
    # grid labels
    for gx in range(int(math.ceil(x0 / 100)) * 100, int(x1) + 1, 100):
        q = P((gx, y0))
        d.text((q[0] + 2, top + 2), str(gx), fill=(240, 240, 240), font=font(11))
    for gy in range(int(math.ceil(y0 / 100)) * 100, int(y1) + 1, 100):
        q = P((x0, gy))
        d.text((3, q[1] + 2), str(gy), fill=(240, 240, 240), font=font(11))
    # header and legend
    d.text((20, 14), title, fill=(30, 30, 30), font=font(30, True))
    d.text((20, 58), "Top-down to scale, up is plan north (Blender -Y, Roblox -Z). Grey = existing plots (do not move). Coloured = new tier 4 "
                     "row houses by row block, tick = front door. Teal circles = slim towers. Red dashes = the bare ground Jiro circled.",
           fill=(60, 60, 60), font=font(15))
    ly = H + top + 14
    x = 20
    for key in "ABCDEF":
        d.rectangle([x, ly, x + 26, ly + 18], fill=COVER_COL[key], outline=(60, 60, 60))
        d.text((x + 32, ly + 1), f"{key} {PAVING[key]['name']}", fill=(30, 30, 30), font=font(15))
        x += 210
    ly += 30
    x = 20
    sym = [("existing plot", (150, 150, 150)), ("street / stair", (196, 160, 104)), ("plaza podium", (214, 204, 184)),
           ("slim tower", (52, 151, 159)), ("proposed lower flight", (255, 140, 0))]
    for lab, col in sym:
        d.rectangle([x, ly, x + 26, ly + 18], fill=col, outline=(60, 60, 60))
        d.text((x + 32, ly + 1), lab, fill=(30, 30, 30), font=font(15))
        x += 210
    if detail:
        for lab, col in (("tree well", (60, 130, 60)), ("flower bed", (214, 92, 140)), ("lantern post", (250, 210, 60)),
                         ("bench", (120, 80, 40)), ("fountain", (90, 160, 220)), ("well / trough", (40, 80, 160))):
            d.ellipse([x, ly, x + 18, ly + 18], fill=col, outline=(40, 40, 40))
            d.text((x + 24, ly + 1), lab, fill=(30, 30, 30), font=font(15))
            x += 170
    ly += 34
    colw = max(380, (W - 40) // 4)
    for i, b in enumerate(blocks):
        cx = 20 + (i % 4) * colw
        cy = ly + (i // 4) * 24
        ids = [h["id"] for h in b["houses"]]
        d.rectangle([cx, cy + 2, cx + 18, cy + 18], fill=bcol[b["row"]["block"]], outline=(30, 30, 30))
        d.text((cx + 24, cy + 1), f"Row {b['row']['block']} {b['row']['name']} ({b['row']['zone']}): #{ids[0]}-#{ids[-1]}, {len(ids)} houses",
               fill=(30, 30, 30), font=font(15))
    im.save(path)
    return im.size


# -- checks -------------------------------------------------------------------------------------------------------------
def run_checks(houses, towers, cover, items, wells, beds):
    rep = {}
    lines = []
    # house against house
    n_over, min_gap, party = 0, (1e9, ""), []
    for i, a in enumerate(houses):
        for b in houses[i + 1:]:
            if bb_far(bbox(a["poly"]), bbox(b["poly"]), 12):
                continue
            g = poly_poly(a["poly"], b["poly"])
            if g < 0.05:
                if overlap_area_free(a["poly"], b["poly"]) and a["block"] == b["block"]:
                    party.append((a["id"], b["id"]))
                else:
                    n_over += 1
                    lines.append(f"  OVERLAP #{a['id']} and #{b['id']}")
            elif g < min_gap[0]:
                min_gap = (g, f"#{a['id']}-#{b['id']}")
    rep["house_overlaps"] = n_over
    rep["party_walls"] = len(party)
    rep["min_gap_between_houses"] = [r2(min_gap[0]), min_gap[1]]
    worst = {}
    for h in houses:
        cl = clearances(h["poly"], LANES, SQUARES, towers)
        h["clear"] = cl
        for k, (v, what) in cl.items():
            if k not in worst or v < worst[k][0]:
                worst[k] = (v, f"#{h['id']} to {what}")
    rep["min_clearance"] = {k: [r2(v), w, NEED[k], "PASS" if v >= NEED[k] - 1e-6 else "FAIL"] for k, (v, w) in sorted(worst.items())}
    # doors
    far = []
    dmax = (0, "")
    for h in houses:
        dp = (h["fm"][0] + h["front"][0] * 0.3, h["fm"][1] + h["front"][1] * 0.3)
        dd, what = nearest_path(dp, LANES, SQUARES)
        h["door_path"] = (r2(dd), what)
        if dd > dmax[0]:
            dmax = (dd, f"#{h['id']}")
        if dd > DOOR_REACH:
            far.append(h["id"])
    rep["doors_over_12_from_a_path"] = far
    rep["max_door_to_path"] = [r2(dmax[0]), dmax[1]]
    # slope
    lev = [h for h in houses if h["floorrec"]["levelled"]]
    rep["houses_levelled_on_platforms"] = [h["id"] for h in lev]
    rep["max_slope_under_a_house"] = max(h["floorrec"]["slope"] for h in houses)
    rep["max_platform_height"] = max([h["floorrec"].get("terrace_height", 0) for h in houses] or [0])
    rep["front_steps_needed"] = [[h["id"], h["floorrec"]["front_step_rise"]] for h in houses if h["floorrec"]["front_step_rise"] > 1.2]
    # towers
    rep["tower_problems"] = {t["id"]: t["problems"] for t in towers if t["problems"]}
    rep["tower_view_gaps"] = {t["id"]: [t["view_gap"], t["view_line"]] for t in towers}
    # lanes and squares on the ground
    lane_rep = {}
    for ln in LANES:
        poly = strip_poly(ln["pts"], ln["w"])
        cl = clearances(poly, [], [], [])
        pts = ln["pts"]
        zs, worst_g = [], 0.0
        L = length(pts)
        s = 0.0
        prev = None
        while s <= L:
            p, t = at_len(pts, s)
            z = T.h(*p)
            if prev is not None:
                worst_g = max(worst_g, abs(z - prev) / 4.0)
            prev = z
            zs.append(z)
            s += 4.0
        rock = sum(1 for k in range(0, int(L), 2) if T.kind(*at_len(pts, k)[0]) in (0, 3, 4))
        probs = []
        for k, (v, what) in cl.items():
            if k in ("street", "square") or (k == "terrace" and v >= 0):
                continue
            if k == "old plot" and v < 0.5 or k == "wall" and v < 0.5 or k == "plaza" and v < 0:
                probs.append(f"{k} {v:.1f} from {what}")
        if rock:
            probs.append(f"{rock} centre samples on rock")
        lane_rep[ln["name"]] = dict(length=r2(L), z_from=r2(zs[0]), z_to=r2(zs[-1]), max_grade=f"1 in {1 / worst_g:.1f}" if worst_g > 0 else "flat",
                                    problems=probs)
    rep["lanes"] = lane_rep
    sq_rep = {}
    for sq in SQUARES:
        cl = clearances(sq["poly"], [], [], [])
        lo, hi, bad = terrain_span(sq["poly"], 0.0)
        probs = [f"{k} {v:.1f} from {what}" for k, (v, what) in cl.items() if k in ("old plot", "wall", "plaza") and v < 0.5]
        if bad:
            probs.append("rock under it")
        sq_rep[sq["name"]] = dict(ground_min=r2(lo), ground_max=r2(hi), slope=r2(hi - lo), problems=probs)
    rep["squares"] = sq_rep
    for label, fx in (("walkable_from_plaza_now", False), ("walkable_from_plaza_with_lower_flights", True)):
        reach, alln = connectivity(LANES, SQUARES, fx)
        blocks_ok = sorted({r["block"] for r in ROWS if r["on"] in reach})
        rep[label] = {"row_blocks_reached": blocks_ok, "row_blocks_cut_off": sorted({r["block"] for r in ROWS} - set(blocks_ok)),
                      "new_lanes_cut_off": [l["name"] for l in LANES if l["name"] not in reach]}
    return rep


JOBS = [
    dict(job=1, name="West rows", blocks=["A", "B", "N"], note="Weavers Lane both sides and Castle Mews on Castle Hill (Castle Mews is the one finer row: castle servants and guards)"),
    dict(job=2, name="Chapel and podium west", blocks=["C", "D", "E"], note="the curved Podium Row West plus both sides of Chapel Walk"),
    dict(job=3, name="Tanners west", blocks=["F", "H"], note="Tanners Lane west, both sides, ending on Tanners Well"),
    dict(job=4, name="South podium and Cobblers", blocks=["G", "I", "J"], note="the two curved podium rows south of the plaza and Cobblers Row"),
    dict(job=5, name="East of the plaza and the guild", blocks=["K", "L", "M"], note="Main Street row, Chantry Lane and Guild Close"),
]


def interior_plan(blocks):
    for b in blocks:
        hs = sorted(b["houses"], key=lambda h: -h["w"] * h["d"])
        full = {hs[0]["id"]}
        if len(hs) >= 5:
            full.add(hs[1]["id"])
        for h in b["houses"]:
            h["interior"] = "full" if h["id"] in full else "ground floor"


def plot_record(h, blocks):
    P = h["poly"]
    cx, cy = sum(p[0] for p in P) / 4, sum(p[1] for p in P) / 4
    fl = h["floorrec"]
    row = h["row"]
    nbrs = [o["id"] for o in next(b["houses"] for b in blocks if b["row"]["block"] == h["block"]) if o is not h and poly_poly(o["poly"], P) < 0.05]
    notes = [f"row {row['block']} {row['name']}, house {[o['id'] for o in next(b['houses'] for b in blocks if b['row']['block'] == h['block'])].index(h['id']) + 1}",
             f"character: {h['trade']} - {h['facade']}", f"roof: {h['roof']}"]
    if nbrs:
        notes.append("shares a party wall with " + ", ".join(f"#{n}" for n in nbrs))
    if fl["levelled"]:
        notes.append(f"stone platform {fl['terrace_height']:.1f} high at its low side, floor at {fl['floor']}")
    if fl["front_step_rise"] > 1.2:
        notes.append(f"floor {fl['front_step_rise']:.1f} above the lane at the door: {math.ceil(fl['front_step_rise'] / 1.2)} front steps")
    if "arc" in row:
        notes.append("faces the plaza podium across the ring lane: keep the roof ridge at or under the height limit so the plaza still sees over it")
    return {
        "id": h["id"], "name": f"{row['name']} - {h['trade']}", "tier": 4, "block": h["block"], "block_name": row["name"], "zone": row["zone"],
        "centre": rp((cx, cy)), "roblox": [r2(-cx), fl["floor"], r2(cy)], "yaw": round(h["yaw"], 3), "yaw_deg": round(math.degrees(h["yaw"]), 1),
        "w": h["w"], "d": h["d"], "corners": [rp(q) for q in P],
        "ground_centre": r2(T.h(cx, cy)), "ground_corners": [r2(T.h(*q)) for q in P], "ground_min": fl["ground_min"], "ground_max": fl["ground_max"],
        "slope": fl["slope"], "floor": fl["floor"], "levelled": fl["levelled"], **({"terrace_height": fl["terrace_height"]} if fl["levelled"] else {}),
        "front": [round(h["front"][0], 3), round(h["front"][1], 3)], "door_faces": compass(h["front"]), "door": rp(h["fm"]),
        "door_to_path": h["door_path"][0], "max_height": h["h"], "storeys": 2 if h["h"] < 32 else 3,
        "street": row["on"], "street_gap": 1.0, "front_step_rise": fl["front_step_rise"],
        "interior": h["interior"], "enterable": True, "party_walls": nbrs, "character": h["trade"], "facade": h["facade"], "roof": h["roof"],
        "garden_depth_behind": h.get("garden", 0), "notes": "; ".join(notes)}


def write_all(houses, blocks, towers, cover, items, wells, beds, zones, rep):
    interior_plan(blocks)
    plots = [plot_record(h, blocks) for h in houses]
    trow = []
    for t in towers:
        trow.append({"id": t["id"], "name": t["name"], "zone": t["zone"], "centre": rp(t["centre"]),
                     "roblox": [r2(-t["centre"][0]), t["floor"], r2(t["centre"][1])], "radius": t["r"], "base_radius": t["base_r"],
                     "height_above_floor": t["h"], "floor": t["floor"], "ground_min": t["ground_min"], "ground_max": t["ground_max"],
                     "base_height": t["base_height"], "enterable": t["enterable"],
                     "role": "enterable stair tower: spiral stair to the balcony and a lookout room under the cone" if t["enterable"] else "decorative slim tower (solid inside)",
                     "clear_of_view_lines_by": t["view_gap"],
                     "notes": f"round limestone shaft r{t['r']} on a raised round base r{t['base_r']:.0f} ({t['base_height']:.1f} above the low ground, 3 steps), "
                              "teal cone roof (CITY_TEAL, CITY_TEAL_DARK ribs) with a gold star finial, wrap-round timber balcony 2/3 up, "
                              "crossed-sword relief over the door, a glowing mana crystal in a lantern cage under the roof, slit windows spiralling up"})
    blk = []
    for b in blocks:
        r = b["row"]
        hs = b["houses"]
        blk.append({"block": r["block"], "name": r["name"], "zone": r["zone"], "path": r["on"], "houses": [h["id"] for h in hs],
                    "count": len(hs), "curved": "arc" in r, "full_interiors": [h["id"] for h in hs if h["interior"] == "full"],
                    "job": next(j["job"] for j in JOBS if r["block"] in j["blocks"]),
                    "brief": "terraced row, every house a different facade (see each plot's character, facade and roof); shared party walls where the gap is 0, "
                             "3 to 6 stud dirt alleys elsewhere; CITY_STONE walls, CITY_PLASTER upper floors, CITY_TIMBER frames, CITY_TERRA roofs"})
    lanes = []
    for ln in LANES:
        lr = rep["lanes"][ln["name"]]
        lanes.append({"name": ln["name"], "zone": ln["zone"], "width": ln["w"], "paving": ln["pave"], "pts": [rp(p) for p in ln["pts"]],
                      "ground_z": [r2(T.h(*p)) for p in ln["pts"]], "length": lr["length"], "max_grade": lr["max_grade"], "joins": ln["joins"]})
    squares = [{"name": q["name"], "zone": q["zone"], "centre": rp(q["centre"]), "w": q["w"], "d": q["d"], "poly": [rp(p) for p in q["poly"]],
                "ground_min": rep["squares"][q["name"]]["ground_min"], "ground_max": rep["squares"][q["name"]]["ground_max"], "feature": q["feature"]}
               for q in SQUARES]
    jobs = []
    for j in JOBS:
        ids = [h["id"] for h in houses if h["block"] in j["blocks"]]
        jobs.append(dict(j, houses=ids, count=len(ids)))
    jobs.append(dict(job=6, name="Ground cover", blocks=[], note="all lanes, squares, gardens, alleys, footpaths, tree wells, lawn trees, flower beds and street furniture from density_zones.json", count=0))
    jobs.append(dict(job=7, name="Slim towers", blocks=[], note="8 slim towers T1-T8 from one shared kit with a different top per tower; T1 and T5 enterable", count=0))
    out = {
        "about": "City of Aster density pass (planning only, made by art/plan/density_plan.py). Infill row houses (tier 4, id 41 and up), slim towers, "
                 "new lanes and squares on the bare ground Jiro circled. Same conventions as plots.json: Blender x, y; Roblox = (-x, floor, y); "
                 "yaw turns the plot about the vertical, front door on local -Y (Blender) / -Z (Roblox) before the yaw; w is the front width, d the depth; "
                 "floor is the ground-floor height. Existing plots 1-40 and everything built stay where they are.",
        "summary": {"houses": len(plots), "row_blocks": len(blk), "towers": len(trow), "lanes": len(lanes), "squares": len(squares),
                    "full_interiors": sum(1 for p in plots if p["interior"] == "full"), "ground_floor_interiors": sum(1 for p in plots if p["interior"] != "full")},
        "plots": plots, "row_blocks": blk, "towers": trow, "lanes": lanes, "squares": squares,
        "proposed_foundation_fixes": [{"name": f["name"], "a": rp(f["a"]), "b": rp(f["b"]), "width": f["w"], "z_from": f["z_from"], "z_to": f["z_to"],
                                       "steps": f["steps"], "rise": f["rise"], "tread": f["tread"], "sits_over": f["over"],
                                       "why": "the existing stair ends (or starts) about 18 to 20 studs above the ground here; this lower flight carries it down "
                                              "to the walk so the new quarters can be reached on foot. Needs Jiro's OK: it is a foundation change (nothing moves)."}
                                      for f in FIXES],
        "builder_jobs": jobs, "checks": rep,
    }
    with open(OUT_PLOTS, "w") as f:
        json.dump(out, f, indent=1)
    zc = []
    for c in cover:
        rec = {"type": c["type"], "paving": PAVING[c["type"]]["name"], "name": c["name"], "zone": c["zone"], "order": c["order"], "note": c["note"]}
        if c.get("poly"):
            rec["poly"] = [rp(p) for p in c["poly"]]
        if c.get("line"):
            rec["line"] = [rp(p) for p in c["line"]]
            rec["width"] = c["w"]
        zc.append(rec)
    zout = {
        "about": "Ground cover for the density pass (made by art/plan/density_plan.py). Blender x, y (Roblox x = -x, Roblox z = y). Lay each layer on the terrain "
                 "(fterrain.h) in 'order' (0 first, higher orders on top): order 0 is the base lawn of each zone, so nothing is left bare. Lines have a width; "
                 "polygons are closed. Houses and towers sit on top of everything. Colours from art/city_palette.py (CITY_PAVE, CITY_STONE, CITY_TERRA, CITY_LAWN, CITY_TIMBER).",
        "paving_types": PAVING,
        "jiro_zones": zones,
        "cover": zc,
        "tree_wells": [w for w in wells if w["kind"] == "tree well"],
        "lawn_trees": [w for w in wells if w["kind"] == "lawn tree"],
        "flower_beds": beds,
        "furniture": items,
        "pocket_gardens": [{"name": p["name"], "zone": p["zone"], "used": p["ok"]} for p in POCKETS],
    }
    with open(OUT_ZONES, "w") as f:
        json.dump(zout, f, indent=1)
    return out, zout

def main():
    houses, blocks, dropped = place_rows()
    towers = check_towers(houses)
    cover = build_cover(houses, blocks, towers)
    items, wells, beds = build_furniture(houses, towers, cover)
    zones = zone_report(houses, towers, cover)
    rep = run_checks(houses, towers, cover, items, wells, beds)
    os.makedirs(PREVIEW, exist_ok=True)
    draw_plan(os.path.join(PREVIEW, "density_plan.png"), (-1100, -420, 1230, 420), 1.1, houses, blocks, towers, cover, items, wells, beds,
              zones, "CITY OF ASTER - DENSITY PASS (PLAN)", False)
    draw_plan(os.path.join(PREVIEW, "density_zones.png"), (-1010, -400, 130, 360), 2.0, houses, blocks, towers, cover, items, wells, beds,
              zones, "CITY OF ASTER - DENSITY PASS: ROW BLOCKS AND GROUND COVER (WEST AND CENTRE)", True)
    write_all(houses, blocks, towers, cover, items, wells, beds, zones, rep)
    return houses, blocks, dropped, towers, cover, items, wells, beds, zones, rep



def verify(path=OUT_PLOTS):
    """Re-checks the saved density_plots.json on its own: overlaps, gaps, clearances, doors, slope, towers. Prints PASS/FAIL lines."""
    data = json.load(open(path))
    plots, towers = data["plots"], data["towers"]
    lanes = [dict(name=l["name"], pts=[tuple(p) for p in l["pts"]], w=l["width"]) for l in data["lanes"]]
    squares = [dict(name=q["name"], poly=[tuple(p) for p in q["poly"]]) for q in data["squares"]]
    tws = [dict(id=t["id"], centre=tuple(t["centre"]), base_r=t["base_radius"]) for t in towers]
    res = []

    def check(name, ok, detail):
        res.append(ok)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: {detail}")
    polys = {p["id"]: [tuple(q) for q in p["corners"]] for p in plots}
    over, party, gmin = [], [], (1e9, "")
    ids = sorted(polys)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            if bb_far(bbox(polys[a]), bbox(polys[b]), 12):
                continue
            g = poly_poly(polys[a], polys[b])
            if g < 0.05:
                if overlap_area_free(polys[a], polys[b]) and b in next(p for p in plots if p["id"] == a)["party_walls"]:
                    party.append((a, b))
                else:
                    over.append((a, b))
            elif g < gmin[0]:
                gmin = (g, f"#{a}-#{b}")
    print(f"{len(plots)} houses, {len(data['row_blocks'])} row blocks, {len(towers)} towers")
    check("no house overlaps another", not over, f"{len(over)} overlaps {over[:5]}; {len(party)} shared party walls (touching, no overlap)")
    check("alley gap between houses that do not share a wall", gmin[0] >= MIN_ALLEY - 1e-6, f"smallest {gmin[0]:.2f} studs ({gmin[1]}), need {MIN_ALLEY:g}")
    worst = {}
    for p in plots:
        cl = clearances(polys[p["id"]], lanes, squares, tws)
        for k, (v, what) in cl.items():
            if k not in worst or v < worst[k][0]:
                worst[k] = (v, f"#{p['id']} to {what}")
    for k, (v, what) in sorted(worst.items()):
        check(f"clear of {k}", v >= NEED[k] - 1e-6, f"smallest {v:.2f} studs ({what}), need {NEED[k]:g}")
    far = []
    dmax = (0.0, "")
    for p in plots:
        dp = (p["door"][0] + p["front"][0] * 0.3, p["door"][1] + p["front"][1] * 0.3)
        d, what = nearest_path(dp, lanes, squares)
        if d > dmax[0]:
            dmax = (d, f"#{p['id']} to {what}")
        if d > DOOR_REACH:
            far.append(p["id"])
    check("every door within 12 studs of a path", not far, f"furthest {dmax[0]:.2f} studs ({dmax[1]}); over 12: {far}")
    bad_ground, steep = [], []
    for p in plots:
        lo, hi, bad = terrain_span(polys[p["id"]])
        if bad:
            bad_ground.append(p["id"])
        if hi - lo > 3.0 and not p["levelled"]:
            steep.append(p["id"])
        if not (p["floor"] >= hi - 0.01):
            steep.append(p["id"])
    check("no house on rock, sea or the plaza podium", not bad_ground, f"{bad_ground}")
    mx = max(p["slope"] for p in plots)
    lev = [p["id"] for p in plots if p["levelled"]]
    check("slope: over 3 studs only on a platform, floor at or above the highest ground", not steep,
          f"largest slope {mx:.2f} studs; on platforms: {lev or 'none'}; front steps needed at {[p['id'] for p in plots if p['front_step_rise'] > 1.2]}")
    for t in towers:
        C = circle(t["centre"][0], t["centre"][1], t["base_radius"], 32)
        lo, hi, bad = terrain_span(C, 1.0)
        cl = clearances(C, lanes, [], [])
        hg = min(poly_poly(C, polys[i]) for i in ids)
        vg = min(poly_line(C, pts) - w / 2 for n, pts, w in VIEW_LINES)
        probs = [f"{k} {v:.1f}" for k, (v, w) in cl.items() if v < {"street": 1.0, "lane": 0.5, "plaza": 2.0}.get(k, NEED.get(k, 0)) - 1e-6]
        check(f"tower {t['id']} {t['name']}", not bad and not probs and hg >= 2 and vg >= 0,
              f"base r{t['base_radius']:.0f}, {hg:.1f} from the nearest house, {vg:.1f} clear of the plaza view lines {probs or ''}")
    for l in data["checks"]["lanes"].items():
        check(f"lane {l[0]}", not l[1]["problems"], f"{l[1]['length']:.0f} long, ground {l[1]['z_from']:.1f} to {l[1]['z_to']:.1f}, steepest {l[1]['max_grade']} {l[1]['problems'] or ''}")
    n_bad = res.count(False)
    print(f"RESULT: {'PASS' if not n_bad else 'FAIL'} ({len(res) - n_bad} passed, {n_bad} failed)")
    return n_bad

if __name__ == "__main__":
    if "--check" in sys.argv:
        sys.exit(1 if verify() else 0)
    H, B, DROP, TW, CV, IT, WL, BD, ZN, REP = main()
    verify()
    sys.exit(0)
    print("houses", len(H), "blocks", len(B), "dropped", DROP)
    print(json.dumps(REP, indent=1))
    for z in ZN:
        print(z["id"], z["name"], "bare", z["bare_area"], "build", z["buildable_area"], "houses", z["houses_and_towers"], "pave", z["paving"],
              "gard", z["gardens"], "lawn", z["lawn"])
