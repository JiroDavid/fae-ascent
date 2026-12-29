"""The war hammer's abilities (forgekin) for the six block body. Stance, combo and film notes: hammer6.py.

- q goes down to his right, up in a ball and down in a straddle; e is one arc over the head from his right to his left;
  r never leaves the level, a tug of war and then a ram; c drives the head straight down beside him; x is a stamp, a haul
  on the chain, and the long fall on the other side.
- where the head lands is where the effects of src/client/KitFx/forgekin.luau go off, onto() puts it there.
"""
from math import atan2, degrees, radians, tan

import body6 as B
import rigmath as R
from clip6 import corners, fist
from hammer6 import HAMMER, REST, SLIDE
from heavy6 import FIELDS, Heavy, way
from rigmath import add, mul, sub, unit

RF, LF = HAMMER["right_foot"], HAMMER["left_foot"]
HEAD, HEAD_AT = (1.1, 2.7, 1.3), -3.7
# how the head lies in the stance, for sweeps that end there
DOWN = (0, -1, 0)
EDGE = mul((R.motion(HAMMER["hips"]) * HAMMER["right"]).y, -1)
OPEN = fist("left", (-0.95, 0.1, 0.1), (-1, 0, -0.1), None, 0.3)


def held(v):
    """The hammer and the right shoulder for one row of a sweep, by the same rules as Heavy.sweep."""
    turn = R.rx(-radians(v["lean"])) * R.rz(radians(v["side"])) * R.ry(radians(v["yaw"]))
    torso = R.motion((v["x"], v["y"], v["z"], *(degrees(a) for a in R.to_euler(turn))))
    joint = torso.point((1.5, B.SHOULDER, 0))
    arm = unit(add(way(v["yaw"] + v["arm"], v["lift"]), torso.turn((-tan(radians(v["inn"])), 0, 0))))
    return R.grasp(add(joint, mul(arm, B.REACH + v["slide"])), way(v["blade"], v["tilt"]), (0, -1, 0)), joint


def onto(at_x, at_z, deep=0.3, **row):
    """The row with its arm, lift, blade and tilt changed until the head lies on the floor at that x and z, arm and haft in one line."""
    v = {**dict.fromkeys(FIELDS, 0), **row}

    def off(p):
        w = {**v, "arm": p[0], "lift": p[1], "tilt": p[2]}
        joint = held(w)[1]
        turn = degrees(atan2(joint[0] - at_x, joint[2] - at_z))
        w["blade"] = turn + 360 * round((v["blade"] - turn) / 360)
        cf = held(w)[0] * R.move(0, 0, HEAD_AT)
        return w, (cf.p[0] - at_x, cf.p[2] - at_z, min(c[1] for c in corners(cf, HEAD)) - R.FLOOR + deep)
    # the arm comes out of the shoulder or goes into it when that is what it takes
    for slide in sorted((k / 20 for k in range(-6, 15)), key=lambda k: abs(k - v["slide"])):
        v["slide"], p = slide, [v["arm"], v["lift"], v["tilt"]]
        for _ in range(60):
            w, e = off(p)
            if R.size(e) < 0.01 and abs(w["lift"]) < 89:
                return w
            cols = [mul(sub(off([a + 0.1 * (i == k) for i, a in enumerate(p)])[1], e), 10) for k in range(3)]
            det = R.dot(cols[0], R.cross(cols[1], cols[2]))
            if abs(det) < 1e-9:
                break
            step = [R.dot(e, R.cross(cols[1], cols[2])) / det, R.dot(cols[0], R.cross(e, cols[2])) / det,
                    R.dot(cols[0], R.cross(cols[1], e)) / det]
            p = [a - max(-6, min(6, s)) for a, s in zip(p, step)]
    raise AssertionError(f"the head does not reach {at_x}, {at_z}: {off(p)[1]}")


def begin(name, length):
    c = Heavy("forgekin_" + name, "hammer", length, HAMMER)
    c.guard(0)
    return c


def marks(c, **at):
    for name, f in at.items():
        c.mark(name, f)


