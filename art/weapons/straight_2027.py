"""The straight-handled scythe and umbrella of 2027-01-01, wood / iron / fae / warden: the meshes and their maps. The
outlines are in straight_2027_lines.py, the painted canopies and blades in straight_2027_paint.py (run that one first).
The meshes of night 31 are not touched.

    python3 art/weapons/straight_2027.py std [--fast] [--export]       wood, iron, fae: one colour map a mesh, glow apart
    python3 art/weapons/straight_2027.py warden [--fast] [--export]    the boss set, one PBR atlas
    python3 art/weapons/straight_2027.py json                          straight_2027.json and ROWS.md from the metas
--fast: small maps. Writes art/out/straight_weapons/. Nothing is uploaded. Pictures: art/weapons/straight_2027_look.py.

Kit space: the hand at the origin, the weapon along +z, the scythe blade towards -x. Roblox gets (kit y, kit x, -kit z).
"""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
OUT = os.path.join(ART, "out", "straight_weapons")
WORK = os.path.join(OUT, "work")
sys.path[:0] = [os.path.join(ART, "mobs"), ART, HERE]
sys.dont_write_bytecode = True

import straight_2027_lines as L  # noqa: E402
from straight_2027_lines import APEX, DROP, RIBS, TAU, cloth_radius, lerp  # noqa: E402

SUFFIX = "_s01"
TIERS = ("wood", "iron", "fae")
RANK = dict(wood=0, iron=1, fae=2, warden=3)
PARTS = ("scythe", "umbrella", "umbrella_open")

# what each role of the geometry is made of: the colours of art/held_weapons.py
ROLES = {
    "wood": dict(shaft="wood_oak", core="cloth_leather", fit="wood_dark", trim="metal_iron", flat="wood_dark", edge="paint_cream",
                 point="wood_dark", rib="wood_haft", cloth="cloth_linen", cord="cloth_leather", tassel="cloth_red", thread="cloth_red"),
    "iron": dict(shaft="wood_dark", core="cloth_leather", fit="metal_iron", trim="metal_forged", flat="metal_forgedful",
                 edge="metal_forgededge", point="metal_steel", rib="metal_iron", cloth="cloth_linen", cord="cloth_red",
                 tassel="cloth_tide", thread="cloth_red"),
    "fae": dict(shaft="wood_dark", core="cloth_red", fit="metal_gold", trim="metal_cream", flat="metal_forgedful", edge="metal_edge",
                point="metal_gold", rib="metal_gold", cloth="cloth_linen", cord="metal_cream", tassel="cloth_tide",
                thread="cloth_red", drop="paint_water"),
    "warden": dict(shaft="iron", core="leather", fit="iron", trim="bronze", flat="steel", edge="edge", point="steel", rib="iron",
                   cloth="veil", cord="wrap", tassel="veil", thread="bronze"),
}


def V(x, y, z):
    from mathutils import Vector
    return Vector((x, y, z))


# ============================================================================== shapes

class Sink:
    """closed solids into one part of a pbr.Creature; the roles of a tier become its materials"""

    def __init__(self, c, part, tier):
        self.c, self.part, self.M = c, part, ROLES[tier]

    def emit(self, role, verts, faces, hard=35):
        self.c.mesh(self.part, self.M.get(role, role), ([tuple(p) for p in verts], faces), hard)

    def loft(self, role, loops, hard=35, closed=False):
        """a closed skin over loops of one size; a loop of one point is a tip; closed: the last loop meets the first"""
        verts, ids, faces = [], [], []
        for loop in loops:
            ids.append(list(range(len(verts), len(verts) + len(loop))))
            verts += [tuple(p) for p in loop]
        for a, b in zip(ids, ids[1:] + ids[:1] if closed else ids[1:]):
            n = max(len(a), len(b))
            for i in range(n):
                j = (i + 1) % n
                if len(a) == 1:
                    faces.append((a[0], b[i], b[j]))
                elif len(b) == 1:
                    faces.append((a[j], a[i], b[0]))
                else:
                    faces.append((a[j], a[i], b[i], b[j]))
        if not closed:
            if len(ids[0]) > 1:
                faces.append(tuple(ids[0]))
            if len(ids[-1]) > 1:
                faces.append(tuple(reversed(ids[-1])))
        self.emit(role, verts, faces, hard)

    def lathe(self, role, prof, sides=12, at=(0, 0, 0), phase=0.0, hard=40, flute=0.0):
        """[(r, z)] round the z axis; r 0 is a tip; flute: every other corner drawn in by that share"""
        x, y, z0 = at
        k = lambda i: 1 - flute * (i % 2)
        self.loft(role, [[(x, y, z0 + z)] if r <= 0 else
                         [(x + r * k(i) * math.cos(TAU * i / sides + phase), y + r * k(i) * math.sin(TAU * i / sides + phase), z0 + z)
                          for i in range(sides)] for r, z in prof], hard)

    def tube(self, role, pts, radii, sides=5, closed=False, hard=60):
        pts = [V(*p) for p in pts]
        if not isinstance(radii, (list, tuple)):
            radii = [radii] * len(pts)
        loops, prev, n = [], None, len(pts)
        for i, (p, r) in enumerate(zip(pts, radii)):
            d = (pts[(i + 1) % n] - pts[i - 1]) if closed else (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)])
            d.normalize()
            a = d.orthogonal().normalized() if prev is None else (prev - d * prev.dot(d)).normalized()
            prev = a
            b = d.cross(a)
            loops.append([p] if r <= 0 else
                         [p + (a * math.cos(TAU * k / sides) + b * math.sin(TAU * k / sides)) * r for k in range(sides)])
        self.loft(role, loops, hard, closed)

    def leaf(self, role, base, way, side, length, half, thick, stop=1.0):
        """a straight blade of four facets from base along way; half: [(0..1 along, half width across side)]"""
        base, z = V(*base), V(*way).normalized()
        x = V(*side)
        x = (x - z * x.dot(z)).normalized()
        y = z.cross(x)
        wide = max(w for _, w in half)
        loops = []
        for u, w in half:
            p = base + z * (length * u)
            t = thick * (.45 + .55 * w / wide)
            loops.append([p] if w <= 0 else [p + x * w, p + y * t, p - x * w, p - y * t])
        self.loft(role, loops, 20)

    def octa(self, role, c, rx, ry, rz):
        c = V(*c)
        self.loft(role, [[c + V(0, 0, -rz)], [c + V(rx, 0, 0), c + V(0, ry, 0), c - V(rx, 0, 0), c - V(0, ry, 0)], [c + V(0, 0, rz)]], 20)

    def plate(self, role, outline, half, bevel, y=0.0):
        """a flat shape in the x-z plane honed all round: full thickness `bevel` in from its outline, thin at its points"""
        flat = [tuple(p) for p in outline]
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(flat, flat[1:] + flat[:1]))
        if area < 0:
            flat.reverse()
        n = len(flat)

        def reach(p, d, skip):
            best = 9.0
            for i in range(n):
                if i in skip:
                    continue
                a, b = flat[i], flat[(i + 1) % n]
                ex, ez = b[0] - a[0], b[1] - a[1]
                det = d[0] * ez - d[1] * ex
                if abs(det) < 1e-9:
                    continue
                t = ((a[0] - p[0]) * ez - (a[1] - p[1]) * ex) / det
                s = ((a[0] - p[0]) * d[1] - (a[1] - p[1]) * d[0]) / det
                if t > 1e-6 and -1e-6 <= s <= 1 + 1e-6:
                    best = min(best, t)
            return best
        top, low = [], []
        for i in range(n):
            o, p, q = flat[i - 1], flat[i], flat[(i + 1) % n]
            a, b = V(p[0] - o[0], 0, p[1] - o[1]).normalized(), V(q[0] - p[0], 0, q[1] - p[1]).normalized()
            m = V(-a.z - b.z, 0, a.x + b.x)
            m = m.normalized() if m.length > 1e-4 else V(-a.z, 0, a.x)
            cos = max(.35, m.dot(V(-a.z, 0, a.x)))
            d = min(bevel / cos, reach(p, (m.x, m.z), ((i - 1) % n, i)) * .42)
            h = half * max(.12, min(1, d * cos / bevel))
            top.append((p[0] + m.x * d, y + h, p[1] + m.z * d))
            low.append((p[0] + m.x * d, y - h, p[1] + m.z * d))
        rim = [(p[0], y, p[1]) for p in flat]
        self.loft(role, [low, rim, top], 18)

    def disc(self, role, c, r, h, sides=16, dome=0.0):
        """a round boss through the x-z plane, standing h to each side of y 0"""
        prof = [(r * .9, -h), (r, -h + .025), (r, h - .025), (r * .9, h)]
        if dome:
            prof = [(r * .45, -h - dome), (r, -h)] + [(r, h), (r * .45, h + dome)]
        self.loft(role, [[(c[0] + q * math.cos(TAU * i / sides), y, c[1] + q * math.sin(TAU * i / sides)) for i in range(sides)]
                         for q, y in prof], 30)


