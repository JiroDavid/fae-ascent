"""The three HIGH CITY landmarks (out/highset.fbx, insert at the world origin), in plot-local frames (front = local -Y).
  #7 Castle Gatehouse  Gatehouse_*  hollow guard towers round the foundation's gate block, a guard house above the arch
  #8 Royal Barracks    Barracks_*   a long orange-roofed bunk hall and a training yard
  #9 Star Tower        StarTower_*  a slim observatory tower with a spiral stair and a teal dome
Stairs and upper floors are in <B>_Body_Stairs meshes (no collide): their exact hitboxes are written to
out/highset_colliders.json as [x, y, z, sx, sy, sz, yaw] in plan coordinates.
blender.exe -b --factory-startup --python art/build.py -- highset"""
import json
import math
import random
import sys

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\craft_lib.py").read(), globals())
exec(open(ART + r"\craft_props.py").read(), globals())
exec(open(ART + r"\craft_build.py").read(), globals())
exec(open(ART + r"\housesb_lib.py").read(), globals())
exec(open(ART + r"\swordacad_lib.py").read(), globals())

COLS = []


def begin(name, pid, seed):
    zb = house(name, pid, seed)
    A.R["Body_Stairs"] = Roll(name + "_Body_Stairs")
    return zb


def col(x, y, z, sx, sy, sz, yaw=0.0):
    p = M @ Vector((x, y, z))
    COLS.append([round(p.x, 3), round(p.y, 3), round(p.z, 3), sx, sy, sz, round(PLOTS[A.plot]["yaw"] + yaw, 4)])


def stairs_group(fn, *args, **kw):
    keep_ = A.R["Body_Interior"]
    A.R["Body_Interior"] = A.R["Body_Stairs"]
    fn(*args, **kw)
    A.R["Body_Interior"] = keep_


def flight(x, y, z0, z1, width, up, steps, tread=1.0):
    stairs_group(stair, x, y, z0, z1, width, "+y" if up > 0 else "-y", steps, tread, 0)
    for k in range(steps):
        top = z0 + (k + 1) * (z1 - z0) / steps
        col(x, y + up * (k + 0.5) * tread, (z0 - 0.3 + top) / 2, width, tread, top - z0 + 0.3)


def floor_slab(x0, y0, x1, y1, top, hole):
    stairs_group(deck, x0, y0, x1, y1, top, holes=(hole,))
    hx0, hy0, hx1, hy1 = hole
    for a, b, c, d in ((x0, y0, hx0, y1), (hx1, y0, x1, y1), (hx0, y0, hx1, hy0), (hx0, hy1, hx1, y1)):
        if c - a > 0.05 and d - b > 0.05:
            col((a + c) / 2, (b + d) / 2, top - 0.3, c - a, d - b, 0.6)


def pennant(f, x, z, w, h):
    A.box(A.props, f, (x, -0.5, z + h / 2 + 0.2), (w + 1.0, 0.3, 0.3), IRON)
    A.box(A.props, f, (x, -0.55, z), (w, 0.16, h), TRIM[0])
    A.box(A.props, f, (x, -0.66, z), (w * 0.18, 0.12, h * 0.8), GOLD)
    A.box(A.props, f, (x, -0.70, z + h * 0.1), (w * 0.62, 0.12, w * 0.18), GOLD)


