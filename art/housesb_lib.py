"""Helpers for housesb.py (six tier 3 houses). Built on craft_lib / craft_props / craft_build (exec'd first), so A is the
current house and M its plot frame. Local frame: origin at the plot centre on the plot floor, front door towards -Y."""

# every colour from the shared city palette (city_palette.py RULES); the craft helpers read these globals at call time
GLOW = hexc(CITY_PLASTER[0])
MANA = hexc(CITY_TEAL[3])
MANA2 = hexc(CITY_TEAL[1])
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
LINEN = hexc(CITY_TRIM[1])
CLOTHS = tints(CITY_WINE, CITY_NAVY, CITY_TEAL[2], CITY_GOLD, CITY_NAVY)
T_L = 0.55
OCT = [(0, 0, 1), (1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, -1)]
OCTF = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4)]


def house(name, pid, seed):
    """Start a house; returns the footing depth (below the plot floor) that reaches the lowest ground under the plot."""
    start(name, pid, seed)
    A.plot = pid
    p = PLOTS[pid]
    return -1.5 if p.get("levelled") else min(-1.5, p["ground_min"] - p["floor"] - 1.0)


def wf(x, y, z=0.0, yaw=0.0):
    return M @ frame(x, y, z, yaw)


# -- shell ---------------------------------------------------------------------------------------------------------------
def base(OUT, zb, fl, d1=1.75, d2=1.4, floor="flags"):
    """Footing and plinth down to zb, the ground floor slab with its top at fl."""
    A.use("Stone_Base", "Body_Interior")
    extrude(A.stonework, M, offset(OUT, d1), "z", zb, fl - 0.77, LIMED[0])
    extrude(A.stonework, M, offset(OUT, d2), "z", fl - 0.77, fl - 0.36, LIMED[1])
    xs = [p[0] for p in OUT]
    ys = [p[1] for p in OUT]
    x0, x1, y0, y1 = min(xs) + 0.3, max(xs) - 0.3, min(ys) + 0.3, max(ys) - 0.3
    if floor == "flags":
        flags(A.stonework, x0, x1, y0, y1, fl, LIME + LIMED, 3.0, 0.34)
    else:
        n = max(4, round((x1 - x0) / 1.25))
        for k in range(n):
            x = x0 + (k + 0.5) * (x1 - x0) / n
            cut = [y0] + sorted({rng.uniform(y0 + 3, (y0 + y1) / 2), rng.uniform((y0 + y1) / 2 + 2, y1 - 3)}) + [y1]
            for j, (a, b) in enumerate(zip(cut, cut[1:])):
                A.box(A.stonework, M, (x, (a + b) / 2, fl - 0.17), ((x1 - x0) / n - 0.1, b - a - 0.1, 0.34), (LIGHTWOOD, OAK2, TIMBER)[(k + j) % 3])


def stone_walls(OUT, OPEN, z0, z1, thick=1.2, big=3.0, colours=LIME, qp=1.3, courses=(1.5, 1.75, 2.0, 2.25), key=None, closed=True):
    """Coursed walls (outer face about thick outside OUT) with every opening cut and dressed, quoins on convex corners.
    closed=False treats OUT as an open run of walls (an arcade)."""
    A.use("Stone_Walls")
    n = len(OUT)
    for i in range(n if closed else n - 1):
        F = Face(OUT[i], OUT[(i + 1) % n])
        ops = [o for o in OPEN if on_seg(o[0], OUT[i], OUT[(i + 1) % n])]
        hl = [hole(F, o, z0) for o in ops]
        masonry(F.f, -F.L / 2, F.L / 2, z0 + 0.09 * (i % 2), z1 - 0.09 * (i % 2), hl, thick=thick, big=big, courses=courses, colours=colours, out_max=0.22)
        for o in ops:
            pt, kind, w, sill, spring, rad = o
            if kind == "timber":
                timber_window(F.f, F.lx(pt), sill, spring + w / 2, w)
            elif kind == "tdoor":
                timber_door(F.f, F.lx(pt), sill, spring + w / 2, w)
            elif kind in ("door", "open"):
                arch_dress(F.f, F.lx(pt), sill, spring, w, rad, glass=False, tracery=False, jamb_from=z0 + 0.02, sill_stone=False, base=z0,
                           colours=colours, key=key)
            else:
                arch_dress(F.f, F.lx(pt), sill, spring, w, rad, tracery=kind == "arch", base=z0, colours=colours, key=key)
    for i in range(n) if closed else range(1, n - 1):
        a, v, c = OUT[i - 1], OUT[i], OUT[(i + 1) % n]
        if turn(a, v, c) > 0:
            quoins(v, Face(a, v).n, Face(v, c).n, z0, z1, 2.6, 1.6, qp)


def timber_window(f, x, z0, z1, w):
    """An oak-framed window set in a masonry hole (f: wall frame, -y outward): glass, mullion, lintel and sill."""
    b = A.R["Body_Frame"]
    A.box(A.glow, f, (x, -0.05, (z0 + z1) / 2), (w + 0.3, 0.12, z1 - z0 + 0.3), GLOW)
    for s in (-1, 1):
        A.box(b, f, (x + s * (w / 2 - 0.05), -0.35, (z0 + z1) / 2), (0.5, 1.1, z1 - z0 + 0.3), OAK)
    A.box(b, f, (x, -0.35, z1 + 0.2), (w + 1.6, 0.9, 0.7), OAK)
    A.box(b, f, (x, -0.45, z0 - 0.1), (w + 1.2, 1.0, 0.45), OAK2)
    A.box(b, f, (x, -0.25, (z0 + z1) / 2), (0.25, 0.4, z1 - z0), OAK)
    A.box(b, f, (x, -0.31, (z0 + z1) / 2 + 0.3), (w, 0.36, 0.22), OAK)


