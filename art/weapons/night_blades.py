"""Katana with scabbard (Umbral), dual blades and spear, in the wood, iron, fae and warden looks.

    python3 art/weapons/night_blades.py [--fast]      wood, iron, fae: model, check, bake, FBX (--fast: no bake, no FBX;
                                                      --only spear: bake those maps only)
    python3 art/weapons/night_blades.py --warden [--fast]   the warden set (night_blades_warden.py), one PBR atlas
    python3 art/weapons/night_blades.py --json        art/weapons/night_blades.json out of the two meta files

Kit space and export turn are those of art/held_weapons.py: the hand at the origin, the weapon along +z, edges along x
(+x is the side that cuts), flats facing y. Roblox gets (kit y, kit x, -kit z)."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out", "night_blades")
WORK = os.path.join(ART, "out", "work", "night31", "models", "blades")
JSON = os.path.join(HERE, "night_blades.json")
TIERS = ("wood", "iron", "fae")
TAU = math.tau
sys.dont_write_bytecode = True

# name -> (grip points in kit z: right hand, then where the second hand goes), (tip in kit x, z)
POINTS = {
    "katana": dict(grip=[0.0, -0.55], tip=(-0.59, 5.2)),
    "katana_sheath": dict(grip=[0.0], tip=(-0.59, 5.36), mouth=0.74),
    "dual_blades": dict(grip=[0.0], tip=(-0.1, 4.2)),
    "dual_blades_off": dict(grip=[0.0], tip=(0.1, 4.2)),
    "spear": dict(grip=[0.0, 1.95], tip=(0.0, 5.5)),
}


def helpers():
    """held_weapons.py's mesh helpers, tier tables and checks, without running its build."""
    ns = {"__file__": os.path.join(ART, "held_weapons.py"), "__name__": "night_held"}
    sys.path.insert(0, ART)
    exec(compile(open(ns["__file__"]).read(), ns["__file__"], "exec"), ns)
    # the two umbral colours of Data/Races.luau
    ns["PAL"].update({"paint_violet": (128, 108, 214), "paint_shade": (62, 60, 78)})
    return ns


H = None


def V(*p):
    return H["V"](*p)


def interp(rows, u):
    if u <= rows[0][0]:
        return rows[0][1]
    for (a, x), (b, y) in zip(rows, rows[1:]):
        if u <= b:
            return x + (y - x) * (u - a) / (b - a)
    return rows[-1][1]


def arc(p, mat, centre, radius, a0, a1, width, thick, n=18, plane="xz", tilt=0.0):
    """A crescent: a flat band along an arc, width(u) across it in its plane and thick(u) through it."""
    rings = []
    for i in range(n + 1):
        u = i / n
        a = a0 + (a1 - a0) * u
        c, s = math.cos(a), math.sin(a)
        w, t = max(width(u), 0.008) / 2, max(thick(u), 0.008) / 2
        ring = []
        for r, side in ((radius + w, 0), (radius, t), (radius - w, 0), (radius, -t)):
            if plane == "xz":
                ring.append((centre[0] + c * r, centre[1] + side, centre[2] + s * r))
            else:
                ring.append((centre[0] + c * r, centre[1] + s * r, centre[2] + side))
        rings.append(ring)
    p.rings(mat, rings, True, True)


def spike(t):
    return lambda u: t * (1 - u ** 1.6) + 0.01


def belly(t):
    return lambda u: t * math.sin(math.pi * min(max(u, 0.04), 0.96)) ** 0.6


def strands(p, mat, z, r0, r1, length, n, rad, turn=0.0, jag=0.14):
    """A tassel: cords from a ring round the shaft, flaring out and hanging towards the butt."""
    for i in range(n):
        a = i / n * TAU + turn
        d = V(math.cos(a), math.sin(a), 0)
        ln = length * (1.0 - jag * ((i * 7) % 4) / 3)
        pts = H["bez"](d * r0 + V(0, 0, z), d * (r1 * 1.15) + V(0, 0, z - ln * 0.22), d * r1 + V(0, 0, z - ln), 7)
        p.tube(mat, pts, [rad * 0.8, rad, rad, rad * 0.95, rad * 0.85, rad * 0.65, rad * 0.45, 0.012], 5)


