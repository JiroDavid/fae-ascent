"""The rapier abilities (zephyrin): five phrases, each with a picture of its own to hold.

q  a salute, then she is a dart: spine, arm and blade one flat line over the ground
e  five touches from five sides, each one out and back, a circle with the point, the sixth rises through its heart
r  one level turn that closes into a tall upright blade, and a court bow that throws it open
c  a spiral from the ground to over her head, cast forward, and she leans back against the wind
x  a kneeling salute, straight up to the sky, a dive onto the point, two cuts, and the longest lunge she has
"""
import heavy6
from zephyrin_home import Fencer, HOME, REST, FEET, EDGE

HEEL = FEET["left_foot"]
FRONT = FEET["right_foot"]


def at(yaw, to, lift, blade, tilt, slide=0.0, **more):
    """A row of the sweep with the arm given as the root sees it, like the blade: 0 is ahead, 90 to her left."""
    return dict(yaw=yaw, arm=to - yaw, lift=lift, blade=blade, tilt=tilt, slide=slide, **more)


class Point(Fencer):
    """A rapier is round, so its edge does not have to lead a cut: it only ever turns as much as the way home asks."""
    def sweep(self, rows, edges=None):
        real = heavy6.least_roll
        heavy6.least_roll = lambda path, *more: real([(f, aim, (0, 0, 0)) for f, aim, _ in path], *more)
        try:
            return super().sweep(rows, edges)
        finally:
            heavy6.least_roll = real


def turned(t=360):
    return {**REST, "yaw": REST["yaw"] + t, "blade": REST["blade"] + t, "la": REST["la"] + t}


def marks(c, **times):
    for name, f in times.items():
        c.mark(name, f)


def begin(name, length):
    c = Point("zephyrin_" + name, length)
    c.guard(0)
    return c


def feet(c, frame, right=None, left=None, ease=None, **more):
    if right:
        more["right_foot"] = right
    if left:
        more["left_foot"] = left
    c.key(frame, ease, **more)


def q():
    c = begin("q", 65)
    c.sweep({
        0: REST,
        4: at(34, 22, 6, 2, 84, -0.3, lean=-3, y=-0.06, z=0.1, la=150, lu=-46, ls=0),
        9: at(33, 22, 10, 2, 88, -0.3, lean=-5, y=-0.02, z=0.12, la=150, lu=-46),
        13: at(14, -74, -34, 0, 8, -0.35, lean=16, y=-1.05, z=0.55, la=120, lu=-10),
        15: at(12, -78, -36, 0, 3, -0.35, lean=26, y=-1.15, z=0.4, la=124, lu=0),
        17: at(20, -30, -16, 0, 2, 0.3, lean=54, y=-0.5, z=-0.5, la=150, lu=6, ls=0.2),
        19: at(34, 0, 3, 0, 1, 0.7, lean=80, y=0.35, z=-1.3, la=158, lu=14, ls=0.12),
        24: at(36, 0, 2, 0, 0, 0.7, lean=82, y=0.32, z=-1.5, la=160, lu=18, ls=0.12),
        28: at(74, 0, 0, 0, -2, 0.7, lean=34, y=-1.1, z=-1.7, la=178, lu=18, ls=0.12),
        31: at(82, 0, 0, 0, -3, 0.45, lean=28, y=-1.34, z=-1.8, la=182, lu=8, ls=0.12),
        44: at(82, 0, -2, 0, -4, 0.3, lean=28, y=-1.4, z=-1.8, la=182, lu=4, ls=0.12),
        55: at(66, -2, -12, 2, 8, 0, lean=8, y=-0.75, z=-0.5, la=172, lu=26, ls=0),
        65: REST}, {0: EDGE, 65: EDGE})
    feet(c, 4, (0.3, -0.25, 0, 0), (-0.3, 0.15, 0, 50))
    feet(c, 9, (0.3, -0.25, 0, 0), (-0.3, 0.15, 0, 50))
    feet(c, 13, (0.4, -0.9, 0, 0), (-0.45, 1.5, 0, 40))
    feet(c, 15, (0.4, -0.9, 0, 0), (-0.45, 1.5, 0, 40), ride=0)
    feet(c, 19, (0.42, 0.1, 0, 0), (-0.42, 0.5, 0.1, 0), "linear", ride=1)
    feet(c, 24, (0.42, -0.1, 0, 0), (-0.42, 0.6, 0.15, 0), "linear", ride=1)
    feet(c, 28, (0.3, -3.8, 0, 0), (-0.36, 0.9, 0.2, 70), "inout", ride=0)
    feet(c, 31, None, (-0.36, 0.7, 0, 78), "out")
    feet(c, 45, (0.3, -3.8, 0, 0), (-0.36, 0.7, 0, 78))
    c.guard(65, "inout")
    marks(c, salute=4, gone=15, trail_on=15, hit1=19, land=28, trail_off=29, recover=49)
    return c


