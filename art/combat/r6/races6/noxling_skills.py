"""The noxling's abilities for the six block body: a reaper who lets the scythe hang, glides, and pulls everything to him.

q wheels it over his head and throws the edge ahead, e pulls the dead up with an empty hand and hooks them in, r stakes the
haft and circles it, c mows low from left to right and drinks out of his hand, x draws a ring in the sky and tears the moon down.
Times and marks are those of the kit (src/shared/Data/Kits/noxling.luau).
"""
from math import asin, atan2, cos, degrees, pi, radians, sin

import body6 as B
import rigmath as R
from clip6 import fist
from heavy6 import smooth, way
from noxling_home import EDGE, HOME, REST, Scythe
from rigmath import add, cross, dot, mul, sub, size, unit

BUTT = 2.19                     # from the right fist down to the end of the haft


def marks(c, **frames):
    for name, f in frames.items():
        c.mark(name, f)
    return c


def home(blade=0):
    return {**REST, "blade": REST["blade"] + blade}


def under(tilt, blade=0):
    """The way of the blade in a cut that comes over the head and down."""
    return way(blade, tilt - 90)


def torso_of(row):
    turn = R.rx(-radians(row["lean"])) * R.rz(radians(row["side"])) * R.ry(radians(row["yaw"]))
    x, y, z = (degrees(a) for a in R.to_euler(turn))
    return R.motion((row["x"], row["y"], row["z"], x, y, z))


def arm_to(point, row):
    """The row with the arm turned so that the fist is at this point of the root's space."""
    d = sub(point, torso_of(row).point((1.5, B.SHOULDER, 0)))
    a = degrees(atan2(-d[0], -d[2])) - row["yaw"]
    return {**row, "arm": (a + 180) % 360 - 180, "lift": degrees(asin(d[1] / size(d))), "slide": size(d) - B.REACH, "inn": 0}


def planted(c, first, last, point, aim, edge):
    """The haft stands still in the world, whatever the body does."""
    for f in range(first, last + 1):
        c.key(f, "linear", right=R.motion(c.sample(f)["hips"]).inv() * R.grasp(point, aim, edge))


def carry(rows, first, last, start, end):
    """Pins for a wind-up: the edge goes from one way to another as evenly as it can and does not look where the haft goes."""
    at = lambda n, f: smooth([(k, v[n]) for k, v in sorted(rows.items()) if n in v], f)
    aims = {f: way(at("blade", f), at("tilt", f)) for f in range(first, last + 1)}
    refs, ref = {}, start
    for f, aim in aims.items():
        if f > first:
            axis = cross(aims[f - 1], aim)
            if size(axis) > 1e-7:
                k, co, si = unit(axis), dot(aims[f - 1], aim), size(axis)
                ref = add(add(mul(ref, co), mul(cross(k, ref), si)), mul(k, dot(k, ref) * (1 - co)))
        ref = refs[f] = unit(sub(ref, mul(aim, dot(ref, aim))))
    turn = atan2(dot(end, cross(aims[last], ref)), dot(end, ref))
    return {f: add(mul(refs[f], cos(a)), mul(cross(aims[f], refs[f]), sin(a)))
            for f in range(first, last + 1) for a in [turn * smooth([(first, 0), (last, 1)], f)]}


