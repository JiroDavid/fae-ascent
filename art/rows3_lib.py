"""Helpers for rows3.py (density pass job 3: Tanners Row F #63-#67 and Potters Row H #72-#76). Runs after craft_lib.py,
craft_props.py, craft_build.py and housesa_lib.py in the same globals: A = the current house, M = its plot frame (origin at
the plot centre on the plot floor, front door towards local -Y). Every colour comes from city_palette.py."""
import json as _json

GLOW = hexc(CITY_PLASTER[0])
LEAF = tints(*CITY_LAWN)
FLOWER = [WINE, GOLD, hexc(CITY_PLASTER[1])]
LEATHER = tints(*CITY_TIMBER)
STEEL = tints(CITY_TRIM[0], CITY_TRIM[1], CITY_STONE_DARK[0])
BLADE = hexc(CITY_TRIM[0])
WATER = hexc(CITY_TEAL_DARK[0])
ROPE = hexc(CITY_PLASTER[1])
STRAW = tints(CITY_GOLD, CITY_PLASTER[1], CITY_TIMBER[2])
HIDE = tints(CITY_TIMBER[2], CITY_TIMBER[0], CITY_PLASTER[1])
CLAY = tints(*CITY_TERRA)
WAX = tints(CITY_TRIM[0], CITY_PLASTER[0], CITY_PLASTER[1])
CLOTHS = tints(CITY_WINE, CITY_NAVY, CITY_TEAL[2], CITY_GOLD, CITY_GREEN_ROOF[1])
TEAL_SH = hexc(CITY_TEAL[2])

# the density plots (ids 41 to 99 never clash with plots.json 1 to 40); yaw snapped to the exact quarter turn
for _p in _json.load(open(ART + r"\plan\density_plots.json"))["plots"]:
    _p = dict(_p)
    _p["yaw"] = round(_p["yaw"] / (PI / 2)) * (PI / 2)
    PLOTS[_p["id"]] = _p


def begin(name, pid, seed):
    """Start a house; A.lim = (x_min, x_max, y_min, y_max, top) every piece must stay inside (1.5 margin on a party
    wall side, 2 elsewhere), A.party = local x signs (-1 / +1) of the party walls."""
    hstart(name, pid, seed)
    p = PLOTS[pid]
    hw, hd = p["w"] / 2, p["d"] / 2
    c, s = math.cos(p["yaw"]), math.sin(p["yaw"])
    A.party = []
    for q in p["party_walls"]:
        o = PLOTS[q]
        dx, dy = o["centre"][0] - p["centre"][0], o["centre"][1] - p["centre"][1]
        A.party.append(1 if dx * c + dy * s > 0 else -1)
    mL = 1.5 if -1 in A.party else 2.0
    mR = 1.5 if 1 in A.party else 2.0
    A.lim = (-hw + mL, hw - mR, -hd + 2.0, hd - 2.0, p["max_height"])
    A.allow = []
    A.hw, A.hd = hw, hd
    return A.lim


def check_fit():
    """Local bounds of everything built against A.lim; prints PASS / FAIL lines (and the FITBOX world box)."""
    inv = M.inverted()
    lo, hi = [1e9] * 3, [-1e9] * 3
    x0, x1, y0, y1, top = A.lim
    worst = {}
    for gname, g in A.groups():
        for v in g.bm.verts:
            p = inv @ v.co
            if not (x0 <= p.x <= x1 and y0 <= p.y <= y1) and any(a <= p.x <= b and c <= p.y <= d and e <= p.z <= f for a, b, c, d, e, f in A.allow):
                continue
            for i in range(3):
                lo[i], hi[i] = min(lo[i], p[i]), max(hi[i], p[i])
            for k, over in (("-x", x0 - p.x), ("+x", p.x - x1), ("-y", y0 - p.y), ("+y", p.y - y1), ("top", p.z - top)):
                if over > 0.01 and over > worst.get((k, gname), (0,))[0]:
                    worst[(k, gname)] = (over, round(p.x, 1), round(p.y, 1), round(p.z, 1))
    for (k, gname), w in sorted(worst.items()):
        print("  OVER", A.name, k, gname, w)
    ok = lo[0] >= x0 - 0.01 and hi[0] <= x1 + 0.01 and lo[1] >= y0 - 0.01 and hi[1] <= y1 + 0.01 and hi[2] <= top
    print(f"FIT {'PASS' if ok else 'FAIL'} {A.name} plot {A.plot} x {lo[0]:.2f}..{hi[0]:.2f} (limit {x0}..{x1}) y {lo[1]:.2f}..{hi[1]:.2f}"
          f" (limit {y0}..{y1}) z {lo[2]:.2f}..{hi[2]:.2f} (top {top})")
    report_fit()
    return ok


# -- shell ---------------------------------------------------------------------------------------------------------------
def win2(pt, w=3.6, sill=4.5, spring=9.0, rad=1.4):
    return (pt, "win", w, sill, spring, rad)


def door2(pt, w=5.0, spring=8.6, rad=1.6):
    return (pt, "door", w, 1.02, spring, rad)


def ground_storey(OUT, OPEN, MT, floor="planks", door=None, d1=1.1, qp=1.0, bo=1.05, extra=None, extra_in=None, big=3.0, courses=(1.5, 1.75, 2.0)):
    """Footing, coursed stone walls 1.0 to MT, a belt course, linings, the floor and the open door leaves."""
    footing(OUT, d1, d1 - 0.15)
    A.use("Stone_Walls", "Body_Frame")
    hwalls(OUT, OPEN, 1.0, MT, big=big, courses=courses, qp=qp, extra_holes=extra)
    A.use("Stone_Walls")
    ring(A.stonework, OUT, -0.35, bo, MT, MT + 0.6, TRIM)
    A.use("Stone_Base", "Body_Interior")
    hlinings(OUT, OPEN, FL, MT, extra=extra_in)
    x0, y0 = OUT[0]
    x1, y1 = OUT[2]
    if floor == "planks":
        planks(x0 + INSET, x1 - INSET, y0 + INSET, y1 - INSET, FL)
    else:
        A.use("Stone_Base")
        flags(A.stonework, x0 + INSET, x1 - INSET, y0 + INSET, y1 - INSET, FL, LIME + LIMED, 3.0, 0.34)
    if door:
        dx, dw = door
        threshold(dx, y0, dw)
        door_leaves(dx, y0 + INSET, dw - 0.4, 7.4)


