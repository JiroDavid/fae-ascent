"""#11 Town Hall (civic.py): a limestone hall with a columned portico and pediment, two corner pavilions under
bell-cast slate caps, a long slate roof and a clock tower with an open lantern and a gold-ribbed cupola.
Inside: one grand hall (ceiling 23 clear) with a coffered blue and cream ceiling, clerk counters on the west side, the
council table on a dais, waiting benches on the east, a stair up the east wall to the archive gallery along the back."""

T_FL, T_MT, T_CEIL = 2.0, 27.5, 25.0
T_OUT = [(-39.5, -20), (-25, -20), (-25, -16), (25, -16), (25, -20), (39.5, -20), (39.5, 24.5), (-39.5, 24.5)]
T_ROOM = [(-37.5, -14), (37.5, -14), (37.5, 22.5), (-37.5, 22.5)]
T_OPEN = [((0, -16), "door", 7.0, 1.02, 11.27, 2.2),
          ((-19, -16), "arch", 4.5, 6.52, 17.02, 2.0), ((19, -16), "arch", 4.5, 6.52, 17.02, 2.0),
          ((-32.25, -20), "arch", 4.4, 6.52, 17.02, 2.0), ((32.25, -20), "arch", 4.4, 6.52, 17.02, 2.0)] \
    + [((sx * 39.5, y), "arch", 4.6, 6.52, 17.02, 2.0) for sx in (-1, 1) for y in (-8.0, 3.0)] \
    + [((sx * 39.5, 18.5), kind, 3.4, s, sp, 1.6) for sx in (-1, 1) for kind, s, sp in (("arch", 5.02, 10.02), ("arch", 16.27, 20.27))] \
    + [((x, 24.5), "arch", 3.4, 5.02, 10.02, 1.6) for x in (-30, -18, 18, 30)] \
    + [((x, 24.5), "arch", 3.4, 16.27, 20.27, 1.6) for x in (-30, -18, -6, 6, 18, 30)]
T_TOWER = [(-6, -2), (6, -2), (6, 10), (-6, 10)]
SLATE = GREEN_ROOF


def town_pilaster(F, x, z0, z1, w=2.4):
    A.box(A.stonework, F.f, (x, -1.9, (z0 + z1) / 2), (w, 1.4, z1 - z0), TRIM[0], 0.1)
    A.box(A.stonework, F.f, (x, -2.05, z0 + 0.9), (w + 0.8, 1.7, 1.8), LIMED[0], 0.12)
    A.box(A.props, F.f, (x, -2.75, z1 - 0.9), (w + 0.5, 0.3, 0.45), GOLD)
    A.box(A.stonework, F.f, (x, -2.2, z1 - 0.3), (w + 0.9, 1.9, 0.6), TRIM[1], 0.1)


