"""The town's landmarks, the upper floors that sit on each enterable hall, and the stonework for walls and water."""
import math

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\parts.py").read())

PI = math.pi
SLATE = tints("53627F", "5E6E8C", "485670", "697998")
TEAL, NAVY, WINE = hexc("3F8F7E"), hexc("3E6FA0"), hexc("9A4B4B")


def round_tower(a, cx, cy, radius, z0, z1, windows=(), g=None):
    a.tube(a.body, HERE, cx, cy, z0, z1, radius - 0.3, radius - 0.3, CORE, 16)
    rows = max(1, round((z1 - z0) / 4.8))
    step = (z1 - z0) / rows
    count = max(9, round(2 * PI * radius / 6.4))
    for r in range(rows):
        for i in range(count):
            t = (i + 0.5 * (r % 2)) * 2 * PI / count
            a.box(a.body, frame(cx, cy, 0, t), (radius, 0, z0 + (r + 0.5) * step), (0.6, 2 * PI * radius / count - 0.25, step - 0.25), rng.choice(WALL))
    for z in windows:
        for i in range(4):
            t = i * PI / 2
            a.window(HERE, cx + math.cos(t) * (radius + 0.3), cy + math.sin(t) * (radius + 0.3), z, t + PI / 2, w=1.8, h=4.2, sill=False)
    a.tube(a.body, HERE, cx, cy, z1 - 1, z1 + 1, radius + 1.2, radius + 1.2, CAP[0], 16)
    a.solid(HERE, (cx, cy, (z0 + z1) / 2), (radius * 1.65, radius * 1.65, z1 - z0), True)


def keep():
    a = Asset("Keep")
    a.footing(HERE, 0, 14, 62, 52, 3)
    a.stone(HERE, 0, 14, 3, 62, 52, 66, 11, 6)
    a.crenels(HERE, (-31, -11.6), (31, -11.6), 69)
    a.crenels(HERE, (-31, 39.6), (31, 39.6), 69)
    a.crenels(HERE, (-30.6, -12), (-30.6, 40), 69)
    a.crenels(HERE, (30.6, -12), (30.6, 40), 69)
    a.stone(HERE, 0, 16, 69, 34, 30, 30, 6, 3.2)
    a.gable(HERE, 0, 16, 99, 34, 30, 24, BLUE, over=3, tile=5.0, ends=WALL[2])
    for sx in (-1, 1):
        for y in (-12, 40):
            round_tower(a, sx * 31, y, 10, -5, 92, (62,))
            a.cone(HERE, sx * 31, y, 93, 13.5, 34, BLUE, 8, 22)
        a.banner(HERE, sx * 18, -12.4, 58, 8, 26, NAVY)
    for x in (-19, -8, 8, 19):
        for z in (30, 50):
            a.window(HERE, x, -12.3, z, w=3.2, h=6, sill=False)
    return a


def keep_front():
    """The gatehouse court, sharing the keep's origin."""
    a = Asset("KeepFront")
    for sx in (-1, 1):
        a.footing(HERE, sx * 27, -44, 30, 6)
        a.stone(HERE, sx * 27, -44, 1.4, 30, 6, 22, 5, 2.8)
        a.crenels(HERE, (sx * 12, -46), (sx * 42, -46), 23.4)
        a.stone(HERE, sx * 41, -28, 1.4, 5, 30, 18, 5, 2.8)
        round_tower(a, sx * 12, -45, 7.5, -5, 36, (22,))
        a.cone(HERE, sx * 12, -45, 37, 10, 18, BLUE, 7, 20)
        a.banner(HERE, sx * 12, -52.6, 30, 6, 16, WINE)
        round_tower(a, sx * 42, -44, 8, -5, 30)
        a.cone(HERE, sx * 42, -44, 31, 10.5, 16, BLUE, 6, 18)
    for i in range(13):
        t = PI * i / 12
        a.box(a.body, HERE, (math.cos(t) * 8, -45, 19 + math.sin(t) * 8), (3.0, 7, 3.0), rng.choice(CAP), tilt=Matrix.Rotation(PI / 2 - t, 3, "Y"))
    a.box(a.body, HERE, (0, -45, 30), (17, 6, 6), WALL[1])
    a.solid(HERE, (0, -45, 30), (17, 6, 6))
    a.door(HERE, 0, -12, 3, half=6, high=11)
    return a