def link(sign, x_wall, y0, y1, top):
    """The party wall: a stone link from this house's side wall out to the shared plot line, so the terrace reads as one
    run and nobody can drop into the gap. Each neighbour builds its own half; the halves meet on the plot line."""
    A.use("Stone_Walls")
    xp = sign * A.hw
    a, b = min(x_wall - sign * 0.5, xp), max(x_wall - sign * 0.5, xp)
    lo = ground_low([(a, y0), (b, y0), (b, y1), (a, y1)]) - 0.6
    A.box(A.stonework, M, ((a + b) / 2, (y0 + y1) / 2, (lo + top) / 2), (b - a, y1 - y0 - 0.6, top - lo), CORE_C)
    for yy, yaw in ((y0, 0.0), (y1, PI)):
        f = M @ frame((a + b) / 2, yy, 0, yaw)
        masonry(f, -(b - a) / 2, (b - a) / 2, lo, top, thick=0.6, big=1.6, courses=(1.25, 1.5, 1.75), colours=LIME + LIMED, out_max=0.08)
    A.box(A.stonework, M, ((a + b) / 2, (y0 + y1) / 2, top + 0.3), (b - a, y1 - y0 + 0.3, 0.6), TRIM[0])


def curtains_timber(R, z0, h, bays, colours, skip=()):
    """Drawn-back curtains in the windows of an upper() storey on rectangle R (same window layout as upper())."""
    o = rect(*R)
    for i in range(4):
        if i in skip or not bays.get(i):
            continue
        F = Face(o[i], o[(i + 1) % 4], z0)
        n = len(bays[i])
        step = F.L / n
        for k, kind in enumerate(bays[i]):
            if kind not in "ws":
                continue
            x = -F.L / 2 + (k + 0.5) * step
            w = min(step - 2.0, 4.4 if kind == "w" else 2.8)
            tall = h * (0.46 if kind == "w" else 0.34)
            col = colours[(i + k) % len(colours)]
            for s in (-1, 1):
                A.box(A.props, F.f, (x + s * (w / 2 - w * 0.13), -0.31, h * 0.57 - 0.1), (w * 0.24, 0.08, tall - 0.3), col)
            A.box(A.props, F.f, (x, -0.31, h * 0.57 + tall / 2 - 0.35), (w - 0.2, 0.09, 0.5), col)


def curtains_stone(OUT, OPEN, colours, zmin=13.0):
    """Curtains drawn back in the arched windows (hwalls 'win' openings) above zmin."""
    for k, o in enumerate(OPEN):
        pt, kind, w, sill, spring, rad = o
        if kind != "win" or sill < zmin:
            continue
        i = edge_of(OUT, pt)
        F = Face(OUT[i], OUT[(i + 1) % len(OUT)])
        x = F.lx(pt)
        col = colours[k % len(colours)]
        for s in (-1, 1):
            A.box(A.props, F.f, (x + s * (w / 2 - w * 0.14), 0.06, (sill + spring) / 2), (w * 0.26, 0.08, spring - sill - 0.2), col)


def gable_wall_stepped(f, L, z0, rise, reach, n=4, cap=1.0, zb=None):
    """A crow-stepped stone gable on a wall frame f (X along the wall, centred; -Y outward; z absolute in M):
    n steps a side climbing over the roof line, coursed stone on a mortar core, a coping slab on every step."""
    s = (L / 2) / (n + 0.5)

    def roof_z(u):
        t = max(0.0, 1 - u / reach)
        return z0 - 0.5 + rise * (0.55 * t + 0.45 * t * t)
    tops = []
    for i in range(n):
        inner = L / 2 - (i + 1) * s
        tops.append((L / 2 - i * s, inner, roof_z(inner) + cap))
    mid_top = z0 - 0.5 + rise + cap + 0.6
    zb = z0 if zb is None else zb
    pts = [(-L / 2, zb)]
    for outer, inner, t in tops:
        pts += [(-outer, t), (-inner, t)]
    pts += [(-s / 2, mid_top), (s / 2, mid_top)]
    for outer, inner, t in reversed(tops):
        pts += [(inner, t), (outer, t)]
    pts += [(L / 2, zb)]
    clean = [pts[0]]
    for p in pts[1:]:
        if abs(p[0] - clean[-1][0]) > 0.01 or abs(p[1] - clean[-1][1]) > 0.01:
            clean.append(p)
    A.use("Stone_Walls")
    extrude(A.stonework, f, clean, "y", 0.05, 0.95, CORE_C)
    cols = [(-o, -i, t) for o, i, t in tops] + [(-s / 2, s / 2, mid_top)] + [(i, o, t) for o, i, t in reversed(tops)]
    for j, (a, b, t) in enumerate(cols):
        a, b = min(a, b), max(a, b)
        masonry(f, a + 0.02, b - 0.02, zb + 0.06 * (j % 2), t - 0.04, thick=0.55, big=1.8, courses=(1.25, 1.5, 1.75), colours=LIME + LIMED, out_max=0.1)
        A.box(A.stonework, f, ((a + b) / 2, 0.3, t + 0.22), (b - a + 0.5, 1.8, 0.44), TRIM[j % 2], 0.06)
    return mid_top


def half_hip(cx, cy, z, w, d, rise, t0=0.55, colours=None, tile=2.6):
    """A half-hipped (jerkin-head) roof over the eave rectangle w x d (ridge along x): the long slopes run full height,
    each end has a short hip from t0 of the rise up to the ridge, over a gable wall."""
    colours = colours or TERRA
    r = A.roof
    hw, hd = w / 2, d / 2
    run = hd
    cut = (1 - t0) * run

    def lpoint(t):
        return run * t, z + rise * t + 0.6 * max(0.0, 1 - t / 0.14) ** 2

    def lwidth(t):
        return max(0.08, hw - max(0.0, t - t0) * run)
    for side, yaw in ((0, 0.0), (2, PI)):
        m = M @ frame(cx, cy - hd if side == 0 else cy + hd, 0, yaw)
        rows = max(4, round(math.hypot(run, rise) / 2.2))
        _tile_row(r, m, rows, lpoint, lwidth, tile, colours)
        A.box(r, m, (0, 0.1, z - 0.35), (w - 0.5, 0.35, 0.55), TIMBER)
    zh = z + rise * t0

    def hpoint(t):
        return cut * t, zh + rise * (1 - t0) * t + 0.4 * max(0.0, 1 - t / 0.25) ** 2

    def hwidth(t):
        return max(0.08, cut * (1 - t))
    for s in (-1, 1):
        m = M @ frame(cx + s * hw, cy, 0, s * PI / 2)
        _tile_row(r, m, max(3, round(math.hypot(cut, rise * (1 - t0)) / 2.2)), hpoint, hwidth, tile, colours)
        A.box(r, m, (0, 0.1, zh - 0.3), (2 * cut, 0.35, 0.5), TIMBER)
        for q in (-1, 1):
            A.beam(m, (q * (cut - 0.15), 0.15, zh + 0.25), (0, cut, z + rise + 0.05), 0.7, 0.5, TIMBER, (0, -1, 1), r)
    L = w - 2 * cut
    A.box(r, M, (cx, cy, z + rise + 0.1), (L + 0.6, 0.9, 0.6), colours[-1])
    return zh


