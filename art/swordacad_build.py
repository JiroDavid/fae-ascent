"""The parts of the Sword Academy for swordacad.py. Each build_<part>() starts its part (own frame, front towards local -Y)."""


def gz_at(m, x, y):
    w = m @ Vector((x, y, 0.0))
    return TER.h(w.x, w.y) - FLOOR


def ground_box(m, x0, y0, x1, y1, step=3.0):
    lo, hi = 1e9, -1e9
    x = x0
    while x <= x1 + 1e-6:
        y = y0
        while y <= y1 + 1e-6:
            g = gz_at(m, x, y)
            lo, hi = min(lo, g), max(hi, g)
            y += step
        x += step
    return lo, hi


def paving(f, x0, x1, y0, y1, top, colours=None, size=3.0, th=0.35):
    """Random-bond flags in any frame f (rows along x)."""
    y, row = y0, 0
    while y < y1 - 0.2:
        h = min(size * rng.uniform(0.75, 1.1), y1 - y)
        if y1 - y - h < 1.0:
            h = y1 - y
        x = x0 - (size * 0.5 if row % 2 else 0)
        while x < x1 - 0.05:
            w = size * rng.uniform(0.8, 1.5)
            a, c = max(x, x0), min(x + w, x1)
            x += w
            if c - a < 0.5:
                continue
            A.box(A.stonework, f, ((a + c) / 2, y + h / 2, top - th / 2), (c - a - 0.12, h - 0.12, th), rng.choice(colours or (LIMED + LIME[:2])))
        y += h
        row += 1


def buttress(F, x, top):
    g = F.f @ frame(x, 0, 0)
    a, b = round(top * 0.36), round(top * 0.68)
    tiers = ((3.4, 3.0, -0.6, a, 1.125, 2.3), (3.0, 2.3, a + 1.125, b, 1.125, 1.6), (2.6, 1.6, b + 1.125, top - 1.2, 0.9, 0.5))
    for i, (wid, dep, z0, z1, rise, nxt) in enumerate(tiers):
        A.box(A.stonework, g, (0, -dep / 2, (z0 + z1) / 2), (wid, dep, z1 - z0), LIME[(i + 1) % 5], 0.15)
        extrude(A.stonework, g, [(-dep, z1), (0.0, z1), (0.0, z1 + rise), (-nxt, z1 + rise)], "x", -wid / 2, wid / 2, TRIM[i % 2])


def chains(x, y, z0, z1, w):
    for s in (-1, 1):
        A.box(A.props, M, (x + s * w / 2, y, (z0 + z1) / 2), (0.15, 0.15, z1 - z0), IRON)


def lamp_post(x, y, z=0.0, name=None):
    """A blade-shaped lantern post: iron shaft, a sword-blade finial over a caged lantern."""
    p = A.props
    A.box(A.stonework, M, (x, y, z + 0.4), (1.6, 1.6, 0.8), TRIM[0], 0.1)
    A.tube(p, M, x, y, z + 0.8, z + 9.0, 0.25, 0.2, IRON, 8)
    A.box(p, M, (x, y, z + 9.1), (2.4, 0.25, 0.25), IRON)
    lantern(M, x + 1.0, y, z + 8.9, 0.7)
    A.box(p, M, (x, y, z + 9.6), (1.2, 0.3, 0.3), GOLD)
    A.box(p, M, (x, y, z + 11.0), (0.45, 0.12, 2.6), BLADE)
    A.add(p, M, [(x - 0.225, -0.06 + y, z + 12.3), (x + 0.225, -0.06 + y, z + 12.3), (x, -0.06 + y, z + 12.9),
                 (x - 0.225, 0.06 + y, z + 12.3), (x + 0.225, 0.06 + y, z + 12.3), (x, 0.06 + y, z + 12.9)],
          [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], BLADE)


def ring_marks(cx, cy, r, z, colour, n=32, w=0.35):
    for k in range(n):
        t = 2 * PI * (k + 0.5) / n
        A.box(A.props, M @ frame(cx + math.cos(t) * r, cy + math.sin(t) * r, z, t + PI / 2), (0, 0, 0.035), (2 * PI * r / n * 0.8, w, 0.07), colour)


def hay_bale(x, y, z, yaw=0.0, g=None):
    f = M @ frame(x, y, z, yaw)
    A.box(g or A.props, f, (0, 0, 0.8), (3.0, 1.8, 1.6), STRAW[0], 0.1)
    for s in (-1, 1):
        A.box(A.props, f, (s * 0.7, 0, 0.8), (0.14, 1.98, 1.78), ROPE)


def saddle(f, x, z):
    p = A.props
    A.box(p, f, (x, -0.6, z), (0.3, 1.2, 0.3), OAK)
    A.props.blob(f @ Vector((x, -1.4, z + 0.5)), 0.9, LEATHER[0], 0.6)
    A.box(p, f, (x, -1.4, z + 0.2), (1.9, 1.6, 0.3), WINE)
    A.box(p, f, (x + 0.7, -1.4, z - 0.8), (0.12, 0.12, 1.6), LEATHER[1])
    A.box(p, f, (x - 0.7, -1.4, z - 0.8), (0.12, 0.12, 1.6), LEATHER[1])


# =========================================================================================================================
# CURTAIN WALL AND CORNER BASTIONS
# =========================================================================================================================
def curtain(p0, p1, gaps=()):
    """One run of curtain wall on the centre line p0 -> p1 (outside to the right of the run): mortar core, coursed faces,
    a battered plinth following the ground, a corbelled crenellated parapet, the wall walk and a low inner rail."""
    e = (p1 - p0).normalized()
    L = (p1 - p0).length
    mid = (p0 + p1) / 2
    fs = M @ frame(mid.x, mid.y, 0.0, math.atan2(e.y, e.x))
    n = max(2, round(L / 5.0))
    xs = [-L / 2 + k * L / n for k in range(n + 1)]
    gw = [gz_at(fs, x, -4.9) for x in xs]
    zb = min(gw) - 1.6
    A.use("Stone_Walls")
    A.box(A.stonework, fs, (0, 0, (zb + WALK - 0.4) / 2), (L, 5.2, WALK - 0.4 - zb), CORE_C)
    masonry(fs @ frame(0, -2.81, 0), -L / 2 + 1.3, L / 2 - 1.3, zb, WALK - 0.6, (), thick=1.0, big=5.6, courses=(2.25, 2.5, 2.75),
            colours=LIME + LIMED[:1], bevel=0.0, out_max=0.2)
    masonry(fs @ frame(0, 2.64, 0, PI), -L / 2 + 1.3, L / 2 - 1.3, -0.66, WALK - 0.6, (), thick=1.0, big=5.8, courses=(2.25, 2.5, 2.75),
            colours=LIME + LIMED[:1], bevel=0.0, out_max=0.15)
    A.use("Stone_Base")
    pts = [(-L / 2, zb), (L / 2, zb)] + [(x, g + 1.4) for x, g in reversed(list(zip(xs, gw)))]
    extrude(A.stonework, fs, pts, "y", -4.95, -3.35, LIMED[0])
    pts = [(-L / 2, zb + 0.5), (L / 2, zb + 0.5)] + [(x, g + 1.75) for x, g in reversed(list(zip(xs, gw)))]
    extrude(A.stonework, fs, pts, "y", -5.27, -4.6, TRIM[1])
    A.use("Stone_Walls")
    # wall walk flags
    x = -L / 2
    while x < L / 2 - 0.3:
        w = min(rng.uniform(2.4, 3.8), L / 2 - x)
        for y0, y1 in ((-2.2, 0.0), (0.0, 2.2)):
            A.box(A.stonework, fs, (x + w / 2, (y0 + y1) / 2, WALK - 0.2 - rng.uniform(0, 0.03)), (w - 0.1, y1 - y0 - 0.1, 0.4), rng.choice(LIMED + LIME[:2]))
        x += w
    battlement(fs, -L / 2, L / 2, WALK - 0.6, t=1.9, h=2.6, mh=2.6, ml=2.6, gap=2.0, y_out=-4.1)
    corbels(fs, -L / 2 + 1.0, L / 2 - 1.0, WALK - 0.6, -4.1, 0.75, 2.6)
    # the inner rail, broken where a stair lands
    cuts = sorted(gaps)
    spans, a = [], -L / 2
    for g0, g1 in cuts:
        spans.append((a, g0))
        a = g1
    spans.append((a, L / 2))
    for s0, s1 in spans:
        if s1 - s0 < 0.5:
            continue
        A.box(A.stonework, fs, ((s0 + s1) / 2, 2.75, WALK + 0.3), (s1 - s0, 1.1, 1.8), rng.choice(LIME))
        A.box(A.stonework, fs, ((s0 + s1) / 2, 2.75, WALK + 1.35), (s1 - s0, 1.5, 0.3), TRIM[0])
    for g0, g1 in cuts:
        A.box(A.stonework, fs, ((g0 + g1) / 2, 2.8, WALK - 0.3), (g1 - g0, 1.2, 0.6), LIMED[1])


