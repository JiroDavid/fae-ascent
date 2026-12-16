"""Density pass job 5, east of the plaza and the guild, in TRUE WORLD COORDINATES: one FBX (out/rows5.fbx), insert at the
world origin.
Row K, Lamplighters Row (north side of Main Street, doors face south; shops below, homes above):
  #85 Mercenary's Lodging   R85_Mercenary_*    side gable, a stone outside stair up the free gable end to the lodgings door,
                                               a shop window with a sword stall, a sword rack by the door, a crossed-sword banner
  #86 Midwife's House       R86_Midwife_*      jettied timber storey, gable to the lane, a lantern kept lit over the door,
                                               herb pots, a remedy shop window under a green awning
  #87 Archivist's House     R87_Archivist_*    three storeys: stone, stone with a tall arched window over a balcony, a timbered
                                               attic under a half-hipped roof; scroll shop and scroll racks inside (full)
  #88 Healer's House        R88_Healer_*       steep gable to the lane, a white door, a green crystal sign, a jar window
Row L, Chantry Row (Chantry Lane by the Cathedral, doors face west):
  #89 Jeweller's House      R89_Jeweller_*     all stone, hipped roof, a corbelled corner turret with a teal cone, a barred bay
  #90 Fiddler's House       R90_Fiddler_*      crow-stepped stone gable to the lane, a tiny balcony, music notes on the shutters
  #91 Watchman's House      R91_Watchman_*     side gable with two gabled dormers, a lantern hook and a watch rattle (full)
  #92 Stonecutter's House   R92_Stonecutter_*  rough-cut stone front, a two-storey stone bay under a cross gable, a chisel sign
Row M, Guild Close Row (Guild Close, guild trades, doors face west):
  #93 Wool-merchant's House R93_WoolMerchant_* gable to the lane with a loft door and a hoist with a wool bale, a timber outside
                                               stair up the free side (full)
  #94 Mana-lamp Keeper      R94_LampKeeper_*   deep jettied storey with lamp globes under it, gable to the lane, a globe rack
  #95 Pie-seller's House    R95_PieSeller_*    half-hipped roof, a long balcony, a serving hatch with a pie board, a steam vent
  #96 Basket-weaver's House R96_BasketWeaver_* steep gable to the lane on a low knee storey, baskets stacked to the eaves
Colours come only from city_palette.py. Local frame of each: origin at the plot centre on the plot floor (density_plots.json),
front door towards local -Y; ground floor FL = 1.5 over the plot floor. Party walls: each house builds half of a stone link
wall out to the shared plot line (rows3 approach), so the terrace closes with no gap to fall into. No lane paving here (dground).
Mesh groups (each rolls over to a new mesh before 15000 triangles):
  <B>_Stone_*  <B>_Body_*              collide    walls, plinths, floors, steps, linings, stairs, frames
  <B>_Roof*, <B>_Props*, <B>_Glow*     no collide
  <B>_Seat_<n>  <B>_Bed_<n>  <B>_Counter_<n>  <B>_NPC_<n> (0.5 stud markers, no collide)"""
import sys

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\craft_lib.py").read(), globals())
exec(open(ART + r"\craft_props.py").read(), globals())
exec(open(ART + r"\craft_build.py").read(), globals())
exec(open(ART + r"\housesa_lib.py").read(), globals())
exec(open(ART + r"\rows3_lib.py").read(), globals())
exec(open(ART + r"\rows5_lib.py").read(), globals())


def front_frame(OUT):
    return Face(OUT[0], OUT[1])


def party(sign, X0, X1, Y0, Y1, Z2, dy=0.0):
    """The half link wall to the shared plot line, and its allowance in the fit check."""
    link(sign, X0 if sign < 0 else X1, Y0 + 0.8 + dy, Y1 - 0.8, Z2)
    if sign < 0:
        A.allow.append((-A.hw - 0.2, X0, Y0 + 0.1, Y1 - 0.1, -50, Z2 + 0.7))
    else:
        A.allow.append((X1, A.hw + 0.2, Y0 + 0.1, Y1 - 0.1, -50, Z2 + 0.7))


def ceiling(X0, Y0, X1, Y1, Z2, holes=(), jspan=None):
    deck(X0 + 0.8, X1 - 0.8, Y0 + 0.8, Y1 - 0.8, Z2, holes=holes, jspan=jspan)


def reach(Y0, extra=0.8, cap=2.6):
    return min(cap, Y0 - A.lim[2] - extra)


def gable_dormer(x, y, z, w=5.4, depth=5.6, h=4.4, rise=2.8, col=None):
    """A gabled dormer on a front roof slope: plaster cheeks, a window, its own little tiled gable (front at y)."""
    A.box(A.body, M, (x, y + depth / 2, z + h / 2 - 0.6), (w, depth, h + 1.2), col or PLASTERS[2])
    for s in (-1, 1):
        A.box(A.R["Body_Frame"], M, (x + s * (w / 2 - 0.2), y - 0.25, z + h / 2 - 0.4), (0.6, 0.6, h + 0.6), OAK)
    A.box(A.R["Body_Frame"], M, (x, y - 0.25, z + h - 0.05), (w, 0.6, 0.5), OAK)
    A.box(A.R["Body_Frame"], M, (x, y - 0.25, z - 0.4), (w + 0.4, 0.7, 0.5), OAK2)
    A.win(M @ frame(x, y, z), 0, h * 0.48, w - 2.4, h - 1.8, None, False, -0.1)
    groof(x, y + depth / 2 + 0.2, z + h + 0.2, w, depth + 0.4, rise, "y", 0.5, 0.6)
    gable_wall(M @ frame(x, y, 0, 0.0), w / 2, z + h + 0.2, rise, w / 2 + 0.5, col or PLASTERS[2], 0.5, timbers=False)


def door_white(x, y_in, w, h=7.4):
    """Two white-painted plank leaves standing open inside the door (the healer's white door)."""
    for s in (-1, 1):
        cx = x + s * (w / 2 + 0.25)
        A.box(A.R["Body_Interior"], M, (cx, y_in + w / 4, FL + h / 2), (0.4, w / 2 - 0.1, h), LINEN)
        for z in (FL + 1.6, FL + h - 1.4):
            A.box(A.props, M, (cx - s * 0.27, y_in + w / 4, z), (0.12, w / 2 - 0.4, 0.4), GOLD)


def timber_flight(x, y0, y1, z0, z1, w):
    """An open timber stair up local +y: treads on two stringers (Body_Frame), a sloped handrail on the outer side."""
    g = A.R["Body_Frame"]
    n = max(2, math.ceil((z1 - z0) / 1.05))
    rise, tread = (z1 - z0) / n, (y1 - y0) / n
    for k in range(n):
        top = z0 + (k + 1) * rise
        A.box(g, M, (x, y0 + (k + 0.5) * tread, top - 0.2), (w - 1.0 + 0.04 * (k % 2), tread + 0.1, 0.4), LIGHTWOOD if k % 2 else OAK2)
    for s in (-1, 1):
        xx = x + s * (w / 2 - 0.3)
        A.beam(M, (xx, y0 - 0.2, z0 - 0.6), (xx, y1, z1 - 0.5), 0.6, 1.3, OAK, (0, 0, 1), g)
    xr = x + w / 2 - 0.3
    A.beam(M, (xr, y0 + 0.4, z0 + 3.4), (xr, y1, z1 + 3.2), 0.4, 0.4, OAK2, (0, 0, 1), g)
    for k in range(0, n, 2):
        yy = y0 + (k + 0.5) * tread
        A.box(g, M, (xr, yy, z0 + (k + 1) * rise + 1.6), (0.3, 0.3, 3.2), OAK)
    return rise, tread


