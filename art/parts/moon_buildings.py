"""Moonmere street buildings: five enterable Kyoto-style types that break up the HouseA/B/C rows, plus mountain pines.
MShop (two-storey machiya shopfront: lattice front, pent eave, noren, goods bench, counter, upper living room),
MTerrace (two storeys, a covered outside stair inside its own footprint up to an upper door, front balcony),
MCanal (tall narrow canal house: stone ground storey, two jettied storeys, gable to the street, back balcony on stilts),
MTeahouse (long inn: wide eave on posts over a veranda, paper lantern row, noren, low tables and a counter),
MMoonTower (moon observatory: three floors, stair, open top deck with a crescent ring and a crystal orb).
Built with the Forge building helpers in art/parts/forge_buildings.py, dressed in the Moonmere palette.
Blender units, z up, origin on the ground at the footprint centre, fronts face -Y. Ground floor walking surface z = 0.3.
Marks: Door (outside the threshold, facing out), Seat, Npc, Counter; rz 0 = facing -Y.
"""
import math, random
from mathutils import Vector

MATS.clear()
MATS.update({
    "Stone": ("stone", 9, (206, 200, 210), 0.9),
    "Ashlar": ("stone", 9, (206, 200, 210), 0.9),
    "StoneDark": ("stone", 9, (150, 144, 162), 0.9),
    "AshlarDark": ("stone", 9, (150, 144, 162), 0.9),
    "BasaltLight": ("stone", 9, (150, 144, 162), 0.9),
    "Cobble": ("cobble", 8, (176, 168, 180), 0.85),
    "Plank": ("plank", 7, (190, 146, 116), 0.75),
    "Timber": ("plank", 5, (104, 74, 66), 0.75),
    "Plaster": ("@Plaster", 0, (228, 218, 200), 0.9),
    "Slate": ("slate", 8, (112, 110, 168), 0.7),
    "Bark": ("bark", 6, (150, 128, 118), 0.95),
    "Pine": ("", 0, (44, 78, 64), 1.0),
    "Sail": ("@Fabric", 0, (226, 214, 192), 0.9),
    "Cloth": ("@Fabric", 0, (52, 56, 120), 0.9),
    "ClothBlue": ("@Fabric", 0, (104, 66, 142), 0.9),
    "Iron": ("@Metal", 0, (50, 48, 62), 0.5),
    "Brass": ("@Metal", 0, (206, 170, 104), 0.4),
    "Gold": ("@Metal", 0, (226, 190, 110), 0.3),
    "Steel": ("@Metal", 0, (176, 180, 196), 0.35),
    "Coals": ("@CrackedLava", 0, (255, 140, 80), 0.8),
    "Water": ("@Glass", 0, (60, 110, 150), 0.1),
    "Glow": ("", 0, (255, 196, 132), 0.5),
    "Paper": ("", 0, (236, 182, 122), 0.6),
    "Crystal": ("", 0, (170, 128, 255), 0.3),
    "Rune": ("", 0, (120, 200, 255), 0.5),
    "Lacquer": ("", 0, (92, 54, 92), 0.5),
})
NEON.clear()
NEON.update({"Glow": 5, "Paper": 4, "Crystal": 4, "Rune": 6})

MB_SIMILAR = {"Steel": "Iron", "Brass": "Gold", "Gold": "Brass", "Ashlar": "Stone", "AshlarDark": "StoneDark", "BasaltLight": "StoneDark",
              "Sail": "Plaster", "ClothBlue": "Cloth", "Coals": "Glow", "Lacquer": "Timber", "Cobble": "Stone", "Rune": "Crystal",
              "Iron": "Timber", "Paper": "Glow", "FlowerWhite": "FlowerPink"}


def mb_merge(p, a, b):
    if a not in p.bms or a == b:
        return
    src = p.bms.pop(a)
    dst = p.bm(b)
    vmap = {}
    for v in src.verts:
        vmap[v] = dst.verts.new(v.co)
    for f in src.faces:
        try:
            dst.faces.new([vmap[v] for v in f.verts])
        except ValueError:
            pass
    src.free()


def mb_compact(p, most=12):
    while len(p.bms) > most:
        tris = {m: sum(len(f.verts) - 2 for f in bm.faces) for m, bm in p.bms.items()}
        cand = sorted((t, m) for m, t in tris.items() if m in MB_SIMILAR and MB_SIMILAR[m] in p.bms and t + tris[MB_SIMILAR[m]] < 19000)
        if not cand:
            break
        mb_merge(p, cand[0][1], MB_SIMILAR[cand[0][1]])


# ---------------------------------------------------------------- shared parts

def mb_walls(p, r, X0, X1, Y0, Y1, z0, z1, T, holes=None, braces=True):
    """timber-framed plaster walls whose outer faces are X0..X1, Y0..Y1; walls 0 front, 1 right, 2 back, 3 left.
    hole u: front x - (X0 + T/2), right y - (Y0 + T/2), back (X1 - T/2) - x, left (Y1 - T/2) - y"""
    holes = holes or {}
    a, b, c, d = X0 + T / 2, X1 - T / 2, Y0 + T / 2, Y1 - T / 2
    cs = [(a, c), (b, c), (b, d), (a, d)]
    walls = []
    for i in range(4):
        W = Wall(cs[i], cs[(i + 1) % 4])
        fb_frame(p, r, W, z0, z1, T, holes.get(i, ()), braces=braces)
        walls.append(W)
    for x, y in cs:
        p.box("Timber", (0.55, 0.55, z1 - z0 + 0.2), (x, y, (z0 + z1) / 2), bevel=0.05)
    return walls


def mb_plinth(p, r, X0, X1, Y0, Y1, top=0.55, gaps=()):
    """dressed stone base course round the outer wall faces; gaps are front x ranges left open (doorways)"""
    for (xa, ya), (xb, yb) in (((X0, Y0), (X1, Y0)), ((X1, Y0), (X1, Y1)), ((X1, Y1), (X0, Y1)), ((X0, Y1), (X0, Y0))):
        W = Wall((xa, ya), (xb, yb))
        front = ya == Y0 and yb == Y0
        u = -0.2
        while u < W.L + 0.2 - 0.05:
            w = min(r.uniform(1.6, 2.8), W.L + 0.2 - u)
            q = W.at(u + w / 2, 0.05, 0)
            if not (front and any(g0 - 0.1 < q.x < g1 + 0.1 for g0, g1 in gaps)):
                p.box("StoneDark" if r.random() < 0.6 else "Stone", (w - 0.06, 0.75, top + 1.6), W.at(u + w / 2, 0.05, (top - 1.6) / 2), rz=W.ang, bevel=0.1, jitter=0.03, rng=r)
            u += w


def mb_koshi(p, W, u0, u1, z0, z1, t, glow=True, step=0.26):
    """kyo-koshi lattice: fine vertical slats over a paper screen, filling an opening (u0, u1, z0, z1) of wall W"""
    L = u1 - u0
    if glow:
        p.box("Glow", (L, 0.08, z1 - z0), W.at((u0 + u1) / 2, 0.05, (z0 + z1) / 2), rz=W.ang)
    else:
        p.box("Sail", (L, 0.08, z1 - z0), W.at((u0 + u1) / 2, 0.05, (z0 + z1) / 2), rz=W.ang)
    v = -(t / 2 + 0.06)
    n = max(2, int(L / step))
    for k in range(n + 1):
        u = u0 + L * k / n
        p.box("Timber", (0.09, 0.12, z1 - z0), W.at(u, v, (z0 + z1) / 2), rz=W.ang)
    for zz in (z0 + 0.06, z1 - 0.06, z0 + (z1 - z0) * 0.72):
        p.box("Timber", (L + 0.1, 0.16, 0.12), W.at((u0 + u1) / 2, v - 0.02, zz), rz=W.ang)
    p.solid((L, t + 0.1, z1 - z0), W.at((u0 + u1) / 2, 0, (z0 + z1) / 2), rz=W.ang)


def mb_noren(p, x, y, top, w=3.2, drop=1.3, mat="Cloth", crest=True):
    """split shop curtain hung on a rod across a doorway, with a crescent crest"""
    p.beam("Timber", (x - w / 2 - 0.2, y, top), (x + w / 2 + 0.2, y, top), 0.12)
    n = 3
    for k in range(n):
        cx = x - w / 2 + (k + 0.5) * w / n
        p.box(mat, (w / n - 0.08, 0.05, drop), (cx, y - 0.04, top - drop / 2 - 0.05))
    if crest:
        for k in range(7):
            a = -1.1 + k * 0.37
            p.box("Sail", (0.16, 0.06, 0.16), (x + math.cos(a) * 0.32, y - 0.08, top - 0.5 + math.sin(a) * 0.32))