def build_walls():
    part("Walls", 7001)
    C = [Vector((-HX, -HY)), Vector((HX, -HY)), Vector((HX, HY)), Vector((-HX, HY))]
    SEGS = {0: [(9.3, HX - 17.9), (HX + 17.9, 2 * HX - 9.3)],
            1: [(9.3, HY - 43.6), (HY - 22.4, 2 * HY - 9.3)],
            2: [(9.3, 2 * HX - 9.3)],
            3: [(9.3, 2 * HY - 9.3)]}
    for i in range(4):
        a, b = C[i], C[(i + 1) % 4]
        e = (b - a).normalized()
        for t0, t1 in SEGS[i]:
            p0, p1 = a + e * t0, a + e * t1
            gaps = ()
            if i == 0 and t0 < HX:
                c = (t0 + t1) / 2
                gaps = ((-24.1 + HX - c, -19.1 + HX - c),)
            curtain(p0, p1, gaps)
    # the stair to the west wall walk, against the inner face (bottom at the north-west bastion, top by the gatehouse)
    stone_stair(-43.1, -77.9, WALK, 24.0, 3.2, 13)
    # corner bastions
    for k, (cx, cy) in enumerate(((-HX, -HY), (HX, -HY), (HX, HY), (-HX, HY))):
        o = rect(cx - 9, cy - 9, cx + 9, cy + 9)
        lo, hi = ground_box(M, cx - 10.5, cy - 10.5, cx + 10.5, cy + 10.5)
        zb = lo - 1.6
        out = [i for i, nrm in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))) if nrm[0] * cx + nrm[1] * cy > 0]
        keep(o, zb, 24.0, slits=[(i, fx, z) for i in out for fx, z in ((-3.5, 9.5), (3.5, 17.0))])
        A.use("Stone_Base")
        extrude(A.stonework, M, offset(o, 1.6), "z", zb, hi + 1.5, LIMED[0])
        extrude(A.stonework, M, offset(o, 1.85), "z", hi + 1.5, hi + 2.0, TRIM[1])
        A.use("Stone_Walls")
        flag_pole(f"Bastion{k + 1}", cx, cy, 24.0, 10.0, 3.2, 6.6)


# =========================================================================================================================
# THE MAIN GATEHOUSE (west): two square towers and a crenellated arch between them, portcullis, crests and banners
# =========================================================================================================================
def build_gate():
    part("Gate", 7501, 0.0, -HY, 0.0)
    for s in (-1, 1):
        o = rect(7.6, -6.5, 17.6, 5.5) if s > 0 else rect(-17.6, -6.5, -7.6, 5.5)
        lo, hi = ground_box(M, s * 7.6 - (10 if s < 0 else 0), -8.0, s * 7.6 + (10 if s > 0 else 0), 7.0)
        side = 1 if s > 0 else 3
        keep(o, lo - 1.6, 25.0, slits=[(0, 0.0, 10.0), (0, 0.0, 17.5), (side, 0.0, 13.0)])
        A.use("Stone_Base")
        extrude(A.stonework, M, [(p[0], p[1]) for p in offset(o, 1.5)], "z", lo - 1.6, max(hi, 0.0) - 0.05, LIMED[0])
        A.use("Stone_Walls")
    lo, hi = ground_box(M, -7.6, -6, 7.6, 5)
    zb = lo - 1.6
    A.use("Stone_Walls")
    A.box(A.stonework, M, (0, -0.5, (15.7 + 21.3) / 2), (15.4, 9.4, 21.3 - 15.7), CORE_C)
    for a, b in (((-7.6, -5.5), (7.6, -5.5)), ((7.6, 4.5), (-7.6, 4.5))):
        F = Face(a, b)
        masonry(F.f, -7.6, 7.6, zb, 20.5, [(-6.55, 6.55, -5.0, 15.5)], thick=1.0, big=3.4, courses=(1.75, 2.0, 2.25),
                colours=LIME + LIMED[:1], bevel=0.0, out_max=0.2)
        arch_dress(F.f, 0.0, 0.0, 9.0, 13.0, 1.8, glass=False, tracery=False, jamb_from=0.02, sill_stone=False, base=0.0)
        battlement(F.f, -7.6, 7.6, 20.5, 1.6, 2.2, 2.6, y_out=-1.35)
        corbels(F.f, -6.6, 6.6, 20.5, -1.35, 1.0)
    flags(A.stonework, -7.5, 7.5, -4.1, 3.1, 21.7, LIMED + LIME[:2], 3.0, 0.35)
    # passage: plank ceiling on beams, raised portcullis, open leaves, lanterns, paving and the apron
    b = A.R["Body_Interior"]
    A.box(b, M, (0, -0.5, 15.35), (13.2, 9.4, 0.4), OAK2)
    for y in (-3.0, 0.0, 3.0):
        A.box(b, M, (0, y, 14.75), (13.2, 0.8, 0.8), OAK)
    for k in range(15):
        A.box(A.props, M, (-6.3 + k * 0.9, -4.6, 14.95), (0.3, 0.3, 1.2), IRON)
        A.add(A.props, M, [(-6.45 + k * 0.9, -4.75, 14.35), (-6.15 + k * 0.9, -4.75, 14.35), (-6.3 + k * 0.9, -4.6, 13.8),
                           (-6.45 + k * 0.9, -4.45, 14.35), (-6.15 + k * 0.9, -4.45, 14.35)],
              [(0, 1, 2), (1, 4, 2), (4, 3, 2), (3, 0, 2), (0, 3, 4, 1)], IRON)
    A.box(A.props, M, (0, -4.6, 14.85), (13.0, 0.25, 0.3), IRON)
    for s in (-1, 1):
        A.box(b, M, (s * 6.1, 1.6, 7.3), (0.4, 4.8, 14.4), OAK2)
        for z in (2.3, 7.0, 12.0):
            A.box(A.props, M, (s * 5.85, 1.6, z), (0.12, 4.4, 0.4), IRON)
        A.box(A.props, M, (s * 5.8, -0.6, 7.0), (0.2, 0.5, 0.5), GOLD)
        wall_lantern(wf(s * 6.5, -2.2, 0, -s * PI / 2), 0, 8.5, 2.0)
    A.use("Stone_Base")
    A.box(A.stonework, M, (0, -8.65, (zb + 0.0 - 0.25) / 2), (35.0, 1.5, -0.25 - zb), CORE_C)
    paving(M, -17.0, 17.0, -9.4, -7.9, 0.12, PAVE, 2.6)
    paving(M, -6.4, 6.4, -7.9, 3.0, 0.12, PAVE, 2.8)
    A.use("Stone_Walls")
    # crests and banners
    big_crest(wf(0, -6.9, 0), 0, 22.3, 3.4)
    big_crest(wf(0, 5.9, 0, PI), 0, 22.3, 2.8)
    for s in (-1, 1):
        wall_banner(f"GateFront{'W' if s < 0 else 'E'}", wf(0, -7.75, 0), s * 12.6, 22.5, 3.6, 11.5)
        wall_banner(f"GateBack{'W' if s < 0 else 'E'}", wf(0, 6.75, 0, PI), s * 12.6, 21.5, 3.0, 9.0)
        flag_pole(f"GateTower{'W' if s < 0 else 'E'}", s * 12.6, -0.5, 25.0, 9.0, 3.0, 6.0)
        brazier(s * 9.5, 8.6, 0.0)
    npc(-3.0, 6.0, 0.12)
    npc(3.0, -8.6, 0.12)


# =========================================================================================================================
# THE SOUTH GATE (towards Main Street): a crenellated gate block astride the south curtain
# =========================================================================================================================
def build_southgate():
    part("SouthGate", 7601, HX, -33.0, PI / 2)
    o = rect(-10, -7, 10, 5)
    lo, hi = ground_box(M, -10, -9, 10, 5)
    zb = lo - 1.6
    A.use("Stone_Walls")
    for s in (-1, 1):
        A.box(A.stonework, M, (s * 7.6, -1.0, (zb + 18.6) / 2), (4.2, 11.4, 18.6 - zb), CORE_C)
    A.box(A.stonework, M, (0, -1.0, (12.65 + 18.6) / 2), (11.2, 11.4, 18.6 - 12.65), CORE_C)
    H = [(-4.65, 4.65, -5.0, 12.65)]
    keep(o, zb, 19.0, holes={0: H, 2: H}, slits=[(0, -7.6, 11.0), (0, 7.6, 11.0)], core=False)
    for a, b in (((-10, -7), (10, -7)), ((10, 5), (-10, 5))):
        F = Face(a, b)
        arch_dress(F.f, 0.0, 0.0, 8.0, 9.0, 1.7, glass=False, tracery=False, jamb_from=0.02, sill_stone=False, base=0.0)
    for x in (-5.25, 5.25):
        F = Face((x, -7.0), (x, 5.0)) if x < 0 else Face((x, 5.0), (x, -7.0))
        masonry(F.f, -6.0, 6.0, -0.4, 12.65, (), thick=1.0, big=3.2, courses=(1.75, 2.0, 2.25), colours=LIME, bevel=0.0, out_max=0.15)
    b = A.R["Body_Interior"]
    A.box(b, M, (0, -1.0, 12.45), (8.6, 11.4, 0.4), OAK2)
    for y in (-4.0, 0.0, 3.0):
        A.box(b, M, (0, y, 11.85), (8.6, 0.8, 0.8), OAK)
    for s in (-1, 1):
        A.box(b, M, (s * 3.95, 2.0, 5.6), (0.4, 4.2, 11.0), OAK2)
        for z in (2.3, 5.5, 9.0):
            A.box(A.props, M, (s * 3.7, 2.0, z), (0.12, 3.8, 0.4), IRON)
        wall_lantern(wf(s * 4.3, -2.5, 0, -s * PI / 2), 0, 7.0, 1.8)
    A.use("Stone_Base")
    paving(M, -4.3, 4.3, -7.9, 5.2, 0.12, PAVE, 2.6)
    g = gz_at(M, 0, -9.2)
    n = 2
    for k in range(n):
        top = 0.12 - (k + 1) * (0.12 - g) / (n + 1)
        y0 = -7.9 - k * 0.8
        A.box(A.stonework, M, (0, y0 - 0.4, (top + g - 0.8) / 2), (10.0 + 1.0 * k, 0.8, top - (g - 0.8)), TRIM[0] if k % 2 else LIMED[0], 0.08)
    A.use("Stone_Walls")
    big_crest(wf(0, -8.9, 0), 0, 19.6, 3.0)
    for s in (-1, 1):
        wall_banner(f"SouthGateOut{'N' if s < 0 else 'S'}", wf(0, -8.25, 0), s * 7.6, 16.5, 2.6, 8.0)
    wall_banner("SouthGateIn", wf(0, 6.25, 0, PI), 0.0, 17.5, 3.0, 4.0)
    npc(0.0, 3.6, 0.12)