def anvil_drop():
    """Q. Slaps the floor at his right, it throws him up into a ball with the head hanging behind, and he drops astride."""
    c = begin("q", 122)
    slap = onto(5.5, -2.1, yaw=-66, lean=30, side=-8, x=0.2, y=-1.2, z=0.0, arm=0, lift=-20, blade=-63, tilt=0, slide=0.4, inn=10)
    low = dict(yaw=-32, lean=44, side=0, x=0.1, y=-1.55, z=0.1, arm=0, lift=-30, blade=-30, tilt=0, slide=0.55, inn=20)
    down = onto(3.8, -4.7, **low)
    rest = onto(3.8, -4.7, 0.15, **{**low, "lean": 34, "y": -1.15, "slide": 0.5})
    c.sweep({
        0: REST,
        6: dict(yaw=-58, lean=-8, side=-4, x=0.1, y=-0.3, z=0.15, arm=6, lift=52, blade=-66, tilt=84, slide=0.3, inn=24),
        8: dict(yaw=-57, lean=-4, y=-0.3, lift=56, tilt=88),
        12: slap,
        14: {**slap, "y": -1.25, "lean": 31},
        16: dict(yaw=-56, lean=20, y=-0.3, lift=-32, tilt=-8, slide=0.6),
        18: dict(yaw=-48, lean=12, side=-4, y=0.9, z=0.0, arm=4, lift=-38, blade=-58, tilt=-24, slide=0.6, inn=10),
        25: dict(yaw=-32, lean=-4, side=0, y=4.0, z=0.1, arm=8, lift=40, blade=-40, tilt=62, slide=0.3, inn=28),
        33: dict(yaw=-24, lean=2, y=5.3, z=0.2, arm=8, lift=100, blade=-28, tilt=186, slide=0.3, inn=38),
        40: dict(yaw=-22, lean=-8, y=5.35, z=0.25, arm=8, lift=112, blade=-28, tilt=212, inn=38),
        43: dict(lean=6, y=4.5, lift=106, tilt=186, slide=0.4),
        45: dict(yaw=-20, lean=22, y=2.6, z=0.35, lift=84, tilt=122, slide=0.6, inn=34),
        46: dict(lean=30, y=1.3, lift=58, tilt=80),
        47: dict(lean=38, y=-0.2, lift=18, tilt=38, inn=26),
        48: down,
        51: onto(3.8, -4.7, 0.35, **{**low, "lean": 48, "y": -1.6}),
        60: dict(yaw=-22, lean=12, y=-0.6, z=0.35, arm=4, lift=6, blade=-32, tilt=30, slide=0.4, inn=20),
        67: rest,
        71: dict(lean=30, y=-1.05, lift=rest["lift"] + 6, tilt=rest["tilt"] + 8),
        75: rest,
        88: {**rest, "lean": 36, "y": -1.2, "lift": rest["lift"] + 1}})
    c.key(2, right_foot=RF, left_foot=LF)
    c.key(7, right_foot=(1.05, 0.7, 0, -45), left_foot=(-0.8, -0.8, 0.5, -20))
    c.key(12, "in", right_foot=(1.2, 0.8, 0, -50), left_foot=(-0.5, -1.5, 0, -30))
    c.key(15, right_foot=(1.2, 0.8, 0, -50), left_foot=(-0.5, -1.5, 0, -30), ride=0)
    c.key(18, "linear", ride=1, right_foot=(0.6, 0.5, 0.0, -5), left_foot=(-0.6, 0.3, 0.0, 0))
    c.key(25, right_foot=(0.55, 0.7, 0.3, 0), left_foot=(-0.6, -0.4, 0.8, 0))
    c.key(33, right_foot=(0.75, -1.5, 1.0, 0), left_foot=(-0.75, -1.6, 1.2, 0))
    c.key(41, right_foot=(0.8, -1.5, 1.1, 0), left_foot=(-0.8, -1.6, 1.3, 0))
    c.key(46, ride=1, right_foot=(1.0, -0.4, 0.2, 0), left_foot=(-1.1, -0.5, 0.2, 0))
    c.key(48, "linear", ride=0, right_foot=(1.45, 0.5, 0, -50), left_foot=(-1.45, -0.8, 0, 30))
    c.key(90, right_foot=(1.45, 0.5, 0, -50), left_foot=(-1.45, -0.8, 0, 30), grip=1, grip_at=1.05)
    c.key(60, grip_at=1.05)
    c.key(52, grip_at=1.25)
    c.key(110, "inout", grip_at=1.25)
    c.key(12, head=(6, 0, 0))
    c.key(24, "inout", head=(-6, 0, 0))
    c.key(40, head=(16, 0, 0))
    c.key(50, "linear", head=(12, 0, 0))
    c.key(61, head=(0, 0, 0))
    c.key(88, head=(6, 0, 0))
    marks(c, windup=5, spring=12, apex=33, fall=39, trail_on=39, hit1=48, trail_off=50, bounce=67, recover=80)
    c.guard(122, "inout")
    return c