def bound(p, z0, z1, r, core, band, n):
    """A leather-bound grip: a core with flat turns lying on it. The cords of wrapped_grip stand proud like a spring."""
    p.lathe(core, [(r * 0.92, z0), (r, z0 + 0.04), (r, z1 - 0.04), (r * 0.92, z1)], 10)
    step = (z1 - z0 - 0.08) / n
    for i in range(n):
        z = z0 + 0.04 + step * (i + 0.5)
        p.lathe(band, [(r * 0.96, z - step * 0.36), (r * 1.09, z - step * 0.24), (r * 1.09, z + step * 0.24),
                       (r * 0.96, z + step * 0.36)], 10)


# ============================================================================== katana

KAT_Z0, KAT_TIP = 0.72, 5.2
KAT_HALF = 0.15
KAT_POINT = 0.925       # where the small point starts, along the blade


def kat_bend(z):
    """How far the katana leans to its spine at this height (kit x, negative)."""
    u = min(max((z - KAT_Z0) / (KAT_TIP - KAT_Z0), 0), 1.06)
    return -0.50 * u ** 2


def katana(tier):
    Piece, T, rotx, roty = (H[k] for k in ("Piece", "T", "rotx", "roty"))
    p = Piece(f"HW_katana_{tier}")
    m = H["MATS"][tier]
    L = KAT_TIP - KAT_Z0
    half = KAT_HALF + (0.015 if tier == "wood" else 0)

    def w(u):
        if u <= KAT_POINT:
            return interp([(0, half), (0.6, half * 0.9), (KAT_POINT, half * 0.86)], u)
        return half * 0.86 * max(1 - ((u - KAT_POINT) / (1 - KAT_POINT)) ** 1.8, 0.0) ** 0.8

    def cx(u):
        z = KAT_Z0 + L * u
        # the point sits towards the spine: the edge sweeps up to meet it
        return kat_bend(z) - (max(half * 0.86 - w(u), 0) * 0.7 if u > KAT_POINT else 0)
    if tier == "wood":
        p.blade(L, w, lambda u: 0.072 - 0.016 * u, z0=KAT_Z0, n=56, e=0.2, single=True, flat=m["flat"],
                edge="wood_haft", ful="wood_dark", cx=cx)
        for z in (1.02, 1.24):
            p.box("cloth_linen", (half * 2.14, 0.2, 0.11), (kat_bend(z), 0, z), bevel=0.02)
    else:
        p.blade(L, w, lambda u: 0.056 - 0.02 * u, z0=KAT_Z0, n=64, e=0.42 if tier == "iron" else 0.46, single=True,
                flat=m["flat"], edge=m["edge"], ful=m["ful"], cx=cx,
                fuller=lambda u: (0.034, 0.018) if 0.04 < u < 0.7 else None)
    # habaki, the collar that seats the blade
    hab = {"wood": "cloth_leather", "iron": "metal_iron", "fae": "metal_gold"}[tier]
    p.box(hab, (half * 2.3, 0.19 if tier == "wood" else 0.15, 0.2), (0, 0, KAT_Z0 + 0.06), bevel=0.035, seg=2)
    # the guard: a moon ring with a crescent left standing inside it
    gz = 0.66
    if tier == "wood":
        p.lathe(m["fit"], [(0.0, gz - 0.06), (0.26, gz - 0.06), (0.3, gz - 0.02), (0.3, gz + 0.03), (0.25, gz + 0.06), (0.0, gz + 0.06)], 12)
        for a in (0.5, 2.6, 3.7, 5.8):
            p.lathe("metal_iron", [(0.0, -0.09), (0.04, -0.08), (0.04, 0.08), (0.0, 0.09)], 6, T(math.cos(a) * 0.2, math.sin(a) * 0.2, gz))
    else:
        metal = m["fit"]
        p.torus(metal, 0.3, 0.046, 32, 8, T(0, 0, gz))
        arc(p, metal, (-0.04, 0, gz), 0.18, math.radians(50), math.radians(310), belly(0.18), lambda u: 0.085, plane="xy")
        p.lathe(metal, [(0.0, gz - 0.07), (0.13, gz - 0.065), (0.13, gz + 0.065), (0.0, gz + 0.07)], 14)
        p.box(metal, (0.26, 0.1, 0.085), (0.18, 0, gz), bevel=0.02)
        if tier == "fae":
            p.torus("metal_cream", 0.3, 0.02, 32, 6, T(0, 0, gz + 0.052))
            for a in range(4):
                an = a * TAU / 4 + TAU / 8
                p.star("metal_gold", 0.1, 0.035, 4, 0.05, 0.02, T(math.cos(an) * 0.33, math.sin(an) * 0.33, gz) @ rotx(math.pi / 2))
    # grip: fuchi, dark wrap, kashira
    z0, z1 = -0.8, 0.58
    r = 0.122
    core = "wood_dark" if tier == "wood" else "cloth_cord"
    p.lathe(core, [(r * 0.9, z0), (r, z0 + 0.04), (r * 0.93, (z0 + z1) / 2), (r, z1 - 0.04), (r * 0.9, z1)], 12, squash=1.18)
    if tier == "wood":
        for i in range(5):
            z = z0 + 0.2 + i * 0.23
            p.lathe("cloth_leather", [(r * 0.97, z - 0.055), (r * 1.09, z), (r * 0.97, z + 0.055)], 12, squash=1.18)
    else:
        mark = "cloth_linen" if tier == "iron" else "metal_gold"
        for i in range(5):
            z = z0 + 0.19 + i * 0.235
            for y in (-1, 1):
                p.star(mark, 0.1, 0.075, 2, 0.022, 0.006, T(0, y * r * 0.97, z))
    for z in (z1 + 0.02, z0 - 0.01):
        p.lathe(m["fit"], [(0.11, z - 0.07), (0.148, z - 0.035), (0.148, z + 0.035), (0.11, z + 0.07)], 12, squash=1.18)
    p.lathe(m["fit"], [(0.0, z0 - 0.2), (0.11, z0 - 0.17), (0.14, z0 - 0.04), (0.0, z0 - 0.02)], 10, squash=1.18)
    if tier == "fae":
        # the single gem of the guard, on the collar below the ring, one face each side
        p.box("metal_gold", (0.2, 0.3, 0.12), (0, 0, 0.56), bevel=0.04)
        for y, a in ((-1, math.pi / 2), (1, -math.pi / 2)):
            p.gem("Glow", 0.07, 0.05, 6, T(0, y * 0.17, 0.56) @ rotx(a))
        p.star("metal_gold", 0.15, 0.055, 4, 0.06, 0.03, T(0, 0, z0 - 0.24))
    # a wrist cord off the kashira in the race hue: it moves the eye to the grip
    if tier != "wood":
        cord = "paint_violet"
        p.tube(cord, [(0.05, 0, z0 - 0.14), (0.2, 0.03, z0 - 0.3), (0.2, 0.0, z0 - 0.55), (0.1, -0.02, z0 - 0.72)],
               [0.035, 0.035, 0.035, 0.03], 6)
        p.lathe(cord, [(0.02, z0 - 1.0), (0.085, z0 - 0.92), (0.05, z0 - 0.75), (0.03, z0 - 0.68)], 8, T(0.1, -0.02, 0))
    return p


