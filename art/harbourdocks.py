"""The DOCKS of the City of Aster, harbour set 2, in TRUE WORLD COORDINATES (out/harbourdocks.fbx, insert at the world origin).
Piles under the Dock Quay, Pier 1 to 3 and the Lighthouse Landing (their decks come from the foundation), bollards, lamp posts,
cargo, two quay cranes, four fishing boats and two merchant cogs. Boats and cranes are each one named piece (Docks_Boat_<n>,
Docks_Crane_<n>); every loose prop is its own item after export.
blender.exe -b --factory-startup --python art/build.py -- harbourdocks"""
import json
import math
import random
import sys

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\craft_lib.py").read(), globals())
exec(open(ART + r"\craft_props.py").read(), globals())
exec(open(ART + r"\craft_build.py").read(), globals())
exec(open(ART + r"\housesb_lib.py").read(), globals())

LAY = json.load(open(ART + r"\plan\foundation_layout.json"))
DECK = 4.0


def part(name, seed):
    global A, M
    M = Matrix.Identity(4)
    A = Bldg(name)
    BUILT.append(A)
    rng.seed(seed)
    return A


def lamp_post(x, y, z=DECK):
    A.box(A.props, M, (x, y, z + 0.3), (1.4, 1.4, 0.6), IRON)
    A.tube(A.props, M, x, y, z, z + 8.0, 0.3, 0.22, OAK2, 8)
    A.box(A.props, M, (x, y, z + 7.8), (2.2, 0.3, 0.3), IRON)
    mana_lantern(M, x + 1.0, y, z + 7.6, 0.55, hang=True)


def bollard(x, y, z=DECK):
    A.tube(A.props, M, x, y, z, z + 1.6, 0.7, 0.6, IRON, 8)
    A.tube(A.props, M, x, y, z + 1.6, z + 2.0, 0.95, 0.95, IRON, 8)


def cargo(x, y, z=DECK, seed=0):
    r = random.Random(seed)
    crate(x, y, z, 2.4, r.uniform(-0.3, 0.3))
    crate(x + 2.6, y + 0.4, z, 2.4, r.uniform(-0.3, 0.3))
    if seed % 2:
        crate(x + 1.2, y + 0.2, z + 2.4, 2.2, r.uniform(-0.3, 0.3))
    barrel(x - 0.4, y + 2.8, z, 1.2, 3.0)
    barrel(x + 2.4, y + 3.0, z, 1.1, 2.6)
    bag(x + 4.8, y + 1.0, z, 1.0)


def pile(x, y):
    b = A.R["Body_Frame"]
    A.tube(b, M, x, y, -8.0, DECK - 0.1, 1.0, 0.9, OAK, 8)


def crane(n, x, y, yaw):
    g = A.piece("Crane")
    f = M @ frame(x, y, DECK, yaw)
    A.box(g, f, (0, 0, 0.5), (6.0, 6.0, 1.0), TRIM[1])
    A.box(g, f, (0, 0, 8.0), (1.4, 1.4, 14.0), OAK)
    for sx, sy in ((2.4, 2.4), (-2.4, 2.4), (2.4, -2.4), (-2.4, -2.4)):
        A.beam(f, (sx, sy, 1.0), (0, 0, 9.0), 0.6, 0.6, OAK2, (0, 0, 1), g)
    A.beam(f, (0, 2.0, 14.0), (0, -12.0, 18.0), 0.9, 0.9, OAK2, (1, 0, 0), g)
    A.beam(f, (0, 0, 11.0), (0, -7.0, 16.6), 0.5, 0.5, OAK, (1, 0, 0), g)
    A.box(g, f, (0, -12.0, 13.5), (0.15, 0.15, 9.0), ROPE)
    A.box(g, f, (0, -12.0, 8.6), (2.6, 2.6, 2.4), LIGHTWOOD)
    A.box(g, f, (0, 2.4, 3.0), (2.2, 2.0, 2.0), OAK2)


