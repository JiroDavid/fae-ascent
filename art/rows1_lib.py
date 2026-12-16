"""Helpers for rows1.py (density pass job 1: Weavers Row, Spindle Row, Castle Mews Row). Exec'd after craft_lib, craft_props,
craft_build and housesb_lib, so A is the current house and M its plot frame. Local frame: origin at the plot centre on the plot
floor (the ground floor top is local z 0), front door towards local -Y."""
import json

DPLOTS = {p["id"]: p for p in json.load(open(ART + r"\plan\density_plots.json"))["plots"]}
PLOTS.update(DPLOTS)
CURT = [WINE, NAVY, hexc(CITY_TEAL[2]), GOLD, hexc(CITY_TRIM[1])]
SAND = hexc(CITY_PLASTER[1])
DYES = [WINE, NAVY, hexc(CITY_TEAL[2]), GOLD, hexc(CITY_TERRA[3])]
CLAY = tints(*CITY_TERRA)
WAX = hexc(CITY_TRIM[0])


def rhouse(name, pid, seed):
    """Start a house: footing depth, plot size, which sides are party walls (+1 = local +x) and the lane level at the front."""
    zb = house(name, pid, seed)
    p = PLOTS[pid]
    A.W, A.D, A.H = p["w"], p["d"], p["max_height"]
    A.party = set()
    inv = M.inverted()
    for q in p.get("party_walls", []):
        c = PLOTS[q]["centre"]
        A.party.add(1 if (inv @ Vector((c[0], c[1], p["floor"]))).x > 0 else -1)
    front = [g - p["floor"] for c, g in zip(p["corners"], p["ground_corners"]) if (inv @ Vector((c[0], c[1], p["floor"]))).y < 0]
    A.lane = sum(front) / len(front)
    A.R["Stone_Party"] = Roll(name + "_Stone_Party")
    return zb


def margin(s):
    return 1.5 if s in A.party else 2.0


def plan(el=1.2, er=1.2, ef=2.6, eb=1.2):
    """The wall outline OUT (masonry centre-ish line) from the plot, keeping every extent e beyond OUT inside the margins."""
    x0 = -A.W / 2 + margin(-1) + el
    x1 = A.W / 2 - margin(1) - er
    y0 = -A.D / 2 + 2.0 + ef
    y1 = A.D / 2 - 2.0 - eb
    return rect(x0, y0, x1, y1)


def rbase(OUT, zb, floor="flags"):
    base(OUT, zb, 0.0, 1.1, 0.9, floor)


def rcornice(OUT, z, top=0.5):
    A.use("Stone_Walls")
    ring(A.stonework, OUT, 0.75, 1.15, z - 0.45, z, LIMED)
    ring(A.stonework, OUT, -0.3, 1.1, z, z + top, TRIM)


def rlining(OUT, OPEN, z0, z1, wains=True):
    A.use("Stone_Base", "Body_Interior")
    return linings(OUT, OPEN, z0, z1, PLASTER_IN, inset=0.3, wains=wains)


def party_fill(OUT, z_top, zb):
    """The shared party wall: this house's half of the wall between it and its neighbour, out to the plot line.
    Front and back faces are set back by a different amount in odd and even plots so two halves never share a plane."""
    if not A.party:
        return
    keep = A.stonework
    A.stonework = A.R["Stone_Party"]
    for s in A.party:
        xw = OUT[1][0] if s > 0 else OUT[0][0]
        xl = s * (A.W / 2 - 0.05)
        r = 0.7 + 0.4 * (A.plot % 2)
        y0, y1 = OUT[0][1] + r, OUT[2][1] - r
        a, b = sorted((xw - s * 0.4, xl))
        A.box(A.stonework, M, ((a + b) / 2, (y0 + y1) / 2, (zb + z_top) / 2), (b - a, y1 - y0, z_top - zb), CORE_C)
        for yy, yaw in ((y0, 0.0), (y1, PI)):
            f = wf((a + b) / 2, yy, 0, yaw)
            masonry(f, -(b - a) / 2 + 0.1, (b - a) / 2 - 0.1, zb + 0.03 * (A.plot % 3), z_top, thick=0.45, big=2.4, courses=(1.5, 1.75, 2.0),
                    colours=LIME + LIMED, out_max=0.08)
        A.box(A.stonework, M, ((a + b) / 2, (y0 + y1) / 2, z_top + 0.25), (b - a - 0.1, y1 - y0 + 0.9, 0.5), TRIM[A.plot % 2], 0.06)
    A.stonework = keep


def door_step(x, y_face, w, deep=True):
    """A stone step in front of a door: y_face = the OUT line of the front wall (front towards -y)."""
    A.use("Stone_Base")
    zb = A.lane - 0.6
    A.box(A.stonework, M, (x, y_face - 1.4, (-0.5 + zb) / 2), (w + 1.6, 1.0, -0.5 - zb), TRIM[0], 0.06)
    if deep:
        A.box(A.stonework, M, (x, y_face - 2.15, (-0.9 + zb) / 2 - 0.02), (w + 2.6, 0.5, -0.9 - zb), LIMED[0], 0.06)


# -- windows, curtains and closed upper floors ---------------------------------------------------------------------------
def curtains_timber(OUT2, H2, Z2, bays, faces=(0, 1, 2, 3)):
    """Curtains drawn half across every window of a timber storey built by timber_storey (closed floors: lit panes behind)."""
    for i in faces:
        F = Face(OUT2[i], OUT2[(i + 1) % 4], Z2)
        side = i in (1, 3)
        f = F.f @ Matrix.Translation((0.05, -0.05, 0)) if side else F.f
        n = len(bays[i])
        step = F.L / n
        for k, kind in enumerate(bays[i]):
            if kind not in "ws":
                continue
            x = -F.L / 2 + (k + 0.5) * step
            w = min(step - 2.0, 4.4 if kind == "w" else 2.8)
            tall = H2 * (0.46 if kind == "w" else 0.34)
            col = CURT[(A.plot + i + k) % len(CURT)]
            for s in (-1, 1):
                A.box(A.props, f, (x + s * (w / 2 - w * 0.17), -0.29, H2 * 0.57 - 0.1), (w * 0.3, 0.05, tall - 0.3), col)
            A.box(A.props, f, (x, -0.3, H2 * 0.57 + tall / 2 - 0.35), (w - 0.2, 0.06, 0.5), col)