def ring(s, role, z, r, h=.05, sides=12):
    s.lathe(role, [(r * .82, z - h), (r, z - h * .4), (r, z + h * .4), (r * .82, z + h)], sides)


def bound(s, role, z0, z1, r, sides=14):
    """a strap wound both ways round the handle; the lozenges between are painted (see strapped)"""
    s.lathe(role, [(r * .93, z0), (r, z0 + .05), (r * 1.03, (z0 + z1) / 2), (r, z1 - .05), (r * .93, z1)], sides)


def strapped(P, r, colour, under):
    """the colour of a bound grip: two straps crossing, a lozenge of what is under them left open, each strap's side dark"""
    import numpy as np
    turn = np.arctan2(P[:, 1], P[:, 0]) / TAU
    v = P[:, 2] / .3
    a, b = (turn * 3 + v) % 1, (-turn * 3 + v) % 1
    da, db = np.abs(a - .5), np.abs(b - .5)        # 0 in the middle of a gap, .5 in the middle of a strap
    ramp = lambda x, lo, hi: np.clip((x - lo) / (hi - lo), 0, 1)
    gap = (1 - ramp(da, .15, .19)) * (1 - ramp(db, .15, .19))
    over = np.where((np.floor(turn * 3 + v) + np.floor(-turn * 3 + v)) % 2 == 0, da, db)
    shade = .62 + .5 * ramp(over, .15, .42)
    line = (ramp(np.minimum(np.abs(da - .18), np.abs(db - .18)), 0, .035)) * .35 + .65
    out = colour * (shade * line)[:, None]
    return out * (1 - gap[:, None]) + np.asarray(under)[None] * (.8 + .4 * (1 - da - db))[:, None] * gap[:, None]


def crossed(s, role, z0, z1, r, turns, fat=.017, ways=(1, -1)):
    for way in ways:
        n = round(turns * 9)
        s.tube(role, [(math.cos(way * TAU * turns * i / n) * r, math.sin(way * TAU * turns * i / n) * r, lerp(z0, z1, i / n))
                      for i in range(n + 1)], fat, 3)


# ============================================================================== scythe

HALF = .078         # half the blade's thickness at the head
BEVEL = .72         # where the honed edge starts, 0 the back and 1 the edge


def half_at(t):
    return HALF * (1 - .6 * t)


def blade(s, tier, n=36):
    back, edge = L.back_line(tier), L.edge_line(tier)
    slit = L.SLIT.get(tier)

    def start(t):
        """where the blade's own back lies: under the rail, or past the slit"""
        if not slit:
            return 0.0
        t0, t1, a, b = slit
        u = (t - t0) / (t1 - t0)
        return a * .55 if u <= 0 or u >= 1 else lerp(a * .55, b, math.sin(math.pi * u) ** .55)
    body, honed = [], []
    for i in range(n):
        t = i / n
        a, b = L.on(back, t), L.on(edge, t)
        h, w0 = half_at(t), start(t)
        at = lambda w, y, a=a, b=b: (lerp(a[0], b[0], w), y, lerp(a[1], b[1], w))
        w1 = w0 + .09
        body.append([at(w0, h * .3), at(w1, h), at(BEVEL, h * .82), at(BEVEL, -h * .82), at(w1, -h), at(w0, -h * .3)])
        honed.append([at(BEVEL, h * .82), at(1, .005), at(1, -.005), at(BEVEL, -h * .82)])
    tip = (L.TIP[0], 0, L.TIP[1])
    s.loft("flat", body + [[tip]], 22)
    s.loft("edge", honed + [[tip]], 22)
    if slit:
        # the rail along the back, thicker than the blade, its lower side the slit's upper one
        rail, m = [], 34
        for i in range(m + 1):
            t = lerp(0.02, .9, i / m)
            a, b = L.on(back, t), L.on(edge, t)
            w = slit[2] * (1 - .35 * t)
            h = half_at(t) * 1.25
            at = lambda w, y, a=a, b=b: (lerp(a[0], b[0], w), y, lerp(a[1], b[1], w))
            rail.append([at(-.02, 0), at(w * .45, h), at(w, h * .35), at(w, -h * .35), at(w * .45, -h)])
        s.loft("trim" if tier == "warden" else "fit", rail, 22)