# =========================================================================================================================
# #85 MERCENARY'S LODGING: coursed stone shop floor with a wide shop window and a sword stall, a half-timbered lodgings
# storey under a side gable, a stone outside stair climbing the free gable end to the lodgings door, a sword rack by the
# door and a crossed-sword banner; inside a hiring hall: long table and benches, the contracts board, a weapon wall, a bar.
# =========================================================================================================================
def mercenary():
    begin("R85_Mercenary", 85, 8585)
    MT, Z2, Z3 = 14.0, 14.6, 23.0
    X0, Y0, X1, Y1 = -11.4, -8.4, 8.3, 9.4
    OUT = rect(X0, Y0, X1, Y1)
    DX = -4.6
    OPEN = [door2((DX, Y0), 5.0, 9.2), win2((3.6, Y0), 5.6, 3.4, 8.0), win2((0.0, Y1)), win2((5.0, Y1))]
    RX0, RY0, RX1, RY1 = ground5(OUT, OPEN, MT, "planks", (DX, 5.0))
    party(-1, X0, X1, Y0, Y1, Z2)
    BAYS = {0: "xwbwx", 1: "bwxo", 2: "xwbwx", 3: "xbx"}
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, SHUT["red"], False)
    curtains_timber((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, [NAVY, WINE, LINEN])
    ceiling(X0, Y0, X1, Y1, Z2)
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    RISE, OVER = 8.6, 0.8
    groof(cx, cy, Z3, X1 - X0, Y1 - Y0, RISE, "x", OVER, 0.6)
    reach_ = (Y1 - Y0) / 2 + OVER
    F1, F3 = Face(OUT[1], OUT[2]), Face(OUT[3], OUT[0])
    gable_wall(F1.f, (Y1 - Y0) / 2, Z3, RISE, reach_, PLASTERS[0], win=(0.0, Z3 + 2.4, 3.0, 2.8))
    gable_wall(F3.f, (Y1 - Y0) / 2, Z3, RISE, reach_, PLASTERS[1])
    shed_dormer(-2.0, Y0 + 1.4, Z3 + 0.4, 5.8, 5.0, 4.2, 1.2)
    sword_vane(cx, cy, Z3 + RISE - 0.1, 0.4, 0.8)
    chimney_back(-6.0, Y1 - 0.6, FL + 9.0, 31.6)

    # the outside stair up the free gable end to the lodgings door
    SX = X1 + 2.05
    zg = G(SX, -10.5)
    stone_flight(SX, -10.5, 16.5, zg, Z2, 2.7)
    A.use("Stone_Base")
    lo = ground_low([(X1 + 0.9, 6.0), (X1 + 3.7, 6.0), (X1 + 3.7, Y1 + 0.5), (X1 + 0.9, Y1 + 0.5)]) - 0.8
    A.box(A.stonework, M, (SX, (6.0 + Y1 + 0.5) / 2, (lo + Z2) / 2), (2.7, Y1 + 0.5 - 6.0, Z2 - lo), LIMED[1], 0.08)
    A.box(A.stonework, M, (SX, (6.0 + Y1 + 0.5) / 2, Z2 + 0.1), (2.75, Y1 + 0.7 - 6.0, 0.2), TRIM[0])
    iron_rail([(X1 + 3.55, -10.2), (X1 + 3.55, 6.0), (X1 + 3.55, Y1 + 0.3)], lambda i: (zg + 1.0, Z2, Z2)[i])
    door_closed(F1.f, F1.lx((X1, Y0 + 3.5 * (Y1 - Y0) / 4)), Z2 + 0.3, 3.0, 6.4, WINE)
    bracket_lantern(F1.f, F1.lx((X1, Y0 + 3.5 * (Y1 - Y0) / 4)) - 2.6, Z2 + 5.0, 1.4, True)

    # the shop front: sword stall, awning, sign, banner, rack by the door
    Ff = front_frame(OUT)
    stoop(DX, Y0, 6.4, 2.0, (1,))
    stall_board(Ff.f, Ff.lx((3.6, Y0)), 3.3, 5.0, "swords", 1.3)
    awning5(Ff.f, Ff.lx((3.6, Y0)), 11.6, 7.2, reach(Y0, 0.4, 2.4), "navy")
    runes(Ff.f @ frame(0, -0.9, 0), Ff.lx((DX, Y0)), 13.0, 3.6)
    trade_sign5(Ff.f, Ff.lx((-9.6, Y0)), 11.4, "swords", reach(Y0, 0.6, 2.4))
    banner("CrossedSwords", Ff.f, Ff.lx((-0.6, Y0)), -1.0, Z3 - 0.6, 2.8, 5.6, WINE)
    for a in (-0.6, 0.6):
        A.box(A.props, Ff.f, (Ff.lx((-0.6, Y0)), -1.2, Z3 - 3.0), (0.22, 0.1, 3.2), BLADE, 0.0, Matrix.Rotation(a, 3, "Y"))
    sword_rack(-9.2, -9.8, G(-9.2, -9.8) - 0.05, 0.0, 5, 3.8)
    wall_mana(Ff.f, Ff.lx((-1.0, Y0)), 7.2, reach(Y0, 0.8, 2.2))

    # -- inside: the hiring hall
    hearth(IW(-6.0, RY1, 0.0), 7.0, 9.0)
    g, f = dtable(-2.4, 2.6, 9.0, 3.2, 0.0, FL, 3.4, True)
    for k in range(3):
        A.tube(A.props, f, -3.0 + k * 3.0, 0.4 - 0.6 * (k % 2), 3.4, 4.4, 0.4, 0.4, OAK2, 8)
    bench_seat(-2.4, 0.2, 8.0, FL, 0.0, back=False)
    bench_seat(-2.4, 5.0, 8.0, FL, PI, back=False)
    contract_board(IW(RX0, 0.6, PI / 2), 0.0, FL + 6.0, 5.0, 3.2)
    weapon_wall(IW(RX0, 0.0, PI / 2), -6.4, -2.2, 5.0, 11.0)
    armour_stand(RX0 + 1.6, -5.4, FL, 0.3)
    g, f = counter(4.0, -4.4, 5.0, 2.2, FL, PI, 3.6)
    for k in range(4):
        sword(f, -1.8 + k * 1.2, 0.0, 4.05, 2.8, LEATHER[k % 3], "y", 0.3)
    g, f = counter(RX1 - 1.4, 2.8, 5.4, 2.2, FL, -PI / 2, 3.8)
    for k in range(5):
        A.tube(A.props, f, -2.0 + k * 1.0, 0.2, 3.8, 4.6, 0.35, 0.35, (OAK2, IRON, OAK2, LIGHTWOOD, OAK2)[k], 8)
    A.barrel(IW(RX1, 6.6, -PI / 2), 0, -1.4, 1.1, 2.8, FL)
    crossed_swords(IW(RX1, -1.8, -PI / 2), 0.0, FL + 8.0, 1.0, WINE)
    chandelier(-2.4, 2.6, 9.8, 13.2, 2.4, 8)
    npc(4.0, -6.4)
    npc(-2.4, -1.2)
    npc(RX1 - 3.6, 2.8)


# =========================================================================================================================
# #86 MIDWIFE'S HOUSE: stone below with a remedy-shop window under a green awning, a jettied half-timbered storey and a
# gable to the lane, a lantern kept lit over the door, herb pots by the steps; inside the remedy counter and jar shelves,
# herbs drying, two cradles, a lying-in bed by the fire.
# =========================================================================================================================
def midwife():
    begin("R86_Midwife", 86, 8686)
    MT, Z2, Z3 = 14.0, 14.6, 21.4
    X0, Y0, X1, Y1 = -9.75, -8.2, 10.4, 9.4
    OUT = rect(X0, Y0, X1, Y1)
    DX = 4.4
    OPEN = [door2((DX, Y0), 5.0, 9.2), win2((-4.2, Y0), 5.6, 3.4, 8.0), win2((X0, 2.4)), win2((0.4, Y1))]
    RX0, RY0, RX1, RY1 = ground5(OUT, OPEN, MT, "flags", (DX, 5.0))
    party(1, X0, X1, Y0, Y1, Z2)
    JY = Y0 - 0.9
    BAYS = {0: "bwwb", 1: "xbx", 2: "bxwxb", 3: "xwbwx"}
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, JY, X1, Y1), Z2, Z3 - Z2, BAYS, SHUT["teal"], False)
    curtains_timber((X0, JY, X1, Y1), Z2, Z3 - Z2, BAYS, [WINE, LINEN, hexc(CITY_GREEN_ROOF[1])])
    jetty(X0 + 0.8, X1 - 0.8, Y0, Z2, 6)
    ceiling(X0, Y0, X1, Y1, Z2)
    cx, cy = (X0 + X1) / 2, (JY + Y1) / 2
    RISE, OVER = 8.6, 0.5
    groof(cx, cy, Z3, X1 - X0, Y1 - JY, RISE, "y", OVER, 0.5)
    rch = (X1 - X0) / 2 + OVER
    gable_wall(M @ frame(cx, JY, 0, 0.0), (X1 - X0) / 2, Z3, RISE, rch, PLASTERS[1], win=(0.0, Z3 + 2.7, 3.2, 3.0))
    gable_wall(M @ frame(cx, Y1, 0, PI), (X1 - X0) / 2, Z3, RISE, rch, PLASTERS[0], win=(0.0, Z3 + 2.4, 2.4, 2.4))
    gf = M @ frame(cx, JY, 0)
    for s in (-1, 1):
        A.box(A.props, gf, (s * 1.0, -0.42, Z3 + 2.6), (0.7, 0.08, 2.6), WINE)
    flowerbox(gf @ frame(0, 0.6, 0), 0.0, Z3 + 0.9, 3.0)
    chimney_back(-4.4, Y1 - 0.6, FL + 8.6, 28.0)

    Ff = front_frame(OUT)
    stoop(DX, Y0, 6.4, 2.0, (-1,))
    bracket_lantern(Ff.f, Ff.lx((DX, Y0)), 12.2, 1.9, True)
    stall_board(Ff.f, Ff.lx((-4.2, Y0)), 3.3, 5.0, "herbs", 1.3)
    awning5(Ff.f, Ff.lx((-4.2, Y0)), 11.4, 7.0, reach(Y0, 0.4, 2.2), "green")
    trade_sign5(Ff.f, Ff.lx((-9.0, Y0)), 11.0, "lantern", reach(Y0, 0.6, 2.2))
    runes(Ff.f @ frame(0, -0.9, 0), Ff.lx((DX, Y0)), 13.0, 3.2)
    for k, (x, y) in enumerate(((DX + 3.6, -9.4), (DX + 4.9, -9.0), (DX + 3.7, -10.0))):
        herb_pot(x, y, G(x, y) - 0.05, 0.6 + 0.1 * k, 1.1 + 0.2 * k)
    for x in (DX - 2.4, DX + 2.4):
        herb_pot(x, Y0 - 1.6, FL - 0.03, 0.5, 0.9, CLAY[1])

    # -- inside: the remedy counter, jars, herbs, cradles, the lying-in bed by the fire
    g, f = counter(-4.4, -2.4, 6.4, 2.4, FL, 0.0, 3.8)
    for k in range(6):
        A.tube(A.props, f, -2.6 + k * 1.0, 0.2, 3.8, 4.6 + 0.2 * (k % 3), 0.32, 0.26, (TEAL_SH, HEAL, WINE, GOLD, LINEN, HEAL)[k], 8)
    jars(IW(RX0, -3.6, PI / 2), 0.0, 5.6, FL + 5.0, 1.2, None, 2)
    jars(IW(RX0, -3.6, PI / 2), 0.0, 5.6, FL + 7.2, 1.2, None, 1)
    herbs_hanging(-8.0, -1.0, 1.6, 13.4)
    herbs_hanging(-8.0, -1.0, 4.6, 13.4)
    hearth(IW(-4.4, RY1, 0.0), 6.6, 8.6)
    cauldron(-4.4, RY1 - 2.6, FL, False)
    armchair(-7.4, 4.4, PI + 0.5, FL, WINE)
    rug(-4.4, 3.6, 6.4, 3.6, hexc(CITY_GREEN_ROOF[1]))
    bed(5.6, RY1 - 4.4, 0.0, FL, True, LINEN, False)
    cradle(1.4, 5.2, FL, PI / 2, NAVY)
    cradle(7.8, -4.4, FL, PI / 2, WINE)
    chest(1.4, 1.6, PI, FL, 3.0, None)
    crossed_swords(IW(RX1, -3.6, -PI / 2), 0.0, FL + 7.6, 0.8, hexc(CITY_GREEN_ROOF[1]))
    chandelier(0.0, 1.0, 9.8, 13.2, 2.2, 6)
    npc(-4.4, -0.4)
    npc(4.0, 2.6)
    npc(-2.0, 3.0)


