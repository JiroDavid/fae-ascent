"""Night 31 great weapons: heavy greatsword, light greatsword and scythe in wood, iron and fae. Longer and bigger than
the ones in art/held_weapons.py, built with its helpers, palette, bake and export (kit space: hand at the origin, the
weapon along +z, edges along x, flats facing y; Roblox gets (kit y, kit x, -kit z)).

    python3 art/weapons/night_great.py          model, check, bake, FBX, meta.json into art/weapons/out/night_great/
    python3 art/weapons/night_great_warden.py   the warden three
    python3 art/weapons/night_great_look.py     review renders and art/weapons/night_great.json
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ART, "mobs"))
if __name__ == "__main__" and "--" not in sys.argv:
    import build
    build.blender(os.path.abspath(__file__), sys.argv[1:], keep=("CHECK", "BAD", "COPLANAR", "PIECES", "BAKE", "FBX", "!!"))
    sys.exit()

from mathutils import Vector  # noqa: E402

OUT = os.path.join(HERE, "out", "night_great")
# held_weapons.py as a library: run its definitions, not its build
H = {"__file__": os.path.join(ART, "held_weapons.py"), "__name__": "held_weapons_lib"}
sys.path.insert(0, ART)
exec(compile(open(os.path.join(ART, "held_weapons.py")).read(), "held_weapons.py", "exec"), H)
H["OUT"], H["COLL"] = OUT, "faeascent_night_great"
Piece, V, T, rotx, roty, bez, MATS = (H[k] for k in ("Piece", "V", "T", "rotx", "roty", "bez", "MATS"))
collar, pommel = H["collar"], H["pommel"]
TYPES = ("greatsword", "light_greatsword", "scythe")


def grip(p, tier, z0, z1, r, turns=6, squash=1.0):
    """a flat leather or cord wrap lying close on the core: the kit's round cord reads as a screw on a grip this thick"""
    m = MATS[tier]
    p.lathe(m["core"], [(r * 0.92, z0), (r, z0 + 0.02), (r, z1 - 0.02), (r * 0.92, z1)], 12, squash=squash)
    turns = turns + 2
    half_w, thick = (z1 - z0) / turns * 0.27, 0.024
    for way in ((1, -1) if tier == "iron" else (1,)):
        rr = r + thick * (0.15 if way > 0 else 0.62)
        pts = []
        for i in range(turns * 14 + 1):
            u = i / (turns * 14)
            a = u * turns * math.tau * way
            pts.append((math.cos(a) * rr * squash, math.sin(a) * rr, z0 + 0.05 + (z1 - z0 - 0.1) * u))
        p.tube(m["wrap"], pts, [thick] * len(pts), 4, True, half_w / thick, up=(0, 0, 1))


def slab(p, m, rows, fuller=None, single=False, tip=None, path=None):
    """A blade with its own outline on each side. rows: (z, x of the -x side, x of the +x side, half thickness);
    fuller(z) -> (half width, depth) or None; single: the -x side is a thick spine; path(row) -> (origin, side)."""
    rings = []
    for z, a, b, t in rows:
        mid, w = (a + b) / 2, (b - a) / 2
        fw, fd = (fuller(z) if fuller else None) or (w * 0.18, 0.0)
        fw, fd = min(fw, w * 0.55), min(fd, t * 0.7)
        bv = min(w * 0.34, 0.17)
        sec = [(b, 0), (b - bv, t * 0.82), (mid + fw, t), (mid + fw * 0.55, t - fd * 0.8), (mid, t - fd),
               (mid - fw * 0.55, t - fd * 0.8), (mid - fw, t)]
        if single:
            sec += [(a + 0.05, t * 1.08), (a, t * 0.6), (a, -t * 0.6), (a + 0.05, -t * 1.08)]
        else:
            sec += [(a + bv, t * 0.82), (a, 0), (a + bv, -t * 0.82)]
        sec += [(mid - fw, -t), (mid - fw * 0.55, -(t - fd * 0.8)), (mid, -(t - fd)), (mid + fw * 0.55, -(t - fd * 0.8)),
                (mid + fw, -t), (b - bv, -t * 0.82)]
        rings.append([V(x, y, z) for x, y in sec])
    if path:
        rings = [[path[i][0] + path[i][1] * v.x + V(0, v.y, 0) for v in r] for i, r in enumerate(rings)]
    n = len(rings[0])

    def mat(k):
        if single:
            if k in (0, 16):
                return m["edge"]
            if 2 <= k <= 5 or 11 <= k <= 14:
                return m["ful"]
            return m["flat"]
        if k in (0, 7, 8, 15):
            return m["edge"]
        if 2 <= k <= 5 or 10 <= k <= 13:
            return m["ful"]
        return m["flat"]
    if tip is not None:
        rings.append([V(*tip)] * n)
    p.rings(None, rings, True, tip is None, mats=mat)