# =========================================================================================================================
# THE YARD: sand, paving, the sword monument, the octagonal duelling ring, the practice ring, quintains, archery butts,
# sword racks, the paddock, lantern posts, flags and benches
# =========================================================================================================================
def build_yard():
    part("Yard", 7101)
    A.use("Stone_Base", "Body_Frame")
    lo, hi = ground_box(M, -50, -81, 50, 81, 6.0)
    A.box(A.stonework, M, (0, 0, (lo - 1.2 - 0.53) / 2), (97.0, 159.6, -0.53 - (lo - 1.2)), CORE_C)
    nx, ny = 18, 28
    sx, sy = 97.0 / nx, 159.6 / ny
    for i in range(nx):
        for j in range(ny):
            A.box(A.stonework, M, (-48.5 + (i + 0.5) * sx, -79.8 + (j + 0.5) * sy, -0.305), (sx, sy, 0.45), rng.choice(SAND))
    # paving
    flags(A.stonework, -20.0, 10.0, -79.8, -56.0, 0.16, PAVE, 3.2, 0.1)
    flags(A.stonework, -21.0, -14.6, -55.9, 34.0, 0.16, PAVE, 3.0, 0.1)
    flags(A.stonework, 15.2, 20.8, -44.0, 48.0, 0.16, PAVE, 3.0, 0.1)
    flags(A.stonework, 20.9, 46.6, -37.0, -29.0, 0.16, PAVE, 3.0, 0.1)
    flags(A.stonework, -13.4, -9.9, 45.8, 49.9, 0.16, PAVE, 3.0, 0.1)
    flags(A.stonework, 9.9, 21.4, 45.8, 49.9, 0.16, PAVE, 3.0, 0.1)
    # the sword monument in the forecourt
    A.use("Stone_Base")
    for k, (w, z0, z1, col) in enumerate(((8.4, 0.0, 1.0, LIMED[0]), (6.6, 1.0, 2.0, TRIM[1]), (4.0, 2.0, 5.4, LIME[2]))):
        A.box(A.stonework, M, (0, -68, (z0 + z1) / 2), (w, w, z1 - z0), col, 0.12)
    A.box(A.stonework, M, (0, -68, 5.65), (4.6, 4.6, 0.5), TRIM[0], 0.1)
    b = A.R["Body_Frame"]
    A.box(b, M, (0, -68, 11.5), (1.1, 0.4, 12.0), BLADE)
    A.add(b, M, [(-0.55, -68.2, 5.6), (0.55, -68.2, 5.6), (0, -68.2, 4.9), (-0.55, -67.8, 5.6), (0.55, -67.8, 5.6), (0, -67.8, 4.9)],
          [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], BLADE)
    A.box(b, M, (0, -68, 17.9), (6.0, 0.9, 0.8), GOLD)
    for s in (-1, 1):
        A.props.blob(W(s * 3.2, -68, 17.9), 0.55, GOLD)
    A.box(b, M, (0, -68, 19.8), (0.7, 0.7, 3.0), LEATHER[0])
    A.props.blob(W(0, -68, 21.7), 0.8, GOLD)
    A.box(A.props, M, (0, -68.25, 11.5), (0.18, 0.06, 10.0), TRIM[1])
    A.box(A.props, M, (0, -70.35, 3.7), (2.8, 0.1, 1.4), GOLD)
    for sx_, sy_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        brazier(sx_ * 5.6, -68 + sy_ * 5.6, 0.12)
    for x in (-15.0, 5.0):
        sword_rack(x, -60.0, 0.0, 0.12, 6, 6.4)
    flag_pole("CourtW", -20.0, -74.0, 0.12, 12.0, 3.2, 7.0)
    flag_pole("CourtE", 7.0, -76.0, 0.12, 12.0, 3.2, 7.0)
    # the octagonal duelling ring
    A.use("Stone_Base")
    R = 12.0
    extrude(A.stonework, M, circle(0, -26, R - 0.4, 8, PI / 8), "z", -0.1, 0.2, SAND[3])
    for k in range(8):
        t = 2 * PI * (k + 0.5) / 8 + PI / 8 - PI / 8
        L = 2 * R * math.sin(PI / 8)
        a = 2 * PI * k / 8 + PI / 8
        c = 2 * PI * (k + 1) / 8 + PI / 8
        mx, my = (math.cos(a) + math.cos(c)) / 2 * R, -26 + (math.sin(a) + math.sin(c)) / 2 * R
        f = M @ frame(mx, my, 0, (a + c) / 2 + PI / 2)
        A.box(A.stonework, f, (0, 0, 0.45), (L - 0.3, 1.3, 0.9), LIME[k % 3], 0.08)
        A.box(A.stonework, f, (0, 0, 0.98), (L - 0.3, 1.5, 0.16), TRIM[0])
        px, py = math.cos(a) * (R + 0.2), -26 + math.sin(a) * (R + 0.2)
        A.box(A.stonework, M, (px, py, 0.6), (1.5, 1.5, 1.2), LIMED[1], 0.1)
        A.box(A.R["Body_Frame"], M, (px, py, 3.0), (0.6, 0.6, 3.6), OAK)
        A.props.blob(W(px, py, 4.9), 0.35, GOLD)
        if k != 5:
            qa, qc = (math.cos(a) * (R + 0.2), -26 + math.sin(a) * (R + 0.2)), (math.cos(c) * (R + 0.2), -26 + math.sin(c) * (R + 0.2))
            for zz in (2.4, 3.9):
                A.beam(M, (qa[0], qa[1], zz), (qc[0], qc[1], zz), 0.18, 0.18, WINE, (0, 0, 1), A.props)
    ring_marks(0, -26, 7.0, 0.2, WINE, 32, 0.4)
    ring_marks(0, -26, 1.6, 0.2, GOLD, 10, 0.25)
    for s in (-1, 1):
        A.box(A.props, M @ frame(0, -26, 0.2, s * 0.62), (0, 0, 0.055 + 0.02 * (s + 1)), (0.4, 5.2, 0.07), BLADE)
    for k, (x, y, yaw) in enumerate(((-15.5, -26, PI / 2), (15.5, -26, -PI / 2), (0, -41.5, 0.0))):
        bench_seat(x, y, 7.0, 0.05, yaw, back=False, stone=True)
    npc(-3.0, -26.0, 0.2)
    npc(3.0, -26.0, 0.2)
    # the fenced practice ring with quintains
    fence([(-3.0, 3.0), (-14.0, 3.0), (-14.0, 25.0), (14.0, 25.0), (14.0, 3.0), (3.0, 3.0)])
    for x, y, yaw in ((-7.5, 10.0, 0.3), (0.0, 18.5, 0.0), (7.5, 10.0, -0.3), (-7.0, 20.0, 0.5), (7.0, 20.0, -0.5)):
        quintain(x, y, yaw)
    sword_rack(17.6, 14.0, PI / 2, 0.12, 5, 6.0, spears=True)
    for x, y, yaw in ((-16.0, -40.0, 0.4), (16.0, -12.0, -0.4)):
        quintain(x, y, yaw)
    npc(0.0, 8.0, 0.0)
    # archery butts and the shooting line
    for x in (-10.0, -3.0, 4.0):
        target(x, 38.5, 0.0)
    A.box(A.props, M, (-3.0, 29.0, 0.25), (18.0, 0.5, 0.3), OAK2)
    for x in (-12.0, -6.0, 0.0, 6.0):
        A.box(A.stonework, M, (x, 29.0, 0.35), (0.8, 0.8, 0.7), TRIM[0], 0.1)
    for k, x in enumerate((-12.0, 7.5)):
        A.barrel(M @ frame(x, 27.6, 0), 0, 0, 1.0, 2.8, 0.0)
        for j in range(5):
            A.box(A.props, M @ frame(x, 27.6, 2.8) @ Matrix.Rotation(0.15 * (j - 2), 4, "Y"), (0.25 * (j - 2), 0, 1.0), (0.12, 0.12, 2.6), LIGHTWOOD)
    npc(-3.0, 27.0, 0.0)
    # the paddock in front of the stables, the hitching rail and the water trough
    fence([(21.0, -48.0), (16.0, -48.0), (11.0, -48.0), (11.0, -76.0), (21.0, -76.0)], gaps=(0,))
    trough(15.0, -72.0, 5.6, 2.4, 0.0, 0.0)
    for x, y in ((12.0, -60.0), (13.5, -57.2)):
        hay_bale(x, y, 0.0, 0.3)
    hay_bale(12.6, -58.8, 1.6, -0.2)
    rf = M @ frame(4.0, -52.0, 0)
    for s in (-1, 1):
        A.box(A.R["Body_Frame"], rf, (s * 3.6, 0, 1.9), (0.55, 0.55, 3.8), OAK)
    A.box(A.R["Body_Frame"], rf, (0, 0, 3.6), (8.2, 0.45, 0.45), LIGHTWOOD)
    for x in (-1.6, 1.4):
        A.box(A.props, rf, (x, 0, 3.0), (0.25, 0.3, 1.1), IRON)
    # lantern posts, benches, barrels and crates
    for k, (x, y) in enumerate(((-16.0, -56.5), (9.0, -56.5), (-17.8, -10.0), (18.0, -45.0), (-17.8, 22.0), (18.0, 30.0), (-8.0, 49.0), (8.0, 49.0))):
        lamp_post(x, y, 0.0)
    for x, y, yaw in ((-19.6, -38.0, PI / 2), (19.6, -2.0, -PI / 2), (19.6, 34.0, -PI / 2)):
        bench_seat(x, y, 6.0, 0.05, yaw, back=False)
    for x, y in ((-42.0, 72.0), (-44.4, 72.6), (-43.0, 69.6)):
        A.barrel(M @ frame(x, y, 0), 0, 0, 1.2, 3.0, 0.0)
    A.crate(M @ frame(42.0, 72.0, 0), 0, 0, 2.6, 0.0)
    A.crate(M @ frame(42.4, 69.0, 0), 0, 0, 2.2, 0.0)
    flag_pole("HallTerraceW", -11.6, 47.9, 0.12, 13.0, 3.2, 7.5)
    flag_pole("HallTerraceE", 16.0, 47.9, 0.12, 13.0, 3.2, 7.5)


