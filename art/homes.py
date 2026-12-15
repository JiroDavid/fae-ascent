"""Ten house shapes for the town, so no two neighbours match. Front faces -Y, origin at the ground."""
import math

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\parts.py").read())

PI = math.pi
TEAL, NAVY, WINE = hexc("3F8F7E"), hexc("3E6FA0"), hexc("9A4B4B")


def home1():
    """Jettied two storey with its gable to the street."""
    a = Asset("Home1")
    a.footing(HERE, 0, 0, 16, 18)
    a.stone(HERE, 0, 0, 1.4, 16, 18, 8.6)
    a.door(HERE, -3.6, -9, 1.4)
    a.window(HERE, 3.6, -9, 5.8, w=3.4)
    a.brackets(HERE, 0, -9, 10.6, 17)
    a.plaster(HERE, 0, -0.6, 10, 18, 20.4, 9)
    for x in (-4.5, 4.5):
        a.window(HERE, x, -10.8, 14.6, shutter=TEAL)
    for s in (-1, 1):
        a.window(HERE, s * 9, -1, 14.6, s * PI / 2, shutter=TEAL, sill=False)
    turn = frame(0, -0.6, 0, PI / 2)
    a.gable(turn, 0, 0, 19, 20.4, 18, 12, BLUE)
    a.window(HERE, 0, -10.8, 22.8, w=2.6, h=3.0)
    a.chimney(HERE, 5.5, 4, 22, 33)
    return a


def home2():
    """L shaped, with a small front court."""
    a = Asset("Home2")
    a.footing(HERE, -5, 0, 12, 24)
    a.footing(HERE, 6, 6, 12, 12)
    for cx, cy, w, d in ((-5, 0, 12, 24), (6, 6, 10, 12)):
        a.stone(HERE, cx, cy, 1.4, w, d, 8)
        a.plaster(HERE, cx, cy, 9.4, w + 1.2, d + 1.2, 8.6, ROSE)
    a.gable(frame(-5, 0, 0, PI / 2), 0, 0, 18, 25.2, 13.2, 9, RUST, ends=ROSE)
    a.gable(HERE, 6.5, 6, 18, 11, 13.2, 9, RUST, side=0.4, ends=ROSE)
    a.door(HERE, 5, 0, 1.4)
    a.window(HERE, -5, -12, 5.6, w=3.2)
    a.window(HERE, -5, -12.6, 13.8, shutter=NAVY)
    a.window(HERE, 7, -0.6, 13.8, shutter=NAVY)
    a.window(HERE, -11.6, -4, 13.8, -PI / 2, shutter=NAVY, sill=False)
    a.window(HERE, -11.6, 6, 13.8, -PI / 2, shutter=NAVY, sill=False)
    a.window(HERE, -11, -2, 5.6, -PI / 2, sill=False)
    a.chimney(HERE, 8, 9, 20, 30)
    return a


def home3():
    """Two piers and a house across the top: walk under it."""
    a = Asset("Home3")
    for s in (-1, 1):
        x = s * 8.5
        a.footing(HERE, x, 0, 7, 14)
        a.stone(HERE, x, 0, 1.4, 7, 14, 10.6)
        a.window(HERE, x, -7, 6.4, w=2.0, h=2.8)
    for i in range(11):
        t = PI * i / 10
        for y in (-6.6, 6.6):
            a.box(a.body, HERE, (math.cos(t) * 5.4, y, 8.2 + math.sin(t) * 3.6), (1.6, 1.0, 1.1), rng.choice(WALL),
                  tilt=Matrix.Rotation(PI / 2 - t, 3, "Y"))
    a.box(a.body, HERE, (0, 0, 12.4), (25, 15.4, 0.8), TIMBER)
    a.plaster(HERE, 0, 0, 12.8, 25, 15.4, 9.4, SAGE)
    for x in (-7.5, 0, 7.5):
        a.window(HERE, x, -7.7, 17.6, shutter=WINE)
        a.window(HERE, x, 7.7, 17.6, PI, sill=False)
    a.gable(HERE, 0, 0, 22.2, 25, 15.4, 10, GREEN, ends=SAGE)
    a.door(HERE, -8.5, 7, 1.4, PI, 1.6, 3.6)
    a.chimney(HERE, 9, 3, 25, 35)
    return a