def proud(rows, z):
    """half thickness of the slab at z"""
    for a, b in zip(rows, rows[1:]):
        if a[0] <= z <= b[0]:
            return a[3] + (b[3] - a[3]) * (z - a[0]) / max(b[0] - a[0], 1e-6)
    return rows[-1][3]


def quillon(p, mat, pts, r0, r1, n=10):
    p.guard_arm(mat, bez(pts[0], pts[1], pts[2], n), r0, r1, 8)


def knob(p, mat, at, r):
    p.lathe(mat, [(0.0, -r), (r * 0.85, -r * 0.5), (r * 0.85, r * 0.5), (0.0, r)], 8, T(*at))


def peg(p, mat, x, z, t, r=0.055):
    """a peg or rivet through a blade of half thickness t"""
    h = t + 0.045
    p.lathe(mat, [(0.0, -h), (r, -h + 0.02), (r, h - 0.02), (0.0, h)], 6, T(x, 0, z) @ rotx(math.pi / 2))


def ring_pommel(p, mat, z, R=0.2, r=0.078):
    p.torus(mat, R, r, 20, 8, T(0, 0, z) @ rotx(math.pi / 2))


# ============================================================================== heavy greatsword (two hands)

def greatsword(tier):
    p = Piece(f"HW_greatsword_{tier}")
    m = MATS[tier]
    ric = [(0.7, -0.27, 0.27, 0.13), (1.99, -0.27, 0.27, 0.125)]
    if tier == "wood":
        rows = ric + [(2.2, -0.6, 0.6, 0.15), (3.3, -0.62, 0.62, 0.145), (3.42, -0.62, 0.52, 0.145), (3.56, -0.62, 0.62, 0.145),
                      (5.2, -0.68, 0.68, 0.13), (5.32, -0.56, 0.68, 0.13), (5.46, -0.68, 0.68, 0.128), (6.65, -0.72, 0.72, 0.115),
                      (6.95, -0.62, 0.62, 0.105), (7.1, -0.4, 0.4, 0.085)]
        slab(p, m, rows, fuller=lambda z: (0.11, 0.045) if 2.3 < z < 6.5 else None)
        for z in (2.36, 2.62):
            p.box("cloth_leather", (1.3, 0.34, 0.13), (0, 0, z), bevel=0.025)
        for z in (4.35, 6.2):
            h = 1.3 if z < 5 else 1.45
            p.box("metal_iron", (h, 0.33, 0.19), (0, 0, z), bevel=0.025)
            for x in (-0.42, 0.0, 0.42):
                peg(p, "metal_forged", x, z, 0.165)
    elif tier == "iron":
        rows = ric + [(2.2, -0.62, 0.62, 0.135), (2.45, -0.57, 0.57, 0.132), (4.2, -0.63, 0.63, 0.115), (5.3, -0.69, 0.69, 0.1),
                      (5.44, -0.7, 0.7, 0.098), (5.52, -0.7, 0.34, 0.097), (5.74, -0.7, 0.25, 0.094), (5.98, -0.7, 0.36, 0.09),
                      (6.06, -0.7, 0.76, 0.088), (6.35, -0.67, 0.7, 0.08), (6.75, -0.5, 0.36, 0.065)]
        slab(p, m, rows, fuller=lambda z: (0.2, 0.045) if 2.35 < z < 5.3 else None, tip=(-0.22, 0, 7.1))
        for z in (2.62, 3.3, 3.98, 4.66):
            peg(p, "metal_iron", 0.0, z, proud(rows, z) - 0.035, 0.075)
        p.box(m["fit"], (0.66, 0.34, 0.16), (0, 0, 2.02), bevel=0.04)
    else:
        rows = ric + [(2.2, -0.55, 0.55, 0.135), (2.7, -0.45, 0.45, 0.132), (3.6, -0.52, 0.52, 0.125), (4.7, -0.68, 0.68, 0.11),
                      (5.35, -0.73, 0.72, 0.1), (5.5, -0.72, 0.68, 0.098), (5.62, -0.71, 0.42, 0.096), (5.84, -0.67, 0.33, 0.092),
                      (6.04, -0.63, 0.42, 0.088), (6.18, -0.6, 0.82, 0.084), (6.45, -0.5, 0.58, 0.078), (6.8, -0.27, 0.29, 0.062)]
        slab(p, m, rows, fuller=lambda z: (0.13, 0.05) if 2.35 < z < 5.3 else None, tip=(0, 0, 7.1))
        z, k = 2.55, 0
        while z < 5.15:
            tt = proud(rows, z) - 0.035 + 0.006
            for s in (-1, 1):
                if k % 2 == 0:
                    p.star("metal_gold", 0.13, 0.045, 4, 0.02, 0.01, T(0, s * tt, z))
                else:
                    p.box("metal_gold", (0.055, 0.02, 0.24), (0, s * tt, z), bevel=0.006)
            z += 0.42
            k += 1
        p.box(m["fit"], (0.68, 0.34, 0.14), (0, 0, 2.02), bevel=0.05)
    # the second hold: a wrapped ricasso, then lugs that catch a blade above the upper hand
    grip(p, tier, 1.02, 1.74, 0.175, 3, squash=1.72)
    for z in (1.0, 1.76):
        p.box(m["fit"], (0.66, 0.38, 0.09), (0, 0, z), bevel=0.025)
    for s in (1, -1):
        if tier == "wood":
            quillon(p, m["fit"], [(0.22 * s, 0, 1.98), (0.55 * s, 0, 2.0), (0.82 * s, 0, 2.06)], 0.11, 0.085)
        else:
            quillon(p, m["fit"], [(0.22 * s, 0, 1.9), (0.68 * s, 0, 1.94), (0.8 * s, 0, 2.38)], 0.11, 0.035)
    # the guard
    if tier == "wood":
        p.box(m["fit"], (2.1, 0.34, 0.27), (0, 0, 0.67), bevel=0.07, seg=2)
        for s in (1, -1):
            p.box("cloth_leather", (0.13, 0.37, 0.3), (0.5 * s, 0, 0.67), bevel=0.02)
            peg(p, m["trim"], 0.82 * s, 0.67, 0.17, 0.06)
    elif tier == "iron":
        p.box(m["fit"], (0.66, 0.34, 0.3), (0, 0, 0.67), bevel=0.07, seg=2)
        for s in (1, -1):
            quillon(p, m["fit"], [(0.26 * s, 0, 0.67), (0.9 * s, 0, 0.62), (1.22 * s, 0, 0.98)], 0.135, 0.095)
            knob(p, m["fit"], (1.23 * s, 0, 1.0), 0.14)
    else:
        p.box(m["fit"], (0.66, 0.36, 0.3), (0, 0, 0.67), bevel=0.08, seg=2)
        for s in (1, -1):
            quillon(p, m["fit"], [(0.26 * s, 0, 0.67), (0.98 * s, 0, 0.45), (1.18 * s, 0, 1.3)], 0.14, 0.05, 14)
            quillon(p, m["trim"], [(0.3 * s, 0, 0.6), (0.62 * s, 0, 0.26), (0.9 * s, 0, 0.6)], 0.07, 0.035)
            p.star(m["fit"], 0.2, 0.075, 4, 0.09, 0.04, T(1.19 * s, 0, 1.42))
        for s, a in ((-1, math.pi / 2), (1, -math.pi / 2)):
            p.star(m["trim"], 0.33, 0.11, 4, 0.05, 0.03, T(0, s * 0.19, 0.67))
            p.gem("paint_gem", 0.11, 0.09, 8, T(0, s * 0.23, 0.67) @ rotx(a))
    grip(p, tier, -1.34, 0.52, 0.17, 7)
    for z in (0.53, -0.4, -1.34):
        collar(p, m["fit"], z, 0.2)
    if tier == "wood":
        pommel(p, tier, -1.37, 0.2)
    elif tier == "iron":
        ring_pommel(p, m["fit"], -1.54)
    else:
        pommel(p, tier, -1.36, 0.108)
    return p


