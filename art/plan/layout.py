"""Foundation layout of the City of Aster: wall line, towers, gates, streets, stairs, squares, plots, bridge, harbour, lighthouse.
Pure Python (WSL python3 with PIL). Reads the baked island (fterrain.py, from bake_terrain.py) and writes
foundation_layout.json (read by art/foundation.py), plots.json (for the building builders) and src/shared/Data/CityPlots.luau.
    python3 layout.py
Blender coordinates, 1 unit = 1 stud. Plan north (top of the blueprint) is Blender -Y. Roblox position = (-x, z, y)."""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import draw_plan  # noqa: E402
import fterrain as T  # noqa: E402

SEA = 0.0            # assumed water surface; docks and landings stand 4 above it
SEABED = -24.0       # piers, moles and bridge piers stop here, hidden under the water
DECK = SEA + 4.0
WALL_T = 10.0        # wall thickness: 1.4 outer parapet + 7.3 clear walk + 1.3 inner rail
WALL_H = 18.0        # wall-walk above the ground on the city side
CURT_H = 12.0        # castle curtain walk above the castle pad
PARA_OUT, PARA_IN = 4.0, 3.4
RISE, TREAD = 1.2, 2.8
TOWER_GAP = 190.0
PLAZA_RING_Z = T.DISC_IN_Z - 6.2      # top of the plaza stylobate ring (plaza.py Z0)
PLAZA_EDGE = 177.9                    # just outside the stylobate (177.6) and the pavilions (176.4)
NOTES = []


def note(msg):
    NOTES.append(msg)
    print("  -", msg)


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def r3(v):
    return round(v, 3)


def rp(p):
    return [round(p[0], 2), round(p[1], 2)]


# -- rasters on the terrain grid (2 studs a pixel) ---------------------------------------------------------------------------
NX, NY = T.NX, T.NY


def P(x, y):
    return ((x - T.X0) / T.STEP, (y - T.Y0) / T.STEP)


def blank(v=0):
    return Image.new("L", (NX, NY), v)


def poly_mask(pts, val=255, img=None):
    img = img or blank()
    ImageDraw.Draw(img).polygon([P(*p) for p in pts], fill=val)
    return img


def line_mask(pts, width, img=None, val=255):
    img = img or blank()
    d = ImageDraw.Draw(img)
    w = max(1, int(round(width / T.STEP)))
    d.line([P(*p) for p in pts], fill=val, width=w, joint="curve")
    for p in (pts[0], pts[-1]):
        q = P(*p)
        r = w / 2
        d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=val)
    return img


def grow(img, studs):
    px = int(round(studs / T.STEP))
    while px > 0:
        k = min(px, 4)
        img = img.filter(ImageFilter.MaxFilter(2 * k + 1))
        px -= k
    return img


def shrink(img, studs):
    px = int(round(studs / T.STEP))
    while px > 0:
        k = min(px, 4)
        img = img.filter(ImageFilter.MinFilter(2 * k + 1))
        px -= k
    return img


def minus(a, b):
    return Image.composite(blank(), a, b)


def union(a, b):
    return Image.composite(blank(255), a, b)


class Mask:
    def __init__(self, img):
        self.img, self.px = img, img.load()

    def __call__(self, x, y):
        i, j = int(round((x - T.X0) / T.STEP)), int(round((y - T.Y0) / T.STEP))
        if 0 <= i < NX and 0 <= j < NY:
            return self.px[i, j] > 127
        return False


KIND = Image.frombytes("L", (NX, NY), bytes(T._C))
ROCK = KIND.point(lambda v: 255 if v == 3 else 0)
LANDK = KIND.point(lambda v: 255 if v == 2 else 0)
ROCKGROW = grow(ROCK, 4)
FLATIMG = {}
for _k in ("WEST", "MAIN", "HARB"):
    _m = minus(poly_mask(T.FLAT[_k]), ROCKGROW)
    if _k == "HARB":
        _m = minus(_m, poly_mask(T.OUT["MAIN"]))
    FLATIMG[_k] = _m
FLATM = {k: Mask(shrink(v, 8)) for k, v in FLATIMG.items()}
ONFLAT = {k: Mask(shrink(v, 2)) for k, v in FLATIMG.items()}
LANDFREE = Mask(minus(LANDK, grow(ROCK, 8)))
RIM = [tuple(p) for p in T.OUT["RIM"]]
_area = sum(RIM[i - 1][0] * RIM[i][1] - RIM[i][0] * RIM[i - 1][1] for i in range(len(RIM)))
CCW = _area > 0


def left(t):
    return (-t[1], t[0])


def inward_of(t):
    """Inward normal of a curve that runs the same way round as the rim."""
    n = left(t)
    return n if CCW else (-n[0], -n[1])


def rim_normal(i):
    a, b = RIM[i - 1], RIM[(i + 1) % len(RIM)]
    ln = dist(a, b) or 1
    return inward_of(((b[0] - a[0]) / ln, (b[1] - a[1]) / ln))


def resample(pts, step, closed=False):
    pts = list(pts) + ([pts[0]] if closed else [])
    cum = [0.0]
    for i in range(1, len(pts)):
        cum.append(cum[-1] + dist(pts[i - 1], pts[i]))
    n = max(1, round(cum[-1] / step))
    out, j = [], 1
    for k in range(n + (0 if closed else 1)):
        s = cum[-1] * k / n
        while j < len(cum) - 1 and cum[j] < s:
            j += 1
        t = (s - cum[j - 1]) / max(1e-9, cum[j] - cum[j - 1])
        out.append(lerp(pts[j - 1], pts[j], max(0.0, min(1.0, t))))
    return out


def length(pts):
    return sum(dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))


def smooth(vals, k):
    out = []
    for i in range(len(vals)):
        a, b = max(0, i - k), min(len(vals), i + k + 1)
        out.append(sum(vals[a:b]) / (b - a))
    return out


def runmax(vals, k):
    return [max(vals[max(0, i - k):i + k + 1]) for i in range(len(vals))]


def runmin(vals, k):
    return [min(vals[max(0, i - k):i + k + 1]) for i in range(len(vals))]


def tangent(pts, i):
    a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
    ln = dist(a, b) or 1
    return ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln)


def strip(a, b, half, step=2.0):
    """min and max surface under a strip of half width along a..b."""
    L = dist(a, b)
    tx, ty = (b[0] - a[0]) / max(L, 1e-9), (b[1] - a[1]) / max(L, 1e-9)
    nx, ny = -ty, tx
    hi, lo = -1e9, 1e9
    n = max(1, int(L / step))
    m = max(1, int(2 * half / step))
    for i in range(n + 1):
        p = lerp(a, b, i / n)
        for j in range(m + 1):
            u = -half + 2 * half * j / m
            z = T.h(p[0] + nx * u, p[1] + ny * u)
            hi, lo = max(hi, z), min(lo, z)
    return lo, hi


def rect(cx, cy, w, d, yaw):
    """Corners of a w (local x) by d (local y) rectangle turned by yaw, front edge (local -y) first: FL, FR, BR, BL."""
    c, s = math.cos(yaw), math.sin(yaw)
    return [(cx + c * x - s * y, cy + s * x + c * y) for x, y in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]


def rrect(cx, cy, rx, ry, rad=10.0, n=4):
    pts = []
    for qx, qy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        ox, oy = cx + qx * (rx - rad), cy + qy * (ry - rad)
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((ox + math.cos(a) * rad, oy + math.sin(a) * rad))
    return pts


def circle(cx, cy, r, n=48):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def poly_span(pts, step=2.0):
    lo, hi, kinds = T.span(pts, step)
    return lo, hi


# -- stairs and ramps -------------------------------------------------------------------------------------------------------
def stair_profile(a, b, za, zb, w, top_clear=0.6, slope=RISE / TREAD, rise=RISE):
    """Treads [s0, s1, z] for a straight walk from a (level za) to b (level zb) that never dips into the rock below it and never
    climbs steeper than a stair. Gentle stretches come out as long treads (landings)."""
    L = dist(a, b)
    n = max(2, int(L))
    tx, ty = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    nx, ny = -ty, tx
    req = []
    for i in range(n + 1):
        p = lerp(a, b, i / n)
        hi = -1e9
        for j in range(11):
            u = (-0.5 + j / 10) * (w + 4)
            hi = max(hi, T.h(p[0] + nx * u, p[1] + ny * u))
        req.append(hi + top_clear)
    ds = L / n
    z = [max(za + (zb - za) * i / n, req[i] if 2 < i < n - 2 else -1e9) for i in range(n + 1)]
    z[0], z[-1] = za, zb
    k = slope * ds
    for _ in range(2):
        for i in range(1, n + 1):
            z[i] = max(z[i], z[i - 1] - k)
        for i in range(n - 1, -1, -1):
            z[i] = max(z[i], z[i + 1] - k)
    steps = max(1, math.ceil(abs(zb - za) / rise - 0.08))
    r = abs(zb - za) / steps if abs(zb - za) > 0.3 else rise
    base = min(za, zb)
    q = [base + math.ceil((zi - base) / r - 1e-6) * r for zi in z]
    treads, s0 = [], 0.0
    for i in range(1, n + 1):
        if abs(q[i] - q[i - 1]) > 1e-6:
            s = i * ds - ds / 2
            treads.append([r3(s0), r3(s), r3(q[i - 1])])
            s0 = s
    treads.append([r3(s0), r3(L), r3(q[-1])])
    info = {"start_raised": r3(z[0] - za), "end_raised": r3(z[-1] - zb), "rise": r3(r),
            "min_tread": r3(min([t[1] - t[0] for t in treads[1:-1]] or [L]))}
    return treads, info


