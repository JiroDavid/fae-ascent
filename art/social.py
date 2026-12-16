"""Social set of the City of Aster in TRUE WORLD COORDINATES: one FBX (out/social.fbx), insert at the world origin.
  #12 Silver Stag Tavern  - limestone ground storey with round-arched windows, jettied timber storey, a cross gable over the
                            door; inside a plank-floored hall with a long bar and stools, a hearth with the silver stag,
                            a stage corner, tables, and a stair up to three guest rooms off a corridor.
  #17 Wayfarer's Inn      - rusticated stone with square stone-cross windows, twin front gables, a teal-capped corner turret
                            and a porch; inside a flagstone common room that rises two storeys at the front with a gallery,
                            a reception desk, an inglenook hearth, a serving counter and four bedrooms off the gallery.
  #18 General Store       - fine ashlar with a timber shopfront and teal awnings, a street gable with a hoist beam; inside
                            counters, shelves of goods, a display island and a back store room.
Local frames: origin at each plot centre on its floor, front door towards local -Y (plots.json yaw).
Mesh names (prefix Tavern_, Inn_, Store_):
  _Stone_*, _Body_*            collide       walls, floors, decks, stairs, partitions, tables, beds
  _Roof*, _Props*, _Glow*       no collide    _Props_*_Banner are flat emblem banners
  _Seat_<n>                     sit spots (whole chair, stool or bench; seat top 2.2 above its floor)
  _Counter_<n>                  counters and bars
  _NPC_<n>                      0.5 stud markers where NPCs stand (hide, no collide)"""
ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\social_kit.py").read(), globals())
rng.seed(1217)


