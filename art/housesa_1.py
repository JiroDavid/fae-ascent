"""Houses #28 Herbalist's Cottage, #29 Scholar's House and #30 Tower House for housesa.py."""


def win_(pt, w=3.6, sill=4.52, spring=9.02, rad=1.4):
    return (pt, "win", w, sill, spring, rad)


def door_(pt, w=5.0, spring=8.52, rad=1.6):
    return (pt, "door", w, 1.02, spring, rad)


# =========================================================================================================================
# #28 HERBALIST'S COTTAGE: a storey and a half of stone under a steep roof with two dormers, a timber knee storey, an
# outside chimney on the west gable, a glasshouse of glowing herbs on the east, drying racks and planters in front
# =========================================================================================================================
def herbalist():
    hstart("Herbalist", 28, 2828)
    MT, Z2, Z3 = 14.0, 14.6, 19.0
    X0, Y0, X1, Y1 = -14.0, -9.4, 13.0, 13.2
    OUT = rect(X0, Y0, X1, Y1)
    RX0, RY0, RX1, RY1 = X0 + INSET, Y0 + INSET, X1 - INSET, Y1 - INSET
    OPEN = [door_((2, Y0)), win_((-8, Y0)), win_((8.5, Y0)), win_((-10.5, Y1)),
            win_((X0, -5.0)), win_((X0, 9.5)), door_((X1, -2.0), 4.8, 8.52, 1.5), win_((X1, 10.4), 3.0)]
    zlo = footing(OUT)
    A.use("Stone_Walls", "Body_Frame")
    hwalls(OUT, OPEN, 1.0, MT)
    belt(OUT, MT)
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, Y0, X1, Y1), Z2, Z3 - Z2, {0: "xxxxxxx", 1: "xsxsx", 2: "xxxxxxx", 3: "xxxxx"}, SHUT["teal"])
    A.roofing(M, -0.5, 1.9, Z3, 28.5, 24.2, 12.0, TERRA, "x", 0.8, 0.8, PLASTERS[0])
    RZ = Z3 - 0.5 + 12.0
    for x in (-7.5, 6.0):
        A.dormer(M, x, -8.0, Z3 + 0.4, TERRA)
    A.gable_front(M, 13.75, 1.9, Z3, 24.2, 12.0, 1, PI / 2)
    sword_vane(-6.0, 1.9, RZ + 0.45)
    hstack(-17.4, 0.9, -14.6, 5.1, zlo, 33.4)

    # -- inside: one big kitchen-apothecary room, a loft under the roof reached by a stair along the back wall
    A.use("Stone_Base", "Body_Interior")
    hlinings(OUT, OPEN, FL, MT)
    planks(RX0, RX1, RY0, RY1, FL)
    threshold(2.0, Y0, 5.0)
    threshold(X1, -2.0, 4.8, PI / 2)
    door_leaves(2.0, RY0, 4.6, 8.0)
    deck(X0 + 1.0, X1 - 1.0, Y0 + 1.0, Y1 - 1.0, Z2, holes=[(-3.6, 3.5, 7.7, Y1 - 1.0)])
    stair(9.0, 9.8, 12.6, FL, Z2, 4.0, PI / 2, rail=-1)
    railing([(3.5, 12.0), (3.5, 7.7), (-3.2, 7.7)], Z2)
    trusses((-9.0, -3.0, 3.0, 9.0), -5.2, 9.0, 21.0, 1.9, RZ - 0.6)

    # hearth on the west wall with a mana cauldron, an armchair and a rug
    hearth(IW(RX0, 3.0, PI / 2), 7.0, 11.0)
    cauldron(-9.3, 3.0, FL + 0.3)
    armchair(-6.6, 7.6, -PI / 2, FL, hexc(CITY_GREEN_ROOF[1]))
    rug(-7.0, 3.0, 5.0, 8.0, NAVY)
    # the apothecary table: mortar, jars, herb bundles, an open book
    g, tf = dtable(-3.0, 1.0, 8.0, 3.4)
    A.tube(A.props, tf, -2.5, 0.2, 3.4, 4.2, 0.6, 0.7, LIME[2], 10)
    A.box(A.props, tf, (-2.3, 0.2, 4.6), (0.25, 0.25, 1.4), OAK2, 0.0, Matrix.Rotation(0.4, 3, "Y"))
    for k in range(5):
        A.tube(A.props, tf, 0.2 + k * 0.7, -0.6 + 0.4 * (k % 2), 3.4, 4.2 + 0.25 * (k % 3), 0.3, 0.25, (hexc(CITY_TEAL[0]), GOLD, WINE, LINEN, MANA2)[k], 8)
    A.box(A.props, tf, (2.6, 0.4, 3.48), (2.2, 1.6, 0.16), PAPER)
    A.box(A.props, tf, (2.6, 0.4, 3.6), (0.12, 1.6, 0.12), OAK2)
    for k in range(4):
        A.props.blob(tf @ Vector((-0.6 + k * 0.5, 1.0, 3.7)), 0.35, rng.choice(GREENS), 0.6)
    crystal(A.glow, tf, 1.2, 1.1, 4.1, 0.25, 0.8)
    stool(-5.5, -1.7)
    stool(-0.6, -1.7)
    npc(-3.1, -2.1)
    # dining by the front window
    dtable(6.8, -3.6, 5.6, 3.6, 0.0, FL, 3.4, True, False, LINEN)
    chair(5.2, -6.2, PI)
    chair(8.4, -6.2, PI)
    chair(6.8, -0.6, 0.0)
    # the kitchen run on the east wall, shelves of jars on the back wall, an herb cabinet by the west window
    kitchen(IW(RX1, 3.6, -PI / 2), 0.0, 6.0)
    npc(8.4, 3.6)
    jars(IW(-5.6, RY1, 0.0), 0.0, 4.0, FL + 6.0, 1.2, None, 1)
    jars(IW(-5.6, RY1, 0.0), 0.0, 4.0, FL + 8.2, 1.2, None, 1)
    wardrobe(IW(RX0, -2.4, PI / 2), 0.0, 3.6, 7.6)
    for y in (-4.6, 4.4):
        herbs_hanging(-11.0, -1.0, y, 13.0)
    mana_lantern(M, -3.0, 1.0, 13.15, 1.0)
    lantern(M, 6.8, -3.6, 13.15, 0.9)
    for x in (-1.0, 9.0):
        sconce(IW(x, RY1, 0.0), 0.0, FL + 7.2)

    # the loft: a double bed under the ridge, a chest, a writing desk, more herbs drying from the trusses
    bed(-8.6, 1.9, PI / 2, Z2, True, hexc(CITY_GREEN_ROOF[1]))
    chest(-3.2, 1.9, PI / 2, Z2)
    dtable(8.6, 1.9, 3.0, 5.0, 0.0, Z2, 3.4)
    chair(6.5, 1.9, PI / 2, Z2)
    A.box(A.props, M, (8.6, 1.2, Z2 + 3.48), (1.8, 1.4, 0.16), PAPER)
    crystal(A.glow, M, 8.8, 3.4, Z2 + 4.0, 0.3, 1.0)
    npc(1.0, 0.0, Z2)
    herbs_hanging(-2.0, 6.0, -2.6, Z2 + 7.4)
    mana_lantern(M, 0.0, 1.9, Z2 + 11.6, 0.9)

    # -- the glasshouse on the east: a stone kerb, oak posts, glass walls and a sloping glass roof, glowing herb beds
    A.use("Stone_Base", "Body_Frame")
    GX0, GX1, GY0, GY1 = 13.6, 19.6, -6.6, 8.6
    extrude(A.stonework, M, rect(GX0, GY0, GX1, GY1), "z", zlo - 0.2, FL - 0.4, LIMED[0])
    flags(A.stonework, 13.85, 18.75, -5.75, 7.75, FL, PAVE, 2.2)
    KZ, KX, KY0, KY1 = 3.6, 19.15, -6.15, 8.15
    for c, sz in (((KX, 1.0), (0.8, 15.1)), ((16.2, KY0), (5.1, 0.8)), ((16.2, KY1), (5.1, 0.8))):
        A.box(A.stonework, M, (c[0], c[1], (zlo + KZ) / 2), (sz[0], sz[1], KZ - zlo), LIME[1], 0.08)
        A.box(A.stonework, M, (c[0], c[1], KZ + 0.1), (sz[0] + 0.3, sz[1] + 0.3, 0.4), TRIM[0], 0.06)
    ZE, ZW = 9.8, 12.8

    def zr(x):
        return ZE + (ZW - ZE) * (KX - x) / (KX - 13.8)
    b = A.R["Body_Frame"]
    for y in (KY0, -2.6, 1.0, 4.6, KY1):
        A.box(b, M, (KX, y, (KZ + 0.3 + ZE) / 2), (0.6, 0.6, ZE - KZ - 0.3), OAK)
        A.beam(M, (KX + 0.3, y, ZE + 0.1), (13.8, y, zr(13.8) + 0.1), 0.5, 0.5, OAK2, (0, 0, 1), b)
    for y in (KY0, KY1):
        A.box(b, M, (16.4, y, (KZ + 0.3 + zr(16.4)) / 2), (0.5, 0.6, zr(16.4) - KZ - 0.3), OAK)
    A.box(b, M, (KX, 1.0, ZE + 0.2), (0.7, 15.0, 0.4), OAK)
    A.box(b, M, (14.0, 1.0, ZW + 0.25), (0.5, 15.0, 0.5), OAK)
    for ya, yb in ((KY0, -2.6), (-2.6, 1.0), (1.0, 4.6), (4.6, KY1)):
        A.box(A.glow, M, (KX, (ya + yb) / 2, (KZ + 0.3 + ZE) / 2), (0.12, yb - ya - 0.6, ZE - KZ - 0.5), MANA2)
        slab4(A.glow, [(KX + 0.1, ya + 0.3, ZE + 0.05), (KX + 0.1, yb - 0.3, ZE + 0.05), (13.9, yb - 0.3, ZW + 0.05), (13.9, ya + 0.3, ZW + 0.05)], 0.12, MANA2)
    for y in (KY0, KY1):
        for xa, xb in ((13.9, 16.15), (16.65, 18.85)):
            slab4(A.glow, [(xa, y, KZ + 0.35), (xb, y, KZ + 0.35), (xb, y, zr(xb) - 0.3), (xa, y, zr(xa) - 0.3)], 0.12, MANA2)
    for y in (-3.4, 3.4):
        planter(18.2, y, FL, 5.6, 1.1, True, PI / 2, 1.8)
    g = A.R["Body_Frame"]
    A.box(A.props, M, (15.0, 7.1, FL + 1.6), (2.4, 1.0, 0.3), LIGHTWOOD)
    for k in range(3):
        A.tube(A.props, M, 14.4 + k * 0.6, 7.1, FL + 1.75, FL + 2.4, 0.25, 0.3, hexc(CITY_TERRA[k]), 8)
    npc(15.4, 1.0)
    mana_lantern(M, 16.2, 1.0, zr(16.2) - 0.1, 0.8)

    # -- outside: a double flight to the door, runes and a mana lantern by it, drying racks, planters, a lamp
    stoop(2.0, Y0, 6.4, 2.4, (-1, 1))
    Ff = Face(OUT[0], OUT[1])
    for s in (-1, 1):
        runes(Ff.f @ frame(0, -1.0, 0), Ff.lx((2.0 + s * 3.4, Y0)), 12.6, 2.2)
    wall_mana(Ff.f, Ff.lx((-2.2, Y0)), 7.6)
    for x0, x1, y in ((-19.0, -11.4, -12.6),):
        for x in (x0 + 0.3, x1 - 0.3):
            for s in (-1, 1):
                A.beam(M, (x, y + s * 1.0, G(x, y) - 0.3), (x, y, 7.4), 0.4, 0.4, OAK, (1, 0, 0), A.props)
        herbs_hanging(x0, x1, y, 7.2)
    for x in (-17.6, -13.6):
        A.barrel(M @ frame(x, -9.6, G(x, -9.6) - 0.2), 0, 0, 1.2, 3.0, 0.0)
    planter(12.6, -12.6, G(12.6, -12.6) - 0.2, 5.0, 1.8)
    planter(17.6, -12.6, G(17.6, -12.6) - 0.2, 3.6, 1.8)
    planter(-17.8, 10.6, G(-17.8, 10.6) - 0.2, 1.8, 4.6)
    lamp_post(9.4, -13.6)
    bench_seat(-10.0, -13.8, 4.6, G(-10.0, -13.8) - 0.1, 0.0)
    logs(M @ frame(-17.4, -4.4, G(-17.4, -4.4) - 0.1), 0, 0, 9, 3.4, 0.5)
    A.barrel(M @ frame(16.8, 11.6, G(16.8, 11.6) - 0.2), 0, 0, 1.3, 3.2, 0.0)