def katana_sheath(tier):
    """The saya in the katana's own space, so that sheathed is both meshes at one CFrame."""
    Piece, T, rotx = (H[k] for k in ("Piece", "T", "rotx"))
    p = Piece(f"HW_katana_sheath_{tier}")
    body = {"wood": "wood_dark", "iron": "paint_shade", "fae": "paint_shade"}[tier]
    fit = {"wood": "cloth_linen", "iron": "metal_iron", "fae": "metal_gold"}[tier]
    z0, z1 = 0.74, 5.34

    def ring(z, a, b, n=14):
        return [(kat_bend(z) + math.cos(k / n * TAU) * a, math.sin(k / n * TAU) * b, z) for k in range(n)]

    def loft(mat, rows, steps=1):
        rings = []
        for (za, a, b), (zb, c, d) in zip(rows, rows[1:]):
            for i in range(steps):
                t = i / steps
                rings.append(ring(za + (zb - za) * t, a + (c - a) * t, b + (d - b) * t))
        rings.append(ring(*rows[-1]))
        p.rings(mat, rings, True, True)
    loft(body, [(z0, 0.196, 0.1), (2.0, 0.188, 0.095), (3.4, 0.18, 0.092), (4.6, 0.17, 0.09), (5.05, 0.155, 0.084), (z1, 0.092, 0.066)], 6)
    # mouth, end cap
    loft(fit, [(z0 - 0.02, 0.224, 0.124), (z0 + 0.16, 0.22, 0.12)])
    loft(fit, [(z1 - 0.34, 0.176, 0.099), (z1 - 0.1, 0.14, 0.092), (z1 + 0.06, 0.05, 0.046)])
    if tier == "wood":
        for z in (1.6, 3.0, 4.2):
            loft("cloth_linen", [(z, 0.205, 0.112), (z + 0.16, 0.203, 0.11)])
    else:
        for z in (1.28, 1.95):
            loft(fit, [(z, 0.21, 0.115), (z + 0.09, 0.208, 0.113)])
    # sageo: the violet cord bound under the mouth, a knot and two hanging ends
    cord = "cloth_leather" if tier == "wood" else "paint_violet"
    for i in range(5):
        z = 1.38 + i * 0.105
        loft(cord, [(z, 0.214, 0.118), (z + 0.075, 0.214, 0.118)])
    p.box(fit, (0.14, 0.1, 0.24), (kat_bend(1.6) + 0.22, 0, 1.64), bevel=0.04)
    for dx, ln, y in ((0.1, 1.25, -0.06), (-0.06, 0.95, 0.06)):
        x = kat_bend(1.7) + 0.22
        p.tube(cord, H["bez"]((x, y, 1.68), (x + 0.42 + dx, y, 1.9), (x + 0.2 + dx, y, 1.68 + ln), 9), [0.045] * 9 + [0.02], 6)
    if tier == "fae":
        for z in (2.7, 3.55, 4.4):
            for y in (-1, 1):
                p.star("metal_gold", 0.14 - (z - 2.7) * 0.02, 0.045, 4, 0.03, 0.02, T(kat_bend(z), y * 0.094, z))
    return p