def scythe(s, tier):
    rank, r = RANK[tier], L.SHAFT
    s.lathe("shaft", [(r * .9, L.BUTT[tier][-1][1] - .03), (r, 5.5)], 12)
    # the two holds
    g = r + .03
    for z0, z1 in ((-1.5, -.6), (-.48, .56)):
        bound(s, "core", z0, z1, g)
    for z in (-1.55, -.54, .61):
        ring(s, "fit", z, g + .035, .05)
    s.lathe("fit" if rank else "trim", L.BUTT[tier], 12 if rank < 2 else 8, hard=30)
    fins = L.fins(tier)
    blade(s, tier)
    block = {"wood": .17, "iron": .18, "fae": .165, "warden": .17}[tier]
    s.plate("fit", L.BLOCK[tier], block, .05)

    if tier == "wood":
        s.plate("flat", fins["heel"], .075, .05)
        # a cord lashed over block and blade, two pegs, a turned shoulder under it
        for x in (-.33, -.27, -.21, .09, .15, .21):
            z0, z1 = (4.7, 5.66) if x < 0 else (4.76, 5.62)
            h = block + .022
            s.tube("core", [(x, -h, z0 + .05), (x, -h, z1 - .05), (x, 0, z1 + .01), (x, h, z1 - .05), (x, h, z0 + .05), (x, 0, z0 - .01)], .031, 5, True)
        for z in (4.98, 5.38):
            s.disc("trim", (-.05, z), .055, block + .03, 8, .015)
        s.lathe("fit", [(r, 4.3), (.17, 4.44), (.17, 4.62), (.2, 4.74), (r, 4.84)], 12)
        s.lathe("fit", [(r, 5.5), (.15, 5.62), (.13, 5.74), (0, 5.82)], 12)
        ring(s, "fit", 3.0, r + .03, .05)
    if tier == "iron":
        s.plate("trim", fins["pick"], .1, .075)
        s.plate("fit", fins["beard"], .095, .06)
        s.plate("fit", fins["neck"], .1, .05)
        # the eye, the rivets, the long straps down the haft
        eye = (-.08, 5.24)
        s.disc("trim", eye, .29, block + .035, 20)
        s.disc("flat", eye, .215, block + .05, 20)
        s.disc("edge", eye, .1, block + .06, 12, .03)
        for x, z in ((-.38, 5.6), (.22, 5.6), (-.38, 4.86), (.2, 4.9)):
            s.disc("trim", (x, z), .045, block + .012, 6, .018)
        for side in (1, -1):
            s.loft("fit", [[(-.07, side * .1, 4.7), (.07, side * .1, 4.7), (.07, side * .145, 4.7), (-.07, side * .145, 4.7)],
                           [(-.06, side * .1, 3.75), (.06, side * .1, 3.75), (.06, side * .14, 3.75), (-.06, side * .14, 3.75)],
                           [(0, side * .12, 3.5)]], 20)
        for z in (4.58, 4.1, 2.2):
            ring(s, "fit", z, r + .055 if z > 3 else r + .035, .055)
        s.lathe("trim", [(r, 5.74), (.12, 5.84), (.07, 5.92), (0, 6.02)], 8)
    if tier == "fae":
        s.plate("fit", fins["wave"], .1, .055)
        s.plate("fit", fins["moon"], .075, .05)
        eye = (-.09, 5.21)
        # a dark field let into the gold of the block
        s.plate("flat", [(eye[0] + (x - eye[0]) * .74, eye[1] + (z - eye[1]) * .8) for x, z in L.BLOCK[tier]], block + .012, .012)
        s.disc("trim", eye, .265, block + .03, 24)
        s.disc("core", eye, .22, block + .042, 24)
        for k in range(8):
            a = TAU * k / 8
            long = .2 if k % 2 == 0 else .13
            for side in (1, -1):
                y = side * (block + .05)
                c, n = math.cos(a), math.sin(a)
                s.leaf("fit", (eye[0] + .07 * c, y, eye[1] + .07 * n), (c, 0, n), (-n, 0, c), long, [(0, .02), (.3, .035), (1, 0)], .016)
        # long gold leaves lying on the haft, down from the head and up from the hold
        for k in range(4):
            a = TAU * k / 4
            c, n = math.cos(a), math.sin(a)
            for z, way, long in ((4.2, -1, .95), (.8, 1, .75)):
                s.leaf("fit", (r * .97 * c, r * .97 * n, z), (0, 0, way), (-n, c, 0), long, [(0, .05), (.3, .07), (.55, .035), (1, 0)], .022)
        for z in (.75, 2.5, 4.25):
            ring(s, "fit", z, r + .045, .055)
            ring(s, "trim", z + .085, r + .025, .03)
        s.lathe("fit", [(r, 4.25), (.15, 4.4), (.2, 4.56), (.13, 4.7)], 12)
    if tier == "warden":
        s.plate("flat", fins["sickle"], .07, .075)
        s.plate("fit", fins["barb"], .08, .06)
        for i in range(6):
            s.plate("fit" if i == 0 else "trim", fins[f"thorn{i}"], .075 - .007 * i, .038)
        s.disc("trim", (-.1, 5.2), .25, block + .03, 20)
        for z in (.95, 4.4):
            ring(s, "fit", z, r + .07, .07)
            ring(s, "trim", z, r + .085, .03)


def scythe_glow(s):
    for y in (-1, 1):
        s.octa("glow", (-.09, y * .225, 5.21), .085, .035, .085)


def scythe_roots(s, c, W):
    """roots grown up the straight haft and about the head, and the buds that glow"""
    part = s.part
    for k in range(2):
        W.root(c, part, W.coil(1.05, 4.35, 2.0, k / 2, lambda z: L.SHAFT + .02, n=26), .05, .036, 310 + k, 5, 32)
    out = lambda p: (0, p.y, .3)
    W.root(c, part, [(.1, .12, 4.0), (.24, .14, 4.6), (.14, .2, 5.3), (-.3, .2, 5.66), (-.75, .1, 5.66), (-1.3, .08, 5.72), (-1.75, .06, 5.62)],
           .07, .014, 321, 5, 28, 3, .17, out=out)
    W.root(c, part, [(-.1, -.12, 3.9), (-.28, -.16, 4.5), (-.36, -.2, 5.1), (-.1, -.21, 5.6), (.3, -.1, 5.52), (.72, -.07, 5.5)],
           .062, .014, 322, 5, 24, 2, .15, out=out)
    for y in (-1, 1):
        W.bud(c, part, (-.1, y * .2, 5.2), (0, y, 0), .088)
    W.bud(c, part, (.07, -.075, 2.9), (.7, -.7, .35), .075)
    W.bud(c, part, (-.07, .07, 1.9), (-.7, .7, .35), .06)


# ============================================================================== umbrella

SHAFT_U = .1


def cone(tier, a, t, lift=0.0):
    """a place on the canopy: a in turns, t 0 the apex .. 1 the cloth's radius. Flat gores between straight ribs."""
    u = a * RIBS
    k = math.floor(u + 1e-9)
    f = u - k
    r = cloth_radius(tier) * t
    p, q = ((r * math.cos(TAU * j / RIBS), r * math.sin(TAU * j / RIBS)) for j in (k, k + 1))
    return (lerp(p[0], q[0], f), lerp(p[1], q[1], f), APEX - DROP * t + lift)


def canopy(s, tier):
    """one closed skin of two sides, its rim drawn in or swelling out between the ribs"""
    cols = {"wood": 1, "iron": 4, "fae": 6, "warden": 6}[tier]
    thick = .03
    n = RIBS * cols
    rows = (.035, .5, .8, 1.0)
    loops = []
    # the chord between two ribs is a little inside the circle the pictures are drawn on
    k = lambda u: 1 / (math.cos(math.pi / RIBS) / math.cos((u - math.floor(u) - .5) * TAU / RIBS)) if cols > 1 else 1
    for i in range(n):
        u = i / cols
        edge = [t if j < 3 else t * L.rim(tier, u) * k(u) for j, t in enumerate(rows)]
        top = [cone(tier, u / RIBS, t) for t in edge]
        low = [cone(tier, u / RIBS, t, -thick) for t in edge]
        loops.append(top + low[::-1])
    s.loft("cloth", loops, 50, True)