def cathedral():
    a = Asset("Cathedral")
    a.footing(HERE, 0, 8, 46, 92, 3)
    a.stone(HERE, 0, 8, 3, 40, 92, 52, 9, 4.6)
    a.gable(frame(0, 8, 0, PI / 2), 0, 0, 55, 92, 40, 34, SLATE, over=2, side=0.6, tile=5.2, ends=WALL[2])
    for sx in (-1, 1):
        a.stone(HERE, sx * 27, 10, 0, 14, 84, 24, 6, 3)
        for i in range(6):
            y = -26 + i * 15
            a.box(a.body, HERE, (sx * 35.5, y, 14), (3, 3.4, 30), WALL[1])
            a.solid(HERE, (sx * 35.5, y, 14), (3, 3.4, 30))
            a.beam(HERE, (sx * 35, y, 28), (sx * 20.5, y, 46), 2.0, 2.4, WALL[2], (0, 1, 0))
            a.pyramid(HERE, sx * 35.5, y, 29, 2.6, 8, SLATE, 4)
            if i < 5:
                a.window(HERE, sx * 34.3, y + 7.5, 13, sx * PI / 2, w=4, h=11, sill=False)
                a.window(HERE, sx * 20.4, y + 7.5, 40, sx * PI / 2, w=4.4, h=13, sill=False)
        a.add(a.roof, HERE, [(sx * 20, -32, 33), (sx * 35, -32, 24), (sx * 35, 52, 24), (sx * 20, 52, 33)], [(0, 1, 2, 3)] if sx > 0 else [(3, 2, 1, 0)], SLATE[0])
    return a


def cathedral_front():
    """Twin towers, portal and rose window, sharing the nave's origin."""
    a = Asset("CathedralFront")
    for sx in (-1, 1):
        # twin towers with tall spires
        a.footing(HERE, sx * 23, -46, 22, 22, 3)
        a.stone(HERE, sx * 23, -46, 3, 22, 22, 104, 8, 5.2)
        for z in (38, 70):
            a.box(a.body, HERE, (sx * 23, -46, z), (24, 24, 1.6), CAP[0])
        for face, dx, dy in ((0, 0, -11.4), (PI / 2, 11.4, 0), (-PI / 2, -11.4, 0), (PI, 0, 11.4)):
            a.window(HERE, sx * 23 + dx, -46 + dy, 56, face, w=4, h=14, sill=False)
            a.window(HERE, sx * 23 + dx, -46 + dy, 90, face, w=7, h=18, sill=False)
        for px in (-1, 1):
            for py in (-1, 1):
                a.pyramid(HERE, sx * 23 + px * 10, -46 + py * 10, 107, 3.4, 18, SLATE, 4)
        a.pyramid(HERE, sx * 23, -46, 107, 14, 78, SLATE, 8)
    # front: portal, rose window, gable
    a.stone(HERE, 0, -44, 3, 24, 14, 68, 7, 4.2)
    a.add(a.body, HERE, [(-12, -51, 71), (12, -51, 71), (0, -51, 90), (-12, -37, 71), (12, -37, 71), (0, -37, 90)],
          [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], WALL[2])
    a.door(HERE, 0, -51, 3, half=6.5, high=13)
    for i in range(24):
        t = 2 * PI * i / 24
        a.box(a.body, HERE, (math.cos(t) * 9, -51.4, 48 + math.sin(t) * 9), (2.5, 1.2, 1.8), CAP[1], tilt=Matrix.Rotation(PI / 2 - t, 3, "Y"))
    for i in range(12):
        t = 2 * PI * i / 12
        a.beam(HERE, (0, -51.3, 48), (math.cos(t) * 8.4, -51.3, 48 + math.sin(t) * 8.4), 0.6, 0.6, CAP[0])
    disc = [(math.cos(2 * PI * i / 16) * 8.4, -51.05, 48 + math.sin(2 * PI * i / 16) * 8.4) for i in range(16)]
    a.add(a.glow, HERE, disc, [tuple(range(16))], GLOW)
    for z, w in ((3.0, 34), (2.0, 38), (1.0, 42)):
        a.box(a.body, HERE, (0, -54 - (3 - z) * 3, z - 0.5), (w - 18, 3.2, 1), WALL[1])
        a.solid(HERE, (0, -54 - (3 - z) * 3, z / 2), (w - 18, 3.2, z))
    return a


