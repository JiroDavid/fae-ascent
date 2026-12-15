"""#13 Hall of Records (civic.py): a tall library hall with its gable to the street, a projecting portal with a rose
window, two round stair turrets under teal cones, stepped buttresses and a glazed lantern on the ridge.
Inside: one hall 25 clear under open timber trusses, a U-shaped gallery of bookcases on posts (stair up the front-west
corner), shelf stacks with window alcoves under the side galleries, two long reading tables, the catalogue desk with
the card cabinets behind it and a returns desk by the door."""

R_FL, R_MT, R_CEIL = 1.6, 28.0, 26.6
R_GAL = 13.6
ROSE_Z, ROSE_R = 20.0, 4.4
R_OUT = [(-27, -20), (-19, -20), (-19, -15), (-8, -15), (-8, -18), (8, -18), (8, -15), (19, -15), (19, -20), (27, -20), (27, 19), (-27, 19)]
R_ROOM = [(-25, -13), (25, -13), (25, 17), (-25, 17)]
R_OPEN = [((0, -18), "door", 6.5, 1.02, 10.27, 2.2), ((0, -18), "rose", 2 * ROSE_R + 0.6, ROSE_Z - ROSE_R - 0.3, ROSE_Z, 0.0),
          ((-13.5, -15), "arch", 3.6, 6.02, 16.52, 1.8), ((13.5, -15), "arch", 3.6, 6.02, 16.52, 1.8),
          ((-23, -20), "arch", 2.4, 17.02, 21.02, 1.4), ((23, -20), "arch", 2.4, 17.02, 21.02, 1.4)] \
    + [((sx * 27, y), "arch", w, s, sp, r) for sx in (-1, 1) for y in (-7.5, 2.0, 11.5)
       for w, s, sp, r in ((2.8, 4.02, 8.52, 1.4), (3.4, 15.52, 23.02, 1.6))] \
    + [((x, 19), "arch", 3.4, 15.52, 23.02, 1.6) for x in (-16, -6, 6, 16)] \
    + [((x, 19), "arch", 2.8, 4.02, 8.52, 1.4) for x in (-20, 20)]


def rec_buttress(f, x, deep=2.6):
    g = f @ frame(x, 0, 0)
    tiers = ((2.6, deep, -0.5, 8.52, 1.0, deep * 0.62), (2.2, deep * 0.62, 9.52, 17.27, 1.0, deep * 0.3), (1.8, deep * 0.3, 18.27, 24.02, 1.2, 0.0))
    for i, (wid, dep, z0, z1, rise, nxt) in enumerate(tiers):
        A.box(A.stonework, g, (0, -dep / 2 + 0.0, (z0 + z1) / 2), (wid, dep + 2.4, z1 - z0), LIME[(i + 2) % 5], 0.12)
        prof = [(-dep - 1.2, z1), (1.2, z1), (1.2, z1 + rise), (-nxt - 1.2, z1 + rise)]
        extrude(A.stonework, g, prof, "x", -wid / 2, wid / 2, TRIM[i % 2])
    A.box(A.props, g, (0, -1.6, 24.6), (0.5, 0.5, 1.1), GOLD)


