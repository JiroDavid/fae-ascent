"""Melodin's war fan in the RIGHT fist, the left hand free: stance, idle, walk, five hits and two jump attacks
(night 2026-12-31, measured in docs/combat/motion/fan.md).

    cd art/combat/r6
    /mnt/e/tools/fae-py/bin/python3 -B flow_gate.py check --module races6/night_fan.py
    /mnt/e/tools/fae-py/bin/python3 -B races6/night_fan_export.py

One idea a hit: flat cut from behind her ear, shut point standing tall, pirouette and thrown disc, rising wheel twice,
leap and crane drop. In the air: a somersault with the fan as its rim, then a twisting dive.
"""
import os
import sys
from math import sin, cos, pi, tau, radians, degrees

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import moves6 as M
import draw6 as D
import rigmath as R
from clip6 import Six, fist
from flow6 import Flow
from heavy6 import smooth, way

# the mesh (art/weapons/night_soft.json): shut it reaches 3.2 past the fist, open it is 4.7 wide. Rough boxes for pictures
_PAPER, _RIB = (222, 84, 152), (240, 200, 120)
SHUT = [((.4, .55, 4.2), (0, 0, -1.1), _PAPER), ((.45, .6, .7), (0, 0, 1.3), _RIB)]
OPEN = [((.2, .2, 2.0), (0, 0, .3), D.DARK), ((.1, 1.5, .9), (0, 0, -1.0), _RIB),
        ((.1, 3.1, .9), (0, 0, -1.85), _PAPER), ((.1, 4.7, .8), (0, 0, -2.65), _PAPER)]
D.WEAPONS["fan"] = OPEN
D.STATES[("fan", False)] = SHUT
D.STATES[("fan", True)] = OPEN
D.LEFTS.pop("fan", None)
M.TIPS["fan"] = 3.15


def hand(side, az, el, aim, push=(0, -1, 0), slide=0.1):
    return fist(side, way(az, el), way(*aim), push, slide)


# she stands on the right foot, the left heel up and ahead, the open fan hung out to her right like a wing, two fingers
# of the free hand up by the chin
STANCE = {
    "hips": (0.1, -0.26, 0.05, -3, -30, -5), "head": (0, 14, 5),
    "right": hand("right", -72, -38, (-80, 16), slide=0.25),
    "left": hand("left", -12, -22, (-30, 62), slide=-0.2),
    "right_foot": (0.7, 0.4, 0, -40), "left_foot": (-0.5, -0.75, 0, 10, 26), "grip": 0, "grip_at": 0.8}


# ---------------------------------------------------------------- the class
def K(yaw=0, lean=0, y=-0.4, z=0.0, x=0.0, side=0, a=(0, 0), b=None, s=0.2, l=(60, -40), ls=0.0, inn=0):
    """A row. a: (azimuth seen from the chest, height) of the right arm; b: the same of the fan, default in line with
    the arm; l: the free arm. Azimuth + is her left."""
    b = b or a
    return dict(yaw=yaw, lean=lean, side=side, x=x, y=y, z=z, arm=a[0], lift=a[1], blade=yaw + b[0], tilt=b[1], slide=s,
                inn=inn, larm=l[0], llift=l[1], lblade=yaw + l[0], ltilt=l[1], lslide=ls)


class Fan(Flow):
    """A Flow whose feet, ride and weight can also be keyed beside steps and travel: track(name, keys)."""

    def __init__(self, name, length, feel="light"):
        super().__init__("melodin_" + name, "fan", length, STANCE, feel=feel, free=False)
        self.extra = {}
        # the frames on which there is a floor under her
        self.floor = (0, length)

    def track(self, name, keys):
        self.extra[name] = keys
        self.made = None
        return self

    def spread(self, f):
        return self._shape(f, True, "spread")

    def sample(self, frame, resolved=True):
        pose = super().sample(frame, resolved)
        ex = self.extra
        if "ride" in ex:
            pose["ride"] = smooth(ex["ride"], frame)
        for name in ("right_foot", "left_foot"):
            if name in ex:
                pose[name] = self.where(ex[name], frame)
        if resolved and self.floor[0] <= frame <= self.floor[1]:
            pose["right"] = above(pose["right"])
        return pose

    def where(self, keys, frame):
        """keys: (frame, spec) as seen from the root at that frame, spec None: it stays where it was on the floor."""
        world, was = [], None
        for f, spec in keys:
            was = (spec[0], spec[1] - self.moved(f), *spec[2:]) if spec else was
            world.append((f, was))
        out = [smooth([(f, v[i]) for f, v in world], frame) for i in range(5)]
        for (a, p), (b, q) in zip(world, world[1:]):
            if a < frame < b and abs(p[0] - q[0]) + abs(p[1] - q[1]) > 0.05 and p[2] < 0.1 and q[2] < 0.1:
                out[2] += 0.32 * sin(pi * (frame - a) / (b - a))
        out[1] += self.moved(frame)
        return tuple(out)


