"""Weavers Row (#41-#46) for rows1.py. Each house builds in its plot's local frame: ground floor top at z 0, front door towards -Y."""


def face_yaw(dx, dy):
    """The yaw that turns a seat or bench (sitter facing local -y) to face world-local direction (dx, dy)."""
    return math.atan2(dx, -dy)


# =========================================================================================================================
# #41 WEAVER'S HOUSE (full): coursed stone both storeys, a wide low loom window under an oak lintel, a hipped roof with a
# round corbelled turret on the free front corner and an attic dormer; inside the loom by its window, the fireside, a kitchen,
# yarn shelves and a stair up the party wall to two bedrooms and a study
# =========================================================================================================================
def weaver():
    zb = rhouse("R41_Weaver", 41, 4141)
    OUT = plan(2.05, 1.45, 2.6, 2.0)
    x0, y0, x1, y1 = OUT[0][0], OUT[0][1], OUT[2][0], OUT[2][1]
    ix0, iy0, ix1, iy1 = inner(OUT)
    MT, Z2, EAVE = 12.4, 13.0, 22.0
    DX = 3.5
    OPEN = [O(OUT, 0, DX, "door", 5.0, 0.0, 9.7, 1.5), O(OUT, 0, -5.4, "timber", 8.2, 2.4, 6.2),
            O(OUT, 3, -3.5, "win", 3.4, 3.0, 8.6), O(OUT, 3, 4.0, "win", 3.4, 3.0, 8.6),
            O(OUT, 2, -5.0, "win", 3.4, 3.0, 8.6), O(OUT, 2, 1.5, "win", 3.0, 3.4, 8.4)]
    OPEN2 = [O(OUT, 0, -3.6, "win", 3.4, Z2 + 2.2, Z2 + 7.4), O(OUT, 0, DX, "arch", 4.0, Z2 + 2.0, Z2 + 7.8), O(OUT, 0, 9.0, "win", 3.0, Z2 + 2.4, Z2 + 7.2),
             O(OUT, 3, 0.5, "win", 3.4, Z2 + 2.2, Z2 + 7.4), O(OUT, 3, 6.0, "win", 3.0, Z2 + 2.4, Z2 + 7.2),
             O(OUT, 2, -6.0, "win", 3.4, Z2 + 2.2, Z2 + 7.4), O(OUT, 2, 0.0, "win", 3.4, Z2 + 2.2, Z2 + 7.4)]
    rbase(OUT, zb, "planks")
    rstone_walls(OUT, OPEN, -0.36, MT, big=3.2)
    rcornice(OUT, MT)
    rstone_walls(OUT, OPEN2, MT + 0.5, EAVE, big=3.4, courses=(1.75, 2.0, 2.25))
    rcornice(OUT, EAVE)
    rlining(OUT, OPEN, 0.0, MT - 0.3)
    rlining(OUT, OPEN2, Z2, EAVE - 0.3, wains=False)
    party_fill(OUT, MT + 0.5, zb)
    front_door(OUT, DX)
    # the loom window: extra mullions and a carved lintel board
    Ff = out_frame(OUT, 0)
    lx = Ff.lx((-5.4, y0))
    for k in (-2, 2):
        A.box(A.R["Body_Frame"], Ff.f, (lx + k * 1.0, -0.3, 4.3), (0.3, 0.45, 3.8), OAK)
    A.box(A.R["Body_Frame"], Ff.f, (lx, -1.25, 7.25), (9.6, 0.4, 0.5), OAK2)
    for k in range(5):
        A.box(A.props, Ff.f, (lx - 3.6 + k * 1.8, -1.5, 7.25), (0.9, 0.12, 0.25), DYES[k % len(DYES)])

    # -- roof: hipped, the corner turret, an attic dormer, the chimney
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rtop = rhip(cx - 0.1, cy, EAVE + 0.5, x1 - x0 + 2.7, y1 - y0 + 2.9, 9.4)
    turret(x0 + 1.7, y0 + 0.9, 2.3, MT + 1.0, EAVE + 3.5, 6.4, slits=(-2.36, -1.57, PI), corbel=2.4)
    A.dormer(M, 2.0, y0 + 0.7, EAVE + 1.3, TERRA)
    rect_stack(x0 + 0.4, 1.4, x0 + 3.4, 5.2, EAVE - 1.0, 29.0)
    sword_vane(cx + 3.0, cy, rtop + 0.3, 0.6)

    # -- ground floor: the loom at its window, the fireside, the kitchen, yarn shelves, the stair up the party wall
    hf = wf(ix0, 3.2, 0.0, PI / 2)
    hearth(hf, 0, 0.0, 7.0, 7.0, MT - 0.3)
    rug(-5.4, 3.2, 5.6, 8.0, WINE, z=0.0)
    for y in (1.0, 5.4):
        armchair(-4.4, y, 0.0, face_yaw(-1, 0), NAVY if y < 3 else WINE)
    g, f = table(-4.6, 3.2, 0.0, 1.8, 1.8, 0.0, 2.2, None, None)
    mana_lantern(f, 0, 0, 2.2, 0.45, stand=True)
    npc(-7.2, 3.2, 0.0)
    loom(-5.4, -3.6, 0.0, 0.0, 6.2)
    npc(-5.4, -6.6, 0.0)
    for k in range(3):
        A.tube(A.props, M, -0.8 + k * 1.3, -5.6 + 0.5 * (k % 2), 0.0, 1.4, 0.55, 0.7, LIGHTWOOD, 8)
        A.props.blob(W(-0.8 + k * 1.3, -5.6 + 0.5 * (k % 2), 1.5), 0.55, DYES[k], 0.8)
    shelf_rack(wall_frame(OUT, 3, -4.5), 0, 4.6, 2.2, 3, 1.2, 2.0, ("box", "book", "jar"))
    kitchen(wall_frame(OUT, 2, 2.6), -3.4, 3.4, 0.0)
    npc(2.6, 5.0, 0.0)
    g, f = table(2.0, 0.6, 0.0, 3.4, 3.4, 0.0, 3.0, LINEN)
    chair(2.0, -1.9, 0.0, 0.0)
    chair(2.0, 3.1, 0.0, PI)
    chandelier(-1.5, 1.5, 9.4, MT - 0.8, 2.0, 6)
    stair(ix1 - 1.75, iy0 + 1.0, 0.0, Z2, 3.5, "+y", 13, 1.15, 1)
    ceiling(OUT, Z2, [(ix1 - 3.7, 0.4, x1, y1)])
    rail_run((ix1 - 3.7, 0.4), (ix1 - 3.7, 6.0), Z2)

    # -- upper floor: two beds, a wardrobe, the study desk, a reading chair, the chimney breast, swords over the bed
    A.use("Stone_Chimney")
    A.box(A.stonework, M, (ix0 + 0.9, 3.3, (Z2 + EAVE) / 2), (1.8, 5.0, EAVE - Z2), LIME[1], 0.1)
    A.use("Stone_Walls")
    bed(-6.4, iy0 + 4.4, Z2, PI, cover=NAVY)
    bed(-0.6, iy0 + 4.4, Z2, PI, cover=hexc(CITY_TEAL[2]))
    chest(-3.5, iy0 + 9.4, Z2, 0.0)
    wardrobe(ix0 + 1.3, 6.0, Z2, -PI / 2)
    desk(-3.0, iy1 - 1.5, Z2, 0.0, 5.0, 2.4)
    chair(-3.0, iy1 - 3.9, Z2, PI)
    armchair(3.6, 1.2, Z2, face_yaw(-1, 0), WINE)
    rug(-1.0, 3.6, 8.0, 5.0, NAVY, z=Z2)
    npc(1.0, 4.0, Z2)
    crossed_swords(wall_frame(OUT, 0, 3.5, Z2), 0, -0.2, 6.0, 3.2, WINE)
    ceiling(OUT, EAVE + 0.6)
    for x in (-5.0, 1.0):
        mana_lantern(M, x, 0.0, EAVE - 0.75, 0.55, hang=True)

    # -- the front: lantern, flower boxes, the cloth sign, the rune plaque, a glowing planter by the door
    rune_plaque(wf(DX, y0 + 0.6, 0), 0, MT + 1.6, 4.4, 0.9)
    bracket_lantern(Ff.f, Ff.lx((DX + 3.6, y0)), 6.2)
    flower_sills(OUT, OPEN2, (0,))
    trade_sign(Ff.f, Ff.lx((-5.4, y0)), -1.1, 9.4, "cloth")
    planter_glow(DX - 3.4, y0 - 1.6, A.lane + 0.2, 1.8, 1.0)


