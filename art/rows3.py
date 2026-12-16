"""Density pass job 3, Tanners Lane west, in TRUE WORLD COORDINATES: one FBX (out/rows3.fbx), insert at the world origin.
Row F, Tanners Row (north side of Tanners Lane, doors face south):
  #63 Crystal-cutter's House  R63_CrystalCutter_*  stone and half timber, half-hipped roof, a front balcony, crystals glowing on every sill (full)
  #64 Washerwoman's House     R64_Washerwoman_*    steep timbered gable to the lane, a washing line between the gable windows, wash tub at the door
  #65 Minstrel's House        R65_Minstrel_*       all stone, hipped roof, a round corner turret with a teal cone, a balcony with a lute on the wall
  #66 Mapmaker's House        R66_Mapmaker_*       crow-stepped stone gable to the lane, a round attic window, a painted map shutter, a vellum lean-to (full)
  #67 Toymaker's House        R67_Toymaker_*       low side gable with two wall dormers, bright shutters, carved toys on the sills
Row H, Potters Row (south side of Tanners Lane, doors face north, ends at Tanners Well):
  #72 Broom-maker's House     R72_Broommaker_*     steep jettied gable to the lane, a thatched porch hood, brooms by the door, a potter's kiln (full)
  #73 Clockmaker's House      R73_Clockmaker_*     hipped roof, an octagonal corner turret with a teal spire, a clock gablet over the door (full)
  #74 Candle-dipper's House   R74_CandleDipper_*   side gable between two crow-stepped stone gables, wax-dripped shutters, a candle rack
  #75 Cartwright's House      R75_Cartwright_*     side gable with two shed dormers, a wide timber cart gate, a spare wheel on the wall
  #76 Embroiderer's House     R76_Embroiderer_*    cross gable over a timber oriel bay, an embroidered banner from the bay
Trades of the lane in the yards: tanning vats, hide and vellum racks (Tanners Row), pots, a kiln and pot stacks (Potters Row).
Colours come only from city_palette.py. Local frame of each: origin at the plot centre on the plot floor (density_plots.json),
front door towards local -Y; ground floor FL = 1.5 over the plot floor. Party walls: each house builds half of a stone link
wall out to the shared plot line, so the terrace closes with no gap to fall into.
Mesh groups (each rolls over to a new mesh before 15000 triangles):
  <B>_Stone_*  <B>_Body_*              collide    walls, plinths, floors, steps, linings, stairs, lofts, frames
  <B>_Roof*, <B>_Props*, <B>_Glow*     no collide
  <B>_Seat_<n>  <B>_Bed_<n>  <B>_Counter_<n>  <B>_NPC_<n> (0.5 stud markers, no collide)"""
import sys

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\craft_lib.py").read(), globals())
exec(open(ART + r"\craft_props.py").read(), globals())
exec(open(ART + r"\craft_build.py").read(), globals())
exec(open(ART + r"\housesa_lib.py").read(), globals())
exec(open(ART + r"\rows3_lib.py").read(), globals())


def trade_sign(f, x, z, kind, reach=3.6):
    """A hanging board on an iron bracket out of a wall frame f (-Y out) with the trade's emblem on both faces."""
    p = A.props
    A.box(p, f, (x, -0.4, z + 0.2), (0.6, 0.8, 1.8), IRON)
    A.beam(f, (x, -0.5, z + 1.0), (x, -reach - 0.4, z + 1.0), 0.3, 0.3, IRON, (1, 0, 0), p)
    A.beam(f, (x, -0.5, z - 0.6), (x, -reach + 0.6, z + 0.9), 0.2, 0.2, IRON, (1, 0, 0), p)
    for dy in (-1.2, -reach + 0.2):
        A.box(p, f, (x, dy, z + 0.45), (0.1, 0.1, 1.0), IRON)
    bf = f @ frame(x, -reach / 2 - 0.5, z - 1.2) @ Matrix.Rotation(PI / 2, 4, "Z")
    A.box(p, bf, (0, 0, 0), (reach - 0.6, 0.35, 2.4), OAK2, 0.06)
    A.box(p, bf, (0, 0, 1.25), (reach - 0.3, 0.45, 0.2), GOLD)
    for s in (-1, 1):
        g = bf @ frame(0, s * 0.24, 0)
        if kind == "crystal":
            crystal(A.glow, g, 0, 0, 0, 0.45, 1.6)
        elif kind == "shirt":
            A.box(p, g, (0, 0, -0.1), (1.2, 0.1, 1.3), LINEN)
            A.box(p, g, (0, 0, 0.45), (2.0, 0.1, 0.4), LINEN)
        elif kind == "lute":
            extrude(p, g, circle(0, -0.3, 0.55, 10), "y", -0.05, 0.05, LIGHTWOOD)
            A.box(p, g, (0.0, 0, 0.55), (0.22, 0.1, 1.1), OAK)
        elif kind == "map":
            map_board(g @ frame(0, 0.05 * s, 0), 0, 0, 1.8, 1.6)
        elif kind == "horse":
            toy_figure(g, 0, 0, -0.9, 1.1, WINE, 1)
        elif kind == "broom":
            A.box(p, g, (0, 0, 0.3), (0.15, 0.1, 1.6), LIGHTWOOD, 0.0, Matrix.Rotation(0.5, 3, "Y"))
            A.box(p, g, (-0.45, 0, -0.55), (0.6, 0.1, 0.8), STRAW[0], 0.0, Matrix.Rotation(0.5, 3, "Y"))
        elif kind == "clock":
            extrude(p, g, circle(0, 0, 0.8, 12), "y", -0.06, 0.06, hexc(CITY_PLASTER[0]))
            A.box(p, g, (0.2, 0.08 * s, 0.2), (0.1, 0.06, 0.6), NAVY, 0.0, Matrix.Rotation(-0.8, 3, "Y"))
        elif kind == "candle":
            A.box(p, g, (0, 0, -0.2), (0.5, 0.1, 1.4), WAX[0])
            A.box(A.glow, g, (0, 0, 0.75), (0.25, 0.1, 0.45), GOLD)
        elif kind == "wheel":
            cart_wheel(g, 0, 0, 0, 0.85, 8, "y")
        else:
            A.box(p, g, (0, 0, 0), (0.12, 0.1, 1.8), BLADE, 0.0, Matrix.Rotation(0.7, 3, "Y"))
            A.box(p, g, (-0.3, 0, 0.1), (0.9, 0.1, 0.12), WINE, 0.0, Matrix.Rotation(-0.4, 3, "Y"))


def toy_shelf(f, x, L, z0, levels=3, gap=2.4, depth=1.3):
    """Open shelves of carved toys on a wall frame (-Y into the room)."""
    b = A.R["Body_Interior"]
    for k in range(levels):
        z = z0 + k * gap
        A.box(b, f, (x, -depth / 2, z), (L, depth, 0.25), OAK2)
        n = int(L / 1.1)
        for j in range(n):
            toy_figure(f, x - L / 2 + 0.6 + j * (L - 1.2) / max(1, n - 1), -depth / 2, z + 0.13, 0.9, CLOTHS[(j + k) % 5], (j + k) % 3)
    for s in (-1, 1):
        A.box(b, f, (x + s * (L / 2 + 0.15), -depth / 2, z0 + (levels - 1) * gap / 2 + 0.2), (0.3, depth, (levels - 1) * gap + 1.2), OAK)


def front_frame(OUT):
    return Face(OUT[0], OUT[1])


def sill_crystals(F, OPEN, n=3):
    """Mana crystal clusters glowing on the sills of the front windows (the crystal-cutter's sign)."""
    for o in OPEN:
        pt, kind, w, sill, spring, rad = o
        if kind == "win" and on_seg(pt, F.a, F.b):
            for k in range(n):
                crystal_cluster(A.glow, F.f, F.lx(pt) - w / 3 + k * w / 3, -1.05, sill + 0.02, 3, 0.9)


