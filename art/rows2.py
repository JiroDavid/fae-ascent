"""Density pass job 2: rows C, D and E of the City of Aster (12 tier 4 row houses) in TRUE WORLD COORDINATES: one FBX
(out/rows2.fbx), insert at the world origin.
Row C  Podium Row West (curved, faces the plaza, kept under 28-32 so the plaza sees over it; wedge-shaped party flanks)
  #51 R51_Glasscutter   side gable with two dormers, leaded panes, a mana lamp in the shop window, a rose window
  #52 R52_Bookbinder    side gable crossed by a crow-stepped stone bay gable, a window seat of stacked books
  #53 R53_Locksmith     (full) side gable carried over a covered timber outside stair, iron-studded door, a giant key sign
  #54 R54_Lampmaker     jettied upper floor, gable to the lane, three mana lanterns hung across the front
Row D  Bellwright Row (north side of Chapel Walk)
  #55 R55_Saddler       (full) half-hipped roof, a balcony, an arched cart door, a hitching rail hung with harness
  #56 R56_Netmender     steep gable to the lane, a timber outside stair to the upper door, nets on the rail
  #57 R57_Mason         heavy-quoined stone ground floor, a hipped roof with a teal-capped corner turret, a carved crest
  #58 R58_Guard         all stone, crow-stepped gables, a crossed-sword plaque over the door, flower boxes, a sword vane
Row E  Chapel Row (south side of Chapel Walk)
  #59 R59_Herbseller    side gable with two shed dormers, herbs drying under deep eaves, a green door
  #60 R60_Baker         cross gable over a shop bay, a bread oven bulging from the side wall, flour sacks
  #61 R61_Runecarver    (full) gable to the lane, an open stone outside stair, a glowing rune band round the door
  #62 R62_Swordpolisher jettied upper floor, gable to the lane, a whetstone wheel under a lean-to, a crossed-swords sign
Terraced pairs #56/#57, #59/#60 and #61/#62 share a party wall (built once, by the lower id) across the gap their margins leave.
Colours only from city_palette.py. Mesh groups per house (each rolls over before the triangle limit):
  <B>_Stone_Walls/_Stone_Base/_Stone_Chimney/_Stone_Steps/_Stone_Party, <B>_Body_Frame/_Body_Interior   collide
  <B>_Roof*, <B>_Props*, <B>_Glow*                                                                       no collide
  <B>_Seat_<n>, <B>_Bed_<n>, <B>_Counter_<n>, <B>_NPC_<n> (0.5 stud markers, no collide)"""
import sys
import time

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\craft_lib.py").read(), globals())
FL = 1.0
exec(open(ART + r"\craft_props.py").read(), globals())
exec(open(ART + r"\craft_build.py").read(), globals())
exec(open(ART + r"\housesa_lib.py").read(), globals())
FL = 1.0
exec(open(ART + r"\rows2_lib.py").read(), globals())


POST = []


def fdoor(x, Y0, w=5.0, h=7.0, leaf=None):
    """Sill through the front wall and two leaves standing open inside."""
    threshold(x, Y0, w, 0.0, INS, 0.85)
    door_leaves(x, Y0 + INS, w - 0.4, h)
    if leaf:
        for s in (-1, 1):
            A.box(A.props, M, (x + s * (w / 2 + 0.05), Y0 + INS + (w - 0.4) / 4, FL + h / 2), (0.5, (w - 0.4) / 2 - 0.5, h - 1.2), leaf)


# =========================================================================================================================
# ROW C: PODIUM ROW WEST
# =========================================================================================================================
def glasscutter():
    """#51: a glass-cutter's shop. Leaded diamond panes in every window, a mana lamp in the shop window, a glowing rose
    window in the free west gable, two dormers on the front slope. Inside: the cutting bench, racks of coloured glass."""
    L = begin("R51_Glasscutter", 51, 5151)
    X0, X1, Y0, Y1 = L.XL, L.XR, L.YF, L.YB
    Z3 = Z2 + 6.4
    OUT = rect(X0, Y0, X1, Y1)
    OPEN = [door_((4.0, Y0)), win_((-4.0, Y0), 4.2), win_((X0, -1.5)), win_((-4.0, Y1)), win_((4.0, Y1), 3.0)]
    zlo = shell(OUT, OPEN, key=hexc(CITY_TEAL[2]))
    Ff, Fw = Face(OUT[0], OUT[1]), Face(OUT[3], OUT[0])
    leaded(Ff.f, Ff.lx((-4.0, Y0)), FL + 3.0, FL + 7.0, 4.2)
    leaded(Fw.f, Fw.lx((X0, -1.5)), FL + 3.0, FL + 7.0, 3.6)
    mana_lantern(Ff.f, Ff.lx((-4.0, Y0)), -0.45, FL + 7.4, 0.55)
    storey((X0, Y0, X1, Y1), Z2, 6.4, {0: "bswsb", 1: "xsx", 2: "xwxwx", 3: "xsx"}, SHUT["teal"], True)
    groof(0.0, 0.0, Z3, X1 - X0, Y1 - Y0, 8.0, "x", 0.7, 0.6, PLASTERS[0])
    A.gable_front(M, X1, 0.0, Z3, Y1 - Y0, 8.0, 0, PI / 2)
    gw = M @ frame(X0, 0.0, Z3, -PI / 2)
    A.beam(gw, (-5.0, -0.3, 0.5), (0, -0.3, 5.0), 0.7, 0.5, OAK2)
    A.beam(gw, (5.0, -0.36, 0.5), (0, -0.36, 5.0), 0.7, 0.5, OAK2)
    extrude(A.body, gw, circle(0, 2.6, 1.9, 16), "y", -0.75, -0.45, OAK)
    extrude(A.glow, gw, circle(0, 2.6, 1.5, 16), "y", -0.62, -0.4, MANA)
    extrude(A.props, gw, star(0, 2.6, 1.2, 0.5, 6), "y", -0.95, -0.7, GOLD)
    for x in (-5.0, 5.0):
        A.dormer(M, x, Y0 + 1.6, Z3 + 0.3, TERRA, 0.0)
    hstack(X0 - 0.6, 2.4, X0 + 2.4, 5.6, FL + 9.0, Z3 + 5.6)

    # -- inside: the shop at the front, the cutting bench and glass racks, the hearth corner, a little kitchen
    RX0, RX1, RY0, RY1 = X0 + INS, X1 - INS, Y0 + INS, Y1 - INS
    fdoor(4.0, Y0)
    hearth(IW(RX0, 4.0, PI / 2), 6.0, 9.0, FL)
    armchair(-6.0, 2.2, -PI / 2, FL, WINE)
    armchair(-6.0, 6.2, -PI / 2, FL, hexc(CITY_TEAL[2]))
    rug(-6.4, 4.0, 4.6, 7.0, NAVY)
    g = A.piece("Counter")
    workbench(2.0, RY1 - 1.5, 8.0, 2.8, FL, 0.0, False, True, g)
    for k in range(5):
        A.box(A.glow if k % 2 else A.props, M, (-0.6 + k * 1.3, RY1 - 1.6, FL + 3.95), (1.0, 1.4, 0.08), (MANA, GOLD, WINE, LINEN, hexc(CITY_TEAL[0]))[k])
    stool(2.0, RY1 - 4.0, FL)
    glass_rack(IW(RX1, 0.0, -PI / 2), 1.0, 7.0, FL)
    counter(5.6, -3.0, 4.8, 2.4, FL, 0.0, 4.0)
    for k in range(3):
        crystal(A.glow, M, 4.3 + k * 1.3, -3.0, FL + 4.4, 0.3, 0.8, (MANA, MANA2)[k % 2])
    dtable(-2.8, -4.0, 5.0, 3.0, 0.0, FL, 3.4, True, False, LINEN)
    for x in (-4.0, -1.6):
        chair(x, -6.0, PI, FL)
        chair(x, -2.0, 0.0, FL)
    kitchen(IW(RX0, -5.6, PI / 2), 0.0, 4.0, FL, 2.4, False, False)
    chandelier(0.0, 0.0, 8.6, 12.0, 2.2, 6)
    sconce(IW(-6.0, RY0, PI), 0.0, FL + 7.6)
    sconce(IW(RX1, -5.0, -PI / 2), 0.0, FL + 7.6)
    npc(5.6, -0.8, FL)
    npc(-3.0, 4.0, FL)
    npc(2.0, 4.6, FL)

    # -- outside: steps along the facade to the west, a mana lantern, a glowing planter, the wedge flank to the east
    steps_out(4.0, Y0, 6.4, 2.2, (-1,))
    wall_mana(Ff.f, Ff.lx((8.0, Y0)), 7.0, 2.1)
    planter(-7.0, Y0 - 1.2, G(-7.0, Y0 - 1.2) - 0.2, 3.6, 1.1)
    runes(Ff.f @ frame(0, -1.2, 0), Ff.lx((4.0, Y0)), MT + 0.3, 3.0)
    wedge_wall(1, X1, Y0, Y1, zlo, MT)
    remember(51, (X0, Y0, X1, Y1), Z3, zlo)