# where the five touches go (degrees to her left, up) and from where the arm comes for them
PETALS = [((-15, 12), (-62, -40)), ((-12, -16), (-80, 22)), ((13, -17), (-50, 40)), ((17, 13), (-66, -34)), ((0, 33), (-30, -56))]


def e():
    c = begin("e", 98)
    rows = {0: REST}
    for i, ((a, up), (b, low)) in enumerate(PETALS):
        f = 12 + 8 * i
        deep = -0.75 - 0.06 * i - (0.2 if up < 0 else 0)
        out = dict(lean=16 - up * 0.45, side=-a * 0.3, y=deep, z=-1.15 - 0.08 * i, la=178 - a, lu=10 - up * 0.6, ls=0.12)
        rows[f - 4] = at(20, b, low, a, up, -0.35, lean=-3, side=a * 0.2, y=deep + 0.16, z=0.1, la=140, lu=34, ls=-0.1)
        rows[f - 3] = at(24, b * 0.92, low * 0.9, a, up, -0.35, lean=-2, z=-0.02)
        rows[f] = at(80, a, up, a, up, 0.7, **out)
        rows[f + 1] = at(83, a, up, a, up, 0.55, **{**out, "z": out["z"] - 0.1})
    rows.update({
        50: at(40, -18, -8, 26, 6, -0.3, lean=-6, side=0, y=-0.3, z=0.35, la=150, lu=30, ls=0),
        52: at(39, -20, -10, 10, 30, -0.3, lean=-7),
        54: at(38, -24, -12, -20, 22, -0.3, lean=-8, y=-0.36, z=0.42),
        56: at(34, -34, -20, -20, -8, -0.33, lean=-9, y=-0.6, z=0.5),
        58: at(28, -48, -30, 0, -2, -0.35, lean=-10, y=-0.85, z=0.6, la=142, lu=50, ls=-0.1),
        59: at(28, -50, -32, 0, 0, -0.35, lean=-9, y=-0.9, z=0.55),
        60: at(46, -30, -18, 0, 0, 0.1, lean=4, z=-0.4),
        62: at(86, 0, 15, 0, 11, 0.7, lean=16, y=-0.75, z=-1.9, la=182, lu=-14, ls=0.12),
        65: at(90, 0, 17, 0, 14, 0.5, lean=21, y=-0.72, z=-2.15, la=184, lu=-20, ls=0.12),
        78: at(90, 0, 15, 0, 12, 0.3, lean=22, y=-0.82, z=-2.15, la=184, lu=-22, ls=0.12),
        88: at(66, -2, -12, 2, 8, 0, lean=8, y=-0.8, z=-0.6, la=172, lu=24, ls=0),
        98: REST})
    c.sweep(rows, {0: EDGE, 98: EDGE})
    back = (-0.4, 1.0, 0, 72)
    feet(c, 5, FRONT, HEEL)
    # the front foot stamps with every touch and never quite comes back
    for i in range(5):
        f = 12 + 8 * i
        feet(c, f - 4, (0.32, -1.5 - 0.1 * i, 0, 0), ease="inout")
        feet(c, f + 1, (0.32, -2.9 - 0.12 * i, 0, 0), ease="inout")
        feet(c, f + 2, (0.32, -2.9 - 0.12 * i, 0, 0))
    feet(c, 12, None, back)
    feet(c, 46, None, back)
    feet(c, 52, (0.32, -0.9, 0, 0), (-0.4, 1.2, 0, 72))
    feet(c, 58, (0.32, -0.9, 0, 0), (-0.4, 1.2, 0, 72))
    feet(c, 63, (0.3, -3.8, 0, 0), None, "inout")
    feet(c, 65, None, (-0.36, 0.5, 0, 80, 30), "out")
    feet(c, 79, (0.3, -3.8, 0, 0), (-0.36, 0.5, 0, 80, 30))
    c.guard(98, "inout")
    marks(c, trail_on=9, hit1=12, hit2=20, hit3=28, hit4=36, hit5=44, windup=51, hit6=62, trail_off=66, recover=78)
    return c


