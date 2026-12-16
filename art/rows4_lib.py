"""Helpers for rows4.py (density pass job 4: Cobblers Row G #68-#71, Podium Row South-West I #77-#80 and Podium Row
South-East J #81-#84). Runs after craft_lib.py, craft_props.py, craft_build.py, housesa_lib.py and rows3_lib.py in the
same globals: A = the current house, M = its plot frame (origin at the plot centre on the plot floor, front door towards
local -Y). Every colour comes from city_palette.py.

rows3_lib snaps every density plot to a quarter turn; the curved podium rows need their true yaw, so the plots are
loaded again here and only snapped when they sit within a hair of a quarter turn (Cobblers Row)."""
import json as _json

for _p in _json.load(open(ART + r"\plan\density_plots.json"))["plots"]:
    _p = dict(_p)
    _q = round(_p["yaw"] / (PI / 2)) * (PI / 2)
    if abs(_p["yaw"] - _q) < 0.01:
        _p["yaw"] = _q
    PLOTS[_p["id"]] = _p

SPICE = [WINE, GOLD, hexc(CITY_TERRA[3]), hexc(CITY_TIMBER[2]), hexc(CITY_TERRA[4])]
ROSE = [WINE, hexc(CITY_TERRA[4]), hexc(CITY_PLASTER[0]), GOLD]
HOP = tints(*CITY_LAWN)
PARCH = hexc(CITY_PLASTER[1])
BRASS = GOLD
BLUE_DOOR = hexc(CITY_TEAL[2])


def begin4(name, pid, seed):
    """begin() plus the curved-row wedge sides: A.wedge[side] = the yaw difference to the neighbour on local side +-1."""
    begin(name, pid, seed)
    p = PLOTS[pid]
    A.wedge = {}
    if p["block"] in ("I", "J"):
        c, s = math.cos(p["yaw"]), math.sin(p["yaw"])
        for q in (pid - 1, pid + 1):
            o = PLOTS.get(q)
            if not o or o.get("block") != p["block"]:
                continue
            dx, dy = o["centre"][0] - p["centre"][0], o["centre"][1] - p["centre"][1]
            dyaw = p["yaw"] - o["yaw"]
            A.wedge[1 if dx * c + dy * s > 0 else -1] = abs(math.atan2(math.sin(dyaw), math.cos(dyaw)))
    return A.lim


def allow_front(x0, x1, z1, edge=0.3):
    """Steps (and on the shallow plots the front sills) may run into the front margin, never nearer the plot edge than
    edge: the lane paving of the ground job meets them on a clear apron."""
    A.allow.append((x0, x1, -A.hd + edge, A.lim[2] + 0.01, -50, z1))


def ground4(OUT, OPEN, MT, floor="planks", door=None, d1=1.1, ins=0.85, edges=None, qp=1.0, big=3.0, courses=(1.5, 1.75, 2.0), bo=1.0, extra=None):
    """The ground storey: footing, coursed stone walls 1.0 to MT (only the given edges), belt course, plaster linings ins
    in from the wall line, the floor and the open door leaves. Returns the room rectangle."""
    footing(OUT, d1, d1 - 0.15)
    A.use("Stone_Walls", "Body_Frame")
    hwalls(OUT, OPEN, 1.0, MT, big=big, courses=courses, qp=qp, edges=edges, extra_holes=extra)
    A.use("Stone_Walls")
    ring(A.stonework, OUT, -0.35, bo, MT, MT + 0.6, TRIM)
    A.use("Stone_Base", "Body_Interior")
    hlinings(OUT, OPEN, FL, MT, inset=ins, tl=ins - 0.3, extra=extra)
    x0, y0 = OUT[0]
    x1, y1 = OUT[2]
    if floor == "planks":
        planks(x0 + ins, x1 - ins, y0 + ins, y1 - ins, FL)
    else:
        A.use("Stone_Base")
        flags(A.stonework, x0 + ins, x1 - ins, y0 + ins, y1 - ins, FL, LIME + LIMED, 3.0, 0.34)
    if door:
        dx, dw = door
        threshold(dx, y0, dw, 0.0, ins)
        door_leaves(dx, y0 + ins, dw - 0.4, 7.4)
    return (x0 + ins, y0 + ins, x1 - ins, y1 - ins)


def wedge4(side, X, Y0, Y1, top, colours=None):
    """The curved-row party flank on side +-1: the side wall itself, thickened into a coursed stone wedge whose outer face
    turns by half the yaw difference to the next house, so the alley between two turned houses keeps an even width.
    Thin (normal wall) at the front corner, about 1.4 thicker at the back."""
    half = A.wedge[side] / 2
    t = (Y1 - Y0 + 0.8) * math.tan(half)
    ya, yb = Y0 - 0.25, Y1 + 0.25
    xi = X - side * 0.3
    xa, xb = X + side * 0.05, X + side * (0.05 + t)
    zlo = ground_low([(X, ya - 0.8), (xb + side, ya - 0.8), (xb + side, yb + 0.8), (X, yb + 0.8)]) - 0.65
    pts = [(xi, ya), (xa, ya), (xb, yb), (xi, yb)]
    if side < 0:
        pts = pts[::-1]
    g = A.R["Stone_Walls"]
    extrude(g, M, pts, "z", zlo, top, CORE_C)
    keep = A.stonework
    A.stonework = g
    a, b = ((xa, ya), (xb, yb)) if side > 0 else ((xb, yb), (xa, ya))
    F = Face(a, b)
    masonry(F.f, -F.L / 2 + 0.3, F.L / 2 - 0.3, zlo, top, thick=0.75, big=2.8, courses=(1.25, 1.5, 1.75), colours=colours or (LIME + LIMED[:1]), out_max=0.1)
    for yy, pier_x in ((ya, xa), (yb, xb)):
        A.box(g, M, ((xi + pier_x) / 2 + side * 0.2, yy, (zlo + top) / 2), (abs(pier_x - xi) + 0.9, 1.0, top - zlo), TRIM[1], 0.08)
    A.stonework = keep
    cap = [(xi, ya - 0.5), (xa + side * 0.35, ya - 0.5), (xb + side * 0.35, yb + 0.5), (xi, yb + 0.5)]
    extrude(A.R["Stone_Walls"], M, cap[::-1] if side < 0 else cap, "z", top, top + 0.55, TRIM[0])
    for k in range(3):
        yy = ya + (k + 0.5) * (yb - ya) / 3
        xx = xa + (xb - xa) * (yy - ya) / (yb - ya)
        if k == 1:
            crystal(A.glow, M, xx - side * 0.2, yy, top + 1.2, 0.3, 0.9)
            A.box(A.props, M, (xx - side * 0.2, yy, top + 0.68), (0.9, 0.9, 0.25), GOLD)
        else:
            A.box(A.props, M, (xx - side * 0.25, yy, top + 0.85), (0.9, 0.9, 0.6), LIMED[0], 0.06)
    return t