def curtains_stone(OUT, OPEN):
    """Curtains inside the glazed arches of a stone storey (in front of the pane, behind the reveal)."""
    for o in OPEN:
        pt, kind, w, sill, spring, rad = o
        if kind not in ("win", "arch"):
            continue
        F = Face(OUT[edge_of(OUT, pt)], OUT[(edge_of(OUT, pt) + 1) % len(OUT)])
        x = F.lx(pt)
        col = CURT[(A.plot + int(abs(x) * 3)) % len(CURT)]
        for s in (-1, 1):
            A.box(A.props, F.f, (x + s * (w / 2 - w * 0.16), 0.06, (sill + spring) / 2 + 0.2), (w * 0.3, 0.06, spring - sill - 0.2), col)
        A.box(A.props, F.f, (x, 0.06, spring + 0.2), (w - 0.1, 0.06, 0.5), col)


def shutter_pair(f, x, z, w, h, colour):
    """Plank shutters standing open either side of a window (f: wall frame, -y outward), in front of the masonry."""
    for s in (-1, 1):
        cx = x + s * (w / 2 + 1.0)
        A.box(A.R["Body_Frame"], f, (cx, -1.35, z), (1.7, 0.3, h), colour)
        for dz in (-h * 0.3, h * 0.3):
            A.box(A.R["Body_Frame"], f, (cx, -1.55, z + dz), (1.8, 0.14, 0.35), IRON)


# -- roofs ---------------------------------------------------------------------------------------------------------------
def _tile_row(r, m, rows, point, width_at, tile, colours):
    for i in range(rows):
        y0, z0_ = point(i / rows)
        y1, z1_ = point((i + 1) / rows)
        w0, w1 = width_at(i / rows), width_at((i + 1) / rows)
        verts = [(-w0 + 0.2, y0, z0_ - 0.55), (-w1 + 0.2, y1, z1_ - 0.55), (-w1 + 0.2, y1, z1_ - 0.2), (-w0 + 0.2, y0, z0_ - 0.2),
                 (w0 - 0.2, y0, z0_ - 0.55), (w1 - 0.2, y1, z1_ - 0.55), (w1 - 0.2, y1, z1_ - 0.2), (w0 - 0.2, y0, z0_ - 0.2)]
        A.add(r, m, verts, BOXF, TIMBER_DARK)
        t2 = min(1.0, (i + 1.4) / rows)
        y2, z2 = point(t2)
        along = Vector((0, y2 - y0, z2 - z0_))
        length = along.length
        u = along / length
        normal = Vector((1, 0, 0)).cross(u)
        if normal.z < 0:
            normal = -normal
        wb = width_at(t2)
        x = -w0 - (tile * 0.4 if i % 2 else 0)
        while x < w0 - 0.05:
            wide = tile * rng.uniform(0.85, 1.15)
            a, c = max(x, -w0), min(x + wide, w0)
            x += wide
            if c - a < 0.4:
                continue
            a1, c1 = max(a, -wb), min(c, wb)
            if c1 - a1 < 0.15:
                mid = max(-wb, min(wb, (a + c) / 2))
                a1, c1 = mid - 0.07, mid + 0.07
            base_ = Vector((0, y0, z0_))
            pts = [(a + 0.06, 0.0, 0.28), (c - 0.06, 0.0, 0.28), (c1 - 0.06, length, 0.02), (a1 + 0.06, length, 0.02)]
            verts = [base_ + Vector((px, 0, 0)) + u * al + normal * off for px, al, off in pts]
            verts += [base_ + Vector((px, 0, 0)) + u * al + normal * (off - 0.2) for px, al, off in pts]
            A.add(r, m, verts, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], rng.choice(colours))


def rhip(cx, cy, z, w, d, rise, colours=None, tile=2.6, skip=()):
    """A hipped roof over the eave rectangle w x d centred on (cx, cy), eaves at z. skip: sides (0 front, 1 +x, 2 back, 3 -x)
    left open for a gablet."""
    colours = colours or TERRA
    r = A.roof
    hw, hd = w / 2, d / 2
    run = min(hw, hd)
    for side in range(4):
        if side in skip:
            continue
        ex, ey = [(cx, cy - hd), (cx + hw, cy), (cx, cy + hd), (cx - hw, cy)][side]
        half_e = hw if side % 2 == 0 else hd
        half_r = max(0.0, half_e - run)
        m = M @ frame(ex, ey, 0, side * PI / 2)
        rows = max(4, round(math.hypot(run, rise) / 2.2))

        def point(t, run=run):
            return run * t, z + rise * t + 0.6 * max(0.0, 1 - t / 0.14) ** 2

        def width_at(t, he=half_e, hr=half_r):
            return max(0.08, he - (he - hr) * t)
        _tile_row(r, m, rows, point, width_at, tile, colours)
        ye, ze = point(0)
        A.box(r, m, (0, ye + 0.1 + 0.03 * side, ze - 0.35), (2 * half_e - 0.5, 0.35, 0.55), TIMBER)
        if side % 2 == 0:
            for s in (-1, 1):
                A.beam(m, (s * (half_e - 0.15), 0.15, z + 0.25), (s * max(half_r, 0.01), run, z + rise + 0.05), 0.75, 0.5, TIMBER, (0, -1, 1), r)
    if abs(hw - hd) > 0.2:
        f = M @ frame(cx, cy, 0, 0 if hw > hd else PI / 2)
        A.box(r, f, (0, 0, z + rise + 0.1), (2 * abs(hw - hd) + 0.6, 0.9, 0.6), colours[-1])
    return z + rise