PAPER = [(x * sx, y * sy, z + dz * sz / 2) for (sx, sy, sz), (_, _, z), _ in OPEN[1:] for x in (-.5, .5)
         for y in (-.5, .5) for dz in (-1, 1) for _ in (0,)]


def above(held, deep=-0.02):
    """The fist stays, the fan tips up until it is out of the floor."""
    def low(cf):
        return min(cf.point(p)[1] for p in PAPER)
    side = R.cross(R.mul(held.z, -1), (0, 1, 0))
    if low(held) >= R.FLOOR - deep or R.size(side) < 0.05:
        return held
    axis = R.unit(side)

    def tipped(t):
        def v(p):
            return R.add(R.add(R.mul(p, cos(t)), R.mul(R.cross(axis, p), sin(t))), R.mul(axis, R.dot(axis, p) * (1 - cos(t))))
        return R.CF(held.p, v(held.x), v(held.y), v(held.z))
    a, b = 0.0, 1.9
    for _ in range(16):
        t = (a + b) / 2
        a, b = (a, t) if low(tipped(t)) >= R.FLOOR - deep else (t, b)
    return tipped(b)


def foot(x, z, lift=0.0, turn=0.0, heel=0.0):
    return (x, z, lift, turn, heel)


HOME_R, HOME_L = foot(*STANCE["right_foot"]), foot(*STANCE["left_foot"])


def after(previous, at, foot_name):
    """Where a foot of the clip before stands when this one takes over."""
    return foot(*previous.sample(at)[foot_name])


# the game camera, seen from her: behind and a little to her right
VIEW = R.unit((0.42, 0.24, 0.87))


def face(az, el):
    """The edge (the way the fan is wide) with which the camera sees the flat of an open fan that points this way."""
    return R.unit(R.cross(VIEW, way(az, el)))


# ---------------------------------------------------------------- the combo
# hits fall on a beat grid of 15 frames: m1_1 lands at 16, and from the start of the string 16, 46, 76, 106(+15), 166
OPEN_AT = (30, 30, 30, 45)


def m1_1():
    """Downbeat: the fan snaps open behind her left ear and cuts flat across at head height as she lunges."""
    c = Fan("m1_1", 52)
    c.lead = (2.7, 1.8)
    c.guard(0)
    c.shut(2)
    c.spread(7)
    c.sweep({
        0: {},
        5: K(8, 0, -0.55, 0.1, a=(30, 0), b=(70, 35), l=(10, -20)),
        10: K(58, -9, -0.62, 0.4, side=6, a=(68, 36), b=(112, 50), l=(-30, -6), ls=0.3),
        11: dict(tilt=58, lift=42),
        16: K(-30, 15, -0.95, -0.45, side=-5, a=(-8, 2), b=(-10, 3), s=0.65, l=(150, -16), ls=0.3),
        23: K(-58, 17, -1.05, -0.55, side=-9, a=(-38, -4), b=(-50, -4), s=0.6, l=(165, 4), ls=0.3),
        29: K(-50, 8, -0.72, -0.5, side=-3, a=(-42, 16), b=(-54, 34), s=0.5, l=(140, -22), ls=0.2),
        40: K(-64, 16, -1.02, -0.5, side=-8, a=(-46, -18), b=(-70, -12), s=0.4, l=(155, 2)),
    }, edges={10: (0, 1, 0), 16: face(-40, 3), 23: face(-108, -4)}, blows=(16,))
    c.step("right_foot", 7, 14, (0.85, -1.9, 0, 12), 0.5)
    c.step("left_foot", 17, 24, (-0.75, 0.55, 0, 45), 0.12)
    c.travel(8, 17, 2.0)
    c.mark("trail_on", 11)
    c.mark("trail_off", 21)
    c.mark("cancel", OPEN_AT[0])
    c.mark("recover", 36)
    c.guard(52, "inout")
    return c