def handle(s, tier):
    """the same in both states: one straight round stick, its bound grip, the cap with the tassel round its point"""
    rank, r = RANK[tier], SHAFT_U
    s.lathe("shaft", [(r, -1.4), (r, 4.9)], 10)
    g = r + .028
    bound(s, "core", -1.22, .6, g)
    for z in (-1.26, .65):
        ring(s, "fit", z, g + .035, .05, 10)
    if rank:
        ring(s, "trim", .74, r + .03, .03, 10)
    # cap, tassel, and the point that comes out of it
    s.lathe("fit", [(r * .8, -1.28), (.135, -1.36), (.1, -1.46), (.05, -1.5)], 10)
    s.lathe("trim", [(.05, -1.46), (.08, -1.5), (.08, -1.54), (.05, -1.58)], 8)
    s.lathe("tassel", [(.055, -1.54), (.075, -1.6), (.085, -1.72), (.115, -1.9), (.07, -1.88)], 14, hard=15, flute=.3)
    s.lathe("fit" if rank else "trim", [(.04, -1.8), (.042, -1.9), (0, -2.0)], 6, hard=20)


def crown(s, tier):
    """collar, knot and needle"""
    rank = RANK[tier]
    s.lathe("fit", [(.12, 4.62), (.158, 4.68), (.15, 4.8), (.11, 4.9), (.07, 4.97)], 16)
    if rank == 0:
        s.lathe("trim", [(.07, 4.92), (.1, 5.0), (.07, 5.07), (0, 5.6)], 8, hard=20)
        return
    ring(s, "trim", 4.72, .172, .026, 16)
    s.lathe("fit", [(.06, 4.94), (.05, 5.0), (.105, 5.1), (.05, 5.2)], 8, hard=20)
    s.lathe("point", [(.045, 5.16), (.072, 5.26), (.03, 5.44), (0, 5.6)], 4, hard=15)
    if rank >= 2:
        # four sepals opening round the needle's foot
        for k in range(4):
            a = TAU * (k + .5) / 4
            c, n = math.cos(a), math.sin(a)
            s.leaf("fit", (.07 * c, .07 * n, 4.95), (c * .5, n * .5, 1), (-n, c, 0), .34, [(0, .03), (.4, .06), (1, 0)], .02)


def crown_glow(s):
    for k in range(4):
        a = TAU * k / 4
        s.octa("glow", (.1 * math.cos(a), .1 * math.sin(a), 5.1), .04, .04, .05)


def umbrella_open(s, tier):
    rank = RANK[tier]
    handle(s, tier)
    crown(s, tier)
    canopy(s, tier)
    R = cloth_radius(tier)
    slope = DROP / R
    fat = dict(wood=.034, iron=.026, fae=.026, warden=.03)[tier]
    half = [(u, w) for u, w in L.POINT[tier]]
    for k in range(RIBS):
        a = TAU * k / RIBS
        c, n = math.cos(a), math.sin(a)
        at = lambda r, dz, c=c, n=n: (r * c, r * n, APEX - slope * r + dz)
        side = (-n, c, 0)
        # the rib: under the cloth, and a fine ridge along the top of it
        s.tube("rib", [at(.14, -.05), at(R * .99, -.045)], fat, 4)
        s.tube("rib", [at(.17, .0), at(R * .985, .0)], fat * .5, 3)
        # its point, on past the cloth in the rib's own straight line
        start, tip = V(*at(R - .1, -.015)), V(*at(R + L.STICK[tier], -.015))
        s.leaf("point", start, tip - start, side, (tip - start).length, half, .045)
        if rank:
            s.octa("fit", at(R + .005, -.015), .055, .055, .05)
        # the stretcher from the runner, and the joint it ends in
        s.tube("rib", [(.13 * c, .13 * n, 2.75), at(R * .55, -.07)], fat * .8, 4)
    if rank:
        # threads from rib to rib, seen from below
        for share in ((.38,) if rank == 1 else (.3, .38)):
            s.tube("thread", [(R * share * math.cos(TAU * k / RIBS), R * share * math.sin(TAU * k / RIBS), APEX - DROP * share - .085)
                              for k in range(RIBS)], .014, 3, True)
    s.lathe("fit", [(.1, 2.52), (.16, 2.6), (.19, 2.68), (.19, 2.8), (.1, 2.88)], 16)
    if rank:
        ring(s, "trim", 2.74, .205, .03, 16)
    if tier == "fae":
        # a string of beads and a drop of water under every other point
        for k in range(0, RIBS, 2):
            a = TAU * k / RIBS
            x, y, z = R * math.cos(a), R * math.sin(a), APEX - DROP - .05
            s.tube("fit", [(x, y, z + .02), (x, y, z - .5)], .009, 3)
            s.octa("fit", (x, y, z - .1), .05, .05, .035)
            s.octa("trim", (x, y, z - .36), .036, .036, .05)
            s.lathe("drop", [(0, -.82), (.06, -.72), (.054, -.64), (0, -.44)], 6, (x, y, z))


def umbrella_closed(s, tier):
    rank = RANK[tier]
    handle(s, tier)
    crown(s, tier)
    foot, end, r0, r1 = L.SHUT[tier]
    zs = [foot, lerp(foot, 4.76, .5), 4.76]
    fold = .9
    s.loft("cloth", [[(L.spindle(tier, z) * (1 if j % 2 == 0 else fold) * math.cos(TAU * j / 32),
                       L.spindle(tier, z) * (1 if j % 2 == 0 else fold) * math.sin(TAU * j / 32), z) for j in range(32)] for z in zs], 15)
    # the hem tucked in round the stick, so that there is no hollow behind the blades
    s.lathe("cloth", [(r0 * .86, foot + .02), (r0 * .74, foot - .08), (SHAFT_U + .02, foot - (.34 if rank else .2))], 16)
    fat = dict(wood=.036, iron=.034, fae=.034, warden=.034)[tier]
    for k in range(RIBS):
        a = TAU * k / RIBS
        c, n = math.cos(a), math.sin(a)
        s.tube("rib", [((L.spindle(tier, z) + .008) * c, (L.spindle(tier, z) + .008) * n, z) for z in zs[::-1]], [fat * .7, fat * .9, fat], 4)
        # the ring of blades round the handle
        start, tip = V(r0 * c, r0 * n, foot + .1), V(r1 * c, r1 * n, end)
        s.leaf("point", start, tip - start, (-n, c, 0), (tip - start).length, L.LEAF[tier], .032)
        if rank:
            s.octa("fit", (r0 * c * 1.03, r0 * n * 1.03, foot + .04), .05, .05, .07)
    ring(s, "fit", foot + .2, L.spindle(tier, foot + .2) + .035, .05, 32)
    # the tie
    z = 2.95
    s.lathe("cord", [(L.spindle(tier, z) - .01, z - .05), (L.spindle(tier, z) + .032, z - .035), (L.spindle(tier, z) + .03, z + .035), (L.spindle(tier, z) - .01, z + .05)], 32)
    if rank >= 2:
        for k in range(8):
            a = TAU * k / 8
            r = L.spindle(tier, z) + .035
            s.octa("fit", (r * math.cos(a), r * math.sin(a), z), .03, .03, .1)


