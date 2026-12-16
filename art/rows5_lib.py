"""Helpers for rows5.py (density pass job 5: Lamplighters Row K #85-#88, Chantry Row L #89-#92, Guild Close Row M #93-#96).
Runs after craft_lib.py, craft_props.py, craft_build.py, housesa_lib.py and rows3_lib.py in the same globals: A = the current
house, M = its plot frame (origin at the plot centre on the plot floor, front door towards local -Y). Every colour comes from
city_palette.py."""
import json as _json

# Lamplighters Row stands along Main Street at 174.1 degrees: keep each plot's exact yaw unless it is a quarter turn
for _p in _json.load(open(ART + r"\plan\density_plots.json"))["plots"]:
    if _p["block"] in ("K", "L", "M"):
        _p = dict(_p)
        _q = round(_p["yaw"] / (PI / 2)) * (PI / 2)
        _p["yaw"] = _q if abs(_p["yaw"] - _q) < 0.01 else _p["yaw"]
        PLOTS[_p["id"]] = _p

GREEN = tints(*CITY_LAWN)
HEAL = hexc(CITY_LAWN[2])
WOOL = tints(CITY_TRIM[0], CITY_PLASTER[0], CITY_PLASTER[1])
WILLOW = tints(CITY_TIMBER[2], CITY_GOLD, CITY_PLASTER[1])
AWN = {"navy": (NAVY, LINEN), "wine": (WINE, LINEN), "green": (hexc(CITY_GREEN_ROOF[1]), LINEN), "gold": (GOLD, LINEN),
       "teal": (TEAL_SH, LINEN)}


def hdress(f, x, sill, spring, w, rad=1.6, glass=True, jamb_from=None, sill_stone=True, base=1.0, colours=LIME, key=None):
    """hdress() (housesa_lib) with the dress pulled 0.2 to 0.6 closer to the wall, so window dress on a side wall near the plot
    margin stays inside it: voussoirs, keystone, gold boss, jambs and sill all within 1.05 of the outline."""
    g = A.stonework
    half = w / 2
    if glass:
        n = 10
        pts = [(x - half, sill), (x + half, sill)] + [(x + half * math.cos(PI * i / n), spring + half * math.sin(PI * i / n)) for i in range(n + 1)]
        extrude(A.glow, f, pts, "y", 0.12, 0.24, GLOW)
        A.box(A.R["Body_Frame"], f, (x, 0.2, (sill + spring) / 2 + half * 0.3), (0.3, 0.6, spring - sill + half * 0.6 - 0.4), OAK)
        for s_ in (-1, 1):
            A.box(A.R["Body_Frame"], f, (x + s_ * (w / 4 + 0.025), 0.2, spring), (w / 2 - 0.25, 0.5, 0.3), OAK)
    rr = half + rad / 2
    nv = max(7, round(PI * rr / 1.25))
    nv += 1 - nv % 2
    for i in range(nv + 1):
        t = PI * i / nv
        A.box(g, f, (x + math.cos(t) * rr, -0.3, spring + math.sin(t) * rr), (1.4, 1.2 + 0.2 * (i % 2), rad), rng.choice(colours), 0.1,
              Matrix.Rotation(PI / 2 - t, 3, "Y"))
    k0, k1 = snap(spring + half - 0.1, base), snap(spring + rr + 0.6 + rad / 2, base)
    A.box(g, f, (x, -0.4, (k0 + k1) / 2), (1.8, 1.3, k1 - k0), TRIM[0], 0.12)
    A.box(A.props, f, (x, -0.7, spring + rr + 0.35), (0.6, 0.2, 0.6), key or GOLD)
    j0 = sill if jamb_from is None else jamb_from
    nj = max(1, round((spring - j0) / 1.7))
    hj = (spring - j0) / nj
    for s in (-1, 1):
        for k in range(nj):
            wd = rad * (1.1 if (k + (s > 0)) % 2 == 0 else 0.9)
            b0, b1 = snap(j0 + k * hj + 0.07, base), snap(j0 + (k + 1) * hj - 0.07, base)
            A.box(g, f, (x + s * (half + rad / 2), -0.38, (b0 + b1) / 2), (wd, 1.3, b1 - b0), rng.choice(colours), 0.1)
    if sill_stone:
        A.box(g, f, (x, -0.5, sill - 0.375), (w + 2 * rad * 1.05 + 0.6, 1.1, 0.75), TRIM[1], 0.12)


def ground5(OUT, OPEN, MT, floor="planks", door=None, inset=0.85, tl=0.55, d1=1.0, big=3.0, courses=(1.5, 1.75, 2.0), colours=LIME,
            edges=None, bo=1.0):
    """Footing, coursed stone walls 1.0 to MT, a belt course, slim plaster linings (inner face inset from the outline), the
    floor and the open door leaves. Returns the room rectangle."""
    footing(OUT, d1, d1 - 0.15)
    A.use("Stone_Walls", "Body_Frame")
    hwalls(OUT, OPEN, 1.0, MT, big=big, courses=courses, colours=colours, edges=edges)
    A.use("Stone_Walls")
    ring(A.stonework, OUT, -0.35, bo, MT, MT + 0.6, TRIM)
    A.use("Stone_Base", "Body_Interior")
    hlinings(OUT, OPEN, FL, MT, inset=inset, tl=tl)
    x0, y0 = OUT[0]
    x1, y1 = OUT[2]
    if floor == "planks":
        planks(x0 + inset, x1 - inset, y0 + inset, y1 - inset, FL)
    else:
        A.use("Stone_Base")
        flags(A.stonework, x0 + inset, x1 - inset, y0 + inset, y1 - inset, FL, LIME + LIMED, 3.0, 0.34)
    if door:
        dx, dw = door
        threshold(dx, y0, dw, 0.0, inset)
        door_leaves(dx, y0 + inset, dw - 0.4, 7.4)
    return (x0 + inset, y0 + inset, x1 - inset, y1 - inset)


