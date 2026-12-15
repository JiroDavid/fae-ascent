"""#15 Aster Exchange (civic.py): a square, rusticated bank behind an arcaded loggia of five round arches with a terrace
and balustrade on top, a smooth upper storey, a balustraded parapet with gold urns and a teal ribbed dome on a drum.
Inside: one banking hall 19.6 clear under a ribbed ceiling with a glowing oculus, waiting benches, a brass rail, four
teller counters with grilles, clerks' desks, and the vault room behind with its great round door."""

E_FL, E_MT, E_CEIL, E_STR = 2.4, 26.0, 22.0, 14.27
E_OUT = [(-25, -11), (25, -11), (25, 19), (-25, 19)]
E_ROOM = [(-23, -9), (23, -9), (23, 17), (-23, 17)]
E_LOG = [(-21.2, -19.5), (21.2, -19.5), (21.2, -11), (-21.2, -11)]
E_OPEN = [((0, -11), "door", 6.0, 1.02, 10.52, 2.2)] \
    + [((x, -11), "arch", 3.6, 4.02, 9.52, 1.8) for x in (-12, 12)] \
    + [((x, -11), "arch", 3.0, 17.27, 20.02, 1.5) for x in (-12, -4, 4, 12)] \
    + [((sx * 25, y), "arch", 3.6, s, sp, 1.8) for sx in (-1, 1) for y in (-5.0, 3.0, 11.0) for s, sp in ((4.02, 9.52), (15.27, 19.52))] \
    + [((x, 19), "arch", 3.6, s, sp, 1.8) for x in (-16, 16) for s, sp in ((6.27, 10.52), (15.27, 19.52))]
E_ARCH = [(x, 5.6, 9.52) for x in (-16, -8, 0, 8, 16)]


