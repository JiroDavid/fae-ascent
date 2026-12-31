"""Zephyrin's rapier, night 2026-12-31: guard, idle, walk, the five hit combo and the two air blows.

    cd art/combat/r6
    /mnt/e/tools/fae-py/bin/python3 -B flow_gate.py check --module races6/night_rapier.py
    /mnt/e/tools/fae-py/bin/python3 -B races6/night_rapier_export.py

One idea a hit: the long straight lunge, the flat wind cut across, the slide under with the point rising, two jabs high
and low, the turn and the rip to the sky. In the air: two flat turns, then head over heels into a corkscrew dive.
Timing comes from docs/combat/motion/rapier.md (strikes of 3 or 4 frames, the holds cut away, travel added). The hit
times and lengths are the kit's.
"""
import os
import sys
from math import sin, cos, tan, pi, tau, radians, degrees, asin, atan2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import body6 as B
import rigmath as R
from clip6 import fist
from flow6 import Flow
from heavy6 import smooth, way, least_roll
from rigmath import add, sub, mul, size, unit, clamp

WEAPON = "rapier"
SR, SL = (1.5, B.SHOULDER, 0), (-1.5, B.SHOULDER, 0)


def body(yaw, lean, side=0):
    return R.motion((0, 0, 0, *(degrees(a) for a in R.to_euler(
        R.rx(-radians(lean)) * R.rz(radians(side)) * R.ry(radians(yaw))))))


def angles(d):
    return degrees(atan2(-d[0], -d[2])), degrees(asin(clamp(d[1], -1, 1)))


def arm_row(torso, yaw, arm):
    """arm: from the shoulder to the fist as the torso sees it (+x his right, -z out of the chest)."""
    az, el = angles(torso.turn(unit(arm)))
    return (az - yaw + 180) % 360 - 180, el, size(arm) - B.REACH


def free(torso, yaw, hand):
    a, e, s = arm_row(torso, yaw, sub(hand, SL))
    return dict(larm=a, llift=e, lslide=s, lblade=yaw + a, ltilt=e)


def P(yaw, lean, hand, az, el, l, side=0, **rest):
    """A row: right fist at `hand` and left fist at `l` (both as the torso sees them), the blade to az (+ his left), el."""
    t = body(yaw, lean, side)
    a, e, s = arm_row(t, yaw, sub(hand, SR))
    return dict(yaw=yaw, lean=lean, side=side, arm=a, lift=e, slide=s, inn=0, blade=az, tilt=el, **free(t, yaw, l), **rest)


def T(yaw, lean, az, el, l, side=0, bend=4, far=1.95, **rest):
    """A contact row: shoulder, arm and blade one line towards az, el."""
    t = body(yaw, lean, side)
    d = t.back(way(az, el))
    off = unit(sub((-1, 0, 0), mul(d, -d[0])))
    arm = add(mul(d, cos(radians(bend))), mul(off, sin(radians(bend))))
    a, e, s = arm_row(t, yaw, mul(arm, far))
    return dict(yaw=yaw, lean=lean, side=side, arm=a, lift=e, slide=s, inn=0, blade=az, tilt=el, **free(t, yaw, l), **rest)


# ---------------------------------------------------------------- the guard: side on and low, the point leads, the free
# hand curled high behind her
GUARD = P(58, 8, (2.35, -0.25, -0.55), -12, 6, (-2.1, 1.5, 0.55), x=0, y=-0.72, z=0.2)
FRONT, BACK = (0.35, -1.25, 0, -4), (-0.5, 1.15, 0, 74)


def _pose(row, **more):
    t = body(row["yaw"], row["lean"], row["side"])
    x, y, z = (degrees(a) for a in R.to_euler(t))
    hips = (row["x"], row["y"], row["z"], x, y, z)
    t = R.motion(hips)
    r = way(row["yaw"] + row["arm"], row["lift"])
    l = way(row["yaw"] + row["larm"], row["llift"])
    return dict(hips=hips,
                right=fist("right", t.back(r), way(row["blade"], row["tilt"]), (0, -1, 0), row["slide"]),
                left=fist("left", t.back(l), l, None, row["lslide"]), **more)