def bookbinder():
    """#52: a bookbinder's house. A two-storey stone bay carries a crow-stepped cross gable through the side-gabled roof;
    inside the bay a window seat stacked with books, the binding press, bookcases, the reading corner by the hearth."""
    L = begin("R52_Bookbinder", 52, 5252)
    X0, X1, Y0, Y1 = L.XL, L.XR, L.YF, L.YB
    Ym = Y0 + 2.0
    bx0, bx1 = -8.0 + 0.0, -1.4
    Z3 = Z2 + 6.0
    OUT = [(X0, Ym), (bx0, Ym), (bx0, Y0), (bx1, Y0), (bx1, Ym), (X1, Ym), (X1, Y1), (X0, Y1)]
    bcx = (bx0 + bx1) / 2
    OPEN = [door_((3.6, Ym)), win_((bcx, Y0), 4.2, FL + 2.6), win_((-3.5, Y1)), win_((4.0, Y1), 3.0)]
    zlo = shell(OUT, OPEN, key=NAVY, floor_rects=[(X0, Ym, X1, Y1), (bx0, Y0, bx1, Ym + 2 * INS)])
    # the bay's upper storey in stone, its window, the crow-stepped gable
    A.use("Stone_Walls", "Body_Frame")
    bay = rect(bx0, Y0, bx1, Ym)
    for i in (0, 1, 3):
        F = Face(bay[i], bay[(i + 1) % 4])
        hl = [(F.lx((bcx, Y0)) - 1.95, F.lx((bcx, Y0)) + 1.95, Z2 + 1.4, Z2 + 6.2)] if i == 0 else []
        masonry(F.f, -F.L / 2, F.L / 2, MT + 0.6, Z3, hl, thick=THICK, big=2.6, courses=(1.5, 1.75), colours=LIME, out_max=0.12)
        if i == 0:
            hdress(F.f, F.lx((bcx, Y0)), Z2 + 1.4, Z2 + 4.4, 3.6, 1.4, base=MT + 0.6)
            curt = CLOTHS[1]
            for s in (-1, 1):
                A.box(A.props, F.f, (F.lx((bcx, Y0)) + s * 1.45, 0.02, Z2 + 3.5), (0.7, 0.08, 3.6), curt)
    hquoins(bay, MT + 0.6, Z3, 2.0, 1.2, 0.8, skip=(2, 3))
    deck(bx0 + 0.5, bx1 - 0.5, Y0 + 0.5, Ym + 0.5, Z2)
    deck(X0 + 0.5, X1 - 0.5, Ym + 0.5, Y1 - 0.5, Z2)
    storey((X0, Ym, X1, Y1), Z2, 6.0, {0: "xbxsx", 1: "xsx", 2: "xwxwx", 3: "xsx"}, SHUT["blue"], True)
    cy = (Ym + Y1) / 2
    groof(0.0, cy, Z3, X1 - X0, Y1 - Ym, 6.6, "x", 0.7, 0.6, PLASTERS[1])
    for e in (-1, 1):
        A.gable_front(M, X0 if e < 0 else X1, cy, Z3, Y1 - Ym, 6.6, 0, e * PI / 2)
    # cross gable: ridge from the bay front back to the main ridge
    groof(bcx, (Y0 + cy) / 2 + 0.3, Z3, bx1 - bx0, cy - Y0 + 0.6, 4.6, "y", 0.5, 0.2, None)
    cf = M @ frame(bcx, Y0, Z3 - 0.6)
    top = crow_gable(cf, bx1 - bx0 + 1.4, 0.6, 4.6, (bx1 - bx0) / 2 + 0.5, 3, 1.2, LIME)
    A.box(A.glow, cf, (0, -0.15, 3.0), (0.9, 0.1, 1.8), MANA)
    A.box(A.stonework, cf, (0, 0.05, 3.0), (1.6, 0.4, 2.6), TRIM[0])
    hstack(4.0, Y1 - 2.4, 7.0, Y1 + 0.6, FL + 9.0, Z3 + 3.6)

    # -- inside: the window seat in the bay, the binding press, bookcases, the reading corner by the hearth
    RX0, RX1, RY0, RY1 = X0 + INS, X1 - INS, Ym + INS, Y1 - INS
    fdoor(3.6, Ym)
    bench_seat(bcx, Y0 + INS + 1.0, bx1 - bx0 - 2.2, FL, PI, back=False)
    for k in range(4):
        h = 0.0
        for j in range(3 + k % 2):
            A.box(A.props, M, (bcx - 1.6 + k * 1.1, Y0 + INS + 1.0, FL + 2.3 + h), (0.9 - 0.08 * j, 1.2, 0.3), BOOKS[(k + j) % len(BOOKS)])
            h += 0.32
    hearth(IW(5.5, RY1, 0.0), 6.0, 9.0, FL)
    armchair(3.8, 3.2, PI * 0.85, FL, NAVY)
    armchair(7.4, 3.0, -PI * 0.85, FL, WINE)
    rug(5.6, 3.0, 6.0, 4.4, hexc(CITY_TEAL[2]))
    bookcase(IW(RX0, 0.0, PI / 2), 0.0, 8.0, FL, 9.6, 1.3, 6, True)
    bookcase(IW(-5.0, RY1, 0.0), 0.0, 6.0, FL, 9.6, 1.3, 6)
    g = A.piece("Counter")
    workbench(-3.0, 1.2, 6.0, 2.8, FL, 0.0, False, False, g)
    pf = F_(-1.6, 1.2, FL + 3.8)
    for s in (-1, 1):
        A.box(A.props, pf, (s * 0.9, 0, 1.2), (0.35, 0.35, 2.4), IRON)
    A.box(A.props, pf, (0, 0, 2.5), (2.4, 0.6, 0.4), IRON)
    A.box(A.props, pf, (0, 0, 0.5), (1.9, 1.4, 0.35), OAK2)
    A.tube(A.props, pf, 0, 0, 0.7, 2.3, 0.18, 0.18, IRON, 8)
    for k in range(3):
        A.box(A.props, M, (-4.4 + k * 0.9, 1.2, FL + 3.9 + 0.1 * k), (0.8, 1.2, 0.2 + 0.1 * k), BOOKS[k])
    stool(-3.0, 3.6, FL, PI)
    jars(IW(RX1, 0.0, -PI / 2), 1.5, 4.0, FL + 6.4, 1.0)
    dtable(7.2, -2.6, 3.2, 3.0, 0.0, FL, 3.2, True, False, NAVY)
    chair(7.2, -0.4, 0.0, FL, True, WINE)
    chandelier(-1.0, 1.0, 8.6, 12.0, 2.0, 6)
    sconce(IW(-6.0, RY1, 0.0), 0.0, FL + 7.6)
    npc(-3.0, 3.0, FL)
    npc(5.6, 0.6, FL)
    npc(bcx, Y0 + INS + 3.2, FL)

    # -- outside: steps both ways along the facade, a sword vane on the crow gable, flower boxes, the wedge flanks
    steps_out(3.6, Ym, 6.6, 2.4, (1,))
    Fm = Face((bx1, Ym), (X1, Ym))
    runes(Fm.f @ frame(0, -1.2, 0), Fm.lx((3.6, Ym)), MT + 0.3, 3.0)
    flowerbox(Face((bx0, Y0), (bx1, Y0)).f, Face((bx0, Y0), (bx1, Y0)).lx((bcx, Y0)), FL + 2.0, 3.6)
    wall_mana(Fm.f, Fm.lx((8.4, Ym)), 7.0, 2.1)
    for s in (-1, 1):
        wedge_wall(s, X0 if s < 0 else X1, Ym, Y1, zlo, MT)
    remember(52, (X0, Ym, X1, Y1), Z3, zlo)


def locksmith():
    """#53 (full): a locksmith's house. Its side-gabled roof runs on over a covered timber stair up the east side to the
    upper door; a giant gilded key hangs over an iron-studded door. Workshop below, the family's rooms above."""
    L = begin("R53_Locksmith", 53, 5353)
    X0, Y0, Y1 = L.XL, L.YF, L.YB
    SX1 = L.w / 2 - 2.0
    X1 = SX1 - 4.5
    H2 = 9.2
    Z3 = Z2 + H2
    OUT = rect(X0, Y0, X1, Y1)
    OPEN = [door_((-1.5, Y0), 5.0), win_((-7.0, Y0)), win_((3.6, Y0)), win_((-6.0, Y1)), win_((3.0, Y1), 3.0)]
    zlo = shell(OUT, OPEN, key=IRON)
    deck(X0 + 0.5, X1 - 0.5, Y0 + 0.5, Y1 - 0.5, Z2)
    dy = 6.4
    storey((X0, Y0, X1, Y1), Z2, H2, {0: "bwsxwb", 1: "xsxs", 2: "xwxwx", 3: "xsx"}, SHUT["red"], True, closed=False,
           doors={1: [(dy, 4.6)]})
    cx = (X0 + SX1 + 0.4) / 2
    groof(cx, 0.0, Z3, SX1 + 0.4 - X0, Y1 - Y0, 7.0, "x", 0.7, 0.4, PLASTERS[0])
    A.gable_front(M, X0, 0.0, Z3, Y1 - Y0, 7.0, 1, -PI / 2)
    # the covered stair: posts and a plate under the eave, a timber stair, the landing at the upper door
    b = A.R["Body_Frame"]
    sx = (X1 + 0.95 + SX1 - 0.75) / 2
    sw = SX1 - 0.75 - X1 - 0.95
    gz = G(sx, Y0 - 0.4)
    stair(sx, Y0 - 0.3, 13.0, gz, Z2, sw, 0.0, 1, b)
    land0 = Y0 - 0.3 + 13.0
    A.box(b, M, (sx, (land0 + Y1 + 0.4) / 2, Z2 - 0.3), (sw, Y1 + 0.4 - land0, 0.6), OAK2)
    PX = SX1 - 1.05
    for y in (Y0 - 0.2, 0.0, Y1 + 0.2):
        A.box(b, M, (PX, y, (gz - 0.4 + Z3) / 2), (0.6, 0.6, Z3 - gz + 0.4), OAK)
    A.box(b, M, (PX, 0.0, Z3 - 0.35), (0.8, Y1 - Y0 + 1.4, 0.7), OAK)
    for y in (Y0 + 4.0, 4.0):
        A.beam(M, (PX, y - 2.6, Z3 - 0.7), (PX, y, Z3 - 3.0), 0.5, 0.5, OAK2, (1, 0, 0), b)
    railing([(PX, land0), (PX, Y1 + 0.3)], Z2, b)
    mana_lantern(M, sx, land0 + 2.0, Z3 - 0.8, 0.6)

    # -- ground floor: the workshop. A long bench with vices and locks, the key wall, strongboxes, the trade counter
    RX0, RX1, RY0, RY1 = X0 + INS, X1 - INS, Y0 + INS, Y1 - INS
    fdoor(-1.5, Y0)
    for s in (-1, 1):
        lf = M @ frame(-1.5 + s * 2.55, Y0 + INS + 1.15, FL)
        for z in (1.6, 3.4, 5.2):
            for j in range(3):
                A.box(A.props, lf, (s * 0.24, -0.6 + j * 0.6, z), (0.1, 0.22, 0.22), IRON)
    g = A.piece("Counter")
    workbench(-5.0, RY1 - 1.5, 8.0, 2.8, FL, 0.0, True, True, g)
    kf = IW(RX0, 0.0, PI / 2)
    A.box(A.R["Body_Interior"], kf, (-1.0, -0.15, FL + 6.2), (7.0, 0.3, 4.4), LIGHTWOOD)
    for r_ in range(3):
        for k in range(9):
            kx, kz = -4.0 + k * 0.75, FL + 7.6 - r_ * 1.4
            A.box(A.props, kf, (kx, -0.45, kz), (0.12, 0.3, 0.12), IRON)
            annulus(A.props, 0, 0, 0.12, 0.28, -0.05, 0.05, GOLD if (k + r_) % 3 else IRON, 8, kf @ frame(kx, -0.55, kz - 0.45) @ Matrix.Rotation(PI / 2, 4, "X"))
            A.box(A.props, kf, (kx, -0.55, kz - 1.0), (0.1, 0.1, 0.7), GOLD if (k + r_) % 3 else IRON)
    for k, (x, y) in enumerate(((RX0 + 1.4, -5.4), (RX0 + 1.4, -2.6))):
        chest(x, y, PI / 2, FL, 3.0, IRON if k else NAVY, k == 0)
    counter(3.6, -5.2, 6.0, 2.4, FL, 0.0, 4.0)
    for k in range(4):
        A.box(A.props, M, (1.4 + k * 1.4, -5.2, FL + 4.25), (0.8, 0.5, 0.5), (GOLD, IRON, GOLD, IRON)[k])
        A.box(A.props, M, (1.4 + k * 1.4, -5.2, FL + 4.7), (0.5, 0.2, 0.5), IRON)
    stool(3.6, -2.6, FL)
    hearth(IW(RX1, 0.0, -PI / 2), 6.0, 9.0, FL)
    hstack(X1 - 2.4, -1.6, X1 + 0.5, 1.6, FL + 9.0, Z3 + 4.4)
    armchair(4.0, 0.0, PI / 2, FL, WINE)
    dtable(-2.0, 1.2, 4.4, 3.0, 0.0, FL, 3.4, True, False, LINEN)
    chair(-2.0, -0.8, PI, FL)
    chair(-2.0, 3.2, 0.0, FL)
    chandelier(-1.0, 0.0, 8.6, 12.0, 2.2, 6)
    npc(3.6, -3.0, FL)
    npc(-5.0, 4.2, FL)
    npc(2.6, 3.0, FL)

    # -- upper floor (reached by the outside stair): a bedroom with a canopy bed, the children's beds, a writing desk
    Z = Z2
    bed(-6.6, Y1 - 1.6 - 3.9, 0.0, Z, True, WINE, True)
    chest(-6.6, -1.6, 0.0, Z, 3.4)
    bed(0.0, Y1 - 1.6 - 3.9, 0.0, Z, False, NAVY)
    wardrobe(IW(X0 + 1.2, -3.0, PI / 2), 0.0, 4.0, 7.6, 1.8, Z)
    dtable(2.2, -5.6, 4.6, 2.4, 0.0, Z, 3.4)
    chair(2.2, -3.4, 0.0, Z, True, NAVY)
    A.box(A.props, M, (1.4, -5.6, Z + 3.5), (1.6, 1.2, 0.08), PAPER)
    rug(-2.0, -1.0, 6.4, 4.6, NAVY, GOLD, Z)
    armchair(-7.6, -5.8, PI / 4, Z, hexc(CITY_TEAL[2]))
    crossed_swords(IW(-2.0, Y1 - 1.2, 0.0), 0.0, Z + 6.2, 0.9)
    mana_lantern(M, -3.0, 0.0, Z3 + 2.8, 0.8)
    mana_lantern(M, 2.0, 3.0, Z3 + 2.8, 0.7)
    npc(-3.0, -3.4, Z)
    npc(2.6, 6.4, Z)

    # -- outside: the key sign, steps, a lantern, the wedge flanks (the east one is the stair's outer wall)
    Ff = Face(OUT[0], OUT[1])
    key_sign(M, -6.6, Y0 - 0.3, FL + 10.6, 0.7)
    steps_out(-1.5, Y0, 6.6, 2.2, (-1,))
    wall_mana(Ff.f, Ff.lx((1.8, Y0)), 7.0, 2.1)
    wedge_wall(-1, X0, Y0, Y1, zlo, MT)
    wedge_wall(1, SX1 - 0.7, Y0 + 0.4, Y1, zlo, FL + 4.0, -0.1)
    remember(53, (X0, Y0, X1, Y1), Z3, zlo)