# ============================================================================== dual blades

def dual(tier, left):
    Piece, T, rotx = (H[k] for k in ("Piece", "T", "rotx"))
    p = Piece(f"HW_dual_blades{'_off' if left else ''}_{tier}")
    m = H["MATS"][tier]
    s = -1 if left else 1       # which side the guard's long horn sits on; the two blades mirror each other
    z0, tip = 0.68, 4.2
    L = tip - z0

    def w(u):
        base = interp([(0, 0.215), (0.14, 0.175), (0.62, 0.285), (0.76, 0.27), (1.0, 0.0)], u)
        if u > 0.76:
            base = 0.27 * (1 - ((u - 0.76) / 0.24) ** 1.5) ** 0.85
        return base + 0.004

    def cx(u):
        return s * (0.07 * math.sin(math.pi * u) - 0.1 * u ** 3)
    if tier == "wood":
        p.blade(L, lambda u: w(u) * 0.98 if u < 0.93 else w(0.93), lambda u: 0.085, z0=z0, n=22, e=0.2, flat=m["flat"],
                edge=m["edge"], ful="wood_dark" if not left else "wood_oak", cx=cx,
                fuller=lambda u: (0.05, 0.025) if 0.06 < u < 0.78 else None)
        for z in (1.02, 1.2):
            p.box("cloth_leather" if not left else "cloth_linen", (0.42, 0.21, 0.09), (cx((z - z0) / L), 0, z), bevel=0.02)
    else:
        # one dark blade and one pale: the pair reads as two different swords across the arena
        flat = ("metal_iron" if not left else "metal_steel")
        ful = ("metal_forgedful" if not left else "metal_fuller")
        if tier == "fae" and not left:
            flat, ful = "paint_shade", "metal_fuller"
        p.blade(L, w, lambda u: 0.062 - 0.024 * u, z0=z0, n=38, e=0.34, flat=flat, edge=m["edge"], ful=ful, cx=cx,
                fuller=lambda u: (0.06, 0.028) if 0.04 < u < 0.72 else None)
    # half a moon of a guard: the long horn climbs one side, a short spur drops on the other
    gz = 0.64
    metal = m["fit"]
    R = 0.52
    a0 = math.radians(-90)
    if left:
        arc(p, metal, (0, 0, gz + R), R, math.radians(270), math.radians(150), lambda u: 0.21 * (1 - u ** 1.5) + 0.01, spike(0.17))
    else:
        arc(p, metal, (0, 0, gz + R), R, a0, math.radians(30), lambda u: 0.21 * (1 - u ** 1.5) + 0.01, spike(0.17))
    arc(p, metal, (0, 0, gz - 0.3), 0.3, math.radians(90), math.radians(90 + 100 * s), lambda u: 0.17 * (1 - u) + 0.01, spike(0.14), n=10)
    p.box(metal, (0.3, 0.2, 0.22), (0, 0, gz), bevel=0.05, seg=2)
    if tier == "fae":
        tail = (math.radians(150) if left else math.radians(30))
        p.star("metal_cream", 0.12, 0.045, 4, 0.05, 0.03, T(math.cos(tail) * R, 0, gz + R + math.sin(tail) * R))
        for y, a in ((-1, math.pi / 2), (1, -math.pi / 2)):
            p.gem("Glow", 0.065, 0.045, 6, T(0, y * 0.12, gz) @ rotx(a))
    elif tier == "iron":
        for y in (-1, 1):
            p.gem("paint_red" if not left else "paint_cream", 0.06, 0.04, 6, T(0, y * 0.11, gz) @ rotx(-y * math.pi / 2))
    z_a, z_b = -0.6, 0.53
    core, cord = ("cloth_linen", "cloth_leather") if left else ("cloth_leather", "cloth_cord")
    if tier == "fae":
        cord = "metal_gold"
    if tier == "wood":
        bound(p, z_a, z_b, 0.115, "wood_dark" if not left else "wood_haft", "cloth_leather" if not left else "cloth_linen", 5)
    else:
        bound(p, z_a, z_b, 0.112, core, cord, 6)
    H["collar"](p, metal, z_b, 0.135)
    H["collar"](p, metal, z_a, 0.135)
    if left:
        # a ring pommel
        p.torus(metal, 0.14, 0.045, 18, 7, T(0, 0, z_a - 0.19) @ rotx(math.pi / 2))
    else:
        H["pommel"](p, tier, z_a - 0.02, 0.095)
    return p