STANCE = {**_pose(GUARD), "head": (0, 0, 0), "right_foot": FRONT, "left_foot": BACK}


TIP, FLOOR_TIP = 5.0, -2.9


class Blade(Flow):
    """A Flow whose point is laid on the floor instead of going through it, between the frames of self.floor."""
    floor = (0, 10000)

    def sample(self, frame, resolved=True):
        pose = super().sample(frame, resolved)
        if resolved and self.floor[0] <= frame <= self.floor[1]:
            r = pose["right"]
            if r.point((0, 0, -TIP))[1] < FLOOR_TIP:
                d = mul(r.z, -1)
                y = clamp((FLOOR_TIP - r.p[1]) / TIP, -0.99, 0.99)
                flat = unit((d[0], 0, d[2]))
                k = (1 - y * y) ** 0.5
                pose["right"] = (B.carried(d, (flat[0] * k, y, flat[2] * k)) * r.rot()).at(r.p)
        return pose


def rapier(name, length, loop=False):
    return Blade(name, WEAPON, length, STANCE, loop=loop, feel="light")


def feet(c, *rows):
    for f, right, left in rows:
        c.key(f, right_foot=right, left_foot=left)


def marks(c, **at):
    for name, f in at.items():
        c.mark(name, f)


# ---------------------------------------------------------------- standing and going
def idle():
    """On springing knees: she bounces twice, and the point draws a small ring looking for the way in."""
    n = 150
    c = rapier("zephyrin_idle", n, loop=True)
    for f in range(0, n + 1, 3):
        a = tau * f / n
        bounce, late, ring = sin(2 * a), sin(2 * a - 1.0), a
        row = P(58 + 3.5 * sin(a), 8 + 2 * late, (2.35, -0.25 + 0.14 * late, -0.55 - 0.1 * sin(a)),
                -12 + 7 * cos(ring), 6 + 7 * sin(ring), (-2.1 + 0.1 * sin(a), 1.5 + 0.22 * sin(2 * a - 1.8), 0.55),
                x=0.05 * sin(a), y=-0.72 + 0.11 * bounce, z=0.2 + 0.12 * sin(a - 0.8))
        c.key(f, "linear", head=(2 - 2 * bounce, 0, 0), right_foot=FRONT, left_foot=BACK, **_pose(row))
    return c


def walk():
    """Light on the balls of her feet, half side on, the point carried low ahead, the free arm trailing out behind."""
    from moves6 import stride
    n = 32
    c = stride("zephyrin_walk", n, dict(
        weapon=WEAPON, home=STANCE, duty=0.36, front=-1.25, back=1.35, heel=0.65, lift=0.55, wide=0.36, high=-0.34,
        bounce=0.14, sway=0.07, lean=11, nod=2, twist=10, turn=28, roll=2.5, drag=0.9, dip=0, aim=0, rock=0, tip=0, swing=0,
        grip=0.6, look=3))
    for f in range(n + 1):
        a = tau * f / n
        sink, rock = cos(2 * (a - 0.36 * pi) - 0.9), sin(a - 0.5)
        go = way(128 + 12 * cos(a), -18 - 6 * sink)
        c.key(f, "linear", grip=0,
              right=fist("right", way(-30 + 5 * rock, -38 - 4 * sink), way(-6 + 5 * rock, 10 - 6 * sink), (0, -1, 0), 0.1),
              left=fist("left", go, go, None, 0.15))
    return c