def flights(a, b, za, zb, plan):
    """Designed stair: plan is a list of ('flat', length) and ('steps', count) in order; the steps share the rise evenly and
    take the length left over."""
    L = dist(a, b)
    count = sum(v for k, v in plan if k == "steps")
    flat = sum(v for k, v in plan if k == "flat")
    r = (zb - za) / count
    tread = (L - flat) / count
    treads, s, z = [], 0.0, za
    for k, v in plan:
        if k == "flat":
            treads.append([r3(s), r3(s + v), r3(z)])
            s += v
        else:
            for _ in range(v):
                z += r
                treads.append([r3(s), r3(s + tread), r3(z)])
                s += tread
    merged = []
    for t in treads:
        if merged and abs(merged[-1][2] - t[2]) < 1e-6:
            merged[-1][1] = t[1]
        else:
            merged.append(t)
    merged[-1][1] = r3(L)
    return merged, {"rise": r3(abs(r)), "tread": r3(tread)}


def hull(pts):
    pts = sorted(set((round(p[0], 3), round(p[1], 3)) for p in pts))
    if len(pts) < 3:
        return pts
    cross = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])  # noqa: E731
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def halfplane(poly, p0, n):
    """Part of a convex polygon on the side of the line through p0 that the normal n points to."""
    out = []
    f = lambda q: (q[0] - p0[0]) * n[0] + (q[1] - p0[1]) * n[1]  # noqa: E731
    for i in range(len(poly)):
        a, b = poly[i - 1], poly[i]
        fa, fb = f(a), f(b)
        if fb >= 0:
            if fa < 0:
                out.append(lerp(a, b, fa / (fa - fb)))
            out.append(b)
        elif fa >= 0:
            out.append(lerp(a, b, fa / (fa - fb)))
    return out


def tread_foot(rec, t):
    a, b = rec["a"], rec["b"]
    Lr = dist(a, b)
    tx, ty = (b[0] - a[0]) / Lr, (b[1] - a[1]) / Lr
    nx, ny = -ty, tx
    h = rec["w"] / 2 + (0.7 if rec["rails"] else 0.0)
    return [(a[0] + tx * s + nx * u * h, a[1] + ty * s + ny * u * h) for s in (t[0], t[1]) for u in (-1, 1)]


def joint_landing(L, name, ends, z, extra=(), cut=None, rails=True):
    """A flat landing where walks meet at level z: the walks' flat treads at z next to the joint become one convex landing,
    so no two floors share a plane. cut=(point, normal) keeps only the side the normal points to (a gate face)."""
    pts = list(extra)
    for rec, end in ends:
        tr = rec["treads"]
        while tr and abs(tr[end][2] - z) < 1e-3:
            pts += tread_foot(rec, tr[end])
            tr.pop(end)
        if not tr:
            raise RuntimeError(f"{name}: {rec['name']} has no treads left")
        rec.setdefault("landing", []).append(name)
    poly = hull(pts)
    if cut:
        poly = halfplane(poly, cut[0], cut[1])
    L["terraces"].append({"name": name, "poly": [rp(p) for p in poly], "z": r3(z), "kind": "joint", "rails": rails})
    return poly


def walk_surface(name, a, b, za, zb, w, rails=True, plan=None, kind="stair", extra=None):
    if plan:
        tr, info = flights(a, b, za, zb, plan)
    else:
        tr, info = stair_profile(a, b, za, zb, w)
    for i in range(len(tr) - 1):
        if abs(tr[i + 1][2] - tr[i][2]) > 1.41:
            note(f"{name}: riser of {tr[i + 1][2] - tr[i][2]:.2f} at s={tr[i][1]:.1f}")
    rec = {"name": name, "kind": kind, "a": rp(a), "b": rp(b), "w": w, "treads": tr, "rails": rails, "info": info}
    if extra:
        rec.update(extra)
    return rec


# -- 1. the wall line ---------------------------------------------------------------------------------------------------------
def find_bay():
    best = None
    for i, p in enumerate(RIM):
        if p[0] > 900 and 40 < p[1] < 260 and (best is None or p[0] < RIM[best][0]):
            best = i
    return best


BAY_I = find_bay()
BAY = RIM[BAY_I]


def dekink(pts, limit=40.0):
    """Drop points where the line doubles back or turns sharply (the offset rim folds over itself on tight bends)."""
    pts = list(pts)
    changed = True
    while changed and len(pts) > 3:
        changed = False
        for i in range(1, len(pts) - 1):
            a, b, c = pts[i - 1], pts[i], pts[i + 1]
            u = (b[0] - a[0], b[1] - a[1])
            v = (c[0] - b[0], c[1] - b[1])
            lu, lv = math.hypot(*u), math.hypot(*v)
            if lu < 1e-6 or lv < 1e-6:
                pts.pop(i)
                changed = True
                break
            cosang = (u[0] * v[0] + u[1] * v[1]) / (lu * lv)
            if cosang < math.cos(math.radians(limit)):
                pts.pop(i)
                changed = True
                break
    return pts


def wall_runs():
    raw = []
    for i, p in enumerate(RIM):
        n = rim_normal(i)
        pad_d = land_d = pad = None
        for d in range(-40, 160, 2):
            q = (p[0] + n[0] * d, p[1] + n[1] * d)
            if pad_d is None:
                for k, m in FLATM.items():
                    if m(*q):
                        pad_d, pad = d, k
                        break
            if land_d is None and d >= 0 and LANDFREE(*q):
                land_d = d
            if pad_d is not None and land_d is not None:
                break
        if dist(p, BAY) < 150:
            pad_d = None
        if pad_d is not None and pad_d <= 96:
            raw.append([pad, pad_d, i])
        elif land_d is not None:
            raw.append(["LAND", land_d + 6, i])
    runs = []
    for kind, d, i in raw:
        if runs and runs[-1][0] == kind and (i - runs[-1][2][-1]) % len(RIM) <= 3:
            runs[-1][1].append(d)
            runs[-1][2].append(i)
        else:
            runs.append([kind, [d], [i]])
    if len(runs) > 1 and runs[0][0] == runs[-1][0] and (runs[0][2][0] - runs[-1][2][-1]) % len(RIM) <= 3:
        runs[0] = [runs[0][0], runs[-1][1] + runs[0][1], runs[-1][2] + runs[0][2]]
        runs.pop()
    while True:
        short = [k for k, r in enumerate(runs) if len(r[1]) < 6]
        if not short or len(runs) < 3:
            break
        k = short[0]
        runs[k - 1][1] += runs[k][1]
        runs[k - 1][2] += runs[k][2]
        runs.pop(k)
    out = []
    for kind, ds, idx in runs:
        ds = smooth(runmax(ds, 5), 5)
        pts = [(RIM[i][0] + rim_normal(i)[0] * d, RIM[i][1] + rim_normal(i)[1] * d) for d, i in zip(ds, idx)]
        out.append({"kind": kind, "pts": resample(dekink(resample(pts, 8.0)), 8.0)})
    # start the ring just after the main gate so the pieces read in order round the island
    return out


def wall_heights(pts, H, keep_up=True):
    n_in = [inward_of(tangent(pts, i)) for i in range(len(pts))]
    inner = [T.h(p[0] + n[0] * (WALL_T / 2 + 5), p[1] + n[1] * (WALL_T / 2 + 5)) for p, n in zip(pts, n_in)]
    walk = [v + H for v in smooth(inner, 4)]
    if keep_up:
        need = []
        for i, p in enumerate(pts):
            n = n_in[i]
            hi = max(T.h(p[0] + n[0] * u, p[1] + n[1] * u) for u in (-WALL_T / 2, -2, 0, 2, WALL_T / 2))
            need.append(hi + 3.0)
        walk = [max(a, b) for a, b in zip(walk, need)]
        walk = smooth(runmax(walk, 2), 2)
    bot = []
    for i, p in enumerate(pts):
        n = n_in[i]
        lo = min(T.h(p[0] + n[0] * u, p[1] + n[1] * u) for u in (-(WALL_T / 2 + 1), 0, WALL_T / 2 + 3))
        bot.append(max(SEABED, lo - 5.0))
    bot = runmin(bot, 1)
    return n_in, walk, bot


def nearest(pts, q):
    return min(range(len(pts)), key=lambda i: dist(pts[i], q))


def cut(run, centre, radius):
    """Split a run where it passes within radius of a point; returns the pieces."""
    pieces, cur = [], []
    for p in run["pts"]:
        if dist(p, centre) < radius:
            if len(cur) > 1:
                pieces.append(cur)
            cur = []
        else:
            cur.append(p)
    if len(cur) > 1:
        pieces.append(cur)
    return [{"kind": run["kind"], "pts": c} for c in pieces]