def lampmaker():
    """#54: a lamp-maker's house. The upper floor jetties over the lane on carved brackets, a second jetty carries the
    gable; three mana lanterns hang across the front. Inside, shelves and strings of lamps, the workbench and the counter."""
    L = begin("R54_Lampmaker", 54, 5454)
    X0, X1, Y0, Y1 = L.XL, L.XR, L.YF, L.YB
    J = 1.0
    H2 = 6.2
    Z3 = Z2 + H2
    OUT = rect(X0, Y0, X1, Y1)
    OPEN = [door_((2.5, Y0)), win_((-3.4, Y0), 4.0), win_((X1, -2.6)), win_((X1, 3.2), 3.0), win_((3.0, Y1), 3.0)]
    zlo = shell(OUT, OPEN, key=GOLD)
    deck(X0 + 0.5, X1 - 0.5, Y0 - J + 0.5, Y1 - 0.5, Z2)
    storey((X0, Y0 - J, X1, Y1), Z2, H2, {0: "xwswx", 1: "xsxs", 2: "xwxwx", 3: "xsxx"}, SHUT["teal"], True)
    jetty_brackets(X0 + 0.6, X1 - 0.6, Y0, Z2 - 0.6, 5)
    A.box(A.R["Body_Frame"], M, (0.0, Y0 - J + 0.2, Z2 - 0.35), (X1 - X0 + 0.4, 0.8, 0.7), OAK)
    gy0 = Y0 - J - 0.5
    groof(0.0, (gy0 + Y1) / 2, Z3, X1 - X0, Y1 - gy0, 6.2, "y", 0.6, 0.3, PLASTERS[2])
    A.box(A.R["Body_Frame"], M, (0.0, gy0 + 0.3, Z3 - 0.35), (X1 - X0 + 0.6, 1.0, 0.7), OAK)
    for x in (X0 + 1.0, 0.0, X1 - 1.0):
        A.beam(M, (x, Y0 - J + 0.5, Z3 - 2.2), (x, gy0 + 0.2, Z3 - 0.6), 0.6, 0.6, OAK, (1, 0, 0))
    gf = M @ frame(0.0, gy0, Z3)
    A.gable_front(M, 0.0, gy0, Z3, X1 - X0, 6.2, 0)
    A.win(gf, 0.0, 2.2, 3.4, 2.6, None, False, 0.3)
    crystal(A.glow, gf, 0.0, -0.4, 4.6, 0.4, 1.0)
    hstack(X0 - 0.5, 2.0, X0 + 2.5, 5.0, FL + 9.0, Z3 + 4.2)
    # the three lanterns across the front on iron arms out of the jetty beam
    for x in (-7.4, -1.0, 6.8):
        A.box(A.props, M, (x, Y0 - J - 0.4, Z2 - 0.9), (0.3, 1.8, 0.3), IRON)
        leaf_lantern(M, x, Y0 - J - 0.7, Z2 - 0.9, 0.7)

    # -- inside: lamp shelves on two walls, a long bench with lamps half made, the counter, hanging lanterns everywhere
    RX0, RX1, RY0, RY1 = X0 + INS, X1 - INS, Y0 + INS, Y1 - INS
    fdoor(2.5, Y0)
    lamp_shelf(IW(RX0, -3.5, PI / 2), 0.0, 5.6, FL + 5.0, 5)
    lamp_shelf(IW(RX0, -3.5, PI / 2), 0.0, 5.6, FL + 7.6, 4)
    lamp_shelf(IW(-5.0, RY1, 0.0), 0.0, 4.0, FL + 6.0, 3)
    g = A.piece("Counter")
    workbench(-3.0, RY1 - 1.5, 7.0, 2.8, FL, 0.0, True, False, g)
    for k in range(3):
        crystal(A.glow, M, -5.0 + k * 2.0, RY1 - 1.5, FL + 4.3, 0.3, 0.7, MANA2)
        A.box(A.props, M, (-5.0 + k * 2.0, RY1 - 1.5, FL + 3.9), (1.0, 1.0, 0.15), IRON)
    stool(-3.0, RY1 - 4.0, FL)
    counter(5.4, -1.0, 5.0, 2.4, FL, 0.0, 4.0)
    hearth(IW(RX0, 3.6, PI / 2), 6.0, 8.6, FL, 2.0)
    armchair(-5.6, 1.6, -PI / 2, FL, GOLD)
    dtable(-4.6, -3.6, 4.0, 2.8, 0.0, FL, 3.2, True, True, WINE)
    for x in (-6.0, -3.2):
        chair(x, -5.6, PI, FL)
    for k, (x, y) in enumerate(((-5.0, -1.0), (-1.0, 1.6), (3.0, 2.4), (5.4, -4.2), (0.4, -5.0))):
        mana_lantern(M, x, y, MT - 0.6 - 0.4 * (k % 2), 0.65)
    npc(5.4, 1.0, FL)
    npc(-3.0, 3.4, FL)

    # -- outside
    steps_out(2.5, Y0, 6.4, 2.2, (1,))
    Ff = Face(OUT[0], OUT[1])
    runes(Ff.f @ frame(0, -1.2, 0), Ff.lx((2.5, Y0)), MT + 0.3, 3.0)
    flowerbox(Ff.f, Ff.lx((-3.4, Y0)), FL + 2.3, 3.6)
    wedge_wall(-1, X0, Y0, Y1, zlo, MT)
    remember(54, (X0, Y0, X1, Y1), Z3, zlo)


