"""Houses #31 Twin-Gable Family House, #32 Wine Merchant's House, #33 Old Adventurer's House and #34 Bakery House for
housesa.py."""
STRAW = GOLD


def valley(x, y0, y1, z):
    """A lead valley gutter where two roofs meet."""
    A.box(A.roof, M, (x, (y0 + y1) / 2, z), (1.4, y1 - y0, 0.3), IRON)


def lie_cask(m, x, y, z, r=1.1, L=2.6, colour=None):
    """A cask lying on its side, axis along local X, resting on z."""
    f = m @ frame(x, y, z + r) @ Matrix.Rotation(PI / 2, 4, "Y")
    A.tube(A.props, f, 0, 0, -L / 2, L / 2, r * 0.86, r * 0.86, colour or OAK2, 12)
    for t in (-L / 2 + 0.25, -0.18, L / 2 - 0.55):
        A.tube(A.props, f, 0, 0, t, t + 0.3, r, r, IRON, 12)


def straw_dummy(x, y, z, yaw=0.0):
    f = F_(x, y, z, yaw)
    p = A.props
    A.box(p, f, (0, 0, 3.0), (0.5, 0.5, 6.0), LIGHTWOOD)
    A.box(p, f, (0, 0, 4.5), (3.6, 0.4, 0.4), LIGHTWOOD)
    leaf(p, f @ Vector((0, 0, 4.3)), 1.1, STRAW, 1.3)
    leaf(p, f @ Vector((0, 0, 6.3)), 0.7, STRAW)
    A.box(p, f, (0, -0.95, 4.4), (1.2, 0.2, 1.2), WINE)
    A.box(p, f, (0, 0, 0.2), (2.0, 2.0, 0.4), OAK2)


def loaves(f, x, y, z, n, spread=1.6):
    for k in range(n):
        leaf(A.props, f @ Vector((x + rng.uniform(-spread, spread), y + rng.uniform(-0.4, 0.4), z + 0.3)), rng.uniform(0.35, 0.5), rng.choice(CRUST), 0.6)


def jetty_brackets(x0, x1, y_wall, z, n):
    for k in range(n):
        x = x0 + k * (x1 - x0) / (n - 1)
        A.box(A.body, M, (x, y_wall - 0.5, z - 0.25), (0.8, 1.0, 0.5), OAK)
        A.beam(M, (x, y_wall - 0.4, z - 3.0), (x, y_wall - 0.95, z - 0.5), 0.6, 0.6, OAK2, (1, 0, 0))