# -- build everything ----------------------------------------------------------------------------------------------------------
def build():
    L = {"sea": SEA, "deck": DECK, "seabed": SEABED, "walls": [], "links": [], "towers": [], "gates": [], "walks": [],
         "streets": [], "areas": [], "terraces": [], "plots": [], "bridge": None, "docks": [], "posts": [], "lamps": [],
         "keepout": [], "notes": NOTES}
    runs = wall_runs()
    print("wall runs:", [(r["kind"], round(length(r["pts"]))) for r in runs])

    # -- main gate on the gate terrace's north rim, axis straight north (-Y) to the bridge --------------------------------
    # the gate stands where the wall crosses the gate terrace's north rim, near x 905 as planned; its floor clears the
    # chain of rim stones under the passage and the bridge abutment
    cands = [p for r in runs for p in r["pts"] if 870 <= p[0] <= 945 and p[1] < -270]
    best = None
    for p in cands:
        lo, hi = strip((p[0], p[1] + 20), (p[0], p[1] - 60), GATE_HALF + 3)
        cost = hi + abs(p[0] - 905) * 0.08
        if best is None or cost < best[0]:
            best = (cost, p, hi)
    _, gp, ghi = best
    GX, GY = round(gp[0], 1), round(gp[1], 1)
    ghi = max(ghi, strip((gp[0], gp[1] - 18), (gp[0], gp[1] - 60), 15.0)[1])
    zg = round(ghi + 0.8, 2)
    gate = {"name": "Main Gate", "id": 5, "x": GX, "y": GY, "yaw": 0.0, "out": [0, -1], "floor": zg, "width": GATE_HALF * 2,
            "crown": 21.0, "spring": 13.0, "depth": 36.0, "block_w": 36.0, "top": zg + 31.0, "tower_r": 12.5,
            "tower_dx": 26.0, "tower_top": zg + 42.0, "portcullis": True}
    L["gates"].append(gate)
    note(f"Main Gate passage centred at ({GX}, {GY}), floor {zg} (highest rock under the passage {ghi:.1f})")

    # -- harbour bay gate on the wall where it passes the bay ---------------------------------------------------------------
    bayrun = min(runs, key=lambda r: min(dist(p, BAY) for p in r["pts"]))
    bi = nearest(bayrun["pts"], BAY)
    bp = bayrun["pts"][bi]
    bt = tangent(bayrun["pts"], bi)
    bout = inward_of(bt)
    bout = (-bout[0], -bout[1])
    bz = round(strip((bp[0] - bout[0] * 14, bp[1] - bout[1] * 14), (bp[0] + bout[0] * 14, bp[1] + bout[1] * 14), 10)[1] + 0.6, 2)
    # the gate stands on the low ground below the harbour terrace's rim; its floor is raised to the terrace level so the
    # Quay Steps cross the rim without a drop and the Harbour Steps start high enough to clear the rocks outside
    q_in = (bp[0] - bout[0] * 12, bp[1] - bout[1] * 12)
    bz = max(bz, round(strip((946.5, 152.0), q_in, 10)[1] + 0.8, 2))
    byaw = math.atan2(bout[0], -bout[1])
    baygate = {"name": "Harbour Water Gate", "id": None, "x": r3(bp[0]), "y": r3(bp[1]), "yaw": r3(byaw), "out": [r3(bout[0]), r3(bout[1])],
               "floor": bz, "width": 18.0, "crown": 20.0, "spring": 11.0, "depth": 24.0, "block_w": 34.0, "top": bz + 27.0,
               "tower_r": 9.5, "tower_dx": 24.0, "tower_top": bz + 36.0, "portcullis": False}
    L["gates"].append(baygate)

    pieces = []
    for r in runs:
        parts = [r]
        for g, rad in ((gate, 30.0), (baygate, 26.0)):
            nxt = []
            for q in parts:
                nxt += cut(q, (g["x"], g["y"]), rad)
            parts = nxt
        pieces += parts
    # order pieces round the island and decide what joins each to the next
    order = []
    for q in pieces:
        idx = nearest(RIM, q["pts"][0])
        order.append((idx, q))
    order.sort(key=lambda t: t[0])
    pieces = [q for _, q in order]
    gates_xy = [(gate["x"], gate["y"]), (baygate["x"], baygate["y"])]

    towers = []

    gate_towers = []
    for g in (gate, baygate):
        c, sn = math.cos(g["yaw"]), math.sin(g["yaw"])
        gr = g.get("tower_r", g.get("tower_side", 16) / 2)
        for sx in (-1, 1):
            gate_towers.append(((g["x"] + c * sx * g["tower_dx"], g["y"] + sn * sx * g["tower_dx"]), gr))

    def add_tower(p, kind, walk, big=False, why=""):
        for gc, gr in gate_towers:
            if dist(gc, p) < gr + 14.0 + 6.0:
                return {"gate_tower": gc}
        for t in towers:
            if dist((t["x"], t["y"]), p) < (40 if big else 60):
                if big and not t["big"]:
                    t.update({"x": r3(p[0]), "y": r3(p[1]), "big": True, "shape": "round", "r": 14.0})
                return t
        shape = "round" if big else ("round" if len(towers) % 2 == 0 else "square")
        t = {"id": len(towers) + 1, "x": r3(p[0]), "y": r3(p[1]), "shape": shape, "big": big,
             "r": 14.0 if big else (10.0 if shape == "round" else 9.0), "walk": walk, "why": why}
        towers.append(t)
        return t

    walls = []
    for q in pieces:
        pts = q["pts"]
        n_in, walk, bot = wall_heights(pts, WALL_H)
        walls.append({"name": f"Wall {len(walls) + 1:02d} ({q['kind'].lower()})", "kind": q["kind"], "pts": [rp(p) for p in pts],
                      "walk": [r3(v) for v in walk], "bot": [r3(v) for v in bot], "n_in": [[r3(a), r3(b)] for a, b in n_in],
                      "T": WALL_T, "para_out": PARA_OUT, "para_in": PARA_IN})
    # joints between consecutive pieces
    for k, w in enumerate(walls):
        nxt = walls[(k + 1) % len(walls)]
        a, b = w["pts"][-1], nxt["pts"][0]
        at_gate = any(dist(a, g) < 40 and dist(b, g) < 40 for g in gates_xy)
        if at_gate:
            continue
        gap = dist(a, b)
        if gap < 45:
            add_tower(lerp(a, b, 0.5), "corner", max(w["walk"][-1], nxt["walk"][0]), True, "corner where the wall changes level")
        else:
            ta = add_tower(a, "corner", w["walk"][-1], True, "top of a stepped wall")
            tb = add_tower(b, "corner", nxt["walk"][0], True, "foot of a stepped wall")
            for tt in (ta, tb):
                if "gate_tower" in tt:
                    # the stepped wall runs on into the gate's own flanking tower
                    if tt is ta:
                        a = tt["gate_tower"]
                    else:
                        b = tt["gate_tower"]
            gap = dist(a, b)
            lp = resample([a, b], 6.0)
            n = inward_of(((b[0] - a[0]) / gap, (b[1] - a[1]) / gap))
            walk, bot = [], []
            for i, p in enumerate(lp):
                t = i / (len(lp) - 1)
                lo, hi = strip(lp[max(0, i - 1)], lp[min(len(lp) - 1, i + 1)], WALL_T / 2 + 1)
                walk.append(max(w["walk"][-1] * (1 - t) + nxt["walk"][0] * t, hi + 4))
                bot.append(max(SEABED, lo - 5))
            L["links"].append({"name": f"Stepped wall {len(L['links']) + 1}", "pts": [rp(p) for p in lp], "walk": [r3(v) for v in walk],
                               "bot": [r3(v) for v in bot], "n_in": [r3(n[0]), r3(n[1])], "T": WALL_T})
    # towers along each piece about every 190 studs
    for w in walls:
        pts = w["pts"]
        Lw = length(pts)
        n = max(0, round(Lw / TOWER_GAP))
        cum = [0.0]
        for i in range(1, len(pts)):
            cum.append(cum[-1] + dist(pts[i - 1], pts[i]))
        for k in range(1, n + 1):
            s = Lw * k / (n + 1) if n else Lw / 2
            i = min(range(len(pts)), key=lambda j: abs(cum[j] - s))
            if all(dist(pts[i], g) > 70 for g in gates_xy):
                add_tower(pts[i], "wall", w["walk"][i])
        for end in (0, -1):
            p = pts[end]
            if all(dist(p, g) > 40 for g in gates_xy) and all(dist(p, (t["x"], t["y"])) > 30 for t in towers) and \
                    all(dist(p, gc) > gr + 20 for gc, gr in gate_towers):
                add_tower(p, "end", w["walk"][end], True, "wall end")
    # castle curtain along the castle pad's inner (east) edge, gatehouse at the notch
    west = [w for w in walls if w["kind"] == "WEST"]
    wpts = [tuple(p) for w in west for p in w["pts"]]
    fl = [tuple(p) for p in T.FLAT["WEST"]]
    curt = []
    for i, p in enumerate(fl):
        a, b = fl[i - 1], fl[(i + 1) % len(fl)]
        ln = dist(a, b) or 1
        n = left(((b[0] - a[0]) / ln, (b[1] - a[1]) / ln))
        if not T.inpoly((p[0] + n[0] * 3, p[1] + n[1] * 3), fl):
            n = (-n[0], -n[1])
        q = (p[0] + n[0] * 8, p[1] + n[1] * 8)
        far = min(dist(q, c) for c in wpts) > 45
        curt.append((q, far))
    # the longest stretch of far points, wrapping round
    best, cur = [], []
    for q, far in curt + curt:
        if far:
            cur.append(q)
            if len(cur) > len(best) and len(cur) <= len(curt):
                best = list(cur)
        else:
            cur = []
    notch = tuple(T.FLAT["WEST"][0])
    GH_Y = -25.0
    gh_front = -670.0
    gh = {"name": "Castle Gatehouse", "id": 7, "x": gh_front - 22.0, "y": GH_Y, "yaw": r3(math.pi / 2), "out": [1, 0],
          "width": 16.0, "crown": 20.0, "spring": 12.0, "depth": 44.0, "block_w": 30.0, "tower_side": 20.0, "tower_dx": 25.0,
          "portcullis": True, "square": True}
    lo, hi = poly_span(rect(gh["x"], GH_Y, 44, 70, 0))
    gh["floor"] = r3(hi + 0.6)
    gh["top"] = r3(gh["floor"] + 28)
    gh["tower_top"] = r3(gh["floor"] + 38)
    L["gates"].append(gh)
    cpts = resample(best, 8.0)
    ends = [(t["x"], t["y"]) for t in towers]
    ca = min(ends, key=lambda e: dist(e, cpts[0]))
    cb = min(ends, key=lambda e: dist(e, cpts[-1]))
    cpts = resample([ca] + cpts + [cb], 8.0)
    for part in cut({"kind": "CURTAIN", "pts": cpts}, (gh["x"], GH_Y), 37.0):
        n_in, walk, bot = wall_heights(part["pts"], CURT_H)
        walls.append({"name": f"Castle curtain {len([w for w in walls if w['kind'] == 'CURTAIN']) + 1}", "kind": "CURTAIN",
                      "pts": [rp(p) for p in part["pts"]], "walk": [r3(v) for v in walk], "bot": [r3(v) for v in bot],
                      "n_in": [[r3(a), r3(b)] for a, b in n_in], "T": 8.0, "para_out": PARA_OUT, "para_in": PARA_IN})
        cw = walls[-1]
        Lc = length(part["pts"])
        for k in range(1, max(0, round(Lc / 150)) + 1):
            i = int(len(part["pts"]) * k / (round(Lc / 150) + 1))
            add_tower(part["pts"][i], "curtain", cw["walk"][i])
    note(f"castle curtain wall along the castle pad's inner edge ({sum(length(w['pts']) for w in walls if w['kind'] == 'CURTAIN'):.0f} studs), gatehouse at ({gh['x']}, {GH_Y})")

    # tower sizes and heights
    for k, t in enumerate(towers):
        lo, hi = poly_span(circle(t["x"], t["y"], t["r"] + 2, 16))
        t["base"] = r3(max(SEABED, lo - 5))
        t["ground"] = r3(hi)
        t["walk"] = r3(t["walk"])
        extra = 16.0 if t["big"] else (11.0 + 3.0 * (k % 3))
        t["top"] = r3(max(t["walk"], hi + 12) + extra)
        t["roof"] = "flat"
    L["towers"] = towers
    L["walls"] = walls
    print(f"walls {len(walls)} pieces, {sum(length(w['pts']) for w in walls):.0f} studs; links {len(L['links'])}; towers {len(towers)}")
    return L, gate, baygate, gh