# =========================================================================================================================
# #63 CRYSTAL-CUTTER'S HOUSE: coursed stone below, half-timbered plaster above under a half-hipped roof, a balcony on
# carved brackets over the door, mana crystals glowing on every sill; inside a lapidary workshop and a crystal display,
# a fireside, a kitchen, a stair to the bedroom. Tanners Row trade: a tanning vat with a hide by the steps.
# =========================================================================================================================
def crystal_cutter():
    begin("R63_CrystalCutter", 63, 6363)
    MT, Z2, Z3 = 14.0, 14.6, 23.0
    X0, Y0, X1, Y1 = -13.0, -8.4, 12.3, 9.3
    OUT = rect(X0, Y0, X1, Y1)
    RX0, RY0, RX1, RY1 = X0 + INSET, Y0 + INSET, X1 - INSET, Y1 - INSET
    DX = -0.2
    OPEN = [door2((DX, Y0)), win2((-7.4, Y0)), win2((7.0, Y0)), win2((X1, -3.0)), win2((X1, 5.0)), win2((-5.0, Y1)), win2((6.0, Y1))]
    ground_storey(OUT, OPEN, MT, "planks", (DX, 5.0))
    link(-1, X0, Y0 + 0.8, Y1 - 0.8, Z2)
    A.allow.append((-A.hw - 0.2, X0, Y0 + 0.1, Y1 - 0.1, -50, Z2 + 0.7))
    BAYS = {0: "bwxwb", 1: "xwbwx", 2: "bwxwb"}
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, None, False)
    curtains_timber((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, [NAVY, TEAL_SH, WINE])
    deck(X0 + 0.9, X1 - 0.9, Y0 + 0.9, Y1 - 0.9, Z3)
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    RISE, T0 = 8.4, 0.55
    half_hip(cx, cy, Z3 + 0.1, X1 - X0 + 1.6, Y1 - Y0 + 2.0, RISE, T0)
    half_hip_ends(cx, cy, (X1 - X0) / 2, Z3, Z3 + 0.1, RISE, Y1 - Y0 + 2.0, T0, PLASTERS[1])
    for s in (-1, 1):
        crystal(A.glow, M, cx + s * ((X1 - X0) / 2 + 0.8 - (1 - T0) * (Y1 - Y0 + 2.0) / 2), cy, Z3 + 0.1 + RISE + 0.9, 0.35, 1.2)
    A.tube(A.roof, M, cx, cy, Z3 + RISE + 0.3, Z3 + RISE + 0.9, 0.4, 0.3, GOLD, 8)
    crystal(A.glow, M, cx, cy, Z3 + RISE + 1.5, 0.5, 1.4)

    # the balcony over the door, crystal planters on it, a rune plaque and mana lanterns on the front
    balcony(-4.6, 4.2, Y0, 2.2, Z2 + 0.2, 4)
    for x in (-3.0, 2.6):
        planter(x, Y0 - 1.3, Z2 + 0.2, 2.2, 0.9, True, 0.0, 0.9)
    Ff = front_frame(OUT)
    sill_crystals(Ff, OPEN)
    runes(Ff.f @ frame(0, -0.9, 0), Ff.lx((DX, Y0)), 12.4, 4.0)
    wall_mana(Ff.f, Ff.lx((-4.0, Y0)), 7.2, min(2.6, Y0 - A.lim[2] - 0.8))
    trade_sign(Ff.f, Ff.lx((10.6, Y0)), 11.8, "crystal", min(2.6, Y0 - A.lim[2] - 0.75))
    stoop(DX, Y0, 7.0, 2.2, (-1, 1))
    tan_vat(9.6, -9.7, G(9.6, -9.7) - 0.15, 1.2, 2.4)
    hide_draped(9.6, -9.7, G(9.6, -9.7) + 2.3, 0.3, 2.4, 1.2, HIDE[1])
    planter(-9.6, -9.9, G(-9.6, -9.9) - 0.2, 3.6, 1.2)

    # -- ground floor: crystal display by the door, the lapidary bench under the east front window, a fireside, a kitchen
    hearth(IW(-1.6, RY1, 0.0), 7.0, 9.0)
    chimney_back(-1.6, Y1 - 0.6, FL + 9.0, 31.0)
    armchair(-3.6, 3.4, PI, FL, NAVY)
    armchair(0.6, 3.4, PI, FL, WINE)
    rug(-1.6, 1.6, 7.0, 5.0, TEAL_SH)
    g, f = counter(-4.6, -5.7, 4.0, 2.2, FL, PI, 3.8)
    for k in range(3):
        crystal_cluster(A.glow, f, -1.5 + k * 1.5, 0.2, 3.85, 4, 1.0)
    g, f = workbench(6.6, -5.8, 6.4, 2.6, FL, PI, False, False, A.piece("Counter"))
    for k in range(3):
        crystal_cluster(A.glow, f, -2.0 + k * 1.6, 0.3, 3.8, 3, 0.8)
    A.box(A.props, f, (1.8, -0.2, 3.95), (1.4, 0.9, 0.3), LIME[1])
    grindstone(9.6, -1.4, FL, -PI / 2, A.piece("Counter"))
    stool(6.6, -3.6, FL, 0.0)
    kitchen(IW(RX1, 4.6, -PI / 2), 0.0, 4.6)
    dtable(5.4, 3.4, 3.2, 4.0, 0.0, FL, 3.4, True, False, LINEN)
    for y in (2.4, 4.4):
        chair(3.4, y, PI / 2)
    chair(5.4, 0.8, PI)
    npc(6.6, -2.4)
    npc(-1.0, -3.6)
    # the stair up the party wall, the bedroom above
    HOLE = (RX0, RX0 + 4.4, -1.0, RY1)
    deck(X0 + 1.0, X1 - 1.0, Y0 + 1.0, Y1 - 1.0, Z2, holes=[HOLE], jspan=(RY0, RY1))
    stair(RX0 + 2.1, RY1 - 11.4, 11.4, FL, Z2, 4.0, 0.0, rail=1)
    railing([(RX0 + 4.4, 4.6), (RX0 + 4.4, -1.0), (RX0 + 0.2, -1.0)], Z2)
    chandelier(0.0, 0.0, 9.8, 13.2, 2.2, 6)
    bed(5.0, RY1 - 4.0, 0.0, Z2, True, TEAL_SH, True)
    chest(5.0, 3.0, 0.0, Z2, 3.4, None, True)
    wardrobe(IW(RX1 - 0.4, -3.0, -PI / 2), 0.0, 4.0, 7.0, 1.8, Z2)
    dtable(-4.0, RY0 + 1.6, 4.4, 2.2, 0.0, Z2, 3.4)
    chair(-4.0, RY0 + 3.4, 0.0, Z2)
    crystal_cluster(A.glow, M, -4.0, RY0 + 1.6, Z2 + 3.42, 4, 1.0)
    rug(1.0, -1.0, 7.0, 5.0, NAVY, GOLD, Z2)
    armchair(-1.0, 4.6, PI, Z2, TEAL_SH)
    crossed_swords(IW(-1.6, RY1, 0.0), 0.0, Z2 + 4.6, 0.9)
    mana_lantern(M, 1.0, 0.0, Z3 - 1.2, 0.8)
    npc(1.0, -2.0, Z2)


# =========================================================================================================================
# #64 WASHERWOMAN'S HOUSE: stone below, a steep timbered gable to the lane with two gable windows and a washing line
# strung between them, a wash tub and a basket at the door; inside a wash house: a copper over a fire, tubs, a mangle,
# lines of linen drying overhead, a folding table. Closed upper floor.
# =========================================================================================================================
def washerwoman():
    begin("R64_Washerwoman", 64, 6464)
    MT, Z2, Z3 = 14.0, 14.6, 18.0
    X0, Y0, X1, Y1 = -10.3, -7.8, 11.3, 8.8
    OUT = rect(X0, Y0, X1, Y1)
    RX0, RY0, RX1, RY1 = X0 + INSET, Y0 + INSET, X1 - INSET, Y1 - INSET
    DX = -3.6
    OPEN = [door2((DX, Y0)), win2((3.6, Y0)), win2((8.0, Y0), 3.0), win2((X0, -2.0)), win2((X0, 4.6))]
    ground_storey(OUT, OPEN, MT, "flags", (DX, 5.0), d1=1.0)
    link(1, X1, Y0 + 0.8, Y1 - 0.8, Z2)
    A.allow.append((X1, A.hw + 0.2, Y0 + 0.1, Y1 - 0.1, -50, Z2 + 0.7))
    BAYS = {0: "bxxb", 1: "xbx", 2: "bxxb", 3: "xbx"}
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, None, False)
    deck(X0 + 1.0, X1 - 1.0, Y0 + 1.0, Y1 - 1.0, Z2)
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    RISE = 9.6
    A.roofing(M, cx, cy, Z3, X1 - X0, Y1 - Y0, RISE, TERRA, "y", 0.8, 0.5, PLASTERS[0])
    crystal(A.glow, M, cx, Y0 - 0.2, Z3 - 0.5 + RISE + 0.9, 0.3, 1.2)
    # the street gable: timbering, two windows with curtains, a little round light at the top, the washing line
    gf = M @ frame(cx, Y0, Z3)
    for s in (-1, 1):
        A.beam(gf, (s * (X1 - X0) * 0.42, -0.15, 0.4), (s * 0.6, -0.15, RISE * 0.8), 0.7, 0.5, OAK2)
        A.win(gf, s * 4.6, 3.0, 3.0, 3.6, None, False, 0.15)
        for q in (-1, 1):
            A.box(A.props, gf, (s * 4.6 + q * 0.95, -0.42, 2.9), (0.75, 0.08, 3.2), WINE if s < 0 else NAVY)
        A.box(A.props, gf, (s * 4.6, -0.95, 4.9), (0.3, 1.2, 0.3), IRON)
    A.box(A.body, gf, (0, -0.2, 1.0), (X1 - X0, 0.6, 0.7), OAK)
    extrude(A.body, gf, circle(0, RISE * 0.62, 1.2, 12), "y", -0.7, 0.1, OAK)
    extrude(A.glow, gf, circle(0, RISE * 0.62, 0.8, 12), "y", -0.8, -0.6, GLOW)
    washing_line((cx - 4.6, Y0 - 1.45), (cx + 4.6, Y0 - 1.45), Z3 + 4.85, 6, 0.9)
    washing_line((X0 + 1.0, Y0 - 1.6), (DX - 3.2, Y0 - 1.6), Z2 - 0.5, 3, 0.4, [LINEN, NAVY, LINEN])
    jetty(X0 + 1.0, X1 - 1.0, Y0, Z2, 5)

    Ff = front_frame(OUT)
    stoop(DX, Y0, 7.0, 2.0, (-1, 1))
    wash_tub(5.2, -8.5, G(5.2, -8.5) - 0.1, 1.4)
    A.tube(A.props, M, 8.6, -8.8, G(8.6, -8.8) - 0.1, G(8.6, -8.8) + 1.6, 0.9, 1.1, LIGHTWOOD, 10)
    A.props.blob(W(8.6, -8.8, G(8.6, -8.8) + 1.7), 0.8, LINEN, 0.5)
    A.barrel(M @ frame(-8.8, -9.0, G(-8.8, -9.0) - 0.1), 0, 0, 1.0, 2.6, 0.0)
    wall_mana(Ff.f, Ff.lx((0.4, Y0)), 7.4, min(2.4, Y0 - A.lim[2] - 0.8))
    runes(Ff.f @ frame(0, -0.9, 0), Ff.lx((DX, Y0)), 12.4, 3.6)
    trade_sign(Ff.f, Ff.lx((X1 - 1.2, Y0)), 11.4, "shirt", min(2.4, Y0 - A.lim[2] - 0.9))
    for x in (3.6, 8.0):
        flowerbox(Ff.f, Ff.lx((x, Y0)), 3.9, 3.0)

    # -- inside: the copper on its fire in the back corner, tubs, a mangle, linen drying overhead, a folding table
    hearth(IW(-5.0, RY1, 0.0), 7.0, 9.0, FL, 2.2, False)
    chimney_back(-5.0, Y1 - 0.5, FL + 9.0, 27.2)
    cauldron(-5.0, RY1 - 1.6, FL + 0.3, False)
    A.tube(A.props, M, -5.0, RY1 - 1.6, FL + 2.3, FL + 2.45, 1.2, 1.2, WATER, 12)
    for k, (x, y) in enumerate(((-6.8, 2.0), (-3.0, 2.2), (2.4, 5.2))):
        wash_tub(x, y, FL, 1.3)
    mf = F_(RX1 - 1.6, 3.0, FL, -PI / 2)
    g = A.piece("Counter")
    for s in (-1, 1):
        A.box(g, mf, (s * 1.6, 0, 2.2), (0.5, 1.4, 4.4), OAK)
    for zz in (3.4, 4.3):
        A.tube(g, mf @ frame(0, 0, zz) @ Matrix.Rotation(PI / 2, 4, "Y"), 0, 0, -1.4, 1.4, 0.4, 0.4, LIGHTWOOD, 10)
    A.box(A.props, mf, (2.0, 0, 3.8), (0.3, 0.3, 1.6), IRON)
    dtable(5.6, -4.6, 6.0, 3.0, 0.0, FL, 3.4, True)
    for k in range(4):
        A.box(A.props, M, (3.6 + k * 1.3, -4.6, FL + 3.5 + 0.12 * (k % 2)), (1.1, 2.0, 0.25 + 0.15 * k), (LINEN, hexc(CITY_PLASTER[1]), NAVY, LINEN)[k])
    bolts(IW(RX1, -1.8, -PI / 2), 0.0, 3.6, FL + 1.0, 3, 1.3, 2.4)
    for k in range(3):
        washing_line((RX0 + 0.6, -3.6 + k * 3.4), (RX1 - 3.0, -3.6 + k * 3.4), 11.6, 4, 0.5)
    dtable(-7.6, -3.0, 3.0, 3.0, 0.0, FL, 3.4, True, True)
    chair(-7.6, -5.4, 0.0)
    stool(-5.4, -3.0, FL)
    bench_seat(RX0 + 1.2, 1.6, 4.0, FL, PI / 2, back=True)
    npc(-1.0, -1.4)
    npc(4.0, 2.4)
    npc(-6.0, -1.0)
    chandelier(0.0, 0.0, 9.8, 13.2, 2.0, 6)