def spark_turret():
    """E. Flings the core to his left, takes the hammer over his head from one side to the other onto it, pulls the crank."""
    c = begin("e", 112)
    low = dict(yaw=32, lean=14, side=32, x=-0.8, y=-1.35, z=-0.2, arm=46, lift=-40, blade=95, tilt=0, slide=0.6, inn=20)
    down = onto(-5.6, -1.2, **low)
    up = {**low, "yaw": 34, "lean": 4, "side": 10, "y": -0.7, "x": -0.8, "slide": 0.4}
    c.sweep({
        0: {**REST, "blade": 102, "tilt": 171},
        7: dict(yaw=-42, lean=2, side=-3, x=0.12, y=-0.6, z=0.05, arm=60, lift=-52, blade=106, tilt=178, slide=0.1, inn=0),
        16: dict(yaw=22, lean=18, side=6, x=-0.2, y=-0.85, z=-0.1, arm=-28, lift=-52, blade=96, tilt=184, slide=0.2, inn=0),
        26: dict(yaw=14, lean=-2, side=-6, x=0.1, y=-0.4, z=0.05, arm=-10, lift=52, blade=92, tilt=172, slide=0.2, inn=20),
        34: dict(yaw=10, lean=-8, side=-18, x=0.35, y=-0.35, z=0.1, arm=-10, lift=92, blade=90, tilt=200, slide=0.65, inn=30),
        36: dict(yaw=12, lean=-6, side=-16, lift=94, tilt=198),
        39: dict(yaw=24, lean=4, side=0, x=-0.1, y=-0.5, z=0, arm=0, lift=92, blade=90, tilt=142, slide=0.7, inn=22),
        41: dict(yaw=30, lean=12, side=16, y=-0.9, lift=54, tilt=78, inn=26),
        42: dict(yaw=31, side=24, arm=22, lift=14, tilt=36),
        43: down,
        46: onto(-5.6, -1.2, 0.35, **{**low, "side": 37, "y": -1.5}),
        54: onto(-5.6, -1.2, 0.2, **{**low, "side": 28, "y": -1.2}),
        63: onto(-5.6, -1.2, 0.1, **{**up, "lean": 2, "side": 14, "y": -0.8, "x": -1.3, "yaw": 44}),
        70: onto(-5.6, -1.2, 0.2, **{**up, "yaw": 60, "lean": 18, "side": 10, "y": -1.3, "x": -1.1, "z": 0.1}),
        80: onto(-5.6, -1.2, 0.2, **{**up, "yaw": 62, "lean": 20, "side": 10, "y": -1.38, "x": -1.1, "z": 0.1}),
        92: dict(yaw=22, lean=10, side=0, x=0, y=-0.75, z=0, arm=10, lift=-34, blade=6, tilt=12, slide=0.2, inn=10),
        104: REST}, {0: EDGE, **dict.fromkeys((41, 43, 54, 63, 70, 80), DOWN), 104: EDGE})
    c.key(3, "inout", grip=1, grip_at=1.25)
    c.key(7, "out", grip=0, left=fist("left", (0.35, 0.35, -0.9), (0.2, 0.8, -0.5)))
    c.key(10, left=fist("left", (0.3, 0.5, -0.9), (0.2, 0.8, -0.5)))
    c.key(15, "in", left=fist("left", (-0.95, -0.2, -0.35), (-0.9, -0.2, -0.4), None, 0.6))
    c.key(18, "out", left=fist("left", (-0.95, -0.4, -0.1), (-0.9, -0.3, -0.3), None, 0.5))
    c.key(19, grip=0)
    c.key(28, "inout", grip=1)
    c.key(30, grip_at=1.25)
    c.key(43, "in", grip_at=SLIDE)
    c.key(50, grip=1)
    c.key(57, "inout", grip=0)
    c.key(56, left=fist("left", (-0.95, 0.4, -0.3), (-0.4, 0.8, -0.3), None, 0.3))
    c.key(63, "out", left=fist("left", (-0.75, 0.85, -0.25), (-0.3, 0.9, -0.3), None, 0.6))
    c.key(65, left=fist("left", (-0.75, 0.87, -0.25), (-0.3, 0.9, -0.3), None, 0.6))
    c.key(70, "in", left=fist("left", (-0.55, -0.85, 0.3), (-0.8, -0.2, -0.3), None, 0.1))
    c.key(80, left=fist("left", (-0.5, -0.85, 0.4), (-0.8, -0.2, -0.3), None, 0.05), grip=0)
    c.key(76, "linear", grip_at=SLIDE)
    c.key(82, "inout", grip_at=1.25)
    c.key(92, "inout", grip=1)
    c.key(4, right_foot=RF, left_foot=LF)
    c.key(14, "inout", left_foot=(-1.3, -0.7, 0, 45), right_foot=RF)
    c.key(33, left_foot=(-1.3, -0.7, 0, 45), right_foot=RF)
    c.key(37, left_foot=(-1.5, -0.6, 0.8, 60))
    c.key(43, "in", left_foot=(-2.6, -0.7, 0, 60), right_foot=(0.9, 0.5, 0, 10))
    c.key(82, left_foot=(-2.6, -0.7, 0, 60), right_foot=(0.9, 0.5, 0, 10))
    c.key(92, "inout", left_foot=LF)
    c.key(94, right_foot=(0.9, 0.5, 0, 10))
    c.key(103, "inout", right_foot=RF)
    c.key(16, head=(4, 26, 0))
    c.key(34, head=(0, 34, 0))
    c.key(45, head=(6, 0, 0))
    c.key(63, "inout", head=(-14, 20, 0))
    c.key(71, "in", head=(8, 0, 0))
    c.key(82, head=(6, 0, 0))
    marks(c, windup=6, throw=15, step=36, trail_on=36, hit1=43, trail_off=45, crank=70, recover=80)
    c.guard(112, "inout")
    return c