# ============================================================================== spear

def spear(tier):
    Piece, T, rotx, roty = (H[k] for k in ("Piece", "T", "rotx", "roty"))
    p = Piece(f"HW_spear_{tier}")
    m = H["MATS"][tier]
    shaft = "wood_oak" if tier == "wood" else "wood_haft"
    p.lathe(shaft, [(0.12, -2.78), (0.145, -2.6), (0.14, 1.0), (0.135, 3.45)], 10)
    # the butt: a pointed cap
    if tier == "wood":
        p.lathe("wood_dark", [(0.0, -2.98), (0.13, -2.86), (0.15, -2.7), (0.13, -2.62)], 10)
    else:
        p.lathe(m["fit"], [(0.0, -3.02), (0.09, -2.86), (0.165, -2.7), (0.17, -2.6), (0.125, -2.52)], 10)
        p.lathe(m["trim"], [(0.13, -2.45), (0.165, -2.41), (0.13, -2.37)], 10)
    for a, b in ((-0.6, 0.6), (1.45, 2.4)):
        if tier == "wood":
            bound(p, a, b, 0.152, "wood_dark", "cloth_leather", 4)
        else:
            bound(p, a, b, 0.152, "cloth_leather", "cloth_cord" if tier == "iron" else "metal_gold", 4)
        H["collar"](p, m["fit"], a, 0.17)
        H["collar"](p, m["fit"], b, 0.17)
    z0, tip = 3.68, 5.5
    L = tip - z0
    half = interp

    def w(u):
        return half([(0, 0.14), (0.14, 0.34), (0.3, 0.42), (0.5, 0.36), (0.75, 0.22), (0.9, 0.11), (1.0, 0.0)], u) + 0.004
    if tier == "wood":
        p.blade(L, lambda u: w(u) * 0.82 if u < 0.92 else w(0.92) * 0.82, lambda u: 0.11 - 0.03 * u, z0=z0, n=20, e=0.2,
                flat=m["flat"], edge=m["edge"], ful="wood_dark", fuller=lambda u: (0.05, 0.025) if 0.08 < u < 0.7 else None)
        p.lathe(m["fit"], [(0.12, 3.3), (0.18, 3.4), (0.17, 3.72), (0.13, 3.8)], 10)
        for s in (1, -1):
            p.box("wood_dark", (0.55, 0.17, 0.17), (s * 0.32, 0, 3.56), bevel=0.05)
            p.box("cloth_leather", (0.1, 0.21, 0.21), (s * 0.2, 0, 3.56), bevel=0.03)
        for z in (3.34, 3.5, 3.66):
            p.lathe("cloth_linen", [(0.175, z - 0.05), (0.2, z), (0.175, z + 0.05)], 10)
        # rag strips where the tassel would hang
        strands(p, "cloth_linen", 3.42, 0.14, 0.28, 0.46, 9, 0.05, jag=0.35)
        return p
    p.blade(L, w, lambda u: 0.085 - 0.045 * u, z0=z0, n=34, e=0.36, flat=m["flat"], edge=m["edge"], ful=m["ful"],
            fuller=lambda u: (0.07, 0.035) if 0.05 < u < 0.68 else None)
    # socket
    p.lathe(m["fit"], [(0.12, 3.22), (0.2, 3.34), (0.155, 3.5), (0.17, 3.66), (0.13, 3.86)], 12)
    # the two crescent wings, out and then up
    for s in (1, -1):
        cxw = s * 0.44
        a0, a1 = (math.radians(200), math.radians(350)) if s > 0 else (math.radians(-20), math.radians(-170))
        arc(p, m["fit"] if tier == "fae" else m["flat"], (cxw, 0, 3.78), 0.37, a0, a1, lambda u: 0.22 * (1 - u ** 1.7) + 0.01, spike(0.11), n=14)
    if tier == "fae":
        p.lathe(m["trim"], [(0.19, 3.34), (0.225, 3.38), (0.19, 3.42)], 12)
        for y, a in ((-1, math.pi / 2), (1, -math.pi / 2)):
            p.star("metal_gold", 0.19, 0.07, 4, 0.05, 0.03, T(0, y * 0.16, 3.66))
            p.gem("Glow", 0.065, 0.05, 6, T(0, y * 0.205, 3.66) @ rotx(a))
    # the tassel: what makes a twirl readable
    main = "cloth_red"
    p.lathe(main, [(0.16, 3.2), (0.23, 3.3), (0.21, 3.42), (0.15, 3.52)], 14)
    strands(p, main, 3.42, 0.18, 0.28, 0.44, 20, 0.044, jag=0.36)
    strands(p, "cloth_linen" if tier == "fae" else main, 3.42, 0.15, 0.21, 0.38, 11, 0.042, turn=0.2, jag=0.3)
    return p