# ---------------------------------------------------------------- the combo
def m1_1():
    """First Touch: she shrinks onto the back leg with the point already on him, then one straight line from heel to tip."""
    c = rapier("zephyrin_m1_1", 34)
    c.guard(0)
    back = (-2.45, 0.2, 0.95)

    def lunge(y, lean, yaw=78, el=3):
        return T(yaw, lean, -27, el, (-3.0, 0.15, 0.15), x=0, y=y, z=-1.05)

    c.sweep({
        0: {},
        4: P(2, -5, (2.15, -0.35, 0.55), -14, 2, (-1.3, 0.65, -1.45), x=0.15, y=-1.0, z=0.7),
        6: P(-8, -7, (2.1, -0.3, 0.75), -16, 1, (-1.15, 0.75, -1.5), x=0.15, y=-1.05, z=0.75),
        9: lunge(-1.12, 22),
        15: lunge(-1.2, 25, 81, 1),
        24: T(72, 16, -22, -6, back, bend=18, far=1.6, x=0, y=-0.95, z=-0.5),
        34: GUARD}, blows=(9,))
    c.step("right_foot", 4, 9, (0.35, -1.95, 0, 0), 0.55)
    c.step("left_foot", 6, 12, (-0.55, 1.5, 0, 80), 0.2)
    c.travel(5, 11, 3.0)
    marks(c, windup=5, trail_on=6, trail_off=12, cancel=15, recover=18)
    return c


def m1_2():
    """Crosswind: the point is rolled round to her left hip and torn flat across everything in front to far out right."""
    c = rapier("zephyrin_m1_2", 40)
    c.start_from(m1_1(), 15)
    c.sweep({
        0: {},
        4: P(104, 16, (1.15, -0.55, -1.3), 56, -14, (-2.6, 0.3, 0.3), x=-0.1, y=-1.25, z=-0.4),
        7: P(114, 14, (0.8, -0.35, -1.3), 112, -12, (-2.5, 0.1, 0.7), side=6, x=-0.15, y=-1.3, z=-0.3),
        11: T(14, 10, -24, 4, (-2.9, 0.1, 0.2), x=0, y=-0.95, z=-0.9),
        15: T(-48, 4, -108, 22, (-2.9, 0.75, -0.4), side=-9, x=0.1, y=-0.62, z=-0.9),
        18: T(-54, 3, -118, 27, (-2.85, 0.95, -0.45), side=-11, x=0.1, y=-0.6, z=-0.9),
        27: T(-38, 4, -96, 16, (-2.6, 0.85, -0.2), side=-6, bend=15, far=1.7, y=-0.75, z=-0.6),
        40: GUARD}, blows=(11,))
    c.step("left_foot", 4, 11, (-0.6, -1.75, 0, -6), 0.55)
    c.step("right_foot", 11, 17, (0.95, 0.75, 0, -55), 0.2)
    c.travel(6, 13, 2.2)
    marks(c, windup=6, trail_on=7, trail_off=15, cancel=18, recover=23)
    return c


def m1_3():
    """Passata: she falls out from under his guard, head below her shoulders, slides in and the point comes up."""
    c = rapier("zephyrin_m1_3", 45)
    c.start_from(m1_2(), 18)

    def under(yaw, lean, el, y, z, far=2.0):
        return T(yaw, lean, -27, el, (-2.55, -0.85, 0.55), bend=3, far=far, x=0, y=y, z=z)

    c.sweep({
        0: {},
        6: P(-18, 34, (2.0, -0.75, 0.15), -92, -10, (-0.95, -0.9, -1.55), x=0.1, y=-1.5, z=0.1),
        10: P(-8, 40, (1.95, -0.8, 0.6), -84, -26, (-0.85, -0.95, -1.6), x=0.15, y=-1.65, z=0.25),
        14: under(68, 38, 26, -1.4, -0.95),
        18: under(77, 37, 35, -1.3, -1.05),
        23: under(79, 36, 39, -1.28, -1.05),
        33: under(66, 24, 22, -1.0, -0.6, 1.75),
        45: GUARD}, blows=(14,))
    c.step("right_foot", 6, 14, (0.45, -2.05, 0, 4), 0.3)
    c.step("left_foot", 11, 19, (-0.65, 1.6, 0, 84), 0.4)
    c.travel(8, 17, 3.8)
    marks(c, windup=9, trail_on=10, trail_off=18, cancel=23, recover=28)
    return c