# =========================================================================================================================
# #87 ARCHIVIST'S HOUSE: three storeys. Coursed stone shop floor with two arched scroll windows, a stone first floor with a
# tall arched window over a balcony, a timbered attic under a half-hipped roof. Inside a scroll shop and reading room
# (scroll racks, bookcases, lectern, reading table), a stair to the archivist's study and bedroom (full).
# =========================================================================================================================
def archivist():
    begin("R87_Archivist", 87, 8787)
    MT, Z2, Z3, Z4 = 14.0, 14.6, 24.2, 29.8
    X0, Y0, X1, Y1 = -12.3, -8.4, 11.8, 9.6
    OUT = rect(X0, Y0, X1, Y1)
    DX = 1.2
    OPEN = [door2((DX, Y0), 5.0, 9.2), win2((-6.4, Y0), 5.2, 3.4, 8.0), win2((7.6, Y0), 4.6, 3.4, 8.0), win2((X1, -4.6)), win2((-2.6, Y1))]
    RX0, RY0, RX1, RY1 = ground5(OUT, OPEN, MT, "planks", (DX, 5.0))
    party(-1, X0, X1, Y0, Y1, Z2)
    TW = -2.4
    OPEN2 = [win2((TW, Y0), 4.0, Z2 + 0.9, Z2 + 5.8), win2((-9.2, Y0), 2.8, Z2 + 2.0, Z2 + 5.2), win2((5.2, Y0), 3.0, Z2 + 2.0, Z2 + 5.4),
             win2((9.4, Y0), 2.6, Z2 + 2.0, Z2 + 5.2), win2((X1, 0.4), 3.0, Z2 + 2.0, Z2 + 5.4), win2((X1, 5.8), 3.0, Z2 + 2.0, Z2 + 5.4),
             win2((-6.6, Y1), 3.0, Z2 + 2.0, Z2 + 5.4), win2((-1.0, Y1), 3.0, Z2 + 2.0, Z2 + 5.4)]
    A.use("Stone_Walls", "Body_Frame")
    hwalls(OUT, OPEN2, Z2 - 0.05, Z3, big=4.6, courses=(2.25, 2.5))
    A.use("Stone_Base", "Body_Interior")
    hlinings(OUT, OPEN2, Z2, Z3 - 0.4, inset=0.85, tl=0.55, wains=False)
    curtains_stone(OUT, OPEN2, [NAVY, WINE, hexc(CITY_GREEN_ROOF[0])])
    A.use("Stone_Walls")
    ring(A.stonework, OUT, -0.35, 1.0, Z3, Z3 + 0.55, TRIM)
    HOLE = (RX1 - 4.4, RX1, -1.0, RY1)
    ceiling(X0, Y0, X1, Y1, Z2, [HOLE], (RY0, RY1))
    deck(X0 + 0.8, X1 - 0.8, Y0 + 0.8, Y1 - 0.8, Z3 + 0.55)
    BAYS = {0: "bsxsxsb", 1: "xsx", 2: "bxsxsxb", 3: "xsx"}
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, Y0, X1, Y1), Z3 + 0.55, Z4 - Z3 - 0.55, BAYS, None, False)
    curtains_timber((X0, Y0, X1, Y1), Z3 + 0.55, Z4 - Z3 - 0.55, BAYS, [NAVY, GOLD, WINE])
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    RISE, T0 = 6.6, 0.5
    half_hip(cx, cy, Z4 + 0.1, X1 - X0 + 1.4, Y1 - Y0 + 1.6, RISE, T0)
    half_hip_ends(cx, cy, (X1 - X0) / 2, Z4, Z4 + 0.1, RISE, Y1 - Y0 + 1.6, T0, PLASTERS[1])
    chimney_back(3.0, Y1 - 0.6, FL + 8.6, 34.4)

    # the tall arched window and its balcony; the shop front
    balcony(TW - 3.6, TW + 3.6, Y0, 2.0, Z2 + 0.45, 4)
    for x in (TW - 2.6, TW + 2.6):
        planter(x, Y0 - 1.2, Z2 + 0.45, 1.6, 0.8, True, 0.0, 0.8)
    Ff = front_frame(OUT)
    stoop(DX, Y0, 6.4, 2.0, (-1, 1))
    for x, w in ((-6.4, 5.2), (7.6, 4.6)):
        stall_board(Ff.f, Ff.lx((x, Y0)), 3.3, w - 0.6, "scrolls", 1.2)
        awning5(Ff.f, Ff.lx((x, Y0)), 11.6, w + 1.4, reach(Y0, 0.5, 2.2), "gold")
    trade_sign5(Ff.f, Ff.lx((10.6, Y0)), 11.0, "scroll", reach(Y0, 0.6, 2.2))
    runes(Ff.f @ frame(0, -0.9, 0), Ff.lx((DX, Y0)), 13.0, 3.6)
    runes(Ff.f @ frame(0, -0.9, 0), Ff.lx((TW, Y0)), Z2 + 9.2, 3.2)
    wall_mana(Ff.f, Ff.lx((-2.4, Y0)), 7.4, reach(Y0, 0.8, 2.2))

    # -- ground floor: the scroll shop and reading room
    g, f = counter(-4.8, -3.6, 6.4, 2.4, FL, 0.0, 3.8)
    for k in range(4):
        A.tube(A.props, f @ frame(-2.4 + k * 1.6, 0.0, 4.05) @ Matrix.Rotation(PI / 2, 4, "Y"), 0, 0, -0.6, 0.6, 0.25, 0.25, PAPER, 8)
    scroll_rack(IW(RX0, 0.4, PI / 2), 0.0, 8.4, FL + 0.6, 6, 6, 1.4, 1.5)
    bookcase(IW(-7.6, RY1, 0.0), 0.0, 5.6, FL, 10.4, 1.3, 6, True)
    g, f = dtable(-0.2, 3.0, 6.0, 3.2, 0.0, FL, 3.4, True)
    A.box(A.props, f, (-1.0, 0.0, 3.47), (2.4, 1.8, 0.08), PAPER)
    for x in (-1.8, 1.4):
        chair(x, 0.8, PI)
        chair(x, 5.2, 0.0)
    lectern(5.2, -3.2, FL, 0.4, True)
    hearth(IW(3.0, RY1, 0.0), 6.6, 8.6)
    armchair(5.4, 4.4, PI + 0.4, FL, NAVY)
    stair(RX1 - 2.1, RY1 - 11.4, 11.4, FL, Z2, 4.0, 0.0, rail=-1)
    railing([(RX1 - 4.4, 4.6), (RX1 - 4.4, -1.0), (RX1 - 0.2, -1.0)], Z2)
    chandelier(-1.0, 1.0, 9.8, 13.2, 2.4, 8)
    crossed_swords(IW(RX0, -5.4, PI / 2), 0.0, FL + 8.6, 0.9, NAVY)
    npc(-4.8, -1.4)
    npc(-0.2, 0.0)
    # -- first floor: the study by the tall window, the bedroom at the back
    zz = Z2
    g, f = dtable(TW, RY0 + 3.2, 5.0, 2.6, 0.0, zz, 3.4, True)
    A.box(A.props, f, (0.4, 0.0, 3.47), (2.2, 1.6, 0.08), PAPER)
    crystal_cluster(A.glow, f, -1.8, 0.4, 3.42, 3, 0.8)
    chair(TW, RY0 + 5.2, 0.0, zz)
    scroll_rack(IW(RX0, -3.0, PI / 2), 0.0, 6.0, zz + 0.4, 4, 4, 1.3, 1.5)
    bed(-6.6, RY1 - 4.2, 0.0, zz, True, NAVY, True)
    chest(-1.4, 6.6, 0.0, zz, 3.4, NAVY, True)
    armchair(4.0, 1.6, -PI / 2, zz, WINE)
    rug(-2.0, 0.6, 7.0, 4.6, NAVY, GOLD, zz)
    crossed_swords(IW(RX0, 4.6, PI / 2), 0.0, zz + 5.4, 0.8)
    mana_lantern(M, -2.0, 0.6, Z3 - 0.8, 0.8)
    npc(TW, RY0 + 1.6, zz)