def rose(f, x, y):
    """A rose window centred at (x, ROSE_Z) on a face frame (local -y outward); the masonry hole comes from R_OPEN."""
    extrude(A.glow, f, circle(x, ROSE_Z, ROSE_R + 0.3, 24), "y", 0.12, 0.24, GLOW)
    n = 20
    for k in range(n):
        t = 2 * PI * (k + 0.5) / n
        A.box(A.stonework, f, (x + math.cos(t) * (ROSE_R + 0.8), y - 0.05, ROSE_Z + math.sin(t) * (ROSE_R + 0.8)), (1.5, 1.9 + 0.2 * (k % 2), 1.7),
              rng.choice(LIME), 0.1, Matrix.Rotation(PI / 2 - t, 3, "Y"))
    for k in range(8):
        t = 2 * PI * k / 8
        A.box(A.stonework, f, (x + math.cos(t) * ROSE_R / 2, -0.1 - 0.013 * k, ROSE_Z + math.sin(t) * ROSE_R / 2), (ROSE_R, 0.45 + 0.031 * k, 0.4), TRIM[0], 0.0,
              Matrix.Rotation(-t, 3, "Y"))
    extrude(A.stonework, f, circle(x, ROSE_Z, ROSE_R * 0.55, 16), "y", -0.05, 0.08, TRIM[1])
    extrude(A.stonework, f, circle(x, ROSE_Z, ROSE_R * 0.42, 16), "y", -0.6, -0.05, TRIM[0])
    extrude(A.props, f, star(x, ROSE_Z, 1.2, 0.5, 8), "y", -0.8, -0.6, GOLD)