def mb_paper(p, x, y, z, s=1.0, light=False):
    """paper lantern (chochin); light=False keeps it emissive only"""
    prof = [0.16, 0.38, 0.5, 0.53, 0.5, 0.38, 0.16]
    pts = [(x, y, z - 0.55 * s + i * 0.18 * s) for i in range(len(prof))]
    p.tube("Paper", pts, [q * s for q in prof], 10)
    p.tube("Timber", [(x, y, z - 0.66 * s), (x, y, z - 0.55 * s)], [0.24 * s, 0.24 * s], 8)
    p.tube("Timber", [(x, y, z + 0.55 * s), (x, y, z + 0.67 * s)], [0.22 * s, 0.22 * s], 8)
    if light:
        p.lights.append((x, y, z))


def mb_slope_roof(p, r, axis, a0, a1, lo, hi, zlo_eave, zr, mid, mat="Slate"):
    """two planes of a gable roof with the ridge along `axis` at perpendicular coordinate mid, eaves at lo and hi"""
    fb_slope(p, r, mat, axis, a0, a1, lo, zlo_eave, mid, zr)
    fb_slope(p, r, mat, axis, a0, a1, hi, zlo_eave, mid, zr)
    fb_ridge(p, r, axis, a0, a1, mid, zr)


def mb_finial(p, at, s=1.0, mat="Gold"):
    """crescent moon finial on a ridge end: the Moonmere crest"""
    x, y, z = at
    p.box("Iron", (0.16 * s, 0.16 * s, 0.9 * s), (x, y, z + 0.45 * s))
    for k in range(9):
        a = -0.4 + k * 0.42
        rr = 0.62 * s
        p.box(mat, (0.22 * s, 0.14 * s, 0.24 * s), (x + math.cos(a) * rr, y, z + 1.2 * s + math.sin(a) * rr), ry=-a)


def mb_truss(p, W, apex, zb, ztop, T):
    """exposed king-post truss on a gable face: tie beam, king post and two struts, like a real roof frame"""
    v = -(T / 2 + 0.12)
    p.box("Timber", (W.L - 0.2, 0.3, 0.36), W.at(W.L / 2, v, zb + 0.35), rz=W.ang)
    p.box("Timber", (0.36, 0.3, ztop - zb - 0.5), W.at(apex, v, (zb + 0.5 + ztop) / 2), rz=W.ang)
    rise = ztop - zb
    for s in (-1, 1):
        a = W.at(apex + s * apex * 0.55, v, zb + 0.5)
        b = W.at(apex + s * 0.25, v, zb + rise * 0.62)
        p.beam("Timber", a, b, 0.26, 0.28)


def mb_gable_walls(p, r, X0, X1, Y0, Y1, T, zb, roofz, axis):
    """plaster gables under a gable roof; axis 'x' puts them on the side walls, 'y' on front and back"""
    a, b, c, d = X0 + T / 2, X1 - T / 2, Y0 + T / 2, Y1 - T / 2
    if axis == "x":
        for W in (Wall((b, c), (b, d)), Wall((a, d), (a, c))):
            ya, yb = W.a.y, W.at(W.L).y
            mid = (Y0 + Y1) / 2
            fb_gable(p, r, "Plaster", W, zb, (roofz(ya) - 0.15, roofz(mid) - 0.15, roofz(yb) - 0.15), abs(mid - ya), T, courses=False)
            mb_truss(p, W, abs(mid - ya), zb, roofz(mid) - 0.3, T)
    else:
        for W in (Wall((a, c), (b, c)), Wall((b, d), (a, d))):
            xa, xb = W.a.x, W.at(W.L).x
            mid = (X0 + X1) / 2
            fb_gable(p, r, "Plaster", W, zb, (roofz(xa) - 0.15, roofz(mid) - 0.15, roofz(xb) - 0.15), abs(mid - xa), T, courses=False)
            mb_truss(p, W, abs(mid - xa), zb, roofz(mid) - 0.3, T)


def mb_threshold(p, x, y, w=3.4):
    """a stone threshold slab from the street up to the floor, so no doorway stands on a ledge"""
    p.box("Stone", (w, 1.4, 0.32), (x, y, 0.14), bevel=0.06)
    p.solid((w, 1.4, 0.3), (x, y, 0.15))


def mb_cushion(p, x, y, top, face, mat="ClothBlue"):
    p.box(mat, (1.2, 1.2, 0.28), (x, y, top + 0.14), bevel=0.1)
    p.mark("Seat", round(x, 3), round(y, 3), round(top + 0.35, 3), face)


def mb_low_table(p, x, y, top, sx, sy):
    p.box("Lacquer", (sx, sy, 0.18), (x, y, top + 0.95), bevel=0.05)
    for a in (-1, 1):
        for b in (-1, 1):
            p.box("Timber", (0.22, 0.22, 0.86), (x + a * (sx / 2 - 0.25), y + b * (sy / 2 - 0.25), top + 0.43))
    for lx, ly in ((-sx * 0.25, 0.1), (sx * 0.2, -0.15)):
        p.tube("Sail", [(x + lx, y + ly, top + 1.04), (x + lx, y + ly, top + 1.32)], [0.13, 0.15], 8)
    p.solid((sx, sy, 1.05), (x, y, top + 0.52))


def mb_tatami(p, x0, x1, y0, y1, top):
    p.box("Sail", (x1 - x0, y1 - y0, 0.06), ((x0 + x1) / 2, (y0 + y1) / 2, top + 0.03))
    k = max(1, round((x1 - x0) / 1.9))
    for i in range(k + 1):
        x = x0 + (x1 - x0) * i / k
        p.box("Cloth", (0.08, y1 - y0, 0.07), (x, (y0 + y1) / 2, top + 0.04))
    for y in (y0, (y0 + y1) / 2, y1):
        p.box("Cloth", (x1 - x0, 0.08, 0.07), ((x0 + x1) / 2, y, top + 0.04))


def mb_futon(p, x, y, top, rz=0.0):
    at = fb_at(x, y, rz)
    p.box("Sail", (3.6, 2.0, 0.32), at(0, 0, top + 0.16), rz=rz, bevel=0.1)
    p.box("ClothBlue", (2.4, 2.05, 0.18), at(-0.5, 0, top + 0.38), rz=rz, bevel=0.08)
    p.box("Sail", (0.7, 1.3, 0.26), at(1.4, 0, top + 0.42), rz=rz, bevel=0.1)
    p.solid((3.6, 2.0, 0.5), at(0, 0, top + 0.25), rz=rz)


def mb_orb(p, r, x, y, z, s=1.0, light=True):
    """a crystal orb in a timber stand: the magic half of the town's sword-and-magic crest"""
    for k in range(3):
        a = k / 3 * math.tau
        p.beam("Timber", (x + math.cos(a) * 0.7 * s, y + math.sin(a) * 0.7 * s, z - 1.6 * s), (x + math.cos(a) * 0.35 * s, y + math.sin(a) * 0.35 * s, z - 0.4 * s), 0.14 * s)
    p.tube("Crystal", [(x, y, z - 0.55 * s), (x, y, z - 0.3 * s), (x, y, z), (x, y, z + 0.3 * s), (x, y, z + 0.52 * s)],
           [0.1 * s, 0.42 * s, 0.55 * s, 0.42 * s, 0.1 * s], 12)
    p.tube("Gold", [(x, y, z - 0.08 * s), (x, y, z + 0.08 * s)], [0.6 * s, 0.6 * s], 14)
    if light:
        p.lights.append((x, y, z))


def mb_sword_rack(p, x, y, top, rz):
    """a wall rack with two crossed blades and a sheathed one: the sword half of the crest"""
    at = fb_at(x, y, rz)
    p.box("Timber", (2.4, 0.2, 0.25), at(0, 0.1, top + 2.6), rz=rz)
    p.box("Timber", (2.4, 0.2, 0.25), at(0, 0.1, top + 1.2), rz=rz)
    n = Vector((math.sin(rz), -math.cos(rz), 0))
    t = Vector((math.cos(rz), math.sin(rz), 0))
    for s in (-1, 1):
        up = (Vector((0, 0, 1)) + t * s * 0.7).normalized()
        side = up.cross(n).normalized()
        sword(p, at(0, -0.05, top + 0.9) - up * 0.2, up, side, 2.8, 0.22, gem=s > 0)