def widow_crescent():
    """Q. Once round over his head on one hand, falling into a level cut from right to left at the end of a long lunge."""
    c = Scythe("noxling_q", 90)
    rows = {
        0: REST,
        6: dict(yaw=-46, lean=4, side=0, x=0.1, y=-0.95, z=0.35, arm=34, lift=6, blade=-62, tilt=62, slide=0.3),
        12: dict(yaw=-40, lean=-6, y=-0.5, z=0.3, arm=16, lift=66, blade=-8, tilt=26, slide=0.6),
        18: dict(yaw=-34, lean=-8, y=-0.3, z=0.2, arm=0, lift=84, blade=86, tilt=8, slide=0.7),
        24: dict(yaw=-44, lean=-4, y=-0.5, z=0.1, arm=-20, lift=72, blade=202, tilt=6),
        27: dict(yaw=-24, lean=8, z=-0.6, arm=-20, lift=34, blade=278, tilt=5),
        29: dict(yaw=16, lean=20, y=-1.0, z=-1.2, arm=-8, lift=10, blade=334, tilt=0),
        30: dict(yaw=36, lean=24, y=-1.15, z=-1.45, arm=-6, lift=4, blade=364, tilt=-2, slide=0.7),
        31: dict(yaw=52, arm=4, blade=394),
        33: dict(yaw=72, side=6, arm=22, blade=434, tilt=-2),
        38: dict(yaw=88, lean=22, side=8, y=-1.3, z=-1.6, arm=38, lift=2, blade=472, tilt=0, slide=0.7),
        52: dict(yaw=90, lean=24, side=8, x=0, y=-1.4, z=-1.6, arm=40, lift=-3, blade=478, tilt=-3, slide=0.65),
        66: dict(yaw=30, lean=10, side=0, y=-0.8, z=-0.7, arm=16, lift=0, blade=400, tilt=66, slide=0.55),
        90: home(360)}
    c.sweep(rows, {12: way(82, 0), 40: way(202, 0), **carry(rows, 52, 90, way(208, 0), EDGE)})
    back = fist("left", (-0.85, 0.1, 0.5), (-1, 0, 0.3), None, 0.3)
    c.key(5, grip=1)
    c.key(12, "inout", grip=0, left=fist("left", (-0.35, 0.1, -1), (0, 0.2, -1), None, 0.35))
    c.key(24, left=fist("left", (-0.3, 0.05, -1), (0, 0.2, -1), None, 0.45))
    c.key(31, "in", left=back)
    c.key(52, left=fist("left", (-0.8, -0.05, 0.6), (-1, 0, 0.3), None, 0.25), grip=0)
    c.key(78, "inout", grip=1)
    c.key(3, right_foot=HOME["right_foot"], left_foot=HOME["left_foot"])
    c.key(11, right_foot=(0.95, 0.95, 0, -50), left_foot=(-0.75, -0.9, 0, 0))
    c.key(20, right_foot=(0.95, 0.95, 0, -50), left_foot=(-0.75, -0.9, 0, 0))
    c.key(29, "inout", right_foot=(0.8, -3.0, 0, 20), left_foot=(-0.75, 0.6, 0, 45))
    c.key(54, right_foot=(0.8, -3.0, 0, 20), left_foot=(-0.75, 0.6, 0, 55))
    c.key(18, head=(-6, 0, 0))
    c.key(32, head=(6, 0, 0))
    c.key(52, head=(8, 0, 0))
    c.guard(90, "inout")
    return marks(c, windup=11, trail_on=12, hit1=30, trail_off=38, recover=52)