# =========================================================================================================================
# #7 CASTLE GATEHOUSE  (the foundation holds the arch block: x -15..15, y -22..22, top 28, passage 16 wide)
# =========================================================================================================================
def gatehouse():
    zb = begin("Gatehouse", 7, 7701)
    fl, F1, F2, TOP = 0.5, 13.5, 26.5, 38.0
    for s in (-1, 1):
        tx = s * 25.0
        OUT = rect(tx - 10.0, -10.0, tx + 10.0, 10.0)
        OPEN = [((tx + s * 1.0, -10.0), "tdoor", 5.0, fl, fl + 7.5, 0)]
        for z in (F1, F2):
            for dx in (-4.0, 4.0):
                OPEN.append(((tx + dx, -10.0), "timber", 2.2, z + 3.6, z + 7.4, 0))
                OPEN.append(((tx + dx, 10.0), "timber", 2.2, z + 3.6, z + 7.4, 0))
            OPEN.append(((tx + s * 10.0, 0.0), "timber", 2.2, z + 3.6, z + 7.4, 0))
        base(OUT, zb, fl, 0.6, 0.45)
        stone_walls(OUT, OPEN, fl - 0.36, TOP, thick=1.6, big=3.0, colours=LIME + LIMED, qp=1.0)
        A.use("Stone_Walls")
        for z in (F1 - 0.6, F2 - 0.6, TOP - 0.6):
            ring(A.stonework, OUT, -0.2, 0.75, z, z + 0.6, TRIM)
        door_open(tx + s * 1.0, -9.0, 4.8, 7.5, fl)
        A.use("Stone_Base")
        stoop(tx + s * 1.0, -10.6, 6.4, fl, zb, 0.25, 1, 0.8, bottom=-1.2)
        west, east = tx - 6.6, tx + 6.6
        floor_slab(tx - 8.4, -8.4, tx + 8.4, 8.4, F1, (tx - 8.4, -5.5, tx - 5.0, 7.5))
        flight(west, -5.5, fl, F1, 3.2, 1, 13)
        floor_slab(tx - 8.4, -8.4, tx + 8.4, 8.4, F2, (tx + 5.0, -7.5, tx + 8.4, 5.5))
        flight(east, 5.5, F1, F2, 3.2, -1, 13)
        floor_slab(tx - 8.4, -8.4, tx + 8.4, 8.4, TOP, (tx - 8.4, -5.5, tx - 5.0, 6.5))
        flight(west, -5.5, F2, TOP, 3.2, 1, 12)
        A.use("Stone_Walls")
        for i in range(4):
            F = Face(OUT[i], OUT[(i + 1) % 4])
            battlement(F.f, -F.L / 2, F.L / 2, TOP, 1.4, 2.0, 2.4, 2.6, 2.0, -0.4)
        pennant(wf(tx, -10.3, 0.0), 0.0, 20.0, 4.0, 9.0)
        flag_pole("Gate%d" % (s + 1), tx + s * 6.0, 6.0, TOP, 9.0, 3.2, 5.0)
        # guard room
        table(tx + 2.5, 1.5, fl, 5.0, 3.6, 0.0, 3.2, None, "Counter")
        stool(tx + 2.5, -1.6, fl)
        stool(tx + 2.5, 4.6, fl)
        sword_rack(tx + 3.0, 7.0, 0.0, fl, 5, 7.0, True)
        barrel(tx - 2.0, 6.4, fl, 1.1, 2.8)
        chest(tx + 6.0, -6.5, fl, PI / 2)
        mana_lantern(M, tx, 0.0, F1 - 2.4, 0.7, hang=True)
        bed(tx - 0.5, 3.0, F1, 0.0, 4.4, 8.0, NAVY)
        chest(tx - 5.0 + 6.0, -6.4, F1, 0.0)
        armour_stand(tx - 2.0, 6.0, F2, PI)
        crate(tx + 0.5, 5.8, F2, 2.4, 0.2)
        mana_lantern(M, tx, 0.0, F2 - 2.4, 0.7, hang=True)
        npc(tx, -13.0, 0.0)
    # the gate leaves, swung open against the passage walls
    for s in (-1, 1):
        A.box(A.R["Body_Frame"], M, (s * 7.45, -15.0, 7.2), (0.7, 7.6, 14.0), OAK2)
        for z in (2.5, 7.0, 11.5):
            A.box(A.props, M, (s * 7.0, -15.0, z), (0.2, 7.0, 0.45), IRON)
        for y in (-22.4, 22.4):
            pennant(wf(s * 11.5, y, 0.0, 0.0 if y < 0 else PI), 0.0, 17.0, 3.2, 8.0)
        mana_lantern(M, s * 9.6, -23.2, 9.0, 0.8, hang=True)
    # the guard house over the arch
    OUT = rect(-12.0, -13.0, 12.0, 13.0)
    OPEN = []
    for x in (-7.0, 0.0, 7.0):
        for y in (-13.0, 13.0):
            OPEN.append(((x, y), "timber", 3.0, 31.0, 35.0, 0))
    stone_walls(OUT, OPEN, 28.0, 38.0, thick=1.0, big=3.0, colours=LIME + LIMED, qp=1.0)
    A.use("Stone_Walls")
    ring(A.stonework, OUT, -0.3, 0.9, 38.0, 38.6, TRIM)
    A.roofing(M, 0, 0, 38.6, 24.0, 26.0, 7.5, TEAL, "y", 0.9, 1.0, PLASTERS[0])