def rough_front(OUT, OPEN, z0, z1):
    """The rough-cut stone front (edge 0): big irregular blocks standing well proud, dressed openings."""
    F = Face(OUT[0], OUT[1])
    ops = [o for o in OPEN if edge_of(OUT, o[0]) == 0]
    hl = [hole(F, o, z0) for o in ops]
    masonry(F.f, -F.L / 2, F.L / 2, z0, z1, hl, thick=0.9, big=4.4, courses=(2.25, 2.5, 3.0), colours=LIMED + LIME[:2], bevel=0.22, out_max=0.32)
    for o in ops:
        pt, kind, w, sill, spring, rad = o
        hdress(F.f, F.lx(pt), sill, spring, w, rad, glass=kind == "win", jamb_from=max(sill, z0 + 0.02) if kind != "win" else None,
               sill_stone=kind == "win", base=z0, colours=LIMED)


# -- roofs ---------------------------------------------------------------------------------------------------------------
def gable_z(z, rise, reach, dist):
    """Height of an A.gable roof's tile underside at horizontal distance dist from its ridge line."""
    t = max(0.0, 1 - dist / reach)
    return z - 0.5 + rise * (0.55 * t + 0.45 * t * t)


def groof(cx, cy, z, xs, ys, rise, axis="x", over=0.7, side=0.6, colours=None):
    """A tiled gable over xs x ys centred on (cx, cy), eaves at z, ridge along axis; no end walls (see gable_wall).
    Returns the ridge-cap top."""
    colours = colours or TERRA
    if axis == "x":
        A.gable(M, cx, cy, z, xs, ys, rise, colours, over, side, None, 2.6, True)
    else:
        A.gable(M @ frame(cx, cy, 0, PI / 2), 0, 0, z, ys, xs, rise, colours, over, side, None, 2.6, True)
    return z - 0.5 + rise + 0.45


def gable_wall(f, hw, z, rise, reach, colour=None, th=0.6, g=None, timbers=True, win=None):
    """A gable-end infill in a wall frame f (X across, -Y out, Z up) from z up to 0.6 under a groof() roof. Built as a
    closed prism (the outline is counter-clockwise seen from outside), timbered on the outside face; win = (x, z, w, h)."""
    g = g or A.body
    n = 12
    top = [(-hw + 2 * hw * k / n, gable_z(z, rise, reach, abs(-hw + 2 * hw * k / n)) - 0.6) for k in range(n + 1)]
    top = [(x, max(zz, z + 0.2)) for x, zz in top]
    poly = [(-hw, z), (hw, z)] + list(reversed(top))[:]
    poly = [(-hw, z), (hw, z)] + [p for p in reversed(top)]
    clean = [poly[0]]
    for p in poly[1:]:
        if abs(p[0] - clean[-1][0]) > 0.01 or abs(p[1] - clean[-1][1]) > 0.01:
            clean.append(p)
    if abs(clean[-1][0] - clean[0][0]) < 0.01 and abs(clean[-1][1] - clean[0][1]) < 0.01:
        clean.pop()
    extrude(g, f, clean, "y", 0.0, th, colour or PLASTERS[0])
    if not timbers:
        return
    fr = A.R["Body_Frame"]
    zr = gable_z(z, rise, reach, 0.0) - 0.6
    A.beam(f, (-hw + 0.3, -0.2, z + 0.35), (hw - 0.3, -0.2, z + 0.35), 0.7, 0.45, OAK, (0, -1, 0), fr)
    A.beam(f, (0, -0.25, z + 0.7), (0, -0.25, zr - 0.5), 0.6, 0.5, OAK, (0, -1, 0), fr)
    for s in (-1, 1):
        x0 = s * hw * 0.78
        A.beam(f, (x0, -0.3, z + 0.7), (s * 0.5, -0.3, gable_z(z, rise, reach, 0.5) - 1.6), 0.5, 0.5, OAK2, (0, -1, 0), fr)
    if win:
        x, wz, w, h = win
        A.win(f, x, wz, w, h, None, False, -0.15)