def roof_under(z, rise, reach, u):
    """Underside height of a craft_lib gable roof at distance u from the ridge line (z = eave base passed to gable())."""
    t = max(0.0, 1 - u / reach)
    return z - 0.5 + rise * (0.55 * t + 0.45 * t * t) + 0.8 * max(0.0, 1 - t / 0.16) ** 2 - 0.6


def gable_end(m, cy, xw, s, z_wall, z, d, rise, over, colour=None, th=0.9, timbers=True):
    """The gable infill under an A.gable(..., ends=None) roof whose ridge runs along x of frame m: a plaster wall at
    x = xw (outer face), th thick inwards (towards -s), from z_wall up to just under the tiles, timbered outside."""
    reach = d / 2 + over
    hd = d / 2 - 0.5
    pts = [(cy - hd, z_wall)]
    n = 8
    for i in range(n + 1):
        y = cy - hd + 2 * hd * i / n
        pts.append((y, max(z_wall + 0.3, roof_under(z, rise, reach, abs(y - cy)))))
    pts.append((cy + hd, z_wall))
    clean = [pts[0]]
    for p in pts[1:]:
        if abs(p[0] - clean[-1][0]) > 0.01 or abs(p[1] - clean[-1][1]) > 0.01:
            clean.append(p)
    extrude(A.body, m, clean, "x", xw - s * th, xw, colour or PLASTERS[0])
    if timbers:
        f = m @ frame(xw, cy, 0, s * PI / 2)
        top = roof_under(z, rise, reach, 0.0)
        A.beam(f, (-hd + 0.4, -0.25, z_wall + 0.3), (hd - 0.4, -0.25, z_wall + 0.3), 0.6, 0.5, OAK, (0, -1, 0), A.R["Body_Frame"])
        A.beam(f, (0, -0.3, z_wall + 0.6), (0, -0.3, top - 0.5), 0.6, 0.5, OAK, (0, -1, 0), A.R["Body_Frame"])
        for q in (-1, 1):
            A.beam(f, (q * hd * 0.75, -0.35, z_wall + 0.6), (q * 0.6, -0.35, roof_under(z, rise, reach, 0.6) - 0.6), 0.5, 0.45, OAK2, (0, -1, 0), A.R["Body_Frame"])
    return clean


def front_gable(cx, cy, z_wall, z, W, D, rise, over=0.8, side=0.5, colour=None, back=True, win=True):
    """A gable to the lane: roof ridge along local y over W (across) x D (deep), plaster gable walls at the front (and
    back) wall lines y = cy -+ D/2, timbered, a small window in the front one. Returns the ridge height."""
    m = M @ frame(cx, cy, 0, PI / 2)
    A.gable(m, 0, 0, z, D, W, rise, TERRA, over, side, None, 2.6, False)
    gable_end(m, 0, -D / 2, -1, z_wall, z, W, rise, side, colour)
    if back:
        gable_end(m, 0, D / 2, 1, z_wall, z, W, rise, side, colour, timbers=False)
    if win:
        f = M @ frame(cx, cy - D / 2, z_wall)
        A.win(f, 0, (z - z_wall) + rise * 0.3, 3.0, min(3.8, rise * 0.32), None, False, -0.15)
    return z - 0.5 + rise


def side_gable(cx, cy, z_wall, z, W, D, rise, over=0.8, side=0.5, colour=None, ends=(-1, 1)):
    """A side gable: ridge along local x, plaster gable walls on the side wall lines x = cx -+ W/2."""
    A.gable(M, cx, cy, z, W, D, rise, TERRA, over, side, None, 2.6, False)
    for s in ends:
        gable_end(M, cy, cx + s * W / 2, s, z_wall, z, D, rise, over, colour)
    return z - 0.5 + rise