# =========================================================================================================================
# #31 TWIN-GABLE FAMILY HOUSE: a broad stone ground floor, a half-timbered storey under two street gables side by side
# with a lead valley between, a shared chimney rising from the valley, a timber balcony on two oak posts over the porch
# =========================================================================================================================
def twin_gable():
    hstart("TwinGable", 31, 3131)
    MT, Z2, Z3 = 14.0, 14.6, 23.6
    X0, Y0, X1, Y1 = -21.0, -9.0, 21.0, 13.6
    OUT = rect(X0, Y0, X1, Y1)
    RX0, RY0, RX1, RY1 = X0 + INSET, Y0 + INSET, X1 - INSET, Y1 - INSET
    OPEN = [door_((0.0, Y0)), win_((-8.0, Y0)), win_((8.0, Y0)), win_((-15.0, Y0)), win_((15.0, Y0)),
            win_((X0, -3.0)), win_((X0, 9.0)), win_((X1, 9.0), 3.0), win_((-9.0, Y1)), win_((9.0, Y1)), win_((-16.0, Y1), 3.0)]
    footing(OUT)
    A.use("Stone_Walls", "Body_Frame")
    hwalls(OUT, OPEN, 1.0, MT)
    belt(OUT, MT)
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, Y0, X1, Y1), Z2, Z3 - Z2, {0: "xsxssxsx", 1: "xsxsx", 2: "xsxxxxsx", 3: "xsxsx"}, SHUT["teal"], True)
    cy, d = 2.3, 24.05
    for cx, dz in ((-11.35, -0.12), (11.35, -0.04)):
        A.roofing(M, cx, cy, Z3 + dz, 22.4, d, 9.5, TERRA, "y", 0.15, 0.4, PLASTERS[0])
        A.gable_front(M, cx, cy - d / 2, Z3 + dz, 22.4, 9.5, 0)
        gw = M @ frame(cx, cy - d / 2, Z3 + dz)
        extrude(A.body, gw, circle(0, 3.4, 1.8, 16), "y", -0.75, -0.45, OAK)
        extrude(A.glow, gw, circle(0, 3.4, 1.35, 16), "y", -0.62, -0.4, GLOW)
        extrude(A.props, gw, star(0, 3.4, 1.1, 0.45, 4), "y", -0.95, -0.7, GOLD)
    valley(0.0, cy - d / 2 - 0.4, cy + d / 2 + 0.4, Z3 - 0.2)
    sword_vane(-11.35, cy + 6.0, Z3 - 0.5 + 9.5 + 0.45, PI / 2)
    A.tube(A.roof, M, 11.35, cy + 6.0, Z3 + 9.2, Z3 + 10.6, 0.25, 0.25, IRON, 8)
    crystal(A.glow, M, 11.35, cy + 6.0, Z3 + 10.6, 0.45, 1.4)
    # balcony over the porch on two oak posts
    b = A.R["Body_Frame"]
    A.box(b, M, (0.0, Y0 - 1.95, Z2 - 0.15), (10.4, 3.3, 0.6), OAK2)
    for x in (-4.4, 4.4):
        gz = G(x, Y0 - 3.2)
        A.box(A.R["Stone_Base"], M, (x, Y0 - 3.2, (gz - 0.6 + 0.9) / 2), (1.3, 1.3, 1.5 - gz), LIMED[0], 0.1)
        A.box(b, M, (x, Y0 - 3.2, (0.9 + Z2 - 0.45) / 2), (0.8, 0.8, Z2 - 0.45 - 0.9), OAK)
        A.beam(M, (x, Y0 - 3.0, Z2 - 3.2), (x, Y0 - 0.9, Z2 - 0.5), 0.5, 0.5, OAK2, (1, 0, 0), b)
    railing([(-5.0, Y0 - 0.95), (-5.0, Y0 - 3.4), (5.0, Y0 - 3.4), (5.0, Y0 - 0.95)], Z2 + 0.15, b)
    planter(-3.0, Y0 - 2.2, Z2 + 0.15, 2.6, 1.2, True, 0.0, 1.0)
    planter(3.0, Y0 - 2.2, Z2 + 0.15, 2.6, 1.2, True, 0.0, 1.0)
    banner("Twin", M, 0.0, Y0 - 3.65, Z2 - 0.6, 3.0, 4.2, hexc(CITY_TEAL[2]))

    # -- inside: one long family room below, two bedrooms above split by a partition
    A.use("Stone_Base", "Body_Interior")
    hlinings(OUT, OPEN, FL, MT)
    planks(RX0, RX1, RY0, RY1, FL)
    threshold(0.0, Y0, 5.0)
    door_leaves(0.0, RY0, 4.6, 7.4)
    HOLE = (15.3, X1 - 1.0, -4.2, 8.6)
    deck(X0 + 1.0, X1 - 1.0, Y0 + 1.0, Y1 - 1.0, Z2, holes=[HOLE], jspan=(RY0, RY1))
    stair(17.5, -4.0, 12.6, FL, Z2, 4.0, 0.0, rail=-1)
    railing([(19.6, -4.2), (15.3, -4.2), (15.3, 8.4)], Z2)
    hearth(IW(0.0, RY1, 0.0), 7.4, 10.5)
    hstack(-1.6, 10.7, 1.6, 13.25, FL + 10.5, 35.2)
    armchair(-3.4, 6.4, -PI / 4, FL, NAVY)
    armchair(3.4, 6.4, PI / 4, FL, WINE)
    rug(0.0, 6.0, 6.0, 4.4, WINE)
    # dining table for the family, kitchen on the west wall
    dtable(-10.0, 2.4, 8.0, 3.6, 0.0, FL, 3.4, True, False, LINEN)
    for x in (-12.6, -10.0, -7.4):
        chair(x, -0.3, PI)
        chair(x, 5.1, 0.0)
    chair(-15.4, 2.4, PI / 2)
    kitchen(IW(RX0, 3.0, PI / 2), 0.0, 7.0)
    jars(IW(-15.0, RY1, 0.0), 0.0, 4.0, FL + 6.6, 1.0)
    npc(-10.0, -2.6)
    npc(-16.6, 7.6)
    # the children's corner by the front: a toy chest, a low table, a wooden sword and shield on the wall
    chest(8.6, -5.8, PI, FL, 3.2, hexc(CITY_TEAL[2]))
    dtable(10.0, 1.4, 3.2, 3.2, 0.0, FL, 2.4, True, True)
    for x in (8.0, 12.0):
        chair(x, 1.4, PI / 2 if x < 10 else -PI / 2, FL, False)
    shield(IW(11.0, RY1 - 0.3, 0.0), 0.0, -0.2, FL + 7.4, 2.2, hexc(CITY_TEAL[2]), "round")
    crossed_swords(IW(5.0, RY1 - 0.3, 0.0), 0.0, FL + 7.4, 0.9)
    bench_seat(-4.0, -6.0, 5.0, FL, PI, back=True)
    npc(4.8, 1.0)
    chandelier(-10.0, 2.4, 9.6, 13.2, 2.4, 6)
    chandelier(6.0, 2.4, 9.6, 13.2, 2.0, 6)
    for x in (-15.0, 4.6, 12.0):
        sconce(IW(x, RY0, PI), 0.0, FL + 7.6)

    # upstairs: the parents' room to the west, the children's room to the east
    bi = A.R["Body_Interior"]
    for y0, y1 in ((Y0 + 1.2, 0.6), (5.4, Y1 - 1.2)):
        A.box(bi, M, (0.0, (y0 + y1) / 2, (Z2 + Z3) / 2), (0.6, y1 - y0, Z3 - Z2), PLASTER_IN)
    A.box(bi, M, (0.0, 3.0, Z2 + 8.4), (0.7, 5.6, 1.2), OAK)
    bed(-10.0, Y1 - 1.5 - 4.0, 0.0, Z2, True, WINE, True)
    chest(-10.0, 3.1, 0.0, Z2, 3.4, None)
    wardrobe(IW(X0 + 1.15, -1.0, PI / 2), 0.0, 4.0, 8.0, 1.8, Z2)
    dtable(-15.0, -6.2, 4.4, 2.4, 0.0, Z2, 3.4)
    chair(-15.0, -4.2, 0.0, Z2, True, WINE)
    rug(-8.0, -2.0, 6.0, 5.0, NAVY, GOLD, Z2)
    npc(-6.0, -4.0, Z2)
    bed(5.0, Y1 - 1.5 - 4.0, 0.0, Z2, False, hexc(CITY_TEAL[2]))
    bed(10.6, Y1 - 1.5 - 4.0, 0.0, Z2, False, hexc(CITY_GREEN_ROOF[1]))
    chest(5.0, 3.6, 0.0, Z2, 2.8)
    chest(10.6, 3.6, 0.0, Z2, 2.8, hexc(CITY_TEAL[2]))
    rug(8.0, -3.4, 6.0, 4.0, hexc(CITY_TEAL[2]), GOLD, Z2)
    npc(8.0, -6.0, Z2)
    mana_lantern(M, -10.0, 1.0, Z3 + 2.2, 0.9)
    mana_lantern(M, 8.0, 1.0, Z3 + 2.2, 0.9)

    # -- outside: steps under the balcony, runes, lanterns, flower boxes, planters, a bench, a swing, a lamp post
    stoop(0.0, Y0, 7.0, 2.4, (0,))
    Ff = Face(OUT[0], OUT[1])
    for s_ in (-1, 1):
        runes(Ff.f @ frame(0, -1.0, 0), Ff.lx((s_ * 3.4, Y0)), 12.6, 2.2)
    wall_mana(Ff.f, Ff.lx((-11.5, Y0)), 7.6)
    wall_mana(Ff.f, Ff.lx((11.5, Y0)), 7.6)
    for x in (-15.0, -8.0, 8.0, 15.0):
        flowerbox(Ff.f, Ff.lx((x, Y0)), 3.6, 3.6)
    planter(-19.6, -12.6, G(-19.6, -12.6) - 0.2, 4.0, 1.8)
    planter(19.6, -12.6, G(19.6, -12.6) - 0.2, 4.0, 1.8)
    bench_seat(-11.0, -12.6, 5.0, G(-11.0, -12.6) - 0.1, 0.0, back=True)
    lamp_post(10.6, -13.0)
    sf = M @ frame(-22.6, 4.0, G(-22.6, 4.0) - 0.2)
    for s_ in (-1, 1):
        A.box(A.props, sf, (0, s_ * 2.6, 3.8), (0.6, 0.6, 7.6), OAK)
    A.box(A.props, sf, (0, 0, 7.8), (0.7, 6.0, 0.6), OAK2)
    for s_ in (-1, 1):
        A.box(A.props, sf, (0, s_ * 0.9, 5.3), (0.12, 0.12, 4.4), IRON)
    A.box(A.props, sf, (0, 0, 3.0), (1.2, 2.4, 0.3), LIGHTWOOD)
    A.barrel(M @ frame(22.2, 6.0, G(22.2, 6.0) - 0.2), 0, 0, 1.2, 3.0, 0.0)