def r():
    c = begin("r", 88)
    t = 360
    c.sweep({
        0: REST,
        5: at(-18, -88, 6, -100, 6, 0.4, lean=-6, y=-0.35, z=0.1, la=72, lu=6, ls=0.12),
        8: at(-24, -96, 6, -112, 5, 0.5, lean=-6, y=-0.45, z=0.1, la=66, lu=8, ls=0.12),
        13: at(70, -10, 4, -30, 4, 0.35, lean=2, y=-0.5, z=0, la=150, lu=6),
        18: at(196, 118, 4, 100, 4, 0.35, lean=2, y=-0.35, z=0, la=276, lu=4),
        22: at(300, 226, 6, 214, 12, 0.4, lean=0, y=-0.15, z=0, la=390, lu=-14, ls=0),
        26: at(20 + t, 18 + t, 0, t, 86, -0.3, lean=-7, y=0.02, z=0, la=128 + t, lu=-54, ls=0),
        38: at(16 + t, 18 + t, 8, t, 90, -0.3, lean=-9, y=0.05, z=0, la=128 + t, lu=-54),
        41: at(12 + t, 10 + t, 40, 4 + t, 98, 0.1, lean=-14, y=0.05, z=0.1, la=110 + t, lu=-30),
        43: at(8 + t, 2 + t, 30, t, 66, 0.4, lean=2, y=-0.1, z=0.05, la=108 + t, lu=0),
        46: at(-4 + t, -40 + t, -10, -34 + t, -12, 0.7, lean=36, y=-0.7, z=0.0, la=120 + t, lu=44, ls=0.2),
        49: at(-22 + t, -88 + t, -2, -92 + t, -8, 0.45, lean=52, y=-0.95, z=0.15, la=118 + t, lu=58, ls=0.12),
        52: at(-25 + t, -98 + t, 0, -104 + t, -4, 0.3, lean=55, y=-1.0, z=0.18, la=118 + t, lu=60, ls=0.12),
        68: at(-26 + t, -100 + t, -1, -106 + t, -5, 0.3, lean=57, y=-1.06, z=0.18, la=118 + t, lu=58, ls=0.12),
        78: at(26 + t, -40 + t, -26, -36 + t, 4, 0, lean=16, y=-0.7, z=0.1, la=150 + t, lu=50, ls=0),
        88: turned()}, {0: EDGE, 88: EDGE})
    # she turns on the right foot, the left one goes round it and closes
    feet(c, 3, FRONT, HEEL)
    feet(c, 7, (0.35, -0.4, 0, 0), (-0.75, 0.75, 0, 40))
    feet(c, 13, (0.3, -0.2, 0, 30), (0.2, 1.3, 0.35, 30), "linear")
    feet(c, 18, (0.1, 0.0, 0, 30), (0.9, -1.0, 0.45, 0), "linear")
    feet(c, 22, (0.2, 0.0, 0, 0), (-0.9, -0.9, 0.35, 0), "linear")
    feet(c, 26, (0.28, -0.1, 0, 0), (-0.28, 0.1, 0, 20), "inout")
    feet(c, 41, (0.28, -0.1, 0, 0), (-0.28, 0.1, 0, 20))
    feet(c, 47, (0.45, -1.5, 0, 0), (-0.55, 1.2, 0, 60))
    feet(c, 69, (0.45, -1.5, 0, 0), (-0.55, 1.2, 0, 60))
    c.key(26, head=(0, 0, 0))
    c.key(38, head=(-4, 0, 0))
    c.key(49, "inout", head=(-14, 0, 0))
    c.key(68, head=(-18, 0, 0))
    c.guard(88, "inout", turns=1)
    marks(c, open=5, trail_on=6, hit1=26, shut=26, hit2=46, trail_off=51, recover=68)
    return c


