"""Helpers for rows2.py (density pass job 2: rows C, D and E, houses #51 to #62). Runs after craft_lib.py, craft_props.py,
craft_build.py and housesa_lib.py in the same globals (A = the current house, M = its plot frame: origin at the plot centre
on the plot floor, front door towards local -Y). Every colour comes from city_palette.py through craft_lib's names.

Plot layout used by every house (local studs):
  wall line (OUT) = plot edge - margin - EDGE, margin 2 (1.5 on a party-wall side); the coursed masonry, footing and quoins
  stand out up to 0.95 past the wall line, so the solid walls stay inside the margin.
  ground floor top FL = 1.0, ground storey walls to MT = 13.0, upper floor deck top Z2 = 13.6 (11.2 clear under the joists)."""
import json as _json
import types as _types

for _p in _json.load(open(ART + r"\plan\density_plots.json"))["plots"]:
    PLOTS[_p["id"]] = _p

# craft_lib keeps a few non-palette prop tints; every one is re-pointed at the city palette here (as housesb_lib does)
GLOW = hexc(CITY_PLASTER[0])
LEAF = tints(*CITY_LAWN)
FLOWER = [WINE, GOLD, hexc(CITY_PLASTER[1])]
STEEL = tints(CITY_TRIM[0], CITY_TRIM[1], CITY_STONE_DARK[0])
BLADE = hexc(CITY_TRIM[0])
LEATHER = tints(*CITY_TIMBER)
COAL = IRON
EMBER = GOLD
WATER = hexc(CITY_TEAL_DARK[0])
WATERD = hexc(CITY_TEAL_DARK[2])
ROPE = hexc(CITY_PLASTER[1])
STRAWC = hexc(CITY_GOLD)
CLOTHS = tints(CITY_WINE, CITY_NAVY, CITY_TEAL[2], CITY_GOLD, CITY_NAVY)

INS = 0.9
TL = 0.6
EDGE = 1.0
MT, Z2 = 13.0, 13.6
GREEN_DOOR = hexc(CITY_GREEN_ROOF[2])
INFO = {}


def npc(x, y, z):
    g = A.piece("NPC")
    A.box(g, M, (x, y, z + 0.09), (0.5, 0.5, 0.08), GOLD)


def win_(pt, w=3.6, sill=FL + 3.0, spring=FL + 7.0, rad=1.4):
    return (pt, "win", w, sill, spring, rad)


def door_(pt, w=5.0, spring=FL + 7.2, rad=1.6):
    return (pt, "door", w, FL + 0.02, spring, rad)


def local_of(pid, wx, wy):
    p = PLOTS[pid]
    c, s = math.cos(p["yaw"]), math.sin(p["yaw"])
    dx, dy = wx - p["centre"][0], wy - p["centre"][1]
    return c * dx + s * dy, -s * dx + c * dy


def lot(pid):
    """The usable wall-line rectangle of a plot and its party / wedge sides (side -1 = local west, +1 = local east)."""
    p = PLOTS[pid]
    party, wedge = {}, {}
    for q in p["party_walls"]:
        party[1 if local_of(pid, *PLOTS[q]["centre"])[0] > 0 else -1] = q
    if p["block"] == "C":
        for q in (pid - 1, pid + 1):
            if q in PLOTS and PLOTS[q].get("block") == "C":
                dy = p["yaw"] - PLOTS[q]["yaw"]
                wedge[1 if local_of(pid, *PLOTS[q]["centre"])[0] > 0 else -1] = (q, abs(math.atan2(math.sin(dy), math.cos(dy))) / 2)
    mL = 1.5 if -1 in party else 2.0
    mR = 1.5 if 1 in party else 2.0
    w, d = p["w"], p["d"]
    return _types.SimpleNamespace(w=w, d=d, mL=mL, mR=mR, party=party, wedge=wedge, maxh=p["max_height"],
                                  XL=-w / 2 + mL + EDGE, XR=w / 2 - mR - EDGE, YF=-d / 2 + 2 + EDGE, YB=d / 2 - 2 - EDGE)


def begin(name, pid, seed):
    hstart(name, pid, seed)
    for k in ("Stone_Steps", "Stone_Party"):
        A.R[k] = Roll(name + "_" + k)
    L = lot(pid)
    A.lot = L
    return L


def remember(pid, OUT, Z3, zlo):
    INFO[pid] = _types.SimpleNamespace(A=A, M=M, OUT=OUT, Z3=Z3, zlo=zlo)


def activate(pid):
    global A, M
    A, M = INFO[pid].A, INFO[pid].M
    globals()["A"], globals()["M"] = A, M


# -- shell ---------------------------------------------------------------------------------------------------------------
def hquoins(OUT, z0, z1, long=2.6, short=1.6, p=0.85, skip=()):
    for i in range(len(OUT)):
        if i in skip:
            continue
        a, v, c = OUT[i - 1], OUT[i], OUT[(i + 1) % len(OUT)]
        if turn(a, v, c) > 0:
            quoins(v, Face(a, v).n, Face(v, c).n, z0, z1, long, short, p)


def shell(OUT, OPEN, key=None, colours=LIME, top=MT, qlong=2.6, qshort=1.6, qp=0.85, floor_rects=None, edges=None):
    """Footing, coursed walls with every opening dressed, quoins, the belt course, plaster linings and a plank floor."""
    A.use("Stone_Base")
    zlo = ground_low(offset(OUT, 1.0)) - 0.65
    extrude(A.stonework, M, offset(OUT, 0.9), "z", zlo, 0.5, LIMED[0])
    extrude(A.stonework, M, offset(OUT, 0.8), "z", 0.5, 0.95, LIMED[1])
    A.use("Stone_Walls", "Body_Frame")
    n = len(OUT)
    for i in range(n):
        if edges is not None and i not in edges:
            continue
        F = Face(OUT[i], OUT[(i + 1) % n])
        ops = [o for o in OPEN if edge_of(OUT, o[0]) == i]
        hl = [hole(F, o, 0.5) for o in ops]
        masonry(F.f, -F.L / 2, F.L / 2, 0.5 + 0.09 * (i % 2), top - 0.09 * (i % 2), hl, thick=THICK, big=3.0, courses=(1.5, 1.75, 2.0),
                colours=colours, out_max=0.15)
        for o in ops:
            pt, kind, w, sill, spring, rad = o
            if kind in ("door", "open"):
                hdress(F.f, F.lx(pt), sill, spring, w, rad, glass=False, jamb_from=max(sill, 0.52), sill_stone=False, base=0.5, colours=colours, key=key)
            else:
                hdress(F.f, F.lx(pt), sill, spring, w, rad, base=0.5, colours=colours, key=key)
    hquoins(OUT, 0.5, top, qlong, qshort, qp)
    A.use("Stone_Walls")
    ring(A.stonework, OUT, -0.35, 1.0, top, top + 0.6, TRIM)
    A.use("Stone_Base", "Body_Interior")
    hlinings(OUT, OPEN, FL, top, PLASTER_IN, INS, TL, 4.0)
    for r in floor_rects or [bbox(OUT)]:
        planks(r[0] + INS, r[2] - INS, r[1] + INS, r[3] - INS, FL)
    return zlo


def bbox(OUT):
    xs, ys = [p[0] for p in OUT], [p[1] for p in OUT]
    return (min(xs), min(ys), max(xs), max(ys))