# =========================================================================================================================
# THE MAIN TRAINING HALL (east, the back of the yard): a tall stone hall with gothic windows, buttresses, an entrance porch,
# a steep orange roof with heavy dormer gables; inside one great open sparring floor under timber trusses
# =========================================================================================================================
def build_hall():
    part("TrainingHall", 7201, 0.0, 64.5, 0.0)
    fl, MT, zb = 1.5, 22.0, -0.6
    OUT = rect(-30, -12.5, 30, 12.5)
    OPEN = [((0, -12.5), "open", 8.0, fl, fl + 9.0, 2.0)] + [((x, -12.5), "arch", 4.4, fl + 5.0, fl + 14.0, 1.6) for x in (-23, -11.5, 11.5, 23)] \
        + [((x, 12.5), "arch", 4.0, fl + 6.0, fl + 14.0, 1.6) for x in (-18, -6, 6, 18)] \
        + [((s * 30, 0), "arch", 5.0, fl + 6.0, fl + 15.0, 1.8) for s in (-1, 1)]
    base(OUT, zb, fl, floor="planks")
    stone_walls(OUT, OPEN, fl - 0.36, MT, big=4.6, courses=(2.0, 2.25, 2.5))
    cornice(OUT, MT)
    lining(OUT, OPEN, fl, MT - 0.3)
    Ff = Face(OUT[0], OUT[1])
    A.use("Stone_Walls")
    for x in (-17.25, 17.25):
        buttress(Ff, Ff.lx((x, -12.5)), MT)
    RISE, REACH = 16.0, 13.7 + 1.8
    A.roofing(M, 0, 0, MT + 0.6, 62.4, 27.4, RISE, ORANGE, "x", 1.8, 1.4, LIME[0])
    ridge = roof_z(0, MT + 0.6, RISE, REACH)
    for x in (-24.0, -13.0, 13.0, 24.0):
        heavy_dormer(x, -12.5, MT + 0.6, RISE, REACH, 0.0, 6.4, 6.0, ORANGE, LIME[2])
    sword_vane(0, 0, ridge + 0.3, 0.3)
    for s in (-1, 1):
        A.box(A.roof, M, (s * 31.0, 0, ridge + 1.0), (0.8, 0.8, 2.2), GOLD)
        A.props.blob(W(s * 31.0, 0, ridge + 2.4), 0.6, GOLD)
    # the entrance porch with its own gable, the great door, a crest in the gable
    PO = rect(-7.5, -19.5, 7.5, -12.5)
    A.use("Stone_Base", "Body_Interior")
    extrude(A.stonework, M, offset(PO, 1.75), "z", zb, fl - 0.86, LIMED[0])
    extrude(A.stonework, M, offset(PO, 1.4), "z", fl - 0.86, fl - 0.45, LIMED[1])
    flags(A.stonework, -7.2, 7.2, -19.2, -12.8, fl, LIME + LIMED, 3.0, 0.34)
    PO_OPEN = [((0, -19.5), "door", 8.0, fl, fl + 9.0, 2.0), ((7.5, -16), "win", 2.6, fl + 5.0, fl + 9.0, 1.4), ((-7.5, -16), "win", 2.6, fl + 5.0, fl + 9.0, 1.4)]
    A.use("Stone_Walls", "Body_Frame")
    walls(PO, PO_OPEN, fl - 0.36, 16.0, big=3.4, courses=(1.75, 2.0, 2.25), edges={0, 1, 3})
    ring(A.stonework, PO, -0.3, 1.9, 16.0, 16.6, TRIM, skip=(2,))
    A.roofing(M, 0, -16.3, 16.6, 18.4, 7.2, 6.5, ORANGE, "y", 1.0, 1.0, LIME[0])
    linings(PO, PO_OPEN, fl, 14.2, LIME[2], edges={0, 1, 3}, inset=0.85, wains=False)
    A.box(A.R["Body_Interior"], M, (0, -16.0, 14.45), (13.4, 6.6, 0.5), OAK2)
    for x in (-3.5, 0.0, 3.5):
        A.box(A.R["Body_Interior"], M, (x, -16.0, 13.8), (0.7, 6.6, 0.8), OAK)
    lantern(M, 0, -16.0, 13.4, 0.9)
    door_open(0, -18.65, 7.6, 9.8, fl)
    stoop(0, -21.2, 12.0, fl, zb, 1.6, 2, 1.3)
    big_crest(wf(0, -20.2, 0), 0, 19.0, 2.8)
    Fp = Face(PO[0], PO[1])
    for x in (-5.4, 5.4):
        wall_lantern(Fp.f, Fp.lx((x, -19.5)), 8.0, 3.2)

    # -- the great hall inside
    A.use("Stone_Base", "Body_Interior")
    trusses((-22.5, -15.0, -7.5, 0.0, 7.5, 15.0, 22.5), -11.65, 11.65, MT - 2.4, 0.0, ridge - 1.6)
    for s in (-1, 1):
        A.box(A.R["Body_Interior"], M, (0, s * 6.5, MT + 0.3), (58.0, 0.7, 0.7), OAK)
    for k, (x, y) in enumerate(((-18.75, -6.5), (-3.75, -6.5), (11.25, -6.5), (-11.25, 6.5), (3.75, 6.5), (18.75, 6.5))):
        sword_banner(f"HallHang{k + 1}", M, x, y, MT - 1.6, 3.2, 8.0)
        chains(x, y, MT - 1.35, MT - 0.05, 4.4)
    for x in (-15.0, 0.0, 15.0):
        chandelier(x, 0.0, MT - 8.0, MT - 2.4, 3.2, 10)
    # two painted sparring circles on the floor, with a crossed-swords mark in each
    for cx in (-12.0, 12.0):
        ring_marks(cx, 0.5, 6.0, fl, WINE, 30, 0.4)
        ring_marks(cx, 0.5, 6.6, fl, GOLD, 30, 0.18)
        for s in (-1, 1):
            A.box(A.props, M @ frame(cx, 0.5, fl, s * 0.62), (0, 0, 0.035 + 0.02 * (s + 1)), (0.3, 3.4, 0.07), WINE)
    rug(0, 0.5, 4.0, 15.0, WINE, GOLD, fl)
    # weapon walls, armour stands, the instructors' dais and crest, banners on the back wall
    back = wf(0, 11.65, fl, 0)
    for x0, x1 in ((-28.3, -22.6), (22.6, 28.3)):
        weapon_wall(back, x0, x1, 3.0, 10.0, "sasx")
    for s in (-1, 1):
        endw = wf(s * 29.15, 0, fl, -s * PI / 2)
        for x0, x1 in ((-10.6, -4.6), (4.6, 10.6)):
            weapon_wall(endw, x0, x1, 2.6, 9.6, "ssax")
    for x in (-27.8, -17.25, 17.25, 27.8):
        armour_stand(x, -10.2, fl, PI, STEEL[int(abs(x)) % 3], WINE)
    A.box(A.R["Body_Interior"], M, (0, 9.9, fl + 0.45), (9.0, 3.4, 0.9), OAK2)
    A.box(A.props, M, (0, 9.9, fl + 0.95), (8.0, 2.8, 0.1), WINE)
    armchair(0, 10.3, fl + 0.9, 0.0, WINE)
    for s in (-1, 1):
        chair(s * 2.8, 10.3, fl + 0.9, 0.0)
    big_crest(wf(0, 11.65, 0), 0, fl + 13.0, 4.6)
    for s in (-1, 1):
        wall_banner(f"HallBack{'W' if s < 0 else 'E'}", wf(0, 11.65, 0), s * 12.0, fl + 17.5, 2.6, 9.0)
    for x, y, yaw in ((-25.0, 3.0, PI / 2), (25.0, 3.0, -PI / 2)):
        sword_rack(x, y, yaw, fl, 6, 6.4)
    for x in (-25.5, 25.5):
        quintain(x, -6.0, 0.0, fl)
    for x, y in ((-23.0, -9.0), (23.0, -9.0)):
        bench_seat(x, y, 5.0, fl, 0.0)
    npc(-12.0, -3.0, fl)
    npc(12.0, -3.0, fl)
    npc(0.0, 8.0, fl + 0.9)
    npc(-20.0, -7.5, fl)