GATE_HALF = 8.0




# -- 2. everything on the ground -------------------------------------------------------------------------------------------
ONANY = lambda x, y: any(m(x, y) for m in ONFLAT.values())  # noqa: E731


def march(a, direction, test, maxd=400.0, step=1.0):
    """First point from a along direction where test(x, y) is true."""
    d = 0.0
    while d < maxd:
        p = (a[0] + direction[0] * d, a[1] + direction[1] * d)
        if test(*p):
            return p, d
        d += step
    return None, None


def surface_z(p, off=0.5):
    return r3(T.h(*p) + off)


STREET_OFF = {"main": 0.55, "road": 0.5, "lane": 0.45, "land": 0.45}


PRIORITY = {"main": 3, "road": 2, "lane": 1, "land": 0}


def rdp(pts, tol):
    if len(pts) < 3:
        return list(pts)
    a, b = pts[0], pts[-1]
    k, dmax = 0, -1.0
    for i in range(1, len(pts) - 1):
        d = T.dist_seg(pts[i], a, b)
        if d > dmax:
            k, dmax = i, d
    if dmax <= tol:
        return [a, b]
    return rdp(pts[:k + 1], tol)[:-1] + rdp(pts[k:], tol)


def fillet(pts, radius):
    """Round every corner of a polyline with an arc so offset edges of a wide strip never fold over."""
    pts = rdp(pts, 0.4)
    if len(pts) < 3:
        return pts
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        u = ((b[0] - a[0]) / dist(a, b), (b[1] - a[1]) / dist(a, b))
        v = ((c[0] - b[0]) / dist(b, c), (c[1] - b[1]) / dist(b, c))
        turn = math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1])
        if abs(turn) < math.radians(2):
            out.append(b)
            continue
        t = min(radius * math.tan(abs(turn) / 2), 0.48 * dist(a, b), 0.48 * dist(b, c))
        r = t / math.tan(abs(turn) / 2)
        p0 = (b[0] - u[0] * t, b[1] - u[1] * t)
        side = 1 if turn > 0 else -1
        cx, cy = p0[0] - u[1] * r * side, p0[1] + u[0] * r * side
        a0 = math.atan2(p0[1] - cy, p0[0] - cx)
        n = max(2, int(abs(turn) / math.radians(8)) + 1)
        for k in range(n + 1):
            ang = a0 + turn * k / n
            out.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    out.append(pts[-1])
    return out


def street(L, name, pts, w, kind="lane", on="flat", _cut=False):
    if not _cut:
        pts = fillet(list(pts), w / 2 + 4.0)
    pts = resample(pts, 2.0)

    def hit(p):
        for o in L["streets"]:
            if PRIORITY[o["kind"]] >= PRIORITY[kind] and min(T.dist_seg(p, o["pts"][i], o["pts"][i + 1]) for i in range(len(o["pts"]) - 1)) < o["w"] / 2 + 0.3:
                return True
        for ar in L["areas"]:
            if T.inpoly(p, ar["poly"]) or T.dist_poly(p, ar["poly"]) < 0.3:
                return True
        return False
    keep = [not hit(p) for p in pts]
    if not all(keep):
        pieces, cur = [], []
        for i, p in enumerate(pts):
            if keep[i]:
                if not cur and i > 0:
                    a, b = pts[i - 1], p
                    for _ in range(20):
                        m = lerp(a, b, 0.5)
                        a, b = (m, b) if hit(m) else (a, m)
                    cur.append(b)
                cur.append(p)
            elif cur:
                a, b = cur[-1], p
                for _ in range(20):
                    m = lerp(a, b, 0.5)
                    a, b = (a, m) if hit(m) else (m, b)
                cur.append(a)
                pieces.append(cur)
                cur = []
        if cur:
            pieces.append(cur)
        for k, piece in enumerate(pieces):
            if length(piece) > 6:
                street(L, name if len(pieces) == 1 else f"{name} {k + 1}", piece, w, kind, on, True)
        return
    bad = [p for p in pts if not (ONANY(*p) if on == "flat" else T.kind(*p) in (1, 2))]
    if bad:
        note(f"{name}: {len(bad)} of {len(pts)} centre samples off a flat pad top (first {rp(bad[0])})")
    L["streets"].append({"name": name, "pts": [rp(p) for p in pts], "w": w, "kind": kind, "off": STREET_OFF[kind], "kerb": kind != "land"})


def area(L, name, kind, poly, flat=False):
    lo, hi = poly_span(poly)
    rec = {"name": name, "kind": kind, "poly": [rp(p) for p in poly], "lo": r3(lo), "hi": r3(hi), "flat": flat,
           "z": r3(hi + 0.6) if flat else None, "off": 0.6 if kind == "square" else 0.35}
    L["areas"].append(rec)
    return rec