# =========================================================================================================================
# #29 SCHOLAR'S HOUSE: stone ground floor, a jettied timber storey with its tall gable to the street and an oriel, a round
# observatory turret on the corner with a ribbed teal dome and a brass telescope; a library inside
# =========================================================================================================================
def scholar():
    hstart("Scholar", 29, 2929)
    MT, Z2, Z3 = 14.0, 14.6, 24.4
    X0, Y0, X1, Y1 = -13.5, -9.4, 13.5, 13.2
    UY0 = Y0 - 1.0
    OUT = rect(X0, Y0, X1, Y1)
    RX0, RY0, RX1, RY1 = X0 + INSET, Y0 + INSET, X1 - INSET, Y1 - INSET
    OPEN = [door_((-2.0, Y0)), win_((-9.5, Y0), 3.6, 5.52, 9.52), win_((5.5, Y0)), win_((X0, -4.2)), win_((X0, 9.6)),
            win_((X1, 9.0), 3.0), win_((10.0, Y1), 3.0), win_((-6.0, Y1), 3.0, 10.02, 12.02, 1.2), win_((2.6, Y1), 3.0, 10.02, 12.02, 1.2)]
    zlo = footing(OUT)
    A.use("Stone_Walls", "Body_Frame")
    hwalls(OUT, OPEN, 1.0, MT)
    belt(OUT, MT)
    # the jetty: oak brackets under the overhanging front of the timber storey
    Ff = Face(OUT[0], OUT[1])
    for k in range(7):
        x = -12.4 + k * 4.0
        A.box(A.body, M, (x, Y0 - 0.95, MT - 0.25), (0.8, 1.9, 0.5), OAK)
        A.beam(M, (x, Y0 - 0.7, MT - 3.0), (x, Y0 - 1.6, MT - 0.4), 0.6, 0.6, OAK2, (1, 0, 0))
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, UY0, X1, Y1), Z2, Z3 - Z2, {0: "xsxsx", 1: "xsxx", 2: "xsxsx", 3: "xsxsx"}, SHUT["teal"], True)
    A.roofing(M, 0.0, 1.4, Z3, 28.6, 25.1, 11.0, TERRA, "y", 0.8, 0.4, PLASTERS[0])
    RZ = Z3 - 0.5 + 11.0
    A.gable_front(M, 0.0, -11.15, Z3, 28.6, 11.0, 0)
    # a round star window in the street gable
    gf = M @ frame(0.0, -11.15, Z3)
    extrude(A.body, gf, circle(0, 4.6, 2.2, 16), "y", -0.75, -0.45, OAK)
    extrude(A.glow, gf, circle(0, 4.6, 1.7, 16), "y", -0.62, -0.3, GLOW)
    extrude(A.props, gf, star(0, 4.6, 1.5, 0.6, 4), "y", -0.95, -0.7, GOLD)
    sword_vane(0.0, 12.2, RZ + 0.45, PI / 2)
    # the oriel over the door on the timber storey
    ox, oy = -5.4, UY0
    of = M @ frame(ox, oy, Z2)
    A.box(A.body, of, (0, -0.975, 4.35), (6.2, 1.85, 6.3), PLASTERS[1])
    A.box(A.body, of, (0, -1.15, 0.85), (7.0, 2.3, 0.7), OAK)
    A.box(A.body, of, (0, -1.15, 7.75), (7.0, 2.3, 0.5), OAK)
    extrude(A.body, of, [(-3.0, -0.1), (3.0, -0.1), (1.6, -2.4), (-1.6, -2.4)], "y", -2.0, -0.1, OAK2)
    for k in range(3):
        A.box(A.glow, of, (-2.0 + 2.0 * k, -1.95, 4.3), (1.6, 0.12, 4.8), GLOW)
        A.box(A.body, of, (-3.0 + 2.0 * k, -2.0, 4.3), (0.4, 0.3, 6.4), OAK)
    A.box(A.body, of, (3.0, -2.0, 4.3), (0.4, 0.3, 6.4), OAK)
    for s_ in (-1, 1):
        A.box(A.glow, of, (s_ * 3.12, -1.0, 4.3), (0.12, 1.2, 4.8), GLOW)
    slope_roof(M @ frame(ox, oy - 2.5, 0), 7.6, 2.8, Z2 + 8.1, 1.85, TERRA)
    mana_lantern(of, 0, -2.0, 0.6, 0.7)

    # -- the observatory turret on the front-east corner
    A.use("Stone_Walls", "Body_Frame")
    TX, TY, TR = 15.4, -10.6, 3.2
    extrude(A.R["Stone_Base"], M, circle(TX, TY, TR + 0.5, 20), "z", zlo - 0.1, 1.37, LIMED[0])
    round_tower(TX, TY, TR, 1.37, 29.0, [(-PI / 4, 6.0, 9.5), (-PI / 4 - 0.6, 17.0, 20.5), (-PI / 4 + 0.6, 23.5, 26.5)], 18)
    annulus(A.stonework, TX, TY, TR - 0.5, TR + 0.9, 29.0, 29.8, TRIM[0], 20)
    for k in range(12):
        t = 2 * PI * k / 12
        A.box(A.stonework, M @ frame(TX, TY, 0, t), (TR + 0.55, 0, 28.45), (1.0, 0.9, 1.1), LIMED[k % 2], 0.08)
    dome(TX, TY, 29.8, 3.0, TEAL)
    A.box(A.roof, M @ frame(TX, TY, 0, -PI / 4), (1.6, 0, 31.6), (1.6, 0.8, 2.4), TIMBER_DARK, 0.0, Matrix.Rotation(-0.6, 3, "Y"))
    tf = M @ frame(TX, TY, 31.0, -PI / 4) @ Matrix.Rotation(1.0, 4, "Y")
    A.tube(A.props, tf, 0, 0, 1.0, 4.4, 0.42, 0.55, GOLD, 10)
    A.tube(A.props, tf, 0, 0, 4.4, 4.8, 0.62, 0.62, TIMBER_DARK, 10)
    A.tube(A.props, tf, 0, 0, 2.2, 2.5, 0.6, 0.6, NAVY, 10)

    # -- inside: the library and kitchen below, bedroom and study above
    A.use("Stone_Base", "Body_Interior")
    hlinings(OUT, OPEN, FL, MT)
    planks(RX0, RX1, RY0, RY1, FL, along="y")
    threshold(-2.0, Y0, 5.0)
    door_leaves(-2.0, RY0, 4.6, 7.4)
    deck(X0 + 1.0, X1 - 1.0, Y0 + 0.35, Y1 - 1.0, Z2, holes=[(8.1, X1 - 1.0, -0.5, 7.6)], jspan=(RY0, RY1))
    stair(10.2, -5.0, 12.6, FL, Z2, 4.0, 0.0, rail=-1)
    railing([(12.3, -0.5), (8.1, -0.5), (8.1, 7.4)], Z2)
    for y in (-5.0, 2.0, 9.0):
        A.box(A.R["Body_Interior"], M, (0, y, Z3 + 0.6), (21.0, 1.0, 1.2), OAK)
        A.box(A.R["Body_Interior"], M, (0, y, (Z3 + 1.2 + RZ - 0.6) / 2), (0.8, 0.8, RZ - 0.6 - Z3 - 1.2), OAK)
        for s_ in (-1, 1):
            A.beam(M, (s_ * 0.3, y, Z3 + 1.4), (s_ * 6.0, y, Z3 + 1.2 + (RZ - Z3) * 0.42), 0.55, 0.55, OAK2, (0, 1, 0), A.R["Body_Interior"])
    # hearth with a chimney stack up the west wall
    hearth(IW(RX0, 3.5, PI / 2), 7.0, 10.5)
    hstack(-12.6, 2.0, -9.8, 5.0, FL + 10.5, 29.5)
    armchair(-6.8, 6.6, -PI / 2, FL, NAVY)
    rug(-7.6, 3.5, 4.6, 8.4, WINE)
    # kitchen corner and a round dining table
    kitchen(IW(-9.0, RY0, PI), 0.0, 6.0, FL, 2.4, False, False)
    jars(IW(RX0, -6.4, PI / 2), 0.0, 2.6, FL + 7.0, 1.0)
    dtable(-6.4, -1.6, 3.6, 3.6, 0.0, FL, 3.4, True, True, LINEN)
    chair(-9.0, -1.6, PI / 2)
    chair(-3.8, -1.6, -PI / 2)
    chair(-6.4, 0.9, 0.0)
    npc(-9.0, -4.8)
    # the library: bookcases on the back wall, a long reading table, a lectern with a glowing tome, a globe
    bookcase(IW(-7.0, RY1 - 0.3, 0.0), 0.0, 9.6, FL, 9.6, 1.3, 5, True)
    bookcase(IW(3.0, RY1 - 0.3, 0.0), 0.0, 8.4, FL, 9.6, 1.3, 5)
    g, tf = dtable(1.6, 4.0, 7.4, 3.4)
    for k in range(4):
        A.box(A.props, tf, (-2.6 + k * 1.7, -0.6 + 0.5 * (k % 2), 3.5 + 0.08 * k), (1.2, 1.6, 0.24), BOOKS[k])
    A.box(A.props, tf, (1.4, 0.6, 3.46), (2.4, 1.6, 0.12), PAPER)
    A.tube(A.props, tf, 2.9, 0.9, 3.4, 4.0, 0.3, 0.25, NAVY, 8)
    crystal(A.glow, tf, -3.0, 0.9, 4.0, 0.25, 0.8)
    for x in (-0.4, 3.6):
        chair(x, 1.4, PI)
        chair(x, 6.6, 0.0)
    npc(1.6, -0.4)
    lf = F_(6.2, 8.6, FL, 0.0)
    A.tube(A.props, lf, 0, 0, 0.0, 0.4, 1.0, 0.9, OAK, 8)
    A.box(A.props, lf, (0, 0, 2.2), (0.6, 0.6, 3.6), OAK2)
    A.box(A.props, lf, (0, 0, 4.2), (2.4, 1.8, 0.4), OAK, 0.0, Matrix.Rotation(-0.35, 3, "X"))
    A.box(A.glow, lf, (0, -0.05, 4.5), (1.8, 1.3, 0.12), MANA, 0.0, Matrix.Rotation(-0.35, 3, "X"))
    gf2 = F_(5.6, -4.6, FL, 0.0)
    A.tube(A.props, gf2, 0, 0, 0.0, 0.4, 1.0, 0.9, OAK, 8)
    A.tube(A.props, gf2, 0, 0, 0.4, 3.0, 0.25, 0.25, OAK2, 6)
    A.props.blob(gf2 @ Vector((0, 0, 4.2)), 1.2, hexc(CITY_TEAL[2]))
    A.tube(A.props, gf2 @ frame(0, 0, 4.2) @ Matrix.Rotation(0.4, 4, "X"), 0, 0, -0.15, 0.15, 1.45, 1.45, GOLD, 16)
    for k in range(4):
        leaf(A.props, gf2 @ Vector((0.9 * math.cos(k * 1.7), 0.9 * math.sin(k * 1.7), 4.2 + 0.5 * math.sin(k))), 0.45, hexc(CITY_LAWN[k % 3]), 0.5)
    chandelier(1.6, 4.0, 10.4, 13.2, 2.2, 6)
    mana_lantern(M, -6.4, -1.6, 13.15, 0.9)
    for x in (-10.0, 6.0):
        sconce(IW(x, RY0, PI), 0.0, FL + 7.6)

    # upstairs: a canopy bed, wardrobe, a writing desk in the oriel, a telescope at the gable, bookcase and star chart
    bed(-6.0, 7.9, 0.0, Z2, True, NAVY, True)
    chest(-6.0, 2.7, 0.0, Z2, 3.4, None, True)
    wardrobe(IW(X0 + 1.15, -4.2, PI / 2), 0.0, 4.0, 8.0, 1.8, Z2)
    dtable(-5.4, -6.9, 5.2, 2.6, 0.0, Z2, 3.4)
    chair(-5.4, -4.5, 0.0, Z2, True, WINE)
    A.box(A.props, M, (-6.2, -6.9, Z2 + 3.48), (2.2, 1.6, 0.16), PAPER)
    A.tube(A.props, M, -3.8, -7.2, Z2 + 3.4, Z2 + 4.1, 0.3, 0.3, NAVY, 8)
    crystal(A.glow, M, -3.8, -6.4, Z2 + 4.2, 0.3, 1.0)
    tpf = F_(2.2, -6.4, Z2, 0.0)
    for k in range(3):
        t = 2 * PI * k / 3
        A.beam(tpf, (math.cos(t) * 1.4, math.sin(t) * 1.4, 0.0), (0, 0, 4.4), 0.25, 0.25, OAK, (0, 0, 1), A.props)
    tt = tpf @ frame(0, 0, 4.6) @ Matrix.Rotation(-1.0, 4, "X")
    A.tube(A.props, tt, 0, 0, -1.6, 2.8, 0.4, 0.55, GOLD, 10)
    A.tube(A.props, tt, 0, 0, 0.4, 0.7, 0.6, 0.6, NAVY, 10)
    bookcase(IW(3.6, Y1 - 1.15, 0.0), 0.0, 7.0, Z2, 8.0, 1.3, 4)
    cf = IW(X1 - 1.15, 4.0, -PI / 2)
    A.box(A.props, cf, (0, -0.15, Z2 + 6.4), (5.4, 0.3, 4.4), OAK)
    A.box(A.props, cf, (0, -0.35, Z2 + 6.4), (4.6, 0.12, 3.6), NAVY)
    for k in range(7):
        crystal(A.glow, cf, -1.8 + 0.6 * k, -0.45, Z2 + 5.2 + (k * 37 % 5) * 0.55, 0.12, 0.3)
    rug(-3.0, 1.0, 6.0, 7.0, NAVY, GOLD, Z2)
    npc(0.0, -2.4, Z2)
    npc(5.0, 3.0, Z2)
    mana_lantern(M, 0.0, 1.4, Z3 + 5.0, 1.0)
    chandelier(-6.0, 7.9, Z2 + 7.4, Z3 + 0.0, 1.8, 6)

    # -- outside: steps, runes, a lantern, a sword in its stone, planters, a bench, a lamp post
    stoop(-2.0, Y0, 7.0, 2.4, (0,))
    for s_ in (-1, 1):
        runes(Ff.f @ frame(0, -1.0, 0), Ff.lx((-2.0 + s_ * 3.4, Y0)), 12.6, 2.2)
    wall_mana(Ff.f, Ff.lx((2.2, Y0)), 7.6)
    sf = M @ frame(-15.6, -12.4, G(-15.6, -12.4) - 0.3)
    A.box(A.props, sf, (0, 0, 0.8), (3.4, 3.0, 1.6), LIME[3], 0.1)
    A.box(A.props, sf, (0, 0, 2.0), (2.6, 2.2, 0.8), LIME[1], 0.1)
    A.box(A.props, sf, (0, -1.13, 1.9), (1.8, 0.1, 0.5), TRIM[0])
    sword(sf, 0.0, 0.0, 6.9, 4.2, NAVY, roll=1.0)
    A.box(A.glow, sf, (0, 0, 2.48), (0.7, 0.7, 0.1), MANA)
    planter(-10.4, -12.8, G(-10.4, -12.8) - 0.2, 4.0, 1.8)
    planter(6.8, -12.8, G(6.8, -12.8) - 0.2, 4.0, 1.8)
    bench_seat(-17.2, 2.0, 5.0, G(-17.2, 2.0) - 0.1, -PI / 2, back=True)
    lamp_post(2.6, -13.4)
    flowerbox(Ff.f, Ff.lx((5.5, Y0)), 3.2, 3.6)
    A.barrel(M @ frame(17.4, 4.0, G(17.4, 4.0) - 0.2), 0, 0, 1.2, 3.0, 0.0)
    A.crate(M @ frame(17.4, 7.6, G(17.4, 7.6) - 0.1), 0, 0, 2.4, 0.0)