# =========================================================================================================================
# THE BARRACKS (north side): a stone ground storey behind an arcade gallery, a jettied half-timbered dormitory above
# =========================================================================================================================
def build_barracks():
    part("Barracks", 7301, -34.8, -12.0, PI / 2)
    fl, MT, zb = 1.5, 13.5, -0.6
    Z2, H2 = MT + 0.8, 11.0
    Z3 = Z2 + H2
    FULL = rect(-24, -10.8, 24, 10.8)
    OUT = rect(-24, -5.6, 24, 10.8)

    def w_(x, y, w=3.4):
        return ((x, y), "win", w, fl + 3.5, fl + 8.0, 1.6)
    OPEN = [((x, -5.6), "door", 5.0, fl, fl + 8.0, 1.8) for x in (2, 17)] + [w_(-19, -5.6), w_(-10, -5.6), w_(9.5, -5.6, 2.6)] \
        + [((x, 10.8), "win", 3.0, fl + 4.0, fl + 8.0, 1.5) for x in (-18, -6, 6, 18)] + [w_(-24, 2.6)]
    base(FULL, zb, fl, floor="flags")
    stone_walls(OUT, OPEN, fl - 0.36, MT, big=4.6, courses=(2.0, 2.25, 2.5))
    cornice(OUT, MT)
    lining(OUT, OPEN, fl, MT - 0.3)
    deck(-24, -10.8, 24, 10.8, Z2, [(-22.4, -4.75, -4.2, -0.6)])
    timber_storey(FULL, Z2, H2, {0: "bwbwbwbw", 1: "bwwb", 2: "wbwbwbwb", 3: "bwwb"}, None, (0,))
    A.roofing(M, 0, 0, Z3, 48, 21.6, 12, ORANGE, "x", 1.6, 1.2, PLASTERS[1])
    REACH = 10.8 + 1.6
    ridge = roof_z(0, Z3, 12, REACH)
    for x in (-12.0, 12.0):
        heavy_dormer(x, -10.8, Z3, 12, REACH, 0.0, 6.0, 5.0, ORANGE)
    sword_vane(0, 0, ridge + 0.3, -0.3)
    rect_stack(-21.0, 3.0, -18.0, 6.0, MT - 1.0, ridge + 2.5)
    # the gallery: posts and brackets carrying the jetty, lanterns, banners, steps
    A.use("Stone_Walls", "Body_Frame")
    for x in (-21, -15, -9, -3, 3, 9, 15, 21):
        A.box(A.stonework, M, (x, -10.2, fl + 0.3), (1.6, 1.6, 0.6), LIMED[0], 0.1)
        A.box(A.body, M, (x, -10.2, (fl + 0.6 + Z2 - 1.35) / 2), (1.0, 1.0, Z2 - 1.35 - fl - 0.6), OAK)
        for s in (-1, 1):
            A.beam(M, (x, -10.2, Z2 - 3.6), (x + s * 2.4, -10.2, Z2 - 1.4), 0.55, 0.55, OAK2, (0, -1, 0))
        A.beam(M, (x, -10.2, Z2 - 3.4), (x, -7.6, Z2 - 1.4), 0.55, 0.55, OAK2, (1, 0, 0))
    A.box(A.body, M, (0, -10.2, Z2 - 0.95), (48.0, 1.1, 0.8), OAK)
    for x in (-12.0, 9.0):
        lantern(M, x, -8.2, Z2 - 1.4, 0.8)
    for k, x in enumerate((-14.5, -5.0)):
        wall_banner(f"BarracksGallery{k + 1}", wf(0, -7.05, 0), x, fl + 11.0, 2.4, 6.5)
    for x in (2, 17):
        threshold(x, -5.6, 5.0, fl)
        door_open(x, -4.75, 4.8, 7.8, fl)
        stoop(x, -10.8, 7.0, fl, zb, 1.4, 2, 1.3)

    # -- ground floor: the arms hall and common room
    hearth(wf(23.15, 2.6, fl, -PI / 2), 0, 0.0, 7.4, 7.2, MT - 0.3 - fl)
    table(4.0, 3.2, fl, 14.0, 3.4, 0.0, 3.2, WINE)
    for y in (0.5, 5.9):
        bench_seat(4.0, y, 13.0, fl, 0.0)
    for k in range(5):
        A.tube(A.props, M, -1.5 + k * 2.8, 3.2 + 0.4 * (k % 2), fl + 3.2, fl + 3.9, 0.45, 0.4, (IRON, TERRA[1], LIGHTWOOD)[k % 3], 8)
    back = wf(0, 9.95, fl, 0)
    for x0, x1 in ((-14.6, -9.4), (9.4, 14.6)):
        weapon_wall(back, x0, x1, 2.8, 8.8, "sxsa")
    for x in (-21.0, -1.5, 21.0):
        armour_stand(x, 8.3, fl, 0.0, STEEL[int(abs(x)) % 3], WINE)
    for x in (-6.0, 6.0):
        chest(x, 8.8, fl, 0.0, 3.4, 2.0, OAK2)
    sword_rack(-15.0, 3.8, 0.0, fl, 6, 6.6)
    for x, y in ((19.5, -1.5), (19.5, 6.5)):
        stool(x, y, fl)
    barrel(-22.0, 7.8, fl, 1.1, 2.8)
    chandelier(4.0, 3.2, 8.8, Z2 - 1.4, 2.4, 8)
    end = stair(-22.0, -2.8, fl, Z2, 3.6, "+x", 11, 1.6, 1)
    npc(10.0, -2.5, fl)
    npc(-8.0, 4.0, fl)
    npc(18.0, 2.0, fl)

    # -- upper floor: the dormitory, a long row of beds with a wide aisle
    A.use("Stone_Base", "Body_Interior")
    rail_run((-22.4, -0.6), (-4.2, -0.6), Z2)
    for k, x in enumerate((-19.5, -12.5, -5.5, 1.5, 8.5, 15.5)):
        bed(x, 4.6, Z2, 0.0, 4.8, 8.4, WINE if k % 2 else NAVY)
        if x > -4.0:
            chest(x, -1.0, Z2, 0.0, 3.4, 2.0)
    for x in (-9.0, 3.0, 15.0):
        wardrobe(x, -8.4, Z2, PI, 4.4, 2.2, 7.2)
    for x in (-15.0, -3.0, 9.0, 21.0):
        crossed_swords(wf(0, 9.65, Z2, 0), x, -0.3, 7.4, 3.4, WINE)
    armour_stand(21.5, -6.0, Z2, -PI / 2, STEEL[1], WINE)
    armour_stand(21.5, 0.0, Z2, -PI / 2, STEEL[2], NAVY)
    trusses((-18.0, -6.0, 6.0, 18.0), -9.65, 9.65, Z3 - 1.0, 0.0, ridge - 1.4)
    for x in (-12.0, 0.0, 12.0):
        lantern(M, x, 0.0, Z3 - 0.9, 0.9)
    rug(5.0, -4.5, 26.0, 4.0, WINE, GOLD, Z2)
    npc(0.0, -4.0, Z2)
    npc(14.0, -4.5, Z2)