def c_():
    c = begin("c", 81)
    t = 360
    c.sweep({
        0: REST,
        6: at(-52, -140, -36, -150, -20, 0.3, lean=24, side=-4, y=-1.0, z=0.2, la=36, lu=-6, ls=0.1),
        9: at(-58, -148, -38, -160, -19, 0.35, lean=26, side=-5, y=-1.05, z=0.2, la=30, lu=-8),
        13: at(20, -56, -26, -76, -12, 0.6, lean=18, side=0, y=-0.95, z=0, la=110, lu=-10, ls=0.12),
        18: at(150, 84, 2, 66, 8, 0.7, lean=6, y=0.25, z=0, la=236, lu=-20, ls=0.12),
        23: at(270, 216, 34, 204, 38, 0.7, lean=-2, y=1.5, z=-0.1, la=346, lu=-34, ls=0.12),
        27: at(344, 320, 70, 318, 82, 0.6, lean=-14, y=1.7, z=-0.1, la=440, lu=-20, ls=0.2),
        29: at(6 + t, 356, 98, t, 116, 0.5, lean=-18, y=0.9, z=0, la=468, lu=0),
        31: at(30 + t, t, 70, t, 82, 0.6, lean=-6, y=-0.35, z=-0.3, la=490, lu=10),
        33: at(66 + t, t, 14, t, 8, 0.7, lean=8, y=-0.75, z=-0.6, la=176 + t, lu=10, ls=0.12),
        36: at(74 + t, t, 6, t, -1, 0.45, lean=2, y=-0.8, z=-0.3, la=196 + t, lu=0, ls=0.12),
        42: at(74 + t, t, 14, t, 7, 0.3, lean=-14, y=-0.85, z=0.35, la=200 + t, lu=-16, ls=0.12),
        59: at(76 + t, t, 16, t, 9, 0.3, lean=-19, y=-0.88, z=0.5, la=202 + t, lu=-20, ls=0.2),
        70: at(62 + t, -4 + t, -8, 2 + t, 12, 0, lean=-4, y=-0.7, z=0.3, la=178 + t, lu=16, ls=0),
        81: turned()}, {0: EDGE, 81: EDGE})
    feet(c, 1, FRONT, HEEL)
    feet(c, 6, (0.85, 0.5, 0, -40), (-0.7, -0.9, 0, 0))
    feet(c, 13, (0.85, 0.5, 0, -40), (-0.7, -0.9, 0, 0), ride=0)
    feet(c, 18, (0.5, 0.5, 0.1, 0), (-0.5, -0.4, 0.5, 0), "linear", ride=1)
    feet(c, 24, (0.45, 0.6, 0.35, 0), (-0.45, -0.5, 1.1, 0), "linear", ride=1)
    feet(c, 27, (0.45, 0.3, 0.2, 0), (-0.45, 0.2, 0.5, 0), "linear", ride=1)
    feet(c, 30, (0.4, -0.9, 0, 0), (-0.45, 0.8, 0, 60), "inout", ride=0)
    feet(c, 34, (0.35, -2.3, 0, 0), None, "inout")
    feet(c, 37, None, (-0.45, 1.3, 0, 72), "inout")
    feet(c, 60, (0.35, -2.3, 0, 0), (-0.45, 1.3, 0, 72))
    c.guard(81, "inout", turns=1)
    marks(c, windup=6, trail_on=8, land=30, hit1=33, trail_off=37, recover=59)
    return c


