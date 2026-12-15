"""The baked island surface (bake_terrain.py) as plain Python: works in Blender and in WSL python3, no numpy.
h(x, y) top surface height, kind(x, y) 0 sea 1 pad 2 land 3 rock 4 core, plus pad outlines and point-in-pad tests."""
import array
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
META = json.load(open(os.path.join(HERE, "terrain_meta.json")))
X0, Y0, STEP, NX, NY = META["x0"], META["y0"], META["step"], META["nx"], META["ny"]
_H = array.array("f")
_H.frombytes(open(os.path.join(HERE, "terrain_h.bin"), "rb").read())
_C = array.array("B")
_C.frombytes(open(os.path.join(HERE, "terrain_c.bin"), "rb").read())
OUT = META["outlines"]
FLAT = META["flat"]
DISC_C = (-300.0, -25.0)
DISC_Z, DISC_IN_Z = META["disc_z"], META["disc_in_z"]
SEA = -200.0


def _cell(x, y):
    fx, fy = (x - X0) / STEP, (y - Y0) / STEP
    i, j = int(math.floor(fx)), int(math.floor(fy))
    return i, j, fx - i, fy - j


def _at(i, j):
    if 0 <= i < NX and 0 <= j < NY:
        return _H[j * NX + i]
    return SEA


def h(x, y):
    """Bilinear top-surface height; -200 over open sea."""
    i, j, u, v = _cell(x, y)
    a, b, c, d = _at(i, j), _at(i + 1, j), _at(i, j + 1), _at(i + 1, j + 1)
    if min(a, b, c, d) <= SEA + 1:
        return _at(i + round(u), j + round(v))
    return a * (1 - u) * (1 - v) + b * u * (1 - v) + c * (1 - u) * v + d * u * v


def kind(x, y):
    i, j, u, v = _cell(x, y)
    i, j = i + round(u), j + round(v)
    if 0 <= i < NX and 0 <= j < NY:
        return _C[j * NX + i]
    return 0


def span(pts, step=2.0):
    """min, max of the surface over a polygon (sampled every step studs, edges included)."""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    lo, hi, kinds = 1e9, -1e9, set()
    x = min(xs)
    while x <= max(xs) + 1e-6:
        y = min(ys)
        while y <= max(ys) + 1e-6:
            if inpoly((x, y), pts):
                z = h(x, y)
                lo, hi = min(lo, z), max(hi, z)
                kinds.add(kind(x, y))
            y += step
        x += step
    for k in range(len(pts)):
        a, b = pts[k], pts[(k + 1) % len(pts)]
        n = max(1, int(math.dist(a, b) / step))
        for s in range(n):
            px, py = a[0] + (b[0] - a[0]) * s / n, a[1] + (b[1] - a[1]) * s / n
            z = h(px, py)
            lo, hi = min(lo, z), max(hi, z)
            kinds.add(kind(px, py))
    return lo, hi, kinds


def inpoly(p, poly):
    x, y = p
    hit = False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[i - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            hit = not hit
    return hit


def pad_of(x, y):
    """Which raised pad a point is on (flat top or lip), or 'LAND' / 'SEA'."""
    for k in ("HARB", "DISC_IN", "DISC", "WEST", "MAIN"):
        if inpoly((x, y), OUT[k]):
            return k
    if inpoly((x, y), OUT["RIM"]):
        return "LAND"
    return "SEA"


def on_flat(x, y, margin=0.0):
    """True when a point is on the flat top of WEST, MAIN or HARB (not on the rolled lip), at least margin inside."""
    for k in ("HARB", "WEST", "MAIN"):
        if inpoly((x, y), FLAT[k]):
            if margin <= 0:
                return k
            if dist_poly((x, y), FLAT[k]) >= margin:
                return k
    return None


def dist_poly(p, poly):
    best = 1e9
    for k in range(len(poly)):
        a, b = poly[k], poly[(k + 1) % len(poly)]
        best = min(best, dist_seg(p, a, b))
    return best


def dist_seg(p, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]
    L = ax * ax + ay * ay
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / L))
    return math.hypot(p[0] - a[0] - ax * t, p[1] - a[1] - ay * t)