def lighthouse():
    a = Asset("Lighthouse", 512)
    a.tube(a.body, HERE, 0, 0, -12, 4, 15, 14, CAP[0], 18)
    a.solid(HERE, (0, 0, -4), (25, 25, 16))
    for k in range(5):
        z0, z1 = 4 + k * 15, 4 + (k + 1) * 15
        r = 11 - k * 1.1
        a.tube(a.body, HERE, 0, 0, z0, z1, r, r - 1.1, CREAM if k % 2 == 0 else WINE, 18)
        a.solid(HERE, (0, 0, (z0 + z1) / 2), (r * 1.6, r * 1.6, z1 - z0), True)
        a.window(HERE, 0, -(r - 0.4), z0 + 8, w=1.8, h=3, sill=False)
    a.door(HERE, 0, -11, 4, half=2.4, high=5)
    a.tube(a.body, HERE, 0, 0, 79, 80.5, 9.5, 9.5, CAP[1], 18)
    for i in range(16):
        t = 2 * PI * i / 16
        a.box(a.body, HERE, (math.cos(t) * 9, math.sin(t) * 9, 82.5), (0.4, 0.4, 4), METAL)
    a.tube(a.glow, HERE, 0, 0, 80.5, 88, 4.6, 4.6, GLOW, 10)
    for i in range(8):
        t = 2 * PI * i / 8
        a.box(a.body, HERE, (math.cos(t) * 4.9, math.sin(t) * 4.9, 84.2), (0.45, 0.45, 8), METAL)
    a.cone(HERE, 0, 0, 88, 7.5, 11, RUST, 6, 20)
    return a


# -- upper floors: each sits on a 48 x 40 hall whose walls are 20 high, door facing -Y ---------
def storey(a, z, w, d, h, colour, shutter, cy=0.0, windows=(-15, -5, 5, 15)):
    a.plaster(HERE, 0, cy, z, w, d, h, colour)
    for x in windows:
        a.window(HERE, x, cy - d / 2, z + h * 0.52, w=3.0, h=4.2, shutter=shutter)
        a.window(HERE, x, cy + d / 2, z + h * 0.52, PI, w=3.0, h=4.2, sill=False)
    for s in (-1, 1):
        for y in (-9, 9):
            a.window(HERE, s * w / 2, cy + y, z + h * 0.52, s * PI / 2, w=3.0, h=4.2, sill=False)


def ceiling(a, w=50, d=42):
    a.box(a.body, HERE, (0, 0, 20.4), (w, d, 0.8), TIMBER_DARK)
    a.solid(HERE, (0, 0, 20.4), (w, d, 0.8))


def guild_top():
    a = Asset("GuildTop")
    ceiling(a)
    a.brackets(HERE, 0, -20, 20, 48, reach=1.8)
    storey(a, 20.8, 50, 43.6, 14, CREAM, NAVY)
    storey(a, 34.8, 46, 40, 13, OCHRE, NAVY, 0, (-13, 0, 13))
    a.gable(HERE, 0, 0, 47.8, 46, 40, 22, BLUE, over=3, tile=4.2, ends=OCHRE)
    a.gable(frame(0, -13, 0, PI / 2), 0, 0, 47.8, 20, 22, 15, BLUE, over=1.5, side=0.6, tile=3.6, ends=OCHRE)
    a.window(HERE, 0, -23.4, 55, w=5, h=6.5, sill=False)
    for sx in (-1, 1):
        round_tower(a, sx * 25, -19, 6.5, 20, 58, (30, 46))
        a.cone(HERE, sx * 25, -19, 59, 9, 22, BLUE, 8, 20)
        a.banner(HERE, sx * 9, -22.4, 34, 5, 13, WINE)
    a.balcony(HERE, 0, -21.8, 24, 16, 5)
    a.chimney(HERE, 14, 10, 52, 76, 3.4)
    return a