# ============================================================================== light greatsword (one hand)

def strip(p, m, rows, outer):
    """one side of a slotted blade: rows (z, x low, x high, t); outer: +1 when the +x side is the cutting edge"""
    rings = []
    for z, a, b, t in rows:
        bv = min((b - a) * 0.45, 0.13)
        if outer > 0:
            sec = [(b, 0), (b - bv, t), (a, t), (a, -t), (b - bv, -t)]
        else:
            sec = [(a, 0), (a + bv, -t), (b, -t), (b, t), (a + bv, t)]
        rings.append([V(x, y, z) for x, y in sec])
    p.rings(None, rings, True, True, mats=lambda k: (m["edge"] if (k in (0, 4) if outer > 0 else k in (0, 4)) else m["flat"]))


def at_z(rows, z):
    for a, b in zip(rows, rows[1:]):
        if a[0] <= z <= b[0]:
            u = (z - a[0]) / max(b[0] - a[0], 1e-6)
            return tuple(x + (y - x) * u for x, y in zip(a, b))
    return rows[-1]


def slotted(p, m, rows, s0, s1, half, tip, cx=lambda z: 0.0):
    """a single-edged blade with an open slot s0..s1: whole below, two bars round the slot, whole above"""
    low = [r for r in rows if r[0] < s0] + [at_z(rows, s0)]
    high = [at_z(rows, s1)] + [r for r in rows if r[0] > s1]
    mid = [at_z(rows, s0 - 0.04)] + [r for r in rows if s0 < r[0] < s1] + [at_z(rows, s1 + 0.04)]
    slab(p, m, low, single=True)
    slab(p, m, high, single=True, tip=tip)
    strip(p, m, [(z, a, cx(z) - half, t * 0.95) for z, a, _, t in mid], -1)
    strip(p, m, [(z, cx(z) + half, b, t * 0.95) for z, _, b, t in mid], 1)