# =========================================================================================================================
# #65 MINSTREL'S HOUSE: two storeys of coursed stone, a hipped roof, a round corner turret with a teal cone on the front
# corner, a balcony with a lute hung on the wall beside its window; inside a music room: harp, drums, music stands,
# a little stage, benches for listeners. Tanners Row trade: a hide stretched on a frame in the front yard.
# =========================================================================================================================
def minstrel():
    begin("R65_Minstrel", 65, 6565)
    MT, Z2, Z3 = 14.0, 14.6, 23.2
    X0, Y0, X1, Y1 = -12.0, -8.0, 11.3, 9.3
    OUT = rect(X0, Y0, X1, Y1)
    RX0, RY0, RX1, RY1 = X0 + INSET, Y0 + INSET, X1 - INSET, Y1 - INSET
    DX = 1.2
    OPEN = [door2((DX, Y0)), win2((-4.6, Y0)), win2((5.6, Y0), 3.0), win2((X1, -0.6)), win2((X1, 5.6)), win2((-6.0, Y1)), win2((5.0, Y1))]
    ground_storey(OUT, OPEN, MT, "planks", (DX, 5.0), big=3.8, courses=(1.75, 2.0, 2.25))
    link(-1, X0, Y0 + 0.8, Y1 - 0.8, Z2)
    A.allow.append((-A.hw - 0.2, X0, Y0 + 0.1, Y1 - 0.1, -50, Z2 + 0.7))
    OPEN2 = [win2((-3.6, Y0), 3.4, Z2 + 0.6, Z2 + 5.4), win2((-9.0, Y0), 3.0, Z2 + 2.0, Z2 + 5.4), win2((3.4, Y0), 3.0, Z2 + 2.0, Z2 + 5.4),
             win2((X1, 1.0), 3.0, Z2 + 2.0, Z2 + 5.4), win2((X1, 6.4), 3.0, Z2 + 2.0, Z2 + 5.4), win2((-5.0, Y1), 3.0, Z2 + 2.0, Z2 + 5.4),
             win2((4.0, Y1), 3.0, Z2 + 2.0, Z2 + 5.4)]
    A.use("Stone_Walls", "Body_Frame")
    hwalls(OUT, OPEN2, Z2 - 0.05, Z3, big=5.4, courses=(2.75, 3.0))
    curtains_stone(OUT, OPEN2, [WINE, NAVY, TEAL_SH])
    A.use("Stone_Walls")
    ring(A.stonework, OUT, -0.35, 0.95, Z3, Z3 + 0.55, TRIM)
    deck(X0 + 0.9, X1 - 0.9, Y0 + 0.9, Y1 - 0.9, Z2)
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    hip_roof(cx, cy, Z3 + 0.45, X1 - X0 + 2.0, Y1 - Y0 + 2.0, 7.8)
    chimney_back(-5.6, Y1 - 0.6, FL + 9.0, 32.6)
    # the corner turret
    TX, TY, TR = 9.3, -7.2, 2.4
    A.use("Stone_Base")
    A.tube(A.stonework, M, TX, TY, ground_low([(TX - 3, TY - 3), (TX + 3, TY - 3), (TX + 3, TY + 3), (TX - 3, TY + 3)]) - 0.6, 1.1, TR + 0.5, TR + 0.5, LIMED[0], 16)
    A.use("Stone_Walls")
    round_tower(TX, TY, TR, 1.1, 26.4, [(-PI / 2 - 0.5, 16.0, 20.0), (-0.3, 8.0, 11.5)], 10)
    for a, z0 in ((-PI / 2 - 0.5, 16.0), (-0.3, 8.0)):
        tf = M @ frame(TX + math.cos(a) * (TR + 0.05), TY + math.sin(a) * (TR + 0.05), z0, a + PI / 2)
        A.box(A.glow, tf, (0, 0.3, 1.8), (1.2, 0.3, 3.4), GLOW)
        A.box(A.stonework, tf, (0, -0.2, -0.25), (2.0, 1.0, 0.5), TRIM[1], 0.06)
    A.tube(A.stonework, M, TX, TY, 26.4, 27.0, TR + 0.45, TR + 0.45, TRIM[0], 16)
    A.cone(M, TX, TY, 26.9, TR + 0.25, 5.4, TEAL, 7, 18, False)

    # the balcony with the lute hung beside its tall window
    balcony(-7.0, 0.0, Y0, 2.3, Z2 + 0.3, 4)
    Ff = front_frame(OUT)
    lute(Ff.f @ frame(0, -1.0, 0), Ff.lx((-0.9, Y0)), Z2 + 4.4, 0.9)
    for x in (-6.2, -1.0):
        A.tube(A.props, M, x, Y0 - 1.4, Z2 + 0.3, Z2 + 1.3, 0.55, 0.7, CLAY[1], 8)
        leaf(A.props, W(x, Y0 - 1.4, Z2 + 1.9), 0.7, LEAF[0], 0.9)
    stoop(DX, Y0, 7.0, 2.2, (-1, 1))
    runes(Ff.f @ frame(0, -0.9, 0), Ff.lx((DX, Y0)), 12.4, 4.0)
    wall_mana(Ff.f, Ff.lx((5.6 - 2.8, Y0)), 7.4, min(2.4, Y0 - A.lim[2] - 0.8))
    trade_sign(Ff.f, Ff.lx((-9.6, Y0)), 11.6, "lute", min(2.6, Y0 - A.lim[2] - 0.75))
    hide_rack(-6.6, -9.6, G(-6.6, -9.6) - 0.1, 0.0, 4.4, 5.2, 1)
    A.barrel(M @ frame(-10.2, -9.6, G(-10.2, -9.6) - 0.1), 0, 0, 1.0, 2.6, 0.0)

    # -- inside: the stage in the back corner, harp, drums and stands, benches for listeners, a fireside
    hearth(IW(-5.6, RY1, 0.0), 7.0, 9.0)
    A.use("Stone_Base")
    A.box(A.R["Body_Interior"], M, (5.0, RY1 - 3.2, FL + 0.35), (11.6, 6.4, 0.7), OAK2)
    for k in range(2):
        A.box(A.R["Body_Interior"], M, (5.0, RY1 - 6.4 - 0.6 - k * 0.0, FL + 0.17), (6.0, 1.2, 0.35), LIGHTWOOD)
    harp(8.4, RY1 - 2.4, FL + 0.7, 0.3)
    drum(2.0, RY1 - 1.8, FL + 0.7, 1.0, 1.4, WINE)
    drum(4.2, RY1 - 1.6, FL + 0.7, 0.7, 1.1, NAVY)
    music_stand(5.6, RY1 - 4.2, FL + 0.7, PI)
    music_stand(1.2, RY1 - 4.4, FL + 0.7, PI - 0.3)
    stool(3.0, RY1 - 4.6, FL + 0.7)
    stool(7.0, RY1 - 4.8, FL + 0.7)
    for y in (-2.4, 0.6):
        bench_seat(3.6, y, 7.0, FL, PI, back=True)
    armchair(-7.6, 3.2, PI + 0.4, FL, WINE)
    armchair(-3.6, 3.2, PI - 0.4, FL, TEAL_SH)
    rug(-5.6, 2.2, 7.0, 4.6, WINE)
    lute(IW(RX0, -2.0, PI / 2), 0.0, FL + 6.0, 1.0)
    lute(IW(RX0, 1.6, PI / 2), 0.0, FL + 5.4, 0.8)
    bookcase(IW(RX0, -5.0, PI / 2), 0.0, 3.6, FL, 8.0, 1.2, 4)
    dtable(-7.6, -4.2, 3.0, 3.0, 0.0, FL, 3.4, True, True, NAVY)
    chair(-7.6, -6.2, 0.0)
    chandelier(2.0, 0.0, 9.8, 13.2, 2.4, 8)
    crossed_swords(IW(RX1, 2.6, -PI / 2), 0.0, FL + 7.4, 0.9)
    npc(4.6, RY1 - 3.0, FL + 0.7)
    npc(-2.0, -3.4)
    npc(-5.6, 0.0)