def home4():
    """Narrow and tall, four floors with a balcony."""
    a = Asset("Home4")
    a.footing(HERE, 0, 0, 12, 13)
    a.stone(HERE, 0, 0, 1.4, 12, 13, 9)
    a.door(HERE, 0, -6.5, 1.4, half=2.0)
    z = 10.4
    for i, (w, d, colour) in enumerate(((13, 14, OCHRE), (13, 14, OCHRE), (14.2, 15.2, CREAM))):
        a.plaster(HERE, 0, 0, z, w, d, 8, colour)
        for x in (-3, 3):
            a.window(HERE, x, -d / 2, z + 4.2, w=2.2, shutter=WINE if i != 1 else None, sill=i != 1)
        for s in (-1, 1):
            a.window(HERE, s * w / 2, 0, z + 4.2, s * PI / 2, sill=False)
        z += 8
    a.balcony(HERE, 0, -7, 19, 11, 3)
    a.brackets(HERE, 0, -7, 26.4, 13, reach=0.7)
    a.gable(frame(0, 0, 0, PI / 2), 0, 0, z, 15.2, 14.2, 14, PLUM)
    a.window(HERE, 0, -7.6, z + 4.4, w=2.2, h=2.8)
    a.chimney(HERE, -4, 4, z + 2, z + 15)
    return a


def home5():
    """A house with a round turret on the corner."""
    a = Asset("Home5")
    a.footing(HERE, 2, 0, 18, 15)
    a.stone(HERE, 2, 0, 1.4, 18, 15, 8.6)
    a.plaster(HERE, 2, 0, 10, 19, 16, 9, SKY)
    a.gable(HERE, 2, 0, 19, 19, 16, 11, RUST, ends=SKY)
    a.tube(a.body, HERE, -9, -5.5, -5, 28, 6.0, 6.0, CORE, 16)
    for r in range(12):
        for i in range(16):
            t = (i + 0.5 * (r % 2)) * 2 * PI / 16
            a.box(a.body, frame(-9, -5.5, 0, t), (6.05, 0, 1.2 + r * 2.3), (0.55, 2.2, 2.05), rng.choice(WALL))
    a.solid(HERE, (-9, -5.5, 14), (9.6, 9.6, 28), True)
    for z in (13, 21.5):
        for t in (-PI / 2, -PI):
            a.window(HERE, -9 + math.cos(t) * 6.3, -5.5 + math.sin(t) * 6.3, z, t + PI / 2, w=1.8, h=3.2, sill=False)
    a.tube(a.body, HERE, -9, -5.5, 27.6, 29, 7.0, 7.0, CAP[0], 16)
    a.cone(HERE, -9, -5.5, 29, 7.8, 15, BLUE, 9, 22)
    a.door(HERE, 2, -7.5, 1.4)
    a.window(HERE, 7.6, -7.5, 5.8, w=2.6)
    for x in (0, 7.5):
        a.window(HERE, x, -8, 14.6, shutter=TEAL)
    a.window(HERE, 11.5, 0, 14.6, PI / 2, shutter=TEAL, sill=False)
    a.chimney(HERE, 8, 4, 22, 32)
    return a