# =========================================================================================================================
# #88 HEALER'S HOUSE: stone below with a jar window under a green awning and a white door, a half-timbered storey and a
# steep gable to the lane, a green crystal sign; inside two patient cots, a potion counter, herbs, a cauldron by the fire.
# =========================================================================================================================
def healer():
    begin("R88_Healer", 88, 8888)
    MT, Z2, Z3 = 14.0, 14.6, 19.2
    X0, Y0, X1, Y1 = -8.8, -7.6, 9.5, 8.65
    OUT = rect(X0, Y0, X1, Y1)
    DX = -3.6
    OPEN = [door2((DX, Y0), 5.0, 9.2), win2((4.0, Y0), 5.0, 3.4, 8.0), win2((X0, -1.4)), win2((X0, 4.6)), win2((-3.0, Y1)), win2((4.0, Y1))]
    RX0, RY0, RX1, RY1 = ground5(OUT, OPEN, MT, "flags", None, d1=0.8, bo=0.8)
    threshold(DX, Y0, 5.0, 0.0, 0.85)
    door_white(DX, Y0 + 0.85, 4.6)
    party(1, X0, X1, Y0, Y1, Z2)
    BAYS = {0: "bwswb", 1: "xbx", 2: "bxwxb", 3: "xwx"}
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, hexc(CITY_GREEN_ROOF[1]), False)
    curtains_timber((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, [LINEN, hexc(CITY_GREEN_ROOF[1])])
    ceiling(X0, Y0, X1, Y1, Z2)
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    RISE, OVER = 9.6, 0.35
    groof(cx, cy, Z3, X1 - X0, Y1 - Y0, RISE, "y", OVER, 0.4)
    rch = (X1 - X0) / 2 + OVER
    gable_wall(M @ frame(cx, Y0, 0, 0.0), (X1 - X0) / 2, Z3, RISE, rch, PLASTERS[0], win=(0.0, Z3 + 2.8, 3.4, 3.6))
    gable_wall(M @ frame(cx, Y1, 0, PI), (X1 - X0) / 2, Z3, RISE, rch, PLASTERS[1], win=(0.0, Z3 + 2.4, 2.4, 2.4))
    gf = M @ frame(cx, Y0, 0)
    extrude(A.body, gf, circle(0, Z3 + 6.2, 0.95, 12), "y", -0.7, 0.1, OAK)
    crystal(A.glow, gf, 0, -0.75, Z3 + 5.7, 0.4, 1.1, HEAL)
    chimney_back(4.6, Y1 - 0.6, FL + 8.6, 26.0)

    Ff = front_frame(OUT)
    stoop(DX, Y0, 6.4, 1.9, (1,))
    stall_board(Ff.f, Ff.lx((4.0, Y0)), 3.3, 4.4, "jars", 1.2)
    awning5(Ff.f, Ff.lx((4.0, Y0)), 11.4, 6.4, reach(Y0, 0.3, 2.0), "green")
    trade_sign5(Ff.f, Ff.lx((DX, Y0)) - 3.6, 11.6, "heal", reach(Y0, 0.5, 1.9))
    runes(Ff.f @ frame(0, -0.9, 0), Ff.lx((DX, Y0)), 13.0, 3.2)
    for x in (DX - 4.0, 8.6):
        A.tube(A.props, M, x, Y0 - 1.0, G(x, Y0 - 1.0) - 0.05, G(x, Y0 - 1.0) + 1.0, 0.7, 0.8, CLAY[2], 10)
        crystal_cluster(A.glow, M, x, Y0 - 1.0, G(x, Y0 - 1.0) + 1.0, 4, 0.9)

    # -- inside: the potion counter, two patient cots, herbs, the cauldron by the fire
    g, f = counter(4.2, -3.0, 6.0, 2.4, FL, 0.0, 3.8)
    for k in range(5):
        A.tube(A.props, f, -2.2 + k * 1.1, 0.2, 3.8, 4.5 + 0.2 * (k % 2), 0.3, 0.24, (HEAL, TEAL_SH, LINEN, HEAL, WINE)[k], 8)
    crystal(A.glow, f, 2.6, 0.3, 3.85, 0.3, 0.9, HEAL)
    jars(IW(RX1, 1.4, -PI / 2), 0.0, 5.4, FL + 5.0, 1.2, [HEAL, LINEN, TEAL_SH, GOLD], 2)
    jars(IW(RX1, 1.4, -PI / 2), 0.0, 5.4, FL + 7.2, 1.2, [HEAL, LINEN, TEAL_SH, GOLD], 0)
    bed(-6.2, RY1 - 4.0, 0.0, FL, False, LINEN, False)
    bed(-1.8, RY1 - 4.0, 0.0, FL, False, hexc(CITY_GREEN_ROOF[1]), False)
    stool(-4.0, 1.2, FL)
    herbs_hanging(-7.6, -1.0, 3.2, 13.4)
    hearth(IW(4.6, RY1, 0.0), 6.6, 8.6, FL, 2.2, False)
    cauldron(4.6, RY1 - 2.4, FL, True)
    dtable(3.4, 1.8, 3.4, 2.4, 0.0, FL, 3.4, True, False, LINEN)
    chair(3.4, 0.0, PI)
    crossed_swords(IW(RX1, -4.0, -PI / 2), 0.0, FL + 7.6, 0.8, hexc(CITY_GREEN_ROOF[1]))
    chandelier(0.0, 1.0, 9.8, 13.2, 2.0, 6)
    npc(4.2, -1.0)
    npc(-4.0, 0.0)
    npc(1.0, -4.0)


# =========================================================================================================================
# #89 JEWELLER'S HOUSE: two storeys of fine coursed stone under a hipped roof, a round turret corbelled out of the free front
# corner with a teal cone, a barred bay window on the ground floor, a crystal sign; inside glazed gem counters, the setter's
# bench, a strongbox.
# =========================================================================================================================
def jeweller():
    begin("R89_Jeweller", 89, 8989)
    MT, Z2, Z3 = 14.0, 14.6, 23.0
    X0, Y0, X1, Y1 = -10.75, -8.2, 11.4, 9.4
    OUT = rect(X0, Y0, X1, Y1)
    DX = 5.8
    BX = -2.0
    OPEN = [door2((DX, Y0), 5.0, 9.2), win2((BX, Y0), 5.0, 3.6, 7.8), win2((X0, 0.0)), win2((X0, 5.6))]
    RX0, RY0, RX1, RY1 = ground5(OUT, OPEN, MT, "flags", (DX, 5.0), big=3.6, courses=(1.75, 2.0))
    party(1, X0, X1, Y0, Y1, Z2)
    OPEN2 = [win2((BX, Y0), 3.2, Z2 + 1.8, Z2 + 5.4), win2((DX, Y0), 3.0, Z2 + 2.0, Z2 + 5.4), win2((X0, 2.0), 3.0, Z2 + 2.0, Z2 + 5.4),
             win2((-5.0, Y1), 3.0, Z2 + 2.0, Z2 + 5.4), win2((4.6, Y1), 3.0, Z2 + 2.0, Z2 + 5.4)]
    A.use("Stone_Walls", "Body_Frame")
    hwalls(OUT, OPEN2, Z2 - 0.05, Z3, big=3.6, courses=(1.75, 2.0))
    curtains_stone(OUT, OPEN2, [WINE, NAVY, GOLD])
    A.use("Stone_Walls")
    ring(A.stonework, OUT, -0.35, 0.95, Z3, Z3 + 0.55, TRIM)
    ceiling(X0, Y0, X1, Y1, Z2)
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    hip_roof(cx, cy, Z3 + 0.45, X1 - X0 + 1.6, Y1 - Y0 + 1.6, 7.2)
    chimney_back(1.6, Y1 - 0.6, FL + 9.0, 30.8)
    # the corbelled corner turret
    TX, TY, TR = X0 + 2.3, Y0 + 1.4, 2.0
    A.use("Stone_Walls")
    for k in range(4):
        r = TR - 1.2 + k * 0.4
        A.tube(A.stonework, M, TX, TY, Z2 - 3.2 + k * 0.8, Z2 - 2.4 + k * 0.8, r, r, (TRIM + LIME)[k % 3], 14)
    round_tower(TX, TY, TR, Z2, 26.4, [(-PI * 0.75, Z2 + 2.4, Z2 + 6.0), (PI * 0.9, Z2 + 3.0, Z2 + 6.0)], 14)
    for a, z0 in ((-PI * 0.75, Z2 + 2.4), (PI * 0.9, Z2 + 3.0)):
        tf = M @ frame(TX + math.cos(a) * (TR + 0.05), TY + math.sin(a) * (TR + 0.05), z0, a + PI / 2)
        A.box(A.glow, tf, (0, 0.3, 1.7), (1.0, 0.3, 3.0), GLOW)
        A.box(A.stonework, tf, (0, -0.2, -0.25), (1.8, 1.0, 0.5), TRIM[1], 0.06)
    A.tube(A.stonework, M, TX, TY, 26.4, 27.0, TR + 0.4, TR + 0.4, TRIM[0], 14)
    A.cone(M, TX, TY, 26.9, TR + 0.2, 3.6, TEAL, 6, 14, False)

    # the barred bay window
    BW, BD, BZ0, BZ1 = 6.6, 1.5, 2.4, 9.4
    A.use("Stone_Walls")
    zl = ground_low([(BX - BW / 2, Y0 - BD), (BX + BW / 2, Y0 - BD), (BX + BW / 2, Y0), (BX - BW / 2, Y0)]) - 0.6
    A.box(A.stonework, M, (BX, Y0 - BD / 2 - 0.3, (zl + BZ0) / 2), (BW, BD + 0.6, BZ0 - zl), LIMED[0], 0.1)
    A.box(A.stonework, M, (BX, Y0 - BD / 2 - 0.3, BZ0 + 0.2), (BW + 0.4, BD + 1.0, 0.4), TRIM[0], 0.06)
    by = Y0 - BD - 0.2
    A.box(A.glow, M, (BX, by + 0.4, (BZ0 + BZ1) / 2 + 0.2), (BW - 0.8, 0.2, BZ1 - BZ0 - 0.6), GLOW)
    for s in (-1, 1):
        A.box(A.glow, M, (BX + s * (BW / 2 - 0.35), Y0 - BD / 2, (BZ0 + BZ1) / 2 + 0.2), (0.2, BD - 0.4, BZ1 - BZ0 - 0.6), GLOW)
        A.box(A.R["Body_Frame"], M, (BX + s * (BW / 2 - 0.2), by + 0.25, (BZ0 + BZ1) / 2 + 0.3), (0.5, 0.5, BZ1 - BZ0), OAK)
    for k in range(9):
        x = BX - BW / 2 + 0.7 + k * (BW - 1.4) / 8
        A.box(A.props, M, (x, by + 0.1, (BZ0 + BZ1) / 2 + 0.3), (0.16, 0.16, BZ1 - BZ0 - 0.4), IRON)
    for z in (BZ0 + 1.6, BZ1 - 1.6):
        A.box(A.props, M, (BX, by - 0.02, z), (BW - 0.6, 0.18, 0.2), IRON)
    A.box(A.R["Body_Frame"], M, (BX, by + 0.25, BZ1 + 0.3), (BW, 0.6, 0.5), OAK)
    slope_roof(M @ frame(BX, by - 0.3, 0, 0.0), BW + 0.6, BD + 0.6, BZ1 + 0.5, 1.2, TERRA, 2.2)
    for k in range(3):
        crystal_cluster(A.glow, M, BX - 2.0 + k * 2.0, Y0 - BD / 2, BZ0 + 0.4, 3, 0.8)

    Ff = front_frame(OUT)
    stoop(DX, Y0, 6.4, 1.9, (1,))
    trade_sign5(Ff.f, Ff.lx((DX - 4.2, Y0)), 11.8, "gem", reach(Y0, 0.6, 2.2))
    runes(Ff.f @ frame(0, -0.9, 0), Ff.lx((DX, Y0)), 13.0, 3.6)
    wall_mana(Ff.f, Ff.lx((9.6, Y0)), 7.4, reach(Y0, 0.8, 2.2))
    planter(-8.0, Y0 - 1.2, G(-8.0, Y0 - 1.2) - 0.1, 3.0, 1.2, True, 0.0, 1.2)

    # -- inside: gem counters in an L, the setter's bench by the bay, a strongbox, display shelves
    gem_case(-3.8, -1.4, 6.0, FL, 0.0)
    gem_case(RX0 + 1.4, -4.0, 4.0, FL, PI / 2)
    g, f = workbench(-1.6, RY0 + 1.8, 5.0, 2.4, FL, PI, False, False, A.piece("Counter"))
    crystal_cluster(A.glow, f, -1.4, 0.2, 3.8, 3, 0.7)
    A.tube(A.props, f, 1.4, 0.2, 3.8, 4.8, 0.12, 0.12, IRON, 6)
    A.glow.blob(f @ Vector((1.4, 0.0, 5.0)), 0.35, GOLD)
    stool(-1.6, RY0 + 3.8, FL)
    chest(6.4, RY1 - 1.8, PI, FL, 3.6, NAVY, True)
    jars(IW(RX1, 0.0, -PI / 2), 0.0, 5.0, FL + 5.4, 1.2, [GOLD, MANA, LINEN, WINE], 3)
    bookcase(IW(-4.4, RY1, 0.0), 0.0, 5.0, FL, 9.0, 1.2, 5)
    hearth(IW(1.6, RY1, 0.0), 6.4, 8.4)
    armchair(1.6, 4.4, PI, FL, WINE)
    rug(1.6, 2.0, 6.0, 4.0, NAVY)
    crossed_swords(IW(RX1, 5.4, -PI / 2), 0.0, FL + 7.6, 0.8, GOLD)
    chandelier(0.0, 0.6, 9.8, 13.2, 2.4, 8)
    npc(-3.8, 0.6)
    npc(4.0, -2.0)
    npc(-6.0, 4.4)


# =========================================================================================================================
# #90 FIDDLER'S HOUSE: two storeys of stone under a gable to the lane closed by a crow-stepped gable, a tiny balcony under the
# gable window, shutters painted with music notes, a fiddle sign; inside a fiddle-maker's bench, fiddles on the walls, music
# stands, a settle by the fire.
# =========================================================================================================================
def fiddler():
    begin("R90_Fiddler", 90, 9090)
    MT, Z2, Z3 = 14.0, 14.6, 20.2
    X0, Y0, X1, Y1 = -10.4, -7.8, 9.75, 8.6
    OUT = rect(X0, Y0, X1, Y1)
    DX = -4.6
    OPEN = [door2((DX, Y0), 5.0, 9.2), win2((4.2, Y0), 3.8), win2((X1, -1.0)), win2((X1, 4.8)), win2((-2.0, Y1))]
    RX0, RY0, RX1, RY1 = ground5(OUT, OPEN, MT, "planks", (DX, 5.0))
    party(-1, X0, X1, Y0, Y1, Z2)
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    OPEN2 = [win2((DX, Y0), 3.0, Z2 + 1.4, Z2 + 4.4), win2((4.2, Y0), 3.0, Z2 + 1.4, Z2 + 4.4), win2((X1, 2.0), 3.0, Z2 + 1.4, Z2 + 4.4),
             win2((-5.0, Y1), 3.0, Z2 + 1.4, Z2 + 4.4), win2((0.6, Y1), 3.0, Z2 + 1.4, Z2 + 4.4)]
    A.use("Stone_Walls", "Body_Frame")
    hwalls(OUT, OPEN2, Z2 - 0.05, Z3, big=3.0, courses=(1.5, 1.75))
    curtains_stone(OUT, OPEN2, [WINE, GOLD, NAVY])
    ceiling(X0, Y0, X1, Y1, Z2)
    deck(X0 + 0.8, X1 - 0.8, Y0 + 0.8, Y1 - 0.8, Z3)
    RISE, OVER = 7.6, 0.5
    groof(cx, cy, Z3 + 0.2, X1 - X0, Y1 - Y0, RISE, "y", OVER, -0.5)
    gable_wall_stepped(M @ frame(cx, Y0, 0, 0.0), X1 - X0, Z3 + 0.2, RISE, (X1 - X0) / 2 + OVER, 5, 0.7, Z3 - 0.3)
    gable_wall(M @ frame(cx, Y1, 0, PI), (X1 - X0) / 2 + 0.4, Z3 - 0.3, RISE + 0.5, (X1 - X0) / 2 + OVER, LIME[1], 0.9, A.stonework, False)
    chimney_back(5.4, Y1 - 0.6, FL + 8.6, 27.0)
    # the gable window, a tiny balcony under it, notes painted on every shutter
    gf = M @ frame(cx, Y0, 0)
    A.box(A.stonework, gf, (0, -0.45, Z3 + 2.9), (3.6, 0.6, 4.2), TRIM[0], 0.06)
    A.box(A.glow, gf, (0, -0.8, Z3 + 2.9), (2.4, 0.15, 3.2), GLOW)
    A.box(A.props, gf, (0, -0.9, Z3 + 2.9), (0.25, 0.1, 3.2), OAK)
    balcony(cx - 2.2, cx + 2.2, Y0, 1.4, Z3 + 0.9, 2)
    Ff = front_frame(OUT)
    for k, x in enumerate((DX, 4.2)):
        shutters(Ff.f, Ff.lx((x, Y0)), Z2 + 2.9, 3.0, 3.4, [TEAL_SH, WINE][k:] + [TEAL_SH, WINE][:k], False, -0.95, 1.6)
        for s in (-1, 1):
            note(Ff.f, Ff.lx((x, Y0)) + s * (1.5 + 0.95) - 0.3, Z2 + 2.4 + 0.3 * (s > 0), 0.7, GOLD, -1.15)
    shutters(Ff.f, Ff.lx((4.2, Y0)), 6.75, 3.8, 5.6, [WINE, TEAL_SH], False, -0.95, 2.0)
    for s in (-1, 1):
        note(Ff.f, Ff.lx((4.2, Y0)) + s * 2.9 - 0.3, 6.2 + 0.4 * (s > 0), 0.9, LINEN, -1.15)
    stoop(DX, Y0, 6.4, 1.9, (1,))
    trade_sign5(Ff.f, Ff.lx((8.6, Y0)), 11.6, "note", reach(Y0, 0.6, 2.0))
    runes(Ff.f @ frame(0, -0.9, 0), Ff.lx((DX, Y0)), 13.0, 3.4)
    wall_mana(Ff.f, Ff.lx((0.0, Y0)), 7.4, reach(Y0, 0.8, 2.0))

    # -- inside: the fiddle-maker's bench, fiddles hung up, music stands, a settle by the fire
    g, f = workbench(4.0, -4.6, 6.0, 2.4, FL, PI, True, False, A.piece("Counter"))
    for k in range(2):
        extrude(A.props, f @ frame(-1.6 + k * 2.6, 0.2, 3.85) @ Matrix.Rotation(-PI / 2, 4, "X"), circle(0, 0, 0.9, 12), "y", -0.12, 0.12, LIGHTWOOD)
    stool(4.0, -2.4, FL)
    for k in range(4):
        lute(IW(RX0, -2.4 + k * 2.4, PI / 2), 0.0, FL + 6.0 + 0.6 * (k % 2), 0.75)
    music_stand(-1.0, 0.6, FL, PI + 0.3)
    music_stand(1.8, 0.2, FL, PI - 0.3)
    drum(-8.0, -5.0, FL, 0.9, 1.4, NAVY)
    hearth(IW(5.4, RY1, 0.0), 6.4, 8.4)
    bench_seat(1.2, 4.4, 4.6, FL, PI, back=True)
    armchair(7.6, 3.4, PI + 0.5, FL, WINE)
    rug(5.4, 2.6, 6.0, 3.6, WINE)
    bookcase(IW(-6.6, RY1, 0.0), 0.0, 4.4, FL, 8.0, 1.2, 4)
    crossed_swords(IW(RX1, 2.0, -PI / 2), 0.0, FL + 7.6, 0.8, TEAL_SH)
    chandelier(0.0, 0.4, 9.8, 13.2, 2.2, 6)
    npc(4.0, -1.0)
    npc(0.4, -1.6)
    npc(-5.0, 3.0)


# =========================================================================================================================
# #91 WATCHMAN'S HOUSE: stone below, a half-timbered storey under a side gable with two gabled dormers, an iron lantern hook
# and a watch rattle by the door, a halberd crest; inside a guard room (table, weapon wall, armour), the stair to a bedroom
# and the watch log desk upstairs (full).
# =========================================================================================================================
def watchman():
    begin("R91_Watchman", 91, 9191)
    MT, Z2, Z3 = 14.0, 14.6, 22.6
    X0, Y0, X1, Y1 = -11.65, -8.4, 12.25, 9.4
    OUT = rect(X0, Y0, X1, Y1)
    DX = 0.0
    OPEN = [door2((DX, Y0), 5.0, 9.2), win2((-6.6, Y0)), win2((6.6, Y0)), win2((X0, -4.6)), win2((-7.0, Y1)), win2((5.0, Y1))]
    RX0, RY0, RX1, RY1 = ground5(OUT, OPEN, MT, "flags", (DX, 5.0))
    party(1, X0, X1, Y0, Y1, Z2)
    BAYS = {0: "wbxxbw", 1: "xbx", 2: "wbxxbw", 3: "xbwx"}
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, SHUT["blue"], False)
    curtains_timber((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, [NAVY, LINEN, NAVY])
    HOLE = (RX1 - 4.4, RX1, -1.0, RY1)
    ceiling(X0, Y0, X1, Y1, Z2, [HOLE], (RY0, RY1))
    deck(X0 + 0.8, X1 - 0.8, Y0 + 0.8, Y1 - 0.8, Z3)
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    RISE, OVER = 8.8, 0.8
    groof(cx, cy, Z3, X1 - X0, Y1 - Y0, RISE, "x", OVER, 0.6)
    rch = (Y1 - Y0) / 2 + OVER
    gable_wall(Face(OUT[3], OUT[0]).f, (Y1 - Y0) / 2, Z3, RISE, rch, PLASTERS[1], win=(0.0, Z3 + 2.4, 2.6, 2.6))
    gable_wall(Face(OUT[1], OUT[2]).f, (Y1 - Y0) / 2, Z3, RISE, rch, PLASTERS[0])
    for x in (-5.8, 5.8):
        gable_dormer(x, Y0 + 1.2, Z3 + 0.5, 5.4, 5.6, 4.2, 2.6)
    chimney_back(-0.6, Y1 - 0.6, FL + 9.0, 32.0)
    sword_vane(cx + 6.0, cy, Z3 + RISE - 0.1, 1.2, 0.8)

    Ff = front_frame(OUT)
    stoop(DX, Y0, 6.4, 2.0, (-1, 1))
    lantern_hook(Ff.f, Ff.lx((DX - 3.6, Y0)), 11.4, reach(Y0, 0.6, 1.9))
    watch_rattle(Ff.f, Ff.lx((DX + 3.4, Y0)), 7.4)
    crossed_swords(Ff.f @ frame(0, -0.9, 0), Ff.lx((DX, Y0)), 12.9, 0.8, NAVY)
    trade_sign5(Ff.f, Ff.lx((10.2, Y0)), 11.4, "rattle", reach(Y0, 0.6, 2.2))
    for x in (-6.6, 6.6):
        flowerbox(Ff.f, Ff.lx((x, Y0)), 3.9, 3.0)
    A.barrel(M @ frame(-10.0, -9.6, G(-10.0, -9.6) - 0.1), 0, 0, 1.0, 2.6, 0.0)

    # -- ground floor: the guard room
    g, f = dtable(-5.0, 1.6, 5.6, 3.4, 0.0, FL, 3.4, True)
    for k in range(5):
        A.box(A.props, f, (-2.0 + k * 0.9, -0.4 + 0.3 * (k % 2), 3.45), (0.7, 1.0, 0.06), (LINEN, WINE, LINEN, NAVY, LINEN)[k], 0.0,
              Matrix.Rotation(0.3 * k, 3, "Z"))
    for x in (-6.6, -3.4):
        chair(x, -0.6, PI)
        chair(x, 3.8, 0.0)
    weapon_wall(IW(RX0, 0.0, PI / 2), -1.0, 5.2, 5.0, 11.0)
    armour_stand(-9.2, -5.6, FL, 0.4)
    hearth(IW(-0.6, RY1, 0.0), 7.0, 9.0)
    armchair(3.4, 4.6, PI + 0.4, FL, NAVY)
    g, f = dtable(4.4, -4.6, 4.6, 2.4, 0.0, FL, 3.4, True)
    A.box(A.props, f, (0, 0.2, 3.47), (2.6, 1.6, 0.1), PAPER)
    chair(4.4, -2.6, 0.0)
    stair(RX1 - 2.1, RY1 - 11.4, 11.4, FL, Z2, 4.0, 0.0, rail=-1)
    railing([(RX1 - 4.4, 4.6), (RX1 - 4.4, -1.0), (RX1 - 0.2, -1.0)], Z2)
    chandelier(-2.0, 0.6, 9.8, 13.2, 2.4, 8)
    npc(-5.0, -2.0)
    npc(4.4, -1.4)
    # -- upstairs: bedroom and the watch log desk
    bed(-6.4, RY1 - 4.2, 0.0, Z2, True, NAVY, False)
    chest(-6.4, -0.9, PI, Z2, 3.4, NAVY)
    wardrobe(IW(RX0, -3.6, PI / 2), 0.0, 4.0, 6.4, 1.8, Z2)
    g, f = dtable(1.6, RY0 + 2.0, 5.0, 2.6, 0.0, Z2, 3.4, True)
    A.box(A.props, f, (0.0, 0.0, 3.47), (2.4, 1.6, 0.1), PAPER)
    candle(A.props, f, 1.8, 0.3, 3.42, 0.9)
    chair(1.6, RY0 + 4.0, 0.0, Z2)
    rug(0.0, 1.0, 7.0, 4.4, NAVY, GOLD, Z2)
    armchair(3.2, 4.6, PI, Z2, WINE)
    crossed_swords(IW(4.4, RY1, 0.0), 0.0, Z2 + 4.4, 0.8)
    mana_lantern(M, 0.0, 1.0, Z3 - 1.2, 0.8)
    npc(-1.0, -1.0, Z2)


# =========================================================================================================================
# #92 STONECUTTER'S HOUSE: a rough-cut stone front of big proud blocks, a two-storey stone bay under a cross gable, a low side
# gable over the rest, a chisel sign and dressed blocks by the door; inside the cutting floor: blocks on trestles, a
# half-carved knight, a bench of chisels, a grindstone.
# =========================================================================================================================
def stonecutter():
    begin("R92_Stonecutter", 92, 9292)
    MT, Z2, Z3 = 14.0, 14.6, 19.0
    X0, Y0, X1, Y1 = -10.4, -7.0, 9.7, 8.6
    OUT = rect(X0, Y0, X1, Y1)
    DX = -4.4
    BX0, BX1, BD = 1.2, 8.6, 1.6
    OPEN = [door2((DX, Y0), 5.0, 9.2), win2((X1, -1.0)), win2((X1, 4.4)), win2((-1.2, Y1))]
    RX0, RY0, RX1, RY1 = ground5(OUT, OPEN, MT, "flags", (DX, 5.0), edges=[1, 2, 3])
    rough_front(OUT, OPEN, 1.0, MT)
    party(-1, X0, X1, Y0, Y1, Z2)
    OPEN2 = [win2((DX, Y0), 3.0, Z2 + 1.0, Z2 + 3.4), win2((X1, 1.6), 2.6, Z2 + 1.0, Z2 + 3.4), win2((1.6, Y1), 2.6, Z2 + 1.0, Z2 + 3.4)]
    A.use("Stone_Walls", "Body_Frame")
    hwalls(OUT, OPEN2, Z2 - 0.05, Z3, big=4.0, courses=(2.0, 2.4), colours=LIMED + LIME[:2], edges=[1, 2, 3])
    rough_front(OUT, OPEN2, Z2 - 0.05, Z3)
    curtains_stone(OUT, OPEN2, [NAVY, WINE], 10.0)
    ceiling(X0, Y0, X1, Y1, Z2)
    deck(X0 + 0.8, X1 - 0.8, Y0 + 0.8, Y1 - 0.8, Z3)
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    RISE, OVER = 6.6, 0.8
    groof(cx, cy, Z3 + 0.1, X1 - X0, Y1 - Y0, RISE, "x", OVER, 0.5)
    rch = (Y1 - Y0) / 2 + OVER
    for F in (Face(OUT[1], OUT[2]), Face(OUT[3], OUT[0])):
        gable_wall(F.f, (Y1 - Y0) / 2 + 0.3, Z3 - 0.2, RISE, rch, LIMED[1], 0.9, A.stonework, False)
    chimney_back(-5.0, Y1 - 0.6, FL + 8.6, 24.0)

    # the stone bay and its cross gable
    A.use("Stone_Walls")
    bx, by = (BX0 + BX1) / 2, Y0 - BD
    zl = ground_low([(BX0, by), (BX1, by), (BX1, Y0), (BX0, Y0)]) - 0.6
    A.box(A.stonework, M, (bx, Y0 - BD / 2 + 0.2, (zl + Z3) / 2), (BX1 - BX0 - 0.6, BD + 0.4, Z3 - zl), CORE_C)
    bf = M @ frame(bx, by, 0)
    masonry(bf, -(BX1 - BX0) / 2, (BX1 - BX0) / 2, zl + 0.6, Z3, [(-2.4, 2.4, 3.6, 9.6), (-2.0, 2.0, Z2 + 0.6, Z3 - 0.8)], thick=0.6, big=4.0,
            courses=(2.25, 2.5, 2.75), colours=LIMED + LIME[:2], bevel=0.2, out_max=0.3)
    for s in (-1, 1):
        sf = M @ frame(bx + s * (BX1 - BX0) / 2, Y0 - BD / 2, 0, s * PI / 2)
        masonry(sf, -BD / 2 - 0.3, BD / 2 + 0.3, zl + 0.6, Z3, [(-0.5, 0.5, 4.0, 9.0)], thick=0.6, big=2.2, courses=(2.25, 2.5), colours=LIMED, out_max=0.2)
        A.box(A.glow, sf, (0.0, 0.25, 6.5), (1.0, 0.2, 5.0), GLOW)
    A.box(A.glow, bf, (0, 0.35, 6.6), (4.8, 0.2, 6.0), GLOW)
    A.box(A.glow, bf, (0, 0.35, Z2 + 1.4), (4.0, 0.2, Z3 - Z2 - 2.0), GLOW)
    for x in (-1.2, 1.2):
        A.box(A.R["Body_Frame"], bf, (x, 0.2, 6.6), (0.4, 0.5, 6.0), LIMED[0])
    A.box(A.stonework, bf, (0, -0.1, 3.4), (5.6, 1.2, 0.5), TRIM[0], 0.08)
    A.box(A.stonework, bf, (0, -0.1, Z2 + 0.5), (5.6, 1.2, 0.5), TRIM[1], 0.08)
    CR = 4.6
    groof(bx, (by + cy) / 2, Z3 + 0.1, BX1 - BX0, cy - by, CR, "y", 0.5, 0.5)
    gable_wall(bf, (BX1 - BX0) / 2, Z3 - 0.2, CR, (BX1 - BX0) / 2 + 0.5, LIMED[0], 0.9, A.stonework, False)
    extrude(A.stonework, bf, circle(0, Z3 + 1.6, 0.9, 10), "y", -0.4, 0.2, TRIM[0])
    extrude(A.glow, bf, circle(0, Z3 + 1.6, 0.6, 10), "y", -0.5, -0.35, GLOW)

    Ff = front_frame(OUT)
    stoop(DX, Y0, 6.4, 1.9, (-1,))
    trade_sign5(Ff.f, Ff.lx((-0.8, Y0)), 11.4, "chisel", reach(Y0, 0.4, 1.8))
    runes(Ff.f @ frame(0, -1.1, 0), Ff.lx((DX, Y0)), 13.0, 3.6)
    crystal(A.glow, Ff.f, Ff.lx((DX, Y0)), -1.3, 13.9, 0.3, 0.9)
    for k, (x, y) in enumerate(((-9.0, -8.4), (-7.4, -8.6))):
        stone_block(x, y, G(x, y) - 0.1, 1.8 - 0.4 * k, 1.4, 1.4 - 0.3 * k, 0.2 * k)

    # -- inside: the cutting floor
    statue_rough(5.0, 2.6, FL, PI)
    for k, (x, y) in enumerate(((-8.2, 1.2), (1.0, -4.8))):
        stone_block(x, y, FL, 2.4 - 0.3 * k, 2.0, 1.8 - 0.4 * k, 0.15 * k)
    g, f = workbench(3.6, RY1 - 1.6, 7.0, 2.6, FL, 0.0, False, False, A.piece("Counter"))
    chisel_set(f, -1.6, 0.0, 3.8)
    A.box(A.props, f, (2.2, 0.1, 4.3), (2.0, 1.6, 1.0), LIME[2], 0.1)
    grindstone(-8.0, -3.6, FL, PI / 2)
    for k in range(2):
        A.box(A.R["Body_Interior"], M, (5.4, -4.9 + k * 3.0, FL + 1.3), (2.6, 0.6, 2.6), OAK2)
    A.box(A.props, M, (5.4, -3.4, FL + 2.85), (4.0, 4.6, 0.5), LIME[3], 0.08)
    hearth(IW(-5.0, RY1, 0.0), 6.4, 8.4)
    chair(-6.4, 4.4, PI + 0.4)
    stool(1.2, 4.6, FL)
    crossed_swords(IW(RX0, 3.0, PI / 2), 0.0, FL + 7.6, 0.8)
    chandelier(0.0, 0.0, 9.8, 13.2, 2.2, 6)
    npc(-1.0, 3.6)
    npc(3.2, -2.0)
    npc(-6.6, 0.4)


# =========================================================================================================================
# #93 WOOL-MERCHANT'S HOUSE: stone below, a half-timbered storey and a gable to the lane with a loft door in the gable and a
# hoist beam above it, a bale on the rope; a timber outside stair up the free side to the counting-house door. Inside the
# wool floor (bales, scales, counter, bolts), a stair to the merchant's bedroom and counting desk (full).
# =========================================================================================================================
def woolmerchant():
    begin("R93_WoolMerchant", 93, 9393)
    MT, Z2, Z3 = 14.0, 14.6, 22.2
    X0, Y0, X1, Y1 = -12.4, -8.4, 9.0, 9.4
    OUT = rect(X0, Y0, X1, Y1)
    DX = -2.0
    OPEN = [door2((DX, Y0), 5.4, 9.2), win2((-8.4, Y0), 4.2), win2((4.6, Y0), 4.2), win2((1.2, Y1))]
    RX0, RY0, RX1, RY1 = ground5(OUT, OPEN, MT, "planks", (DX, 5.4))
    party(-1, X0, X1, Y0, Y1, Z2)
    BAYS = {0: "xwbwx", 1: "bwxo", 2: "xbwbx", 3: "xbx"}
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, SHUT["brown"], False)
    curtains_timber((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, [WINE, GOLD, NAVY])
    HOLE = (RX0, RX0 + 4.4, -1.0, RY1)
    ceiling(X0, Y0, X1, Y1, Z2, [HOLE], (RY0, RY1))
    deck(X0 + 0.8, X1 - 0.8, Y0 + 0.8, Y1 - 0.8, Z3)
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    RISE, OVER = 9.4, 0.6
    groof(cx, cy, Z3, X1 - X0, Y1 - Y0, RISE, "y", OVER, 0.5)
    rch = (X1 - X0) / 2 + OVER
    gf = M @ frame(cx, Y0, 0, 0.0)
    gable_wall(gf, (X1 - X0) / 2, Z3, RISE, rch, PLASTERS[1])
    gable_wall(M @ frame(cx, Y1, 0, PI), (X1 - X0) / 2, Z3, RISE, rch, PLASTERS[0], win=(0.0, Z3 + 2.4, 2.8, 2.6))
    door_closed(gf, 0.0, Z3 + 0.5, 3.4, 4.6, OAK2)
    hoist(cx, Y0, Z3 + 7.0, 1.9, 2.2, True)
    chimney_back(-3.4, Y1 - 0.6, FL + 9.0, 30.0)

    # the timber outside stair up the free side to the counting-house door
    SX = X1 + 2.3
    zg = G(SX, -10.2)
    timber_flight(SX, -10.2, 5.0, zg, Z2, 3.0)
    g = A.R["Body_Frame"]
    A.box(g, M, (SX, (5.0 + Y1 + 0.4) / 2, Z2 - 0.25), (3.0, Y1 + 0.4 - 5.0, 0.5), OAK2)
    for y in (5.4, Y1):
        lo = G(SX + 1.2, y) - 0.6
        A.box(g, M, (SX + 1.2, y, (lo + Z2 - 0.5) / 2), (0.6, 0.6, Z2 - 0.5 - lo), OAK)
    railing([(SX + 1.3, 5.0), (SX + 1.3, Y1 + 0.2)], Z2, g)
    F1 = Face(OUT[1], OUT[2])
    door_closed(F1.f, F1.lx((X1, Y0 + 3.5 * (Y1 - Y0) / 4)), Z2 + 0.3, 3.0, 6.2, NAVY)

    Ff = front_frame(OUT)
    stoop(DX, Y0, 6.8, 1.9, (-1,))
    trade_sign5(Ff.f, Ff.lx((2.0, Y0)), 11.6, "wool", reach(Y0, 0.6, 2.2))
    runes(Ff.f @ frame(0, -0.9, 0), Ff.lx((DX, Y0)), 13.0, 3.8)
    wall_mana(Ff.f, Ff.lx((7.6, Y0)), 7.4, reach(Y0, 0.8, 2.2))
    for k, (x, y, z) in enumerate(((6.6, -9.6, 0.0), (6.0, -9.7, 1.5), (-10.6, -9.6, 0.0))):
        wool_bale(M, x, y, G(x, y) - 0.1 + z, 2.2, 1.6, 1.5, 0.2 * k)
    for x in (-8.4, 4.6):
        flowerbox(Ff.f, Ff.lx((x, Y0)), 3.9, 3.4)

    # -- ground floor: the wool floor
    for k, (x, y, z) in enumerate(((6.7, 5.4, 0.0), (6.7, 3.0, 0.0), (6.7, 4.2, 1.6), (6.7, 0.6, 0.0))):
        wool_bale(M, x, y, FL + z, 2.6, 2.0, 1.6, 0.05 * k)
    g, f = counter(3.6, -3.8, 6.0, 2.4, FL, 0.0, 3.8)
    A.box(A.props, f, (-1.6, 0.0, 4.9), (0.2, 0.2, 2.2), GOLD)
    A.box(A.props, f, (-1.6, 0.0, 6.0), (2.6, 0.2, 0.2), GOLD)
    for s in (-1, 1):
        A.tube(A.props, f, -1.6 + s * 1.2, 0.0, 4.6, 4.75, 0.55, 0.6, GOLD, 10)
    A.box(A.props, f, (1.6, 0.0, 3.95), (1.8, 1.2, 0.3), WINE)
    bolts(IW(5.4, RY1, 0.0), 0.0, 3.4, FL + 1.0, 3, 1.3, 2.2)
    hearth(IW(-3.4, RY1, 0.0), 6.2, 8.4, FL, 2.2, False)
    dtable(-4.6, 3.6, 4.4, 3.0, 0.0, FL, 3.4, True, False, LINEN)
    chair(-4.6, 1.4, PI)
    chair(-2.0, 3.6, -PI / 2)
    stair(RX0 + 2.1, RY1 - 11.4, 11.4, FL, Z2, 4.0, 0.0, rail=1)
    railing([(RX0 + 4.4, 4.6), (RX0 + 4.4, -1.0), (RX0 + 0.2, -1.0)], Z2)
    crossed_swords(IW(RX1, -2.6, -PI / 2), 0.0, FL + 7.6, 0.9, GOLD)
    chandelier(-1.0, 0.6, 9.8, 13.2, 2.4, 8)
    npc(3.0, -1.6)
    npc(-3.6, 1.2)
    # -- upstairs: the counting desk and the merchant's bed
    g, f = dtable(1.6, RY0 + 2.0, 5.4, 2.6, 0.0, Z2, 3.4, True)
    A.box(A.props, f, (-0.8, 0.0, 3.47), (2.6, 1.8, 0.1), PAPER)
    for k in range(3):
        A.tube(A.props, f, 1.6 + 0.4 * k, 0.3, 3.4, 3.6 + 0.2 * k, 0.35, 0.35, GOLD, 8)
    chair(1.6, RY0 + 4.0, 0.0, Z2)
    bed(4.4, RY1 - 4.2, 0.0, Z2, True, WINE, True)
    chest(4.4, 1.6, 0.0, Z2, 3.4, WINE, True)
    wardrobe(IW(RX1, -1.0, -PI / 2), 0.0, 4.0, 6.4, 1.8, Z2)
    for k in range(3):
        wool_bale(M, 0.8 + k * 0.3, RY1 - 1.4, Z2 + 1.5 * k, 2.4, 1.8, 1.5, 0.1 * k)
    rug(0.0, 1.4, 7.0, 4.4, WINE, GOLD, Z2)
    mana_lantern(M, 0.0, 1.0, Z3 - 1.2, 0.8)
    npc(1.6, RY0 + 0.0 + 4.6, Z2)


# =========================================================================================================================
# #94 MANA-LAMP KEEPER'S HOUSE: stone below, a deep jettied timber storey with a row of lamp globes hung under it, a gable
# to the lane, a tall rack of crystal lamp globes by the door glowing teal; inside the lamp workshop: globes on racks,
# crates of crystals, the filling bench.
# =========================================================================================================================
def lampkeeper():
    begin("R94_LampKeeper", 94, 9494)
    MT, Z2, Z3 = 14.0, 14.6, 21.4
    X0, Y0, X1, Y1 = -9.75, -7.4, 10.4, 8.75
    OUT = rect(X0, Y0, X1, Y1)
    DX = 3.0
    OPEN = [door2((DX, Y0), 5.0, 9.2), win2((-4.6, Y0), 4.4, 3.6, 8.2), win2((X0, 2.0)), win2((-4.0, Y1)), win2((6.4, Y1))]
    RX0, RY0, RX1, RY1 = ground5(OUT, OPEN, MT, "planks", (DX, 5.0))
    party(1, X0, X1, Y0, Y1, Z2, 0.35)
    JY = Y0 - 1.0
    BAYS = {0: "xsxsx", 1: "xbx", 2: "bswsb", 3: "bsxsb"}
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, JY, X1, Y1), Z2, Z3 - Z2, BAYS, SHUT["teal"], False)
    curtains_timber((X0, JY, X1, Y1), Z2, Z3 - Z2, BAYS, [TEAL_SH, NAVY])
    jetty(X0 + 0.7, X1 - 0.7, Y0 - 0.3, Z2, 5)
    ceiling(X0, Y0, X1, Y1, Z2)
    cx, cy = (X0 + X1) / 2, (JY + Y1) / 2
    RISE, OVER = 7.4, 0.5
    groof(cx, cy, Z3, X1 - X0, Y1 - JY, RISE, "y", OVER, 0.4)
    rch = (X1 - X0) / 2 + OVER
    gfm = M @ frame(cx, JY, 0, 0.0)
    gable_wall(gfm, (X1 - X0) / 2, Z3, RISE, rch, PLASTERS[0], win=(0.0, Z3 + 2.3, 2.6, 2.8))
    gable_wall(M @ frame(cx, Y1, 0, PI), (X1 - X0) / 2, Z3, RISE, rch, PLASTERS[1])
    for s in (-1, 1):
        A.box(A.props, gfm, (s * 1.6, -0.6, Z3 + 2.3), (0.5, 0.1, 2.8), TEAL_SH)
    crystal(A.glow, M, cx, JY - 0.6, Z3 + RISE - 0.4, 0.35, 1.2)
    chimney_back(0.6, Y1 - 0.6, FL + 8.6, 27.0)
    # lamp globes hung under the jetty
    for k in range(5):
        x = X0 + 1.6 + k * (X1 - X0 - 3.2) / 4
        if abs(x - DX) < 1.0:
            continue
        A.box(A.props, M, (x, JY + 0.5, Z2 - 1.0), (0.12, 0.12, 1.6), IRON)
        lamp_globe(A.glow, M, x, JY + 0.5, Z2 - 3.2, 0.5, (MANA, MANA2)[k % 2])

    Ff = front_frame(OUT)
    stoop(DX, Y0, 6.4, 1.9, (1,))
    globe_rack(-6.2, -8.9, G(-6.2, -8.9) - 0.05, 0.0, 5.0, 6.2, 2, 4)
    trade_sign5(Ff.f, Ff.lx((DX - 3.4, Y0)), 11.2, "lamp", reach(Y0, 0.5, 1.8))
    runes(Ff.f @ frame(0, -0.9, 0), Ff.lx((DX, Y0)), 13.0, 3.4)
    flowerbox(Ff.f, Ff.lx((-4.6, Y0)), 4.0, 3.6)

    # -- inside: the lamp workshop
    g, f = workbench(-4.6, -4.4, 6.4, 2.4, FL, PI, False, False, A.piece("Counter"))
    for k in range(3):
        lamp_globe(A.glow, f, -2.2 + k * 2.2, 0.1, 3.8, 0.45, (MANA, MANA2, MANA)[k])
    crystal_cluster(A.glow, f, 2.6, 0.3, 3.8, 4, 0.8)
    stool(-4.6, -2.2, FL)
    for k in range(2):
        A.crate(M @ frame(-7.4, 5.8 - k * 2.6, FL), 0, 0, 2.2, 0.0)
        crystal_cluster(A.glow, M, -7.4, 5.8 - k * 2.6, FL + 2.3, 4, 1.0)
    globe_rack(RX1 - 1.2, 1.6, FL, PI / 2, 5.6, 8.4, 3, 4)
    g, f = counter(3.6, 2.2, 5.0, 2.4, FL, PI, 3.8)
    for k in range(3):
        lamp_globe(A.glow, f, -1.6 + k * 1.6, 0.0, 3.8, 0.35, MANA2)
    jars(IW(RX0, -3.4, PI / 2), 0.0, 5.0, FL + 5.4, 1.2, [TEAL_SH, LINEN, GOLD], 3)
    hearth(IW(0.6, RY1, 0.0), 6.2, 8.4)
    armchair(-3.0, 4.4, PI - 0.4, FL, TEAL_SH)
    crossed_swords(IW(RX0, 5.6, PI / 2), 0.0, FL + 7.6, 0.8, TEAL_SH)
    chandelier(0.0, 0.0, 9.8, 13.2, 2.2, 6)
    npc(-4.6, -1.2)
    npc(3.6, 4.2)
    npc(0.0, -3.0)