# =========================================================================================================================
# #66 MAPMAKER'S HOUSE: two storeys of stone under a crow-stepped stone gable to the lane with a round attic window, a
# shutter painted with a map, a timber lean-to on the free side where vellum is stretched and maps are pressed; inside a
# map room (great map table, plan chest, globe, scroll racks), a stair to a bedroom and drafting desk upstairs.
# =========================================================================================================================
def mapmaker():
    begin("R66_Mapmaker", 66, 6666)
    MT, Z2, Z3 = 14.0, 14.6, 21.8
    X0, Y0, X1, Y1 = -9.0, -8.4, 14.0, 9.3
    OUT = rect(X0, Y0, X1, Y1)
    RX0, RY0, RX1, RY1 = X0 + INSET, Y0 + INSET, X1 - INSET, Y1 - INSET
    DX = 2.4
    OPEN = [door2((DX, Y0)), win2((-3.6, Y0)), win2((8.6, Y0)), win2((-2.0, Y1)), win2((7.4, Y1))]
    ground_storey(OUT, OPEN, MT, "flags", (DX, 5.0))
    link(1, X1, Y0 + 0.8, Y1 - 0.8, Z2)
    A.allow.append((X1, A.hw + 0.2, Y0 + 0.1, Y1 - 0.1, -50, Z2 + 0.7))
    OPEN2 = [win2((-3.0, Y0), 3.2, Z2 + 1.6, Z2 + 4.6), win2((8.0, Y0), 3.2, Z2 + 1.6, Z2 + 4.6), win2((X0, 2.6), 3.0, Z2 + 1.6, Z2 + 4.6),
             win2((-2.0, Y1), 3.0, Z2 + 1.6, Z2 + 4.6), win2((7.4, Y1), 3.0, Z2 + 1.6, Z2 + 4.6)]
    A.use("Stone_Walls", "Body_Frame")
    hwalls(OUT, OPEN2, Z2 - 0.05, Z3, big=2.6, courses=(1.25, 1.5, 1.75))
    A.use("Stone_Base", "Body_Interior")
    hlinings(OUT, OPEN2, Z2, Z3 - 0.4, wains=False)
    curtains_stone(OUT, OPEN2, [NAVY, hexc(CITY_GREEN_ROOF[0]), WINE])
    deck(X0 + 0.9, X1 - 0.9, Y0 + 0.9, Y1 - 0.9, Z3)
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    RISE, OVER = 8.2, 0.6
    A.gable(M @ frame(cx, cy, 0, PI / 2), 0, 0, Z3 + 0.2, Y1 - Y0, X1 - X0, RISE, TERRA, OVER, -0.5, None, 2.6, False)
    tops = []
    for y, yaw in ((Y0, 0.0), (Y1, PI)):
        f = M @ frame(cx, y, 0, yaw)
        tops.append(gable_wall_stepped(f, X1 - X0, Z3 + 0.2, RISE, (X1 - X0) / 2 + OVER, 4, 0.75, Z3 - 0.3))
    # the round attic window in the street gable, the map shutter on the upper floor
    gf = M @ frame(cx, Y0, 0)
    extrude(A.stonework, gf, circle(0, Z3 + 3.4, 2.0, 18), "y", -0.75, -0.25, TRIM[0])
    extrude(A.glow, gf, circle(0, Z3 + 3.4, 1.45, 18), "y", -0.85, -0.7, GLOW)
    for k in range(4):
        A.box(A.props, gf, (0, -0.95, Z3 + 3.4), (2.9, 0.12, 0.22), OAK, 0.0, Matrix.Rotation(k * PI / 4, 3, "Y"))
    Ff = front_frame(OUT)
    sx = Ff.lx((-3.0, Y0))
    A.box(A.props, Ff.f, (sx - 3.0, -0.9, Z2 + 3.1), (2.1, 0.3, 4.2), OAK2)
    map_board(Ff.f @ frame(0, -1.05, 0), sx - 3.0, Z2 + 3.1, 1.9, 3.9)
    A.box(A.props, Ff.f, (sx + 3.0, -0.9, Z2 + 3.1), (2.1, 0.3, 4.2), OAK2)
    for dz in (-1.2, 1.2):
        A.box(A.props, Ff.f, (sx + 3.0, -1.1, Z2 + 3.1 + dz), (2.2, 0.12, 0.3), IRON)
    chimney_back(8.0, Y1 - 0.6, FL + 9.0, 29.0)

    # the lean-to on the free west side: a tiled pent roof on oak posts over a paved floor
    LX0 = A.lim[0] + 0.6
    A.use("Stone_Base")
    zl = ground_low([(LX0, Y0), (X0, Y0), (X0, Y1), (LX0, Y1)])
    A.box(A.stonework, M, ((LX0 + X0 - 1.1) / 2, cy, (zl - 0.6 + 0.3) / 2), (X0 - 1.1 - LX0, Y1 - Y0 - 0.6, 0.9 - zl), LIMED[0], 0.08)
    flags(A.stonework, LX0 + 0.1, X0 - 1.2, Y0 + 0.4, Y1 - 0.4, 0.35, PAVE, 2.4, 0.3)
    slope_roof(M @ frame(LX0 + 0.1, cy, 0, -PI / 2), Y1 - Y0 + 0.6, X0 - 1.1 - LX0 - 0.1, 9.2, 2.4, TERRA, 2.4)
    for y in (Y0 + 0.8, cy, Y1 - 0.8):
        A.box(A.R["Body_Frame"], M, (LX0 + 0.7, y, (0.35 + 8.6) / 2), (0.8, 0.8, 8.25), OAK)
        A.beam(M, (LX0 + 0.7, y, 6.4), (LX0 + 2.6, y, 8.6), 0.5, 0.5, OAK2, (0, 1, 0), A.R["Body_Frame"])
    A.box(A.R["Body_Frame"], M, (LX0 + 0.7, cy, 8.85), (0.9, Y1 - Y0 - 0.4, 0.6), OAK)
    hide_rack(LX0 + 2.8, Y0 + 4.6, 0.35, PI / 2, 4.0, 5.6, 1)
    g, f = workbench(LX0 + 2.6, 3.6, 4.4, 2.2, 0.35, -PI / 2, False, False, A.piece("Counter"))
    A.box(A.props, f, (0, 0.2, 4.0), (3.0, 1.6, 0.25), LINEN)
    A.box(A.props, f, (0, 0.2, 5.4), (0.4, 0.4, 2.6), IRON)
    A.box(A.props, f, (0, 0.2, 6.7), (3.4, 0.5, 0.4), OAK)
    tan_vat(LX0 + 2.2, Y1 - 2.0, 0.35, 1.0, 2.2, hexc(CITY_TEAL_DARK[1]))

    # -- ground floor: the map room
    stoop(DX, Y0, 7.0, 2.2, (-1, 1))
    runes(Ff.f @ frame(0, -0.9, 0), Ff.lx((DX, Y0)), 12.4, 4.0)
    wall_mana(Ff.f, Ff.lx((-0.8, Y0)), 7.4, min(2.4, Y0 - A.lim[2] - 0.8))
    trade_sign(Ff.f, Ff.lx((12.2, Y0)), 11.6, "map", min(2.4, Y0 - A.lim[2] - 0.75))
    flowerbox(Ff.f, Ff.lx((8.6, Y0)), 3.9, 3.0)
    g, f = dtable(4.0, 0.4, 8.0, 4.6, 0.0, FL, 3.4, True)
    map_board(f @ frame(0, 0, 3.45) @ Matrix.Rotation(-PI / 2, 4, "X"), -1.2, 0.0, 4.6, 3.4)
    map_board(f @ frame(0, 0, 3.5) @ Matrix.Rotation(-PI / 2, 4, "X"), 2.0, 0.6, 2.6, 2.4)
    for x in (1.2, 4.0, 6.8):
        chair(x, -2.8, PI)
    globe(9.6, 3.4, FL, 1.0)
    bookcase(IW(RX1, -1.0, -PI / 2), 0.0, 6.0, FL, 9.0, 1.3, 5)
    chest(9.2, -5.2, PI, FL, 4.0, None)
    hearth(IW(8.0, RY1, 0.0), 7.0, 9.0)
    armchair(6.0, 4.4, PI, FL, NAVY)
    crossed_swords(IW(RX1, 4.6, -PI / 2), 0.0, FL + 7.6, 0.9, WINE)
    npc(4.0, -4.2)
    npc(-1.4, 3.4)
    # the stair up the west wall, the bedroom and drafting room above
    HOLE = (RX0, RX0 + 4.4, -1.0, RY1)
    deck(X0 + 1.0, X1 - 1.0, Y0 + 1.0, Y1 - 1.0, Z2, holes=[HOLE], jspan=(RY0, RY1))
    stair(RX0 + 2.1, RY1 - 11.4, 11.4, FL, Z2, 4.0, 0.0, rail=1)
    railing([(RX0 + 4.4, 4.6), (RX0 + 4.4, -1.0), (RX0 + 0.2, -1.0)], Z2)
    chandelier(4.0, 0.4, 9.8, 13.2, 2.4, 8)
    bed(6.0, RY1 - 4.0, 0.0, Z2, True, NAVY, False)
    chest(6.0, 3.0, 0.0, Z2, 3.4)
    wardrobe(IW(RX1, -3.6, -PI / 2), 0.0, 4.0, 7.0, 1.8, Z2)
    g, f = dtable(1.6, RY0 + 1.8, 5.0, 2.6, 0.0, Z2, 3.6, True)
    A.box(A.props, f, (0, 0, 3.62), (3.6, 1.8, 0.06), hexc(CITY_PLASTER[1]))
    chair(1.6, RY0 + 3.8, 0.0, Z2)
    map_board(IW(10.0, RY0, PI), 0.0, Z2 + 4.0, 4.0, 3.0)
    rug(3.0, 0.0, 6.0, 4.0, hexc(CITY_GREEN_ROOF[0]), GOLD, Z2)
    mana_lantern(M, 3.0, 0.0, Z3 - 1.2, 0.8)
    npc(3.0, -2.6, Z2)