def magnet_core():
    """R. Swings the head out level and the field catches it dead; he hangs on it with his heels in, reels it in, and rams."""
    c = begin("r", 124)
    pull = dict(yaw=-18, lean=-20, side=0, x=0, y=-1.0, z=0.55, arm=8, lift=6, blade=-10, tilt=4, slide=0.65, inn=22)
    c.sweep({
        0: REST,
        12: dict(yaw=-62, lean=10, side=-4, x=0.1, y=-0.85, z=0.3, arm=30, lift=-26, blade=-128, tilt=2, slide=0.1, inn=0),
        21: dict(yaw=-70, lean=12, y=-1.0, z=0.35, arm=30, lift=-28, blade=-142, tilt=-2),
        24: dict(yaw=-48, lean=4, y=-0.95, arm=22, lift=-16, blade=-110, tilt=0, slide=0.4),
        26: dict(yaw=-26, lean=-8, side=0, arm=12, lift=-4, blade=-54, tilt=3, inn=14),
        28: {**pull, "lean": -14, "z": 0.35},
        33: {**pull, "lean": -26, "z": 0.95, "y": -1.15, "slide": 0.65},
        38: {**pull, "lean": -8, "z": 0.2, "y": -0.95, "slide": 0.7, "blade": -3, "tilt": 9},
        43: {**pull, "lean": -28, "z": 0.95, "y": -1.2, "slide": 0.6, "blade": -16, "tilt": 0},
        48: {**pull, "lean": -12, "z": 0.45, "slide": 0.7, "blade": -7, "tilt": 6},
        54: dict(yaw=-50, lean=2, y=-1.1, z=0.7, arm=6, lift=-44, blade=-8, tilt=8, slide=0.1, inn=6),
        60: dict(yaw=-70, lean=8, side=-4, x=0.15, y=-1.2, z=0.9, arm=0, lift=-58, blade=-8, tilt=4, slide=0.1, inn=0),
        65: dict(yaw=-76, lean=10, side=-4, y=-1.35, z=0.95, arm=0, lift=-60, blade=-8, tilt=2, slide=0.1),
        67: dict(yaw=-30, lean=18, side=0, y=-1.25, z=-0.2, arm=-2, lift=-46, blade=-8, tilt=0, slide=0.3),
        68: dict(yaw=8, lean=23, z=-0.9, lift=-20, slide=0.5),
        69: dict(yaw=36, lean=26, side=0, x=0, y=-1.25, z=-1.35, arm=-42, lift=12, blade=-7, tilt=3, slide=0.7),
        72: dict(yaw=44, lean=28, y=-1.32, z=-1.5, arm=-50, lift=10, tilt=1, slide=0.7),
        84: dict(yaw=43, lean=30, y=-1.45, z=-1.5, arm=-49, lift=-8, blade=-7, tilt=-9, slide=0.6),
        88: dict(yaw=43, lean=30, y=-1.46, z=-1.5, arm=-49, lift=-9, blade=-7, tilt=-10, slide=0.6)})
    ram = fist("left", (-0.75, -0.1, 0.75), (-0.8, 0, 0.4), None, 0.35)
    c.key(47, "linear", grip=1, grip_at=1.25)
    c.key(56, "out", grip_at=-1.2)
    c.key(65, "linear", grip=1, left=ram)
    c.key(69, "inout", grip=0, left=ram)
    c.key(90, grip=0, left=fist("left", (-0.8, -0.35, 0.6), (-0.8, 0, 0.3), None, 0.15), grip_at=-1.2)
    c.key(92, "linear", grip_at=1.25)
    c.key(106, "inout", grip=1)
    c.key(3, right_foot=RF, left_foot=LF)
    c.key(12, right_foot=(1.1, 0.8, 0, -45), left_foot=(-0.8, -0.8, 0, 0))
    c.key(21, right_foot=(1.1, 0.8, 0, -45), left_foot=(-0.8, -0.8, 0, 0))
    c.key(28, "inout", right_foot=(0.9, -1.1, 0, -12), left_foot=(-0.9, -1.5, 0, 12))
    # his heels give way a little at every pull
    c.key(33, "linear", right_foot=(0.9, -1.1, 0, -12), left_foot=(-0.9, -1.5, 0, 12))
    c.key(48, right_foot=(0.9, -1.1, 0, -12), left_foot=(-0.9, -1.5, 0, 12))
    c.key(57, "inout", right_foot=(1.0, 1.3, 0, -55))
    c.key(60, left_foot=(-0.9, -1.5, 0, 12))
    c.key(62, right_foot=(1.0, 1.3, 0, -55))
    c.key(69, "inout", right_foot=(0.8, -3.2, 0, 10))
    c.key(65, left_foot=(-0.8, -0.8, 0, 0))
    c.key(72, "out", left_foot=(-0.85, 0.5, 0, 45))
    c.key(92, right_foot=(0.8, -3.2, 0, 10), left_foot=(-0.85, 0.5, 0, 45))
    c.key(21, head=(4, 0, 0))
    c.key(33, head=(10, 0, 0))
    c.key(48, head=(8, 0, 0))
    c.key(69, head=(4, 0, 0))
    c.key(90, head=(8, 0, 0))
    marks(c, windup=10, hit1=28, strain=33, swap=54, trail_on=60, step=65, hit2=69, trail_off=73, recover=88)
    c.guard(124, "inout")
    return c