def trade_sign4(f, x, z, kind, reach=2.6):
    """A hanging board on an iron bracket out of a wall frame f (-Y out) with the trade's emblem on both faces."""
    p = A.props
    A.box(p, f, (x, -0.4, z + 0.2), (0.6, 0.8, 1.8), IRON)
    A.beam(f, (x, -0.5, z + 1.0), (x, -reach - 0.4, z + 1.0), 0.3, 0.3, IRON, (1, 0, 0), p)
    A.beam(f, (x, -0.5, z - 0.6), (x, -reach + 0.6, z + 0.9), 0.2, 0.2, IRON, (1, 0, 0), p)
    for dy in (-1.0, -reach + 0.1):
        A.box(p, f, (x, dy, z + 0.45), (0.1, 0.1, 1.0), IRON)
    bf = f @ frame(x, -reach / 2 - 0.45, z - 1.2) @ Matrix.Rotation(PI / 2, 4, "Z")
    A.box(p, bf, (0, 0, 0), (reach - 0.4, 0.35, 2.4), OAK2, 0.06)
    A.box(p, bf, (0, 0, 1.25), (reach - 0.1, 0.45, 0.2), GOLD)
    for s in (-1, 1):
        g = bf @ frame(0, s * 0.24, 0)
        if kind == "hide":
            extrude(p, g, [(-0.7, -0.7), (0.0, -0.9), (0.7, -0.6), (0.6, 0.6), (0.0, 0.8), (-0.6, 0.6)], "y", -0.05, 0.05, HIDE[0])
        elif kind == "anvil":
            extrude(p, g, [(-0.8, 0.2), (0.9, 0.2), (0.6, 0.0), (0.2, -0.1), (0.25, -0.6), (-0.35, -0.6), (-0.3, -0.1), (-0.8, 0.0)], "y", -0.05, 0.05, IRON)
        elif kind == "tankard":
            A.box(p, g, (0, 0, -0.1), (0.9, 0.1, 1.2), LIGHTWOOD)
            A.box(p, g, (0, 0, 0.55), (1.0, 0.1, 0.3), LINEN)
            A.box(p, g, (0.6, 0, -0.1), (0.3, 0.1, 0.8), IRON)
        elif kind == "star":
            extrude(A.glow, g, star(0, 0, 0.8, 0.35, 5), "y", -0.05, 0.05, MANA)
        elif kind == "spice":
            for k in range(3):
                A.tube(p, g, -0.6 + 0.6 * k, 0, -0.7, -0.7 + 0.4 + 0.25 * k, 0.25, 0.2, SPICE[k], 6)
        elif kind == "fish":
            extrude(p, g, [(-0.9, 0.0), (-0.3, 0.35), (0.5, 0.2), (0.9, 0.5), (0.9, -0.5), (0.5, -0.2), (-0.3, -0.35)], "y", -0.05, 0.05, hexc(CITY_TEAL[0]))
        elif kind == "book":
            A.box(p, g, (-0.4, 0, 0), (0.8, 0.1, 1.2), NAVY, 0.0, Matrix.Rotation(0.15, 3, "Y"))
            A.box(p, g, (0.4, 0, 0), (0.8, 0.1, 1.2), WINE, 0.0, Matrix.Rotation(-0.15, 3, "Y"))
        elif kind == "rose":
            A.props.blob(g @ Vector((0, 0, 0.1)), 0.5, WINE, 0.4)
            A.box(p, g, (0, 0, -0.6), (0.12, 0.1, 0.9), hexc(CITY_LAWN[0]))
        elif kind == "bear":
            extrude(p, g, circle(0, -0.1, 0.6, 10), "y", -0.05, 0.05, TIMBER)
            for q in (-1, 1):
                extrude(p, g, circle(q * 0.45, 0.45, 0.22, 6), "y", -0.06, 0.06, TIMBER)
        elif kind == "bell":
            extrude(p, g, [(-0.7, -0.6), (0.7, -0.6), (0.45, -0.3), (0.4, 0.4), (0.0, 0.65), (-0.4, 0.4), (-0.45, -0.3)], "y", -0.05, 0.05, BRASS)
        elif kind == "hat":
            A.box(p, g, (0, 0, -0.5), (1.6, 0.1, 0.2), NAVY)
            extrude(p, g, [(-0.5, -0.4), (0.5, -0.4), (0.35, 0.6), (-0.35, 0.6)], "y", -0.05, 0.05, NAVY)
            A.box(p, g, (0, 0, -0.25), (1.0, 0.12, 0.2), GOLD)
        else:
            A.box(p, g, (0, 0, 0), (0.12, 0.1, 1.8), BLADE, 0.0, Matrix.Rotation(0.7, 3, "Y"))


def awning4(f, x, z, w, depth, colours=None, posts=False):
    """A striped cloth awning on a wall frame (-Y out): alternating stripes with scalloped tips, on iron rods."""
    cols = colours or [WINE, LINEN]
    n = max(4, round(w / 1.4))
    for i in range(n):
        x0, x1 = x - w / 2 + i * w / n, x - w / 2 + (i + 1) * w / n
        c = cols[i % len(cols)]
        top = [(x0 + 0.02, -0.3, z), (x1 - 0.02, -0.3, z), (x1 - 0.02, -depth, z - depth * 0.45), (x0 + 0.02, -depth, z - depth * 0.45)]
        A.add(A.props, f, top + [(vx, vy, vz - 0.2) for vx, vy, vz in top], BOXF, c)
        tip = z - depth * 0.45 - 0.2
        A.add(A.props, f, [(x0 + 0.02, -depth, tip), (x1 - 0.02, -depth, tip), ((x0 + x1) / 2, -depth, tip - 0.8), ((x0 + x1) / 2, -depth + 0.3, tip)],
              [(0, 1, 2), (0, 2, 3), (1, 3, 2), (0, 3, 1)], c)
    for s in (-1, 1):
        A.beam(f, (x + s * (w / 2 - 0.2), -0.3, z + 0.8), (x + s * (w / 2 - 0.2), -depth + 0.2, z - depth * 0.45 - 0.1), 0.15, 0.15, IRON, (1, 0, 0), A.props)
    if posts:
        for s in (-1, 1):
            A.box(A.props, f, (x + s * (w / 2 - 0.3), -depth + 0.3, (z - depth * 0.45) / 2), (0.4, 0.4, z - depth * 0.45), OAK)


def climber(f, x0, x1, z0, z1, n, flowers=None, y=-0.75, r=(0.45, 0.85)):
    """A climbing plant spread over a wall frame (-Y out): leaf clumps, flowers among them."""
    for k in range(n):
        x = rng.uniform(x0, x1)
        z = z0 + (z1 - z0) * (rng.random() ** 0.8)
        leaf(A.props, f @ Vector((x, y - rng.uniform(0, 0.25), z)), rng.uniform(*r), rng.choice(LEAF), 0.6)
        if flowers and k % 2 == 0:
            leaf(A.props, f @ Vector((x + rng.uniform(-0.3, 0.3), y - 0.5, z + rng.uniform(-0.2, 0.3))), rng.uniform(0.22, 0.32), rng.choice(flowers))


