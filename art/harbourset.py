"""The HARBOUR BUILDINGS of the City of Aster, set 1, in TRUE WORLD COORDINATES: one FBX (out/harbourset.fbx), insert at the world origin.
  #22 Harbourmaster's Office  Harbourmaster_*  tall stone and timber office, a signal mast with flags, a counter hall and a map room above
  #23 Great Warehouse         Warehouse_*       long stone warehouse, two wide loading doors, a hoist beam, a loft, stacked goods
  #24 Fish Market             FishMarket_*      open timber hall on posts with eight stalls, a wet channel, nets and an awning roof
  #25 Shipwright's Yard       Shipwright_*      a covered workshop beside a slipway with a half-built ship on stands and a crane
Red roofs (CITY_TERRA, neutral places and vendors), vendor banners. Each building is built in its plot's local frame (front towards
local -Y) and placed by plots.json. Every loose prop is its own item (<B>_Props_Item_<n>) after export.
Mesh groups: <B>_Stone_* <B>_Body_* collide; <B>_Roof* <B>_Props* <B>_Glow* no collide; <B>_Seat_<n> <B>_Bed_<n> <B>_Counter_<n>
<B>_Stall_<n> <B>_NPC_<n> markers.
blender.exe -b --factory-startup --python art/build.py -- harbourset [only=harbourmaster,warehouse,fishmarket,shipwright]"""
import math
import sys

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\craft_lib.py").read(), globals())
exec(open(ART + r"\craft_props.py").read(), globals())
exec(open(ART + r"\craft_build.py").read(), globals())
exec(open(ART + r"\housesb_lib.py").read(), globals())


def stepped_cone(cx, cy, z, r, h, colours, n=12, steps=5):
    for k in range(steps):
        rr = r * (1 - k / steps) + 0.25
        extrude(A.roof, M, circle(cx, cy, rr, n), "z", z + k * h / steps, z + (k + 1) * h / steps, colours[k % len(colours)])


def signal_mast(x, y, z, h=16.0):
    A.tube(A.props, M, x, y, z, z + h, 0.45, 0.3, OAK2, 8)
    A.box(A.props, M, (x, y, z + h * 0.78), (7.0, 0.35, 0.35), OAK2)
    A.props.blob(W(x, y, z + h + 0.4), 0.7, GOLD)
    for k, c in enumerate((WINE, NAVY, TRIM[0], TEAL[1])):
        A.box(A.props, M, (x + (k - 1.5) * 1.55, y, z + h * 0.78 - 1.3), (1.2, 0.08, 1.8), c)
    A.box(A.glow, M, (x, y, z + h + 1.3), (0.9, 0.9, 1.0), GLOW)