def half_hip_ends(cx, cy, xw, z_wall, z, rise, d, t0, ends):
    """The gable walls under a half_hip: plaster trapezoids at x = cx +- xw closing the roof space up to the hip."""
    hd = d / 2
    for s in (-1, 1):
        zr = lambda u: z + rise * (1 - u / hd) - 0.55  # noqa: E731
        yh = hd * (1 - t0)
        dw = hd - 0.9
        pts = [(-dw, z_wall), (dw, z_wall), (dw, max(z_wall + 0.2, zr(dw))), (yh, zr(yh)), (-yh, zr(yh)), (-dw, max(z_wall + 0.2, zr(dw)))]
        f = M @ frame(cx + s * xw, cy, 0, -s * PI / 2 + PI)
        g = A.R["Body_Frame"]
        clean = [pts[0]]
        for p in pts[1:]:
            if abs(p[0] - clean[-1][0]) > 0.01 or abs(p[1] - clean[-1][1]) > 0.01:
                clean.append(p)
        extrude(g, f, [(-y, zz) for y, zz in clean], "y", 0.0, 0.8, ends)
        A.beam(f, (-dw, -0.15, z_wall + 0.3), (dw, -0.15, z_wall + 0.3), 0.6, 0.5, OAK, (0, -1, 0), g)
        A.beam(f, (0, -0.2, z_wall + 0.5), (0, -0.2, zr(yh) - 0.4), 0.55, 0.45, OAK, (0, -1, 0), g)
        for q in (-1, 1):
            A.beam(f, (q * dw * 0.8, -0.25, z_wall + 0.6), (q * 0.4, -0.25, zr(yh) - 0.5), 0.45, 0.4, OAK2, (0, -1, 0), g)


def jetty(x0, x1, y_wall, z, n):
    """Oak brackets under a jettied floor on the front."""
    for k in range(n):
        x = x0 + k * (x1 - x0) / (n - 1)
        A.box(A.R["Body_Frame"], M, (x, y_wall - 0.5, z - 0.25), (0.8, 1.0, 0.5), OAK)
        A.beam(M, (x, y_wall - 0.4, z - 3.0), (x, y_wall - 0.95, z - 0.5), 0.6, 0.6, OAK2, (1, 0, 0), A.R["Body_Frame"])


def balcony(x0, x1, y_wall, depth, z, brackets=4, rail_col=None):
    """A timber balcony on carved brackets: plank floor, railing round three sides."""
    b = A.R["Body_Frame"]
    A.box(b, M, ((x0 + x1) / 2, y_wall - depth / 2 - 0.1, z - 0.3), (x1 - x0, depth + 0.2, 0.6), OAK2)
    for k in range(brackets):
        x = x0 + 0.6 + k * (x1 - x0 - 1.2) / (brackets - 1)
        A.beam(M, (x, y_wall - 0.3, z - 3.4), (x, y_wall - depth + 0.4, z - 0.6), 0.55, 0.55, OAK, (1, 0, 0), b)
        A.box(b, M, (x, y_wall - depth / 2, z - 0.85), (0.5, depth - 0.2, 0.5), OAK)
    railing([(x0 + 0.3, y_wall - 0.3), (x0 + 0.3, y_wall - depth + 0.3), (x1 - 0.3, y_wall - depth + 0.3), (x1 - 0.3, y_wall - 0.3)], z, b)


def shed_dormer(x, y, z, w=5.6, depth=5.0, h=4.6, roof_rise=1.4):
    """A shed dormer on a roof slope: plaster cheeks, a wide window, a gently sloped tiled roof (front at y)."""
    b = A.body
    A.box(b, M, (x, y + depth / 2, z + h / 2 - 0.6), (w, depth, h + 1.2), PLASTERS[3])
    for s in (-1, 1):
        A.box(A.R["Body_Frame"], M, (x + s * (w / 2 - 0.2), y - 0.25, z + h / 2 - 0.4), (0.6, 0.6, h + 0.6), OAK)
    A.box(A.R["Body_Frame"], M, (x, y - 0.25, z + h - 0.05), (w, 0.6, 0.5), OAK)
    f = M @ frame(x, y, z)
    A.win(f, 0, h * 0.5, w - 2.4, h - 1.8, None, False, -0.1)
    slope_roof(M @ frame(x, y - 0.9, 0, 0.0), w + 0.8, depth + 1.0, z + h + 0.2, roof_rise, TERRA, 2.2)


# -- trade props ---------------------------------------------------------------------------------------------------------
def hide_rack(x, y, z, yaw=0.0, w=4.4, h=5.4, n=1):
    """A timber stretching frame with a hide laced in it (tanners), on two splayed feet."""
    f = M @ frame(x, y, z, yaw)
    p = A.props
    for s in (-1, 1):
        A.box(p, f, (s * w / 2, 0, h / 2), (0.4, 0.4, h), OAK)
        A.box(p, f, (s * w / 2, 0, 0.15), (0.6, 2.2, 0.3), OAK2)
    for zz in (0.9, h - 0.3):
        A.box(p, f, (0, 0, zz), (w + 0.4, 0.35, 0.35), OAK2)
    for k in range(n):
        dy = (k - (n - 1) / 2) * 0.5
        hz0, hz1 = 1.5, h - 0.9
        outline = [(-w / 2 + 0.6, hz0 + 0.3), (-w * 0.1, hz0), (w / 2 - 0.6, hz0 + 0.4), (w / 2 - 0.45, (hz0 + hz1) / 2), (w / 2 - 0.7, hz1),
                   (0, hz1 + 0.2), (-w / 2 + 0.7, hz1 - 0.1), (-w / 2 + 0.45, (hz0 + hz1) / 2)]
        extrude(p, f, outline, "y", dy - 0.06, dy + 0.06, HIDE[(k + int(abs(x))) % 3])
        for j in range(5):
            zz = hz0 + j * (hz1 - hz0) / 4
            A.box(p, f, (0, dy, zz), (w - 0.5, 0.08, 0.08), ROPE)