def town_shell():
    A.use("Stone_Base")
    extrude(A.stonework, M, offset(T_OUT, 3.0), "z", -1.5, 0.5, LIMED[0])
    extrude(A.stonework, M, offset(T_OUT, 2.1), "z", -1.0, 1.15, LIMED[1])
    A.use("Stone_Walls")
    edge_of = cut_walls(T_OUT, T_OPEN, 1.0, T_MT, 4.8, (2.25, 2.5, 2.75, 3.0), LIME,
                        quoin_size={(-39.5, -20): (2.4, 1.6), (-25, -20): (2.4, 1.6), (25, -20): (2.4, 1.6), (39.5, -20): (2.4, 1.6)})
    # pilasters between the windows on the sides and the back
    for i, pts in ((5, (-2.5, 11.0)), (7, (2.5, -11.0)), (6, (-24.0, -12.0, 0.0, 12.0, 24.0))):
        F = Face(T_OUT[i], T_OUT[(i + 1) % len(T_OUT)])
        for p in pts:
            town_pilaster(F, p, 1.15, T_MT - 0.6)
    # blue frieze with gold roundels under a two-step cornice
    ring(A.stonework, T_OUT, 1.4, 2.3, T_MT - 2.2, T_MT - 0.6, [NAVY], stagger=0.05)
    for i in range(len(T_OUT)):
        F = Face(T_OUT[i], T_OUT[(i + 1) % len(T_OUT)])
        k = int(F.L // 3.0)
        for j in range(k):
            A.box(A.props, F.f, (-F.L / 2 + (j + 0.5) * F.L / k, -2.45, T_MT - 1.4), (0.7, 0.3, 0.7), GOLD)
    ring(A.stonework, T_OUT, 1.4, 2.6, T_MT - 0.6, T_MT, LIMED, stagger=0.05)
    ring(A.stonework, T_OUT, -0.3, 2.9, T_MT, T_MT + 1.1, TRIM)
    # solid cores in the pavilions (in front of the hall and over its ceiling)
    for s in (-1, 1):
        A.box(A.stonework, M, (s * 32.25, -17.0, 14.0), (14.0, 5.6, 26.0), CORE_C)
        A.box(A.stonework, M, (s * 32.25, -12.75, 31.4), (14.1, 14.1, 7.6), CORE_C)
    return edge_of


def town_pavilions():
    A.use("Stone_Walls", "Body_Upper")
    for s in (-1, 1):
        x0, x1 = (-39.5, -25.0) if s < 0 else (25.0, 39.5)
        pav = [(x0, -20.0), (x1, -20.0), (x1, -5.5), (x0, -5.5)]
        z0, z1 = T_MT + 1.1, 35.6
        for i in range(4):
            F = Face(pav[i], pav[(i + 1) % 4])
            eye = i in (0, 1 if s > 0 else 3)
            masonry(F.f, -F.L / 2, F.L / 2, z0 + 0.04 * (i % 2), z1 - 0.04 * (i % 2), [(-1.9, 1.9, 30.1, 33.9)] if eye else [],
                    big=3.8, courses=(1.75, 2.0, 2.25))
            if eye:
                extrude(A.glow, F.f, circle(0, 32.0, 1.95, 16), "y", 0.12, 0.24, GLOW)
                for k in range(12):
                    t = 2 * PI * (k + 0.5) / 12
                    A.box(A.stonework, F.f, (math.cos(t) * 2.4, -0.9, 32.0 + math.sin(t) * 2.4), (1.3, 1.9 + 0.2 * (k % 2), 0.95), TRIM[k % 2], 0.1,
                          Matrix.Rotation(PI / 2 - t, 3, "Y"))
        for i in range(4):
            a, v, c = pav[i - 1], pav[i], pav[(i + 1) % 4]
            quoins(v, Face(a, v).n, Face(v, c).n, z0, z1, 2.2, 1.5)
        ring(A.stonework, pav, -0.3, 2.3, z1, z1 + 0.6, [NAVY])
        ring(A.stonework, pav, -0.3, 2.8, z1 + 0.6, z1 + 1.5, TRIM)
        spire((x0 + x1) / 2, -12.75, z1 + 1.5, 8.6, 11.5, TEAL, rows=9, curve=1.7)


def town_roof():
    A.use("Stone_Walls", "Body_Upper")
    A.gable(M, 0, 4.25, T_MT + 1.1, 79.0, 40.5, 15.0, SLATE, 2.0, 1.0, LIME[0], 3.4, False)
    for s in (-1, 1):
        f = M @ frame(s * 39.5, 9.0, 0, s * PI / 2)
        extrude(A.glow, f, circle(0, 35.0, 1.8, 16), "y", -0.25, -0.05, GLOW)
        for k in range(14):
            t = 2 * PI * (k + 0.5) / 14
            A.box(A.stonework, f, (math.cos(t) * 2.5, -0.6, 35.0 + math.sin(t) * 2.5), (1.2, 1.5 + 0.2 * (k % 2), 0.9), TRIM[k % 2], 0.1,
                  Matrix.Rotation(PI / 2 - t, 3, "Y"))
    A.use("Stone_Walls")
    A.stack(M, -17, 15.5, 35.0, 46.0, 3.4)
    A.stack(M, 17.5, 15.0, 35.0, 45.0, 3.0)


def town_tower():
    A.use("Stone_Tower")
    A.box(A.stonework, M, (0, 4, 37.0), (11.6, 11.6, 22.0), CORE_C)
    faces = [Face(T_TOWER[i], T_TOWER[(i + 1) % 4]) for i in range(4)]
    for i, F in enumerate(faces):
        masonry(F.f, -6, 6, 33.0 + 0.04 * (i % 2), 47.5 - 0.04 * (i % 2), [], big=3.2, courses=(1.75, 2.0, 2.25))
    for i in range(4):
        a, v, c = T_TOWER[i - 1], T_TOWER[i], T_TOWER[(i + 1) % 4]
        quoins(v, Face(a, v).n, Face(v, c).n, 33.0, 47.5, 2.0, 1.4)
    ring(A.stonework, T_TOWER, -0.3, 2.2, 47.5, 48.1, [NAVY])
    ring(A.stonework, T_TOWER, -0.3, 2.7, 48.1, 49.0, TRIM)
    # clocks front and back, star medallions on the sides
    for i, F in enumerate(faces):
        f = F.f
        if i in (0, 2):
            extrude(A.stonework, f, circle(0, 42.0, 4.3, 20), "y", -2.15, -1.2, TRIM[0])
            for k in range(16):
                t = 2 * PI * (k + 0.5) / 16
                A.box(A.stonework, f, (math.cos(t) * 4.25, -1.5, 42.0 + math.sin(t) * 4.25), (1.5, 1.7 + 0.2 * (k % 2), 0.9), rng.choice(LIME), 0.1,
                      Matrix.Rotation(PI / 2 - t, 3, "Y"))
            extrude(A.props, f, circle(0, 42.0, 3.5, 20), "y", -2.3, -2.05, NAVY)
            for k in range(12):
                t = 2 * PI * k / 12
                A.box(A.props, f, (math.cos(t) * 2.95, -2.38, 42.0 + math.sin(t) * 2.95), (0.32, 0.16, 0.75 if k % 3 == 0 else 0.45), GOLD, 0.0,
                      Matrix.Rotation(PI / 2 - t, 3, "Y"))
            for ang, ln, y in ((PI * 0.15, 1.8, -2.37), (PI * 0.55, 2.7, -2.5)):
                A.box(A.props, f, (math.cos(ang) * ln / 2, y, 42.0 + math.sin(ang) * ln / 2), (ln, 0.12, 0.38), GOLD, 0.0, Matrix.Rotation(-ang, 3, "Y"))
            A.props.blob(f @ Vector((0, -2.6, 42.0)), 0.35, GOLD)
        else:
            extrude(A.stonework, f, circle(0, 42.0, 2.4, 20), "y", -2.15, -1.2, NAVY)
            extrude(A.props, f, star(0, 42.0, 1.9, 0.8, 6), "y", -2.35, -2.1, GOLD)
    # the open lantern: corner piers, arches, a bell, a cornice and a ribbed cupola with a little glazed lantern
    bel = [(-5.5, -1.5), (5.5, -1.5), (5.5, 9.5), (-5.5, 9.5)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            for k in range(4):
                wd = 2.6 if k % 2 == 0 else 2.4
                A.box(A.stonework, M, (sx * (5.5 - wd / 2), 4 + sy * (5.5 - wd / 2), 49.0 + (k + 0.5) * 1.7), (wd, wd, 1.64), rng.choice(LIME), 0.12)
    for i in range(4):
        F = Face(bel[i], bel[(i + 1) % 4])
        for k in range(10):
            t = PI * k / 9
            A.box(A.stonework, F.f, (math.cos(t) * 3.5, 0.5, 52.6 + math.sin(t) * 3.5), (1.4, 1.2, 1.3), rng.choice(LIME), 0.1,
                  Matrix.Rotation(PI / 2 - t, 3, "Y"))
        A.box(A.props, F.f, (0, 0.7, 50.1), (5.8, 0.3, 0.3), GOLD)
        for k in range(6):
            A.tube(A.props, F.f, -2.5 + k * 1.0, 0.7, 49.0, 50.0, 0.18, 0.18, IRON, 6)
    ring(A.stonework, bel, -1.0, 0.2, 55.8, 57.4, TRIM)
    extrude(A.stonework, M, offset(bel, 1.6), "z", 57.4, 58.1, TRIM[1])
    A.box(A.props, M, (0, 4, 55.2), (10.4, 0.7, 0.7), OAK)
    A.tube(A.props, M, 0, 4, 51.2, 51.5, 1.9, 1.75, BRONZE, 16)
    A.tube(A.props, M, 0, 4, 51.5, 54.2, 1.75, 0.9, BRONZE, 16)
    A.tube(A.props, M, 0, 4, 54.2, 54.85, 0.9, 0.5, BRONZE, 12)
    A.tube(A.stonework, M, 0, 4, 58.1, 59.3, 6.3, 6.0, LIME[2], 24)
    dome(0, 4, 59.3, 6.0, 4.6, TEAL, ribs=8, rows=5)
    for k in range(8):
        t = 2 * PI * (k + 0.5) / 8
        A.box(A.glow, M, (math.cos(t) * 1.15, 4 + math.sin(t) * 1.15, 64.6), (0.5, 0.25, 1.4), GLOW, 0.0, Matrix.Rotation(t + PI / 2, 3, "Z"))
    for k in range(8):
        t = 2 * PI * k / 8
        A.box(A.props, M, (math.cos(t) * 1.25, 4 + math.sin(t) * 1.25, 64.6), (0.3, 0.3, 1.9), TRIM[0])
    A.tube(A.props, M, 0, 4, 63.5, 63.75, 1.7, 1.7, TRIM[1], 12)
    A.tube(A.props, M, 0, 4, 65.55, 65.85, 1.7, 1.6, GOLD, 12)
    A.tube(A.props, M, 0, 4, 65.85, 66.9, 1.4, 0.3, TEAL[0], 12)
    A.props.blob(M @ Vector((0, 4, 67.4)), 0.6, GOLD)
    A.box(A.props, M, (0, 4, 68.3), (0.22, 0.22, 1.4), IRON)
    extrude(A.props, M @ frame(0, 4, 0), star(0, 68.8, 0.7, 0.3, 4), "y", -0.08, 0.08, GOLD)


def town_portico():
    A.use("Stone_Base", "Body_Upper")
    A.box(A.stonework, M, (0, -21.0, 0.5), (30.0, 10.0, 3.0), TRIM[1], 0.12)
    A.box(A.stonework, M, (0, -26.9, 0.2), (32.0, 1.8, 1.6), LIMED[0], 0.12)
    tiles(A.stonework, -14.6, 14.6, 8, -25.6, -16.4, 3, T_FL + 0.04, lambda i, j: LIME[2] if (i + j) % 2 else LIMED[1], inset=0.14, thick=0.2)
    A.use("Stone_Walls")
    for x in (-12.0, -6.5, 6.5, 12.0):
        column(M, x, -24.0, T_FL + 0.04, 20.0, 1.15)
    # entablature: architrave, a blue frieze with gold roundels and a name plaque, cornice
    A.box(A.stonework, M, (0, -21.05, 20.7), (29.0, 9.3, 1.4), TRIM[0], 0.1)
    A.box(A.stonework, M, (0, -21.1, 22.2), (28.6, 9.0, 1.6), NAVY)
    for k in range(9):
        A.box(A.props, M, (-12.8 + k * 3.2, -25.7, 22.2), (0.8, 0.3, 0.8), GOLD)
    A.box(A.props, M, (0, -25.9, 22.2), (9.0, 0.5, 1.3), GOLD)
    A.box(A.props, M, (0, -26.1, 22.2), (8.2, 0.3, 0.9), NAVY2)
    A.box(A.stonework, M, (0, -21.25, 23.5), (31.0, 10.3, 1.0), TRIM[1], 0.1)
    A.roofing(M, 0, -21.0, 24.0, 30.0, 10.5, 7.5, SLATE, "y", 0.9, 0.7, TRIM[0])
    pf = M @ frame(0, -26.3, 0)
    extrude(A.stonework, pf, circle(0, 26.6, 2.1, 20), "y", -0.35, 0.0, NAVY)
    extrude(A.props, pf, star(0, 26.6, 1.7, 0.7, 8), "y", -0.55, -0.35, GOLD)
    for s in (-1, 1):
        A.beam(pf, (s * 15.6, -0.25, 23.9), (0, -0.25, 31.6), 0.9, 0.7, TRIM[1], (0, -1, 0), A.stonework)
    # coffered portico ceiling with a hanging lantern, open door leaves, blue banners between the columns
    for x in (-9.25, 0.0, 9.25):
        A.box(A.body, M, (x, -21.0, 19.85), (3.6, 6.8, 0.3), NAVY2)
    A.box(A.props, M, (0, -21.0, 19.6), (0.3, 0.3, 0.9), IRON)
    lantern(M, 0, -21.0, 19.2, 1.0)
    for s, nm in ((-1, "PorticoWest"), (1, "PorticoEast")):
        banner(nm, M, s * 9.25, -24.0, 19.4, 3.0, 7.5)
    A.use("Stone_Base", "Body_Interior")
    A.box(A.stonework, M, (0, -15.0, 0.5), (7.2, 2.0, 3.0), TRIM[0], 0.0)
    for s in (-1, 1):
        A.box(A.body, M, (s * 5.4, -13.4, 7.6), (3.6, 0.4, 11.0), OAK2)
        for z in (4.0, 10.5):
            A.box(A.props, M, (s * 5.4, -13.15, z), (3.2, 0.12, 0.4), IRON)
        A.box(A.props, M, (s * 4.4, -13.1, 7.0), (0.45, 0.2, 0.45), GOLD)


def town_grounds():
    A.use("Stone_Base")
    for s in (-1, 1):
        lamp_post(M, s * 18.8, -26.2, 11.0)
        planter(M, s * 20.5, -21.4, 6.4, 2.4, 2.0)
        bench(M, s * 32.25, -25.2, 0.0, 0.0, 6.0, LIGHTWOOD, True, True)
        column(M, s * 7.2, -17.9, T_FL + 0.04, 20.0, 0.75, fluted=False)
        column(M, s * 12.0, -17.9, T_FL + 0.04, 20.0, 0.75, fluted=False)
    for i in (1, 3):
        wall_lantern(Face(T_OUT[i], T_OUT[i + 1]).f, 0.0, 9.0, 2.8)
    A.ivy(Face(T_OUT[6], T_OUT[7]).f @ frame(0, -1.6, 0), 30.0, 1.0, 3.0, 14.0, 40)
    A.ivy(Face(T_OUT[6], T_OUT[7]).f @ frame(0, -1.6, 0), -30.0, 1.0, 3.0, 12.0, 30)


def town_interior(edge_of):
    A.use("Stone_Base", "Body_Interior")
    tiles(A.stonework, -37.5, 37.5, 25, -14, 22.5, 12, T_FL,
          lambda i, j: LIMED[2] if (i % 5 == 2 and j % 3 == 1) else (LIME[2] if (i + j) % 2 == 0 else LIME[3]))
    rug(M, -2.6, 2.6, -13.6, -0.4, T_FL, NAVY, GOLD)
    linings(T_OUT, T_ROOM, T_OPEN, edge_of, T_FL, T_CEIL, 5.5)
    ring(A.body, T_ROOM, -0.6, 0.0, T_CEIL - 0.8, T_CEIL, [TRIM[0]])
    # coffered ceiling: cream beams both ways, blue panels, gold bosses
    A.box(A.body, M, (0, 4.25, T_CEIL + 0.5), (75.0, 36.5, 1.0), PLASTER_IN)
    xs = [-30.0, -22.5, -15.0, -7.5, 0.0, 7.5, 15.0, 22.5, 30.0]
    ys = [-6.5, 1.5, 8.5, 15.0]
    for x in xs:
        A.box(A.body, M, (x, 4.25, T_CEIL - 0.55), (1.2, 35.3, 1.1), TRIM[1])
    for y in ys:
        A.box(A.body, M, (0, y, T_CEIL - 0.48), (73.8, 1.0, 0.96), TRIM[0])
        for x in xs:
            A.box(A.props, M, (x, y, T_CEIL - 1.22), (0.9, 0.9, 0.25), GOLD)
    bx = [-36.9] + xs + [36.9]
    by = [-13.4] + ys + [21.9]
    for i in range(len(bx) - 1):
        for j in range(len(by) - 1):
            w, d = bx[i + 1] - bx[i] - 2.2, by[j + 1] - by[j] - 2.2
            if w > 1 and d > 1:
                A.box(A.body, M, ((bx[i] + bx[i + 1]) / 2, (by[j] + by[j + 1]) / 2, T_CEIL - 0.08), (w, d, 0.16), NAVY)
    # interior pilasters with sconces on the side walls, banners between the windows
    for side, at in (("w", -37.5), ("e", 37.5)):
        for pos in (-2.5, 11.0):
            f = wall_frame(side, pos, at)
            A.box(A.body, f, (0, -0.35, (1.9 + T_CEIL - 0.8) / 2), (1.8, 0.7, T_CEIL - 0.8 - 1.9), TRIM[0])
            A.box(A.props, f, (0, -0.85, T_CEIL - 1.6), (2.2, 0.3, 0.4), GOLD)
            sconce(f @ frame(0, -0.7, 0), 0, 0, 10.0)
        banner("Hall" + side.upper(), wall_frame(side, -2.5, at), 0, -1.0, 23.0, 3.6, 8.0)
    # the archive gallery along the back, on posts with brackets, timber railing; stair up the east wall
    A.box(A.body, M, (0, 18.75, 13.65), (75.0, 7.5, 0.7), OAK2)
    A.box(A.body, M, (-3.0, 15.0, 13.55), (69.0, 0.6, 1.3), OAK)
    for x in (-30, -18, -6, 6, 18, 30):
        A.box(A.body, M, (x, 15.6, (1.9 + 13.3) / 2), (1.0, 1.0, 13.3 - 1.9), OAK)
        for s in (-1, 1):
            A.beam(M, (x, 15.6, 10.0), (x + s * 2.6, 15.6, 13.0), 0.55, 0.55, OAK2, (0, 1, 0), A.body)
    for k in range(29):
        x = -37.0 + k * 2.4
        if x > 31.0:
            break
        A.box(A.body, M, (x, 15.2, 15.5), (0.35, 0.35, 3.0), OAK)
    A.box(A.body, M, (-3.0, 15.2, 17.15), (69.0, 0.55, 0.45), OAK2)
    A.box(A.body, M, (-3.0, 15.2, 14.55), (69.0, 0.3, 0.3), OAK2)
    steps, rise, tread = 10, (14.0 - T_FL) / 10, 2.2
    y0 = 15.0 - steps * tread
    for k in range(steps):
        top = T_FL + (k + 1) * rise
        A.box(A.body, M, (34.5, y0 + (k + 0.5) * tread, (1.9 + top) / 2), (6.0, tread, top - 1.9), OAK2 if k % 2 else LIGHTWOOD)
        A.box(A.body, M, (31.65, y0 + (k + 0.5) * tread, top + 1.5), (0.3, 0.3, 3.0), OAK)
    A.beam(M, (31.4, y0, T_FL + 0.4), (31.4, 15.0, 14.4), 1.6, 0.3, OAK, (1, 0, 0), A.body)
    A.beam(M, (31.65, y0, T_FL + rise + 3.1), (31.65, 15.0, 14.0 + 3.1), 0.4, 0.45, OAK2, (1, 0, 0), A.body)
    A.box(A.body, M, (31.65, 15.4, 15.6), (0.6, 0.6, 3.6), OAK)
    # archive shelves on the gallery and under it, a fireplace in the middle of the back wall
    for x0, x1 in ((-36.4, -32.3), (-27.7, -20.3), (-15.7, -8.3), (8.3, 15.7), (20.3, 27.7), (32.3, 36.4)):
        bookcase(M, x0, x1, 22.3, 14.0, 3, 1, 1.6, 2.6)
    for x0, x1 in ((-14.2, -7.0), (7.0, 14.2)):
        bookcase(M, x0, x1, 22.3, T_FL, 4, 1, 1.6, 2.4)
    ff = wall_frame("b", 0.0, 22.5)
    A.box(A.stonework, ff, (0, -1.6, 2.15), (11.0, 3.0, 0.5), LIMED[0], 0.1)
    for s in (-1, 1):
        A.box(A.stonework, ff, (s * 4.2, -0.9, 5.2), (1.8, 1.8, 6.2), LIME[2], 0.12)
    A.box(A.stonework, ff, (0, -1.2, 8.7), (11.4, 2.4, 1.0), TRIM[0], 0.12)
    A.box(A.stonework, ff, (0, -0.6, 10.9), (8.0, 1.2, 3.4), LIME[0], 0.1)
    A.box(A.body, ff, (0, -0.25, 5.2), (6.6, 0.5, 6.0), IRON)
    A.box(A.glow, ff, (0, -1.1, 3.4), (4.2, 1.2, 1.6), GLOW)
    for k in range(3):
        A.beam(ff, (-1.6 + k * 1.6, -1.6, 2.6), (-1.0 + k * 1.2, -0.6, 2.9), 0.5, 0.5, OAK, (0, 0, 1), A.props)
    banner("Seal", M, 0, 22.1, 24.2, 5.0, 7.0)
    # the council dais: a stone platform with a rug, the long table, twelve chairs
    A.box(A.stonework, M, (0, 5.0, (1.9 + T_FL + 0.8) / 2), (26.0, 10.0, T_FL + 0.8 - 1.9), LIMED[1], 0.1)
    A.box(A.props, M, (0, -0.05, T_FL + 0.6), (26.0, 0.2, 0.3), GOLD)
    dz = T_FL + 0.8
    rug(M, -11.6, 11.6, 0.8, 9.2, dz, VELVET, GOLD)
    A.box(A.body, M, (0, 5.0, dz + 3.4), (16.4, 3.2, 0.4), OAK2)
    A.box(A.props, M, (0, 5.0, dz + 3.63), (15.0, 1.6, 0.06), NAVY)
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box(A.body, M, (sx * 7.4, 5.0 + sy * 1.1, dz + 1.65), (0.6, 0.6, 3.1), OAK)
        A.box(A.body, M, (sx * 7.4, 5.0, dz + 0.5), (0.5, 2.6, 0.4), OAK)
    A.box(A.body, M, (0, 5.0, dz + 0.5), (14.4, 0.4, 0.4), OAK)
    for x in (-6.0, -3.0, 0.0, 3.0, 6.0):
        chair(M, x, 1.9, PI, dz)
        chair(M, x, 8.1, 0.0, dz)
    chair(M, -10.0, 5.0, PI / 2, dz, NAVY, OAK, True)
    chair(M, 10.0, 5.0, -PI / 2, dz, NAVY, OAK, True)
    for x in (-5.0, 1.5, 5.5):
        A.box(A.props, M, (x, 4.6, dz + 3.7), (1.4, 1.0, 0.1), PAPER[rng.randrange(4)])
    for x in (-3.0, 3.0):
        A.tube(A.props, M, x, 5.6, dz + 3.6, dz + 3.9, 0.4, 0.35, GOLD, 8)
        A.box(A.glow, M, (x, 5.6, dz + 4.4), (0.3, 0.3, 1.0), GLOW)
    A.tube(A.props, M, 0, 5.3, dz + 3.6, dz + 4.4, 0.45, 0.3, BRONZE, 10)
    # clerk counters on the west side with stools, low ledger cabinets on the wall behind
    for k, (ya, yb) in enumerate(((-11.0, -1.0), (3.0, 13.0))):
        cm = M @ frame(-28.0, 0, 0, PI / 2)
        counter(cm, ya, yb, 0.0, T_FL, 2.6, 3.6)
        yc = (ya + yb) / 2
        A.box(A.props, M, (-28.2, yc - 2.0, T_FL + 3.65), (1.6, 2.0, 0.15), RED)
        A.box(A.props, M, (-28.2, yc - 2.0, T_FL + 3.8), (1.4, 1.8, 0.1), PAPER[0])
        A.tube(A.props, M, -28.0, yc + 2.5, T_FL + 3.6, T_FL + 4.2, 0.45, 0.2, GOLD, 10)
        for q in range(3):
            A.box(A.props, M, (-27.9 + q * 0.12, yc + 0.5, T_FL + 3.66 + q * 0.07), (1.1, 1.3, 0.06), PAPER[q % 4])
        chair(M, -31.5, yc + 2.5, PI / 2, T_FL, NAVY, OAK2)
        npc(M, -31.0, yc - 1.0, T_FL)
    for ya, yb in ((-13.2, -0.6), (1.6, 14.6)):
        bookcase(wall_frame("w", (ya + yb) / 2, -37.5), -(yb - ya) / 2, (yb - ya) / 2, -0.55, T_FL, 2, 1, 1.4, 1.8)
    # waiting benches on the east side facing the council, a notice board and a city map on the front wall
    for x in (20.0, 25.5):
        for y in (-8.5, -0.5):
            bench(M, x, y, -PI / 2, T_FL, 6.0, LIGHTWOOD)
    nb = wall_frame("f", 29.0, -14.0)
    A.box(A.props, nb, (0, -0.3, 8.0), (9.0, 0.6, 5.6), OAK)
    A.box(A.props, nb, (0, -0.65, 8.0), (8.0, 0.15, 4.6), CORK)
    for i in range(5):
        for j in range(2):
            A.box(A.props, nb, (-3.2 + i * 1.6 + rng.uniform(-0.1, 0.1), -0.78, 6.9 + j * 2.2), (1.3, 0.1, 1.7), rng.choice(PAPER))
            A.box(A.props, nb, (-3.2 + i * 1.6, -0.86, 7.6 + j * 2.2), (0.25, 0.06, 0.25), RED)
    framed(wall_frame("f", -29.0, -14.0), 0, 0, 8.5, 9.0, 6.0, [PAPER[2], GREEN_ROOF[1], TEAL[2], GREEN_ROOF[3], LIMED[0]])
    framed(wall_frame("f", -10.0, -14.0), 0, 0, 16.5, 4.0, 5.0, [TEAL[1], PLASTERS[0], RED, GOLD])
    framed(wall_frame("f", 10.0, -14.0), 0, 0, 16.5, 4.0, 5.0, [GREEN_ROOF[0], PLASTERS[1], NAVY, GOLD])
    for x in (-20.0, 0.0, 20.0):
        chandelier(M, x, 4.0, 17.5, 3.0, 10, 6.2)
    npc(M, 5.0, -11.0, T_FL)
    npc(M, -12.0, 5.0, dz)
    npc(M, 0.0, 19.5, 14.0)


def town_hall():
    global A, M
    M = plot_frame(11)
    A = Bldg("Town", ("Stone_Walls", "Stone_Tower", "Stone_Base", "Body_Interior", "Body_Upper"))
    A.plot = 11
    rng.seed(1101)
    edge_of = town_shell()
    town_pavilions()
    town_roof()
    town_tower()
    town_portico()
    town_interior(edge_of)
    town_grounds()