def vine_stem(f, pts, w=0.22, colour=None):
    for a, b in zip(pts, pts[1:]):
        A.beam(f, (a[0], -0.5, a[1]), (b[0], -0.5, b[1]), w, w, colour or OAK2, (0, -1, 0), A.props)


def timber_stair(f, a, b, z0, z1, w=3.6, landing=0.0):
    """An outside timber stair against a wall (frame f: x along the wall, -Y out of it), climbing along x from a (foot,
    z0) to b (head, z1), standing out from the wall by w on oak posts, a rail on the open side, then a landing of the
    given length past b at z1. Collides (Body_Frame)."""
    g = A.R["Body_Frame"]
    L = b - a
    sg = 1 if L > 0 else -1
    n = max(3, math.ceil((z1 - z0) / 1.05))
    rise, tread = (z1 - z0) / n, L / n
    yc = -0.15 - w / 2
    for k in range(n):
        top = z0 + (k + 1) * rise
        A.box(g, f, (a + (k + 0.5) * tread, yc, top - 0.3), (abs(tread) + 0.04 * (k % 2), w - 0.1, 0.6), LIGHTWOOD if k % 2 else OAK2)
    if landing:
        A.box(g, f, (b + sg * landing / 2, yc, z1 - 0.35), (landing, w - 0.1, 0.7), OAK2)
    end = b + sg * landing
    for q in (-1, 1):
        A.beam(f, (a, yc + q * (w / 2 - 0.4), z0 - 0.4), (b, yc + q * (w / 2 - 0.4), z1 - 0.8), 0.5, 0.7, OAK, (0, -1, 0), g)
    inv = M.inverted()

    def post(x, top):
        q = inv @ (f @ Vector((x, yc - w / 2 + 0.5, 0)))
        gz = G(q.x, q.y) - 0.5
        if top - gz > 0.8:
            A.box(g, f, (x, yc - w / 2 + 0.5, (gz + top) / 2), (0.7, 0.7, top - gz), OAK)
    for k in range(2, n + 1, 3):
        post(a + k * tread, z0 + k * rise - 0.9)
    if landing:
        for x in (b + sg * 0.4, end - sg * 0.4):
            post(x, z1 - 0.7)
    for k in range(0, n, 2):
        top = z0 + (k + 1) * rise
        A.box(g, f, (a + (k + 0.5) * tread, yc - w / 2 + 0.25, top + 1.6), (0.3, 0.3, 3.2), OAK)
    A.beam(f, (a, yc - w / 2 + 0.25, z0 + 3.4), (b, yc - w / 2 + 0.25, z1 + 3.2), 0.4, 0.45, OAK2, (0, -1, 0), g)
    if landing:
        A.beam(f, (b, yc - w / 2 + 0.25, z1 + 3.2), (end, yc - w / 2 + 0.25, z1 + 3.2), 0.4, 0.45, OAK2, (0, -1, 0), g)
        A.box(g, f, (end, yc - w / 2 + 0.25, z1 + 1.6), (0.3, 0.3, 3.2), OAK)


def stone_stair(f, a, b, z0, z1, zlo, w=3.4, landing=0.0):
    """An outside stone stair against a wall (frame f, -Y out), solid down to zlo, a coped parapet on the open side."""
    g = A.R["Stone_Base"]
    L = b - a
    sg = 1 if L > 0 else -1
    n = max(3, math.ceil((z1 - z0) / 0.95))
    rise, tread = (z1 - z0) / n, L / n
    yc = -0.15 - w / 2
    for k in range(n):
        top = z0 + (k + 1) * rise
        A.box(g, f, (a + (k + 0.5) * tread, yc, (top + zlo) / 2), (abs(tread) + 0.04 * (k % 2), w - 0.04 * (k % 2), top - zlo), (LIMED[0] if k % 2 else LIME[k % 3]), 0.08)
    if landing:
        A.box(g, f, (b + sg * landing / 2, yc, (z1 + zlo) / 2), (landing, w, z1 - zlo), TRIM[1], 0.08)
    end = b + sg * landing
    ya = yc - w / 2 - 0.25
    A.beam(f, (a, ya, z0 + 2.4), (b, ya, z1 + 2.4), 0.6, 0.7, TRIM[0], (0, -1, 0), g)
    A.beam(f, (a, ya, zlo), (b, ya, z1 + 1.9), 0.5, 0.55, LIMED[1], (0, -1, 0), g)
    if landing:
        A.box(g, f, ((b + end) / 2, ya, (zlo + z1 + 2.7) / 2), (abs(end - b), 0.6, z1 + 2.7 - zlo), LIMED[1], 0.06)


def bay_window(x, y_wall, z0, z1, w, depth, glass_h, colour=None, roof=True, seat=False):
    """A canted timber bay standing out from the wall line y_wall (front -y): a stone base from z0 up to the sill z1,
    three lights glass_h tall, a tiled hood. Returns the top of the timber head."""
    b = A.R["Body_Frame"]
    cw = w - 2 * depth
    yf = y_wall - depth
    pts = [(x - w / 2, y_wall + 0.1), (x - cw / 2, yf), (x + cw / 2, yf), (x + w / 2, y_wall + 0.1)]
    sill_top = z1
    poly = [(x - w / 2, y_wall + 0.1), (x + w / 2, y_wall + 0.1), (x + cw / 2, yf), (x - cw / 2, yf)]
    extrude(A.R["Stone_Walls"], M, poly, "z", z0, sill_top, LIME[1])
    extrude(A.R["Stone_Walls"], M, offset(poly, 0.3), "z", sill_top, sill_top + 0.45, TRIM[0])
    for a, c in zip(pts, pts[1:]):
        F = Face(a, c)
        L = F.L
        A.box(A.glow, F.f, (0, 0.15, sill_top + 0.45 + glass_h / 2), (L - 1.0, 0.2, glass_h), GLOW)
        for s in (-1, 1):
            A.box(b, F.f, (s * (L / 2 - 0.3), 0.0, sill_top + 0.45 + glass_h / 2), (0.6, 0.6, glass_h), OAK)
        A.box(b, F.f, (0, -0.05, sill_top + 0.45 + glass_h * 0.62), (L - 0.6, 0.5, 0.25), OAK2)
        A.box(b, F.f, (0, -0.05, sill_top + 0.45 + glass_h / 2), (0.25, 0.45, glass_h), OAK2)
    top = sill_top + 0.45 + glass_h
    extrude(b, M, offset(poly, 0.2), "z", top, top + 0.6, OAK)
    if roof:
        apex = top + 0.6 + 1.8
        cap = [(x - w / 2 - 0.2, y_wall + 0.1), (x + w / 2 + 0.2, y_wall + 0.1), (x + cw / 2 + 0.3, yf - 0.35), (x - cw / 2 - 0.3, yf - 0.35)]
        verts = [(px, py, top + 0.6) for px, py in cap] + [(x - w / 2 + 0.4, y_wall + 0.1, apex), (x + w / 2 - 0.4, y_wall + 0.1, apex)]
        A.add(A.roof, M, verts, [(3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)], TERRA[1])
    return top