def umbrella_roots(s, c, W, is_open):
    """four like roots round the stick and evenly set buds, so that a spin does not wobble"""
    part = s.part
    for k in range(4):
        if is_open:
            W.root(c, part, W.coil(.85, 2.5, .8, k / 4, lambda z: SHAFT_U + .018, n=12), .034, .026, 410 + k, 4, 14)
        a = TAU * k / 4
        W.bud(c, part, (.085 * math.cos(a), .085 * math.sin(a), 5.08), (math.cos(a), math.sin(a), .5), .05)
    if is_open:
        R = cloth_radius("warden")
        for k in range(0, RIBS, 2):
            a = TAU * k / RIBS
            x, y, z = (R - .03) * math.cos(a), (R - .03) * math.sin(a), APEX - DROP - .05
            s.tube("rib", [(x, y, z + .02), (x, y, z - .26)], .012, 3)
            s.octa("trim", (x, y, z - .13), .035, .035, .05)
            W.bud(c, part, (x, y, z - .24), (0, 0, -1), .085)


def build(c, part, tier):
    s = Sink(c, part, tier)
    dict(scythe=scythe, umbrella=umbrella_closed, umbrella_open=umbrella_open)[part.replace("_" + tier, "")](s, tier)
    return s


# ============================================================================== maps

def picture(name, wide=None):
    """a painted picture as (rows from the bottom, columns, rgba) in sRGB, its colour times its alpha; wide: shrunk to
    about that many pixels across first, so that fine lines do not turn to dots on a coarser sheet"""
    import bpy
    import numpy as np
    im = bpy.data.images.load(os.path.join(WORK, name), check_existing=False)
    im.colorspace_settings.name = "Non-Color"
    im.alpha_mode = "CHANNEL_PACKED"
    w, h = im.size
    px = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(px)
    bpy.data.images.remove(im)
    px = px.reshape(h, w, 4)
    px[..., :3] *= px[..., 3:]
    k = max(1, round(w / wide)) if wide else 1
    if k > 1:
        px = px[:h // k * k, :w // k * k].reshape(h // k, k, w // k, k, 4).mean((1, 3))
    return px


def look_up(px, u, v):
    """u, v 0..1 from the lower left, smoothly"""
    import numpy as np
    h, w = px.shape[:2]
    x, y = np.clip(u * w - .5, 0, w - 1.001), np.clip(v * h - .5, 0, h - 1.001)
    i, j = x.astype(int), y.astype(int)
    fx, fy = (x - i)[:, None], (y - j)[:, None]
    return (px[j, i] * (1 - fx) + px[j, i + 1] * fx) * (1 - fy) + (px[j + 1, i] * (1 - fx) + px[j + 1, i + 1] * fx) * fy


def cloth_at(P, tier, is_open):
    """where on the canopy's picture a place on the cloth lies; the shut cloth shows
    one gore sixteen times, so that it is the same from every side"""
    import numpy as np
    a = np.arctan2(P[:, 1], P[:, 0])
    if not is_open:
        a = (a / TAU * RIBS % 1 + 9) / RIBS * TAU
    if is_open:
        r = np.hypot(P[:, 0], P[:, 1]) / cloth_radius(tier)
    else:
        r = (4.76 - P[:, 2]) / (4.76 - L.SHUT[tier][0]) * .97 + .03
    return (r * np.cos(a) / L.SPAN + 1) / 2, (r * np.sin(a) / L.SPAN + 1) / 2


def blade_at(P):
    x0, z0, x1, z1 = L.BOX
    return (P[:, 0] - x0) / (x1 - x0), (P[:, 2] - z0) / (z1 - z0)


def unwrap(obs):
    """smart projection; the top of a canopy and the flats of a blade get more of the sheet than what is under or small"""
    import bpy
    import numpy as np
    import pbr
    for o in obs.values():
        o.data.uv_layers.new(name="UVMap")
    pbr.select(list(obs.values()))
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.002)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode="OBJECT")
    for name, o in obs.items():
        me = o.data
        kind = np.array([d.value for d in me.attributes["kind"].data])
        for f in me.polygons:
            share = o["share"].get(str(kind[f.index]), 1.0)
            if isinstance(share, (list, tuple)) or hasattr(share, "__len__"):
                share = share[0] if f.normal.z > 0 else share[1]
            for i in f.loop_indices:
                me.uv_layers[0].data[i].uv = me.uv_layers[0].data[i].uv * share
    pbr.select(list(obs.values()))
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=.0012, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")


def shares(c, o, part):
    mats = list(c.colour)
    is_open = part.endswith("open")
    out = {}
    for role in ("veil", "cloth_linen"):
        if role in mats and "umbrella" in part:
            out[str(mats.index(role))] = [1.0, .66] if is_open else 1.5
    if "scythe" in part:
        for role in ("metal_forgedful", "wood_dark", "steel"):
            if role in mats:
                out[str(mats.index(role))] = 1.25
    o["share"] = out