def build(tier):
    return [katana(tier), katana_sheath(tier), dual(tier, False), dual(tier, True), spear(tier)]


# ============================================================================== checks, meta, bake, export

def meta_of(objs):
    out = {}
    for ob in objs:
        lo, hi = H["bounds"](ob)
        c, s = (lo + hi) / 2, hi - lo
        mean = sum((v.co for v in ob.data.vertices), V(0, 0, 0)) / len(ob.data.vertices) - c
        r = H["roblox"]
        out[ob.name] = {"at": [round(x, 4) for x in r(c)], "size": [round(s[1], 4), round(s[0], 4), round(s[2], 4)],
                        "tris": sum(len(q.vertices) - 2 for q in ob.data.polygons), "mean": [round(x, 4) for x in r(mean)],
                        "glow": ob.name.endswith("_Glow")}
    return out


def main(fast, only=None):
    """only: bake just the meshes with this in their name, the other maps stay as they are."""
    global H
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    H = helpers()
    os.makedirs(OUT, exist_ok=True)
    coll = H["get_coll"]()
    meta, bad = {}, 0
    allobjs = []
    for tier in TIERS:
        for piece in build(tier):
            objs = H["make"](piece, coll)
            floating = H["kit_check"].floating(objs, grounded=False)
            for ob in objs:
                rep = H["kit_check"].report(ob, grounded=False, alone=False)
                if rep["coplanar_pairs"]:
                    print("!! COPLANAR", ob.name, rep["coplanar_pairs"], [d.get("at") for d in rep["coplanar_top"][:3]])
                if rep["inside_out"] or rep["zero_area_faces"]:
                    print("!! SHADE", ob.name, rep["inside_out"], rep["zero_area_faces"])
                    bad += 1
                print("mob check", ob.name, rep["tris"], "tris")
            if not floating.get("ok"):
                print("!! FLOAT", piece.name, floating.get("groups"), [(f["object"], f["bbox"]) for f in floating["floating_top"][:4]])
                bad += 1
            meta.update(meta_of(objs))
            allobjs.append(objs)
    print("mob BAD", bad)
    if not fast:
        for objs in allobjs:
            ob = objs[0]
            if only and only not in ob.name:
                continue
            r = H["kit_bake"].bake(ob, os.path.join(OUT, f"{ob.name}.png"), res=512, samples=24, ao_distance=0.5, bevel_radius=0.03)
            meta[ob.name]["texels_per_stud"] = r.get("texels_per_stud")
            print("mob bake", ob.name, r.get("texels_per_stud"))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "night_blades.blend"), compress=True)
    if not fast:
        for ob in coll.objects:
            ob.data.transform(H["TO_EXPORT"])
        for ob in coll.objects:
            ob.select_set(True)
        bpy.context.view_layer.objects.active = next(iter(coll.objects))
        bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "NightBlades.fbx"), use_selection=True, object_types={"MESH"},
                                 global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
                                 axis_forward="-Z", axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True,
                                 mesh_smooth_type="FACE", use_triangles=True, colors_type="NONE", add_leaf_bones=False,
                                 bake_anim=False, path_mode="STRIP")
    with open(os.path.join(OUT, "meta.json"), "w", newline="\n") as f:
        json.dump(meta, f, indent=1)