# ======================================================================================================================
# #12 Silver Stag Tavern
# ======================================================================================================================
def tavern():
    global A, M
    A = Bldg("Tavern")
    M = plot_frame(12)
    FL, TOP, UF = 1.0, 17.0, 17.6
    OUT = rect(-29, -16, 29, 20)
    OPEN = [((0, -16), "door", 6.0, 1.02, 9.77),
            ((-10, -16), "arch", 5.0, 4.52, 11.02), ((10, -16), "arch", 5.0, 4.52, 11.02),
            ((-21, -16), "arch", 5.0, 4.52, 11.02), ((21, -16), "arch", 5.0, 4.52, 11.02),
            ((29, 3), "arch", 4.4, 4.52, 11.02), ((29, 14), "arch", 4.4, 5.02, 11.52),
            ((-18, 20), "arch", 4.0, 5.02, 11.52), ((-5, 20), "small", 3.4, 10.02, 13.02), ((5, 20), "small", 3.4, 10.02, 13.02),
            ((-29, -9), "small", 3.4, 10.02, 13.02), ((-29, 17), "arch", 4.0, 5.02, 11.52)]
    stone_storey(OUT, OPEN, TOP)

    # -- ground floor shell ------------------------------------------------------------------------------------------
    A.use("Stone_Base", "Body_Interior")
    linings(OUT, OPEN, 0.75, 16.6)
    ring(A.body, offset(OUT, -0.7), -0.45, 0.0, 15.6, 16.3, [TRIM[0]])
    planks([(-22.3, -15.3, 28.3, 19.3), (-28.3, -15.3, -22.3, -12.3), (-28.3, 14.3, -22.3, 19.3)], FL)
    A.box(A.stonework, M, (0, -16.6, 0.79), (6.0, 2.6, 0.38), TRIM[1])
    for x0, y0, x1, y1 in ((-22.3, -18, 31, 22), (-31, 14.3, -22.3, 22), (-31, -18, -28.3, 14.3), (-28.3, -18, -22.3, -15.3)):
        A.box(A.body, M, ((x0 + x1) / 2, (y0 + y1) / 2, 16.8), (x1 - x0, y1 - y0, 1.0), OAK2)
    for x in (-16, -8, 0, 8, 16, 24):
        A.box(A.body, M, (x, 2.0, 15.775), (1.0, 35.2, 1.15), OAK)
    for y in (-4, 9):
        A.box(A.body, M, (3.3, y, 15.825), (50.6, 1.1, 1.15), OAK2)
    A.box(A.body, M, (-21.8, -0.5, 15.8), (1.0, 29.6, 1.1), OAK)
    holes_s = [(-12.65, -7.35), (7.35, 12.65), (-23.65, -18.35), (18.35, 23.65), (-5, 5)]
    for x in (-16, -8, 0, 8, 16, 24):
        for y, s in ((-14.95, 1), (18.95, -1)):
            if y < 0 and any(a - 0.6 < x < b + 0.6 for a, b in holes_s):
                continue
            if y > 0 and (-12.5 < x < 12.5 or x > 16):
                continue
            A.box(A.body, M, (x, y, 8.1), (0.8, 0.7, 14.2), OAK)
            A.beam(M, (x, y, 12.6), (x, y + s * 2.6, 15.25), 0.55, 0.55, OAK2, (1, 0, 0), A.body)

    # -- stair up the west wall, the hall's ceiling and lights ---------------------------------------------------------
    stair(-28.3, -22.3, -12.3, 14.3, FL, UF, 14, rail_side=-22.6)
    for k in range(5):
        A.box(A.body, M, (-22.15, -9.8 + k * 5.2, 3.2), (0.3, 3.8, 3.4), LIGHTWOOD)
    for x, y in ((-13.5, -4), (11.5, -4)):
        chandelier(x, y, 11.2, 2.7, 10, 15.25)
    for x in (-5, 5):
        lantern(M, x, 9, 13.4, 0.9)
        A.box(A.props, M, (x, 9, 14.35), (0.2, 0.2, 0.9), IRON)

    # -- the bar, back counter, casks and shelves --------------------------------------------------------------------------
    g = A.piece("Counter")
    A.box(g, M, (0, 10.75, 2.6), (18, 2.1, 3.2), OAK2)
    A.box(g, M, (0, 10.75, 4.42), (18.8, 2.9, 0.44), LIGHTWOOD)
    A.box(g, M, (0, 10.0, 1.27), (18.3, 0.9, 0.64), OAK)
    for k in range(6):
        A.box(g, M, (-7.5 + k * 3.0, 9.62, 2.75), (2.3, 0.2, 2.0), LIGHTWOOD)
    A.beam(M, (-8.6, 9.0, 1.9), (8.6, 9.0, 1.9), 0.25, 0.25, GOLD, (0, -1, 0), A.props)
    for x in (-8, 0, 8):
        A.box(A.props, M, (x, 9.35, 1.9), (0.2, 0.7, 0.2), IRON)
    for k in range(6):
        stool(-7.5 + k * 3.0, 7.4, FL, OAK2)
    for x in (-6.5, -2, 3.5, 7):
        A.tube(A.props, M, x, 10.8, 4.64, 5.6, 0.34, 0.3, rng.choice((LIGHTWOOD, SILVER[1])), 8)
    g = A.piece("Counter")
    A.box(g, M, (0, 17.7, 2.55), (24, 1.8, 3.1), OAK2)
    A.box(g, M, (0, 17.6, 4.3), (24.6, 2.2, 0.4), LIGHTWOOD)
    for x in (-8, 0, 8):
        bf = M @ frame(x, 17.6, 4.5)
        A.beam(bf, (-1.6, 0, 1.4), (1.6, 0, 1.4), 2.6, 2.6, LIGHTWOOD, (0, 0, 1), A.props)
        for dx in (-1.0, 1.0):
            A.tube(A.props, bf, dx, 0, 1.4 - 1.3, 1.4 - 0.6, 0.18, 0.18, IRON, 6)
            A.box(A.props, bf, (dx * 1.6, 0, 1.4), (0.2, 2.1, 2.1), IRON)
        A.box(A.props, bf, (0, -1.4, 1.0), (0.3, 0.6, 0.3), GOLD)
        A.box(A.props, bf, (0, -1.6, 0.6), (0.2, 0.2, 0.7), GOLD)
    fw = M @ frame(0, 19.3, 0, PI)
    shelf_unit(fw, 0, 22, 4.9, 4.9, 1.2, 2, "bottle")
    A.box(A.props, M, (0, 10.75, 11.0), (16, 0.5, 0.5), OAK)
    for x in (-7.6, 7.6):
        A.box(A.props, M, (x, 10.75, 13.2), (0.2, 0.2, 4.0), IRON)
    for k in range(12):
        x = -7.0 + k * 1.27
        A.box(A.props, M, (x, 10.75, 10.5), (0.1, 0.1, 0.5), IRON)
        A.tube(A.props, M, x, 10.75, 9.2, 10.2, 0.35, 0.33, rng.choice((LIGHTWOOD, SILVER[0], TRIM[1])), 8)
    for k in range(26):
        A.props.blob(M @ Vector((-12 + k * 0.95, 9.0 + rng.uniform(-0.3, 0.3), 14.8 - math.sin(k / 25 * PI * 2) ** 2 * 1.2)),
                     rng.uniform(0.4, 0.6), rng.choice(LEAF + [hexc("B9C46A")]), 0.9)
    for x, y in ((-11.5, 14.6), (11.5, 14.6), (-12.0, 17.8)):
        barrel_at(x, y, FL, 1.2, 3.0)
    for x, y in ((-26.8, 16.2), (-23.8, 16.2), (-25.3, 18.3)):
        barrel_at(x, y, FL, 1.25, 3.0)
    A.box(A.props, M, (15, 19.0, 8.5), (3.8, 0.4, 3.4), OAK)
    A.box(A.props, M, (15, 18.75, 8.5), (3.2, 0.12, 2.8), IRON)
    for k in range(4):
        A.box(A.props, M, (15 + rng.uniform(-0.6, 0.6), 18.65, 9.5 - k * 0.6), (rng.uniform(1.2, 2.4), 0.06, 0.15), TRIM[0])

    # -- the stage in the north-east corner ---------------------------------------------------------------------------------
    A.box(A.body, M, (22.65, 14.15, 1.45), (11.3, 10.3, 1.4), OAK2)
    planks([(17.05, 9.05, 28.25, 19.25)], 2.4, along="y")
    A.box(A.body, M, (22.65, 8.3, 1.2), (10.3, 1.4, 1.0), LIGHTWOOD)
    for k in range(9):
        x = 17.8 + k * 1.2
        A.box(A.props, M, (x, 18.95, 8.4), (1.0, 0.3 + 0.12 * (k % 2), 12.0), WINE)
    A.box(A.props, M, (22.65, 18.75, 14.6), (11.4, 0.6, 1.0), GOLD)
    for x in (18.5, 22.65, 26.8):
        A.box(A.props, M, (x, 9.6, 2.65), (0.9, 0.5, 0.5), IRON)
        A.box(A.glow, M, (x, 9.6, 3.2), (0.6, 0.4, 0.6), GLOW)
    stool(22.6, 14.5, 2.4, LIGHTWOOD)
    A.tube(A.props, M, 25.8, 15.6, 2.4, 4.0, 1.0, 1.0, WINE, 12)
    A.tube(A.props, M, 25.8, 15.6, 4.0, 4.15, 1.0, 1.0, LINEN[0], 12)
    lf = M @ frame(19.6, 17.2, 2.4, 0.3)
    A.box(A.props, lf, (0, 0, 1.0), (1.4, 0.5, 2.0), LIGHTWOOD, 0.0, Matrix.Rotation(0.2, 3, "Y"))
    A.box(A.props, lf, (0.5, 0, 3.0), (0.3, 0.3, 2.8), OAK, 0.0, Matrix.Rotation(0.2, 3, "Y"))
    A.bunting(M @ frame(22.65, 9.0, 0) @ Matrix.Rotation(PI, 4, "Z"), -5.5, 5.5, 14.2, 9)
    npc(22.6, 12.0, 2.4)

    # -- the hearth with the silver stag ---------------------------------------------------------------------------------
    A.use("Stone_Walls")
    s = A.stonework
    for y0, y1 in ((-15.3, -12.0), (-6.0, -3.0)):
        A.box(s, M, (26.8, (y0 + y1) / 2, 3.975), (3.0, y1 - y0, 6.45), LIME[0])
    A.box(s, M, (26.8, -9.15, 11.75), (3.0, 12.3, 9.1), LIME[2])
    A.box(s, M, (27.8, -9.0, 3.975), (1.0, 6.0, 6.45), IRON)
    for k in range(3):
        for y0, y1 in ((-15.2, -12.1), (-5.9, -3.1)):
            A.box(s, M, (25.15, (y0 + y1) / 2 + rng.uniform(-0.1, 0.1), 1.6 + k * 2.0), (0.4, y1 - y0 - 0.25, 1.75), rng.choice(TRIM + LIMED), 0.1)
    for k in range(7):
        t = PI * (k + 0.5) / 7
        A.box(s, M, (25.1, -9.0 + math.cos(t) * 3.6, 7.0 + math.sin(t) * 1.2), (0.5, 1.4, 1.2), rng.choice(TRIM), 0.1)
    A.box(A.body, M, (24.7, -9.15, 8.3), (1.5, 12.8, 0.55), OAK)
    for y in (-14.4, -3.9):
        A.box(A.body, M, (25.0, y, 7.65), (0.9, 0.8, 0.8), OAK2)
    A.box(s, M, (25.7, -9.0, 0.97), (5.1, 9.6, 0.45), LIMED[0])
    for y, k in ((-10.2, 0), (-7.8, 1), (-9.0, 2)):
        A.beam(M, (26.0, y, 1.6 + 0.5 * (k == 2)), (27.4, y + 0.4, 1.6 + 0.5 * (k == 2)), 0.6, 0.6, LIGHTWOOD, (0, 0, 1), A.props)
    for k in range(5):
        A.box(A.glow, M, (26.7 + rng.uniform(-0.3, 0.3), -9.0 + (k - 2) * 0.8, 2.6 + rng.uniform(0, 0.6)), (0.5, 0.5, 1.2 + rng.uniform(0, 0.8)), GLOW)
    for y in (-11.2, -6.8):
        A.box(A.props, M, (25.6, y, 1.9), (0.3, 0.3, 1.6), IRON)
    hf = M @ frame(25.3, -9.15, 0, PI / 2)
    extrude(A.props, hf, [(-1.6, 9.2), (1.6, 9.2), (1.8, 11.6), (0, 12.4), (-1.8, 11.6)], "y", -0.02, 0.3, OAK)
    A.box(A.props, hf, (0, 0.8, 10.7), (1.1, 1.1, 1.6), SILVER[0])
    A.box(A.props, hf, (0, 1.6, 10.2), (0.9, 1.5, 0.9), SILVER[0], 0.0, Matrix.Rotation(0.5, 3, "X"))
    A.box(A.props, hf, (0, 2.35, 9.85), (0.6, 0.8, 0.55), SILVER[1])
    for sx in (-1, 1):
        A.box(A.props, hf, (sx * 0.45, 1.85, 10.55), (0.16, 0.12, 0.16), IRON)
        A.box(A.props, hf, (sx * 0.8, 1.0, 11.35), (0.7, 0.2, 0.35), SILVER[1], 0.0, Matrix.Rotation(sx * 0.5, 3, "Y"))
        A.beam(hf, (sx * 0.35, 0.9, 11.4), (sx * 1.5, 1.1, 13.5), 0.28, 0.28, SILVER[0], (0, -1, 0), A.props)
        A.beam(hf, (sx * 1.5, 1.1, 13.5), (sx * 2.4, 1.2, 14.8), 0.24, 0.24, SILVER[0], (0, -1, 0), A.props)
        for t0, t1 in (((sx * 1.0, 12.6), (sx * 1.9, 13.0)), ((sx * 1.4, 13.3), (sx * 1.2, 14.6)), ((sx * 1.9, 14.1), (sx * 2.8, 14.2))):
            A.beam(hf, (t0[0], 1.1, t0[1]), (t1[0], 1.15, t1[1]), 0.2, 0.2, SILVER[1], (0, -1, 0), A.props)
    for k in range(3):
        A.tube(A.props, M, 24.4, -13.5 + k * 1.0, 8.58, 9.0 + 0.3 * k, 0.3, 0.3, rng.choice((GOLD, SILVER[1], TRIM[0])), 8)
    for k in range(6):
        A.beam(M @ frame(24.0, -1.6 + (k % 3) * 0.9, 1.4 + (k // 3) * 0.85), (-0.5, -0.0, 0), (0.5, 0, 0), 0.8, 0.8, LIGHTWOOD if k % 2 else OAK2, (0, 0, 1), A.props)
    A.use("Stone_Base", "Body_Interior")
    rug(21.2, -9.0, 6.4, 9.0, FL, WINE, GOLD)
    for y in (-11.8, -6.2):
        chair(20.4, y, PI / 2, FL, WINE, arms=True, cushion=hexc("A8423F"), wide=2.3)
    side_table(20.2, -9.0, FL)

    # -- tables ---------------------------------------------------------------------------------------------------------------
    table(-13.5, -7.4, 0, FL, 4.0, 7.8)
    for x in (-16.9, -10.1):
        for y in (-9.35, -5.45):
            bench(x, y, PI / 2, FL, 3.7)
    round_table(-14.0, 3.5, FL, 2.0)
    for k in range(4):
        t = PI / 4 + k * PI / 2
        chair(-14.0 + math.cos(t) * 3.3, 3.5 + math.sin(t) * 3.3, t - PI / 2, FL)
    round_table(10.0, -8.5, FL, 1.9)
    for k in range(4):
        t = k * PI / 2
        stool(10.0 + math.cos(t) * 3.0, -8.5 + math.sin(t) * 3.0, FL)
    round_table(13.0, 2.6, FL, 2.0)
    for k in range(4):
        t = PI / 4 + k * PI / 2
        chair(13.0 + math.cos(t) * 3.3, 2.6 + math.sin(t) * 3.3, t - PI / 2, FL)
    bench(27.1, 3.0, PI / 2, FL, 5.4)
    rug(0, -6.0, 5.2, 16.0, FL, hexc("7E3B2C"), GOLD)

    # -- walls: sconces, shields, pictures, coat pegs -----------------------------------------------------------------------
    sf = Face(OUT[0], OUT[1]).f
    for x in (-15.5, 4.6, 15.5, -4.6):
        sconce(sf, x, 9.0, 0.7)
    ef = Face(OUT[1], OUT[2]).f
    sconce(ef, -8.5, 9.0, 0.7)
    nf = Face(OUT[2], OUT[3]).f
    for x in (-11.5, 11.5):
        sconce(nf, x, 9.5, 0.7)
    for x, c in ((-15.5, NAVY), (15.5, WINE)):
        bf = sf @ frame(x, 0.9, 0)
        extrude(A.props, bf, [(-1.2, 13.2), (1.2, 13.2), (1.2, 11.6), (0, 10.4), (-1.2, 11.6)], "y", 0.0, 0.25, c)
        extrude(A.props, bf, star(0, 12.0, 0.6, 0.25, 5), "y", 0.25, 0.35, GOLD)
        for sx in (-1, 1):
            A.box(A.props, bf, (0, 0.45, 11.8), (0.25, 0.12, 4.6), IRON, 0.0, Matrix.Rotation(sx * PI / 4, 3, "Y"))
    painting(sf, 25.6, 8.5, 3.0, 2.4, 0.7)
    for k in range(4):
        A.box(A.props, sf, (5.4 + k * 0.7, 1.05, 7.5), (0.2, 0.7, 0.2), OAK)
    npc(0, 14.6, FL)
    npc(7.0, 14.6, FL)
    npc(5.8, -12.4, FL)
    npc(-9.2, 0.8, FL)

    # -- upper floor: stairwell, corridor and three rooms ---------------------------------------------------------------
    A.use("Stone_Walls", "Body_Upper")
    Z2, H2 = 17.4, 13.0
    Z3 = Z2 + H2
    CEIL2 = Z3 - 0.8
    blockers = [(-31, -18, -28.3, 14.3), (-28.3, -18, -22.3, -15.3), (27, -15, 31, -5),
                (-22.3, -18, -21.5, 13.1), (-4.3, -18, -3.5, 13.1), (13.2, -18, 14.0, 13.1)]
    hollow_upper(0, 2, Z2, 64, 42, H2, {"f": "wbwwxwbww", "b": "wbwxwxwbw", "l": "wbxbw", "r": "bxwww"},
                 PLASTERS[0], hexc(CITY_TIMBER_DARK[0]), True, 17.3, blockers)
    A.use("Stone_Base", "Body_Interior")
    for x0, y0, x1, y1 in ((-31, -18, -28.3, 14.3), (-28.3, -18, -22.3, -15.3)):
        A.box(A.body, M, ((x0 + x1) / 2, (y0 + y1) / 2, (17.3 + CEIL2) / 2), (x1 - x0, y1 - y0, CEIL2 - 17.3), PLASTER_IN)
    A.box(A.body, M, (0, 2, CEIL2 + 0.4), (62, 40, 0.8), OAK2)
    planks([(-22.3, -18, 31, 22), (-28.3, 14.3, -22.3, 22), (-31, 14.3, -28.3, 22)], UF, along="y")
    for y in (-8.0, 3.0, 18.0):
        A.box(A.body, M, (0, y, CEIL2 - 0.35), (62, 0.9, 0.8), OAK)
    partition(-22.3, 13.1, 31, 13.9, UF, CEIL2, [(-13, 5.6, 9.6), (4.8, 5.6, 9.6), (22.5, 5.6, 9.6)])
    for x0 in (-22.3, -4.3, 13.2):
        partition(x0, -18, x0 + 0.8, 13.1, UF, CEIL2)
    A.use("Stone_Walls")
    A.box(A.stonework, M, (29.0, -10.0, (17.3 + CEIL2) / 2), (4.0, 10.0, CEIL2 - 17.3), LIME[1])
    A.box(A.stonework, M, (26.85, -10.0, 26.5), (0.4, 10.4, 0.6), TRIM[0])
    A.use("Stone_Base", "Body_Interior")
    for x, sx in ((-13, 1), (4.8, 1), (22.5, -1)):
        A.box(A.body, M, (x + sx * 2.5, 11.4, UF + 4.6), (0.35, 2.8, 9.2), OAK2)
    # corridor
    rug(4.0, 17.95, 46.0, 4.4, UF, NAVY, GOLD)
    bench(-15.0, 21.0, 0, UF, 5.0, back=True)
    for x in (-5, 13, 27):
        sconce(M @ frame(0, 22, 0, PI), -x, UF + 7.5, 0.0)
    for x in (-4.0, 9.5):
        painting(M @ frame(0, 13.9, 0), x, UF + 6.5, 3.4, 2.6, 0.0)
    A.box(A.props, M, (28.5, 20.5, UF + 0.9), (1.8, 1.8, 1.8), TERRA[3])
    for k in range(6):
        A.props.blob(M @ Vector((28.5 + rng.uniform(-0.6, 0.6), 20.5 + rng.uniform(-0.6, 0.6), UF + 2.6 + rng.uniform(0, 1.6))), 0.7, rng.choice(LEAF), 0.9)
    npc(0, 18.0, UF)
    # room 1: a single traveller's room
    bed(-17.2, -3.0, PI / 2, UF, 4.6, 7.6, WINE)
    side_table(-19.9, 1.2, UF)
    side_table(-19.9, -7.2, UF, candle=False)
    chest(-12.3, -3.0, PI / 2, UF)
    wardrobe(-9.0, -16.7, PI, UF)
    table(-8.5, 11.3, 0, UF, 4.4, 2.2, goods=False)
    chair(-8.5, 9.0, PI, UF)
    rug(-14.0, -3.0, 9.0, 11.0, UF, hexc("4C6A8E"), GOLD)
    lantern(M, -13.0, 2.0, CEIL2 - 0.4, 0.8)
    # room 2: a private dining room
    round_table(4.8, -3.0, UF, 2.4)
    for k in range(4):
        t = k * PI / 2
        chair(4.8 + math.cos(t) * 3.6, -3.0 + math.sin(t) * 3.6, t - PI / 2, UF, cushion=WINE)
    g = A.R["Body_Interior"]
    A.box(g, M, (4.8, -16.6, UF + 1.8), (8.0, 1.8, 3.6), OAK2)
    A.box(g, M, (4.8, -16.6, UF + 3.75), (8.6, 2.1, 0.3), LIGHTWOOD)
    for x in (2.4, 4.8, 7.2):
        A.tube(A.props, M, x, -16.6, UF + 3.9, UF + 4.9, 0.35, 0.3, rng.choice(GLASSB), 8)
    painting(M @ frame(4.8, -18, 0), 0, UF + 7.5, 5.0, 3.2, 0.0)
    rug(4.8, -3.0, 10.5, 10.5, UF, WINE, GOLD)
    chandelier(4.8, -3.0, UF + 8.2, 1.8, 6, CEIL2)
    # room 3: the best room by the chimney
    bed(20.5, -13.7, PI, UF, 5.6, 7.6, NAVY)
    side_table(16.3, -16.0, UF)
    chest(20.5, -8.0, PI, UF)
    wardrobe(15.2, 4.0, -PI / 2, UF)
    table(25.5, 6.0, 0, UF, 3.4, 3.4, goods=False)
    chair(25.5, 3.4, 0, UF, cushion=NAVY)
    rug(21.0, -2.0, 9.0, 9.0, UF, hexc("5E7F4E"), GOLD)
    lantern(M, 22.0, 0.0, CEIL2 - 0.4, 0.8)

    # -- roofs, chimneys, the cross gable over the door -------------------------------------------------------------------
    A.use("Stone_Walls", "Body_Upper")
    A.roofing(M, 0, 2, Z3, 64, 42, 15.0, TERRA, "x", 1.6, 0.5, PLASTERS[1])
    A.roofing(M, 0, -10.0, Z3, 16, 18, 12.0, TERRA[2:] + TERRA[:2], "y", 1.0, 0.6, PLASTERS[0])
    A.gable_front(M, 0, -19.0, Z3, 16, 12.0, 1)
    for x in (-20.0, 20.0):
        A.dormer(M, x, -14.5, Z3 + 3.6, TERRA)
    for x in (-8.0, 10.0):
        A.dormer(M, x, 18.0, Z3 + 3.6, TERRA, PI)
    A.use("Props")
    A.stack(M, 28.5, -10.0, Z3 - 0.4, 45.5, 3.6)
    A.stack(M, -20.0, 15.0, Z3 - 0.4, 43.5, 3.2)

    # -- outside: steps, sign, lamps, benches, planters ---------------------------------------------------------------------
    A.use("Stone_Base", "Body_Upper")
    A.box(A.stonework, M, (0, -19.15, 0.175), (13.0, 3.7, 1.55), TRIM[1], 0.1)
    A.box(A.stonework, M, (0, -21.9, -0.11), (15.0, 2.2, 1.18), LIMED[2], 0.1)
    for s in (-1, 1):
        x = s * 9.2
        A.box(A.stonework, M, (x, -22.0, -0.1), (2.8, 2.6, 0.8), LIMED[0], 0.1)
        A.box(A.stonework, M, (x, -22.0, 1.85), (2.2, 2.2, 3.1), LIME[2], 0.15)
        A.box(A.stonework, M, (x, -22.0, 3.65), (2.8, 2.8, 0.5), TRIM[0], 0.12)
        A.box(A.props, M, (x, -22.0, 5.75), (0.45, 0.45, 3.7), IRON)
        lantern(M, x, -22.0, 10.4, 1.0)
        bench(s * 15.5, -19.8, 0, 0.0, 5.0, back=True)
        for xx in (s * 10.0, s * 21.0):
            A.box(A.stonework, M, (xx, -19.5, 0.9), (4.8, 1.9, 1.8), LIME[3], 0.15)
            A.box(A.props, M, (xx, -19.5, 1.92), (4.2, 1.3, 0.3), hexc("6B4A33"))
            for i in range(8):
                A.props.blob(M @ Vector((xx - 1.9 + i * 0.55, -19.5 + rng.uniform(-0.3, 0.3), 2.35)), rng.uniform(0.45, 0.7), rng.choice(LEAF), 0.8)
                if i % 2 == 0:
                    A.props.blob(M @ Vector((xx - 1.7 + i * 0.55, -19.8, 2.9)), 0.3, rng.choice(FLOWER))
    # the hanging sign: a navy board with the silver stag
    sgf = Face(OUT[0], OUT[1]).f
    A.box(A.props, sgf, (-6.3, -2.2, 14.6), (0.9, 0.6, 2.6), IRON)
    A.beam(sgf, (-6.3, -2.2, 15.6), (-6.3, -7.4, 15.6), 0.35, 0.35, IRON, (1, 0, 0), A.props)
    A.beam(sgf, (-6.3, -2.2, 13.6), (-6.3, -5.4, 15.5), 0.25, 0.25, IRON, (1, 0, 0), A.props)
    for dy in (-5.2, -7.0):
        A.box(A.props, sgf, (-6.3, dy, 15.0), (0.12, 0.12, 1.2), IRON)
    sb = sgf @ frame(-6.3, -6.1, 0, PI / 2)
    A.box(A.props, sb, (0, 0, 12.6), (3.6, 0.36, 3.2), OAK, 0.08)
    A.box(A.props, sb, (0, 0, 12.6), (3.0, 0.5, 2.6), NAVY)
    for side in (-1, 1):
        y = side * 0.3
        extrude(A.props, sb, [(-0.9, 11.6), (0.6, 11.6), (0.9, 12.2), (0.7, 12.9), (1.1, 13.2), (0.8, 13.5), (0.4, 13.0), (-0.5, 12.9), (-0.9, 12.3)],
                "y", y - 0.05 * (side < 0) - 0.02, y + 0.05 * (side > 0) + 0.02, SILVER[0])
        for a, b in (((0.6, 13.3), (0.2, 14.2)), ((0.9, 13.4), (1.4, 14.1)), ((0.3, 13.8), (-0.2, 14.0))):
            A.beam(sb, (a[0], y, a[1]), (b[0], y, b[1]), 0.15, 0.12, SILVER[1], (0, side, 0), A.props)
    for f in (Face(OUT[3], OUT[0]).f, Face(OUT[1], OUT[2]).f):
        sconce(f @ frame(0, -1.95, 0) @ Matrix.Rotation(PI, 4, "Z"), -6.0, 9.5)
    wall_lantern(Face(OUT[0], OUT[1]).f, 15.5, 9.5)
    wall_lantern(Face(OUT[0], OUT[1]).f, -15.5, 9.5)
    barrel_at(26.5, -21.0, 0.0, 1.4, 3.4)
    barrel_at(29.4, -20.6, 0.0, 1.3, 3.2)
    crate_at(27.8, -23.6, 0.0, 2.4)
    A.ivy(Face(OUT[3], OUT[0]).f @ frame(0, -1.4, 0), -4.0, 1.0, 6.0, 14.0, 40)
    A.ivy(Face(OUT[2], OUT[3]).f @ frame(0, -1.4, 0), 20.0, 1.0, 4.0, 13.0, 30)
    banner("Front", M, 0, -20.1, Z3 - 1.2, 4.0, 8.5)
    return A


# ======================================================================================================================
# #17 Wayfarer's Inn
# ======================================================================================================================
def inn_dress(F, o, x):
    return False


def inn():
    global A, M
    A = Bldg("Inn")
    M = plot_frame(17)
    FL, TOP, UF = 1.0, 16.6, 17.2
    OUT = rect(-35, -15, 35, 19)
    OPEN = [((12, -15), "rdoor", 7.0, 1.02, 11.52)] + \
           [((x, -15), "rect", 4.4, 4.02, 12.02) for x in (-27, -16.6, -6.2, 2.0, 22.0)] + \
           [((-35, -7.5), "rect", 4.4, 4.02, 12.02), ((35, -8.5), "rect", 3.6, 4.02, 12.02)] + \
           [((x, 19), "rect", 4.0, 5.02, 12.02) for x in (-27, -12, 3, 20)]
    stone_storey(OUT, OPEN, TOP, big=4.6, courses=(2.0, 2.25, 2.5, 2.75), rough=0.55, quoin=(3.4, 2.4))

    A.use("Stone_Base", "Body_Interior")
    linings(OUT, OPEN, 0.75, 16.2, wains=(4.4, OAK, OAK2, LIGHTWOOD))
    flags([(-34.3, -14.3, 28.6, 18.3), (28.6, -14.3, 34.3, -6.2)], FL, LIMED + LIME[3:4])
    A.box(A.stonework, M, (12, -15.6, 0.79), (7.0, 2.6, 0.38), TRIM[1])
    # decks: rooms and gallery, the connector and the landing; ledges where the front rises two storeys
    for x0, y0, x1, y1 in ((-37, -3.5, 28.6, 21), (21, -6.2, 28.6, -3.5), (21, -17, 37, -6.2)):
        A.box(A.body, M, ((x0 + x1) / 2, (y0 + y1) / 2, 16.4), (x1 - x0, y1 - y0, 1.0), OAK2)
    A.box(A.body, M, (-8.0, -15.6, 16.55), (58, 2.8, 0.7), OAK)
    A.box(A.body, M, (-35.6, -8.85, 16.55), (2.8, 10.7, 0.7), OAK)
    for x in range(-31, 20, 5):
        A.tube(A.props, M, x + 0.5, -14.9, 16.9, 17.05, 0.9, 0.9, rng.choice((TRIM[0], LINEN[0])), 10)
        A.tube(A.props, M, x + 2.8, -15.2, 16.9, 18.2, 0.6, 0.45, rng.choice((TERRA[1], TERRA[3], LIGHTWOOD)), 8)
    A.box(A.body, M, (-6.65, -3.5, 15.525), (56.3, 1.1, 1.05), OAK)
    A.box(A.body, M, (21.0, -9.4, 15.475), (1.1, 11.8, 1.05), OAK)
    for y in (3, 10, 17):
        A.box(A.body, M, (-2.85, y, 15.5), (63.1, 0.9, 0.95), OAK2)
    A.box(A.body, M, (27.65, -10.5, 15.5), (13.3, 0.9, 0.95), OAK2)
    for x in (-27, -16, -5, 6, 17, 21):
        A.box(A.body, M, (x, -3.5 if x != 21 else -3.55, 7.975), (1.2, 1.2, 14.05), OAK)
        A.box(A.body, M, (x, -3.5, 1.3), (1.7, 1.7, 0.6), LIME[0])
        for s in ((-1, 1) if x != 21 else (-1,)):
            A.beam(M, (x, -3.5, 11.6), (x + s * 2.8, -3.5, 14.95), 0.55, 0.55, OAK2, (0, 1, 0), A.body)
    A.box(A.body, M, (21.0, -14.0, 7.975), (1.2, 0.6, 14.05), OAK)

    # -- stair up the east wall to the landing over the reception ---------------------------------------------------------
    stair(28.6, 34.3, 14.0, -6.2, FL, UF, 14, rail_side=28.95, rail_from=4)
    for k in range(5):
        A.box(A.body, M, (28.45, 11.0 - k * 4.4, 2.8), (0.3, 3.4, 3.0), LIGHTWOOD)
    # key board on the stair side behind the desk
    A.box(A.props, M, (28.4, -1.5, 7.0), (0.4, 5.6, 4.6), OAK)
    for i in range(5):
        for j in range(3):
            A.box(A.props, M, (28.15, -3.6 + i * 1.05, 5.6 + j * 1.35), (0.12, 0.2, 0.2), GOLD)
            A.box(A.props, M, (28.05, -3.6 + i * 1.05, 5.1 + j * 1.35), (0.1, 0.35, 0.6), rng.choice((TRIM[0], LINEN[1], GOLD)))

    # -- reception desk -----------------------------------------------------------------------------------------------------
    g = A.piece("Counter")
    A.box(g, M, (20.4, -5.65, 2.5), (1.6, 9.3, 3.0), OAK2)
    A.box(g, M, (20.4, -5.65, 4.2), (2.4, 9.9, 0.4), LIGHTWOOD)
    for k in range(4):
        A.box(g, M, (19.52, -9.0 + k * 2.2, 2.6), (0.2, 1.7, 2.0), OAK)
    A.box(A.props, M, (20.4, -4.0, 4.5), (1.4, 2.0, 0.2), WINE)
    A.box(A.props, M, (20.4, -4.0, 4.65), (1.3, 1.85, 0.1), PAPER[0])
    A.tube(A.props, M, 20.3, -8.6, 4.4, 4.95, 0.45, 0.2, GOLD, 10)
    A.tube(A.props, M, 20.5, -1.9, 4.4, 4.6, 0.35, 0.35, GOLD, 8)
    A.box(A.glow, M, (20.5, -1.9, 5.05), (0.25, 0.25, 0.8), GLOW)
    stool(23.4, -5.6, FL, OAK2)
    npc(23.6, -7.8, FL)
    A.box(A.body, M, (33.4, -12.8, 7.0), (1.4, 2.6, 12.0), OAK2)
    A.tube(A.props, M, 32.65, -12.8, 10.0, 10.3, 0.9, 0.9, GOLD, 12)
    A.box(A.props, M, (32.7, -12.8, 10.15), (0.1, 1.2, 0.12), IRON)
    chest(30.5, -12.6, PI / 2, FL, 2.8)
    crate_at(26.5, -13.0, FL, 2.0)

    # -- inglenook hearth on the west wall -----------------------------------------------------------------------------------
    A.use("Stone_Walls")
    s = A.stonework
    for y0, y1 in ((1.0, 4.0), (10.0, 13.0)):
        A.box(s, M, (-32.65, (y0 + y1) / 2, 4.2), (3.3, y1 - y0, 6.9), LIME[4])
    A.box(s, M, (-32.65, 7.0, 11.75), (3.3, 12.0, 8.3), LIME[1])
    A.box(s, M, (-33.8, 7.0, 4.2), (1.0, 6.0, 6.9), IRON)
    A.box(s, M, (-30.8, 7.0, 7.95), (0.8, 13.0, 0.9), TRIM[0], 0.12)
    for k in range(5):
        A.box(s, M, (-30.85, 1.4 + k * 2.8, 7.35), (0.6, 0.8, 0.5), TRIM[1])
    for k in range(4):
        for y in (2.5, 11.5):
            A.box(s, M, (-30.85, y + rng.uniform(-0.1, 0.1), 1.6 + k * 1.6), (0.4, 2.6, 1.4), rng.choice(LIMED + TRIM), 0.1)
    A.box(s, M, (-31.0, 7.0, 0.97), (5.6, 8.6, 0.45), LIMED[1])
    A.box(A.props, M, (-33.2, 7.0, 2.3), (0.8, 3.0, 0.5), IRON)
    A.tube(A.props, M, -32.4, 7.0, 4.8, 6.9, 0.9, 0.7, IRON, 10)
    A.box(A.props, M, (-32.4, 7.0, 9.8), (0.15, 0.15, 3.0), IRON)
    for k in range(4):
        A.box(A.glow, M, (-32.9 + rng.uniform(-0.3, 0.3), 5.8 + k * 0.8, 2.4 + rng.uniform(0, 0.5)), (0.5, 0.5, 1.0 + rng.uniform(0, 0.6)), GLOW)
    for k in range(3):
        A.tube(A.props, M, -30.6, 3.0 + k * 1.2, 8.4, 9.5, 0.5, 0.4, rng.choice((TERRA[3], GOLD, TRIM[0])), 8)
    painting(M @ frame(-30.4, 7.0, 0, -PI / 2), 0, 12.6, 5.6, 3.4, 0.0, [GREEN[0], TERRA[0], BLUE[0], OCHRE])
    A.use("Stone_Base", "Body_Interior")
    bench(-30.0, -1.3, PI, FL, 6.0, back=True)
    bench(-30.0, 15.3, 0, FL, 6.0, back=True)
    chair(-26.2, 7.0, -PI / 2, FL, OAK2, arms=True, cushion=TEALD[0], wide=2.3)
    rug(-27.5, 7.0, 6.0, 10.0, FL, TEALD[1], GOLD)
    npc(-27.0, 2.6, FL)

    # -- the common room: round tables under the open front, long tables at the back, the serving counter ---------------------
    for x in (-25.5, -14.0, -2.0):
        round_table(x, -8.6, FL, 1.9)
        for k in range(4):
            t = PI / 4 + k * PI / 2
            chair(x + math.cos(t) * 3.1, -8.6 + math.sin(t) * 3.1, t - PI / 2, FL, LIGHTWOOD, slats=3, back=3.8)
        chandelier(x, -8.6, 13.5, 2.4, 8, 29.4)
    for x in (-17.0, -3.0):
        table(x, 8.5, 0, FL, 4.0, 9.0)
        for bx in (x - 2.6, x + 2.6):
            for by in (6.4, 10.6):
                bench(bx, by, PI / 2, FL, 4.0)
        for y in (5.0, 12.0):
            lantern(M, x, y, 14.8, 0.8)
    g = A.piece("Counter")
    A.box(g, M, (10.0, 12.4, 2.5), (12.0, 2.0, 3.0), OAK2)
    A.box(g, M, (10.0, 12.4, 4.2), (12.8, 2.6, 0.4), LIGHTWOOD)
    for k in range(5):
        A.box(g, M, (5.6 + k * 2.2, 11.32, 2.6), (1.8, 0.2, 2.0), OAK)
    for x in (6.0, 8.5, 12.0, 14.5):
        A.tube(A.props, M, x, 12.4, 4.4, 5.2, 0.32, 0.3, rng.choice((LIGHTWOOD, TRIM[0])), 8)
    A.tube(A.props, M, 10.0, 12.4, 4.4, 4.55, 1.2, 1.2, TRIM[0], 12)
    A.props.blob(M @ Vector((10.0, 12.4, 5.0)), 0.8, AMBER[1], 0.6)
    shelf_unit(M @ frame(0, 18.3, 0, PI), -10.75, 9.0, 5.0, 7.5, 1.3, 3, "jar")
    barrel_at(17.0, 16.5, FL, 1.2, 3.0)
    npc(10.0, 15.6, FL)
    npc(6.6, -12.0, FL)
    hanging(10.0, 15.6, 14.9, "sausage", 6)
    hanging(-10.0, 16.8, 14.9, "herbs", 6)
    # walls: sconces, a map of the isle, a compass rose
    sf = Face(OUT[0], OUT[1]).f
    for x in (-21.8, -11.4, -2.1):
        sconce(sf, x, 9.0, 0.7)
    nf = Face(OUT[2], OUT[3]).f
    for x in (-19.5, -4.5, 11.5):
        sconce(nf, x, 9.0, 0.7)
    wf = Face(OUT[3], OUT[0]).f
    painting(wf, 6.0, 9.2, 6.0, 4.0, 0.7, [TEAL[0], GREEN[0], OCHRE, LIMED[0]])
    cf = M @ frame(0, 18.3, 0, PI)
    extrude(A.props, cf, circle(-26.0, 9.5, 2.4, 16), "y", 0.4, 0.6, OAK)
    extrude(A.props, cf, star(-26.0, 9.5, 2.0, 0.6, 4), "y", 0.6, 0.75, GOLD)
    rug(12.0, -9.0, 6.0, 9.0, FL, TEALD[0], GOLD)

    # -- upper floor: gallery, landing and four bedrooms --------------------------------------------------------------------
    A.use("Stone_Walls", "Body_Upper")
    Z2, H2 = 17.4, 12.8
    Z3 = Z2 + H2
    CEIL2 = Z3 - 0.8
    blockers = [(-21.1, 5.3, -20.3, 21), (-5.2, 5.3, -4.4, 21), (10.7, 5.3, 11.5, 21), (27.8, 5.3, 28.6, 21),
                (34.2, -6.2, 37, 21), (28.6, -6.2, 34.2, 21), (-38, -18, -32, -12), (-37, 5.3, -34, 12)]
    hollow_upper(0, 2, Z2, 76, 40, H2, {"f": "bwwxwwxwww", "b": "bxwbwxwbww", "l": "wxwwb", "r": "wbwxw"},
                 PLASTERS[1], TEALD[0], True, 16.9, blockers)
    A.use("Stone_Base", "Body_Interior")
    A.box(A.body, M, (35.6, 7.4, (15.95 + CEIL2) / 2), (2.8, 27.2, CEIL2 - 15.95), PLASTER_IN)
    A.box(A.body, M, (0, 2, CEIL2 + 0.4), (74, 38, 0.8), OAK2)
    for y in (-10.0, 0.5, 13.0):
        A.box(A.body, M, (0, y, CEIL2 - 0.35), (74, 0.9, 0.8), OAK)
    planks([(-37, -3.5, 28.6, 21), (21, -6.2, 28.6, -3.5), (21, -17, 37, -6.2)], UF)
    partition(-37, 4.5, 28.6, 5.3, UF, CEIL2, [(-29.05, 5.6, 9.6), (-12.75, 5.6, 9.6), (3.15, 5.6, 9.6), (19.65, 5.6, 9.6)])
    for x0 in (-21.1, -5.2, 10.7, 27.8):
        partition(x0, 5.3, x0 + 0.8, 21, UF, CEIL2)
    railing((-37, -3.6), (21.0, -3.6), UF, 2.4)
    railing((21.1, -14.2), (21.1, -3.6), UF, 2.4)
    railing((28.75, -3.4), (28.75, 4.4), UF, 2.6)
    A.use("Stone_Walls")
    A.box(A.stonework, M, (-35.5, 8.65, (16.9 + CEIL2) / 2), (3.0, 6.7, CEIL2 - 16.9), LIME[2])
    A.use("Stone_Base", "Body_Interior")
    rug(-4.0, 0.5, 60.0, 4.0, UF, TEALD[1], GOLD)
    bench(25.0, -15.6, 0, UF, 5.0, back=True)
    for x in (-25.0, -9.0, 7.0):
        sconce(M @ frame(x, 4.5, 0, PI), 0, UF + 7.5, 0.0)
    painting(M @ frame(-14.0, 4.5, 0, PI), 0, UF + 6.0, 4.0, 2.8, 0.0)
    for x in (-34.5, 26.0):
        A.box(A.props, M, (x, 2.3, UF + 0.9), (1.8, 1.8, 1.8), TERRA[1])
        for k in range(5):
            A.props.blob(M @ Vector((x + rng.uniform(-0.6, 0.6), 2.3 + rng.uniform(-0.6, 0.6), UF + 2.6 + rng.uniform(0, 1.4))), 0.7, rng.choice(LEAF), 0.9)
    npc(0, 0.5, UF)
    for x, d0 in ((-29.05, -1), (-12.75, 1), (3.15, -1), (19.65, 1)):
        A.box(A.body, M, (x + d0 * 2.5, 6.8, UF + 4.6), (0.35, 2.8, 9.2), OAK2)
    # R1: double bed by the chimney
    bed(-27.5, 16.75, 0, UF, 5.6, 7.6, TEALD[0])
    side_table(-31.3, 19.6, UF)
    side_table(-23.7, 19.6, UF)
    wardrobe(-22.6, 11.5, -PI / 2, UF)
    chest(-27.5, 11.4, 0, UF)
    rug(-27.5, 13.5, 8.0, 7.0, UF, WINE, GOLD)
    # R2: two single beds
    for x in (-17.3, -8.2):
        bed(x, 16.8, 0, UF, 3.4, 7.2, NAVY)
    side_table(-12.75, 19.6, UF)
    chest(-12.75, 8.3, 0, UF, 2.6)
    lantern(M, -12.75, 13.0, CEIL2 - 0.4, 0.8)
    # R3: bed, desk and bookshelf
    bed(-0.5, 16.8, 0, UF, 4.6, 7.6, WINE)
    table(7.8, 15.0, PI / 2, UF, 4.4, 2.4, goods=False)
    chair(5.6, 15.0, -PI / 2, UF)
    A.box(A.props, M, (8.2, 14.6, UF + 3.45), (1.2, 1.6, 0.2), PAPER[1])
    shelf_unit(M @ frame(3.15, 21, 0, PI), 6.0, 3.6, UF, 8.0, 1.2, 4, "book")
    rug(1.5, 12.0, 7.0, 6.0, UF, hexc("5E7F4E"), GOLD)
    # R4: the suite with a sitting table
    bed(16.0, 16.4, 0, UF, 5.6, 7.6, WINE)
    side_table(12.5, 19.6, UF)
    round_table(23.5, 11.0, UF, 1.8)
    chair(23.5, 14.2, PI, UF, cushion=WINE)
    chair(23.5, 7.8, 0, UF, cushion=WINE)
    wardrobe(26.1, 18.5, PI / 2, UF, 3.6)
    rug(20.0, 12.0, 9.0, 8.0, UF, TEALD[0], GOLD)

    # -- roofs: the main roof, twin front gables, the corner turret -----------------------------------------------------------
    A.use("Stone_Walls", "Body_Upper")
    A.roofing(M, 0, 2, Z3, 76, 40, 16.0, TERRA[1:] + TERRA[:1], "x", 1.6, 0.5, PLASTERS[1])
    for gx in (-22.0, 0.0):
        A.roofing(M, gx, -10.5, Z3, 14, 17, 11.0, TERRA, "y", 1.0, 0.6, PLASTERS[0])
        A.gable_front(M, gx, -18.0, Z3, 14, 11.0, 1)
    for x in (-12.0, 16.0):
        A.dormer(M, x, 17.5, Z3 + 3.8, TERRA, PI)
    A.dormer(M, 24.0, -14.0, Z3 + 3.8, TERRA)
    A.use("Props")
    A.stack(M, -33.0, 8.65, Z3 - 0.4, 45.0, 3.8)
    A.stack(M, 8.0, 14.0, Z3 - 0.4, 44.0, 3.2)
    # the turret: stone courses, slit windows, a corbelled crown and a teal cone
    A.use("Stone_Walls")
    tx, ty = -35.5, -15.5
    z = -3.0
    k = 0
    while z < 32.0:
        h = 2.0 if z + 2.0 < 32.0 else 32.0 - z
        A.tube(A.stonework, M, tx, ty, z, z + h, 3.4 + 0.06 * (k % 2), 3.4 + 0.06 * (k % 2), rng.choice(LIME), 16)
        z += h
        k += 1
    for zz in (8.0, 22.0):
        A.tube(A.stonework, M, tx, ty, zz - 0.35, zz + 0.35, 3.75, 3.75, TRIM[k % 2], 16)
    for kk in range(16):
        t = 2 * PI * (kk + 0.5) / 16
        A.box(A.stonework, M, (tx + math.cos(t) * 3.65, ty + math.sin(t) * 3.65, 31.0), (0.9, 1.0, 1.6), LIMED[kk % 2], 0.0, Matrix.Rotation(t, 3, "Z"))
    A.tube(A.stonework, M, tx, ty, 32.0, 33.0, 4.05, 4.05, TRIM[0], 16)
    for kk, zz in ((0, 12.0), (1, 26.0), (2, 19.0)):
        t = PI * (1.0 + 0.25 * kk)
        A.box(A.glow, M, (tx + math.cos(t) * 3.42, ty + math.sin(t) * 3.42, zz), (0.4, 0.8, 2.6), GLOW, 0.0, Matrix.Rotation(t, 3, "Z"))
    A.cone(M, tx, ty, 33.0, 4.0, 12.0, TEAL, 7, 16, False)

    # -- the porch, steps, sign and the yard --------------------------------------------------------------------------------
    A.use("Stone_Base", "Body_Upper")
    A.box(A.stonework, M, (12, -19.6, 0.175), (12.0, 5.6, 1.55), TRIM[1], 0.1)
    A.box(A.stonework, M, (12, -23.3, -0.11), (14.0, 2.2, 1.18), LIMED[2], 0.1)
    for x in (7.2, 16.8):
        A.box(A.body, M, (x, -21.6, 6.95), (0.9, 0.9, 12.0), OAK)
        A.box(A.stonework, M, (x, -21.6, 1.35), (1.5, 1.5, 0.8), LIME[0])
        A.beam(M, (x, -21.6, 10.6), (x, -18.6, 12.6), 0.5, 0.5, OAK2, (1, 0, 0), A.body)
    A.box(A.body, M, (12, -21.6, 13.2), (10.6, 0.9, 0.9), OAK)
    A.roofing(M, 12, -19.7, 13.65, 10.6, 5.2, 2.6, TERRA, "y", 0.8, 0.5, None, False)
    lantern(M, 12, -19.8, 13.0, 0.9)
    for s in (-1, 1):
        x = 12 + s * 7.4
        A.box(A.stonework, M, (x, -23.6, 1.6), (1.8, 1.8, 3.2), LIME[2], 0.15)
        A.box(A.stonework, M, (x, -23.6, 3.4), (2.4, 2.4, 0.4), TRIM[0], 0.1)
        A.box(A.props, M, (x, -23.6, 5.3), (0.4, 0.4, 3.4), IRON)
        lantern(M, x, -23.6, 9.6, 0.9)
    for x in (2.0, 22.0):
        bench(x, -18.8, 0, 0.0, 5.0, back=True)
    # the hanging sign: a navy board with a gold compass star, on a post at the corner of the porch
    A.box(A.body, M, (27.5, -22.0, 7.0), (0.8, 0.8, 14.0), OAK)
    A.box(A.stonework, M, (27.5, -22.0, 0.6), (1.6, 1.6, 1.6), LIME[1])
    A.beam(M, (27.5, -22.0, 13.0), (23.5, -22.0, 13.0), 0.45, 0.45, IRON, (0, -1, 0), A.props)
    A.beam(M, (27.5, -22.0, 11.0), (25.0, -22.0, 12.9), 0.3, 0.3, IRON, (0, -1, 0), A.props)
    sb = M @ frame(24.5, -22.0, 0)
    for dx in (-1.1, 1.1):
        A.box(A.props, sb, (dx, 0, 12.4), (0.1, 0.1, 1.0), IRON)
    A.box(A.props, sb, (0, 0, 10.2), (3.4, 0.36, 3.4), OAK, 0.08)
    A.box(A.props, sb, (0, 0, 10.2), (2.8, 0.5, 2.8), NAVY)
    for side in (-1, 1):
        extrude(A.props, sb, star(0, 10.2, 1.2, 0.35, 4), "y", side * 0.2, side * 0.38, GOLD)
    banner("Front", M, -11.0, -18.95, Z3 - 1.2, 4.2, 9.0)
    # the water trough and hitching rail for travellers' horses, luggage
    A.box(A.stonework, M, (-21.0, -20.6, 1.0), (7.0, 2.6, 2.4), LIME[3], 0.12)
    A.box(A.props, M, (-21.0, -20.6, 2.0), (6.2, 1.8, 0.4), TEAL[3])
    for x in (-26.0, -16.0):
        A.box(A.props, M, (x, -22.6, 2.2), (0.6, 0.6, 4.4), OAK)
    A.beam(M, (-26.3, -22.6, 3.9), (-15.7, -22.6, 3.9), 0.4, 0.4, OAK2, (0, -1, 0), A.props)
    for x in (-8.0, 30.0):
        A.box(A.stonework, M, (x, -18.9, 0.9), (4.6, 1.8, 1.8), LIME[3], 0.15)
        for i in range(8):
            A.props.blob(M @ Vector((x - 1.9 + i * 0.55, -18.9 + rng.uniform(-0.3, 0.3), 2.2)), rng.uniform(0.45, 0.7), rng.choice(LEAF), 0.8)
            if i % 2:
                A.props.blob(M @ Vector((x - 1.7 + i * 0.55, -19.2, 2.8)), 0.3, rng.choice(FLOWER))
    barrel_at(33.0, -20.0, 0.0, 1.3, 3.2)
    chest(33.5, -23.2, 0, 0.0, 2.6)
    wall_lantern(Face(OUT[3], OUT[0]).f, 8.0, 9.5)
    wall_lantern(Face(OUT[1], OUT[2]).f, -2.0, 9.5)
    A.ivy(Face(OUT[2], OUT[3]).f @ frame(0, -1.6, 0), 30.0, 1.0, 3.0, 12.0, 30)
    return A


# ======================================================================================================================
# #18 General Store
# ======================================================================================================================
def store_dress(F, o, x):
    """The timber shopfront: frame, small panes, a stall board and a navy fascia over each display window."""
    pt, kind, w, sill, top = o[:5]
    if kind != "shop":
        return False
    f, b = F.f, A.R["Body_Upper"]
    A.box(A.glow, f, (x, -0.84, (sill + top) / 2), (w, 0.12, top - sill), GLOW)
    for s in (-1, 1):
        A.box(b, f, (x + s * (w / 2 - 0.15), -0.6, (sill + top) / 2 + 0.05), (0.7, 2.6, top - sill + 0.4), OAK)
    A.box(b, f, (x, -0.6, top - 0.05), (w - 0.5, 2.62, 0.6), OAK)
    A.box(b, f, (x, -0.9, sill + 0.15), (w - 0.5, 3.0, 0.6), OAK2)
    for k in range(1, 4):
        A.box(b, f, (x - w / 2 + k * w / 4, -1.06, (sill + top) / 2), (0.3, 0.3, top - sill - 0.6), OAK)
    for z in (sill + (top - sill) * 0.38, sill + (top - sill) * 0.72):
        A.box(b, f, (x, -1.1, z), (w - 0.6, 0.26, 0.26), OAK)
    A.box(b, f, (x, -2.0, top + 1.2), (w + 1.2, 0.3, 1.5), NAVY)
    A.box(b, f, (x, -2.2, top + 1.2), (w - 0.6, 0.12, 0.3), GOLD)
    A.box(b, f, (x, -1.7, top + 0.35), (w + 1.6, 1.0, 0.3), OAK)
    return True


def store():
    global A, M
    A = Bldg("Store")
    M = plot_frame(18)
    FL, TOP = 1.0, 16.8
    OUT = rect(-19, -12, 19, 15)
    OPEN = [((0, -12), "rdoor", 6.0, 1.02, 11.02), ((-10.8, -12), "shop", 9.0, 3.02, 11.02), ((10.8, -12), "shop", 9.0, 3.02, 11.02),
            ((19, -3), "rect", 3.0, 11.02, 14.02), ((19, 8.0), "rect", 3.6, 5.02, 11.02),
            ((-19, -3), "rect", 3.0, 11.02, 14.02), ((-19, 8.0), "rect", 3.6, 5.02, 11.02),
            ((-9, 15), "rect", 3.6, 5.02, 11.02), ((9, 15), "rect", 3.6, 5.02, 11.02)]
    stone_storey(OUT, OPEN, TOP, big=2.6, courses=(1.25, 1.5, 1.75), rough=0.2, quoin=(3.0, 2.0), plinth=(2.55, 2.12), dress=store_dress)

    A.use("Stone_Base", "Body_Interior")
    linings(OUT, OPEN, 0.75, 16.3)
    ring(A.body, offset(OUT, -0.7), -0.45, 0.0, 15.3, 16.0, [TRIM[0]])
    tiles([(-18.3, -11.3, 18.3, 14.3)], FL, [TERRA[3], TERRA[1], TERRA[3], LIMED[1]], 2.0, 0.5)
    A.box(A.stonework, M, (0, -12.6, 0.79), (6.0, 2.6, 0.38), TRIM[1])
    A.box(A.body, M, (0, 1.5, 16.5), (38.6, 28.0, 1.0), OAK2)
    for y in (-6.0, 0.0, 10.0):
        A.box(A.body, M, (0, y, 15.575), (36.8, 0.9, 0.95), OAK)
    A.box(A.body, M, (0, 1.5, 15.625), (1.0, 26.8, 1.05), OAK2)
    partition(-18.3, 5.0, 18.3, 5.8, FL, 16.0, [(14.75, 5.5, 9.6)])
    A.box(A.body, M, (16.4, 7.3, FL + 4.6), (2.8, 0.35, 9.2), OAK2)

    # -- counter, display island, shelves of goods --------------------------------------------------------------------------
    g = A.piece("Counter")
    A.box(g, M, (10.0, -3.3, 2.5), (1.6, 8.0, 3.0), OAK2)
    A.box(g, M, (10.0, -3.3, 4.2), (2.4, 8.6, 0.4), LIGHTWOOD)
    for k in range(3):
        A.box(g, M, (9.12, -5.95 + k * 2.65, 2.6), (0.2, 2.1, 2.0), OAK)
    A.box(A.props, M, (10.0, -5.6, 4.9), (1.8, 2.2, 1.0), OAK)
    A.box(A.glow, M, (10.0, -5.6, 5.55), (1.6, 2.0, 0.3), hexc("E9E3C8"))
    A.tube(A.props, M, 10.0, -1.6, 4.4, 5.6, 0.12, 0.12, GOLD, 6)
    A.box(A.props, M, (10.0, -1.6, 5.7), (0.2, 2.6, 0.2), GOLD)
    for dy in (-1.2, 1.2):
        A.tube(A.props, M, 10.0, -1.6 + dy, 4.8, 4.95, 0.6, 0.45, GOLD, 10)
        A.box(A.props, M, (10.0, -1.6 + dy, 5.25), (0.06, 0.06, 0.65), IRON)
    A.box(A.props, M, (10.0, 0.0, 4.55), (1.4, 1.0, 0.3), IRON)
    stool(14.0, -2.6, FL, OAK2)
    npc(14.0, -5.2, FL)
    g = A.piece("Counter")
    A.box(g, M, (-7.5, -4.0, 2.2), (5.0, 5.0, 2.4), OAK2)
    A.box(g, M, (-7.5, -4.0, 3.55), (5.6, 5.6, 0.3), LIGHTWOOD)
    A.box(g, M, (-7.5, -4.0, 4.6), (3.0, 3.0, 1.8), OAK2)
    A.box(g, M, (-7.5, -4.0, 5.65), (3.4, 3.4, 0.3), LIGHTWOOD)
    for k in range(4):
        t = PI / 4 + k * PI / 2
        bx, by = -7.5 + math.cos(t) * 1.75, -4.0 + math.sin(t) * 1.75
        A.tube(A.props, M, bx, by, 3.7, 4.4, 0.8, 0.9, LIGHTWOOD, 10)
        for q in range(3):
            a = t + q * 2 * PI / 3
            A.props.blob(M @ Vector((bx + math.cos(a) * 0.45, by + math.sin(a) * 0.45, 4.55 + q * 0.07)), 0.38, [RUST[1], GREEN[1], AMBER[1], OCHRE][k], 0.9)
    for q in range(5):
        A.tube(A.props, M, -7.5 + (q - 2) * 0.6, -4.0 + (q % 2 - 0.5) * 0.8, 5.8, 6.7, 0.28, 0.26, rng.choice(GLASSB), 8)
    npc(-7.5, 1.6, FL)
    for y in (-8.4, -3.6, 1.2):
        shelf_unit(M @ frame(-18.3, y, 0, -PI / 2), 0, 4.6, FL, 9.0, 1.4, 4)
    for y in (-8.6, -3.8, 1.0):
        shelf_unit(M @ frame(18.3, y, 0, PI / 2), 0, 4.6, FL, 9.0, 1.3, 4, rng.choice(("jar", "box", "bottle")))
    for x in (-14.0, -9.2, -4.4, 0.4, 5.2):
        shelf_unit(M @ frame(x, 4.73, 0, PI), 0, 4.6, FL, 8.0, 1.2, 3)
    # window displays and barrels of produce
    for sx in (-1, 1):
        A.box(A.R["Body_Interior"], M, (sx * 10.8, -10.4, 1.8), (9.4, 1.8, 1.6), OAK2)
        for k in range(6):
            A.box(A.props, M, (sx * 10.8 - 3.8 + k * 1.5, -10.4, 2.9), (1.2, 1.2, 0.6 + 0.3 * (k % 3)), rng.choice(GOODS))
    for (x, y), lid in (((-16.2, -9.6), RUST[1]), ((-13.5, -9.2), GREEN[1]), ((-16.0, -6.6), OCHRE)):
        barrel_at(x, y, FL, 1.2, 2.8, lid)
    for x, y in ((3.3, 3.0), (-1.0, 3.2)):
        A.props.blob(M @ Vector((x, y, FL + 1.0)), 1.1, rng.choice((OCHRE, CREAM)), 0.9)
    A.beam(M, (-16.6, 2.2, FL), (-17.6, 2.2, FL + 10.5), 0.4, 0.3, LIGHTWOOD, (0, 1, 0), A.props)
    A.beam(M, (-16.6, 3.8, FL), (-17.6, 3.8, FL + 10.5), 0.4, 0.3, LIGHTWOOD, (0, 1, 0), A.props)
    for k in range(7):
        z = FL + 1.0 + k * 1.4
        A.box(A.props, M, (-16.6 - (z - FL) / 10.5, 3.0, z), (0.3, 1.9, 0.25), OAK)
    for x in (-12.0, -4.0, 4.0):
        hanging(x, 0.0, 15.1, rng.choice(("herbs", "garlic", "sausage")), 5)
    for x, y in ((-6.0, -6.0), (6.0, -6.0), (0.0, 10.0)):
        lantern(M, x, y, 14.2, 0.8)
        A.box(A.props, M, (x, y, 14.85), (0.2, 0.2, 0.5), IRON)
    sf = Face(OUT[0], OUT[1]).f
    for x in (-16.5, 16.5):
        sconce(sf, x, 9.0, 0.7)
    rug(0, -6.5, 4.6, 8.5, FL, WINE, GOLD)
    npc(4.6, -9.0, FL)

    # -- the back store room ---------------------------------------------------------------------------------------------------
    table(14.0, 12.4, 0, FL, 4.0, 2.2, goods=False)
    A.box(A.props, M, (13.4, 12.2, FL + 3.45), (1.6, 1.2, 0.2), WINE)
    A.box(A.props, M, (13.4, 12.2, FL + 3.6), (1.5, 1.1, 0.1), PAPER[0])
    A.tube(A.props, M, 15.4, 12.5, FL + 3.3, FL + 3.45, 0.3, 0.3, GOLD, 8)
    A.box(A.glow, M, (15.4, 12.5, FL + 3.85), (0.22, 0.22, 0.8), GLOW)
    chair(14.0, 10.1, PI, FL)
    stool(-4.5, 9.0, FL, LIGHTWOOD)
    npc(4.0, 10.0, FL)
    for x in (-14.5, -11.8):
        crate_at(x, 12.6, FL, 2.4)
        crate_at(x, 12.6, FL + 2.4, 2.2)
    crate_at(-16.3, 8.8, FL, 2.4)
    for k in range(5):
        A.props.blob(M @ Vector((-8.0 + (k % 3) * 1.3, 12.8 - (k // 3) * 1.2, FL + 0.9 + (k // 3) * 0.2)), 1.0, rng.choice((OCHRE, CREAM, AMBER[3])), 0.85)
    shelf_unit(M @ frame(0, 14.3, 0, PI), 0, 7.0, FL, 9.0, 1.4, 4, "box")
    barrel_at(6.5, 12.6, FL, 1.3, 3.2)
    barrel_at(9.4, 12.9, FL, 1.2, 3.0)
    lantern(M, 0.0, 9.0, 14.2, 0.8)
    A.box(A.props, M, (0.0, 9.0, 14.85), (0.2, 0.2, 0.5), IRON)

    # -- upper storey (not entered), roof with a street gable and hoist ------------------------------------------------------
    A.use("Stone_Walls", "Body_Upper")
    Z2, H2 = 17.4, 11.0
    Z3 = Z2 + H2
    A.upper(M, 0, 1.0, Z2, 44, 32, H2, {"f": "wbvvbw", "b": "wbwwbw", "l": "wxbw", "r": "wbxw"}, PLASTERS[1], hexc(CITY_TIMBER[0]), True)
    A.roofing(M, 0, 1.0, Z3, 44, 32, 13.0, TERRA[3:] + TERRA[:3], "y", 1.4, 0.8, PLASTERS[0])
    A.gable_front(M, 0, -15.0, Z3, 30, 13.0, 0)
    gf = M @ frame(0, -15.0, Z3)
    A.box(A.body, gf, (0, -0.35, 4.2), (4.0, 0.5, 5.6), OAK2)
    for s in (-1, 1):
        A.box(A.body, gf, (s * 2.3, -0.5, 4.2), (0.6, 0.7, 6.4), OAK)
    A.box(A.body, gf, (0, -0.5, 7.7), (5.2, 0.7, 0.6), OAK)
    A.box(A.body, gf, (0, -0.5, 1.1), (5.4, 0.9, 0.5), OAK)
    A.beam(gf, (0, 0.5, 9.4), (0, -4.0, 9.4), 0.9, 0.9, OAK, (1, 0, 0), A.body)
    A.beam(gf, (0, -0.4, 7.9), (0, -2.6, 9.2), 0.5, 0.5, OAK2, (1, 0, 0), A.body)
    A.tube(A.props, gf, 0, -3.4, 8.2, 8.9, 0.35, 0.35, IRON, 8)
    A.box(A.props, gf, (0, -3.4, 5.0), (0.12, 0.12, 6.4), LINEN[1])
    A.crate(gf, 0, -3.4, 1.6, 0.6)
    for x in (-15.0, 15.0):
        A.dormer(M, x, 1.0, Z3 + 3.0, TERRA, PI / 2 if x > 0 else -PI / 2)
    A.use("Props")
    A.stack(M, -10.0, 9.0, Z3 - 0.4, 40.0, 3.2)
    banner("Front", M, 0, -16.0, Z3 - 1.0, 3.6, 7.5)

    # -- the street front: steps, awnings, produce, sign, benches ------------------------------------------------------------
    A.use("Stone_Base", "Body_Upper")
    A.box(A.stonework, M, (0, -15.3, 0.175), (10.0, 4.0, 1.55), TRIM[1], 0.1)
    A.box(A.stonework, M, (0, -18.3, -0.11), (12.0, 2.2, 1.18), LIMED[2], 0.1)
    F0 = Face(OUT[0], OUT[1])
    for sx in (-1, 1):
        A.awning(F0.f @ frame(0, -1.9, 0), sx * 10.8, 14.6, 10.2, 3.2, TEALD[0], False)
        for k in range(3):
            A.beam(F0.f, (sx * 10.8 + (k - 1) * 4.2, -1.9, 13.8), (sx * 10.8 + (k - 1) * 4.2, -4.4, 13.6), 0.2, 0.2, IRON, (1, 0, 0), A.props)
        x = sx * 10.8
        A.box(A.props, M, (x, -16.0, 1.6), (8.6, 2.6, 0.4), LIGHTWOOD)
        for lx in (-3.8, 3.8):
            for ly in (-0.9, 0.9):
                A.box(A.props, M, (x + lx, -16.0 + ly, 0.7), (0.4, 0.4, 1.4), OAK)
        for k in range(4):
            cx = x - 3.2 + k * 2.15
            A.box(A.props, M, (cx, -16.0, 2.2), (1.9, 2.2, 0.8), OAK2)
            for q in range(5):
                A.props.blob(M @ Vector((cx + (q % 3 - 1) * 0.5, -16.4 + (q // 3) * 0.8, 2.85 + q * 0.04)), 0.34 + 0.05 * (q % 2),
                             [RUST[1], GREEN[1], AMBER[1], OCHRE][(k + (sx > 0)) % 4])
        barrel_at(sx * 17.6, -16.5, 0.0, 1.2, 3.0, [OCHRE, GREEN[2]][sx > 0])
    for s in (-1, 1):
        A.box(A.stonework, M, (s * 6.0, -18.2, 1.6), (1.6, 1.6, 3.2), LIME[2], 0.15)
        A.box(A.stonework, M, (s * 6.0, -18.2, 3.4), (2.2, 2.2, 0.4), TRIM[0], 0.1)
        A.box(A.props, M, (s * 6.0, -18.2, 5.2), (0.4, 0.4, 3.2), IRON)
        lantern(M, s * 6.0, -18.2, 9.2, 0.85)
        bench(s * 21.9, 3.0, -PI / 2 * s, 0.0, 5.0, back=True)
    # hanging sign: a sack and a gold coin on a navy board
    A.box(A.props, F0.f, (17.4, -2.3, 14.4), (0.8, 0.6, 2.4), IRON)
    A.beam(F0.f, (17.4, -2.3, 15.3), (17.4, -6.8, 15.3), 0.35, 0.35, IRON, (1, 0, 0), A.props)
    A.beam(F0.f, (17.4, -2.3, 13.5), (17.4, -5.0, 15.2), 0.25, 0.25, IRON, (1, 0, 0), A.props)
    sb = F0.f @ frame(17.4, -5.6, 0, PI / 2)
    for dx in (-0.9, 0.9):
        A.box(A.props, sb, (dx, 0, 14.7), (0.1, 0.1, 1.0), IRON)
    A.box(A.props, sb, (0, 0, 12.6), (3.0, 0.36, 3.0), OAK, 0.08)
    A.box(A.props, sb, (0, 0, 12.6), (2.4, 0.5, 2.4), NAVY)
    for side in (-1, 1):
        extrude(A.props, sb, [(-0.8, 11.8), (0.4, 11.8), (0.6, 12.6), (0.2, 13.3), (-0.6, 13.3), (-1.0, 12.5)], "y", side * 0.27 - 0.04, side * 0.27 + 0.04, OCHRE)
        extrude(A.props, sb, circle(0.6, 12.0, 0.55, 12), "y", side * 0.33 - 0.03, side * 0.33 + 0.03, GOLD)
    wall_lantern(Face(OUT[1], OUT[2]).f, 3.0, 9.5)
    wall_lantern(Face(OUT[3], OUT[0]).f, -3.0, 9.5)
    A.ivy(Face(OUT[2], OUT[3]).f @ frame(0, -1.4, 0), 0.0, 1.0, 4.0, 12.0, 30)
    return A


ASSETS = [tavern(), inn(), store()]
defight([g for a in ASSETS for _, g in a.groups()])
publish(ASSETS, 0)
SOLIDS = None
_stats = {}
for _o in bpy.data.collections["fae_kit"].objects:
    _o.data.calc_loop_triangles()
    _t = len(_o.data.loop_triangles)
    assert _t < 15000, (_o.name, _t)
    _k = _o.name.split("_")[0]
    _s = _stats.setdefault(_k, [0, 0, [1e9] * 3, [-1e9] * 3])
    _s[0] += 1
    _s[1] += _t
for _k, _p in (("Tavern", 12), ("Inn", 17), ("Store", 18)):
    _mi = plot_frame(_p).inverted()
    _lo, _hi = [1e9] * 3, [-1e9] * 3
    for _o in bpy.data.collections["fae_kit"].objects:
        if _o.name.split("_")[0] != _k:
            continue
        for _v in _o.data.vertices:
            _q = _mi @ (_o.matrix_world @ _v.co)
            for _i in range(3):
                _lo[_i] = min(_lo[_i], _q[_i])
                _hi[_i] = max(_hi[_i], _q[_i])
    _n = sum(1 for _o in bpy.data.collections["fae_kit"].objects if _o.name.startswith(_k + "_Seat_"))
    _c = sum(1 for _o in bpy.data.collections["fae_kit"].objects if _o.name.startswith(_k + "_Counter_"))
    _m = sum(1 for _o in bpy.data.collections["fae_kit"].objects if _o.name.startswith(_k + "_NPC_"))
    print(f"SOCIAL {_k}: {_stats[_k][0]} meshes, {_stats[_k][1]} triangles, seats {_n}, counters {_c}, npc {_m}, "
          f"local bounds x {_lo[0]:.2f}..{_hi[0]:.2f} y {_lo[1]:.2f}..{_hi[1]:.2f} z {_lo[2]:.2f}..{_hi[2]:.2f}")