def m1_2():
    """Rimshot: shut, hauled back to the hip in a deep sit, then shoulder, arm and fan in one line, tall and narrow."""
    c = Fan("m1_2", 52)
    c.start_from(m1_1(), OPEN_AT[0])
    c.shut(4)
    c.sweep({
        0: {},
        6: K(-52, 16, -1.15, 0.15, side=-4, a=(-75, -48), b=(-20, -8), s=-0.25, l=(48, 8), ls=0.4),
        11: K(-66, 18, -1.3, 0.35, side=-5, a=(-104, -34), b=(-30, 14), s=-0.3, l=(40, 14), ls=0.5),
        16: K(62, 5, -0.12, -0.55, side=7, a=(-102, 7), s=0.7, l=(112, -55), ls=-0.3),
        21: K(76, 1, -0.08, -0.6, side=9, a=(-114, 9), s=0.7, l=(120, -62), ls=-0.3),
        34: K(70, 3, -0.2, -0.55, side=7, a=(-108, 3), s=0.6, l=(118, -60), ls=-0.3),
    }, edges={16: (0, 1, 0), 34: (0, 1, 0)}, blows=(16,))
    c.step("left_foot", 7, 14, (-0.3, 0.55, 0, -62), 0.3)
    c.step("right_foot", 10, 16, (0.42, -0.7, 0, -48), 0.45)
    c.travel(10, 17, 1.7)
    c.mark("trail_on", 12)
    c.mark("trail_off", 20)
    c.mark("cancel", OPEN_AT[1])
    c.mark("recover", 36)
    c.guard(52, "inout")
    return c


def m1_3():
    """Turnaround: a whole pirouette on one foot, and out of it the open fan is flung like a disc and comes back."""
    prev = m1_2()
    c = Fan("m1_3", 58)
    c.lead = (3, 2.6)
    c.start_from(prev, OPEN_AT[1])
    c.spread(5)
    c.sweep({
        0: {},
        4: K(20, 10, -0.75, 0.1, a=(-30, -16), b=(-44, 12), s=0.6, l=(60, -15)),
        8: K(-135, 6, -0.45, 0.2, side=6, a=(-55, 6), b=(-66, 16), s=0.65, l=(100, -5), ls=0.3),
        11: K(-286, 4, -0.7, 0.3, side=4, a=(34, 16), b=(44, 30), s=0.7, l=(-20, 0), ls=0.3),
        15: K(-396, 16, -1.0, -0.6, side=-6, a=(4, 4), b=(-6, 6), s=0.65, l=(160, -5), ls=0.3),
        19: K(-428, 20, -1.12, -0.95, side=-9, a=(-30, 6), b=(-55, 6), s=0.65, l=(170, 10), ls=0.3),
        25: K(-420, 16, -1.0, -0.9, side=-6, a=(-5, 18), b=(-25, 30), s=0.6, l=(160, 0)),
        30: K(-396, 9, -0.75, -0.7, a=(8, 34), b=(-5, 62), s=0.3, l=(130, -25)),
        42: K(-390, 5, -0.6, -0.55, a=(-30, -15), b=(-50, 25), s=0.2, l=(100, -40)),
    }, edges={5: (0, 1, 0), 8: (0, 1, 0), 11: (0, 1, 0.2), 15: (1, 0.35, 0)}, blows=(16,))
    r0, l0 = after(prev, OPEN_AT[1], "right_foot"), after(prev, OPEN_AT[1], "left_foot")
    # she goes round on the right foot with the left knee up, then throws her weight onto it
    c.track("ride", [(0, 0), (3, 0), (5, 1), (9, 1), (12, 0), (58, 0)])
    c.travel(9, 16, 1.2)
    c.track("right_foot", [(0, r0), (5, foot(0.45, -0.05, 0.4)), (9, foot(0.45, 0.0, 0.45)), (13, foot(0.85, 0.3, 0, -45)),
                           (16, foot(0.85, 1.0, 0, -45)), (40, None), (50, HOME_R), (58, None)])
    c.track("left_foot", [(0, l0), (5, foot(-0.3, 0.1, 1.2, 0)), (9, foot(-0.4, -0.2, 1.3, 0)), (13, foot(-0.65, -2.45, 0, -8)),
                          (16, foot(-0.65, -2.45, 0, -8)), (42, None), (52, HOME_L), (58, None)])
    c.toss(13, 28, "R", "R", 0.2, 2, (1, 0, 0), (2.8, 0, -8))
    c.mark("trail_on", 12)
    c.mark("trail_off", 27)
    c.mark("cancel", OPEN_AT[2])
    c.mark("recover", 42)
    c.guard(58, "inout", turns=-1)
    return c