# =========================================================================================================================
# #67 TOYMAKER'S HOUSE: a low stone house under a side gable with two timbered wall dormers, bright shutters in teal, wine
# and gold, carved wooden soldiers, knights and mages standing on the sills; inside a toy shop and workbench.
# =========================================================================================================================
def toymaker():
    begin("R67_Toymaker", 67, 6767)
    MT, Z2, Z3 = 14.0, 14.6, 17.4
    X0, Y0, X1, Y1 = -10.3, -7.8, 10.3, 8.8
    OUT = rect(X0, Y0, X1, Y1)
    RX0, RY0, RX1, RY1 = X0 + INSET, Y0 + INSET, X1 - INSET, Y1 - INSET
    DX = 0.0
    OPEN = [door2((DX, Y0)), win2((-6.0, Y0), 3.6), win2((6.0, Y0), 3.6), win2((X0, -1.6)), win2((X0, 4.6)), win2((X1, -1.6)), win2((X1, 4.6))]
    ground_storey(OUT, OPEN, MT, "planks", (DX, 5.0), d1=1.0)
    BAYS = {0: "bxxxxb", 1: "xbx", 2: "bxxxxb", 3: "xbx"}
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, None, False)
    deck(X0 + 1.0, X1 - 1.0, Y0 + 1.0, Y1 - 1.0, Z2)
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    RISE = 7.4
    A.roofing(M, cx, cy, Z3, X1 - X0, Y1 - Y0, RISE, TERRA, "x", 0.8, 0.4, PLASTERS[1])
    Ff = front_frame(OUT)
    BRIGHT = [TEAL_SH, WINE, GOLD]
    for k, x in enumerate((-5.4, 5.4)):
        A.dormer(M, x, Y0 + 0.4, Z3 - 1.6, TERRA)
        shutters(M @ frame(x, Y0 - 0.3, 0), 0, Z3 + 0.4, 3.2, 3.2, [BRIGHT[k], BRIGHT[k + 1]], False, -0.3, 1.1)
        toy_figure(M, x - 0.9, Y0 - 0.95, Z3 - 1.3, 0.9, BRIGHT[k], 0)
        toy_figure(M, x + 0.9, Y0 - 0.95, Z3 - 1.3, 0.9, BRIGHT[2 - k], 2)
    chimney_back(-4.6, Y1 - 0.5, FL + 8.6, 25.0)
    # ground windows: bright shutters and carved toys on the sills
    for k, (x, kinds) in enumerate(((-6.0, (0, 1, 2, 0)), (6.0, (2, 0, 1, 2)))):
        shutters(Ff.f, Ff.lx((x, Y0)), 6.75, 3.6, 5.6, [BRIGHT[k], BRIGHT[(k + 2) % 3]], False, -0.95)
        for j, kind in enumerate(kinds):
            toy_figure(Ff.f, Ff.lx((x, Y0)) - 1.5 + j * 1.0, -1.1, 4.5 - 0.02, 1.0, CLOTHS[(j + k) % 5], kind)
    stoop(DX, Y0, 7.0, 2.0, (-1, 1))
    runes(Ff.f @ frame(0, -0.9, 0), Ff.lx((DX, Y0)), 12.4, 4.0)
    wall_mana(Ff.f, Ff.lx((-3.2, Y0)), 7.2, min(2.2, Y0 - A.lim[2] - 0.8))
    trade_sign(Ff.f, Ff.lx((3.4, Y0)), 11.6, "horse", min(2.4, Y0 - A.lim[2] - 0.75))
    rocking_horse(-8.6, -8.4, G(-8.6, -8.4) - 0.05, 0.15)
    A.crate(M @ frame(8.8, -9.0, G(8.8, -9.0) - 0.1), 0, 0, 1.8, 0.0)
    hide_draped(8.8, -9.0, G(8.8, -9.0) + 1.75, 0.0, 2.0, 0.8, HIDE[2])

    # -- inside: the toy shop at the front, the workbench at the back, a fireside corner
    g, f = counter(-5.2, -2.4, 6.0, 2.4, FL, 0.0, 3.8)
    for j in range(5):
        toy_figure(f, -2.4 + j * 1.2, 0.0, 3.82, 1.1, CLOTHS[j], j % 3)
    toy_shelf(IW(RX0, -1.0, PI / 2), 0.0, 7.0, FL + 1.0, 3)
    toy_shelf(IW(-4.8, RY0, PI), 0.0, 4.4, FL + 1.2, 2)
    rocking_horse(6.8, -3.4, FL, -0.5)
    g, f = workbench(5.0, RY1 - 1.5, 6.0, 2.6, FL, 0.0, True, True, A.piece("Counter"))
    toy_figure(f, -2.0, 0.6, 3.8, 1.2, LIGHTWOOD, 1)
    stool(5.0, RY1 - 3.6, FL)
    hearth(IW(-4.6, RY1, 0.0), 6.6, 8.6)
    armchair(-4.6, 3.0, PI, FL, TEAL_SH)
    rug(-4.6, 2.2, 5.4, 4.0, WINE)
    toy_shelf(IW(RX1, 2.6, -PI / 2), 0.0, 4.4, FL + 1.0, 3)
    chest(8.2, -5.0, PI, FL, 3.2, TEAL_SH)
    chandelier(0.0, 0.0, 9.8, 13.2, 2.0, 6)
    crossed_swords(IW(RX1, -3.2, -PI / 2), 0.0, FL + 7.4, 0.8, TEAL_SH)
    npc(-4.6, -4.4)
    npc(2.0, 2.0)


# =========================================================================================================================
# #72 BROOM-MAKER'S HOUSE: stone below, a jettied half-timbered storey and a steep gable to the lane, a thatched hood over
# the door, brooms leaning by it, straw in bundles; a potter's kiln and pot stacks in the yard (Potters Row). Inside a
# broom workshop and a fireside, a stair to the bedroom.
# =========================================================================================================================
def broommaker():
    begin("R72_Broommaker", 72, 7272)
    MT, Z2, Z3 = 14.0, 14.6, 21.0
    X0, Y0, X1, Y1 = -11.3, -8.2, 11.6, 9.3
    OUT = rect(X0, Y0, X1, Y1)
    RX0, RY0, RX1, RY1 = X0 + INSET, Y0 + INSET, X1 - INSET, Y1 - INSET
    DX = 0.0
    OPEN = [door2((DX, Y0), 5.0, 7.8), win2((-6.6, Y0)), win2((6.6, Y0)), win2((X0, -2.0)), win2((-4.0, Y1)), win2((4.0, Y1))]
    ground_storey(OUT, OPEN, MT, "planks", (DX, 5.0))
    JY = Y0 - 0.8
    BAYS = {0: "bwxwb", 1: "xwbx", 2: "bwxwb", 3: "xbwx"}
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, JY, X1, Y1), Z2, Z3 - Z2, BAYS, None, True)
    curtains_timber((X0, JY, X1, Y1), Z2, Z3 - Z2, BAYS, [WINE, hexc(CITY_GREEN_ROOF[1]), NAVY])
    jetty(X0 + 0.8, -4.0, Y0, Z2, 3)
    jetty(4.0, X1 - 0.8, Y0, Z2, 3)
    deck(X0 + 0.9, X1 - 0.9, JY + 0.9, Y1 - 0.9, Z3)
    cx, cy = (X0 + X1) / 2, (JY + Y1) / 2
    RISE = 9.2
    A.roofing(M, cx, cy, Z3, X1 - X0, Y1 - JY, RISE, TERRA, "y", 0.8, 0.5, PLASTERS[0])
    A.gable_front(M, cx, JY, Z3, X1 - X0, RISE, 1)
    crystal(A.glow, M, cx, JY - 0.6, Z3 + RISE - 0.2, 0.35, 1.2)
    chimney_back(5.0, Y1 - 0.6, FL + 9.0, 28.8)

    Ff = front_frame(OUT)
    thatch_hood(DX, Y0, 11.0, 7.6, 2.2, 1.4)
    stoop(DX, Y0, 7.0, 2.2, (-1, 1))
    runes(Ff.f @ frame(0, -0.9, 0), Ff.lx((DX, Y0)), 10.2, 3.6)
    for k in range(4):
        for s in (-1, 1):
            x = s * (4.8 + 0.7 * k)
            broom(x, Y0 - 1.0 - 0.1 * (k % 2), G(x, Y0 - 1.0), 0.15 * (k - 1.5), 0.2, 5.0 + 0.3 * (k % 2))
    straw_bundle(-8.8, -9.8, G(-8.8, -9.8) - 0.05, 0.1)
    straw_bundle(-8.4, -9.6, G(-8.8, -9.8) + 0.95, -0.2)
    wall_mana(Ff.f, Ff.lx((-9.6, Y0)), 7.0, min(2.2, Y0 - A.lim[2] - 0.8))
    trade_sign(Ff.f, Ff.lx((9.4, Y0)), 11.0, "broom", min(2.4, Y0 - A.lim[2] - 0.75))
    kiln(-10.6, -9.2, G(-10.6, -9.2) - 0.1, 1.4, 3.4)
    pot_stack(9.0, -8.8, G(9.0, -8.8) - 0.05, 4, 1.0)

    # -- ground floor: broom bench and straw at the front, a rack of finished brooms, a fireside, a kitchen
    g, f = workbench(-6.4, -4.6, 6.4, 2.6, FL, PI, False, False, A.piece("Counter"))
    for k in range(4):
        straw_bundle(-8.6 + k * 1.4, -4.6, FL + 3.8, PI / 2 + 0.1 * k, 2.2, 0.4)
    stool(-6.4, -2.4, FL)
    for k in range(2):
        straw_bundle(RX0 + 1.0, -2.0 + k * 1.3, FL + 0.0, 0.0, 3.0, 0.6)
    A.box(A.R["Body_Interior"], M, (RX0 + 0.6, 4.0, FL + 7.0), (0.6, 6.0, 0.5), OAK)
    for k in range(5):
        broom(RX0 + 1.0, 1.6 + k * 1.2, FL, PI / 2, 0.12, 5.4)
    hearth(IW(5.0, RY1, 0.0), 7.0, 9.0)
    armchair(3.0, 4.2, PI, FL, WINE)
    armchair(7.0, 4.2, PI, FL, NAVY)
    rug(5.0, 2.8, 6.0, 4.4, NAVY)
    kitchen(IW(-4.0, RY1, 0.0), 0.0, 6.0)
    dtable(-3.0, 1.6, 4.2, 3.0, 0.0, FL, 3.4, True, False, LINEN)
    chair(-5.6, 1.6, -PI / 2)
    chair(-3.0, -0.4, PI)
    npc(0.0, -3.6)
    npc(-6.4, -1.0)
    # the stair along the east wall, the bedroom above
    HOLE = (RX1 - 4.4, RX1, -1.0, RY1)
    deck(X0 + 1.0, X1 - 1.0, Y0 + 1.0, Y1 - 1.0, Z2, holes=[HOLE], jspan=(RY0, RY1))
    stair(RX1 - 2.1, RY1 - 11.4, 11.4, FL, Z2, 4.0, 0.0, rail=-1)
    railing([(RX1 - 4.4, 4.6), (RX1 - 4.4, -1.0), (RX1 - 0.2, -1.0)], Z2)
    chandelier(-1.0, 0.0, 9.8, 13.2, 2.2, 6)
    bed(-5.0, RY1 - 4.0, 0.0, Z2, True, hexc(CITY_GREEN_ROOF[1]), False)
    chest(-5.0, 3.0, 0.0, Z2, 3.4)
    wardrobe(IW(RX0, -3.6, PI / 2), 0.0, 4.0, 7.0, 1.8, Z2)
    bed(0.8, RY1 - 4.0, 0.0, Z2, False, WINE, False)
    for k in range(3):
        broom(-9.0 + k * 0.8, JY + 2.0, Z2, PI, 0.15, 4.8)
    dtable(2.0, JY + 2.6, 3.6, 2.4, 0.0, Z2, 3.4, True)
    chair(2.0, JY + 4.6, 0.0, Z2)
    rug(-2.0, -1.0, 6.0, 4.0, WINE, GOLD, Z2)
    crossed_swords(IW(-1.6, RY1, 0.0), 0.0, Z2 + 4.4, 0.8)
    mana_lantern(M, -2.0, 0.0, Z3 - 1.2, 0.8)
    npc(-2.0, -2.6, Z2)