def iron_plating():
    """C. Rips the cord, folds up while the plates close, hops, and drives the head straight down beside him like a pile."""
    c = begin("c", 106)
    stamp = dict(yaw=-16, lean=8, side=0, x=0, y=-1.0, z=0, arm=-60, lift=50, blade=-60, tilt=-88, slide=0.55, inn=0)

    def pile(deep, **row):
        """The haft hangs straight down from the fist, the arm is turned until the head stands on the floor."""
        v = {**stamp, **row}
        low, high = -80.0, 88.0
        for _ in range(40):
            v["lift"] = (low + high) / 2
            cf = held(v)[0] * R.move(0, 0, HEAD_AT)
            if min(p[1] for p in corners(cf, HEAD)) > R.FLOOR - deep:
                high = v["lift"]
            else:
                low = v["lift"]
        return dict(v)
    fold = dict(yaw=-14, lean=40, side=0, x=0, y=-1.38, z=0.15, arm=-40, lift=-10, blade=-62, tilt=-20, slide=0.2, inn=0)
    c.sweep({
        0: REST,
        8: dict(yaw=-46, lean=12, side=-4, x=0.1, y=-0.7, z=0.1, arm=44, lift=-40, blade=-80, tilt=-8, slide=0.1),
        16: dict(yaw=16, lean=-10, side=4, x=0, y=-0.3, z=0, arm=-60, lift=-30, blade=-78, tilt=-22, slide=0.2),
        26: onto(4.6, -2.0, 0.1, **{**fold, "lean": 34, "y": -1.22}),
        33: onto(4.6, -2.0, 0.2, **fold),
        36: dict(lean=14, y=-0.2, z=0.05, arm=-30, lift=36, tilt=-56, slide=0.5),
        40: dict(yaw=-16, lean=-6, y=2.3, z=0, arm=-62, lift=64, blade=-60, tilt=-84, slide=0.5),
        43: dict(lean=-8, y=3.0, lift=68, tilt=-88),
        44: dict(lean=-6, y=2.85, lift=68, tilt=-88),
        47: pile(0.3),
        50: pile(0.35, y=-1.2, lean=14),
        59: pile(0.3, y=-0.25, lean=-10, yaw=-12, slide=0.4),
        76: pile(0.3, y=-0.32, lean=-8, yaw=-12, slide=0.4),
        87: onto(4.6, -1.4, 0.0, **{**fold, "lean": 6, "y": -0.6, "slide": 0.3}),
        99: REST}, {0: EDGE, 99: EDGE})
    c.key(3, grip=1)
    c.key(7, "out", grip=0, left=fist("left", (0.85, -0.45, -0.5), (0.8, -0.1, -0.5), None, 0.1))
    c.key(10, left=fist("left", (0.87, -0.5, -0.5), (0.8, -0.1, -0.5), None, 0.1))
    c.key(16, "in", left=fist("left", (-0.95, 0.35, 0.3), (-0.9, 0.3, 0.1), None, 0.6))
    c.key(18, "out", left=fist("left", (-0.9, 0.4, 0.45), (-0.9, 0.3, 0.2), None, 0.55))
    c.key(27, "inout", left=fist("left", (0.82, 0.3, -0.62), (0.4, 0.85, -0.3), None, 0.2))
    c.key(34, left=fist("left", (0.82, 0.3, -0.62), (0.4, 0.85, -0.3), None, 0.2))
    c.key(42, "out", left=fist("left", (-0.95, 0.45, 0.15), (-0.5, 0.8, -0.3), None, 0.5))
    # his own fist on the new breastplate, at the same moment as the hammer
    chest = fist("left", (0.85, 0.08, -0.6), (0.5, 0.8, -0.2), None, 0.15)
    c.key(47, "in", left=chest)
    c.key(77, left=chest, grip=0)
    c.key(98, "inout", grip=1)
    c.key(4, right_foot=RF, left_foot=LF)
    c.key(14, "inout", right_foot=RF, left_foot=(-0.95, -0.5, 0, 20))
    c.key(24, "inout", right_foot=(1.0, 0.6, 0, -20), left_foot=(-1.0, -0.3, 0, 15))
    c.key(34, right_foot=(1.0, 0.6, 0, -20), left_foot=(-1.0, -0.3, 0, 15), ride=0)
    c.key(37, "linear", ride=1, right_foot=(0.6, 0.3, 0, -10), left_foot=(-0.6, -0.1, 0, 5))
    c.key(43, right_foot=(0.8, 0.7, 0.4, 0), left_foot=(-0.8, 0.2, 0.7, 0))
    c.key(45, ride=1, right_foot=(1.0, 0.3, 0.2, 0), left_foot=(-1.0, 0.1, 0.2, 0))
    c.key(47, "linear", ride=0, right_foot=(1.35, 0.1, 0, -40), left_foot=(-1.45, -0.1, 0, 35))
    c.key(78, right_foot=(1.35, 0.1, 0, -40), left_foot=(-1.45, -0.1, 0, 35))
    c.key(10, head=(6, -10, 0))
    c.key(17, "in", head=(-8, 14, 0))
    c.key(28, "inout", head=(16, 0, 0))
    c.key(43, head=(4, 0, 0))
    c.key(49, "linear", head=(12, 0, 0))
    c.key(60, "inout", head=(-6, 4, 0))
    c.key(76, head=(-5, 6, 0))
    marks(c, windup=6, cord=15, fold=24, trail_on=40, hit1=47, trail_off=48, recover=72)
    c.guard(106, "inout")
    return c