# =========================================================================================================================
# #8 ROYAL BARRACKS
# =========================================================================================================================
def barracks():
    zb = begin("Barracks", 8, 7801)
    fl, WT = 0.8, 17.0
    OUT = rect(-46.0, -10.0, 18.0, 20.0)
    OPEN = [((-30.0, -10.0), "tdoor", 6.0, fl, fl + 8.0, 0), ((2.0, -10.0), "tdoor", 6.0, fl, fl + 8.0, 0),
            ((18.0, 2.0), "tdoor", 6.0, fl, fl + 8.0, 0)]
    for x in (-41.0, -21.0, -13.0, -5.0, 11.0):
        OPEN.append(((x, -10.0), "timber", 3.4, fl + 5.0, fl + 9.6, 0))
    for x in (-40.0, -28.0, -16.0, -4.0, 9.0):
        OPEN.append(((x, 20.0), "timber", 3.4, fl + 7.0, fl + 11.0, 0))
    OPEN.append(((-46.0, 5.0), "timber", 3.4, fl + 6.0, fl + 10.0, 0))
    base(OUT, zb, fl, 0.9, 0.7)
    stone_walls(OUT, OPEN, fl - 0.36, WT, thick=0.9, big=3.0, colours=LIME + LIMED, qp=1.0)
    A.use("Stone_Walls")
    ring(A.stonework, OUT, -0.3, 0.85, WT, WT + 0.5, TRIM)
    lining(OUT, OPEN, fl, WT - 0.2, inset=0.7)
    A.use("Stone_Base")
    for x in (-30.0, 2.0):
        door_open(x, -9.4, 5.8, 8.0, fl)
        stoop(x, -10.9, 7.4, fl, zb, 0.25, 2, 0.65, bottom=-1.2)
    A.roofing(M, -14.0, 5.0, WT + 0.5, 64.0, 30.0, 10.0, ORANGE, "x", 1.4, 1.2, PLASTERS[0])
    for x in (-40.0, -27.0, -14.0, -1.0, 12.0):
        A.box(A.R["Body_Interior"], M, (x, 5.0, WT - 0.3), (0.9, 29.0, 0.9), OAK)
        mana_lantern(M, x, 5.0, WT - 2.6, 0.8, hang=True)
    for k in range(6):
        x = -41.5 + k * 7.6
        bed(x, 14.4, fl, 0.0, 4.8, 8.4, WINE if k % 2 else NAVY)
        chest(x, 8.6, fl, 0.0, 3.2, 1.8)
    sword_rack(9.0, 18.0, 0.0, fl, 6, 7.0)
    sword_rack(15.6, 12.0, -PI / 2, fl, 5, 6.0, True)
    for x in (-38.0, -18.0):
        table(x, -1.0, fl, 10.0, 3.8, 0.0, 3.2, None, "Counter")
        bench_seat(x, -4.4, 9.0, fl, 0.0)
        bench_seat(x, 2.4, 9.0, fl, 0.0)
    desk(10.0, -5.0, fl, 0.0)
    chair(10.0, -3.0, fl, PI)
    armour_stand(-44.0, -7.0, fl, PI / 2)
    armour_stand(-44.0, -2.0, fl, PI / 2)
    barrel(-44.0, 16.0, fl, 1.2, 3.0)
    for x in (-24.0, 2.0):
        npc(x, 3.0, fl)
    for x in (-38.0, -8.0):
        pennant(wf(x, -10.3, 0.0), 0.0, 10.0, 3.0, 6.0)
    # training yard
    A.use("Stone_Base")
    flags(A.stonework, 20.4, 49.0, -21.0, 21.0, 0.34, LIME + LIMED, 4.0, 0.34)
    fence([(20.0, -22.0), (49.6, -22.0), (49.6, 22.0), (20.0, 22.0)], 0.3, 3.0, (0,))
    for y in (-8.0, 2.0, 12.0):
        dummy(30.0, y, 0.34)
    for y in (-6.0, 6.0):
        target(45.0, y, -PI / 2, 0.34)
    quintain(38.0, -14.0, 0.0, 0.34)
    sword_rack(36.0, 19.0, 0.0, 0.34, 7, 8.0)
    bench_seat(27.0, 19.0, 8.0, 0.34, 0.0)
    barrel(46.0, 18.5, 0.34, 1.2, 3.0)
    for x, y in ((22.0, -20.0), (47.5, -20.0)):
        flag_pole("Yard%d" % int(x), x, y, 0.3, 11.0, 3.6, 6.0)
    npc(34.0, 0.0, 0.34)


