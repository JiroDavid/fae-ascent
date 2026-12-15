"""The six houses for housesb.py. Each builds in its plot's local frame (front door towards local -Y)."""


# =========================================================================================================================
# #35 CARPENTER'S HOUSE: coursed stone ground storey, a jettied half-timbered upper storey with two dormers, a great
# outside chimney on the west gable, an open workshop lean-to on the east with saw horses, timber stacks and logs
# =========================================================================================================================
def carpenter():
    zb = house("Carpenter", 35, 3535)
    fl, MT = 1.5, 14.5
    Z2, H2 = MT + 0.8, 9.6
    Z3 = Z2 + H2
    OUT = rect(-18, -11, 9, 12)
    OUT2 = rect(-18, -12.2, 9, 12)
    OPEN = [((-4, -11), "door", 5.0, fl, fl + 8.0, 1.8),
            ((-12.5, -11), "win", 3.6, fl + 3.2, fl + 7.4, 1.6), ((4.5, -11), "win", 3.6, fl + 3.2, fl + 7.4, 1.6),
            ((-18, -7.5), "win", 3.4, fl + 3.2, fl + 7.4, 1.6), ((-18, 8.5), "win", 3.4, fl + 3.2, fl + 7.4, 1.6),
            ((9, 0), "door", 5.0, fl, fl + 8.0, 1.8), ((9, 8.6), "win", 3.0, fl + 4.0, fl + 7.6, 1.5),
            ((-14.5, 12), "win", 3.4, fl + 3.2, fl + 7.4, 1.6)]
    base(OUT, zb, fl, floor="planks")
    stone_walls(OUT, OPEN, fl - 0.36, MT)
    cornice(OUT, MT)
    lining(OUT, OPEN, fl, MT - 0.3)
    threshold(-4, -11, 5.0, fl)
    door_open(-4, -10.15, 4.8, 7.8, fl)

    # -- the jettied timber storey, its deck and the roof with two dormers
    deck(-17.6, -12.2, 8.6, 11.6, Z2, [(-11.6, 6.0, 8.6, 11.6)])
    timber_storey(OUT2, Z2, H2, {0: "bwxwb", 1: "bwwb", 2: "bwbwb", 3: "wbbw"}, None, (0,))
    for x in (-15.5, -9.5, 1.5, 7.0):
        A.beam(M, (x, -12.0, MT - 1.8), (x, -12.9, Z2 - 0.6), 0.7, 0.7, OAK, (1, 0, 0))
        A.box(A.body, M, (x, -12.4, MT - 2.0), (0.9, 0.8, 0.9), OAK2)
    A.box(A.body, M, (-4.5, -12.65, Z2 - 0.35), (28.4, 0.7, 0.7), OAK)
    A.roofing(M, -4.5, -0.1, Z3, 27, 24.2, 9.4, TERRA, "x", 1.6, 1.2, PLASTERS[1])
    for x in (-9.0, 4.5):
        A.dormer(M, x, -10.0, Z3 + 0.4, TERRA)
    rz = Z3 - 0.5 + 9.4
    sword_vane(-4.5, -0.1, rz + 0.5, 0.4)
    for x in (9.0,):
        gf = wf(x, -0.1, Z3, PI / 2)
        A.beam(gf, (-5.0, -0.45, 0.6), (0, -0.45, 5.2), 0.6, 0.4, OAK2, (0, -1, 0))
        A.beam(gf, (5.0, -0.5, 0.6), (0, -0.5, 5.2), 0.6, 0.4, OAK2, (0, -1, 0))
        extrude(A.body, gf, circle(0, 2.4, 1.2, 12), "y", -0.75, -0.4, OAK)
        extrude(A.glow, gf, circle(0, 2.4, 0.8, 12), "y", -0.85, -0.6, GLOW)

    # -- the great outside chimney on the west gable
    rect_stack(-22.0, -2.0, -19.45, 3.0, zb + 0.4, rz + 1.6)
    A.use("Stone_Chimney")
    extrude(A.stonework, M, offset(rect(-22.0, -2.0, -19.45, 3.0), 0.9), "z", zb, 3.0, LIMED[0])
    for z in (MT - 0.6, Z3 - 0.8):
        extrude(A.stonework, M, offset(rect(-22.0, -2.0, -19.45, 3.0), 0.55), "z", z, z + 0.6, TRIM[1])

    # -- ground floor: hearth and fireside, dining table, kitchen run, the carpenter's drawing desk, a stair along the back
    hf = wf(-17.15, 0.0, fl, PI / 2)
    hearth(hf, 0.5, 0.0, 7.4, 7.2, MT - 0.3 - fl)
    rug(-11.0, 0.5, 6.5, 9.0, WINE)
    for y in (-4.0, 5.0):
        armchair(-10.2, y, fl, -PI / 2, NAVY if y > 0 else WINE)
    g, f = table(-10.6, 0.5, fl, 2.0, 3.0, 0.0, 2.2, None, None)
    mana_lantern(f, 0, 0, 2.2, 0.45, stand=True)
    npc(-7.6, 0.5, fl)
    table(-0.5, -2.2, fl, 8.0, 3.6, 0.0, 3.2, LINEN)
    for x in (-3.0, 2.0):
        chair(x, -4.9, fl, PI)
        chair(x, 0.5, fl, 0.0)
    chair(-5.6, -2.2, fl, -PI / 2)
    for k in range(4):
        A.tube(A.props, M, -3.2 + k * 1.8, -2.2 + 0.4 * (k % 2), fl + 3.2, fl + 3.4, 0.6, 0.6, TRIM[k % 2], 10)
    A.tube(A.props, M, -0.5, -2.2, fl + 3.2, fl + 4.2, 0.5, 0.35, TEAL[2], 8)
    chandelier(-0.5, -2.2, 10.0, Z2 - 0.9, 2.4, 8)
    kf = wf(8.15, 0, fl, -PI / 2)
    kitchen(kf, 3.6, 10.2, fl)
    npc(4.2, -6.8, fl)
    barrel(6.6, -2.8, fl, 1.1, 2.8)
    desk(-12.5, -8.6, fl, 0.0, 5.4, 2.4)
    chair(-12.5, -6.2, fl, 0.0)
    shelf_rack(wf(0, -10.15, fl, PI), 8.0, 2.6, 2.4, 4, 1.3, 2.0, ("book", "box", "jar"))
    end = stair(7.3, 8.45, fl, Z2, 4.4, "-x", 12, 1.55, 1)
    rail_run((-11.6, 6.0), (8.2, 6.0), Z2)
    chest(-14.6, 9.0, fl, PI)
    barrel(-15.6, 4.9, fl, 1.0, 2.6)

    # -- upper floor: two beds, a wardrobe, a chest, a reading chair and a rug
    A.use("Stone_Chimney")
    A.box(A.stonework, M, (-16.25, 0.5, (Z2 + Z3 + 3.0) / 2), (1.9, 5.0, Z3 + 3.0 - Z2), LIME[1], 0.1)
    bed(-12.2, -6.4, Z2, PI / 2, cover=NAVY)
    bed(-1.0, -6.4, Z2, PI, cover=TEAL[2])
    chest(-6.0, -6.4, Z2, -PI / 2)
    wardrobe(4.6, -9.9, Z2, PI)
    armchair(4.0, 1.0, Z2, -PI / 2, WINE)
    rug(-6.5, 0.5, 9.0, 6.0, NAVY, z=Z2)
    trusses((-12.6, -1.8), -11.05, 10.85, Z3 - 1.0, -0.1, Z3 - 0.5 + 9.4 - 0.7)
    for x in (-12.6, -1.8):
        mana_lantern(M, x, -3.0, Z3 - 1.0, 0.6, hang=True)
    npc(-4.0, 1.4, Z2)
    crossed_swords(wf(-16.85, 0.5, Z2, PI / 2), 0, -1.65, 6.6, 3.4, WINE)
    shelf_rack(wf(7.85, 0, Z2, -PI / 2), -3.5, 4.4, 2.6, 2, 1.2, 2.0)

    # -- the workshop lean-to on the east: paved floor, posts, a mono-pitch roof from the cornice
    pad(10.1, -11.8, 22.8, 12.4, zb, 0.35)
    A.use("Stone_Walls", "Body_Frame")
    EX, ZE, RISE, run = 22.9, 9.0, 3.6, 12.7
    slope_roof(wf(EX, 0.3, 0, PI / 2), 24.6, run, ZE, RISE, TERRA)

    def zr(x):
        return ZE + RISE * (EX - x) / run - 0.55

    for y in (-10.6, -3.5, 3.6, 10.8):
        top = zr(21.7) - 0.9
        A.box(A.body, M, (21.7, y, (0.35 + top) / 2), (1.0, 1.0, top - 0.35), OAK)
        A.box(A.stonework, M, (21.7, y, 0.65), (1.6, 1.6, 0.6), LIMED[0], 0.1)
        for s in (-1, 1):
            A.beam(M, (21.7, y + s * 0.3, top - 2.4), (21.7, y + s * 2.3, top - 0.05), 0.5, 0.5, OAK2, (1, 0, 0))
    A.box(A.body, M, (21.7, 0.1, zr(21.7) - 0.5), (1.1, 22.8, 0.9), OAK)
    for k in range(9):
        y = -10.6 + k * 2.675
        A.beam(M, (10.6, y, zr(10.6) - 0.42), (22.6, y, zr(22.6) - 0.42), 0.5, 0.5, OAK2, (0, -1, 0))
    A.box(A.body, M, (16.3, 12.15, 1.6), (11.8, 0.8, 2.5), LIME[2])
    for k in range(7):
        A.box(A.body, M, (10.9 + k * 1.8, 12.15, 4.2), (0.35, 0.3, 2.8), OAK)
    A.box(A.body, M, (16.3, 11.9, 5.5), (11.8, 0.3, 0.4), OAK2)
    # saw horses with a plank and a saw, a workbench, a timber rack, a log pile, a chopping block, a mana lamp on a post
    for x in (13.4, 18.4):
        sf = wf(x, -5.2, 0.35, 0.0)
        for s in (-1, 1):
            A.beam(sf, (s * 0.9, -1.0, 0.0), (0, 0, 2.6), 0.32, 0.32, OAK, (1, 0, 0), A.props)
            A.beam(sf, (s * 0.9, 1.0, 0.0), (0, 0, 2.6), 0.32, 0.32, OAK, (1, 0, 0), A.props)
        A.box(A.props, sf, (0, 0, 2.75), (2.4, 0.5, 0.35), OAK2)
    A.box(A.props, M, (15.9, -5.2, 3.15), (8.4, 1.6, 0.4), LIGHTWOOD)
    A.box(A.props, M, (16.6, -5.6, 3.8), (2.6, 0.1, 0.9), STEEL[1])
    A.box(A.props, M, (14.9, -5.6, 3.9), (0.9, 0.3, 0.8), LIGHTWOOD)
    for k in range(9):
        A.box(A.props, M, (13 + rng.uniform(0, 6), -6.5 + rng.uniform(0, 2.6), 0.4), (rng.uniform(0.3, 0.7), rng.uniform(0.3, 0.7), 0.06), ROPE)
    workbench(16.2, 10.0, 8.6, 2.8, 0.35, 0.0, g=A.piece("Counter"))
    npc(16.2, 7.4, 0.35)
    for k in range(6):
        A.box(A.props, M, (12.8 + k * 1.4, 11.55, 6.6), (0.2, 0.4, 2.4), LEATHER[k % 3])
        A.box(A.props, M, (12.8 + k * 1.4, 11.45, 7.9), (0.9 if k % 2 else 0.4, 0.3, 0.5), STEEL[k % 3] if k % 2 else IRON)
    rf = wf(19.6, 3.0, 0.35, 0.0)
    for y in (-2.6, 0.0, 2.6):
        A.box(A.props, rf, (0, y, 2.6), (2.2, 0.45, 5.2), OAK)
        for z in (1.2, 3.0, 4.8):
            A.box(A.props, rf, (0, y, z), (2.8, 0.55, 0.3), OAK2)
    for z in (1.2, 3.0, 4.8):
        for k in range(3):
            A.box(A.props, rf, (-0.8 + k * 0.8, 0, z + 0.4 + 0.02 * k), (0.7, 7.6 - k * 0.5, 0.5), (LIGHTWOOD, TIMBER, OAK2)[(k + int(z)) % 3])
    logs(wf(18.2, -9.0, 0.35, PI / 2), 0, 0, 9, 3.8, 0.6)
    cb = wf(12.4, 3.2, 0.35)
    A.tube(A.props, cb, 0, 0, 0, 2.2, 1.2, 1.1, LIGHTWOOD, 10)
    axe(cb @ Matrix.Rotation(0.5, 4, "Y"), 0.6, 0, 4.0, 3.0)
    A.box(A.props, M, (21.7, -3.5, 7.0), (0.3, 1.6, 0.3), IRON)
    mana_lantern(M, 21.7, -4.6, 7.0, 0.7, hang=True)
    # the step from the side door down to the workshop floor
    A.use("Stone_Base")
    A.box(A.stonework, M, (10.85, 0.0, (fl + zb) / 2), (1.6, 6.4, fl - zb), TRIM[1], 0.08)
    A.box(A.stonework, M, (12.35, 0.0, (0.92 + zb) / 2), (1.4, 6.0, 0.92 - zb), LIMED[0], 0.08)

    # -- the front: steps, flower boxes, lanterns, the rune plaque on the jetty, the hanging sign, a bench and a timber cart
    stoop(-4, -12.2, 7.0, fl, zb, 1.6, 2, 1.4)
    Ff = Face(OUT[0], OUT[1])
    rune_plaque(wf(-4, -11.6, 0), 0, Z2 - 0.35, 4.4, 1.0)
    for x in (-8.6, 0.6):
        wall_lantern(Ff.f, Ff.lx((x, -11)), 7.2, 3.4)
    for x in (-12.5, 4.5):
        flower_box(Ff.f, Ff.lx((x, -11)), fl + 1.9, 4.4, -2.0)
    board_sign(M, 8.0, -12.4, 12.6, "saw")
    bench_seat(-13.0, -14.6, 5.4, 0.0, 0.0, back=False)
    planter_glow(-20.5, -14.2, 0.0, 3.2, 1.8)
    cf = wf(15.0, -14.6, 0, 0.2)
    A.box(A.props, cf, (0, 0, 2.4), (6.0, 3.0, 0.35), OAK2)
    for s in (-1, 1):
        A.box(A.props, cf, (0, s * 1.45, 3.0), (6.0, 0.3, 1.0), LIGHTWOOD)
        w = cf @ frame(0.6, s * 1.75, 1.6) @ Matrix.Rotation(PI / 2, 4, "X")
        A.tube(A.props, w, 0, 0, -0.25, 0.25, 1.6, 1.6, OAK2, 12)
        A.tube(A.props, w, 0, 0, -0.35, 0.35, 0.4, 0.4, IRON, 8)
    A.beam(cf, (-3.0, -0.6, 2.3), (-5.6, -0.6, 1.0), 0.3, 0.3, OAK)
    A.beam(cf, (-3.0, 0.6, 2.3), (-5.6, 0.6, 1.0), 0.3, 0.3, OAK)
    for k in range(5):
        A.box(A.props, cf, (rng.uniform(-0.6, 0.6), -0.9 + k * 0.45, 2.85 + 0.35 * (k % 2)), (7.4, 0.4, 0.35), (LIGHTWOOD, TIMBER)[k % 2])
    barrel(-21.0, -9.6, 0.0)
    barrel(-21.2, 7.6, 0.0, 1.2, 3.0)
    crate(-21.2, 10.6, 0.0, 2.4)