def home6():
    """Long low stone cottage with a big roof and dormers."""
    a = Asset("Home6")
    a.footing(HERE, 0, 0, 26, 14)
    a.stone(HERE, 0, 0, 1.4, 26, 14, 8)
    a.gable(HERE, 0, 0, 9.4, 26, 14, 12, AMBER, over=2.4, ends=OCHRE)
    for x in (-7, 7):
        dormer = frame(x, -4.2, 0, PI / 2)
        a.plaster(HERE, x, -5.0, 11.4, 5.4, 4.4, 4.4, OCHRE, braces=False, solid=False)
        a.gable(dormer, -0.6, 0, 15.8, 5.0, 5.4, 3.4, AMBER, over=0.7, side=0.3, ends=OCHRE, tile=2.2, solid=False)
        a.window(HERE, x, -7.2, 13.6, w=2.4, h=2.4, sill=False)
    a.door(HERE, 0, -7, 1.4, half=2.2, high=3.8)
    for x in (-8.5, 8.5):
        a.window(HERE, x, -7, 5.4, w=3.6, shutter=NAVY)
    for s in (-1, 1):
        a.window(HERE, s * 13, 0, 5.4, s * PI / 2, sill=False)
    a.chimney(HERE, 10, 2, 12, 24, 3)
    return a


def home7():
    """Three floors, each reaching further over a porch on posts."""
    a = Asset("Home7")
    a.footing(HERE, 0, 2, 17, 11)
    a.plaster(HERE, 0, 2, 1.4, 17, 11, 9, CREAM, braces=False)
    a.door(HERE, -4, -3.5, 1.4, half=1.8, high=4.0)
    a.window(HERE, 3.6, -3.5, 5.6, w=4.0)
    for x in (-8.6, 0, 8.6):
        a.box(a.body, HERE, (x, -8, 5.2), (1.0, 1.0, 10.4), TIMBER)
        a.box(a.body, HERE, (x, -8, 0.6), (1.7, 1.7, 1.2), WALL[0])
        a.solid(HERE, (x, -8, 5.2), (1.0, 1.0, 10.4))
        for s in (-1, 1):
            if abs(x + s * 2.4) < 9:
                a.beam(HERE, (x, -8, 7.6), (x + s * 2.4, -8, 10.2), 0.5, 0.5, TIMBER_DARK)
    a.box(a.body, HERE, (0, -0.4, 10.8), (19, 16.8, 0.8), TIMBER_DARK)
    a.plaster(HERE, 0, -0.4, 11.2, 18.6, 16.4, 8.4, OCHRE)
    a.brackets(HERE, 0, -8.6, 20, 19, reach=1.0)
    a.plaster(HERE, 0, -1.0, 19.6, 19.6, 17.8, 8.4, OCHRE)
    for x in (-5, 5):
        a.window(HERE, x, -8.6, 15.4, shutter=WINE)
        a.window(HERE, x, -9.9, 23.8, shutter=WINE, sill=False)
    a.window(HERE, 0, -9.9, 23.8, w=3.0)
    for s in (-1, 1):
        a.window(HERE, s * 9.8, 0, 23.8, s * PI / 2, sill=False)
    a.gable(HERE, 0, -1, 28, 19.6, 17.8, 12, GREEN, ends=OCHRE)
    a.sign(HERE, 8.6, -8.2, 9.6, "crate")
    a.chimney(HERE, -6, 3, 32, 42)
    return a


def home8():
    """A terrace of three narrow gables."""
    a = Asset("Home8")
    a.footing(HERE, 0, 0, 27, 13)
    for x, h, colour, roof, shutter in ((-9, 17, ROSE, BLUE, NAVY), (0, 22, CREAM, RUST, TEAL), (9, 15, SKY, PLUM, WINE)):
        a.stone(HERE, x, 0, 1.4, 9, 13, 8)
        a.plaster(HERE, x, -0.4, 9.4, 9, 13.8, h - 8, colour)
        turn = frame(x, -0.4, 0, PI / 2)
        a.gable(turn, 0, 0, h + 1.4, 13.8, 9, 8.5, roof, over=0.5, side=0.9, ends=colour, tile=2.6)
        a.door(HERE, x, -6.5, 1.4, half=1.5, high=3.6)
        a.window(HERE, x, -7.3, 13.6, shutter=shutter)
        if h > 16:
            a.window(HERE, x, -7.3, 19.4, w=2.0, h=2.6, sill=False)
    a.chimney(HERE, -4.5, 3, 18, 30, 2.0)
    a.chimney(HERE, 5, 3, 22, 34, 2.0)
    return a