def tan_vat(x, y, z, r=1.5, h=2.6, liquid=None):
    """A tanning vat: a broad low cask of bark liquor, a paddle across it."""
    f = M @ frame(x, y, z)
    A.tube(A.props, f, 0, 0, 0, h, r, r * 1.05, OAK2, 12)
    for t in (0.4, h - 0.5):
        A.tube(A.props, f, 0, 0, t, t + 0.3, r * 1.07, r * 1.07, IRON, 12)
    A.tube(A.props, f, 0, 0, h - 0.35, h - 0.25, r - 0.15, r - 0.15, liquid or hexc(CITY_TIMBER_DARK[0]), 12)
    A.beam(f, (-r - 0.3, 0.2, h + 0.1), (r * 0.6, -0.3, h - 0.3), 0.25, 0.25, LIGHTWOOD, (0, 0, 1), A.props)


def hide_draped(x, y, z, yaw=0.0, w=2.6, drop=1.6, colour=None):
    """A hide hung over a rail or cask rim: a folded slab down both sides."""
    f = M @ frame(x, y, z, yaw)
    c = colour or HIDE[0]
    A.box(A.props, f, (0, 0, 0.06), (w, 1.4, 0.12), c)
    for s in (-1, 1):
        A.box(A.props, f, (0, s * 0.72, -drop / 2), (w - 0.3 * (s > 0), 0.12, drop), c)


def pot(x, y, z, r=0.8, h=1.8, colour=None, g=None, m=None):
    """A clay pot: belly, shoulder, neck and lip."""
    g = g or A.props
    f = (m or M) @ frame(x, y, z)
    c = colour or rng.choice(CLAY)
    A.tube(g, f, 0, 0, 0, h * 0.18, r * 0.55, r * 0.9, c, 10)
    A.tube(g, f, 0, 0, h * 0.18, h * 0.62, r * 0.9, r, c, 10)
    A.tube(g, f, 0, 0, h * 0.62, h * 0.86, r, r * 0.5, c, 10)
    A.tube(g, f, 0, 0, h * 0.86, h, r * 0.5, r * 0.62, c, 10)


def pot_stack(x, y, z, n=5, spread=1.6):
    for k in range(n):
        a = 2 * PI * k / n + rng.uniform(-0.3, 0.3)
        rr = spread * (0.4 + 0.6 * (k % 2))
        pot(x + math.cos(a) * rr, y + math.sin(a) * rr, z, rng.uniform(0.55, 0.85), rng.uniform(1.2, 2.2))
    pot(x, y, z, 0.9, 2.4)


def kiln(x, y, z, r=1.8, h=3.6):
    """A small domed potter's kiln of stone with a glowing firing mouth and a short flue."""
    f = M @ frame(x, y, z)
    A.use("Stone_Base")
    A.tube(A.props, f, 0, 0, 0, 0.5, r + 0.4, r + 0.3, LIMED[0], 12)
    A.tube(A.props, f, 0, 0, 0.5, h * 0.55, r, r * 0.95, LIME[1], 12)
    for k in range(4):
        a0, a1 = PI / 2 * k / 4, PI / 2 * (k + 1) / 4
        A.tube(A.props, f, 0, 0, h * 0.55 + r * 0.8 * math.sin(a0), h * 0.55 + r * 0.8 * math.sin(a1), r * 0.95 * math.cos(a0), max(0.5, r * 0.95 * math.cos(a1)),
               LIME[k % 3], 12)
    A.tube(A.props, f, 0, 0, h * 0.55 + r * 0.8, h * 0.55 + r * 0.8 + 1.4, 0.5, 0.42, LIMED[1], 8)
    A.box(A.glow, f, (0, -r + 0.05, 0.95), (1.0, 0.3, 0.9), hexc(CITY_TERRA[4]))
    A.box(A.props, f, (0, -r - 0.05, 1.55), (1.6, 0.4, 0.3), TRIM[0])


def broom(x, y, z, yaw=0.0, lean=0.22, h=5.2):
    """A besom broom stood on its brush, leaning on a wall behind it (local +y)."""
    f = M @ frame(x, y, z, yaw) @ Matrix.Rotation(-lean, 4, "X")
    A.tube(A.props, f, 0, 0, 0.0, 1.6, 0.75, 0.32, rng.choice(STRAW), 8)
    A.tube(A.props, f, 0, 0, 1.2, 1.5, 0.4, 0.4, ROPE, 8)
    A.tube(A.props, f, 0, 0, 1.5, h, 0.13, 0.12, LIGHTWOOD, 6)


def straw_bundle(x, y, z, yaw=0.0, L=3.2, r=0.55):
    f = M @ frame(x, y, z + r, yaw) @ Matrix.Rotation(PI / 2, 4, "Y")
    A.tube(A.props, f, 0, 0, -L / 2, L / 2, r, r * 0.9, rng.choice(STRAW), 8)
    for t in (-L / 4, L / 4):
        A.tube(A.props, f, 0, 0, t - 0.12, t + 0.12, r + 0.04, r + 0.04, ROPE, 8)


def wash_tub(x, y, z, r=1.6):
    f = M @ frame(x, y, z)
    A.tube(A.props, f, 0, 0, 0, 1.6, r * 0.9, r, LIGHTWOOD, 12)
    for t in (0.3, 1.2):
        A.tube(A.props, f, 0, 0, t, t + 0.22, r * 1.02, r * 1.02, IRON, 12)
    A.tube(A.props, f, 0, 0, 1.35, 1.45, r - 0.15, r - 0.15, WATER, 12)
    A.box(A.props, f, (0.4, 0.2, 1.9), (1.3, 0.3, 1.6), LIGHTWOOD, 0.0, Matrix.Rotation(0.35, 3, "X"))
    for k in range(4):
        A.box(A.props, f, (0.4, 0.06 - 0.02 * k, 1.45 + k * 0.32), (1.1, 0.1, 0.1), OAK, 0.0, Matrix.Rotation(0.35, 3, "X"))
    A.props.blob(f @ Vector((-0.5, -0.3, 1.55)), 0.55, LINEN, 0.5)


def washing_line(a, b, z, n=6, sag=0.8, colours=None):
    """A rope between two local points at height z with cloths pegged along it."""
    a, b = Vector(a), Vector(b)
    L = (b - a).length
    yaw = math.atan2(b.y - a.y, b.x - a.x)
    f = M @ frame(a.x, a.y, 0, yaw)
    pts = [(L * k / 8, z - sag * math.sin(PI * k / 8)) for k in range(9)]
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        A.beam(f, (x0, 0, z0), (x1, 0, z1), 0.1, 0.1, ROPE, (0, -1, 0), A.props)
    cols = colours or [LINEN, hexc(CITY_PLASTER[1]), WINE, NAVY, TEAL_SH, LINEN]
    for k in range(n):
        t = (k + 0.7) / (n + 0.4)
        x = L * t
        zz = z - sag * math.sin(PI * t) - 0.1
        wd, ht = rng.uniform(1.0, 1.8), rng.uniform(1.4, 2.6)
        A.box(A.props, f, (x, 0.02 * (k % 3), zz - ht / 2), (wd, 0.1, ht), cols[k % len(cols)])


