"""Density pass job 4, south of the plaza, in TRUE WORLD COORDINATES: one FBX (out/rows4.fbx), insert at the world origin.
Row G, Cobblers Row (north side of Tanners Lane east, doors face the lane):
  #68 Tanner's House          R68_Tanner_*       stone and timber under a side gable crossed by a stone-ended gable over a
                                                  canted bay, hide frames stretched in the yard
  #69 Smith's Widow's House   R69_SmithWidow_*   (full) two storeys of stone, side gable, a timber outside stair up the free
                                                  gable to the upper door, an old anvil for a door step, ivy up the front
  #70 Brewer's House          R70_Brewer_*       jettied timber storey and a gable to the lane, a hop bine over the door, a
                                                  stack of casks by it
  #71 Apprentice Mage's House R71_Mage_*         half-hipped roof over a timber storey, a gallery balcony the width of the
                                                  front, a crooked stone chimney crowned with a mana crystal
Row I, Podium Row South-West (curved, faces the plaza across the ring lane):
  #77 Spice-seller's House    R77_Spice_*        side gable, a stone outside stair along the front to the lodger's door, a
                                                  striped awning over the spice counter window
  #78 Fishwife's House        R78_Fishwife_*     jettied gable to the lane on curved brackets, a teal-blue door, a salt-cod rack
  #79 Scholar's Lodging       R79_Scholar_*      (full) ashlar upper storey, half-hipped roof, a window-seat bay, a balcony,
                                                  a book-lined upper room
  #80 Old Adventurer's Lodging R80_Adventurer_*  all stone, a steep gable to the lane, a battered shield and spear over the door
Row J, Podium Row South-East (curved):
  #81 Gardener's House        R81_Gardener_*     hipped roof, a round corner turret with a teal cone, roses climbing the front
  #82 Woodcarver's House      R82_Woodcarver_*   (full) side gable between crow-stepped stone gables, a carved bargeboard gablet
                                                  over the door, a carved bear by it
  #83 Bell-founder's House    R83_Bellfounder_*  side gable with two gabled dormers, a bronze bell hung under the gable verge
  #84 Hatter's House          R84_Hatter_*       cross gable over a two-storey timber oriel full of hats, a hat-shaped sign
Curved rows: each house turns with its plot (true yaw). Every alley between two turned houses has a wedge-shaped stone
party flank on the wider house, its outer face turned half the angle between them, so the alleys keep an even width.
Colours come only from city_palette.py. Local frame of each: origin at the plot centre on the plot floor (density_plots.json),
front door towards local -Y; ground floor FL = 1.5 over the plot floor. #69/#70 share a party wall (each builds half a
stone link to the shared plot line).
Mesh groups (each rolls over to a new mesh before 15000 triangles):
  <B>_Stone_*  <B>_Body_*              collide    walls, plinths, floors, steps, linings, stairs, decks, frames
  <B>_Roof*, <B>_Props*, <B>_Glow*     no collide
  <B>_Seat_<n>  <B>_Bed_<n>  <B>_Counter_<n>  <B>_NPC_<n> (0.5 stud markers, no collide)"""
import sys

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\craft_lib.py").read(), globals())
exec(open(ART + r"\craft_props.py").read(), globals())
exec(open(ART + r"\craft_build.py").read(), globals())
exec(open(ART + r"\housesa_lib.py").read(), globals())
exec(open(ART + r"\rows3_lib.py").read(), globals())
exec(open(ART + r"\rows4_lib.py").read(), globals())

MT, Z2 = 14.0, 14.6


def sides(Y0, Y1, win=()):
    """Wall lines X0, X1: 1.5 margin + link on a party side, the wedge flank's room on a curved-row side, room for window
    sills on a windowed side, otherwise the footing's 1.1 past the 2 stud margin."""
    xs = {}
    for s in (-1, 1):
        if s in A.party:
            xs[s] = A.hw - 2.7
        elif s in A.wedge:
            xs[s] = A.hw - 2.85 - (Y1 - Y0 + 0.8) * math.tan(A.wedge[s] / 2)
        elif s in win:
            xs[s] = A.hw - 3.7
        else:
            xs[s] = A.hw - 3.15
    return -round(xs[-1], 2), round(xs[1], 2)


def wall_edges():
    """hwalls edges: a wedge side is walled by its wedge flank instead."""
    return [i for i in range(4) if not ((i == 1 and 1 in A.wedge) or (i == 3 and -1 in A.wedge))]


def wedges(X0, X1, Y0, Y1):
    for s in A.wedge:
        wedge4(s, X1 if s > 0 else X0, Y0, Y1, MT - 0.4)


def front_bits(Ff, Y0, DX, lamp_x, sign_x, kind, z_sign=11.6, room=None):
    room = Y0 - A.lim[2] if room is None else room
    runes(Ff.f @ frame(0, -0.9, 0), Ff.lx((DX, Y0)), 12.4, 4.0)
    if lamp_x is not None:
        wall_mana(Ff.f, Ff.lx((lamp_x, Y0)), 7.4, min(2.4, room - 0.8))
    trade_sign4(Ff.f, Ff.lx((sign_x, Y0)), z_sign, kind, min(2.4, room - 0.6))


def steps(DX, Y0, w=7.0, depth=2.2, flights=(-1, 1)):
    if Y0 - depth < A.lim[2] - 0.01:
        allow_front(A.lim[0], A.lim[1], FL + 0.1, 0.3)
    return stoop(DX, Y0, w, depth, flights)