def paint_std(c, obs, tier, part, size, path):
    """the colour map of one mesh: grain and brushing along each piece, light on the hard edges, dark in the joints, and
    the painted pictures"""
    import numpy as np
    import pbr
    import warden_bake as WB
    ao, _ = pbr.bake_ao([obs[part]], size)
    img, K, W, Q = pbr.texels(c, {part: obs[part]}, size)
    on = K >= 0
    P, N = img["P"][on].astype(float), pbr.unit(img["N"][on].astype(float))
    kind, piece = K[on], Q[on]
    mats = list(c.colour)
    M = len(P)
    U, Vv = np.zeros(M), np.zeros(M)
    for q, row in enumerate(c.parts[part]):
        sel = np.nonzero(piece == q)[0]
        if len(sel):
            U[sel], Vv[sel], _, _ = WB.boxed(P[sel], N[sel], WB.frame_of(row["shape"]))
    fam = np.array([m.split("_")[0] for m in mats])[kind]
    is_ = lambda *n: np.isin(kind, [mats.index(ROLES[tier][m]) for m in n if m in ROLES[tier]])
    colour = np.array([c.colour[m][1] for m in mats], float)[kind]
    ramp = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
    smooth = lambda v, a, b: ramp(v, a, b) ** 2 * (3 - 2 * ramp(v, a, b))
    streak = lambda across, long, seed: pbr.noise(np.stack([U * across, Vv * long, np.zeros(M) + piece * 3.1], -1), 1.0, seed, 3) - .5

    def lay(value, amount):
        a = np.clip(amount, 0, 1)[:, None]
        colour[:] = colour * (1 - a) + np.asarray(value, float) * a
    tone = np.ones(M)
    wood, metal, cloth = fam == "wood", fam == "metal", fam == "cloth"
    tone += wood * (streak(16, 1.3, 3) * .6 + streak(50, 2.5, 4) * .22)
    tone += metal * (streak(34, 1.1, 5) * .16 + (pbr.noise(P, 2.2, 8, 2) - .5) * .22)
    tone += cloth * ((pbr.noise(P, 20.0, 9, 2) - .5) * .12)
    colour *= tone[:, None]
    # the blade: darker to its back, the honed band brightest at the very edge
    if part.startswith("scythe"):
        flat, honed = is_("flat"), is_("edge")
        px = picture(f"art_{tier}_blade.png", size * .8)
        reach = (P[:, 0] < -.5) & (np.abs(N[:, 1]) > .5)
        got = look_up(px, *blade_at(P))
        solid = got[:, :3]
        lay_on = got[:, 3] * reach * (flat | (honed if tier != "wood" else False))
        a = lay_on[:, None] / np.maximum(got[:, 3:], 1e-3) * (got[:, 3:] > 0)
        if tier == "iron":
            solid = solid * (1 + streak(34, 1.1, 5) * .16)[:, None]
        colour = colour * (1 - a * got[:, 3:]) + solid * a
    held = is_("core") & (np.hypot(P[:, 0], P[:, 1]) < .2) & (P[:, 2] < .7)
    under = {"wood": (186, 142, 92), "iron": (150, 52, 58), "fae": (222, 176, 92)}[tier]
    colour[held] = strapped(P[held], .14, colour[held] * {"wood": 1.15, "iron": 1.1, "fae": 1.05}[tier], np.array(under) / 255)
    edge = WB.edge_wear(P, np.zeros(M, int), piece, [obs[part]], .02 if "scythe" in part else .016, 40)
    lit = ramp(edge, .35, .75)
    brighter = np.clip(colour * 1.25 + .2, 0, 1)
    grow = np.where(metal, .75, np.where(wood, .4, 0.0)) * lit
    grow = np.where(is_("cloth"), 0, grow)
    colour = colour * (1 - grow[:, None]) + brighter * grow[:, None]
    far, near = ao[on][:, 0], ao[on][:, 1]
    dark = (.5 + .5 * np.clip(far, 0, 1) ** .9) * (.62 + .38 * np.clip(near, 0, 1))
    if "umbrella" in part:
        c_ = is_("cloth")
        got = look_up(picture(f"art_{tier}_canopy.png", size * .7), *cloth_at(P, tier, part.endswith("open")))[:, :3]
        if part.endswith("open"):
            under = N[:, 2] < 0
            got = np.where(under[:, None], got * np.array((.98, .94, .88)), got)
            # a ground of its own on the underside, as waxed paper lets only part of the picture through
            dark = np.where(c_, np.where(under, .55 + .45 * near, .8 + .2 * near), dark)
        else:
            hem = P[:, 2] < L.SHUT[tier][0]
            dark = np.where(c_, np.where(hem, .8, 1) * .2 + .62 * np.where(hem, .35, 1) * smooth(np.hypot(P[:, 0], P[:, 1]) / np.array([L.spindle(tier, z) for z in P[:, 2]]), .88, .99), dark)
        colour = np.where(c_[:, None], got, colour)
    colour = colour * dark[:, None]
    px = np.zeros((size, size, 3), np.float32)
    px[on] = np.clip(colour, 0, 1)
    pbr.save_png(path, pbr.bleed(px, on, 8))
    return float(on.mean())


def colours():
    """PAL of art/held_weapons.py, and the blue of the old umbrellas' tassels"""
    import ast
    with open(os.path.join(ART, "held_weapons.py"), encoding="utf8") as f:
        tree = ast.parse(f.read())
    pal = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "PAL")
    return dict(pal, cloth_tide=(62, 138, 220))


def palette(c, tier):
    PAL = colours()
    for role, name in ROLES[tier].items():
        if name not in c.colour:
            c.material(name, "iron", tuple(v / 255 for v in PAL[name]))
    c.material("glow", "iron", tuple(v / 255 for v in PAL["Glow"]))


def coloured(name, path):
    """what a plain coloured MeshPart looks like: one map, no shine to speak of"""
    import bpy
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = .55
    b.inputs["Specular IOR Level"].default_value = .3
    if path:
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(path, check_existing=False)
        t.image.pack()
        m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = (.1, .74, .76, 1)
        b.inputs["Emission Color"].default_value = (.1, .74, .76, 1)
        b.inputs["Emission Strength"].default_value = 2.0
    return m


def checked(name, o, bad):
    import kit_check
    rep = kit_check.report(o, grounded=False, alone=False)
    print("CHECK", name, {k: rep[k] for k in ("tris", "inside_out", "coplanar_pairs", "zero_area_faces")})
    if rep["coplanar_pairs"]:
        print("CHECK COPLANAR", name, [d.get("at") or d for d in rep["coplanar_top"][:6]])
    bad.append(rep["inside_out"] + rep["coplanar_pairs"])
    return rep


def std(args):
    import bpy
    import pbr
    import warden_set as W
    only = [a for a in args if a in TIERS] or TIERS
    parts = [a for a in args if a in PARTS] or PARTS
    meta, obs_all, bad = {}, {}, []
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for tier in only:
        for part in parts:
            c = pbr.Creature("Straight", "straight", (0, 0, 0), (0, -1, 0))
            palette(c, tier)
            build(c, part, tier)
            name = f"HW_{part.replace('_open', '')}_{tier}{'_open' if part.endswith('open') else ''}"
            o, _ = pbr.build_part(c, part, c.parts[part])
            checked(name, o, bad)
            shares(c, o, part)
            unwrap({part: o})
            size = 1024
            path = os.path.join(OUT, f"{name}{SUFFIX}.png")
            fill = paint_std(c, {part: o}, tier, part, size // 2 if "--fast" in args else size, path)
            print("CHECK map", name, size, round(fill, 2))
            o.data.materials.clear()
            o.data.materials.append(coloured(name, path))
            for f in o.data.polygons:
                f.material_index = 0
            o.name = name
            obs_all[name] = o
            if tier == "fae":
                s = Sink(c, "glow", tier)
                (scythe_glow if part == "scythe" else crown_glow)(s)
                g, _ = pbr.build_part(c, "glow", c.parts["glow"])
                g.name = name + "_Glow"
                checked(g.name, g, bad)
                g.data.materials.clear()
                g.data.materials.append(coloured("Glow", None))
                for f in g.data.polygons:
                    f.material_index = 0
                obs_all[g.name] = g
    for name, m in W.meta(obs_all).items():
        meta[name] = dict(m, glow=name.endswith("_Glow"))
        print("CHECK SIZE", name, m["size"], m["at"], m["tris"])
    print("CHECK BAD", sum(1 for b in bad if b))
    if "--export" in args:
        ship(list(obs_all.values()), W.TO_EXPORT, os.path.join(OUT, "Straight2027.fbx"))
        with open(os.path.join(OUT, "meta.json"), "w") as f:
            json.dump(meta, f, indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "straight_std.blend"), compress=True)


def ship(obs, turn, path):
    """the copies that go out, turned for Roblox, under their own names"""
    import bpy
    import pbr
    copies = []
    for o in obs:
        name = o.name
        o.name = name + "_kit"
        me = o.data.copy()
        me.transform(turn)
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        copies.append((o, ob, name))
    pbr.select([ob for _, ob, _ in copies])
    bpy.ops.export_scene.fbx(
        filepath=path, use_selection=True, object_types={"MESH"}, global_scale=1.0, apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True,
        mesh_smooth_type="FACE", use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False, path_mode="STRIP")
    for o, ob, name in copies:
        me = ob.data
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(me)
        o.name = name
    print("CHECK FBX", os.path.basename(path))