def smith_top():
    a = Asset("SmithTop")
    ceiling(a)
    a.stone(HERE, 0, 0, 20.8, 49, 41, 8, 5, 2.6, solid=True)
    a.gable(HERE, 0, 0, 28.8, 49, 41, 20, SLATE, over=4, tile=4.6, ends=WALL[0])
    for x, top, size in ((-15, 70, 7), (-4, 58, 4)):
        a.chimney(HERE, x, 12, 28, top, size)
    a.glow.box((-15, 12, 70.9), (3.4, 3.4, 0.5), hexc("FF8A3C"))
    a.window(HERE, 0, -20.8, 25, w=10, h=4.6, sill=False)
    a.sign(HERE, 19, -20.6, 19, "anvil")
    return a


def tavern_top():
    a = Asset("TavernTop")
    ceiling(a)
    a.brackets(HERE, 0, -20, 20, 48, reach=2.2)
    storey(a, 20.8, 51, 44.4, 13, ROSE, TEAL, -0.4)
    a.gable(HERE, 0, -0.4, 33.8, 51, 44.4, 19, RUST, over=2.8, tile=4.2, ends=ROSE)
    for x in (-13, 13):
        a.gable(frame(x, -16, 0, PI / 2), 0, 0, 33.8, 17, 15, 11, RUST, over=1.2, side=0.4, tile=3.4, ends=ROSE, solid=False)
        a.window(HERE, x, -24.8, 39.5, w=3.4, h=4)
    a.sign(HERE, 20, -22.6, 19, "mug")
    a.chimney(HERE, -16, 9, 38, 60, 3.2)
    a.chimney(HERE, 17, 9, 38, 56, 2.6)
    return a


def bake_top():
    a = Asset("BakeTop")
    ceiling(a)
    storey(a, 20.8, 49, 41, 11, OCHRE, WINE, 0, (-12, 12))
    a.gable(HERE, 0, 0, 31.8, 49, 41, 17, AMBER, over=3.5, tile=4.2, ends=OCHRE)
    # the bread oven, a fat domed stack on the back corner
    round_tower(a, 25, 12, 7, 0, 44)
    for k, (r, z) in enumerate(((7.4, 44), (6.0, 47), (3.8, 49.6))):
        a.tube(a.body, HERE, 25, 12, z, z + 3, r, r * 0.72, AMBER[k], 14)
    a.chimney(HERE, 25, 12, 51, 62, 3.0)
    a.sign(HERE, -20, -20.6, 19, "loaf")
    a.balcony(HERE, 0, -20.5, 21.4, 14, 4)
    return a


def library_top():
    a = Asset("LibraryTop")
    ceiling(a)
    a.stone(HERE, 0, 0, 20.8, 49, 41, 12, 5, 2.6)
    for x in (-18, -9, 0, 9, 18):
        a.window(HERE, x, -20.9, 27, w=3.2, h=8, sill=False)
    a.gable(HERE, 0, 0, 32.8, 49, 41, 14, SLATE, over=2.4, tile=4.4, ends=WALL[2])
    round_tower(a, 0, 6, 13, 32, 86, (54, 72))
    for k in range(6):
        t0, t1 = PI / 2 * k / 6, PI / 2 * (k + 1) / 6
        a.tube(a.roof, HERE, 0, 6, 87 + math.sin(t0) * 15, 87 + math.sin(t1) * 15, 14.6 * math.cos(t0), max(1.2, 14.6 * math.cos(t1)), SLATE[k % 4], 18)
    a.solid(HERE, (0, 6, 93), (20, 20, 12))
    a.box(a.roof, HERE, (0, 6, 105), (0.6, 0.6, 7), METAL)
    a.box(a.roof, HERE, (0, 6, 109), (2, 2, 2), GOLD, 0.4)
    a.sign(HERE, 20, -20.6, 19, "book")
    return a