def gravepull():
    """E. The butt knocks, his free claw goes down to the floor and brings them up; then the fist is torn back and the blade
    comes over after it, hooks into the ground and is dragged in to his feet."""
    c = Scythe("noxling_e", 110)
    post, up = (1.75, B.R.FLOOR + BUTT, -1.05), (0, 1, 0)
    face = way(20, 0)
    c.sweep({
        0: REST,
        5: arm_to((1.7, 0.35, -0.9), dict(yaw=-18, lean=-2, side=0, x=0, y=-0.2, z=0.1, blade=-60, tilt=84)),
        10: arm_to(post, dict(yaw=-8, lean=10, side=0, x=0, y=-0.6, z=0, blade=-60, tilt=90)),
        20: arm_to(post, dict(yaw=-34, lean=40, side=6, x=0, y=-1.25, z=0.1, blade=-60, tilt=90)),
        25: arm_to(post, dict(yaw=-36, lean=42, side=6, x=0, y=-1.3, z=0.1, blade=-60, tilt=90)),
        28: arm_to(post, dict(yaw=-20, lean=14, side=2, x=0, y=-0.8, z=0.1, blade=-60, tilt=90)),
        30: arm_to(post, dict(yaw=-8, lean=-10, side=0, x=0, y=-0.1, z=0.1, blade=-60, tilt=90)),
        34: arm_to(post, dict(yaw=-6, lean=-16, side=0, x=0, y=0.0, z=0.15, blade=-60, tilt=90))},
        {f: face for f in range(8, 35, 2)})
    planted(c, 10, 34, post, up, face)
    rows = {
        34: arm_to(post, dict(yaw=-6, lean=-16, side=0, x=0, y=0.0, z=0.15, blade=0, tilt=90)),
        44: dict(yaw=-24, lean=-12, y=-0.4, z=0.3, arm=-6, lift=24, tilt=104, slide=0.3, inn=0),
        54: dict(yaw=-46, lean=-16, y=-0.6, z=0.55, arm=6, lift=88, tilt=172, slide=0.6),
        57: dict(yaw=-40, lean=-10, z=0.4, arm=6, lift=90, tilt=172),
        60: dict(yaw=4, lean=16, y=-0.7, z=-0.6, arm=0, lift=62, tilt=96, slide=0.7),
        61: dict(yaw=20, lean=22, lift=40, tilt=48),
        62: dict(yaw=32, lean=27, side=0, y=-0.95, z=-1.0, arm=-18, lift=20, blade=4, tilt=9, slide=0.7),
        63: dict(yaw=38, lean=28, lift=12, tilt=1),
        70: dict(yaw=46, lean=22, side=4, y=-1.14, z=0.1, arm=-26, lift=10, blade=6, tilt=1, slide=0.35),
        80: dict(yaw=48, lean=20, side=4, x=0, y=-1.22, z=0.35, arm=-26, lift=10, blade=6, tilt=1, slide=0.2),
        87: dict(yaw=24, lean=12, y=-1.0, z=0.3, arm=-8, lift=16, blade=2, tilt=34, slide=0.6),
        96: dict(yaw=0, lean=6, side=0, y=-0.7, z=0.2, arm=14, lift=-4, blade=-10, tilt=62, slide=0.5),
        110: REST}
    c.sweep(rows, {**carry(rows, 34, 56, face, under(172)), **carry(rows, 78, 110, way(4, -89), EDGE)})
    floor = fist("left", (-0.05, -0.7, -0.75), (0, -0.4, -1), None, 0.05)
    c.key(3, grip=1)
    c.key(9, "inout", grip=0, left=fist("left", (-0.3, 0.75, -0.6), (0, 1, -0.3), None, 0.2))
    c.key(19, "in", left=floor)
    c.key(25, "linear", left=floor)
    c.key(30, "linear", left=fist("left", (-0.35, 0.5, -0.85), (0, 1, -0.1), None, 0.6))
    c.key(34, "out", left=fist("left", (-0.4, 0.75, -0.65), (0, 1, 0.1), None, 0.6))
    c.key(46, left=fist("left", (-0.2, 0.3, -0.95), (0, 0.6, -1), None, 0.6))
    c.key(56, "inout", left=fist("left", (0.05, 0.1, -1), (0, 0.1, -1), None, 0.7))
    c.key(61, "in", left=fist("left", (-0.55, -0.35, 0.65), (-0.2, -0.3, -1), None, 0.05))
    c.key(80, left=fist("left", (-0.55, -0.45, 0.7), (-0.2, -0.3, -1), None, 0), grip=0)
    c.key(102, "inout", grip=1)
    c.key(3, right_foot=HOME["right_foot"], left_foot=HOME["left_foot"])
    c.key(10, right_foot=(0.95, 0.5, 0, -30), left_foot=(-0.75, -0.9, 0, 6))
    c.key(52, right_foot=(0.95, 0.5, 0, -30), left_foot=(-0.75, -0.9, 0, 6))
    c.key(61, "inout", right_foot=(0.85, -2.3, 0, 10), left_foot=(-0.8, 0.3, 0, 35))
    c.key(82, right_foot=(0.85, -2.3, 0, 10), left_foot=(-0.8, 0.3, 0, 35))
    c.key(20, head=(10, 0, 0))
    c.key(30, "in", head=(-14, 0, 0))
    c.key(48, head=(-2, 0, 0))
    c.key(64, head=(10, 0, 0))
    c.guard(110, "inout")
    return marks(c, stamp=10, windup=15, hit1=30, trail_on=56, hit2=62, trail_off=69, recover=80)