# =========================================================================================================================
# THE MASTER'S HOUSE (north-west corner): a two-storey stone house, study below, the master's chamber above
# =========================================================================================================================
def build_master():
    part("MasterHouse", 7401, -34.8, -56.0, PI / 2)
    fl, MT, zb, Z2 = 1.5, 24.5, -0.6, 14.3
    OUT = rect(-14, -10.8, 14, 10.8)

    def g_(x, y, z):
        return ((x, y), "win", 3.4, z, z + 4.5, 1.6)
    OPEN = [((7, -10.8), "door", 5.0, fl, fl + 8.5, 1.8), g_(-9, -10.8, fl + 3.5), g_(-1.5, -10.8, fl + 3.5)] \
        + [g_(x, -10.8, Z2 + 2.5) for x in (-9, -1.5, 7)] + [g_(x, 10.8, z) for x in (-7, 7) for z in (fl + 3.5, Z2 + 2.5)] \
        + [g_(-14, 0, Z2 + 2.5), g_(14, 0, fl + 3.5), g_(14, 0, Z2 + 2.5)]
    base(OUT, zb, fl, floor="planks")
    stone_walls(OUT, OPEN, fl - 0.36, MT, big=4.6, courses=(2.0, 2.25, 2.5))
    cornice(OUT, MT)
    lining(OUT, OPEN, fl, MT - 0.3)
    A.use("Stone_Walls")
    ring(A.stonework, OUT, 0.9, 1.6, Z2 - 0.6, Z2 + 0.1, TRIM)
    deck(-13.15, -9.95, 13.15, 9.95, Z2, [(-4.65, 5.6, 12.9, 9.95)])
    A.roofing(M, 0, 0, MT + 0.6, 30.4, 24.0, 10, ORANGE, "x", 1.6, 1.2, LIME[0])
    REACH = 12.0 + 1.6
    ridge = roof_z(0, MT + 0.6, 10, REACH)
    for x in (-6.0, 6.0):
        heavy_dormer(x, -10.8, MT + 0.6, 10, REACH, 0.0, 5.6, 4.6, ORANGE, LIME[2])
    sword_vane(0, 0, ridge + 0.3, 0.6)
    rect_stack(-13.2, -1.6, -10.4, 1.6, MT - 1.0, ridge + 2.0)
    threshold(7, -10.8, 5.0, fl)
    door_open(7, -9.95, 4.8, 8.2, fl)
    stoop(7, -12.2, 7.0, fl, zb, 1.6, 2, 1.4)
    Ff = Face(OUT[0], OUT[1])
    for x in (3.0, 11.2):
        wall_lantern(Ff.f, Ff.lx((x, -10.8)), 7.0, 3.2)
    board_sign(M, 12.6, -12.4, 12.0, "swords")
    wall_banner("MasterFront", wf(0, -12.3, 0), -5.25, Z2 + 9.0, 2.4, 7.0)
    # ground floor: the master's study
    hearth(wf(-13.15, 0, fl, PI / 2), 0, 0.0, 7.4, 7.2, MT - 0.3 - fl)
    rug(-4.0, -1.5, 9.0, 8.0, WINE, GOLD, fl)
    g, f = table(-4.0, -1.5, fl, 6.0, 4.0, 0.0, 3.4, NAVY)
    A.box(A.props, f, (0, 0, 3.48), (4.6, 2.8, 0.06), LINEN)
    for s in (-1, 1):
        chair(-4.0 + s * 1.8, -1.5 - s * 3.1, fl, 0.0 if s < 0 else PI)
    desk(6.0, 2.4, fl, PI, 5.4, 2.6)
    chair(6.0, 4.6, fl, PI)
    for x in (-9.5, 9.0):
        armour_stand(x, -8.6, fl, PI, STEEL[0], WINE)
    endw = wf(13.15, 0, fl, -PI / 2)
    for x0, x1 in ((-9.0, -3.6), (3.6, 9.0)):
        weapon_wall(endw, x0, x1, 2.6, 9.0, "ssss")
    shelf_rack(wf(0, 9.95, fl, 0), -9.4, 7.0, 1.0, 4, 1.3, 2.0, ("book", "box", "book"))
    for y in (-4.0, 3.0):
        armchair(-10.0, y, fl, -PI / 2 if y > 0 else -PI / 2, WINE)
    chandelier(-2.0, -1.5, 9.5, Z2 - 1.4, 2.4, 8)
    stair(12.6, 7.6, fl, Z2, 3.6, "-x", 11, 1.55, -1)
    npc(-1.0, -5.0, fl)
    npc(6.0, 0.2, fl)
    # upper floor: the master's chamber and two instructors' beds
    A.use("Stone_Base", "Body_Interior")
    rail_run((-4.65, 5.6), (12.9, 5.6), Z2)
    bed(-8.0, 5.0, Z2, 0.0, 6.0, 8.6, WINE)
    for x in (3.5, 10.5):
        bed(x, -5.2, Z2, PI, 4.8, 8.4, NAVY)
    wardrobe(-12.0, -5.5, Z2, PI / 2, 4.4, 2.2, 7.6)
    chest(-8.0, -0.6, Z2, 0.0, 3.6, 2.0, WINE)
    armchair(-3.0, -6.0, Z2, PI, WINE)
    armour_stand(-3.5, 0.5, Z2, PI / 2, STEEL[1], WINE)
    crossed_swords(wf(0, 9.95, Z2, 0), -8.0, -0.3, 7.2, 3.8, WINE)
    rug(-6.0, -1.0, 9.0, 7.0, WINE, GOLD, Z2)
    trusses((-7.0, 0.0, 7.0), -9.95, 9.95, MT - 1.0, 0.0, ridge - 1.3)
    lantern(M, -2.0, 0.0, MT - 0.9, 0.9)
    npc(-4.0, 2.5, Z2)


# =========================================================================================================================
# THE ARMOURY AND FORGE (north side, by the hall): a stone arms hall with counters and racks, the forge on its east gable
# with a great chimney, and an open arms shed in front with the anvil, quench trough and racks
# =========================================================================================================================
def build_armoury():
    part("Armoury", 7701, -34.8, 32.0, PI / 2)
    fl, MT, zb = 1.5, 17.0, -0.6
    OUT = rect(-16, -10.8, 16, 10.8)
    OPEN = [((-6, -10.8), "door", 6.0, fl, fl + 9.0, 2.0), ((2.2, -10.8), "win", 2.6, fl + 5.0, fl + 10.0, 1.4)] \
        + [((x, 10.8), "win", 3.4, fl + 6.0, fl + 11.0, 1.6) for x in (-10, 0, 10)] + [((-16, 0), "win", 3.4, fl + 6.0, fl + 11.0, 1.6)]
    base(OUT, zb, fl, floor="flags")
    stone_walls(OUT, OPEN, fl - 0.36, MT, big=4.6, courses=(2.0, 2.25, 2.5))
    cornice(OUT, MT)
    lining(OUT, OPEN, fl, MT - 0.3)
    A.roofing(M, 0, 0, MT + 0.6, 34.4, 24.0, 11, ORANGE, "x", 1.6, 1.2, LIME[0])
    REACH = 12.0 + 1.6
    ridge = roof_z(0, MT + 0.6, 11, REACH)
    heavy_dormer(-8.0, -10.8, MT + 0.6, 11, REACH, 0.0, 6.0, 5.0, ORANGE, LIME[2])
    sword_vane(-6.0, 0, ridge + 0.3, 1.0)
    # the forge chimney on the east gable
    rect_stack(16.8, -2.0, 20.2, 2.0, zb + 0.4, ridge + 4.0)
    A.use("Stone_Chimney")
    extrude(A.stonework, M, offset(rect(16.8, -2.0, 20.2, 2.0), 0.9), "z", zb, 3.0, LIMED[0])
    for z in (MT - 0.6, ridge - 3.0):
        extrude(A.stonework, M, offset(rect(16.8, -2.0, 20.2, 2.0), 0.55), "z", z, z + 0.6, TRIM[1])
    threshold(-6, -10.8, 6.0, fl)
    door_open(-6, -9.95, 5.8, 9.2, fl)
    stoop(-6, -12.2, 8.0, fl, zb, 1.6, 2, 1.4)
    hang_sign(M, -12.0, -12.3, 12.0, "shield")
    wall_banner("ArmouryFront", wf(0, -12.3, 0), -12.5, MT - 1.0, 2.6, 7.5)
    # inside: the forge hearth, counters, racks, armour, shields
    hearth(wf(15.15, 0, fl, -PI / 2), 0, 0.0, 8.0, 7.6, MT - 0.3 - fl)
    A.box(A.glow, M, (13.6, 0, fl + 1.2), (1.2, 4.4, 0.4), EMBER)
    anvil(wf(10.0, -2.0, fl, 0.2), A.piece("Station"))
    trough(10.5, 4.5, 4.4, 2.2, fl, 0.0)
    counter(-6.0, 3.0, 10.0, 2.6, fl, 0.0)
    for k in range(4):
        sword(M @ frame(-9.5 + k * 2.3, 2.6, fl + 4.2) @ Matrix.Rotation(PI / 2, 4, "Y"), 0, 0, 0, 3.0, LEATHER[k % 3])
    npc(-6.0, 5.6, fl)
    counter(4.0, 7.5, 6.0, 2.4, fl, PI)
    npc(4.0, 5.0, fl)
    endw = wf(-15.15, 0, fl, PI / 2)
    for x0, x1 in ((-9.9, -3.6), (3.6, 9.9)):
        weapon_wall(endw, x0, x1, 2.6, 9.6, "sasx")
    back = wf(0, 9.95, fl, 0)
    for x0, x1 in ((-6.4, -3.6), (3.6, 6.4)):
        weapon_wall(back, x0, x1, 2.6, 9.0, "ss")
    for k, x in enumerate((-13.5, -1.5)):
        armour_stand(x, -8.4, fl, PI, STEEL[k % 3], WINE)
    for k, y in enumerate((-6.5, -2.5)):
        armour_stand(-1.0 + 0 * k, y + 0.0, fl, PI / 2, STEEL[(k + 1) % 3], NAVY if k else WINE)
    for k, x in enumerate((-13.5, -6.5, 6.5, 13.5)):
        shield(back, x, 0, 13.6, 2.4, WINE if k % 2 == 0 else NAVY, "heater" if k % 2 else "round")
    big_crest(wf(9.0, -9.95, 0, PI), 0, fl + 10.0, 3.4)
    trusses((-8.0, 0.0, 8.0), -9.95, 9.95, MT - 1.0, 0.0, ridge - 1.4)
    chandelier(-6.0, 0.0, MT - 6.5, MT - 1.0, 2.6, 8)
    npc(8.0, -6.0, fl)
    # the open arms shed in front: paving, posts, a lean-to roof, a second forge, anvil, quench, grindstone, racks
    pad(3.6, -19.6, 16.4, -12.3, zb, 0.35)
    A.use("Stone_Walls", "Body_Frame")
    EY, ZE, RISE, RUN = -19.9, 9.5, 4.2, 7.6
    slope_roof(wf(10.0, EY, 0, 0), 14.2, RUN, ZE, RISE, ORANGE)

    def zr(y):
        return ZE + RISE * (y - EY) / RUN - 0.55
    for x in (4.0, 10.0, 16.0):
        top = zr(-19.1) - 0.9
        A.box(A.body, M, (x, -19.1, (0.35 + top) / 2), (1.0, 1.0, top - 0.35), OAK)
        A.box(A.stonework, M, (x, -19.1, 0.65), (1.6, 1.6, 0.6), LIMED[0], 0.1)
        for s in (-1, 1):
            if 3.5 < x + s * 2.0 < 16.5:
                A.beam(M, (x, -19.1, top - 2.4), (x + s * 2.0, -19.1, top - 0.05), 0.5, 0.5, OAK2, (0, -1, 0))
    A.box(A.body, M, (10.0, -19.1, zr(-19.1) - 0.5), (13.0, 1.1, 0.9), OAK)
    for k in range(6):
        x = 4.6 + k * 2.3
        A.beam(M, (x, -19.4, zr(-19.4) - 0.42), (x, -12.4, zr(-12.4) - 0.42), 0.5, 0.5, OAK2, (1, 0, 0))
    A.use("Stone_Base")
    A.box(A.stonework, M, (14.6, -15.0, 0.35 + 1.4), (3.2, 3.2, 2.8), LIME[2], 0.12)
    A.box(A.glow, M, (14.6, -15.0, 3.25), (2.2, 2.2, 0.2), EMBER)
    A.tube(A.props, M, 14.6, -15.0, 6.0, 8.6, 1.6, 0.6, IRON, 4)
    A.box(A.props, M, (14.6, -15.0, 9.6), (0.8, 0.8, 2.0), IRON)
    A.box(A.props, M, (12.4, -15.0, 2.6), (1.0, 2.2, 1.0), LEATHER[0])
    anvil(wf(9.8, -16.2, 0.35, 0.4), A.piece("Station"))
    trough(6.0, -14.4, 3.6, 2.0, 0.35, 0.0)
    grindstone(5.0, -17.6, 0.35, PI / 2)
    tool_wall(wf(0, -12.3, 0.35, 0), 5.6, 12.4, 3.0, 8.0)
    npc(9.8, -13.6, 0.35)
    sword_rack(10.0, -24.0, 0.0, 0.0, 6, 7.0)
    sword_rack(-2.0, -15.5, PI / 2, 0.0, 4, 5.0, spears=True)
    A.barrel(wf(1.6, -20.0, 0), 0, 0, 1.2, 3.0, 0.0)
    A.crate(wf(-1.4, -21.0, 0), 0, 0, 2.4, 0.0)