def timber_door(f, x, z0, z1, w):
    """A heavy oak door frame in a masonry hole (f: wall frame, -y outward): posts, a lintel with a carved board."""
    b = A.R["Body_Frame"]
    for s in (-1, 1):
        A.box(b, f, (x + s * (w / 2 + 0.05), -0.3, (z0 + z1) / 2), (0.6, 1.2, z1 - z0 + 0.2), OAK)
    A.box(b, f, (x, -0.35, z1 + 0.35), (w + 1.8, 0.9, 1.0), OAK)
    A.box(A.props, f, (x, -0.85, z1 + 0.35), (w - 0.6, 0.12, 0.5), GOLD)
    for s in (-1, 1):
        A.beam(f, (x + s * (w / 2 + 0.3), -0.45, z1 - 1.6), (x + s * (w / 2 - 0.9), -0.45, z1 - 0.05), 0.4, 0.5, OAK2, (0, -1, 0), b)


def cornice(OUT, MT, top=0.6):
    A.use("Stone_Walls")
    ring(A.stonework, OUT, 0.85, 1.55, MT - 0.5, MT, LIMED)
    ring(A.stonework, OUT, -0.3, 1.45, MT, MT + top, TRIM)


def lining(OUT, OPEN, z0, z1, inset=0.85, wains=True):
    A.use("Stone_Base", "Body_Interior")
    return linings(OUT, OPEN, z0, z1, PLASTER_IN, inset=inset, wains=wains)


def timber_storey(OUT, z0, H, bays, shutters=None, flowers=(0,), inner=True, holes=None):
    """A plastered, half-timbered storey on a rectangle (OUT = the plaster face): posts, rails, braces and windows outside,
    posts and window panes inside. bays: one string per face (w window, s small window, x cross, b brace)."""
    A.use("Stone_Walls", "Body_Frame")
    for i in range(4):
        F = Face(OUT[i], OUT[(i + 1) % 4], z0)
        side = i in (1, 3)
        L = F.L - (2.3 if side else 0.0)
        if holes and i in holes:
            holed_wall(A.body, F.f, -L / 2, L / 2, 0.15, 1.15, 0.0, H, holes[i], PLASTERS[0])
        else:
            A.box(A.body, F.f, (0, 0.65, H / 2), (L, 1.0, H), PLASTERS[0])
        A.timber(F.f @ Matrix.Translation((0.05, -0.05, 0)) if side else F.f, F.L, H, bays[i], shutters, i in flowers, side)
        if not inner:
            continue
        n = len(bays[i])
        step = F.L / n
        b = A.R["Body_Interior"]
        for k in range(n + 1):
            x = -F.L / 2 + k * step
            if side and k in (0, n):
                continue
            A.box(b, F.f, (max(-L / 2 + 0.4, min(L / 2 - 0.4, x)), 1.32, H / 2), (0.7, 0.34, H - 0.2), OAK)
        for k, kind in enumerate(bays[i]):
            if kind in "ws":
                x = -F.L / 2 + (k + 0.5) * step
                w = min(step - 2.0, 4.4 if kind == "w" else 2.8)
                tall = H * (0.46 if kind == "w" else 0.34)
                A.box(A.glow, F.f, (x, 1.21, H * 0.57), (w, 0.1, tall), GLOW)
                for s in (-1, 1):
                    A.box(b, F.f, (x + s * (w / 2 + 0.2), 1.27, H * 0.57), (0.4, 0.22, tall + 0.8), OAK2)
                    A.box(b, F.f, (x, 1.29, H * 0.57 + s * (tall / 2 + 0.2)), (w, 0.26, 0.4), OAK2)