def hide_frame_side(x, y, z, yaw, n=2):
    for k in range(n):
        hide_rack(x, y + k * 0.1, z, yaw, 4.2 - 0.4 * k, 5.6 - 0.3 * k, 1)


def barrel_stack(x, y, z, yaw=0.0, r=1.1, L=3.0):
    """Casks laid on their sides in a pyramid on a timber chock frame (the brewer's stack)."""
    f = M @ frame(x, y, z, yaw)
    for sy in (-1, 1):
        A.box(A.props, f, (0, sy * L * 0.3, 0.2), (2 * r * 3 + 0.6, 0.6, 0.4), OAK)
    for row, cnt in enumerate((3, 2, 1)):
        for k in range(cnt):
            cx = (k - (cnt - 1) / 2) * 2 * r * 1.02
            cz = 0.4 + r + row * r * 1.72
            w = f @ frame(cx, 0, cz) @ Matrix.Rotation(PI / 2, 4, "X")
            A.tube(A.props, w, 0, 0, -L / 2, 0, r * 0.86, r, LIGHTWOOD, 10)
            A.tube(A.props, w, 0, 0, 0, L / 2, r, r * 0.86, LIGHTWOOD, 10)
            for t in (-L * 0.32, L * 0.32):
                A.tube(A.props, w, 0, 0, t - 0.12, t + 0.12, r * 0.97 + 0.04, r * 0.97 + 0.04, IRON, 10)
            A.tube(A.props, w, 0, 0, -L / 2 - 0.05, -L / 2 + 0.02, r * 0.6, r * 0.6, OAK2, 8)


def hop_vine(f, x, z, w):
    """A hop bine over a door on a wall frame (-Y out): a rope, leafy garlands hanging in swags, pale cones."""
    A.box(A.props, f, (x, -0.5, z), (w, 0.2, 0.2), ROPE)
    for k in range(int(w / 0.8)):
        px = x - w / 2 + 0.4 + k * 0.8
        drop = 0.8 * math.sin(PI * (k + 0.5) / int(w / 0.8))
        leaf(A.props, f @ Vector((px, -0.75, z - drop)), rng.uniform(0.45, 0.6), rng.choice(HOP), 0.7)
        if k % 2:
            A.tube(A.props, f, px, -1.0, z - drop - 0.9, z - drop - 0.3, 0.18, 0.12, hexc(CITY_LAWN[2]), 6)
    for s in (-1, 1):
        for k in range(5):
            leaf(A.props, f @ Vector((x + s * (w / 2 - 0.2), -0.7, z - 0.8 - k * 1.3)), rng.uniform(0.4, 0.55), rng.choice(HOP), 0.7)


def cod_rack(x, y, z, yaw=0.0, w=4.0, h=5.0, n=7):
    """A salt-fish rack: two posts, two rails, split cod hung in pairs."""
    f = M @ frame(x, y, z, yaw)
    p = A.props
    for s in (-1, 1):
        A.box(p, f, (s * w / 2, 0, h / 2), (0.35, 0.35, h), OAK)
        A.box(p, f, (s * w / 2, 0, 0.15), (0.5, 1.6, 0.3), OAK2)
    for zz in (h - 0.4, h - 2.4):
        A.box(p, f, (0, 0, zz), (w + 0.3, 0.25, 0.25), OAK2)
        for k in range(n):
            cx = -w / 2 + 0.5 + k * (w - 1.0) / (n - 1)
            extrude(p, f, [(cx - 0.3, zz - 0.2), (cx + 0.3, zz - 0.2), (cx + 0.2, zz - 1.4), (cx + 0.35, zz - 1.8), (cx - 0.35, zz - 1.8), (cx - 0.2, zz - 1.4)],
                    "y", -0.06 + 0.03 * (k % 2), 0.06 + 0.03 * (k % 2), (PARCH, LINEN, hexc(CITY_STONE[3]))[k % 3])


def basket(x, y, z, r=0.9, h=0.9, fill=None):
    f = M @ frame(x, y, z)
    A.tube(A.props, f, 0, 0, 0, h, r * 0.8, r, STRAW[0], 10)
    A.tube(A.props, f, 0, 0, h - 0.05, h + 0.1, r + 0.05, r + 0.05, STRAW[2], 10)
    if fill:
        A.props.blob(f @ Vector((0, 0, h - 0.05)), r * 0.85, fill, 0.35)


def spice_jars(f, x, y, z, n=6):
    for k in range(n):
        A.tube(A.props, f, x - (n - 1) * 0.45 + k * 0.9, y, z, z + 0.7 + 0.2 * (k % 2), 0.32, 0.3, LINEN if k % 3 else CLAY[k % 5], 8)
        A.props.blob(f @ Vector((x - (n - 1) * 0.45 + k * 0.9, y, z + 0.8 + 0.2 * (k % 2))), 0.28, SPICE[k % len(SPICE)], 0.5)