# ============================================================================== warden

def overlay(c, obs, size, offsets, images):
    """the painted canopy and the chased blade, laid over the atlas with the shading it already has"""
    import bpy
    import numpy as np
    import pbr
    img, K, W_, Q = pbr.texels(c, obs, size)
    on = K >= 0
    mats, names = list(c.colour), list(obs)
    P, N = img["P"][on].astype(float), pbr.unit(img["N"][on].astype(float))
    kind, part = K[on], W_[on]
    for i, p in enumerate(names):
        P[part == i] -= np.array(offsets[p])

    def read(key):
        im = images[key]
        px = np.empty(size * size * 4, np.float32)
        im.pixels.foreach_get(px)
        return px.reshape(size, size, 4)[..., :3][on].copy()
    colour, metal, rough = read("color"), read("metalness"), read("roughness")
    glow = read("emissive") if "emissive" in images else np.zeros_like(colour)
    veil = kind == mats.index("veil")
    ground = np.array(c.colour["veil"][1])
    shade = np.clip(colour.mean(-1) / ground.mean(), .25, 1.15)[:, None]
    for i, p in enumerate(names):
        if p == "scythe":
            continue
        sel = np.nonzero(veil & (part == i) & (P[:, 2] > 1.5))[0]
        uv = cloth_at(P[sel], "warden", p.endswith("open"))
        got = look_up(picture("art_warden_canopy.png"), *uv)[:, :3]
        lit = look_up(picture("art_warden_canopy_glow.png"), *uv)[:, :3]
        under = (N[sel, 2] < 0) if p.endswith("open") else np.zeros(len(sel), bool)
        dim = np.where(under, .62, 1.0)
        if not p.endswith("open"):
            r = np.hypot(P[sel, 0], P[sel, 1]) / np.array([L.spindle("warden", z) for z in P[sel, 2]])
            dim = .35 + .8 * np.clip((r - .88) / .11, 0, 1)
        colour[sel] = np.clip(got * 1.1 * shade[sel] * dim[:, None], 0, 1)
        glow[sel] = np.maximum(glow[sel], lit * np.where(under, .25, .8)[:, None]) if p.endswith("open") else glow[sel]
        gold = (got[:, 0] > .45) & (got[:, 1] > .3)
        metal[sel], rough[sel] = np.where(gold, .45, 0)[:, None], np.where(gold, .45, .78)[:, None]
    held = (kind == mats.index("leather")) & (P[:, 2] < .7)
    colour[held] = strapped(P[held], .14, np.clip(colour[held] * 1.1, 0, 1), np.array((168, 120, 66)) / 255)
    # old metal, but not a muddle: most of the rust and the chips are taken back
    for name, tint, keep, m_, r_ in (("iron", (44, 42, 50), .45, .4, .5), ("bronze", (138, 98, 54), .45, .5, .42), ("steel", (186, 194, 212), .3, .4, .36)):
        sel = kind == mats.index(name)
        own = np.array(tint) / 255
        ratio = np.clip(colour[sel].mean(-1) / np.median(colour[sel].mean(-1)), .2, 2.2)
        colour[sel] = np.clip(own * (1 - keep + keep * ratio)[:, None], 0, .95)
        metal[sel], rough[sel] = m_, r_
    # the blade: night steel, a bright honed edge, the bramble in bronze
    steel, edge = kind == mats.index("steel"), kind == mats.index("edge")
    flat = steel & (part == names.index("scythe"))
    honed = flat & (P[:, 0] > .2) & (np.abs(N[:, 1]) < .97)
    colour[flat] = np.where(honed[flat][:, None], colour[flat] * 1.05, colour[flat] * np.array((.25, .245, .29)))
    sel = np.nonzero((flat | (edge & (part == names.index("scythe")))) & (P[:, 0] < -.5) & (np.abs(N[:, 1]) > .5))[0]
    got = look_up(picture("art_warden_blade.png"), *blade_at(P[sel]))
    a = got[:, 3:]
    colour[sel] = colour[sel] * (1 - a) + got[:, :3]
    metal[flat], rough[flat] = .35, .5
    metal[edge], rough[edge] = .35, .38
    for key, value in (("color", colour), ("metalness", metal), ("roughness", rough), ("emissive", glow)):
        px = np.zeros((size, size, 3), np.float32)
        px[on] = np.clip(value, 0, 1)
        images[key] = pbr.save_png(os.path.join(OUT, f"straight_warden_{key}.png"), pbr.bleed(px, on, 8))
    return images


def warden(args):
    import bpy
    import pbr
    import warden_bake as WB
    import warden_set as W
    from mathutils import Matrix, Vector
    rgb = pbr.rgb
    bpy.ops.wm.read_factory_settings(use_empty=True)
    W.BUDS.clear()
    W.PARTS = PARTS
    c = pbr.Creature("WardenStraight", "warden", (0, 0, 0), (0, -1, 0))
    for name, surface, colour in (
            ("steel", "forged", W.STEEL), ("edge", "forged", rgb(206, 214, 230)), ("iron", "forged", W.IRON), ("bronze", "gold", W.BRONZE), ("gold", "gold", W.GOLD),
            ("root", "rootwood", W.WINE), ("leather", "leather", rgb(62, 42, 32)), ("wrap", "leather", rgb(34, 26, 24)),
            ("thorn", "horn", W.THORN), ("bud", "flesh", W.BUD), ("veil", "cloth", rgb(132, 42, 50)), ("string", "cloth", rgb(214, 204, 178)),
            ("heart", "wood", W.HEART), ("board", "wood", W.BOARD)):
        c.material(name, surface, colour)
    for part in PARTS:
        s = build(c, part, "warden")
        if part == "scythe":
            scythe_roots(s, c, W)
        else:
            umbrella_roots(s, c, W, part == "umbrella_open")
    # apart for the bake, so the meshes do not shade each other
    off = {p: Vector((i * 14.0, 0, 0)) for i, p in enumerate(PARTS)}
    for part, pieces in c.parts.items():
        d = off[part]
        for q in pieces:
            q["shape"] = ([tuple(Vector(v) + d) for v in q["shape"][0]], q["shape"][1])
            if "path" in q:
                q["path"] = [tuple(Vector(v) + d) for v in q["path"]]
    buds = [(p, Vector(b) + off[p], w, long) for p, b, w, long in W.BUDS]
    obs, bad = {}, []
    for part in PARTS:
        obs[part], _ = pbr.build_part(c, part, c.parts[part])
        checked(part, obs[part], bad)
        shares(c, obs[part], part)
    size = 1024 if "--fast" in args else 2048
    unwrap(obs)
    images, fill = WB.bake(c, obs, size, OUT, "straight_warden", buds, (), WB.sources())
    images = overlay(c, obs, size, off, images)
    print("CHECK atlas", size, round(fill, 2), "BAD", sum(1 for b in bad if b))
    mat = pbr.pbr_material("straight_warden", images)
    for part, o in obs.items():
        o.data.materials.clear()
        o.data.materials.append(mat)
        for f in o.data.polygons:
            f.material_index = 0
        o.data.transform(Matrix.Translation(-off[part]))
    names = dict(scythe="HW_scythe_warden", umbrella="HW_umbrella_warden", umbrella_open="HW_umbrella_warden_open")
    meta = {names[p]: m for p, m in W.meta(obs).items()}
    for part, o in obs.items():
        o.name = names[part]
        print("CHECK SIZE", o.name, meta[o.name]["size"], meta[o.name]["at"], meta[o.name]["tris"])
    if "--export" in args:
        ship(list(obs.values()), W.TO_EXPORT, os.path.join(OUT, "Straight2027Warden.fbx"))
        with open(os.path.join(OUT, "meta_warden.json"), "w") as f:
            json.dump(meta, f, indent=1)
    for im in images.values():
        im.pack()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "straight_warden.blend"), compress=True)