def mb_balcony(p, r, x0, x1, y_wall, depth, z, rail=True, posts=True, zfoot=None):
    """a timber balcony along a wall at y_wall projecting depth (negative = toward -Y), floor top z"""
    sgn = 1 if depth > 0 else -1
    y1 = y_wall + depth
    ya, yb = sorted((y_wall, y1))
    fb_boards(p, r, x0, x1, ya, yb, z, joists=False)
    for x in (x0 + 0.3, (x0 + x1) / 2, x1 - 0.3):
        p.beam("Timber", (x, y_wall, z - 1.6), (x, y1 - sgn * 0.3, z - 0.35), 0.24)
    if posts:
        foot = zfoot if zfoot is not None else 0.0
        for x in (x0 + 0.3, x1 - 0.3):
            p.box("Timber", (0.4, 0.4, z - foot + 0.2), (x, y1 - sgn * 0.3, (z + foot) / 2 - 0.1))
            p.solid((0.4, 0.4, z - foot), (x, y1 - sgn * 0.3, (z + foot) / 2))
    if rail:
        fb_rail(p, (x0 + 0.15, y1 - sgn * 0.15), (x1 - 0.15, y1 - sgn * 0.15), z, h=2.2)
        fb_rail(p, (x0 + 0.15, y_wall), (x0 + 0.15, y1 - sgn * 0.15), z, h=2.2)
        fb_rail(p, (x1 - 0.15, y_wall), (x1 - 0.15, y1 - sgn * 0.15), z, h=2.2)


# ---------------------------------------------------------------- MShop

def mb_shop():
    p = FSPiece("MShop")
    r = random.Random(901)
    X0, X1, Y0, Y1, T = -6.5, 6.5, -6.0, 6.0, 0.5
    Z1, ZE = 6.0, 9.8
    DX = -3.0
    a = X0 + T / 2
    ix0, ix1, iy0, iy1 = X0 + T, X1 - T, Y0 + T, Y1 - T
    mb_plinth(p, r, X0, X1, Y0, Y1, 0.5, gaps=((DX - 1.6, DX + 1.6),))
    gh = {0: [(DX - 1.5 - a, DX + 1.5 - a, 0.5, 4.75), (0.0 - a, 5.6 - a, 0.9, 4.6)],
          1: [(4.0, 6.0, 2.0, 4.0)], 2: [(2.0, 4.0, 2.0, 4.0), (8.0, 10.0, 2.0, 4.0)]}
    ws = mb_walls(p, r, X0, X1, Y0, Y1, 0.5, Z1, T, gh)
    mb_koshi(p, ws[0], 0.0 - a, 5.6 - a, 0.9, 4.6, T)
    for u0, u1, z0, z1 in gh[1]:
        fb_pane(p, ws[1], (u0 + u1) / 2, z0, u1 - u0, z1 - z0, T)
    for u0, u1, z0, z1 in gh[2]:
        fb_pane(p, ws[2], (u0 + u1) / 2, z0, u1 - u0, z1 - z0, T)
    uh = {0: [(-4.6 - a, -1.4 - a, Z1 + 0.9, Z1 + 2.7), (1.4 - a, 4.6 - a, Z1 + 0.9, Z1 + 2.7)], 2: [(3.0, 6.0, Z1 + 1.0, Z1 + 2.8)]}
    us = mb_walls(p, r, X0, X1, Y0, Y1, Z1, ZE, T, uh, braces=False)
    for u0, u1, z0, z1 in uh[0]:
        mb_koshi(p, us[0], u0, u1, z0, z1, T, step=0.34)
    fb_pane(p, us[2], 4.5, Z1 + 1.0, 3.0, 1.8, T)
    for x in (X0 - 0.05, X1 + 0.05):
        for y in (Y0 - 0.05, Y1 + 0.05):
            p.box("Timber", (0.7, 0.7, 0.5), (x, y, Z1), bevel=0.05)
    p.box("Timber", (X1 - X0 + 0.4, 0.55, 0.5), (0, Y0 - 0.02, Z1 - 0.05), bevel=0.05)
    # the pent eave over the shopfront
    fb_slope(p, r, "Slate", "x", X0 - 0.4, X1 + 0.4, Y0 - 2.0, Z1 - 0.15, Y0 + 0.1, Z1 + 0.9, row=1.0, tile=(1.0, 1.8))
    for x in (X0 + 0.2, 0.0, X1 - 0.2):
        p.beam("Timber", (x, Y0, Z1 - 0.9), (x, Y0 - 1.8, Z1 - 0.2), 0.22)
    # main roof, ridge along the street
    S = 0.56
    mid = 0.0

    def roofz(y):
        return ZE + 0.1 + ((Y1 - Y0) / 2 - abs(y - mid)) * S

    zr = roofz(mid)
    mb_slope_roof(p, r, "x", X0 - 0.6, X1 + 0.6, Y0 - 1.3, Y1 + 1.3, roofz(Y0 - 1.3), zr, mid)
    mb_gable_walls(p, r, X0, X1, Y0, Y1, T, ZE, roofz, "x")
    for y0, y1 in ((Y0, Y0 + T), (Y1 - T, Y1)):
        fb_seal(p, "Plaster", X0, X1, y0, y1, ZE, lambda y: roofz(y) - 0.12)
    for x in (X0 - 0.6, X1 + 0.6):
        mb_finial(p, (x, mid, zr + 0.6), 0.8)
    fb_stack(p, r, X1 - 1.6, 3.0, roofz(3.0) - 0.8, zr + 0.6, 1.4, 1.4, smoke=True)
    # door, noren, lamp, goods bench and sign
    mb_threshold(p, DX, Y0 - 0.45)
    mb_noren(p, DX, Y0 - 0.32, 4.7, 3.0, 1.35)
    mb_paper(p, DX - 2.3, Y0 - 0.9, 4.2, 0.85, light=True)
    p.mark("Door", DX, Y0 - 0.7, 0.0, 0.0)
    bx0, bx1 = 0.4, 5.6
    p.box("Plank", (bx1 - bx0, 1.3, 0.2), ((bx0 + bx1) / 2, Y0 - 0.9, 1.75), bevel=0.05)
    for x in (bx0 + 0.25, bx1 - 0.25):
        p.box("Timber", (0.24, 1.1, 1.65), (x, Y0 - 0.9, 0.82))
    p.solid((bx1 - bx0, 1.3, 1.85), ((bx0 + bx1) / 2, Y0 - 0.9, 0.92))
    for k in range(7):
        x = bx0 + 0.5 + k * 0.72
        m = r.choice(["Crystal", "Brass", "Sail", "Plank", "ClothBlue"])
        if m == "Crystal":
            p.tube("Crystal", [(x, Y0 - 0.9, 1.85), (x, Y0 - 0.9, 2.3), (x, Y0 - 0.9, 2.6)], [0.16, 0.2, 0.04], 6)
        else:
            p.tube(m, [(x, Y0 - 0.9 + r.uniform(-0.2, 0.2), 1.85), (x, Y0 - 0.9, 2.1), (x, Y0 - 0.9, 2.35)], [0.24, 0.27, 0.12], 8)
    p.box("Timber", (0.2, 0.2, 2.4), (X1 - 0.2, Y0 - 1.6, 5.2))
    p.box("Lacquer", (0.12, 1.1, 2.0), (X1 - 0.2, Y0 - 1.6, 3.6), bevel=0.04)
    p.box("Gold", (0.14, 0.7, 0.7), (X1 - 0.2, Y0 - 1.6, 3.9), rz=0.0, ry=0.785)
    # ground floor shop: flag floor, counter, shelves, a sword rack and an orb on display
    fb_flags(p, r, ix0, ix1, iy0, iy1, FB_F0)
    cx0, cx1, cy = 0.2, 5.2, -1.4
    p.box("Timber", (cx1 - cx0, 1.0, 1.4), ((cx0 + cx1) / 2, cy, FB_F0 + 0.7), bevel=0.06)
    p.box("Plank", (cx1 - cx0 + 0.3, 1.3, 0.2), ((cx0 + cx1) / 2, cy, FB_F0 + 1.5), bevel=0.05)
    p.solid((cx1 - cx0 + 0.3, 1.3, 1.6), ((cx0 + cx1) / 2, cy, FB_F0 + 0.8))
    for k in range(4):
        p.tube(r.choice(["Brass", "Sail", "Plank"]), [(cx0 + 0.6 + k * 1.1, cy, FB_F0 + 1.6), (cx0 + 0.6 + k * 1.1, cy, FB_F0 + 2.0)], [0.2, 0.22], 8)
    p.mark("Counter", 2.7, cy - 1.0, FB_F0, 0.0)
    p.mark("Npc", 2.7, cy + 1.2, FB_F0, 0.0)
    fb_shelf(p, r, ix1, 1.2, FB_F0, 2.6, -math.pi / 2, kind="jars")
    mb_sword_rack(p, 4.2, iy1, FB_F0, math.pi)
    mb_orb(p, r, ix0 + 1.0, -2.2, FB_F0 + 2.1, 0.8, light=False)
    fb_crate(p, ix0 + 0.9, 0.2, FB_F0, 1.2, 0.2)
    fb_barrel(p, 5.0, 3.8, FB_F0, 0.6)
    fb_hang(p, 1.5, -0.6, 4.0, Z1 - 0.45, 0.6)
    p.mark("Npc", -3.0, 1.5, FB_F0, math.pi / 2)
    # stair up along the back wall, foot at the left
    SY = iy1 - 1.4
    fb_stair(p, r, ix0 + 0.2, SY, 0, 7.8, FB_F0, Z1, 2.6, base=None, rails=(-1,), rail_mat="Timber", rail_from=2.0)
    hx1 = ix0 + 0.2 + 7.8
    for x0, x1, y0, y1 in ((ix0, ix1, iy0, SY - 1.3), (hx1, ix1, SY - 1.3, iy1)):
        fb_boards(p, r, x0, x1, y0, y1, Z1, joists=False)
    fb_rail(p, (ix0, SY - 1.3), (hx1 - 1.2, SY - 1.3), Z1)
    # upper living room
    mb_tatami(p, ix0 + 0.3, ix1 - 0.3, iy0 + 0.3, SY - 1.6, Z1)
    mb_low_table(p, -1.5, -2.6, Z1, 2.6, 1.6)
    for x, y, f in ((-1.5, -4.0, 0.0), (-1.5, -1.2, math.pi), (-3.4, -2.6, -math.pi / 2), (0.4, -2.6, math.pi / 2)):
        mb_cushion(p, x, y, Z1, f)
    mb_futon(p, 3.6, -2.4, Z1, math.pi / 2)
    fb_chest(p, 4.4, 1.2, Z1, math.pi)
    fb_hang(p, -1.5, -2.6, Z1 + 2.8, ZE - 0.2, 0.55)
    p.mark("Npc", -4.5, -0.8, Z1, math.pi / 2)
    return p