def tailor_top():
    a = Asset("TailorTop")
    ceiling(a)
    a.brackets(HERE, 0, -20, 20, 48, reach=2.0)
    storey(a, 20.8, 50, 44, 12, SKY, WINE, -0.5, (-14, 0, 14))
    a.balcony(HERE, 0, -22.5, 21.4, 30, 4)
    for x, colour in ((-12, PLUM[0]), (-6, ROSE), (0, TEAL), (6, GOLD), (12, WINE)):
        a.banner(HERE, x, -26.2, 24.2, 3.4, 5.5, colour)
    a.gable(frame(0, -0.5, 0, PI / 2), 0, 0, 32.8, 44, 50, 22, PLUM, over=2.6, tile=4.4, ends=SKY)
    a.window(HERE, 0, -22.6, 40, w=5, h=6)
    a.sign(HERE, -21, -22.4, 19, "needle")
    a.chimney(HERE, 14, 8, 38, 58, 2.8)
    return a


def inn_top():
    a = Asset("InnTop")
    ceiling(a)
    a.brackets(HERE, 0, -20, 20, 48, reach=1.6)
    storey(a, 20.8, 50, 43.2, 12, CREAM, TEAL, -0.2)
    a.brackets(HERE, 0, -21.8, 32.8, 50, reach=1.2)
    storey(a, 32.8, 52, 45.6, 11, SAGE, TEAL, -0.6)
    a.gable(HERE, 0, -0.6, 43.8, 52, 45.6, 20, GREEN, over=2.6, tile=4.4, ends=SAGE)
    for x in (-15, 0, 15):
        a.gable(frame(x, -18, 0, PI / 2), 0, 0, 43.8, 14, 11, 9, GREEN, over=0.9, side=0.3, tile=3.2, ends=SAGE, solid=False)
        a.window(HERE, x, -25.4, 48, w=2.8, h=3.4)
    a.balcony(HERE, 0, -22, 21.6, 46, 4.4)
    a.sign(HERE, 22, -22.4, 19, "mug")
    for x in (-18, 18):
        a.chimney(HERE, x, 8, 50, 70, 3.0)
    return a


def store_top():
    a = Asset("StoreTop")
    ceiling(a)
    storey(a, 20.8, 49, 41, 11, SAGE, NAVY, 0, (-15, 15))
    a.gable(frame(0, 0, 0, PI / 2), 0, 0, 31.8, 41, 49, 20, AMBER, over=2.6, tile=4.4, ends=SAGE)
    a.door(HERE, 0, -20.6, 21, half=3, high=5.5)
    a.beam(HERE, (0, -20, 36), (0, -28, 36), 1.0, 1.0, TIMBER_DARK, (1, 0, 0))
    a.box(a.body, HERE, (0, -27, 31), (0.2, 0.2, 10), METAL)
    a.box(a.body, HERE, (0, -27, 25), (3.6, 3.6, 3.2), AMBER[2], 0.1)
    a.sign(HERE, 20, -20.6, 19, "crate")
    a.chimney(HERE, -14, 8, 36, 54, 2.8)
    return a