# =========================================================================================================================
# #22 HARBOURMASTER'S OFFICE
# =========================================================================================================================
def harbourmaster():
    zb = house("Harbourmaster", 22, 2201)
    fl, F2, WT = 0.8, 12.8, 25.4
    OUT = rect(-12.0, -9.0, 12.0, 9.0)
    OPEN = [((-4.0, -9.0), "tdoor", 5.0, fl, fl + 5.5, 0)]
    for x in (-9.0, 3.0, 9.0):
        OPEN.append(((x, -9.0), "timber", 3.2, fl + 3.4, fl + 6.6, 0))
    for x in (-8.0, -1.0, 6.0):
        OPEN.append(((x, -9.0), "timber", 3.2, F2 + 3.4, F2 + 6.6, 0))
    for y in (-3.0, 4.0):
        for sx in (-12.0, 12.0):
            OPEN.append(((sx, y), "timber", 3.0, fl + 3.4, fl + 6.6, 0))
            OPEN.append(((sx, y), "timber", 3.0, F2 + 3.4, F2 + 6.6, 0))
    for x in (-6.0, 6.0):
        OPEN.append(((x, 9.0), "timber", 3.0, fl + 3.4, fl + 6.6, 0))
        OPEN.append(((x, 9.0), "timber", 3.0, F2 + 3.4, F2 + 6.6, 0))
    base(OUT, zb, fl, 0.9, 0.7)
    stone_walls(OUT, OPEN, fl - 0.36, WT, thick=0.9, big=3.0, colours=LIME + LIMED, qp=1.0)
    A.use("Stone_Walls")
    ring(A.stonework, OUT, -0.3, 0.85, F2 - 0.5, F2 + 0.3, TRIM)
    ring(A.stonework, OUT, -0.3, 0.85, WT, WT + 0.5, TRIM)
    lining(OUT, OPEN, fl, WT - 0.2, inset=0.7)
    door_open(-4.0, -8.4, 4.8, 7.6, fl)
    A.use("Stone_Base")
    stoop(-4.0, -9.9, 6.4, fl, zb, 0.25, 2, 0.65, bottom=-1.2)
    A.roofing(M, 0, 0, WT + 0.5, 24.0, 18.0, 8.0, TERRA, "x", 0.6, 1.0, PLASTERS[0])
    rz = WT + 8.0
    rect_stack(8.0, -2.0, 11.0, 1.0, WT - 1.0, rz + 1.5)
    signal_mast(-8.0, 0.0, rz - 0.2, 11.0)
    # upper floor with a stairwell on the west side
    deck(-11.0, -8.2, 11.0, 8.2, F2, holes=((-11.0, -7.5, -7.6, 8.2),))
    stair(-9.3, -7.4, fl, F2, 3.2, "+y", 14, 1.1)
    # ground floor: counter hall with a long counter, notice boards, benches
    counter(1.0, -3.0, 12.0, 2.8, fl, 0.0)
    counter(7.5, 2.5, 6.0, 2.6, fl, PI / 2)
    npc(1.0, -1.0, fl)
    bench_seat(-2.0, -7.4, 7.0, fl, 0.0)
    bench_seat(6.0, -7.4, 6.0, fl, 0.0)
    shelf_rack(wf(0, 8.4, fl, PI), 0, 18.0, fl, 3, 1.4, 2.2)
    chair(-3.0, 3.0, fl, PI)
    rug(0.0, -6.0, 8.0, 4.0, WINE)
    npc(-3.0, 4.6, fl)
    for k in range(4):
        A.box(A.props, wf(-11.4, -2.0 + k * 3.2, fl + 6.2, PI / 2), (0, 0, 0), (2.2, 0.15, 2.8), LIGHTWOOD)
    # upper floor: the harbourmaster's study, a map table and a ledger desk
    table(4.0, 0.0, F2, 9.0, 5.0, 0.0, 3.2, NAVY, "Counter")
    desk(-4.0, 5.2, F2, PI)
    chair(-4.0, 3.2, F2, 0.0)
    armchair(7.0, 6.0, F2, PI, WINE)
    chest(10.0, -6.0, F2, PI / 2)
    npc(1.0, 4.0, F2)
    for x in (-3.0, 3.0, 9.0):
        mana_lantern(M, x, 0.0, F2 + 9.6, 0.7, hang=True)
    # front: hanging anchor sign, lanterns, bollards, a bench
    pf = wf(4.5, -9.6, 9.0)
    A.box(A.props, pf, (0, 0, 0), (3.6, 0.3, 3.0), OAK2, 0.06)
    A.box(A.props, pf, (0, -0.2, 0.2), (0.5, 0.2, 2.2), GOLD)
    A.box(A.props, pf, (0, -0.2, -0.3), (2.0, 0.2, 0.4), GOLD)
    A.box(A.props, M, (-8.5, -10.8, 3.5), (0.4, 0.4, 7.0), OAK)
    mana_lantern(M, -8.5, -10.4, 6.7, 0.6, hang=True)
    for x in (4.0, 8.5):
        barrel(x, -10.6, 0.0, 1.2, 2.8)
    rune_plaque(wf(0.0, -9.0, 0), 4.0, 10.0, 3.0, 0.9)