def light_greatsword(tier):
    p = Piece(f"HW_light_greatsword_{tier}")
    m = MATS[tier]
    if tier == "wood":
        rows = [(0.66, -0.2, 0.2, 0.1), (1.0, -0.21, 0.21, 0.105), (2.4, -0.23, 0.26, 0.1), (3.7, -0.25, 0.33, 0.095),
                (4.7, -0.27, 0.46, 0.09), (5.4, -0.27, 0.49, 0.085), (5.9, -0.25, 0.36, 0.075), (6.15, -0.2, 0.12, 0.06)]
        slab(p, m, rows, fuller=lambda z: (0.07, 0.035) if 1.3 < z < 4.6 else None, single=True)
        for z, w in ((1.1, 0.52), (1.34, 0.54)):
            p.box("cloth_leather", (w, 0.25, 0.1), (0.01, 0, z), bevel=0.02)
        p.box("metal_iron", (0.83, 0.23, 0.14), (0.09, 0, 4.9), bevel=0.02)
        for x in (-0.1, 0.28):
            peg(p, "metal_forged", x, 4.9, 0.115, 0.045)
    elif tier == "iron":
        rows = [(0.66, -0.25, 0.25, 0.085), (1.05, -0.23, 0.23, 0.085), (1.4, -0.25, 0.29, 0.08), (2.6, -0.26, 0.3, 0.075),
                (3.8, -0.27, 0.37, 0.068), (4.55, -0.28, 0.49, 0.062), (4.8, -0.28, 0.52, 0.06), (4.9, -0.45, 0.53, 0.058),
                (5.04, -0.24, 0.54, 0.056), (5.45, -0.24, 0.5, 0.05), (5.85, -0.24, 0.27, 0.042)]
        slotted(p, m, rows, 1.65, 3.55, 0.085, (-0.27, 0, 6.2))
        for z in (1.62, 3.58):
            p.box(m["fit"], (0.3, 0.19, 0.1), (0, 0, z), bevel=0.02)
    else:
        cx = lambda z: -0.3 * max(0.0, (z - 2.6) / 3.6) ** 2
        base = [(0.66, -0.25, 0.25, 0.09), (1.05, -0.22, 0.22, 0.088), (1.4, -0.24, 0.27, 0.082), (2.2, -0.24, 0.28, 0.078),
                (2.9, -0.25, 0.29, 0.074), (3.6, -0.26, 0.34, 0.07), (4.2, -0.27, 0.41, 0.066), (4.8, -0.3, 0.52, 0.06),
                (5.15, -0.31, 0.55, 0.056), (5.5, -0.27, 0.45, 0.05), (5.9, -0.18, 0.22, 0.042)]
        rows = [(z, a + cx(z), b + cx(z), t) for z, a, b, t in base]
        slotted(p, m, rows, 1.55, 4.15, 0.09, (cx(6.2) - 0.06, 0, 6.2), cx)
        # gilt rims round the slot and a star above it
        for x in (-0.165, 0.165):
            for y in (-1, 1):
                zz = [1.6 + 2.5 * i / 8 for i in range(9)]
                p.tube("metal_gold", [(cx(z) + x, y * (at_z(rows, z)[3] * 0.95 + 0.004), z) for z in zz],
                       [0.012] + [0.026] * 7 + [0.012], 6)
        for s in (-1, 1):
            p.star("metal_gold", 0.19, 0.06, 4, 0.02, 0.012, T(cx(4.55), s * 0.072, 4.55))
    # guard: one side swept up beside the edge, the back short and turned down
    if tier == "wood":
        p.box(m["fit"], (1.25, 0.28, 0.2), (0.08, 0, 0.62), bevel=0.05, seg=2)
        for x in (-0.3, 0.45):
            p.box("cloth_leather", (0.1, 0.31, 0.23), (x, 0, 0.62), bevel=0.015)
    else:
        fae = tier == "fae"
        p.box(m["fit"], (0.56, 0.28, 0.22), (0, 0, 0.62), bevel=0.06, seg=2)
        quillon(p, m["fit"], [(0.22, 0, 0.62), (0.76, 0, 0.56), (0.78 if fae else 0.72, 0, 1.36 if fae else 1.14)], 0.1, 0.035, 14)
        quillon(p, m["fit"], [(-0.22, 0, 0.62), (-0.55, 0, 0.66), (-0.62, 0, 0.3)], 0.095, 0.045)
        knob(p, m["fit"], (-0.625, 0, 0.27), 0.085)
        if fae:
            p.star(m["fit"], 0.13, 0.05, 4, 0.07, 0.03, T(0.785, 0, 1.46))
            for s, a in ((-1, math.pi / 2), (1, -math.pi / 2)):
                p.star(m["trim"], 0.24, 0.08, 4, 0.04, 0.02, T(0, s * 0.15, 0.62))
                p.gem("paint_gem", 0.08, 0.065, 8, T(0, s * 0.18, 0.62) @ rotx(a))
    grip(p, tier, -0.72, 0.5, 0.135, 7)
    collar(p, m["fit"], 0.5, 0.155)
    collar(p, m["fit"], -0.72, 0.155)
    pommel(p, tier, -0.75, 0.115)
    return p