def write_json():
    def rb(x, z):
        return [0, round(x, 3), round(-z, 3)]

    def rel(path):
        return os.path.relpath(path, os.path.dirname(ART)).replace("\\", "/")
    meshes = {}

    def entry(name, base, tier, row, fbx, maps):
        pt = POINTS[base]
        x, z = pt["tip"]
        e = dict(type=base, tier=tier, file=rel(fbx), size=row["size"], at=row["at"], pivot=[0, 0, 0], tip=rb(x, z),
                 grip=[rb(0, g) for g in pt["grip"]], maps=maps, tris=row["tris"], mean=row["mean"])
        if "mouth" in pt:
            e["mouth"] = rb(0, pt["mouth"])
        if row.get("glow"):
            e.update(glow=True, maps={})
        meshes[name] = e
    with open(os.path.join(OUT, "meta.json")) as f:
        for name, row in json.load(f).items():
            stem = name[3:-5] if name.endswith("_Glow") else name[3:]
            base, tier = stem.rsplit("_", 1)
            entry(name, base, tier, row, os.path.join(OUT, "NightBlades.fbx"), {"color": rel(os.path.join(OUT, f"{name}.png"))})
    warden = os.path.join(OUT, "warden", "meta.json")
    if os.path.exists(warden):
        folder = os.path.dirname(warden)
        maps = {}
        for k, f in (("color", "colorglow"), ("normal", "normal"), ("roughness", "roughness"), ("metalness", "metalness"), ("glow", "glowmask")):
            path = os.path.join(folder, f"warden_blades_{f}.png")
            if os.path.exists(path):
                maps[k] = rel(path)
        maps.setdefault("color", rel(os.path.join(folder, "warden_blades_color.png")))
        with open(warden) as f:
            for base, row in json.load(f).items():
                entry(f"HW_{base}_warden", base, "warden", row, os.path.join(folder, "NightWardenBlades.fbx"), maps)
    doc = {
        "space": "weapon space of Looks.luau: the hand at 0, the tip to -z, the edge along y. size and at are studs; at is "
                 "the centre of the mesh's box, pivot the hand. No rotation in code (ItemModel).",
        "notes": [
            "dual blades: HW_dual_blades_<tier> goes in the right hand, HW_dual_blades_off_<tier> in the left (Looks.dual_blades.both "
            "would put the right one in both hands).",
            "katana_sheath: not held. Sheathed is the sheath and the katana at the same CFrame; it replaces the two parts "
            "of CharacterService.scabbard.",
            "grip[1] is the right hand, grip[2] where the second hand goes.",
        ],
        "meshes": meshes,
    }
    with open(JSON, "w", newline="\n") as f:
        json.dump(doc, f, indent=1)
    print("wrote", JSON, len(meshes), "meshes")


if __name__ == "__main__":
    if "--" in sys.argv:
        args = sys.argv[sys.argv.index("--") + 1:]
        if "--warden" in args:
            sys.path.insert(0, HERE)
            import night_blades_warden
            night_blades_warden.make("--fast" in args)
        else:
            main("--fast" in args, args[args.index("--only") + 1] if "--only" in args else None)
    elif "--json" in sys.argv:
        write_json()
    else:
        sys.path.insert(0, os.path.join(ART, "mobs"))
        import build as B
        B.blender(os.path.abspath(__file__), sys.argv[1:], keep=("mob ", "!!", "set "))