def m1_4():
    """Trill: she ducks under, and the fan goes round in a standing wheel, up through them twice, into a crane."""
    prev = m1_3()
    c = Fan("m1_4", 76)
    c.start_from(prev, OPEN_AT[2])
    wheel = {
        0: {},
        7: K(-34, 30, -1.3, -0.1, side=-4, a=(-60, -70), b=(-135, -4), s=0.1, l=(40, 10), ls=0.3),
        11: K(-36, 32, -1.38, -0.15, side=-4, a=(-75, -72), b=(-168, -8), s=0.1, l=(35, 16), ls=0.4),
        13: dict(yaw=-17),
        16: K(-16, 4, -0.55, -0.55, a=(-34, -4), b=(-26, 14), s=0.65, l=(130, -25), ls=0.3),
        20: K(-8, -12, -0.05, -0.55, side=5, a=(-30, 78), b=(-34, 100), s=0.5, l=(110, -10), ls=0.3),
        24: K(0, -10, -0.35, -0.4, side=8, a=(-42, 168), b=(-40, 194), s=0.3, l=(70, -10)),
        27: K(6, 14, -0.9, -0.45, side=4, a=(-60, 285), b=(40, 188), s=0.3, l=(80, -30)),
        31: K(8, 2, -0.6, -0.75, side=-4, a=(-52, 356), b=(122, 168), s=0.65, l=(140, 0), ls=0.3),
        37: K(-2, -12, 0.05, -0.65, side=-8, a=(-38, 425), b=(128, 112), s=0.6, l=(105, 5), ls=0.3),
        43: K(-6, -4, -0.3, -0.6, side=-6, a=(-30, 405), b=(130, 135), s=0.5, l=(100, -10), ls=0.2),
        50: K(-10, -8, -0.05, -0.6, side=-9, a=(-28, 440), b=(140, 115), s=0.45, l=(95, -5), ls=0.2),
    }
    c.sweep(wheel, edges={16: face(-42, 14), 31: face(-50, 12), 50: face(-42, 60)}, blows=(16, 31))
    r0, l0 = after(prev, OPEN_AT[2], "right_foot"), after(prev, OPEN_AT[2], "left_foot")
    c.lead = (6, 3)
    c.travel(10, 17, 2.1)
    c.travel(27, 32, 0.8)
    c.track("right_foot", [(0, r0), (6, None), (15, foot(0.75, -2.0, 0, 8)), (28, None), (34, foot(0.4, -0.75, 0, -15)),
                           (60, None), (70, HOME_R), (76, None)])
    c.track("left_foot", [(0, l0), (10, None), (22, foot(-0.7, 0.55, 0, 40, 20)), (26, None), (30, foot(-0.75, -1.9, 0, 10)),
                          (32, None), (38, foot(-0.45, -1.25, 1.55, 0)), (52, foot(-0.45, -1.25, 1.5, 0)), (62, HOME_L), (76, None)])
    c.mark("trail_on", 11)
    c.mark("trail_off", 35)
    c.mark("cancel", OPEN_AT[3])
    c.mark("recover", 58)
    c.guard(76, "inout", turns=0)
    return c