def deck(x0, y0, x1, y1, top, holes=(), th=0.55, joists="x"):
    """An upper floor of planks on joists, with rectangular holes (stairwells) left open."""
    b = A.R["Body_Interior"]
    xs = sorted({x0, x1} | {h[k] for h in holes for k in (0, 2) if x0 < h[k] < x1})
    for a, c in zip(xs, xs[1:]):
        spans = [(y0, y1)]
        for hx0, hy0, hx1, hy1 in holes:
            if hx0 < c - 1e-6 and hx1 > a + 1e-6:
                spans = [p for s0, s1 in spans for p in ((s0, min(s1, hy0)), (max(s0, hy1), s1)) if p[1] - p[0] > 0.05]
        for s0, s1 in spans:
            A.box(b, M, ((a + c) / 2, (s0 + s1) / 2, top - th / 2), (c - a, s1 - s0, th), OAK2)
    # joists under, stopping at the holes
    if joists == "x":
        k = int((x1 - x0) // 2.6)
        for j in range(k):
            x = x0 + 1.3 + j * (x1 - x0 - 2.6) / max(1, k - 1)
            spans = [(y0 + 0.2, y1 - 0.2)]
            for hx0, hy0, hx1, hy1 in holes:
                if hx0 - 0.4 < x < hx1 + 0.4:
                    spans = [p for s0, s1 in spans for p in ((s0, min(s1, hy0)), (max(s0, hy1), s1)) if p[1] - p[0] > 0.3]
            for s0, s1 in spans:
                A.box(b, M, (x, (s0 + s1) / 2, top - th - 0.4), (0.6, s1 - s0, 0.8), OAK)
    else:
        k = int((y1 - y0) // 2.6)
        for j in range(k):
            y = y0 + 1.3 + j * (y1 - y0 - 2.6) / max(1, k - 1)
            spans = [(x0 + 0.2, x1 - 0.2)]
            for hx0, hy0, hx1, hy1 in holes:
                if hy0 - 0.4 < y < hy1 + 0.4:
                    spans = [p for s0, s1 in spans for p in ((s0, min(s1, hx0)), (max(s0, hx1), s1)) if p[1] - p[0] > 0.3]
            for s0, s1 in spans:
                A.box(b, M, ((s0 + s1) / 2, y, top - th - 0.4), (s1 - s0, 0.6, 0.8), OAK)


def stair(x, y, z0, z1, width, run_dir, steps, tread=1.7, rail=1):
    """A solid timber stair from floor z0 to z1: bottom step at (x, y), climbing along run_dir ('+x','-x','+y','-y').
    rail = +1 / -1 puts a handrail on the left / right of the climb, 0 none. Returns the far end of the top step."""
    b = A.R["Body_Interior"]
    rise = (z1 - z0) / steps
    d = {"+x": (1, 0), "-x": (-1, 0), "+y": (0, 1), "-y": (0, -1)}[run_dir]
    side = (-d[1], d[0])
    for k in range(steps):
        top = z0 + (k + 1) * rise
        c = (x + d[0] * (k + 0.5) * tread, y + d[1] * (k + 0.5) * tread)
        sx, sy = (tread, width) if d[0] else (width, tread)
        A.box(b, M, (c[0], c[1], (z0 - 0.3 + top) / 2), (sx, sy, top - z0 + 0.3), LIGHTWOOD if k % 2 else OAK2)
        if rail and k % 2 == 0:
            A.box(b, M, (c[0] + side[0] * rail * (width / 2 - 0.2), c[1] + side[1] * rail * (width / 2 - 0.2), top + 1.6), (0.3, 0.3, 3.2), OAK)
    end = (x + d[0] * steps * tread, y + d[1] * steps * tread)
    if rail:
        o = (side[0] * rail * (width / 2 - 0.2), side[1] * rail * (width / 2 - 0.2))
        A.beam(M, (x + o[0], y + o[1], z0 + rise + 3.1), (end[0] + o[0], end[1] + o[1], z1 + 3.1), 0.4, 0.45, OAK2, (0, 0, 1), b)
    return end


def rail_run(a, b, z, posts=2.2, colour=OAK, g=None, lift=0.0):
    """A railing on the floor at z from a to b (local xy): posts, a top rail and a mid rail. lift raises the rails a hair
    and fattens the end posts so runs that meet at a corner never share a face."""
    g = g or A.R["Body_Interior"]
    z += lift
    L = math.dist(a, b)
    n = max(1, round(L / posts))
    for k in range(n + 1):
        t = k / n
        p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        e = 0.6 + 2.5 * lift
        A.box(g, M, (p[0], p[1], z + 1.6 - lift), (0.36 if 0 < k < n else e, 0.36 if 0 < k < n else e, 3.2), colour)
    yaw = math.atan2(b[1] - a[1], b[0] - a[0])
    f = wf((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z, yaw)
    A.box(g, f, (0, 0, 3.25), (L, 0.5, 0.4), OAK2)
    A.box(g, f, (0, 0, 1.6), (L, 0.28, 0.3), OAK2)


def stoop(x, y_out, w, top, zb, depth=3.0, steps=2, tread=1.6, colour=None, bottom=0.0):
    """A stone landing in front of a door (wall face at y_out, front towards -y) and steps down to the plot floor."""
    A.use("Stone_Base")
    A.box(A.stonework, M, (x, y_out - depth / 2, (top + zb) / 2), (w, depth, top - zb), colour or TRIM[1], 0.12)
    y = y_out - depth
    for k in range(steps):
        t = top - (k + 1) * (top - bottom) / (steps + 1)
        A.box(A.stonework, M, (x, y - tread / 2, (t + zb) / 2), (w + 1.2 * (k + 1), tread, t - zb), TRIM[0] if k % 2 else LIMED[0], 0.1)
        y -= tread
    return y


def threshold(x, y_edge, w, fl):
    A.use("Stone_Base")
    A.box(A.stonework, M, (x, y_edge - 0.7, fl - 0.15), (w + 0.4, 2.0, 0.42), TRIM[0], 0.06)


def door_open(x, y_in, w, h, fl, yaw=0.0):
    """Two plank leaves standing open against the inside of a wall (y_in = inner face; the room towards local +y)."""
    f = wf(x, y_in, fl, yaw)
    for s in (-1, 1):
        cx = s * (w / 2 + 0.25)
        A.box(A.R["Body_Interior"], f, (cx, w / 4, h / 2), (0.4, w / 2 - 0.1, h), OAK2)
        for z in (1.6, h - 1.4):
            A.box(A.props, f, (cx - s * 0.27, w / 4, z), (0.12, w / 2 - 0.4, 0.4), IRON)
        A.box(A.props, f, (cx - s * 0.3, w / 2 - 0.8, h * 0.5), (0.2, 0.5, 0.5), GOLD)


def pad(x0, y0, x1, y1, zb, top=0.0, edge=True):
    """A paved yard pad with coursed sides down to the footing (keeps outdoor props on solid paving)."""
    A.use("Stone_Base")
    A.box(A.stonework, M, ((x0 + x1) / 2, (y0 + y1) / 2, (zb + top - 0.55) / 2), (x1 - x0 - 0.3, y1 - y0 - 0.3, top - 0.55 - zb), CORE_C)
    flags(A.stonework, x0, x1, y0, y1, top, PAVE, 3.2, 0.36)
    if edge:
        o = rect(x0, y0, x1, y1)
        for i in range(4):
            F = Face(o[i], o[(i + 1) % 4])
            masonry(F.f, -F.L / 2, F.L / 2, zb + 0.04 * (i % 2), top - 0.4, thick=0.6, big=3.2, courses=(1.0, 1.25), colours=LIME + LIMED, out_max=0.1)


# -- furniture -----------------------------------------------------------------------------------------------------------
def bed(x, y, z, yaw=0.0, w=4.8, l=8.4, cover=NAVY):
    """A bed as its own Bed mesh: the headboard towards local +y."""
    g = A.piece("Bed")
    f = wf(x, y, z, yaw)
    A.box(g, f, (0, 0, 1.15), (w, l, 0.7), OAK2)
    legs(g, f, w, l, 0.85, 0.5, 0.25)
    A.box(g, f, (0, 0.1, 1.85), (w - 0.4, l - 0.6, 0.7), LINEN)
    A.box(g, f, (0, -0.9, 2.3), (w - 0.2, l - 2.4, 0.25), cover)
    A.box(g, f, (0, -l / 2 + 0.75, 2.4), (w - 0.1, 0.4, 0.3), GOLD)
    A.box(g, f, (0, l / 2 - 1.15, 2.45), (w - 1.4, 1.3, 0.5), hexc(CITY_PLASTER[0]))
    A.box(g, f, (0, l / 2 + 0.2, 2.6), (w + 0.5, 0.45, 4.0), OAK)
    A.box(g, f, (0, l / 2 + 0.2, 4.75), (w + 0.9, 0.7, 0.4), OAK2)
    A.box(g, f, (0, -l / 2 - 0.2, 1.7), (w + 0.5, 0.45, 2.4), OAK)
    A.box(A.props, f, (0, l / 2 - 0.05, 3.6), (1.0, 0.12, 1.0), GOLD)
    return g


def chest(x, y, z, yaw=0.0, w=3.4, d=2.0, colour=None):
    f = wf(x, y, z, yaw)
    g = A.R["Body_Interior"]
    A.box(g, f, (0, 0, 0.95), (w, d, 1.9), colour or OAK2)
    A.box(A.props, f, (0, 0, 2.05), (w + 0.2, d + 0.2, 0.3), OAK)
    for s in (-1, 1):
        A.box(A.props, f, (s * (w / 2 - 0.5), -d / 2 - 0.06, 1.0), (0.3, 0.12, 2.0), IRON)
    A.box(A.props, f, (0, -d / 2 - 0.1, 1.5), (0.5, 0.14, 0.6), GOLD)


def table(x, y, z, w, d, yaw=0.0, h=3.2, cloth=None, kind="Counter"):
    g = A.piece(kind) if kind else A.R["Body_Interior"]
    f = wf(x, y, z, yaw)
    A.box(g, f, (0, 0, h - 0.22), (w, d, 0.45), LIGHTWOOD)
    legs(g, f, w, d, h - 0.44, 0.5, 0.45)
    A.box(g, f, (0, 0, 0.9), (w - 1.2, 0.35, 0.35), OAK)
    if cloth:
        A.box(A.props, f, (0, 0, h + 0.03), (w * 0.4, d + 0.5, 0.06), cloth)
    return g, f


def chair(x, y, z, yaw=0.0):
    """A chair as its own Seat mesh, seat top 2.2 over z, the back towards local +y."""
    g = A.piece("Seat")
    f = wf(x, y, z, yaw)
    A.box(g, f, (0, 0, 2.05), (2.0, 2.0, 0.3), LIGHTWOOD)
    legs(g, f, 2.0, 2.0, 1.9, 0.3, 0.25)
    for s in (-1, 1):
        A.box(g, f, (s * 0.75, 0.85, 3.4), (0.3, 0.3, 2.4), OAK)
    A.box(g, f, (0, 0.85, 4.2), (1.8, 0.25, 0.7), OAK2)
    A.box(g, f, (0, 0.85, 3.2), (1.5, 0.2, 0.3), OAK2)
    return g


def armchair(x, y, z, yaw=0.0, colour=WINE):
    g = A.piece("Seat")
    f = wf(x, y, z, yaw)
    A.box(g, f, (0, 0, 1.0), (3.2, 3.0, 1.2), OAK2)
    A.box(g, f, (0, -0.1, 1.95), (2.4, 2.6, 0.5), colour)
    A.box(g, f, (0, 1.25, 3.3), (3.2, 0.6, 3.4), colour)
    for s in (-1, 1):
        A.box(g, f, (s * 1.4, 0, 2.55), (0.5, 3.0, 1.0), OAK)
    return g


def shelf_rack(f, x, length, z0, levels=3, depth=1.4, gap=2.0, goods=("jar", "book", "box")):
    """Open shelves on a wall (f: wall frame, local -y into the room) with jars, books and boxes from the palette."""
    b = A.R["Body_Interior"]
    for k in range(levels):
        z = z0 + k * gap
        A.box(b, f, (x, -depth / 2, z), (length, depth, 0.25), OAK2)
        xx = x - length / 2 + 0.3
        while xx < x + length / 2 - 0.7:
            wd = rng.uniform(0.6, 1.2)
            if xx + wd > x + length / 2 - 0.2:
                break
            kind = rng.choice(goods)
            if kind == "jar":
                A.tube(A.props, f, xx + wd / 2, -depth / 2, z + 0.13, z + 0.13 + rng.uniform(0.7, 1.3), wd * 0.4, wd * 0.33,
                       rng.choice([TERRA[1], TEAL[2], LIMED[0], hexc(CITY_PLASTER[1])]), 8)
            elif kind == "book":
                for j in range(int(wd / 0.3)):
                    A.box(A.props, f, (xx + 0.15 + j * 0.3, -depth / 2, z + 0.13 + 0.6), (0.26, depth - 0.4, rng.uniform(0.9, 1.3)), rng.choice(CLOTHS))
            elif kind == "plate":
                A.box(A.props, f, (xx + wd / 2, -depth + 0.35, z + 0.13 + 0.55), (wd - 0.1, 0.12, 1.0), rng.choice(TRIM + [TEAL[2]]))
            else:
                A.box(A.props, f, (xx + wd / 2, -depth / 2, z + 0.13 + 0.4), (wd - 0.1, depth - 0.4, 0.8), rng.choice(LEATHER + [LIGHTWOOD]))
            xx += wd + rng.uniform(0.1, 0.3)
    for s in (-1, 1):
        A.box(b, f, (x + s * (length / 2 + 0.15), -depth / 2, z0 + (levels - 1) * gap / 2 + 0.2), (0.3, depth, (levels - 1) * gap + 1.2), OAK)


def kitchen(f, x0, x1, fl, upper=True):
    """A kitchen run on a wall (f: wall frame, -y into the room): a worktop on cupboards, a stone sink, pots and a plate rack."""
    g = A.piece("Counter")
    L = x1 - x0
    cx = (x0 + x1) / 2
    A.box(g, f, (cx, -1.3, 1.6), (L, 2.4, 3.2), OAK2)
    A.box(g, f, (cx, -1.4, 3.4), (L + 0.3, 2.9, 0.4), LIGHTWOOD)
    n = max(2, round(L / 2.4))
    for k in range(n):
        px = x0 + (k + 0.5) * L / n
        A.box(A.props, f, (px, -2.56, 1.7), (L / n - 0.5, 0.14, 2.4), OAK)
        A.box(A.props, f, (px, -2.68, 2.3), (0.4, 0.14, 0.3), GOLD)
    A.box(A.props, f, (x0 + 1.6, -1.5, 3.75), (2.4, 1.8, 0.3), LIMED[1])
    A.box(A.props, f, (x0 + 1.6, -1.5, 3.85), (1.8, 1.2, 0.12), WATER)
    for k in range(3):
        A.tube(A.props, f, x1 - 1.2 - k * 1.3, -1.4, 3.6, 3.6 + 0.8 + 0.25 * k, 0.5, 0.45, rng.choice([IRON, TERRA[3], LIGHTWOOD]), 10)
    A.box(A.props, f, (cx, -1.2, 3.68), (1.8, 1.2, 0.15), LIGHTWOOD)
    for k in range(4):
        A.props.blob(f @ Vector((cx - 0.6 + k * 0.4, -1.3, 3.9)), 0.28, rng.choice(LEAF + [WINE, GOLD]))
    if upper:
        shelf_rack(f, cx, L - 1.0, 6.2, 2, 1.2, 1.9, ("jar", "plate", "jar"))
        for k in range(int(L / 1.6)):
            A.box(A.props, f, (x0 + 0.8 + k * 1.6, -0.35, 5.3), (0.15, 0.5, 0.15), IRON)
            A.tube(A.props, f, x0 + 0.8 + k * 1.6, -0.75, 4.2, 4.9, 0.45, 0.45, rng.choice([IRON, TERRA[1], GOLD]), 8)
    return g


def hearth(f, x, fl, w=7.4, h=7.2, top=None, swords=True):
    """A stone fireplace on a wall (f: wall frame, -y into the room) with a mantel, an ember bed, logs and,
    over the mantel, a shield on crossed swords. top: the chimney breast runs up to this height."""
    A.use("Stone_Chimney")
    s = A.stonework
    A.box(s, f, (x, -1.0, fl + (top or fl + h + 3.0) / 2 - fl / 2), (w + 1.2, 2.0, (top or fl + h + 3.0) - fl), CORE_C)
    for side in (-1, 1):
        A.box(s, f, (x + side * (w / 2 - 0.6), -2.3, fl + 2.8), (1.6, 1.0, 5.6), LIME[side % 3], 0.1)
    A.box(s, f, (x, -2.5, fl + 6.0), (w + 0.6, 1.5, 1.0), TRIM[0], 0.12)
    A.box(s, f, (x, -2.75, fl + 6.75), (w + 1.4, 1.3, 0.5), TRIM[1], 0.08)
    A.box(s, f, (x, -2.4, fl + 0.2), (w + 1.8, 2.4, 0.4), LIMED[1], 0.06)
    A.box(A.props, f, (x, -2.0, fl + 2.9), (w - 2.6, 0.1, 4.8), COAL)
    A.box(A.glow, f, (x, -2.3, fl + 0.75), (w - 3.4, 1.0, 0.5), EMBER)
    for k in range(3):
        A.tube(A.props, f @ frame(x - 1.2 + k * 1.2, -2.6, fl + 1.2) @ Matrix.Rotation(PI / 2, 4, "X") @ Matrix.Rotation(0.3 * (k - 1), 4, "Y"),
               0, 0, -0.9, 0.9, 0.35, 0.35, LIGHTWOOD if k % 2 else TIMBER, 7)
    for side in (-1, 1):
        A.box(A.props, f, (x + side * 1.6, -2.9, fl + 0.9), (0.25, 1.2, 1.4), IRON)
    if swords:
        for side in (-1, 1):
            sword(f @ frame(x, -0.15 - 0.2 * side, fl + 11.4) @ Matrix.Rotation(side * 0.62, 4, "Y"), 0, -0.0, 0, 3.8, LEATHER[0])
        shield(f, x, -0.6, fl + 9.6, 2.6, NAVY, "heater", -1)
    for k in range(3):
        A.tube(A.props, f, x - 2.4 + k * 2.4, -2.75, fl + 7.0, fl + 7.0 + 0.6 + 0.3 * (k % 2), 0.35, 0.3, (GOLD, TEAL[2], TERRA[1])[k], 8)
    A.use("Stone_Walls")


def wall_shelf(f, x, z, length=4.0):
    shelf_rack(f, x, length, z, 2, 1.2, 2.0)


def wardrobe(x, y, z, yaw=0.0, w=4.4, d=2.2, h=7.6):
    f = wf(x, y, z, yaw)
    g = A.R["Body_Interior"]
    A.box(g, f, (0, 0, h / 2), (w, d, h), OAK2)
    A.box(A.props, f, (0, 0, h + 0.2), (w + 0.4, d + 0.4, 0.4), OAK)
    for s in (-1, 1):
        A.box(A.props, f, (s * w / 4, -d / 2 - 0.05, h / 2 + 0.2), (w / 2 - 0.5, 0.12, h - 1.6), LIGHTWOOD)
        A.box(A.props, f, (s * 0.35, -d / 2 - 0.16, h / 2), (0.2, 0.12, 0.9), GOLD)


def desk(x, y, z, yaw=0.0, w=5.0, d=2.6):
    g, f = table(x, y, z, w, d, yaw, 3.3, None, "Counter")
    A.box(A.props, f, (-0.8, 0.1, 3.35), (2.2, 1.6, 0.06), LINEN)
    A.tube(A.props, f, 1.5, 0.4, 3.3, 3.9, 0.3, 0.25, IRON, 8)
    A.box(A.props, f, (1.5, 0.4, 4.2), (0.08, 0.08, 0.7), LINEN)
    mana_lantern(f, -w / 2 + 0.8, 0.6, 3.3, 0.45, stand=True)
    return g


# -- sword and magic motifs ---------------------------------------------------------------------------------------------
def crystal(g, m, x, y, z, r, h, colour=MANA, yaw=0.0):
    f = m @ frame(x, y, z, yaw)
    A.add(g, f, [(vx * r, vy * r, vz * h) for vx, vy, vz in OCT], OCTF, colour)


def mana_lantern(m, x, y, z, s=1.0, stand=False, hang=False):
    """An iron lantern caging a glowing mana crystal (teal _Glow). z = its base (stand) or its top ring (hang)."""
    p = A.props
    if hang:
        z -= 3.0 * s
    A.box(p, m, (x, y, z + 0.15 * s), (1.6 * s, 1.6 * s, 0.3 * s), IRON)
    A.box(p, m, (x, y, z + 2.75 * s), (1.6 * s, 1.6 * s, 0.3 * s), IRON)
    A.box(p, m, (x, y, z + 3.15 * s), (0.9 * s, 0.9 * s, 0.5 * s), GOLD)
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box(p, m, (x + sx * 0.65 * s, y + sy * 0.65 * s, z + 1.45 * s), (0.18 * s, 0.18 * s, 2.3 * s), IRON)
    crystal(A.glow, m, x, y, z + 1.45 * s, 0.5 * s, 1.0 * s)
    if hang:
        A.box(p, m, (x, y, z + 3.4 * s + 0.4), (0.15, 0.15, 0.8), IRON)


def rune_plaque(f, x, z, w=4.6, h=1.3):
    """A carved stone plaque over a door (f: wall frame, -y outward) with glowing teal runes and a small sword."""
    A.box(A.stonework, f, (x, -1.55, z), (w, 0.6, h), TRIM[0], 0.08)
    n = int(w // 1.1)
    for k in range(n):
        px = x - w / 2 + 0.75 + k * (w - 1.5) / max(1, n - 1)
        if abs(px - x) < 0.5:
            continue
        A.box(A.glow, f, (px, -1.9, z), (0.16, 0.1, h * 0.6), MANA, 0.0, Matrix.Rotation(0.35 * (1 if k % 2 else -1), 3, "Y"))
        A.box(A.glow, f, (px, -1.92, z + 0.1 * (k % 3 - 1)), (0.55, 0.1, 0.14), MANA)
    A.box(A.props, f, (x, -1.93, z - 0.05), (0.18, 0.12, h * 0.75), BLADE)
    A.box(A.props, f, (x, -1.95, z + h * 0.2), (0.7, 0.12, 0.16), GOLD)


def sword_vane(x, y, z, yaw=0.0):
    """A weather vane on a ridge: iron mast, compass arms, a gilded ball and a sword as the pointer."""
    f = wf(x, y, z, yaw)
    p = A.props
    A.box(p, f, (0, 0, 1.6), (0.3, 0.3, 3.2), IRON)
    A.props.blob(f @ Vector((0, 0, 1.4)), 0.35, GOLD)
    for k in range(2):
        A.box(p, f, (0, 0, 1.1 + 0.02 * k), (1.8, 0.12, 0.12), IRON, 0.0, Matrix.Rotation(k * PI / 2, 3, "Z"))
    A.box(p, f, (0.4, 0, 3.0), (3.6, 0.12, 0.45), BLADE)
    A.add(p, f, [(2.2, -0.06, 2.775), (2.2, -0.06, 3.225), (2.9, -0.06, 3.0), (2.2, 0.06, 2.775), (2.2, 0.06, 3.225), (2.9, 0.06, 3.0)],
          [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], BLADE)
    A.box(p, f, (-1.45, 0, 3.0), (0.25, 0.16, 1.5), GOLD)
    A.box(p, f, (-2.1, 0, 3.0), (1.05, 0.18, 0.28), LEATHER[0])
    A.box(p, f, (-2.75, 0, 3.0), (0.4, 0.3, 0.4), GOLD)


def crossed_swords(f, x, y, z, length=3.6, shield_colour=None):
    """Two swords crossed behind a small shield on a wall (f: wall frame, -y into the room / outward)."""
    for side in (-1, 1):
        sword(f @ frame(x, y - 0.1 - 0.15 * side, z + 1.6) @ Matrix.Rotation(side * 0.65, 4, "Y"), 0, 0, 0, length, LEATHER[0])
    if shield_colour:
        shield(f, x, y - 0.45, z, 2.0, shield_colour, "heater", -1)


def board_sign(m, x, y, z, kind):
    """A two-sided hanging board on an iron bracket out of a wall at local y (out of the wall towards -Y)."""
    p = A.props
    f = m @ frame(x, y, z)
    A.box(p, f, (0, -0.25, -0.6), (0.7, 0.5, 2.0), IRON)
    A.beam(f, (0, -0.3, 0.2), (0, -4.4, 0.2), 0.35, 0.35, IRON, (1, 0, 0), p)
    A.beam(f, (0, -0.3, -1.6), (0, -3.0, 0.1), 0.25, 0.25, IRON, (1, 0, 0), p)
    for dy in (-1.4, -3.6):
        A.box(p, f, (0, dy, -0.5), (0.12, 0.12, 1.2), IRON)
    A.box(p, f, (0, -2.5, -2.6), (0.4, 3.8, 3.0), OAK2, 0.1)
    A.box(p, f, (0, -2.5, -2.6), (0.5, 4.1, 0.3), GOLD)
    for s in (-1, 1):
        g = f @ frame(s * 0.31, -2.5, -2.55)
        if kind == "wheel":
            w = g @ Matrix.Rotation(PI / 2, 4, "Y")
            annulus(p, 0, 0, 0.75, 1.0, -0.06, 0.06, GOLD, 14, w)
            for k in range(4):
                A.box(p, g, (0.02 * k, 0, 0), (0.1, 2.5, 0.16), GOLD, 0.0, Matrix.Rotation(k * PI / 4, 3, "X"))
            A.box(p, g, (0, 0, 0), (0.16, 0.5, 0.5), GOLD)
        elif kind == "saw":
            A.box(p, g, (0, 0.2, 0.3), (0.1, 2.6, 0.8), STEEL[0])
            A.box(p, g, (0, -1.3, 0.5), (0.12, 0.8, 1.0), LIGHTWOOD)
            A.box(p, g, (0, 0.6, -0.7), (0.12, 0.25, 1.1), LIGHTWOOD)
            A.box(p, g, (0, 0.6, -0.2), (0.12, 1.0, 0.4), IRON)
        elif kind == "coin":
            annulus(p, 0, 0, 0.0001, 0.9, -0.06, 0.06, GOLD, 14, g @ Matrix.Rotation(PI / 2, 4, "Y"))
            A.box(p, g, (0, 0, 0), (0.1, 0.2, 1.1), IRON)
            A.box(p, g, (0, 0, 0.35), (0.1, 0.7, 0.16), IRON)
        elif kind == "fish":
            A.add(p, g, [(0, -1.2, 0), (0, 0, 0.55), (0, 0.8, 0), (0, 0, -0.55), (0, 1.3, 0.45), (0, 1.3, -0.45)],
                  [(0, 1, 2, 3), (2, 4, 5)], TEAL[2])
            A.add(p, g, [(0, -1.2, 0), (0, 0, -0.55), (0, 0.8, 0), (0, 0, 0.55), (0, 1.3, -0.45), (0, 1.3, 0.45)],
                  [(0, 1, 2, 3), (2, 4, 5)], TEAL[2])
        else:
            for t in (-1, 1):
                A.box(p, g, (0, 0, 0.1), (0.1, 0.22, 2.2), BLADE, 0.0, Matrix.Rotation(t * 0.7, 3, "X"))
            A.box(p, g, (0, 0, 0.0), (0.12, 0.5, 0.5), GOLD)


def planter_glow(x, y, z, w=3.0, d=1.6):
    """A stone planter whose soil holds a glowing mana bloom."""
    A.box(A.props, M, (x, y, z + 0.6), (w, d, 1.2), LIME[2], 0.08)
    A.box(A.props, M, (x, y, z + 1.25), (w + 0.3, d + 0.3, 0.2), TRIM[0])
    for k in range(5):
        A.props.blob(W(x - w / 2 + 0.4 + k * (w - 0.8) / 4, y + rng.uniform(-0.25, 0.25), z + 1.6), rng.uniform(0.45, 0.6), rng.choice(LEAF), 0.8)
    for k in range(2):
        crystal(A.glow, M, x - w / 4 + k * w / 2, y, z + 2.3, 0.22, 0.5, MANA)


def flower_box(f, x, z, w, y=-0.6):
    A.box(A.props, f, (x, y - 0.4, z), (w, 1.0, 0.9), LIGHTWOOD)
    for i in range(int(w / 0.7)):
        px = x - w / 2 + 0.35 + i * 0.7
        A.props.blob(f @ Vector((px, y - 0.4, z + 0.6)), rng.uniform(0.35, 0.5), rng.choice(LEAF), 0.8)
        if i % 2 == 0:
            A.props.blob(f @ Vector((px + 0.2, y - 0.75, z + 0.85)), 0.25, rng.choice(FLOWER))


def barrel(x, y, z=0.0, r=1.3, h=3.2):
    A.barrel(wf(x, y, z), 0, 0, r, h, 0.0)


def crate(x, y, z=0.0, s=2.4, yaw=0.0):
    A.crate(wf(x, y, z, yaw), 0, 0, s, 0.0)


def bag(x, y, z, s=1.0):
    A.props.blob(W(x, y, z + 0.7 * s), 0.9 * s, ROPE, 0.85)
    A.box(A.props, M, (x, y, z + 1.45 * s), (0.45 * s, 0.45 * s, 0.4 * s), ROPE)


def round_walls(cx, cy, r, z0, z1, n=12, thick=1.0, holes=None, colours=LIME):
    """A coursed round tower (a polygon of n faces, outer face at about r) on a mortar core."""
    A.use("Stone_Walls")
    A.tube(A.stonework, M, cx, cy, z0, z1, r - thick + 0.3, r - thick + 0.3, CORE_C, n * 2)
    poly = [(cx + (r - 0.8) * math.cos(2 * PI * (i + 0.5) / n), cy + (r - 0.8) * math.sin(2 * PI * (i + 0.5) / n)) for i in range(n)]
    for i in range(n):
        F = Face(poly[i], poly[(i + 1) % n])
        masonry(F.f, -F.L / 2 - 0.25, F.L / 2 + 0.25, z0 + 0.06 * (i % 2), z1 - 0.06 * (i % 2), (holes or {}).get(i, []), thick=thick,
                big=2.6, courses=(1.75, 2.0, 2.25), colours=colours, out_max=0.15)
    return poly


def local_bounds():
    inv = M.inverted()
    lo, hi = [1e9] * 3, [-1e9] * 3
    for _, g in A.groups():
        for v in g.bm.verts:
            p = inv @ v.co
            for i in range(3):
                lo[i], hi[i] = min(lo[i], p[i]), max(hi[i], p[i])
    return lo + hi


def facefix(passes=10, gap=0.06):
    """After defight: any same-facing coplanar faces that remain (often two faces of one island, which defight leaves) get
    the smaller face pushed out along its normal. The face keeps its shared vertices, so the mesh stays closed."""
    from mathutils.geometry import tessellate_polygon, intersect_tri_tri_2d, intersect_point_tri_2d
    groups = [g for _, g in A.groups()]
    for step in range(passes):
        faces = [f for g in groups for f in g.bm.faces if f.calc_area() > 0.004]
        buckets = {}
        for k, f in enumerate(faces):
            n = f.normal
            key = (round(n.x * 12), round(n.y * 12), round(n.z * 12), math.floor(n.dot(f.verts[0].co) / 0.05))
            buckets.setdefault(key, []).append(k)
        moved, hits = set(), 0
        for key, items in buckets.items():
            group = items + buckets.get(key[:3] + (key[3] + 1,), [])
            if len(group) < 2:
                continue
            n0 = faces[group[0]].normal.copy()
            u = n0.orthogonal().normalized()
            w = n0.cross(u)
            flat = []
            for k in group:
                f = faces[k]
                pts = [Vector((v.co.dot(u), v.co.dot(w))) for v in f.verts]
                tris = [[pts[i] for i in t] for t in tessellate_polygon([[p.to_3d() for p in pts]])]
                flat.append((f, f.normal.dot(f.verts[0].co), tris, Vector((min(p.x for p in pts), min(p.y for p in pts))),
                             Vector((max(p.x for p in pts), max(p.y for p in pts)))))
            for i in range(len(flat)):
                for j in range(i + 1, len(flat)):
                    a, b = flat[i], flat[j]
                    if a[0] in moved or b[0] in moved or a[0].normal.dot(b[0].normal) < 0.995:
                        continue
                    if max(abs(a[0].normal.dot(v.co - a[0].verts[0].co)) for v in b[0].verts) > 0.035:
                        continue
                    if set(a[0].verts) & set(b[0].verts):
                        sm, bg = (a, b) if a[0].calc_area() <= b[0].calc_area() else (b, a)
                        cc = sum((Vector((v.co.dot(u), v.co.dot(w))) for v in sm[0].verts), Vector((0, 0))) / len(sm[0].verts)
                        if not any(intersect_point_tri_2d(cc, *t) for t in bg[2]):
                            continue
                    if a[3].x >= b[4].x - 0.02 or b[3].x >= a[4].x - 0.02 or a[3].y >= b[4].y - 0.02 or b[3].y >= a[4].y - 0.02:
                        continue
                    if not any(intersect_tri_tri_2d(*ta, *tb) for ta in a[2] for tb in b[2]):
                        continue
                    small, big = (a, b) if a[0].calc_area() <= b[0].calc_area() else (b, a)
                    sh = big[1] - small[1] + gap
                    nn = small[0].normal.copy()
                    for v in small[0].verts:
                        v.co += nn * sh
                    moved.add(small[0])
                    hits += 1
        print(A.name, "facefix pass", step, "moved", hits)
        if not hits:
            return