def withering_hex():
    """R. The haft goes into the ground with both fists; bent double he glides once round it, the free claw on the floor, and
    then he stands up with it and the curse comes up in his hand."""
    c = Scythe("noxling_r", 118)
    deep = (0.6, B.R.FLOOR + BUTT - 0.55, -1.15)
    face = way(35, 0)
    low = dict(yaw=0, lean=36, side=0, x=-0.4, y=-1.12, z=0.45, blade=0, tilt=90)
    c.sweep({
        0: REST,
        8: arm_to((1.0, 0.5, -1.0), dict(yaw=-20, lean=-2, side=0, x=0, y=-0.4, z=0.2, blade=-40, tilt=84)),
        18: arm_to((0.7, 1.9, -1.1), dict(yaw=-18, lean=-12, side=0, x=-0.1, y=0.1, z=0.3, blade=0, tilt=90)),
        20: arm_to((0.7, 1.9, -1.1), dict(yaw=-18, lean=-10, side=0, x=-0.1, y=0.1, z=0.3, blade=0, tilt=90)),
        24: arm_to(deep, dict(yaw=-14, lean=30, side=0, x=-0.2, y=-1.1, z=0.3, blade=0, tilt=90)),
        28: arm_to(deep, low)}, {8: way(42, 0), 18: face, 24: face, 28: face})
    pole = lambda f, y: (deep[0], y, deep[2])
    for f in range(28, 58):
        x = (f - 28) / 29
        a = -360 * (0.6 * x * x * (3 - 2 * x) + 0.4 * x)
        turn = R.ry(radians(a))
        dx, _, dz = turn.turn((low["x"] - deep[0], 0, low["z"] - deep[2]))
        dip = min(1, (f - 28) / 5, (57 - f) / 5)
        mid = (deep[0] + dx, 0, deep[2] + dz)
        c.key(f, "linear", hips=(mid[0], low["y"], mid[2], -36 - 2 * dip, a, 0))
        for side, foot, beat in ((0.8, "right_foot", 0), (-0.8, "left_foot", pi)):
            # three quick steps, each foot flat while it goes back
            t = 6 * pi * x + beat
            p = add(mid, turn.turn((side, 0, 0.85 * cos(t) * dip + (0.8 if side > 0 else -0.8) * (1 - dip))))
            c.key(f, "linear", **{foot: (p[0], p[2], 0.3 * max(0, sin(t)) * dip, a + (-20 if side > 0 else 0) * (1 - dip))})
    planted(c, 24, 57, deep, (0, 1, 0), face)
    c.edge = None
    tall = dict(yaw=-352, lean=-14, side=0, x=-0.1, y=0.55, z=0.2, blade=0, tilt=90)
    c.sweep({
        57: arm_to(deep, {**low, "yaw": -360}),
        60: arm_to(pole(60, deep[1] + 0.1), dict(yaw=-362, lean=34, side=0, x=-0.25, y=-1.2, z=0.35, blade=0, tilt=90)),
        63: arm_to(pole(63, -0.7), dict(yaw=-358, lean=8, side=0, x=-0.2, y=-0.4, z=0.3, blade=0, tilt=90)),
        66: arm_to((1.0, 0.1, -1.1), {**tall, "y": 0.4}),
        72: arm_to((1.05, 0.3, -1.1), tall),
        84: arm_to((1.05, 0.1, -1.1), {**tall, "y": 0.35, "lean": -12}),
        96: arm_to((1.35, -0.6, -0.9), dict(yaw=-372, lean=8, side=0, x=0, y=-0.65, z=0.1, blade=-40, tilt=82)),
        118: {**REST, "yaw": REST["yaw"] - 360}}, {f: face for f in (57, 63, 66, 72, 84)} | {118: EDGE})
    scratch = fist("left", (-0.5, -0.8, -0.3), (-0.3, -0.5, -1), None, 0.25)
    c.key(24, "linear", grip=1, left=fist("left", (0.2, -0.3, -0.9), (0, 0.3, -1)))
    c.key(30, "inout", grip=0, left=scratch)
    c.key(57, "linear", left=scratch)
    c.key(59, left=scratch)
    c.key(66, "in", left=fist("left", (-0.4, 0.95, -0.35), (0, 1, -0.2), None, 0.7))
    c.key(72, left=fist("left", (-0.42, 1, -0.2), (0, 1, 0), None, 0.65))
    c.key(84, left=fist("left", (-0.45, 0.95, -0.25), (0, 1, 0), None, 0.55), grip=0)
    c.key(108, "inout", grip=1)
    c.key(3, right_foot=HOME["right_foot"], left_foot=HOME["left_foot"])
    c.key(12, right_foot=(0.55, 1.15, 0, -20), left_foot=(-1.05, -0.45, 0, 0))
    # the same turn of the feet again, counted from nought
    c.key(58, "linear", right_foot=(low["x"] + 0.8, low["z"] + 0.8, 0, -20), left_foot=(low["x"] - 0.8, low["z"] - 0.8, 0, 0))
    # going round he looks where he goes and not ahead
    c.key(24, "linear", gaze=1)
    c.key(30, "inout", gaze=0)
    c.key(57, "linear", gaze=0)
    c.key(63, "inout", gaze=1)
    c.key(62, "linear", ride=0)
    c.key(66, ride=1, right_foot=(0.6, 0.3, 0.1, -5), left_foot=(-0.55, -0.2, 0.1, 0))
    c.key(84, ride=1, right_foot=(0.6, 0.5, 0.3, -5), left_foot=(-0.55, -0.3, 0.4, 0))
    c.key(94, "inout", ride=0, right_foot=HOME["right_foot"], left_foot=HOME["left_foot"])
    c.key(18, head=(-10, 0, 0))
    c.key(26, head=(12, 0, 0))
    c.key(57, head=(0, 0, 0))
    c.key(66, "in", head=(-20, 0, 0))
    c.key(84, head=(-14, 0, 0))
    c.guard(118, "inout", turns=-1)
    return marks(c, windup=8, hit1=24, circle=30, trail_on=32, trail_off=57, windup2=58, hit2=66, recover=84)