def spice_sacks(f, x, y, z, n=4):
    for k in range(n):
        cx = x - (n - 1) * 0.75 + k * 1.5
        A.tube(A.props, f, cx, y, z, z + 1.3, 0.65, 0.72, PARCH, 10)
        A.tube(A.props, f, cx, y, z + 1.3, z + 1.5, 0.74, 0.74, PARCH, 10)
        A.props.blob(f @ Vector((cx, y, z + 1.45)), 0.6, SPICE[k % len(SPICE)], 0.45)


def bear_carving(x, y, z, yaw=0.0, s=1.0):
    """A carved wooden bear standing on its hind legs on a log plinth, paws raised, holding a little sword."""
    f = M @ frame(x, y, z, yaw)
    p = A.props
    A.tube(p, f, 0, 0, 0, 0.8 * s, 1.1 * s, 1.15 * s, OAK2, 10)
    for q in (-1, 1):
        A.tube(p, f, q * 0.45 * s, 0, 0.8 * s, 2.2 * s, 0.42 * s, 0.36 * s, TIMBER, 8)
    A.tube(p, f, 0, 0, 2.0 * s, 4.0 * s, 0.95 * s, 0.75 * s, TIMBER, 10)
    A.props.blob(f @ Vector((0, 0, 4.0 * s)), 0.75 * s, TIMBER, 1.0)
    A.props.blob(f @ Vector((0, -0.2 * s, 4.75 * s)), 0.62 * s, TIMBER, 0.95)
    A.props.blob(f @ Vector((0, -0.75 * s, 4.6 * s)), 0.3 * s, LIGHTWOOD, 0.8)
    for q in (-1, 1):
        A.props.blob(f @ Vector((q * 0.45 * s, 0.0, 5.3 * s)), 0.22 * s, TIMBER, 0.7)
        A.beam(f, (q * 0.8 * s, -0.1 * s, 3.6 * s), (q * 1.2 * s, -0.55 * s, 4.6 * s), 0.35 * s, 0.35 * s, TIMBER, (0, -1, 0), p)
    A.box(p, f, (1.25 * s, -0.6 * s, 5.4 * s), (0.12 * s, 0.1 * s, 1.6 * s), BLADE)
    A.box(p, f, (1.25 * s, -0.6 * s, 4.65 * s), (0.6 * s, 0.14 * s, 0.14 * s), GOLD)


def bell(m, x, y, z, r=1.0, colour=None):
    """A bronze bell hung by its crown at z (mouth down)."""
    c = colour or BRASS
    A.box(A.props, m, (x, y, z - 0.2), (0.5 * r, 0.5 * r, 0.4 * r), IRON)
    A.tube(A.props, m, x, y, z - 0.6 * r, z - 0.35 * r, 0.35 * r, 0.25 * r, c, 10)
    A.tube(A.props, m, x, y, z - 1.4 * r, z - 0.6 * r, 0.55 * r, 0.4 * r, c, 12)
    A.tube(A.props, m, x, y, z - 2.0 * r, z - 1.4 * r, 0.85 * r, 0.55 * r, c, 12)
    A.tube(A.props, m, x, y, z - 2.15 * r, z - 2.0 * r, 0.9 * r, 0.88 * r, c, 12)
    A.tube(A.props, m, x, y, z - 2.35 * r, z - 1.9 * r, 0.16 * r, 0.16 * r, IRON, 6)


def hat(m, x, y, z, kind=0, colour=None, s=1.0):
    """A hat on a stand or shelf: 0 tall crown, 1 wide-brimmed mage hat, 2 feathered cap."""
    c = colour or rng.choice([NAVY, WINE, TEAL_SH, OAK2])
    if kind == 1:
        A.tube(A.props, m, x, y, z, z + 0.12 * s, 1.1 * s, 1.1 * s, c, 12)
        A.tube(A.props, m, x, y, z + 0.12 * s, z + 1.8 * s, 0.55 * s, 0.05 * s, c, 10)
        A.tube(A.props, m, x, y, z + 0.12 * s, z + 0.3 * s, 0.57 * s, 0.53 * s, GOLD, 10)
        return
    A.tube(A.props, m, x, y, z, z + 0.1 * s, 0.85 * s, 0.85 * s, c, 12)
    A.tube(A.props, m, x, y, z + 0.1 * s, z + (1.0 if kind == 0 else 0.55) * s, 0.48 * s, 0.45 * s, c, 10)
    A.tube(A.props, m, x, y, z + 0.1 * s, z + 0.28 * s, 0.5 * s, 0.5 * s, GOLD if kind == 0 else WINE, 10)
    if kind == 2:
        A.beam(m, (x + 0.3 * s, y, z + 0.4 * s), (x + 0.9 * s, y + 0.2 * s, z + 1.3 * s), 0.12 * s, 0.25 * s, LINEN, (0, -1, 0), A.props)


def hat_stand(x, y, z, kind=0, colour=None, h=4.4):
    f = M @ frame(x, y, z)
    A.tube(A.props, f, 0, 0, 0, 0.2, 0.7, 0.7, OAK2, 8)
    A.box(A.props, f, (0, 0, h / 2), (0.2, 0.2, h), OAK)
    A.props.blob(f @ Vector((0, 0, h + 0.3)), 0.38, LINEN, 1.1)
    hat(f, 0, 0, h + 0.45, kind, colour)


def books_row(f, x, L, z, depth=1.0, y=None):
    """A run of books on a shelf top at z on a wall frame (-Y into the room)."""
    xx = x - L / 2 + 0.15
    yy = -depth / 2 if y is None else y
    while xx < x + L / 2 - 0.35:
        w = rng.uniform(0.25, 0.45)
        h = rng.uniform(0.9, 1.4)
        A.box(A.props, f, (xx + w / 2, yy, z + h / 2), (w - 0.04, depth * 0.7, h), rng.choice(BOOKS))
        xx += w