# ============================================================================== the note and the rows

def lua_row(m, texture):
    num = lambda x: "0" if abs(x) < 5e-5 else f"{x:.4f}".rstrip("0").rstrip(".")
    nums = lambda v: "{ " + ", ".join(num(x) for x in v) + " }"
    parts = [f'mesh = "{m["name"]}{SUFFIX}"', f'size = {nums(m["size"])}', f'at = {nums(m["at"])}']
    if m.get("glow"):
        parts.append("glow = true")
    elif texture:
        parts.append(f'texture = "rbxassetid://<{texture}>"')
    if "umbrella" in m["name"]:
        parts.append('form = "open"' if "_open" in m["name"] else 'form = "closed"')
    parts.append("full = true")
    return "{ " + ", ".join(parts) + " }"


def listing():
    rel = os.path.relpath(OUT, os.path.dirname(ART)).replace("\\", "/")
    out = {"space": "x = kit y, y = kit x, z = -kit z; the hand at 0, the tip on -z",
           "note": "pivot and grip are the hand (0,0,0); place a MeshPart at GRIP * CFrame.new(at). Not uploaded",
           "meshes": {}}
    metas = {}
    for meta_file, fbx in (("meta.json", "Straight2027.fbx"), ("meta_warden.json", "Straight2027Warden.fbx")):
        with open(os.path.join(OUT, meta_file)) as f:
            meta = json.load(f)
        for name, m in meta.items():
            row = {"file": f"{rel}/{fbx}", "size": m["size"], "at": m["at"], "tris": m["tris"], "pivot": [0, 0, 0],
                   "grip": [0, 0, 0], "tip": [0, 0, round(m["at"][2] - m["size"][2] / 2, 4)]}
            if name.endswith("_Glow"):
                row["glow"] = True
            elif "warden" in name:
                have = lambda k: f"{rel}/straight_warden_{k}.png" if os.path.exists(os.path.join(OUT, f"straight_warden_{k}.png")) else None
                row["maps"] = {"color": have("colorglow") or have("color"), "normal": have("normal"),
                               "roughness": have("roughness"), "metalness": have("metalness"), "glow": have("glowmask")}
            else:
                row["maps"] = {"color": f"{rel}/{name}{SUFFIX}.png"}
            out["meshes"][name] = row
            metas[name] = dict(row, name=name)
    with open(os.path.join(HERE, "straight_2027.json"), "w", newline="\n") as f:
        json.dump(out, f, indent=1)
    rows(metas, rel)
    print("wrote straight_2027.json and ROWS.md", len(out["meshes"]))


def rows(metas, rel):
    files = [("Model", f"{rel}/Straight2027.fbx"), ("Model", f"{rel}/Straight2027Warden.fbx")]
    files += [("Image", m["maps"]["color"]) for t in TIERS for n, m in metas.items()
              if n.split("_")[2] == t and not m.get("glow")]
    sheet = metas["HW_scythe_warden"]["maps"]
    files += [("Image", p) for p in sheet.values() if p]
    text = ["# Rows for the straight scythe and umbrella (2027-01-01). Nothing is uploaded.", "",
            f"Templates are named `<mesh>{SUFFIX}`, so the `_n31` ones stay as they are. Put the asset id of the map where",
            "`<file.png>` stands. Mesh ids come from the two FBX models.", "", "## Upload order", ""]
    text += [f"{i}. {k} `{p}`" for i, (k, p) in enumerate(files, 1)]
    text += ["", "## Data/HeldWeapons", "", "```lua", "HeldWeapons.edges.scythe = { 3, 6.1 }",
             "HeldWeapons.edges.umbrella = { 2, 5.6 }"]
    for kind in ("scythe", "umbrella"):
        text += ["", f"HeldWeapons.night.{kind} = {{"]
        for tier in TIERS:
            text.append(f"\t{tier} = {{")
            names = [f"HW_{kind}_{tier}", f"HW_{kind}_{tier}_Glow", f"HW_{kind}_{tier}_open", f"HW_{kind}_{tier}_open_Glow"]
            for n in names:
                if n in metas:
                    text.append(f"\t\t{lua_row(metas[n], None if metas[n].get('glow') else os.path.basename(metas[n]['maps']['color']))},")
            text.append("\t},")
        text.append("}")
    text += ["```", "", "## Data/SetWeapons (warden)", "",
             "One new PBR sheet `straight` for the three meshes: " + ", ".join(f"{k} = `{os.path.basename(v)}`" for k, v in sheet.items() if v) + ".",
             "", "```lua"]
    text += [f'HW_{n}_warden{o}{SUFFIX} = "straight",' for n, o in (("scythe", ""), ("umbrella", ""), ("umbrella", "_open"))]
    for kind, names in (("scythe", ["HW_scythe_warden"]), ("umbrella", ["HW_umbrella_warden", "HW_umbrella_warden_open"])):
        text += ["", f"SetWeapons.night.{kind} = {{", "\twarden = {"]
        text += [f"\t\t{lua_row(metas[n], None)}," for n in names]
        text += ["\t},", "}"]
    text += ["```", "", "## Glow", "",
             "fae: the `_Glow` meshes, Neon in the held weapons' glow colour (90, 222, 226), no map. warden: the glow mask",
             "of the sheet (red buds).", "", "## Sizes and triangles", "", "| mesh | size | at | tris |", "|---|---|---|---|"]
    text += [f"| {n} | {m['size']} | {m['at']} | {m['tris']} |" for n, m in metas.items()]
    with open(os.path.join(OUT, "ROWS.md"), "w", newline="\n") as f:
        f.write("\n".join(text) + "\n")


if __name__ == "__main__":
    if "--" in sys.argv:
        args = sys.argv[sys.argv.index("--") + 1:]
        dict(std=std, warden=warden)[args[0]](args)
    elif sys.argv[1] == "json":
        listing()
    else:
        import importlib.util
        spec = importlib.util.spec_from_file_location("mobbuild", os.path.join(ART, "mobs", "build.py"))
        build = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(build)
        os.makedirs(OUT, exist_ok=True)
        build.blender(os.path.abspath(__file__), sys.argv[1:], keep=("CHECK", "!!", "set "))
        if sys.argv[1] == "warden":
            subprocess.run(["/mnt/e/tools/fae-py/bin/python3", os.path.join(ART, "mobs", "glow.py"), "../straight_weapons"], check=True)