# =========================================================================================================================
# ROW D: BELLWRIGHT ROW (north side of Chapel Walk)
# =========================================================================================================================
def saddler():
    """#55 (full): a saddler's house. A broad arched cart door, a half-hipped roof, a balcony on brackets over the door,
    a hitching rail hung with harness. Saddles on trestles below, the saddler's family upstairs."""
    L = begin("R55_Saddler", 55, 5555)
    X0, X1, Y0, Y1 = L.XL, L.XR, L.YF, L.YB
    H2 = 9.2
    Z3 = Z2 + H2
    OUT = rect(X0, Y0, X1, Y1)
    OPEN = [door_((-4.0, Y0), 6.0, FL + 6.6, 1.6), win_((5.0, Y0), 3.8), win_((X0, -4.0)), win_((X0, 4.0)), win_((X1, -4.0)), win_((X1, 4.0))]
    zlo = shell(OUT, OPEN, key=WINE)
    HOLE = (X0 + 0.9, 2.8, 5.5, Y1 - 0.9)
    deck(X0 + 0.5, X1 - 0.5, Y0 + 0.5, Y1 - 0.5, Z2, holes=[HOLE])
    storey((X0, Y0, X1, Y1), Z2, H2, {0: "bwsxwb", 1: "xswsx", 2: "xwxwx", 3: "xswsx"}, SHUT["red"], True, closed=False,
           doors={0: [(0.0, 4.6)]})
    jerkin_roof(0.0, 0.0, Z3, X1 - X0, Y1 - Y0, 8.5, 0.55, 0.8, 0.6)
    hstack(5.4, Y1 - 2.4, 8.6, Y1 + 0.6, FL + 9.0, Z3 + 5.0)
    # balcony over the cart door
    b = A.R["Body_Frame"]
    A.box(b, M, (0.0, Y0 - 1.5, Z2 - 0.3), (10.4, 2.2, 0.6), OAK2)
    for x in (-4.6, -1.6, 1.6, 4.6):
        A.beam(M, (x, Y0 - 0.6, Z2 - 3.4), (x, Y0 - 2.2, Z2 - 0.6), 0.55, 0.55, OAK, (1, 0, 0), b)
    railing([(-5.0, Y0 - 0.4), (-5.0, Y0 - 2.4), (5.0, Y0 - 2.4), (5.0, Y0 - 0.4)], Z2, b)
    planter(-3.4, Y0 - 1.6, Z2, 2.4, 1.0, True, 0.0, 1.0)
    planter(3.4, Y0 - 1.6, Z2, 2.4, 1.0, True, 0.0, 1.0)
    banner("Saddler", M, 0.0, Y0 - 2.6, Z2 - 0.4, 3.0, 4.0, NAVY)

    # -- ground floor: saddles on trestles, harness on the wall, the cutting bench, the hearth, the stair along the back
    RX0, RX1, RY0, RY1 = X0 + INS, X1 - INS, Y0 + INS, Y1 - INS
    fdoor(-4.0, Y0, 6.0, 6.4)
    stair(-10.0, 7.8, 12.6, FL, Z2, 4.0, -PI / 2, 1)
    for y in (-1.0, 3.4):
        saddle_stand(-9.0, y, FL, 0.0, LEATHER[y > 0])
    saddle_stand(-5.6, 3.4, FL, 0.0, WINE)
    harness(IW(RX1, 0.0, -PI / 2), 0.0, FL + 9.2, 3)
    g = A.piece("Counter")
    workbench(4.6, -1.6, 7.0, 2.8, FL, 0.0, False, True, g)
    for k in range(3):
        lf = F_(2.6 + k * 1.6, -1.6, FL + 3.8) @ Matrix.Rotation(PI / 2, 4, "X")
        A.tube(A.props, lf, 0, 0.45, -1.0, 1.0, 0.45, 0.45, LEATHER[k], 10)
    stool(4.6, 0.8, FL)
    counter(6.4, -7.0, 5.0, 2.4, FL, PI, 4.0)
    hearth(IW(7.0, RY1, 0.0), 6.0, 9.0, FL)
    armchair(5.6, 5.0, PI, FL, WINE)
    armchair(8.8, 5.0, PI, FL, NAVY)
    rug(7.2, 4.6, 6.0, 4.0, GOLD, WINE)
    dtable(1.0, 2.0, 4.4, 3.0, 0.0, FL, 3.4, True, False, LINEN)
    chair(1.0, 0.0, PI, FL)
    chair(-1.6, 2.0, -PI / 2, FL)
    chandelier(1.0, 1.0, 8.6, 12.0, 2.2, 6)
    sconce(IW(8.0, RY0, PI), 0.0, FL + 7.6)
    npc(4.6, -4.0, FL)
    npc(-6.0, 1.2, FL)
    npc(7.2, 2.4, FL)

    # -- upper floor: the big bedroom to the west, the apprentices' beds to the east, a desk by the balcony door
    Z = Z2
    railing([(-10.4, 5.5), (2.6, 5.5)], Z)
    bed(-6.5, -1.0, 0.0, Z, True, WINE, True)
    chest(-6.5, -6.0, 0.0, Z, 3.4, NAVY)
    wardrobe(IW(X0 + 1.2, -7.0, PI / 2), 0.0, 4.0, 8.0, 1.8, Z)
    bed(5.0, 3.6, 0.0, Z, False, hexc(CITY_TEAL[2]))
    bed(9.0, 3.6, 0.0, Z, False, hexc(CITY_GREEN_ROOF[1]))
    chest(5.0, -1.4, 0.0, Z, 2.8)
    chest(9.0, -1.4, 0.0, Z, 2.8, hexc(CITY_TEAL[2]))
    dtable(6.4, -7.6, 4.4, 2.4, 0.0, Z, 3.4)
    chair(6.4, -5.4, 0.0, Z, True, WINE)
    rug(0.0, -3.0, 6.0, 5.0, NAVY, GOLD, Z)
    harness(IW(X1 - 1.2, -4.6, -PI / 2), 0.0, Z + 7.4, 2)
    mana_lantern(M, -5.0, 0.0, Z3 + 3.6, 0.9)
    mana_lantern(M, 6.0, 0.0, Z3 + 3.6, 0.8)
    npc(-2.0, -4.0, Z)
    npc(7.0, 0.6, Z)

    # -- outside: steps both ways along the facade, the hitching rail with harness, lanterns
    steps_out(-4.0, Y0, 7.6, 2.0, (-1, 1))
    Ff = Face(OUT[0], OUT[1])
    wall_mana(Ff.f, Ff.lx((8.6, Y0)), 7.0, 2.1)
    hf = M @ frame(6.4, Y0 - 1.9, 0)
    for x in (-2.8, 2.8):
        gz = G(6.4 + x, Y0 - 1.9)
        A.box(A.props, hf, (x, 0, (gz - 0.3 + 4.2) / 2), (0.6, 0.6, 4.5 - gz), OAK)
    A.box(A.props, hf, (0, 0, 4.0), (6.4, 0.45, 0.45), OAK2)
    harness(hf @ frame(0, 0.3, 0), 0.0, 3.9, 2)
    remember(55, (X0, Y0, X1, Y1), Z3, zlo)


def netmender():
    """#56: a net-mender's house. A steep gable to the lane, an open timber stair along the front to the upper door under a
    little hood, nets drying on its rail; below, the ground-floor door under the landing. Inside: nets, floats and oars."""
    L = begin("R56_Netmender", 56, 5656)
    X0, X1, Y1 = L.XL, L.XR, L.YB
    SY0 = -L.d / 2 + 2.0
    Y0 = SY0 + 3.6 + 0.9
    H2 = 6.5
    Z3 = Z2 + H2
    OUT = rect(X0, Y0, X1, Y1)
    cy = (Y0 + Y1) / 2
    cx = (X0 + X1) / 2
    OPEN = [door_((-5.0, Y0)), win_((2.0, Y0)), win_((6.0, Y0), 3.0), win_((X1, -1.5)), win_((-4.0, Y1)), win_((4.0, Y1))]
    zlo = shell(OUT, OPEN, key=hexc(CITY_TEAL[2]))
    deck(X0 + 0.5, X1 - 0.5, Y0 + 0.5, Y1 - 0.5, Z2)
    dl = -5.0 - cx
    storey((X0, Y0, X1, Y1), Z2, H2, {0: "bxwsxw", 1: "xsxs", 2: "xwxwx"}, SHUT["teal"], True, doors={0: [(dl, 4.6)]}, skip=(3,))
    A.use("Stone_Walls", "Body_Frame")
    Fw = Face((X0, Y1), (X0, Y0), Z2)
    A.box(A.body, Fw.f, (0, 0.675, H2 / 2), (Fw.L - 2.3, 0.95, H2), PLASTERS[1])
    rise, reach = 10.0, (X1 - X0) / 2 + 0.6
    groof(cx, cy, Z3, X1 - X0, Y1 - Y0, rise, "y", 0.6, 0.4, None)
    gf = M @ frame(cx, Y0, 0)
    gable_wall(gf, (X1 - X0) / 2, Z3, rise, reach, [(dl - 2.3, dl + 2.3, Z2 + 8.4)], PLASTERS[0])
    gable_wall(M @ frame(cx, Y1, 0, PI), (X1 - X0) / 2, Z3, rise, reach, (), PLASTERS[1])
    for s in (-1, 1):
        A.beam(gf, (s * 7.5 + (2.0 if s < 0 else 0), -0.3, Z3 + 0.4), (0.8, -0.3, Z3 + rise * 0.62), 0.7, 0.5, OAK2)
    A.box(A.body, gf, (0, -0.3, Z3 + 0.3), (X1 - X0 + 0.4, 0.6, 0.6), OAK)
    A.win(gf, 3.0, Z3 + 3.4, 2.8, 2.6, None, True, -0.2)
    hood = gf @ frame(dl, -0.6, 0)
    slope_roof(hood @ frame(0, -1.6, 0), 6.0, 1.9, Z2 + 9.4, 0.9, TERRA)
    for s in (-1, 1):
        A.beam(hood, (s * 2.7, 0.4, Z2 + 8.0), (s * 2.7, -1.5, Z2 + 9.3), 0.4, 0.4, OAK, (1, 0, 0), A.R["Body_Frame"])
    hstack(X1 - 2.4, 2.4, X1 + 0.5, 5.4, FL + 9.0, Z3 + 4.0)

    # the open stair along the front and the landing on posts over the ground-floor door
    b = A.R["Body_Frame"]
    sy = SY0 + 1.8
    lx0, lx1 = -9.8, -2.6
    gz = G(9.6, sy)
    open_stair(9.6, lx1, sy, gz, Z2, 3.6, b)
    A.box(b, M, ((lx0 + lx1) / 2, (SY0 + 0.05 + Y0 - 0.45) / 2, Z2 - 0.3), (lx1 - lx0, Y0 - 0.45 - SY0 - 0.05, 0.6), OAK2)
    for x in (lx0 + 0.3, lx1 - 0.3):
        A.box(b, M, (x, SY0 + 0.35, (G(x, SY0) - 0.4 + Z2 - 0.6) / 2), (0.6, 0.6, Z2 - 0.2 - G(x, SY0)), OAK)
        A.box(A.R["Stone_Steps"], M, (x, SY0 + 0.35, G(x, SY0) - 0.15), (1.2, 1.2, 0.7), LIMED[0], 0.08)
    for x in (2.0, 6.4):
        top = gz + (9.6 - x) / (9.6 - lx1) * (Z2 - gz)
        A.box(b, M, (x, SY0 + 0.35, (G(x, SY0) - 0.4 + top - 0.6) / 2), (0.5, 0.5, top - 0.2 - G(x, SY0)), OAK)
    rf = M @ frame(0, SY0 + 0.25, 0)
    for k in range(7):
        x0_ = lx1 + k * (9.4 - lx1) / 7
        x1_ = lx1 + (k + 1) * (9.4 - lx1) / 7
        z0_ = Z2 - (x0_ - lx1) / (9.6 - lx1) * (Z2 - gz)
        z1_ = Z2 - (x1_ - lx1) / (9.6 - lx1) * (Z2 - gz)
        A.box(b, rf, (x0_, 0, z0_ + 1.7), (0.35, 0.35, 3.4), OAK)
        A.beam(rf, (x0_, 0, z0_ + 3.3), (x1_, 0, z1_ + 3.3), 0.4, 0.4, OAK2, (0, -1, 0), b)
    railing([(lx1, SY0 + 0.25), (lx0, SY0 + 0.25), (lx0, Y0 - 0.5)], Z2, b)
    nets(rf, lx0 + 0.6, lx1 - 0.6, Z2 + 3.0, 2.6)
    nets(rf, 0.0, 6.0, gz + (9.6 - 3.0) / (9.6 - lx1) * (Z2 - gz) + 2.6, 2.2, hexc(CITY_TIMBER[2]))

    # -- inside: the net table, nets on the walls, a box bed, the hearth and a little kitchen
    RX0, RX1, RY0, RY1 = X0 + INS, X1 - INS, Y0 + INS, Y1 - INS
    fdoor(-5.0, Y0)
    hearth(IW(RX1, 4.6, -PI / 2), 6.0, 9.0, FL)
    armchair(6.0, 4.6, PI / 2, FL, hexc(CITY_TEAL[2]))
    g, f = dtable(1.0, 2.4, 6.0, 3.4, 0.0, FL, 3.4, True)
    for k in range(5):
        leaf(A.props, f @ Vector((-2.2 + k * 1.1, rng.uniform(-0.6, 0.6), 3.7)), 0.7, ROPE if k % 2 else hexc(CITY_TIMBER[2]), 0.35)
    for x in (-0.6, 2.6):
        stool(x, 0.0, FL)
    stool(1.0, 5.0, FL)
    nets(IW(RX0, 2.0, PI / 2), -4.0, 4.0, FL + 10.0, 4.0)
    bed(-8.6, 4.6, 0.0, FL, False, NAVY)
    for k in range(3):
        A.barrel(F_(4.4 - k * 2.6, RY1 - 1.4, FL), 0, 0, 1.1, 2.8, 0.0)
    for k in range(2):
        A.box(A.props, M, (RX1 - 0.6 - 0.5 * k, -3.0 + 0.6 * k, FL + 5.0), (0.3, 0.6, 10.0), LIGHTWOOD, 0.0, Matrix.Rotation(0.12, 3, "Y"))
    for k in range(6):
        A.props.blob(W(-3.0 + k * 1.4, RY1 - 0.5, FL + 9.6 - 0.4 * (k % 2)), 0.45, (GOLD, WINE, TRIM[0])[k % 3])
    A.box(A.props, M, (0.5, RY1 - 0.5, FL + 10.2), (8.0, 0.15, 0.15), ROPE)
    chandelier(1.0, 2.4, 8.6, 12.0, 2.0, 6)
    npc(1.0, -0.6, FL)
    npc(4.6, 4.6, FL)

    # -- outside
    steps_out(-5.0, Y0, 5.8, 1.2, (0,))
    A.barrel(F_(-10.6, SY0 + 1.6, G(-10.6, SY0 + 1.6) - 0.1), 0, 0, 1.0, 2.6, 0.0)
    remember(56, (X0, Y0, X1, Y1), Z3, zlo)