def storey(R, z0, h, bays, shutters=None, flowers=False, closed=True, doors=None, skip=(), plaster=None):
    """A half-timbered storey on R = (x0, y0, x1, y1) (faces 0 front, 1 east, 2 back, 3 west). doors: {face: [(x, w), ...]} in
    the face's own x, each cut through the plaster and framed (8 high). closed=True hangs curtains in every lit window."""
    o = rect(*R)
    bi = A.R["Body_Interior"]
    A.use("Stone_Walls", "Body_Frame")
    for i in range(4):
        if i in skip:
            continue
        F = Face(o[i], o[(i + 1) % 4], z0)
        side = i in (1, 3)
        L = F.L - (2.3 if side else 0.0)
        dd = (doors or {}).get(i, [])
        holes = [(x - w / 2, x + w / 2, -1.0, 8.0) for x, w in dd]
        holed_wall(A.body, F.f, -L / 2, L / 2, 0.2, 1.15, 0.0, h, holes, plaster or PLASTERS[i % 2])
        pat = bays.get(i, "")
        if not pat:
            continue
        ff = F.f @ Matrix.Translation((0.05, -0.05, 0)) if side else F.f
        if dd:
            cuts = sorted([(x - w / 2 - 0.5, x + w / 2 + 0.5) for x, w in dd])
            edges_ = [-F.L / 2] + [c for ab in cuts for c in ab] + [F.L / 2]
            segs = [(edges_[k], edges_[k + 1]) for k in range(0, len(edges_), 2)]
            per = max(1, len(pat) // len(segs))
            for k, (a, b) in enumerate(segs):
                if b - a < 1.5:
                    continue
                sub = pat[k * per:(k + 1) * per] or "x"
                nb = max(1, min(len(sub), round((b - a) / 3.5)))
                A.timber(ff @ Matrix.Translation(((a + b) / 2, 0, 0)), b - a, h, sub[:nb], shutters, flowers and i == 0, side)
            for x, w in dd:
                for s in (-1, 1):
                    A.box(A.body, F.f, (x + s * (w / 2 + 0.3), -0.2, 4.1), (0.6, 0.9, 8.2), OAK)
                A.box(A.body, F.f, (x, -0.25, 8.45), (w + 1.6, 1.0, 0.7), OAK)
                A.box(A.R["Body_Interior"], F.f, (x, 0.45, 0.05), (w + 0.4, 2.0, 0.3), OAK2)
            continue
        A.timber(ff, F.L, h, pat, shutters, flowers and i == 0, side)
        n = len(pat)
        step = F.L / n
        for k in range(n + 1):
            x = -F.L / 2 + k * step
            if side and k in (0, n):
                continue
            lim = L / 2 - 0.4 if side else L / 2 - 1.6
            A.box(bi, F.f, (max(-lim, min(lim, x)), 1.32, h / 2), (0.7, 0.34, h - 0.2), OAK)
        for k, kind in enumerate(pat):
            if kind not in "ws":
                continue
            x = -F.L / 2 + (k + 0.5) * step
            w = min(step - 2.0, 4.4 if kind == "w" else 2.8)
            tall = h * (0.46 if kind == "w" else 0.34)
            A.box(A.glow, F.f, (x, 1.21, h * 0.57), (w, 0.1, tall), GLOW)
            for s in (-1, 1):
                A.box(bi, F.f, (x + s * (w / 2 + 0.2), 1.27, h * 0.57), (0.4, 0.22, tall + 0.8), OAK2)
                A.box(bi, F.f, (x, 1.32, h * 0.57 + s * (tall / 2 + 0.2)), (w, 0.4, 0.4), OAK2)
            if closed:
                g = ff
                col = CLOTHS[(k + i) % len(CLOTHS)]
                for s in (-1, 1):
                    A.box(A.props, g, (x + s * (w / 2 - 0.4), -0.33, h * 0.57 - 0.2), (0.75, 0.07, tall - 0.4), col)
                A.box(A.props, g, (x, -0.33, h * 0.57 + tall / 2 - 0.3), (w - 0.2, 0.07, 0.55), col)


def jetty_brackets(x0, x1, y_wall, z, n, out=-1):
    for k in range(n):
        x = x0 + k * (x1 - x0) / (n - 1)
        A.box(A.R["Body_Frame"], M, (x, y_wall + out * 0.5, z - 0.25), (0.8, 1.0, 0.5), OAK)
        A.beam(M, (x, y_wall + out * 0.3, z - 3.0), (x, y_wall + out * 1.0, z - 0.5), 0.6, 0.6, OAK2, (1, 0, 0), A.R["Body_Frame"])


# -- roofs ---------------------------------------------------------------------------------------------------------------
def gable_z(z, rise, reach, dist):
    """Height of a roofing() gable's tile underside at horizontal distance dist from its ridge line."""
    t = max(0.0, 1 - dist / reach)
    return z - 0.5 + rise * (0.55 * t + 0.45 * t * t)


def jerkin_roof(cx, cy, z, W, D, R, t0=0.55, over=0.8, side=0.6, colours=None, ends=None):
    """A half-hipped (jerkinhead) roof, ridge along local X: full gables up to t0 of the rise, hipped above."""
    colours = colours or TERRA
    r = A.roof
    hx, Ry = W / 2 + side, D / 2 + over
    hr = hx - (1 - t0) * Ry
    rows = max(5, round(math.hypot(Ry, R) / 2.2))

    def point(t):
        return Ry * t, z + R * t + 0.6 * max(0.0, 1 - t / 0.14) ** 2

    def width_at(t):
        return max(0.1, hx - max(0.0, t - t0) * Ry)
    for s in (-1, 1):
        m = M @ frame(cx, cy + s * Ry, 0, 0 if s < 0 else PI)
        _tile_row(r, m, rows, point, width_at, 2.6, colours)
        A.box(r, m, (0, 0.1, z + 0.25), (2 * hx - 0.4, 0.35, 0.55), TIMBER)
    zt = z + t0 * R
    hrows = max(3, round(math.hypot((1 - t0) * Ry, (1 - t0) * R) / 2.2))

    def hpoint(t):
        return (1 - t0) * Ry * t, zt + (1 - t0) * R * t

    def hwidth(t):
        return max(0.08, (1 - t0) * Ry * (1 - t) + 0.25)
    for e in (-1, 1):
        m = M @ frame(cx + e * hx, cy, 0, e * PI / 2)
        _tile_row(r, m, hrows, hpoint, hwidth, 2.4, colours)
        for s in (-1, 1):
            A.beam(m, (s * ((1 - t0) * Ry + 0.1), 0.0, zt + 0.15), (s * 0.15, (1 - t0) * Ry, z + R + 0.1), 0.7, 0.45, TIMBER, (0, -1, 1), r)
        # the gable-end wall up to the hip
        y1 = (1 - t0) * Ry - 0.4
        zs = gable_z(z + 0.5, R, Ry, D / 2) - 0.6
        poly = [(cy - D / 2, z), (cy + D / 2, z), (cy + D / 2, max(z + 0.3, min(zs, zt - 0.6))), (cy + y1, zt - 0.6),
                (cy - y1, zt - 0.6), (cy - D / 2, max(z + 0.3, min(zs, zt - 0.6)))]
        xw = cx + e * W / 2
        extrude(A.body, M, poly, "x", min(xw, xw - e * 0.5), max(xw, xw - e * 0.5), ends or PLASTERS[0])
        A.beam(M, (xw + e * 0.1, cy - D / 2, z + 0.3), (xw + e * 0.1, cy + D / 2, z + 0.3), 0.6, 0.5, TIMBER, (e, 0, 0))
        A.beam(M, (xw + e * 0.12, cy - y1 + 0.3, zt - 0.9), (xw + e * 0.12, cy + y1 - 0.3, zt - 0.9), 0.5, 0.5, TIMBER, (e, 0, 0))
    A.box(r, M, (cx, cy, z + R + 0.2), (2 * hr + 0.6, 0.9, 0.6), colours[-1])
    return z + R + 0.5


def groof(cx, cy, z, xs, ys, rise, axis="x", over=0.7, side=0.6, ends=None, colours=None):
    """A tiled gable over the x-extent xs and y-extent ys centred on (cx, cy), eaves at z; axis = the way the ridge runs.
    ends: the gable-end wall colour, or None for no end walls. Returns the ridge-cap top (finials reach 0.85 higher)."""
    colours = colours or TERRA
    if axis == "x":
        A.gable(M, cx, cy, z, xs, ys, rise, colours, over, side, ends, 2.6, True)
    else:
        A.gable(M @ frame(cx, cy, 0, PI / 2), 0, 0, z, ys, xs, rise, colours, over, side, ends, 2.6, True)
    return z - 0.5 + rise + 0.45


def gable_wall(f, hw, z, rise, reach, holes=(), colour=None, th=0.5, g=None):
    """A gable-end wall in a wall frame f (X across, -Y out, Z up), its top following a groof() underside less 0.6,
    with rectangular holes (x0, x1, top) cut from z up to top."""
    g = g or A.body
    colour = colour or PLASTERS[0]
    cuts = sorted(holes)
    xs = [-hw] + [c for h in cuts for c in (h[0], h[1])] + [hw]
    strips = [(xs[k], xs[k + 1], z) for k in range(0, len(xs), 2)] + [(h[0], h[1], h[2]) for h in cuts]
    for a, b, zb in strips:
        if b - a < 0.05:
            continue
        n = max(2, int((b - a) / 1.0))
        top = [(a + (b - a) * k / n, gable_z(z, rise, reach, abs(a + (b - a) * k / n)) - 0.6) for k in range(n + 1)]
        if min(t[1] for t in top) <= zb + 0.1:
            top = [(x, max(t, zb + 0.1)) for x, t in top]
        poly = [(a, zb), (b, zb)] + list(reversed(top))
        extrude(g, f, poly, "y", 0.0, th, colour)


def herbs_hanging(x0, x1, y, z, n=None):
    """Bundles of herbs drying from a beam along local X (bottom at about z - 2.2)."""
    n = n or int((x1 - x0) / 1.1)
    A.box(A.props, M, ((x0 + x1) / 2, y, z), (x1 - x0, 0.25, 0.25), OAK)
    for k in range(n):
        x = x0 + 0.5 + k * (x1 - x0 - 1.0) / max(1, n - 1)
        A.box(A.props, M, (x, y, z - 0.6), (0.08, 0.08, 0.95), STRAWC)
        A.tube(A.props, M, x, y, z - 2.2, z - 1.1, 0.12, 0.5, rng.choice(GREENS), 6)


def loaves(f, x, y, z, n, spread=1.6):
    for k in range(n):
        leaf(A.props, f @ Vector((x + rng.uniform(-spread, spread), y + rng.uniform(-0.4, 0.4), z + 0.3)), rng.uniform(0.35, 0.5), rng.choice(CRUST), 0.6)


def sword_sign(m, x, y, z):
    """A hanging board on an iron bracket (out of the wall towards -Y) with crossed swords on both faces."""
    p = A.props
    f = m @ frame(x, y, z)
    A.box(p, f, (0, -0.25, -0.6), (0.7, 0.5, 2.0), IRON)
    A.beam(f, (0, -0.3, 0.2), (0, -2.9, 0.2), 0.35, 0.35, IRON, (1, 0, 0), p)
    A.beam(f, (0, -0.3, -1.6), (0, -2.0, 0.1), 0.25, 0.25, IRON, (1, 0, 0), p)
    for dy in (-0.7, -2.5):
        A.box(p, f, (0, dy, -0.5), (0.12, 0.12, 1.2), IRON)
    A.box(p, f, (0, -1.6, -2.4), (0.4, 2.3, 2.8), NAVY, 0.1)
    A.box(p, f, (0, -1.6, -0.95), (0.5, 2.5, 0.3), GOLD)
    for s in (-1, 1):
        for t in (-1, 1):
            A.box(p, f, (s * 0.26, -1.6, -2.4), (0.1, 0.25, 2.3), BLADE, 0.0, Matrix.Rotation(t * 0.7, 3, "X"))
            A.box(p, f, (s * 0.29, -1.6 + t * 0.55, -3.15), (0.1, 0.55, 0.18), GOLD, 0.0, Matrix.Rotation(t * 0.7, 3, "X"))


def open_stair(x0, x1, y, z0, z1, w, g=None):
    """An open timber stair on two stringers running along local X from (x0, y) at z0 up to x1 at z1 (treads only, so
    windows behind it still show)."""
    g = g or A.R["Body_Frame"]
    n = max(2, math.ceil((z1 - z0) / 1.1))
    rise, tread = (z1 - z0) / n, (x1 - x0) / n
    for k in range(n):
        top = z0 + (k + 1) * rise
        xc = x0 + (k + 0.5) * tread
        A.box(g, M, (xc, y, top - 0.2), (abs(tread) + 0.08, w - 0.9 + 0.04 * (k % 2), 0.4), LIGHTWOOD if k % 2 else OAK2)
    for s in (-1, 1):
        yy = y + s * (w / 2 - 0.3)
        A.beam(M, (x0, yy, z0 - 0.4), (x1, yy, z1 - 0.4), 0.6, 1.2, OAK, (0, 0, 1), g)
    return rise


def stone_flight(x, y, length, z0, z1, w, yaw=0.0):
    """A solid stone stair (its own coursed treads) rising along local +Y of yaw from (x, y): Stone_Steps, collides."""
    g = A.R["Stone_Steps"]
    f = M @ frame(x, y, 0, yaw)
    n = max(2, math.ceil((z1 - z0) / 1.1))
    rise, tread = (z1 - z0) / n, length / n
    for k in range(n):
        top = z0 + (k + 1) * rise
        bot = z0 - 0.6 if k < 3 else top - 2.4
        A.box(g, f, (0, (k + 0.5) * tread, (bot + top) / 2), (w + 0.06 * (k % 2), tread, top - bot), TRIM[0] if k % 2 else LIME[k % 5], 0.06)
    return rise, tread


def crow_gable(f, W, z, R, reach, steps=4, th=1.3, colours=LIME, cap=True):
    """A crow-stepped stone gable on a wall frame f (local X across the gable, -Y outward, z up from f's origin): courses
    stepping up past the roof line (roof: eaves at z, ridge rise R, reach = horizontal eave-to-ridge distance)."""
    g = A.stonework
    half = W / 2
    zprev = z
    xs = [half * (1 - k / steps) for k in range(steps + 1)]
    for k in range(steps):
        xo = xs[k] + 0.35
        zr_ = gable_z(z, R, reach, max(0.0, xs[k + 1] - 0.1)) + 1.6
        if k == steps - 1:
            zr_ = gable_z(z, R, reach, 0.0) + 2.0
        hgt = zr_ - zprev
        nb = max(1, round(2 * xo / 3.2))
        for j in range(nb):
            a = -xo + j * 2 * xo / nb
            b = a + 2 * xo / nb
            A.box(g, f, ((a + b) / 2, -th / 2 + 0.6, (zprev + zr_) / 2), (b - a - 0.1, th + 0.04 * ((j + k) % 2), hgt - 0.08), rng.choice(colours), 0.08)
        if cap:
            ns = [(-xo, -xs[k + 1] - 0.35), (xs[k + 1] + 0.35, xo)] if k < steps - 1 else [(-xo, xo)]
            for a, b in ns:
                A.box(g, f, ((a + b) / 2, -th / 2 + 0.6, zr_ + 0.2), (b - a + 0.3, th + 0.4, 0.4), TRIM[k % 2], 0.06)
        zprev = zr_
    return zprev


def shed_dormer(x, y_front, z0, w=6.4, depth=5.0, h=4.6, roof_run=5.6, colours=None):
    """A shed dormer: front wall at y_front (towards -Y), its roof slopes gently back into the main roof."""
    b = A.R["Body_Frame"]
    A.box(b, M, (x, y_front + depth / 2, z0 + h / 2), (w, depth, h), PLASTERS[1])
    for s in (-1, 1):
        A.box(b, M, (x + s * (w / 2 - 0.2), y_front - 0.25, z0 + h / 2), (0.6, 0.6, h), OAK)
    A.box(b, M, (x, y_front - 0.3, z0 + 0.3), (w + 0.2, 0.7, 0.6), OAK)
    A.win(M @ frame(x, y_front, z0), 0, h * 0.5, 3.0, h * 0.5, None, True, -0.15)
    m = M @ frame(x, y_front - 0.9, 0)
    slope_roof(m, w + 1.2, roof_run + 0.9, z0 + h + 0.4, 1.2, colours or TERRA)


def turret_cone(cx, cy, z, r, h, colours=None):
    colours = colours or TEAL
    rows = 6
    for k in range(rows):
        A.tube(A.roof, M, cx, cy, z + h * k / rows, z + h * (k + 1) / rows, r * (1 - k / rows) + 0.05, max(0.12, r * (1 - (k + 1) / rows)), colours[k % len(colours)], 16)
    for j in range(8):
        t = 2 * PI * (j + 0.5) / 8
        A.beam(M, (cx + math.cos(t) * (r + 0.05), cy + math.sin(t) * (r + 0.05), z + 0.1), (cx + math.cos(t) * 0.25, cy + math.sin(t) * 0.25, z + h - 0.3),
               0.3, 0.25, TEALD[j % 3], (math.cos(t), math.sin(t), 0.4), A.roof)
    A.tube(A.roof, M, cx, cy, z + h - 0.2, z + h + 0.5, 0.4, 0.25, GOLD, 8)
    A.box(A.roof, M, (cx, cy, z + h + 1.2), (0.22, 0.22, 1.4), GOLD)


# -- stoops, party walls, wedges -----------------------------------------------------------------------------------------
def steps_out(x, y_wall, w, depth=2.2, flights=(0,), tread=1.15):
    """housesa stoop() into its own Stone_Steps mesh: a landing at the floor in front of a door (wall line y_wall) and steps
    down to the lane, straight out (0) or along the facade (-1 / 1)."""
    g = A.R["Stone_Steps"]
    zt = FL - 0.03
    pts = [(x - w / 2 - 6, y_wall - depth - 4), (x + w / 2 + 6, y_wall - depth - 4), (x + w / 2 + 6, y_wall), (x - w / 2 - 6, y_wall)]
    lo = ground_low(pts)
    A.box(g, M, (x, y_wall - depth / 2, (zt + lo - 0.9) / 2), (w, depth, zt - lo + 0.9), TRIM[1], 0.1)
    for fl in flights:
        if fl == 0:
            gy = G(x, y_wall - depth - 1.5)
            n = max(1, math.ceil((zt - gy) / 0.8) - 1)
            rise = (zt - gy) / (n + 1)
            yy = y_wall - depth
            for k in range(n):
                top = zt - (k + 1) * rise
                A.box(g, M, (x, yy - tread / 2, (top + lo - 1.0 - 0.07 * k) / 2), (w + 0.8 + 0.8 * k, tread, top - lo + 1.0 + 0.07 * k), TRIM[0] if k % 2 else LIMED[0], 0.1)
                yy -= tread
        else:
            ex = x + fl * w / 2
            gx = G(ex + fl * 3.0, y_wall - depth / 2)
            n = max(1, math.ceil((zt - gx) / 0.8) - 1)
            rise = (zt - gx) / (n + 1)
            xx = ex
            for k in range(n):
                top = zt - (k + 1) * rise
                A.box(g, M, (xx + fl * tread / 2, y_wall - (depth - 0.1 * (k + 1)) / 2, (top + lo - 1.0 - 0.07 * k) / 2),
                      (tread, depth - 0.1 * (k + 1), top - lo + 1.0 + 0.07 * k), TRIM[0] if k % 2 else LIMED[0], 0.1)
                xx += fl * tread
    return lo


def wedge_wall(side, X, Y0, Y1, zlo, top, inner=0.2):
    """Curved-row party wall: a coursed stone flank on the wall line X of side +-1, thin at the front and thickening towards
    the back by the half angle to the next house, so the alley between two turned houses runs parallel."""
    q, half = A.lot.wedge[side]
    t = (Y1 - Y0) * math.tan(half)
    g = A.R["Stone_Party"]
    xa = X - side * inner
    a0, a1 = Y0 + 0.4, Y1 + 0.3
    o0, o1 = X + side * 1.0, X + side * (1.0 + t)
    pts = [(xa, a0), (o0, a0), (o1, a1), (xa, a1)]
    if side < 0:
        pts = pts[::-1]
    core = [(xa, a0 + 0.2), (o0 - side * 0.45, a0 + 0.2), (o1 - side * 0.45, a1 - 0.2), (xa, a1 - 0.2)]
    if side < 0:
        core = core[::-1]
    extrude(g, M, core, "z", zlo, top, CORE_C)
    keep = A.stonework
    A.stonework = g
    a, b = ((o0, a0), (o1, a1)) if side > 0 else ((o1, a1), (o0, a0))
    F = Face(Vector(a) - Face(a, b).n * 0.5, Vector(b) - Face(a, b).n * 0.5)
    masonry(F.f, -F.L / 2, F.L / 2, zlo, top, thick=0.75, big=2.8, courses=(1.25, 1.5, 1.75), colours=LIME + LIMED[:1], out_max=0.1)
    fe = M @ frame((xa + o0) / 2, a0, 0)
    A.box(g, fe, (0, -0.15, (zlo + top) / 2), (abs(o0 - xa) + 0.25, 0.5, top - zlo), TRIM[1], 0.06)
    A.stonework = keep
    extrude(g, M, offset(pts, 0.15) if side > 0 else offset(pts, 0.15), "z", top, top + 0.5, TRIM[0])
    for k in range(3):
        yy = a0 + (k + 0.5) * (a1 - a0) / 3
        xx = X + side * (1.0 + t * (yy - a0) / (a1 - a0) - 0.1)
        crystal(A.glow, M, xx, yy, top + 1.0, 0.25, 0.7) if k == 1 else A.box(A.props, M, (xx - side * 0.4, yy, top + 0.75), (0.8, 0.8, 0.5), LIMED[0], 0.06)
    return t


def party_infill(a, b):
    """The shared party wall between terraced houses a and b (owned and built by a, the lower plot id): coursed stone up to
    the belt, a plastered half-timber panel to the lower eave, a lead cap, filling the gap between their wall lines."""
    activate(a)
    ia, ib = INFO[a], INFO[b]
    ox, oy = local_of(a, *PLOTS[b]["centre"])
    bx0, by0, bx1, by1 = ib.OUT[0] + ox, ib.OUT[1] + oy, ib.OUT[2] + ox, ib.OUT[3] + oy
    ax0, ay0, ax1, ay1 = ia.OUT
    if bx0 > ax1:
        xa, xb = ax1 + 0.35, bx0 - 0.35
    else:
        xa, xb = bx1 + 0.35, ax0 - 0.35
    y0, y1 = max(ay0, by0) + 0.45, min(ay1, by1) - 0.45
    zlo = min(ia.zlo, ib.zlo)
    ztop = min(ia.Z3, ib.Z3) - 0.4
    g = A.R["Stone_Party"]
    A.box(g, M, ((xa + xb) / 2, (y0 + y1) / 2, (zlo + MT) / 2), (xb - xa, y1 - y0 - 0.5, MT - zlo), CORE_C)
    keep = A.stonework
    A.stonework = g
    for F in (Face((xa, y0), (xb, y0)), Face((xb, y1), (xa, y1))):
        masonry(F.f, -F.L / 2 + 0.1, F.L / 2 - 0.1, zlo, MT, thick=0.6, big=2.2, courses=(1.5, 1.75), colours=LIME, out_max=0.08)
    A.stonework = keep
    A.box(g, M, ((xa + xb) / 2, (y0 + y1) / 2, MT + 0.3), (xb - xa - 0.1, y1 - y0 + 0.9, 0.6), TRIM[1])
    b_ = A.R["Body_Frame"]
    A.box(b_, M, ((xa + xb) / 2, (y0 + y1) / 2, (MT + 0.6 + ztop) / 2), (xb - xa - 0.2, y1 - y0 - 0.2, ztop - MT - 0.6), PLASTERS[1])
    for yy, s in ((y0, -1), (y1, 1)):
        A.box(b_, M, ((xa + xb) / 2, yy + s * 0.2, MT + 1.1), (xb - xa - 0.1, 0.5, 1.0), OAK)
        A.box(b_, M, ((xa + xb) / 2, yy + s * 0.2, ztop - 0.5), (xb - xa - 0.1, 0.5, 1.0), OAK)
        A.beam(M, (xa + 0.4, yy + s * 0.25, MT + 1.6), (xb - 0.4, yy + s * 0.25, ztop - 1.0), 0.5, 0.45, OAK2, (0, s, 0), b_)
    A.box(A.roof, M, ((xa + xb) / 2, (y0 + y1) / 2, ztop + 0.15), (xb - xa + 0.5, y1 - y0 + 0.6, 0.3), IRON)
    A.box(A.props, M, ((xa + xb) / 2, y0 - 0.55, MT - 2.6), (1.2, 0.3, 1.6), TRIM[0])
    mana_lantern(M, (xa + xb) / 2, y0 - 1.3, MT - 1.6, 0.6)


# -- details -------------------------------------------------------------------------------------------------------------
def leaded(f, x, sill, spring, w, step=0.75):
    """Lead cames over an arched window's glass (f: wall frame, -Y out): a diamond lattice clipped to the window."""
    half = w / 2
    top = spring + half * 0.6
    za, zb = sill + 0.15, top - 0.1
    xa_, xb_ = x - half + 0.15, x + half - 0.15
    n = int((top - sill + w) / step) + 1
    for s in (-1, 1):
        for k in range(n):
            c = sill - half + k * step
            if s > 0:
                lo_z, hi_z = max(za, c + (xa_ - x)), min(zb, c + (xb_ - x))
            else:
                lo_z, hi_z = max(za, c - (xb_ - x)), min(zb, c - (xa_ - x))
            if hi_z - lo_z < 0.3:
                continue
            p0 = (x + s * (lo_z - c), 0.12 - 0.12 * (s > 0), lo_z)
            p1 = (x + s * (hi_z - c), 0.12 - 0.12 * (s > 0), hi_z)
            A.beam(f, p0, p1, 0.1, 0.08, IRON, (0, -1, 0), A.props)


def rune_band(f, x, sill, spring, w, rad=1.6):
    """A carved rune band round a door's jambs and arch (f: wall frame, -Y out) with faint glowing glyphs."""
    half = w / 2 + rad + 0.35
    for s in (-1, 1):
        A.box(A.props, f, (x + s * half, -1.45, (sill + spring) / 2), (0.7, 0.3, spring - sill), TRIM[0])
        for k in range(int((spring - sill) / 1.1)):
            z = sill + 0.6 + k * 1.1
            A.box(A.glow, f, (x + s * half, -1.64, z), (0.14, 0.1, 0.55), MANA, 0.0, Matrix.Rotation(0.4 * (1 if k % 2 else -1), 3, "Y"))
            A.box(A.glow, f, (x + s * half + 0.12, -1.65, z + 0.2), (0.3, 0.1, 0.12), MANA)
    n = 11
    for i in range(n + 1):
        t = PI * i / n
        cx, cz = x + math.cos(t) * half, spring + math.sin(t) * half
        A.box(A.props, f, (cx, -1.45, cz), (1.0, 0.3, 0.7), TRIM[0], 0.0, Matrix.Rotation(PI / 2 - t, 3, "Y"))
        if 0 < i < n:
            A.box(A.glow, f, (cx, -1.64, cz), (0.14, 0.1, 0.45), MANA, 0.0, Matrix.Rotation(PI / 2 - t + 0.5 * (i % 2), 3, "Y"))


def leaf_lantern(m, x, y, z, s=1.0):
    """A hanging glass lantern on a chain (top of the chain at z) with a mana crystal flame."""
    A.box(A.props, m, (x, y, z - 0.6 * s), (0.12, 0.12, 1.2 * s), IRON)
    mana_lantern(m, x, y, z - 1.2 * s, s)


def key_sign(m, x, y, z, s=1.0):
    """The locksmith's giant gilded key on an iron bracket out of the wall (out towards -Y)."""
    p = A.props
    f = m @ frame(x, y, z)
    A.box(p, f, (0, -0.25, -0.4), (0.7, 0.5, 1.8), IRON)
    A.beam(f, (0, -0.3, 0.3), (0, -2.4 * s, 0.3), 0.35, 0.35, IRON, (1, 0, 0), p)
    A.beam(f, (0, -0.3, -1.4), (0, -1.8 * s, 0.2), 0.25, 0.25, IRON, (1, 0, 0), p)
    k = f @ frame(0, -1.6 * s, -1.4 * s) @ Matrix.Rotation(PI / 2, 4, "Z")
    annulus(p, 0, 0, 0.5 * s, 1.1 * s, -0.2, 0.2, GOLD, 12, k @ Matrix.Rotation(PI / 2, 4, "X") @ frame(1.6 * s, 0, 0))
    A.box(p, k, (-0.6 * s, 0, 0), (2.8 * s, 0.4, 0.45 * s), GOLD)
    for j, (dx, dz) in enumerate(((-1.6, -0.5), (-1.1, -0.65), (-1.85, -0.4))):
        A.box(p, k, (dx * s, 0, dz * s), (0.35 * s, 0.38, (0.6 + 0.25 * j) * s), GOLD)
    for t in (-1, 1):
        A.box(p, f, (0, -1.2 * s + t * 0.9, 0.0), (0.12, 0.12, 0.6), IRON)


def studs(f, x, z0, z1, w, step=1.1):
    """Iron studs and straps on a door leaf face (f: wall frame, -Y out)."""
    for zz in (z0 + 1.2, (z0 + z1) / 2, z1 - 1.2):
        A.box(A.props, f, (x, -0.62, zz), (w - 0.3, 0.14, 0.35), IRON)
    k = int((z1 - z0 - 1.0) / step)
    for i in range(k):
        for j in range(int(w / step)):
            A.box(A.props, f, (x - w / 2 + 0.55 + j * step, -0.66, z0 + 0.8 + i * step), (0.25, 0.12, 0.25), IRON)


def door_leaf(f, x, z0, w, spring, colour=None, studded=False):
    """A shut-looking arched door leaf set in the reveal, standing open is done inside: this one is a second (wicket) door."""
    n = 8
    half = w / 2 - 0.1
    pts = [(x - half, z0), (x + half, z0)] + [(x + half * math.cos(PI * i / n), spring + half * math.sin(PI * i / n)) for i in range(n + 1)]
    extrude(A.R["Body_Frame"], f, pts, "y", -0.5, -0.2, colour or OAK2)
    if studded:
        studs(f, x, z0, spring, w - 0.6)


def harness(f, x, z, n=3):
    """Leather harness and bridles hung on pegs on a wall frame (f: -Y out of the wall)."""
    A.box(A.props, f, (x, -0.3, z), (n * 1.8 + 1.0, 0.4, 0.4), OAK)
    for k in range(n):
        px = x - (n - 1) * 0.9 + k * 1.8
        A.box(A.props, f, (px, -0.65, z - 0.1), (0.2, 0.6, 0.2), IRON)
        A.beam(f, (px - 0.5, -0.75, z - 0.2), (px - 0.2, -0.8, z - 2.4), 0.18, 0.1, LEATHER[k % 3], (0, -1, 0), A.props)
        A.beam(f, (px + 0.5, -0.75, z - 0.2), (px + 0.2, -0.8, z - 2.4), 0.18, 0.1, LEATHER[k % 3], (0, -1, 0), A.props)
        annulus(A.props, 0, 0, 0.3, 0.5, -0.05, 0.05, GOLD, 8, f @ frame(px, -0.82, z - 2.6) @ Matrix.Rotation(PI / 2, 4, "X"))


def saddle_stand(x, y, z, yaw=0.0, colour=None):
    """A saddle on a timber trestle (Body_Interior so it collides)."""
    f = F_(x, y, z, yaw)
    b = A.R["Body_Interior"]
    A.box(b, f, (0, 0, 2.6), (0.6, 4.2, 0.6), OAK)
    for s in (-1, 1):
        A.beam(f, (-0.9, s * 1.7, 0.0), (0, s * 1.7, 2.4), 0.4, 0.4, OAK2, (0, 1, 0), b)
        A.beam(f, (0.9, s * 1.7, 0.0), (0, s * 1.7, 2.4), 0.4, 0.4, OAK2, (0, 1, 0), b)
    c = colour or LEATHER[1]
    A.add(A.props, f, [(-1.3, -1.6, 2.8), (1.3, -1.6, 2.8), (1.3, 1.6, 2.8), (-1.3, 1.6, 2.8),
                       (-0.5, -1.4, 3.6), (0.5, -1.4, 3.6), (0.5, 1.2, 3.3), (-0.5, 1.2, 3.3)],
          [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], c)
    A.box(A.props, f, (0, -1.55, 3.9), (0.5, 0.4, 0.7), c)
    for s in (-1, 1):
        A.box(A.props, f, (s * 1.35, 0, 1.9), (0.12, 0.6, 1.8), LEATHER[2])
        A.box(A.props, f, (s * 1.4, 0, 0.95), (0.3, 0.9, 0.2), IRON)


def nets(f, x0, x1, z_top, drop=3.0, colour=None):
    """A fishing net hung in swags from a rail (f: frame with the rail along local X at -Y side)."""
    col = colour or ROPE
    n = max(2, int((x1 - x0) / 1.4))
    for k in range(n + 1):
        x = x0 + k * (x1 - x0) / n
        A.box(A.props, f, (x, -0.35, z_top - drop / 2), (0.08, 0.08, drop), col)
    for j in range(4):
        z = z_top - 0.3 - j * drop / 4
        A.box(A.props, f, ((x0 + x1) / 2, -0.38, z - 0.25 * math.sin(j)), (x1 - x0, 0.08, 0.08), col)
    for k in range(n):
        A.props.blob(f @ Vector((x0 + (k + 0.5) * (x1 - x0) / n, -0.4, z_top - drop - 0.2)), 0.22, rng.choice((GOLD, WINE, TRIM[0])), 1.0)


def stone_block(x, y, z, sx, sy, sz, yaw=0.0, colour=None):
    A.box(A.R["Body_Interior"], F_(x, y, z, yaw), (0, 0, sz / 2), (sx, sy, sz), colour or rng.choice(LIME), 0.08)


def glass_rack(f, x, L, z, n=6):
    """Sheets of coloured glass standing in a rack against a wall (f: -Y into the room), some glowing."""
    A.box(A.R["Body_Interior"], f, (x, -0.8, z + 0.3), (L, 1.6, 0.6), OAK2)
    for k in range(n):
        px = x - L / 2 + 0.5 + k * (L - 1.0) / max(1, n - 1)
        col = (MANA, GOLD, WINE, hexc(CITY_TEAL[0]), LINEN, hexc(CITY_GREEN_ROOF[3]))[k % 6]
        g = A.glow if k % 3 == 0 else A.props
        A.box(g, f, (px, -0.8, z + 0.6 + 1.6), (0.12, 1.3 - 0.1 * (k % 3), 3.2 - 0.3 * (k % 2)), col, 0.0, Matrix.Rotation(0.12 * ((k % 3) - 1), 3, "Y"))
    for s in (-1, 1):
        A.box(A.R["Body_Interior"], f, (x + s * L / 2, -0.8, z + 2.0), (0.3, 1.6, 4.0), OAK)


def lamp_shelf(f, x, L, z, n=5):
    """A shelf of small lamps and lanterns, half of them lit with mana crystals."""
    A.box(A.R["Body_Interior"], f, (x, -0.7, z), (L, 1.4, 0.25), OAK2)
    for k in range(n):
        px = x - L / 2 + 0.8 + k * (L - 1.6) / max(1, n - 1)
        A.box(A.props, f, (px, -0.7, z + 0.25), (0.9, 0.9, 0.2), IRON if k % 2 else GOLD)
        for sx in (-1, 1):
            A.box(A.props, f, (px + sx * 0.35, -0.7, z + 0.85), (0.12, 0.12, 1.1), IRON)
        crystal(A.glow if k % 2 == 0 else A.props, f, px, -0.7, z + 0.85, 0.25, 0.8, MANA if k % 2 == 0 else LINEN)
        A.box(A.props, f, (px, -0.7, z + 1.5), (0.8, 0.8, 0.2), IRON)


def report_rows():
    """Plot fit: every piece inside the plot outline, the walls and footing (Stone_Walls, Stone_Base) inside the margin, the top
    under the plot height limit. String courses, sills and window dressings in Stone_Walls may stand up to 0.6 proud of the margin. Also how far anything else (eaves, jetties, steps, wedge walls) reaches into the margin."""
    inv = M.inverted()
    L = A.lot
    p = PLOTS[A.plot]
    allv, wallv, other = [], [], []
    for name, g in A.groups():
        pts = [inv @ v.co for v in g.bm.verts]
        allv += pts
        if "_Stone_Base" in name:
            wallv += pts
        elif "_Stone_Walls" in name:
            wallv += [Vector((q[0] - math.copysign(0.6, q[0]), q[1] - math.copysign(0.6, q[1]), q[2])) for q in pts]
        else:
            other += pts
    lo = [min(q[i] for q in allv) for i in range(3)]
    hi = [max(q[i] for q in allv) for i in range(3)]
    wl = [min(q[i] for q in wallv) for i in range(2)]
    wh = [max(q[i] for q in wallv) for i in range(2)]
    w2, d2 = L.w / 2, L.d / 2
    inside = lo[0] >= -w2 - 0.01 and hi[0] <= w2 + 0.01 and lo[1] >= -d2 - 0.01 and hi[1] <= d2 + 0.01
    walls_ok = wl[0] >= -w2 + L.mL - 0.05 and wh[0] <= w2 - L.mR + 0.05 and wl[1] >= -d2 + 1.95 and wh[1] <= d2 - 1.95
    top_ok = hi[2] <= p["max_height"]
    if "fitdebug" in sys.argv:
        for name, g in A.groups():
            pts = [inv @ v.co for v in g.bm.verts]
            bad = [q for q in pts if abs(q[0]) > L.w / 2 or abs(q[1]) > L.d / 2]
            if bad:
                print("    OUT", name, len(bad), " ".join(f"{min(q[i] for q in bad):.2f}..{max(q[i] for q in bad):.2f}" for i in range(3)))
            if pts:
                print("   ", name, " ".join(f"{min(q[i] for q in pts):.2f}..{max(q[i] for q in pts):.2f}" for i in range(3)))
    print(f"ROWFIT {A.name} plot {A.plot}: all x {lo[0]:.2f}..{hi[0]:.2f} y {lo[1]:.2f}..{hi[1]:.2f} z {lo[2]:.2f}..{hi[2]:.2f} | walls x {wl[0]:.2f}..{wh[0]:.2f}"
          f" y {wl[1]:.2f}..{wh[1]:.2f} | plot +-{w2} x +-{d2}, margins L{L.mL} R{L.mR} F2 B2, max {p['max_height']} | inside {'PASS' if inside else 'FAIL'}"
          f" walls-in-margin {'PASS' if walls_ok else 'FAIL'} height {'PASS' if top_ok else 'FAIL'}")
    return inside and walls_ok and top_ok


def defight_fast(groups, label, passes=300, gap=0.07, budget=1e9, sweep=False):
    """craft_lib defight() made incremental: islands and buckets are built once, and each pass only re-tests the buckets
    whose faces moved, so many more passes fit in the build time. Same nudging rules (smaller island moves out along its
    face normal, shift budgets, force mode late on). groups: list of mesh parts, which may span two houses."""
    from mathutils.geometry import tessellate_polygon, intersect_tri_tri_2d
    t_end = time.time() + budget
    faces, owner, size, isl_faces, isl_verts = [], {}, {}, {}, {}
    for gi, g in enumerate(groups):
        g.bm.verts.index_update()
        parent = list(range(len(g.bm.verts)))

        def root(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i
        for e in g.bm.edges:
            a, b = root(e.verts[0].index), root(e.verts[1].index)
            if a != b:
                parent[a] = b
        for v in g.bm.verts:
            isl = (gi, root(v.index))
            owner[(gi, v.index)] = isl
            isl_verts.setdefault(isl, []).append(v)
        for f in g.bm.faces:
            isl = owner[(gi, f.verts[0].index)]
            size[isl] = size.get(isl, 0.0) + f.calc_area()
            if f.calc_area() > 0.002:
                isl_faces.setdefault(isl, []).append(len(faces))
                faces.append((f, isl))

    def key_of(f):
        n = f.normal
        return (round(n.x * 40), round(n.y * 40), round(n.z * 40), math.floor(n.dot(f.verts[0].co) / 0.05))
    fkey, buckets = [None] * len(faces), {}
    for k, (f, isl) in enumerate(faces):
        fkey[k] = key_of(f)
        buckets.setdefault(fkey[k], set()).add(k)
    cache = {}

    def test(key):
        group = list(buckets.get(key, ())) + list(buckets.get(key[:3] + (key[3] + 1,), ()))
        out = []
        if len(group) < 2:
            return out
        n = faces[group[0]][0].normal.copy()
        u = n.orthogonal().normalized()
        w = n.cross(u)
        flat = []
        for k in group:
            f, isl = faces[k]
            pts = [Vector((v.co.dot(u), v.co.dot(w))) for v in f.verts]
            tris = [[pts[i] for i in t] for t in tessellate_polygon([[p.to_3d() for p in pts]])]
            lo = Vector((min(p.x for p in pts), min(p.y for p in pts)))
            hi = Vector((max(p.x for p in pts), max(p.y for p in pts)))
            flat.append((k, isl, n.dot(f.verts[0].co), tris, lo, hi, f.normal.copy()))
        for i in range(len(flat)):
            for j in range(i + 1, len(flat)):
                A_, B_ = flat[i], flat[j]
                if A_[1] == B_[1] or abs(A_[2] - B_[2]) > 0.04 or A_[6].dot(B_[6]) < 0.998:
                    continue
                if A_[4].x >= B_[5].x - 0.004 or B_[4].x >= A_[5].x - 0.004 or A_[4].y >= B_[5].y - 0.004 or B_[4].y >= A_[5].y - 0.004:
                    continue
                if not any(intersect_tri_tri_2d(*ta, *tb) for ta in A_[3] for tb in B_[3]):
                    continue
                small, big = (A_, B_) if size[A_[1]] <= size[B_[1]] else (B_, A_)
                shift = big[2] - small[2] + gap
                if shift > 0:
                    out.append((size[small[1]], small, big, shift))
        return out
    dirty = set(buckets)
    total, stuck, same, force = {}, 0, 0, False
    for step in range(passes):
        for key in dirty:
            cache[key] = test(key)
        dirty = set()
        clashes = [c for v in cache.values() for c in v]
        move, anchors = {}, set()
        for _, small, big, shift in sorted(clashes, key=lambda c: c[0]):
            back = small[2] - big[2] + gap
            for isl, ref, n, sh in ((small[1], big[1], small[6], shift), (small[1], big[1], -small[6], back),
                                    (big[1], small[1], big[6], back), (big[1], small[1], -big[6], shift)):
                if not sweep and ((not force and (total.get(isl, 0.0) + sh > 1.0 or isl in anchors)) or total.get(isl, 0.0) + sh > 2.0) or ref in move or isl in move:
                    continue
                anchors.add(ref)
                asks = move.setdefault(isl, [])
                for q in asks:
                    if q[0].dot(n) > 0.999:
                        q[1] = max(q[1], sh)
                        break
                else:
                    asks.append([n.copy(), sh])
                break
            else:
                stuck += 1
        same = same + 1 if clashes and stuck == len(clashes) else 0
        if step % 20 == 0 or not clashes:
            print(label, "defight_fast pass", step, "clashes", len(clashes), "stuck", stuck, "force" if force else "")
        if same >= 3 or step > passes * 0.6:
            force = True
        if not clashes or (not move and force) or time.time() > t_end:
            print(label, "defight_fast end", step, "clashes", len(clashes))
            return len(clashes)
        stuck = 0
        for isl, asks in move.items():
            vs = isl_verts[isl]
            c = sum((v.co for v in vs), Vector()) / len(vs)
            done = set()
            for i, (n, sh) in enumerate(asks):
                total[isl] = total.get(isl, 0.0) + sh
                if i in done:
                    continue
                twin = next((j for j, q in enumerate(asks) if j != i and q[0].dot(n) < -0.999), None)
                if twin is None:
                    for v in vs:
                        v.co += n * sh
                else:
                    done.add(twin)
                    back = asks[twin][1]
                    for v in vs:
                        v.co += n * sh if (v.co - c).dot(n) > 0 else -n * back
            for k in isl_faces.get(isl, ()):
                f = faces[k][0]
                f.normal_update()
                nk = key_of(f)
                for kk in (fkey[k], nk):
                    dirty.add(kk)
                    dirty.add(kk[:3] + (kk[3] - 1,))
                if nk != fkey[k]:
                    buckets[fkey[k]].discard(k)
                    buckets.setdefault(nk, set()).add(k)
                    fkey[k] = nk
    return -1


def house_groups(pid):
    activate(pid)
    return [g for _, g in A.groups()]


def _clip(subject, clipper):
    def area(p):
        return 0.5 * sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))
    out = subject
    if area(clipper) < 0:
        clipper = clipper[::-1]
    for i in range(len(clipper)):
        a, b = clipper[i - 1], clipper[i]
        inp, out = out, []
        if not inp:
            break
        for j in range(len(inp)):
            cur, prev = inp[j], inp[j - 1]
            sc = (b[0] - a[0]) * (cur[1] - a[1]) - (b[1] - a[1]) * (cur[0] - a[0])
            sp = (b[0] - a[0]) * (prev[1] - a[1]) - (b[1] - a[1]) * (prev[0] - a[0])
            if sc >= 0:
                if sp < 0:
                    t = sp / (sp - sc)
                    out.append((prev[0] + (cur[0] - prev[0]) * t, prev[1] + (cur[1] - prev[1]) * t))
                out.append(cur)
            elif sp >= 0:
                t = sp / (sp - sc)
                out.append((prev[0] + (cur[0] - prev[0]) * t, prev[1] + (cur[1] - prev[1]) * t))
    return abs(area(out)) if len(out) >= 3 else 0.0