# ============================================================================== scythe (two hands)

def snath(z):
    """the haft bows toward the back of the blade above the upper hand"""
    return 0.3 * math.sin(math.pi * max(0.0, min(1.0, (z - 0.9) / 4.3))) ** 1.5


def crescent(u, reach, lift=5.28, drop=1.75):
    a = u * 1.2
    return V(-(0.12 + reach * math.sin(a) / math.sin(1.2)), 0, lift + 0.42 * math.sin(u * math.pi) - drop * u ** 2.1)


def sweep_blade(p, m, reach, wmax, t0, teeth=(), n=36, lift=5.28, drop=1.75, fuller=True):
    """the crescent: rows along the curve, the edge underneath, a thick back"""
    us = sorted(set([i / n for i in range(n)] + [u for u, _ in teeth] + [u - 0.03 for u, _ in teeth]))
    rows, path = [], []
    for u in us:
        P = crescent(u, reach, lift, drop)
        d = (crescent(u + 0.005, reach, lift, drop) - crescent(max(u - 0.005, 0), reach, lift, drop)).normalized()
        S = V(d.z, 0, -d.x)
        if S.z > 0:
            S = -S
        w = wmax * (1 - u ** 1.7) + 0.02
        back = -w * 0.45 - sum(h for at, h in teeth if abs(u - at) < 1e-6)
        rows.append((0.0, back, w * 0.62 + 0.02, t0 * (1 - 0.6 * u)))
        path.append((P, S))
    slab(p, m, rows, fuller=(lambda z: (0.07, t0 * 0.45)) if fuller else None, single=True, path=path)
    return path