def soul_sip():
    """C. Mown low from behind his left side all the way to the right, and then he leans back and drinks it out of his hand."""
    c = Scythe("noxling_c", 104)
    rows = {
        0: REST,
        8: dict(yaw=30, lean=2, side=0, x=0, y=-0.6, z=0.1, arm=30, lift=4, blade=30, tilt=62, slide=0.3),
        16: dict(yaw=88, lean=16, side=6, y=-1.2, z=0.1, arm=42, lift=-6, blade=150, tilt=14, slide=0.35),
        21: dict(yaw=96, lean=20, side=6, y=-1.35, z=0.1, arm=42, lift=-12, blade=168, tilt=2),
        24: dict(yaw=66, lean=22, z=-0.4, arm=40, lift=-10, blade=146, tilt=-3, slide=0.45),
        26: dict(yaw=30, lean=22, arm=30, lift=-6, blade=88, tilt=-3),
        27: dict(yaw=8, arm=20, blade=46),
        28: dict(yaw=-12, lean=20, side=0, y=-1.15, z=-1.1, arm=6, lift=-2, blade=2, tilt=-2, slide=0.7),
        29: dict(yaw=-32, arm=-12, blade=-40),
        31: dict(yaw=-60, arm=-34, blade=-92),
        35: dict(yaw=-80, lean=12, side=-6, y=-1.15, z=-1.2, arm=-46, lift=2, blade=-128, tilt=2, slide=0.7),
        40: dict(yaw=-82, lean=10, side=-6, y=-1.15, z=-1.1, arm=-48, lift=0, blade=-134, tilt=0),
        48: dict(yaw=-56, lean=-14, side=0, y=-0.55, z=-0.2, arm=-54, lift=-22, blade=-126, tilt=-12, slide=0.5),
        62: dict(yaw=-52, lean=-19, side=0, y=-0.5, z=-0.05, arm=-54, lift=-26, blade=-122, tilt=-12, slide=0.4),
        78: dict(yaw=-40, lean=4, x=0.05, y=-0.7, z=0.1, arm=20, lift=-14, blade=-104, tilt=40, slide=0.4),
        104: REST}
    c.sweep(rows, {**carry(rows, 0, 20, EDGE, way(75, 0)), 40: way(-224, 0), **carry(rows, 62, 104, way(-212, 0), EDGE)})
    c.key(0, grip_at=1.1)
    c.key(16, "inout", grip=1, grip_at=-0.7)
    c.key(24, "linear", grip=1, grip_at=-0.7)
    c.key(27, left=fist("left", (-0.95, 0.1, -0.3), (-1, 0, -0.2), None, 0.3))
    c.key(28, "linear", grip=0, grip_at=-0.7)
    c.key(36, left=fist("left", (-0.8, -0.35, -0.6), (-0.4, 0.2, -1), None, 0.3))
    c.key(42, left=fist("left", (0.0, -0.35, -0.95), (0, 0.6, -1), None, 0.4))
    sip = add((1.15, 1.1, -1.1), (0, 0, 0))
    c.key(50, "inout", left=fist("left", sip, (0.5, 0.9, 0.2), None, size(sip) - B.REACH))
    c.key(62, left=fist("left", sip, (0.6, 0.8, 0.5), None, size(sip) - B.REACH), grip=0, grip_at=-0.7)
    c.key(66, "linear", grip=0, grip_at=1.1)
    c.key(80, "inout", grip=1)
    c.key(4, right_foot=HOME["right_foot"], left_foot=HOME["left_foot"])
    c.key(15, "inout", right_foot=(0.9, -0.9, 0, 30), left_foot=(-0.85, 0.9, 0, 60))
    c.key(20, right_foot=(0.9, -0.9, 0, 30), left_foot=(-0.85, 0.9, 0, 60))
    c.key(28, "inout", left_foot=(-0.8, -2.7, 0, -20))
    c.key(34, "out", right_foot=(0.95, 0.6, 0, -55))
    c.key(64, left_foot=(-0.8, -2.0, 0, -15), right_foot=(0.95, 0.6, 0, -50))
    c.key(20, head=(4, 0, 0))
    c.key(38, head=(4, 0, 0))
    c.key(48, "inout", head=(-22, 14, 0))
    c.key(62, head=(-28, 14, 0))
    c.guard(104, "inout")
    return marks(c, windup=14, trail_on=23, hit1=28, trail_off=40, drink=44, recover=62)