# =========================================================================================================================
# #30 TOWER HOUSE: a stone hall under crossing gables and, rising from its back corner, a tall square tower of three
# storeys with a teal pyramid roof, a timber balcony and a spiral stair from the hall to the top room
# =========================================================================================================================
def tower_house():
    hstart("TowerHouse", 30, 3031)
    MT, Z2 = 14.0, 14.6
    X0, Y0, X1, Y1 = -14.6, -10.0, 12.0, 12.6
    TX0, TY0 = -3.0, -2.4
    OUT = rect(X0, Y0, X1, Y1)
    TOUT = rect(TX0, TY0, X1, Y1)
    RX0, RY0, RX1, RY1 = X0 + INSET, Y0 + INSET, X1 - INSET, Y1 - INSET
    SCX, SCY, SR = 7.0, 7.6, 3.4
    rise = (Z2 - FL) / 18
    Z3 = Z2 + 12 * rise
    ZT = 32.5
    OPEN = [door_((-6.0, Y0), 5.2), win_((-11.0, Y0)), win_((2.0, Y0)), win_((8.0, Y0)), win_((X0, -4.6)), win_((X0, 7.5)),
            win_((X1, -6.0)), win_((X1, 3.0)), win_((-10.0, Y1)), win_((1.0, Y1))]
    zlo = footing(OUT)
    A.use("Stone_Walls", "Body_Frame")
    hwalls(OUT, OPEN, 1.0, MT)
    belt(OUT, MT)

    def tw(pt, lvl, w=3.0):
        return (pt, "win", w, (17.5 if lvl == 2 else 25.5), (20.5 if lvl == 2 else 28.8), 1.4)
    TOPEN = [tw((1.0, TY0), 2), ((7.0, TY0), "door", 4.6, Z3 + 0.02, Z3 + 6.1, 1.4), tw((X1, 0.5), 2), tw((X1, 8.0), 2), tw((X1, 1.0), 3),
             tw((X1, 8.0), 3), tw((-0.5, Y1), 2), tw((1.0, Y1), 3), tw((8.0, Y1), 3), tw((TX0, 1.0), 2), tw((TX0, 3.0), 3), tw((TX0, 8.5), 3)]
    hwalls(TOUT, TOPEN, Z2, ZT, big=3.2)
    A.use("Stone_Walls")
    ring(A.stonework, TOUT, -0.35, 1.2, ZT, ZT + 0.7, TRIM)
    for i in range(4):
        F = Face(TOUT[i], TOUT[(i + 1) % 4])
        n = int(F.L / 2.4)
        for k in range(n):
            A.box(A.stonework, F.f, (-F.L / 2 + (k + 0.5) * F.L / n, -1.0, ZT - 0.68 - 0.07 * (i % 2)), (1.0, 1.0, 1.0), LIMED[k % 2], 0.08)
    hip_roof((TX0 + X1) / 2, (TY0 + Y1) / 2, ZT + 0.7, X1 - TX0 + 3.4, Y1 - TY0 + 3.4, 4.9, TEAL)
    # hall roofs: a gable to the street over the west part, a lower gable over the front running into it and the tower
    A.roofing(M, -9.2, 1.3, Z2, 12.4, 23.6, 8.0, TERRA, "y", 0.2, 0.5, PLASTERS[0])
    A.roofing(M, 5.15, -6.6, Z2, 14.7, 8.0, 5.6, TERRA, "x", 0.4, 0.4, PLASTERS[0])
    A.gable_front(M, -9.2, -10.5, Z2, 12.4, 8.0, 1)
    sword_vane(-9.2, 7.0, Z2 - 0.5 + 8.0 + 0.45, PI / 2)
    # the balcony on the south face of the top room
    b = A.R["Body_Frame"]
    A.box(b, M, (7.0, TY0 - 2.25, Z3 - 0.3), (6.8, 3.3, 0.6), OAK2)
    for x in (4.1, 7.0, 9.9):
        A.beam(M, (x, TY0 - 0.9, Z3 - 3.4), (x, TY0 - 3.4, Z3 - 0.6), 0.6, 0.6, OAK, (1, 0, 0), b)
    railing([(3.9, TY0 - 0.85), (3.9, TY0 - 3.65), (10.1, TY0 - 3.65), (10.1, TY0 - 0.85)], Z3, b)
    banner("Tower", M, 2.4, TY0 - 1.05, ZT - 1.4, 3.0, 6.0, NAVY)

    # -- inside the hall
    A.use("Stone_Base", "Body_Interior")
    hlinings(OUT, OPEN, FL, MT)
    planks(RX0, RX1, RY0, RY1, FL)
    threshold(-6.0, Y0, 5.2)
    door_leaves(-6.0, RY0, 4.8, 7.4)
    HOLE = (SCX - SR - 0.25, X1 - 1.0, SCY - SR - 0.25, Y1 - 1.0)
    deck(X0 + 1.0, X1 - 1.0, Y0 + 1.0, Y1 - 1.0, Z2, holes=[HOLE], jspan=(RY0, RY1))
    bi = A.R["Body_Interior"]
    A.box(bi, M, (TX0, TY0, (FL + 11.6) / 2), (1.4, 1.4, 11.6 - FL), OAK)
    A.box(bi, M, ((TX0 + RX1) / 2, TY0, 12.4), (RX1 - TX0, 1.2, 1.6), OAK)
    A.box(bi, M, (TX0, (TY0 + RY1) / 2, 12.4), (1.2, RY1 - TY0, 1.6), OAK)
    A.beam(M, (TX0, TY0 + 0.6, 8.0), (TX0, TY0 + 3.2, 11.65), 0.6, 0.6, OAK2, (1, 0, 0), bi)
    A.beam(M, (TX0 + 0.6, TY0, 8.0), (TX0 + 3.2, TY0, 11.65), 0.6, 0.6, OAK2, (0, 1, 0), bi)
    spiral(SCX, SCY, SR, FL, Z3, 30, 0.75 * PI, 12, 0.7, exits=(17, 29))
    # the tower rooms: linings, the top-room floor and ceiling, railings round the stairwell
    hlinings(TOUT, TOPEN, Z2 + 0.13, ZT - 0.6, PLASTER_IN, wains=4.0)
    TR = (TX0 + INSET, X1 - INSET, TY0 + INSET, Y1 - INSET)
    deck(TX0 + 1.0, X1 - 1.0, TY0 + 1.0, Y1 - 1.0, Z3, holes=[HOLE], jspan=(TR[2], TR[3]))
    deck(TX0 + 1.0, X1 - 1.0, TY0 + 1.0, Y1 - 1.0, ZT, jspan=(TR[2], TR[3]))
    for z in (Z2, Z3):
        railing([(HOLE[0], HOLE[3] - 0.3), (HOLE[0], HOLE[2]), (SCX + 0.2, HOLE[2])], z)
    # hall: hearth and stack, a long table with benches, kitchen on the back wall, a sitting corner by the front windows
    hearth(IW(RX0, 1.2, PI / 2), 7.4, 10.5)
    hstack(-14.25, -0.3, -11.6, 2.7, FL + 10.5, 24.0)
    armchair(-9.4, 6.0, -PI / 2, FL, WINE)
    rug(-9.2, 1.2, 4.6, 8.4, NAVY)
    dtable(-4.0, 2.0, 7.0, 3.4, 0.0, FL, 3.4, True, False, WINE)
    bench_seat(-4.0, -0.7, 6.0, FL, PI, back=False)
    bench_seat(-4.0, 4.7, 6.0, FL, 0.0, back=False)
    kitchen(IW(-9.4, RY1, 0.0), 0.0, 6.4)
    jars(IW(-3.6, RY1, 0.0), 0.0, 3.2, FL + 6.6, 1.0)
    npc(-1.0, 6.6)
    npc(-11.0, -6.6)
    dtable(6.4, -5.0, 3.6, 3.6, 0.0, FL, 3.4, True, True, LINEN)
    chair(3.8, -5.0, PI / 2, FL)
    chair(9.0, -5.0, -PI / 2, FL)
    chest(-11.6, -7.2, PI, FL, 3.4, NAVY)
    A.barrel(M @ frame(1.2, 10.0, FL), 0, 0, 1.2, 3.0, 0.0)
    weapon_wall(IW(RX1 - 0.45, -1.4, -PI / 2), -2.6, 2.6, 5.6, 10.6, "sxs")
    chandelier(-4.0, 2.0, 9.6, 13.2, 2.4, 6)
    mana_lantern(M, 6.4, -5.0, 13.15, 0.9)
    for x in (-6.0, 5.0):
        sconce(IW(x, RY0, PI), 0.0, FL + 7.6)
    # level 2: a bedroom round the stairwell
    bed(0.8, 7.2, 0.0, Z2, False, hexc(CITY_TEAL[2]))
    wardrobe(IW(0.4, TR[2], PI), 0.0, 3.6, 7.4, 1.8, Z2)
    chest(9.6, 0.4, -PI / 2, Z2, 3.0)
    dtable(5.0, -0.1, 4.0, 2.0, 0.0, Z2, 3.4)
    chair(5.0, 1.9, PI, Z2)
    rug(5.4, 1.6, 6.0, 3.4, WINE, GOLD, Z2)
    npc(2.4, 2.4, Z2)
    mana_lantern(M, 1.0, 1.0, Z3 - 1.5, 0.8)
    # level 3: the lookout room with a map table, the house's old blades, the balcony door
    g, mf = dtable(0.9, 1.4, 3.6, 3.6, 0.0, Z3, 3.4, True, True)
    A.tube(A.props, mf, 0, 0, 3.4, 3.48, 1.5, 1.5, LINEN, 12)
    crystal(A.glow, mf, 0.4, 0.3, 4.0, 0.25, 0.8)
    chair(0.9, 4.0, 0.0, Z3)
    crossed_swords(IW(TR[0], 7.4, PI / 2), 0.0, Z3 + 5.4, 1.5)
    weapon_wall(IW(TR[0], 2.6, PI / 2), -1.6, 1.6, Z3 + 1.0, Z3 + 4.6, "ss")
    npc(5.6, 1.4, Z3)
    mana_lantern(M, 2.0, 2.0, ZT - 0.7, 1.0)

    # -- outside: steps, runes and a lantern at the door, planters, a trough and bench, a lamp post
    stoop(-6.0, Y0, 7.2, 2.4, (0,))
    Ff = Face(OUT[0], OUT[1])
    for s_ in (-1, 1):
        runes(Ff.f @ frame(0, -1.0, 0), Ff.lx((-6.0 + s_ * 3.5, Y0)), 12.6, 2.2)
    wall_mana(Ff.f, Ff.lx((-1.6, Y0)), 7.6)
    planter(4.8, -13.2, G(4.8, -13.2) - 0.2, 5.0, 1.8)
    planter(-14.6, -13.4, G(-14.6, -13.4) - 0.2, 3.6, 1.8)
    trough(15.0, 2.0, 5.6, 2.4, G(15.0, 2.0) - 0.2, PI / 2, A.props)
    bench_seat(15.0, -5.6, 4.6, G(15.0, -5.6) - 0.1, -PI / 2, back=True)
    lamp_post(11.0, -13.6)
    A.barrel(M @ frame(-12.0, 14.8, G(-12.0, 14.8) - 0.2), 0, 0, 1.2, 3.0, 0.0)
    A.barrel(M @ frame(-9.4, 15.0, G(-9.4, 15.0) - 0.2), 0, 0, 1.1, 2.6, 0.0)