def x():
    c = begin("x", 214)
    c.sweep({
        0: REST,
        5: at(24, 18, 4, 2, 84, -0.3, lean=4, y=-0.7, z=0.1, la=140, lu=-50, ls=0),
        10: at(18, 16, 6, 0, 89, -0.3, lean=8, y=-1.2, z=0.15, la=134, lu=-50),
        24: at(18, 16, 12, 0, 90, -0.3, lean=4, y=-1.18, z=0.15, la=134, lu=-48),
        34: at(-26, -110, -40, -120, -16, 0.1, lean=22, y=-0.95, z=0.1, la=60, lu=-20, ls=0.1),
        39: at(-34, -124, -42, -134, -22, 0.2, lean=28, y=-1.02, z=0.1, la=48, lu=-24),
        42: at(-14, -40, -10, -40, 20, 0.5, lean=10, y=-0.4, z=0, la=90, lu=-34),
        45: at(4, 0, 60, 0, 76, 0.7, lean=-4, y=1.5, z=0, la=130, lu=-46, ls=0.12),
        49: at(10, 0, 86, 0, 90, 0.7, lean=-8, y=3.2, z=0, la=140, lu=-52, ls=0.12),
        68: at(14, 0, 88, 0, 90, 0.7, lean=-7, y=5.4, z=0, la=142, lu=-48, ls=0.12),
        79: at(16, 0, 86, 0, 92, 0.6, lean=-14, y=5.7, z=0.1, la=142, lu=-36, ls=0.12),
        84: at(10, 0, 64, 0, 40, 0.3, lean=30, y=5.9, z=0, la=140, lu=0),
        88: at(8, 0, -28, 0, -44, 0.5, lean=100, y=5.4, z=-0.6, la=150, lu=50, ls=0.12),
        90: at(8, 0, -48, 0, -56, 0.7, lean=122, y=4.4, z=-0.9, la=160, lu=60, ls=0.12),
        92: at(16, 0, -34, 0, -44, 0.7, lean=92, y=2.0, z=-1.1, la=164, lu=56),
        94: at(40, 0, 6, 0, -30, 0.6, lean=44, y=-0.7, z=-1.4, la=168, lu=48, ls=0.12),
        97: at(44, 0, 4, 0, -33, 0.4, lean=48, y=-0.95, z=-1.5, la=170, lu=52, ls=0.12),
        104: at(44, 0, 4, 0, -32, 0.35, lean=45, y=-0.9, z=-1.5, la=170, lu=46, ls=0.12),
        110: at(92, 66, -14, 96, 0, 0.3, lean=14, y=-0.95, z=-0.6, la=192, lu=10, ls=0),
        112: at(98, 74, -12, 112, 4, 0.35, lean=12, y=-1.0, z=-0.5, la=196, lu=10),
        114: at(56, 38, -4, 56, 4, 0.6, lean=14, y=-0.9, z=-0.8, la=170),
        116: at(6, 0, 3, 0, 5, 0.7, lean=14, y=-0.95, z=-1.2, la=130, lu=0, ls=0.12),
        118: at(-28, -52, 8, -72, 8, 0.7, la=104),
        120: at(-40, -88, 12, -112, 14, 0.7, lean=10, side=-6, y=-0.95, z=-1.25, la=90, lu=-8, ls=0.12),
        124: at(-44, -98, 34, -128, 44, 0.6, lean=2, side=-6, y=-0.75, z=-1.0, la=78, lu=-2),
        128: at(-46, -92, 56, -118, 74, 0.5, lean=-6, side=-4, y=-0.65, z=-0.7, la=66, lu=6),
        130: at(-14, -46, 46, -62, 54, 0.6, lean=6, z=-1.0, la=110),
        132: at(38, 0, 14, 0, 12, 0.7, lean=24, side=0, y=-1.1, z=-1.5, la=150, lu=14),
        134: at(70, 44, -4, 56, -6, 0.7, lean=30, la=180),
        136: at(86, 74, -12, 94, -12, 0.7, lean=30, side=4, y=-1.35, z=-1.6, la=196, lu=26, ls=0.12),
        140: at(88, 80, -14, 102, -14, 0.65, lean=29, y=-1.38, z=-1.55, la=198, lu=26),
        149: at(-6, -96, 4, -6, 2, -0.1, lean=-8, side=0, y=-0.75, z=0.4, la=36, lu=2, ls=0.1),
        162: at(-16, -112, 6, 0, 0, 0.2, lean=-12, y=-1.0, z=0.75, la=20, lu=4, ls=0.12),
        164: at(24, -64, 2, 0, 0, 0.2, lean=8, z=-0.4, la=90, lu=10),
        166: at(86, 0, 4, 0, 1, 0.7, lean=30, y=-1.3, z=-2.5, la=178, lu=26, ls=0.12),
        170: at(90, 0, 5, 0, 1, 0.55, lean=32, y=-1.36, z=-2.85, la=182, lu=34, ls=0.12),
        192: at(90, 0, 4, 0, 0, 0.35, lean=33, y=-1.42, z=-2.85, la=182, lu=30, ls=0.12),
        203: at(68, -2, -12, 2, 8, 0, lean=12, y=-0.9, z=-0.8, la=172, lu=30, ls=0),
        214: REST}, {0: EDGE, 214: EDGE})
    feet(c, 5, (0.45, -1.5, 0, 0), (-0.45, 1.5, 0, 20))
    feet(c, 26, (0.45, -1.5, 0, 0), (-0.45, 1.5, 0, 20))
    feet(c, 31, (0.7, 0.4, 0, -20), (-0.6, -0.8, 0, 0))
    feet(c, 41, (0.7, 0.4, 0, -20), (-0.6, -0.8, 0, 0), ride=0)
    feet(c, 45, (0.45, 0.4, 0, 0), (-0.42, 0.2, 0, 0), "linear", ride=1)
    feet(c, 54, (0.42, 0.2, 0, 0), (-0.42, -0.5, 0.8, 0), "inout", ride=1)
    feet(c, 80, (0.42, 0.3, 0, 0), (-0.42, -0.5, 0.9, 0), ride=1)
    feet(c, 88, (0.42, 0.3, 0, 0), (-0.42, 0.5, 0.1, 0), ride=1)
    feet(c, 91, (0.42, -0.2, 0.2, 0), (-0.42, 0.5, 0.1, 0), "linear", ride=1)
    feet(c, 94, (0.45, -3.0, 0, 0), (-0.55, 0.9, 0.2, 50), "linear", ride=0)
    feet(c, 97, None, (-0.55, 0.9, 0, 50), "out")
    feet(c, 105, (0.45, -3.0, 0, 0), (-0.55, 0.9, 0, 50))
    feet(c, 110, (0.5, -1.7, 0, 20), None, "inout")
    feet(c, 109, None, (-0.55, 0.9, 0, 50))
    feet(c, 116, (0.6, -0.8, 0, -30), (-0.55, -2.7, 0, -8), "inout")
    feet(c, 121, (0.7, 0.4, 0, -55), None, "out")
    feet(c, 126, (0.7, 0.4, 0, -55), (-0.55, -2.7, 0, -8))
    feet(c, 133, (0.6, -3.4, 0, 14), (-0.55, -1.0, 0, 20), "inout")
    feet(c, 137, None, (-0.6, 0.3, 0, 50), "out")
    feet(c, 141, (0.6, -3.4, 0, 14), (-0.6, 0.3, 0, 50))
    feet(c, 149, (0.45, -0.6, 0, 0), (-0.5, 1.6, 0, 50))
    feet(c, 162, (0.45, -0.6, 0, 0), (-0.5, 1.6, 0, 50))
    feet(c, 167, (0.3, -4.9, 0, 0), None, "inout")
    feet(c, 170, None, (-0.36, -0.3, 0, 80), "out")
    feet(c, 193, (0.3, -4.9, 0, 0), (-0.36, -0.3, 0, 80))
    c.key(10, "inout", head=(12, 0, 0))
    c.key(26, head=(12, 0, 0))
    c.key(38, "inout", head=(-4, 0, 0))
    c.key(50, "inout", head=(-26, 0, 0))
    c.key(78, head=(-26, 0, 0))
    c.key(88, "inout", head=(0, 0, 0))
    c.guard(214, "inout")
    marks(c, salute=5, lift=40, trail_on=42, peak=68, hit1=94, hit2=116, hit3=132, still=149, hit4=166, trail_off=171, recover=192)
    return c


CLIPS = {"q": q, "e": e, "r": r, "c": c_, "x": x}