# =========================================================================================================================
# #42 DYER'S HOUSE: stone ground storey, a plastered half-timbered upper storey, crow-stepped stone gables at both ends,
# dyed cloth drying on poles under the front eaves; inside the dye vats, a drying rack, a counter and the hearth
# =========================================================================================================================
def dyer():
    zb = rhouse("R42_Dyer", 42, 4242)
    OUT = plan(1.2, 1.25, 2.6, 1.6)
    x0, y0, x1, y1 = OUT[0][0], OUT[0][1], OUT[2][0], OUT[2][1]
    ix0, iy0, ix1, iy1 = inner(OUT)
    MT, Z2, H2 = 12.0, 12.6, 8.0
    EAVE = Z2 + H2
    DX = -1.0
    side = 1 if 1 not in A.party else -1
    OPEN = [O(OUT, 0, DX, "door", 5.0, 0.0, 9.6, 1.5), O(OUT, 0, -6.8, "win", 3.6, 3.0, 8.4), O(OUT, 0, 5.2, "win", 3.6, 3.0, 8.4),
            O(OUT, 2, -4.0, "timber", 3.2, 3.4, 8.0), O(OUT, 2, 4.5, "timber", 3.2, 3.4, 8.0),
            O(OUT, 2 - side, -2.0 * side, "timber", 3.0, 3.6, 8.0)]
    OPEN = [o for o in OPEN if not (o[0][0] in (x0, x1) and (1 if o[0][0] == x1 else -1) in A.party)]
    rbase(OUT, zb, "flags")
    rstone_walls(OUT, OPEN, -0.36, MT, big=3.0)
    rcornice(OUT, MT)
    rlining(OUT, OPEN, 0.0, MT - 0.3)
    party_fill(OUT, MT + 0.5, zb)
    front_door(OUT, DX)
    bays = {0: "bwbwbwb", 1: "xbx" if 1 in A.party else "bwb", 2: "bwbwb", 3: "xbx" if -1 in A.party else "bwb"}
    timber_storey(OUT, Z2, H2, bays, SHUT["red"], (0,), inner=False)
    curtains_timber(OUT, H2, Z2, bays, [i for i in range(4) if "w" in bays[i]])
    ceiling(OUT, Z2)

    # -- roof: ridge along x between two crow-stepped gables
    cy = (y0 + y1) / 2
    d = y1 - y0 + 1.6
    rise = 6.4
    A.roofing(M, (x0 + x1) / 2, cy, EAVE, x1 - x0 - 0.6, d, rise, TERRA, "x", 0.7, -0.5, None)
    for s in (-1, 1):
        crow_gable(x1 + 0.3 if s > 0 else x0 - 0.3, s, cy, EAVE, d, rise, 0.7, 5)
    rect_stack(x1 - 3.6, y1 - 4.2, x1 - 0.6, y1 - 1.2, EAVE - 1.0, EAVE + rise - 0.2)

    # -- dyed cloth on poles under the eaves (front)
    Ff = out_frame(OUT, 0)
    for k, x in enumerate((-8.0, -3.4, 2.4, 7.0)):
        lx = Ff.lx((x, y0))
        A.box(A.props, Ff.f, (lx, -0.9 - 0.75, EAVE - 1.6), (0.3, 1.9, 0.3), OAK)
        A.box(A.props, Ff.f, (lx + 1.6, -1.75, EAVE - 1.4), (3.6, 0.22, 0.22), LIGHTWOOD)
        for j in range(3):
            A.box(A.props, Ff.f, (lx + 0.4 + j * 1.15, -1.75, EAVE - 1.5 - 1.6 - 0.3 * (j % 2)), (1.0, 0.08, 3.2 + 0.6 * (j % 2)),
                  DYES[(k * 3 + j) % len(DYES)])

    # -- ground floor: three dye vats, a drying rack hung with cloth, the counter, the hearth, a table
    for k, (x, y) in enumerate(((ix0 + 2.4, iy1 - 2.6), (ix0 + 6.8, iy1 - 2.4), (ix0 + 2.6, iy1 - 7.4))):
        vat(x, y, 0.0, 1.8, 2.8, DYES[k], A.piece("Counter"))
    npc(ix0 + 5.4, iy1 - 5.6, 0.0)
    rf = wf(3.4, 2.6, 0.0)
    for s in (-1, 1):
        A.box(A.R["Body_Interior"], rf, (s * 3.2, 0, 3.6), (0.5, 0.5, 7.2), OAK)
        A.box(A.R["Body_Interior"], rf, (s * 3.2, 0, 0.3), (0.8, 2.4, 0.6), OAK2)
    for z in (5.0, 7.0):
        A.box(A.props, rf, (0, 0, z), (6.9, 0.3, 0.3), LIGHTWOOD)
        for j in range(5):
            A.box(A.props, rf, (-2.6 + j * 1.3, 0, z - 1.3), (1.1, 0.08, 2.4), DYES[(j + int(z)) % len(DYES)])
    counter(ix1 - 2.0, -3.0, 5.0, 2.4, 0.0, face_yaw(-1, 0), 3.8)
    for k in range(6):
        A.box(A.props, M, (ix1 - 2.2, -5.0 + k * 0.8, 3.95), (1.4, 0.6, 0.4 + 0.15 * (k % 3)), DYES[k % len(DYES)])
    npc(ix1 - 4.8, -3.0, 0.0)
    hearth(wf(ix1, 3.6, 0.0, -PI / 2), 0, 0.0, 6.6, 6.8, MT - 0.3, swords=False)
    A.tube(A.props, M, ix1 - 2.4, 3.6, 0.9, 2.7, 1.1, 1.3, IRON, 12)
    A.tube(A.props, M, ix1 - 2.4, 3.6, 2.6, 2.72, 1.15, 1.15, DYES[1], 12)
    g, f = table(-2.0, -3.4, 0.0, 4.6, 2.8, 0.0, 3.1, LINEN)
    for x in (-3.4, -0.6):
        chair(x, -5.6, 0.0, 0.0)
    stool(-4.8, -3.4, 0.0)
    shelf_rack(wall_frame(OUT, 0, -7.2), 0, 3.6, 4.2, 2, 1.1, 2.0, ("jar", "jar", "box"))
    crossed_swords(wall_frame(OUT, 2, 0.6), 0, -0.2, 6.6, 3.0, NAVY)
    mana_lantern(M, -1.0, 0.0, MT - 0.8, 0.55, hang=True)

    # -- the front: lantern, a rune plaque on the jetty beam, a dye-vat sign
    rune_plaque(wf(DX, y0 + 0.6, 0), 0, Z2 - 0.4 + 0.2, 4.2, 0.8)
    crystal_sconce(Ff.f, Ff.lx((DX + 3.6, y0)), 6.0)
    trade_sign(Ff.f, Ff.lx((5.2, y0)), -1.1, 10.2, "vat")
    flower_sills(OUT, OPEN, (0,))