def forge_yard():
    """An open smithing shed: furnace, anvils, quench trough, weapon racks."""
    a = Asset("ForgeYard")
    for x in (-18, 0, 18):
        for y in (-12, 12):
            a.box(a.body, HERE, (x, y, 7), (1.4, 1.4, 16), TIMBER)
            a.solid(HERE, (x, y, 7), (1.4, 1.4, 16))
        a.beam(HERE, (x, -12, 13.6), (x, -8, 15), 0.7, 0.7, TIMBER_DARK, (1, 0, 0))
    a.gable(HERE, 0, 0, 15, 40, 28, 9, SLATE, over=2, tile=4.2, ends=None)
    a.stone(HERE, -10, 9, -1, 12, 8, 9, 3.4, 2.0)
    a.glow.box((-10, 4.8, 4.6), (6, 0.3, 3.4), hexc("FF8A3C"))
    a.box(a.body, HERE, (-10, 4.6, 7.2), (8, 0.8, 1.4), CAP[0])
    a.chimney(HERE, -10, 10, 8, 38, 4.4)
    for x, y in ((-6, -3), (5, -1)):
        a.box(a.body, HERE, (x, y, 1.1), (2.2, 2.2, 2.2), TIMBER_DARK)
        a.box(a.body, HERE, (x, y, 2.7), (4.4, 1.7, 1.0), METAL, 0.2)
        a.box(a.body, HERE, (x + 2.6, y, 2.8), (1.4, 0.8, 0.6), METAL, 0.1)
        a.solid(HERE, (x, y, 1.6), (4.4, 2, 3.2))
    a.box(a.body, HERE, (12, 6, 1.3), (8, 4, 2.6), TIMBER)
    a.box(a.body, HERE, (12, 6, 2.7), (7.2, 3.2, 0.2), BLUE[1])
    a.solid(HERE, (12, 6, 1.3), (8, 4, 2.6))
    a.box(a.body, HERE, (11, 12, 6.4), (12, 0.5, 0.6), TIMBER_DARK)
    for i in range(7):
        x = 6 + i * 1.7
        a.box(a.body, HERE, (x, 11.6, 5.2), (0.45, 0.2, 7), CAP[1])
        a.box(a.body, HERE, (x, 11.4, 7.6), (1.5, 0.35, 0.4), TIMBER_DARK)
    return a


def ship():
    a = Asset("Ship", 512)
    stations = [(-34, 0.5, 6.5), (-24, 6.5, 4.5), (-8, 9.5, 3.8), (10, 9.5, 3.8), (24, 8, 5.5), (30, 6, 8.5)]
    for (y0, w0, h0), (y1, w1, h1) in zip(stations, stations[1:]):
        for s in (-1, 1):
            a.add(a.body, HERE, [(s * w0 * 0.35, y0, -4), (s * w1 * 0.35, y1, -4), (s * w1, y1, h1), (s * w0, y0, h0)], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], TIMBER)
            a.beam(HERE, (s * w0, y0, h0), (s * w1, y1, h1), 0.9, 0.9, TIMBER_DARK, (s, 0, 0))
        a.add(a.body, HERE, [(-w0 * 0.35, y0, -4), (-w1 * 0.35, y1, -4), (w1 * 0.35, y1, -4), (w0 * 0.35, y0, -4)], [(3, 2, 1, 0)], TIMBER_DARK)
        a.add(a.body, HERE, [(-w0 * 0.9, y0, 3), (w0 * 0.9, y0, 3), (w1 * 0.9, y1, 3), (-w1 * 0.9, y1, 3)], [(0, 1, 2, 3)], rng.choice(AMBER))
    a.add(a.body, HERE, [(-6, 30, 8.5), (6, 30, 8.5), (2.1, 30, -4), (-2.1, 30, -4)], [(0, 1, 2, 3)], TIMBER_DARK)
    a.solid(HERE, (0, -2, -0.5), (16, 54, 7))
    for y, h in ((-12, 46), (10, 56)):
        a.box(a.body, HERE, (0, y, h / 2), (1.3, 1.3, h), TIMBER_DARK)
        for z, w, tall in ((h * 0.82, 16, 12), (h * 0.5, 22, 15)):
            a.box(a.body, HERE, (0, y, z + tall / 2), (w + 2, 0.7, 0.7), TIMBER_DARK)
            verts = []
            for row in range(4):
                f = row / 3
                bulge = math.sin(f * PI) * 2.6
                verts += [(-w / 2, y - 0.8 - bulge, z + tall / 2 - f * tall), (0, y - 1.6 - bulge * 1.3, z + tall / 2 - f * tall), (w / 2, y - 0.8 - bulge, z + tall / 2 - f * tall)]
            faces = [(r * 3 + c, r * 3 + c + 1, r * 3 + c + 4, r * 3 + c + 3) for r in range(3) for c in range(2)]
            a.add(a.body, HERE, verts, faces, CREAM)
            a.add(a.body, HERE, [(x, py + 0.12, pz) for x, py, pz in verts], [tuple(reversed(f)) for f in faces], CREAM)
        a.box(a.body, HERE, (2.4, y, h + 1), (4.4, 0.15, 2.2), WINE)
    a.beam(HERE, (0, -30, 7), (0, -44, 13), 0.8, 0.8, TIMBER_DARK, (1, 0, 0))
    for x in (-3, 3):
        a.window(HERE, x, 29.6, 6, PI, w=2.4, h=2.4, sill=False)
    return a