def boat(x, y, yaw, length, beam, sail=True, big=False):
    g = A.piece("Boat")
    f = M @ frame(x, y, 0.0, yaw)

    def outline(w, l):
        return [(0.0, l / 2), (w * 0.38, l * 0.34), (w / 2, l * 0.1), (w / 2, -l * 0.34), (w * 0.34, -l / 2),
                (-w * 0.34, -l / 2), (-w / 2, -l * 0.34), (-w / 2, l * 0.1), (-w * 0.38, l * 0.34)]

    extrude(g, f, outline(beam * 0.5, length * 0.86), "z", -1.4, -0.2, OAK)
    extrude(g, f, outline(beam * 0.82, length * 0.95), "z", -0.2, 1.2, OAK2)
    extrude(g, f, outline(beam, length), "z", 1.2, 2.6, OAK)
    extrude(g, f, outline(beam * 0.86, length * 0.93), "z", 2.6, 2.75, LIGHTWOOD)
    ring(g, outline(beam, length), 0.55, 0.0, 2.6, 3.7, TRIM if big else (OAK2, OAK2), m=f)
    mast_h = 26.0 if big else 14.0
    A.tube(g, f, 0.0, length * 0.05, 2.7, 2.7 + mast_h, 0.55 if big else 0.4, 0.35, LIGHTWOOD, 8)
    A.box(g, f, (0, length * 0.05, 2.7 + mast_h * 0.86), (beam * 1.3, 0.45, 0.45), OAK)
    if sail:
        A.box(g, f, (0, length * 0.05 - 0.35, 2.7 + mast_h * 0.55), (beam * 1.15, 0.14, mast_h * 0.56), TRIM[0])
        A.box(g, f, (0, length * 0.05 - 0.45, 2.7 + mast_h * 0.55), (beam * 1.15, 0.08, 1.0), WINE)
    else:
        A.tube(g, f @ frame(0, length * 0.05, 2.7 + mast_h * 0.8) @ Matrix.Rotation(PI / 2, 4, "Y"), 0, 0, -beam * 0.55, beam * 0.55, 0.7, 0.7, TRIM[1], 8)
    A.box(g, f, (0, length * 0.05, 2.7 + mast_h + 0.6), (0.2, 2.2, 1.2), WINE)
    A.beam(f, (0, length * 0.46, 3.2), (0, length * 0.62, 5.6 if big else 4.6), 0.35, 0.35, OAK, (1, 0, 0), g)
    if big:
        for sy, h in ((-0.34, 3.2), (0.28, 2.2)):
            extrude(g, f, [(px * 0.8, py * 0.2 + length * sy) for px, py in outline(beam, length)], "z", 2.7, 2.7 + h, OAK2)
            ring(g, [(px * 0.8, py * 0.2 + length * sy) for px, py in outline(beam, length)], 0.4, 0.0, 2.7 + h, 3.7 + h, (OAK, OAK), m=f)
        A.tube(g, f, 0.0, -length * 0.3, 5.9, 20.0, 0.4, 0.28, LIGHTWOOD, 8)
        A.box(g, f, (0, -length * 0.3 - 0.3, 14.0), (beam * 0.9, 0.14, 8.0), TRIM[0])
    else:
        A.box(g, f, (0, -length * 0.24, 3.0), (beam * 0.6, 1.0, 0.4), LIGHTWOOD)
        for k in range(3):
            A.box(g, f, (-beam * 0.18 + k * beam * 0.18, -length * 0.36, 3.1), (1.0, 1.6, 0.7), ROPE)


part("Docks", 9401)
pieces = {d["name"]: d for d in LAY["docks"]}
# Dock Quay: piles along the edges, bollards on the water side, cargo, lamps and two cranes
for x in range(1184, 1242, 9):
    for y in (352, 370, 388):
        pile(x, y)
for x in range(1186, 1242, 11):
    bollard(x, 389.0)
for k, (x, y) in enumerate(((1188, 355), (1206, 353), (1224, 357), (1234, 372))):
    cargo(x, y, DECK, k + 1)
for x in (1184.0, 1214.0, 1240.0):
    lamp_post(x, 351.5)
crane(1, 1196.0, 376.0, PI)
crane(2, 1228.0, 376.0, PI)
# the three piers
for i, name in enumerate(("Pier 1", "Pier 2", "Pier 3")):
    d = pieces[name]
    sx, sy = d["start"]
    ux, uy = math.cos(d["heading"]), math.sin(d["heading"])
    px, py = -uy, ux
    for s in range(12, 151, 14):
        for side in (-1, 1):
            pile(sx + ux * s + px * side * 5.4, sy + uy * s + py * side * 5.4)
    for s in range(24, 150, 24):
        for side in (-1, 1):
            bollard(sx + ux * s + px * side * 5.0, sy + uy * s + py * side * 5.0)
    for s in (50, 100, 146):
        lamp_post(sx + ux * s + px * 4.6, sy + uy * s + py * 4.6)
    cargo(sx + ux * 130 - px * 2.0, sy + uy * 130 - py * 2.0, DECK, i)
    barrel(sx + ux * 70 - px * 3.6, sy + uy * 70 - py * 3.6, DECK, 1.1, 2.6)
    crate(sx + ux * 90 - px * 3.4, sy + uy * 90 - py * 3.4, DECK, 2.2, 0.3)
    npc(sx + ux * 40, sy + uy * 40, DECK)
# Lighthouse Landing
for x in (1361.0, 1383.0):
    for y in (320.0, 340.0):
        pile(x, y)
        bollard(x, y)
lamp_post(1372.0, 340.0)
# boats: four fishing boats between the piers, two merchant cogs in the outer water
for (x, y, yaw, sail) in ((1236.0, 455.0, -0.16, False), (1195.0, 470.0, 0.0, True), (1232.0, 520.0, -0.2, True), (1178.0, 455.0, 0.2, False)):
    boat(x, y, yaw, 24.0, 9.0, sail)
boat(1306.0, 470.0, -0.314, 56.0, 18.0, True, True)
boat(1112.0, 480.0, 0.314, 48.0, 16.0, False, True)
for k, (x, y) in enumerate(((1190.0, 362.0), (1220.0, 366.0))):
    npc(x, y, DECK)

defight()
facefix()
ASSETS = BUILT
publish(ASSETS, 0)
SOLIDS = None
_total, _count = 0, 0
for _o in bpy.data.collections["fae_kit"].objects:
    _o.data.calc_loop_triangles()
    _t = len(_o.data.loop_triangles)
    _total += _t
    _count += 1
    assert _t < 15000, (_o.name, _t)
print(f"HARBOURDOCKS {_count} meshes, {_total} triangles")