# =========================================================================================================================
# #43 COOPER'S HOUSE (full): stone ground storey, a jettied half-timbered upper storey, a side-gabled roof with two gabled
# dormers, a wide cart door on the free side, a barrel-hoop sign; inside the cooperage (staves, hoops, barrels, a
# shaving horse) and the stair up the party wall to the family rooms
# =========================================================================================================================
def cooper():
    zb = rhouse("R43_Cooper", 43, 4343)
    OUT = plan(1.5, 1.5, 3.1, 1.7)
    x0, y0, x1, y1 = OUT[0][0], OUT[0][1], OUT[2][0], OUT[2][1]
    ix0, iy0, ix1, iy1 = inner(OUT)
    MT, Z2, H2 = 12.4, 13.0, 9.2
    EAVE = Z2 + H2
    DX = 2.0
    fs = -1 if -1 not in A.party else 1
    xs = x0 if fs < 0 else x1
    OPEN = [O(OUT, 0, DX, "door", 5.0, 0.0, 9.7, 1.5), O(OUT, 0, -7.0, "win", 3.6, 3.0, 8.6), O(OUT, 0, 8.6, "win", 3.4, 3.0, 8.6),
            O(OUT, 2 - fs, 2.0, "tdoor", 7.0, 0.0, 9.0), O(OUT, 2 - fs, -5.6, "timber", 3.0, 3.6, 8.2),
            O(OUT, 2, -6.0, "timber", 3.2, 3.4, 8.2), O(OUT, 2, 5.5, "timber", 3.2, 3.4, 8.2)]
    rbase(OUT, zb, "planks")
    rstone_walls(OUT, OPEN, -0.36, MT, big=3.6, courses=(1.75, 2.0, 2.25))
    rcornice(OUT, MT)
    rlining(OUT, OPEN, 0.0, MT - 0.3)
    party_fill(OUT, MT + 0.5, zb)
    front_door(OUT, DX)
    assert A.party == {1}
    # -- jettied timber storey, the deck with the stair hole, the roof and its two dormers
    OUT2 = rect(x0, y0 - 1.2, x1, y1)
    bays = {0: "bwbwxwbwb", 1: "bxbx", 2: "bwbwbwb", 3: "bwbwb"}
    sx = ix1 - 2.0
    deck(x0 + 0.35, y0 - 1.2 + 0.35, x1 - 0.35, y1 - 0.35, Z2, [(sx - 2.1, 0.6, x1, y1)])
    timber_storey(OUT2, Z2, H2, bays, SHUT["teal"], ())
    for x in (x0 + 1.5, -4.0, 4.5, x1 - 1.5):
        A.beam(M, (x, y0 - 1.0, MT - 1.6), (x, y0 - 1.9, Z2 - 0.6), 0.7, 0.7, OAK, (1, 0, 0))
    A.box(A.body, M, ((x0 + x1) / 2, y0 - 1.85, Z2 - 0.35), (x1 - x0 + 0.8, 0.7, 0.7), OAK)
    cy = (y0 - 1.2 + y1) / 2
    d = y1 - y0 + 1.2 + 1.6
    A.roofing(M, (x0 + x1) / 2, cy, EAVE, x1 - x0 + 1.6, d, 10.6, TERRA, "x", 0.8, 0.1, PLASTERS[1])
    for x in (-6.0, 5.0):
        A.dormer(M, x, y0 - 0.4, EAVE + 1.4, TERRA)
    rtop = EAVE - 0.5 + 10.6
    sword_vane((x0 + x1) / 2 - 4.0, cy, rtop + 0.4, -0.3)
    rect_stack(-1.2, y1 - 3.0, 2.2, y1 - 0.4, Z2, rtop + 1.4)

    # -- ground floor: the cooperage (staves, hoops, barrels, a shaving horse, the workbench), the hearth, the stair
    hearth(wall_frame(OUT, 2, 0.5), 0, 0.0, 7.0, 7.0, MT - 0.3)
    rug(0.5, iy1 - 5.2, 7.0, 4.2, WINE, z=0.0)
    for x in (-2.2, 3.2):
        armchair(x, iy1 - 5.4, 0.0, face_yaw(0, 1), NAVY if x < 0 else WINE)
    npc(0.5, iy1 - 7.6, 0.0)
    workbench(-7.0, iy0 + 1.3, 6.0, 2.4, 0.0, PI, g=A.piece("Counter"))
    npc(-7.0, iy0 + 3.6, 0.0)
    for x, y, z in ((ix0 + 1.3, 6.6, 0.0), (ix0 + 1.3, 8.4 - 0.2, 0.0), (ix0 + 3.6, 8.2, 0.0), (ix0 + 1.3, 7.5, 2.8)):
        barrel(x, y, z, 1.05, 2.7)
    for k in range(6):
        A.box(A.props, M, (-7.4 + k * 0.55, iy1 - 0.7, 2.6), (0.4, 0.9, 5.2), LIGHTWOOD if k % 2 else OAK2, 0.0, Matrix.Rotation(-0.12, 3, "X"))
    for k in range(3):
        annulus(A.props, -1.0 + k * 0.2, -5.2, 1.0 - 0.1 * k, 1.2 - 0.1 * k, 0.05 + 0.25 * k, 0.25 + 0.25 * k, IRON, 14)
    sf = wf(-5.0, -1.4, 0.0, 0.3)
    A.box(A.props, sf, (0, 0, 1.6), (0.6, 5.0, 0.4), LIGHTWOOD, 0.0, Matrix.Rotation(0.18, 3, "X"))
    for s in (-1, 1):
        A.box(A.props, sf, (0, s * 2.0, 0.8), (1.6, 0.4, 1.6), OAK)
    bench_seat(-5.0, 1.6, 2.4, 0.0, 0.3)
    npc(-3.2, -1.6, 0.0)
    mana_lantern(M, -3.0, -2.0, MT - 0.8, 0.55, hang=True)
    stair(sx, iy0 + 1.0, 0.0, Z2, 3.8, "+y", 13, 1.2, 1)
    rail_run((sx - 2.1, 0.6), (sx - 2.1, 6.4), Z2)

    # -- upper floor (inside the plaster at 1.15 in from OUT2): two beds, a chest, a wardrobe, a table, crossed swords
    uy0, uy1 = y0 - 1.2 + 1.15, y1 - 1.15
    bed(-7.0, uy0 + 4.6, Z2, PI, cover=WINE)
    bed(-1.2, uy0 + 4.6, Z2, PI, cover=NAVY)
    chest(-7.0, uy0 + 10.2, Z2, 0.0)
    wardrobe(-6.0, uy1 - 1.25, Z2, 0.0)
    dining(2.4, 2.8, 4.6, 2.8, Z2, 2)
    npc(5.6, 2.8, Z2)
    crossed_swords(wf(-9.6, uy1, Z2, 0.0), 0, -0.2, 5.6, 3.2, NAVY)
    for x in (-5.0, 3.0):
        mana_lantern(M, x, 0.0, EAVE + 3.0, 0.55, hang=True)
    trusses((-8.0, 0.0, 8.0), y0 - 1.0, y1 - 0.2, EAVE + 0.2, cy, rtop - 0.8)

    # -- the front: hoop sign, lanterns, flower boxes on the jetty, the rune plaque
    Ff = out_frame(OUT, 0)
    trade_sign(Ff.f, Ff.lx((-7.0, y0)), -1.6, MT - 2.8, "hoop", hang=True)
    bracket_lantern(Ff.f, Ff.lx((DX - 3.6, y0)), 6.0)
    rune_plaque(wf(DX, y0 - 0.6, 0), 0, Z2 - 0.35, 4.4, 0.9)