# =========================================================================================================================
# #23 GREAT WAREHOUSE
# =========================================================================================================================
def warehouse():
    zb = house("Warehouse", 23, 2301)
    fl, WT = 0.8, 22.0
    OUT = rect(-28.0, -16.0, 28.0, 16.0)
    OPEN = []
    for x in (-10.0, 10.0):
        OPEN.append(((x, -16.0), "tdoor", 12.0, fl, fl + 10.0, 0))
    for x in (-22.0, 0.0, 22.0):
        OPEN.append(((x, -16.0), "timber", 3.0, fl + 13.0, fl + 16.0, 0))
        OPEN.append(((x, 16.0), "timber", 3.0, fl + 13.0, fl + 16.0, 0))
    OPEN.append(((0.0, 16.0), "tdoor", 5.0, fl, fl + 5.5, 0))
    for sx in (-28.0, 28.0):
        OPEN.append(((sx, 0.0), "tdoor", 5.0, fl, fl + 5.5, 0))
        OPEN.append(((sx, -8.0), "timber", 3.0, fl + 13.0, fl + 16.0, 0))
        OPEN.append(((sx, 8.0), "timber", 3.0, fl + 13.0, fl + 16.0, 0))
    base(OUT, zb, fl, 1.2, 0.9, floor="planks")
    stone_walls(OUT, OPEN, fl - 0.36, WT, thick=1.0, big=3.4, colours=LIME + LIMED, qp=1.2, courses=(1.75, 2.0, 2.25, 2.5))
    A.use("Stone_Walls")
    ring(A.stonework, OUT, -0.3, 0.9, WT, WT + 0.6, TRIM)
    lining(OUT, OPEN, fl, WT - 0.2, inset=0.8, wains=False)
    for x in (-10.0, 10.0):
        door_open(x, -15.3, 11.6, 14.0, fl)
    door_open(0.0, 15.4, 4.8, 7.6, fl)
    for sx, yaw in ((-27.4, PI / 2), (27.4, -PI / 2)):
        door_open(sx, 0.0, 4.8, 7.6, fl, yaw)
    A.use("Stone_Base")
    for x in (-10.0, 10.0):
        A.box(A.stonework, M, (x, -17.0, fl - 0.15), (13.0, 2.2, 0.42), TRIM[0], 0.06)
    A.roofing(M, 0, 0, WT + 0.6, 56.0, 32.0, 10.0, TERRA, "x", 0.6, 1.0, PLASTERS[0])
    rz = WT + 0.6 + 9.5
    rect_stack(22.0, 8.0, 25.0, 11.0, WT - 1.0, rz + 1.2)
    # trusses and the loft deck along the back wall
    for x in (-21.0, -7.0, 7.0, 21.0):
        A.box(A.R["Body_Interior"], M, (x, 0, WT - 0.2), (1.0, 31.0, 1.0), OAK)
        for s in (-1, 1):
            A.beam(M, (x, s * 14.0, WT - 0.4), (x, 0, rz - 1.5), 0.7, 0.8, OAK2, (1, 0, 0), A.R["Body_Interior"])
    deck(-26.0, 9.0, 26.0, 15.0, fl + 11.0, holes=((20.0, 9.0, 23.5, 15.0),))
    stair(21.7, -4.0, fl, fl + 11.0, 3.2, "+y", 10, 1.3)
    for k in range(8):
        A.box(A.R["Body_Interior"], M, (-25.4 + k * 7.2, 12.0, (fl + fl + 11.0) / 2 - 0.4), (0.8, 0.8, 10.6), OAK)
    # stacked goods on the floor: rows of crates, barrels and sacks, each its own item
    for ix, x in enumerate((-24.0, -17.0, -3.0, 3.0, 17.0, 24.0)):
        for iy, y in enumerate((-4.0, 2.0)):
            for h in range(2 if (ix + iy) % 2 else 1):
                crate(x + rng.uniform(-0.4, 0.4), y, fl + h * 2.4, 2.4, rng.uniform(-0.2, 0.2))
            crate(x + 2.6, y + rng.uniform(-0.3, 0.3), fl, 2.4, rng.uniform(-0.3, 0.3))
    for k in range(10):
        barrel(-26.0 + k * 1.8 if k < 5 else -26.0 + (k - 5) * 1.8 + 1.0, 6.4 if k < 5 else 8.4, fl, 1.2, 3.0)
    for k in range(9):
        bag(10.0 + (k % 5) * 1.6, 6.0 + (k // 5) * 1.8, fl, 1.0)
    for k in range(6):
        crate(-8.0 + (k % 3) * 2.5, 6.0 + (k // 3) * 2.5, fl + 11.8 + (k // 3) * 0.0, 2.2, 0.1 * k)
    table(0.0, -12.0, fl, 7.0, 3.0, 0.0, 3.2, None, "Counter")
    npc(0.0, -10.0, fl)
    npc(-14.0, -8.0, fl)
    npc(14.0, -8.0, fl)
    for x in (-24.0, -8.0, 8.0, 24.0):
        mana_lantern(M, x, 0.0, WT - 0.6, 0.8, hang=True)
    # the hoist beam over the right loading door with a hook and a hanging crate
    A.beam(M, (10.0, -15.0, WT - 2.0), (10.0, -18.4, WT - 2.0), 0.7, 0.7, OAK, (0, 0, 1), A.props)
    A.beam(M, (10.0, -17.8, WT - 2.0), (10.0, -17.8, WT - 6.0), 0.5, 0.5, OAK, (1, 0, 0), A.props)
    A.box(A.props, M, (10.0, -18.4, WT - 3.4), (0.15, 0.15, 3.0), ROPE)
    crate(10.0, -18.4, WT - 8.0, 2.4, 0.2)
    pf = wf(0.0, -16.6, 17.6)
    A.box(A.props, pf, (0, 0, 0), (7.0, 0.3, 2.0), OAK2, 0.06)
    A.box(A.props, pf, (0, -0.2, 0), (6.4, 0.2, 0.4), GOLD)
    for x in (-17.0, 17.0):
        barrel(x, -17.5, 0.0, 1.3, 3.2)
        crate(x + 3.0, -17.4, 0.0, 2.4, 0.1)


# =========================================================================================================================
# #24 FISH MARKET (open hall)
# =========================================================================================================================
def fishmarket():
    zb = house("FishMarket", 24, 2401)
    fl, ZR = 0.8, 14.0
    OUT = rect(-16.0, -26.0, 16.0, 26.0)
    base(OUT, zb, fl, 0.9, 0.7)
    A.use("Stone_Base", "Body_Frame")
    # the wet channel down the middle
    A.box(A.R["Stone_Base"], M, (0.0, 0.0, fl - 0.3), (3.0, 50.0, 0.3), TEAL[2])
    for sx in (-1, 1):
        A.box(A.R["Stone_Base"], M, (sx * 1.8, 0.0, fl + 0.1), (0.6, 50.0, 0.5), LIMED[1])
    # posts, tie beams and the long ridge
    ys = [-24.0 + k * 8.0 for k in range(7)]
    for y in ys:
        for x in (-14.5, -5.0, 5.0, 14.5):
            A.box(A.R["Body_Frame"], M, (x, y, (fl + ZR) / 2), (1.1, 1.1, ZR - fl), OAK)
            A.box(A.R["Stone_Base"], M, (x, y, fl + 0.3), (1.9, 1.9, 0.6), LIMED[0])
        A.box(A.R["Body_Frame"], M, (0.0, y, ZR + 0.2), (30.5, 0.9, 0.9), OAK2)
    for x in (-14.5, -5.0, 5.0, 14.5):
        A.box(A.R["Body_Frame"], M, (x, 0.0, ZR + 0.2), (0.9, 49.0, 0.9), OAK2)
    A.roofing(M, 0, 0, ZR + 0.6, 34.0, 52.0, 9.0, TERRA, "y", 1.0, 1.0, None)
    rz = ZR + 9.0
    for y in ys:
        for s in (-1, 1):
            A.beam(M, (s * 14.0, y, ZR + 0.4), (0, y, rz - 1.2), 0.7, 0.8, OAK2, (0, 1, 0), A.R["Body_Frame"])
    # eight stalls, four each side of the channel, each with a counter piece, an awning and fish crates
    fishc = (TEAL[1], TERRA[0], BLADE, GOLD)
    for i in range(8):
        side = -1 if i < 4 else 1
        y = -19.0 + (i % 4) * 11.5
        x = side * 10.0
        g, f = table(x, y, fl, 3.4, 8.0, 0.0, 3.6, None, "Stall")
        A.box(A.props, f, (0, 0, 3.9), (2.8, 7.0, 0.5), BLADE)
        for k in range(4):
            A.add(A.props, f @ frame(0.0, -2.6 + k * 1.7, 4.3), [(-0.8, 0, 0), (0, 0.3, 0.1), (0.8, 0, 0), (0, -0.3, 0.1), (0, 0, 0.4)],
                  [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], fishc[(i + k) % 4])
        aw = wf(x - side * 1.0, y, fl + 7.6)
        A.box(A.props, aw, (0, 0, 0), (4.2, 8.6, 0.25), TEAL[i % 3] if i % 2 else WINE, 0.0, Matrix.Rotation(side * 0.22, 3, "Y"))
        A.box(A.props, M, (x + side * 1.4, y, fl + 5.0), (0.3, 8.6, 0.3), OAK)
        npc(x + side * 3.0, y, fl)
        crate(x + side * 3.0, y + 3.0, fl, 2.2, 0.2)
        barrel(x + side * 3.4, y - 3.2, fl, 1.1, 2.6)
    # nets and lanterns under the roof, a scale, a sign
    for y in (-16.0, 0.0, 16.0):
        for k in range(8):
            A.box(A.props, M, (-14.4 + k * 4.0, y, ZR - 1.4 - 0.3 * (k % 2)), (0.08, 0.08, 2.6), ROPE)
        mana_lantern(M, 0.0, y, ZR - 1.0, 0.8, hang=True)
    bench_seat(0.0, -24.0, 6.0, fl, 0.0)
    npc(0.0, -22.0, fl)
    A.box(A.props, M, (0.0, -27.2, 8.4), (6.0, 0.3, 2.2), OAK2)
    A.box(A.props, M, (0.0, -27.4, 8.4), (5.4, 0.2, 0.5), GOLD)
    A.box(A.props, M, (-3.0, -27.0, 4.2), (0.4, 0.4, 8.4), OAK)
    A.box(A.props, M, (3.0, -27.0, 4.2), (0.4, 0.4, 8.4), OAK)


# =========================================================================================================================
# #25 SHIPWRIGHT'S YARD
# =========================================================================================================================
def shipwright():
    zb = house("Shipwright", 25, 2501)
    fl, WT = 0.8, 17.6
    OUT = rect(8.0, -18.0, 34.0, 18.0)
    OPEN = [((16.0, -18.0), "tdoor", 5.0, fl, fl + 5.5, 0), ((27.0, -18.0), "timber", 3.2, fl + 3.4, fl + 6.6, 0)]
    OPEN.append(((8.0, 0.0), "tdoor", 10.0, fl, fl + 9.0, 0))
    for y in (-10.0, 10.0):
        OPEN.append(((34.0, y), "timber", 3.2, fl + 3.4, fl + 6.6, 0))
    for x in (14.0, 22.0, 30.0):
        OPEN.append(((x, 18.0), "timber", 3.2, fl + 3.4, fl + 6.6, 0))
    base(OUT, zb, fl, 0.9, 0.7, floor="planks")
    stone_walls(OUT, OPEN, fl - 0.36, WT, thick=0.9, big=3.0, colours=LIME + LIMED, qp=1.0)
    A.use("Stone_Walls")
    ring(A.stonework, OUT, -0.3, 0.85, WT, WT + 0.5, TRIM)
    lining(OUT, OPEN, fl, WT - 0.2, inset=0.7)
    door_open(16.0, -17.4, 4.8, 7.6, fl)
    A.use("Stone_Base")
    stoop(16.0, -19.5, 6.4, fl, zb, 0.25, 2, 0.65, bottom=-1.2)
    A.roofing(M, 21.0, 0, WT + 0.5, 26.0, 36.0, 8.0, TERRA, "y", 0.6, 1.0, PLASTERS[0])
    rz = WT + 8.0
    rect_stack(30.0, 12.0, 33.0, 15.0, WT - 1.0, rz + 1.2)
    # inside: workbenches, a saw pit, timber stacks, tool walls, pitch barrels
    workbench(14.0, 10.0, 8.0, 3.0, fl, 0.0)
    workbench(28.0, 6.0, 8.0, 3.0, fl, PI / 2)
    counter(14.0, -12.0, 8.0, 2.6, fl, 0.0)
    npc(14.0, -10.0, fl)
    npc(24.0, 0.0, fl)
    npc(30.0, -8.0, fl)
    tool_wall(wf(33.4, 0.0, fl, -PI / 2), -10.0, 10.0)
    logs(M, 22.0, 12.0, 9, 6.0, 0.7)
    logs(M, 12.0, -6.0, 7, 5.0, 0.6)
    for k in range(5):
        barrel(11.0 + k * 1.9, 16.0, fl, 1.2, 3.0)
    for x in (14.0, 26.0):
        mana_lantern(M, x, 0.0, WT - 0.6, 0.8, hang=True)
    # outside, west: the slipway deck, the half-built ship on stands, a gantry crane
    A.use("Stone_Base", "Body_Frame")
    deck(-34.0, -19.0, 4.0, 19.0, fl + 0.6, th=0.5, joists="y")
    keel = A.R["Body_Frame"]
    A.box(keel, M, (-15.0, 0.0, fl + 2.2), (0.9, 40.0, 1.0), OAK2)
    for k in range(9):
        y = -16.0 + k * 4.0
        w = 6.2 - abs(y) * 0.2 if abs(y) < 14 else 3.0
        h = 7.5
        A.box(keel, M, (-15.0, y, fl + 1.6), (w * 2 + 1.0, 0.6, 0.6), OAK)
        for s in (-1, 1):
            A.beam(M, (-15.0 + s * w, y, fl + 2.4), (-15.0 + s * (w + 1.2), y, fl + 2.4 + h), 0.6, 0.6, OAK, (0, 1, 0), keel)
    for sx in (-1, 1):
        for y in (-12.0, 0.0, 12.0):
            A.beam(M, (-15.0 + sx * 7.2, y, fl + 0.6), (-15.0 + sx * 4.0, y, fl + 3.0), 0.8, 0.8, OAK2, (0, 1, 0), keel)
    for k in range(4):
        A.box(A.props, M, (-15.0, -16.0 + k * 10.0, fl + 9.0), (14.0, 0.5, 0.4), LIGHTWOOD)
    for y in (-18.0, 18.0):
        for x in (-8.0, -22.0):
            A.box(A.R["Body_Frame"], M, (x, y, 7.0), (0.9, 0.9, 13.0), OAK)
    A.box(A.R["Body_Frame"], M, (-15.0, -18.0, 13.6), (14.5, 0.9, 0.9), OAK2)
    A.box(A.R["Body_Frame"], M, (-15.0, 18.0, 13.6), (14.5, 0.9, 0.9), OAK2)
    A.beam(M, (-15.0, -18.0, 13.6), (-15.0, 18.0, 13.6), 0.9, 0.9, OAK2, (1, 0, 0), A.R["Body_Frame"])
    A.box(A.props, M, (-15.0, 6.0, 11.0), (0.12, 0.12, 5.0), ROPE)
    crate(-15.0, 6.0, fl + 5.2, 2.2, 0.1)
    for k in range(6):
        crate(-28.0 + (k % 3) * 2.6, -14.0 + (k // 3) * 2.6, fl + 0.6, 2.2, 0.15 * k)
    logs(M, -28.0, 12.0, 8, 7.0, 0.7)
    pf = wf(16.0, -19.2, 10.6)
    A.box(A.props, pf, (0, 0, 0), (4.4, 0.3, 1.6), OAK2, 0.06)
    A.box(A.props, pf, (0, -0.2, 0), (3.8, 0.2, 0.4), GOLD)


ONLY = next((a[5:].split(",") for a in sys.argv if a.startswith("only=")), ["harbourmaster", "warehouse", "fishmarket", "shipwright"])
FITS = []
for key in ("harbourmaster", "warehouse", "fishmarket", "shipwright"):
    if key not in ONLY:
        continue
    globals()[key]()
    defight()
    facefix()
    lo = local_bounds()
    p = PLOTS[A.plot]
    c = M @ Vector(((lo[0] + lo[3]) / 2, (lo[1] + lo[4]) / 2, 0))
    print(f"FIT {A.name} plot {A.plot} local x {lo[0]:.2f}..{lo[3]:.2f} y {lo[1]:.2f}..{lo[4]:.2f} z {lo[2]:.2f}..{lo[5]:.2f}"
          f" (limits x +-{p['w'] / 2 - 2} y +-{p['d'] / 2 - 2} top {p['max_height']})")

ASSETS = BUILT
publish(ASSETS, 0)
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
print(f"HARBOURSET {_count} meshes, {_total} triangles, per building {_per}")