# =========================================================================================================================
# #36 GARDEN VILLA: an all-limestone villa with grand arched windows, a three-arched loggia carrying a balustraded balcony,
# a low wide-eaved roof, and on the east a garden terrace: a stone-columned pergola with a long table, a fountain with a
# mana crystal, glowing planters, and a round belvedere tower with a teal cone
# =========================================================================================================================
def villa():
    zb = house("Villa", 36, 3636)
    fl, MT = 1.5, 14.0
    Z2, Z3 = MT + 0.8, 24.6
    LY = -13.0
    OUT = rect(-20, -6.2, 8, 16.3)
    OPEN = [((-6, -6.2), "door", 5.4, fl, fl + 8.0, 1.8),
            ((-11.5, -6.2), "arch", 3.8, fl + 2.6, fl + 8.0, 1.6), ((3.3, -6.2), "arch", 3.8, fl + 2.6, fl + 8.0, 1.6),
            ((8, 5.0), "door", 5.0, fl, fl + 8.0, 1.8), ((8, 11.0), "win", 3.4, fl + 3.2, fl + 7.6, 1.6)]
    OPEN2 = [((-6, -6.2), "door", 4.6, Z2, Z2 + 7.4, 1.6),
             ((-14.5, -6.2), "arch", 3.8, Z2 + 2.2, Z2 + 6.6, 1.6), ((2.5, -6.2), "arch", 3.8, Z2 + 2.2, Z2 + 6.6, 1.6),
             ((-20, 3.0), "arch", 3.6, Z2 + 2.4, Z2 + 6.4, 1.6), ((-20, 10.0), "arch", 3.6, Z2 + 2.4, Z2 + 6.4, 1.6),
             ((8, -1.5), "arch", 3.6, Z2 + 2.4, Z2 + 6.4, 1.6), ((8, 8.5), "arch", 3.6, Z2 + 2.4, Z2 + 6.4, 1.6)]
    base(rect(-20, LY, 8, 16.3), zb, fl, 1.5, 1.2, floor="flags")
    stone_walls(OUT, OPEN, fl - 0.36, MT, big=4.4, courses=(2.0, 2.25, 2.5))
    cornice(OUT, MT)
    stone_walls(OUT, OPEN2, MT + 0.6, Z3, big=4.6, courses=(2.25, 2.5, 2.75))
    cornice(OUT, Z3)
    lining(OUT, OPEN, fl, MT - 0.3)
    lining(OUT, OPEN2, Z2, Z3 - 0.2, wains=False)
    door_open(-6, -5.35, 5.2, 7.8, fl)
    door_open(-6, -5.35, 4.4, 7.2, Z2)

    # -- the loggia: three arches in front, one at each side, a beamed ceiling and the balcony over it
    ARC = [(-20, -6.2), (-20, LY), (8, LY), (8, -6.2)]
    AOP = [((x, LY), "open", 6.4, fl, fl + 6.8, 1.8) for x in (-15.33, -6.0, 3.33)] + \
          [((-20, -9.6), "open", 4.0, fl, fl + 6.0, 1.2), ((8, -9.6), "open", 4.0, fl, fl + 6.0, 1.2)]
    stone_walls(ARC, AOP, fl - 0.36, MT, big=4.4, courses=(2.0, 2.25, 2.5), closed=False)
    A.use("Stone_Base", "Body_Frame")
    A.box(A.stonework, M, (-6.0, -10.5, (13.8 + Z2) / 2), (31.0, 8.0, Z2 - 13.8), TRIM[1], 0.06)
    for x in (-15.33, -10.67, -6.0, -1.33, 3.33):
        A.box(A.body, M, (x, (LY - 6.2) / 2 - 0.3, 13.45), (0.8, -6.2 - LY + 1.0, 0.9), OAK)
    for k in range(4):
        A.box(A.body, M, (-6.0, LY + 0.9 + k * 1.75, 13.25), (27.0, 0.5, 0.5), OAK2)
    for x in (-13.0, 1.0):
        mana_lantern(M, x, (LY - 6.2) / 2, 13.0, 0.6, hang=True)
    g = A.R["Body_Frame"]
    for j, (a, b) in enumerate((((-21.2, LY - 1.1), (9.2, LY - 1.1)), ((-21.2, LY - 1.1), (-21.2, -8.0)), ((9.2, LY - 1.1), (9.2, -8.0)))):
        L = math.dist(a, b)
        f = wf((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, Z2 + 0.04 * j, math.atan2(b[1] - a[1], b[0] - a[0]))
        A.box(g, f, (0, 0, 0.3), (L + 0.8, 0.9, 0.6), TRIM[0])
        A.box(g, f, (0, 0, 3.3), (L + 1.0, 1.1, 0.5), TRIM[1], 0.06)
        n = int(L / 0.95)
        for k in range(1 if j else 0, n + 1):
            A.tube(g, f, -L / 2 + k * L / n, 0, 0.6, 3.05, 0.32, 0.26, TRIM[k % 2], 8)
        for s in (-1, 1):
            A.box(g, f, (s * L / 2, 0, 1.8), (0.9 + 0.08 * j, 0.9 + 0.08 * j, 3.6), LIME[1], 0.06)
    for x in (-21.2, 9.2):
        A.tube(A.props, M, x, LY - 1.1, Z2 + 3.55, Z2 + 4.2, 0.45, 0.3, TERRA[1], 8)
        A.props.blob(W(x, LY - 1.1, Z2 + 4.6), 0.7, LEAF[1], 0.9)
    A.use("Stone_Walls")
    rune_plaque(wf(-6.0, LY, 0), 0, MT + 0.35, 5.0, 0.7)

    # -- upper floor deck, the roof with deep eaves, the chimney
    deck(-19.6, -5.8, 7.6, 15.9, Z2, [(-19.6, -5.0, -14.2, 13.4)])
    A.roofing(M, -6, 5.05, Z3 + 0.6, 28, 22.5, 6.5, TERRA, "x", 1.6, 1.4, TRIM[0])
    rz = Z3 + 0.6 - 0.5 + 6.5
    sword_vane(-14.0, 5.05, rz + 0.5, -0.5)
    A.use("Stone_Chimney")
    A.box(A.stonework, M, (-3.0, 14.45, (Z2 + Z3 + 2.0) / 2), (6.0, 2.0, Z3 + 2.0 - Z2), LIME[2], 0.1)
    rect_stack(-5.6, 11.6, -0.4, 14.6, Z3 + 0.4, rz + 1.2)

    # -- ground floor: a fireside on the back wall, a long dining table, the kitchen on the east, a stair up the west wall
    hearth(wf(-3.0, 15.45, fl, 0.0), 0, 0, 7.6, 7.2, MT - 0.3 - fl)
    rug(-3.0, 9.8, 9.0, 6.2, NAVY)
    for x in (-7.0, 1.0):
        armchair(x, 9.4, fl, PI, WINE if x < 0 else TEAL[2])
    g, f = table(-3.0, 8.4, fl, 2.6, 1.8, 0.0, 2.2, None, None)
    mana_lantern(f, 0, 0, 2.2, 0.45, stand=True)
    npc(-3.0, 6.2, fl)
    table(-1.0, 1.4, fl, 8.4, 3.8, 0.0, 3.2, LINEN)
    for x in (-4.0, -1.0, 2.0):
        chair(x, -1.3, fl, PI)
        chair(x, 4.1, fl, 0.0)
    for k in range(5):
        A.tube(A.props, M, -4.4 + k * 1.7, 1.4 + 0.5 * (k % 2 - 0.5), fl + 3.2, fl + 3.4, 0.6, 0.6, TRIM[k % 2], 10)
    for k in range(3):
        A.tube(A.props, M, -2.5 + k * 1.5, 1.4, fl + 3.2, fl + 4.4, 0.25, 0.25, TRIM[0], 6)
        A.box(A.glow, M, (-2.5 + k * 1.5, 1.4, fl + 4.65), (0.3, 0.3, 0.5), GLOW)
    chandelier(-1.0, 1.4, 10.0, Z2 - 0.9, 2.6, 8)
    kitchen(wf(7.15, 0, fl, -PI / 2), -1.6, 4.6, fl)
    npc(3.4, -1.5, fl)
    shelf_rack(wf(0, -5.35, fl, PI), 1.0, 3.0, 2.4, 4, 1.3, 2.0, ("book", "jar", "box"))
    stair(-16.55, -4.6, fl, Z2, 4.4, "+y", 12, 1.5, -1)
    barrel(-12.6, 14.0, fl, 1.1, 2.8)
    chest(-10.0, 14.4, fl, 0.0)
    planter_glow(-12.6, -4.0, fl, 2.6, 1.4)

    # -- upper floor: a double bed and a single, a wardrobe, a writing desk, a sitting corner; the balcony door
    rail_run((-14.2, -5.0), (-14.2, 9.6), Z2)
    trusses((-10.0, 2.0), -5.35, 15.45, Z3 - 0.4, 5.05, rz - 0.7)
    for x in (-10.0, 2.0):
        mana_lantern(M, x, 0.5, Z3 - 0.4, 0.6, hang=True)
    bed(3.4, 11.0, Z2, 0.0, 6.0, 8.4, NAVY)
    bed(-10.2, 11.0, Z2, 0.0, 4.8, 8.4, WINE)
    chest(3.4, 5.6, Z2, 0.0, 4.0)
    wardrobe(5.6, -1.0, Z2, -PI / 2)
    desk(0.0, -3.4, Z2, 0.0)
    chair(0.0, -1.0, Z2, 0.0)
    rug(-5.0, 3.0, 8.0, 6.0, TEAL[2], z=Z2)
    armchair(-7.6, 3.0, Z2, PI / 2, NAVY)
    npc(-4.0, 7.0, Z2)
    crossed_swords(wf(-3.0, 13.45, Z2, 0.0), 0, -0.2, 5.0, 3.4, NAVY)

    # -- the front: steps up to the middle arch, potted trees under the side arches, lanterns, planters
    stoop(-6.0, LY - 1.42, 8.0, fl, zb, 0.8, 2, 1.1)
    for x in (-15.33, 3.33):
        A.tube(A.props, M, x, LY + 1.8, fl, fl + 1.6, 1.0, 1.2, TERRA[0], 10)
        A.tube(A.props, M, x, LY + 1.8, fl + 1.6, fl + 4.2, 0.2, 0.2, OAK, 6)
        A.props.blob(W(x, LY + 1.8, fl + 5.4), 1.6, LEAF[0], 0.9)
        for k in range(4):
            A.props.blob(W(x + rng.uniform(-1, 1), LY + 1.8 + rng.uniform(-1, 1), fl + 5.2 + rng.uniform(0, 1.2)), 0.25, GOLD)
    Ff = Face((-20, LY), (8, LY))
    for x in (-10.67, -1.33):
        wall_lantern(Ff.f, Ff.lx((x, LY)), 7.4, 3.2)
    for x in (-14.5, 2.5):
        planter_glow(x, -16.4, 0.0, 3.0, 1.4)
    for y in (-10.0, -2.0, 6.0, 14.0):
        A.box(A.props, M, (-22.6, y, 0.6), (1.8, 6.0, 1.2), LIME[1], 0.08)
        for k in range(4):
            A.props.blob(W(-22.6, y - 2.2 + k * 1.45, 1.8), rng.uniform(0.7, 0.9), rng.choice(LEAF), 0.85)

    # -- the garden terrace: paving, a step from the east door, the pergola with its table, the fountain, the tower
    pad(9.6, -16.6, 25.4, 17.3, zb, 0.3)
    A.use("Stone_Base")
    A.box(A.stonework, M, (10.25, 5.0, (fl + zb) / 2), (1.5, 6.4, fl - zb), TRIM[1], 0.08)
    A.box(A.stonework, M, (11.65, 5.0, (0.9 + zb) / 2), (1.3, 6.0, 0.9 - zb), LIMED[0], 0.08)
    PZ = 9.4
    for x in (13.0, 18.5, 24.0):
        for y in (-15.0, -9.25, -3.5):
            A.use("Stone_Walls")
            A.tube(A.stonework, M, x, y, 0.3, 0.9, 0.95, 0.95, LIMED[0], 10)
            A.tube(A.stonework, M, x, y, 0.9, PZ - 0.6, 0.55, 0.5, TRIM[(int(x) + int(y)) % 2], 10)
            A.tube(A.stonework, M, x, y, PZ - 0.6, PZ, 0.85, 0.85, TRIM[0], 10)
    for y in (-15.0, -9.25, -3.5):
        A.box(A.R["Body_Frame"], M, (18.5, y, PZ + 0.4), (12.6, 0.7, 0.8), OAK)
    for k in range(9):
        A.box(A.R["Body_Frame"], M, (12.6 + k * 1.45, -9.25, PZ + 1.05), (0.4, 13.0, 0.5), OAK2)
    for k in range(40):
        A.props.blob(W(rng.uniform(12.5, 24.5), rng.uniform(-15.5, -3.0), PZ + 1.4 + rng.uniform(0, 0.4)), rng.uniform(0.6, 1.0), rng.choice(LEAF), 0.7)
    for k in range(10):
        x = rng.choice((13.0, 18.5, 24.0))
        A.props.blob(W(x + rng.uniform(-0.4, 0.4), rng.choice((-15.0, -9.25, -3.5)) + rng.uniform(-0.6, 0.6), rng.uniform(4.0, PZ - 1.0)),
                     rng.uniform(0.5, 0.8), rng.choice(LEAF), 1.4)
    for k in range(10):
        A.props.blob(W(rng.uniform(13, 24), rng.uniform(-15, -3.5), PZ + 1.7), 0.28, rng.choice(FLOWER))
    table(18.5, -9.25, 0.3, 9.0, 3.6, 0.0, 3.2, NAVY)
    for s in (-1, 1):
        bench_seat(18.5, -9.25 + s * 3.0, 8.0, 0.3, 0.0 if s < 0 else PI, back=True)
    for k in range(4):
        A.tube(A.props, M, 15.5 + k * 2.0, -9.25 + 0.6 * (k % 2 - 0.5), 3.5, 3.7, 0.6, 0.6, TRIM[k % 2], 10)
    mana_lantern(M, 18.5, -9.25, 3.5, 0.5, stand=True)
    npc(13.0, -6.4, 0.3)
    # the fountain
    annulus(A.R["Stone_Base"], 16.5, 1.5, 2.6, 3.4, 0.3, 1.5, LIME[2], 20)
    A.tube(A.R["Stone_Base"], M, 16.5, 1.5, 0.3, 1.0, 2.62, 2.62, LIMED[0], 20)
    A.tube(A.props, M, 16.5, 1.5, 1.0, 1.25, 2.6, 2.6, WATER, 20)
    annulus(A.R["Stone_Base"], 16.5, 1.5, 3.3, 3.6, 1.5, 1.8, TRIM[0], 20)
    A.tube(A.R["Stone_Base"], M, 16.5, 1.5, 1.25, 3.6, 0.6, 0.45, TRIM[1], 10)
    A.tube(A.R["Stone_Base"], M, 16.5, 1.5, 3.6, 4.0, 1.4, 1.5, TRIM[0], 12)
    crystal(A.glow, M, 16.5, 1.5, 5.0, 0.6, 1.0, MANA)
    for k in range(6):
        t = 2 * PI * k / 6
        A.box(A.glow, M, (16.5 + math.cos(t) * 1.2, 1.5 + math.sin(t) * 1.2, 1.3), (0.4, 0.4, 0.08), MANA2)
    for y in (-1.0, 4.5):
        planter_glow(24.0, y, 0.3, 3.2, 1.6)
    # the belvedere tower
    TX, TY, TR = 19.6, 12.2, 4.2
    A.use("Stone_Base")
    A.tube(A.stonework, M, TX, TY, zb, 1.1, TR + 1.0, TR + 1.0, LIMED[0], 16)
    TT = 22.0
    poly = round_walls(TX, TY, TR, 1.1, TT, 12, 1.0,
                       {8: [(-0.7, 0.7, 8.0, 12.6)], 5: [(-0.7, 0.7, 14.0, 18.6)], 11: [(-0.7, 0.7, 14.0, 18.6)], 2: [(-0.7, 0.7, 14.0, 18.6)]})
    for i in (8, 5, 11, 2):
        F = Face(poly[i], poly[(i + 1) % 12])
        z0 = 8.0 if i == 8 else 14.0
        extrude(A.glow, F.f, [(-0.6, z0), (0.6, z0), (0.6, z0 + 3.6), (0, z0 + 4.2), (-0.6, z0 + 3.6)], "y", -0.45, -0.3, GLOW)
        A.box(A.stonework, F.f, (0, -0.9, z0 - 0.3), (2.0, 1.2, 0.5), TRIM[1], 0.06)
    A.use("Stone_Walls")
    A.tube(A.stonework, M, TX, TY, TT - 0.6, TT, TR + 0.3, TR + 0.5, LIMED[1], 16)
    A.tube(A.stonework, M, TX, TY, TT, TT + 0.7, TR + 0.8, TR + 0.8, TRIM[0], 16)
    for k in range(12):
        t = 2 * PI * (k + 0.5) / 12
        A.box(A.stonework, M, (TX + math.cos(t) * (TR + 0.3), TY + math.sin(t) * (TR + 0.3), TT - 1.3), (1.0, 1.0, 1.2), TRIM[1], 0.06,
              Matrix.Rotation(t, 3, "Z"))
    A.cone(M, TX, TY, TT + 0.6, TR + 1.0, 9.2, TEAL, 8, 22, False)
    Fs = Face(poly[8], poly[9])
    rune_plaque(Fs.f @ frame(0, 0.5, 0), 0, 6.2, 2.4, 0.9)
    crossed_swords(Fs.f @ frame(0, -0.95, 0), 0, 0.0, 3.4, 2.4, NAVY)
    bench_seat(TX, TY - TR - 2.6, 5.0, 0.3, 0.0, back=False, stone=True)


# =========================================================================================================================
# #37 CAPTAIN'S HOUSE: stone ground storey, a plastered and timbered upper storey with a cross gable to the street, a
# glazed oriel bay over the door like a ship's stern gallery, a widow's walk on the ridge with a telescope and a flagstaff,
# a ship's-wheel sign, an anchor at the door and a small cannon yard on the east
# =========================================================================================================================
def captain():
    zb = house("Captain", 37, 3737)
    fl, MT = 1.5, 14.0
    Z2, H2 = MT + 0.8, 9.6
    Z3 = Z2 + H2
    OUT = rect(-14, -9.5, 13, 13.0)
    OPEN = [((0, -9.5), "door", 5.2, fl, fl + 8.0, 1.8),
            ((-8.5, -9.5), "arch", 4.0, fl + 2.6, fl + 7.8, 1.6), ((8.0, -9.5), "arch", 4.0, fl + 2.6, fl + 7.8, 1.6),
            ((-14, -5.5), "win", 3.4, fl + 3.2, fl + 7.4, 1.6), ((-14, 8.5), "win", 3.4, fl + 3.2, fl + 7.4, 1.6),
            ((-2.5, 13.0), "win", 3.4, fl + 3.2, fl + 7.4, 1.6), ((4.0, 13.0), "win", 3.4, fl + 3.2, fl + 7.4, 1.6)]
    base(OUT, zb, fl, floor="planks")
    stone_walls(OUT, OPEN, fl - 0.36, MT, big=3.6, courses=(1.75, 2.0, 2.25), colours=LIME[:3] + LIMED[:1])
    cornice(OUT, MT)
    lining(OUT, OPEN, fl, MT - 0.3)
    threshold(0, -9.5, 5.2, fl)
    door_open(0, -8.65, 5.0, 7.8, fl)

    # -- the timbered storey with the oriel opening, the main roof, the cross gable, the widow's walk
    deck(-13.6, -9.1, 12.6, 12.6, Z2, [(7.0, -8.0, 12.6, 11.0)])
    timber_storey(OUT, Z2, H2, {0: "wow", 1: "bwbwb", 2: "bwbwb", 3: "bwbwb"}, SHUT["teal"], (0,), holes={0: [(-3.6, 3.6, 0.4, 7.2)]})
    A.roofing(M, -0.5, 1.75, Z3, 27, 22.5, 8.0, TERRA, "x", 1.6, 1.2, PLASTERS[1])
    rz = Z3 - 0.5 + 8.0
    A.roofing(M, 0, -3.75, Z3, 12, 12.5, 6.6, TERRA, "y", 1.2, 1.2, PLASTERS[0])
    A.gable_front(M, 0, -10.0, Z3, 12, 6.6, 0)
    gf = wf(0, -10.0, Z3)
    extrude(A.body, gf, circle(0, 3.0, 1.3, 14), "y", -0.55, -0.2, OAK)
    extrude(A.glow, gf, circle(0, 3.0, 0.9, 14), "y", -0.65, -0.45, GLOW)
    for s in (-1, 1):
        A.box(A.body, gf, (s * 0.95, -0.7, 3.0), (0.2, 0.2, 1.9), OAK2)
        A.box(A.body, gf, (0, -0.72 - 0.02 * s, 3.0), (1.9, 0.2, 0.2), OAK2)
    # the oriel: a glazed bay on brackets with a little tiled roof
    b = A.R["Body_Frame"]
    OY, OZ0, OZ1 = -12.2, Z2 + 0.3, Z2 + 7.4
    A.box(b, M, (0, (OY - 9.5) / 2, OZ0 - 0.4), (8.6, -9.5 - OY + 0.4, 1.0), OAK)
    A.box(b, M, (0, (OY - 9.5) / 2 + 0.1, Z2 - 0.25), (7.4, -9.5 - OY, 0.5), OAK2)
    for x in (-4.0, -1.35, 1.35, 4.0):
        A.box(b, M, (x, OY + 0.3, (OZ0 + OZ1) / 2), (0.6, 0.6, OZ1 - OZ0), OAK)
    for z in (OZ0 + 0.3, OZ0 + 2.2, OZ1 - 0.3):
        A.box(b, M, (0, OY + 0.3, z), (8.6, 0.7, 0.5 if z > OZ0 + 1 else 0.6), OAK2)
    for x0, x1 in ((-3.7, -1.65), (-1.05, 1.05), (1.65, 3.7)):
        A.box(A.glow, M, ((x0 + x1) / 2, OY + 0.3, (OZ0 + 2.45 + OZ1 - 0.55) / 2), (x1 - x0, 0.12, OZ1 - 0.55 - OZ0 - 2.45), GLOW)
        A.box(b, M, ((x0 + x1) / 2, OY + 0.3, (OZ0 + 2.45 + OZ1 - 0.55) / 2), (0.18, 0.3, OZ1 - 0.55 - OZ0 - 2.45), OAK)
        A.box(A.R["Body_Frame"], M, ((x0 + x1) / 2, OY + 0.25, OZ0 + 1.3), (x1 - x0, 0.25, 1.6), PLASTERS[1])
    for s in (-1, 1):
        A.box(b, M, (s * 4.0, (OY - 9.5) / 2, (OZ0 + OZ1) / 2), (0.5, -9.5 - OY, OZ1 - OZ0), OAK)
        A.box(A.glow, M, (s * 4.0, (OY - 9.5) / 2 + 0.2, (OZ0 + 2.45 + OZ1 - 0.55) / 2), (0.12, 1.6, OZ1 - 0.55 - OZ0 - 2.45), GLOW)
        A.box(b, M, (s * 4.0, (OY - 9.5) / 2, OZ0 + 1.3), (0.6, -9.5 - OY - 0.2, 1.6), PLASTERS[1])
        A.box(b, M, (s * 4.0, (OY - 9.5) / 2, OZ0 + 2.3), (0.7, -9.5 - OY - 0.2, 0.4), OAK2)
    slope_roof(wf(0, OY - 0.5, 0), 9.6, 3.4, OZ1 + 0.5, 1.4, TERRA)
    for x in (-3.4, 0.0, 3.4):
        A.beam(M, (x, -10.8, MT - 1.6), (x, OY + 0.4, OZ0 - 0.85), 0.7, 0.7, OAK, (1, 0, 0))
    A.box(b, M, (0, -10.9, MT - 1.4), (8.0, 0.8, 0.8), OAK2)
    rune_plaque(wf(0, OY + 1.15, 0), 0, OZ0 - 0.4, 5.0, 0.9)
    # widow's walk on the ridge: a timbered housing, a railed deck, a telescope and the flagstaff
    WX0, WX1, WY0, WY1 = 0.5, 9.5, -0.9, 4.4
    wz = rz + 0.9
    A.box(b, M, ((WX0 + WX1) / 2, (WY0 + WY1) / 2, (rz - 2.0 + wz) / 2), (WX1 - WX0 - 0.6, WY1 - WY0 - 0.6, wz - rz + 2.0), PLASTERS[0])
    for x in (WX0 + 0.3, WX1 - 0.3):
        for y in (WY0 + 0.3, WY1 - 0.3):
            A.box(b, M, (x, y, (rz - 2.0 + wz) / 2), (0.7, 0.7, wz - rz + 2.0), OAK)
    A.box(b, M, ((WX0 + WX1) / 2, (WY0 + WY1) / 2, wz + 0.2), (WX1 - WX0 + 0.6, WY1 - WY0 + 0.6, 0.4), OAK2)
    for k, (a, c) in enumerate((((WX0, WY0), (WX1, WY0)), ((WX1, WY0), (WX1, WY1)), ((WX1, WY1), (WX0, WY1)), ((WX0, WY1), (WX0, WY0)))):
        rail_run(a, c, wz + 0.4, 1.5, OAK, b, 0.04 * k)
    tf = wf(6.5, 1.0, wz + 0.4, -0.5)
    for k in range(3):
        t = 2 * PI * k / 3
        A.beam(tf, (math.cos(t) * 1.1, math.sin(t) * 1.1, 0), (0, 0, 3.0), 0.2, 0.2, OAK2, (0, 0, 1), A.props)
    A.tube(A.props, tf @ frame(0, 0, 3.3) @ Matrix.Rotation(PI / 2 - 0.25, 4, "X"), 0, 0, -1.4, 1.6, 0.35, 0.25, GOLD, 10)
    A.tube(A.props, tf @ frame(0, 0, 3.3) @ Matrix.Rotation(PI / 2 - 0.25, 4, "X"), 0, 0, -1.6, -1.4, 0.4, 0.4, IRON, 10)
    A.box(A.props, M, (WX0 + 0.6, WY1 - 0.6, wz + 3.2), (0.35, 0.35, 6.0), IRON)
    A.props.blob(W(WX0 + 0.6, WY1 - 0.6, wz + 6.35), 0.35, GOLD)
    extrude(A.props, wf(WX0 + 0.6, WY1 - 0.6, 0, PI / 2), [(0.2, wz + 6.2), (3.6, wz + 5.6), (2.8, wz + 5.0), (3.6, wz + 4.4), (0.2, wz + 4.4)], "y", -0.06, 0.06, NAVY)
    A.box(A.props, wf(WX0 + 0.6, WY1 - 0.6, 0, PI / 2), (1.4, 0.0, wz + 5.3), (0.8, 0.14, 0.25), GOLD)
    sword_vane(-9.0, 1.75, rz + 0.5, 0.3)
    rect_stack(-15.4, 0.5, -11.6, 4.5, Z2, rz + 1.6)

    # -- ground floor: fireside, the captain's chart table, dining corner, kitchen, a stair up the east wall
    hearth(wf(-13.15, 0, fl, PI / 2), 2.5, 0, 7.4, 7.2, MT - 0.3 - fl)
    rug(-7.6, 2.5, 6.0, 8.0, NAVY)
    for y in (-0.6, 5.6):
        armchair(-8.4, y, fl, -PI / 2, WINE)
    npc(-6.0, 2.5, fl)
    g, f = table(1.5, 4.5, fl, 7.0, 4.0, 0.0, 3.3, None)
    A.box(A.props, f, (-0.6, 0.2, 3.33), (4.6, 3.0, 0.06), hexc(CITY_PLASTER[1]))
    for k in range(5):
        A.box(A.props, f, (-1.8 + k * 0.6, 0.2 + rng.uniform(-0.8, 0.8), 3.37), (0.5, 0.08, 0.04), TEAL[2])
    sword(f @ frame(2.0, 0.6, 3.55) @ Matrix.Rotation(PI / 2, 4, "Y"), 0, 0, 0, 3.0, NAVY)
    A.tube(A.props, f, -2.6, -1.0, 3.3, 3.9, 0.35, 0.3, IRON, 8)
    A.tube(A.props, f, 2.6, -1.2, 3.3, 3.5, 0.6, 0.6, OAK, 10)
    A.props.blob(f @ Vector((2.6, -1.2, 4.4)), 0.8, TEAL[2])
    A.box(A.props, f, (2.6, -1.2, 4.4), (0.12, 1.9, 0.12), GOLD)
    for y, yaw in ((1.6, PI), (7.4, 0.0)):
        chair(1.5, y, fl, yaw)
    npc(4.6, 1.2, fl)
    table(-7.4, -4.9, fl, 6.4, 3.4, 0.0, 3.2, LINEN)
    for x in (-9.0, -5.8):
        chair(x, -7.4, fl, PI)
    chair(-11.4, -4.9, fl, PI / 2)
    chandelier(-7.4, -4.9, 10.4, Z2 - 0.9, 2.0, 6)
    kitchen(wf(0, 12.15, fl, 0.0), -12.6, -5.6, fl)
    crossed_swords(wf(0.75, 12.15, fl, 0.0), 0, -0.2, 7.0, 3.4, WINE)
    stair(9.55, -7.6, fl, Z2, 4.4, "+y", 12, 1.55, 1)
    # a ship model on a stand by the door
    sf = wf(4.8, -7.2, fl)
    A.box(A.R["Body_Interior"], sf, (0, 0, 1.6), (2.0, 2.0, 3.2), OAK2)
    hull = [(-2.0, 0.6), (2.2, 0.6), (2.8, 1.4), (-2.4, 1.6)]
    extrude(A.props, sf @ frame(0, 0, 3.2) @ Matrix.Rotation(0.0, 4, "Z"), hull, "y", -0.5, 0.5, OAK)
    for x, h in ((-0.9, 3.4), (0.8, 4.0)):
        A.box(A.props, sf, (x, 0, 4.8 + h / 2), (0.15, 0.15, h), OAK2)
        A.box(A.props, sf, (x, 0, 5.6 + h * 0.4), (0.08, 1.6, h * 0.6), LINEN)
    A.box(A.props, sf, (2.6, 0, 6.0), (0.08, 0.4, 0.6), NAVY)

    # -- upper floor: the captain's bed, a guest bed, a sea chest, wardrobe, the window seat in the oriel, a telescope
    rail_run((7.0, -8.0), (7.0, 7.0), Z2)
    trusses((-7.5, 2.0), -8.35, 11.85, Z3 - 1.0, 1.75, rz - 0.7)
    for x in (-7.5, 2.0):
        mana_lantern(M, x, -1.0, Z3 - 1.0, 0.6, hang=True)
    bed(-7.5, 7.4, Z2, 0.0, 6.0, 8.4, NAVY)
    bed(1.6, 7.4, Z2, 0.0, 4.8, 8.4, TEAL[2])
    chest(-7.5, 2.0, Z2, 0.0, 4.0)
    wardrobe(-11.75, -4.5, Z2, PI / 2)
    bench_seat(0, -10.9, 6.6, Z2, 0.0, back=False)
    tf = wf(-3.0, -6.6, Z2, 0.2)
    for k in range(3):
        t = 2 * PI * k / 3
        A.beam(tf, (math.cos(t) * 1.0, math.sin(t) * 1.0, 0), (0, 0, 3.6), 0.2, 0.2, OAK2, (0, 0, 1), A.props)
    A.tube(A.props, tf @ frame(0, 0, 3.9) @ Matrix.Rotation(PI / 2 + 0.15, 4, "X"), 0, 0, -1.4, 1.8, 0.32, 0.22, GOLD, 10)
    rug(-3.0, -2.0, 8.0, 6.0, WINE, z=Z2)
    armchair(3.6, -4.6, Z2, -PI / 2, NAVY)
    npc(-3.0, -3.0, Z2)
    bf = wf(-12.85, 2.5, Z2, PI / 2)
    annulus(A.props, 0, 0, 1.4, 1.75, -0.25, 0.25, OAK2, 16, bf @ frame(0, -0.5, 5.0) @ Matrix.Rotation(PI / 2, 4, "X"))
    for k in range(4):
        A.box(A.props, bf, (0, -0.5 - 0.03 * k, 5.0), (4.4, 0.3, 0.3), OAK, 0.0, Matrix.Rotation(k * PI / 4, 3, "Y"))
    A.box(A.props, bf, (0, -0.6, 5.0), (0.8, 0.5, 0.8), GOLD)

    # -- the front: steps down to the street, the anchor, the ship's-wheel sign, lanterns; the cannon yard on the east
    stoop(0, -10.95, 8.0, fl, zb, 1.4, 3, 1.2, bottom=-1.8)
    Ff = Face(OUT[0], OUT[1])
    for x in (-4.4, 4.4):
        wall_lantern(Ff.f, Ff.lx((x, -9.5)), 6.6, 3.0)
    board_sign(M, -4.6, -10.9, 13.0, "wheel")
    af = wf(-6.4, -12.6, 0.0, 0.25)
    A.box(A.props, af, (0, 0, 3.0), (0.6, 0.6, 5.6), IRON)
    A.box(A.props, af, (0, 0, 5.4), (2.6, 0.4, 0.4), IRON)
    A.props.blob(af @ Vector((0, 0, 6.2)), 0.45, IRON)
    for s in (-1, 1):
        A.beam(af, (0, 0, 0.4), (s * 1.9, 0, 1.6), 0.5, 0.5, IRON, (0, -1, 0), A.props)
        A.add(A.props, af, [(s * 1.6, -0.25, 1.2), (s * 2.6, -0.25, 2.4), (s * 2.0, -0.25, 1.0), (s * 1.6, 0.25, 1.2), (s * 2.6, 0.25, 2.4),
                            (s * 2.0, 0.25, 1.0)], [(0, 1, 2) if s > 0 else (0, 2, 1), (3, 5, 4) if s > 0 else (3, 4, 5),
                                                     (0, 3, 4, 1) if s > 0 else (0, 1, 4, 3), (1, 4, 5, 2) if s > 0 else (1, 2, 5, 4),
                                                     (2, 5, 3, 0) if s > 0 else (2, 0, 3, 5)], IRON)
    A.tube(A.props, af @ frame(0, 0, 0.3), 0, 0, -0.3, 0.3, 1.4, 1.4, ROPE, 12)
    pad(14.8, -11.0, 19.4, 12.6, zb, 0.0)
    A.use("Stone_Base")
    for k in range(2):
        t = -(k + 1) * 0.8
        A.box(A.stonework, M, (17.1, -11.0 - 0.65 - k * 1.3, (t + zb) / 2), (4.0, 1.3, t - zb), TRIM[k % 2], 0.08)
    cf = wf(17.2, -1.0, 0.0, PI / 2 + 0.2)
    for s in (-1, 1):
        A.box(A.props, cf, (0, s * 0.9, 1.3), (3.6, 0.4, 1.4), OAK2)
        w = cf @ frame(-1.0, s * 1.3, 0.9) @ Matrix.Rotation(PI / 2, 4, "X")
        A.tube(A.props, w, 0, 0, -0.2, 0.2, 0.9, 0.9, OAK, 10)
        w = cf @ frame(1.2, s * 1.3, 0.75) @ Matrix.Rotation(PI / 2, 4, "X")
        A.tube(A.props, w, 0, 0, -0.2, 0.2, 0.75, 0.75, OAK, 10)
    A.tube(A.props, cf @ frame(0, 0, 2.3) @ Matrix.Rotation(PI / 2 - 0.12, 4, "Y"), 0, 0, -2.0, 2.8, 0.75, 0.5, IRON, 12)
    A.tube(A.props, cf @ frame(0, 0, 2.3) @ Matrix.Rotation(PI / 2 - 0.12, 4, "Y"), 0, 0, 2.8, 3.1, 0.62, 0.62, GOLD, 12)
    for k in range(5):
        A.props.blob(W(16.4 + (k % 3) * 0.75, 3.6 + (k // 3) * 0.75, 0.45 + 0.6 * (k // 3)), 0.4, IRON)
    barrel(17.0, 7.5, 0.0, 1.3, 3.2)
    barrel(17.4, 10.6, 0.0, 1.1, 2.8)
    crate(16.8, -6.4, 0.0, 2.6)
    npc(16.0, -3.6, 0.0)
    for x, y in ((-17.6, -6.0), (-17.6, 6.0)):
        barrel(x, y, 0.0, 1.2, 3.0)
    crate(-17.8, -2.6, 0.0, 2.4)


# =========================================================================================================================
# #38 MERCHANT'S TOWNHOUSE: tall, its steep gable to the street, a stone shop storey with a big shop window under a striped
# awning, a jettied timber storey and a second jetty at the gable, a crane beam with a pulley and a hanging crate over the
# loading doors, side dormers, a coin sign; inside a shop with counter and shelves, the family room behind, bedrooms above
# =========================================================================================================================
def townhouse():
    zb = house("Townhouse", 38, 3838)
    fl, MT = 1.5, 13.5
    Z2, H2 = MT + 0.8, 9.6
    Z3 = Z2 + H2
    OUT = rect(-13.25, -9.5, 13.25, 13.0)
    OUT2 = rect(-13.25, -10.7, 13.25, 13.0)
    OPEN = [((-7.5, -9.5), "door", 5.0, fl, fl + 8.0, 1.8), ((2.5, -9.5), "open", 6.4, fl + 2.2, fl + 6.6, 1.8),
            ((-13.25, -6.0), "win", 3.4, fl + 3.2, fl + 7.2, 1.6), ((13.25, -4.5), "win", 3.4, fl + 3.2, fl + 7.2, 1.6),
            ((13.25, 9.3), "win", 3.0, fl + 4.2, fl + 7.4, 1.5), ((-4.0, 13.0), "win", 3.0, fl + 4.6, fl + 7.4, 1.5)]
    base(OUT, zb, fl, floor="planks")
    stone_walls(OUT, OPEN, fl - 0.36, MT, big=3.2)
    cornice(OUT, MT)
    lining(OUT, OPEN, fl, MT - 0.3)
    threshold(-7.5, -9.5, 5.0, fl)
    door_open(-7.5, -8.65, 4.8, 7.8, fl)
    # the shop window: small panes in an oak frame filling the arch
    sw = wf(2.5, -9.5, 0)
    A.box(A.glow, sw, (0, -0.35, fl + 2.2 + 2.2), (6.4, 0.12, 4.4), GLOW)
    for x in (-2.1, 0.0, 2.1):
        A.box(A.R["Body_Frame"], sw, (x, -0.5, fl + 4.4), (0.3, 0.35, 4.4), OAK)
    for z in (fl + 2.35, fl + 4.4, fl + 6.45):
        A.box(A.R["Body_Frame"], sw, (0, -0.5, z), (6.4, 0.35, 0.3), OAK)
    A.box(A.R["Body_Frame"], sw, (0, -1.0, fl + 1.95), (7.4, 1.4, 0.5), OAK2)

    # -- the jettied timber storey, the steep roof with a second jetty at the gable, dormers, the crane
    deck(-12.9, -10.7, 12.9, 12.6, Z2, [(-11.6, 7.0, 7.6, 12.6)])
    timber_storey(OUT2, Z2, H2, {0: "bwxwb", 1: "bwbwb", 2: "bwbwb", 3: "bwxwb"}, SHUT["teal"], (0,))
    for x in (-12.0, -6.0, 0.0, 6.0, 12.0):
        A.beam(M, (x, -9.9, MT - 1.6), (x, -11.0, Z2 - 0.6), 0.7, 0.7, OAK, (1, 0, 0))
    A.box(A.body, M, (0, -11.05, Z2 - 0.35), (27.2, 0.7, 0.7), OAK)
    A.roofing(M, 0, 0.75, Z3, 27, 24.5, 11.5, TERRA, "y", 1.4, 1.2, PLASTERS[2])
    rz = Z3 - 0.5 + 11.5
    A.box(A.body, M, (0, -11.8, Z3 - 0.3), (27.6, 0.8, 0.8), OAK)
    for x in (-10.0, -4.0, 4.0, 10.0):
        A.beam(M, (x, -10.6, Z3 - 2.0), (x, -11.7, Z3 - 0.6), 0.6, 0.6, OAK, (1, 0, 0))
    gf = wf(0, -11.5, Z3)
    A.gable_front(M, 0, -11.5, Z3, 27, 11.5, 0)
    for s in (-1, 1):
        A.win(gf, s * 6.5, 2.8, 3.0, 3.2, None, True, -0.2)
    A.box(A.body, gf, (0, -0.4, 4.2), (4.4, 0.4, 5.6), OAK2)
    for s in (-1, 1):
        A.box(A.body, gf, (s * 2.4, -0.55, 4.2), (0.5, 0.6, 6.2), OAK)
        A.box(A.props, gf, (s * 1.0, -0.65, 4.2), (0.35, 0.15, 0.35), GOLD)
    A.box(A.body, gf, (0, -0.55, 7.45), (5.4, 0.6, 0.5), OAK)
    A.box(A.body, gf, (0, -0.6, 1.15), (5.6, 1.2, 0.5), OAK2)
    A.beam(gf, (0, 0.5, 9.4), (0, -3.8, 9.4), 1.0, 1.0, OAK, (1, 0, 0))
    A.beam(gf, (0, -0.4, 7.6), (0, -2.4, 9.2), 0.55, 0.55, OAK2, (1, 0, 0))
    hook = gf @ frame(0, -3.2, 8.6) @ Matrix.Rotation(PI / 2, 4, "Y")
    A.tube(A.props, hook, 0, 0, -0.25, 0.25, 0.7, 0.7, IRON, 10)
    A.box(A.props, gf, (0, -3.2, 4.6), (0.12, 0.12, 8.0), ROPE)
    A.crate(gf, 0, -3.2, 2.2, -1.2)
    for q in (-1, 1):
        A.beam(gf, (0, -3.2, 1.1), (q * 1.0, -3.2, 0.6), 0.1, 0.1, ROPE, (0, -1, 0), A.props)
    for y in (-3.5, 6.5):
        A.dormer(M, 10.5, y, Z3 + 1.2, TERRA, PI / 2)
        A.dormer(M, -10.5, y, Z3 + 1.2, TERRA, -PI / 2)
    rect_stack(-14.8, 2.2, -11.6, 6.8, Z2, rz - 1.2)
    A.box(A.props, M, (0, -10.9, rz + 0.75), (0.5, 0.5, 0.8), IRON)
    sword(wf(0, -10.9, rz + 0.9) @ Matrix.Rotation(PI, 4, "Y"), 0, 0, 0, 1.4, NAVY)

    # -- ground floor: the shop at the front, the family room at the back, a stair along the back wall
    counter(6.6, -5.0, 6.4, 2.6, fl, -PI / 2, 4.0)
    for k in range(3):
        annulus(A.props, 6.6, -6.8 + k * 0.6, 0.0001, 0.45, fl + 4.0, fl + 4.12 + 0.08 * k, GOLD, 10)
    sf = wf(6.6, -3.4, fl + 4.0)
    A.box(A.props, sf, (0, 0, 1.0), (0.2, 0.2, 2.0), GOLD)
    A.box(A.props, sf, (0, 0, 2.0), (2.6, 0.15, 0.15), GOLD)
    for s in (-1, 1):
        A.tube(A.props, sf, s * 1.2, 0, 1.0, 1.15, 0.55, 0.55, GOLD, 10)
    npc(9.6, -5.0, fl)
    shelf_rack(wf(12.4, 0, fl, -PI / 2), 5.0, 6.0, 2.2, 4, 1.3, 1.9, ("jar", "box", "book"))
    shelf_rack(wf(-12.4, 0, fl, PI / 2), -1.8, 3.4, 2.2, 4, 1.3, 1.9, ("box", "jar"))
    g, f = table(-1.5, -4.8, fl, 5.0, 3.0, 0.0, 3.0, NAVY)
    for k in range(6):
        A.box(A.props, f, (-1.8 + k * 0.7, rng.uniform(-0.6, 0.6), 3.3), (0.6, 0.9, 0.5), rng.choice(CLOTHS + [LIGHTWOOD]))
    for k in range(3):
        bag(-11.0 + k * 1.7, -7.8 + 0.3 * (k % 2), fl, 0.75)
    barrel(10.8, -8.0, fl, 1.1, 2.8)
    hearth(wf(-12.4, 0, fl, PI / 2), 2.5, 0, 7.0, 7.0, MT - 0.3 - fl)
    for y in (-0.6, 5.6):
        armchair(-7.8, y, fl, -PI / 2, WINE if y < 0 else TEAL[2])
    rug(-7.4, 2.5, 5.0, 8.0, WINE)
    npc(-5.2, 2.5, fl)
    table(1.6, 2.8, fl, 6.6, 3.2, 0.0, 3.2, LINEN)
    for x in (0.0, 3.2):
        chair(x, 0.4, fl, PI)
    chair(-2.6, 2.8, fl, -PI / 2)
    chair(5.8, 2.8, fl, PI / 2)
    chandelier(1.6, 2.8, 9.6, Z2 - 0.9, 2.0, 6)
    kitchen(wf(12.4, 0, fl, -PI / 2), -6.4, -0.6, fl, False)
    shelf_rack(wf(12.4, 0, fl, -PI / 2), -3.5, 5.0, 6.4, 2, 1.0, 1.9, ("jar", "plate"))
    stair(-11.3, 9.35, fl, Z2, 4.4, "+x", 12, 1.55, -1)

    # -- upper floor: open to the steep roof; two beds, a wardrobe, the merchant's ledger desk, a sitting corner
    rail_run((-11.6, 7.0), (5.0, 7.0), Z2)
    for y in (-6.0, 1.0, 8.0):
        A.box(A.R["Body_Interior"], M, (0, y, Z3 + 4.0), (13.4, 1.0, 1.0), OAK)
        A.box(A.R["Body_Interior"], M, (0, y, (Z3 + 4.5 + rz - 0.7) / 2), (0.8, 0.8, rz - 0.7 - Z3 - 4.5), OAK)
        for q in (-1, 1):
            A.beam(M, (q * 11.7, y, Z3 - 1.2), (q * 6.6, y, Z3 + 3.8), 0.6, 0.6, OAK2, (0, 1, 0), A.R["Body_Interior"])
        mana_lantern(M, 0, y, Z3 + 3.5, 0.6, hang=True)
    bed(7.65, -5.2, Z2, -PI / 2, 4.8, 8.4, NAVY)
    bed(7.65, 1.6, Z2, -PI / 2, 4.8, 8.4, WINE)
    chest(2.3, -5.2, Z2, PI / 2)
    wardrobe(-4.0, -8.4, Z2, PI)
    desk(-8.0, -7.0, Z2, 0.0)
    chair(-8.0, -4.6, Z2, 0.0)
    for k in range(4):
        A.box(A.props, M, (-9.6 + k * 0.5, -7.2, Z2 + 3.55), (0.4, 0.9, 0.5 + 0.2 * k), rng.choice(CLOTHS))
    armchair(-6.0, 1.4, Z2, PI / 2, TEAL[2])
    rug(-2.6, 0.8, 7.0, 6.0, NAVY, z=Z2)
    npc(-1.0, -2.0, Z2)
    crossed_swords(wf(-12.1, -2.0, Z2, PI / 2), 0, -0.2, 5.4, 3.4, NAVY)

    # -- the front: awning over the shop window, steps, a goods stall, the coin sign, lanterns, the rune plaque
    stoop(-7.5, -10.95, 7.0, fl, zb, 1.2, 2, 1.3, bottom=-0.6)
    af = wf(2.5, -10.9, 0)
    for k in range(8):
        x0 = -4.6 + k * 1.15
        A.box(A.props, af, (x0 + 0.575, -1.9, fl + 9.6 - 0.9), (1.15, 4.2, 0.2), NAVY if k % 2 == 0 else TRIM[0], 0.0, Matrix.Rotation(-0.42, 3, "X"))
        A.box(A.props, af, (x0 + 0.575, -3.85, fl + 8.0), (1.15, 0.2, 0.9 if k % 2 else 1.1), NAVY if k % 2 == 0 else TRIM[0])
    for s in (-1, 1):
        A.beam(af, (s * 4.4, 0.2, fl + 9.6), (s * 4.4, -3.8, fl + 8.0), 0.25, 0.25, IRON, (1, 0, 0), A.props)
    pad(-1.4, -15.4, 7.6, -11.2, zb, 0.0)
    g, f = table(3.0, -13.6, 0.0, 6.0, 2.6, 0.0, 3.0, None)
    for k in range(5):
        A.box(A.props, f, (-2.2 + k * 1.1, 0, 3.25), (0.9, 1.8, 0.4), rng.choice([GOLD, WINE, TEAL[2], LIGHTWOOD]))
    for k in range(4):
        A.tube(A.props, f, -2.2 + k * 1.4, 0.3, 3.45, 3.45 + 0.6, 0.35, 0.3, rng.choice(LEATHER + [GOLD]), 8)
    crate(-0.2, -13.8, 0.0, 2.2)
    barrel(11.2, -13.6, 0.0, 1.2, 3.0)
    Ff = Face(OUT[0], OUT[1])
    for x in (-11.0, -3.6):
        wall_lantern(Ff.f, Ff.lx((x, -9.5)), 6.6, 3.0)
    board_sign(M, 9.6, -10.9, 12.4, "coin")
    rune_plaque(wf(0, -11.4, 0), -7.5, Z2 - 0.35, 4.4, 0.9)
    pad(-17.4, -15.4, -10.8, -11.4, zb, 0.0)
    planter_glow(-14.0, -13.4, 0.0, 3.4, 1.6)


# =========================================================================================================================
# #39 FISHERMAN'S COTTAGE: a long low rubble-stone cottage with oak-framed windows, a steep clipped-gable roof with a smoke
# louvre on the ridge, a net-hung pentice along the front, lobster pots, oars, a buoy; inside one tall room: the hearth with
# fish smoking on a rack, the kitchen, a long table, two box beds, nets on the walls and the rowing boat slung in the roof
# =========================================================================================================================
def fisherman():
    zb = house("Fisherman", 39, 3939)
    fl, WT = 0.8, 12.6
    OUT = rect(-13.2, -9.6, 13.2, 11.0)
    OPEN = [((-3.5, -9.6), "tdoor", 5.0, fl, fl + 8.0 - 2.5, 0),
            ((-9.6, -9.6), "timber", 3.2, fl + 3.4, fl + 6.6, 0), ((5.6, -9.6), "timber", 3.2, fl + 3.4, fl + 6.6, 0),
            ((10.4, -9.6), "timber", 2.6, fl + 3.4, fl + 6.6, 0),
            ((-13.2, -5.5), "timber", 2.8, fl + 3.6, fl + 6.6, 0), ((13.2, -4.5), "timber", 2.8, fl + 3.6, fl + 6.6, 0),
            ((13.2, 5.5), "timber", 2.8, fl + 3.6, fl + 6.6, 0), ((-5.5, 11.0), "timber", 2.8, fl + 3.8, fl + 6.6, 0),
            ((6.5, 11.0), "timber", 2.8, fl + 3.8, fl + 6.6, 0)]
    base(OUT, zb, fl, 0.9, 0.7, floor="planks")
    stone_walls(OUT, OPEN, fl - 0.36, WT, thick=0.8, big=2.6, colours=LIME + LIMED, qp=0.9, courses=(1.25, 1.5, 1.75))
    A.use("Stone_Walls")
    ring(A.stonework, OUT, -0.3, 0.85, WT, WT + 0.5, TRIM)
    lining(OUT, OPEN, fl, WT - 0.2, inset=0.6)
    door_open(-3.5, -9.0, 4.8, 7.6, fl)
    A.use("Stone_Base")
    A.box(A.stonework, M, (-3.5, -9.95, fl - 0.15), (5.4, 1.7, 0.42), TRIM[0], 0.06)

    # -- the steep roof with clipped gable ends, the smoke louvre, the chimney
    A.roofing(M, 0, 0.7, WT + 0.5, 26.4, 20.6, 9.6, TERRA, "x", 0.5, 1.0, PLASTERS[0])
    rz = WT + 0.5 - 0.5 + 9.6
    for s in (-1, 1):
        slope_roof(wf(s * 14.15, 0.7, 0, s * PI / 2), 6.6, 2.4, rz - 3.0, 3.0, TERRA)
    A.box(A.body, M, (3.0, 0.7, rz + 0.9), (6.0, 2.6, 2.0), OAK2)
    for k in range(5):
        for q in (-1, 1):
            A.box(A.body, M, (0.6 + k * 1.2, 0.7 + q * 1.4, rz + 0.9), (0.7, 0.3, 1.6), OAK, 0.0, Matrix.Rotation(q * 0.5, 3, "X"))
    A.gable(M, 3.0, 0.7, rz + 1.9, 6.4, 2.8, 1.4, TERRA, 0.5, 0.4, None, 2.0, False)
    rect_stack(-11.4, -1.4, -8.4, 2.6, WT - 1.0, rz + 1.2)
    for s in (-1, 1):
        gf = wf(s * 13.2, 0.7, WT + 0.5, s * PI / 2)
        A.beam(gf, (-3.6, -0.55, 0.5), (0, -0.55, 4.6), 0.55, 0.4, OAK2, (0, -1, 0))
        A.beam(gf, (3.6, -0.6, 0.5), (0, -0.6, 4.6), 0.55, 0.4, OAK2, (0, -1, 0))
        A.box(A.body, gf, (0, -0.5, 3.2), (0.5, 0.4, 5.6), OAK)

    # -- inside: hearth with a fish-smoking rack, the kitchen, a long table, two box beds, nets, the boat in the roof
    hearth(wf(-12.6, 0, fl, PI / 2), 0.6, 0, 7.0, 7.0, WT - 0.4 - fl, swords=False)
    rf = wf(-8.2, 0.6, fl)
    for q in (-1, 1):
        A.box(A.props, rf, (0, q * 3.4, 4.8), (0.3, 0.3, 9.6), OAK)
    A.box(A.props, rf, (0, 0, 9.4), (0.35, 7.2, 0.35), OAK2)
    for k in range(7):
        y = -2.7 + k * 0.9
        A.box(A.props, rf, (0, y, 8.6), (0.06, 0.06, 1.4), ROPE)
        A.add(A.props, rf @ frame(0, y, 7.3), [(-0.1, 0, 0.6), (-0.1, 0.35, 0), (-0.1, 0, -0.9), (-0.1, -0.35, 0),
                                               (0.1, 0, 0.6), (0.1, 0.35, 0), (0.1, 0, -0.9), (0.1, -0.35, 0)], BOXF, TEAL[2])
    armchair(-6.4, -3.6, fl, -PI / 2, NAVY)
    stool(-6.6, 4.0, fl)
    npc(-5.4, 0.6, fl)
    kitchen(wf(0, 10.4, fl, 0.0), -12.0, -4.6, fl)
    g, f = table(-0.6, 1.6, fl, 8.0, 3.4, 0.0, 3.2, None)
    A.box(A.props, f, (-1.0, 0.2, 3.25), (2.0, 1.0, 0.1), LIGHTWOOD)
    for k in range(3):
        A.add(A.props, f @ frame(-1.0 + (k - 1) * 0.55, 0.2, 3.36), [(-0.8, 0, 0), (0, 0.25, 0.05), (0.8, 0, 0), (0, -0.25, 0.05), (0, 0, 0.3)],
              [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], TEAL[k % 3])
    A.tube(A.props, f, 2.2, -0.4, 3.2, 4.0, 0.6, 0.5, TERRA[2], 10)
    for k, x in enumerate((-3.4, 2.2)):
        chair(x, -1.0, fl, PI)
    bench_seat(-0.6, 4.2, 6.4, fl, 0.0, back=False)
    npc(1.8, -2.4, fl)
    for y in (-5.2, 4.4):
        bed(8.2, y, fl, -PI / 2, 4.6, 8.0, NAVY if y < 0 else TEAL[2])
        A.box(A.R["Body_Interior"], M, (8.2, y, fl + 8.4), (8.6, 5.4, 0.5), OAK2)
        for q in (-1, 1):
            A.box(A.R["Body_Interior"], M, (4.1, y + q * 2.5, fl + 4.2), (0.5, 0.5, 8.4), OAK)
        A.box(A.props, M, (4.1, y, fl + 8.0), (0.15, 5.0, 0.15), IRON)
        for q in (-1, 1):
            A.box(A.props, M, (4.05, y + q * 1.9, fl + 4.6), (0.15, 0.8, 6.8), WINE if y < 0 else NAVY)
    chest(9.6, -0.4, fl, -PI / 2, 3.0, 1.8)
    npc(1.8, 7.0, fl)
    rug(-0.6, 1.6, 12.0, 8.0, WINE)
    # nets on the west and back walls, crossed oar and harpoon on the east wall, lanterns on the tie beams
    for k in range(10):
        for j in range(5):
            A.box(A.props, wf(-12.55, 0, fl, PI / 2), (-9.0 + k * 0.6 - j * 0.1, -0.12 - 0.01 * (k % 2), 9.4 - j * 0.9),
                  (0.08, 0.08, 1.0), ROPE, 0.0, Matrix.Rotation(0.35, 3, "Y"))
    for k in range(3):
        A.props.blob(W(-11.6 + k * 0.9, -7.8, fl + 0.6), 0.7, ROPE, 0.6)
    ef = wf(12.6, 0, fl, -PI / 2)
    A.beam(ef, (-2.4, -0.25, 3.0), (2.4, -0.25, 9.0), 0.35, 0.2, LIGHTWOOD, (0, -1, 0), A.props)
    A.box(A.props, ef, (2.6, -0.25, 9.3), (0.9, 0.18, 1.6), LIGHTWOOD, 0.0, Matrix.Rotation(-0.68, 3, "Y"))
    sword(ef @ frame(0, -0.45, 9.6) @ Matrix.Rotation(0.68, 4, "Y"), 0, 0, 0, 4.0, NAVY)
    for x in (-6.0, 5.0):
        A.box(A.R["Body_Interior"], M, (x, 0.7, WT - 0.2), (1.0, 19.6, 1.0), OAK)
        A.box(A.R["Body_Interior"], M, (x, 0.7, (WT + 0.3 + rz - 0.6) / 2), (0.8, 0.8, rz - 0.6 - WT - 0.3), OAK)
        mana_lantern(M, x, -4.6, WT - 0.7, 0.6, hang=True)
    bf = wf(-0.5, 0.7, WT + 1.2)
    hull = [(-6.0, 0.0), (5.6, 0.0), (7.0, 1.6), (6.0, 2.1), (-6.4, 2.1), (-7.0, 1.4)]
    extrude(A.props, bf @ Matrix.Rotation(PI, 4, "X"), hull, "y", -1.6, 1.6, LIGHTWOOD)
    for x in (-4.0, 0.0, 4.0):
        A.box(A.props, bf, (x, 0, -2.2), (0.4, 3.4, 0.3), OAK2)
    for x in (-5.5, 4.5):
        A.box(A.props, bf, (x, 0, 0.4), (0.12, 0.12, 1.4), ROPE)

    # -- the front: steps, the pentice with hanging nets and drying fish, lobster pots, oars, a buoy, the fish sign
    stoop(-3.5, -10.35, 6.4, fl, zb, 0.25, 2, 0.65, bottom=-1.2)
    slope_roof(wf(7.4, -11.5, 0), 11.6, 1.6, 8.4, 0.9, TERRA)
    for x in (1.8, 13.0):
        A.beam(M, (x, -10.2, 6.0), (x, -11.3, 7.7), 0.4, 0.4, OAK, (1, 0, 0))
    for k in range(14):
        x = 2.2 + k * 0.78
        A.box(A.props, M, (x, -11.2, 6.2), (0.07, 0.07, 3.6), ROPE)
        if k % 2:
            A.add(A.props, wf(x, -11.25, 5.0), [(0, -0.08, 0.5), (0.3, -0.08, 0), (0, -0.08, -0.8), (-0.3, -0.08, 0),
                                                (0, 0.08, 0.5), (0.3, 0.08, 0), (0, 0.08, -0.8), (-0.3, 0.08, 0)], BOXF, TEAL[k % 3])
    for k in range(5):
        A.box(A.props, M, (7.4, -11.22, 4.6 + k * 0.7), (11.0, 0.06, 0.06), ROPE)
    for k, (x, y) in enumerate(((-12.6, -10.85), (-10.6, -10.85), (-11.6, -10.85))):
        pf = wf(x, y, 0.0 if k < 2 else 1.62, 0.3 * k + 0.2)
        A.tube(A.props, pf, 0, 0, 0, 1.62, 0.9, 0.9, LIGHTWOOD, 8)
        for j in range(3):
            A.tube(A.props, pf, 0, 0, 0.2 + j * 0.45, 0.35 + j * 0.45, 0.95, 0.95, OAK2, 8)
    A.beam(M, (12.6, -10.4, 0.0), (12.0, -10.5, 7.0), 0.35, 0.2, LIGHTWOOD, (0, -1, 0), A.props)
    A.beam(M, (13.6, -10.4, 0.0), (13.8, -10.6, 6.8), 0.35, 0.2, LIGHTWOOD, (0, -1, 0), A.props)
    A.props.blob(W(9.0, -11.0, 0.9), 0.8, WINE)
    A.box(A.props, M, (9.0, -11.0, 0.9), (1.7, 0.4, 0.4), TRIM[0])
    pf = wf(-9.6, -10.35, 10.6)
    A.box(A.props, pf, (0, 0, 0), (3.6, 0.3, 1.5), OAK2, 0.06)
    A.box(A.props, pf, (0, -0.05, 0), (3.9, 0.3, 0.25), GOLD)
    A.box(A.props, pf, (-0.3, -0.2, 0), (1.0, 0.12, 1.0), TEAL[2], 0.0, Matrix.Rotation(PI / 4, 3, "Y"))
    A.box(A.props, pf, (0.75, -0.21, 0), (0.6, 0.12, 0.6), TEAL[2], 0.0, Matrix.Rotation(PI / 4, 3, "Y"))
    A.box(A.props, M, (-7.4, -11.3, 3.5), (0.4, 0.4, 7.0), OAK)
    A.box(A.props, M, (-7.4, -11.0, 6.8), (0.3, 1.2, 0.3), IRON)
    mana_lantern(M, -7.4, -10.6, 6.7, 0.6, hang=True)
    rune_plaque(wf(2.4, -9.6, 0), 0, 9.6, 3.0, 0.9)


# =========================================================================================================================
# #40 KEEPER'S COTTAGE: a squat thick-walled stone cottage on the Lighthouse rock, oak door and windows, a low tiled roof,
# and at its east end a round lantern tower whose glazed top holds a great mana crystal under a teal cone; inside a
# fireside room with a box bed and the keeper's round watch room in the tower
# =========================================================================================================================
def keeper():
    zb = house("KeeperCottage", 40, 4040)
    fl, WT = 0.6, 12.0
    OUT = rect(-9.8, -5.5, 5.0, 5.9)
    TX, TY, TR = 7.4, 0.2, 3.3
    OPEN = [((-1.5, -5.5), "tdoor", 4.6, fl, fl + 8.2 - 2.3, 0), ((-7.0, -5.5), "timber", 2.6, fl + 3.4, fl + 6.4, 0),
            ((3.0, -5.5), "timber", 2.4, fl + 3.4, fl + 6.4, 0), ((-9.8, -3.4), "timber", 2.2, fl + 3.6, fl + 6.4, 0),
            ((-6.0, 5.9), "timber", 2.4, fl + 3.6, fl + 6.4, 0), ((1.0, 5.9), "timber", 2.4, fl + 3.6, fl + 6.4, 0),
            ((5.0, TY), "tdoor", 3.6, fl, fl + 7.8 - 1.8, 0)]
    base(OUT, zb, fl, 0.6, 0.45, floor="flags")
    stone_walls(OUT, OPEN, fl - 0.36, WT, thick=1.0, big=3.0, colours=LIME + LIMED, qp=0.9, courses=(1.5, 1.75, 2.0))
    A.use("Stone_Walls")
    ring(A.stonework, OUT, -0.3, 0.85, WT, WT + 0.5, TRIM)
    lining(OUT, OPEN, fl, WT - 0.2, inset=0.7)
    door_open(-1.5, -4.8, 4.4, 7.6, fl)
    A.use("Stone_Base")
    A.box(A.stonework, M, (-1.5, -6.55, 0.08), (5.6, 0.9, 0.7), TRIM[0], 0.06)

    # -- the roof, the chimney, the vane
    A.roofing(M, -2.5, 0.25, WT + 0.5, 15.0, 11.5, 6.0, TERRA, "x", 0.3, 0.4, TRIM[1])
    rz = WT + 0.5 - 0.5 + 6.0
    rect_stack(-9.4, -0.9, -7.0, 1.9, WT - 1.0, rz + 1.4)
    sword_vane(-2.0, 0.25, rz + 0.5, 0.2)

    # -- the lantern tower: coursed round walls, slit windows, a gallery, the glazed lantern with its mana crystal
    A.use("Stone_Base")
    A.tube(A.stonework, M, TX, TY, zb, fl - 0.36, TR + 0.05, TR + 0.05, LIMED[0], 16)
    A.tube(A.stonework, M, TX, TY, fl - 0.7, fl, TR - 1.0, TR - 1.0, LIME[2], 16)
    TT = 18.0
    n = 12
    poly = [(TX + (TR - 0.8) * math.cos(2 * PI * (i + 0.5) / n), TY + (TR - 0.8) * math.sin(2 * PI * (i + 0.5) / n)) for i in range(n)]
    slits = {8: (6.0, 9.4), 10: (11.0, 14.4), 0: (6.0, 9.4), 2: (11.0, 14.4)}
    A.use("Stone_Walls")
    for i in range(n):
        if i in (4, 5, 6):
            continue
        F = Face(poly[i], poly[(i + 1) % n])
        hl = [(-0.45, 0.45, slits[i][0], slits[i][1])] if i in slits else []
        masonry(F.f, -F.L / 2 - 0.3, F.L / 2 + 0.3, fl - 0.36 + 0.05 * (i % 2), TT - 0.05 * (i % 2), hl, thick=1.0, big=2.4,
                courses=(1.5, 1.75, 2.0), colours=LIME + LIMED, out_max=0.12)
        if i in slits:
            A.box(A.glow, F.f, (0, -0.05, sum(slits[i]) / 2), (0.9, 0.1, slits[i][1] - slits[i][0]), GLOW)
            A.box(A.stonework, F.f, (0, -0.85, slits[i][0] - 0.25), (1.5, 0.9, 0.5), TRIM[1], 0.05)
            A.box(A.stonework, F.f, (0, -0.85, slits[i][1] + 0.25), (1.5, 0.9, 0.5), TRIM[0], 0.05)
    for i in (3, 7):
        F = Face(poly[i], poly[(i + 1) % n])
        masonry(F.f, -F.L / 2 - 0.3, F.L / 2 + 0.3, WT + 0.5, TT, (), thick=1.0, big=2.4, courses=(1.5, 1.75), colours=LIME + LIMED, out_max=0.12)
    A.tube(A.stonework, M, TX, TY, WT + 0.5, TT, TR - 1.2, TR - 1.2, CORE_C, 12)
    A.tube(A.stonework, M, TX, TY, TT, TT + 0.6, TR + 0.05, TR + 0.05, TRIM[0], 16)
    for k in range(10):
        t = 2 * PI * (k + 0.5) / 10
        A.box(A.stonework, M, (TX + math.cos(t) * (TR - 0.1), TY + math.sin(t) * (TR - 0.1), TT - 0.9), (0.9, 0.8, 1.0), TRIM[1], 0.05,
              Matrix.Rotation(t, 3, "Z"))
    for k in range(16):
        t = 2 * PI * k / 16
        A.box(A.R["Body_Frame"], M, (TX + math.cos(t) * (TR - 0.15), TY + math.sin(t) * (TR - 0.15), TT + 1.6), (0.3, 0.3, 2.0), IRON)
    annulus(A.R["Body_Frame"], TX, TY, TR - 0.4, TR + 0.05, TT + 2.6, TT + 2.9, IRON, 16)
    LZ0, LZ1 = TT + 0.6, TT + 5.0
    for k in range(6):
        t = 2 * PI * k / 6
        A.box(A.R["Body_Frame"], M, (TX + math.cos(t) * 2.2, TY + math.sin(t) * 2.2, (LZ0 + LZ1) / 2), (0.4, 0.4, LZ1 - LZ0), IRON)
        A.box(A.glow, M, (TX + math.cos(t + PI / 6) * 2.0, TY + math.sin(t + PI / 6) * 2.0, (LZ0 + LZ1) / 2 + 0.2), (2.0, 0.1, LZ1 - LZ0 - 1.4),
              GLOW, 0.0, Matrix.Rotation(t + PI / 6 + PI / 2, 3, "Z"))
    A.tube(A.R["Body_Frame"], M, TX, TY, LZ1 - 0.1, LZ1 + 0.4, 2.7, 2.7, IRON, 12)
    A.tube(A.props, M, TX, TY, LZ0, LZ0 + 0.9, 0.9, 0.7, GOLD, 10)
    crystal(A.glow, M, TX, TY, LZ0 + 2.3, 0.9, 1.4, MANA)
    for k in range(4):
        t = PI / 2 * k + 0.4
        crystal(A.glow, M, TX + math.cos(t) * 1.2, TY + math.sin(t) * 1.2, LZ0 + 1.3, 0.25, 0.45, MANA2)
    A.cone(M, TX, TY, LZ1 + 0.3, 2.9, 5.8, TEAL, 6, 17)

    # -- inside: the fireside, a box bed, the kitchen shelf, the keeper's watch room in the tower
    hearth(wf(-9.3, 0, fl, PI / 2), 0.5, 0, 6.0, 6.6, WT - 0.4 - fl)
    armchair(-5.6, -1.4, fl, -PI / 2, NAVY)
    rug(-4.6, -0.6, 5.0, 6.0, WINE)
    npc(-4.4, -2.6, fl)
    bed(-1.4, 2.75, fl, PI / 2, 4.2, 7.4, TEAL[2])
    A.box(A.R["Body_Interior"], M, (-1.4, 2.75, fl + 8.0), (8.0, 4.6, 0.4), OAK2)
    for x in (-5.3, 2.5):
        A.box(A.R["Body_Interior"], M, (x, 0.55, fl + 4.0), (0.45, 0.45, 8.0), OAK)
    chest(3.0, 3.6, fl, -PI / 2, 2.6, 1.6)
    kitchen(wf(0, -4.8, fl, PI), 4.4, 8.6, fl, False)
    shelf_rack(wf(-9.3, 0, fl, PI / 2), -3.8, 0.4 + 1.6, 4.6, 3, 1.0, 1.8, ("jar", "book"))
    for y in (-3.8, 0.0):
        mana_lantern(M, -2.0, y, WT - 0.4, 0.5, hang=True)
    A.box(A.R["Body_Interior"], M, (-2.0, 0.25, WT - 0.5), (13.6, 0.8, 0.8), OAK)
    # the watch room: a round table with the log book, two stools, a ladder to the lantern
    A.tube(A.R["Body_Interior"], M, TX, TY, WT - 0.6, WT - 0.1, TR - 0.95, TR - 0.95, OAK2, 16)
    g = A.piece("Counter")
    A.tube(g, M, TX - 0.3, TY - 0.2, fl, fl + 2.9, 0.35, 0.35, OAK, 8)
    A.tube(g, M, TX - 0.3, TY - 0.2, fl + 2.9, fl + 3.25, 1.2, 1.2, LIGHTWOOD, 14)
    A.box(A.props, M, (TX - 0.3, TY - 0.2, fl + 3.32), (1.2, 0.9, 0.12), LINEN)
    A.box(A.props, M, (TX - 0.3, TY - 0.6, fl + 3.4), (0.06, 0.06, 0.7), GOLD)
    stool(TX - 0.3, TY - 1.9, fl)
    npc(TX + 0.4, TY + 1.4, fl)
    lf = wf(TX + 2.0, TY, fl, PI / 2)
    for s in (-1, 1):
        A.box(A.props, lf, (s * 0.7, 0, (WT - 0.6 - fl) / 2), (0.25, 0.3, WT - 0.6 - fl), OAK)
    for k in range(int((WT - 1.6 - fl) / 1.1)):
        A.box(A.props, lf, (0, 0, 1.0 + k * 1.1), (1.4, 0.25, 0.2), OAK2)

    # -- outside: a lantern by the door, the rune plaque, flower boxes, crossed swords on the tower
    rune_plaque(wf(-1.5, -4.5, 0), 0, fl + 9.4, 3.6, 0.9)
    A.box(A.props, M, (2.0, -6.0, 8.4), (0.3, 1.0, 0.3), IRON)
    mana_lantern(M, 2.0, -6.3, 8.3, 0.55, hang=True)
    for x in (-7.0, 3.0):
        Ff = Face(OUT[0], OUT[1])
        flower_box(Ff.f, Ff.lx((x, -5.5)), fl + 2.5, 3.0, -0.2)
    Ft = Face(poly[8], poly[9])
    crossed_swords(Ft.f @ frame(0, -0.95, 0), 0, 0.0, 12.6, 2.6, NAVY)