def stone_flight(x0, y0, length, z0, z1, w, yaw=0.0, colours=None):
    """A solid stone stair rising along local +Y of yaw from (x0, y0) (centre of the bottom edge), z0 to z1 (Stone_Base)."""
    A.use("Stone_Base")
    g = A.stonework
    f = M @ frame(x0, y0, 0, yaw)
    n = max(2, math.ceil((z1 - z0) / 1.05))
    rise, tread = (z1 - z0) / n, length / n
    for k in range(n):
        top = z0 + (k + 1) * rise
        lo = min(G(*(M.inverted() @ f @ Vector((0, (k + 0.5) * tread, 0))).xy), z0) - 0.8
        A.box(g, f, (0, (k + 0.5) * tread, (lo + top) / 2), (w + 0.05 * (k % 2), tread + 0.02, top - lo), (colours or [TRIM[0], LIME[1], LIME[3]])[k % 3], 0.06)
    return rise, tread


def iron_rail(pts, z_of, h=3.2, g=None):
    """An iron handrail along local points pts; z_of(i) gives the walking height at point i."""
    g = g or A.props
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        A.beam(M, (a[0], a[1], z_of(i) + h), (b[0], b[1], z_of(i + 1) + h), 0.25, 0.25, IRON, (0, 0, 1), g)
    for i, p in enumerate(pts):
        A.box(g, M, (p[0], p[1], z_of(i) + h / 2), (0.25, 0.25, h), IRON)


# -- the shop street -----------------------------------------------------------------------------------------------------
def awning5(f, x, z, w, depth, kind="navy", brackets=True):
    """A striped canvas awning on a wall frame f (-Y out): sloped panel from z at the wall down to the front, scalloped
    valance, iron brackets. No collision (Props)."""
    cols = AWN[kind]
    n = max(4, round(w / 1.6))
    drop = depth * 0.45
    for i in range(n):
        x0, x1 = x - w / 2 + i * w / n, x - w / 2 + (i + 1) * w / n
        c = cols[i % 2]
        top = [(x0, -0.3, z), (x1, -0.3, z), (x1, -depth, z - drop), (x0, -depth, z - drop)]
        low = [(vx, vy, vz - 0.22) for vx, vy, vz in top]
        A.add(A.props, f, top + low, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], c)
        tip = z - drop - 0.22
        A.add(A.props, f, [(x0 + 0.02, -depth - 0.02, tip + 0.1), (x1 - 0.02, -depth - 0.02, tip + 0.1), ((x0 + x1) / 2, -depth - 0.02, tip - 0.9),
                           (x0 + 0.02, -depth + 0.1, tip + 0.1), (x1 - 0.02, -depth + 0.1, tip + 0.1), ((x0 + x1) / 2, -depth + 0.1, tip - 0.9)],
              [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], c)
    A.box(A.props, f, (x, -0.35, z + 0.2), (w + 0.4, 0.5, 0.45), OAK)
    if brackets:
        for s in (-1, 1):
            xx = x + s * (w / 2 - 0.4)
            A.beam(f, (xx, -0.3, z - drop - 1.6), (xx, -depth + 0.5, z - drop - 0.25), 0.22, 0.22, IRON, (1, 0, 0), A.props)