def scroll_pile(m, x, y, z, n=5):
    for k in range(n):
        a = rng.uniform(0, PI)
        w = m @ frame(x + rng.uniform(-0.6, 0.6), y + rng.uniform(-0.4, 0.4), z + 0.25 + 0.42 * (k // 3)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(PI / 2, 4, "Y")
        A.tube(A.props, w, 0, 0, -0.8, 0.8, 0.22, 0.22, PARCH, 6)


def weapon_trophy(f, x, z, s=1.0):
    """A battered round shield with a spear crossed behind it, flat on a wall frame (-Y out)."""
    for k, a in enumerate((0.75, -0.75)):
        A.box(A.props, f, (x, -0.35 - 0.12 * k, z), (0.25 * s, 0.2, 7.0 * s), LIGHTWOOD, 0.0, Matrix.Rotation(a, 3, "Y"))
        tip = (x + math.sin(a) * 3.5 * s, z + math.cos(a) * 3.5 * s)
        head = [(tip[0] + px, tip[1] + pz) for px, pz in _rot([(-0.35 * s, 0), (0.35 * s, 0), (0, 1.3 * s)], -a)]
        extrude(A.props, f, head, "y", -0.45 - 0.12 * k, -0.25 - 0.12 * k, STEEL[k])
    extrude(A.props, f, circle(x, z, 1.7 * s, 14), "y", -0.95, -0.6, NAVY)
    annulus(A.props, x, z, 1.5 * s, 1.8 * s, -1.0, -0.55, IRON, 14, f @ Matrix.Rotation(PI / 2, 4, "X"))
    extrude(A.props, f, circle(x, z, 0.45 * s, 8), "y", -1.15, -0.9, GOLD)
    A.box(A.props, f, (x - 0.7 * s, -1.0, z + 0.5 * s), (0.12, 0.12, 1.2 * s), IRON, 0.0, Matrix.Rotation(0.6, 3, "Y"))
    A.box(A.props, f, (x + 0.6 * s, -1.0, z - 0.7 * s), (0.12, 0.12, 0.9 * s), IRON, 0.0, Matrix.Rotation(-0.9, 3, "Y"))


def watering_can(x, y, z):
    f = M @ frame(x, y, z)
    A.tube(A.props, f, 0, 0, 0, 1.0, 0.55, 0.5, IRON, 10)
    A.beam(f, (0.4, 0, 0.3), (1.3, 0, 1.2), 0.18, 0.18, IRON, (0, -1, 0), A.props)
    A.box(A.props, f, (-0.1, 0, 1.25), (0.9, 0.12, 0.12), IRON)


def seed_trays(f, x, z, L, depth=1.4):
    A.box(A.props, f, (x, -depth / 2, z + 0.25), (L, depth, 0.5), LIGHTWOOD)
    for k in range(int(L / 0.6)):
        leaf(A.props, f @ Vector((x - L / 2 + 0.3 + k * 0.6, -depth / 2 + rng.uniform(-0.3, 0.3), z + 0.65)), rng.uniform(0.22, 0.32), rng.choice(GREENS))


def chisel_rack(f, x, z, n=7):
    A.box(A.props, f, (x, -0.2, z), (n * 0.5 + 0.4, 0.4, 0.4), OAK)
    for k in range(n):
        cx = x - (n - 1) * 0.25 + k * 0.5
        A.box(A.props, f, (cx, -0.45, z - 0.55), (0.14, 0.14, 0.9), LIGHTWOOD)
        A.box(A.props, f, (cx, -0.45, z - 1.25), (0.1 + 0.03 * (k % 3), 0.06, 0.6), STEEL[k % 3])


def mould(x, y, z, r=1.2):
    """A bell-founder's loam mould: a domed core on a turned stand."""
    f = M @ frame(x, y, z)
    A.tube(A.props, f, 0, 0, 0, 0.4, r + 0.5, r + 0.5, OAK2, 12)
    A.tube(A.props, f, 0, 0, 0.4, 1.6, r, r * 0.8, LIMED[1], 12)
    A.tube(A.props, f, 0, 0, 1.6, 2.4, r * 0.8, r * 0.45, LIMED[0], 12)
    A.tube(A.props, f, 0, 0, 2.4, 2.8, r * 0.45, 0.15, LIMED[1], 10)
    A.box(A.props, f, (0, 0, 3.4), (0.2, 0.2, 1.4), IRON)


def dormer4(x, y, z, w=5.4, depth=4.6, h=4.4, rise=3.0, colour=None):
    """A gabled wall dormer on a front roof slope: plaster cheeks, timber posts, a window, its own little tiled gable with
    a plaster gable end built out here (front at local y, roof slope behind)."""
    b = A.body
    A.box(b, M, (x, y + depth / 2, z + h / 2 - 0.6), (w, depth, h + 1.2), colour or PLASTERS[2])
    for s in (-1, 1):
        A.box(A.R["Body_Frame"], M, (x + s * (w / 2 - 0.25), y - 0.25, z + h / 2 - 0.4), (0.6, 0.6, h + 0.6), OAK)
    A.box(A.R["Body_Frame"], M, (x, y - 0.25, z + h - 0.05), (w, 0.6, 0.5), OAK)
    A.win(M @ frame(x, y, z), 0, h * 0.48, w - 2.2, h - 1.8, None, False, -0.1)
    m = M @ frame(x, y + depth / 2, 0, PI / 2)
    A.gable(m, 0, 0, z + h + 0.1, depth, w, rise, TERRA, 0.5, 0.5, None, 2.0, False)
    gable_end(m, 0, -depth / 2, -1, z + h - 0.3, z + h + 0.1, w, rise, 0.5, colour or PLASTERS[2], 0.6, False)
    return z + h + rise


def crooked_chimney(x, y, z0, z1, w=2.8, lean=0.5, segs=5):
    """A crooked stone chimney: blocks of stack each shifted and turned a little more than the one below, a cap and a
    glowing mana crystal on an iron finial instead of pots (the apprentice mage's flue)."""
    A.use("Stone_Chimney")
    g = A.stonework
    h = (z1 - z0) / segs
    ox = oy = 0.0
    for k in range(segs):
        za = z0 + k * h
        rot = Matrix.Rotation(0.05 * k * (1 if k % 2 else -0.6), 3, "Z") @ Matrix.Rotation(lean * 0.06 * k, 3, "Y")
        A.box(g, M, (x + ox, y + oy, za + h / 2), (w - 0.06 * k, w - 0.06 * k, h + 0.12), LIME[k % 3] if k % 2 else LIMED[k % 2], 0.08, rot)
        A.box(g, M, (x + ox, y + oy, za + h - 0.1), (w + 0.3 - 0.06 * k, w + 0.3 - 0.06 * k, 0.32), TRIM[k % 2], 0.06, rot)
        ox += lean * (0.18 + 0.05 * k)
        oy += lean * 0.06 * (k - 2)
    zt = z1 + 0.1
    A.box(g, M, (x + ox, y + oy, zt + 0.3), (w + 0.6, w + 0.6, 0.6), TRIM[0], 0.08)
    A.box(A.props, M, (x + ox, y + oy, zt + 1.2), (0.3, 0.3, 1.4), IRON)
    for a in (0.0, PI / 2):
        A.box(A.props, M, (x + ox, y + oy, zt + 1.4), (1.6, 0.14, 0.14), IRON, 0.0, Matrix.Rotation(a, 3, "Z"))
    crystal(A.glow, M, x + ox, y + oy, zt + 2.6, 0.6, 1.9)
    return x + ox, y + oy, zt + 3.55


def anvil_step(x, y, z, yaw=0.0):
    """An old anvil laid at the foot of the steps as a door step: waist, face and horn in iron, worn bright on top."""
    f = M @ frame(x, y, z, yaw)
    p = A.R["Stone_Base"]
    A.box(p, f, (0, 0, 0.3), (2.6, 1.6, 0.6), IRON, 0.06)
    A.box(p, f, (0, 0, 0.8), (1.4, 1.0, 0.5), IRON)
    A.box(p, f, (0, 0, 1.25), (3.0, 1.4, 0.45), IRON, 0.06)
    A.add(p, f, [(1.5, -0.6, 1.03), (1.5, 0.6, 1.03), (1.5, 0.6, 1.47), (1.5, -0.6, 1.47), (2.9, -0.1, 1.38), (2.9, 0.1, 1.38), (2.9, 0.1, 1.46), (2.9, -0.1, 1.46)],
          [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], IRON)
    A.box(A.props, f, (0, 0, 1.5), (2.4, 1.0, 0.06), STEEL[1])
    return z + 1.47


def ivy_wall(f, x0, x1, z0, z1, n=50):
    """Ivy over a wall frame (-Y out): dense clumps low, thinner up the wall, a few long trailing stems."""
    for k in range(n):
        x = rng.uniform(x0, x1)
        z = z0 + (z1 - z0) * rng.random() ** 1.6
        leaf(A.props, f @ Vector((x, -0.85 - rng.uniform(0, 0.3), z)), rng.uniform(0.45, 0.85), rng.choice(GREENS), 0.55)
    for k in range(4):
        x = x0 + (k + 0.5) * (x1 - x0) / 4
        vine_stem(f, [(x, z0), (x + rng.uniform(-0.8, 0.8), (z0 + z1) / 2), (x + rng.uniform(-1.2, 1.2), z1)], 0.18, OAK2)


def bellows(x, y, z, yaw=0.0):
    f = M @ frame(x, y, z, yaw)
    A.box(A.props, f, (0, 0, 1.4), (1.6, 3.0, 0.3), OAK2)
    A.box(A.props, f, (0, 0, 2.3), (1.6, 3.0, 0.3), OAK2, 0.0, Matrix.Rotation(0.12, 3, "X"))
    A.box(A.props, f, (0, 0.1, 1.85), (1.3, 2.4, 0.7), HIDE[1])
    A.box(A.props, f, (0, -1.9, 1.6), (0.4, 1.0, 0.4), IRON)
    A.box(A.props, f, (0, 0, 0.7), (1.2, 1.2, 1.4), OAK)


def crucible(x, y, z, r=1.4):
    """A brick furnace with a crucible of glowing molten bronze."""
    f = M @ frame(x, y, z)
    A.tube(A.props, f, 0, 0, 0, 2.6, r + 0.6, r + 0.4, LIMED[0], 10)
    A.tube(A.props, f, 0, 0, 2.6, 3.0, r + 0.5, r + 0.5, TRIM[1], 10)
    A.tube(A.props, f, 0, 0, 3.0, 3.9, r * 0.75, r * 0.85, IRON, 10)
    A.tube(A.glow, f, 0, 0, 3.75, 3.95, r * 0.7, r * 0.7, hexc(CITY_TERRA[4]), 10)
    A.box(A.glow, f, (0, -r - 0.55, 0.9), (1.2, 0.3, 1.0), hexc(CITY_TERRA[4]))


def verge_coping(f, half, z, rise, reach, n=7, lift=0.95):
    """Stone coping up both verges of a gable wall on frame f (-Y out), from the eaves (half either side) to the apex, a
    kneeler stone at each foot (roof eave base z as passed to gable(), rise and reach as for that roof)."""
    for s in (-1, 1):
        for k in range(n):
            u0, u1 = half + 0.2 - k * half / n, half + 0.2 - (k + 1) * half / n
            z0, z1 = roof_under(z, rise, reach, u0) + lift, roof_under(z, rise, reach, u1) + lift
            A.beam(f, (s * u0, -0.45, z0), (s * u1, -0.45, z1), 1.0, 1.3, TRIM[k % 2], (0, -1, 0), A.R["Stone_Walls"])
        A.box(A.R["Stone_Walls"], f, (s * (half - 0.4), -0.4, z + 0.4), (1.6, 1.4, 1.2), TRIM[0], 0.08)