# =========================================================================================================================
# #44 CHANDLER'S HOUSE: stone ground storey with a candle shop window and a fold-down shutter counter, a plastered upper
# storey, a side-gabled roof with a cross gable to the lane over a timber oriel bay; inside the candle shop, dipping vats
# and the wax store, the family hearth and table at the back
# =========================================================================================================================
def chandler():
    zb = rhouse("R44_Chandler", 44, 4444)
    OUT = plan(1.3, 1.35, 2.6, 1.5)
    x0, y0, x1, y1 = OUT[0][0], OUT[0][1], OUT[2][0], OUT[2][1]
    ix0, iy0, ix1, iy1 = inner(OUT)
    MT, Z2, H2 = 12.0, 12.6, 8.2
    EAVE = Z2 + H2
    fs = 1 if 1 not in A.party else -1
    DX = -4.6 * fs
    SX = 3.6 * fs
    OPEN = [O(OUT, 0, DX, "door", 4.8, 0.0, 9.5, 1.5), O(OUT, 0, SX, "open", 6.6, 2.8, 9.6, 1.6),
            O(OUT, 2, -4.0, "timber", 3.2, 3.4, 8.0), O(OUT, 2, 4.0, "timber", 3.2, 3.4, 8.0), O(OUT, 2 - fs, 0.0, "timber", 3.2, 3.4, 8.0)]
    rbase(OUT, zb, "flags")
    rstone_walls(OUT, OPEN, -0.36, MT, big=2.8, courses=(1.5, 1.75, 2.0))
    rcornice(OUT, MT)
    rlining(OUT, OPEN, 0.0, MT - 0.3)
    party_fill(OUT, MT + 0.5, zb)
    front_door(OUT, DX, 4.8, 7.6, deep=False)
    Ff = out_frame(OUT, 0)
    # the shop window: small panes over a fold-down shutter that is let down on chains as a counter for the candles
    lx = Ff.lx((SX, y0))
    A.box(A.glow, Ff.f, (lx, -0.3, 6.2), (6.6, 0.12, 6.4), GOLD)
    for x in (-2.2, 0.0, 2.2):
        A.box(A.R["Body_Frame"], Ff.f, (lx + x, -0.5, 6.2), (0.3, 0.35, 6.4), OAK)
    for z in (4.6, 6.4, 8.2):
        A.box(A.R["Body_Frame"], Ff.f, (lx, -0.5, z), (6.6, 0.35, 0.3), OAK)
    A.box(A.R["Body_Frame"], Ff.f, (lx, -1.5, 2.95), (7.0, 1.6, 0.35), OAK2)
    for s in (-1, 1):
        A.beam(Ff.f, (lx + s * 3.3, -2.2, 3.0), (lx + s * 3.3, -0.4, 7.4), 0.1, 0.1, IRON, (1, 0, 0), A.props)
    for k in range(9):
        h = 0.8 + 0.4 * (k % 3)
        A.box(A.props, Ff.f, (lx - 3.0 + k * 0.75, -1.3 - 0.5 * (k % 2), 3.12 + h / 2), (0.3, 0.3, h), WAX)
        if k % 3 == 1:
            A.box(A.glow, Ff.f, (lx - 3.0 + k * 0.75, -1.3 - 0.5 * (k % 2), 3.12 + h + 0.15), (0.14, 0.14, 0.3), GOLD)
    A.use("Stone_Base")
    A.box(A.stonework, Ff.f, (lx, -0.2, 1.4), (6.6, 1.4, 2.8), LIME[2], 0.06)

    # -- upper storey: plaster and timber, the oriel bay under the cross gable
    bays = {0: "bwbbwb" if fs > 0 else "bwbbwb", 1: "xbx" if 1 in A.party else "bwb", 2: "bwbwb", 3: "xbx" if -1 in A.party else "bwb"}
    timber_storey(OUT, Z2, H2, bays, SHUT["teal"], (0,), inner=False)
    curtains_timber(OUT, H2, Z2, bays, [0, 2] + ([1] if 1 not in A.party else [3]))
    ceiling(OUT, Z2)
    BX, BW = SX, 7.4
    of = wf(BX, y0, Z2 - 1.0)
    A.box(A.R["Body_Frame"], of, (0, -0.95, 0.4), (BW + 0.6, 1.9, 0.8), OAK)
    for k in range(4):
        A.beam(of, (-BW / 2 + 0.4 + k * (BW - 0.8) / 3, -0.4, -1.8), (-BW / 2 + 0.4 + k * (BW - 0.8) / 3, -1.6, 0.0), 0.5, 0.5, OAK2, (1, 0, 0))
    A.box(A.R["Body_Frame"], of, (0, -1.15, 4.6), (BW, 1.5, 7.6), PLASTERS[0])
    A.box(A.glow, of, (0, -1.95, 4.4), (BW - 2.0, 0.12, 4.4), GLOW)
    for x in (-BW / 2 + 0.3, -1.3, 1.3, BW / 2 - 0.3):
        A.box(A.R["Body_Frame"], of, (x, -2.0, 4.6), (0.55, 0.3, 7.6), OAK)
    for z in (1.0, 2.0, 6.8, 8.2):
        A.box(A.R["Body_Frame"], of, (0, -2.02, z), (BW, 0.32, 0.45), OAK2)
    for s in (-1, 1):
        A.box(A.props, of, (s * 2.4, -2.0, 4.4), (1.3, 0.08, 4.0), CURT[(A.plot + 1) % len(CURT)])
    cy = (y0 + y1) / 2
    d = y1 - y0 + 1.6
    A.roofing(M, (x0 + x1) / 2, cy, EAVE, x1 - x0 + 1.4, d, 6.0, TERRA, "x", 0.6, 0.0, PLASTERS[1])
    # the cross gable to the lane over the oriel
    A.roofing(M, BX, y0 + 1.85, EAVE - 0.4, BW + 1.0, 6.4, 4.8, TERRA, "y", 0.0, 0.4, PLASTERS[2])
    A.gable_front(M, BX, y0 - 1.25, EAVE - 0.4, BW + 1.0, 4.8, 0)
    A.win(wf(BX, y0 - 1.25, EAVE - 0.4), 0, 1.4, 2.6, 2.2, None, False, 0.63)
    rect_stack(-fs * 4.6 - 1.4, y1 - 3.8, -fs * 4.6 + 1.6, y1 - 0.8, EAVE - 1.0, EAVE + 4.2)
    A.box(A.props, M, (BX, y0 - 1.45, EAVE + 4.6), (0.4, 0.4, 0.9), IRON)
    crystal(A.glow, M, BX, y0 - 1.45, EAVE + 5.5, 0.35, 0.7, MANA)

    # -- ground floor: the shop counter by the window, candle racks and the dipping vat, the hearth and family table
    counter(SX, -1.6, 6.0, 2.4, 0.0, 0.0, 3.8)
    for k in range(10):
        A.box(A.props, M, (SX - 2.6 + k * 0.58, -1.7, 3.9 + 0.5), (0.3, 0.3, 1.0 + 0.25 * (k % 3)), WAX)
    npc(SX, 0.6, 0.0)
    shelf_rack(wall_frame(OUT, 1 if fs > 0 else 3, -3.0 if fs > 0 else 3.0), 0, 5.0, 2.4, 4, 1.2, 1.9, ("box", "jar"))
    vat(ix0 + 2.6 if fs > 0 else ix1 - 2.6, -4.6, 0.0, 1.4, 2.6, WAX, A.piece("Counter"))
    A.tube(A.props, M, ix0 + 2.6 if fs > 0 else ix1 - 2.6, -4.6, 2.6, 3.6, 0.15, 0.15, IRON, 6)
    rf = wf(-fs * 5.2, -0.4, 0.0)
    for s in (-1, 1):
        A.box(A.R["Body_Interior"], rf, (s * 2.4, 0, 3.6), (0.4, 0.4, 7.2), OAK)
    for z in (4.2, 5.8):
        A.box(A.props, rf, (0, 0, z), (5.2, 0.25, 0.25), LIGHTWOOD)
        for j in range(8):
            A.box(A.props, rf, (-2.0 + j * 0.57, 0, z - 0.9), (0.2, 0.2, 1.6), WAX)
    npc(-fs * 5.2, -2.6, 0.0)
    hearth(wall_frame(OUT, 2, fs * 5.0), 0, 0.0, 6.6, 6.8, MT - 0.3)
    dining(-fs * 3.0, 4.2, 4.8, 2.8, 0.0, 2, 0.0, NAVY)
    mana_lantern(M, -fs * 3.0, 4.2, MT - 0.8, 0.55, hang=True)
    armchair(fs * 5.0 - fs * 3.6, iy1 - 4.0, 0.0, face_yaw(fs, 1), WINE)

    # -- the front: candle sign, sconce, rune plaque, a planter
    rune_plaque(wf(DX, y0 + 0.6, 0), 0, 11.0, 3.8, 0.8)
    crystal_sconce(Ff.f, Ff.lx((DX - fs * 3.4, y0)), 6.0)