# ---------------------------------------------------------------- MTerrace

def mb_terrace():
    p = FSPiece("MTerrace")
    r = random.Random(902)
    # main block X0..XS, covered outside stair in the strip XS..X1 (inside the footprint, foot at the street)
    X0, XS, X1, Y0, Y1, T = -7.0, 3.6, 7.2, -5.0, 5.0, 0.5
    Z1, ZE = 5.8, 10.6
    DX = -4.2
    a = X0 + T / 2
    ix0, ix1, iy0, iy1 = X0 + T, XS - T, Y0 + T, Y1 - T
    mb_plinth(p, r, X0, XS, Y0, Y1, 0.5, gaps=((DX - 1.6, DX + 1.6),))
    gh = {0: [(DX - 1.5 - a, DX + 1.5 - a, 0.5, 4.75), (-0.8 - a, 2.4 - a, 1.6, 4.2)], 2: [(2.0, 4.6, 2.0, 4.0)], 3: [(3.0, 6.0, 2.0, 4.0)]}
    ws = mb_walls(p, r, X0, XS, Y0, Y1, 0.5, Z1, T, gh)
    mb_koshi(p, ws[0], -0.8 - a, 2.4 - a, 1.6, 4.2, T)
    fb_pane(p, ws[2], 3.3, 2.0, 2.6, 2.0, T)
    fb_pane(p, ws[3], 4.5, 2.0, 3.0, 2.0, T)
    # upper storey: front door on to the balcony is the upper entrance, reached from the stair landing
    uh = {0: [(-5.6 - a, -2.6 - a, Z1 + 0.9, Z1 + 3.0), (-1.6 - a, 1.6 - a, Z1 + 0.3, Z1 + 4.5)], 1: [(6.95, 9.4, Z1 + 0.3, Z1 + 4.6)],
          2: [(1.2, 3.8, Z1 + 1.0, Z1 + 3.0)]}
    us = mb_walls(p, r, X0, XS, Y0, Y1, Z1, ZE, T, uh, braces=False)
    mb_koshi(p, us[0], -5.6 - a, -2.6 - a, Z1 + 0.9, Z1 + 3.0, T, step=0.3)
    mb_koshi(p, us[0], -1.6 - a, 1.6 - a, Z1 + 0.3, Z1 + 4.5, T, step=0.4)
    fb_pane(p, us[2], 2.5, Z1 + 1.0, 2.6, 2.0, T)
    p.box("Timber", (XS - X0 + 0.4, 0.55, 0.5), ((X0 + XS) / 2, Y0 - 0.02, Z1 - 0.05), bevel=0.05)
    # balcony across the upper front
    mb_balcony(p, r, X0 + 0.2, XS - 0.2, Y0, -1.6, Z1 + 0.3, rail=True, posts=False)
    for x in (X0 + 2.0, XS - 2.0):
        mb_paper(p, x, Y0 - 1.3, Z1 + 3.4, 0.7, light=False)
    # main roof, ridge along X
    S = 0.6

    def roofz(y):
        return ZE + 0.1 + ((Y1 - Y0) / 2 - abs(y)) * S

    zr = roofz(0.0)
    fb_slope(p, r, "Slate", "x", X0 - 0.6, XS + 0.6, Y0 - 2.4, roofz(Y0 - 2.4), 0.0, zr)
    fb_slope(p, r, "Slate", "x", X0 - 0.6, XS + 0.6, Y1 + 1.2, roofz(Y1 + 1.2), 0.0, zr)
    fb_ridge(p, r, "x", X0 - 0.6, XS + 0.6, 0.0, zr)
    mb_gable_walls(p, r, X0, XS, Y0, Y1, T, ZE, roofz, "x")
    for y0, y1 in ((Y0, Y0 + T), (Y1 - T, Y1)):
        fb_seal(p, "Plaster", X0, XS, y0, y1, ZE, lambda y: roofz(y) - 0.12)
    fb_stack(p, r, X0 + 1.4, 2.6, roofz(2.6) - 0.8, zr + 0.5, 1.3, 1.3)
    mb_finial(p, (X0 - 0.6, 0.0, zr + 0.6), 0.7)
    # the outside stair: a timber flight climbing +Y in the strip, a landing at the top, the upper side door
    SX = (XS + X1) / 2
    SW = X1 - XS - 0.6
    run = 6.8
    fb_stair(p, r, SX, Y0 + 0.2, 1, run, 0.0, Z1 + 0.3, SW, base=None, rails=(-1,), rail_mat="Timber", rail_from=1.6)
    ly0 = Y0 + 0.2 + run
    fb_boards(p, r, XS, X1, ly0, Y1, Z1 + 0.3, joists=False)
    for y in (ly0 + 0.3, Y1 - 0.3):
        p.box("Timber", (0.4, 0.4, Z1 + 0.3), (X1 - 0.3, y, (Z1 + 0.3) / 2))
        p.solid((0.4, 0.4, Z1), (X1 - 0.3, y, Z1 / 2))
    fb_rail(p, (X1 - 0.15, ly0), (X1 - 0.15, Y1 - 0.15), Z1 + 0.3)
    fb_rail(p, (XS, Y1 - 0.15), (X1 - 0.15, Y1 - 0.15), Z1 + 0.3)
    p.box("StoneDark", (X1 - XS, Y1 - Y0, 0.4), ((XS + X1) / 2, 0.0, -0.1))
    p.solid((X1 - XS, 1.6, 0.4), ((XS + X1) / 2, Y0 + 0.6, -0.05))
    # little pent roof over the stair, on posts
    fb_slope(p, r, "Slate", "y", Y0 - 0.4, Y1 + 0.4, X1 + 0.5, Z1 + 4.6, XS, Z1 + 5.6, row=1.0, tile=(1.0, 1.8), collide=False)
    for y in (Y0 + 0.3, 0.0, Y1 - 0.3):
        p.box("Timber", (0.35, 0.35, Z1 + 4.6 - 0.2), (X1 - 0.25, y, (Z1 + 4.6) / 2))
    p.solid((0.4, Y1 - Y0, 0.6), (X1 - 0.25, 0.0, Z1 + 4.5))
    mb_paper(p, X1 - 0.6, ly0 + 0.9, Z1 + 3.6, 0.6, light=True)
    # ground door, noren
    mb_threshold(p, DX, Y0 - 0.45)
    mb_noren(p, DX, Y0 - 0.32, 4.7, 3.0, 1.2, mat="ClothBlue")
    mb_paper(p, DX + 2.2, Y0 - 0.8, 4.3, 0.75, light=True)
    p.mark("Door", DX, Y0 - 0.7, 0.0, 0.0)
    p.mark("DoorUp", (XS + X1) / 2, Y0 + 0.2 + run + 1.0, Z1 + 0.3, math.pi / 2)
    for x in (-0.4, 1.8):
        fb_barrel(p, x, Y0 - 0.9, 0.0, 0.55)
    # ground: kitchen and table
    fb_flags(p, r, ix0, ix1, iy0, iy1, FB_F0)
    fb_hearth(p, r, ix0, 2.2, FB_F0, -math.pi / 2, Z1 - 0.3)
    fb_table(p, -1.2, 0.8, FB_F0, 3.2, 1.6, cups=True)
    fb_bench(p, -1.2, -0.6, FB_F0, 3.0, 0.0, face=math.pi)
    fb_bench(p, -1.2, 2.2, FB_F0, 3.0, 0.0, face=0.0)
    fb_shelf(p, r, ix1, 2.2, FB_F0, 2.2, -math.pi / 2)
    fb_hang(p, -1.2, 0.8, 4.0, Z1 - 0.45, 0.55)
    p.mark("Npc", -4.4, 2.0, FB_F0, math.pi / 2)
    p.mark("Npc", 1.6, -2.4, FB_F0, math.pi)
    # upper: floor, bedroom, desk with an orb
    fb_boards(p, r, ix0, ix1, iy0, iy1, Z1 + 0.3, joists=False)
    mb_tatami(p, ix0 + 0.3, ix1 - 0.3, iy0 + 0.3, iy1 - 0.3, Z1 + 0.3)
    mb_futon(p, -4.4, 2.2, Z1 + 0.3, 0.0)
    mb_low_table(p, 0.6, 2.4, Z1 + 0.3, 2.2, 1.4)
    mb_cushion(p, 0.6, 1.1, Z1 + 0.3, math.pi)
    mb_orb(p, r, 1.6, 2.6, Z1 + 0.3 + 1.6, 0.5, light=False)
    mb_sword_rack(p, -2.0, iy1, Z1 + 0.3, math.pi)
    fb_hang(p, -1.0, 0.0, Z1 + 3.4, ZE - 0.2, 0.5)
    p.mark("Npc", -2.0, -2.6, Z1 + 0.3, 0.0)
    return p