def exchange_walls():
    A.use("Stone_Base")
    extrude(A.stonework, M, offset(E_OUT, 2.0), "z", -1.5, 0.3, LIMED[0])
    extrude(A.stonework, M, offset(E_OUT, 1.2), "z", -1.0, 1.4, LIMED[1])
    A.use("Stone_Walls")
    edge_of = {o[0]: next(i for i in range(4) if on_seg(o[0], E_OUT[i], E_OUT[(i + 1) % 4])) for o in E_OPEN}
    for i in range(4):
        F = Face(E_OUT[i], E_OUT[(i + 1) % 4])
        ops = [o for o in E_OPEN if edge_of[o[0]] == i]
        low = [hole(F, o, 1.0) for o in ops if o[3] < E_STR]
        high = [hole(F, o, 1.0) for o in ops if o[3] >= E_STR]
        masonry(F.f, -F.L / 2, F.L / 2, 1.0 + 0.04 * (i % 2), E_STR, low, big=4.2, courses=(2.0,), colours=LIME, rusticate=0.35)
        masonry(F.f, -F.L / 2, F.L / 2, E_STR + 0.75 + 0.04 * (i % 2), E_MT - 0.04 * (i % 2), high, big=3.0, courses=(1.5, 1.75), colours=TRIM + LIME[2:3])
        for o in ops:
            pt, kind, w, sill, spring, rad = o
            if kind == "door":
                arch_dress(F.f, F.lx(pt), sill, spring, w, rad, glass=False, tracery=False, jamb_from=sill, sill_stone=False)
            else:
                arch_dress(F.f, F.lx(pt), sill, spring, w, rad, tracery=False)
    for i in range(4):
        a, v, c = E_OUT[i - 1], E_OUT[i], E_OUT[(i + 1) % 4]
        quoins(v, Face(a, v).n, Face(v, c).n, 1.0, E_MT, 3.0, 2.0, 2.25, LIMED + TRIM)
    ring(A.stonework, E_OUT, -0.3, 2.3, E_STR, E_STR + 0.75, TRIM)
    ring(A.stonework, E_OUT, 1.4, 2.4, E_MT - 1.2, E_MT - 0.4, [NAVY])
    for i in range(4):
        F = Face(E_OUT[i], E_OUT[(i + 1) % 4])
        k = int(F.L // 1.4)
        for j in range(k):
            A.box(A.props if j % 4 == 0 else A.stonework, F.f, (-F.L / 2 + (j + 0.5) * F.L / k, -2.55 if j % 4 == 0 else -2.1, E_MT - 0.8), (0.6, 0.3, 0.6) if j % 4 == 0 else (0.7, 0.9, 0.7),
                  GOLD if j % 4 == 0 else TRIM[1])
    ring(A.stonework, E_OUT, 1.4, 2.6, E_MT - 0.4, E_MT, LIMED)
    ring(A.stonework, E_OUT, -0.3, 2.9, E_MT, E_MT + 1.2, TRIM)
    for i in range(4):
        a, b = Vector(offset(E_OUT, 1.6)[i]), Vector(offset(E_OUT, 1.6)[(i + 1) % 4])
        u = (b - a).normalized()
        balustrade(A.stonework, M, a + u * 1.3, b - u * 1.3, E_MT + 1.2, 2.8)
        A.box(A.stonework, M, (a.x, a.y, E_MT + 2.7), (2.4, 2.4, 3.0), LIME[2], 0.1)
        A.tube(A.props, M, a.x, a.y, E_MT + 4.2, E_MT + 4.6, 0.6, 0.9, GOLD, 10)
        A.props.blob(M @ Vector((a.x, a.y, E_MT + 5.3)), 0.95, GOLD)
    return edge_of


def exchange_loggia():
    A.use("Stone_Base", "Body_Upper")
    A.box(A.stonework, M, (0, -15.25, 0.1), (42.4, 8.5, 2.2), LIMED[1], 0.1)
    tiles(A.stonework, -20.9, 20.9, 14, -19.2, -12.8, 3, 1.24, lambda i, j: TRIM[0] if (i + j) % 2 else LIME[3], thick=0.2)
    A.box(A.stonework, M, (0, -13.35, 1.5), (6.0, 1.2, 0.6), TRIM[1])
    A.box(A.stonework, M, (0, -10.875, 0.7), (6.0, 3.75, 3.4), TRIM[0])
    A.use("Stone_Walls")
    faces = {0: Face(E_LOG[0], E_LOG[1]), 1: Face(E_LOG[1], E_LOG[2]), 3: Face(E_LOG[3], E_LOG[0])}
    F = faces[0]
    holes = [(x - w / 2 - 0.15, x + w / 2 + 0.15, 1.2, sp + w / 2 + 0.15) for x, w, sp in E_ARCH]
    masonry(F.f, -F.L / 2, F.L / 2, 1.2, 14.4, holes, big=4.2, courses=(2.0,), colours=LIME, rusticate=0.35)
    for x, w, sp in E_ARCH:
        arch_dress(F.f, x, 1.22, sp, w, 1.9, glass=False, tracery=False, jamb_from=1.22, sill_stone=False, key=None)
    for i in (1, 3):
        F = faces[i]
        x = F.lx((E_LOG[1][0] if i == 1 else E_LOG[0][0], -16.2))
        x0, x1 = (-F.L / 2, F.L / 2 - 1.7) if i == 1 else (-F.L / 2 + 1.7, F.L / 2)
        masonry(F.f, x0, x1, 1.24, 14.4, [(x - 1.85, x + 1.85, 1.24, 10.37)], big=4.2, courses=(2.0,), colours=LIME, rusticate=0.35)
        arch_dress(F.f, x, 1.24, 8.52, 3.4, 1.5, glass=False, tracery=False, jamb_from=1.24, sill_stone=False)
    for v, a, c in ((E_LOG[0], E_LOG[3], E_LOG[1]), (E_LOG[1], E_LOG[0], E_LOG[2])):
        quoins(v, Face(a, v).n, Face(v, c).n, 1.2, 14.4, 2.4, 1.6, 2.25, LIMED + TRIM)
    # entablature, terrace slab, balustrade and a gold coin medallion over the middle arch
    A.box(A.stonework, M, (0, -15.25, 14.9), (42.4, 8.5, 1.0), LIMED[1])
    lg = E_LOG
    ring(A.stonework, [lg[0], lg[1], (21.2, -12.7), (-21.2, -12.7)], -0.3, 2.0, 14.4, 15.15, [NAVY])
    ring(A.stonework, [lg[0], lg[1], (21.2, -12.7), (-21.2, -12.7)], -0.3, 2.3, 15.15, 15.9, TRIM)
    for a, b in (((-22.1, -12.8), (-22.1, -20.4)), ((-20.9, -20.4), (20.9, -20.4)), ((22.1, -20.4), (22.1, -12.8))):
        balustrade(A.stonework, M, a, b, 15.9, 2.8)
    for x in (-22.1, 22.1):
        A.box(A.stonework, M, (x, -20.4, 17.4), (2.0, 2.0, 3.0), LIME[2], 0.1)
    mf = M @ frame(0, -20.4, 0)
    A.box(A.stonework, mf, (0, 0.4, 17.6), (6.4, 1.6, 3.4), LIME[2], 0.1)
    extrude(A.stonework, mf, circle(0, 21.4, 2.6, 24), "y", -0.4, 0.4, TRIM[0])
    extrude(A.props, mf, circle(0, 21.4, 2.1, 24), "y", -0.6, -0.4, NAVY)
    extrude(A.props, mf, circle(0, 21.4, 1.5, 20), "y", -0.75, -0.6, GOLD)
    extrude(A.props, mf, star(0, 21.4, 1.0, 0.45, 6), "y", -0.9, -0.75, hexc(CITY_TRIM[0]))
    # loggia ceiling panels and lanterns
    for x in (-16, -8, 0, 8, 16):
        A.box(A.body, M, (x, -15.25, 14.25), (5.0, 5.2, 0.3), NAVY)
        A.box(A.props, M, (x, -15.25, 13.95), (0.3, 0.3, 0.3), IRON)
        lantern(M, x, -15.25, 13.8, 0.9)


def exchange_dome():
    A.use("Stone_Walls", "Body_Upper")
    A.box(A.body, M, (0, 4.0, E_MT + 0.3), (49.4, 29.4, 0.6), CORE_C)
    A.roofing(M, 0, 4.0, E_MT + 0.6, 47.0, 27.0, 5.5, GREEN_ROOF, "x", 0.6, 0.2, LIME[0])
    A.use("Stone_Walls")
    A.tube(A.stonework, M, 0, 4.0, 28.6, 34.0, 7.0, 7.0, LIME[0], 24)
    A.tube(A.stonework, M, 0, 4.0, 28.6, 29.4, 7.5, 7.5, TRIM[1], 24)
    for k in range(8):
        t = 2 * PI * k / 8
        f = M @ frame(math.cos(t) * 7.0, 4.0 + math.sin(t) * 7.0, 0, t + PI / 2)
        A.box(A.stonework, f, (0, -0.25, 31.6), (1.2, 0.8, 4.6), TRIM[0])
        t2 = t + PI / 8
        g = M @ frame(math.cos(t2) * 7.0, 4.0 + math.sin(t2) * 7.0, 0, t2 + PI / 2)
        extrude(A.glow, g, [(-0.8, 30.2), (0.8, 30.2), (0.8, 32.4), (0, 33.2), (-0.8, 32.4)], "y", -0.25, -0.05, GLOW)
        A.box(A.stonework, g, (0, -0.35, 29.95), (2.2, 0.8, 0.5), TRIM[1])
    A.tube(A.stonework, M, 0, 4.0, 34.0, 34.9, 7.8, 7.6, TRIM[0], 24)
    dome(0, 4.0, 34.9, 7.2, 6.4, TEAL, ribs=12, rows=6)
    for k in range(8):
        t = 2 * PI * (k + 0.5) / 8
        A.box(A.glow, M, (math.cos(t) * 1.3, 4.0 + math.sin(t) * 1.3, 42.3), (0.25, 0.9, 1.8), GLOW, 0.0, Matrix.Rotation(t, 3, "Z"))
        t = 2 * PI * k / 8
        A.box(A.props, M, (math.cos(t) * 1.45, 4.0 + math.sin(t) * 1.45, 42.3), (0.3, 0.3, 2.4), TRIM[0])
    A.tube(A.props, M, 0, 4.0, 40.9, 41.2, 2.0, 2.0, TRIM[1], 12)
    A.tube(A.props, M, 0, 4.0, 43.5, 43.8, 2.0, 1.9, GOLD, 12)
    A.tube(A.roof, M, 0, 4.0, 43.8, 45.4, 1.8, 0.3, TEAL[2], 12)
    A.props.blob(M @ Vector((0, 4.0, 45.9)), 0.6, GOLD)
    A.box(A.props, M, (0, 4.0, 47.0), (0.22, 0.22, 1.6), IRON)


def exchange_grounds():
    A.use("Stone_Base")
    for s in (-1, 1):
        lamp_post(M, s * 23.8, -20.4, 11.0)
        planter(M, s * 25.0, -15.4, 2.4, 5.0, 1.8)
        bench(M, s * 12.0, -14.6, 0.0, 1.24, 5.0, LIGHTWOOD, True, True)
        banner("Front" + ("West" if s < 0 else "East"), M, s * 20.0, -13.0, 24.2, 3.2, 7.0)
        A.ivy(Face(E_OUT[2], E_OUT[3]).f @ frame(0, -1.6, 0), s * 8.0, 1.0, 2.5, 12.0, 24)


def exchange_interior(edge_of):
    A.use("Stone_Base", "Body_Interior")
    tiles(A.stonework, -23.0, 23.0, 23, -9.0, 17.0, 13, E_FL,
          lambda i, j: LIMED[0] if i in (0, 22) or j in (0, 12) else (TRIM[0] if (i + j) % 2 == 0 else LIME[3]))
    extrude(A.props, M, star(0, -5.6, 2.6, 1.0, 8), "z", E_FL, E_FL + 0.05, GOLD)
    extrude(A.props, M, circle(0, -5.6, 0.8, 12), "z", E_FL + 0.05, E_FL + 0.09, NAVY)
    linings(E_OUT, E_ROOM, E_OPEN, edge_of, E_FL, E_CEIL, 5.6)
    # ceiling: transverse ribs, a deep cove, gold rosettes and the glowing oculus under the dome
    A.box(A.body, M, (0, 4.0, E_CEIL + 0.5), (46.0, 26.0, 1.0), PLASTER_IN)
    ring(A.body, E_ROOM, -1.0, 0.0, E_CEIL - 1.1, E_CEIL, [TRIM[0]])
    ring(A.body, E_ROOM, -1.4, -1.0, E_CEIL - 1.5, E_CEIL - 1.1, [GOLD])
    for x in (-17.25, -11.5, -5.75, 5.75, 11.5, 17.25):
        A.box(A.body, M, (x, 4.0, E_CEIL - 0.45), (1.1, 24.0, 0.9), TRIM[1])
        for y in (-3.5, 11.5):
            A.box(A.props, M, (x, y, E_CEIL - 1.03), (0.8, 0.8, 0.25), GOLD)
    A.tube(A.glow, M, 0, 4.0, E_CEIL - 0.45, E_CEIL - 0.3, 4.6, 4.6, GLOW, 24)
    A.tube(A.props, M, 0, 4.0, E_CEIL - 0.28, E_CEIL - 0.1, 5.4, 5.4, GOLD, 24)
    # pilasters and sconces on the side walls, merchants' portraits and banners
    for side, at in (("w", -23.0), ("e", 23.0)):
        for pos in (-1.0, 7.0):
            f = wall_frame(side, pos, at)
            A.box(A.body, f, (0, -0.35, (E_FL - 0.1 + E_CEIL - 1.5) / 2), (1.6, 0.7, E_CEIL - 1.5 - E_FL + 0.1), TRIM[0])
            A.box(A.props, f, (0, -0.85, E_CEIL - 2.2), (2.0, 0.3, 0.4), GOLD)
            sconce(f @ frame(0, -0.7, 0), 0, 0, 10.0)
        banner("Hall" + side.upper(), wall_frame(side, 15.0, at), 0, -0.6, 19.8, 3.0, 6.5)
        framed(wall_frame(side, -7.9, at), 0, 0, 13.4, 2.0, 3.0, [hexc(CITY_TIMBER_DARK[0]), PLASTERS[0], RED, NAVY])
    # waiting benches, the brass rail with gaps at each teller, four counters with grilles and stools behind
    for s in (-1, 1):
        bench(M, s * 20.6, -5.6, -s * PI / 2, E_FL, 5.0, LIGHTWOOD)
        bench(M, s * 10.0, -6.4, PI, E_FL, 6.0, LIGHTWOOD)
    for x0, x1 in ((-23.0, -17.0), (-13.0, -7.0), (-3.0, 3.0), (7.0, 13.0), (17.0, 23.0)):
        a, b = max(x0, -22.8), min(x1, 22.8)
        n = max(1, int((b - a) / 1.5))
        for k in range(n + 1):
            A.tube(A.body, M, a + k * (b - a) / n, -2.4, E_FL - 0.1, E_FL + 2.9, 0.18 if 0 < k < n else 0.3, 0.18 if 0 < k < n else 0.3, GOLD, 8)
        A.box(A.body, M, ((a + b) / 2, -2.4, E_FL + 3.0), (b - a + 0.6, 0.45, 0.3), GOLD)
        A.box(A.body, M, ((a + b) / 2, -2.4, E_FL + 1.0), (b - a, 0.2, 0.2), GOLD)
    for x0, x1 in ((-19.0, -9.85), (-9.15, -0.35), (0.35, 9.15), (9.85, 19.0)):
        cx = (x0 + x1) / 2
        counter(M @ frame(cx, 3.0, 0, 0), -(x1 - x0) / 2, (x1 - x0) / 2, 0.0, E_FL, 2.4, 3.6, OAK2, TRIM[0], GOLD)
        gz = E_FL + 3.6
        for s in (-1, 1):
            A.box(A.body, M, (cx + s * ((x1 - x0) / 2 - 0.35), 3.2, gz + 2.6), (0.5, 0.5, 5.2), OAK)
        A.box(A.body, M, (cx, 3.2, gz + 5.45), ((x1 - x0) - 0.2, 0.6, 0.5), OAK)
        A.box(A.props, M, (cx, 3.0, gz + 5.0), ((x1 - x0) - 1.2, 0.12, 0.3), GOLD)
        for k in range(int((x1 - x0 - 1.2) / 0.5)):
            bx = x0 + 0.85 + k * 0.5
            if abs(bx - cx) < 1.3:
                continue
            A.box(A.props, M, (bx, 3.2, gz + 2.55), (0.1, 0.1, 4.7), GOLD)
        extrude(A.props, M @ frame(cx, 3.2, 0), [(-1.3, gz + 2.6), (1.3, gz + 2.6), (1.3, gz + 3.8), (0, gz + 4.6), (-1.3, gz + 3.8)], "y", -0.06, 0.06, GOLD)
        A.box(A.props, M, (cx, 2.2, gz + 0.06), (2.2, 1.1, 0.12), NAVY)
        for k in range(3):
            A.tube(A.props, M, cx - 0.6 + k * 0.6, 2.4, gz + 0.12, gz + 0.32 + 0.12 * k, 0.25, 0.25, GOLD, 8)
        chair(M, cx + 2.4, 6.4, 0.0, E_FL, NAVY, OAK2)
        npc(M, cx - 1.2, 6.0, E_FL)
    # the vault room walls with a framed opening; ledger shelves on its outer sides; clerks' desks in the corners
    A.use("Stone_Walls", "Body_Interior")
    for s in (-1, 1):
        A.box(A.stonework, M, (s * 6.0, 10.0, (E_FL - 0.1 + E_CEIL) / 2), (6.0, 1.0, E_CEIL - E_FL + 0.1), LIME[2])
        A.box(A.stonework, M, (s * 9.0, 13.75, (E_FL - 0.1 + E_CEIL) / 2), (1.0, 6.5, E_CEIL - E_FL + 0.1), LIME[2])
        A.box(A.stonework, M, (s * 3.5, 9.25, E_FL + 6.0), (1.0, 0.5, 12.0), TRIM[0])
        bookcase(M @ frame(s * 9.5, 13.75, 0, s * PI / 2), -3.0, 3.0, -0.2, E_FL, 4, 1, 1.4, 2.3)
        A.box(A.body, M, (s * 16.0, 15.0, E_FL + 3.35), (6.0, 2.4, 0.3), LIGHTWOOD)
        for q in (-1, 1):
            A.box(A.body, M, (s * 16.0 + q * 2.6, 15.0, E_FL + 1.65), (0.4, 2.0, 3.3), OAK)
        A.box(A.props, M, (s * 16.0 - 1.0, 15.0, E_FL + 3.56), (1.6, 1.2, 0.12), PAPER[0])
        A.box(A.glow, M, (s * 16.0 + 1.8, 15.4, E_FL + 4.0), (0.35, 0.35, 0.8), GLOW)
        chair(M, s * 16.0, 12.5, PI, E_FL, NAVY, OAK2)
    A.box(A.stonework, M, (0, 10.0, (E_FL + 11.0 + E_CEIL) / 2), (6.0, 1.0, E_CEIL - E_FL - 11.0), LIME[2])
    A.box(A.stonework, M, (0, 9.25, E_FL + 11.4), (8.0, 0.5, 0.8), TRIM[0])
    A.box(A.props, M, (0, 9.0, E_FL + 13.0), (4.0, 0.3, 1.2), GOLD)
    # inside the vault: the great round door, shelves of gold bars, strongboxes, a lantern
    vf = wall_frame("b", 0.0, 17.0)
    cz = E_FL + 5.4
    extrude(A.stonework, vf, circle(0, cz, 5.2, 28), "y", -0.7, 0.0, TRIM[1])
    extrude(A.body, vf, circle(0, cz, 4.6, 28), "y", -1.2, -0.7, STEEL[0])
    extrude(A.body, vf, circle(0, cz, 4.0, 28), "y", -1.6, -1.2, STEEL[1])
    extrude(A.props, vf, circle(0, cz, 1.2, 16), "y", -2.0, -1.6, GOLD)
    for k in range(3):
        A.box(A.props, vf, (0, -1.8, cz), (5.6, 0.3, 0.4), GOLD, 0.0, Matrix.Rotation(k * PI / 3, 3, "Y"))
    for k in range(12):
        t = 2 * PI * k / 12
        A.box(A.props, vf, (math.cos(t) * 4.3, -1.35, cz + math.sin(t) * 4.3), (0.5, 0.3, 0.5), STEEL[2])
    for s in (-1, 1):
        A.box(A.props, vf, (s * 4.9, -1.0, cz + 2.2), (0.8, 0.9, 1.4), IRON)
        A.box(A.props, vf, (s * 4.9, -1.0, cz - 2.2), (0.8, 0.9, 1.4), IRON)
    for s in (-1, 1):
        x = s * 7.7
        for z in (E_FL + 2.0, E_FL + 4.4):
            A.box(A.body, M, (x, 13.75, z), (1.4, 6.0, 0.25), OAK)
            for i in range(5):
                for j in range(2):
                    A.box(A.props, M, (x - 0.3 + j * 0.6, 11.4 + i * 1.15, z + 0.27), (0.45, 0.9, 0.3), GOLD)
                A.box(A.props, M, (x, 11.7 + i * 1.15, z + 0.57), (0.45, 0.9, 0.3), GOLD)
        for q in (-1, 1):
            A.box(A.body, M, (x, 13.75 + q * 2.9, E_FL + 2.3), (1.4, 0.3, 4.6), OAK)
    for x, y in ((-3.6, 12.2), (3.8, 12.0)):
        A.box(A.props, M, (x, y, E_FL + 0.9), (2.4, 1.6, 1.8), OAK2, 0.1)
        for q in (-0.7, 0.7):
            A.box(A.props, M, (x + q, y, E_FL + 0.9), (0.25, 1.7, 1.9), IRON)
        A.box(A.props, M, (x, y - 0.85, E_FL + 1.2), (0.4, 0.1, 0.5), GOLD)
    A.box(A.props, M, (0, 13.6, E_CEIL - 0.6), (0.3, 0.3, 1.2), IRON)
    lantern(M, 0, 13.6, E_CEIL - 1.2, 0.9)
    for x in (-11.0, 11.0):
        chandelier(M, x, -5.0, 14.5, 2.6, 8, 6.5)
    npc(M, 4.2, -7.5, E_FL)
    npc(M, 5.6, 14.2, E_FL)


def exchange():
    global A, M
    M = plot_frame(15)
    A = Bldg("Exchange", ("Stone_Walls", "Stone_Base", "Body_Interior", "Body_Upper"))
    A.plot = 15
    rng.seed(1501)
    edge_of = exchange_walls()
    exchange_loggia()
    exchange_dome()
    exchange_grounds()
    exchange_interior(edge_of)