def retain():
    """24 studs of dressed retaining wall, 24 high, running along X; its face is toward -Y."""
    a = Asset("Retain", 512)
    a.stone(HERE, 0, 0, 0, 24, 5, 24, 5.2, 2.4, solid=False)
    for x in (-12, 0, 12):
        a.box(a.body, HERE, (x, -3.2, 10), (2.6, 2.0, 20), rng.choice(WALL), 0.25)
        a.box(a.body, HERE, (x, -3.3, 20.4), (3.2, 2.4, 1.0), CAP[1], 0.2)
    a.box(a.body, HERE, (0, -0.4, 24.4), (24.2, 6.4, 0.9), CAP[0])
    for i in range(9):
        a.box(a.body, HERE, (-10.6 + i * 2.65, -2.6, 26), (0.8, 0.8, 2.4), WALL[2])
    a.box(a.body, HERE, (0, -2.6, 27.4), (24.2, 1.3, 0.5), CAP[1])
    a.solid(HERE, (0, 0, 12), (24, 5, 24), True)
    a.solid(HERE, (0, -2.6, 26), (24, 1.2, 3.4))
    return a


def pier():
    """A tall bridge pier 100 studs high with the springing of two arches; its top is the deck."""
    a = Asset("Pier", 512)
    a.stone(HERE, 0, 0, -100, 22, 12, 96, 6, 4, solid=True)
    a.box(a.body, HERE, (0, 0, -100 + 4), (26, 18, 8), CAP[0])
    for s in (-1, 1):
        for i in range(12):
            t = PI / 2 * i / 11
            y = s * (6 + (1 - math.cos(t)) * 24)
            z = -30 + math.sin(t) * 27
            a.box(a.body, HERE, (0, y, z), (20, 5.4, 3.6), rng.choice(WALL), tilt=Matrix.Rotation(s * (PI / 2 - t), 3, "X"))
        a.box(a.body, HERE, (0, s * 24, -2.6), (22, 14, 3), WALL[1])
    a.box(a.body, HERE, (0, 0, -2.6), (23, 14, 3), CAP[0])
    return a


def bridge_tower():
    """A gatehouse that stands over a road: opening 22 wide and 24 high, along Y."""
    a = Asset("BridgeTower")
    for s in (-1, 1):
        a.stone(HERE, s * 17, 0, -6, 12, 18, 48, 5, 2.8)
        a.cone(HERE, s * 17, 0, 52, 9.5, 24, BLUE, 8, 20)
        round_tower(a, s * 17, 0, 6, 42, 52)
        a.window(HERE, s * 17, -9.2, 14, w=2.4, h=5, sill=False)
        a.window(HERE, s * 17, 9.2, 14, PI, w=2.4, h=5, sill=False)
        a.banner(HERE, s * 17, -9.6, 34, 5, 13, WINE)
    a.stone(HERE, 0, 0, 26, 22, 14, 16, 5, 2.8)
    for i in range(13):
        t = PI * i / 12
        for y in (-7.4, 7.4):
            a.box(a.body, HERE, (math.cos(t) * 11, y, 17 + math.sin(t) * 9), (2.8, 1.6, 2.8), rng.choice(CAP), tilt=Matrix.Rotation(PI / 2 - t, 3, "Y"))
    for x in (-5, 5):
        a.window(HERE, x, -7.2, 35, w=2.6, h=4, sill=False)
        a.window(HERE, x, 7.2, 35, PI, w=2.6, h=4, sill=False)
    a.gable(HERE, 0, 0, 42, 22, 14, 10, BLUE, over=1.4, tile=3.4, ends=None)
    return a


ASSETS = [keep(), keep_front(), cathedral(), cathedral_front(), lighthouse(), guild_top(), smith_top(), tavern_top(), bake_top(), library_top(), tailor_top(), inn_top(), store_top(), forge_yard(), ship(), retain(), pier(), bridge_tower()]
SOLIDS = publish(ASSETS, 320)