# ---------------------------------------------------------------- MCanal

def mb_canal():
    p = FSPiece("MCanal")
    r = random.Random(903)
    X0, X1, Y0, Y1 = -4.8, 4.8, -5.6, 5.6
    T = 0.6
    Z1, Z2, Z3 = 5.4, 9.6, 13.6
    DX = -1.6
    J = 0.45
    a = X0 + T / 2
    # stone ground storey
    holes = {0: [(DX - 1.5 - a, DX + 1.5 - a, -1.5, 4.75), (1.4 - a, 3.6 - a, 1.6, 3.9)], 2: [(2.6, 5.2, 1.6, 3.8)]}
    walls = fb_shell(p, r, X0, X1, Y0, Y1, -1.5, Z1, T, ["Ashlar", "Stone", "Stone", "Stone"], holes, ch=(0.9, 1.3), bw=(1.6, 2.8))
    fb_arch(p, r, walls[0], DX - a, 3.9, 1.5, 0.85, T, 4.75, ring=0.55)
    fb_window(p, r, walls[0], 2.5 - a, 1.6, 2.2, 2.3, t=T)
    fb_window(p, r, walls[2], 3.9, 1.6, 2.6, 2.2, t=T)
    fb_band(p, r, X0, X1, Y0, Y1, Z1 - 0.2, h=0.5, out=0.3, mat="StoneDark")
    # two jettied timber storeys
    for k, (z0, z1) in enumerate(((Z1, Z2), (Z2, Z3))):
        jx = J * (k + 1)
        x0, x1, y0, y1 = X0 - jx, X1 + jx, Y0 - jx, Y1 + jx
        aa = x0 + 0.25
        hh = {0: [(-2.6 - aa, -0.4 - aa, z0 + 0.9, z0 + 3.0), (0.6 - aa, 2.8 - aa, z0 + 0.9, z0 + 3.0)],
              1: [(3.0, 5.2, z0 + 1.0, z0 + 3.0)], 3: [(4.2, 6.6, z0 + 1.0, z0 + 3.0)],
              2: [(1.6, 4.4, z0 + 0.2, z0 + 4.0)] if k == 0 else [(2.0, 4.4, z0 + 1.0, z0 + 3.0), (6.0, 8.6, z0 + 1.0, z0 + 3.0)]}
        ws = mb_walls(p, r, x0, x1, y0, y1, z0, z1, 0.5, hh, braces=k == 1)
        for i, W in enumerate(ws):
            for u0, u1, za, zb in hh.get(i, ()):
                if i == 0:
                    mb_koshi(p, W, u0, u1, za, zb, 0.5, step=0.3)
                elif i == 2 and k == 0:
                    continue
                else:
                    fb_pane(p, W, (u0 + u1) / 2, za, u1 - u0, zb - za, 0.5)
        for (cx, cy) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
            p.beam("Timber", (cx * 0.92, cy * 0.92, z0 - 1.4), (cx, cy, z0 + 0.1), 0.26)
        p.box("Timber", (x1 - x0 + 0.3, 0.5, 0.5), (0, y0 - 0.05, z0 + 0.05), bevel=0.05)
        p.box("Timber", (x1 - x0 + 0.3, 0.5, 0.5), (0, y1 + 0.05, z0 + 0.05), bevel=0.05)
    jx = J * 2
    x0, x1, y0, y1 = X0 - jx, X1 + jx, Y0 - jx, Y1 + jx
    # tall gable roof facing the street
    S = 1.05

    def roofz(x):
        return Z3 + 0.1 + ((x1 - x0) / 2 - abs(x)) * S

    zr = roofz(0.0)
    mb_slope_roof(p, r, "y", y0 - 1.0, y1 + 1.0, x0 - 1.1, x1 + 1.1, roofz(x1 + 1.1), zr, 0.0)
    mb_gable_walls(p, r, x0, x1, y0, y1, 0.5, Z3, roofz, "y")
    for xa, xb in ((x0, x0 + 0.5), (x1 - 0.5, x1)):
        fb_seal(p, "Plaster", xa, xb, y0, y1, Z3, lambda x: roofz(x) - 0.12, axis="y")
    mb_finial(p, (0.0, y0 - 1.0, zr + 0.6), 0.9)
    fb_pane(p, Wall((x0 + 0.25, y0 + 0.25), (x1 - 0.25, y0 + 0.25)), (x1 - x0) / 2 - 0.25, Z3 + 1.0, 1.6, 2.2, 0.5)
    fb_stack(p, r, x1 - 1.4, 3.2, roofz(x1 - 1.4) - 0.8, zr - 0.6, 1.2, 1.2)
    # back balcony on stilts from the first floor: the lake or canal side of the house
    mb_balcony(p, r, X0 + 0.3, X1 - 0.3, Y1 + J, 2.6, Z1 + 0.25, rail=True, posts=False)
    for x in (X0 + 0.5, X1 - 0.5):
        q = (x, Y1 + J + 2.3)
        p.box("StoneDark", (0.9, 0.9, 1.8), (q[0], q[1], -5.0), bevel=0.1)
        p.box("Timber", (0.5, 0.5, Z1 + 0.3 + 5.0), (q[0], q[1], (Z1 + 0.3 - 5.0) / 2))
        p.solid((0.5, 0.5, Z1 + 0.3 + 5.0), (q[0], q[1], (Z1 + 0.3 - 5.0) / 2))
        p.beam("Timber", (q[0], q[1], -1.5), (q[0], Y1, Z1 - 1.5), 0.22)
    for x in (X0 + 1.3, X1 - 1.3):
        mb_paper(p, x, Y1 + J + 2.3, Z1 + 3.4, 0.6, light=False)
    p.box("Plank", (2.2, 0.8, 0.5), (0.0, Y1 + J + 2.7, Z1 + 2.7), bevel=0.06)
    for i in range(5):
        p.card(r.choice(["FlowerPink", "LeavesFine", "FlowerWhite"]), (-0.8 + i * 0.4, Y1 + J + 2.8, Z1 + 3.1), 1.0, 1.0, r.uniform(0, 3), r.uniform(-0.4, 0.2))
    # door, threshold, wall lamp, noren
    mb_threshold(p, DX, Y0 - 0.45, 3.2)
    mb_noren(p, DX, Y0 - 0.36, 4.6, 2.8, 1.0, mat="Cloth")
    fb_wall_lamp(p, DX + 2.0, Y0, 4.0, 0.0, out=0.9, s=0.55)
    p.mark("Door", DX, Y0 - 0.7, 0.0, 0.0)
    ix0, ix1, iy0, iy1 = X0 + T, X1 - T, Y0 + T, Y1 - T
    # ground: workroom; spiral of three straight flights up the left wall
    fb_flags(p, r, ix0, ix1, iy0, iy1, FB_F0)
    fb_stair(p, r, ix1 - 1.4, iy0 + 0.1, 1, 6.6, FB_F0, Z1 + 0.2, 2.4, base=None, rails=(1,), rail_mat="Timber", rail_from=1.8)
    fb_table(p, -1.4, 2.4, FB_F0, 2.6, 1.4)
    fb_chair(p, -1.4, 1.2, FB_F0, math.pi)
    fb_shelf(p, r, ix0, 0.6, FB_F0, 2.4, math.pi / 2, kind="jars")
    fb_hang(p, -1.2, 0.0, 3.8, Z1 - 0.5, 0.55)
    p.mark("Npc", -2.0, -2.6, FB_F0, 0.0)
    # first floor: sitting room opening on the back balcony
    sx0 = ix1 - 2.6
    top1 = Z1 + 0.2
    lx1 = ix0 + 2.5
    fb_boards(p, r, ix0, sx0, iy0, iy1, top1, joists=False)
    fb_boards(p, r, sx0, ix1, iy0 + 6.8, iy1, top1, joists=False)
    fb_rail(p, (sx0, iy0), (sx0, iy0 + 5.4), top1)
    mb_tatami(p, lx1 + 0.2, sx0 - 0.2, iy0 + 0.2, iy1 - 0.2, top1)
    mb_low_table(p, (lx1 + sx0) / 2, 0.6, top1, 1.8, 1.4)
    for y, f in ((-0.7, math.pi), (1.9, 0.0)):
        mb_cushion(p, (lx1 + sx0) / 2, y, top1, f)
    fb_stair(p, r, ix0 + 1.25, iy1 - 0.4, 3, 6.0, top1, Z2 + 0.2, 2.4, base=None, rails=(-1,), rail_mat="Timber", rail_from=1.8)
    fb_hang(p, (lx1 + sx0) / 2, 0.6, top1 + 3.0, Z2 - 0.3, 0.5)
    p.mark("Npc", 0.0, -3.6, top1, 0.0)
    # second floor: bedroom and a study with an orb under the roof
    top2 = Z2 + 0.2
    hy = iy1 - 0.4 - 6.0
    fb_boards(p, r, lx1, ix1 + J, iy0 - J, iy1 + J, top2, joists=False)
    fb_boards(p, r, ix0 - J, lx1, iy0 - J, hy, top2, joists=False)
    fb_rail(p, (lx1, hy + 1.2), (lx1, iy1 + J), top2)
    mb_futon(p, 1.8, 2.6, top2, 0.0)
    fb_chest(p, 0.6, -4.4, top2, 0.0)
    mb_orb(p, r, 2.6, -2.6, top2 + 1.6, 0.6, light=False)
    mb_sword_rack(p, 3.0, iy1 + J - 0.05, top2, math.pi)
    fb_hang(p, 1.0, -0.4, top2 + 3.0, Z3 - 0.2, 0.5)
    return p