# =========================================================================================================================
# THE STABLES (south side, by the paddock): a stone-backed stable under an orange roof, open to the yard on timber posts,
# five roomy stalls, a hay loft, tack and saddle racks, a farrier corner
# =========================================================================================================================
def build_stables():
    part("Stables", 7801, 34.0, -58.2, -PI / 2)
    fl, MT, zb = 0.6, 11.0, -0.6
    OUT = rect(-13, -10.8, 13, 10.8)
    OPEN = [((x, 10.8), "win", 2.4, fl + 5.5, fl + 8.0, 1.4) for x in (-9, 0, 9)] + [((-13, -4.0), "door", 5.0, fl, fl + 8.0, 1.8)]
    base(OUT, zb, fl, floor="flags")
    A.use("Stone_Walls", "Body_Frame")
    walls(OUT, OPEN, fl - 0.36, MT, big=3.4, courses=(1.75, 2.0, 2.25), edges={1, 2, 3})
    linings(OUT, OPEN, fl, MT - 0.3, PLASTER_IN, edges={1, 2, 3}, inset=0.85, wains=False)
    ring(A.stonework, OUT, 0.85, 1.75, MT - 0.5, MT, LIMED, skip=(0,))
    A.roofing(M, 0, 0.45, MT + 0.6, 26.4, 23.6, 8.5, ORANGE, "x", 1.6, 1.2, LIME[0])
    ridge = roof_z(0, MT + 0.6, 8.5, 11.8 + 1.6)
    sword_vane(0, 0.45, ridge + 0.3, 0.0)
    A.box(A.roof, M, (0, 0.45, ridge + 0.9), (3.0, 3.0, 2.0), OAK2)
    A.tube(A.roof, M, 0, 0.45, ridge + 1.9, ridge + 3.6, 2.4, 0.3, ORANGE[0], 4)
    # the open front: posts, a front beam, brackets
    A.use("Stone_Walls", "Body_Frame")
    for x in (-12.4, -6.2, 0.0, 6.2, 12.4):
        A.box(A.stonework, M, (x, -10.2, fl + 0.3), (1.6, 1.6, 0.6), LIMED[0], 0.1)
        A.box(A.body, M, (x, -10.2, (fl + 0.6 + MT - 0.5) / 2), (1.0, 1.0, MT - 0.5 - fl - 0.6), OAK)
        for s in (-1, 1):
            if -12.9 < x + s * 2.2 < 12.9:
                A.beam(M, (x, -10.2, MT - 3.0), (x + s * 2.2, -10.2, MT - 0.9), 0.5, 0.5, OAK2, (0, -1, 0))
    A.box(A.body, M, (0, -10.2, MT - 0.1), (26.0, 1.2, 1.0), OAK)
    # four stalls along the back wall, each its own Stall piece
    xs = [-13 + 0.85 + k * (24.3 / 4) for k in range(5)]
    for k in range(4):
        g = A.piece("Stall")
        x0, x1 = xs[k], xs[k + 1]
        cx = (x0 + x1) / 2
        A.box(g, M, (cx, 5.2, fl + 0.06), (x1 - x0 - 0.5, 9.2, 0.12), STRAW[0])
        if k < 3:
            A.box(g, M, (x1, 5.2, fl + 2.6), (0.45, 9.4, 5.2), OAK2)
            A.box(g, M, (x1, 5.2, fl + 5.4), (0.65, 9.6, 0.4), OAK)
            A.box(g, M, (x1, 0.4, fl + 3.4), (0.7, 0.7, 6.8), OAK)
            for z in (1.4, 3.6):
                A.box(A.props, M, (x1 + 0.25, 5.2, fl + z), (0.06, 9.0, 0.25), IRON)
        A.box(g, M, (cx, 9.0, fl + 3.0), (x1 - x0 - 1.4, 1.4, 1.0), LIGHTWOOD)
        A.box(g, M, (cx, 9.0, fl + 1.25), (x1 - x0 - 1.8, 0.9, 2.5), OAK2)
        for j in range(3):
            A.props.blob(W(cx - 1.2 + j * 1.2, 9.0, fl + 3.7), 0.55, STRAW[j % 2], 0.6)
        A.tube(A.props, M, x0 + 1.2, 7.6, fl, fl + 1.3, 0.6, 0.7, LIGHTWOOD, 8)
        A.box(A.props, M, (cx, 0.6, fl + 3.8), (x1 - x0 - 1.2, 0.3, 0.4), OAK2)
        A.box(A.props, M, (cx, 0.6, fl + 4.25), (1.6, 0.12, 0.8), WINE)
    # the hay loft over the stalls, with bales and a ladder
    deck(-12.15, 1.0, 12.15, 9.95, 8.3)
    for k, x in enumerate((-9.4, -5.8, -2.2, 4.6, 8.2)):
        hay_bale(x, 6.0, 8.3, 0.0)
        if k % 2 == 0:
            hay_bale(x + 0.4, 6.2, 9.9, 0.1)
    rail_run((-12.0, 1.2), (12.0, 1.2), 8.3)
    lf = wf(10.8, -0.4, fl, 0.0)
    for s in (-1, 1):
        A.beam(lf, (s * 0.9, 0.0, 0.0), (s * 0.9, 1.6, 8.6), 0.3, 0.3, OAK, (1, 0, 0), A.R["Body_Interior"])
    for k in range(7):
        t = (k + 0.5) / 7
        A.box(A.R["Body_Interior"], lf, (0, 1.6 * t, 8.6 * t), (1.8, 0.25, 0.25), OAK2)
    # tack: saddle racks and bridles on the east end wall, feed bins and sacks on the west, the farrier corner
    tw = wf(12.15, -5.0, fl, -PI / 2)
    for k in range(3):
        saddle(tw, -2.5 + k * 2.6, 4.2)
        A.box(A.props, tw, (-2.5 + k * 2.6, -0.3, 7.4), (0.3, 0.6, 0.3), IRON)
        A.box(A.props, tw, (-2.5 + k * 2.6, -0.55, 6.4), (0.12, 0.12, 2.0), LEATHER[k % 3])
    chest(-10.2, -0.6, fl, PI / 2, 3.0, 2.0, OAK2)
    for k, y in enumerate((-7.0, -5.6, -8.2)):
        sack(M, -11.2 + 0.6 * k, y, fl, 0.9, ROPE)
    anvil(wf(6.6, -6.0, fl, 0.3), A.piece("Station"))
    brazier(9.8, -7.6, fl)
    sf = wf(4.6, -9.4, fl, 0.0)
    A.box(A.props, sf, (0, 0, 2.6), (3.0, 0.3, 0.3), OAK)
    for k in range(5):
        A.tube(A.props, sf @ frame(-1.2 + k * 0.6, -0.2, 2.2) @ Matrix.Rotation(PI / 2, 4, "X"), 0, 0, -0.06, 0.06, 0.35, 0.25, IRON, 8)
    stool(3.0, -6.4, fl)
    for k, x in enumerate((-9.0, 0.0, 9.0)):
        lantern(M, x, -3.0, MT - 0.8, 0.8)
    wall_banner("StablesEnd", wf(-14.45, 4.0, 0, -PI / 2), 0, 9.8, 2.4, 6.0)
    npc(-6.0, -5.0, fl)
    npc(8.0, -3.0, fl)
    npc(2.0, -12.6, 0.0)