def mason():
    """#57: a master mason's house. A heavy-quoined stone ground floor, a carved crest on the timber storey, a hipped roof
    with a teal-capped turret at the front corner. Inside: stone blocks, the banker bench, the tool wall, a statue begun."""
    L = begin("R57_Mason", 57, 5757)
    X0, X1, Y0, Y1 = L.XL, L.XR, L.YF, L.YB
    H2 = 8.4
    Z3 = Z2 + H2
    OUT = rect(X0, Y0, X1, Y1)
    OPEN = [door_((-1.0, Y0)), win_((-6.5, Y0), 3.4), win_((5.5, Y0)), win_((X0, -2.0)), win_((X0, 3.5)), win_((6.0, Y1))]
    zlo = shell(OUT, OPEN, key=TRIM[0], qlong=3.4, qshort=2.2, qp=0.95)
    deck(X0 + 0.5, X1 - 0.5, Y0 + 0.5, Y1 - 0.5, Z2)
    storey((X0, Y0, X1, Y1), Z2, H2, {0: "xwsxswx", 1: "xbbx", 2: "xwxwx", 3: "xwsx"}, SHUT["brown"], True)
    hip_roof((X0 + X1) / 2, 0.0, Z3 - 0.3, X1 - X0 + 1.6, Y1 - Y0 + 1.6, 7.8, TERRA)
    sword_vane((X0 + X1) / 2 + 2.0, 0.0, Z3 - 0.3 + 7.8 + 0.5, 0.0, 0.8)
    # the corner turret: a corbel, a coursed drum with slits, a teal cone
    tx, ty, tr = X0 + 2.4, Y0 + 2.4, 2.5
    A.use("Stone_Walls")
    for k in range(3):
        A.tube(A.stonework, M, tx, ty, MT - 1.8 + k * 0.8, MT - 1.0 + k * 0.8, tr - 1.2 + k * 0.45, tr - 0.9 + k * 0.5, (LIMED[0], TRIM[0], LIMED[1])[k], 16)
    round_tower(tx, ty, tr, MT + 0.6, Z3 + 3.0, [(-PI * 0.75, Z2 + 2.0, Z2 + 5.0), (PI * 0.95, Z3 - 2.0, Z3 + 1.0)], 16)
    A.tube(A.stonework, M, tx, ty, Z3 + 3.0, Z3 + 3.6, tr + 0.5, tr + 0.5, TRIM[0], 16)
    turret_cone(tx, ty, Z3 + 3.6, tr + 0.4, 5.6)
    hstack(-4.6, Y1 - 2.4, -1.4, Y1 + 0.6, FL + 9.0, Z3 + 5.4)
    # the carved crest: a stone panel on corbels on the timber storey over the door
    cf = M @ frame(-1.0, Y0 - 0.7, Z2 + 0.6)
    A.box(A.R["Stone_Walls"], cf, (0, 0.1, 2.6), (4.6, 0.9, 4.8), TRIM[0], 0.1)
    A.box(A.R["Stone_Walls"], cf, (0, -0.1, 5.2), (5.2, 1.3, 0.5), TRIM[1], 0.06)
    for s in (-1, 1):
        A.box(A.R["Stone_Walls"], cf, (s * 1.8, 0.2, -0.1), (0.8, 1.0, 0.9), LIMED[0], 0.06)
    crossed_swords(cf @ frame(0, -0.35, 0), 0.0, 2.8, 1.0, NAVY)
    A.box(A.props, cf, (0, -0.4, 0.6), (3.4, 0.2, 0.5), GOLD)

    # -- inside: the mason's shop
    RX0, RX1, RY0, RY1 = X0 + INS, X1 - INS, Y0 + INS, Y1 - INS
    fdoor(-1.0, Y0)
    g = A.piece("Counter")
    workbench(5.0, 2.0, 7.0, 3.0, FL, 0.0, False, False, g)
    stone_block(4.0, 2.0, FL + 3.8, 2.4, 1.6, 1.6, 0.2)
    stone_block(6.6, 2.0, FL + 3.8, 1.4, 1.4, 1.0, -0.3, TRIM[0])
    for k, (x, y, s) in enumerate(((8.6, -6.0, 2.6), (6.0, -6.6, 2.0), (8.8, -3.4, 1.6), (3.4, -6.8, 1.4))):
        stone_block(x, y, FL, s * 1.3, s, s, 0.3 * k, LIME[k % 5])
    tool_wall(IW(RX1, 0.0, -PI / 2), -4.0, 4.0, FL + 4.6, FL + 9.0)
    sf = F_(-7.6, 4.6, FL)
    A.box(A.R["Body_Interior"], sf, (0, 0, 0.6), (3.0, 3.0, 1.2), LIMED[0], 0.08)
    A.box(A.R["Body_Interior"], sf, (0, 0, 2.8), (1.8, 1.4, 3.2), TRIM[0], 0.1)
    A.box(A.R["Body_Interior"], sf, (0, 0, 5.4), (1.2, 1.0, 2.0), TRIM[1], 0.1)
    A.props.blob(sf @ Vector((0, 0, 7.0)), 0.75, TRIM[0], 1.1)
    A.box(A.props, sf, (0.95, 0, 4.6), (0.3, 0.3, 2.6), TRIM[0], 0.0, Matrix.Rotation(-0.4, 3, "Y"))
    hearth(IW(-3.0, RY1, 0.0), 6.4, 9.0, FL)
    armchair(-1.4, 4.0, PI, FL, NAVY)
    armchair(-4.6, 4.0, PI, FL, WINE)
    dtable(-5.6, -3.6, 5.0, 3.0, 0.0, FL, 3.4, True, False, LINEN)
    for x in (-6.8, -4.4):
        chair(x, -5.6, PI, FL)
    chair(-5.6, -1.6, 0.0, FL)
    A.box(A.props, M, (-5.0, -3.6, FL + 3.45), (2.4, 1.8, 0.06), PAPER)
    chandelier(-1.0, 0.0, 8.6, 12.0, 2.2, 6)
    sconce(IW(RX0, -6.0, PI / 2), 0.0, FL + 7.6)
    npc(5.0, -0.2, FL)
    npc(-3.0, 1.6, FL)
    npc(6.0, -3.6, FL)

    # -- outside
    steps_out(-1.0, Y0, 6.4, 2.0, (-1, 1))
    Ff = Face(OUT[0], OUT[1])
    wall_mana(Ff.f, Ff.lx((3.0, Y0)), 7.0, 2.1)
    stone_block(8.6, Y0 - 1.9, G(8.6, Y0 - 1.9) - 0.2, 1.7, 1.2, 1.0, 0.2, LIME[3])
    remember(57, (X0, Y0, X1, Y1), Z3, zlo)