def black_eclipse():
    """X. He rises and draws one slow ring with the blade, casts it at the moon, hangs on it, and takes it down with him."""
    c = Scythe("noxling_x", 218)
    hips = {n: [] for n in ("yaw", "lean", "y")}
    for f, yaw, lean, y in ((24, -14, -6, 0.7), (40, 24, -10, 2.3), (54, 8, -12, 2.9), (66, -26, -10, 3.2), (76, -10, -18, 3.5)):
        for n, v in zip(("yaw", "lean", "y"), (yaw, lean, y)):
            hips[n].append((f, v))
    axis = way(8, 40)
    right = unit(cross(axis, (0, 1, 0)))
    top = cross(right, axis)

    def cone(turn, half):
        a, t = radians(half), radians(turn)
        d = add(mul(axis, cos(a)), mul(add(mul(right, sin(t)), mul(top, cos(t))), sin(a)))
        return degrees(atan2(-d[0], -d[2])), degrees(asin(d[1]))
    ring, before = {}, None
    for f in range(24, 77):
        x = (f - 24) / 52
        turn = 20 - 360 * (0.7 * x + 0.3 * x ** 3)
        blade, tilt = cone(turn, 42)
        a, lift = cone(turn, 34)
        yaw = smooth(hips["yaw"], f)
        if before is not None:
            blade += 360 * round((before[0] - blade) / 360)
            a += 360 * round((before[1] - a) / 360)
        before = blade, a
        ring[f] = dict(yaw=yaw, lean=smooth(hips["lean"], f), y=smooth(hips["y"], f), arm=a - yaw, lift=lift, blade=blade, tilt=tilt, slide=0.6)
    # the edge goes first along the ring
    aims = {f: way(v["blade"], v["tilt"]) for f, v in ring.items()}
    lead = {f: unit(sub(aims[min(f + 1, 76)], aims[max(f - 1, 24)])) for f in aims}
    rows = {
        0: REST,
        10: dict(yaw=-34, lean=22, side=0, x=0, y=-1.2, z=0.2, arm=40, lift=-20, blade=-70, tilt=70, slide=0.2, inn=0),
        14: dict(yaw=-32, lean=20, y=-1.2, z=0.2, arm=36, lift=-14, blade=-66, tilt=72),
        **ring,
        86: dict(yaw=-14, lean=-12, y=3.6, z=0.1, arm=8, lift=80, blade=8, tilt=104, slide=0.5, inn=10),
        102: dict(yaw=-14, lean=-28, y=3.9, z=0.3, arm=8, lift=98, tilt=200, slide=0.7, inn=32),
        109: dict(yaw=-14, lean=-32, y=4.0, z=0.35, arm=8, lift=100, tilt=210, slide=0.7, inn=32),
        113: dict(yaw=-8, lean=-14, y=4.1, z=0.0, lift=94, tilt=172, slide=0.7),
        116: dict(yaw=0, lean=8, z=-0.5, lift=68, tilt=100, slide=0.7),
        118: dict(yaw=6, lean=20, y=4.1, z=-0.8, arm=6, lift=48, tilt=56, slide=0.7, inn=20),
        121: dict(yaw=8, lean=20, y=3.9, lift=46, tilt=50),
        130: dict(yaw=4, lean=-20, y=3.1, z=0.5, arm=6, lift=44, tilt=51, slide=0.7, inn=18),
        138: dict(yaw=2, lean=-26, y=2.9, z=0.7, arm=6, lift=46, tilt=52, slide=0.7),
        143: dict(yaw=-10, lean=-4, y=3.0, z=0.3, blade=10, lift=62, tilt=64, slide=0.7, inn=22),
        147: dict(lean=26, y=1.5, z=-0.5, lift=60, tilt=52, slide=0.7),
        149: dict(lean=38, y=-0.3, z=-0.9, lift=34, tilt=18),
        150: dict(yaw=-14, lean=36, y=-1.0, z=-1.1, arm=12, lift=-2, blade=14, tilt=16, inn=24),
        151: dict(lean=38, y=-1.2, lift=-10, tilt=12),
        154: dict(yaw=-15, lean=40, y=-1.35, z=-1.3, arm=12, lift=-16, tilt=11, slide=0.6, inn=22),
        161: dict(lean=36, y=-1.2, lift=-10, tilt=14),
        180: dict(yaw=-16, lean=39, side=0, y=-1.32, z=-1.3, arm=12, lift=-16, blade=14, tilt=11, slide=0.6, inn=22),
        196: dict(yaw=-24, lean=16, y=-0.8, z=-0.4, arm=22, lift=2, blade=6, tilt=62, slide=0.5, inn=4),
        218: REST}
    c.sweep(rows, {**carry(rows, 0, 24, EDGE, lead[24]), **lead, **carry(rows, 76, 110, lead[76], under(210, 8)), 118: under(56, 8), 130: under(52, 8),
                   138: under(54, 8), 154: under(12, 14), 180: under(12, 14), 218: EDGE})
    c.key(12, grip=1)
    c.key(22, "inout", grip=0, left=fist("left", (-0.9, 0.0, -0.3), (-1, 0.2, 0), None, 0.3))
    c.key(50, left=fist("left", (-0.95, 0.2, 0.2), (-1, 0.3, 0), None, 0.4))
    c.key(70, left=fist("left", (-0.7, 0.1, -0.6), (-0.5, 0.3, -0.5), None, 0.3))
    c.key(76, "in", left=fist("left", (-0.75, 0.55, -0.4), (-1, 0.5, 0), None, 0.65))
    c.key(84, grip=0, left=fist("left", (-0.7, 0.6, -0.4), (-1, 0.5, 0), None, 0.6))
    c.key(98, "inout", grip=1)
    c.key(180, grip=1)
    c.key(4, right_foot=HOME["right_foot"], left_foot=HOME["left_foot"])
    c.key(11, right_foot=(0.95, 0.6, 0, -30), left_foot=(-0.8, -0.8, 0, 4))
    c.key(16, right_foot=(0.95, 0.6, 0, -30), left_foot=(-0.8, -0.8, 0, 4), ride=0)
    c.key(22, "linear", ride=1, right_foot=(0.6, 0.5, 0.0, -8), left_foot=(-0.55, -0.3, 0.1, 0))
    c.key(48, right_foot=(0.55, 0.7, 0.3, -5), left_foot=(-0.55, -0.3, 0.8, 0))
    c.key(76, right_foot=(0.6, 0.9, 0.3, -5), left_foot=(-0.55, -0.2, 0.7, 0))
    c.key(108, right_foot=(0.65, 1.2, 0.9, 0), left_foot=(-0.65, 0.9, 1.2, 0))
    c.key(118, right_foot=(0.65, 0.9, 0.2, 0), left_foot=(-0.65, 0.4, 0.4, 0))
    c.key(130, right_foot=(0.65, -0.8, 0.5, 0), left_foot=(-0.65, -1.2, 0.9, 0))
    c.key(140, right_foot=(0.65, -0.6, 0.9, 0), left_foot=(-0.65, -0.9, 1.3, 0))
    c.key(146, ride=1, right_foot=(0.8, 0.5, 0.3, 0), left_foot=(-0.75, -0.6, 0.4, 0))
    c.key(150, "linear", ride=0, right_foot=(0.95, 0.8, 0, -20), left_foot=(-0.85, -2.3, 0, 5))
    c.key(182, right_foot=(0.95, 0.8, 0, -20), left_foot=(-0.85, -2.3, 0, 5))
    c.key(14, head=(8, 0, 0))
    c.key(30, head=(-20, 0, 0))
    c.key(76, head=(-24, 0, 0))
    c.key(108, head=(-4, 0, 0))
    c.key(130, head=(-14, 0, 0))
    c.key(150, head=(12, 0, 0))
    c.key(180, head=(14, 0, 0))
    c.guard(218, "inout")
    return marks(c, windup=6, rise=16, ring=24, trail_on=24, hit1=76, hook=108, hit2=118, fall=138, hit3=150, trail_off=156, recover=180)


CLIPS = {"q": widow_crescent, "e": gravepull, "r": withering_hex, "c": soul_sip, "x": black_eclipse}