# =========================================================================================================================
# #45 POTTER'S HOUSE: all coursed stone, a side gable, a stone outside stair along the front up to the upper door, pots on
# every sill and step, a round kiln flue rising behind the ridge; inside the wheel, the kiln and racks of drying pots
# =========================================================================================================================
def potter():
    zb = rhouse("R45_Potter", 45, 4545)
    OUT = plan(1.3, 1.3, 4.3, 1.6)
    x0, y0, x1, y1 = OUT[0][0], OUT[0][1], OUT[2][0], OUT[2][1]
    ix0, iy0, ix1, iy1 = inner(OUT)
    MT, Z2, EAVE = 12.0, 12.6, 21.2
    fs = -1 if -1 not in A.party else 1
    DX = -fs * 6.2
    UX = -fs * 6.2
    OPEN = [O(OUT, 0, DX, "door", 5.0, 0.0, 9.6, 1.5),
            O(OUT, 2, -5.0, "timber", 3.4, 3.0, 8.2), O(OUT, 2, 4.0, "timber", 3.4, 3.0, 8.2), O(OUT, 2 - fs, 0.0, "timber", 3.4, 3.0, 8.2),
            O(OUT, 2 - fs, -4.5, "timber", 3.0, 3.4, 8.2)]
    OPEN2 = [O(OUT, 0, UX, "tdoor", 4.6, Z2, Z2 + 7.6), O(OUT, 0, fs * 1.0, "win", 3.4, Z2 + 2.4, Z2 + 7.2),
             O(OUT, 0, fs * 7.0, "win", 3.4, Z2 + 2.4, Z2 + 7.2),
             O(OUT, 2, -4.0, "timber", 3.2, Z2 + 2.4, Z2 + 6.6), O(OUT, 2, 5.0, "timber", 3.2, Z2 + 2.4, Z2 + 6.6),
             O(OUT, 2 - fs, 0.0, "timber", 3.2, Z2 + 2.4, Z2 + 6.6)]
    rbase(OUT, zb, "flags")
    rstone_walls(OUT, OPEN, -0.36, MT, big=2.6, courses=(1.25, 1.5, 1.75), colours=LIME + LIMED[:1])
    rcornice(OUT, MT, 0.4)
    rstone_walls(OUT, OPEN2, MT + 0.4, EAVE, big=2.6, courses=(1.25, 1.5, 1.75), colours=LIME + LIMED[:1])
    rlining(OUT, OPEN, 0.0, MT - 0.3)
    party_fill(OUT, MT + 0.4, zb)
    front_door(OUT, DX, deep=False)
    curtains_stone(OUT, OPEN2)
    ceiling(OUT, Z2)
    Ff = out_frame(OUT, 0)
    closed_door(Ff.f, Ff.lx((UX, y0)), Z2, Z2 + 7.6, 4.6)

    # -- the outside stair: a stone flight along the front from the lane up to a landing on an arch over the house door
    A.use("Stone_Base")
    SW = 2.6
    ys = y0 - 1.1 - SW / 2
    lx0 = UX - fs * 3.0
    steps = 12
    tread = 1.12
    rise = Z2 / steps
    for k in range(steps):
        top = (k + 1) * rise
        x = lx0 + fs * (k + 0.5) * tread
        A.box(A.stonework, M, (x, ys, (zb + top) / 2), (tread, SW, top - zb), LIME[k % 3] if k % 2 else LIMED[0], 0.06)
        if k % 2 == 0:
            A.tube(A.props, M, x, ys - 0.9, top, top + rng.uniform(0.8, 1.4), 0.45, 0.32, rng.choice(CLAY), 8)
    for s in (-1, 1):
        A.box(A.stonework, M, (UX + s * 2.9, ys, (zb + Z2 - 2.4) / 2), (1.2, SW, Z2 - 2.4 - zb), LIMED[1], 0.06)
    A.box(A.stonework, M, (UX, ys, Z2 - 1.2), (7.0, SW, 2.4), LIME[2], 0.06)
    rarch_dress(wf(UX, ys - SW / 2 + 1.4, 0), 0, 0, 7.6, 4.6, 1.2, glass=False, tracery=False, jamb_from=7.6, sill_stone=False, base=0.0)
    for k in range(steps // 2 + 1):
        x = lx0 + fs * (k * 2 + 0.5) * tread
        top = min(Z2, (k * 2 + 1) * rise)
        A.box(A.R["Body_Frame"], M, (x, ys - SW / 2 + 0.3, top + 1.6), (0.4, 0.4, 3.2), IRON)
    A.beam(M, (lx0 + fs * 0.5 * tread, ys - SW / 2 + 0.3, rise + 3.1), (lx0 + fs * steps * tread, ys - SW / 2 + 0.3, Z2 + 3.1), 0.35, 0.35, IRON, (0, 0, 1), A.R["Body_Frame"])
    A.box(A.R["Body_Frame"], M, (UX, ys - SW / 2 + 0.3, Z2 + 3.1), (6.8, 0.35, 0.35), IRON)

    # -- roof: side gable, the round kiln flue behind the ridge, a chimney
    cy = (y0 + y1) / 2
    d = y1 - y0 + 1.6
    A.roofing(M, (x0 + x1) / 2, cy, EAVE, x1 - x0 + 1.5, d, 8.6, TERRA, "x", 0.7, 0.0, LIME[2])
    rtop = EAVE - 0.5 + 8.6
    KX, KY = fs * 4.0, y1 - 2.2
    A.use("Stone_Chimney")
    A.tube(A.stonework, M, KX, KY, EAVE - 2.0, rtop + 3.0, 1.9, 1.5, LIMED[0], 14)
    for z in (EAVE + 2.0, rtop + 1.0):
        A.tube(A.stonework, M, KX, KY, z, z + 0.5, 2.2, 2.2, TRIM[0], 14)
    A.tube(A.stonework, M, KX, KY, rtop + 3.0, rtop + 3.6, 1.9, 1.9, TRIM[1], 14)
    A.tube(A.props, M, KX, KY, rtop + 3.6, rtop + 3.62, 1.2, 1.2, COAL, 10)
    rect_stack(-fs * 6.0 - 1.4, y1 - 3.4, -fs * 6.0 + 1.6, y1 - 0.6, EAVE - 1.0, rtop + 0.8)

    # -- ground floor: the kiln, the wheel, racks of pots drying, a clay bin, the hearth and table
    A.use("Stone_Chimney")
    A.tube(A.stonework, M, KX, iy1 - 3.6, 0.0, 4.0, 3.2, 3.0, LIMED[1], 16)
    dome_pts = 5
    for k in range(dome_pts):
        a0, a1 = PI / 2 * k / dome_pts, PI / 2 * (k + 1) / dome_pts
        A.tube(A.stonework, M, KX, iy1 - 3.6, 4.0 + 2.6 * math.sin(a0), 4.0 + 2.6 * math.sin(a1), 3.0 * math.cos(a0), max(0.9, 3.0 * math.cos(a1)), LIME[k % 3], 16)
    A.tube(A.stonework, M, KX, iy1 - 3.6, 6.4, MT - 0.3, 1.0, 1.0, LIMED[0], 12)
    A.box(A.glow, M, (KX, iy1 - 6.75, 1.4), (1.8, 0.2, 1.6), EMBER)
    A.box(A.stonework, M, (KX, iy1 - 6.7, 2.4), (2.6, 0.4, 0.5), TRIM[0])
    npc(KX - fs * 3.8, iy1 - 7.0, 0.0)
    wf_ = wf(-fs * 2.0, -2.0, 0.0)
    A.tube(A.R["Body_Interior"], wf_, 0, 0, 0.0, 2.4, 1.2, 0.8, OAK2, 12)
    A.tube(A.props, wf_, 0, 0, 2.4, 2.6, 1.3, 1.3, LIGHTWOOD, 14)
    A.tube(A.props, wf_, 0, 0, 2.6, 3.6, 0.6, 0.45, CLAY[0], 10)
    stool(-fs * 2.0, -4.2, 0.0)
    npc(-fs * 2.0 + 2.2, -4.0, 0.0)
    rk = wall_frame(OUT, 1 if fs < 0 else 3, -1.5)
    shelf_rack(rk, 0, 6.4, 1.6, 4, 1.4, 2.0, ("jar", "jar", "jar"))
    rk2 = wall_frame(OUT, 0, fs * 3.0)
    shelf_rack(rk2, 0, 5.6, 2.2, 3, 1.2, 2.2, ("jar", "plate", "jar"))
    A.box(A.R["Body_Interior"], M, (fs * 6.8, -4.8, 1.2), (3.6, 2.4, 2.4), OAK2)
    A.box(A.props, M, (fs * 6.8, -4.8, 2.5), (3.2, 2.0, 0.3), CLAY[3])
    hearth(wall_frame(OUT, 2, -fs * 4.5), 0, 0.0, 6.6, 6.8, MT - 0.3)
    dining(-fs * 4.5, 2.2, 4.6, 2.8, 0.0, 2, 0.0, NAVY)
    mana_lantern(M, 0.0, 0.0, MT - 0.8, 0.55, hang=True)

    # -- the front: pots on the sills, the pot sign, a rune plaque by the upper door, a lantern
    for o in OPEN2:
        if edge_of(OUT, o[0]) == 0 and o[1] == "win":
            pots_row(Ff.f, Ff.lx(o[0]) - 1.6, Ff.lx(o[0]) + 1.6, o[3] - 0.2, -1.3)
    rune_plaque(wf(UX, y0 + 0.6, 0), 0, Z2 + 8.6, 4.0, 0.7)
    trade_sign(Ff.f, Ff.lx((fs * 4.4, y0)), -1.1, 6.6, "pot")
    bracket_lantern(Ff.f, Ff.lx((fs * 9.0, y0)), 5.6)


# =========================================================================================================================
# #46 COBBLER'S HOUSE: stone ground storey with a low bow window, a jettied half-timbered upper storey with its gable to
# the lane and a second jetty in the gable, a boot sign; inside the cobbler's bench, lasts and boots, the hearth and table
# =========================================================================================================================
def cobbler():
    zb = rhouse("R46_Cobbler", 46, 4646)
    OUT = plan(1.5, 1.5, 3.0, 1.3)
    x0, y0, x1, y1 = OUT[0][0], OUT[0][1], OUT[2][0], OUT[2][1]
    ix0, iy0, ix1, iy1 = inner(OUT)
    MT, Z2, H2 = 12.0, 12.6, 8.4
    EAVE = Z2 + H2
    fs = 1 if 1 not in A.party else -1
    DX = fs * 4.6
    BX = -fs * 3.6
    OPEN = [O(OUT, 0, DX, "door", 4.8, 0.0, 9.5, 1.5), O(OUT, 0, BX, "open", 7.0, 2.0, 7.6, 1.4),
            O(OUT, 2, -4.0, "timber", 3.2, 3.4, 8.0), O(OUT, 2, 4.0, "timber", 3.2, 3.4, 8.0), O(OUT, 2 - fs, -1.5, "timber", 3.2, 3.4, 8.0)]
    rbase(OUT, zb, "planks")
    rstone_walls(OUT, OPEN, -0.36, MT, big=3.4)
    rcornice(OUT, MT)
    rlining(OUT, OPEN, 0.0, MT - 0.3)
    party_fill(OUT, MT + 0.5, zb)
    front_door(OUT, DX, 4.8, 7.6, deep=False)
    Ff = out_frame(OUT, 0)
    # the low bow window: a three-sided glazed oak bay on a stone base, a little lead roof
    lx = Ff.lx((BX, y0))
    bf = Ff.f @ frame(lx, 0, 0)
    A.use("Stone_Base")
    pts = [(-3.8, -0.4), (-2.6, -1.9), (2.6, -1.9), (3.8, -0.4)]
    extrude(A.stonework, bf, [(p[0], p[1]) for p in pts] + [(3.8, 0.3), (-3.8, 0.3)], "z", -0.36, 2.0, LIME[1])
    extrude(A.stonework, bf, [(p[0] * 1.05, p[1] - 0.15) for p in pts] + [(4.0, 0.3), (-4.0, 0.3)], "z", 2.0, 2.4, TRIM[0])
    for a, b in zip(pts, pts[1:]):
        F = Face(a, b, 2.4, bf)
        A.box(A.glow, F.f, (0, 0.25, 2.6), (F.L - 0.4, 0.12, 5.2), GLOW)
        for t in (-0.5, 0.0, 0.5):
            A.box(A.R["Body_Frame"], F.f, (t * (F.L - 0.6), 0.05, 2.6), (0.3, 0.35, 5.2), OAK)
        for z in (0.1, 2.6, 5.15):
            A.box(A.R["Body_Frame"], F.f, (0, 0.05, z), (F.L, 0.35, 0.3), OAK2)
    extrude(A.roof, bf, [(p[0] * 1.08, p[1] - 0.35) for p in pts] + [(4.1, 0.2), (-4.1, 0.2)], "z", 7.7, 8.1, TEALD[0])
    extrude(A.roof, bf, [(p[0] * 0.95, p[1] * 0.7 + 0.1) for p in pts] + [(3.7, 0.2), (-3.7, 0.2)], "z", 8.1, 8.6, TEALD[1])
    boots(bf, -2.2, -1.3, 2.4, 6)

    # -- jettied timber storey with the gable to the lane (ridge along y) and a second jetty in the gable
    OUT2 = rect(x0, y0 - 1.2, x1, y1)
    bays = {0: "bwbwbwb", 1: "xbx" if 1 in A.party else "bwbwb", 2: "bwbwb", 3: "xbx" if -1 in A.party else "bwbwb"}
    deck(x0 + 0.35, y0 - 1.2 + 0.35, x1 - 0.35, y1 - 0.35, Z2)
    timber_storey(OUT2, Z2, H2, bays, SHUT["brown"], (), inner=False)
    curtains_timber(OUT2, H2, Z2, bays, [i for i in range(4) if "w" in bays[i]])
    for x in (x0 + 1.4, -3.4, 3.4, x1 - 1.4):
        A.beam(M, (x, y0 - 1.0, MT - 1.6), (x, y0 - 1.9, Z2 - 0.6), 0.7, 0.7, OAK, (1, 0, 0))
    A.box(A.body, M, ((x0 + x1) / 2, y0 - 1.85, Z2 - 0.35), (x1 - x0 + 0.8, 0.7, 0.7), OAK)
    cx = (x0 + x1) / 2
    span = x1 - x0 + 1.6
    A.roofing(M, cx, (y0 - 1.2 + y1) / 2 - 0.0, EAVE, span, y1 - y0 + 1.2 + 0.4, 7.8, TERRA, "y", 0.5, 0.0, PLASTERS[2])
    rtop = EAVE - 0.5 + 7.8
    A.box(A.body, M, (cx, y0 - 1.95, EAVE - 0.3), (span - 0.6, 0.8, 0.8), OAK)
    gf = wf(cx, y0 - 1.75, EAVE)
    A.gable_front(M, cx, y0 - 1.75, EAVE, span, 7.8, 0)
    A.win(gf, 0, 2.6, 3.4, 3.4, None, False, 0.5)
    for s in (-1, 1):
        A.win(gf, s * 5.2, 1.8, 2.2, 2.2, None, False, 0.5)
    A.box(A.props, M, (cx, y0 - 1.6, rtop + 0.3), (0.35, 0.35, 0.8), IRON)
    crystal(A.glow, M, cx, y0 - 1.6, rtop + 0.95, 0.3, 0.55, MANA)
    rect_stack(-fs * 6.0 - 1.4, y1 - 4.6, -fs * 6.0 + 1.6, y1 - 1.6, EAVE - 1.0, rtop - 1.8)

    # -- ground floor: the cobbler's bench under the bow window, lasts and boot racks, the hearth and the table
    workbench(BX, -4.2, 6.0, 2.4, 0.0, 0.0, tools=False, g=A.piece("Counter"))
    for k in range(5):
        A.box(A.props, M, (BX - 2.4 + k * 1.1, -4.4, 4.1), (0.5, 0.9, 0.5), LEATHER[k % 3])
    stool(BX - 1.4, -1.6, 0.0)
    stool(BX + 1.6, -1.6, 0.0)
    npc(BX, -0.4, 0.0)
    rk = wall_frame(OUT, 1 if fs < 0 else 3, -2.0)
    for z in (1.0, 3.2, 5.4):
        A.box(A.R["Body_Interior"], rk, (0, -0.7, z), (7.0, 1.4, 0.3), OAK2)
        boots(rk, -3.0, -0.8, z + 0.15, 7)
    hearth(wall_frame(OUT, 2, fs * 4.0), 0, 0.0, 6.6, 6.8, MT - 0.3)
    for x in (fs * 1.6, fs * 6.4):
        armchair(x, iy1 - 4.6, 0.0, face_yaw(0, 1), WINE if x * fs < 3 else NAVY)
    rug(fs * 4.0, iy1 - 4.0, 7.0, 4.0, NAVY, z=0.0)
    dining(-fs * 4.6, 3.0, 4.6, 2.8, 0.0, 2, 0.0, LINEN)
    npc(-fs * 4.6, 6.0, 0.0)
    crossed_swords(wall_frame(OUT, 2, -fs * 4.6), 0, -0.2, 7.0, 3.0, WINE)
    mana_lantern(M, 0.0, 0.0, MT - 0.8, 0.55, hang=True)

    # -- the front: the boot sign under the jetty, a sconce, the rune plaque on the jetty beam, flowers
    trade_sign(Ff.f, Ff.lx((BX, y0)), -1.95, MT - 1.9, "boot", hang=True)
    crystal_sconce(Ff.f, Ff.lx((DX + fs * 3.4, y0)), 6.0)
    rune_plaque(wf(DX, y0 - 0.6, 0), 0, Z2 - 0.35, 4.0, 0.8)