def m1_5():
    """Encore: she spins up off the floor, hangs with the fan doubled back over her head and drops it into a crane lunge."""
    prev = m1_4()
    c = Fan("m1_5", 92)
    c.start_from(prev, OPEN_AT[3])
    c.sweep({
        0: {},
        12: K(-48, 24, -1.3, 0.15, a=(-55, -55), b=(-95, -20), l=(30, -5), ls=0.4),
        18: K(90, 4, 0.4, 0.0, a=(-70, 40), b=(-80, 30), l=(70, 10), ls=0.4),
        23: K(262, -14, 1.55, -0.2, side=5, a=(-35, 110), b=(-10, 140), s=0.4, l=(25, 45), ls=0.3),
        27: K(300, -22, 1.6, -0.3, a=(-30, 118), b=(-5, 162), s=0.4, l=(10, 40), ls=0.3),
        31: K(326, 40, -1.45, -0.9, side=-4, a=(-10, -12), b=(-18, -10), s=0.7, l=(150, 25), ls=0.4),
        37: K(312, 46, -1.6, -0.95, side=-6, a=(-12, -24), b=(-24, -10), s=0.65, l=(165, 40), ls=0.4),
        45: K(320, 30, -1.12, -0.9, side=-2, a=(-20, 8), b=(-34, 34), s=0.5, l=(135, -8), ls=0.3),
        52: K(314, 43, -1.62, -0.95, side=-7, a=(-12, -24), b=(-22, -12), s=0.65, l=(168, 34), ls=0.4),
        64: K(310, 34, -1.3, -0.9, side=-4, a=(-16, -12), b=(-32, 12), s=0.55, l=(150, 16), ls=0.3),
    }, edges={31: face(-60, -10), 52: face(-60, -8)}, blows=(31,))
    r0, l0 = after(prev, OPEN_AT[3], "right_foot"), after(prev, OPEN_AT[3], "left_foot")
    c.track("ride", [(0, 0), (11, 0), (15, 1), (25, 1), (29, 0), (92, 0)])
    c.travel(22, 31, 2.6)
    c.track("right_foot", [(0, r0), (9, foot(0.65, -0.3, 0, -20)), (13, foot(0.5, -0.1, 0.15, 0)), (18, foot(0.6, 0.5, 1.0, 0)),
                           (26, foot(0.75, 1.3, 1.2, 0)), (31, foot(0.95, 1.05, 0, -55, 30)), (62, None),
                           (80, HOME_R), (92, None)])
    c.track("left_foot", [(0, l0), (9, foot(-0.65, -0.7, 0, 0)), (13, foot(-0.55, -0.4, 0.3, 0)), (18, foot(-0.6, -1.0, 1.5, 0)),
                          (26, foot(-0.65, -1.5, 1.7, 0)), (31, foot(-0.75, -2.75, 0, 8)), (64, None),
                          (82, HOME_L), (92, None)])
    c.shut(43)
    c.spread(58)
    c.mark("windup", 8)
    c.mark("trail_on", 24)
    c.mark("trail_off", 36)
    c.mark("recover", 62)
    c.guard(92, "inout", turns=1)
    return c


# ---------------------------------------------------------------- the jump attacks
def tuck(c, keys):
    """keys: (frame, ride, right foot, left foot)."""
    c.track("ride", [(f, r) for f, r, *_ in keys])
    c.track("right_foot", [(f, foot(*a)) for f, _, a, _ in keys])
    c.track("left_foot", [(f, foot(*b)) for f, _, _, b in keys])


def wheeled(lean, el, roll=0, **rest):
    """A row of a somersault: el is how high the arm and the fan are as the CHEST sees them, carried round with it."""
    up = el - lean
    return K(lean=lean, a=(rest.pop("az", -28), up), b=(rest.pop("baz", -24), up + roll), l=(rest.pop("laz", 70), rest.pop("lel", -10) - lean * 0), **rest)