# =========================================================================================================================
# #32 WINE MERCHANT'S HOUSE: a stone ground floor of three tall arches, a timber gallery along the whole upper front,
# a hipped roof, a vine trellis on the east wall, casks out front and cellar doors; a tasting room with a bar inside
# =========================================================================================================================
def wine_merchant():
    hstart("WineMerchant", 32, 3232)
    MT, Z2, Z3 = 14.0, 14.6, 23.6
    X0, Y0, X1, Y1 = -15.0, -9.4, 15.0, 13.2
    OUT = rect(X0, Y0, X1, Y1)
    RX0, RY0, RX1, RY1 = X0 + INSET, Y0 + INSET, X1 - INSET, Y1 - INSET
    OPEN = [door_((0.0, Y0), 5.0, 9.02, 1.6), ((-8.0, Y0), "win", 4.4, 3.52, 9.02, 1.6), ((8.0, Y0), "win", 4.4, 3.52, 9.02, 1.6),
            win_((X0, -4.0)), win_((X0, 8.6)), win_((X1, -3.0)), win_((X1, 8.0)), win_((-9.0, Y1)), win_((5.0, Y1), 3.0)]
    footing(OUT)
    A.use("Stone_Walls", "Body_Frame")
    hwalls(OUT, OPEN, 1.0, MT, key=WINE)
    belt(OUT, MT)
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, Y0, X1, Y1), Z2, Z3 - Z2, {0: "sxsxsxs", 1: "xsxsx", 2: "xsxsxx", 3: "xsxsx"}, SHUT["teal"], False)
    hip_roof(0.0, 1.9, Z3 - 0.4, 30.0 + 1.55 + 2.2, 22.6 + 1.55 + 2.2, 8.4, TERRA)
    RZ = Z3 - 0.4 + 8.4
    sword_vane(0.0, 1.9, RZ + 0.7, 0.0)
    # the gallery: a deck on brackets along the whole front, a rail, vines climbing its posts and along the top beam
    b = A.R["Body_Frame"]
    A.box(b, M, (0.0, Y0 - 1.55, Z2 + 0.0), (28.4, 2.5, 0.6), OAK2)
    for x in (-13.0, -6.5, 0.0, 6.5, 13.0):
        A.beam(M, (x, Y0 - 0.85, Z2 - 3.2), (x, Y0 - 2.4, Z2 - 0.35), 0.55, 0.55, OAK, (1, 0, 0), b)
    for x in (-13.6, 13.6):
        A.box(b, M, (x, Y0 - 2.4, Z2 + 4.6), (0.6, 0.6, 8.6), OAK)
    A.box(b, M, (0.0, Y0 - 2.4, Z2 + 9.15), (28.0, 0.7, 0.5), OAK)
    railing([(-14.0, Y0 - 0.95), (-14.0, Y0 - 2.5), (14.0, Y0 - 2.5), (14.0, Y0 - 0.95)], Z2 + 0.3, b)
    for x in (-13.6, 13.6):
        for k in range(6):
            leaf(A.props, M @ Vector((x + rng.uniform(-0.6, 0.6), Y0 - 2.4 + rng.uniform(-0.5, 0.5), Z2 + 1.6 + k * 1.3)), 0.55, rng.choice(GREENS), 0.8)
    for k in range(10):
        x = -12.6 + k * 2.8
        leaf(A.props, M @ Vector((x, Y0 - 2.4, Z2 + 9.6 + 0.15 * (k % 2))), 0.6, rng.choice(GREENS), 0.6)
        if k % 3 == 1:
            leaf(A.props, M @ Vector((x + 0.4, Y0 - 2.6, Z2 + 8.9)), 0.3, WINE, 1.3)
    mana_lantern(M, -7.0, Y0 - 1.6, Z2 + 8.9, 0.75)
    mana_lantern(M, 7.0, Y0 - 1.6, Z2 + 8.9, 0.75)

    # -- inside: the tasting room with the bar, cask racks and a hearth; the merchant's rooms above
    A.use("Stone_Base", "Body_Interior")
    hlinings(OUT, OPEN, FL, MT)
    planks(RX0, RX1, RY0, RY1, FL, along="y")
    threshold(0.0, Y0, 5.0)
    door_leaves(0.0, RY0, 4.6, 8.0)
    HOLE = (X0 + 1.0, 0.4, 7.7, Y1 - 1.0)
    deck(X0 + 1.0, X1 - 1.0, Y0 + 1.0, Y1 - 1.0, Z2, holes=[HOLE], jspan=(RY0, RY1))
    stair(-12.4, 9.9, 12.6, FL, Z2, 4.0, -PI / 2, rail=1)
    railing([(-12.0, 7.7), (0.2, 7.7)], Z2)
    hearth(IW(RX0, 1.4, PI / 2), 7.0, 10.5)
    hstack(-14.25, -0.1, -11.4, 2.9, FL + 10.5, 33.6)
    armchair(-9.2, -2.6, -PI / 2 - 0.4, FL, WINE)
    armchair(-9.2, 5.2, -PI / 2 + 0.4, FL, NAVY)
    rug(-10.0, 1.4, 4.4, 7.6, WINE)
    # the bar along the east, stools in front, casks on racks and bottles behind
    g, cf = counter(8.6, 2.0, 9.0, 2.6, FL, -PI / 2, 4.0, OAK2)
    for k in range(4):
        A.tube(A.props, cf, -3.0 + k * 2.0, 0.4, 4.0, 5.2, 0.22, 0.22, WINE if k % 2 else hexc(CITY_GREEN_ROOF[0]), 8)
        A.tube(A.props, cf, -3.0 + k * 2.0, 0.4, 5.2, 5.6, 0.1, 0.1, OAK, 6)
    for y in (-1.2, 1.4, 4.0):
        stool(5.6, y, FL)
    npc(10.6, 2.0)
    rf = IW(RX1, 2.0, -PI / 2)
    for k in range(3):
        for t in range(2):
            lie_cask(rf @ frame(-3.2 + k * 3.2, -1.3, FL + 0.6 + t * 2.35) @ Matrix.Rotation(PI / 2, 4, "Z"), 0, 0, 0, 1.05, 2.2,
                     OAK2 if (k + t) % 2 else LIGHTWOOD)
    A.box(A.props, rf, (0, -1.3, FL + 0.3), (9.6, 2.4, 0.6), OAK)
    A.box(A.props, rf, (0, -1.3, FL + 2.75), (9.6, 2.4, 0.2), OAK)
    jars(rf, 0.0, 9.0, FL + 6.6, 1.1, [WINE, hexc(CITY_GREEN_ROOF[0]), GOLD, WINE])
    # two great tuns on the back wall, tasting tables, the cellar hatch
    for x in (3.0, 7.6):
        tf = F_(x, RY1 - 1.9, FL, 0.0)
        A.box(A.props, tf, (0, 0, 0.4), (3.6, 3.0, 0.8), OAK)
        lie_cask(tf @ Matrix.Rotation(PI / 2, 4, "Z"), 0, 0, 0.8, 1.7, 3.0, OAK2)
        A.box(A.props, tf, (0, -1.62, 2.5), (0.5, 0.3, 0.5), GOLD)
    for x, y in ((-3.2, -4.0), (1.0, 2.8)):
        dtable(x, y, 3.4, 3.4, 0.0, FL, 3.4, True, True, LINEN)
        chair(x - 2.5, y, PI / 2)
        chair(x + 2.5, y, -PI / 2)
        chair(x, y - 2.5, PI)
        A.tube(A.props, F_(x, y), 0.4, 0.2, 3.48, 4.4, 0.2, 0.2, WINE, 8)
    hf = F_(3.6, -5.4)
    A.box(A.props, hf, (0, 0, 0.08), (4.0, 3.2, 0.12), OAK2)
    for k in range(4):
        A.box(A.props, hf, (-1.5 + k, 0, 0.18), (0.12, 3.0, 0.08), IRON)
    A.tube(A.props, hf @ Matrix.Rotation(PI / 2, 4, "X"), 1.2, 0.3, -0.06, 0.06, 0.45, 0.45, IRON, 10)
    npc(-1.0, -6.4)
    npc(0.2, 6.4)
    chandelier(-0.4, -0.8, 9.6, 13.2, 2.4, 6)
    mana_lantern(M, 9.6, 2.0, 13.15, 0.9)
    for x in (-5.0, 5.0):
        sconce(IW(x, RY0, PI), 0.0, FL + 7.6)

    # upstairs: the merchant's bedroom, his ledger desk, the apprentice's bed
    bed(8.0, Y1 - 1.15 - 4.0, 0.0, Z2, True, WINE, True)
    chest(8.0, 3.2, 0.0, Z2, 3.4, None, True)
    wardrobe(IW(X1 - 1.15, -2.0, -PI / 2), 0.0, 4.0, 8.0, 1.8, Z2)
    g, df = dtable(0.0, -6.4, 5.4, 2.6, 0.0, Z2, 3.4)
    A.box(A.props, df, (-1.0, 0.0, 3.48), (2.0, 1.4, 0.16), PAPER)
    A.box(A.props, df, (1.4, 0.2, 3.5), (1.4, 1.0, 0.2), WINE)
    A.tube(A.props, df, 1.9, -0.3, 3.4, 4.6, 0.15, 0.1, WINE, 6)
    crystal(A.glow, df, -2.2, 0.6, 3.6, 0.25, 0.8)
    chair(0.0, -4.0, 0.0, Z2, True, WINE)
    bed(-8.0, -4.2, PI / 2, Z2, False, hexc(CITY_TEAL[2]))
    chest(-12.0, 3.6, PI / 2, Z2, 2.8)
    rug(4.0, 1.0, 6.0, 5.0, WINE, GOLD, Z2)
    npc(4.0, -3.0, Z2)
    mana_lantern(M, 4.0, 2.0, Z3 + 2.6, 1.0)

    # -- outside: steps, casks by the door, a grape sign, the vine trellis on the east wall, the cellar doors
    stoop(0.0, Y0, 7.0, 2.4, (0,))
    Ff = Face(OUT[0], OUT[1])
    for s_ in (-1, 1):
        runes(Ff.f @ frame(0, -1.0, 0), Ff.lx((s_ * 3.4, Y0)), 13.0, 2.0)
    for x, y in ((-13.8, -12.0), (-11.0, -12.4)):
        A.barrel(M @ frame(x, y, G(x, y) - 0.2), 0, 0, 1.2, 3.0, 0.0)
    lie_cask(M, 13.0, -12.4, G(13.0, -12.4) - 0.2, 1.1, 2.6)
    sf = Ff.f @ frame(Ff.lx((-4.6, Y0)), -0.9, 12.0)
    A.box(A.props, sf, (0, 0.2, 0), (0.7, 0.4, 1.4), IRON)
    A.box(A.props, sf, (0, -1.6, 0.5), (0.3, 3.0, 0.3), IRON)
    A.box(A.props, sf, (0, -2.0, -1.4), (0.4, 2.6, 2.4), OAK2, 0.1)
    for k in range(7):
        leaf(A.props, sf @ Vector((rng.choice((-0.35, 0.35)), -2.0 + (k % 3 - 1) * 0.45, -1.0 - (k // 3) * 0.45)), 0.28, WINE, 1.0)
    planter(-6.6, -12.8, G(-6.6, -12.8) - 0.2, 3.6, 1.6)
    planter(6.6, -12.8, G(6.6, -12.8) - 0.2, 3.6, 1.6)
    lamp_post(10.0, -13.2)
    Fe = Face(OUT[1], OUT[2])
    for k in range(5):
        y = -6.0 + k * 4.5
        A.box(A.props, Fe.f, (Fe.lx((X1, y)), -1.4, 6.0), (0.4, 0.4, 12.0 - 0.2 * (k % 2)), OAK)
    for z in (3.0, 6.0, 9.0, 11.8):
        A.box(A.props, Fe.f, (Fe.lx((X1, 3.0)), -1.75, z), (19.0, 0.25, 0.25), LIGHTWOOD)
    for k in range(16):
        y = -6.0 + rng.uniform(0, 18.0)
        leaf(A.props, Fe.f @ Vector((Fe.lx((X1, y)), -1.9, rng.uniform(4.0, 12.6))), rng.uniform(0.6, 0.9), rng.choice(GREENS), 0.7)
        if k % 3 == 0:
            leaf(A.props, Fe.f @ Vector((Fe.lx((X1, y + 0.5)), -2.3, rng.uniform(4.0, 10.0))), 0.35, WINE, 1.3)
    cx, cy = -12.0, Y1 + 1.3
    zc = G(cx, cy) - 0.3
    A.box(A.R["Stone_Base"], M, (cx, cy, (zc + 1.0) / 2), (5.4, 2.6, 1.0 - zc), LIMED[0], 0.1)
    for s_ in (-1, 1):
        q = [(cx + s_ * 0.05, cy - 1.1, 1.2), (cx + s_ * 2.3, cy - 1.1, 1.2), (cx + s_ * 2.3, cy + 1.0, 1.9), (cx + s_ * 0.05, cy + 1.0, 1.9)]
        slab4(A.props, q if s_ > 0 else q[::-1], 0.25, OAK2)
    A.box(A.props, M, (cx, cy - 0.1, 1.7), (0.3, 2.0, 0.3), IRON)


# =========================================================================================================================
# #33 OLD ADVENTURER'S HOUSE: a low long stone lodge under one broad roof with a dormer, the skull of an old foe on the
# west gable, an open timber armoury lean-to on the east, a training dummy; a double-height hall with a loft inside
# =========================================================================================================================
def old_adventurer():
    hstart("OldAdventurer", 33, 3333)
    IN = 1.0
    MT, Z2 = 14.0, 14.6
    X0, Y0, X1, Y1 = -15.5, -10.4, 12.0, 11.6
    OUT = rect(X0, Y0, X1, Y1)
    RX0, RY0, RX1, RY1 = X0 + IN, Y0 + IN, X1 - IN, Y1 - IN
    MZ = 3.6
    OPEN = [door_((-1.75, Y0)), win_((-10.0, Y0)), win_((6.5, Y0)), win_((X0, -5.0)), win_((X0, 7.0))]
    footing(OUT)
    A.use("Stone_Walls", "Body_Frame")
    hwalls(OUT, OPEN, 1.0, MT, colours=LIMED)
    belt(OUT, MT)
    A.roofing(M, -1.75, 0.6, Z2, 27.5, 22.0, 9.5, TERRA, "x", 0.7, 0.4, LIMED[0])
    RZ = Z2 - 0.5 + 9.5
    A.dormer(M, -1.75, Y0 + 1.4, Z2 + 0.4, TERRA)
    A.gable_front(M, X0, 0.6, Z2, 22.0, 9.5, 1, -PI / 2)
    sword_vane(5.5, 0.6, RZ + 0.45, 0.0, 1.15)
    # the skull of an old foe on the west gable
    kf = M @ frame(X0, 0.6, Z2 + 5.9, -PI / 2)
    A.box(A.props, kf, (0, -0.8, 0), (2.2, 0.6, 2.6), OAK2)
    leaf(A.props, kf @ Vector((0, -1.5, 0.2)), 1.0, LINEN, 1.1)
    A.box(A.props, kf, (0, -2.2, -0.5), (1.0, 0.9, 0.8), LINEN)
    for s_ in (-1, 1):
        A.beam(kf, (s_ * 0.7, -1.6, 0.7), (s_ * 2.6, -1.9, 2.4), 0.45, 0.45, LINEN, (0, 1, 0), A.props)
        A.beam(kf, (s_ * 2.6, -1.9, 2.4), (s_ * 3.0, -2.0, 3.6), 0.3, 0.3, LINEN, (0, 1, 0), A.props)
        crystal(A.glow, kf, s_ * 0.42, -2.35, 0.25, 0.16, 0.3)
    hstack(-7.6, 9.3, -4.6, 11.25, FL + 10.5, RZ + 2.6)

    # the armoury lean-to on the east
    A.use("Stone_Base", "Body_Frame")
    LX = 16.6
    zf = ground_low([(X1, -7.4), (LX + 0.6, -7.4), (LX + 0.6, 9.2), (X1, 9.2)])
    A.box(A.R["Stone_Base"], M, ((X1 + LX + 0.4) / 2, 0.9, (zf - 0.5 + 0.9) / 2), (LX + 0.4 - X1, 16.6, 1.4 - zf), LIMED[1], 0.1)
    b = A.R["Body_Frame"]
    for y in (-7.0, 0.9, 8.8):
        A.box(b, M, (LX, y, (0.9 + 9.0) / 2), (0.7, 0.7, 8.1), OAK)
    A.box(b, M, (LX, 0.9, 9.25), (0.8, 16.6, 0.5), OAK2)
    A.box(b, M, (X1 + 0.5, 0.9, 12.0), (1.0, 16.6, 0.6), OAK2)
    for y in (-7.0, 8.8):
        A.beam(M, (LX, y, 9.5), (X1 + 0.5, y, 11.7), 0.5, 0.5, OAK2, (0, 1, 0), b)
    for k in range(4):
        A.box(b, M, ((X1 + LX) / 2, 8.85, 1.7 + k * 1.6), (LX - X1 - 0.2, 0.3, 1.4), LIGHTWOOD if k % 2 else OAK2)
    slope_roof(M @ frame(LX + 0.8, 0.9, 0, PI / 2), 17.6, LX + 0.8 - X1, 9.1, 3.0, TERRA)
    Fe = Face(OUT[1], OUT[2])
    weapon_wall(Fe.f @ frame(0, -0.2, 0), Fe.lx((X1, 6.8)) - 1.8, Fe.lx((X1, 6.8)) + 1.8, 3.6, 9.4, "sa")
    crossed_swords(Fe.f @ frame(0, -0.3, 0), Fe.lx((X1, -5.4)), 7.4, 1.2)
    armour_stand(14.4, -3.2, 0.9, -PI / 2)
    grindstone(14.6, 6.0, 0.9, PI / 2)
    A.barrel(M @ frame(15.6, 2.0, 0.9), 0, 0, 1.0, 2.8, 0.0)
    for k in range(3):
        spear(M, 15.3 + 0.35 * k, 1.8 + 0.3 * (k % 2), 2.0, 7.0)
    mana_lantern(M, 14.4, 0.9, 10.2, 0.8)

    # -- inside: a double-height hall with the hearth and a loft along the back
    A.use("Stone_Base", "Body_Interior")
    hlinings(OUT, OPEN, FL, Z2, inset=IN, tl=0.8)
    planks(RX0, RX1, RY0, RY1, FL)
    threshold(-1.75, Y0, 5.0, 0.0, IN)
    door_leaves(-1.75, RY0, 4.6, 7.4)
    deck(X0 + 0.8, X1 - 0.8, MZ, Y1 - 0.8, Z2, jspan=(MZ + 0.3, RY1))
    bi = A.R["Body_Interior"]
    A.box(bi, M, ((X0 + X1) / 2, MZ + 0.6, Z2 - 1.3), (X1 - X0 - 1.6, 1.2, 1.4), OAK)
    for x in (-8.0, 2.4):
        A.box(bi, M, (x, MZ + 0.6, (FL + Z2 - 2.0) / 2), (1.0, 1.0, Z2 - 2.0 - FL), OAK)
    stair(-12.5, -8.9, 12.4, FL, Z2, 4.0, 0.0, rail=1)
    railing([(-10.3, MZ + 0.3), (RX1 - 0.2, MZ + 0.3)], Z2)
    hearth(IW(-6.1, RY1, 0.0), 7.4, 10.5)
    rug(-6.1, 6.0, 6.4, 4.0, hexc(CITY_TIMBER[2]))
    armchair(-9.8, 6.4, -PI / 4, FL, WINE)
    armchair(-2.4, 6.4, PI / 4, FL, NAVY)
    # the map table in the hall, the kitchen under the loft, a weapon wall and his old armour
    g, mf = dtable(2.0, -4.0, 7.0, 3.8, 0.0, FL, 3.4, True, False)
    A.box(A.props, mf, (0, 0, 3.46), (5.6, 3.0, 0.12), LINEN)
    for k in range(3):
        A.box(A.props, mf, (-2.0 + k * 1.8, 0.3 * (k - 1), 3.58), (0.3, 0.3, 0.12), (WINE, NAVY, GOLD)[k])
    crystal(A.glow, mf, 2.4, -0.6, 3.5, 0.3, 1.0)
    for x in (0.0, 4.0):
        chair(x, -6.6, PI)
        chair(x, -1.4, 0.0)
    kitchen(IW(5.2, RY1, 0.0), 0.0, 7.0)
    weapon_wall(IW(RX1 - 0.45, -5.0, -PI / 2), -3.4, 3.4, 5.6, 11.6, "sxas")
    armour_stand(-7.0, -7.8, FL, PI)
    shield(IW(RX0, -4.6, PI / 2) @ frame(0, -0.4, 0), 0.0, 0.0, 10.6, 2.6, NAVY, "heater")
    npc(2.0, -8.0)
    npc(-6.0, -2.4)
    mana_lantern(M, 2.0, -4.0, 18.6, 1.1)
    chandelier(-6.1, -3.0, 11.0, 18.0, 2.4, 6)
    for x in (-6.0, 5.6):
        sconce(IW(x, RY0, PI), 0.0, FL + 7.6)
    # the loft: his bed, a trunk, a wardrobe, a shelf of keepsakes
    bed(7.2, 7.1, -PI / 2, Z2, True, hexc(CITY_TIMBER[2]))
    chest(2.6, 7.1, -PI / 2, Z2, 3.2, NAVY, True)
    wardrobe(IW(-1.2, RY1, 0.0), 0.0, 4.0, 7.0, 1.8, Z2)
    bookcase(IW(-11.0, RY1 - 0.3, 0.0), 0.0, 5.0, Z2, 6.0, 1.3, 3)
    npc(-3.0, 6.0, Z2)
    mana_lantern(M, 0.0, 7.4, Z2 + 6.4, 0.9)

    # -- outside: side steps, a training dummy, a bench, planters, a lamp post, a woodpile
    stoop(-1.75, Y0, 7.0, 1.9, (-1, 1))
    Ff = Face(OUT[0], OUT[1])
    wall_mana(Ff.f, Ff.lx((2.6, Y0)), 7.6, 1.6)
    straw_dummy(-17.6, -5.0, G(-17.6, -5.0) - 0.2, PI / 2)
    bench_seat(-17.6, 5.0, 4.4, G(-17.6, 5.0) - 0.1, -PI / 2, back=True)
    planter(-13.6, -11.9, G(-13.6, -11.9) - 0.2, 3.6, 1.2)
    lamp_post(8.6, -11.8)


# =========================================================================================================================
# #34 BAKERY HOUSE: a shopfront of one great arched window under a striped awning, a jettied timber storey, a domed
# bread oven built against the east wall with its own tall chimney, a louvred vent on the ridge
# =========================================================================================================================
def bakery():
    hstart("Bakery", 34, 3434)
    MT, Z2, Z3 = 14.0, 14.6, 23.6
    X0, Y0, X1, Y1 = -14.0, -8.6, 13.0, 14.0
    UY0 = Y0 - 1.0
    OUT = rect(X0, Y0, X1, Y1)
    RX0, RY0, RX1, RY1 = X0 + INSET, Y0 + INSET, X1 - INSET, Y1 - INSET
    OPEN = [((-7.0, Y0), "win", 6.0, 3.52, 7.52, 1.8), door_((3.4, Y0)), win_((X0, 7.5), 3.6, 4.52, 9.02, 1.5), win_((X0, -1.6)),
            win_((-6.0, Y1)), win_((6.0, Y1), 3.0)]
    footing(OUT)
    A.use("Stone_Walls", "Body_Frame")
    hwalls(OUT, OPEN, 1.0, MT)
    belt(OUT, MT)
    jetty_brackets(-12.4, 11.4, Y0, MT, 7)
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, UY0, X1, Y1), Z2, Z3 - Z2, {0: "xsxsx", 1: "xsxsx", 2: "xsxsx", 3: "xsxsx"}, SHUT["teal"], True)
    cy, d = (UY0 + Y1) / 2, Y1 - UY0 + 1.45
    A.roofing(M, -0.5, cy, Z3, 28.45, d, 10.0, TERRA, "x", 0.6, 0.4, PLASTERS[0])
    RZ = Z3 - 0.5 + 10.0
    for s_ in (-1, 1):
        A.gable_front(M, -0.5 + s_ * 28.45 / 2, cy, Z3, d, 10.0, 0, s_ * PI / 2)
        gw = M @ frame(-0.5 + s_ * 28.45 / 2, cy, Z3, s_ * PI / 2)
        extrude(A.body, gw, circle(0, 3.6, 1.8, 16), "y", -0.75, -0.45, OAK)
        extrude(A.glow, gw, circle(0, 3.6, 1.35, 16), "y", -0.62, -0.4, GLOW)
    # the louvred vent on the ridge, with the sword vane
    vx = -4.0
    A.box(A.roof, M, (vx, cy, RZ + 1.2), (3.2, 2.6, 2.0), OAK2)
    for k in range(3):
        A.box(A.roof, M, (vx, cy - 1.36, RZ + 0.6 + k * 0.6), (2.6, 0.2, 0.3), OAK)
        A.box(A.roof, M, (vx, cy + 1.36, RZ + 0.6 + k * 0.6), (2.6, 0.2, 0.3), OAK)
    hip_roof(vx, cy, RZ + 2.2, 4.2, 3.6, 1.6, TERRA)
    sword_vane(8.0, cy, RZ + 0.45, 0.0, 0.85)

    # the bread oven against the east wall: a stone base, a brick dome, a tall chimney
    A.use("Stone_Base", "Body_Frame")
    OX, OY = 16.2, 4.4
    A.box(A.R["Stone_Base"], M, (16.0, 5.6, 2.3), (6.0, 9.6, 4.6), LIMED[0], 0.12)
    A.box(A.R["Stone_Base"], M, (16.0, 5.6, 4.8), (6.6, 10.2, 0.4), TRIM[1], 0.1)
    dome(OX, OY, 5.0, 2.6, [hexc(CITY_TERRA[3]), hexc(CITY_TERRA[4])])
    of = M @ frame(OX, OY, 0, PI / 2)
    A.box(A.R["Stone_Base"], of, (0, -2.6, 3.0), (2.6, 0.6, 2.2), TRIM[0], 0.08)
    A.box(A.glow, of, (0, -2.92, 2.6), (1.6, 0.1, 1.2), FIRE)
    hstack(15.0, 7.8, 17.6, 10.3, 5.0, 34.0)
    logs(M @ frame(16.4, -0.6, -0.1), 0, 0, 7, 3.0, 0.4)

    # -- inside: the shop at the front, the bakehouse behind, the family upstairs
    A.use("Stone_Base", "Body_Interior")
    hlinings(OUT, OPEN, FL, MT)
    planks(RX0, RX1, RY0, RY1, FL)
    threshold(3.4, Y0, 5.0)
    door_leaves(3.4, RY0, 4.6, 7.4)
    HOLE = (X0 + 1.0, -8.5, -0.2, Y1 - 1.0)
    deck(X0 + 1.0, X1 - 1.0, Y0 + 1.0, Y1 - 1.0, Z2, holes=[HOLE], jspan=(RY0, RY1))
    stair(-10.6, 0.0, 12.6, FL, Z2, 4.0, 0.0, rail=1)
    railing([(-8.5, Y1 - 1.3), (-8.5, -0.2)], Z2)
    # the shop: a counter with loaves, bread shelves on the west wall, a stand of loaves in the window
    g, cf = counter(-5.6, -2.8, 9.0, 2.6, FL, 0.0, 4.0, OAK2)
    loaves(cf, -2.4, 0.0, 4.0, 5, 1.4)
    loaves(cf, 2.2, 0.0, 4.0, 4, 1.2)
    A.box(A.props, cf, (0.4, 0.2, 4.3), (1.8, 1.4, 0.6), LIGHTWOOD)
    npc(-5.6, -0.6)
    npc(1.0, -5.6)
    jars(IW(RX0, -5.3, PI / 2), 0.0, 3.2, FL + 6.6, 1.2, list(CRUST))
    sf = IW(-7.0, RY0 + 1.6, PI)
    A.box(A.props, sf, (0, 0.6, 1.6), (5.6, 1.6, 0.4), OAK)
    loaves(sf, 0.0, 0.6, 1.8, 6, 2.2)
    # the bakehouse: the oven mouth in the east wall, a long kneading table, flour sacks, the kitchen, a table
    hearth(IW(RX1, OY, -PI / 2), 6.0, 8.0, FL, 2.2, False, FIRE)
    g, kf = dtable(4.0, 5.0, 7.0, 3.2, 0.0, FL, 3.6)
    A.box(A.props, kf, (-1.4, 0, 3.66), (3.0, 2.2, 0.12), LINEN)
    loaves(kf, 1.8, 0.0, 3.6, 4, 1.0)
    A.tube(A.props, kf @ Matrix.Rotation(PI / 2, 4, "Y"), -4.0, 0.2, -1.4, 1.4, 0.2, 0.2, LIGHTWOOD, 8)
    for x, y in ((8.6, 10.6), (10.4, 10.0), (9.4, 8.4)):
        sack(M, x, y, FL, 1.0, LINEN)
    kitchen(IW(-4.4, RY1, 0.0), 0.0, 6.6)
    dtable(-3.6, 6.2, 3.4, 3.4, 0.0, FL, 3.4, True, True, hexc(CITY_TEAL[2]))
    chair(-6.1, 6.2, PI / 2)
    chair(-1.1, 6.2, -PI / 2)
    npc(1.0, 9.0)
    chandelier(4.0, 5.0, 9.6, 13.2, 2.2, 6)
    mana_lantern(M, -5.6, -2.8, 13.15, 0.9)
    for x in (-10.0, 9.0):
        sconce(IW(x, RY0, PI), 0.0, FL + 7.6)
    # upstairs: the baker's bed, the children's bed, a wardrobe and a chest
    bed(6.0, Y1 - 1.15 - 4.0, 0.0, Z2, True, hexc(CITY_TEAL[2]), True)
    bed(-2.0, Y1 - 1.15 - 4.0, 0.0, Z2, False, WINE)
    chest(6.0, 3.6, 0.0, Z2, 3.4)
    wardrobe(IW(X1 - 1.15, -2.0, -PI / 2), 0.0, 4.0, 8.0, 1.8, Z2)
    dtable(-2.0, -7.6, 4.4, 2.4, 0.0, Z2, 3.4)
    chair(-2.0, -5.6, 0.0, Z2, True, WINE)
    rug(2.0, 1.0, 6.0, 5.0, WINE, GOLD, Z2)
    npc(2.0, -3.0, Z2)
    mana_lantern(M, 2.0, 2.0, Z3 + 2.6, 1.0)

    # -- outside: the striped awning over the shop window, a bread stall, a wheat sign, sacks, a bench, a lamp post
    Ff = Face(OUT[0], OUT[1])
    x0, x1, zw, zo, dep = -12.6, -1.4, 12.6, 10.4, 3.2
    n = 7
    for k in range(n):
        a, c = x0 + k * (x1 - x0) / n, x0 + (k + 1) * (x1 - x0) / n
        colour = hexc(CITY_TEAL[2]) if k % 2 == 0 else LINEN
        slab4(A.props, [(a, Y0 - 0.4, zw), (c, Y0 - 0.4, zw), (c, Y0 - dep, zo), (a, Y0 - dep, zo)], 0.16, colour)
        A.box(A.props, M, ((a + c) / 2, Y0 - dep - 0.1, zo - 0.4), (c - a - 0.02, 0.12, 0.8), colour)
    for x in (x0 + 0.4, x1 - 0.4):
        A.beam(M, (x, Y0 - 0.4, zw - 2.4), (x, Y0 - dep + 0.3, zo - 0.2), 0.25, 0.25, IRON, (1, 0, 0), A.props)
    g, bf = dtable(-7.0, Y0 - 2.4, 6.0, 1.8, 0.0, -0.2, 3.2, False)
    loaves(bf, 0.0, 0.0, 3.2, 7, 2.4)
    hf = M @ frame(8.4, Y0 - 0.9, 11.2)
    A.box(A.props, hf, (0, 0.2, 0), (0.7, 0.5, 1.4), IRON)
    A.box(A.props, hf, (0, -1.6, 0.5), (0.3, 3.0, 0.3), IRON)
    A.box(A.props, hf, (0, -2.2, -1.5), (0.4, 2.8, 2.6), OAK2, 0.1)
    A.box(A.props, hf, (0.3, -2.2, -1.9), (0.3, 0.6, 1.6), GOLD)
    for k in range(5):
        leaf(A.props, hf @ Vector((0.32, -2.2 + (k - 2) * 0.4, -0.85 + 0.12 * (k % 2))), 0.32, GOLD, 1.5)
    stoop(3.4, Y0, 7.0, 2.4, (0,))
    for s_ in (-1, 1):
        runes(Ff.f @ frame(0, -1.0, 0), Ff.lx((3.4 + s_ * 3.4, Y0)), 12.6, 2.2)
    wall_mana(Ff.f, Ff.lx((9.6, Y0)), 7.0)
    for x, y in ((10.4, -11.6), (11.8, -12.4)):
        sack(M, x, y, -0.2, 1.0, LINEN)
    A.crate(M @ frame(12.6, -10.4, -0.1), 0, 0, 2.2, 0.2)
    bench_seat(-17.0, 2.0, 5.0, -0.1, -PI / 2, back=True)
    planter(-17.0, -6.0, -0.2, 3.6, 1.6, True, PI / 2)
    lamp_post(-13.0, -13.4)