def gable_end(cx, cy, z, d, rise, over, colour, x_face, s, clip=None):
    """The infill of a gable end under A.roofing's profile (ridge along x), at x = x_face facing s (+1 / -1), up to clip."""
    reach = d / 2 + over

    def point(t, q):
        return cy + q * reach * (1 - t), z - 0.5 + rise * (0.55 * t + 0.45 * t * t) + 0.8 * max(0.0, 1 - t / 0.16) ** 2
    rows = 12
    pts = [(cy - d / 2, z)]
    for i in range(rows + 1):
        y, pz = point(i / rows, -1)
        if y - cy >= -d / 2:
            pts.append((y, max(z, pz - 0.5)))
    pts += [(2 * cy - y, pz) for y, pz in reversed(pts)]
    if clip is not None:
        pts = [(y, min(pz, clip)) for y, pz in pts]
    clean = [pts[0]]
    for p in pts[1:]:
        if abs(p[0] - clean[-1][0]) > 0.01 or abs(p[1] - clean[-1][1]) > 0.01:
            clean.append(p)
    if abs(clean[-1][0] - clean[0][0]) < 0.01 and abs(clean[-1][1] - clean[0][1]) < 0.01:
        clean.pop()
    n = len(clean)
    verts = [(x_face - s * 0.6, y, pz) for y, pz in clean] + [(x_face, y, pz) for y, pz in clean]
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    if s < 0:
        faces = [tuple(reversed(fc)) for fc in faces]
    A.add(A.R["Body_Frame"], M, verts, faces, colour)


def roof_z(cy, z, d, rise, over, y):
    """Height of the underside of A.roofing's tiles (ridge along x) at local y."""
    reach = d / 2 + over
    t = max(0.0, min(1.0, 1 - abs(y - cy) / reach))
    return z - 0.5 + rise * (0.55 * t + 0.45 * t * t)


def crow_gable(x_face, s, cy, z, d, rise, over, steps=5, colours=None, m=None):
    """A crow-stepped stone gable at x = x_face (outer face towards s), standing proud of a ridge-along-x roof built by
    A.roofing(m, ..., cy, z, ., d, rise, ., over). m: the roof's frame (default the plot frame)."""
    m = m or M
    colours = colours or LIME
    A.use("Stone_Walls")
    half = d / 2 + 0.6
    sw = half / (steps + 0.6)
    g = A.stonework
    prev = z
    for i in range(steps + 1):
        hw = half - i * sw
        top = roof_z(cy, z, d, rise, over, cy + hw - sw) + 1.4 if i < steps else z + rise + 0.6
        A.box(g, m, (x_face - s * 0.55, cy, (prev + top) / 2), (1.5, 2 * hw, top - prev), colours[i % len(colours)], 0.0)
        if i < steps:
            for q in (-1, 1):
                A.box(g, m, (x_face - s * 0.55, cy + q * (hw - sw / 2), top + 0.2 + 0.02 * i), (1.9, sw + 0.3, 0.4), TRIM[i % 2], 0.05)
        prev = top
    A.box(g, m, (x_face - s * 0.55, cy, prev + 0.2), (2.0, 2 * (half - steps * sw) + 0.6, 0.4), TRIM[0], 0.05)
    A.props.blob(m @ Vector((x_face - s * 0.55, cy, prev + 0.85)), 0.45, GOLD)
    return prev + 1.3


def half_hip(cx, cy, z, w, d, rise, clip=0.55, colours=None, tile=2.6, end_colour=None, walls=None):
    """A half-hipped (jerkinhead) roof, ridge along x: eave rectangle w x d centred on (cx, cy), eaves at z. The gable ends
    rise to clip (fraction of the rise), the top of each end is hipped back. End infills are plaster."""
    colours = colours or TERRA
    r = A.roof
    hw, hd = w / 2, d / 2
    zc = z + rise * clip
    top = z + rise
    jr = 0.9 * (top - zc)
    for side in (0, 2):
        ex, ey = (cx, cy - hd) if side == 0 else (cx, cy + hd)
        m = M @ frame(ex, ey, 0, side * PI / 2)
        rows = max(4, round(math.hypot(hd, rise) / 2.2))

        def point(t):
            return hd * t, z + rise * t + 0.6 * max(0.0, 1 - t / 0.14) ** 2

        def width_at(t):
            return hw if t <= clip else hw - jr * (t - clip) / (1 - clip)
        _tile_row(r, m, rows, point, width_at, tile, colours)
        A.box(r, m, (0, 0.1 + 0.03 * side, z + 0.6 - 0.35), (w - 0.5, 0.35, 0.55), TIMBER)
    for s in (-1, 1):
        m = M @ frame(cx + s * hw, cy, 0, s * PI / 2)
        hdc = hd * (1 - clip)
        rows = max(3, round(math.hypot(jr, top - zc) / 2.0))

        def point(t):
            return jr * t, zc + (top - zc) * t

        def width_at(t, hdc=hdc):
            return max(0.08, hdc * (1 - t))
        _tile_row(r, m, rows, point, width_at, tile, colours)
        A.box(r, m, (0, 0.15, zc - 0.3), (2 * hdc + 0.6, 0.4, 0.5), TIMBER)
        # the clipped gable end below, plastered, with a little timber
        xf = walls[0 if s < 0 else 1] if walls else cx + s * (hw - 1.2)
        ya, yb = (walls[2], walls[3]) if walls else (cy - hd + 1.2, cy + hd - 1.2)
        pts = [(ya, z - 0.4), (yb, z - 0.4), (cy + hdc, zc - 0.55), (cy - hdc, zc - 0.55)]
        verts = [(xf - s * 0.6, y, pz) for y, pz in pts] + [(xf, y, pz) for y, pz in pts]
        A.add(A.R["Body_Frame"], M, verts, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)],
              end_colour or PLASTERS[1])
        ef = wf(xf + s * 0.05, cy, 0, s * PI / 2)
        A.beam(ef, (-(hd - 1.4), -0.35, z - 0.2), (0, -0.35, zc - 0.7), 0.5, 0.4, OAK2, (0, -1, 0))
        A.beam(ef, ((hd - 1.4), -0.4, z - 0.2), (0, -0.4, zc - 0.7), 0.5, 0.4, OAK2, (0, -1, 0))
    A.box(r, M, (cx, cy, top + 0.1), (w - 2 * jr + 0.6, 0.9, 0.6), colours[-1])
    return top