def zfix(groups, label, rounds=20, step=0.057):
    """A last sweep with the set checker's own test (art/plan/zcheck_set.py: same plane within 0.02, overlap over 0.004
    square studs, normals bucketed finely): every same-facing overlap left after defight moves its smaller piece (island)
    out along the face normal. Islands here are welded per mesh part, like the exported meshes."""
    history = {}
    for rnd in range(rounds):
        owner, size, verts, faces = {}, {}, {}, []
        for gi, g in enumerate(groups):
            g.bm.verts.index_update()
            parent = list(range(len(g.bm.verts)))

            def root(i):
                while parent[i] != i:
                    parent[i] = parent[parent[i]]
                    i = parent[i]
                return i
            for e in g.bm.edges:
                a, b = root(e.verts[0].index), root(e.verts[1].index)
                if a != b:
                    parent[a] = b
            for v in g.bm.verts:
                isl = (gi, root(v.index))
                owner[(gi, v.index)] = isl
                verts.setdefault(isl, []).append(v)
            for f in g.bm.faces:
                isl = owner[(gi, f.verts[0].index)]
                ar = f.calc_area()
                size[isl] = size.get(isl, 0.0) + ar
                if ar > 0.004:
                    faces.append((f, isl))
        buckets = {}
        for k, (f, isl) in enumerate(faces):
            n = f.normal
            d = n.dot(f.verts[0].co)
            buckets.setdefault((round(n.x * 300), round(n.y * 300), round(n.z * 300), round(d * 25)), []).append(k)
        moves, seen = {}, set()
        for key, items in buckets.items():
            group = items + buckets.get(key[:3] + (key[3] + 1,), [])
            if len(group) < 2:
                continue
            n = faces[group[0]][0].normal
            u = n.orthogonal().normalized()
            w = n.cross(u)
            flat = [(k, [(v.co.dot(u), v.co.dot(w)) for v in faces[k][0].verts], n.dot(faces[k][0].verts[0].co)) for k in group]
            for i in range(len(flat)):
                for j in range(i + 1, len(flat)):
                    (ka, pa, da), (kb, pb, db) = flat[i], flat[j]
                    ia, ib = faces[ka][1], faces[kb][1]
                    if abs(da - db) > 0.032 or (ka, kb) in seen:
                        continue
                    seen.add((ka, kb))
                    if max(p[0] for p in pa) <= min(p[0] for p in pb) or max(p[0] for p in pb) <= min(p[0] for p in pa):
                        continue
                    if max(p[1] for p in pa) <= min(p[1] for p in pb) or max(p[1] for p in pb) <= min(p[1] for p in pa):
                        continue
                    if len(pa) == 4 and len(pb) == 4:
                        ov = _clip(pa, pb)
                    else:
                        from mathutils.geometry import tessellate_polygon
                        ta = [[pa[i] for i in t] for t in tessellate_polygon([[Vector((q[0], q[1], 0)) for q in pa]])]
                        tb = [[pb[i] for i in t] for t in tessellate_polygon([[Vector((q[0], q[1], 0)) for q in pb]])]
                        ov = sum(_clip(x, y) for x in ta for y in tb)
                    if ov <= 0.003:
                        continue
                    if ia == ib:
                        continue
                    n_ = faces[ka][0].normal.copy()
                    small, big = (ia, ib) if size[ia] <= size[ib] else (ib, ia)
                    if any(h.dot(n_) < -0.5 for h in history.get(small, ())):
                        small = big
                    moves.setdefault(small, n_)
                    if "zdebug" in sys.argv:
                        print("   zf", ia, ib, round(size[ia], 2), round(size[ib], 2), [round(c, 2) for c in faces[ka][0].calc_center_median()], [round(c, 2) for c in faces[kb][0].calc_center_median()], round(da, 3), round(db, 3), len(faces[ka][0].verts), len(faces[kb][0].verts))
        print(label, "zfix round", rnd, "moves", len(moves))
        if not moves:
            return 0
        for isl, n in moves.items():
            history.setdefault(isl, []).append(n)
            for v in verts[isl]:
                v.co += n * step
    return len(moves)


def nudge(key, lo, hi, vec):
    """Moves every piece (island) of mesh group A.R[key] whose centre lies inside the plot-local box lo..hi by vec
    (plot-local), to part kit pieces that would otherwise share a face plane."""
    inv = M.inverted()
    d = M.to_3x3() @ Vector(vec)
    for g in A.R[key].parts:
        g.bm.verts.index_update()
        parent = list(range(len(g.bm.verts)))

        def root(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i
        for e in g.bm.edges:
            a, b = root(e.verts[0].index), root(e.verts[1].index)
            if a != b:
                parent[a] = b
        isl = {}
        for v in g.bm.verts:
            isl.setdefault(root(v.index), []).append(v)
        for vs in isl.values():
            c = inv @ (sum((v.co for v in vs), Vector()) / len(vs))
            if all(lo[i] <= c[i] <= hi[i] for i in range(3)):
                for v in vs:
                    v.co += d