# ---------------------------------------------------------------- MTeahouse

def mb_teahouse():
    p = FSPiece("MTeahouse")
    r = random.Random(904)
    X0, X1, Y0, Y1, T = -11.0, 11.0, -5.0, 6.0, 0.5
    Z1 = 6.4
    DX = 0.0
    VD = 3.2
    a = X0 + T / 2
    ix0, ix1, iy0, iy1 = X0 + T, X1 - T, Y0 + T, Y1 - T
    mb_plinth(p, r, X0, X1, Y0, Y1, 0.5, gaps=((DX - 1.8, DX + 1.8),))
    fh = [(DX - 1.6 - a, DX + 1.6 - a, 0.5, 4.75)]
    for xc in (-7.4, -3.8, 3.8, 7.4):
        fh.append((xc - 1.5 - a, xc + 1.5 - a, 1.1, 4.4))
    gh = {0: fh, 1: [(3.6, 6.4, 1.6, 4.0)], 2: [(4.0, 7.0, 1.6, 4.0), (10.0, 13.0, 1.6, 4.0), (16.0, 19.0, 1.6, 4.0)], 3: [(3.6, 6.4, 1.6, 4.0)]}
    ws = mb_walls(p, r, X0, X1, Y0, Y1, 0.5, Z1, T, gh)
    for u0, u1, z0, z1 in fh[1:]:
        mb_koshi(p, ws[0], u0, u1, z0, z1, T)
    for i in (1, 2, 3):
        for u0, u1, z0, z1 in gh[i]:
            fb_pane(p, ws[i], (u0 + u1) / 2, z0, u1 - u0, z1 - z0, T)
    # veranda: boards along the front under the wide eave, posts at the outer edge
    vy0 = Y0 - VD
    fb_boards(p, r, X0 + 0.3, DX - 2.0, vy0, Y0, 0.6, joists=False)
    fb_boards(p, r, DX + 2.0, X1 - 0.3, vy0, Y0, 0.6, joists=False)
    p.box("StoneDark", (X1 - X0, VD, 1.8), (0.0, (vy0 + Y0) / 2, -0.6))
    posts = [X0 + 0.4, -6.0, DX - 2.2, DX + 2.2, 6.0, X1 - 0.4]
    ZEV = 5.6
    for x in posts:
        p.box("Timber", (0.45, 0.45, ZEV + 0.6), (x, vy0 + 0.35, (ZEV - 0.6) / 2))
        p.box("StoneDark", (0.8, 0.8, 0.5), (x, vy0 + 0.35, 0.1), bevel=0.08)
        p.solid((0.45, 0.45, ZEV), (x, vy0 + 0.35, ZEV / 2))
    p.box("Timber", (X1 - X0 + 0.8, 0.5, 0.55), (0.0, vy0 + 0.35, ZEV - 0.05), bevel=0.05)
    for x in posts:
        p.beam("Timber", (x, Y0, Z1 - 0.8), (x, vy0 + 0.35, ZEV - 0.2), 0.24)
    # benches along the veranda, a seat at each end
    for xa, xb in ((X0 + 0.8, -6.5), (6.5, X1 - 0.8)):
        fb_bench(p, (xa + xb) / 2, vy0 + 1.5, 0.6, xb - xa - 0.4, 0.0, face=0.0)
    # lantern row under the eave: emissive, two real lights at the doorway
    for k, x in enumerate((-9.0, -7.0, -5.0, -3.4, 3.4, 5.0, 7.0, 9.0)):
        mb_paper(p, x, vy0 + 0.45, ZEV - 1.0, 0.6, light=False)
    for x in (DX - 1.6, DX + 1.6):
        mb_paper(p, x, vy0 + 0.45, ZEV - 1.1, 0.75, light=True)
    # entrance: a gap in the veranda with a threshold straight in
    p.box("Cobble", (3.8, VD, 0.3), (DX, (vy0 + Y0) / 2, 0.15), bevel=0.06)
    p.solid((3.8, VD, 0.3), (DX, (vy0 + Y0) / 2, 0.15))
    mb_noren(p, DX, Y0 - 0.32, 4.75, 3.2, 1.6, mat="Cloth")
    p.mark("Door", DX, vy0 - 0.4, 0.0, 0.0)
    # a big hip-and-gable roof: wide eaves over the veranda
    S = 0.42
    ym = (Y0 + Y1) / 2
    zr = ZEV + 0.2 + (ym - vy0 + 0.6) * S

    def roofz(y):
        return zr - abs(y - ym) * S

    fb_slope(p, r, "Slate", "x", X0 - 1.2, X1 + 1.2, vy0 - 0.6, roofz(vy0 - 0.6), ym, zr)
    fb_slope(p, r, "Slate", "x", X0 - 1.2, X1 + 1.2, Y1 + 1.4, roofz(Y1 + 1.4), ym, zr)
    fb_ridge(p, r, "x", X0 - 1.2, X1 + 1.2, ym, zr)
    mb_gable_walls(p, r, X0, X1, Y0, Y1, T, Z1, roofz, "x")
    for y0, y1 in ((Y0, Y0 + T), (Y1 - T, Y1)):
        fb_seal(p, "Plaster", X0, X1, y0, y1, Z1, lambda y: roofz(y) - 0.12)
    for x in (X0 - 1.2, X1 + 1.2):
        mb_finial(p, (x, ym, zr + 0.6), 1.0)
    # a small gable over the door breaking the eave line
    DW = 2.6
    fb_slope(p, r, "Slate", "y", vy0 - 1.0, Y0, DX - DW - 0.4, ZEV + 0.5, DX, ZEV + 2.2, row=1.0, tile=(1.0, 1.8), collide=False)
    fb_slope(p, r, "Slate", "y", vy0 - 1.0, Y0, DX + DW + 0.4, ZEV + 0.5, DX, ZEV + 2.2, row=1.0, tile=(1.0, 1.8), collide=False)
    p.box("Lacquer", (2.6, 0.16, 1.0), (DX, vy0 - 0.6, ZEV + 0.95), bevel=0.04)
    p.box("Gold", (1.8, 0.2, 0.14), (DX, vy0 - 0.65, ZEV + 1.25))
    fb_stack(p, r, X1 - 2.4, 3.6, roofz(3.6) - 0.8, zr + 0.5, 1.4, 1.4)
    # inside: one long room, flag floor at the entrance, raised tatami either side with low tables
    fb_flags(p, r, ix0, ix1, iy0, iy1, FB_F0)
    for xa, xb in ((ix0 + 0.4, DX - 2.8), (DX + 2.8, ix1 - 0.4)):
        mb_tatami(p, xa, xb, iy0 + 0.4, iy1 - 2.8, FB_F0)
        n = 2
        for k in range(n):
            x = xa + (xb - xa) * (k + 0.5) / n
            mb_low_table(p, x, -0.6, FB_F0, 2.2, 1.4)
            for y, f in ((-1.9, 0.0), (0.7, math.pi)):
                mb_cushion(p, x - 0.5, y, FB_F0, f)
                mb_cushion(p, x + 0.6, y, FB_F0, f)
            fb_hang(p, x, -0.6, 4.4, Z1 - 0.4, 0.5)
    # counter at the back with the tea master
    cx0, cx1, cy = -3.0, 3.0, iy1 - 1.6
    p.box("Timber", (cx1 - cx0, 1.0, 1.4), (0.0, cy, FB_F0 + 0.7), bevel=0.06)
    p.box("Plank", (cx1 - cx0 + 0.3, 1.3, 0.2), (0.0, cy, FB_F0 + 1.5), bevel=0.05)
    p.solid((cx1 - cx0 + 0.3, 1.3, 1.6), (0.0, cy, FB_F0 + 0.8))
    for k in range(6):
        x = cx0 + 0.5 + k * 1.0
        p.tube(r.choice(["Sail", "Brass", "Lacquer"]), [(x, cy, FB_F0 + 1.6), (x, cy, FB_F0 + 1.82), (x, cy, FB_F0 + 2.0)], [0.2, 0.24, 0.1], 8)
    p.mark("Counter", 0.0, cy - 1.0, FB_F0, 0.0)
    p.mark("Npc", 0.0, cy + 0.95, FB_F0, 0.0)
    fb_shelf(p, r, -1.6, iy1, FB_F0, 2.6, math.pi, kind="jars")
    fb_shelf(p, r, 1.6, iy1, FB_F0, 2.6, math.pi, kind="jars")
    fb_hearth(p, r, ix1, 3.0, FB_F0, math.pi / 2, Z1 - 0.3, light=False)
    mb_sword_rack(p, ix0 + 0.05, 3.2, FB_F0, -math.pi / 2)
    mb_orb(p, r, -6.8, 3.4, FB_F0 + 1.7, 0.6, light=False)
    fb_hang(p, 0.0, cy - 1.2, 4.4, Z1 - 0.4, 0.6)
    p.mark("Npc", -5.6, 2.8, FB_F0, math.pi)
    p.mark("Npc", 5.8, 2.8, FB_F0, math.pi)
    return p