# =========================================================================================================================
# #73 CLOCKMAKER'S HOUSE: stone below, a plastered and timbered storey above under a hipped roof, an octagonal turret on
# the free front corner with a teal spire, and over the door a gablet carrying a great clock face; inside a clock shop
# (long-case clocks, a wall of clocks, a bench of gears), a stair to the bedroom and a repair desk.
# =========================================================================================================================
def clockmaker():
    begin("R73_Clockmaker", 73, 7373)
    MT, Z2, Z3 = 14.0, 14.6, 23.0
    X0, Y0, X1, Y1 = -12.3, -8.0, 13.0, 9.3
    OUT = rect(X0, Y0, X1, Y1)
    RX0, RY0, RX1, RY1 = X0 + INSET, Y0 + INSET, X1 - INSET, Y1 - INSET
    DX = 1.6
    OPEN = [door2((DX, Y0)), win2((-4.2, Y0)), win2((7.6, Y0)), win2((X0, 2.4)), win2((X0, 6.2)), win2((-5.0, Y1)), win2((6.0, Y1))]
    ground_storey(OUT, OPEN, MT, "flags", (DX, 5.0))
    link(1, X1, Y0 + 0.8, Y1 - 0.8, Z2)
    A.allow.append((X1, A.hw + 0.2, Y0 + 0.1, Y1 - 0.1, -50, Z2 + 0.7))
    BAYS = {0: "wxswxw", 2: "wxswxw", 3: "xwxwx"}
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, SHUT["teal"], False)
    curtains_timber((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, [NAVY, WINE, TEAL_SH])
    deck(X0 + 0.9, X1 - 0.9, Y0 + 0.9, Y1 - 0.9, Z3)
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    hip_roof(cx, cy, Z3 + 0.2, X1 - X0 + 2.0, Y1 - Y0 + 2.0, 7.6)
    chimney_back(5.6, Y1 - 0.6, FL + 9.0, 32.0)
    # the clock gablet over the door
    A.use("Stone_Walls", "Body_Frame")
    GX = DX
    A.box(A.body, M, (GX, Y0 + 1.6, Z3 + 1.6), (7.0, 3.6, 3.6), PLASTERS[1])
    for s in (-1, 1):
        A.box(A.R["Body_Frame"], M, (GX + s * 3.3, Y0 - 0.3, Z3 + 1.6), (0.7, 0.7, 3.6), OAK)
    A.roofing(M, GX, Y0 + 1.6, Z3 + 3.2, 7.0, 3.8, 3.6, TERRA, "y", 0.5, 0.4, PLASTERS[1])
    clock_face(M @ frame(GX, Y0 - 0.3, 0), 0, Z3 + 3.4, 1.7, -0.15)
    # the octagonal corner turret
    TX, TY, TR = -10.3, -7.25, 2.4
    A.use("Stone_Base")
    A.tube(A.stonework, M, TX, TY, ground_low([(TX - 3, TY - 3), (TX + 3, TY - 3), (TX + 3, TY + 3), (TX - 3, TY + 3)]) - 0.6, 1.1, TR + 0.5, TR + 0.5, LIMED[1], 8)
    A.use("Stone_Walls")
    round_tower(TX, TY, TR, 1.1, 26.0, [(-PI / 2 + 0.4, 15.6, 19.6), (PI + 0.3, 7.6, 11.0)], 8)
    for a, z0 in ((-PI / 2 + 0.4, 15.6), (PI + 0.3, 7.6)):
        tf = M @ frame(TX + math.cos(a) * (TR + 0.05), TY + math.sin(a) * (TR + 0.05), z0, a + PI / 2)
        A.box(A.glow, tf, (0, 0.3, 1.8), (1.1, 0.3, 3.2), GLOW)
    A.tube(A.stonework, M, TX, TY, 26.0, 26.6, TR + 0.5, TR + 0.5, TRIM[1], 8)
    A.cone(M, TX, TY, 26.5, TR + 0.3, 5.6, TEAL, 6, 8, False)

    Ff = front_frame(OUT)
    stoop(DX, Y0, 7.0, 2.2, (-1, 1))
    runes(Ff.f @ frame(0, -0.9, 0), Ff.lx((DX, Y0)), 12.4, 4.0)
    wall_mana(Ff.f, Ff.lx((-1.6, Y0)), 7.4, min(2.4, Y0 - A.lim[2] - 0.8))
    wall_mana(Ff.f, Ff.lx((4.8, Y0)), 7.4, min(2.4, Y0 - A.lim[2] - 0.8))
    trade_sign(Ff.f, Ff.lx((10.8, Y0)), 11.6, "clock", min(2.4, Y0 - A.lim[2] - 0.75))
    for x in (-4.2, 7.6):
        flowerbox(Ff.f, Ff.lx((x, Y0)), 3.9, 3.0)
    pot(-6.8, -9.4, G(-6.8, -9.4) - 0.05, 0.9, 2.4, CLAY[0])
    pot(-5.2, -9.6, G(-5.2, -9.6) - 0.05, 0.6, 1.6, CLAY[3])
    pot(9.4, -9.4, G(9.4, -9.4) - 0.05, 0.8, 2.0, CLAY[2])

    # -- ground floor: the clock shop
    g, f = counter(-4.0, -2.0, 6.4, 2.4, FL, 0.0, 3.8)
    for k in range(3):
        A.box(A.props, f, (-2.2 + k * 2.2, 0.2, 4.6), (1.4, 0.9, 1.6), OAK2)
        clock_face(f @ frame(0, -0.3, 0), -2.2 + k * 2.2, 4.7, 0.5, -0.15)
    for k in range(2):
        longcase_clock(IW(RX0, -3.6 + k * 3.0, PI / 2), 0.0)
    for k in range(5):
        wall_clock(IW(-1.0 + k * 2.4, RY1, 0.0), 0.0, FL + 7.6 + 0.8 * (k % 2), 0.6 + 0.15 * (k % 3))
    g, f = workbench(6.4, -4.8, 6.4, 2.6, FL, PI, True, False, A.piece("Counter"))
    gears(f, -1.4, 0.2, 3.82, 5)
    A.box(A.props, f, (1.8, 0.2, 4.3), (1.0, 1.0, 1.0), OAK2)
    stool(6.4, -2.6, FL)
    hearth(IW(5.6, RY1, 0.0), 7.0, 9.0)
    armchair(5.6, 4.0, PI, FL, NAVY)
    rug(4.0, 2.4, 7.0, 4.0, WINE)
    npc(-4.0, -4.4)
    npc(6.4, -2.0)
    # the stair along the party wall, the bedroom above
    HOLE = (RX1 - 4.4, RX1, -1.0, RY1)
    deck(X0 + 1.0, X1 - 1.0, Y0 + 1.0, Y1 - 1.0, Z2, holes=[HOLE], jspan=(RY0, RY1))
    stair(RX1 - 2.1, RY1 - 11.4, 11.4, FL, Z2, 4.0, 0.0, rail=-1)
    railing([(RX1 - 4.4, 4.6), (RX1 - 4.4, -1.0), (RX1 - 0.2, -1.0)], Z2)
    chandelier(-1.0, 0.4, 9.8, 13.2, 2.4, 8)
    bed(-4.6, RY1 - 4.0, 0.0, Z2, True, NAVY, True)
    chest(-4.6, 3.0, 0.0, Z2, 3.4)
    wardrobe(IW(RX0, -3.0, PI / 2), 0.0, 4.0, 7.0, 1.8, Z2)
    g, f = dtable(2.6, RY0 + 1.8, 5.0, 2.6, 0.0, Z2, 3.4, True)
    gears(f, -1.2, 0.0, 3.42, 4)
    chair(2.6, RY0 + 3.8, 0.0, Z2)
    longcase_clock(IW(1.6, RY1, 0.0), 0.0, Z2)
    rug(0.0, -0.6, 6.0, 4.0, TEAL_SH, GOLD, Z2)
    crossed_swords(IW(RX0, 3.6, PI / 2), 0.0, Z2 + 4.4, 0.8)
    mana_lantern(M, 0.0, 0.0, Z3 - 1.2, 0.8)
    npc(0.0, -2.6, Z2)


# =========================================================================================================================
# #74 CANDLE-DIPPER'S HOUSE: a low stone house and a timbered knee storey under a side gable held between two crow-stepped
# stone gables, wax running down the shutters, a rack of drying candles by the door; inside dipping vats, a candle wheel
# hanging from the beams, shelves of lit candles.
# =========================================================================================================================
def candle_dipper():
    begin("R74_CandleDipper", 74, 7474)
    MT, Z2, Z3 = 14.0, 14.6, 17.6
    X0, Y0, X1, Y1 = -10.45, -7.8, 9.95, 8.8
    OUT = rect(X0, Y0, X1, Y1)
    RX0, RY0, RX1, RY1 = X0 + INSET, Y0 + INSET, X1 - INSET, Y1 - INSET
    DX = 0.0
    OPEN = [door2((DX, Y0)), win2((-6.4, Y0), 3.2), win2((5.6, Y0), 3.2)]
    ground_storey(OUT, OPEN, MT, "flags", (DX, 5.0), d1=0.9, qp=0.8, bo=0.85)
    link(-1, X0, Y0 + 0.8, Y1 - 0.8, Z2)
    A.allow.append((-A.hw - 0.2, X0, Y0 + 0.1, Y1 - 0.1, -50, Z2 + 0.7))
    BAYS = {0: "bxsxb", 2: "bxsxb"}
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, None, False, True, (1, 3))
    deck(X0 + 1.0, X1 - 1.0, Y0 + 1.0, Y1 - 1.0, Z2)
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    RISE, OVER = 7.2, 0.8
    A.gable(M, cx, cy, Z3, X1 - X0, Y1 - Y0, RISE, TERRA, OVER, -0.5, None, 2.6, False)
    for x, yaw in ((X1, PI / 2), (X0, -PI / 2)):
        f = M @ frame(x, cy, 0, yaw)
        gable_wall_stepped(f, Y1 - Y0, Z3, RISE, (Y1 - Y0) / 2 + OVER, 4, 0.7, Z2 - 0.4)
    chimney_back(5.6, Y1 - 0.6, FL + 8.6, 24.6)

    Ff = front_frame(OUT)
    for x in (-6.4, 5.6):
        shutters(Ff.f, Ff.lx((x, Y0)), 6.75, 3.2, 5.6, [OAK2, LIGHTWOOD], True, -0.95)
    stoop(DX, Y0, 7.0, 2.0, (-1, 1))
    runes(Ff.f @ frame(0, -0.9, 0), Ff.lx((DX, Y0)), 12.4, 4.0)
    wall_mana(Ff.f, Ff.lx((-3.2, Y0)), 7.4, min(2.2, Y0 - A.lim[2] - 0.8))
    trade_sign(Ff.f, Ff.lx((2.8, Y0)), 11.4, "candle", min(2.4, Y0 - A.lim[2] - 0.75))
    candle_rack(7.2, -9.0, G(7.2, -9.0) - 0.05, 0.0, 3.6, 4.6, 2)
    pot(-8.8, -9.2, G(-8.8, -9.2) - 0.05, 0.7, 1.8, CLAY[4])
    for k in range(3):
        candle(A.props, M, -8.8 + 0.3 * (k - 1), -9.2, G(-8.8, -9.2) + 1.7, 0.8, 0.12, True)

    # -- inside: dipping vats on the hearth side, the candle wheel, shelves of lit candles, the counter
    hearth(IW(5.6, RY1, 0.0), 6.6, 8.6, FL, 2.2, False)
    for x in (2.6, 7.8):
        dip_vat(x, 3.6, FL, 1.0)
    candle_wheel(5.2, 2.0, 12.6, 2.2, 8)
    g, f = counter(-5.6, -3.0, 4.6, 2.4, FL, 0.0, 3.8)
    for k in range(7):
        candle(A.props, f, -2.0 + k * 0.65, 0.3 - 0.4 * (k % 2), 3.82, 0.8 + 0.3 * (k % 3), 0.16, k % 2 == 0)
    sf = IW(RX0, 1.6, PI / 2)
    b = A.R["Body_Interior"]
    for k in range(4):
        z = FL + 1.2 + k * 2.0
        A.box(b, sf, (0, -0.6, z), (6.4, 1.2, 0.25), OAK2)
        for j in range(11):
            candle(A.props, sf, -2.9 + j * 0.58, -0.6, z + 0.13, 0.7 + 0.25 * ((j + k) % 3), 0.15, (j + k) % 4 == 0)
    for s in (-1, 1):
        A.box(b, sf, (s * 3.35, -0.6, FL + 4.2), (0.3, 1.2, 7.2), OAK)
    dtable(-4.6, 4.6, 3.6, 2.8, 0.0, FL, 3.4, True, True, WINE)
    chair(-4.6, 2.6, PI)
    chair(-2.2, 4.6, -PI / 2)
    for k in range(5):
        candle(A.props, M, -5.6 + k * 0.5, 4.6, FL + 3.42, 0.9, 0.16, True)
    npc(-4.6, -5.0)
    npc(4.4, -1.0)
    chandelier(-1.0, -1.6, 9.8, 13.2, 2.0, 6)
    crossed_swords(IW(RX1, -3.6, -PI / 2), 0.0, FL + 7.4, 0.8, WINE)