# =========================================================================================================================
# THE TRAINEE QUARTERS (south side): a two-storey stone dormitory, beds in long rows on both floors
# =========================================================================================================================
def build_trainees():
    part("Trainees", 7901, 34.8, -2.5, -PI / 2)
    fl, MT, zb, Z2 = 1.5, 24.5, -0.6, 14.3
    OUT = rect(-18, -10.8, 18, 10.8)

    def g_(x, y, z, w=3.4):
        return ((x, y), "win", w, z, z + 4.5, 1.6)
    OPEN = [((x, -10.8), "door", 5.0, fl, fl + 8.0, 1.8) for x in (-6, 10)] + [g_(-15, -10.8, fl + 3.5), g_(2, -10.8, fl + 3.5)] \
        + [g_(x, -10.8, Z2 + 2.5) for x in (-15, -7.5, 0, 7.5, 15)] + [g_(x, 10.8, z) for x in (-14, -5, 4, 13) for z in (fl + 4.0, Z2 + 2.5)] \
        + [g_(-18, 0, Z2 + 2.5), g_(18, 0, Z2 + 2.5)]
    base(OUT, zb, fl, floor="planks")
    stone_walls(OUT, OPEN, fl - 0.36, MT, big=4.6, courses=(2.0, 2.25, 2.5))
    cornice(OUT, MT)
    lining(OUT, OPEN, fl, MT - 0.3)
    A.use("Stone_Walls")
    ring(A.stonework, OUT, 0.9, 1.6, Z2 - 0.6, Z2 + 0.1, TRIM)
    deck(-17.15, -9.95, 17.15, 9.95, Z2, [(13.2, -9.3, 17.15, 8.3)])
    A.roofing(M, 0, 0, MT + 0.6, 38.4, 24.0, 11, ORANGE, "x", 1.6, 1.2, LIME[0])
    REACH = 12.0 + 1.6
    ridge = roof_z(0, MT + 0.6, 11, REACH)
    for x in (-10.5, 0.0, 10.5):
        heavy_dormer(x, -10.8, MT + 0.6, 11, REACH, 0.0, 5.6, 4.6, ORANGE, LIME[2])
    sword_vane(0, 0, ridge + 0.3, -0.5)
    for x in (-6, 10):
        threshold(x, -10.8, 5.0, fl)
        door_open(x, -9.95, 4.8, 7.8, fl)
        stoop(x, -12.2, 7.0, fl, zb, 1.6, 2, 1.4)
    Ff = Face(OUT[0], OUT[1])
    for x in (-10.5, 5.5, 13.6):
        wall_lantern(Ff.f, Ff.lx((x, -10.8)), 7.0, 3.2)
    for k, x in enumerate((-11.25, 3.75, 11.25)):
        wall_banner(f"TraineesFront{k + 1}", wf(0, -12.3, 0), x, MT - 1.5, 2.4, 7.0)
    stair(15.2, -9.0, fl, Z2, 3.6, "+y", 11, 1.55, -1)
    beds = (-14.4, -8.1, -1.8, 4.5, 10.8)
    for z in (fl, Z2):
        for k, x in enumerate(beds):
            bed(x, 5.3, z, 0.0, 4.8, 8.4, (WINE, NAVY)[(k + (z > 5)) % 2])
            chest(x, 0.2, z, 0.0, 3.4, 2.0)
        for x in (-12.25, -5.75, 0.75, 7.25):
            crossed_swords(wf(0, 9.95, z, 0), x, -0.3, 7.6, 3.0, WINE)
    # ground: armour along the front wall, a weapon wall on the west end, a table under the lantern
    for k, x in enumerate((-12.0, 4.0)):
        armour_stand(x, -8.6, fl, PI, STEEL[k % 3], WINE)
    weapon_wall(wf(-17.15, 0, fl, PI / 2), -8.6, 8.6, 2.6, 9.4, "sasxs")
    rug(-2.0, -4.8, 22.0, 4.2, WINE, GOLD, fl)
    chandelier(-4.0, -3.0, 9.0, Z2 - 1.4, 2.4, 8)
    npc(-4.0, -5.0, fl)
    npc(8.0, -4.0, fl)
    # upper: wardrobes and armour along the front wall, the stair rail
    A.use("Stone_Base", "Body_Interior")
    rail_run((13.2, -9.3), (13.2, 8.3), Z2)
    for x in (-11.25, 3.75):
        wardrobe(x, -8.5, Z2, PI, 4.4, 2.2, 7.2)
    for k, x in enumerate((-3.75, 11.25)):
        armour_stand(x, -8.6, Z2, PI, STEEL[(k + 1) % 3], NAVY)
    rug(-2.0, -4.8, 22.0, 4.2, NAVY, GOLD, Z2)
    trusses((-12.0, -4.0, 4.0, 12.0), -9.95, 9.95, MT - 1.0, 0.0, ridge - 1.3)
    for x in (-10.0, 0.0, 10.0):
        lantern(M, x, -3.0, MT - 0.9, 0.9)
    npc(-6.0, -4.0, Z2)
    npc(8.0, -5.0, Z2)


# =========================================================================================================================
# THE MESS HALL (south side, by the training hall): one long table with benches, the instructors' high table, the kitchen
# hearth with a cauldron, a serving counter and the kitchen run
# =========================================================================================================================
def build_mess():
    part("MessHall", 7951, 34.8, 33.6, -PI / 2)
    fl, MT, zb = 1.5, 16.0, -0.6
    OUT = rect(-14, -10.8, 14, 10.8)
    OPEN = [((0, -10.8), "door", 6.0, fl, fl + 9.0, 2.0)] + [((x, -10.8), "win", 3.0, fl + 5.0, fl + 10.0, 1.5) for x in (-9.5, 9.5)] \
        + [((x, 10.8), "win", 3.4, fl + 5.5, fl + 10.0, 1.6) for x in (-9, 0, 9)] + [((-14, 0), "arch", 4.4, fl + 5.0, fl + 12.0, 1.6)]
    base(OUT, zb, fl, floor="flags")
    stone_walls(OUT, OPEN, fl - 0.36, MT, big=4.6, courses=(2.0, 2.25, 2.5))
    cornice(OUT, MT)
    lining(OUT, OPEN, fl, MT - 0.3)
    A.roofing(M, 0, 0, MT + 0.6, 28.4, 24.0, 11, ORANGE, "x", 1.6, 1.2, LIME[0])
    REACH = 12.0 + 1.6
    ridge = roof_z(0, MT + 0.6, 11, REACH)
    for x in (-6.0, 6.0):
        heavy_dormer(x, -10.8, MT + 0.6, 11, REACH, 0.0, 5.6, 4.6, ORANGE, LIME[2])
    A.use("Stone_Walls", "Body_Frame")
    A.box(A.body, M, (0, 0, ridge + 1.0), (3.2, 3.2, 2.4), OAK2)
    A.tube(A.roof, M, 0, 0, ridge + 2.2, ridge + 4.0, 2.6, 0.3, ORANGE[1], 4)
    sword_vane(0, 0, ridge + 4.0, 0.0)
    rect_stack(10.6, -1.6, 13.0, 1.6, MT - 1.0, ridge + 2.0)
    threshold(0, -10.8, 6.0, fl)
    door_open(0, -9.95, 5.8, 9.2, fl)
    stoop(0, -12.2, 8.0, fl, zb, 1.6, 2, 1.4)
    hang_sign(M, 5.6, -12.3, 12.0, "shield")
    for x in (-5.2, 5.2):
        wall_banner(f"MessFront{'A' if x < 0 else 'B'}", wf(0, -12.3, 0), x, MT - 0.5, 2.2, 6.0)
    # kitchen end
    hearth(wf(13.15, 0, fl, -PI / 2), 0, 0.0, 8.0, 7.6, MT - 0.3 - fl)
    A.tube(A.props, M, 11.2, 0, fl + 0.4, fl + 2.6, 1.5, 1.7, IRON, 12)
    A.tube(A.props, M, 11.2, 0, fl + 2.6, fl + 2.7, 1.45, 1.45, TERRA[1], 12)
    A.beam(M, (11.0, 0.4, fl + 2.6), (10.0, 1.2, fl + 4.4), 0.2, 0.2, LIGHTWOOD, (0, 0, 1), A.props)
    kitchen(wf(0, 9.95, fl, 0), 4.8, 12.8, fl, False)
    counter(7.4, -3.2, 8.0, 2.4, fl, -PI / 2)
    for k in range(4):
        A.tube(A.props, M, 7.4, -6.2 + k * 2.0, fl + 4.0, fl + 4.5, 0.6, 0.6, TRIM[k % 2], 10)
    npc(9.6, -3.2, fl)
    npc(10.0, 4.0, fl)
    for x, y in ((12.2, -8.0), (12.2, -5.6)):
        barrel(x, y, fl, 1.1, 2.8)
    sack(M, 9.8, -8.6, fl, 0.9, ROPE)
    # the long table and benches
    table(-1.0, -1.0, fl, 12.0, 3.6, 0.0, 3.2, LINEN)
    for y in (-3.9, 1.9):
        bench_seat(-1.0, y, 11.0, fl, 0.0)
    for k in range(6):
        A.tube(A.props, M, -5.8 + k * 1.9, -1.6 + 1.2 * (k % 2), fl + 3.2, fl + 3.4, 0.6, 0.6, TRIM[k % 2], 10)
        A.tube(A.props, M, -5.2 + k * 1.9, -0.4 - 1.0 * (k % 2), fl + 3.2, fl + 3.9, 0.35, 0.3, (IRON, TERRA[1])[k % 2], 8)
    # the instructors' high table on a dais
    A.use("Stone_Base", "Body_Interior")
    A.box(A.R["Body_Interior"], M, (-11.2, -1.0, fl + 0.4), (3.8, 15.0, 0.8), OAK2)
    table(-10.5, -1.0, fl + 0.8, 2.8, 10.0, 0.0, 3.2, WINE)
    for y in (-4.5, -1.0, 2.5):
        chair(-12.3, y, fl + 0.8, PI / 2)
    big_crest(wf(-13.15, 0, 0, PI / 2), 0, fl + 13.8, 3.0)
    for k, x in enumerate((-4.5, 4.5)):
        wall_banner(f"MessBack{k + 1}", wf(0, 9.95, 0, 0), x, fl + 12.5, 2.4, 6.5)
    trusses((-7.0, 0.0, 7.0), -9.95, 9.95, MT - 1.0, 0.0, ridge - 1.4)
    for x in (-7.0, 7.0):
        chandelier(x, -1.0, MT - 6.0, MT - 1.0, 2.6, 8)
    npc(-1.0, -6.0, fl)
    npc(-4.0, 4.0, fl)