# ---------------------------------------------------------------- MMoonTower

def mb_moon_tower():
    p = FSPiece("MMoonTower")
    r = random.Random(905)
    X0, X1, Y0, Y1, T = -5.6, 5.6, -5.6, 5.6, 0.9
    Z1, Z2, Z3 = 6.2, 11.6, 16.8
    DX = 0.0
    a = X0 + T / 2
    ix0, ix1, iy0, iy1 = X0 + T, X1 - T, Y0 + T, Y1 - T
    holes = {0: [(DX - 1.5 - a, DX + 1.5 - a, -1.5, 4.75)], 1: [(4.0, 6.0, 2.0, 4.4)], 2: [(4.0, 6.0, 2.0, 4.4)], 3: [(4.0, 6.0, 2.0, 4.4)]}
    walls = fb_shell(p, r, X0, X1, Y0, Y1, -1.5, Z1, T, ["Ashlar", "Stone", "Stone", "Stone"], holes, ch=(1.0, 1.4), bw=(1.8, 3.0))
    fb_arch(p, r, walls[0], DX - a, 3.9, 1.5, 0.85, T, 4.75, ring=0.6)
    for i in (1, 2, 3):
        fb_window(p, r, walls[i], 5.0, 2.0, 2.0, 2.4, t=T)
    fb_band(p, r, X0, X1, Y0, Y1, Z1 - 0.2, h=0.55, out=0.3)
    # two timber storeys, each a little narrower, with pent roofs between them
    levels = [(Z1, Z2, 0.0), (Z2, Z3, 0.5)]
    for k, (z0, z1, inset) in enumerate(levels):
        x0, x1, y0, y1 = X0 + inset, X1 - inset, Y0 + inset, Y1 - inset
        aa = x0 + 0.25
        L = x1 - x0
        hh = {i: [(L / 2 - 1.4, L / 2 + 1.4, z0 + 1.0, z0 + 3.4)] for i in range(4)}
        ws = mb_walls(p, r, x0, x1, y0, y1, z0, z1, 0.5, hh, braces=False)
        for i, W in enumerate(ws):
            for u0, u1, za, zb in hh[i]:
                mb_koshi(p, W, u0, u1, za, zb, 0.5, step=0.3)
        e = 1.4
        for (ax, a0, a1, eo, g) in (("x", x0 - e, x1 + e, y0 - e, y0 + 0.1), ("x", x0 - e, x1 + e, y1 + e, y1 - 0.1),
                                     ("y", y0 - e, y1 + e, x0 - e, x0 + 0.1), ("y", y0 - e, y1 + e, x1 + e, x1 - 0.1)):
            fb_slope(p, r, "Slate", ax, a0, a1, eo, z0 - 0.4, g, z0 + 0.6, row=1.0, tile=(1.0, 1.8), lining=False)
    # top deck: open with a parapet rail, a pyramid roof on four posts, a crescent ring and a crystal orb
    x0, x1, y0, y1 = X0 + 0.5, X1 - 0.5, Y0 + 0.5, Y1 - 0.5
    dx0, dx1, dy0, dy1 = ix0 + 0.6 - 0.1, ix0 + 6.6 + 0.1, iy0 + 0.2, iy0 + 2.6
    fb_boards(p, r, x0 - 0.6, x1 + 0.6, dy1, y1 + 0.6, Z3, joists=False)
    fb_boards(p, r, dx1, x1 + 0.6, y0 - 0.6, dy1, Z3, joists=False)
    fb_boards(p, r, x0 - 0.6, dx1, y0 - 0.6, dy0, Z3, joists=False)
    fb_rail(p, (dx0 + 1.6, dy1), (dx1 - 0.6, dy1), Z3, h=2.2)
    for (ax, ay), (bx, by) in (((x0 - 0.5, y0 - 0.5), (x1 + 0.5, y0 - 0.5)), ((x1 + 0.5, y0 - 0.5), (x1 + 0.5, y1 + 0.5)),
                               ((x1 + 0.5, y1 + 0.5), (x0 - 0.5, y1 + 0.5)), ((x0 - 0.5, y1 + 0.5), (x0 - 0.5, y0 - 0.5))):
        fb_rail(p, (ax, ay), (bx, by), Z3, h=2.3)
    ZT = Z3 + 5.2
    for x in (x0, x1):
        for y in (y0, y1):
            p.box("Timber", (0.55, 0.55, ZT - Z3), (x, y, (Z3 + ZT) / 2))
            p.solid((0.55, 0.55, ZT - Z3), (x, y, (Z3 + ZT) / 2))
    e = 1.6
    apex = ZT + 4.4
    for ax, a0, a1, eo in (("x", x0 - e, x1 + e, y0 - e), ("x", x0 - e, x1 + e, y1 + e), ("y", y0 - e, y1 + e, x0 - e), ("y", y0 - e, y1 + e, x1 + e)):
        fb_slope(p, r, "Slate", ax, a0 + 0.8, a1 - 0.8, eo, ZT, 0.0, apex, row=1.0, tile=(1.0, 1.8), lining=True)
    p.tube("Gold", [(0, 0, apex - 0.3), (0, 0, apex + 1.2), (0, 0, apex + 2.4)], [0.35, 0.18, 0.06], 8)
    mb_finial(p, (0.0, 0.0, apex + 1.6), 1.2)
    for k in range(24):
        an = k / 24 * math.tau
        if abs(math.sin(an)) < 0.3 and math.cos(an) < 0:
            continue
        rr = 2.2
        p.box("Gold", (0.42, 0.3, 0.6), (math.cos(an) * rr, 0.0, Z3 + 2.9 + math.sin(an) * rr), ry=-an)
    for k in range(12):
        an = k / 12 * math.tau
        p.box("Rune", (0.2, 0.32, 0.2), (math.cos(an) * 2.65, 0.0, Z3 + 2.9 + math.sin(an) * 2.65), ry=-an)
    mb_orb(p, r, 0.0, 0.0, Z3 + 2.9, 1.1, light=True)
    # door
    mb_threshold(p, DX, Y0 - 0.5, 3.4)
    mb_noren(p, DX, Y0 - 0.5, 4.75, 2.8, 1.0, mat="ClothBlue")
    for s in (-1, 1):
        fb_wall_lamp(p, DX + s * 2.6, Y0, 4.2, 0.0, out=0.9, s=0.6)
    p.mark("Door", DX, Y0 - 0.8, 0.0, 0.0)
    # inside: ground study, stair along the walls to each floor
    fb_flags(p, r, ix0, ix1, iy0, iy1, FB_F0)
    fb_stair(p, r, ix0 + 0.1, iy1 - 1.3, 0, 7.4, FB_F0, Z1 + 0.2, 2.4, base=None, rails=(-1,), rail_mat="Timber", rail_from=2.0)
    fb_table(p, 1.2, -1.2, FB_F0, 2.8, 1.6)
    fb_chair(p, 1.2, -2.6, FB_F0, math.pi)
    fb_shelf(p, r, ix1, -0.6, FB_F0, 3.0, -math.pi / 2, kind="jars")
    fb_hang(p, 0.0, -1.0, 4.2, Z1 - 0.5, 0.6)
    p.mark("Npc", -2.4, -1.8, FB_F0, math.pi / 2)
    p.mark("Counter", 1.2, -2.8, FB_F0, math.pi)
    # first floor
    t1 = Z1 + 0.2
    hx = ix0 + 0.1 + 7.4
    fb_boards(p, r, ix0, ix1, iy0, iy1 - 2.6, t1, joists=False)
    fb_boards(p, r, hx, ix1, iy1 - 2.6, iy1, t1, joists=False)
    fb_rail(p, (ix0, iy1 - 2.6), (hx - 1.0, iy1 - 2.6), t1)
    fb_stair(p, r, ix1 - 1.3, iy0 + 0.2, 1, 6.4, t1, Z2 + 0.2, 2.4, base=None, rails=(1,), rail_mat="Timber", rail_from=2.0)
    mb_tatami(p, ix0 + 0.3, ix1 - 3.0, iy0 + 0.3, iy1 - 2.9, t1)
    mb_low_table(p, -1.4, -1.0, t1, 2.2, 1.4)
    for y, f in ((-2.3, 0.0), (0.3, math.pi)):
        mb_cushion(p, -1.4, y, t1, f)
    mb_sword_rack(p, -1.0, iy0 + 0.05, t1, 0.0)
    fb_hang(p, -1.0, -1.0, t1 + 3.0, Z2 - 0.4, 0.5)
    # second floor and a stair along the front wall up to the deck
    t2 = Z2 + 0.2
    hx2 = ix1 - 2.6
    sy2 = iy0 + 0.4 + 6.4
    fb_boards(p, r, ix0, hx2, iy0, iy1, t2, joists=False)
    fb_boards(p, r, hx2, ix1, sy2, iy1, t2, joists=False)
    fb_rail(p, (hx2, iy0 + 1.0), (hx2, sy2 - 1.2), t2)
    fb_stair(p, r, ix0 + 0.6, iy0 + 1.4, 0, 6.0, t2, Z3, 2.2, base=None, rails=(1,), rail_mat="Timber", rail_from=2.0)
    mb_futon(p, -1.6, 1.4, t2, 0.0)
    fb_chest(p, -3.6, 3.6, t2, math.pi)
    fb_hang(p, 0.0, 1.0, t2 + 2.8, Z3 - 0.4, 0.5)
    p.mark("Npc", 2.6, 2.6, Z3, 0.0)
    return p