def guard():
    """#58: a retired guard's house, all stone. Crow-stepped gables front and back, a crossed-sword plaque over the door,
    flower boxes, a sword weather vane. Inside: the weapon wall, two armour stands, trophies over the hearth."""
    L = begin("R58_Guard", 58, 5858)
    X0, X1, Y0, Y1 = L.XL, L.XR, L.YF, L.YB
    H2 = 8.0
    Z3 = Z2 + H2
    OUT = rect(X0, Y0, X1, Y1)
    OPEN = [door_((0.0, Y0)), win_((-6.0, Y0)), win_((6.0, Y0)), win_((X0, -4.5)), win_((X1, -3.0)), win_((X1, 4.0)), win_((-6.3, Y1)), win_((6.3, Y1))]
    zlo = shell(OUT, OPEN, key=NAVY)
    deck(X0 + 0.5, X1 - 0.5, Y0 + 0.5, Y1 - 0.5, Z2)
    # the stone upper storey with closed (curtained) windows
    A.use("Stone_Walls", "Body_Frame")
    UP = [((-5.5, Y0), 0), ((5.5, Y0), 0), ((X1, 0.0), 1), ((-4.0, Y1), 2), ((4.0, Y1), 2), ((X0, 2.0), 3)]
    for i in range(4):
        F = Face(OUT[i], OUT[(i + 1) % 4])
        ws = [F.lx(p) for p, e in UP if e == i]
        hl = [(x - 1.75, x + 1.75, Z2 + 1.5, Z2 + 6.0) for x in ws]
        masonry(F.f, -F.L / 2, F.L / 2, MT + 0.6 + 0.09 * (i % 2), Z3 - 0.09 * (i % 2), hl, thick=THICK, big=3.0, courses=(1.5, 1.75, 2.0), colours=LIME, out_max=0.15)
        for x in ws:
            hdress(F.f, x, Z2 + 1.6, Z2 + 4.4, 3.2, 1.3, base=MT + 0.6)
            for s in (-1, 1):
                A.box(A.props, F.f, (x + s * 1.15, 0.02, Z2 + 3.4), (0.8, 0.08, 3.4), CLOTHS[(i + 1) % 5])
        A.box(A.body, F.f, (0, 0.85, (MT + 0.6 + Z3) / 2), (F.L - (2.0 if i % 2 else 0.2), 0.3, Z3 - MT - 0.6), PLASTER_IN)
    hquoins(OUT, MT + 0.6, Z3, 2.6, 1.6, 0.85)
    ring(A.stonework, OUT, -0.35, 0.9, Z3 - 0.5, Z3, TRIM)
    rise, reach = 10.0, (X1 - X0) / 2 + 0.7
    groof(0.0, 0.0, Z3, X1 - X0, Y1 - Y0 - 0.4, rise, "y", 0.7, 0.2, None)
    top = 0.0
    for e, yy in ((0.0, Y0), (PI, Y1)):
        cf = M @ frame(0.0, yy, 0, e)
        top = crow_gable(cf, X1 - X0 + 1.4, Z3, rise, reach, 5, 1.3, LIME)
        A.box(A.glow, cf, (0, -0.7, Z3 + 4.0), (1.2, 0.1, 2.2), GLOW)
        for s in (-1, 1):
            A.box(A.stonework, cf, (s * 0.85, -0.75, Z3 + 4.0), (0.5, 0.5, 2.8), TRIM[0], 0.06)
        A.box(A.stonework, cf, (0, -0.75, Z3 + 5.6), (2.2, 0.5, 0.5), TRIM[0], 0.06)
        A.box(A.stonework, cf, (0, -0.75, Z3 + 2.4), (2.2, 0.5, 0.5), TRIM[1], 0.06)
    sword_vane(0.0, Y0 + 0.0, top + 0.4, 0.0, 0.85)
    hstack(X0 - 0.4, 0.2, X0 + 2.6, 3.2, FL + 9.0, Z3 + 4.4)

    # -- inside: the old guard's hall
    RX0, RX1, RY0, RY1 = X0 + INS, X1 - INS, Y0 + INS, Y1 - INS
    fdoor(0.0, Y0, 5.0, 7.0)
    weapon_wall(IW(0.0, RY1, 0.0), -3.8, 3.8, FL + 4.4, FL + 9.6)
    armour_stand(-7.4, RY1 - 1.8, FL, PI)
    armour_stand(7.4, RY1 - 1.8, FL, PI, None, NAVY)
    hearth(IW(RX0, 1.7, PI / 2), 6.0, 9.4, FL)
    armchair(-5.6, 1.7, -PI / 2, FL, WINE)
    rug(-6.2, 1.7, 4.6, 6.0, NAVY, GOLD)
    dtable(3.6, 0.6, 5.0, 3.2, 0.0, FL, 3.4, True, False, NAVY)
    for x in (2.4, 4.8):
        chair(x, -1.4, PI, FL)
        chair(x, 2.6, 0.0, FL, True, WINE)
    A.box(A.props, M, (3.6, 0.6, FL + 3.45), (3.2, 2.2, 0.06), PAPER)
    chest(-6.6, -6.0, PI, FL, 3.4, NAVY, True)
    bench_seat(5.0, RY0 + 1.2, 4.0, FL, PI, back=True)
    chandelier(0.0, 0.0, 8.6, 12.0, 2.4, 8)
    npc(3.6, -3.0, FL)
    npc(-4.0, 4.4, FL)

    # -- outside: the crossed-sword plaque over the door, flower boxes under the windows, lanterns, steps
    Ff = Face(OUT[0], OUT[1])
    pf = Ff.f @ frame(Ff.lx((0.0, Y0)), -0.8, 0)
    A.box(A.R["Stone_Walls"], pf, (0, 0.15, Z2 + 3.2), (4.4, 0.7, 4.4), TRIM[0], 0.1)
    crossed_swords(pf @ frame(0, -0.25, 0), 0.0, Z2 + 3.2, 1.05, WINE)
    for x in (-6.0, 6.0):
        flowerbox(Ff.f, Ff.lx((x, Y0)), FL + 2.6, 3.6)
    for x in (-3.4, 3.4):
        wall_mana(Ff.f, Ff.lx((x, Y0)), 7.6, 2.1)
    steps_out(0.0, Y0, 6.4, 2.0, (-1, 1))
    remember(58, (X0, Y0, X1, Y1), Z3, zlo)


# =========================================================================================================================
# ROW E: CHAPEL ROW (south side of Chapel Walk)
# =========================================================================================================================
def herbseller():
    """#59: a herb-seller's house. Deep front eaves with bundles of herbs drying under them, two shed dormers, a green
    door, planters of glowing herbs. Inside: the herb counter, jars, drying racks under the ceiling, a bubbling cauldron."""
    L = begin("R59_Herbseller", 59, 5959)
    X0, X1, Y0, Y1 = L.XL, L.XR, L.YF, L.YB
    H2 = 6.2
    Z3 = Z2 + H2
    OUT = rect(X0, Y0, X1, Y1)
    OPEN = [door_((2.0, Y0)), win_((-6.0, Y0), 4.2), win_((7.4, Y0)), win_((X0, -3.0)), win_((X0, 3.0)), win_((-5.0, Y1)), win_((5.0, Y1))]
    zlo = shell(OUT, OPEN, key=hexc(CITY_GREEN_ROOF[1]))
    deck(X0 + 0.5, X1 - 0.5, Y0 + 0.5, Y1 - 0.5, Z2)
    storey((X0, Y0, X1, Y1), Z2, H2, {0: "xsbbsx", 1: "xx", 2: "xwxwx", 3: "xsx"}, hexc(CITY_GREEN_ROOF[2]), True)
    POST.append((59, ("Body_Frame", (8.2, Y0 + 0.05, Z2 + 2.0), (8.65, Y0 + 0.3, Z2 + 4.5), (0, 0.15, 0))))
    cx = (X0 + X1) / 2
    groof(cx, 0.0, Z3, X1 - X0, Y1 - Y0, 8.2, "x", 1.4, 0.4, PLASTERS[0])
    A.gable_front(M, X0, 0.0, Z3, Y1 - Y0, 8.2, 1, -PI / 2)
    for x in (-6.0, 6.0):
        shed_dormer(x, Y0 + 2.0, Z3 + 1.0, 6.0, 5.0, 4.2, 5.2)
    # herbs drying under the deep front eave, hung from rafter feet
    for x in (-10.4, -3.4, 3.6, 10.6):
        A.beam(M, (x, Y0 - 0.4, Z3 - 1.6), (x, Y0 - 1.3, Z3 - 0.5), 0.4, 0.4, OAK, (1, 0, 0), A.R["Body_Frame"])
    herbs_hanging(-10.6, 10.8, Y0 - 1.25, Z3 - 0.85, 16)
    hstack(X1 - 2.4, -5.5, X1 + 0.4, -2.5, FL + 9.0, Z3 + 4.6)

    # -- inside
    RX0, RX1, RY0, RY1 = X0 + INS, X1 - INS, Y0 + INS, Y1 - INS
    fdoor(2.0, Y0, 5.0, 7.0, GREEN_DOOR)
    counter(4.6, -4.0, 5.0, 2.4, FL, 0.0, 4.0)
    for k in range(4):
        leaf(A.props, W(2.8 + k * 1.2, -4.0, FL + 4.4), 0.45, rng.choice(GREENS), 0.8)
    jars(IW(RX1, 3.5, -PI / 2), 0.0, 6.0, FL + 5.0, 1.1, None, 3)
    jars(IW(RX1, 3.5, -PI / 2), 0.0, 6.0, FL + 7.4, 1.1, None, 2)
    hearth(IW(RX1, -4.0, -PI / 2), 5.6, 8.6, FL)
    cauldron(-2.0, 4.0, FL)
    A.box(A.R["Stone_Chimney"], M, (-2.0, 4.0, FL + 0.2), (3.6, 3.6, 0.4), LIMED[0], 0.06)
    A.box(A.props, M, (-2.0, 4.0, MT - 1.2), (0.25, 0.25, 2.4), IRON)
    for y in (-1.0, 2.6):
        herbs_hanging(-9.0, 0.0, y, MT - 0.5, 8)
    for x in (-7.0, 6.0):
        planter(x, RY1 - 1.0, FL, 4.0, 1.6, True, 0.0, 1.6)
    dtable(-6.0, -1.6, 4.6, 3.0, 0.0, FL, 3.4, True, False, LINEN)
    for x in (-7.2, -4.8):
        chair(x, -3.6, PI, FL)
    chair(-6.0, 0.6, 0.0, FL)
    bench_seat(-9.6, 5.0, 4.0, FL, PI / 2, back=True)
    sconce(IW(RX1, -4.0, -PI / 2), 0.0, FL + 7.6)
    mana_lantern(M, 3.0, 1.0, MT - 0.4, 0.7)
    npc(4.6, -1.8, FL)
    npc(-2.0, 1.2, FL)

    # -- outside
    steps_out(2.0, Y0, 6.4, 1.8, (-1,))
    Ff = Face(OUT[0], OUT[1])
    for x in (-6.0, 7.4):
        flowerbox(Ff.f, Ff.lx((x, Y0)), FL + 2.3, 3.6 if x > 0 else 4.0)
    planter(-10.0, Y0 - 1.5, G(-10.0, Y0 - 1.5) - 0.2, 2.6, 1.2)
    remember(59, (X0, Y0, X1, Y1), Z3, zlo)