def worldsplitter():
    """X. A stamp and a blow, a chain hauled out of the sky, up on it with the hammer trailing, and all of it down on his left."""
    c = begin("x", 226)
    first = dict(yaw=-42, lean=40, side=-6, x=0, y=-1.35, z=0.1, arm=0, lift=-25, blade=-28, tilt=0, slide=0.6, inn=16)
    one = onto(3.8, -4.7, **first)
    sunk = onto(3.8, -4.7, 0.35, **{**first, "lean": 45, "y": -1.5})
    last = dict(yaw=35, lean=46, side=0, x=-0.6, y=-1.55, z=-0.4, arm=10, lift=-26, blade=45, tilt=0, slide=0.65, inn=24)
    two = onto(-4.6, -4.2, **last)
    rest = onto(-4.6, -4.2, 0.2, **{**last, "lean": 38, "y": -1.25})
    # the head stands on the floor at his right while the other arm works
    side = dict(yaw=-14, lean=4, side=0, x=0, y=-0.4, z=0, arm=-50, lift=-40, blade=-75, tilt=-10, slide=0.2, inn=0)
    c.sweep({
        0: REST,
        10: dict(yaw=-66, lean=12, side=-6, x=0.1, y=-0.9, z=0.2, arm=30, lift=-40, blade=-130, tilt=-2, slide=0.1),
        20: dict(yaw=-92, lean=8, side=-10, x=0.2, y=-0.9, z=0.5, arm=20, lift=-10, blade=-180, tilt=-4, slide=0.3),
        30: dict(yaw=-84, lean=-10, side=-10, x=0.25, y=-0.45, z=0.7, arm=30, lift=34, blade=-188, tilt=16, slide=0.4, inn=6),
        37: dict(yaw=-76, lean=-14, y=-0.35, z=0.7, arm=36, lift=48, blade=-190, tilt=26, slide=0.4, inn=10),
        42: dict(yaw=-52, lean=2, side=-8, y=-0.5, z=0.4, arm=24, lift=84, blade=-200, tilt=80, slide=0.6, inn=20),
        44: dict(yaw=-42, lean=20, y=-0.9, lift=62, tilt=122, inn=20),
        45: dict(yaw=-41, lean=31, lift=26, tilt=152),
        46: {**one, "blade": one["blade"] - 180, "tilt": 180 - one["tilt"]},
        49: {**sunk, "blade": one["blade"] - 180, "tilt": 180 - sunk["tilt"]},
        57: {**one, "blade": one["blade"] - 180, "tilt": 180 - one["tilt"]}}, {0: EDGE, **dict.fromkeys((44, 46, 57), DOWN)})
    c.sweep({
        57: one,
        75: onto(5.4, -1.8, 0.1, **{**side, "y": 0.0, "lean": -12, "side": -4}),
        84: onto(5.4, -1.8, 0.1, **{**side, "y": 0.05, "lean": -14, "side": -4}),
        93: onto(5.4, -1.8, 0.2, **{**side, "yaw": 34, "lean": 30, "side": 6, "y": -1.35, "arm": -80, "slide": 0.6}),
        101: onto(5.4, -1.8, 0.2, **{**side, "yaw": 40, "lean": 31, "side": 6, "y": -1.3, "arm": -86, "slide": 0.6}),
        110: onto(5.4, -1.8, 0.1, **{**side, "yaw": 0, "lean": 28, "y": -1.5, "arm": -60, "slide": 0.5}),
        113: dict(yaw=-3, lean=12, y=-0.6, lift=-24, tilt=-12, slide=0.6),
        116: dict(yaw=-6, lean=0, side=0, y=0.9, z=0.05, arm=-60, lift=-36, blade=-80, tilt=-30, slide=0.6),
        124: dict(yaw=-20, lean=-14, side=6, y=4.6, z=0.2, arm=-60, lift=-10, blade=-110, tilt=-22, slide=0.7),
        132: dict(yaw=-24, lean=-22, side=6, y=6.1, z=0.3, arm=-46, lift=50, blade=-136, tilt=10, slide=0.6, inn=0),
        139: dict(yaw=-18, lean=-26, side=2, y=6.3, z=0.35, arm=-10, lift=104, blade=-150, tilt=-8, slide=0.65, inn=28),
        142: dict(yaw=-4, lean=-10, side=0, y=5.6, lift=108, blade=-146, tilt=2, slide=0.7, inn=22),
        144: dict(yaw=10, lean=12, y=3.9, z=0.3, arm=0, lift=104, blade=-140, tilt=46, slide=0.7, inn=24),
        145: dict(yaw=18, lean=22, y=2.7, inn=28, lift=82, tilt=84),
        146: dict(yaw=26, lean=32, y=1.2, lift=54, tilt=118, slide=0.7),
        147: dict(yaw=34, lean=40, y=-0.4, lift=14, tilt=150),
        148: {**two, "blade": two["blade"] - 180, "tilt": 180 - two["tilt"]},
        151: {**onto(-4.6, -4.2, 0.35, **{**last, "lean": 49, "y": -1.62}), "blade": two["blade"] - 180, "tilt": 180 - two["tilt"]},
        161: dict(yaw=30, lean=10, x=-0.1, y=0.1, z=0.2, arm=6, lift=10, blade=-140, tilt=146, slide=0.5, inn=26),
        170: {**rest, "blade": rest["blade"] - 180, "tilt": 180 - rest["tilt"]},
        175: dict(yaw=38, lean=34, y=-1.1, lift=rest["lift"] + 7, tilt=172 - rest["tilt"]),
        179: {**rest, "blade": rest["blade"] - 180, "tilt": 180 - rest["tilt"]},
        192: {**rest, "blade": rest["blade"] - 180, "tilt": 180 - rest["tilt"], "y": -1.3, "lean": 40, "lift": rest["lift"] + 1}},
        dict.fromkeys((57, 75, 84, 93, 101, 110, 146, 148, 170, 179, 192), DOWN))
    c.sweep({
        192: {**rest, "y": -1.3, "lean": 40, "lift": rest["lift"] + 1},
        204: dict(yaw=4, lean=14, x=0, y=-0.8, z=0.1, arm=16, lift=-30, blade=-10, tilt=14, slide=0.2, inn=10),
        216: REST}, {192: DOWN, 216: EDGE})
    c.key(52, "linear", grip=1, left=OPEN)
    c.key(60, "inout", grip=0)
    c.key(64, left=fist("left", (-0.5, 0.3, -0.9), (-0.2, 0.8, -0.5), None, 0.2))
    c.key(76, "out", left=fist("left", (-0.12, 1, -0.12), (0, 0.8, -0.6), None, 0.7))
    c.key(85, left=fist("left", (-0.12, 1, -0.14), (0, 0.8, -0.6), None, 0.7))
    c.key(93, "in", left=fist("left", (-0.4, -0.85, 0.35), (-0.3, 0.5, -0.8), None, 0.2))
    c.key(104, left=fist("left", (-0.4, -0.85, 0.4), (-0.3, 0.5, -0.8), None, 0.15))
    c.key(110, left=fist("left", (-0.4, 0.3, -0.9), (0, 0.8, -0.6), None, 0.2))
    c.key(116, "out", left=fist("left", (-0.1, 1, -0.1), (0, 0.8, -0.6), None, 0.7))
    c.key(130, left=fist("left", (-0.1, 1, -0.05), (0, 0.8, -0.6), None, 0.7), grip=0)
    c.key(139, "inout", grip=1, grip_at=1.25)
    c.key(148, "inout", grip_at=0.9)
    c.key(194, grip_at=0.9)
    c.key(210, "inout", grip_at=1.25)
    c.key(200, grip=1)
    c.key(3, right_foot=RF, left_foot=LF)
    c.key(18, "inout", right_foot=(1.1, 0.8, 0, -55), left_foot=(-0.7, -0.9, 0, -20))
    c.key(26, right_foot=(1.1, 0.8, 0, -55), left_foot=(-0.7, -0.9, 0, -20))
    c.key(35, "out", left_foot=(-0.6, -1.9, 1.5, -20))
    c.key(41, "in", left_foot=(-0.9, -2.5, 0, 5), right_foot=(1.1, 0.8, 0, -55))
    c.key(48, "out", right_foot=(1.0, 0.7, 0, -25))
    c.key(60, left_foot=(-0.9, -2.5, 0, 5), right_foot=(1.0, 0.7, 0, -25))
    c.key(72, "inout", left_foot=(-0.8, -0.6, 0, 8))
    c.key(88, left_foot=(-0.8, -0.6, 0, 8), right_foot=(1.0, 0.7, 0, -25))
    c.key(94, "inout", left_foot=(-1.0, -1.1, 0, 20), right_foot=(1.1, 0.9, 0, -20))
    c.key(111, left_foot=(-1.0, -1.1, 0, 20), right_foot=(1.1, 0.9, 0, -20), ride=0)
    c.key(114, "linear", ride=1, left_foot=(-0.6, -0.3, 0, 0), right_foot=(0.7, 0.5, 0, -10))
    c.key(126, left_foot=(-0.6, -0.9, 0.9, 0), right_foot=(0.65, 0.9, 0.2, 0))
    c.key(140, left_foot=(-0.65, 0.5, 0.9, 0), right_foot=(0.7, 1.2, 0.7, 0))
    c.key(146, ride=1, left_foot=(-0.8, -0.5, 0.3, 0), right_foot=(0.8, 0.5, 0.3, 0))
    c.key(148, "linear", ride=0, left_foot=(-1.7, -1.0, 0, 50), right_foot=(0.9, 1.1, 0, 10))
    c.key(194, left_foot=(-1.7, -1.0, 0, 50), right_foot=(0.9, 1.1, 0, 10))
    c.key(34, head=(-4, 0, 0))
    c.key(48, "in", head=(10, 0, 0))
    c.key(60, head=(4, 0, 0))
    c.key(76, "inout", head=(34, 0, 0))
    c.key(85, head=(36, 0, 0))
    c.key(93, "in", head=(4, 0, 0))
    c.key(108, head=(6, 0, 0))
    c.key(124, head=(26, 0, 0))
    c.key(140, "inout", head=(6, 0, 0))
    c.key(150, "linear", head=(14, 0, 0))
    c.key(161, head=(0, 0, 0))
    c.key(192, head=(8, 0, 0))
    marks(c, windup=18, trail_on=38, step=41, hit1=46, trail_off=48, reach=76, chain=93, leap=112, fall=136, hit2=148,
          bounce=171, recover=186)
    c.guard(226, "inout")
    return c


CLIPS = {"q": anvil_drop, "e": spark_turret, "r": magnet_core, "c": iron_plating, "x": worldsplitter}