def air1():
    """Grace Note: a crane rise, then one whole somersault behind the open fan, which goes first like the rim of a wheel."""
    c = Fan("air1", 48)
    c.floor = (999, 999)
    c.guard(0)
    c.sweep({
        0: {},
        4: wheeled(10, -35, y=-0.5, az=30, baz=60, s=-0.1),
        10: wheeled(-20, 90, y=0.35, roll=30, s=0.4, az=-30, baz=-30),
        14: wheeled(30, 105, y=0.7, roll=12, s=0.65, az=-45, baz=-45),
        18: wheeled(84, 108, y=0.75, z=-0.4, roll=8, s=0.7, az=-55, baz=-62),
        23: wheeled(218, 95, y=0.65, z=-0.2, roll=20, s=0.6, az=-55, baz=-60),
        28: wheeled(330, 70, y=0.45, roll=15, s=0.5),
        33: wheeled(366, 12, y=0.3, side=-6, s=0.55, az=-60, baz=-80),
        40: wheeled(362, -8, y=0.1, side=-4, s=0.4, az=-70, baz=-95),
    }, edges={18: (0.9, 0.45, 0)}, blows=(18,))
    tuck(c, [(0, 0, STANCE["right_foot"], STANCE["left_foot"]), (5, 0.4, (0.65, 0.2, 0.3), (-0.6, -0.4, 0.3)),
             (9, 1, (0.6, 0.55, 0.2, -10), (-0.55, -0.95, 1.5, 0)), (15, 1, (0.55, -0.7, 1.25), (-0.55, -0.7, 1.25)),
             (24, 1, (0.55, -0.7, 1.25), (-0.55, -0.7, 1.25)), (32, 1, (0.65, 0.95, 0.7), (-0.55, -0.9, 1.2)),
             (48, 1, (0.65, 0.5, 0.25, -10), (-0.6, -0.4, 0.5, 6))])
    c.standing = True
    c.mark("spin", 9)
    c.mark("trail_on", 10)
    c.mark("trail_off", 29)
    c.mark("cancel", 30)
    c.mark("recover", 36)
    return c


def air2():
    """Crash Chord: two turns laid back with the fan out flat, a flying side kick, and she comes down fan first."""
    prev = air1()
    c = Fan("air2", 78)
    c.floor = (31, 78)
    c.start_from(prev, 30)
    turn = 720
    c.sweep({
        0: {},
        6: K(120, 338, 0.55, a=(-70, 8), b=(-80, 6), s=0.5, l=(80, 10), ls=0.4),
        12: K(380, 326, 0.9, side=8, a=(-78, 14), b=(-90, 10), s=0.6, l=(84, 14), ls=0.4),
        18: K(630, 334, 1.0, side=6, a=(-70, 40), b=(-100, 45), s=0.5, l=(75, 0), ls=0.3),
        24: K(748, 342, 0.95, 0.1, side=20, a=(-25, 100), b=(10, 135), s=0.4, l=(95, 5), ls=0.4),
        28: K(712, 378, 0.35, -0.3, a=(-10, 108), b=(0, 125), s=0.55, l=(150, 0), ls=0.3),
        32: K(690, 406, -1.5, -0.9, side=-4, a=(-4, -12), b=(-18, -10), s=0.7, l=(150, 30), ls=0.4),
        37: K(682, 410, -1.65, -0.95, side=-7, a=(-8, -22), b=(-24, -8), s=0.6, l=(165, 45), ls=0.4),
        45: K(690, 390, -1.2, -0.9, side=-2, a=(-18, 8), b=(-32, 34), s=0.5, l=(135, -8), ls=0.3),
        52: K(686, 405, -1.66, -0.95, side=-7, a=(-10, -22), b=(-22, -12), s=0.65, l=(168, 34), ls=0.4),
        62: K(682, 396, -1.35, -0.9, side=-4, a=(-14, -12), b=(-30, 12), s=0.55, l=(150, 16), ls=0.3),
    }, edges={12: (0, 0.3, 1), 32: face(-58, -10), 62: face(-58, -8)}, blows=(32,))
    r0, l0 = after(prev, 30, "right_foot"), after(prev, 30, "left_foot")
    tuck(c, [(0, 1, r0, l0), (8, 1, (0.6, 0.8, 0.9, 0), (-0.6, -0.5, 1.3, 0)), (18, 1, (0.6, 0.9, 0.8, 0), (-0.6, -0.6, 1.2, 0)),
             (23, 1, (1.9, -0.2, 2.0, -30), (-0.5, 0.5, 1.3, 0)), (27, 1, (1.5, -0.3, 1.5, -30), (-0.55, 0.8, 1.2, 0)),
             (32, 0, (0.95, 1.1, 0, -55, 30), (-0.8, -2.3, 0, 10)), (56, 0, (0.95, 1.1, 0, -55, 30), (-0.8, -2.3, 0, 10)),
             (68, 0, (0.85, 0.7, 0.3, -45), (-0.6, -1.5, 0.3, 10)), (78, 0, STANCE["right_foot"], STANCE["left_foot"])])
    c.standing = True
    c.shut(43)
    c.spread(58)
    c.mark("spin", 2)
    c.mark("trail_on", 24)
    c.mark("trail_off", 36)
    c.mark("recover", 56)
    c.guard(78, "inout", turns=2)
    return c