def lute(f, x, z, s=1.0):
    """A lute hung flat on a wall frame f (-Y out)."""
    extrude(A.props, f, circle(x, z, 1.0 * s, 14), "y", -0.55, -0.1, LIGHTWOOD)
    extrude(A.props, f, circle(x, z + 0.1, 0.25 * s, 8), "y", -0.62, -0.52, OAK)
    A.box(A.props, f, (x, -0.35, z + 1.9 * s), (0.36 * s, 0.25, 1.9 * s), OAK2)
    A.box(A.props, f, (x - 0.1, -0.35, z + 3.0 * s), (0.5 * s, 0.3, 0.6 * s), OAK, 0.0, Matrix.Rotation(0.5, 3, "Y"))
    for k in range(4):
        A.box(A.props, f, (x - 0.12 + k * 0.08, -0.6, z + 1.3 * s), (0.03, 0.03, 2.5 * s), LINEN)
    A.box(A.props, f, (x, -0.6, z - 0.55 * s), (0.6 * s, 0.1, 0.18), OAK)


def drum(x, y, z, r=0.9, h=1.4, colour=None):
    f = M @ frame(x, y, z)
    A.tube(A.props, f, 0, 0, 0, h, r, r, colour or WINE, 12)
    A.tube(A.props, f, 0, 0, h, h + 0.08, r - 0.05, r - 0.05, LINEN, 12)
    for t in (0.05, h - 0.2):
        A.tube(A.props, f, 0, 0, t, t + 0.15, r + 0.05, r + 0.05, GOLD, 12)


def harp(x, y, z, yaw=0.0, h=5.2):
    f = M @ frame(x, y, z, yaw)
    p = A.props
    A.box(p, f, (0, 0, 0.2), (1.6, 1.0, 0.4), OAK2)
    A.beam(f, (-0.5, 0, 0.4), (-0.7, 0, h), 0.45, 0.45, OAK, (0, -1, 0), p)
    A.beam(f, (-0.7, 0, h), (1.4, 0, h - 1.2), 0.45, 0.45, GOLD, (0, -1, 0), p)
    A.beam(f, (0.6, 0, 0.4), (1.4, 0, h - 1.2), 0.5, 0.5, LIGHTWOOD, (0, -1, 0), p)
    for k in range(6):
        x0 = -0.5 + k * 0.32
        A.box(p, f, (x0, 0, (0.6 + h - 0.4 - k * 0.2) / 2), (0.04, 0.04, h - 1.0 - k * 0.2), LINEN)


def music_stand(x, y, z, yaw=0.0):
    f = M @ frame(x, y, z, yaw)
    A.tube(A.props, f, 0, 0, 0, 0.2, 0.8, 0.8, IRON, 8)
    A.box(A.props, f, (0, 0, 2.2), (0.18, 0.18, 4.0), IRON)
    A.box(A.props, f, (0, -0.1, 4.4), (2.0, 0.12, 1.4), OAK, 0.0, Matrix.Rotation(0.3, 3, "X"))
    A.box(A.props, f, (0, -0.2, 4.45), (1.7, 0.06, 1.1), LINEN, 0.0, Matrix.Rotation(0.3, 3, "X"))


def toy_figure(m, x, y, z, s=1.0, coat=None, kind=0):
    """A carved wooden toy: a soldier with a sword, a knight on a horse, or a mage with a crystal staff."""
    p = A.props
    c = coat or rng.choice(CLOTHS)
    if kind == 1:
        A.box(p, m, (x, y, z + 0.5 * s), (0.5 * s, 1.3 * s, 0.6 * s), LIGHTWOOD)
        A.box(p, m, (x, y - 0.6 * s, z + 0.95 * s), (0.35 * s, 0.4 * s, 0.7 * s), LIGHTWOOD)
        for q in (-1, 1):
            A.box(p, m, (x, y + q * 0.45 * s, z + 0.1 * s), (0.4 * s, 0.2 * s, 0.4 * s), OAK)
        A.tube(p, m, x, y, z + 0.8 * s, z + 1.5 * s, 0.22 * s, 0.18 * s, c, 6)
        A.box(p, m, (x, y, z + 1.65 * s), (0.3 * s, 0.3 * s, 0.3 * s), LIGHTWOOD)
        return
    A.tube(p, m, x, y, z, z + 0.2 * s, 0.35 * s, 0.35 * s, OAK, 8)
    A.tube(p, m, x, y, z + 0.2 * s, z + 1.2 * s, 0.26 * s, 0.22 * s, c, 8)
    A.box(p, m, (x, y, z + 1.42 * s), (0.36 * s, 0.36 * s, 0.4 * s), LIGHTWOOD)
    A.box(p, m, (x, y, z + 1.7 * s), (0.42 * s, 0.42 * s, 0.16 * s), c if kind else GOLD)
    if kind == 2:
        A.box(p, m, (x + 0.35 * s, y, z + 0.9 * s), (0.08 * s, 0.08 * s, 1.8 * s), OAK)
        crystal(A.glow, m, x + 0.35 * s, y, z + 1.95 * s, 0.12 * s, 0.3 * s)
    else:
        A.box(p, m, (x + 0.32 * s, y - 0.05, z + 1.0 * s), (0.08 * s, 0.06 * s, 0.9 * s), BLADE)