# =========================================================================================================================
# #68 TANNER'S HOUSE: coursed stone below, a timbered storey above under a side gable, crossed at the east end by a front
# gable with a stone gable wall over a canted bay window; hide frames stretched in the yard on the west, a tanning vat.
# Inside a currier's shop: the beam with hides over it, a currying bench, leather rolls, a fireside and a kitchen.
# =========================================================================================================================
def tanner():
    begin4("R68_Tanner", 68, 6868)
    Z3 = 22.6
    Y0, Y1 = -8.8, 9.3
    X0, X1 = sides(Y0, Y1, (-1,))
    OUT = rect(X0, Y0, X1, Y1)
    DX, BX = -3.0, 6.2
    Ff = Face(OUT[0], OUT[1])
    bay_hole = (Ff.lx((BX, Y0)) - 2.6, Ff.lx((BX, Y0)) + 2.6, FL + 3.0, FL + 8.4)
    OPEN = [door2((DX, Y0)), win2((X0, -3.0)), win2((X0, 4.4)), win2((-5.0, Y1)), win2((5.0, Y1))]
    RX0, RY0, RX1, RY1 = ground4(OUT, OPEN, MT, "flags", (DX, 5.0), extra={0: [bay_hole]})
    zb = ground_low([(BX - 5, Y0 - 2), (BX + 5, Y0 - 2), (BX + 5, Y0), (BX - 5, Y0)]) - 0.6
    bay_window(BX, Y0, zb, FL + 2.55, 7.4, 1.5, 5.0)
    BAYS = {0: "bwxbwb", 1: "xwx", 2: "bwxwb", 3: "xbwx"}
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, SHUT["brown"], False)
    curtains_timber((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, [WINE, hexc(CITY_GREEN_ROOF[1]), LINEN])
    deck(X0 + 0.9, X1 - 0.9, Y0 + 0.9, Y1 - 0.9, Z2)
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    RISE = 6.6
    side_gable(cx, cy, Z3, Z3 + 0.1, X1 - X0, Y1 - Y0, RISE, 0.9, 0.5, PLASTERS[1])
    # the cross gable over the bay: a stone gable wall with a round loft light, its roof running back into the main one
    CW, CD = 9.2, cy - Y0 + 0.4
    gm = M @ frame(BX, Y0 + CD / 2, 0, PI / 2)
    A.gable(gm, 0, 0, Z3 + 0.3, CD, CW, 5.0, TERRA, 0.7, 0.6, None, 2.4, False)
    gf = M @ frame(BX, Y0, 0)
    gable_end(gm, 0, -CD / 2, -1, Z3 - 0.2, Z3 + 0.3, CW, 5.0, 0.7, LIME[1], 0.9, False)
    verge_coping(gf, CW / 2, Z3 + 0.3, 5.0, CW / 2 + 0.7, 5, 0.9)
    extrude(A.stonework, gf, circle(0, Z3 + 2.0, 1.3, 14), "y", -0.75, -0.45, TRIM[0])
    extrude(A.glow, gf, circle(0, Z3 + 2.0, 0.9, 14), "y", -0.82, -0.7, GLOW)
    crystal(A.glow, gm, -CD / 2 - 0.4, 0, Z3 + 0.3 + 5.0 - 0.2, 0.3, 1.1)
    chimney_back(-6.0, Y1 - 0.6, FL + 9.0, 29.0)

    # -- the yard: hide frames stretched to the west, a vat with a hide over its rim, a lamp and the sign
    steps(DX, Y0, 7.0, 2.2)
    front_bits(Ff, Y0, DX, -9.2, X1 - 0.9, "hide")
    hide_rack(-9.0, -9.9, G(-9.0, -9.9) - 0.1, 0.0, 4.4, 5.6, 1)
    hide_rack(-9.4, -9.6, G(-9.4, -9.6) - 0.1, 0.04, 3.4, 4.6, 1)
    tan_vat(X1 - 0.4, -9.8, G(X1 - 0.4, -9.8) - 0.15, 1.0, 2.2)
    hide_draped(X1 - 0.4, -9.8, G(X1 - 0.4, -9.8) + 2.05, 0.2, 2.2, 1.0, HIDE[0])

    # -- inside: the currier's shop (hides over a beam, a currying bench, leather rolls), fireside and kitchen
    A.box(A.R["Body_Interior"], M, (-4.0, 1.0, FL + 9.6), (10.0, 0.6, 0.6), OAK)
    for k, x in enumerate((-8.0, -5.4, -2.8, -0.2)):
        hide_draped(x, 1.0, FL + 9.95, PI / 2 + 0.1 * k, 2.4, 3.2, HIDE[k % 3])
    g, f = workbench(-6.0, RY0 + 1.5, 6.4, 2.6, FL, PI, False, True, A.piece("Counter"))
    A.box(A.props, f, (0.4, 0.2, 3.9), (4.0, 1.8, 0.12), HIDE[1])
    stool(-6.0, RY0 + 3.6, FL)
    g, f = counter(BX, RY0 + 2.6, 5.4, 2.2, FL, 0.0, 3.8)
    for k in range(4):
        A.tube(A.props, f @ frame(-1.8 + k * 1.2, 0, 4.25) @ Matrix.Rotation(PI / 2, 4, "X"), 0, 0, -0.9, 0.9, 0.4, 0.4, HIDE[k % 3], 8)
    bench_seat(BX, -4.2, 4.8, FL, 0.0)
    shelf(IW(RX1, 1.0, -PI / 2), 0.0, 6.0, FL + 1.2, 3, 1.3, 2.2)
    tan_vat(RX1 - 1.6, RY1 - 1.6, FL, 1.2, 2.4)
    hearth(IW(-6.0, RY1, 0.0), 7.0, 9.0)
    armchair(-8.0, 4.6, PI + 0.3, FL, WINE)
    armchair(-4.0, 4.6, PI - 0.3, FL, NAVY)
    rug(-6.0, 3.6, 6.4, 4.0, WINE)
    kitchen(IW(3.4, RY1, 0.0), 0.0, 6.4)
    dtable(3.4, 3.2, 4.0, 2.8, 0.0, FL, 3.4, True, False, LINEN)
    chair(1.0, 3.2, -PI / 2)
    chair(5.8, 3.2, PI / 2)
    crossed_swords(IW(RX0, 1.0, PI / 2), 0.0, FL + 7.4, 0.9)
    chandelier(0.0, 0.0, 9.8, 13.2, 2.2, 6)
    npc(-6.0, RY0 + 4.2)
    npc(BX, RY0 + 4.6)
    npc(-2.0, 3.0)


# =========================================================================================================================
# #69 SMITH'S WIDOW'S HOUSE (full): two storeys of coursed stone under a side gable, a timber outside stair climbing the
# free east gable wall to an upper door, ivy up the front, her late husband's anvil laid at the foot of the door steps.
# Inside the cold forge kept as he left it, her parlour and kitchen; upstairs her bedroom and sewing corner.
# =========================================================================================================================
def smith_widow():
    begin4("R69_SmithWidow", 69, 6969)
    Z3 = 23.0
    Y0, Y1 = -8.8, 9.3
    X0, _ = sides(Y0, Y1)
    X1 = A.hw - 2.0 - 4.1
    OUT = rect(X0, Y0, X1, Y1)
    DX = 2.4
    OPEN = [door2((DX, Y0)), win2((-6.2, Y0), 3.4), win2((-6.0, Y1)), win2((4.0, Y1))]
    RX0, RY0, RX1, RY1 = ground4(OUT, OPEN, MT, "flags", (DX, 5.0), big=3.4, courses=(1.75, 2.0, 2.25))
    link(-1, X0, Y0 + 0.8, Y1 - 0.8, Z2)
    A.allow.append((-A.hw - 0.2, X0, Y0 + 0.1, Y1 - 0.1, -50, Z2 + 0.7))
    UD = 5.6
    OPEN2 = [win2((-6.0, Y0), 3.4, Z2 + 1.6, Z2 + 5.2), win2((2.4, Y0), 3.4, Z2 + 1.6, Z2 + 5.2),
             win2((-6.0, Y1), 3.0, Z2 + 1.6, Z2 + 5.2), win2((4.0, Y1), 3.0, Z2 + 1.6, Z2 + 5.2), (((X1, UD)), "door", 4.6, Z2 + 0.02, Z2 + 5.6, 1.3),
             win2((X1, -3.6), 3.0, Z2 + 1.6, Z2 + 5.2)]
    A.use("Stone_Walls", "Body_Frame")
    hwalls(OUT, OPEN2, Z2 - 0.05, Z3, big=3.4, courses=(1.75, 2.0, 2.25))
    A.use("Stone_Base", "Body_Interior")
    hlinings(OUT, OPEN2, Z2, Z3 - 0.4, inset=0.85, tl=0.55, wains=False)
    curtains_stone(OUT, OPEN2, [WINE, LINEN, hexc(CITY_GREEN_ROOF[0])])
    A.use("Stone_Walls")
    ring(A.stonework, OUT, -0.35, 0.95, Z3, Z3 + 0.5, TRIM)
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    RISE = 8.0
    side_gable(cx, cy, Z3 + 0.45, Z3 + 0.55, X1 - X0, Y1 - Y0, RISE, 1.0, 0.5, PLASTERS[0])
    sword_vane(cx, cy, Z3 + 0.55 - 0.5 + RISE + 0.4, 0.3, 0.7)
    chimney_back(4.0, Y1 - 0.6, FL + 9.0, 32.6)
    chimney_back(-8.0, Y1 - 0.6, FL + 8.6, 32.2, 3.0, 9.0, 1)

    # the outside stair up the east gable wall to the upper door
    Fe = Face(OUT[1], OUT[2])
    timber_stair(Fe.f, Fe.lx((X1, Y0 + 0.6)), Fe.lx((X1, UD - 2.6)), G(X1 + 2.0, Y0 + 0.6) + 0.1, Z2, 3.6, 5.0)
    A.box(A.R["Body_Frame"], Fe.f, (Fe.lx((X1, UD)), -0.6, Z2 + 7.6), (6.0, 1.4, 0.6), OAK)
    for s in (-1, 1):
        A.beam(Fe.f, (Fe.lx((X1, UD)) + s * 2.6, -0.3, Z2 + 5.2), (Fe.lx((X1, UD)) + s * 2.6, -1.3, Z2 + 7.4), 0.5, 0.5, OAK2, (1, 0, 0), A.R["Body_Frame"])
    A.box(A.R["Body_Interior"], M, (X1 - 0.85 - 0.25, UD + 1.9, Z2 + 3.6), (0.5, 0.6, 6.8), OAK2)
    # the front: ivy, the anvil step, a lamp, the sign
    Ff = Face(OUT[0], OUT[1])
    ivy_wall(Ff.f, Ff.lx((X0 + 0.6, Y0)), Ff.lx((-10.0, Y0)), 0.5, 21.0, 46)
    ivy_wall(Ff.f, Ff.lx((-3.0, Y0)), Ff.lx((-1.8, Y0)), 0.5, 9.0, 10)
    zl = steps(DX, Y0, 7.0, 2.2, (1,))
    anvil_step(DX - 5.0, Y0 - 1.2, G(DX - 5.0, Y0 - 1.2) - 0.75, 0.0)
    front_bits(Ff, Y0, DX, -2.4, -11.0, "anvil")
    flowerbox(Ff.f, Ff.lx((-6.2, Y0)), 3.9, 3.4)

    # -- ground floor: the cold forge on the west, her parlour and kitchen on the east
    A.use("Stone_Base")
    forge = F_(-8.0, RY1 - 2.0, FL)
    A.box(A.piece("Counter"), forge, (0, 0, 1.6), (6.0, 3.6, 3.2), LIMED[0], 0.08)
    A.box(A.props, forge, (0, -0.2, 3.25), (4.4, 2.6, 0.12), IRON)
    A.box(A.props, forge, (0, 0.6, 5.8), (5.0, 2.4, 4.8), LIMED[1], 0.08)
    anvil(F_(-6.8, RY1 - 6.2, FL, 0.2), A.piece("Counter"))
    tool_wall(IW(RX0, -2.6, PI / 2), -3.0, 3.0, FL + 4.0, FL + 9.0)
    bellows(-10.6, RY1 - 3.8, FL, 0.0)
    A.barrel(F_(RX0 + 1.4, RY0 + 1.4), 0, 0, 1.0, 2.6, 0.0)
    hearth(IW(4.0, RY1, 0.0), 7.0, 9.0)
    armchair(2.4, 4.4, PI + 0.3, FL, WINE)
    armchair(6.0, 4.4, PI - 0.4, FL, hexc(CITY_GREEN_ROOF[1]))
    rug(4.2, 3.6, 6.0, 4.0, NAVY)
    kitchen(IW(RX1, -1.2, -PI / 2), 0.0, 6.0)
    dtable(3.2, -3.8, 4.4, 3.0, 0.0, FL, 3.4, True, False, LINEN)
    chair(3.2, -6.0, 0.0)
    chair(0.6, -3.8, -PI / 2)
    crossed_swords(IW(RX0, 3.6, PI / 2), 0.0, FL + 8.0, 0.9, WINE)
    npc(-4.2, -4.0)
    npc(4.0, 1.2)
    npc(-1.0, 2.0)
    chandelier(-1.0, -0.6, 9.8, 13.2, 2.2, 6)
    # the stair along the party wall, her rooms above
    HOLE = (RX0, RX0 + 4.4, -2.2, RY1)
    deck(X0 + 1.0, X1 - 1.0, Y0 + 1.0, Y1 - 1.0, Z2, holes=[HOLE], jspan=(RY0, RY1))
    railing([(RX0 + 4.4, 5.8), (RX0 + 4.4, -2.2), (RX0 + 0.2, -2.2)], Z2)
    sy0 = RY1 - 12.4
    stair(RX0 + 2.1, sy0, 12.4, FL, Z2, 4.0, 0.0, rail=1)
    bed(5.0, RY1 - 4.2, 0.0, Z2, True, WINE, True)
    chest(5.0, 2.8, 0.0, Z2, 3.4, None, True)
    wardrobe(IW(RX1, -4.4, -PI / 2), 0.0, 4.0, 7.0, 1.8, Z2)
    g, f = dtable(-2.4, RY0 + 1.8, 4.6, 2.4, 0.0, Z2, 3.4, True)
    A.box(A.props, f, (0.6, 0, 3.46), (2.4, 1.4, 0.12), LINEN)
    A.box(A.props, f, (-1.4, 0.2, 3.7), (0.9, 0.9, 0.5), WINE)
    chair(-2.4, RY0 + 3.8, 0.0, Z2)
    armchair(-2.0, 3.6, PI, Z2, NAVY)
    rug(1.0, 0.0, 7.0, 4.6, WINE, GOLD, Z2)
    sword(IW(-0.6, RY1, 0.0), 0.0, -0.5, Z2 + 8.4, 4.4, WINE)
    shield(IW(1.6, RY1, 0.0), 0.0, -0.1, Z2 + 6.2, 2.4, NAVY, "heater")
    mana_lantern(M, 1.0, 0.0, Z3 - 1.0, 0.8)
    npc(1.0, -2.6, Z2)
    npc(-2.4, 2.0, Z2)


# =========================================================================================================================
# #70 BREWER'S HOUSE: stone below, a jettied half-timbered storey and a gable to the lane over it, a hop bine trained
# over the door, a stack of casks in the yard; inside the brewhouse: a mash tun, a copper over the fire, racked casks, a
# tasting counter with tankards and benches.
# =========================================================================================================================
def brewer():
    begin4("R70_Brewer", 70, 7070)
    Z3 = 18.6
    Y0, Y1 = -7.0, 8.3
    X0, X1 = sides(Y0, Y1)
    OUT = rect(X0, Y0, X1, Y1)
    DX = 0.6
    OPEN = [door2((DX, Y0), 5.4, 8.4), win2((-6.6, Y0), 3.4), win2((7.8, Y0), 2.6), win2((-3.6, Y1)), win2((5.4, Y1))]
    RX0, RY0, RX1, RY1 = ground4(OUT, OPEN, MT, "flags", (DX, 5.4), ins=0.65, big=2.6)
    link(1, X1, Y0 + 0.8, Y1 - 0.8, Z2)
    A.allow.append((X1, A.hw + 0.2, Y0 + 0.1, Y1 - 0.1, -50, Z2 + 0.7))
    JY = Y0 - 0.8
    BAYS = {0: "bwxwbwb", 1: "xbx", 2: "bxwxb", 3: "xbx"}
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, JY, X1, Y1), Z2, Z3 - Z2, BAYS, SHUT["red"], True)
    curtains_timber((X0, JY, X1, Y1), Z2, Z3 - Z2, BAYS, [LINEN, WINE, GOLD])
    jetty(X0 + 0.8, X1 - 0.8, Y0, Z2, 6)
    deck(X0 + 0.9, X1 - 0.9, JY + 0.9, Y1 - 0.9, Z2)
    cx, cy = (X0 + X1) / 2, (JY + Y1) / 2
    RISE = 8.6
    front_gable(cx, cy, Z3, Z3 + 0.2, X1 - X0, Y1 - JY, RISE, 0.7, 0.6, PLASTERS[1])
    gf = M @ frame(cx, JY, Z3)
    A.box(A.props, gf, (0, -0.6, RISE * 0.62), (0.5, 1.2, 0.5), OAK)
    A.tube(A.props, gf @ frame(0, -1.0, RISE * 0.62 - 0.55) @ Matrix.Rotation(PI / 2, 4, "Y"), 0, 0, -0.2, 0.2, 0.35, 0.35, IRON, 8)
    chimney_back(-3.4, Y1 - 0.6, FL + 9.0, 26.6)

    # -- the yard: the hop bine over the door, a cask stack, the sign
    Ff = Face(OUT[0], OUT[1])
    steps(DX, Y0, 7.6, 2.2)
    hop_vine(Ff.f, Ff.lx((DX, Y0)), 11.4, 8.4)
    front_bits(Ff, Y0, DX, None, -9.9, "tankard")
    mana_lantern(M, 5.0, Y0 - 0.5, Z2 - 0.6, 0.6)
    barrel_stack(-7.4, -9.0, G(-7.4, -9.0) - 0.1, 0.0, 0.85, 2.0)
    A.barrel(M @ frame(7.6, -9.1, G(7.6, -9.1) - 0.1), 0, 0, 0.9, 2.4, 0.0)
    flowerbox(Ff.f, Ff.lx((7.8, Y0)), 3.9, 2.6)

    # -- inside: mash tun and copper at the back, casks racked on the west, tasting counter at the front
    A.tube(A.R["Body_Interior"], M, 4.0, RY1 - 2.8, FL, FL + 3.6, 2.4, 2.5, OAK2, 14)
    for t in (0.6, 2.8):
        A.tube(A.props, M, 4.0, RY1 - 2.8, FL + t, FL + t + 0.3, 2.58, 2.58, IRON, 14)
    A.tube(A.props, M, 4.0, RY1 - 2.8, FL + 3.3, FL + 3.4, 2.2, 2.2, hexc(CITY_TIMBER[2]), 14)
    A.beam(M, (2.0, RY1 - 3.4, FL + 3.4), (5.6, RY1 - 1.6, FL + 5.8), 0.3, 0.3, LIGHTWOOD, (0, 0, 1), A.props)
    hearth(IW(-3.4, RY1, 0.0), 6.6, 8.6, FL, 2.2, False)
    cauldron(-3.4, RY1 - 1.6, FL + 0.3, False)
    stool(0.4, 2.6, FL)
    for k in range(2):
        z = FL + 0.6 + k * 2.4
        A.box(A.R["Body_Interior"], M, (RX0 + 1.4, -1.4, z - 0.3), (2.6, 9.6, 0.5), OAK)
        for j in range(4):
            bf = M @ frame(RX0 + 1.4, -5.0 + j * 2.4, z + 1.0) @ Matrix.Rotation(PI / 2, 4, "Y")
            A.tube(A.props, bf, 0, 0, -1.2, 1.2, 0.95, 0.95, LIGHTWOOD, 10)
            A.tube(A.props, bf, 0, 0, -0.5, -0.3, 0.98, 0.98, IRON, 10)
            A.tube(A.props, bf, 0, 0, 0.3, 0.5, 0.98, 0.98, IRON, 10)
    g, f = counter(4.0, -2.6, 7.0, 2.4, FL, PI, 3.8)
    for k in range(5):
        A.tube(A.props, f, -2.6 + k * 1.3, 0.2, 3.82, 4.7, 0.35, 0.32, IRON if k % 2 else LIGHTWOOD, 8)
        A.box(A.props, f, (-2.6 + k * 1.3 + 0.38, 0.2, 4.25), (0.2, 0.12, 0.5), IRON)
    stool(2.0, -4.8, FL)
    stool(5.6, -4.8, FL)
    bench_seat(-3.6, -4.4, 4.6, FL, 0.0, back=False)
    dtable(-3.6, -2.2, 4.4, 2.4, 0.0, FL, 3.4, True)
    herbs_hanging(-6.0, -1.0, 2.0, FL + 10.6, 5)
    crossed_swords(IW(RX1, 1.6, -PI / 2), 0.0, FL + 7.4, 0.8, WINE)
    chandelier(0.6, -1.0, 9.8, 13.2, 2.0, 6)
    npc(4.0, -0.6)
    npc(-3.6, -6.0)
    npc(0.0, 3.4)