# =========================================================================================================================
# #95 PIE-SELLER'S HOUSE: stone below with a serving hatch, its fold-down board of pies and a propped flap, a half-timbered
# storey with a long balcony, a half-hipped roof, an iron steam vent from the oven; inside the bake-oven, the kneading
# table, flour sacks, a shelf of pies, two tables for customers.
# =========================================================================================================================
def pieseller():
    begin("R95_PieSeller", 95, 9595)
    MT, Z2, Z3 = 14.0, 14.6, 21.8
    X0, Y0, X1, Y1 = -12.4, -8.2, 11.8, 9.4
    OUT = rect(X0, Y0, X1, Y1)
    DX = 3.6
    HX = -5.4
    OPEN = [door2((DX, Y0), 5.0, 9.2), win2((HX, Y0), 5.6, 4.0, 7.6, 1.2), win2((9.0, Y0), 3.0), win2((X1, -2.0)), win2((X1, 4.6)),
            win2((-2.4, Y1)), win2((3.0, Y1))]
    RX0, RY0, RX1, RY1 = ground5(OUT, OPEN, MT, "flags", (DX, 5.0))
    party(-1, X0, X1, Y0, Y1, Z2)
    BAYS = {0: "bwwxwwb", 1: "xwbx", 2: "xbwbx", 3: "xbx"}
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, SHUT["red"], False)
    curtains_timber((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, [LINEN, WINE, GOLD])
    ceiling(X0, Y0, X1, Y1, Z2)
    deck(X0 + 0.8, X1 - 0.8, Y0 + 0.8, Y1 - 0.8, Z3)
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    RISE, T0 = 7.4, 0.6
    half_hip(cx, cy, Z3 + 0.1, X1 - X0 + 1.4, Y1 - Y0 + 1.8, RISE, T0)
    half_hip_ends(cx, cy, (X1 - X0) / 2, Z3, Z3 + 0.1, RISE, Y1 - Y0 + 1.8, T0, PLASTERS[0])
    shed_dormer(-4.0, Y0 + 1.0, Z3 + 0.8, 5.2, 4.6, 3.6, 1.0)
    chimney_back(-7.0, Y1 - 0.6, FL + 9.0, 28.8)
    steam_vent(8.4, 5.4, Z3 + 1.5, Z3 + RISE - 0.8)

    # the long balcony across the timbered front
    balcony(-10.6, 10.0, Y0, 2.0, Z2 + 0.3, 6)
    for x in (-8.6, -2.0, 6.0):
        planter(x, Y0 - 1.2, Z2 + 0.3, 2.2, 0.8, True, 0.0, 0.8)
    washing_line((-10.0, Y0 - 1.6), (-4.0, Y0 - 1.6), Z2 + 4.4, 3, 0.4, [LINEN, WINE, LINEN])

    # the serving hatch: a fold-down board of pies, the upper flap propped open, a little bell
    Ff = front_frame(OUT)
    hx = Ff.lx((HX, Y0))
    stall_board(Ff.f, hx, 3.9, 5.4, "pies", 1.4)
    fl = Ff.f @ frame(hx, -0.4, 8.9) @ Matrix.Rotation(-0.9, 4, "X")
    A.box(A.R["Body_Frame"], fl, (0, -1.3, 0), (6.2, 2.6, 0.3), OAK2)
    for s in (-1, 1):
        A.box(A.props, fl, (s * 2.6, -1.3, 0.2), (0.3, 2.3, 0.12), IRON)
        A.beam(Ff.f, (hx + s * 2.6, -0.4, 5.6), (hx + s * 2.6, -1.85, 7.6), 0.2, 0.2, IRON, (1, 0, 0), A.props)
    A.box(A.props, Ff.f, (hx + 3.6, -0.6, 8.6), (0.2, 0.8, 0.2), IRON)
    A.tube(A.props, Ff.f, hx + 3.6, -1.0, 7.6, 8.4, 0.4, 0.2, GOLD, 8)
    stoop(DX, Y0, 6.4, 1.9, (1,))
    trade_sign5(Ff.f, Ff.lx((DX - 3.4, Y0)), 11.4, "pie", reach(Y0, 0.6, 2.2))
    runes(Ff.f @ frame(0, -0.9, 0), Ff.lx((DX, Y0)), 13.0, 3.4)
    wall_mana(Ff.f, Ff.lx((DX + 3.0, Y0)), 7.4, reach(Y0, 0.8, 2.2))
    flowerbox(Ff.f, Ff.lx((9.0, Y0)), 3.9, 2.6)
    A.barrel(M @ frame(-10.6, -9.6, G(-10.6, -9.6) - 0.1), 0, 0, 1.0, 2.6, 0.0)
    sack(M, -9.2, -9.8, G(-9.2, -9.8) - 0.1, 1.0, LINEN)

    # -- inside: the oven, the kneading table, flour, pies, tables for customers
    g, f = counter(HX, -4.2, 6.0, 2.4, FL, PI, 3.8)
    for k in range(5):
        pie(f, -2.4 + k * 1.2, 0.2, 3.8, 0.5)
    kiln(RX1 - 2.6, RY1 - 2.6, FL, 2.0, 4.0)
    A.use("Stone_Base")
    A.box(A.stonework, M, (RX1 - 2.6, RY1 - 2.6, FL + 0.15), (4.8, 4.8, 0.3), LIMED[1], 0.06)
    g, f = workbench(1.8, RY1 - 1.6, 6.4, 2.6, FL, 0.0, False, False, A.piece("Counter"))
    for k in range(3):
        A.props.blob(f @ Vector((-2.0 + k * 1.8, 0.0, 4.2)), 0.6, CRUST[1], 0.6)
    A.tube(A.props, f @ frame(1.8, -0.4, 4.1) @ Matrix.Rotation(PI / 2, 4, "Y"), 0, 0, -1.2, 1.2, 0.25, 0.25, LIGHTWOOD, 8)
    for k in range(3):
        sack(M, RX1 - 1.2, -1.4 + k * 1.6, FL, 1.1, LINEN)
    shelf(IW(RX0, 0.6, PI / 2), 0.0, 6.0, FL + 3.0, 3, 1.4, 2.0, "none")
    for k in range(3):
        for j in range(5):
            pie(IW(RX0, 0.6, PI / 2), -2.4 + j * 1.2, -0.7, FL + 3.13 + k * 2.0, 0.45)
    for x, y in ((-4.6, 2.6), (-1.0, -1.2)):
        dtable(x, y, 3.0, 3.0, 0.0, FL, 3.4, True, True, (WINE if x < 0 else NAVY))
        chair(x - 2.2, y, -PI / 2)
        chair(x + 2.2, y, PI / 2)
    hearth(IW(-7.0, RY1, 0.0), 6.4, 8.6)
    crossed_swords(IW(RX0, 6.0, PI / 2), 0.0, FL + 8.0, 0.8, WINE)
    chandelier(-1.0, 0.6, 9.8, 13.2, 2.4, 8)
    npc(HX, -6.3)
    npc(1.8, RY1 - 3.6)
    npc(-4.6, 0.4)


# =========================================================================================================================
# #96 BASKET-WEAVER'S HOUSE: stone below, a low timbered knee storey under a steep gable to the lane, baskets stacked to the
# eaves against the free side and by the door, baskets hung under the gable; inside willow bundles, the weaving bench, a
# soaking trough, shelves of finished baskets.
# =========================================================================================================================
def basketweaver():
    begin("R96_BasketWeaver", 96, 9696)
    MT, Z2, Z3 = 14.0, 14.6, 16.8
    X0, Y0, X1, Y1 = -10.9, -7.4, 11.4, 8.65
    OUT = rect(X0, Y0, X1, Y1)
    DX = 0.6
    OPEN = [door2((DX, Y0), 5.0, 9.2), win2((-5.6, Y0), 3.8), win2((6.8, Y0), 3.8), win2((X0, 2.0)), win2((-7.0, Y1))]
    RX0, RY0, RX1, RY1 = ground5(OUT, OPEN, MT, "planks", (DX, 5.0))
    party(1, X0, X1, Y0, Y1, Z2)
    BAYS = {0: "bxsxb", 1: "xx", 2: "bxsxb", 3: "xx"}
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, None, False)
    ceiling(X0, Y0, X1, Y1, Z2)
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    RISE, OVER = 10.0, 0.6
    groof(cx, cy, Z3, X1 - X0, Y1 - Y0, RISE, "y", OVER, 0.6)
    rch = (X1 - X0) / 2 + OVER
    gfm = M @ frame(cx, Y0, 0, 0.0)
    gable_wall(gfm, (X1 - X0) / 2, Z3, RISE, rch, PLASTERS[0], win=(0.0, Z3 + 2.8, 4.0, 3.6))
    gable_wall(M @ frame(cx, Y1, 0, PI), (X1 - X0) / 2, Z3, RISE, rch, PLASTERS[1], win=(0.0, Z3 + 2.6, 3.0, 3.0))
    for s in (-1, 1):
        A.box(A.props, gfm, (s * 2.7, -0.45, Z3 + 2.8), (1.2, 0.1, 3.6), hexc(CITY_GREEN_ROOF[1]))
    for k in range(5):
        x = -6.0 + k * 3.0
        A.box(A.props, gfm, (x, -0.6, Z3 + 0.9 + 0.8 * (k % 2)), (0.2, 0.8, 0.2), IRON)
        basket(gfm @ frame(0, 0, 0), x, -1.3, Z3 - 0.5 + 0.8 * (k % 2), 0.7, 0.9, WILLOW[k % 3], True)
    chimney_back(4.4, Y1 - 0.6, FL + 8.6, 25.0)

    Ff = front_frame(OUT)
    stoop(DX, Y0, 6.4, 1.9, (-1,))
    trade_sign5(Ff.f, Ff.lx((DX + 3.8, Y0)), 11.4, "basket", reach(Y0, 0.5, 1.8))
    runes(Ff.f @ frame(0, -0.9, 0), Ff.lx((DX, Y0)), 13.0, 3.4)
    for x, top in ((-9.2, 8.8), (-7.6, 6.6), (8.6, 6.4), (10.3, 8.6)):
        basket_stack(x, -8.6, G(x, -8.6) - 0.05, top, 0.95)
    straw_bundle(5.4, -9.2, G(5.4, -9.2) - 0.05, 0.0, 3.0, 0.55)
    straw_bundle(5.6, -9.0, G(5.4, -9.2) + 1.0, 0.2, 2.6, 0.5)

    # -- inside: willow bundles, the weaving bench, the soaking trough, shelves of baskets
    g, f = workbench(-4.6, -4.2, 6.4, 2.6, FL, PI, False, False, A.piece("Counter"))
    basket(f, -1.6, 0.0, 3.8, 1.0, 0.9, WILLOW[0])
    basket(f, 1.4, 0.2, 3.8, 0.8, 0.6, WILLOW[2], True)
    stool(-4.6, -2.0, FL)
    trough(-7.2, 3.8, 5.0, 2.4, FL, PI / 2)
    A.box(A.props, M, (-7.2, 3.8, FL + 2.3), (1.8, 4.4, 0.1), WATER)
    for k in range(4):
        straw_bundle(RX1 - 1.0, -2.6 + k * 1.3, FL, PI / 2 + 0.05 * k, 4.0, 0.6)
    for k in range(3):
        shelf(IW(-1.0 + k * 0.0, RY1, 0.0), 0.0, 6.0, FL + 1.0 + k * 3.0, 1, 1.6, 2.0, "none")
        for j in range(4):
            basket(IW(-1.0, RY1, 0.0), -2.2 + j * 1.5, -0.8, FL + 1.13 + k * 3.0, 0.6, 1.0 - 0.2 * (j % 2), WILLOW[(j + k) % 3])
    for k in range(3):
        basket_stack(5.2 + 1.8 * k, -4.6 + 0.4 * (k % 2), FL, FL + 4.0 + 1.4 * k, 0.9)
    hearth(IW(4.4, RY1 - 0.0, 0.0), 6.2, 8.4)
    armchair(4.4, 3.8, PI, FL, hexc(CITY_GREEN_ROOF[1]))
    rug(4.4, 2.6, 5.4, 3.4, WINE)
    crossed_swords(IW(RX0, -3.4, PI / 2), 0.0, FL + 7.6, 0.8, hexc(CITY_GREEN_ROOF[1]))
    chandelier(0.0, 0.0, 9.8, 13.2, 2.2, 6)
    npc(-4.6, -1.2)
    npc(1.6, 1.6)
    npc(6.4, -2.0)


HOUSES = (("85", mercenary), ("86", midwife), ("87", archivist), ("88", healer), ("89", jeweller), ("90", fiddler),
          ("91", watchman), ("92", stonecutter), ("93", woolmerchant), ("94", lampkeeper), ("95", pieseller), ("96", basketweaver))
ONLY = next((a[5:].split(",") for a in sys.argv if a.startswith("only=")), [k for k, _ in HOUSES])
FITS = []
for key, fn in HOUSES:
    if key in ONLY:
        fn()
        if "nodefight" not in sys.argv:
            defight(110)
            defight(50)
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
print(f"ROWS5 {_count} meshes, {_total} triangles, per house {_per}, fit {sum(FITS)}/{len(FITS)} pass")