def rocking_horse(x, y, z, yaw=0.0):
    f = M @ frame(x, y, z, yaw)
    p = A.props
    for s in (-1, 1):
        pts = [(-2.2, 0.6), (-1.1, 0.15), (0, 0.0), (1.1, 0.15), (2.2, 0.6), (2.2, 0.85), (1.1, 0.4), (0, 0.25), (-1.1, 0.4), (-2.2, 0.85)]
        extrude(p, f @ frame(0, s * 0.55, 0), pts, "y", -0.12, 0.12, OAK2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box(p, f, (sx * 0.9, sy * 0.4, 1.2), (0.25, 0.25, 1.4), LIGHTWOOD)
    A.box(p, f, (0, 0, 2.2), (2.6, 0.9, 0.9), LIGHTWOOD)
    A.box(p, f, (1.5, 0, 2.9), (0.6, 0.7, 1.6), LIGHTWOOD, 0.0, Matrix.Rotation(-0.4, 3, "Y"))
    A.box(p, f, (2.0, 0, 3.5), (1.1, 0.55, 0.5), LIGHTWOOD)
    A.box(p, f, (1.3, 0, 3.4), (0.4, 0.95, 1.4), WINE)
    A.box(p, f, (0, 0, 2.72), (1.1, 1.0, 0.16), NAVY)
    A.box(p, f, (-1.5, 0, 2.3), (0.4, 0.3, 1.2), ROPE, 0.0, Matrix.Rotation(0.6, 3, "Y"))


def map_board(f, x, z, w=2.6, h=3.4):
    """A painted map on a board or shutter face (f: wall frame, -Y out): sea, coast, roads and a gold compass star."""
    p = A.props
    A.box(p, f, (x, -0.05, z), (w, 0.1, h), hexc(CITY_PLASTER[1]))
    A.box(p, f, (x - w * 0.22, -0.12, z + h * 0.18), (w * 0.4, 0.06, h * 0.5), TEAL_SH)
    A.box(p, f, (x + w * 0.15, -0.13, z - h * 0.12), (w * 0.45, 0.06, h * 0.3), hexc(CITY_GREEN_ROOF[0]))
    A.box(p, f, (x + w * 0.05, -0.14, z + h * 0.05), (w * 0.08, 0.06, h * 0.75), WINE, 0.0, Matrix.Rotation(0.5, 3, "Y"))
    extrude(p, f, star(x - w * 0.3, z - h * 0.32, 0.35, 0.12, 4), "y", -0.2, -0.12, GOLD)
    A.box(p, f, (x, -0.16, z + h / 2 - 0.1), (w, 0.08, 0.2), OAK)
    A.box(p, f, (x, -0.16, z - h / 2 + 0.1), (w, 0.08, 0.2), OAK)


def globe(x, y, z, r=0.9):
    f = M @ frame(x, y, z)
    A.tube(A.props, f, 0, 0, 0, 0.25, 0.8, 0.8, OAK2, 8)
    A.box(A.props, f, (0, 0, 1.0), (0.2, 0.2, 1.6), OAK)
    A.props.blob(f @ Vector((0, 0, 1.9 + r)), r, TEAL_SH)
    A.props.blob(f @ Vector((0.25, -0.3, 2.1 + r)), r * 0.55, hexc(CITY_GREEN_ROOF[0]), 0.6)
    extrude(A.props, f @ Matrix.Rotation(PI / 2, 4, "X"), circle(0, 1.9 + r, r + 0.18, 16), "z", -0.08, 0.08, GOLD)


def clock_face(f, x, z, r=1.8, y=-0.1):
    """A clock face on a wall frame f (-Y out): stone ring, dial, twelve marks, gold hands (all scaled to r)."""
    s = r / 1.8
    extrude(A.stonework, f, circle(x, z, r + 0.45 * s, 20), "y", y - 0.45, y + 0.4, TRIM[0])
    extrude(A.props, f, circle(x, z, r, 20), "y", y - 0.6, y - 0.4, hexc(CITY_PLASTER[0]))
    for k in range(12):
        t = 2 * PI * k / 12
        L = (0.45 if k % 3 else 0.7) * s
        A.box(A.props, f, (x + math.cos(t) * (r - 0.4 * s), y - 0.66, z + math.sin(t) * (r - 0.4 * s)), (0.14 * s, 0.08, L), NAVY, 0.0,
              Matrix.Rotation(-t + PI / 2, 3, "Y"))
    A.box(A.props, f, (x + 0.35 * s, y - 0.74, z + 0.35 * s), (0.16 * s, 0.08, 1.2 * s), GOLD, 0.0, Matrix.Rotation(-PI / 4, 3, "Y"))
    A.box(A.props, f, (x, y - 0.84, z + 0.6 * s), (0.12 * s, 0.08, 1.4 * s), GOLD)
    extrude(A.props, f, circle(x, z, 0.22 * s, 8), "y", y - 0.95, y - 0.6, GOLD)


def longcase_clock(f, x, z0=FL):
    """A tall case clock against a wall frame (-Y into the room)."""
    b = A.R["Body_Interior"]
    A.box(b, f, (x, -0.9, z0 + 1.0), (2.4, 1.8, 2.0), OAK2)
    A.box(b, f, (x, -0.8, z0 + 4.4), (1.8, 1.5, 4.8), OAK2)
    A.box(b, f, (x, -0.9, z0 + 8.0), (2.4, 1.8, 2.6), OAK)
    A.box(A.props, f, (x, -0.9, z0 + 9.55), (2.0, 1.4, 0.5), GOLD)
    clock_face(f @ frame(0, -1.7, 0), x, z0 + 8.0, 0.85, 0.0)
    A.box(A.props, f, (x, -1.6, z0 + 4.2), (0.12, 0.08, 3.0), GOLD)
    extrude(A.props, f, circle(x, z0 + 2.7, 0.45, 10), "y", -1.68, -1.6, GOLD)


def wall_clock(f, x, z, r=0.8):
    extrude(A.props, f, circle(x, z, r + 0.2, 12), "y", -0.28, 0.0, OAK2)
    clock_face(f @ frame(0, 0.25, 0), x, z, r, -0.1)


def gears(f, x, y, z, n=4):
    for k in range(n):
        r = rng.uniform(0.3, 0.6)
        extrude(A.props, f, star(x + k * 0.9 - n * 0.4, y + rng.uniform(-0.3, 0.3), r, r * 0.75, 6), "z", z + k * 0.03, z + 0.1 + k * 0.03, GOLD if k % 2 else STEEL[0])


def candle(g, m, x, y, z, h=1.1, r=0.14, lit=True):
    A.tube(g, m, x, y, z, z + h, r, r, rng.choice(WAX), 6)
    if lit:
        A.box(A.glow, m, (x, y, z + h + 0.18), (0.12, 0.12, 0.32), GOLD)


def candle_rack(x, y, z, yaw=0.0, w=4.0, h=5.0, rows=3):
    """An outdoor rack of hung candle pairs drying on rods (the candle-dipper's sign of trade)."""
    f = M @ frame(x, y, z, yaw)
    p = A.props
    for s in (-1, 1):
        A.box(p, f, (s * w / 2, 0, h / 2), (0.4, 0.4, h), OAK)
        A.box(p, f, (s * w / 2, 0, 0.15), (0.6, 1.8, 0.3), OAK2)
    for r_ in range(rows):
        zz = h - 0.6 - r_ * 1.6
        A.box(p, f, (0, 0, zz), (w, 0.2, 0.2), OAK2)
        for k in range(int(w / 0.5) - 1):
            cx = -w / 2 + 0.5 + k * 0.5
            A.tube(p, f, cx, 0, zz - 1.2, zz - 0.1, 0.11, 0.09, rng.choice(WAX), 6)


def dip_vat(x, y, z, r=1.2):
    f = M @ frame(x, y, z)
    A.tube(A.props, f, 0, 0, 0, 0.6, r + 0.3, r + 0.3, LIME[1], 10)
    A.tube(A.props, f, 0, 0, 0.6, 2.4, r, r, IRON, 12)
    A.tube(A.props, f, 0, 0, 2.3, 2.45, r - 0.1, r - 0.1, WAX[0], 12)
    A.box(A.glow, f, (0, -r - 0.2, 0.35), (0.9, 0.2, 0.4), hexc(CITY_TERRA[4]))


def candle_wheel(x, y, z_top, r=2.2, n=8):
    """A hanging wheel of candle wicks from a ceiling (dipping rack), its hub at z_top - 2."""
    f = M @ frame(x, y, z_top - 2.0)
    A.box(A.props, f, (0, 0, 1.0), (0.2, 0.2, 2.0), IRON)
    for k in range(n):
        t = 2 * PI * k / n
        A.box(A.props, f, (math.cos(t) * r / 2, math.sin(t) * r / 2, 0), (r, 0.2, 0.2), OAK, 0.0, Matrix.Rotation(t, 3, "Z"))
        for j in (-1, 1):
            cx, cy = math.cos(t) * r + j * 0.2 * math.sin(t), math.sin(t) * r - j * 0.2 * math.cos(t)
            A.tube(A.props, f, cx, cy, -1.4, -0.1, 0.12, 0.1, rng.choice(WAX), 6)


def cart_wheel(m, x, y, z, r=2.4, spokes=10, axis="y", colour=None):
    """A spoked wheel; axis 'y' stands it facing local Y (hung on a wall), 'z' lays it flat."""
    w = m @ frame(x, y, z) @ (Matrix.Rotation(PI / 2, 4, "X") if axis == "y" else Matrix.Rotation(PI / 2, 4, "Y") if axis == "x" else Matrix.Identity(4))
    annulus(A.props, 0, 0, r - 0.4, r, -0.25, 0.25, colour or OAK2, 18, w)
    annulus(A.props, 0, 0, r - 0.02, r + 0.12, -0.18, 0.18, IRON, 18, w)
    A.tube(A.props, w, 0, 0, -0.45, 0.45, 0.45, 0.45, OAK, 10)
    for k in range(spokes):
        t = 2 * PI * k / spokes
        A.box(A.props, w, (math.cos(t) * r / 2, math.sin(t) * r / 2, 0.02 * (k % 2)), (r - 0.8, 0.22, 0.22), LIGHTWOOD, 0.0, Matrix.Rotation(t, 3, "Z"))


def cart(x, y, z, yaw=0.0, L=8.0, W=3.6, wheels=1):
    """A two-wheeled cart; wheels=0 leaves it on trestles with one wheel off (being built)."""
    f = M @ frame(x, y, z, yaw)
    p = A.props
    A.box(p, f, (0, 0, 2.9), (W, L, 0.35), OAK2)
    for s in (-1, 1):
        A.box(p, f, (s * (W / 2 - 0.1), 0, 3.6), (0.3, L, 1.1), LIGHTWOOD)
        A.box(p, f, (s * 0.7, -L / 2 - 2.4, 2.75), (0.3, 5.0, 0.3), OAK)
    A.box(p, f, (0, L / 2 - 0.1, 3.6), (W, 0.3, 1.1), LIGHTWOOD)
    if wheels:
        for s in (-1, 1):
            cart_wheel(f, s * (W / 2 + 0.35), 0.4, 2.4, 2.4, 10, "x")
    else:
        cart_wheel(f, -(W / 2 + 0.35), 0.4, 2.4, 2.4, 10, "x")
        for yy in (-2.5, 2.5):
            A.box(p, f, (W / 2 - 0.6, yy, 1.35), (1.2, 0.8, 2.7), OAK)


def bolts(f, x, L, z0, levels=3, depth=1.4, gap=2.1):
    """Shelves of rolled cloth bolts on a wall frame (-Y into the room)."""
    b = A.R["Body_Interior"]
    for k in range(levels):
        z = z0 + k * gap
        A.box(b, f, (x, -depth / 2, z), (L, depth, 0.25), OAK2)
        xx = x - L / 2 + 0.6
        while xx < x + L / 2 - 0.6:
            r = rng.uniform(0.35, 0.5)
            A.tube(A.props, f @ frame(xx, -depth / 2, z + 0.13 + r) @ Matrix.Rotation(PI / 2, 4, "X"), 0, 0, -depth / 2 + 0.15, depth / 2 - 0.15, r, r,
                   rng.choice(CLOTHS + [LINEN]), 8)
            xx += 2 * r + 0.1
    for s in (-1, 1):
        A.box(b, f, (x + s * (L / 2 + 0.15), -depth / 2, z0 + (levels - 1) * gap / 2 + 0.2), (0.3, depth, (levels - 1) * gap + 1.2), OAK)


def hoop_frame(x, y, z, yaw=0.0, colour=None):
    """An embroidery frame on a stand with a half-worked panel."""
    f = M @ frame(x, y, z, yaw)
    p = A.props
    A.box(p, f, (0, 0, 0.15), (2.4, 1.6, 0.3), OAK2)
    A.box(p, f, (0, 0, 1.7), (0.3, 0.3, 3.0), OAK)
    A.box(p, f, (0, -0.1, 3.3), (2.6, 0.3, 0.3), OAK, 0.0, Matrix.Rotation(0.5, 3, "X"))
    A.box(p, f, (0, -0.1, 3.3), (2.2, 0.12, 2.0), LINEN, 0.0, Matrix.Rotation(-1.07, 3, "X"))
    A.box(p, f, (0.2, -0.22, 3.35), (1.0, 0.06, 0.9), colour or WINE, 0.0, Matrix.Rotation(-1.07, 3, "X"))
    A.box(p, f, (-0.4, -0.23, 3.2), (0.5, 0.06, 0.5), GOLD, 0.0, Matrix.Rotation(-1.07, 3, "X"))


def dress_form(x, y, z, colour=None):
    f = M @ frame(x, y, z)
    p = A.props
    A.tube(p, f, 0, 0, 0, 0.2, 1.0, 1.0, OAK2, 8)
    A.box(p, f, (0, 0, 1.6), (0.2, 0.2, 2.8), OAK)
    A.tube(p, f, 0, 0, 3.0, 4.8, 1.1, 0.8, colour or NAVY, 10)
    A.tube(p, f, 0, 0, 4.8, 5.6, 0.8, 0.5, colour or NAVY, 10)
    A.tube(p, f, 0, 0, 2.6, 3.0, 1.5, 1.1, colour or NAVY, 10)
    A.box(p, f, (0, -0.85, 4.4), (0.3, 0.1, 1.2), GOLD)
    A.tube(p, f, 0, 0, 5.6, 6.0, 0.2, 0.2, OAK, 6)


def loom(x, y, z, yaw=0.0, w=4.6):
    f = M @ frame(x, y, z, yaw)
    g = A.piece("Counter")
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box(g, f, (sx * w / 2, sy * 1.6, 2.6), (0.45, 0.45, 5.2), OAK)
        A.box(g, f, (sx * w / 2, 0, 5.0), (0.4, 3.6, 0.4), OAK2)
    for yy in (-1.6, 1.6):
        A.box(g, f, (0, yy, 2.9), (w, 0.4, 0.4), OAK2)
    A.box(A.props, f, (0, 0, 2.95), (w - 0.8, 3.0, 0.06), NAVY)
    for k in range(5):
        A.box(A.props, f, (-w / 2 + 0.8 + k * (w - 1.6) / 4, 0.4, 3.0), (0.3, 1.8, 0.07), GOLD if k % 2 else WINE)
    A.box(A.props, f, (0, -0.6, 4.4), (w, 0.3, 0.3), LIGHTWOOD)


def crystal_cluster(g, m, x, y, z, n=4, s=1.0):
    """A little cluster of mana crystals (teal glow) on a ledge."""
    for k in range(n):
        a = 2 * PI * k / n + 0.4
        rr = 0.25 * s if k else 0.0
        crystal(g, m, x + math.cos(a) * rr, y + math.sin(a) * rr, z + (0.45 if k == 0 else 0.3) * s, (0.2 if k == 0 else 0.13) * s, (0.9 if k == 0 else 0.6) * s)


def thatch_hood(x, y_wall, z, w=7.4, depth=3.4, rise=1.8):
    """A thatched porch hood over a door: thick straw layers on two curved oak brackets, a rounded rolled lip."""
    b = A.R["Body_Frame"]
    for s in (-1, 1):
        A.beam(M, (x + s * (w / 2 - 0.6), y_wall - 0.3, z - 3.0), (x + s * (w / 2 - 0.6), y_wall - depth + 0.6, z - 0.2), 0.55, 0.55, OAK, (1, 0, 0), b)
        A.box(b, M, (x + s * (w / 2 - 0.6), y_wall - depth / 2, z - 0.15), (0.6, depth - 0.2, 0.5), OAK2)
    for k in range(3):
        d = depth - 0.45 * k
        th = 0.75
        z0 = z + 0.05 + k * 0.55
        rr = rise - 0.35 * k
        pts = [(y_wall - d, z0), (y_wall + 0.05, z0 + rr), (y_wall + 0.05, z0 + rr + th), (y_wall - d - 0.05, z0 + th)]
        verts = [(xx, py, pz) for xx in (x - w / 2 - 0.4 + 0.3 * k, x + w / 2 + 0.4 - 0.3 * k) for py, pz in pts]
        A.add(A.roof, M, verts, BOXF, STRAW[k % 3])
    lf = M @ frame(x, y_wall - depth - 0.05, z + 0.45) @ Matrix.Rotation(PI / 2, 4, "Y")
    A.tube(A.roof, lf, 0, 0, -w / 2 - 0.45, w / 2 + 0.45, 0.5, 0.5, STRAW[2], 10)
    for k in range(5):
        A.box(A.roof, M, (x - w / 2 + 0.4 + k * (w - 0.8) / 4, y_wall - depth + 0.4, z + 0.62), (0.3, 1.2, 0.18), ROPE)


def shutters(f, x, z, w, h, colours, drips=False, y=-0.7, sw=1.9):
    """A pair of open plank shutters beside a window on a wall frame f (-Y out); drips = wax runs down from the top."""
    for k, s_ in enumerate((-1, 1)):
        cx = x + s_ * (w / 2 + sw / 2 + 0.15)
        c = colours[k % len(colours)]
        A.box(A.props, f, (cx, y, z), (sw, 0.3, h), c)
        for dz in (-h * 0.3, h * 0.3):
            A.box(A.props, f, (cx, y - 0.2, z + dz), (sw + 0.1, 0.12, 0.3), IRON)
        if drips:
            for j in range(4):
                L = rng.uniform(0.5, 1.6)
                A.box(A.props, f, (cx - sw * 0.37 + j * sw * 0.24, y - 0.2, z + h / 2 - L / 2), (0.22, 0.1, L), WAX[j % 3])
            A.box(A.props, f, (cx, y - 0.2, z + h / 2 - 0.1), (sw, 0.12, 0.25), WAX[0])


def chimney_back(x, y1, z0, z1, w=3.4, vis=9.0, pots=2):
    """A chimney stack whose back face sits at y1 (inside the back wall line), from z0 up to z1: a plain breast inside the
    house, coursed stone, quoins, a cap and teal pots on the top vis studs that show above the roof."""
    A.use("Stone_Chimney")
    x0, x1, y0 = x - w / 2, x + w / 2, y1 - 2.6
    zm = max(z0, z1 - vis)
    A.box(A.stonework, M, (x, (y0 + y1) / 2, (z0 + zm + 0.4) / 2), (w - 0.2, 2.4, zm + 0.4 - z0), LIME[1])
    A.box(A.stonework, M, (x, (y0 + y1) / 2, (zm + z1) / 2), (w - 0.5, 2.1, z1 - zm), CORE_C)
    o = rect(x0, y0, x1, y1)
    for i in range(4):
        F = Face(o[i], o[(i + 1) % 4])
        masonry(F.f, -F.L / 2, F.L / 2, zm + 0.04 * (i % 2), z1 - 0.04 * (i % 2), thick=0.7, big=2.2, courses=(1.25, 1.5, 1.75), colours=LIME + LIMED, out_max=0.1)
    for i in range(4):
        quoins(o[i], Face(o[i - 1], o[i]).n, Face(o[i], o[(i + 1) % 4]).n, zm, z1, 1.6, 1.0, 0.75)
    extrude(A.stonework, M, offset(o, 0.85), "z", z1, z1 + 0.7, TRIM[0])
    extrude(A.stonework, M, offset(o, 0.5), "z", z1 + 0.7, z1 + 1.1, TRIM[1])
    for k in range(pots):
        cx = x + (k - (pots - 1) / 2) * w * 0.45
        A.tube(A.roof, M, cx, (y0 + y1) / 2, z1 + 1.1, z1 + 2.4, 0.6, 0.5, TEAL[k % 3], 10)
        A.tube(A.roof, M, cx, (y0 + y1) / 2, z1 + 2.4, z1 + 2.7, 0.7, 0.7, TEALD[0], 10)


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