def scythe(tier):
    p = Piece(f"HW_scythe_{tier}")
    m = MATS[tier]
    shaft = "wood_oak" if tier == "wood" else m["shaft"]
    zs = [-2.2 + 7.5 * i / 30 for i in range(31)]
    p.tube(shaft, [(snath(z), 0, z) for z in zs], [0.15] + [0.163] * 29 + [0.155], 10)
    # two holds, one for each fist, a ring between them
    grip(p, tier, -1.55, -0.62, 0.172, 5)
    grip(p, tier, -0.5, 0.56, 0.172, 6)
    for z in (-1.57, -0.56, 0.58):
        collar(p, m["fit"], z, 0.2, 0.06)
    for z in (1.9, 3.95):
        p.lathe(m["fit"], [(0.155, -0.09), (0.195, -0.05), (0.195, 0.05), (0.155, 0.09)], 10, T(snath(z), 0, z))
    # the butt: a spike that plants in the floor
    p.lathe(m["fit"] if tier != "wood" else "metal_iron",
            [(0.0, -2.5), (0.075, -2.36), (0.2, -2.18), (0.21, -2.06), (0.16, -1.98)], 8)
    # the head socket
    big = 1.0 if tier != "wood" else 0.94
    p.lathe(m["fit"], [(0.16, 4.72), (0.24, 4.84), (0.21, 5.0), (0.25 * big, 5.12), (0.27 * big, 5.5), (0.2, 5.62), (0.1, 5.7)], 10,
            T(snath(5.2), 0, 0))
    if tier == "wood":
        path = sweep_blade(p, m, 3.9, 0.98, 0.11, fuller=True)
        p.box("cloth_leather", (0.3, 0.36, 0.9), (-0.42, 0, 5.34), bevel=0.04)
        p.box("cloth_leather", (0.13, 0.32, 0.86), (-1.05, 0, 5.4), bevel=0.02)
        # a counterweight block behind
        p.box("wood_dark", (0.72, 0.42, 0.55), (0.5, 0, 5.32), bevel=0.08, seg=2)
        p.box("metal_iron", (0.14, 0.47, 0.6), (0.72, 0, 5.32), bevel=0.02)
        for x, z in ((0.46, 5.32), (-0.42, 5.52), (-0.42, 5.16)):
            peg(p, "metal_forged", x, z, 0.215, 0.06)
    elif tier == "iron":
        path = sweep_blade(p, m, 4.2, 0.98, 0.085, teeth=((0.17, 0.36), (0.31, 0.29), (0.44, 0.21)))
        # the beak behind, forged square
        p.box(m["fit"], (0.42, 0.4, 0.5), (0.3, 0, 5.3), bevel=0.06)
        slab(p, m, [(0, -0.22, 0.2, 0.11), (0, -0.14, 0.14, 0.08), (0, -0.07, 0.07, 0.05)],
             path=[(V(0.45, 0, 5.3), V(0, 0, 1)), (V(0.9, 0, 5.22), V(0.14, 0, 1)), (V(1.28, 0, 5.02), V(0.5, 0, 0.87))])
        p.crystal(m["fit"], 0.14, 0.05, 0.55, 4, T(snath(5.2), 0, 5.68))
        for u in (0.07, 0.2):
            P = crescent(u, 4.2)
            peg(p, "metal_iron", P.x, P.z + 0.04, 0.085 * (1 - 0.6 * u) - 0.02, 0.065)
    else:
        path = sweep_blade(p, m, 4.3, 0.98, 0.085, teeth=((0.2, 0.42),), drop=1.85)
        # a gilt vine along the back of the blade and a small upper crescent behind the head
        for s in (-1, 1):
            p.tube("metal_gold", [P + S * -(0.22 * (1 - i / 30)) + V(0, s * 0.085 * (1 - 0.5 * i / 30), 0)
                                  for i, (P, S) in enumerate(path[1:26], 1)], [0.036] * 25, 6)
        slab(p, m, [(0, -0.2, 0.24, 0.075), (0, -0.13, 0.17, 0.055), (0, -0.07, 0.09, 0.035)], single=True,
             path=[(V(0.35, 0, 5.34), V(0, 0, -1)), (V(0.92, 0, 5.48), V(0.25, 0, -0.97)), (V(1.32, 0, 5.8), V(0.7, 0, -0.7))],
             tip=(1.5, 0, 6.12))
        p.box(m["fit"], (0.36, 0.34, 0.34), (0.27, 0, 5.34), bevel=0.08)
        p.torus(m["fit"], 0.4, 0.055, 24, 7, T(snath(5.2), 0, 4.72) @ rotx(math.pi / 2), arc=(math.pi * 1.08, math.pi * 1.92))
        for x in (-1, 1):
            p.star(m["fit"], 0.11, 0.04, 4, 0.06, 0.03, T(snath(5.2) + x * 0.39, 0, 4.62))
        for s, a in ((-1, math.pi / 2), (1, -math.pi / 2)):
            p.star(m["trim"], 0.27, 0.095, 4, 0.05, 0.03, T(snath(5.2), s * 0.275, 5.32))
            p.gem("Glow", 0.085, 0.07, 6, T(snath(5.2), s * 0.31, 5.32) @ rotx(a))
        p.crystal(m["fit"], 0.1, 0.05, 0.36, 6, T(snath(5.2), 0, 5.68))
    return p