# =========================================================================================================================
# #71 APPRENTICE MAGE'S HOUSE: stone below, a half-timbered storey under a half-hipped roof, a timber gallery balcony
# the width of the front with glowing planters, a crooked stone chimney crowned with a mana crystal; inside a study and
# workroom: an alchemy bench and cauldron, a summoning ring on the floor, a star chart, books and a bed in an alcove.
# =========================================================================================================================
def mage():
    begin4("R71_Mage", 71, 7171)
    Z3 = 22.4
    Y0, Y1 = -8.8, 9.3
    X0, X1 = sides(Y0, Y1, (1,))
    OUT = rect(X0, Y0, X1, Y1)
    DX = 0.0
    OPEN = [door2((DX, Y0)), win2((-7.4, Y0), 3.2), win2((7.4, Y0), 3.2), win2((X1, -2.6)), win2((X1, 4.6)), win2((-4.8, Y1)), win2((5.6, Y1))]
    RX0, RY0, RX1, RY1 = ground4(OUT, OPEN, MT, "planks", (DX, 5.0))
    BAYS = {0: "wbwxwbw", 1: "xwbx", 2: "bwxwb", 3: "xbx"}
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, SHUT["teal"], False)
    curtains_timber((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, [NAVY, TEAL_SH, GOLD])
    deck(X0 + 0.9, X1 - 0.9, Y0 + 0.9, Y1 - 0.9, Z2)
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    RISE, T0 = 7.8, 0.6
    half_hip(cx, cy, Z3 + 0.1, X1 - X0 + 1.4, Y1 - Y0 + 2.0, RISE, T0)
    half_hip_ends(cx, cy, (X1 - X0) / 2, Z3, Z3 + 0.1, RISE, Y1 - Y0 + 2.0, T0, PLASTERS[0])
    for s in (-1, 1):
        A.box(A.roof, M, (cx + s * ((X1 - X0) / 2 + 0.7 - (1 - T0) * (Y1 - Y0 + 2.0) / 2), cy, Z3 + 0.1 + RISE + 0.7), (0.5, 0.5, 1.2), GOLD)
    crooked_chimney(-6.4, Y1 - 1.9, Z3 + 1.0, Z3 + RISE - 0.6, 2.8, 0.5, 5)
    A.use("Stone_Chimney")
    A.box(A.stonework, M, (-6.4, Y1 - 1.9, (FL + 9.0 + Z3 + 1.1) / 2), (2.6, 2.6, Z3 + 1.1 - FL - 9.0), LIME[1])

    # the gallery balcony across the front, glowing planters on it, a star sign
    balcony(X0 + 0.6, X1 - 0.6, Y0, 2.0, Z2 + 0.2, 6)
    for x in (-7.0, -2.2, 2.8, 7.4):
        planter(x, Y0 - 1.25, Z2 + 0.2, 2.0, 0.9, True, 0.0, 0.9)
    Ff = Face(OUT[0], OUT[1])
    steps(DX, Y0, 7.0, 2.2)
    front_bits(Ff, Y0, DX, None, X1 - 0.5, "star")
    for x in (-4.25, 4.25):
        mana_lantern(M, x, Y0 - 1.2, Z2 - 0.6, 0.6)
    for x in (-7.4, 7.4):
        for k in range(3):
            crystal_cluster(A.glow, Ff.f, Ff.lx((x, Y0)) - 1.2 + k * 1.2, -1.05, 4.52, 3, 0.8)

    # -- inside: the alchemy bench and cauldron, a summoning ring, a star chart, bookcases, a bed alcove, a fireside
    g, f = workbench(-6.0, RY0 + 1.5, 6.4, 2.6, FL, PI, False, False, A.piece("Counter"))
    jars(f @ frame(0, -1.4, 0), 0.0, 5.6, 3.85, 1.0, [MANA2, TEAL_SH, WINE, GOLD], 3)
    cauldron(-6.0, -1.8, FL, True)
    stool(-3.4, RY0 + 3.6, FL)
    rug(4.0, -1.6, 7.4, 7.4, NAVY, GOLD)
    for k in range(12):
        t = 2 * PI * k / 12
        A.box(A.glow, M, (4.0 + math.cos(t) * 3.0, -1.6 + math.sin(t) * 3.0, FL + 0.17), (1.2, 0.2, 0.06), MANA, 0.0, Matrix.Rotation(t + PI / 2, 3, "Z"))
    extrude(A.glow, M, star(4.0, -1.6, 1.8, 0.8, 6), "z", FL + 0.14, FL + 0.2, MANA2)
    crystal(A.glow, M, 4.0, -1.6, FL + 2.6, 0.5, 1.6)
    bookcase(IW(RX1, 1.6, -PI / 2), 0.0, 6.0, FL, 9.0, 1.3, 5, True)
    sf = IW(-1.0, RY1, 0.0)
    A.box(A.props, sf, (0, -0.06, FL + 7.6), (4.6, 0.1, 3.4), NAVY)
    for k in range(9):
        extrude(A.glow, sf, star(-1.8 + (k % 3) * 1.8 + 0.3 * (k // 3), FL + 6.4 + (k // 3) * 1.1, 0.3, 0.12, 4), "y", -0.2, -0.12, GOLD)
    hearth(IW(-6.4, RY1, 0.0), 6.6, 8.6, FL, 2.2, True, MANA)
    armchair(-6.4, 3.6, PI, FL, TEAL_SH)
    bed(8.0, RY1 - 4.0, 0.0, FL, False, TEAL_SH, False)
    chest(8.0, RY1 - 8.6, PI, FL, 3.0, NAVY, True)
    dtable(2.0, RY1 - 2.0, 4.0, 2.4, 0.0, FL, 3.4, True)
    chair(2.0, RY1 - 4.0, PI)
    scroll_pile(M, 2.0, RY1 - 2.0, FL + 3.45, 5)
    candle(A.props, M, 3.4, RY1 - 1.6, FL + 3.45, 1.0)
    crossed_swords(IW(RX0, 2.6, PI / 2), 0.0, FL + 7.6, 0.9, TEAL_SH)
    chandelier(0.0, 0.0, 9.8, 13.2, 2.2, 6)
    npc(-6.0, -4.0)
    npc(4.0, -5.6)
    npc(0.0, 3.4)


# =========================================================================================================================
# #77 SPICE-SELLER'S HOUSE: the first house of the south-west podium row. Stone below, a timbered knee storey under a
# side gable, a stone outside stair along the front up to the lodger's door, a striped awning over the spice counter
# window; inside the spice shop: a counter of jars and sacks, spice drawers, a grinding quern, the family fireside.
# =========================================================================================================================
def spice():
    begin4("R77_Spice", 77, 7777)
    Z3 = 18.2
    Y0, Y1 = -7.8, 8.3
    A.wedge = {}
    X0, _ = sides(Y0, Y1)
    X1 = A.hw - 2.0 - 3.6
    OUT = rect(X0, Y0, X1, Y1)
    DX = 0.8
    ins = 0.6
    Ff = Face(OUT[0], OUT[1])
    SX = X0 + 4.2
    shop = (Ff.lx((SX, Y0)) - 2.6, Ff.lx((SX, Y0)) + 2.6, FL + 3.4, FL + 8.0)
    OPEN = [door2((DX, Y0)), win2((-4.0, Y1)), win2((4.0, Y1))]
    RX0, RY0, RX1, RY1 = ground4(OUT, OPEN, MT, "flags", (DX, 5.0), ins=ins, extra={0: [shop]})
    # the shop window: an oak frame, a fold-down counter board, an awning
    b = A.R["Body_Frame"]
    for s in (-1, 1):
        A.box(b, Ff.f, (Ff.lx((SX, Y0)) + s * 2.75, -0.2, FL + 5.7), (0.6, 1.0, 4.9), OAK)
    A.box(b, Ff.f, (Ff.lx((SX, Y0)), -0.2, FL + 8.3), (6.1, 1.0, 0.6), OAK)
    A.box(b, Ff.f, (Ff.lx((SX, Y0)), -0.9, FL + 3.2), (5.6, 1.8, 0.4), LIGHTWOOD)
    for s in (-1, 1):
        A.beam(Ff.f, (Ff.lx((SX, Y0)) + s * 2.4, -0.2, FL + 1.4), (Ff.lx((SX, Y0)) + s * 2.4, -1.6, FL + 3.0), 0.3, 0.3, OAK, (1, 0, 0), b)
    spice_jars(Ff.f, Ff.lx((SX, Y0)), -1.0, FL + 3.4, 5)
    awning4(Ff.f, Ff.lx((SX, Y0)), FL + 9.6, 7.4, 1.9, [WINE, LINEN])
    BAYS = {0: "bxsxwxb", 2: "bxwxb", 3: "xbx"}
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, None, False)
    curtains_timber((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, [WINE, GOLD, NAVY])
    deck(X0 + 0.9, X1 - 0.9, Y0 + 0.9, Y1 - 0.9, Z2)
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    RISE = 7.4
    side_gable(cx, cy, Z3, Z3 + 0.1, X1 - X0, Y1 - Y0, RISE, 0.9, 0.5, PLASTERS[0])
    sword_vane(cx + 3.0, cy, Z3 + 0.1 - 0.5 + RISE + 0.4, 0.8, 0.6)
    chimney_back(-4.6, Y1 - 0.6, FL + 9.0, 25.4)
    # the stone outside stair up the free east gable wall to the lodger's door under the gable
    Fe = Face(OUT[1], OUT[2])
    zlo = ground_low([(X1, Y0), (X1 + 3.4, Y0), (X1 + 3.4, Y1), (X1, Y1)]) - 0.6
    stone_stair(Fe.f, Fe.lx((X1, Y0 + 0.2)), Fe.lx((X1, Y1 - 4.8)), G(X1 + 1.6, Y0 + 0.2) + 0.05, Z2, zlo, 2.8, 4.4)
    ud = Fe.lx((X1, Y1 - 2.6))
    A.box(A.R["Body_Frame"], Fe.f, (ud, -0.25, Z2 + 2.8), (3.6, 0.5, 5.6), OAK)
    A.box(A.props, Fe.f, (ud, -0.6, Z2 + 2.6), (2.8, 0.2, 5.0), OAK2)
    for dz in (1.0, 4.0):
        A.box(A.props, Fe.f, (ud, -0.75, Z2 + dz), (2.6, 0.12, 0.3), IRON)
    A.box(A.props, Fe.f, (ud + 0.9, -0.8, Z2 + 2.6), (0.3, 0.2, 0.3), GOLD)
    A.box(A.R["Body_Frame"], Fe.f, (ud, -1.0, Z2 + 5.9), (4.2, 1.6, 0.4), OAK)
    for q in (-1, 1):
        A.beam(Fe.f, (ud + q * 1.8, -0.2, Z2 + 4.4), (ud + q * 1.8, -1.6, Z2 + 5.7), 0.35, 0.35, OAK2, (1, 0, 0), A.R["Body_Frame"])
    steps(DX, Y0, 6.6, 2.2, (1,))
    front_bits(Ff, Y0, DX, 6.6, X0 + 0.7, "spice", 11.2)
    for k, x in enumerate((SX - 2.0, SX + 2.0)):
        basket(x, Y0 - 1.3, G(x, Y0 - 1.3) - 0.05, 0.8, 0.9, SPICE[k])

    # -- inside: the shop at the front window, spice drawers, sacks, a quern; the fireside and table at the back
    g, f = counter(SX, RY0 + 2.4, 6.0, 2.2, FL, 0.0, 3.8)
    spice_jars(f, 0.0, 0.2, 3.82, 6)
    sf = IW(RX0, 1.0, PI / 2)
    b = A.R["Body_Interior"]
    A.box(b, sf, (0, -0.8, FL + 4.4), (6.4, 1.6, 8.8), OAK2)
    for r_ in range(5):
        for c in range(5):
            A.box(A.props, sf, (-2.56 + c * 1.28, -1.65, FL + 1.0 + r_ * 1.7), (1.1, 0.1, 1.4), (LIGHTWOOD, OAK, TIMBER)[(r_ + c) % 3])
            A.box(A.props, sf, (-2.56 + c * 1.28, -1.78, FL + 1.0 + r_ * 1.7), (0.3, 0.12, 0.2), GOLD)
    spice_sacks(F_(RX1 - 1.0, -1.0, FL, PI / 2), 0.0, 0.0, 0.0, 4)
    A.tube(A.R["Body_Interior"], M, 4.6, 0.8, FL, FL + 2.2, 1.2, 1.2, LIMED[0], 12)
    A.tube(A.props, M, 4.6, 0.8, FL + 2.2, FL + 2.9, 1.15, 1.15, LIME[2], 12)
    A.box(A.props, M, (4.6 + 0.8, 0.8, FL + 3.6), (0.25, 0.25, 1.4), OAK)
    hearth(IW(-4.6, RY1, 0.0), 6.6, 8.6)
    armchair(-6.4, 3.8, PI + 0.3, FL, WINE)
    armchair(-2.8, 3.8, PI - 0.3, FL, hexc(CITY_TERRA[3]))
    rug(-4.6, 3.0, 6.0, 4.0, hexc(CITY_TERRA[3]))
    dtable(4.4, 4.4, 4.4, 2.8, 0.0, FL, 3.4, True, True, WINE)
    chair(4.4, 2.2, PI)
    chair(6.8, 4.4, PI / 2)
    herbs_hanging(1.0, 7.0, 1.4, FL + 10.8, 6)
    crossed_swords(IW(RX1, 1.4, -PI / 2), 0.0, FL + 7.4, 0.8, WINE)
    chandelier(0.0, 0.6, 9.8, 13.2, 2.0, 6)
    npc(SX, RY0 + 4.4)
    npc(3.0, 0.6)
    npc(-4.6, 1.4)


# =========================================================================================================================
# #78 FISHWIFE'S HOUSE: stone below, a jettied timber storey on curved brackets and a gable to the lane, close-studded
# timbering, a teal-blue painted door, a salt-cod rack and fish baskets in the yard; inside a fish shop: the slab
# counter, salting tubs, casks of brine, nets and floats on the walls, a smoking hearth.
# =========================================================================================================================
def fishwife():
    begin4("R78_Fishwife", 78, 7878)
    Z3 = 17.8
    Y0, Y1 = -7.8, 8.3
    X0, X1 = sides(Y0, Y1)
    OUT = rect(X0, Y0, X1, Y1)
    DX = 2.4
    OPEN = [door2((DX, Y0), 5.0, 8.4), win2((-5.2, Y0), 3.6), win2((-4.0, Y1), 3.0), win2((4.4, Y1), 3.0)]
    RX0, RY0, RX1, RY1 = ground4(OUT, OPEN, MT, "flags", None, d1=1.05)
    threshold(DX, Y0, 5.0, 0.0, 0.85)
    for s in (-1, 1):
        lf = M @ frame(DX + s * 2.3, Y0 + 0.85, FL, s * 1.25)
        A.box(A.R["Body_Interior"], lf, (-s * 1.15, 0.2, 3.7), (2.3, 0.35, 7.2), BLUE_DOOR)
        A.box(A.props, lf, (-s * 1.15, 0.0, 2.2), (2.1, 0.1, 0.3), IRON)
        A.box(A.props, lf, (-s * 1.15, 0.0, 5.4), (2.1, 0.1, 0.3), IRON)
    JY = Y0 - 0.8
    BAYS = {0: "xxwxxwxx", 1: "xxbxx", 2: "xxwxx", 3: "xxbxx"}
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, JY, X1, Y1), Z2, Z3 - Z2, BAYS, None, False)
    curtains_timber((X0, JY, X1, Y1), Z2, Z3 - Z2, BAYS, [TEAL_SH, LINEN, NAVY])
    for k in range(4):
        x = X0 + 0.9 + k * (X1 - X0 - 1.8) / 3
        A.beam(M, (x, Y0 + 0.1, Z2 - 4.2), (x, JY + 0.4, Z2 - 0.6), 0.7, 0.7, OAK, (1, 0, 0), A.R["Body_Frame"])
        A.beam(M, (x, JY + 0.3, Z2 - 0.6), (x, JY + 0.1, Z2 - 0.1), 0.7, 0.7, OAK2, (1, 0, 0), A.R["Body_Frame"])
        A.box(A.R["Body_Frame"], M, (x, (Y0 + JY) / 2, Z2 - 0.35), (0.8, Y0 - JY + 0.8, 0.5), OAK)
    deck(X0 + 0.9, X1 - 0.9, JY + 0.9, Y1 - 0.9, Z2)
    cx, cy = (X0 + X1) / 2, (JY + Y1) / 2
    RISE = 7.6
    front_gable(cx, cy, Z3, Z3 + 0.2, X1 - X0, Y1 - JY, RISE, 0.7, 0.6, PLASTERS[0])
    gf = M @ frame(cx, JY, Z3)
    for k in range(6):
        A.box(A.props, gf, (-3.0 + k * 1.2, -0.55, RISE * 0.12), (0.9, 0.12, 1.2 + 0.4 * (k % 2)), (TEAL_SH, LINEN, WINE)[k % 3])
    crystal(A.glow, M, cx, JY - 0.7, Z3 + 0.2 - 0.5 + RISE + 0.2, 0.3, 1.1)
    chimney_back(-4.0, Y1 - 0.6, FL + 8.6, 24.6, 3.0, 9.0, 1)

    # -- the yard: the cod rack, baskets of fish, the sign
    Ff = Face(OUT[0], OUT[1])
    steps(DX, Y0, 6.6, 2.2, (1,))
    front_bits(Ff, Y0, DX, None, 8.2, "fish")
    mana_lantern(M, -1.85, Y0 - 0.6, Z2 - 0.7, 0.6)
    cod_rack(-5.6, -9.0, G(-5.6, -9.0) - 0.1, 0.0, 4.4, 5.0, 7)
    for k, x in enumerate((-8.4, 7.2)):
        basket(x, -9.0, G(x, -9.0) - 0.05, 0.75, 0.9, (hexc(CITY_TEAL[1]), hexc(CITY_STONE[0]))[k])
    flowerbox(Ff.f, Ff.lx((-5.2, Y0)), 3.9, 3.6)

    # -- inside: the slab counter by the window, salting tubs, brine casks, nets and floats, a smoking hearth
    g, f = counter(-5.0, RY0 + 2.4, 6.0, 2.4, FL, 0.0, 3.8, LIMED[0])
    A.box(A.props, f, (0, 0.0, 3.86), (5.8, 1.8, 0.12), LIME[2])
    for k in range(5):
        A.box(A.props, f, (-2.4 + k * 1.1, 0.1, 4.04), (0.7, 1.4, 0.22), hexc(CITY_TEAL[0]) if k % 2 else hexc(CITY_STONE[3]))
    for x, y in ((3.4, RY0 + 2.0), (6.2, RY0 + 2.0)):
        wash_tub(x, y, FL, 1.3)
    for k in range(3):
        A.barrel(F_(RX1 - 1.4, -0.8 + k * 2.6), 0, 0, 1.0, 2.8, 0.0)
    nf = IW(RX0, 1.2, PI / 2)
    for k in range(7):
        A.box(A.props, nf, (-3.0 + k, -0.2, FL + 8.4 - 0.9 * (k % 2)), (0.12, 0.1, 3.4), ROPE, 0.0, Matrix.Rotation(0.15 * (k - 3), 3, "Y"))
    for k in range(6):
        A.props.blob(nf @ Vector((-2.6 + k * 1.1, -0.45, FL + 6.4 - 0.4 * (k % 3))), 0.35, (GOLD, WINE, LINEN)[k % 3])
    hearth(IW(-4.0, RY1, 0.0), 6.6, 8.6, FL, 2.2, True)
    A.box(A.R["Body_Interior"], M, (-4.0, RY1 - 1.6, FL + 6.2), (5.0, 0.3, 0.3), IRON)
    for k in range(4):
        A.box(A.props, M, (-5.6 + k * 1.1, RY1 - 1.6, FL + 5.2), (0.6, 0.14, 1.8), hexc(CITY_TIMBER[2]))
    armchair(-1.0, 3.4, PI - 0.5, FL, TEAL_SH)
    dtable(4.0, 4.4, 4.0, 2.6, 0.0, FL, 3.4, True, True, LINEN)
    chair(4.0, 2.2, PI)
    stool(6.4, 4.4, FL)
    crossed_swords(IW(RX1, 4.8, -PI / 2), 0.0, FL + 7.6, 0.8, TEAL_SH)
    chandelier(0.0, 0.0, 9.8, 13.2, 2.0, 6)
    npc(-5.0, RY0 + 4.6)
    npc(2.6, -0.8)
    npc(-1.4, 4.6)


# =========================================================================================================================
# #79 SCHOLAR'S LODGING (full): stone below and an ashlar upper storey under a half-hipped roof, a canted window-seat
# bay on the ground floor, a stone balcony on corbels to the upper study; inside a reading room with the window seat,
# a long table and a fireside; upstairs the book-lined room under the roof: shelves on every wall, a desk, a bed.
# =========================================================================================================================
def scholar():
    begin4("R79_Scholar", 79, 7979)
    Z3 = 21.4
    Y0, Y1 = -7.8, 8.3
    X0, X1 = sides(Y0, Y1)
    OUT = rect(X0, Y0, X1, Y1)
    DX, BX = 3.6, -4.6
    Ff = Face(OUT[0], OUT[1])
    bay_hole = (Ff.lx((BX, Y0)) - 2.8, Ff.lx((BX, Y0)) + 2.8, FL + 2.6, FL + 8.4)
    OPEN = [door2((DX, Y0)), win2((-4.0, Y1)), win2((4.6, Y1))]
    RX0, RY0, RX1, RY1 = ground4(OUT, OPEN, MT, "planks", (DX, 5.0), edges=wall_edges(), extra={0: [bay_hole]}, big=3.6, courses=(1.75, 2.0))
    wedges(X0, X1, Y0, Y1)
    zb = ground_low([(BX - 5, Y0 - 2), (BX + 5, Y0 - 2), (BX + 5, Y0), (BX - 5, Y0)]) - 0.6
    bay_window(BX, Y0, zb, FL + 2.15, 7.8, 1.6, 5.6)
    OPEN2 = [win2((-5.0, Y0), 3.4, Z2 + 0.4, Z2 + 4.6), ((DX, Y0), "door", 4.2, Z2 + 0.05, Z2 + 4.4, 1.3), win2((-4.0, Y1), 3.0, Z2 + 1.4, Z2 + 4.6),
             win2((4.6, Y1), 3.0, Z2 + 1.4, Z2 + 4.6)]
    A.use("Stone_Walls", "Body_Frame")
    hwalls(OUT, OPEN2, Z2 - 0.05, Z3, big=4.6, courses=(2.25, 2.5))
    A.use("Stone_Base", "Body_Interior")
    hlinings(OUT, OPEN2, Z2, Z3 - 0.4, inset=0.85, tl=0.55, wains=False)
    curtains_stone(OUT, OPEN2, [NAVY, WINE, hexc(CITY_GREEN_ROOF[0])])
    A.use("Stone_Walls")
    ring(A.stonework, OUT, -0.35, 0.95, Z3, Z3 + 0.5, TRIM)
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    RISE, T0 = 7.0, 0.5
    half_hip(cx, cy, Z3 + 0.55, X1 - X0 + 1.4, Y1 - Y0 + 2.2, RISE, T0)
    half_hip_ends(cx, cy, (X1 - X0) / 2, Z3 + 0.45, Z3 + 0.55, RISE, Y1 - Y0 + 2.2, T0, PLASTERS[1])
    A.tube(A.roof, M, cx, cy, Z3 + 0.55 + RISE + 0.2, Z3 + 0.55 + RISE + 0.8, 0.4, 0.3, GOLD, 8)
    crystal(A.glow, M, cx, cy, Z3 + 0.55 + RISE + 1.5, 0.45, 1.3)
    chimney_back(-1.0, Y1 - 0.6, FL + 9.0, 28.8)
    # the balcony on stone corbels before the upper door
    g = A.R["Stone_Base"]
    A.box(g, M, (DX, Y0 - 1.0, Z2 - 0.25), (6.4, 2.0, 0.5), TRIM[0], 0.06)
    for s in (-1, 0, 1):
        for k in range(3):
            A.box(g, M, (DX + s * 2.6, Y0 - 0.25 - (1.6 - 0.5 * k) / 2, Z2 - 0.78 - 0.55 * k), (0.9, 1.6 - 0.5 * k, 0.55), LIME[k], 0.05)
    for x in [DX - 2.9 + k * 0.58 for k in range(11)]:
        A.tube(A.R["Stone_Base"], M, x, Y0 - 1.75, Z2, Z2 + 2.6, 0.22, 0.22, TRIM[1], 6)
    A.box(g, M, (DX, Y0 - 1.75, Z2 + 2.8), (6.4, 0.6, 0.4), TRIM[0], 0.06)
    for s in (-1, 1):
        A.box(g, M, (DX + s * 2.95, Y0 - 1.0, Z2 + 1.4), (0.5, 2.0, 2.8), TRIM[0])
    A.box(A.R["Body_Interior"], M, (DX, Y0 + 0.5, Z2 + 2.2), (3.6, 0.4, 4.2), OAK2)
    for x in (DX - 1.8, DX + 1.8):
        A.tube(A.props, M, x, Y0 - 1.3, Z2, Z2 + 0.8, 0.45, 0.55, CLAY[1], 8)
        leaf(A.props, W(x, Y0 - 1.3, Z2 + 1.4), 0.6, LEAF[0], 0.9)
    steps(DX, Y0, 7.0, 2.2)
    front_bits(Ff, Y0, DX, None, X1 - 1.2, "book")
    mana_lantern(M, DX - 3.6, Y0 - 1.3, Z2 - 0.5, 0.6)

    # -- ground floor: the window seat in the bay, the long reading table, a fireside, the stair along the east wall
    sg = A.piece("Seat")
    A.box(sg, M, (BX, Y0 - 0.5, FL + 1.0), (5.4, 2.0, 2.0), OAK2)
    A.box(sg, M, (BX, Y0 - 0.5, FL + 2.15), (5.0, 1.8, 0.3), NAVY)
    for k in range(3):
        A.box(A.props, M, (BX - 1.8 + k * 1.8, Y0 - 1.15, FL + 2.9), (1.2, 0.35, 1.1), (WINE, GOLD, TEAL_SH)[k])
    dtable(-3.6, 1.4, 7.0, 3.0, 0.0, FL, 3.4, True, False, NAVY)
    for x in (-5.8, -3.6, -1.4):
        chair(x, -0.7, PI)
        chair(x, 3.5, 0.0)
    scroll_pile(M, -3.6, 1.4, FL + 3.45, 6)
    candle(A.props, M, -2.0, 1.8, FL + 3.45, 1.0)
    bookcase(IW(RX0, 0.6, PI / 2), 0.0, 8.0, FL, 9.0, 1.3, 5)
    hearth(IW(-1.0, RY1, 0.0), 6.6, 8.6)
    armchair(-4.0, RY1 - 3.4, PI + 0.5, FL, WINE)
    globe(RX0 + 1.6, RY0 + 1.6, FL, 0.9)
    crossed_swords(IW(-6.0, RY1, 0.0), 0.0, FL + 7.4, 0.8)
    npc(-3.6, -2.4)
    npc(BX + 2.0, Y0 + 2.6)
    npc(1.2, 4.0)
    chandelier(-3.6, 1.4, 9.8, 13.2, 2.2, 6)
    HOLE = (RX1 - 4.4, RX1, -2.0, RY1)
    deck(X0 + 1.0, X1 - 1.0, Y0 + 1.0, Y1 - 1.0, Z2, holes=[HOLE], jspan=(RY0, RY1))
    stair(RX1 - 2.1, RY1 - 11.0, 11.0, FL, Z2, 4.0, 0.0, rail=-1)
    railing([(RX1 - 4.4, 5.4), (RX1 - 4.4, -2.0), (RX1 - 0.2, -2.0)], Z2)
    # -- upstairs: the book-lined room
    for x in (-4.4, 1.6):
        bookcase(IW(x, RY1, 0.0), 0.0, 5.0, Z2, Z3 - Z2 - 0.8, 1.2, 4, x > 0)
    bookcase(IW(RX0, -1.6, PI / 2), 0.0, 6.4, Z2, Z3 - Z2 - 0.8, 1.2, 4)
    bed(-4.4, -3.4, PI / 2, Z2, False, NAVY, False)
    g, f = dtable(0.4, -4.0, 4.2, 2.4, 0.0, Z2, 3.4, True)
    scroll_pile(f, 0.0, 0.0, 3.45, 4)
    candle(A.props, f, 1.4, 0.4, 3.45, 0.9)
    chair(0.4, -1.8, 0.0, Z2)
    armchair(1.6, 2.6, PI, Z2, hexc(CITY_GREEN_ROOF[1]))
    rug(-1.0, 0.0, 6.0, 4.0, NAVY, GOLD, Z2)
    mana_lantern(M, -1.0, 0.0, Z3 - 0.9, 0.8)
    npc(-1.0, -1.4, Z2)
    npc(2.0, 0.6, Z2)


# =========================================================================================================================
# #80 OLD ADVENTURER'S LODGING: the last house of the south-west row. All stone, a steep stone-coped gable to the lane, a
# battered round shield with a spear crossed behind it over the door, a sword vane; inside a trophy room: an armour
# stand, a weapon wall, a map table, a rocking chair by the fire and an old campaign bed.
# =========================================================================================================================
def adventurer():
    begin4("R80_Adventurer", 80, 8080)
    Z3 = 17.2
    Y0, Y1 = -7.85, 7.85
    X0, X1 = sides(Y0, Y1)
    OUT = rect(X0, Y0, X1, Y1)
    DX = 0.0
    OPEN = [door2((DX, Y0)), win2((-6.9, Y0), 2.4), win2((6.9, Y0), 2.4)]
    RX0, RY0, RX1, RY1 = ground4(OUT, OPEN, MT, "flags", (DX, 5.0), d1=1.0, qp=0.9, big=3.8, courses=(1.75, 2.0, 2.25))
    allow_front(A.lim[0], A.lim[1], 27.0, 1.0)
    A.use("Stone_Walls", "Body_Frame")
    hwalls(OUT, [], Z2 - 0.05, Z3, big=3.8, courses=(1.25, 1.5), qp=0.9)
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    RISE = 7.4
    m = M @ frame(cx, cy, 0, PI / 2)
    A.gable(m, 0, 0, Z3 + 0.2, Y1 - Y0, X1 - X0, RISE, TERRA, 0.5, 0.4, None, 2.4, False)
    for s in (-1, 1):
        gable_end(m, 0, s * (Y1 - Y0) / 2, s, Z3 - 0.2, Z3 + 0.2, X1 - X0, RISE, 0.5, LIME[1], 0.9, False)
    # stone coping up both verges of the street gable and a kneeler at each foot
    gf = M @ frame(cx, Y0, 0)
    reach = (X1 - X0) / 2 + 0.5
    for s in (-1, 1):
        for k in range(7):
            u0, u1 = (X1 - X0) / 2 + 0.2 - k * ((X1 - X0) / 2) / 7, (X1 - X0) / 2 + 0.2 - (k + 1) * ((X1 - X0) / 2) / 7
            z0, z1 = roof_under(Z3 + 0.2, RISE, reach, u0) + 0.95, roof_under(Z3 + 0.2, RISE, reach, u1) + 0.95
            A.beam(gf, (s * u0, -0.45, z0), (s * u1, -0.45, z1), 1.0, 1.3, TRIM[k % 2], (0, -1, 0), A.stonework)
        A.box(A.stonework, gf, (s * ((X1 - X0) / 2 - 0.4), -0.4, Z3 + 0.6), (1.6, 1.4, 1.2), TRIM[0], 0.08)
    A.win(gf, 0, Z3 + 3.2, 2.4, 3.0, None, False, -0.4)
    sword_vane(cx, Y0 + 1.0, Z3 + 0.2 - 0.5 + RISE + 0.3, 0.0, 0.7)
    chimney_back(5.0, Y1 - 0.6, FL + 8.6, 24.4)

    # the front: the shield and spear over the door, steps, lamp and sign
    Ff = Face(OUT[0], OUT[1])
    weapon_trophy(Ff.f, Ff.lx((DX, Y0)), 12.6, 0.9)
    steps(DX, Y0, 7.0, 2.2)
    lamp_post(-9.0, Y0 - 1.4, None, 8.0)
    trade_sign4(Ff.f, Ff.lx((4.6, Y0)), 11.8, "sword", 1.6)
    A.barrel(M @ frame(8.4, Y0 - 1.3, G(8.4, Y0 - 1.3) - 0.1), 0, 0, 0.8, 2.2, 0.0)
    for k in range(3):
        spear(M, 8.0 + k * 0.35, Y0 - 1.3 + 0.1 * k, G(8.4, Y0 - 1.3) + 1.6, 5.2)

    # -- inside: armour stand, weapon wall, map table, the fire and rocking chair, the campaign bed, a chest
    armour_stand(RX1 - 2.0, RY0 + 2.2, FL, PI + 0.4)
    weapon_wall(IW(RX0, 0.0, PI / 2), -5.0, 5.0, FL + 3.0, FL + 9.6, "sasx")
    g, f = dtable(1.0, -0.8, 5.2, 3.2, 0.0, FL, 3.4, True)
    map_board(f @ frame(0, 0, 3.45) @ Matrix.Rotation(-PI / 2, 4, "X"), 0.0, 0.0, 4.4, 2.6)
    for x in (-0.8, 2.8):
        chair(x, 1.6, 0.0)
    hearth(IW(5.0, RY1, 0.0), 6.6, 8.6)
    rf = F_(4.0, 2.8, FL, PI + 0.5)
    sg = A.piece("Seat")
    for s in (-1, 1):
        A.box(sg, rf, (s * 0.95, 0, 0.35), (0.3, 2.8, 0.35), OAK2)
        A.box(sg, rf, (s * 0.95, 0, 1.4), (0.3, 0.3, 1.8), OAK)
    A.box(sg, rf, (0, 0, 2.1), (2.2, 2.0, 0.35), LIGHTWOOD)
    A.box(sg, rf, (0, 0.95, 3.6), (2.2, 0.3, 3.0), LIGHTWOOD)
    A.box(A.props, rf, (0, -0.05, 2.32), (1.8, 1.7, 0.12), WINE)
    rug(4.4, 2.6, 5.4, 3.6, WINE)
    bed(-5.0, RY1 - 3.8, 0.0, FL, False, hexc(CITY_GREEN_ROOF[0]), False)
    chest(-1.6, RY1 - 1.6, 0.0, FL, 3.2, WINE, True)
    shield(IW(-1.6, RY1, 0.0), 0.0, -0.1, FL + 7.4, 2.6, WINE, "heater")
    crossed_swords(IW(RX1, -0.6, -PI / 2), 0.0, FL + 7.6, 0.9, NAVY)
    chandelier(0.0, 0.0, 9.6, 13.2, 2.0, 6)
    npc(1.0, -3.6)
    npc(-3.0, 1.8)
    npc(4.0, -4.6)
    deck(X0 + 1.0, X1 - 1.0, Y0 + 1.0, Y1 - 1.0, Z2)


# =========================================================================================================================
# #81 GARDENER'S HOUSE: the first house of the south-east podium row. Stone below, a timbered knee storey under a hipped
# roof, a round stone turret with a teal cone on the free front corner, climbing roses trained over the whole front on an
# oak trellis; inside a potting room: benches of seed trays, pots, watering cans, herbs drying, a fireside.
# =========================================================================================================================
def gardener():
    begin4("R81_Gardener", 81, 8181)
    Z3 = 18.0
    Y0, Y1 = -7.8, 8.3
    X0, X1 = sides(Y0, Y1)
    OUT = rect(X0, Y0, X1, Y1)
    free = -1 if 1 in A.wedge else 1
    XF = X0 if free < 0 else X1
    DX = 1.6 * free
    OPEN = [door2((DX, Y0)), win2((-6.2 * free, Y0), 3.2), win2((-4.0, Y1)), win2((4.0, Y1))]
    RX0, RY0, RX1, RY1 = ground4(OUT, OPEN, MT, "planks", (DX, 5.0), edges=wall_edges())
    wedges(X0, X1, Y0, Y1)
    BAYS = {0: "bxwxwxb", 1: "xbx", 2: "bxwxb", 3: "xbx"}
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, hexc(CITY_GREEN_ROOF[2]), True)
    curtains_timber((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, [LINEN, hexc(CITY_GREEN_ROOF[1]), WINE])
    deck(X0 + 0.9, X1 - 0.9, Y0 + 0.9, Y1 - 0.9, Z2)
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    hip_roof(cx, cy, Z3 + 0.2, X1 - X0 + 1.6, Y1 - Y0 + 1.8, 6.0)
    chimney_back(free * 3.6, Y1 - 0.6, FL + 9.0, 26.0)
    # the corner turret on the free front corner
    TR = 2.2
    TX, TY = XF - free * 2.4, Y0 + 1.4
    A.use("Stone_Base")
    A.tube(A.stonework, M, TX, TY, ground_low([(TX - 3, TY - 3), (TX + 3, TY - 3), (TX + 3, TY + 3), (TX - 3, TY + 3)]) - 0.6, 1.1, TR + 0.45, TR + 0.45, LIMED[0], 14)
    A.use("Stone_Walls")
    round_tower(TX, TY, TR, 1.1, 21.0, [(-PI / 2 + 0.3 * free, 15.6, 19.0), ((0.0 if free > 0 else PI) - 0.3 * free, 7.6, 10.6)], 12)
    A.tube(A.stonework, M, TX, TY, 21.0, 21.5, TR + 0.4, TR + 0.4, TRIM[0], 14)
    A.cone(M, TX, TY, 21.4, TR + 0.2, 4.4, TEAL, 6, 14, False)
    A.box(A.roof, M, (TX, TY, 26.2), (0.25, 0.25, 1.2), GOLD)
    # roses over the front: an oak trellis, stems, leaves and blooms
    Ff = Face(OUT[0], OUT[1])
    tb = A.props
    for k in range(9):
        x = Ff.lx((X0 + 1.2, Y0)) + k * (X1 - X0 - 2.4) / 8
        if abs(x - Ff.lx((DX, Y0))) < 3.2:
            continue
        A.box(tb, Ff.f, (x, -0.95, 7.0), (0.2, 0.2, 12.0), LIGHTWOOD)
    for z in (4.0, 8.0, 12.0):
        A.box(tb, Ff.f, (0, -1.1, z), (X1 - X0 - 2.0, 0.18, 0.18), LIGHTWOOD)
    climber(Ff.f, -Ff.L / 2 + 0.8, Ff.lx((DX, Y0)) - 3.2, 0.8, 13.0, 34, ROSE, -1.05)
    climber(Ff.f, Ff.lx((DX, Y0)) + 3.2, Ff.L / 2 - 0.8, 0.8, 13.0, 34, ROSE, -1.05)
    climber(Ff.f, Ff.lx((DX, Y0)) - 3.4, Ff.lx((DX, Y0)) + 3.4, 11.4, 14.2, 18, ROSE, -1.05)
    climber(Ff.f, -Ff.L / 2 + 1.0, Ff.L / 2 - 1.0, Z2 + 0.4, Z3 - 0.6, 26, ROSE, -1.1, (0.35, 0.6))
    steps(DX, Y0, 7.0, 2.2)
    front_bits(Ff, Y0, DX, DX - 4.4 * free, -9.0 * free, "rose")
    watering_can(DX - 4.4 * free, -8.9, G(DX - 4.4 * free, -8.9) - 0.05)
    for k in range(3):
        pot(DX - (4.6 + 1.3 * k) * free, -8.6, G(DX - (4.6 + 1.3 * k) * free, -8.6) - 0.05, 0.6 + 0.1 * k, 1.2, CLAY[k])
        leaf(A.props, W(DX - (4.6 + 1.3 * k) * free, -8.6, G(DX - (4.6 + 1.3 * k) * free, -8.6) + 1.5), 0.55, LEAF[k % 3], 0.9)

    # -- inside: potting benches with trays, pots, cans, herbs drying from the beams, the fireside, a table
    g, f = workbench(-5.6 * free, RY0 + 1.5, 6.4, 2.6, FL, PI, False, False, A.piece("Counter"))
    seed_trays(f @ frame(0, 1.3, 3.8), 0.0, 0.0, 5.6, 1.6)
    for k in range(4):
        pot(-(3.2 + k * 1.4) * free, RY0 + 3.8, FL, 0.5, 1.0, CLAY[k % 5])
    shelf(IW(RX0 if free > 0 else RX1, 1.0, PI / 2 if free > 0 else -PI / 2), 0.0, 6.0, FL + 1.2, 3, 1.3, 2.2)
    for k in range(3):
        watering_can((RX0 + 1.2 if free > 0 else RX1 - 1.2), -3.6 + k * 0.9, FL)
    for k, y in enumerate((-1.0, 2.0)):
        herbs_hanging(-5.0, 5.0, y, FL + 10.6, 7)
    hearth(IW(free * 3.6, RY1, 0.0), 6.6, 8.6)
    armchair(free * 3.6 - 2.0, RY1 - 3.6, PI + 0.4, FL, hexc(CITY_GREEN_ROOF[1]))
    armchair(free * 3.6 + 2.0, RY1 - 3.6, PI - 0.4, FL, WINE)
    rug(free * 3.6, RY1 - 4.4, 6.0, 4.0, hexc(CITY_GREEN_ROOF[0]))
    dtable(-free * 4.6, 3.6, 4.0, 2.8, 0.0, FL, 3.4, True, True, LINEN)
    chair(-free * 4.6, 1.4, PI)
    chair(-free * 4.6 + 2.4, 3.6, PI / 2)
    planter(-free * 4.6, 3.6, FL + 3.45, 1.6, 0.8, True, 0.0, 0.5)
    crossed_swords(IW(RX1 if free > 0 else RX0, 3.0, -PI / 2 if free > 0 else PI / 2), 0.0, FL + 7.4, 0.8, hexc(CITY_GREEN_ROOF[0]))
    chandelier(0.0, 0.0, 9.6, 13.2, 2.0, 6)
    npc(-5.6 * free, RY0 + 5.0)
    npc(0.0, 0.6)
    npc(free * 3.6, 1.6)


# =========================================================================================================================
# #82 WOODCARVER'S HOUSE (full): stone below, a timbered storey above, a side gable held between two crow-stepped stone
# gables, a small front gablet over the door with deep-carved scalloped bargeboards and a carved finial, a carved bear by
# the door; inside the carving shop: benches, chisel racks, half-made figures, logs; upstairs a carved bed and chest.
# =========================================================================================================================
def woodcarver():
    begin4("R82_Woodcarver", 82, 8282)
    Z3 = 21.6
    Y0, Y1 = -7.8, 8.3
    X0, X1 = sides(Y0, Y1)
    OUT = rect(X0, Y0, X1, Y1)
    DX = 0.0
    OPEN = [door2((DX, Y0)), win2((-7.4, Y0), 3.2), win2((7.4, Y0), 3.2), win2((-4.0, Y1)), win2((4.0, Y1))]
    RX0, RY0, RX1, RY1 = ground4(OUT, OPEN, MT, "planks", (DX, 5.0), edges=wall_edges())
    wedges(X0, X1, Y0, Y1)
    BAYS = {0: "bwbxbwb", 2: "bwxwb"}
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, SHUT["brown"], True, True, (1, 3))
    curtains_timber((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, [NAVY, LINEN, WINE])
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    RISE, OVER = 7.0, 0.8
    A.gable(M, cx, cy, Z3, X1 - X0, Y1 - Y0, RISE, TERRA, OVER, -0.5, None, 2.6, False)
    for x, yaw in ((X1, PI / 2), (X0, -PI / 2)):
        gable_wall_stepped(M @ frame(x, cy, 0, yaw), Y1 - Y0, Z3, RISE, (Y1 - Y0) / 2 + OVER, 4, 0.7, Z2 - 0.4)
    chimney_back(-4.6, Y1 - 0.6, FL + 9.0, 29.0)
    # the carved gablet over the door: plaster face, scalloped bargeboards, a carved finial
    GW, GD, GR = 6.4, 4.0, 3.6
    gm = M @ frame(DX, Y0 + GD / 2 - 0.4, 0, PI / 2)
    A.box(A.body, M, (DX, Y0 + GD / 2 - 0.2, Z3 + 0.6), (GW - 0.6, GD, 2.0), PLASTERS[1])
    A.gable(gm, 0, 0, Z3 + 1.6, GD, GW, GR, TERRA, 0.7, 0.6, None, 2.0, False)
    gable_end(gm, 0, -GD / 2, -1, Z3 - 0.4, Z3 + 1.6, GW, GR, 0.7, PLASTERS[1], 0.6, False)
    A.win(M @ frame(DX, Y0 - 0.4, Z3), 0, 1.9, 2.4, 2.4, None, False, -0.1)
    bf = M @ frame(DX, Y0 - 0.95, 0)
    reach = GW / 2 + 0.7
    for s in (-1, 1):
        for k in range(6):
            u0, u1 = reach - k * reach / 6, reach - (k + 1) * reach / 6
            z0, z1 = roof_under(Z3 + 1.6, GR, reach, u0) + 0.2, roof_under(Z3 + 1.6, GR, reach, u1) + 0.2
            A.beam(bf, (s * u0, 0, z0), (s * u1, 0, z1), 0.9, 0.3, OAK2, (0, -1, 0), A.props)
            um = (u0 + u1) / 2
            A.props.blob(bf @ Vector((s * um, -0.05, (z0 + z1) / 2 - 0.55)), 0.32, OAK if k % 2 else LIGHTWOOD, 0.7)
    A.box(A.props, bf, (0, 0, Z3 + 1.6 - 0.5 + GR + 0.7), (0.4, 0.4, 1.8), OAK2)
    A.props.blob(bf @ Vector((0, 0, Z3 + 1.6 - 0.5 + GR + 1.8)), 0.45, GOLD, 1.2)

    Ff = Face(OUT[0], OUT[1])
    steps(DX, Y0, 7.0, 2.2)
    front_bits(Ff, Y0, DX, None, X1 - 0.9, "bear")
    lamp_post(X0 + 1.4, Y0 - 1.1, None, 8.0)
    bear_carving(-4.6, -8.7, G(-4.6, -8.7) - 0.1, 0.3, 0.85)
    logs(M @ frame(5.6, -8.6, G(5.6, -8.6) - 0.1), 0, 0, 7, 2.4, 0.4)
    for x in (-7.4, 7.4):
        flowerbox(Ff.f, Ff.lx((x, Y0)), 3.9, 3.4)

    # -- ground floor: carving benches, chisel racks, half-made figures, a log pile, a fireside
    g, f = workbench(-6.0, RY0 + 1.5, 6.6, 2.6, FL, PI, True, False, A.piece("Counter"))
    bear_carving(-6.6, RY0 + 1.5, FL + 3.8, PI, 0.35)
    toy_figure(f, 1.6, 0.0, 3.8, 1.3, LIGHTWOOD, 1)
    chisel_rack(IW(-6.0, RY0, PI), 0.0, FL + 7.4, 8)
    g, f = workbench(6.0, RY0 + 1.5, 6.6, 2.6, FL, PI, True, True, A.piece("Counter"))
    A.tube(A.props, f @ frame(-1.2, 0.2, 4.4) @ Matrix.Rotation(PI / 2, 4, "Y"), 0, 0, -1.6, 1.6, 0.6, 0.6, LIGHTWOOD, 10)
    for x in (-6.0, 6.0):
        stool(x, RY0 + 3.6, FL)
    logs(F_(RX0 + 1.4, 2.0, FL, PI / 2), 0, 0, 9, 3.0, 0.5)
    for k in range(3):
        toy_figure(M, 2.0 + k * 1.4, -0.6, FL, 2.4 - 0.4 * k, LIGHTWOOD, k % 3)
    hearth(IW(-4.6, RY1, 0.0), 6.6, 8.6)
    armchair(-4.6, RY1 - 3.6, PI, FL, WINE)
    rug(-4.6, RY1 - 4.4, 5.6, 3.6, NAVY)
    chest(1.4, RY1 - 1.4, 0.0, FL, 3.2, OAK2, True)
    crossed_swords(IW(RX0, -3.0, PI / 2), 0.0, FL + 7.4, 0.8, WINE)
    chandelier(0.0, -1.0, 9.6, 13.2, 2.2, 6)
    npc(-6.0, RY0 + 4.4)
    npc(6.0, RY0 + 4.4)
    npc(2.0, 2.6)
    # the stair along the east wall, the bedroom above with a carved bed
    HOLE = (RX1 - 4.4, RX1, -2.0, RY1)
    deck(X0 + 1.0, X1 - 1.0, Y0 + 1.0, Y1 - 1.0, Z2, holes=[HOLE], jspan=(RY0, RY1))
    stair(RX1 - 2.1, RY1 - 11.0, 11.0, FL, Z2, 4.0, 0.0, rail=-1)
    railing([(RX1 - 4.4, 5.4), (RX1 - 4.4, -2.0), (RX1 - 0.2, -2.0)], Z2)
    bed(-4.4, RY1 - 4.2, 0.0, Z2, True, hexc(CITY_GREEN_ROOF[1]), True)
    for s in (-1, 1):
        A.props.blob(W(-4.4 + s * 2.6, RY1 - 0.6, Z2 + 7.4), 0.45, GOLD, 1.0)
    chest(-4.4, 1.6, 0.0, Z2, 3.4, None, True)
    wardrobe(IW(RX0, -3.6, PI / 2), 0.0, 4.0, 7.0, 1.8, Z2)
    g, f = dtable(1.0, RY0 + 1.8, 4.6, 2.4, 0.0, Z2, 3.4, True)
    toy_figure(f, -1.0, 0.0, 3.45, 1.0, LIGHTWOOD, 0)
    toy_figure(f, 0.6, 0.0, 3.45, 1.0, LIGHTWOOD, 2)
    chair(1.0, RY0 + 3.8, 0.0, Z2)
    rug(0.0, 0.0, 6.0, 4.0, WINE, GOLD, Z2)
    mana_lantern(M, 0.0, 0.0, Z3 - 1.0, 0.8)
    npc(0.0, -2.4, Z2)
    npc(-1.6, 2.0, Z2)


# =========================================================================================================================
# #83 BELL-FOUNDER'S HOUSE: stone below, a low timbered knee storey under a side gable with two gabled dormers, a small
# bronze bell hung on a bracket under the verge of the free gable; inside the casting shop: a furnace with a crucible
# of bronze, a loam mould, bellows, finished bells hung from a beam, a counter of hand bells.
# =========================================================================================================================
def bellfounder():
    begin4("R83_Bellfounder", 83, 8383)
    Z3 = 17.6
    Y0, Y1 = -7.85, 7.8
    X0, X1 = sides(Y0, Y1)
    OUT = rect(X0, Y0, X1, Y1)
    DX = 2.2
    OPEN = [door2((DX, Y0)), win2((-5.4, Y0), 3.2)]
    RX0, RY0, RX1, RY1 = ground4(OUT, OPEN, MT, "flags", (DX, 5.0), d1=1.0, ins=0.8, qp=0.9)
    allow_front(A.lim[0], A.lim[1], 27.0, 1.0)
    BAYS = {0: "bxxxb", 2: "bxwxb"}
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, None, False, True)
    deck(X0 + 1.0, X1 - 1.0, Y0 + 1.0, Y1 - 1.0, Z2)
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    RISE = 7.2
    side_gable(cx, cy, Z3, Z3 + 0.1, X1 - X0, Y1 - Y0, RISE, 0.8, 0.6, PLASTERS[0])
    for k, x in enumerate((-4.2, 4.2)):
        dormer4(x, Y0 + 1.0, Z3 - 1.4, 5.0, 4.4, 4.0, 2.6, PLASTERS[2 + k])
        A.box(A.props, M, (x, Y0 + 0.75, Z3 + 0.9), (2.4, 0.12, 0.3), GOLD)
    chimney_back(-4.6, Y1 - 0.6, FL + 9.0, 25.0)
    # the bell under the verge of the east gable: an oak bracket out of the gable apex
    gx = X1 + 0.1
    za = roof_under(Z3 + 0.1, RISE, (Y1 - Y0) / 2 + 0.8, 0.0)
    A.box(A.R["Body_Frame"], M, (gx + 0.4, cy, za - 1.2), (1.0, 0.6, 0.6), OAK)
    A.beam(M, (gx - 0.1, cy, za - 3.0), (gx + 0.8, cy, za - 1.4), 0.4, 0.4, OAK2, (0, 1, 0), A.R["Body_Frame"])
    bell(M, gx + 0.7, cy, za - 1.55, 0.6)
    # the front
    Ff = Face(OUT[0], OUT[1])
    steps(DX, Y0, 7.0, 2.2)
    front_bits(Ff, Y0, DX, None, X1 - 0.9, "bell", 11.6, 2.15)
    lamp_post(-9.2, Y0 - 1.4, None, 8.0)
    bell(Ff.f, Ff.lx((DX, Y0)) + 3.6, -1.4, 10.4, 0.45)
    A.box(A.props, Ff.f, (Ff.lx((DX, Y0)) + 3.6, -0.8, 10.4), (0.3, 1.3, 0.3), IRON)
    mould(6.0, -9.2, G(6.0, -9.2) - 0.1, 0.6)

    # -- inside: the furnace and crucible, the mould, bellows, bells on a beam, the counter of hand bells
    crucible(-4.6, RY1 - 2.6, FL, 1.4)
    A.box(A.R["Body_Interior"], M, (-4.6, RY1 - 1.0, FL + 7.2), (4.6, 2.0, 3.0), LIMED[1])
    bellows(-1.2, RY1 - 2.4, FL, PI / 2)
    mould(-7.0, -1.0, FL, 1.2)
    mould(-4.0, -3.4, FL, 0.9)
    A.box(A.R["Body_Interior"], M, (3.0, 2.2, FL + 10.8), (9.0, 0.6, 0.6), OAK)
    for k, r in enumerate((0.9, 0.6, 1.2, 0.75)):
        bell(M, -0.4 + k * 2.2, 2.2, FL + 10.5, r)
    g, f = counter(3.6, RY0 + 2.2, 6.2, 2.2, FL, 0.0, 3.8)
    for k in range(5):
        bell(f, -2.4 + k * 1.2, 0.2, 3.82 + 0.75, 0.3)
        A.tube(A.props, f, -2.4 + k * 1.2, 0.2, 3.82, 3.95, 0.4, 0.4, OAK2, 8)
    dtable(5.6, RY1 - 2.0, 3.6, 2.4, 0.0, FL, 3.4, True, True, LINEN)
    chair(5.6, RY1 - 4.0, PI)
    stool(3.2, RY1 - 2.0, FL)
    tool_wall(IW(RX1, -0.6, -PI / 2), -2.6, 2.6, FL + 4.0, FL + 8.6)
    crossed_swords(IW(RX0, 3.0, PI / 2), 0.0, FL + 7.4, 0.8, NAVY)
    chandelier(1.0, -0.6, 9.6, 13.2, 2.0, 6)
    npc(3.6, RY0 + 4.2)
    npc(-2.0, -0.6)
    npc(5.0, 1.0)


# =========================================================================================================================
# #84 HATTER'S HOUSE: the last house of the south-east row. Stone below, a timbered storey with navy shutters under a
# side gable, crossed by a front gable over a two-storey timber oriel whose ground light is a window full of hats on
# stands, a hat-shaped sign; inside the hat shop: stands and shelves of hats, a blocking bench, a mirror, a fireside.
# =========================================================================================================================
def hatter():
    begin4("R84_Hatter", 84, 8484)
    Z3 = 21.8
    Y0, Y1 = -7.8, 8.3
    X0, X1 = sides(Y0, Y1)
    OUT = rect(X0, Y0, X1, Y1)
    free = -1 if 1 in A.wedge else 1
    BX = -free * 3.6
    DX = free * 5.2
    Ff = Face(OUT[0], OUT[1])
    bay_hole = (Ff.lx((BX, Y0)) - 2.9, Ff.lx((BX, Y0)) + 2.9, FL + 2.2, FL + 9.0)
    OPEN = [door2((DX, Y0)), win2((-4.0, Y1)), win2((4.0, Y1))]
    RX0, RY0, RX1, RY1 = ground4(OUT, OPEN, MT, "planks", (DX, 5.0), edges=wall_edges(), extra={0: [bay_hole]})
    wedges(X0, X1, Y0, Y1)
    zb = ground_low([(BX - 5, Y0 - 2), (BX + 5, Y0 - 2), (BX + 5, Y0), (BX - 5, Y0)]) - 0.6
    top = bay_window(BX, Y0, zb, FL + 1.7, 8.0, 1.2, 6.6, roof=False)
    # the oriel carries on up the upper storey under its own cross gable
    b = A.R["Body_Frame"]
    yf = Y0 - 1.2
    A.box(b, M, (BX, yf / 2 + Y0 / 2, top + 0.6), (8.2, 1.9, 0.6), OAK2)
    for x in (BX - 2.3, BX, BX + 2.3):
        A.box(b, M, (x, yf + 0.3, (top + 0.9 + Z3 - 0.2) / 2), (0.6, 0.6, Z3 - top - 1.1), OAK)
    for x in (BX - 1.15, BX + 1.15):
        A.box(A.glow, M, (x, yf + 0.45, Z2 + 3.6), (1.6, 0.2, 4.4), GLOW)
        for q in (-1, 1):
            A.box(A.props, M, (x + q * 0.55, yf + 0.3, Z2 + 3.6), (0.45, 0.08, 4.2), NAVY)
    A.box(A.body, M, (BX, (yf + Y0) / 2 + 0.2, (top + 0.9 + Z2 + 1.3) / 2), (5.2, Y0 - yf - 0.2, Z2 + 1.3 - top - 0.9), PLASTERS[0])
    for s in (-1, 1):
        A.box(A.body, M, (BX + s * 2.55, (yf + Y0) / 2 + 0.2, (top + 0.9 + Z3) / 2), (0.3, Y0 - yf - 0.1, Z3 - top - 0.9), PLASTERS[1])
    A.box(A.body, M, (BX, yf + 0.5, (Z2 + 5.8 + Z3 - 0.35) / 2), (5.0, 0.4, Z3 - 0.35 - Z2 - 5.8), PLASTERS[0])
    A.box(b, M, (BX, yf + 0.25, Z3 - 0.1), (5.6, 0.7, 0.5), OAK)
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, Y0, X1, Y1), Z2, Z3 - Z2, {0: "bwxwb", 2: "bwxwb"}, NAVY, False, True)
    curtains_timber((X0, Y0, X1, Y1), Z2, Z3 - Z2, {0: "bwxwb", 2: "bwxwb"}, [NAVY, WINE, GOLD])
    deck(X0 + 0.9, X1 - 0.9, Y0 + 0.9, Y1 - 0.9, Z2)
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    RISE = 6.6
    side_gable(cx, cy, Z3, Z3 + 0.1, X1 - X0, Y1 - Y0, RISE, 0.8, 0.5, PLASTERS[0])
    CD = cy - yf + 0.6
    gm = M @ frame(BX, yf + CD / 2, 0, PI / 2)
    A.gable(gm, 0, 0, Z3 + 0.3, CD, 6.4, 4.0, TERRA, 0.6, 0.5, None, 2.2, False)
    gable_end(gm, 0, -CD / 2, -1, Z3 - 0.3, Z3 + 0.3, 6.4, 4.0, 0.6, PLASTERS[0], 0.7, True)
    hat(M @ frame(BX, yf + 0.2, Z3 + 0.3 - 0.5 + 4.0 + 0.4), 0, 0, 0, 1, NAVY, 0.9)
    chimney_back(-free * 4.6, Y1 - 0.6, FL + 9.0, 27.0)

    # the hat window: hats on stands in the oriel
    for k in range(3):
        hat_stand(BX - 2.0 + k * 2.0, yf + 0.6, FL + 1.75, k % 3, (NAVY, WINE, TEAL_SH)[k], 2.4 + 0.6 * (k % 2))
    steps(DX, Y0, 6.4, 2.2, (free,))
    runes(Ff.f @ frame(0, -0.9, 0), Ff.lx((DX, Y0)), 12.4, 4.0)
    wall_mana(Ff.f, Ff.lx((0.75 * free, Y0)), 7.4, 1.4)
    trade_sign4(Ff.f, Ff.lx((DX + 0.0, Y0)) + free * 3.6, 11.4, "hat", 1.6)

    # -- inside: hat stands and shelves of hats, a blocking bench, a long mirror, the fireside
    for k in range(4):
        hat_stand(-free * 0.6 + free * k * 1.8, 0.4, FL, k % 3, None, 4.0)
    hf = IW(RX0 if free > 0 else RX1, 1.4, PI / 2 if free > 0 else -PI / 2)
    b2 = A.R["Body_Interior"]
    for k in range(4):
        A.box(b2, hf, (0, -0.6, FL + 1.6 + k * 2.2), (6.6, 1.2, 0.25), OAK2)
        for j in range(4):
            hat(hf, -2.4 + j * 1.6, -0.6, FL + 1.73 + k * 2.2, (j + k) % 3, None, 0.8)
    for s in (-1, 1):
        A.box(b2, hf, (s * 3.45, -0.6, FL + 4.9), (0.3, 1.2, 7.6), OAK)
    g, f = workbench(free * 4.6, RY1 - 1.5, 6.0, 2.6, FL, 0.0, False, False, A.piece("Counter"))
    for k in range(3):
        A.tube(A.props, f, -1.8 + k * 1.8, 0.0, 3.8, 4.8, 0.5, 0.48, LIGHTWOOD, 10)
        A.props.blob(f @ Vector((-1.8 + k * 1.8, 0.0, 4.8)), 0.48, LIGHTWOOD, 0.6)
    stool(free * 4.6, RY1 - 3.6, FL)
    mf = IW(-free * 0.0 + (RX1 if free > 0 else RX0), -3.6, -PI / 2 if free > 0 else PI / 2)
    A.box(b2, mf, (0, -0.2, FL + 4.6), (3.0, 0.4, 7.4), OAK)
    A.box(A.glow, mf, (0, -0.45, FL + 4.6), (2.2, 0.1, 6.4), hexc(CITY_STONE[2]))
    g, f = counter(-free * 1.0, RY0 + 4.6, 5.0, 2.2, FL, 0.0, 3.8)
    hat(f, -1.2, 0.0, 3.82, 1, WINE, 0.8)
    hat(f, 1.0, 0.0, 3.82, 2, NAVY, 0.8)
    hearth(IW(-free * 4.6, RY1, 0.0), 6.6, 8.6)
    armchair(-free * 4.6, RY1 - 3.4, PI, FL, NAVY)
    rug(-free * 4.6, RY1 - 4.2, 5.4, 3.6, WINE)
    crossed_swords(IW(RX1 if free < 0 else RX0, 3.4, -PI / 2 if free < 0 else PI / 2), 0.0, FL + 7.4, 0.8, NAVY)
    chandelier(0.0, 0.0, 9.6, 13.2, 2.0, 6)
    npc(-free * 1.0, RY0 + 6.6)
    npc(BX, Y0 + 2.6)
    npc(free * 4.6, RY1 - 4.6)


HOUSES = (("68", tanner), ("69", smith_widow), ("70", brewer), ("71", mage), ("77", spice), ("78", fishwife), ("79", scholar),
          ("80", adventurer), ("81", gardener), ("82", woodcarver), ("83", bellfounder), ("84", hatter))
ONLY = next((a[5:].split(",") for a in sys.argv if a.startswith("only=")), [k for k, _ in HOUSES])
FITS = []
for key, fn in HOUSES:
    if key in ONLY:
        fn()
        if "nodefight" not in sys.argv:
            defight(160)
            defight(60)
            facefix()
        FITS.append(check_fit())

publish(BUILT, 0)
SOLIDS = None
_total, _count, _per = 0, 0, {}
for _o in bpy.data.collections["fae_kit"].objects:
    _o.data.calc_loop_triangles()
    _t = len(_o.data.loop_triangles)
    _total += _t
    _count += 1
    _k = _o.name.split("_")[0]
    _per[_k] = _per.get(_k, 0) + _t
    assert _t < 15000, (_o.name, _t)
print(f"ROWS4 {_count} meshes, {_total} triangles, per house {_per}, fit {sum(FITS)}/{len(FITS)} pass")