def baker():
    """#60: a baker's cottage. A stone shop bay with a lean-to roof under a timber cross gable, a domed bread oven bulging
    from the east wall with its own stack, flour sacks. Inside: the kneading table, bread racks and the oven mouth."""
    L = begin("R60_Baker", 60, 6060)
    X0, Y0, Y1 = L.XL, L.YF, L.YB
    X1 = L.w / 2 - 2.0 - 1.7
    Ym = Y0 + 1.6
    bx0, bx1 = -6.5, -0.5
    bcx = (bx0 + bx1) / 2
    H2 = 6.0
    Z3 = Z2 + H2
    OUT = [(X0, Ym), (bx0, Ym), (bx0, Y0), (bx1, Y0), (bx1, Ym), (X1, Ym), (X1, Y1), (X0, Y1)]
    OPEN = [door_((3.5, Ym)), win_((bcx, Y0), 4.4, FL + 2.4), win_((X1, -2.4)), win_((-5.0, Y1)), win_((4.0, Y1))]
    zlo = shell(OUT, OPEN, key=GOLD, floor_rects=[(X0, Ym, X1, Y1), (bx0, Y0, bx1, Ym + 2 * INS)])
    deck(X0 + 0.5, X1 - 0.5, Ym + 0.5, Y1 - 0.5, Z2)
    slope_roof(M @ frame(bcx, Y0 - 0.6, 0), bx1 - bx0 + 1.4, Ym - Y0 + 0.4, MT + 1.1, 1.5, TERRA)
    storey((X0, Ym, X1, Y1), Z2, H2, {0: "xswsx", 1: "xsx", 2: "xwxwx", 3: "xx"}, SHUT["red"], True)
    cy = (Ym + Y1) / 2
    groof((X0 + X1) / 2, cy, Z3, X1 - X0, Y1 - Ym, 6.4, "x", 0.7, 0.4, PLASTERS[0])
    A.gable_front(M, X1, cy, Z3, Y1 - Ym, 6.4, 0, PI / 2)
    groof(bcx, (Ym + cy) / 2 - 0.2, Z3, 9.0, cy - Ym + 0.4, 5.6, "y", 0.5, 0.4, PLASTERS[2])
    A.gable_front(M, bcx, Ym - 0.6, Z3, 9.0, 5.6, 1)
    # the bread oven bulging from the east wall, its stack
    so = A.R["Stone_Chimney"]
    oy0, oy1 = 1.6, 7.2
    A.box(so, M, (X1 + 0.6, (oy0 + oy1) / 2, (zlo + FL + 2.6) / 2), (2.0, oy1 - oy0, FL + 2.6 - zlo), LIMED[0], 0.1)
    prof = [(X1 - 0.4, FL + 2.6)] + [(X1 - 0.4 + 2.0 * math.cos(PI / 2 * j / 6), FL + 2.6 + 2.2 * math.sin(PI / 2 * j / 6)) for j in range(6)] + [(X1 - 0.4, FL + 4.8)]
    extrude(so, M, prof, "y", oy0 + 0.1, oy1 - 0.1, LIME[2])
    for j in range(5):
        y = oy0 + 0.6 + j * (oy1 - oy0 - 1.2) / 4
        A.beam(M, (X1 + 1.62, y, FL + 2.7), (X1 + 0.2, y, FL + 4.85), 0.3, 0.3, LIMED[1], (1, 0, 1), so)
    hstack(X1 - 0.9, oy1 - 2.6, X1 + 1.3, oy1 - 0.2, FL + 4.0, Z3 + 3.4, 1)
    for k in range(3):
        sack(M, X1 + 1.1, oy0 - 1.2 - k * 1.3, G(X1 + 1.1, oy0 - 1.2) - 0.1, 0.8, LINEN if k % 2 else ROPE)

    # -- inside: the shop counter in the bay, the kneading table, racks of loaves, the oven mouth, sacks of flour
    RX0, RX1, RY0, RY1 = X0 + INS, X1 - INS, Ym + INS, Y1 - INS
    fdoor(3.5, Ym)
    counter(bcx, Y0 + INS + 2.2, 4.4, 2.2, FL, PI, 3.8)
    lf = F_(bcx, Y0 + INS + 2.2, FL + 3.8)
    loaves(lf, 0.0, 0.0, 0.0, 6, 1.6)
    of = IW(RX1, (oy0 + oy1) / 2, -PI / 2)
    A.box(A.R["Stone_Chimney"], of, (0, -0.35, FL + 3.4), (5.0, 0.7, 5.6), LIME[1], 0.08)
    A.box(A.props, of, (0, -0.75, FL + 3.0), (2.6, 0.1, 2.0), COAL)
    A.box(A.glow, of, (0, -0.72, FL + 2.4), (2.0, 0.12, 0.6), FIRE)
    A.box(A.R["Stone_Chimney"], of, (0, -1.0, FL + 1.6), (4.0, 1.4, 0.5), TRIM[0], 0.06)
    A.box(A.props, of, (1.6, -1.4, FL + 4.0), (0.25, 0.25, 6.0), LIGHTWOOD, 0.0, Matrix.Rotation(0.2, 3, "Y"))
    g, f = dtable(1.0, 2.6, 6.0, 3.4, 0.0, FL, 3.4, True)
    A.box(A.props, f, (-1.0, 0, 3.45), (2.8, 2.2, 0.08), LINEN)
    loaves(f, 1.8, 0.0, 3.4, 4, 0.8)
    for x in (-1.0, 3.0):
        stool(x, 0.4, FL)
    for x in (-7.0, -3.6):
        f2 = IW(x, RY1, 0.0)
        for z in (FL + 2.0, FL + 4.2, FL + 6.4):
            A.box(A.R["Body_Interior"], f2, (0, -0.8, z), (3.0, 1.5, 0.25), OAK2)
            loaves(f2, 0.0, -0.8, z - 0.05, 4, 1.1)
        for s in (-1, 1):
            A.box(A.R["Body_Interior"], f2, (s * 1.55, -0.8, FL + 3.8), (0.3, 1.5, 7.6), OAK)
    for k in range(4):
        sack(M, RX0 + 1.2, -2.6 + k * 1.5, FL, 0.85, LINEN if k % 2 else ROPE)
    A.barrel(F_(RX0 + 1.3, 4.4, FL), 0, 0, 1.2, 3.0, 0.0)
    bench_seat(6.0, Ym + INS + 1.0, 4.0, FL, PI, back=True)
    chandelier(1.0, 1.4, 8.6, 12.0, 2.0, 6)
    npc(bcx, Ym + INS + 1.6, FL)
    npc(1.0, 5.4, FL)
    npc(6.0, 0.4, FL)

    # -- outside
    steps_out(3.5, Ym, 6.2, 1.4, (0,))
    Fb = Face((bx0, Y0), (bx1, Y0))
    flowerbox(Fb.f, Fb.lx((bcx, Y0)), FL + 1.6, 4.4)
    Fm = Face((bx1, Ym), (X1, Ym))
    wall_mana(Fm.f, Fm.lx((7.4, Ym)), 7.0, 2.0)
    remember(60, (X0, Ym, X1, Y1), Z3, zlo)


def runecarver():
    """#61 (full): a rune-carver's house. A gable to the lane with a glowing rune wheel, a band of carved runes round the
    door that glows faintly, an open stone stair up the west side to the upper door. Inside: rune stones, the carving bench,
    glowing tablets; upstairs the carver's room and study."""
    L = begin("R61_Runecarver", 61, 6161)
    Y0, Y1, X1 = L.YF, L.YB, L.XR
    SX0 = -L.w / 2 + 2.0
    X0 = SX0 + 3.5 + 0.9
    H2 = 9.2
    Z3 = Z2 + H2
    OUT = rect(X0, Y0, X1, Y1)
    OPEN = [door_((2.0, Y0)), win_((-4.0, Y0)), win_((8.5, Y0)), win_((-3.5, Y1)), win_((7.0, Y1))]
    zlo = shell(OUT, OPEN, key=MANA)
    deck(X0 + 0.5, X1 - 0.5, Y0 + 0.5, Y1 - 0.5, Z2)
    dyw = 6.0
    storey((X0, Y0, X1, Y1), Z2, H2, {0: "bwsxswb", 1: "xx", 2: "xwxsx", 3: "xsxs"}, SHUT["blue"], True, closed=False,
           doors={3: [(-dyw, 4.6)]})
    cx = (X0 + X1) / 2
    groof(cx, 0.0, Z3, X1 - X0, Y1 - Y0, 9.0, "y", 0.7, 0.3, None)
    gable_wall(M @ frame(cx, Y0 + 0.12, 0), (X1 - X0) / 2, Z3, 9.0, (X1 - X0) / 2 + 0.7, (), PLASTERS[0])
    gable_wall(M @ frame(cx, Y1 - 0.12, 0, PI), (X1 - X0) / 2, Z3, 9.0, (X1 - X0) / 2 + 0.7, (), PLASTERS[0])
    A.gable_front(M, cx, Y0 - 0.25, Z3, X1 - X0, 9.0, 0)
    gf = M @ frame(cx, Y0, Z3)
    extrude(A.body, gf, circle(0, 3.4, 2.1, 18), "y", -0.93, -0.55, OAK)
    extrude(A.glow, gf, circle(0, 3.4, 1.7, 18), "y", -1.02, -0.6, MANA)
    for k in range(6):
        a = PI / 3 * k
        A.box(A.props, gf, (math.cos(a) * 0.9, -1.1, 3.4 + math.sin(a) * 0.9), (0.18, 0.12, 1.7), OAK, 0.0, Matrix.Rotation(-a, 3, "Y"))
    A.gable_front(M, cx, Y1 + 0.25, Z3, X1 - X0, 9.0, 1, PI)
    # the open stone stair up the west side, a stone landing, a parapet
    sx = (SX0 + X0 - 0.95) / 2
    sw = X0 - 0.95 - SX0
    gz = G(sx, Y0 - 0.3)
    stone_flight(sx, Y0 - 0.3, 12.0, gz, Z2, sw, 0.0)
    ly0 = Y0 - 0.3 + 12.0
    st = A.R["Stone_Steps"]
    A.box(st, M, (sx, (ly0 + Y1 + 0.4) / 2, (zlo + Z2) / 2), (sw, Y1 + 0.4 - ly0, Z2 - zlo), LIMED[0], 0.08)
    A.box(st, M, (sx, (ly0 + Y1 + 0.4) / 2, Z2 - 0.15), (sw + 0.3, Y1 + 0.6 - ly0, 0.3), TRIM[0])
    for y0_, y1_, za, zb in ((ly0, Y1 + 0.4, Z2, Z2), ):
        A.box(st, M, (SX0 + 0.35, (y0_ + y1_) / 2, Z2 + 1.4), (0.7, y1_ - y0_, 2.8), LIME[1], 0.06)
        A.box(st, M, (sx, Y1 + 0.05, Z2 + 1.4), (sw, 0.7, 2.8), LIME[2], 0.06)
    mana_lantern(M, sx, ly0 + 2.0, Z2 + 9.6, 0.6)
    A.box(A.props, M, (sx + 0.6, ly0 + 2.0, Z2 + 9.75), (1.8, 0.25, 0.25), IRON)

    # -- ground floor: the carving shop
    RX0, RX1, RY0, RY1 = X0 + INS, X1 - INS, Y0 + INS, Y1 - INS
    fdoor(2.0, Y0)
    g = A.piece("Counter")
    workbench(-2.0, RY1 - 1.6, 7.0, 3.0, FL, 0.0, False, True, g)
    for k in range(3):
        rs = F_(-4.0 + k * 2.0, RY1 - 1.6, FL + 3.8, 0.2 * k)
        A.box(A.props, rs, (0, 0, 0.5), (1.4, 0.9, 1.0), LIME[k], 0.08)
        A.box(A.glow, rs, (0, -0.47, 0.55), (0.9, 0.06, 0.12), MANA)
        A.box(A.glow, rs, (0.2, -0.47, 0.55), (0.12, 0.06, 0.7), MANA)
    for k, (x, y) in enumerate(((10.4, 6.0), (11.0, 2.6), (8.0, 6.6))):
        stone_block(x, y, FL, 1.4, 1.2, 4.2 - 0.8 * k, 0.15 * k, LIME[k + 1])
        A.box(A.glow, F_(x, y, FL, 0.15 * k), (0, -0.62, 2.0 - 0.4 * k), (0.14, 0.06, 2.0), MANA)
    bookcase(IW(RX1, -2.5, -PI / 2), 0.0, 6.0, FL, 9.6, 1.3, 6, True)
    counter(6.4, -3.6, 5.0, 2.4, FL, 0.0, 4.0)
    for k in range(3):
        A.box(A.props, M, (4.8 + k * 1.6, -3.6, FL + 4.3), (1.1, 1.4, 0.5), LIME[k])
        A.box(A.glow, M, (4.8 + k * 1.6, -4.32, FL + 4.3), (0.6, 0.06, 0.1), MANA)
    hearth(IW(RX0, 1.0, PI / 2), 6.0, 9.0, FL)
    hstack(X0 - 0.4, -0.5, X0 + 2.4, 2.5, FL + 9.0, Z3 + 2.6)
    armchair(-3.8, 1.0, -PI / 2, FL, hexc(CITY_TEAL[2]))
    dtable(-1.8, -4.4, 4.6, 3.0, 0.0, FL, 3.4, True, False, NAVY)
    for x in (-3.0, -0.6):
        chair(x, -6.4, PI, FL)
    chandelier(2.0, 0.0, 8.6, 12.0, 2.2, 6)
    npc(6.4, -1.4, FL)
    npc(-2.0, 3.6, FL)
    npc(9.4, 4.0, FL)

    # -- upper floor (up the stone stair): the carver's bedroom and study, a glowing rune circle in the floor
    Z = Z2
    bed(8.0, Y1 - 1.6 - 3.9, 0.0, Z, True, hexc(CITY_TEAL[2]), True)
    chest(8.0, -1.0, 0.0, Z, 3.4, NAVY, True)
    wardrobe(IW(X1 - 1.2, -5.0, -PI / 2), 0.0, 4.0, 8.0, 1.8, Z)
    dtable(-1.0, 4.6, 5.0, 2.8, 0.0, Z, 3.4)
    chair(-1.0, 2.4, 0.0, Z, True, NAVY)
    for k in range(4):
        A.box(A.glow if k == 1 else A.props, M, (-2.6 + k * 1.0, 4.8, Z + 3.5 + 0.1 * k), (0.8, 1.1, 0.2 + 0.1 * k), (MANA, NAVY, WINE, GOLD)[k])
    bookcase(IW(-5.0, Y1 - 1.15, 0.0), 0.0, 3.6, Z, 7.6, 1.2, 5, True)
    annulus(A.glow, 1.6, -4.0, 2.6, 2.9, Z + 0.02, Z + 0.08, MANA, 24)
    for k in range(6):
        a = PI / 3 * k
        A.box(A.glow, M, (1.6 + math.cos(a) * 2.1, -4.0 + math.sin(a) * 2.1, Z + 0.05), (0.5, 0.14, 0.06), MANA, 0.0, Matrix.Rotation(a, 3, "Z"))
    armchair(6.6, -6.0, PI * 0.75, Z, WINE)
    mana_lantern(M, 1.6, -4.0, Z3 + 3.0, 0.8)
    mana_lantern(M, 6.0, 3.0, Z3 + 3.0, 0.7)
    npc(1.6, -1.0, Z)
    npc(5.0, 1.0, Z)

    # -- outside: the rune band round the door, steps, lanterns
    Ff = Face(OUT[0], OUT[1])
    rune_band(Ff.f, Ff.lx((2.0, Y0)), FL + 0.02, FL + 7.2, 5.0, 1.6)
    steps_out(2.0, Y0, 6.4, 1.8, (1,))
    flowerbox(Ff.f, Ff.lx((8.5, Y0)), FL + 2.3, 3.6)
    remember(61, (X0, Y0, X1, Y1), Z3, zlo)