BUILD = dict(greatsword=greatsword, light_greatsword=light_greatsword, scythe=scythe)


def pieces():
    return [BUILD[t](tier) for tier in H["TIERS"] for t in TYPES]


H["build"] = pieces


def main():
    import bpy
    import kit_check
    bpy.ops.wm.read_factory_settings(use_empty=True)
    os.makedirs(OUT, exist_ok=True)
    _, made = H["run"]()
    print("PIECES", len(made))
    bad = 0
    for name, objs in made.items():
        fl = kit_check.floating(objs, grounded=False)
        for ob in objs:
            rep = kit_check.report(ob, grounded=False, alone=False)
            if rep["coplanar_pairs"]:
                print("COPLANAR", ob.name, [(d.get("at") or d) for d in rep["coplanar_top"][:4]])
            print("CHECK", ob.name, {k: rep[k] for k in ("tris", "inside_out", "coplanar_pairs", "zero_area_faces")},
                  "floating_ok" if fl.get("ok") else ("FLOAT", [(f["object"], f["bbox"]) for f in fl["floating_top"][:3]]))
            bad += (rep["inside_out"] > 0) + (not fl.get("ok"))
    print("BAD", bad)
    M = H["meta"](made)
    for name, objs in made.items():
        for ob in objs:
            lo, hi = H["bounds"](ob)
            mean = sum((v.co for v in ob.data.vertices), Vector()) / len(ob.data.vertices) - (lo + hi) / 2
            M[ob.name]["mean"] = [round(x, 4) for x in H["roblox"](mean)]
    if "--check" not in sys.argv:
        for k, v in H["bake_all"](made, 1024).items():
            M[k].update(v)
            print("BAKE", k, v)
        path, size = H["export"](made)
        os.replace(path, os.path.join(OUT, "NightGreat.fbx"))
        print("FBX", size)
        with open(os.path.join(OUT, "meta.json"), "w", newline="\n") as f:
            json.dump(M, f, indent=1)


if __name__ == "__main__":
    main()