def bracket_lantern(f, x, z):
    """A small iron lantern on a short bracket (f: wall frame, local -y outward), reaching 2.6 out of the wall line."""
    A.box(A.props, f, (x, -1.25, z + 0.4), (0.7, 0.4, 2.0), IRON)
    A.beam(f, (x, -1.3, z + 1.2), (x, -2.05, z + 1.2), 0.25, 0.25, IRON, (1, 0, 0), A.props)
    lantern(f, x, -2.0, z + 1.0, 0.6)


def turret(cx, cy, r, z0, z1, cone_h, colours=None, slits=(0.0,), corbel=2.4, wall=None, ring_col=None):
    """A small corner turret: corbelled from z0 (or from the ground when corbel is 0), coursed round walls, slit windows
    facing the angles in slits, a ring of trim, a teal cone and a gold finial."""
    A.use("Stone_Walls")
    if corbel:
        for k in range(4):
            A.tube(A.stonework, M, cx, cy, z0 - corbel + k * corbel / 4, z0 - corbel + (k + 1) * corbel / 4,
                   r * (0.35 + 0.16 * k), r * (0.35 + 0.16 * (k + 1)), (wall or LIME)[k % 2] if k % 2 else TRIM[k // 2 % 2], 14)
    A.tube(A.stonework, M, cx, cy, z0, z1, r - 0.5, r - 0.5, CORE_C, 16)
    n = 12
    chord = 2 * (r + 0.4) * math.tan(PI / n) * 1.02
    z, row = z0, 0
    while z < z1 - 0.2:
        h = min(rng.choice((1.25, 1.5, 1.75)), z1 - z)
        if z1 - z - h < 0.8:
            h = z1 - z
        for i in range(n):
            t = (i + 0.5 * (row % 2)) * 2 * PI / n
            if any(abs(math.atan2(math.sin(t - a), math.cos(t - a))) * r < 1.2 and z0 + 1.4 < z + h and z < z1 - 1.0 for a in slits):
                continue
            o = rng.uniform(0.0, 0.15)
            A.box(A.stonework, M @ frame(cx, cy, 0, t), (r - 0.3 + o / 2, 0, z + h / 2), (0.9 + o, chord, h - 0.12 - 0.1 * (i % 2)),
                  rng.choice(wall or LIME), 0.08)
        z += h
        row += 1
    for a in slits:
        tf = M @ frame(cx, cy, 0, a)
        A.box(A.glow, tf, (r - 0.45, 0, (z0 + 1.6 + z1 - 1.2) / 2), (0.3, 1.3, z1 - 1.2 - z0 - 1.6), MANA if a == slits[0] else GLOW)
        A.box(A.stonework, tf, (r + 0.05, 0, z1 - 1.0), (1.0, 2.6, 0.5), TRIM[0], 0.06)
        A.box(A.stonework, tf, (r + 0.05, 0, z0 + 1.4), (1.1, 2.4, 0.45), TRIM[1], 0.06)
    A.tube(A.stonework, M, cx, cy, z1, z1 + 0.5, r + 0.2, r + 0.3, ring_col or TRIM[0], 16)
    A.cone(M, cx, cy, z1 + 0.45, r + 0.7, cone_h, colours or TEAL, max(5, round(cone_h / 1.4)), 18, False)
    return z1 + 0.45 + cone_h + 3.35


def shed_dormer(x, y, z, w, d, rise, face=0.0, colours=None):
    """A flat-roofed (shed) dormer: plastered cheeks, an oak-framed lit window, a low single-pitch tiled roof."""
    f = wf(x, y, z, face)
    A.box(A.R["Body_Frame"], f, (0, d / 2, 1.9), (w, d, 3.8), PLASTERS[1])
    for s in (-1, 1):
        A.box(A.R["Body_Frame"], f, (s * (w / 2 - 0.25), -0.15, 1.9), (0.6, 0.5, 3.9), OAK)
    A.win(f, 0, 2.0, w - 2.4, 2.4, None, False, -0.1)
    slope_roof(f @ frame(0, -0.9, 0) @ Matrix.Rotation(0, 4, "Z"), w + 0.8, d + 0.9, 3.6, rise, colours or TERRA, 2.2)


def louvre(x, y, z, w=4.6, d=3.2, h=2.6):
    """A smoke louvre on a ridge: a slatted timber box under its own little tiled gable."""
    f = wf(x, y, z)
    p = A.props
    A.box(A.R["Body_Frame"], f, (0, 0, h / 2), (w - 0.8, d - 0.8, h), TIMBER_DARK)
    for s in (-1, 1):
        for k in range(4):
            A.box(p, f, (0, s * (d / 2 - 0.25), 0.5 + k * (h - 0.8) / 3), (w - 0.6, 0.3, 0.35), OAK2, 0.0, Matrix.Rotation(s * 0.5, 3, "X"))
        for q in (-1, 1):
            A.box(A.R["Body_Frame"], f, (q * (w / 2 - 0.3), s * (d / 2 - 0.3), h / 2), (0.5, 0.5, h + 0.1), OAK)
    A.gable(f, 0, 0, h, w, d, 1.8, TERRA, 0.6, 0.4, TIMBER, 1.8, False)


# -- signs and sword x magic touches -------------------------------------------------------------------------------------
def trade_sign(m, x, y, z, kind, hang=False):
    """A shop board flat on a wall (m: wall frame, local -y outward, y = the face the board sits on) or, with hang, hung
    on two iron rods and chains below a jetty beam at height z + 2. The trade emblem stands out of its face."""
    p = A.props
    f = m @ frame(x, y, z)
    if hang:
        for s in (-1, 1):
            A.box(p, f, (s * 1.5, 0.0, 2.1), (0.25, 0.25, 0.25), IRON)
            A.box(p, f, (s * 1.5, 0.0, 1.55), (0.1, 0.1, 1.0), IRON)
        yb = 0.0
    else:
        for s in (-1, 1):
            A.box(p, f, (s * 1.5, 0.15, 1.3), (0.3, 0.6, 0.3), IRON)
        yb = -0.2
    A.box(p, f, (0, yb, 0), (3.8, 0.35, 2.4), OAK2, 0.1)
    A.box(p, f, (0, yb - 0.05, 1.1), (4.1, 0.45, 0.25), GOLD)
    A.box(p, f, (0, yb - 0.05, -1.1), (4.1, 0.45, 0.25), GOLD)
    for s in ((-1, 1) if hang else (-1,)):
        g = f @ frame(0, yb + s * 0.24, 0) @ Matrix.Rotation(-PI / 2 if s < 0 else PI / 2, 4, "Z")
        if kind == "boot":
            A.box(p, g, (0, 0.25, 0.3), (0.12, 0.9, 1.6), LEATHER[0])
            A.box(p, g, (0, -0.25, -0.6), (0.12, 1.9, 0.6), LEATHER[0])
            A.box(p, g, (0, 0.25, 1.15), (0.12, 1.1, 0.25), GOLD)
        elif kind == "hoop":
            annulus(p, 0, 0, 0.8, 1.05, -0.06, 0.06, IRON, 14, g @ Matrix.Rotation(PI / 2, 4, "Y"))
            annulus(p, 0, 0, 0.45, 0.6, -0.08, 0.08, GOLD, 12, g @ Matrix.Rotation(PI / 2, 4, "Y"))
        elif kind == "candle":
            for k in (-1, 0, 1):
                A.box(p, g, (0, k * 0.7, -0.35 + 0.25 * (k == 0)), (0.12, 0.45, 1.3 + 0.5 * (k == 0)), WAX)
                A.box(A.glow, g, (0.02, k * 0.7, 0.55 + 0.5 * (k == 0)), (0.12, 0.25, 0.4), GOLD)
        elif kind == "arrows":
            for k in (-1, 0, 1):
                A.box(p, g, (0, k * 0.25, 0), (0.1, 0.14, 2.4), LIGHTWOOD, 0.0, Matrix.Rotation(k * 0.35, 3, "X"))
            A.box(p, g, (0, 0, 0), (0.12, 0.9, 0.25), LEATHER[1])
            A.box(p, g, (0, 0, 1.25), (0.12, 0.35, 0.4), BLADE)
        elif kind == "rope":
            annulus(p, 0, 0, 0.45, 1.0, -0.08, 0.08, ROPE, 14, g @ Matrix.Rotation(PI / 2, 4, "Y"))
            A.box(p, g, (0, 0.3, -0.9), (0.12, 0.25, 0.9), ROPE)
        elif kind == "quill":
            A.box(p, g, (0, 0, 0), (0.1, 0.4, 2.2), LINEN, 0.0, Matrix.Rotation(0.5, 3, "X"))
            A.box(p, g, (0, 0.5, -0.9), (0.12, 0.9, 0.7), NAVY)
        elif kind == "pot":
            A.box(p, g, (0, 0, -0.1), (0.12, 1.6, 1.4), CLAY[0])
            A.box(p, g, (0, 0, -0.9), (0.12, 1.0, 0.3), CLAY[0])
            A.box(p, g, (0, 0, 0.8), (0.14, 1.0, 0.35), CLAY[3])
        elif kind == "press":
            A.box(p, g, (0, 0, 0), (0.12, 1.8, 1.4), LINEN)
            for k in range(3):
                A.box(p, g, (0.02, 0, 0.35 - k * 0.35), (0.12, 1.3, 0.12), NAVY)
        elif kind == "vat":
            A.box(p, g, (0, 0, -0.3), (0.12, 1.8, 1.2), OAK)
            for k, c in enumerate(DYES[:3]):
                A.box(p, g, (0.02, -0.6 + k * 0.6, 0.4), (0.12, 0.5, 0.3), c)
        elif kind == "cloth":
            for k, c in enumerate(DYES[:4]):
                A.box(p, g, (0, -1.05 + k * 0.7, -0.1), (0.12, 0.6, 1.6), c)
            A.box(p, g, (0.03, 0, 0.8), (0.14, 2.9, 0.25), LIGHTWOOD)
        elif kind == "pans":
            for k in (-1, 0, 1):
                annulus(p, 0.2, k * 1.0, 0.0001, 0.42, -0.06, 0.06, IRON if k else GOLD, 10, g @ Matrix.Rotation(PI / 2, 4, "Y"))
                A.box(p, g, (0, k * 1.0, 0.55), (0.12, 0.14, 0.7), IRON)
        elif kind == "ham":
            A.props.blob(g @ Vector((0, 0, -0.2)), 0.75, CLAY[3], 0.9)
            A.box(p, g, (0, 0, 0.75), (0.12, 0.25, 0.6), LINEN)
        else:
            for t in (-1, 1):
                A.box(p, g, (0, 0, 0.1), (0.1, 0.22, 2.2), BLADE, 0.0, Matrix.Rotation(t * 0.7, 3, "X"))
            A.box(p, g, (0, 0, 0.0), (0.12, 0.5, 0.5), GOLD)


def sword_plaque(f, x, z, colour=None):
    """Crossed swords on a small stone shield-plaque over a door (f: wall frame, -y outward)."""
    A.box(A.stonework, f, (x, -1.45, z), (2.6, 0.4, 2.4), TRIM[0], 0.06)
    shield(f, x, -1.65, z + 0.2, 1.8, colour or NAVY, "heater", -1)
    for side in (-1, 1):
        sword(f @ frame(x, -2.25 - 0.12 * side, z + 1.7) @ Matrix.Rotation(side * 0.62, 4, "Y"), 0, 0, 0, 2.4, LEATHER[0])


def crystal_sconce(f, x, z):
    """A wall bracket holding a glowing mana crystal (f: wall frame, -y outward)."""
    A.box(A.props, f, (x, -1.3, z), (0.7, 0.5, 1.4), IRON)
    A.box(A.props, f, (x, -1.75, z - 0.5), (0.9, 0.9, 0.25), IRON)
    crystal(A.glow, f, x, -1.8, z + 0.25, 0.35, 0.75, MANA)


# -- furniture kits ------------------------------------------------------------------------------------------------------
def fireside(hf, x, fl, top, cx, cy, yaw, colours=(WINE, NAVY), rug_col=NAVY, gap=4.6):
    """A hearth on a wall (hf: wall frame) and a sitting corner in front of it at (cx, cy): two armchairs facing the fire."""
    hearth(hf, x, fl, 7.0, 7.0, top)
    c, s = math.cos(yaw), math.sin(yaw)
    rug(cx, cy, 6.0 if abs(c) > 0.5 else 8.0, 8.0 if abs(c) > 0.5 else 6.0, rug_col, z=fl)
    for k, q in enumerate((-1, 1)):
        armchair(cx + q * gap / 2 * c, cy + q * gap / 2 * s, fl, yaw + PI, colours[k])
    npc(cx - 1.6 * s, cy + 1.6 * c, fl)


def dining(x, y, w, d, fl, n_each=2, yaw=0.0, cloth=None):
    g, f = table(x, y, fl, w, d, yaw, 3.2, cloth or LINEN)
    for k in range(n_each):
        px = -w / 2 + (k + 0.5) * w / n_each
        for s in (-1, 1):
            p = f @ Vector((px, s * (d / 2 + 1.0), 0))
            q = M.inverted() @ p
            chair(q.x, q.y, fl, yaw + (0.0 if s > 0 else PI))
    for k in range(3):
        A.tube(A.props, f, -w / 3 + k * w / 3, 0.3 * (k % 2), 3.2, 3.4, 0.6, 0.6, TRIM[k % 2], 10)
    return f


def bedroom(x, y, fl, yaw, cover, wardrobe_at=None, chest_at=None):
    bed(x, y, fl, yaw, cover=cover)
    if wardrobe_at:
        wardrobe(wardrobe_at[0], wardrobe_at[1], fl, wardrobe_at[2])
    if chest_at:
        chest(chest_at[0], chest_at[1], fl, chest_at[2])


def loom(x, y, z, yaw=0.0, w=6.0):
    """A floor loom: a timber frame, warp threads, a breast beam and the bench in front."""
    f = wf(x, y, z, yaw)
    g = A.piece("Counter")
    for s in (-1, 1):
        A.box(g, f, (s * w / 2, 0, 3.2), (0.5, 0.5, 6.4), OAK)
        A.box(g, f, (s * w / 2, 2.4, 2.6), (0.5, 0.5, 5.2), OAK)
        A.box(g, f, (s * w / 2, 1.2, 0.5), (0.45, 3.0, 0.45), OAK2)
    A.box(g, f, (0, 0, 6.2), (w + 0.6, 0.5, 0.5), OAK2)
    A.box(g, f, (0, 0, 3.0), (w + 0.4, 0.6, 0.45), LIGHTWOOD)
    A.box(g, f, (0, 2.4, 5.0), (w + 0.4, 0.6, 0.6), LIGHTWOOD)
    col = DYES[A.plot % len(DYES)]
    A.box(A.props, f, (0, 1.2, 4.0), (w - 0.8, 2.4, 0.06), col, 0.0, Matrix.Rotation(-0.42, 3, "X"))
    A.box(A.props, f, (0, 0.1, 3.4), (w - 0.8, 0.2, 0.7), col)
    for k in range(5):
        A.box(A.props, f, (-w / 2 + 0.8 + k * (w - 1.6) / 4, 1.2, 5.6), (0.12, 0.12, 1.2), LINEN)
    bench_seat(x - 2.2 * math.sin(yaw), y - 2.2 * math.cos(yaw), w - 1.6, z, yaw, back=False)


def vat(x, y, z, r=1.8, h=2.6, colour=None, g=None):
    """A dye vat: oak staves bound in iron, a dyed liquid surface."""
    g = g or A.props
    A.tube(g, M, x, y, z, z + h, r, r * 1.04, OAK2, 14)
    for k in (0.25, 0.75):
        A.tube(A.props, M, x, y, z + h * k - 0.15, z + h * k + 0.15, r * 1.07, r * 1.08, IRON, 14)
    A.tube(A.props, M, x, y, z + h - 0.06, z + h + 0.02, r * 0.96, r * 0.96, colour or DYES[0], 14)


def pots_row(f, x0, x1, z, y=-0.6):
    """Clay pots along a sill or shelf (f: wall frame)."""
    x = x0
    while x < x1 - 0.6:
        r = rng.uniform(0.32, 0.55)
        h = rng.uniform(0.7, 1.3)
        A.tube(A.props, f, x + r, y, z, z + h, r, r * rng.uniform(0.6, 0.9), rng.choice(CLAY + [TEAL[2], LIMED[0]]), 8)
        x += 2 * r + rng.uniform(0.15, 0.35)


def boots(f, x, y, z, n=4):
    for k in range(n):
        A.box(A.props, f, (x + k * 0.9, y, z + 0.6), (0.5, 0.5, 1.2), LEATHER[k % 3])
        A.box(A.props, f, (x + k * 0.9, y - 0.35, z + 0.18), (0.5, 0.9, 0.36), LEATHER[k % 3])


def rope_coil(m, x, y, z, r=0.9):
    annulus(A.props, x, y, r * 0.45, r, z, z + 0.5, ROPE, 12, m)
    annulus(A.props, x, y, r * 0.45, r * 0.85, z + 0.5, z + 0.9, ROPE, 12, m)


def wall_pegs(f, x0, x1, z, every=2.2, coils=True):
    """A rail of wall pegs (f: wall frame, -y outward) with rope coils hung on them."""
    A.box(A.R["Body_Frame"], f, ((x0 + x1) / 2, -1.25, z), (x1 - x0, 0.4, 0.5), OAK)
    k = 0
    x = x0 + every / 2
    while x < x1:
        A.box(A.props, f, (x, -1.7, z + 0.1), (0.25, 0.8, 0.25), OAK2)
        if coils:
            ring_f = f @ frame(x, -1.75, z - 0.75) @ Matrix.Rotation(PI / 2, 4, "X")
            annulus(A.props, 0, 0, 0.45, 0.95, -0.2, 0.2, ROPE if k % 2 else LIGHTWOOD, 12, ring_f)
        x += every
        k += 1


def candle_rack(f, x, z, n=6):
    for k in range(n):
        A.box(A.props, f, (x - n * 0.25 + k * 0.5, -0.5, z + 0.5 + 0.1 * (k % 3)), (0.25, 0.25, 1.0 + 0.2 * (k % 3)), WAX)


def broadsheets(f, x0, x1, z0, z1):
    """Printed sheets pinned on a wall (f: wall frame, -y outward), on a timber board."""
    A.box(A.R["Body_Frame"], f, ((x0 + x1) / 2, -1.25, (z0 + z1) / 2), (x1 - x0 + 0.6, 0.3, z1 - z0 + 0.6), OAK)
    x = x0 + 0.2
    row = 0
    while x < x1 - 1.0:
        w = rng.uniform(1.2, 1.8)
        h = rng.uniform(1.6, 2.2)
        zz = rng.uniform(z0 + h / 2 + 0.1, z1 - h / 2 - 0.1)
        A.box(A.props, f, (x + w / 2, -1.45 - 0.03 * (row % 3), zz), (w, 0.06, h), LINEN if row % 3 else SAND, 0.0, Matrix.Rotation(rng.uniform(-0.08, 0.08), 3, "Y"))
        A.box(A.props, f, (x + w / 2, -1.52 - 0.03 * (row % 3), zz + h / 2 - 0.3), (w * 0.7, 0.04, 0.25), NAVY)
        A.box(A.props, f, (x + w / 2, -1.53 - 0.03 * (row % 3), zz), (w * 0.6, 0.04, 0.12), IRON)
        x += w + rng.uniform(0.15, 0.4)
        row += 1


def fit_box():
    """Local bounds of everything except the party-wall halves (which run to the plot line by design)."""
    inv = M.inverted()
    lo, hi = [1e9] * 3, [-1e9] * 3
    for n, g in A.groups():
        if "_Stone_Party" in n:
            continue
        for v in g.bm.verts:
            p = inv @ v.co
            for i in range(3):
                lo[i], hi[i] = min(lo[i], p[i]), max(hi[i], p[i])
    return lo, hi


def report_fit():
    lo, hi = fit_box()
    xl, xr = -A.W / 2 + margin(-1), A.W / 2 - margin(1)
    yl, yr = -A.D / 2 + 2.0, A.D / 2 - 2.0
    ok = lo[0] >= xl - 0.01 and hi[0] <= xr + 0.01 and lo[1] >= yl - 0.01 and hi[1] <= yr + 0.01 and hi[2] <= A.H + 0.01
    print(f"FIT {A.name} #{A.plot} {'PASS' if ok else 'FAIL'} x {lo[0]:.2f}..{hi[0]:.2f} (limit {xl:.2f}..{xr:.2f}) "
          f"y {lo[1]:.2f}..{hi[1]:.2f} (limit {yl:.2f}..{yr:.2f}) z {lo[2]:.2f}..{hi[2]:.2f} (top limit {A.H}) party {sorted(A.party)}")
    if not ok:
        inv = M.inverted()
        for n, g in A.groups():
            if "_Stone_Party" in n or not g.bm.verts:
                continue
            ps = [inv @ v.co for v in g.bm.verts]
            a = [min(p[i] for p in ps) for i in range(3)]
            b = [max(p[i] for p in ps) for i in range(3)]
            if a[0] < xl - 0.01 or b[0] > xr + 0.01 or a[1] < yl - 0.01 or b[1] > yr + 0.01 or b[2] > A.H + 0.01:
                t = max(ps, key=lambda q: q.z)
                u = min(ps, key=lambda q: q.y)
                v = max(ps, key=lambda q: q.y)
                print(f"   OUTSIDE {n}: x {a[0]:.2f}..{b[0]:.2f} y {a[1]:.2f}..{b[1]:.2f} top {b[2]:.2f} at {t.x:.1f} {t.y:.1f}"
                      f" | ymin at {u.x:.1f} {u.z:.1f} | ymax at {v.x:.1f} {v.z:.1f}")
    return ok


# -- small builders shared by the houses ---------------------------------------------------------------------------------
def O(OUT, e, t, kind, w, sill, top, rad=1.6):
    """An opening on edge e of a rect OUT (0 front, 1 +x, 2 back, 3 -x) at t along it; top = the top of the opening."""
    x0, y0, x1, y1 = OUT[0][0], OUT[0][1], OUT[2][0], OUT[2][1]
    pt = [(t, y0), (x1, t), (t, y1), (x0, t)][e]
    return (pt, kind, w, sill, top - w / 2, rad)


def inner(OUT):
    return OUT[0][0] + 0.85, OUT[0][1] + 0.85, OUT[2][0] - 0.85, OUT[2][1] - 0.85


def front_door(OUT, x, w=5.0, h=7.8, deep=True):
    y0 = OUT[0][1]
    threshold(x, y0, w, 0.0)
    door_open(x, y0 + 0.85, w - 0.2, h, 0.0)
    door_step(x, y0, w, deep)


def closed_door(f, x, z0, z1, w):
    """A shut plank door filling an opening (f: wall frame, -y outward): planks, iron straps, a ring."""
    b = A.R["Body_Frame"]
    A.box(b, f, (x, -0.1, (z0 + z1) / 2), (w + 0.2, 0.5, z1 - z0), OAK2)
    for k in range(int(w / 0.9)):
        A.box(A.props, f, (x - w / 2 + 0.45 + k * 0.9, -0.4, (z0 + z1) / 2), (0.12, 0.1, z1 - z0 - 0.3), OAK)
    for z in (z0 + 1.2, z1 - 1.2):
        A.box(A.props, f, (x, -0.42, z), (w - 0.3, 0.12, 0.35), IRON)
    A.box(A.props, f, (x + w / 4, -0.5, (z0 + z1) / 2), (0.4, 0.15, 0.4), GOLD)


def ceiling(OUT, z, holes=(), joists="x"):
    x0, y0, x1, y1 = OUT[0][0] + 0.35, OUT[0][1] + 0.35, OUT[2][0] - 0.35, OUT[2][1] - 0.35
    deck(x0, y0, x1, y1, z, holes, 0.55, joists)


def wall_frame(OUT, e, t, z=0.0):
    """A frame on the inside face of edge e (local -y into the room) at t along it."""
    ix0, iy0, ix1, iy1 = inner(OUT)
    return [wf(t, iy0, z, PI), wf(ix1, t, z, -PI / 2), wf(t, iy1, z, 0.0), wf(ix0, t, z, PI / 2)][e]


def out_frame(OUT, e):
    """The outside frame of edge e of a rect OUT (Face frame: local x along the wall, local -y outward)."""
    return Face(OUT[e], OUT[(e + 1) % 4])


def flower_sills(OUT, OPEN, edges=(0,), y=-1.3):
    for o in OPEN:
        e = edge_of(OUT, o[0])
        if e not in edges or o[1] not in ("win", "arch", "timber"):
            continue
        F = out_frame(OUT, e)
        flower_box(F.f, F.lx(o[0]), o[3] - 0.7, o[2] + 0.4, y)


def rarch_dress(f, x, sill, spring, w, rad=1.6, glass=True, tracery=True, jamb_from=None, sill_stone=True, base=0.0, colours=LIME, key=None):
    """arch_dress with shallower stones, so a dressed opening stands at most 1.8 out of the wall line (rows are packed tight)."""
    g = A.stonework
    half = w / 2
    if glass:
        n = 10
        pts = [(x - half, sill), (x + half, sill)] + [(x + half * math.cos(PI * i / n), spring + half * math.sin(PI * i / n)) for i in range(n + 1)]
        extrude(A.glow, f, pts, "y", 0.12, 0.24, GLOW)
    rr = half + rad / 2
    nv = max(7, round(PI * rr / 1.25))
    nv += 1 - nv % 2
    for i in range(nv + 1):
        t = PI * i / nv
        A.box(g, f, (x + math.cos(t) * rr, -0.7, spring + math.sin(t) * rr), (1.4, 1.5 + 0.16 * (i % 2), rad), rng.choice(colours), 0.1,
              Matrix.Rotation(PI / 2 - t, 3, "Y"))
    k0, k1 = snap(spring + half - 0.1, base), snap(spring + rr + 0.5 + rad / 2, base)
    A.box(g, f, (x, -0.8, (k0 + k1) / 2), (1.8, 1.7, k1 - k0), TRIM[0], 0.12)
    A.box(A.props, f, (x, -1.7, spring + rr + 0.3), (0.55, 0.14, 0.55), key or GOLD)
    j0 = sill if jamb_from is None else jamb_from
    nj = max(1, round((spring - j0) / 1.7))
    hj = (spring - j0) / nj
    for s in (-1, 1):
        for k in range(nj):
            wd = rad * (1.1 if (k + (s > 0)) % 2 == 0 else 0.9)
            b0, b1 = snap(j0 + k * hj + 0.07, base), snap(j0 + (k + 1) * hj - 0.07, base)
            A.box(g, f, (x + s * (half + rad / 2), -0.72, (b0 + b1) / 2), (wd, 1.6, b1 - b0), rng.choice(colours), 0.1)
    if sill_stone:
        A.box(g, f, (x, -0.8, sill - 0.35), (w + 2 * rad * 1.05 + 0.4, 1.7, 0.7), TRIM[1], 0.12)
    if tracery and w >= 3.8:
        top = spring + half * 0.85
        A.box(g, f, (x, -0.1, (sill + top) / 2), (0.45, 0.5, top - sill), TRIM[0])
        A.box(g, f, (x, -0.1, spring), (w, 0.4, 0.4), TRIM[0])


def rstone_walls(OUT, OPEN, z0, z1, thick=1.1, big=3.0, colours=LIME, qp=1.1, courses=(1.5, 1.75, 2.0, 2.25), key=None, closed=True):
    """stone_walls with the shallow dressings: the wall stands about 1.1 out of OUT, quoins 1.1, dressings 1.8."""
    A.use("Stone_Walls")
    n = len(OUT)
    for i in range(n if closed else n - 1):
        F = Face(OUT[i], OUT[(i + 1) % n])
        ops = [o for o in OPEN if on_seg(o[0], OUT[i], OUT[(i + 1) % n])]
        hl = [hole(F, o, z0) for o in ops]
        masonry(F.f, -F.L / 2, F.L / 2, z0 + 0.09 * (i % 2), z1 - 0.09 * (i % 2), hl, thick=thick, big=big, courses=courses, colours=colours, out_max=0.15)
        for o in ops:
            pt, kind, w, sill, spring, rad = o
            if kind == "timber":
                timber_window(F.f, F.lx(pt), sill, spring + w / 2, w)
            elif kind == "tdoor":
                timber_door(F.f, F.lx(pt), sill, spring + w / 2, w)
            elif kind in ("door", "open"):
                rarch_dress(F.f, F.lx(pt), sill, spring, w, rad, glass=False, tracery=False, jamb_from=z0 + 0.02, sill_stone=False, base=z0,
                            colours=colours, key=key)
            else:
                rarch_dress(F.f, F.lx(pt), sill, spring, w, rad, tracery=kind == "arch", base=z0, colours=colours, key=key)
    for i in range(n) if closed else range(1, n - 1):
        a, v, c = OUT[i - 1], OUT[i], OUT[(i + 1) % n]
        if turn(a, v, c) > 0:
            quoins(v, Face(a, v).n, Face(v, c).n, z0, z1, 2.6, 1.6, qp)