# ---------------------------------------------------------------- pines for the mountain

def mb_pine(name, seed, height, lean=0.4):
    """a Japanese black pine: crooked trunk, flat cloud pads of needles"""
    p = FSPiece(name)
    r = random.Random(seed)
    tilt = Vector((math.cos(seed) * lean, math.sin(seed) * lean, 0))
    trunk = [Vector((0, 0, -1.2))]
    for i in range(1, 6):
        t = i / 5
        trunk.append(Vector((0, 0, height * t)) + tilt * height * 0.25 * t * t + Vector((r.uniform(-0.5, 0.5), r.uniform(-0.5, 0.5), 0)))
    p.tube("Bark", trunk, [height * 0.06, height * 0.05, height * 0.042, height * 0.034, height * 0.026, height * 0.018], 9)
    pads = [trunk[5] + Vector((0, 0, 0.6))]
    for i in range(6):
        k = 2 + i % 3
        an = i * 2.4 + r.uniform(-0.4, 0.4)
        out = Vector((math.cos(an), math.sin(an), 0))
        L = height * r.uniform(0.22, 0.36) * (1.15 - k * 0.12)
        tip = trunk[k] + out * L + Vector((0, 0, r.uniform(-0.3, 1.0)))
        p.tube("Bark", [trunk[k], trunk[k].lerp(tip, 0.5) + Vector((0, 0, 0.5)), tip], [height * 0.02, height * 0.014, height * 0.008], 6)
        pads.append(tip)
    for c in pads:
        rad = height * r.uniform(0.13, 0.19)
        tmp_pts = []
        n = 10
        for j in range(n):
            an = j / n * math.tau
            tmp_pts.append(c + Vector((math.cos(an) * rad * r.uniform(0.85, 1.1), math.sin(an) * rad * r.uniform(0.85, 1.1), 0)))
        top = c + Vector((0, 0, rad * 0.42))
        bot = c - Vector((0, 0, rad * 0.16))
        vs = tmp_pts + [top, bot]
        fs = [[j, (j + 1) % n, n] for j in range(n)] + [[(j + 1) % n, j, n + 1] for j in range(n)]
        p.add("Pine", vs, fs)
        for j in range(9):
            an = r.uniform(0, math.tau)
            d = r.uniform(0.2, 1.0) * rad
            q = c + Vector((math.cos(an) * d, math.sin(an) * d, rad * r.uniform(0.15, 0.45)))
            s = rad * r.uniform(0.7, 1.0)
            p.card("LeavesFine", q, s, s, r.uniform(0, math.tau), r.uniform(-1.5, -1.1))
    p.solid((height * 0.1, height * 0.1, height * 0.5), (trunk[2].x, trunk[2].y, height * 0.25))
    return p


def build_moon_buildings():
    out = [mb_shop(), mb_terrace(), mb_canal(), mb_teahouse(), mb_moon_tower()]
    for p in out:
        mb_compact(p, 12)
    out += [mb_pine("MPine", 3, 16.0, 0.35), mb_pine("MPineB", 7, 12.0, 0.7)]
    return out