# =========================================================================================================================
# #9 STAR TOWER
# =========================================================================================================================
def arc(g, r0, r1, a0, a1, z0, z1, colour):
    extrude(g, M, [(r0 * math.cos(a0), r0 * math.sin(a0)), (r1 * math.cos(a0), r1 * math.sin(a0)),
                   (r1 * math.cos(a1), r1 * math.sin(a1)), (r0 * math.cos(a1), r0 * math.sin(a1))], "z", z0, z1, colour)


def startower():
    zb = begin("StarTower", 9, 7901)
    R, TOP, N = 12.0, 52.0, 24
    DOOR = (17, 18)
    A.use("Stone_Walls", "Body_Frame")
    for k in range(33):
        z = k * 2.0
        for i in range(N):
            if i in DOOR and z < 10.0:
                continue
            if TOP + 3.0 <= z < TOP + 9.0 and i % 3:
                continue
            if i % 6 == 2 and (16.0 <= z < 22.0 or 34.0 <= z < 40.0):
                continue
            r = R + (2.0 if z < 4.0 else 0.0)
            arc(A.stonework, R - 1.6, r, 2 * PI * i / N + 0.01, 2 * PI * (i + 1) / N - 0.01, z, z + 1.96, (LIME + LIMED)[(i * 3 + k) % 8])
    for i in range(N):
        a0, a1 = 2 * PI * i / N, 2 * PI * (i + 1) / N
        for z in (TOP - 1.0, TOP + 14.0):
            arc(A.stonework, R - 0.2, R + 1.2, a0, a1, z, z + 1.0, TRIM[0])
        arc(A.stonework, 0.01, R + 2.4, a0, a1, zb, 0.4, LIMED[i % len(LIMED)])
        if i % 6 == 2:
            for z in (16.0, 34.0):
                arc(A.glow, R - 0.9, R - 0.7, a0, a1, z, z + 6.0, GLOW)
    for a in (2 * PI * 17 / N, 2 * PI * 19 / N):
        A.box(A.R["Body_Frame"], M, ((R - 0.5) * math.cos(a), (R - 0.5) * math.sin(a), 5.0), (1.2, 1.2, 10.0), OAK)
    A.box(A.R["Body_Frame"], M, (0.0, -R + 0.6, 10.3), (7.4, 1.4, 1.0), OAK)
    steps = 58
    for k in range(steps):
        a = -PI / 6 + k * 2 * PI / 17
        z = 0.4 + k * (TOP - 1.0) / steps
        A.box(A.R["Body_Stairs"], M @ frame(0, 0, z, a), (6.0, 0, 0.3), (8.8, 2.6, 0.6), LIGHTWOOD if k % 2 else OAK2)
        col(6.0 * math.cos(a), 6.0 * math.sin(a), z + 0.3, 8.8, 2.6, 0.6, a)
    A.tube(A.R["Body_Stairs"], M, 0, 0, 0.4, TOP, 1.6, 1.6, OAK, 10)
    col(0, 0, TOP / 2, 2.8, 2.8, TOP)
    for i in range(20):
        if i not in (18, 19, 0, 1, 2, 3, 4):
            a = 2 * PI * (i + 0.5) / 20
            arc(A.R["Body_Stairs"], 2.0, R - 1.5, 2 * PI * i / 20, 2 * PI * (i + 1) / 20, TOP - 0.6, TOP, TIMBER)
            col(6.25 * math.cos(a), 6.25 * math.sin(a), TOP - 0.3, 8.5, 3.4, 0.6, a)
    # the dome, its gold meridian and finial
    z = TOP + 15.0
    for k in range(8):
        r = (R + 1.6) * math.cos(k * PI / 17)
        extrude(A.roof, M, circle(0, 0, r, 24), "z", z + k * 1.7, z + (k + 1) * 1.7, TEAL[k % len(TEAL)])
    A.tube(A.props, M, 0, 0, z + 13.6, z + 19.0, 0.4, 0.2, GOLD, 8)
    A.props.blob(W(0, 0, z + 19.6), 1.0, GOLD)
    A.box(A.glow, M, (0, 0, z + 17.0), (1.4, 1.4, 1.4), GLOW)
    # observatory: telescope, chart table, lanterns
    A.tube(A.props, M, 0, 0, TOP, TOP + 3.4, 0.9, 0.5, IRON, 8)
    A.tube(A.props, M @ frame(0, 0, TOP + 4.4) @ Matrix.Rotation(-0.75, 4, "X"), 0, 0, -3.0, 6.0, 0.7, 1.15, GOLD, 10)
    table(-6.0, -1.0, TOP, 4.6, 3.0, PI / 2, 3.2, NAVY, "Counter")
    chair(-3.6, -1.0, TOP, -PI / 2)
    for x, y in ((-6.0, 6.0), (6.0, -6.0)):
        mana_lantern(M, x, y, TOP + 10.0, 0.7, hang=True)
    npc(-4.0, 4.0, TOP)
    # ground study
    desk(-6.8, 2.0, 0.4, PI / 2)
    chest(6.8, 3.0, 0.4, PI / 2)
    barrel(2.0, 8.4, 0.4, 1.0, 2.6)
    A.box(A.props, wf(-8.6, -3.5, 0.4, PI / 2), (0, 0, 3.0), (4.6, 1.2, 6.0), OAK2)
    for k in range(3):
        for j in range(5):
            A.box(A.props, wf(-7.9, -3.5, 0.4, PI / 2), (-1.8 + j * 0.9, 0, 1.2 + k * 1.8), (0.6, 0.6, 1.3), (NAVY, WINE, TEAL[1], GOLD)[(j + k) % 4])
    npc(0.0, -16.0, 0.4)
    rune_plaque(wf(0.0, -R - 0.2, 0), 0.0, 12.0, 4.0, 1.2)


gatehouse()
barracks()
startower()

defight()
facefix()
ASSETS = BUILT
publish(ASSETS, 0)
SOLIDS = None
if "--dry" not in sys.argv:
    json.dump(COLS, open(ART + r"\out\highset_colliders.json", "w"))
_total, _count = 0, 0
for _o in bpy.data.collections["fae_kit"].objects:
    _o.data.calc_loop_triangles()
    _t = len(_o.data.loop_triangles)
    _total += _t
    _count += 1
    assert _t < 15000, (_o.name, _t)
print(f"HIGHSET {_count} meshes, {_total} triangles, {len(COLS)} colliders")