def m1_4():
    """Two for One: up onto her toes for a jab at the face, everything drawn back, and a stamp with a jab at the knee."""
    c = rapier("zephyrin_m1_4", 50)
    c.start_from(m1_3(), 23)

    def high(yaw, y):
        return T(yaw, 2, -24, 17, (-2.7, 0.0, 0.8), x=0, y=y, z=-0.75)

    def low(yaw, lean, y):
        return T(yaw, lean, -34, -6, (-2.2, 1.75, 0.45), side=6, x=0, y=y, z=-1.1)

    c.sweep({
        0: {},
        6: P(-6, -6, (2.15, 0.85, 0.35), -14, -6, (-1.25, 0.2, -1.45), x=0.15, y=-0.7, z=0.35),
        8: P(-10, -8, (2.15, 0.95, 0.5), -16, -8, (-1.2, 0.2, -1.45), x=0.15, y=-0.66, z=0.4),
        12: high(62, -0.38),
        13: high(64, -0.38),
        17: P(-2, 2, (2.1, -0.65, 0.65), -10, 20, (-1.35, 0.9, -1.35), x=0.15, y=-1.05, z=0.3),
        19: P(-8, 4, (2.1, -0.65, 0.75), -12, 22, (-1.3, 1.0, -1.35), x=0.15, y=-1.12, z=0.35),
        22: low(84, 28, -1.3),
        29: low(88, 31, -1.38),
        39: T(74, 20, -26, -14, (-2.4, 1.3, 0.6), bend=16, far=1.65, y=-1.05, z=-0.55),
        50: GUARD}, blows=(12, 22))
    c.step("left_foot", 3, 9, (-0.55, 0.85, 0, 70), 0.3)
    c.step("right_foot", 8, 12, (0.35, -1.5, 0, 0), 0.5)
    c.step("left_foot", 13, 18, (-0.55, 1.1, 0, 72), 0.25)
    c.step("right_foot", 19, 22, (0.55, -2.1, 0, 6), 0.7)
    c.step("left_foot", 22, 28, (-0.6, 1.4, 0, 80), 0.4)
    c.travel(8, 13, 1.4)
    c.travel(19, 24, 1.6)
    marks(c, windup=8, trail_on=9, trail_off=25, cancel=29, recover=34)
    return c


def m1_5():
    """Arabesque: a whole turn with the blade out flat, down to the floor on her left, and ripped up to the sky; she
    goes up after it on one toe, the other leg behind, one line from the heel to the point."""
    c = rapier("zephyrin_m1_5", 75)
    c.start_from(m1_4(), 29)
    c.spin(5, 21, turns=-1, arm=-62, lift=4, air=0.45, feet=((0.55, -0.1, 0.25, 0), (-0.75, 0.55, 0.9, 30)),
           land=((0.6, -1.5, 0, -8), (-0.7, 0.9, 0, 40)))

    def sky(yaw, lean, az, el, y, side):
        return T(yaw, lean, az, el, (-2.35, -1.25, 0.75), side=side, bend=2, far=2.0, x=0, y=y, z=-0.75)

    c.sweep({
        0: {},
        5: P(60, 14, (2.5, -0.2, -0.7), -20, 0, (-2.5, 0.6, 0.3), x=0, y=-1.05, z=-0.3),
        21: P(40, 18, (1.6, -0.6, -1.2), 40, -10, (-2.7, 0.4, 0.2), x=0, y=-1.3, z=-0.2),
        25: P(70, 26, (0.55, -0.8, -1.2), 100, -24, (-2.7, 0.55, 0.5), side=8, x=-0.15, y=-1.55, z=-0.15),
        29: T(4, 4, -28, 14, (-2.8, -0.2, 0.4), x=0, y=-0.8, z=-0.7),
        34: sky(-44, -12, -62, 76, 0.05, -12),
        42: sky(-52, -16, -70, 83, 0.18, -15),
        50: T(-28, 14, -80, -14, (-2.6, 0.9, 0.5), side=4, bend=6, x=0, y=-1.2, z=-0.6),
        60: T(-20, 16, -74, -18, (-2.6, 1.1, 0.6), side=5, bend=10, far=1.8, x=0, y=-1.3, z=-0.55),
        75: GUARD}, blows=(29,))
    c.step("right_foot", 27, 32, (0.45, -0.95, 0, -20), 0.15)
    c.step("left_foot", 27, 35, (-0.7, 1.9, 1.5, 55), 0.3)
    c.step("left_foot", 43, 50, (-0.7, 1.3, 0, 70), 0.3)
    c.travel(23, 33, 2.6)
    marks(c, windup=25, trail_on=8, trail_off=35, cancel=46, recover=62)
    return c