def stall_board(f, x, z, w, goods="mixed", out=1.5):
    """A fold-down stall board under a shop window (wall frame f, -Y out): the board on two iron chains, goods on it."""
    p = A.props
    A.box(A.R["Body_Frame"], f, (x, -0.35 - out / 2, z - 0.2), (w, out, 0.35), OAK2)
    A.box(A.R["Body_Frame"], f, (x, -0.35 - out + 0.15, z - 0.55), (w, 0.3, 0.4), OAK)
    for s in (-1, 1):
        A.beam(f, (x + s * (w / 2 - 0.3), -0.3, z + 2.6), (x + s * (w / 2 - 0.3), -0.35 - out + 0.3, z), 0.12, 0.12, IRON, (1, 0, 0), p)
        A.beam(f, (x + s * (w / 2 - 0.3), -0.75, z - 0.4), (x + s * (w / 2 - 0.3), -0.3, z - 1.6), 0.4, 0.4, OAK, (1, 0, 0), A.R["Body_Frame"])
    k = int(w // 1.1)
    for j in range(k):
        xx = x - w / 2 + 0.6 + j * (w - 1.2) / max(1, k - 1)
        yy = -0.35 - out / 2
        if goods == "swords":
            A.box(p, f, (xx, yy, z + 0.12), (0.3, out - 0.3, 0.1), BLADE)
            A.box(p, f, (xx, yy + out / 2 - 0.35, z + 0.16), (0.9, 0.25, 0.2), GOLD)
        elif goods == "jars":
            A.tube(p, f, xx, yy + 0.1 * (j % 2), z - 0.03, z + 0.7 + 0.3 * (j % 3), 0.32, 0.26, (TEAL_SH, HEAL, WINE, GOLD)[j % 4], 8)
        elif goods == "scrolls":
            A.tube(p, f @ frame(xx, yy, z + 0.3) @ Matrix.Rotation(PI / 2, 4, "X"), 0, 0, -out / 2 + 0.25, out / 2 - 0.25, 0.26, 0.26, PAPER, 8)
        elif goods == "herbs":
            A.tube(p, f, xx, yy, z - 0.03, z + 0.6, 0.4, 0.45, CLAY[j % 5], 8)
            leaf(p, f @ Vector((xx, yy, z + 1.0)), 0.48, GREEN[j % 4], 0.8)
        elif goods == "pies":
            A.tube(p, f, xx, yy, z - 0.03, z + 0.3, 0.5, 0.42, CRUST[j % 3], 10)
        else:
            A.box(p, f, (xx, yy, z + 0.3), (0.7, out - 0.5, 0.6), rng.choice(CLOTHS))


def trade_sign5(f, x, z, kind, reach=3.6):
    """A hanging board on an iron bracket out of a wall frame f (-Y out) with the trade's emblem on both faces."""
    p = A.props
    A.box(p, f, (x, -0.4, z + 0.2), (0.6, 0.8, 1.8), IRON)
    A.beam(f, (x, -0.5, z + 1.0), (x, -reach - 0.4, z + 1.0), 0.3, 0.3, IRON, (1, 0, 0), p)
    A.beam(f, (x, -0.5, z - 0.6), (x, -reach + 0.6, z + 0.9), 0.2, 0.2, IRON, (1, 0, 0), p)
    for dy in (-1.2, -reach + 0.2):
        A.box(p, f, (x, dy, z + 0.45), (0.1, 0.1, 1.0), IRON)
    bf = f @ frame(x, -reach / 2 - 0.5, z - 1.2) @ Matrix.Rotation(PI / 2, 4, "Z")
    A.box(p, bf, (0, 0, 0), (reach - 0.6, 0.35, 2.4), OAK2 if kind != "heal" else LINEN, 0.06)
    A.box(p, bf, (0, 0, 1.25), (reach - 0.3, 0.45, 0.2), GOLD)
    for s in (-1, 1):
        g = bf @ frame(0, s * 0.24, 0)
        if kind == "swords":
            for a in (-0.6, 0.6):
                A.box(p, g, (0, 0, 0), (0.18, 0.1, 2.0), BLADE, 0.0, Matrix.Rotation(a, 3, "Y"))
                A.box(p, g, (math.sin(a) * 0.75, 0, math.cos(a) * 0.75), (0.7, 0.1, 0.16), GOLD, 0.0, Matrix.Rotation(a, 3, "Y"))
        elif kind == "lantern":
            A.box(p, g, (0, 0, -0.1), (0.9, 0.1, 1.3), IRON)
            A.box(A.glow, g, (0, 0.04 * s, -0.1), (0.6, 0.1, 0.95), GOLD)
        elif kind == "scroll":
            A.box(p, g, (0, 0, 0), (1.6, 0.1, 1.5), PAPER)
            for zz in (-0.8, 0.8):
                A.tube(p, g @ frame(0, 0, zz) @ Matrix.Rotation(PI / 2, 4, "Y"), 0, 0, -1.0, 1.0, 0.18, 0.18, OAK, 8)
        elif kind == "heal":
            crystal(A.glow, g, 0, 0, -0.3, 0.45, 1.6, HEAL)
            A.box(p, g, (0, 0.02 * s, 0.0), (1.5, 0.1, 0.35), HEAL)
        elif kind == "gem":
            crystal(A.glow, g, -0.45, 0, -0.4, 0.35, 1.1)
            crystal(A.glow, g, 0.45, 0, -0.3, 0.3, 0.9, MANA2)
        elif kind == "note":
            note(g, 0, -0.4, 1.0, GOLD)
        elif kind == "rattle":
            A.box(p, g, (0, 0, -0.2), (0.3, 0.1, 1.6), OAK)
            A.box(p, g, (0, 0, 0.5), (1.1, 0.1, 0.7), LIGHTWOOD)
        elif kind == "chisel":
            A.box(p, g, (0.4, 0, -0.1), (0.25, 0.1, 1.8), STEEL[0], 0.0, Matrix.Rotation(0.5, 3, "Y"))
            A.box(p, g, (-0.5, 0, 0.0), (0.35, 0.1, 1.4), OAK, 0.0, Matrix.Rotation(-0.5, 3, "Y"))
            A.box(p, g, (-0.2, 0, 0.6), (1.1, 0.12, 0.6), LIGHTWOOD, 0.0, Matrix.Rotation(-0.5, 3, "Y"))
        elif kind == "wool":
            A.box(p, g, (0, 0, -0.2), (1.6, 0.1, 1.1), WOOL[0])
            A.box(p, g, (0.2, 0, 0.5), (0.5, 0.1, 0.5), WOOL[1])
            A.box(p, g, (-0.75, 0, 0.35), (0.35, 0.1, 0.35), IRON)
        elif kind == "lamp":
            A.box(p, g, (0, 0, 0.6), (0.9, 0.1, 0.2), IRON)
            A.glow.blob(g @ Vector((0, 0, -0.2)), 0.65, MANA)
        elif kind == "pie":
            extrude(p, g, circle(0, -0.2, 0.9, 12), "y", -0.05, 0.05, CRUST[0])
            for k in range(4):
                A.box(p, g, (-0.45 + k * 0.3, 0, -0.2), (0.08, 0.12, 1.2), CRUST[2])
        elif kind == "basket":
            A.box(p, g, (0, 0, -0.4), (1.5, 0.1, 1.0), WILLOW[0])
            for k in range(3):
                A.box(p, g, (0, 0.02, -0.75 + k * 0.33), (1.6, 0.12, 0.12), WILLOW[1])
            A.box(p, g, (0, 0, 0.45), (1.0, 0.1, 0.18), WILLOW[2])


def note(f, x, z, s=1.0, colour=None, y=0.0):
    """A painted music note on a face (f, -Y out): an oval head, a stem and a flag."""
    c = colour or GOLD
    extrude(A.props, f, [(x + 0.45 * s * math.cos(2 * PI * k / 8), z + 0.32 * s * math.sin(2 * PI * k / 8)) for k in range(8)], "y", y - 0.06, y + 0.06, c)
    A.box(A.props, f, (x + 0.38 * s, y, z + 0.9 * s), (0.12 * s, 0.1, 1.7 * s), c)
    A.box(A.props, f, (x + 0.65 * s, y, z + 1.55 * s), (0.5 * s, 0.1, 0.18 * s), c, 0.0, Matrix.Rotation(0.5, 3, "Y"))


def door_closed(f, x, z0, w=3.6, h=6.6, colour=None):
    """A closed plank door on the outside of a wall frame f (-Y out): leaf, strap hinges, a ring, a stone or oak frame."""
    A.box(A.R["Body_Frame"], f, (x, -0.2, z0 + h / 2 + 0.2), (w + 1.0, 0.5, h + 0.4), OAK)
    A.box(A.props, f, (x, -0.55, z0 + h / 2), (w, 0.3, h), colour or OAK2)
    for zz in (z0 + 1.2, z0 + h - 1.2):
        A.box(A.props, f, (x - 0.3, -0.75, zz), (w - 0.6, 0.12, 0.35), IRON)
    A.tube(A.props, f @ Matrix.Rotation(PI / 2, 4, "X"), x + w / 2 - 0.6, z0 + h / 2, 0.7, 0.8, 0.3, 0.3, GOLD, 8)


def bracket_lantern(f, x, z, reach=2.0, warm=True):
    """A lit lantern hung from a scrolled iron bracket over a door (f, -Y out): warm candle glow or a mana crystal."""
    p = A.props
    A.box(p, f, (x, -0.25, z + 0.6), (0.5, 0.5, 1.6), IRON)
    A.beam(f, (x, -0.3, z + 1.2), (x, -reach, z + 1.2), 0.25, 0.25, IRON, (1, 0, 0), p)
    A.beam(f, (x, -0.3, z), (x, -reach * 0.7, z + 1.15), 0.18, 0.18, IRON, (1, 0, 0), p)
    lf = f @ frame(x, -reach, z - 0.4)
    A.box(p, lf, (0, 0, 1.25), (0.15, 0.15, 0.5), IRON)
    A.box(p, lf, (0, 0, 0.95), (1.2, 1.2, 0.2), IRON)
    A.box(p, lf, (0, 0, -0.55), (1.0, 1.0, 0.2), IRON)
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box(p, lf, (sx * 0.45, sy * 0.45, 0.2), (0.12, 0.12, 1.5), IRON)
    if warm:
        A.box(A.glow, lf, (0, 0, 0.15), (0.7, 0.7, 1.1), GOLD)
    else:
        crystal(A.glow, lf, 0, 0, -0.45, 0.32, 1.1)


# -- trade props ---------------------------------------------------------------------------------------------------------
def sword_rack(x, y, z, yaw=0.0, n=5, w=4.6):
    """An outdoor rack of swords standing point down in a slotted oak frame, a crossed pair on the end board."""
    f = M @ frame(x, y, z, yaw)
    g = A.props
    for s in (-1, 1):
        A.box(g, f, (s * w / 2, 0, 1.5), (0.45, 1.4, 3.0), OAK)
    A.box(g, f, (0, 0, 2.9), (w + 0.4, 1.0, 0.4), OAK2)
    A.box(g, f, (0, 0, 0.5), (w + 0.4, 1.3, 0.4), OAK2)
    for k in range(n):
        sword(f, -w / 2 + 0.6 + k * (w - 1.2) / (n - 1), 0.0, 4.6 + 0.2 * (k % 2), 2.6 + 0.3 * (k % 3), LEATHER[k % 3], "z", (k % 2) - 0.5)
    cf = f @ frame(w / 2 + 0.25, 0, 0, PI / 2)
    for a in (-0.55, 0.55):
        A.box(g, cf, (0, -0.05, 1.7), (0.16, 0.1, 2.0), BLADE, 0.0, Matrix.Rotation(a, 3, "Y"))


def contract_board(f, x, z, w=4.4, h=3.0):
    """A notice board of contracts and bounties on a wall frame (-Y into the room / out of the wall)."""
    A.box(A.R["Body_Interior"], f, (x, -0.2, z), (w + 0.5, 0.4, h + 0.5), OAK)
    A.box(A.props, f, (x, -0.45, z), (w, 0.1, h), LIGHTWOOD)
    for k in range(7):
        px = x - w / 2 + 0.7 + (k % 4) * (w - 1.4) / 3 + 0.2 * (k // 4)
        pz = z + (0.55 if k < 4 else -0.65) + 0.1 * (k % 2)
        A.box(A.props, f, (px, -0.53 - 0.02 * (k % 3), pz), (0.9, 0.06, 1.05), PAPER if k % 3 else hexc(CITY_PLASTER[1]))
        A.box(A.props, f, (px, -0.6 - 0.02 * (k % 3), pz + 0.42), (0.16, 0.06, 0.16), WINE if k % 2 else GOLD)


def herb_pot(x, y, z, r=0.8, h=1.4, colour=None):
    f = M @ frame(x, y, z)
    A.tube(A.props, f, 0, 0, 0, h, r * 0.8, r, colour or rng.choice(CLAY), 10)
    A.tube(A.props, f, 0, 0, h, h + 0.25, r * 1.08, r * 1.08, CLAY[3], 10)
    for k in range(3):
        a = 2 * PI * k / 3 + rng.uniform(0, 1)
        leaf(A.props, f @ Vector((math.cos(a) * r * 0.4, math.sin(a) * r * 0.4, h + 0.45 + 0.25 * k)), r * 0.55, GREEN[k % 4], 0.85)


def cradle(x, y, z=FL, yaw=0.0, cover=None):
    """A rocking cradle on curved runners with a hooded end."""
    f = M @ frame(x, y, z, yaw)
    g = A.props
    for s in (-1, 1):
        extrude(g, f @ frame(0, s * 1.0, 0), [(-2.0, 0.5), (-1.0, 0.1), (0.0, 0.0), (1.0, 0.1), (2.0, 0.5), (2.0, 0.75), (1.0, 0.35), (0.0, 0.25),
                                             (-1.0, 0.35), (-2.0, 0.75)], "y", -0.12, 0.12, OAK2)
    A.box(g, f, (0, 0, 1.3), (3.2, 2.0, 0.25), LIGHTWOOD)
    for s in (-1, 1):
        A.box(g, f, (0, s * 0.95, 1.95), (3.2, 0.2, 1.1), LIGHTWOOD)
        A.box(g, f, (s * 1.5, 0, 1.95), (0.2, 1.7, 1.1), LIGHTWOOD)
    A.box(g, f, (1.3, 0, 2.9), (0.8, 2.0, 0.2), OAK2)
    A.box(g, f, (-0.1, 0, 1.6), (2.6, 1.6, 0.4), cover or LINEN)
    A.box(g, f, (-1.0, 0, 1.85), (0.8, 1.3, 0.3), hexc(CITY_PLASTER[0]))


def scroll_rack(f, x, w, z0, rows=4, cols=5, depth=1.4, cell=1.2):
    """A pigeonhole rack of rolled scrolls on a wall frame (-Y into the room)."""
    b = A.R["Body_Interior"]
    h = rows * cell
    for k in range(rows + 1):
        A.box(b, f, (x, -depth / 2, z0 + k * cell), (w, depth, 0.2), OAK2)
    for j in range(cols + 1):
        A.box(b, f, (x - w / 2 + j * w / cols, -depth / 2, z0 + h / 2), (0.2, depth, h), OAK)
    A.box(b, f, (x, -0.1, z0 + h / 2), (w, 0.2, h), OAK2)
    for k in range(rows):
        for j in range(cols):
            cx = x - w / 2 + (j + 0.5) * w / cols
            n = 2 + (j + k) % 2
            for q in range(n):
                r = 0.2 + 0.03 * ((j + q) % 3)
                A.tube(A.props, f @ frame(cx - 0.3 + q * 0.3, -depth / 2 - 0.05 * q, z0 + k * cell + 0.1 + r + (0.3 if q == 2 else 0.0))
                       @ Matrix.Rotation(PI / 2, 4, "X"), 0, 0, -depth / 2 + 0.15, depth / 2 - 0.1 + 0.1 * (q % 2), r, r,
                       (PAPER, hexc(CITY_PLASTER[1]), LINEN)[(j + k + q) % 3], 8)


def lectern(x, y, z=FL, yaw=0.0, glow=False):
    f = M @ frame(x, y, z, yaw)
    g = A.piece("Counter")
    A.box(g, f, (0, 0, 0.2), (2.0, 1.6, 0.4), OAK2)
    A.box(g, f, (0, 0, 2.0), (0.7, 0.7, 3.4), OAK)
    A.box(g, f, (0, 0, 3.8), (2.4, 1.6, 0.3), OAK2, 0.0, Matrix.Rotation(0.35, 3, "X"))
    A.box(A.props, f, (0, -0.05, 4.0), (2.0, 1.3, 0.12), PAPER, 0.0, Matrix.Rotation(0.35, 3, "X"))
    A.box(A.props, f, (0, -0.05, 4.07), (0.1, 1.3, 0.12), WINE, 0.0, Matrix.Rotation(0.35, 3, "X"))
    if glow:
        crystal(A.glow, f, 0.9, 0.5, 4.3, 0.2, 0.6)


def gem_case(x, y, length, z=FL, yaw=0.0):
    """A jeweller's display counter: panelled base, a glazed top glowing faintly, gems and rings on velvet inside."""
    g, f = counter(x, y, length, 2.4, z, yaw, 3.6, NAVY)
    A.box(A.props, f, (0, -0.1, 3.75), (length - 0.4, 2.0, 0.12), WINE)
    for k in range(int(length / 0.9)):
        xx = -length / 2 + 0.6 + k * 0.9
        if k % 3 == 0:
            crystal(A.glow, f, xx, -0.3 + 0.3 * (k % 2), 3.85, 0.18, 0.5, (MANA, MANA2, HEAL)[k % 3])
        else:
            annulus(A.props, xx, -0.2 + 0.3 * (k % 2), 0.16, 0.26, 3.82, 3.9, GOLD, 8, f)
    for s in (-1, 1):
        A.box(A.props, f, (s * (length / 2 - 0.1), -0.1, 4.4), (0.2, 2.0, 1.2), OAK)
    A.box(A.glow, f, (0, -0.1, 5.05), (length, 2.0, 0.1), GLOW)
    return g, f


def wool_bale(m, x, y, z, w=2.4, d=1.8, h=1.6, yaw=0.0, colour=None):
    """A bale of wool in sacking, roped twice round."""
    f = m @ frame(x, y, z, yaw)
    A.box(A.props, f, (0, 0, h / 2), (w, d, h), colour or rng.choice(WOOL), 0.3)
    for t in (-w * 0.25, w * 0.25):
        A.box(A.props, f, (t, 0, h / 2), (0.18, d + 0.12, h + 0.12), ROPE)


def hoist(x, y_wall, z, out=3.2, hang=4.0, bale=True):
    """A hoist beam out of a loft gable (front at y_wall, towards -y) with a pulley block, a rope and a hanging bale."""
    p = A.props
    A.box(A.R["Body_Frame"], M, (x, y_wall - out / 2 + 0.3, z), (0.8, out + 0.6, 0.8), OAK)
    A.beam(M, (x, y_wall - 0.2, z - 2.2), (x, y_wall - out * 0.55, z - 0.35), 0.5, 0.5, OAK2, (1, 0, 0), A.R["Body_Frame"])
    A.tube(p, M @ frame(x, y_wall - out + 0.4, z - 0.9) @ Matrix.Rotation(PI / 2, 4, "Y"), 0, 0, -0.3, 0.3, 0.55, 0.55, IRON, 10)
    A.box(p, M, (x, y_wall - out + 0.4, z - 0.4), (0.2, 0.2, 0.6), IRON)
    for dx in (-0.45, 0.45):
        A.box(p, M, (x + dx * 0.4, y_wall - out + 0.4 + dx, z - 0.9 - hang / 2), (0.12, 0.12, hang), ROPE)
    if bale:
        wool_bale(M, x, y_wall - out + 0.4, z - 1.3 - hang - 1.5, 2.2, 1.6, 1.5, 0.0)


def lamp_globe(g, m, x, y, z, r=0.5, colour=None):
    """A mana-lamp globe: a glowing sphere in a little iron cage with a hanging hook (bottom at z)."""
    g.blob(m @ Vector((x, y, z + r)), r, colour or MANA)
    for k in range(2):
        A.box(A.props, m, (x, y, z + r), (2 * r + 0.15, 0.12, 0.12), IRON, 0.0, Matrix.Rotation(k * PI / 2, 3, "Z"))
    A.box(A.props, m, (x, y, z + 2 * r + 0.12), (0.5, 0.5, 0.2), IRON)
    A.box(A.props, m, (x, y, z + 2 * r + 0.45), (0.1, 0.1, 0.5), IRON)


def globe_rack(x, y, z, yaw=0.0, w=5.0, h=6.2, rows=2, per=4):
    """A tall oak rack of hanging crystal lamp globes, teal glow (the mana-lamp keeper's stock)."""
    f = M @ frame(x, y, z, yaw)
    p = A.props
    for s in (-1, 1):
        A.box(p, f, (s * w / 2, 0, h / 2), (0.45, 0.45, h), OAK)
        A.box(p, f, (s * w / 2, 0, 0.15), (0.7, 2.0, 0.3), OAK2)
    for k in range(rows):
        zz = h - 0.4 - k * 2.6
        A.box(p, f, (0, 0, zz), (w + 0.3, 0.3, 0.3), OAK2)
        for j in range(per):
            xx = -w / 2 + 0.8 + j * (w - 1.6) / (per - 1)
            lamp_globe(A.glow, f, xx, 0, zz - 1.65, 0.45 + 0.08 * ((j + k) % 2), (MANA, MANA2)[(j + k) % 2])


def basket(m, x, y, z, r=1.0, h=1.2, colour=None, handle=False):
    c = colour or rng.choice(WILLOW)
    A.tube(A.props, m, x, y, z, z + h, r * 0.78, r, c, 10)
    A.tube(A.props, m, x, y, z + h, z + h + 0.18, r * 1.06, r * 1.06, WILLOW[(WILLOW.index(c) + 1) % 3] if c in WILLOW else WILLOW[1], 10)
    if handle:
        A.box(A.props, m, (x, y, z + h + 0.9), (2 * r, 0.16, 0.16), c)
        for s in (-1, 1):
            A.box(A.props, m, (x + s * r * 0.95, y, z + h + 0.45), (0.16, 0.16, 0.95), c)


def basket_stack(x, y, z, z_top, r0=1.4):
    """Baskets stacked one in another up to z_top (the basket-weaver's stock, piled to the eaves)."""
    zz, k = z, 0
    while zz < z_top - 0.8:
        r = r0 * (1 - 0.05 * (k % 3))
        h = 1.0 + 0.2 * (k % 2)
        basket(M, x + 0.12 * ((k % 3) - 1), y + 0.1 * (k % 2), zz, r, h, WILLOW[k % 3])
        zz += h * 0.72
        k += 1
    return zz


def steam_vent(x, y, z0, z1):
    """An iron steam pipe from the bake-oven through the roof: a hooded cap and a stay."""
    A.tube(A.props, M, x, y, z0, z1, 0.55, 0.55, IRON, 10)
    A.tube(A.props, M, x, y, z1, z1 + 0.25, 0.75, 0.75, IRON, 10)
    A.tube(A.props, M, x, y, z1 + 0.9, z1 + 1.1, 1.0, 0.3, IRON, 10)
    for k in range(3):
        a = 2 * PI * k / 3
        A.box(A.props, M, (x + math.cos(a) * 0.55, y + math.sin(a) * 0.55, z1 + 0.6), (0.12, 0.12, 0.7), IRON)
    for k in range(3):
        A.props.blob(W(x + 0.3 * k, y - 0.2 * k, z1 + 1.4 + 0.6 * k), 0.4 + 0.12 * k, LINEN, 0.8)


def pie(m, x, y, z, r=0.55, colour=None):
    A.tube(A.props, m, x, y, z, z + 0.32, r, r * 0.88, colour or rng.choice(CRUST), 10)
    A.tube(A.props, m, x, y, z + 0.32, z + 0.42, r * 0.7, r * 0.3, CRUST[0], 10)


def stone_block(x, y, z, sx, sy, sz, yaw=0.0, colour=None):
    A.box(A.R["Body_Interior"], M @ frame(x, y, z, yaw), (0, 0, sz / 2), (sx, sy, sz), colour or rng.choice(LIME + LIMED), 0.12)


def statue_rough(x, y, z, yaw=0.0):
    """A half-carved knight on a plinth: the top finished (helm, shoulders, a sword held down), the bottom still block."""
    f = M @ frame(x, y, z, yaw)
    g = A.props
    A.box(g, f, (0, 0, 0.6), (2.8, 2.4, 1.2), LIMED[0], 0.12)
    A.box(g, f, (0, 0, 2.4), (2.2, 1.8, 2.4), LIME[2], 0.15)
    A.box(g, f, (0, 0, 4.5), (2.0, 1.3, 1.8), LIME[0], 0.1)
    A.box(g, f, (0, 0, 5.8), (2.6, 1.2, 0.8), LIME[0], 0.1)
    A.box(g, f, (0, 0, 6.8), (1.0, 1.0, 1.2), LIME[1], 0.15)
    A.box(g, f, (0, -0.7, 4.0), (0.3, 0.3, 3.4), LIME[3])
    A.box(g, f, (0, -0.7, 5.6), (1.2, 0.3, 0.3), LIME[3])


def chisel_set(m, x, y, z):
    for k in range(3):
        A.box(A.props, m, (x - 0.5 + k * 0.5, y, z + 0.06), (0.15, 1.4, 0.12), STEEL[k % 3])
        A.box(A.props, m, (x - 0.5 + k * 0.5, y + 0.85, z + 0.1), (0.25, 0.6, 0.2), OAK)
    A.box(A.props, m, (x + 1.3, y, z + 0.25), (0.9, 0.6, 0.5), LIGHTWOOD)
    A.box(A.props, m, (x + 1.3, y + 0.8, z + 0.15), (0.2, 1.2, 0.2), OAK)


def watch_rattle(f, x, z):
    """A watchman's rattle hung on a peg by the door (f, -Y out): handle, ratchet box, two clappers."""
    p = A.props
    A.box(p, f, (x, -0.35, z + 1.1), (0.25, 0.7, 0.25), IRON)
    A.box(p, f, (x, -0.7, z + 0.6), (0.3, 0.3, 1.0), OAK)
    A.box(p, f, (x, -0.7, z - 0.05), (0.7, 0.6, 0.5), LIGHTWOOD)
    for s in (-1, 1):
        A.box(p, f, (x + s * 0.3, -0.75, z - 0.75), (0.12, 0.45, 1.0), OAK2)


def lantern_hook(f, x, z, reach=1.8):
    """An iron lantern hook out of the wall with the watch lantern on it (f, -Y out)."""
    p = A.props
    A.box(p, f, (x, -0.2, z), (0.5, 0.4, 0.9), IRON)
    A.beam(f, (x, -0.3, z + 0.2), (x, -reach, z + 0.2), 0.22, 0.22, IRON, (1, 0, 0), p)
    A.box(p, f, (x, -reach, z - 0.2), (0.15, 0.15, 0.7), IRON)
    lf = f @ frame(x, -reach, z - 1.9)
    A.tube(p, lf, 0, 0, 0, 0.25, 0.55, 0.55, IRON, 8)
    A.tube(A.glow, lf, 0, 0, 0.25, 1.2, 0.42, 0.42, GOLD, 8)
    A.tube(p, lf, 0, 0, 1.2, 1.6, 0.6, 0.15, IRON, 8)