def home9():
    """Stone below, a stair up the side to a balcony door."""
    a = Asset("Home9")
    a.footing(HERE, -2, 0, 17, 15)
    a.stone(HERE, -2, 0, 1.4, 17, 15, 9.6)
    a.plaster(HERE, -2, 0, 11, 17, 15, 9, SAGE)
    a.gable(HERE, -2, 0, 20, 17, 15, 10.5, AMBER, ends=SAGE)
    steps = 13
    for i in range(steps):
        z = 11 * (i + 1) / steps
        y = 7.5 - 15 * (i + 0.5) / steps
        a.box(a.body, HERE, (9, y, z / 2), (4.6, 15 / steps, z), rng.choice(WALL))
        a.solid(HERE, (9, y, z / 2), (4.6, 15 / steps, z))
        a.box(a.body, HERE, (11.2, y, z + 1.6), (0.4, 0.4, 3.2), TIMBER_DARK)
    a.beam(HERE, (11.2, 6.9, 4.0), (11.2, -6.9, 14.2), 0.5, 0.5, TIMBER, (1, 0, 0))
    a.box(a.body, HERE, (9, -9.3, 10.75), (5, 3.8, 0.5), TIMBER)
    a.solid(HERE, (9, -9.3, 10.75), (5, 3.8, 0.5))
    a.box(a.body, HERE, (9, -10.6, 5.2), (0.8, 0.8, 10.6), TIMBER)
    a.door(HERE, 6.5, -5, 11, PI / 2, 1.5, 3.8)
    a.door(HERE, -5, -7.5, 1.4)
    a.window(HERE, 1.6, -7.5, 6, w=2.6)
    for x in (-6, 2):
        a.window(HERE, x, -7.5, 15.6, shutter=NAVY)
    a.window(HERE, -10.5, 0, 15.6, -PI / 2, shutter=NAVY, sill=False)
    a.chimney(HERE, -7, 3, 23, 33)
    return a


def home10():
    """An open loggia below a long upper room."""
    a = Asset("Home10")
    a.footing(HERE, 0, 0, 24, 16)
    a.stone(HERE, 0, 4.5, 1.4, 24, 7, 9)
    for x in (-11.2, -5.6, 0, 5.6, 11.2):
        a.box(a.body, HERE, (x, -7.2, 5.9), (1.3, 1.3, 9), WALL[2])
        a.box(a.body, HERE, (x, -7.2, 10.1), (2.0, 2.0, 0.7), CAP[1])
        a.solid(HERE, (x, -7.2, 5.9), (1.3, 1.3, 9))
    for x in (-8.4, -2.8, 2.8, 8.4):
        for i in range(9):
            t = PI * i / 8
            a.box(a.body, HERE, (x + math.cos(t) * 2.4, -7.2, 7.9 + math.sin(t) * 2.2), (1.0, 1.0, 0.8), rng.choice(WALL),
                  tilt=Matrix.Rotation(PI / 2 - t, 3, "Y"))
    a.box(a.body, HERE, (0, 0, 10.8), (25, 17, 0.8), TIMBER)
    a.plaster(HERE, 0, 0, 11.2, 24.6, 16.6, 9, ROSE)
    for x in (-8, 0, 8):
        a.window(HERE, x, -8.3, 15.8, w=3.0, shutter=TEAL)
    for s in (-1, 1):
        a.window(HERE, s * 12.3, 0, 15.8, s * PI / 2, sill=False)
    a.gable(HERE, 0, 0, 20.2, 24.6, 16.6, 11, PLUM, ends=ROSE)
    a.door(HERE, -5, 1, 1.4, half=1.7, high=3.8)
    a.window(HERE, 4, 1, 5.8, w=4)
    a.chimney(HERE, 8, 3, 24, 34)
    return a


ASSETS = [home1(), home2(), home3(), home4(), home5(), home6(), home7(), home8(), home9(), home10()]
SOLIDS = publish(ASSETS, 80)