# ---------------------------------------------------------------- the air: frame by frame round the middle of her
AIR = ("pitch", "yaw", "roll", "cx", "cy", "cz", "arm", "lift", "slide", "baz", "bel", "la", "le")


def whirl(c, rows, first, last):
    """The middle of the torso is placed (cx, cy, cz); the right arm (arm, lift), the blade (baz, bel) and the free arm
    (la, le) are as the torso sees them, so they go round with it however it turns."""
    tracks = {n: [(f, r[n]) for f, r in sorted(rows.items()) if n in r] or [(first, 0)] for n in AIR}
    path = []
    for f in range(first, last + 1):
        v = {n: smooth(tracks[n], f) for n in AIR}
        turn = R.ry(radians(v["yaw"])) * R.rx(-radians(v["pitch"])) * R.rz(radians(v["roll"]))
        ang = tuple(degrees(a) for a in R.to_euler(turn))
        off = R.motion((0, 0, 0, *ang)).p
        hips = (v["cx"] - off[0], v["cy"] - off[1], v["cz"] - off[2], *ang)
        t = R.motion(hips)
        hand = add(t.point((1.5, B.SHOULDER, 0)), mul(t.turn(way(v["arm"], v["lift"])), B.REACH + v["slide"]))
        other = t.turn(way(v["la"], v["le"]))
        path.append((f, hips, t, hand, t.turn(way(v["baz"], v["bel"])), other))
    go = []
    for i, p in enumerate(path):
        a, b = path[max(0, i - 1)][4], path[min(len(path) - 1, i + 1)][4]
        go.append((p[0], p[4], tuple((y - x) / 2 for x, y in zip(a, b))))
    edges = least_roll(go, None, getattr(c, "edge", None))
    for (f, hips, t, hand, aim, other), e in zip(path, edges):
        joint = t.point((-1.5, B.SHOULDER, 0))
        c.key(f, "linear", hips=hips, right=t.inv() * R.grasp(hand, aim, e),
              left=t.inv() * R.grasp(add(joint, mul(other, B.REACH + 0.15)), other, (0, -1, 0)))
    c.edge = edges[-1]


TUCK = ((0.5, -0.7, 1.6, 0), (-0.55, 0.45, 1.15, 0))


def air1():
    """Twin Swallow: two whole turns in the air with the arm straight out, the first flat, the second climbing."""
    c = rapier("zephyrin_air1", 42)
    c.floor = (30, 42)
    c.standing = True
    c.guard(0)
    g = dict(pitch=6, roll=0, cx=0, cz=0)
    whirl(c, {
        3: {**g, "yaw": -22, "cy": -0.45, "arm": -100, "lift": -12, "slide": 0.1, "baz": -150, "bel": -6, "la": 40, "le": 0},
        6: dict(yaw=4, pitch=12, roll=-10, cy=-0.1, arm=-110, lift=-4, slide=0.5, baz=-158, bel=-2, la=75, le=10),
        8: dict(yaw=58, pitch=14, roll=-14, cy=0.15, arm=-74, lift=2, slide=0.7, baz=-84, bel=2, la=105, le=12),
        12: dict(yaw=236, roll=-16, cy=0.3, arm=-80, lift=-6, baz=-128, bel=-8, la=100, le=18),
        16: dict(yaw=418, pitch=-4, roll=10, cy=0.75, arm=-72, lift=28, baz=-82, bel=30, la=105, le=-32),
        20: dict(yaw=600, roll=14, cy=1.0, arm=-78, lift=34, baz=-126, bel=38, la=100, le=-36),
        25: dict(yaw=735, pitch=2, roll=4, cy=0.6, arm=-60, lift=20, slide=0.4, baz=-70, bel=26, la=130, le=10),
        32: dict(yaw=776, pitch=8, roll=0, cy=-0.4, cz=0.1, arm=-57, lift=-42, slide=0.0, baz=-70, bel=8, la=137, le=55),
    }, 3, 32)
    c.key(2, ride=0, gaze=1, right_foot=FRONT, left_foot=BACK)
    c.key(7, "out", ride=1, gaze=0.2, right_foot=TUCK[0], left_foot=TUCK[1])
    c.key(20, ride=1, gaze=0.2, right_foot=TUCK[0], left_foot=TUCK[1])
    c.key(27, "inout", ride=1, gaze=1, right_foot=(0.45, -0.95, 0.7, 0), left_foot=(-0.55, 0.8, 0.45, 40))
    c.key(33, ride=0, right_foot=(0.4, -1.3, 0.1, 0), left_foot=(-0.55, 1.1, 0.1, 70))
    c.spins_marked = True
    marks(c, spin=5, trail_on=5, hit1=8, hit2=16, trail_off=21, cancel=22, recover=30)
    c.guard(42, "inout")
    return c