def city(L, gate, baygate, gh):
    GX, GY, zg = gate["x"], gate["y"], gate["floor"]
    # -- plaza connections ----------------------------------------------------------------------------------------------
    cx, cy = T.DISC_C
    a = (cx + PLAZA_EDGE, cy)
    e, _ = march((cx + 190, cy), (1, 0), lambda x, y: ONFLAT["MAIN"](x, y))
    b = (e[0] + 3, cy)
    L["walks"].append(walk_surface("Plaza East Steps", a, b, PLAZA_RING_Z, surface_z(b, STREET_OFF["main"]), 36.0))
    main_start = b
    a = (cx - PLAZA_EDGE, cy)
    b = (gh["x"] + gh["depth"] / 2, cy)
    # the last flight has to reach the gatehouse level before the stair runs onto the castle notch rock
    Ls = dist(a, b)
    s_rock = next(sv for sv in range(0, int(Ls)) if max(T.h(a[0] - sv, cy + u) for u in range(-17, 18, 2)) > gh["floor"] - 8.0)
    end_flat = max(10.0, Ls - s_rock + 4.0)
    stair_plan = [("flat", 12.0), ("steps", 12), ("flat", 8.0), ("steps", 12), ("flat", 8.0), ("steps", 12), ("flat", 8.0), ("steps", 11),
                  ("flat", end_flat)]
    L["walks"].append(walk_surface("Castle Stair", a, b, PLAZA_RING_Z, gh["floor"], 30.0, plan=stair_plan, kind="grand"))
    for nm, sgn in (("Plaza North Steps", -1), ("Plaza South Steps", 1)):
        a = (cx, cy + sgn * PLAZA_EDGE)
        e, _ = march((cx, cy + sgn * 192), (0, sgn), lambda x, y: LANDFREE(x, y))
        b = (cx, e[1] + sgn * 6)
        L["walks"].append(walk_surface(nm, a, b, PLAZA_RING_Z, surface_z(b, STREET_OFF["land"]), 14.0))
        L[nm] = rp(b)

    # -- main gate: landing inside, causeway from Main Street, stair down to the gate terrace, bridge out -------------------
    hd = gate["depth"] / 2
    land_poly = [(GX - 22, GY + hd + 0.0), (GX - GATE_HALF + 0.15, GY + hd), (GX - GATE_HALF + 0.15, GY - hd - 0.5),
                 (GX + GATE_HALF - 0.15, GY - hd - 0.5), (GX + GATE_HALF - 0.15, GY + hd), (GX + 22, GY + hd), (GX + 22, GY + hd + 34),
                 (GX - 22, GY + hd + 34)]
    L["terraces"].append({"name": "Gate Landing", "poly": [rp(p) for p in land_poly], "z": zg, "rails": True, "kind": "landing"})
    cw_y = GY + hd + 17
    e, _ = march((GX - 22, cw_y), (-1, 0), lambda x, y: ONFLAT["MAIN"](x, y))
    cw_a = (e[0] - 2, cw_y)
    L["walks"].append(walk_surface("Gate Causeway", cw_a, (GX - 22, cw_y), surface_z(cw_a, STREET_OFF["main"]), zg, 24.0))
    hs_a = (GX, GY + hd + 34)
    e, _ = march((GX, GY + hd + 50), (0, 1), lambda x, y: ONFLAT["HARB"](x, y))
    hs_b = (GX, max(e[1], GY + hd + 34 + 30))
    L["walks"].append(walk_surface("Gate Terrace Steps", hs_a, hs_b, zg, surface_z(hs_b, STREET_OFF["road"]), 16.0))
    main_end = cw_a
    # bridge north over the sea toward the meadow
    y0, y1 = GY - hd - 0.5, -600.0
    bays, y = [], y0
    deep = None
    while y > y1 + 1:
        lo, hi = strip((GX, y), (GX, y - 4), 16)
        if hi < zg - 40 and deep is None:
            deep = y
        y -= 4
    deep = deep if deep is not None else y0 - 60
    span, pier = 50.0, 10.0
    y = deep - 4
    while y - span >= y1 - 0.1:
        bays.append([r3(y), r3(y - span)])
        y -= span
    spring = zg - 8 - (span - pier) / 2
    L["bridge"] = {"name": "North Bridge", "x": GX, "y0": r3(y0), "y1": y1, "z": zg, "w": 28.0, "clear": 25.0, "pier": pier,
                   "spring": r3(spring), "bays": bays, "abut_end": r3(deep - 4),
                   "poly": [rp(p) for p in ((GX - 14, y0), (GX + 14, y0), (GX + 14, y1), (GX - 14, y1))]}
    note(f"North Bridge: from the gate at y {y0:.1f} to y {y1}, deck {zg}, {len(bays)} arches of {span:.0f}; far end Blender ({GX}, {y1}, {zg}), Roblox ({-GX}, {zg}, {y1}), heading Blender -Y = Roblox -Z")

    # -- squares and gardens --------------------------------------------------------------------------------------------
    area(L, "Cloister Garden", "garden", rrect(205, -366, 84, 12, 6))
    area(L, "Market Square", "square", rrect(420, -22, 70, 46, 12))
    area(L, "Lantern Garden", "garden", rrect(670, -45, 48, 44, 14))
    area(L, "Well Court", "square", rrect(372, 305, 34, 26, 8))
    area(L, "Guild Yard", "square", rrect(40, 2, 44, 12, 6))
    area(L, "Harbour Quay", "square", rrect(912, 145, 34, 26, 8))
    area(L, "Castle Forecourt", "square", rrect(-742, -25, 26, 42, 8))
    area(L, "Barracks Yard", "square", rrect(-790, -186, 50, 24, 8))
    area(L, "Royal Garden", "garden", rrect(-808, 168, 100, 58, 16))
    area(L, "Castle Lawn", "garden", rrect(-674, 118, 30, 44, 12))

    # -- streets ----------------------------------------------------------------------------------------------------------
    street(L, "Main Street", [main_start, (main_start[0] + 14, main_start[1]), (40, -30), (150, -42), (260, -60), (360, -82), (460, -106), (560, -135), (660, -170),
                              (740, -205), (790, -232), (main_end[0] - 14, main_end[1]), main_end], 30.0, "main")
    street(L, "Harbour Road", [(470, -20), (520, 8), (600, 45), (700, 80), (800, 112), (875, 132)], 22.0, "road")
    street(L, "Forge Lane", [(190, -48), (190, -215), (300, -230), (420, -245), (545, -255), (552, -136)], 16.0)
    street(L, "Garden Lane", [(118, -38), (118, 95), (135, 170), (200, 235), (320, 252), (450, 218), (560, 180), (612, 100), (608, 50)], 16.0)
    street(L, "Courtyard Lane", [(320, 252), (345, 292)], 14.0)
    nb, sb = L["Plaza North Steps"], L["Plaza South Steps"]
    e, _ = march((-60, -262), (1, 0), lambda x, y: ONFLAT["MAIN"](x, y))
    cs = (e[0] + 3, -262.0)
    chw = (-140.0, -262.0)
    street(L, "Chapel Walk", [nb, (nb[0], -262.0), chw], 14.0, "land", on="land")
    L["walks"].append(walk_surface("Chapel Steps", chw, cs, surface_z(chw, STREET_OFF["land"]), surface_z(cs, STREET_OFF["lane"]), 14.0))
    street(L, "Chapel Close", [cs, (cs[0] + 14, -262.0)], 14.0)
    area(L, "Cathedral Forecourt", "square", rrect(cs[0] + 14 + 46, -262, 46, 52, 12))
    street(L, "South Walk", [sb, (sb[0], sb[1] + 50)], 14.0, "land", on="land")
    # castle hill
    street(L, "Barracks Lane", [(-745, -68), (-745, -160)], 14.0)
    street(L, "Garden Walk", [(-745, 18), (-745, 108)], 14.0)
    street(L, "Observatory Walk", [(-915, 165), (-952, 172)], 12.0)
    # gate terrace

    # -- harbour: quay steps to the water gate, Harbour Steps down the cliff, docks ----------------------------------------
    bg = baygate
    bout = bg["out"]
    inner = (bg["x"] - bout[0] * (bg["depth"] / 2), bg["y"] - bout[1] * (bg["depth"] / 2))
    quay = L["areas"][[a["name"] for a in L["areas"]].index("Harbour Quay")]
    qz = r3(quay["hi"] + 0.6)
    q_edge = (912 + 34 * 0.0, 145)
    L["harbour_inner"] = rp(inner)
    quay_rec = walk_surface("Quay Steps", (946.5, 152.0), inner, surface_z((946.5, 152.0), 0.6), bg["floor"], 18.0)
    L["walks"].append(quay_rec)
    gx_ax = (math.cos(bg["yaw"]), math.sin(bg["yaw"]))
    ghw = bg["width"] / 2
    joint_landing(L, "Water Gate Inner Landing", [(quay_rec, -1)], bg["floor"],
                  [(inner[0] + gx_ax[0] * u - bout[0] * d, inner[1] + gx_ax[1] * u - bout[1] * d) for u in (-ghw, ghw) for d in (0, 5)],
                  cut=(inner, (-bout[0], -bout[1])))
    # Harbour Steps: the drop from the water gate to the sea is about 85 studs and the rock in front of the gate stands
    # higher than the gate floor, so the stair runs east over the rock to a turning landing above the bay, then turns south
    # and runs down over the open water of the bay to the docks
    outp = (bg["x"] + bout[0] * (bg["depth"] / 2), bg["y"] + bout[1] * (bg["depth"] / 2))

    def clear_water(poly):
        return poly_span(poly, 3.0)[1] < SEA - 3

    turn_c = (1212.0, 140.0)
    t_lo, t_hi = poly_span(rect(turn_c[0], turn_c[1], 30, 30, 0.0), 2.0)
    leg1 = walk_surface("Harbour Steps", outp, turn_c, bg["floor"], r3(t_hi + 0.8), 20.0)
    zl = leg1["treads"][-1][2]
    ang = math.pi / 2
    dvec = (0.0, 1.0)
    best = None
    for Lh in range(150, 420, 5):
        far = (turn_c[0], turn_c[1] + Lh)
        qc = (far[0], far[1] + 20)
        if poly_span(rect(qc[0], qc[1], 60, 40, 0.0), 3.0)[1] >= SEA - 3:
            continue
        tr, info = stair_profile(turn_c, far, zl, DECK, 20.0)
        if info["end_raised"] <= 0.3:
            best = far
            break
    far = best
    leg2 = walk_surface("Harbour Steps Lower", turn_c, far, zl, DECK, 20.0)
    L["walks"] += [leg1, leg2]
    joint_landing(L, "Harbour Turning Landing", [(leg1, -1), (leg2, 0)], zl)
    joint_landing(L, "Water Gate Outer Landing", [(leg1, 0)], bg["floor"],
                  [(outp[0] + gx_ax[0] * u + bout[0] * d, outp[1] + gx_ax[1] * u + bout[1] * d) for u in (-ghw, ghw) for d in (0, 5)],
                  cut=(outp, bout))
    note(f"Harbour Steps: upper flight {dist(outp, turn_c):.0f} long east from the water gate to a turning landing at {zl:.1f}, "
         f"lower flight {dist(turn_c, far):.0f} long south over the bay to the docks at deck {DECK}")
    dvec = (math.cos(ang), math.sin(ang))
    nvec = (-dvec[1], dvec[0])
    qc = (far[0] + dvec[0] * 20, far[1] + dvec[1] * 20)
    L["docks"].append({"name": "Dock Quay", "kind": "quay", "poly": [rp(p) for p in rect(qc[0], qc[1], 60, 40, ang + math.pi / 2)], "z": DECK})
    n_p = 0
    for side in (-1, 0, 1):
        st = (qc[0] + dvec[0] * 20 + nvec[0] * side * 22, qc[1] + dvec[1] * 20 + nvec[1] * side * 22)
        a2 = ang + side * math.radians(18)
        dv = (math.cos(a2), math.sin(a2))
        for ln in (150, 130, 110, 90, 70):
            c = (st[0] + dv[0] * ln / 2, st[1] + dv[1] * ln / 2)
            poly = rect(c[0], c[1], 12, ln, a2 + math.pi / 2)
            if clear_water(rect(c[0], c[1], 16, ln, a2 + math.pi / 2)):
                n_p += 1
                L["docks"].append({"name": f"Pier {n_p}", "kind": "pier", "poly": [rp(p) for p in poly], "z": DECK, "len": ln, "w": 12.0,
                                   "start": rp(st), "heading": r3(a2)})
                break

    # -- lighthouse rock --------------------------------------------------------------------------------------------------
    lc = (1640.0, 330.0)
    top_z = 80.0
    lb = (lc[0] - 62.0, lc[1])
    la = (lc[0] - 255.0, lc[1])
    L["walks"].append(walk_surface("Lighthouse Stair", la, lb, DECK, top_z + 0.5, 12.0))
    L["docks"].append({"name": "Lighthouse Landing", "kind": "quay", "poly": [rp(p) for p in rect(la[0] - 13, la[1], 24, 26, math.pi / 2)], "z": DECK})
    L["lighthouse"] = {"centre": rp(lc), "pad_z": top_z, "plinth_r": 22.0, "plinth_z": top_z + 1.6}
    L["terraces"].append({"name": "Lighthouse Plinth", "circle": [lc[0], lc[1], 22.0], "z": top_z + 1.6, "kind": "plinth"})

    # -- wall-walk access stairs --------------------------------------------------------------------------------------------
    L["wallstairs"] = []
    taken = []
    for w in L["walls"]:
        Lw = length(w["pts"])
        if Lw < 160:
            continue
        cum = [0.0]
        for i in range(1, len(w["pts"])):
            cum.append(cum[-1] + dist(w["pts"][i - 1], w["pts"][i]))
        for frac in ((0.5,) if Lw < 700 else (0.3, 0.7)):
            i = min(range(len(w["pts"])), key=lambda j: abs(cum[j] - Lw * frac))
            for shift in range(0, 12):
                j = i + (shift // 2 + 1) * (1 if shift % 2 else -1) * 2 if shift else i
                j = max(3, min(len(w["pts"]) - 4, j))
                if all(dist(w["pts"][j], (t["x"], t["y"])) > t["r"] + 50 for t in L["towers"]):
                    break
            p = w["pts"][j]
            t = tangent(w["pts"], j)
            n = w["n_in"][j]
            off = w["T"] / 2 + 3.3
            top = (p[0] + n[0] * off, p[1] + n[1] * off)
            zt = w["walk"][j]
            zb = T.h(top[0] - t[0] * 40, top[1] - t[1] * 40) + 0.45
            steps = max(2, round((zt - zb) / RISE))
            run = steps * TREAD + 5.0
            foot = (top[0] - t[0] * run, top[1] - t[1] * run)
            zb = surface_z(foot, 0.45)
            plan = [("flat", 1.5), ("steps", max(2, round((zt - zb) / RISE))), ("flat", 3.5)]
            rec = walk_surface(f"Wall stair {len(L['wallstairs']) + 1}", foot, top, zb, zt, 6.4, plan=plan, kind="wallstair")
            rec["wall"] = w["name"]
            rec["gap"] = [r3(cum[j] - 6.5), r3(cum[j] + 0.5)]
            w.setdefault("rail_gaps", []).append(rec["gap"])
            L["wallstairs"].append(rec)
            L["walks"].append(rec)
    note(f"{len(L['wallstairs'])} stairs up to the wall-walk")
    return L


# -- 3. plots ---------------------------------------------------------------------------------------------------------------
MAX_H = {1: 160, 2: 130, 3: 110, 4: 45, 5: 45, 6: 95, 7: 40, 8: 34, 9: 100, 10: 72, 11: 70, 17: 52, 23: 44, 19: 42}
TIER_H = {1: 80, 2: 50, 3: 40}
FIXED = {4, 5, 6, 7, 10}
ROUND = {4: 28.0, 6: 18.0, 9: 23.0, 10: 178.0}


def front_dir(yaw):
    return (math.sin(yaw), -math.cos(yaw))


def compass(v):
    ang = math.degrees(math.atan2(v[0], -v[1])) % 360
    return ["north", "north-east", "east", "south-east", "south", "south-west", "west", "north-west"][int((ang + 22.5) // 45) % 8]


def nearest_way(L, p):
    best = None
    for s in L["streets"]:
        pts = s["pts"]
        for i in range(len(pts) - 1):
            d = T.dist_seg(p, pts[i], pts[i + 1]) - s["w"] / 2
            if best is None or d < best[0]:
                a, b = pts[i], pts[i + 1]
                best = (d, s["name"], a, b)
    for ar in L["areas"]:
        if ar["kind"] != "square":
            continue
        d = T.dist_poly(p, ar["poly"])
        if T.inpoly(p, ar["poly"]):
            d = -d
        if best is None or d < best[0]:
            pts = ar["poly"]
            k = min(range(len(pts)), key=lambda i: T.dist_seg(p, pts[i], pts[(i + 1) % len(pts)]))
            best = (d, ar["name"], pts[k], pts[(k + 1) % len(pts)])
    return best


def blocked(L):
    """Everything a plot may not cover, grown by the clearance a building needs from it."""
    img = blank()
    for w in L["walls"] + L["links"]:
        img = line_mask(w["pts"], w["T"] + 16, img)
    for t in L["towers"]:
        img = poly_mask(circle(t["x"], t["y"], t["r"] * (1.42 if t["shape"] == "square" else 1.0) + 8, 24), 255, img)
    for g in L["gates"]:
        c, s = math.cos(g["yaw"]), math.sin(g["yaw"])
        hw, hd = g["tower_dx"] + g.get("tower_r", g.get("tower_side", 16) / 2) + 6, g["depth"] / 2 + 6
        img = poly_mask([(g["x"] + c * x - s * y, g["y"] + s * x + c * y) for x, y in ((-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd))], 255, img)
    img = poly_mask(circle(T.DISC_C[0], T.DISC_C[1], 196, 64), 255, img)
    for wk in L["walks"]:
        img = line_mask([wk["a"], wk["b"]], wk["w"] + 8, img)
    for s in L["streets"]:
        img = line_mask(s["pts"], s["w"] + 8, img)
    for ar in L["areas"]:
        img = poly_mask(grow_poly(ar["poly"], 3), 255, img)
    for tr in L["terraces"]:
        if "poly" in tr:
            img = poly_mask(grow_poly(tr["poly"], 4), 255, img)
    return img


def grow_poly(poly, d):
    c = (sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly))
    out = []
    for p in poly:
        v = (p[0] - c[0], p[1] - c[1])
        ln = math.hypot(*v) or 1
        out.append((p[0] + v[0] / ln * d, p[1] + v[1] / ln * d))
    return out


def fit_plots(L):
    usable = Image.new("L", (NX, NY), 0)
    for k, v in FLATIMG.items():
        usable = union(usable, shrink(v, 6))
    free = minus(usable, blocked(L))
    FREE = Mask(free)
    draw = ImageDraw.Draw(free)
    plan = {b[0]: b for b in draw_plan.BUILDINGS}
    order = sorted(plan, key=lambda i: (plan[i][1], -plan[i][5] * plan[i][6]))
    out = {}
    for pid in order:
        _, tier, name, px0, py0, w, d, deg = plan[pid]
        rec = {"id": pid, "name": name, "tier": tier, "plan_centre": [px0, py0], "plan_size": [w, d]}
        if pid in FIXED or pid == 40:
            out[pid] = rec
            continue
        yaw0 = math.radians(deg)
        override = PLOT_SETUP.get(pid, {})
        px0, py0 = override.get("at", (px0, py0))
        w, d = override.get("size", (w, d))
        fixed_yaw = override.get("yaw")
        best = None
        for r in list(range(0, 132, 4)) + list(range(132, 264, 6)):
            if r >= 132 and best is not None:
                break
            steps = 1 if r == 0 else max(6, int(2 * math.pi * r / 6))
            for k in range(steps):
                a = 2 * math.pi * k / steps
                cx, cy = px0 + r * math.cos(a), py0 + r * math.sin(a)
                if not FREE(cx, cy):
                    continue
                if fixed_yaw is not None:
                    yaws = [fixed_yaw]
                else:
                    near = nearest_way(L, (cx, cy))
                    _, wname, sa, sb = near
                    tx, ty = sb[0] - sa[0], sb[1] - sa[1]
                    ln = math.hypot(tx, ty) or 1
                    nx, ny = -ty / ln, tx / ln
                    if (sa[0] - cx) * nx + (sa[1] - cy) * ny < 0:
                        nx, ny = -nx, -ny
                    yaws = [math.atan2(nx, -ny)]
                for yaw in yaws:
                    corners = rect(cx, cy, w, d, yaw)
                    if not all(FREE(*q) for q in corners):
                        continue
                    ok = True
                    c, s = math.cos(yaw), math.sin(yaw)
                    for i in range(0, int(w) + 1, 3):
                        for j in range(0, int(d) + 1, 3):
                            x, y = -w / 2 + i, -d / 2 + j
                            if not FREE(cx + c * x - s * y, cy + s * x + c * y):
                                ok = False
                                break
                        if not ok:
                            break
                    if not ok:
                        continue
                    lo, hi = poly_span(corners, 4.0)
                    fr = front_dir(yaw)
                    fm = ((corners[0][0] + corners[1][0]) / 2, (corners[0][1] + corners[1][1]) / 2)
                    near = nearest_way(L, (fm[0] + fr[0] * 2, fm[1] + fr[1] * 2))
                    gap = max(0.0, near[0])
                    cost = r + 6 * max(0.0, hi - lo - 3) + 2 * max(0.0, gap - 14)
                    if best is None or cost < best[0]:
                        best = (cost, cx, cy, yaw, corners, lo, hi, near[1], gap)
            if best is not None and r > best[0] + 8:
                break
        if best is None:
            note(f"plot #{pid} {name}: no free ground within 260 studs of the plan position")
            out[pid] = rec
            continue
        _, cx, cy, yaw, corners, lo, hi, wname, gap = best
        grown = grow_poly(corners, 6 * 1.42)
        draw.polygon([P(*q) for q in grown], fill=0)
        FREE.px = free.load()
        rec.update({"centre": [r3(cx), r3(cy)], "yaw": r3(yaw), "w": w, "d": d, "corners": [rp(q) for q in corners],
                    "lo": r3(lo), "hi": r3(hi), "street": wname, "street_gap": r3(gap), "moved": r3(math.hypot(cx - px0, cy - py0))})
        out[pid] = rec
    return out


PLOT_SETUP = {
    1: {"at": (-882, -28), "size": (190, 230), "yaw": math.pi / 2},
    2: {"size": (90, 220), "yaw": -math.pi / 2},
    3: {"at": (40, 58), "yaw": 0.0},
    8: {"at": (-790, -246), "yaw": math.pi},
    11: {"at": (110, -150)},
    26: {"at": (965, -215), "size": (44, 60), "yaw": -math.pi / 2},
    27: {"at": (925, -168)},
    40: {},
}


def finish_plots(L, fitted, gate, gh):
    lc = L["lighthouse"]["centre"]
    special = {
        4: dict(centre=list(T.DISC_C), yaw=0.0, w=56, d=56, round=28.0, z=r3(T.DISC_IN_Z), built="built (plaza.py)"),
        10: dict(centre=list(T.DISC_C), yaw=0.0, w=355.8, d=355.8, round=177.9, z=r3(PLAZA_RING_Z), built="built (plaza.py)"),
        5: dict(centre=[gate["x"], gate["y"]], yaw=math.pi, w=gate["block_w"] + 2 * (gate["tower_dx"] + gate["tower_r"]) - gate["block_w"], d=gate["depth"],
                z=gate["floor"], built="frame built in the foundation (towers, arch, portcullis); add doors, banners, decoration"),
        7: dict(centre=[gh["x"], gh["y"]], yaw=gh["yaw"], w=70, d=44, z=gh["floor"], built="frame built in the foundation; add the gatehouse building around it"),
        6: dict(centre=lc, yaw=0.0, w=36, d=36, round=18.0, z=L["lighthouse"]["plinth_z"], built="plinth built; lighthouse goes on it"),
        40: dict(centre=[lc[0], lc[1] - 43.0], yaw=math.pi, w=26, d=18, z=None, built=None),
    }
    plots = []
    for pid in sorted(fitted):
        r = fitted[pid]
        if pid in special:
            sp = special[pid]
            r.update({"centre": [r3(v) for v in sp["centre"]], "yaw": r3(sp["yaw"]), "w": sp["w"], "d": sp["d"]})
            r["corners"] = [rp(q) for q in rect(r["centre"][0], r["centre"][1], r["w"], r["d"], r["yaw"])]
            if sp.get("round"):
                r["round"] = sp["round"]
            if sp.get("built"):
                r["built"] = sp["built"]
            r["moved"] = r3(math.hypot(r["centre"][0] - r["plan_centre"][0], r["centre"][1] - r["plan_centre"][1]))
            if pid == 6:
                r["street"] = "Lighthouse Stair"
            elif pid == 40:
                r["street"] = "Lighthouse Plinth"
            elif pid == 5:
                r["street"] = "Main Street / North Bridge"
            elif pid == 7:
                r["street"] = "Castle Stair"
            else:
                r["street"] = "Central Plaza"
        if "corners" not in r:
            continue
        if pid == 9:
            r["round"] = 23.0
        c = r["corners"]
        zs = [T.h(*q) for q in c]
        lo, hi = poly_span(c, 3.0) if not r.get("round") else poly_span(circle(r["centre"][0], r["centre"][1], r["round"], 24), 3.0)
        r["ground_centre"] = r3(T.h(*r["centre"]))
        r["ground_corners"] = [r3(z) for z in zs]
        r["ground_min"], r["ground_max"] = r3(lo), r3(hi)
        r["slope"] = r3(hi - lo)
        fr = front_dir(r["yaw"])
        r["front"] = [r3(fr[0]), r3(fr[1])]
        r["door_faces"] = compass(fr)
        r["max_height"] = MAX_H.get(pid, TIER_H[r["tier"]])
        level = None
        if pid in (4, 10):
            r["floor"] = special[pid]["z"]
        elif pid in (5, 7, 6):
            r["floor"] = special[pid]["z"]
        elif r["slope"] > 3.0 or pid in (1, 9):
            m = 3.0
            tp = rect(r["centre"][0], r["centre"][1], r["w"] + 2 * m, r["d"] + 2 * m, r["yaw"]) if not r.get("round") else \
                circle(r["centre"][0], r["centre"][1], r["round"] + 6, 32)
            tlo, thi = poly_span(tp, 3.0)
            level = r3(thi + 0.6)
            r["floor"] = level
            ft = (tp[0][0] + tp[1][0]) / 2, (tp[0][1] + tp[1][1]) / 2
            drop = level - T.h(ft[0] + fr[0] * 3, ft[1] + fr[1] * 3)
            term = {"name": f"Plot {pid} terrace", "poly": [rp(q) for q in tp] if not r.get("round") else None, "z": level,
                    "kind": "plot", "plot": pid, "front": r["front"], "front_drop": r3(drop), "yaw": r["yaw"], "lo": r3(tlo)}
            if r.get("round"):
                term["circle"] = [r["centre"][0], r["centre"][1], r["round"] + 6]
                del term["poly"]
            if drop > 0.8 and not r.get("round"):
                n = max(1, math.ceil(drop / RISE))
                term["steps"] = {"n": n, "rise": r3(drop / n), "tread": 1.6, "w": min(16.0, r["w"] - 6)}
            L["terraces"].append(term)
            r["levelled"] = True
            r["terrace_height"] = r3(level - tlo)
        else:
            r["floor"] = r3(hi + 0.2)
            r["levelled"] = False
        r["roblox"] = [r3(-r["centre"][0]), r3(r["floor"]), r3(r["centre"][1])]
        notes = []
        if r.get("built"):
            notes.append(r["built"])
        if r.get("levelled") and pid not in (4, 10, 5, 7, 6):
            notes.append(f"levelling terrace {r['terrace_height']:.1f} high at its low side, floor at {r['floor']}")
        if r["moved"] > 20:
            notes.append(f"moved {r['moved']:.0f} studs from the masterplan spot to sit on clear ground")
        r["notes"] = "; ".join(notes)
        plots.append(r)
    return plots


def finish(L, gate, baygate, gh):
    fitted = fit_plots(L)
    L["plots"] = finish_plots(L, fitted, gate, gh)
    for p in L["plots"]:
        if p["moved"] > 20 and p["id"] not in (5, 6, 7, 40):
            note(f"plot #{p['id']} {p['name']} moved {p['moved']:.0f} studs")
        if p.get("levelled") and p["id"] not in (4, 10, 5, 6, 7):
            note(f"plot #{p['id']} {p['name']} levelled: ground differs {p['slope']:.1f} under it, terrace {p['terrace_height']:.1f} high")
    # keep-out markings: the colonnade ring and the band along the inside of the wall
    L["keepout"].append({"name": "Plaza colonnade keep-out", "circle": [T.DISC_C[0], T.DISC_C[1], 178.1], "z": r3(T.DISC_Z),
                         "poly": [rp(p) for p in circle(T.DISC_C[0], T.DISC_C[1], 178.1, 96)]})
    # lamp bases along the main ways
    for s in L["streets"]:
        if s["kind"] not in ("main", "road"):
            continue
        pts = s["pts"]
        cum = [0.0]
        for i in range(1, len(pts)):
            cum.append(cum[-1] + dist(pts[i - 1], pts[i]))
        sgn, d = 1, 20.0
        while d < cum[-1] - 10:
            i = min(range(len(pts)), key=lambda j: abs(cum[j] - d))
            t = tangent(pts, i)
            n = left(t)
            off = s["w"] / 2 + 2.2
            p = (pts[i][0] + n[0] * off * sgn, pts[i][1] + n[1] * off * sgn)
            if all(not T.inpoly(p, pl["corners"]) for pl in L["plots"] if "corners" in pl) and ONANY(*p):
                L["lamps"].append([r3(p[0]), r3(p[1]), surface_z(p, 0.0)])
            sgn = -sgn
            d += 36.0
    # dimension sheet
    D = {
        "sea_level_assumed": SEA, "dock_deck": DECK,
        "wall": {"thickness": WALL_T, "walk_above_inside_ground": WALL_H, "walk_clear_width": round(WALL_T - 1.4 - 1.3, 1),
                 "outer_parapet": PARA_OUT, "inner_rail": PARA_IN, "merlon": "3 long, 2.6 gaps, 3 high", "buttress_every": 24,
                 "total_length": round(sum(length(w["pts"]) for w in L["walls"] if w["kind"] != "CURTAIN"), 1)},
        "curtain": {"thickness": 8.0, "walk_above_castle_ground": CURT_H,
                    "total_length": round(sum(length(w["pts"]) for w in L["walls"] if w["kind"] == "CURTAIN"), 1)},
        "towers": [{"id": t["id"], "x": t["x"], "y": t["y"], "roblox": [r3(-t["x"]), t["top"], t["y"]], "shape": t["shape"],
                    "radius_or_half_side": t["r"], "base": t["base"], "ground": t["ground"], "top": t["top"],
                    "height_above_ground": r3(t["top"] - t["ground"]), "big": t["big"]} for t in L["towers"]],
        "gates": [{k: g[k] for k in ("name", "x", "y", "yaw", "floor", "width", "crown", "spring", "depth", "top", "tower_top")} for g in L["gates"]],
        "streets": [{"name": s["name"], "width": s["w"], "length": round(length(s["pts"]), 1), "kerb": s["kerb"]} for s in L["streets"]],
        "stairs": [{"name": w["name"], "width": w["w"], "from": w["a"], "to": w["b"], "length": round(dist(w["a"], w["b"]), 1),
                    "z_from": w["treads"][0][2], "z_to": w["treads"][-1][2], "rise": w["info"].get("rise"),
                    "tread": w["info"].get("tread", w["info"].get("min_tread")), "treads": len(w["treads"])} for w in L["walks"]],
        "bridge": {k: L["bridge"][k] for k in ("x", "y0", "y1", "z", "w", "clear", "pier", "spring")},
        "bridge_far_end": {"blender": [L["bridge"]["x"], L["bridge"]["y1"], L["bridge"]["z"]],
                           "roblox": [r3(-L["bridge"]["x"]), L["bridge"]["z"], L["bridge"]["y1"]], "heading": "Blender -Y, Roblox -Z",
                           "deck_width": L["bridge"]["w"]},
        "docks": [{"name": d_["name"], "kind": d_["kind"], "deck": d_["z"], **({"length": d_["len"], "width": d_["w"]} if d_["kind"] == "pier" else {})} for d_ in L["docks"]],
        "lighthouse": L["lighthouse"],
    }
    L["dims"] = D
    return L


def write(L):
    with open(os.path.join(HERE, "foundation_layout.json"), "w") as f:
        json.dump(L, f)
    keep = ("id", "name", "tier", "centre", "roblox", "yaw", "w", "d", "round", "corners", "ground_centre", "ground_corners",
            "ground_min", "ground_max", "slope", "floor", "levelled", "terrace_height", "front", "door_faces", "max_height", "street",
            "street_gap", "moved", "plan_centre", "notes", "built")
    plots = [{k: p[k] for k in keep if k in p} for p in L["plots"]]
    for p in plots:
        p["yaw_deg"] = round(math.degrees(p["yaw"]), 1)
    with open(os.path.join(HERE, "plots.json"), "w") as f:
        json.dump({"about": "City of Aster plots, fitted to the real island by art/plan/layout.py. Blender x, y; Roblox position = (-x, floor, y); "
                            "yaw turns the plot about the vertical, same number in Blender and Roblox; each building's front door faces its local -Y "
                            "(Blender) / -Z (Roblox) before the yaw. w is the front width, d the depth. floor is the height its ground floor sits at.",
                   "plots": plots, "foundation": L["dims"], "notes": NOTES}, f, indent=1)
    luau(plots, L["dims"])


def lua_val(v, ind="\t"):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return f"{v:g}" if isinstance(v, int) else f"{round(v, 3):g}"
    if isinstance(v, str):
        return '"' + v.replace('"', "'") + '"'
    if isinstance(v, list):
        if len(v) in (2, 3) and all(isinstance(x, (int, float)) for x in v):
            return "{ " + ", ".join(lua_val(x) for x in v) + " }"
        return "{\n" + "".join(ind + "\t" + lua_val(x, ind + "\t") + ",\n" for x in v) + ind + "}"
    if isinstance(v, dict):
        return "{\n" + "".join(f"{ind}\t{k} = {lua_val(x, ind + chr(9))},\n" for k, x in v.items()) + ind + "}"
    return "nil"


def luau(plots, dims):
    lines = ["--!strict", "-- generated by art/plan/layout.py: the City of Aster plots and foundation sizes, fitted to the island.",
             "-- Positions are Roblox studs (Blender x, y become Roblox -x, z). yaw is in radians about +Y; a building's door faces its local -Z",
             "-- before the yaw. w is the front width, d the depth, floor the height its ground floor sits at. Do not edit by hand.", "",
             "export type Plot = {", "\tid: number,", "\tname: string,", "\ttier: number,", "\tposition: Vector3,", "\tyaw: number,",
             "\tsize: Vector2,", "\tround: number?,", "\tblenderCentre: Vector2,", "\tgroundCentre: number,", "\tgroundCorners: { number },", "\tgroundMin: number,", "\tgroundMax: number,",
             "\tlevelled: boolean,", "\tdoorFaces: string,", "\tmaxHeight: number,", "\tstreet: string,", "\tnotes: string,", "}", "",
             "local CityPlots = {}", "", "CityPlots.plots = {"]
    for p in plots:
        rb = p["roblox"]
        lines.append("\t{")
        lines.append(f"\t\tid = {p['id']},")
        lines.append(f"\t\tname = {lua_val(p['name'])},")
        lines.append(f"\t\ttier = {p['tier']},")
        lines.append(f"\t\tposition = Vector3.new({rb[0]:g}, {rb[1]:g}, {rb[2]:g}),")
        lines.append(f"\t\tyaw = {p['yaw']:g},")
        lines.append(f"\t\tsize = Vector2.new({p['w']:g}, {p['d']:g}),")
        if p.get("round"):
            lines.append(f"\t\tround = {p['round']:g},")
        lines.append(f"\t\tblenderCentre = Vector2.new({p['centre'][0]:g}, {p['centre'][1]:g}),")
        lines.append(f"\t\tgroundCentre = {p.get('ground_centre', p['floor']):g},")
        lines.append("\t\tgroundCorners = { " + ", ".join(f"{z:g}" for z in p["ground_corners"]) + " },")
        lines.append(f"\t\tgroundMin = {p['ground_min']:g},")
        lines.append(f"\t\tgroundMax = {p['ground_max']:g},")
        lines.append(f"\t\tlevelled = {lua_val(bool(p.get('levelled')))},")
        lines.append(f"\t\tdoorFaces = {lua_val(p['door_faces'])},")
        lines.append(f"\t\tmaxHeight = {p['max_height']:g},")
        lines.append(f"\t\tstreet = {lua_val(p['street'])},")
        lines.append(f"\t\tnotes = {lua_val(p.get('notes', ''))},")
        lines.append("\t},")
    lines.append("} :: { Plot }")
    lines.append("")
    lines.append("-- fixed sizes of the walls, towers, gates, streets, stairs, bridge and docks (Blender coordinates unless marked roblox)")
    lines.append("CityPlots.foundation = " + lua_val(dims, "") + " :: any")
    lines.append("")
    lines.append("return CityPlots")
    path = os.path.join(HERE, "..", "..", "src", "shared", "Data", "CityPlots.luau")
    with open(path, "w", newline="\n") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    LAY, _g, _b, _gh = build()
    city(LAY, _g, _b, _gh)
    finish(LAY, _g, _b, _gh)
    write(LAY)
    print("plots", len(LAY["plots"]), "walks", len(LAY["walks"]), "streets", len(LAY["streets"]), "areas", len(LAY["areas"]),
          "terraces", len(LAY["terraces"]))