def records_shell():
    A.use("Stone_Base")
    extrude(A.stonework, M, offset(R_OUT, 2.0), "z", -1.5, 0.4, LIMED[0])
    extrude(A.stonework, M, offset(R_OUT, 1.2), "z", -1.0, 1.15, LIMED[1])
    A.use("Stone_Walls")
    edge_of = cut_walls(R_OUT, R_OPEN, 1.0, R_MT, 3.4, (1.5, 1.75, 2.0, 2.25), LIME,
                        quoin_size={(-8, -18): (1.8, 1.3), (8, -18): (1.8, 1.3), (-19, -20): (1.8, 1.3), (19, -20): (1.8, 1.3),
                                    (-27, -20): (2.0, 1.4), (27, -20): (2.0, 1.4)})
    rose(Face(R_OUT[4], R_OUT[5]).f, 0.0, -0.9)
    for i, pts in ((9, ((27, -2.75), (27, 6.75))), (11, ((-27, -2.75), (-27, 6.75))), (10, ((0, 19), (11, 19), (-11, 19)))):
        Fb = Face(R_OUT[i], R_OUT[(i + 1) % len(R_OUT)])
        for p in pts:
            rec_buttress(Fb.f, Fb.lx(p))
    ring(A.stonework, R_OUT, 1.4, 2.4, R_MT - 1.2, R_MT - 0.5, LIMED)
    for i in range(len(R_OUT)):
        Fc = Face(R_OUT[i], R_OUT[(i + 1) % len(R_OUT)])
        k = int(Fc.L // 1.6)
        for j in range(k):
            A.box(A.stonework, Fc.f, (-Fc.L / 2 + (j + 0.5) * Fc.L / k, -2.0, R_MT - 1.55), (0.7, 1.2, 0.7), TRIM[j % 2])
    ring(A.stonework, R_OUT, -0.3, 2.7, R_MT - 0.5, R_MT + 0.6, TRIM)
    # cores: the turret bases and the portal (with the door passage through it, glass of the rose in front)
    for s in (-1, 1):
        A.box(A.stonework, M, (s * 23.0, -17.45, 14.5), (7.6, 4.5, 27.0), CORE_C)
        A.box(A.stonework, M, (s * 5.55, -16.15, 14.5), (4.1, 2.9, 27.0), CORE_C)
    A.box(A.stonework, M, (0, -16.15, (13.9 + 27.9) / 2), (7.0, 2.9, 27.9 - 13.9), CORE_C)
    return edge_of


def records_upper():
    A.use("Stone_Walls", "Body_Upper")
    A.roofing(M, 0, 2.0, R_MT + 0.6, 54.0, 34.0, 13.0, GREEN_ROOF, "y", 1.8, 1.2, LIME[0])
    # the portal coping with a gold open book, three lancets in the front gable
    A.box(A.stonework, M, (0, -16.55, R_MT + 0.95), (17.4, 3.5, 0.7), TRIM[1], 0.1)
    A.box(A.stonework, M, (0, -17.2, R_MT + 2.0), (4.0, 1.6, 1.4), LIME[2], 0.1)
    bf = M @ frame(0, -18.05, 0)
    for s in (-1, 1):
        extrude(A.props, bf, [(0, R_MT + 2.8), (s * 1.6, R_MT + 3.3), (s * 1.6, R_MT + 5.3), (0, R_MT + 4.8)], "y", -0.2, 0.2, GOLD)
    A.box(A.props, bf, (0, 0.0, R_MT + 4.05), (0.3, 0.5, 2.2), NAVY)
    gf = M @ frame(0, -15.0, 0)
    for k, x in enumerate((-2.6, 0.0, 2.6)):
        z0, top = R_MT + 4.2, R_MT + (8.2 if k == 1 else 7.2)
        extrude(A.glow, gf, [(x - 0.7, z0), (x + 0.7, z0), (x + 0.7, top), (x, top + 0.8), (x - 0.7, top)], "y", -0.3, -0.1, GLOW)
        for s in (-1, 1):
            A.box(A.stonework, gf, (x + s * 1.0, -0.55, (z0 - 0.2 + top + 0.4) / 2), (0.6, 0.9, top - z0 + 0.6), TRIM[0])
        A.box(A.stonework, gf, (x, -0.55, z0 - 0.35), (2.6, 1.0, 0.5), TRIM[1])
    # round stair turrets on the front corners: coursed drums, slit windows, a corbel ring and teal cones
    for s in (-1, 1):
        cx, cy = s * 23.0, -16.0
        z, k = R_MT + 0.6, 0
        while z < 37.4:
            h = min(1.8, 37.4 - z)
            A.tube(A.stonework, M, cx, cy, z, z + h - 0.08, 4.1 + 0.08 * (k % 2), 4.1 + 0.08 * (k % 2), rng.choice(LIME), 16)
            z += h
            k += 1
        for j in range(4):
            t = -PI / 2 + s * (j - 1.0) * 0.9
            A.box(A.glow, M, (cx + math.cos(t) * 4.12, cy + math.sin(t) * 4.12, 33.2), (0.5, 0.6, 2.6), GLOW, 0.0, Matrix.Rotation(t, 3, "Z"))
            A.box(A.stonework, M, (cx + math.cos(t) * 4.2, cy + math.sin(t) * 4.2, 34.75), (0.6, 1.3, 0.5), TRIM[0], 0.0, Matrix.Rotation(t, 3, "Z"))
        for j in range(12):
            t = 2 * PI * (j + 0.5) / 12
            A.box(A.stonework, M, (cx + math.cos(t) * 4.35, cy + math.sin(t) * 4.35, 37.0), (1.0, 1.0, 0.9), TRIM[j % 2], 0.0, Matrix.Rotation(t, 3, "Z"))
        A.tube(A.stonework, M, cx, cy, 37.45, 38.3, 4.7, 4.8, TRIM[1], 16)
        A.cone(M, cx, cy, 38.3, 5.2, 7.4, TEAL, 7, 20, False)
    # the glazed lantern on the ridge
    A.tube(A.stonework, M, 0, 2.0, 36.5, 40.4, 3.3, 3.3, LIME[2], 8)
    A.tube(A.stonework, M, 0, 2.0, 40.4, 41.0, 3.7, 3.7, TRIM[0], 8)
    for k in range(8):
        t = 2 * PI * k / 8
        A.box(A.props, M, (math.cos(t) * 3.05, 2.0 + math.sin(t) * 3.05, 42.6), (0.5, 0.5, 3.2), TRIM[1], 0.0, Matrix.Rotation(t, 3, "Z"))
        t2 = t + PI / 8
        A.box(A.glow, M, (math.cos(t2) * 2.75, 2.0 + math.sin(t2) * 2.75, 42.6), (0.25, 2.0, 3.0), GLOW, 0.0, Matrix.Rotation(t2, 3, "Z"))
    A.tube(A.stonework, M, 0, 2.0, 44.2, 44.8, 3.75, 3.75, TRIM[0], 8)
    A.tube(A.roof, M, 0, 2.0, 44.8, 47.4, 3.4, 0.35, TEAL[0], 8)
    A.props.blob(M @ Vector((0, 2.0, 47.8)), 0.5, GOLD)
    A.stack(M, 15.0, 14.0, 33.0, 40.0, 2.8)


def records_front():
    A.use("Stone_Base", "Body_Upper")
    A.box(A.stonework, M, (0, -19.5, 0.3), (14.0, 3.0, 2.6), TRIM[1], 0.12)
    A.box(A.stonework, M, (0, -21.9, -0.1), (16.0, 1.8, 1.8), LIMED[0], 0.12)
    A.box(A.stonework, M, (0, -15.5, 0.3), (6.5, 5.0, 2.6), TRIM[0])
    for s, nm in ((-1, "TurretWest"), (1, "TurretEast")):
        banner(nm, M, s * 23.0, -22.0, 15.0, 3.2, 7.0)
        lamp_post(M, s * 12.0, -21.2, 10.5)
        planter(M, s * 14.6, -18.6, 3.4, 2.4, 1.8)
        A.ivy(Face(R_OUT[10], R_OUT[11]).f @ frame(0, -1.6, 0), s * 16.0, 1.0, 2.5, 11.0, 26)
    # a hanging sign with an open book beside the portal
    A.box(A.props, M, (9.6, -16.95, 12.6), (0.6, 0.6, 1.8), IRON)
    A.box(A.props, M, (9.6, -18.4, 13.3), (0.25, 3.2, 0.25), IRON)
    for y in (-18.4, -20.0):
        A.box(A.props, M, (9.6, y, 12.55), (0.1, 0.1, 1.3), IRON)
    A.box(A.props, M, (9.6, -19.2, 11.0), (0.3, 2.0, 1.8), NAVY)
    for s in (-1, 1):
        A.box(A.props, M, (9.6 + s * 0.2, -19.2, 11.0), (0.1, 1.4, 1.1), PAPER[0])
        A.box(A.props, M, (9.6 + s * 0.27, -19.2, 11.0), (0.06, 0.12, 1.2), GOLD)


def gallery_edge(a, b, z):
    """Fascia, balusters and rails along one open edge of the gallery from a to b."""
    a, b = Vector(a), Vector(b)
    L = (b - a).length
    u = (b - a) / L
    f = M @ frame((a.x + b.x) / 2, (a.y + b.y) / 2, 0, math.atan2(u.y, u.x))
    A.box(A.body, f, (0, 0, z - 0.45), (L, 0.6, 1.3), OAK)
    n = max(1, int(L / 2.2))
    for k in range(n + 1):
        A.box(A.body, f, (-L / 2 + 0.2 + k * (L - 0.4) / n, 0.1, z + 1.5), (0.35, 0.35, 3.0), OAK)
    A.box(A.body, f, (0, 0.1, z + 3.12), (L, 0.5, 0.45), OAK2)
    A.box(A.body, f, (0, 0.1, z + 0.55), (L, 0.3, 0.3), OAK2)


def records_interior(edge_of):
    A.use("Stone_Base", "Body_Interior")
    # plank floor in staggered boards
    x, i = -25.0, 0
    while x < 24.99:
        y = -13.0 - (i % 3) * 3.3
        while y < 17.0:
            ya, yb = max(y, -13.0), min(y + 9.9, 17.0)
            if yb - ya > 0.4:
                A.box(A.body, M, (x + 0.625, (ya + yb) / 2, R_FL - 0.15), (1.17, yb - ya - 0.08, 0.3), (LIGHTWOOD, OAK2, TIMBER)[(i + int(y)) % 3])
            y += 9.9
        x += 1.25
        i += 1
    linings(R_OUT, R_ROOM, R_OPEN, edge_of, R_FL, R_CEIL, 4.4, (2.0, 5.0))
    ring(A.body, R_ROOM, -0.5, 0.0, R_CEIL - 0.7, R_CEIL, [OAK])
    # the rose window seen from inside
    rf = Face(R_ROOM[0], R_ROOM[1]).f
    extrude(A.glow, rf, circle(0, ROSE_Z, ROSE_R + 0.3, 24), "y", -1.6, -1.45, GLOW)
    for k in range(8):
        t = 2 * PI * k / 8
        A.box(A.body, rf, (math.cos(t) * ROSE_R * 0.7, -1.15, ROSE_Z + math.sin(t) * ROSE_R * 0.7), (ROSE_R * 0.65, 0.3, 0.35), OAK2, 0.0, Matrix.Rotation(-t, 3, "Y"))
    extrude(A.body, rf, circle(0, ROSE_Z, ROSE_R * 0.42, 12), "y", -1.4, -0.95, OAK)
    for k in range(16):
        t = 2 * PI * (k + 0.5) / 16
        A.box(A.body, rf, (math.cos(t) * (ROSE_R + 0.9), 0.15, ROSE_Z + math.sin(t) * (ROSE_R + 0.9)), (1.9, 0.4, 0.9), TRIM[k % 2], 0.0,
              Matrix.Rotation(PI / 2 - t, 3, "Y"))
    # ceiling with open trusses on carved corbels, purlins, and the glowing well under the lantern
    A.box(A.body, M, (0, 2.0, R_CEIL + 0.5), (50.0, 30.0, 1.0), PLASTER_IN)
    for y in (-12.0, -2.75, 6.75, 16.0):
        A.box(A.body, M, (0, y, 24.4), (48.6, 1.1, 1.0), OAK2)
        A.box(A.body, M, (0, y, 25.1), (0.9, 0.9, 3.0), OAK)
        for s in (-1, 1):
            A.box(A.body, M, (s * 24.45, y, 23.4), (0.9, 1.0, 2.1), OAK)
            A.box(A.stonework, M, (s * 24.4, y, 22.0), (1.3, 1.6, 0.9), TRIM[0], 0.1)
            A.beam(M, (s * 24.3, y, 22.6), (s * 18.0, y, 24.2), 0.7, 0.75, OAK2, (0, 1, 0), A.body)
            A.beam(M, (s * 0.4, y, 24.7), (s * 9.0, y, 26.2), 0.6, 0.65, OAK2, (0, 1, 0), A.body)
    for x in (-15.0, -7.0, 7.0, 15.0):
        A.box(A.body, M, (x, 2.0, 25.9), (0.8, 28.8, 0.8), OAK)
    extrude(A.glow, M, circle(0, 2.0, 3.0, 8, PI / 8), "z", R_CEIL - 0.08, R_CEIL - 0.02, GLOW)
    extrude(A.props, M, circle(0, 2.0, 3.6, 8, PI / 8), "z", R_CEIL - 0.25, R_CEIL - 0.1, GOLD)
    # the U gallery on posts, its fascia and railing (open where the stair arrives)
    for cx, cy, w, d in ((-22.0, 2.0, 6.0, 30.0), (22.0, 2.0, 6.0, 30.0), (0.0, 14.5, 38.0, 5.0)):
        A.box(A.body, M, (cx, cy, R_GAL - 0.35), (w, d, 0.7), OAK2)
    gallery_edge((-19.0, -8.0), (-19.0, 11.7), R_GAL)
    gallery_edge((-19.3, 12.0), (19.3, 12.0), R_GAL + 0.03)
    gallery_edge((19.0, 11.7), (19.0, -13.0), R_GAL + 0.06)
    posts = [(-19.5, y) for y in (-2.75, 6.75)] + [(19.5, y) for y in (-12.0, -2.75, 6.75)] + [(x, 12.5) for x in (-9.5, 9.5)]
    for x, y in posts:
        A.box(A.body, M, (x, y, (R_FL - 0.1 + R_GAL - 0.7) / 2), (1.0, 1.0, R_GAL - 0.7 - R_FL + 0.1), OAK)
        A.box(A.body, M, (x, y, R_GAL - 1.6), (1.6, 1.6, 0.6), OAK2)
    # the stair up the front-west corner to the gallery
    steps, rise, tread = 10, (R_GAL - R_FL) / 10, 1.4
    for k in range(steps):
        top = R_FL + (k + 1) * rise
        xa = -5.0 - k * tread
        A.box(A.body, M, (xa - tread / 2, -10.5, (R_FL - 0.1 + top) / 2), (tread, 5.0, top - R_FL + 0.1), OAK2 if k % 2 else LIGHTWOOD)
        A.box(A.body, M, (xa - tread / 2, -7.85, top + 1.5), (0.3, 0.3, 3.0), OAK)
    A.beam(M, (-5.0, -7.7, R_FL + 0.5), (-19.0, -7.7, R_GAL + 0.5), 1.6, 0.3, OAK, (0, 1, 0), A.body)
    A.beam(M, (-5.0, -7.85, R_FL + rise + 3.1), (-19.0, -7.85, R_GAL + 3.1), 0.4, 0.45, OAK2, (0, 1, 0), A.body)
    A.box(A.body, M, (-4.9, -7.85, R_FL + 2.3), (0.6, 0.6, 4.6), OAK)
    # bookcases on the gallery walls between the clerestory windows
    for side, at in (("w", -25.0), ("e", 25.0)):
        for ya, yb in ((-12.6, -10.1), (-4.9, -0.6), (4.6, 9.1), (14.1, 16.6)):
            bookcase(wall_frame(side, (ya + yb) / 2, at), -(yb - ya) / 2, (yb - ya) / 2, -0.2, R_GAL, 3, 1, 1.5, 2.3)
    for xa, xb in ((-13.6, -8.4), (8.4, 13.6)):
        bookcase(M, xa, xb, 16.8, R_GAL, 3, 1, 1.5, 2.3)
    banner("Records", M, 0, 16.6, 25.0, 4.6, 8.5)
    # shelf stacks under the side galleries with a reading desk and chair in each window alcove
    for s in (-1, 1):
        for y in (-2.75, 6.75):
            for q, st in ((1, 2.4), (-1, 2.43)):
                bookcase(M @ frame(s * 22.4, y, 0, 0 if q > 0 else PI), -2.4, 2.4, 0.15, R_FL + (0.0 if q > 0 else 0.04), 3, 1, 1.3, st)
        for y in (-7.5, 2.0, 11.5):
            df = wall_frame("w" if s < 0 else "e", y, s * 25.0)
            A.box(A.body, df, (0, -1.0, R_FL + 3.35), (4.0, 1.8, 0.3), LIGHTWOOD)
            for q in (-1, 1):
                A.box(A.body, df, (q * 1.7, -1.0, R_FL + 1.65), (0.4, 1.4, 3.3), OAK)
            A.box(A.props, df, (0.4, -1.1, R_FL + 3.55), (1.2, 0.9, 0.1), PAPER[1])
            A.box(A.glow, df, (-1.3, -0.8, R_FL + 3.9), (0.35, 0.35, 0.7), GLOW)
            chair(df, 0, -3.0, PI, R_FL, NAVY, OAK2)
    # two long reading tables with chairs and lamps
    for s in (-1, 1):
        cx = s * 11.0
        A.box(A.body, M, (cx, 3.0, R_FL + 3.4), (3.4, 10.4, 0.4), OAK2)
        A.box(A.props, M, (cx, 3.0, R_FL + 3.63), (1.4, 9.6, 0.06), GREEN_ROOF[2])
        for sx in (-1, 1):
            for sy in (-1, 1):
                A.box(A.body, M, (cx + sx * 1.2, 3.0 + sy * 4.5, R_FL + 1.65), (0.6, 0.6, 3.1), OAK)
            A.box(A.body, M, (cx + sx * 1.2, 3.0, R_FL + 0.6), (0.4, 8.4, 0.4), OAK)
        for y in (-0.5, 3.0, 6.5):
            chair(M, cx - 2.6, y, PI / 2, R_FL, VELVET, OAK2)
            chair(M, cx + 2.6, y, -PI / 2, R_FL, VELVET, OAK2)
        for y in (0.5, 5.5):
            A.tube(A.props, M, cx, y, R_FL + 3.6, R_FL + 3.9, 0.45, 0.4, GOLD, 8)
            A.box(A.glow, M, (cx, y, R_FL + 4.5), (0.5, 0.5, 1.1), GLOW)
        for k in range(4):
            A.box(A.props, M, (cx + rng.uniform(-0.8, 0.8), -1.0 + k * 2.6, R_FL + 3.72), (1.0, 1.4, 0.18), rng.choice(BOOKS))
    # the catalogue desk with its card cabinets under the back gallery, the returns desk by the door
    counter(M @ frame(0, 9.4, 0, 0), -5.5, 5.5, 0.0, R_FL, 2.4, 3.6)
    for k in range(3):
        A.box(A.props, M, (-3.5 + k * 3.0, 9.2, R_FL + 3.72), (1.6, 1.2, 0.18), rng.choice(BOOKS))
    A.box(A.glow, M, (4.3, 9.6, R_FL + 4.2), (0.4, 0.4, 0.9), GLOW)
    cab = M @ frame(0, 16.8, 0)
    A.box(A.body, cab, (0, -0.8, R_FL - 0.1 + 3.6), (24.0, 1.6, 7.2), OAK2)
    A.box(A.body, cab, (0, -0.85, R_FL + 7.3), (24.6, 1.9, 0.4), OAK)
    for i in range(12):
        for j in range(5):
            x, z = -11.0 + i * 2.0, R_FL + 0.9 + j * 1.25
            A.box(A.body, cab, (x, -1.65, z), (1.7, 0.1, 1.0), LIGHTWOOD)
            A.box(A.props, cab, (x, -1.75, z - 0.15), (0.3, 0.12, 0.2), GOLD)
    counter(M @ frame(12.0, -9.0, 0, 0), -4.0, 4.0, 0.0, R_FL, 2.4, 3.6)
    for k in range(5):
        A.box(A.props, M, (9.5 + k * 0.5, -8.8, R_FL + 3.6 + 0.6), (0.4, 1.3, 1.2), rng.choice(BOOKS))
    chair(M, 13.5, -6.3, 0.0, R_FL, NAVY, OAK2)
    for y in (-2.75, 6.75):
        chandelier(M, 0.0, y, 16.5, 3.0, 10, 6.5)
    framed(wall_frame("f", -21.0, -13.0), 0, 0, 7.5, 4.6, 4.0, [PAPER[2], GREEN_ROOF[0], TEAL[2], LIMED[0]])
    npc(M, 0.0, 11.6, R_FL)
    npc(M, 10.0, -6.8, R_FL)
    npc(M, 4.6, -10.6, R_FL)
    npc(M, -21.0, 4.0, R_GAL)
    npc(M, 21.0, -5.0, R_GAL)


def hall_of_records():
    global A, M
    M = plot_frame(13)
    A = Bldg("Records", ("Stone_Walls", "Stone_Base", "Body_Interior", "Body_Upper"))
    A.plot = 13
    rng.seed(1301)
    edge_of = records_shell()
    records_upper()
    records_front()
    records_interior(edge_of)