# ---------------------------------------------------------------- idle and walk
def idle():
    """She shifts her weight from hip to hip, the hanging fan swings after her, and twice she fans herself."""
    n = 210
    c = Six("melodin_idle", "fan", n, STANCE, loop=True)
    # how far the fan is up by her chin
    up = [(0, 0), (70, 0), (92, 1), (168, 1), (192, 0), (210, 0)]
    for f in range(0, n + 1, 3):
        a = tau * f / n
        sway, breath, late = sin(a), sin(3 * a), sin(a - 0.7)
        u = smooth(up, f)
        wave = sin(tau * (f - 92) / 26) * smooth([(0, 0), (92, 0), (104, 1), (156, 1), (168, 0), (210, 0)], f)
        az, el = -72 + 8 * late + u * 34, -35 + 3 * breath + u * 12
        aim = (-80 + 10 * sin(a - 1.1) + u * (46 + 24 * wave), 16 + 8 * sin(a - 1.4) + u * 56)
        c.key(f, "linear", grip=0,
              hips=(0.1 + 0.14 * sway, -0.26 + 0.05 * breath, 0.05, -3 + 2 * breath, -30 + 6 * late, -5 + 6 * sway),
              head=(2 * breath, 14 - 8 * sway, 5 - 6 * late - 7 * u),
              right=hand("right", az, el, aim, slide=0.25),
              left=hand("left", -12 + 6 * late - u * 30, -22 + 4 * breath - u * 30, (-30 + 10 * sway, 62), slide=-0.2),
              right_foot=STANCE["right_foot"],
              left_foot=(-0.5, -0.75, 0, 10, 26 - 22 * max(0, sin(2 * a)) ** 2))
    return c


def walk():
    """A dancer's walk: small quick steps one before the other, hips swinging, the open fan trailing out to her right."""
    n = 32
    base = M.stride("walk", n, dict(
        weapon="fan", home=STANCE, duty=0.38, front=-1.15, back=1.25, heel=0.75, lift=0.6, wide=0.3, high=-0.2, bounce=0.12,
        sway=0.14, lean=5, nod=1.5, twist=10, turn=-8, roll=5, free=0.55, look=2))
    c = Six("melodin_walk", "fan", n, STANCE, loop=True)
    for f in range(n + 1):
        pose, a = base.sample(f, resolved=False), tau * f / n
        bob, swing = cos(2 * (a - pi * 0.38) - 0.9), sin(a - 0.6)
        c.key(f, "linear", grip=0, hips=pose["hips"], head=pose["head"], right_foot=pose["right_foot"],
              left_foot=pose["left_foot"],
              right=hand("right", -86 + 12 * swing, -28 - 4 * bob, (-118 + 16 * sin(a - 1.1), 30 - 7 * bob), slide=0.25),
              left=hand("left", 62 + 4 * swing, -48 + 10 * cos(a), (20, 30), slide=-0.1))
    c.mark("right", 0)
    c.mark("left", n // 2)
    return c


COMBO = {"m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
AIR = {"air1": air1, "air2": air2}
CLIPS = {**COMBO, **AIR}