# =========================================================================================================================
# #75 CARTWRIGHT'S HOUSE: stone below with a wide timber cart gate, a half-timbered storey under a side gable with two shed
# dormers, a spare wheel hung on the wall; inside a cart being built on trestles, a wheel on its jig, timber racks.
# =========================================================================================================================
def cartwright():
    begin("R75_Cartwright", 75, 7575)
    MT, Z2, Z3 = 14.0, 14.6, 22.4
    X0, Y0, X1, Y1 = -11.3, -8.4, 12.4, 9.3
    OUT = rect(X0, Y0, X1, Y1)
    RX0, RY0, RX1, RY1 = X0 + INSET, Y0 + INSET, X1 - INSET, Y1 - INSET
    GX, GW, GH = -2.0, 8.0, 10.4
    cxm = (X0 + X1) / 2
    OPEN = [win2((-8.6, Y0)), win2((6.4, Y0), 3.2), win2((X0, -1.0)), win2((X0, 5.0)), win2((-5.0, Y1)), win2((6.0, Y1))]
    gate = (GX - cxm - GW / 2, GX - cxm + GW / 2, 1.0, GH)
    ground_storey(OUT, OPEN, MT, "flags", None, extra={0: [gate]}, extra_in={0: [gate]})
    link(1, X1, Y0 + 0.8, Y1 - 0.8, Z2)
    A.allow.append((X1, A.hw + 0.2, Y0 + 0.1, Y1 - 0.1, -50, Z2 + 0.7))
    # the gate: oak posts and a great lintel, two plank leaves folded back inside, a threshold of flags
    b = A.R["Body_Frame"]
    for s in (-1, 1):
        A.box(b, M, (GX + s * (GW / 2 + 0.35), Y0 - 0.1, (1.0 + GH) / 2), (0.9, 1.6, GH - 1.0), OAK)
        A.beam(M, (GX + s * (GW / 2 + 0.2), Y0 - 0.6, GH - 2.6), (GX + s * (GW / 2 - 1.4), Y0 - 0.6, GH - 0.3), 0.5, 0.5, OAK2, (0, -1, 0), b)
    A.box(b, M, (GX, Y0 - 0.15, GH + 0.6), (GW + 2.4, 1.7, 1.2), OAK)
    A.box(A.props, M, (GX, Y0 - 1.05, GH + 0.6), (GW - 1.0, 0.12, 0.6), GOLD)
    threshold(GX, Y0, GW)
    for s in (-1, 1):
        cxl = GX + s * (GW / 2 - 0.2)
        A.box(A.R["Body_Interior"], M, (cxl, RY0 + GW / 4, FL + 4.2), (0.5, GW / 2 - 0.2, 8.4), OAK2)
        for z in (FL + 1.6, FL + 6.8):
            A.box(A.props, M, (cxl - s * 0.32, RY0 + GW / 4, z), (0.12, GW / 2 - 0.6, 0.5), IRON)
        A.beam(M, (cxl - s * 0.32, RY0 + 0.3, FL + 1.8), (cxl - s * 0.32, RY0 + GW / 2 - 0.5, FL + 6.6), 0.4, 0.12, IRON, (s, 0, 0), A.props)
    BAYS = {0: "bwxwxwb", 2: "bwxwb", 3: "xwbwx"}
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, SHUT["red"], True)
    curtains_timber((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, [LINEN, NAVY, hexc(CITY_GREEN_ROOF[1])])
    deck(X0 + 1.0, X1 - 1.0, Y0 + 1.0, Y1 - 1.0, Z2)
    cy = (Y0 + Y1) / 2
    RISE = 7.4
    A.roofing(M, cxm, cy, Z3, X1 - X0, Y1 - Y0, RISE, TERRA, "x", 1.0, 0.4, PLASTERS[0])
    for x in (-6.0, 6.0):
        shed_dormer(x, Y0 + 1.4, Z3 + 1.2, 5.6, 4.6, 3.6, 1.0)
    sword_vane(cxm, cy, Z3 - 0.5 + RISE + 0.4, 0.0, 0.6)
    chimney_back(4.0, Y1 - 0.6, FL + 9.0, 31.0)

    Ff = front_frame(OUT)
    A.use("Stone_Base")
    zt = FL - 0.03
    lo = ground_low([(GX - GW / 2 - 2, Y0 - 4), (GX + GW / 2 + 2, Y0 - 4), (GX + GW / 2 + 2, Y0), (GX - GW / 2 - 2, Y0)])
    for k in range(3):
        top = zt - k * (zt - G(GX, Y0 - 2.4)) / 3
        A.box(A.stonework, M, (GX, Y0 - 0.4 - k * 0.7, (top + lo - 0.9) / 2), (GW + 1.0, 0.8 + 0.6 * (k == 0), top - lo + 0.9), (TRIM[1], LIMED[0], TRIM[0])[k], 0.1)
    cart_wheel(Ff.f, Ff.lx((10.2, Y0)), -1.35, 6.8, 1.8, 10, "y")
    cart_wheel(Ff.f, Ff.lx((-10.4, Y0)), -1.35, G(-10.4, Y0 - 1.4) + 1.55, 1.5, 8, "y", LIGHTWOOD)
    wall_mana(Ff.f, Ff.lx((3.4, Y0)), 7.4, min(2.4, Y0 - A.lim[2] - 0.8))
    trade_sign(Ff.f, Ff.lx((10.4, Y0)), 11.6, "wheel", min(2.4, Y0 - A.lim[2] - 0.75))
    runes(Ff.f @ frame(0, -0.95, 0), Ff.lx((GX, Y0)), GH + 1.75, 5.0)
    pot_stack(9.4, -9.6, G(9.4, -9.6) - 0.05, 3, 0.9)
    logs(M @ frame(-9.6, -9.6, G(-9.6, -9.6) - 0.1), 0, 0, 7, 2.6, 0.42)

    # -- inside: the cart on trestles, a wheel on its jig, a rack of spokes and felloes, the fireside at the back
    cart(-2.0, 2.2, FL, -PI / 2, 6.0, 3.6, 0)
    jf = F_(6.4, -1.0, FL)
    A.box(A.piece("Counter"), jf, (0, 0, 1.2), (1.2, 1.2, 2.4), OAK)
    cart_wheel(jf, 0, 0, 2.6, 2.2, 10, "z")
    A.box(A.props, jf, (0, 0, 3.0), (0.3, 0.3, 1.0), IRON)
    g, f = workbench(6.6, -5.0, 6.6, 2.6, FL, PI, True, True, A.piece("Counter"))
    rf = IW(RX0, -2.0, PI / 2)
    for y in (-2.4, 0.0, 2.4):
        A.box(A.R["Body_Interior"], rf, (y, -0.9, FL + 4.6), (0.5, 1.6, 9.2), OAK)
    for z in (FL + 2.0, FL + 4.6, FL + 7.2):
        A.box(A.R["Body_Interior"], rf, (0, -0.9, z), (5.6, 1.8, 0.35), OAK2)
        for k in range(6):
            A.box(A.props, rf, (0, -0.4 - k * 0.24, z + 0.32 + 0.02 * k), (5.2 - 0.3 * (k % 3), 0.2, 0.3), (LIGHTWOOD, OAK2, TIMBER)[k % 3])
    logs(F_(-8.4, 5.4, FL, PI / 2), 0, 0, 9, 3.2, 0.5)
    hearth(IW(4.0, RY1, 0.0), 7.0, 9.0)
    armchair(4.0, 4.2, PI, FL, WINE)
    dtable(9.2, 3.8, 2.8, 3.4, 0.0, FL, 3.4, True, True, LINEN)
    chair(9.2, 1.4, PI)
    crossed_swords(IW(RX1, -1.6, -PI / 2), 0.0, FL + 7.6, 0.9)
    npc(-2.0, -4.4)
    npc(6.4, -2.8)
    npc(1.4, 4.0)
    chandelier(-2.0, 0.6, 9.8, 13.2, 2.4, 8)


# =========================================================================================================================
# #76 EMBROIDERER'S HOUSE: stone below, a timbered knee storey under a side gable crossed by a front gable over a timber
# oriel bay, an embroidered banner hung from the bay; inside hoop frames, a loom, bolts of cloth and dress forms. The
# last house of Potters Row, looking along the lane to Tanners Well.
# =========================================================================================================================
def embroiderer():
    begin("R76_Embroiderer", 76, 7676)
    MT, Z2, Z3 = 14.0, 14.6, 18.2
    X0, Y0, X1, Y1 = -11.0, -7.8, 10.3, 8.95
    OUT = rect(X0, Y0, X1, Y1)
    RX0, RY0, RX1, RY1 = X0 + INSET, Y0 + INSET, X1 - INSET, Y1 - INSET
    DX = -4.6
    BX0, BX1, BD = 1.6, 8.6, 1.2
    OPEN = [door2((DX, Y0)), win2((-9.0, Y0), 3.0), win2((5.1, Y0), 3.0), win2((X1, -1.6)), win2((X1, 4.6))]
    ground_storey(OUT, OPEN, MT, "planks", (DX, 5.0), d1=1.0)
    link(-1, X0, Y0 + 0.8, Y1 - 0.8, Z2)
    A.allow.append((-A.hw - 0.2, X0, Y0 + 0.1, Y1 - 0.1, -50, Z2 + 0.7))
    BAYS = {0: "bxxb", 1: "xbx", 2: "bxxb"}
    A.use("Stone_Walls", "Body_Frame")
    upper((X0, Y0, X1, Y1), Z2, Z3 - Z2, BAYS, None, False)
    deck(X0 + 1.0, X1 - 1.0, Y0 + 1.0, Y1 - 1.0, Z2)
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    RISE = 7.2
    A.roofing(M, cx, cy, Z3, X1 - X0, Y1 - Y0, RISE, TERRA, "x", 0.6, 0.4, PLASTERS[1])
    chimney_back(-4.6, Y1 - 0.5, FL + 8.6, 26.0)
    # the oriel bay on carved brackets, two storeys of glass under the cross gable
    by = Y0 - BD
    bx = (BX0 + BX1) / 2
    bf = A.R["Body_Frame"]
    A.box(bf, M, (bx, Y0 - BD / 2, Z2 - 3.0), (BX1 - BX0, BD + 0.4, 0.6), OAK2)
    for x in (BX0 + 0.3, BX1 - 0.3):
        A.beam(M, (x, Y0 - 0.3, Z2 - 5.4), (x, by + 0.3, Z2 - 3.3), 0.6, 0.6, OAK, (1, 0, 0), bf)
    A.box(A.body, M, (bx, Y0 - BD / 2, Z2 - 2.2), (BX1 - BX0 - 0.4, BD, 1.0), PLASTERS[0])
    for x in (BX0 + 0.3, BX1 - 0.3):
        A.box(bf, M, (x, Y0 - BD / 2, (Z2 - 2.7 + Z3 + 0.4) / 2), (0.6, BD + 0.3, Z3 + 0.4 - Z2 + 2.7), OAK)
    for k in range(3):
        x = BX0 + 1.2 + k * (BX1 - BX0 - 2.4) / 2
        A.box(A.glow, M, (x, by + 0.35, (Z2 - 1.7 + Z3 - 0.2) / 2), (1.6, 0.2, Z3 - Z2 + 1.3), GLOW)
        for q in (-1, 1):
            A.box(A.props, M, (x + q * 0.55, by + 0.2, (Z2 - 1.7 + Z3 - 0.2) / 2), (0.45, 0.08, Z3 - Z2 + 1.0), WINE)
    for k in range(4):
        x = BX0 + 0.3 + k * (BX1 - BX0 - 0.6) / 3
        A.box(bf, M, (x, by + 0.1, (Z2 - 1.7 + Z3) / 2), (0.4, 0.5, Z3 - Z2 + 1.7), OAK2)
    for z in (Z2 - 1.7, Z2 + 1.4, Z3 - 0.05):
        A.box(bf, M, (bx, by + 0.1, z), (BX1 - BX0, 0.55, 0.4), OAK)
    for s in (-1, 1):
        A.box(A.body, M, (BX0 if s < 0 else BX1, Y0 - BD / 2, (Z2 - 1.7 + Z3) / 2), (0.3, BD, Z3 - Z2 + 1.7), PLASTERS[1])
    A.roofing(M, bx, (by + cy) / 2 + 0.1, Z3 + 0.2, BX1 - BX0 + 0.6, cy - by + 0.4, 5.0, TERRA, "y", 0.5, 0.3, PLASTERS[0])
    A.gable_front(M, bx, by + 0.05, Z3 + 0.2, BX1 - BX0, 5.0, 0)
    gw = M @ frame(bx, by - 0.2, Z3 + 0.2)
    extrude(A.body, gw, circle(0, 2.0, 1.1, 12), "y", -0.73, -0.37, OAK)
    extrude(A.glow, gw, circle(0, 2.0, 0.75, 12), "y", -0.78, -0.6, GLOW)
    banner("Embroidery", M, bx, by - 0.45, Z2 + 1.0, 3.2, 5.6, WINE)
    A.box(A.props, M, (bx, by - 0.38, Z2 - 1.0), (2.4, 0.08, 1.0), GOLD)

    Ff = front_frame(OUT)
    stoop(DX, Y0, 7.0, 1.8, (-1, 1))
    runes(Ff.f @ frame(0, -0.9, 0), Ff.lx((DX, Y0)), 12.4, 4.0)
    wall_mana(Ff.f, Ff.lx((-0.8, Y0)), 7.4, min(2.2, Y0 - A.lim[2] - 0.8))
    trade_sign(Ff.f, Ff.lx((-9.0, Y0)), 11.6, "needle", min(2.0, Y0 - A.lim[2] - 0.75))
    flowerbox(Ff.f, Ff.lx((5.1, Y0)), 3.9, 3.0)
    pot_stack(-9.4, -8.9, G(-9.4, -8.9) - 0.05, 3, 0.8)
    pot(9.6, -9.1, G(9.6, -9.1) - 0.05, 0.7, 1.9, CLAY[1])

    # -- inside: hoop frames by the bay window, the loom, bolts of cloth, dress forms, a fireside
    hoop_frame(4.0, -4.2, FL, PI, WINE)
    hoop_frame(7.0, -4.2, FL, PI + 0.3, NAVY)
    stool(4.0, -2.4, FL)
    stool(7.0, -2.4, FL)
    loom(5.6, RY1 - 2.6, FL, 0.0, 5.0)
    bolts(IW(RX1, 0.6, -PI / 2), 0.0, 5.4, FL + 1.0, 3, 1.3, 2.2)
    bolts(IW(RX0, -2.6, PI / 2), 0.0, 4.4, FL + 1.0, 3, 1.3, 2.2)
    for y, c in ((0.8, NAVY), (3.8, WINE)):
        dress_form(-8.2, y, FL, c)
    g, f = counter(0.6, -0.6, 4.0, 2.2, FL, 0.0, 3.6)
    for k in range(3):
        A.box(A.props, f, (-1.4 + k * 1.4, 0.0, 3.7 + 0.12 * k), (1.2, 1.6, 0.2 + 0.1 * k), CLOTHS[k])
    hearth(IW(-4.6, RY1, 0.0), 6.6, 8.6)
    armchair(-1.2, 5.0, PI + 0.6, FL, TEAL_SH)
    rug(-3.0, 3.4, 6.0, 3.6, NAVY)
    crossed_swords(IW(RX0, 4.6, PI / 2), 0.0, FL + 7.4, 0.8, WINE)
    npc(5.6, -2.0)
    npc(-4.0, -3.6)
    npc(-1.0, 1.4)
    chandelier(0.0, 0.0, 9.8, 13.2, 2.0, 6)


HOUSES = (("63", crystal_cutter), ("64", washerwoman), ("65", minstrel), ("66", mapmaker), ("67", toymaker),
          ("72", broommaker), ("73", clockmaker), ("74", candle_dipper), ("75", cartwright), ("76", embroiderer))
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
print(f"ROWS3 {_count} meshes, {_total} triangles, per house {_per}, fit {sum(FITS)}/{len(FITS)} pass")