def swordpolisher():
    """#62: a sword-polisher's house. The upper floor jetties over the lane, a gable to the lane; a whetstone wheel under a
    lean-to at the front, a crossed-swords sign. Inside: the sword rack, the polishing bench, the counter."""
    L = begin("R62_Swordpolisher", 62, 6262)
    X0, X1, Y0, Y1 = L.XL, L.XR, L.YF, L.YB
    J = 1.0
    H2 = 5.6
    Z3 = Z2 + H2
    OUT = rect(X0, Y0, X1, Y1)
    OPEN = [door_((-3.5, Y0)), win_((3.6, Y0)), win_((X1, -3.2)), win_((-3.0, Y1)), win_((4.0, Y1))]
    zlo = shell(OUT, OPEN, key=BLADE)
    deck(X0 + 0.5, X1 - 0.5, Y0 - J + 0.5, Y1 - 0.5, Z2)
    storey((X0, Y0 - J, X1, Y1), Z2, H2, {0: "xbwwbx", 1: "xsx", 2: "xwxwx", 3: "xx"}, SHUT["blue"], False)
    jetty_brackets(X0 + 0.6, X1 - 0.6, Y0, Z2 - 0.6, 5)
    A.box(A.R["Body_Frame"], M, (0.0, Y0 - J + 0.2, Z2 - 0.35), (X1 - X0 + 0.4, 0.8, 0.7), OAK)
    cx = (X0 + X1) / 2
    groof(cx, (Y0 - J + Y1) / 2, Z3, X1 - X0, Y1 - Y0 + J, 5.6, "y", 0.6, 0.3, PLASTERS[1])
    A.gable_front(M, cx, Y0 - J - 0.08, Z3, X1 - X0, 5.6, 1)
    hstack(X1 - 2.4, 2.1, X1 + 0.4, 5.1, FL + 9.0, Z3 + 3.3)
    sword_sign(M, -8.6, Y0, FL + 10.6)
    # the lean-to over the whetstone at the front
    b = A.R["Body_Frame"]
    ly = -L.d / 2 + 0.6
    for x in (1.0, 8.6):
        gz = G(x, ly)
        A.box(b, M, (x, ly, (gz - 0.4 + FL + 7.0) / 2), (0.6, 0.6, FL + 7.4 - gz), OAK)
    A.box(b, M, (4.8, ly, FL + 7.1), (8.4, 0.7, 0.6), OAK)
    slope_roof(M @ frame(4.8, ly - 0.2, 0), 8.6, Y0 - ly - 0.5, FL + 7.6, 1.6, TERRA)
    grindstone(3.6, ly + 1.5, G(3.6, ly + 1.5) - 0.1, PI / 2, A.piece("Counter"))
    trough(7.0, ly + 1.4, 2.6, 1.4, G(7.0, ly + 1.4) - 0.1, 0.0, A.R["Body_Frame"], 2.2)
    for k in range(3):
        sword(M @ frame(1.8 + k * 0.6, Y0 - 0.95, 0) @ Matrix.Rotation(0.15, 4, "Y"), 0, 0, FL + 6.2, 3.4, (NAVY, WINE, LEATHER[0])[k])

    # -- inside
    RX0, RX1, RY0, RY1 = X0 + INS, X1 - INS, Y0 + INS, Y1 - INS
    fdoor(-3.5, Y0)
    weapon_wall(IW(RX0, 0.0, PI / 2), -5.0, 5.0, FL + 4.0, FL + 9.6, "ssxs")
    g = A.piece("Counter")
    workbench(2.0, RY1 - 1.5, 7.0, 2.8, FL, 0.0, True, False, g)
    for k in range(3):
        sf = F_(0.0 + k * 1.8, RY1 - 1.6, FL + 3.85) @ Matrix.Rotation(PI / 2, 4, "X") @ Matrix.Rotation(PI / 2, 4, "Y")
        A.box(A.props, sf, (0, 0, 0.0), (0.1, 0.45, 3.6), BLADE)
        A.box(A.props, sf, (0, 0, 2.0), (0.4, 1.1, 0.25), GOLD)
    stool(2.0, RY1 - 4.0, FL)
    counter(4.6, -3.2, 5.0, 2.4, FL, 0.0, 4.0)
    for k in range(2):
        sword(F_(3.2 + k * 2.4, -3.2, FL + 4.3) @ Matrix.Rotation(PI / 2, 4, "X"), 0, 0, 0, 3.0, (GOLD, NAVY)[k])
    hearth(IW(RX1, 3.6, -PI / 2), 5.6, 8.6, FL)
    armchair(5.4, 3.0, PI / 2, FL, NAVY)
    dtable(-3.0, 1.0, 4.4, 3.0, 0.0, FL, 3.4, True, False, WINE)
    chair(-3.0, -1.0, PI, FL)
    chair(-0.4, 1.0, -PI / 2, FL)
    mana_lantern(M, 0.0, 0.0, MT - 0.4, 0.75)
    npc(4.6, -1.2, FL)
    npc(-3.0, 3.8, FL)

    # -- outside
    steps_out(-3.5, Y0, 6.4, 1.8, (-1,))
    remember(62, (X0, Y0, X1, Y1), Z3, zlo)


# =========================================================================================================================
HOUSES = ((51, glasscutter), (52, bookbinder), (53, locksmith), (54, lampmaker), (55, saddler), (56, netmender), (57, mason),
          (58, guard), (59, herbseller), (60, baker), (61, runecarver), (62, swordpolisher))
ONLY = next(([int(v) for v in a[5:].split(",")] for a in sys.argv if a.startswith("only=")), [k for k, _ in HOUSES])
for pid, fn in HOUSES:
    if pid in ONLY:
        fn()
FIT_OK = True
for pid in sorted(INFO):
    activate(pid)
    FIT_OK = report_rows() and FIT_OK
for a, b in ((56, 57), (59, 60), (61, 62)):
    if a in INFO and b in INFO:
        party_infill(a, b)
PAIRS = [(a, b) for a, b in ((56, 57), (59, 60), (61, 62)) if a in INFO and b in INFO]
if "nodefight" not in sys.argv:
    paired = {p for ab in PAIRS for p in ab}
    jobs = [((pid,), f"R{pid}") for pid in sorted(INFO) if pid not in paired] + [(ab, f"R{ab[0]}+R{ab[1]}") for ab in PAIRS]
    for pids, label in jobs:
        _t0 = time.time()
        gs = [g for pid in pids for g in house_groups(pid)]
        best, calm = 10 ** 9, 0
        for _round in range(8):
            left = defight_fast(gs, label, 300)
            if left == 0:
                break
            calm = calm + 1 if left >= best else 0
            best = min(best, left)
            if calm >= 6:
                break
        if left:
            defight_fast(gs, label, 12, sweep=True)
        zfix(gs, label)
        print("defight", label, round(time.time() - _t0, 1))
for pid, args in POST:
    if pid in INFO:
        activate(pid)
        nudge(*args)
print("ROWS2 FIT", "PASS" if FIT_OK else "FAIL")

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
print(f"ROWS2 {_count} meshes, {_total} triangles, per house {_per}")