def air2():
    """Downdraft: head over heels, a beat with the point to the ground, then she corkscrews down on it and lands on one
    knee behind it."""
    c = rapier("zephyrin_air2", 63)
    c.floor = (24, 63)
    c.standing = True
    c.start_from(air1(), 22, carry=False)
    start = air1().sample(22, resolved=False)["hips"][4]
    base = 720
    whirl(c, {
        2: dict(pitch=-8, yaw=base - 90, roll=6, cx=0, cy=0.5, cz=0, arm=-60, lift=30, slide=0.4, baz=-40, bel=50, la=110, le=-20),
        6: dict(pitch=80, yaw=base - 20, roll=0, cy=1.0, arm=-40, lift=10, slide=0.6, baz=-6, bel=20, la=150, le=10),
        11: dict(pitch=262, yaw=base, cy=1.35, lift=20, bel=34),
        15: dict(pitch=392, yaw=base - 15, cy=1.3, arm=-30, lift=10, baz=-10, bel=-55, la=160, le=40),
        17: dict(pitch=380, yaw=base - 5, cy=1.3, lift=5, bel=-68),
        21: dict(pitch=400, yaw=base + 200, cy=0.6, cz=-0.4, arm=-25, lift=-25, slide=0.7, baz=-12, bel=-74),
        25: dict(pitch=382, yaw=base + 380, cy=-1.25, cz=-1.0, arm=-48, lift=-4, slide=0.7, baz=-44, bel=-1, la=135, le=40),
        29: dict(pitch=390, yaw=base + 388, cy=-1.5, cz=-1.05, lift=-8, bel=-2, la=130, le=48),
        40: dict(pitch=388, yaw=base + 390, cy=-1.45, lift=-6, bel=0),
        54: dict(pitch=368, yaw=base + 418, cy=-0.75, cz=0.1, arm=-57, lift=-40, slide=0.0, baz=-70, bel=8, la=137, le=55),
    }, 2, 54)
    c.key(2, ride=1, gaze=0.3, right_foot=TUCK[0], left_foot=TUCK[1])
    c.key(12, ride=1, gaze=0, right_foot=TUCK[0], left_foot=TUCK[1])
    c.key(17, "out", ride=1, gaze=0.5, right_foot=(0.45, 0.3, 0.3, 0), left_foot=(-0.5, -0.4, 1.3, 0))
    c.key(21, ride=1, right_foot=(0.45, 0.2, 0.3, 0), left_foot=(-0.5, -0.3, 1.2, 0))
    c.key(25, "in", ride=0, gaze=1, right_foot=(0.7, -1.9, 0, -10), left_foot=(-0.85, 1.55, 0, 55))
    c.key(46, right_foot=(0.7, -1.9, 0, -10), left_foot=(-0.85, 1.55, 0, 55))
    c.key(63, "inout", right_foot=FRONT, left_foot=BACK)
    marks(c, spin=4, windup=14, trail_on=4, hit1=25, trail_off=29, cancel=34, recover=46)
    c.guard(63, "inout")
    return c


COMBO = {"m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
AIRS = {"air1": air1, "air2": air2}
CLIPS = {**COMBO, **AIRS}
