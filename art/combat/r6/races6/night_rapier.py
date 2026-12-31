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
GUARD = P(58, 8, (2.4, -0.25, -0.5), -26, 9, (-2.75, 0.55, 0.45), x=0, y=-0.72, z=0.2)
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


TIP, FLOOR_TIP = 5.0, -2.5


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
        row = P(58 + 3.5 * sin(a), 8 + 2 * late, (2.4, -0.25 + 0.14 * late, -0.5 - 0.1 * sin(a)),
                -26 + 7 * cos(ring), 9 + 7 * sin(ring), (-2.75 + 0.1 * sin(a), 0.55 + 0.28 * sin(2 * a - 1.8), 0.45),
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
              right=fist("right", way(-30 + 5 * rock, -38 - 4 * sink), way(-24 + 5 * rock, 14 - 6 * sink), (0, -1, 0), 0.1),
              left=fist("left", go, go, None, 0.15))
    return c


# ---------------------------------------------------------------- the combo
def m1_1():
    """First Touch: the chest winds right round, the fist behind the hip, then one straight line from heel to tip."""
    c = rapier("zephyrin_m1_1", 34)
    c.guard(0)
    back = (-2.45, 0.2, 0.95)

    def lunge(y, lean, az=-40, el=4, yaw=72):
        return T(yaw, lean, az, el, (-3.0, 0.15, 0.15), x=0, y=y, z=-1.05)

    c.sweep({
        0: {},
        4: P(-46, -3, (2.3, -0.75, 0.95), -46, 2, (-2.2, 0.55, -1.25), x=0.2, y=-1.0, z=0.7),
        5: P(-54, -4, (2.3, -0.8, 1.05), -50, 1, (-2.3, 0.55, -1.2), x=0.2, y=-1.05, z=0.75),
        9: lunge(-1.12, 22),
        12: lunge(-1.2, 26, -41, 3, 75),
        16: T(62, 17, -30, -10, back, bend=24, far=1.55, x=0, y=-0.88, z=-0.55),
        23: P(50, 10, (2.2, -0.55, -0.35), -34, -4, (-2.6, 0.45, 0.6), x=0, y=-0.62, z=-0.15),
        34: GUARD}, blows=(9,))
    c.step("right_foot", 4, 9, (0.35, -1.95, 0, 0), 0.55)
    c.step("left_foot", 6, 12, (-0.55, 1.5, 0, 80), 0.2)
    c.travel(5, 11, 3.0)
    marks(c, windup=5, trail_on=6, trail_off=12, cancel=15, recover=18)
    return c


def m1_2():
    """Crosswind: the point is drawn out wide on her right and torn flat across everything to past her left side."""
    c = rapier("zephyrin_m1_2", 40)
    c.start_from(m1_1(), 15)
    c.sweep({
        0: {},
        4: P(-20, 12, (2.6, -0.2, 0.55), -100, -6, (-1.5, 0.2, -1.5), x=0.1, y=-1.2, z=-0.3),
        7: P(-34, 14, (2.6, -0.1, 0.7), -128, -4, (-1.3, 0.2, -1.55), side=-6, x=0.15, y=-1.3, z=-0.3),
        11: T(72, 9, 56, 15, (-2.6, 0.1, 0.9), x=0, y=-0.95, z=-0.9),
        14: T(92, 4, 80, 22, (-2.6, 0.4, 1.0), side=7, x=-0.1, y=-0.7, z=-0.9),
        18: T(98, 6, 88, 14, (-2.6, 0.5, 1.0), side=8, x=-0.1, y=-0.9, z=-0.85),
        27: T(80, 12, 52, -8, (-2.6, 0.6, 0.4), side=4, bend=18, far=1.65, y=-0.8, z=-0.5),
        40: GUARD}, blows=(11,))
    c.step("left_foot", 4, 11, (-0.6, -1.75, 0, -6), 0.55)
    c.step("right_foot", 11, 17, (0.95, 0.75, 0, -55), 0.2)
    c.travel(6, 13, 2.2)
    marks(c, windup=6, trail_on=7, trail_off=15, cancel=18, recover=23)
    return c


def m1_3():
    """Passata: she folds under his guard, head low, the blade level beside her, slides in and the point comes up."""
    c = rapier("zephyrin_m1_3", 45)
    c.start_from(m1_2(), 18)

    def under(yaw, lean, az, el, y, z, far=2.0):
        return T(yaw, lean, az, el, (-2.55, -0.85, 0.55), bend=3, far=far, x=0, y=y, z=z)

    c.sweep({
        0: {},
        6: P(-24, 52, (2.75, -0.3, 0.1), -36, 1, (-1.3, -0.5, -1.55), x=0.15, y=-1.45, z=0.15),
        9: P(-34, 60, (2.8, -0.25, 0.45), -42, -1, (-1.2, -0.5, -1.6), x=0.2, y=-1.55, z=0.3),
        14: under(68, 38, 34, 24, -1.35, -0.95),
        17: under(80, 37, 42, 34, -1.25, -1.05),
        23: under(66, 26, 32, 14, -0.85, -0.8, 1.7),
        32: P(40, 14, (2.3, -0.2, -0.6), 4, 6, (-2.5, -0.3, 0.6), x=0, y=-0.8, z=-0.3),
        45: GUARD}, blows=(14,))
    c.step("right_foot", 6, 14, (0.45, -2.05, 0, 4), 0.3)
    c.step("left_foot", 11, 19, (-0.65, 1.6, 0, 84), 0.4)
    c.travel(8, 17, 3.8)
    c.key(0, head=(0, 0, 0))
    c.key(8, "inout", head=(-22, 0, 0))
    c.key(15, "inout", head=(0, 0, 0))
    marks(c, windup=9, trail_on=10, trail_off=18, cancel=23, recover=28)
    return c


def m1_4():
    """Two for One: up onto her toes for a jab at the face, everything drawn back, and a stamp with a jab at the knee."""
    c = rapier("zephyrin_m1_4", 50)
    c.start_from(m1_3(), 23)

    def high(yaw, y, el):
        return T(yaw, 0, -42, el, (-2.7, 0.0, 0.8), x=0, y=y, z=-0.75)

    def low(yaw, lean, az, el, y):
        return T(yaw, lean, az, el, (-2.2, 1.75, 0.45), side=6, x=0, y=y, z=-1.1)

    c.sweep({
        0: {},
        6: P(-6, -6, (2.2, -0.1, 0.7), -30, 0, (-1.25, 0.2, -1.45), x=0.15, y=-0.75, z=0.35),
        9: P(-14, -8, (2.2, -0.15, 0.95), -36, -2, (-1.2, 0.2, -1.45), x=0.15, y=-0.7, z=0.45),
        12: high(46, -0.3, 19),
        14: high(48, -0.3, 19),
        17: P(-4, 2, (2.2, -0.65, 0.7), -6, 14, (-1.35, 0.9, -1.35), x=0.15, y=-1.05, z=0.3),
        19: P(-10, 4, (2.2, -0.7, 0.85), 0, 12, (-1.3, 1.0, -1.35), x=0.15, y=-1.12, z=0.35),
        22: low(48, 32, -54, -11, -1.2),
        26: low(52, 35, -52, -12, -1.32),
        32: T(62, 18, -48, -4, (-2.4, 1.2, 0.6), bend=14, far=1.7, y=-0.95, z=-0.7),
        40: P(68, 12, (2.3, -0.5, -0.45), -30, 0, (-2.6, 0.9, 0.5), x=0, y=-0.8, z=-0.2),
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
    """Arabesque: a whole turn with the blade out flat, down to the floor on her left, and ripped up to the sky; the
    blow lands at the top, on her toes, one line from the back heel to the point."""
    c = rapier("zephyrin_m1_5", 75)
    c.start_from(m1_4(), 29)
    c.spin(5, 21, turns=-1, arm=-66, lift=17, air=0.45, feet=((0.55, -0.1, 0.25, 0), (-0.75, 0.55, 0.9, 30)),
           land=((0.6, -1.5, 0, -8), (-0.7, 0.9, 0, 40)))

    def sky(yaw, lean, az, el, y, side):
        return T(yaw, lean, az, el, (-2.35, -1.3, 0.85), side=side, bend=1, far=2.05, x=0, y=y, z=-0.85)

    c.sweep({
        0: {},
        5: P(60, 14, (2.5, -0.2, -0.7), -20, 4, (-2.5, 0.6, 0.3), x=0, y=-1.05, z=-0.3),
        21: P(40, 18, (1.6, -0.6, -1.2), 40, -10, (-2.7, 0.4, 0.2), x=0, y=-1.3, z=-0.2),
        25: P(72, 28, (0.6, -0.75, -1.2), 100, -20, (-2.7, 0.55, 0.5), side=8, x=-0.15, y=-1.5, z=-0.2),
        29: sky(-14, -6, -42, 75, 0.05, -6),
        33: sky(-24, -10, -50, 84, 0.18, -10),
        38: sky(-16, -3, -56, 68, -0.22, -5),
        47: T(-2, 14, -56, -4, (-2.6, 0.7, 0.5), side=3, bend=4, x=0, y=-0.95, z=-0.65),
        54: T(-22, 24, -82, -16, (-2.6, 1.2, 0.6), side=8, bend=12, far=1.75, x=0, y=-1.38, z=-0.5),
        63: P(34, 14, (2.5, -0.4, -0.4), -44, -4, (-2.7, 0.7, 0.5), x=0, y=-0.95, z=-0.2),
        75: GUARD}, blows=(29,))
    c.step("right_foot", 24, 29, (0.45, -1.05, 0, -10), 0.2)
    c.step("left_foot", 23, 30, (-0.6, 1.55, 0.35, 45), 0.3)
    c.step("left_foot", 43, 50, (-0.7, 1.3, 0, 70), 0.3)
    c.travel(22, 30, 2.6)
    marks(c, windup=25, trail_on=8, trail_off=33, cancel=46, recover=62)
    return c


# ---------------------------------------------------------------- the air: frame by frame round the middle of her
AIR = ("pitch", "yaw", "roll", "cx", "cy", "cz", "arm", "lift", "slide", "baz", "bel", "la", "le")


def whirl(c, rows, first, last):
    """The middle of the torso is placed (cx, cy, cz); the right arm (arm, lift), the blade (baz, bel) and the free arm
    (la, le) are as the torso sees them, so they go round with it however it turns."""
    tracks = {n: [(f, r[n]) for f, r in sorted(rows.items()) if n in r] or [(first, 0)] for n in AIR}
    path = []
    drag = [(first, 0), (first + 4, 1), (last - 6, 1), (last, 0)]
    for f in range(first, last + 1):
        v = {n: smooth(tracks[n], f) for n in AIR}
        w, spun = smooth(drag, f), smooth(tracks["yaw"], f)
        v["arm"] += clamp((smooth(tracks["yaw"], f - 1.0) - spun) * w, -50, 50)
        v["baz"] += clamp((smooth(tracks["yaw"], f - 2.2) - spun) * w, -95, 95)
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
KNEES = ((0.65, -1.15, 1.9, 0), (-0.7, -0.35, 1.65, 0))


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
        24: dict(yaw=730, pitch=4, roll=4, cy=0.3, arm=-60, lift=14, slide=0.4, baz=-84, bel=20, la=125, le=0),
        30: dict(yaw=778, pitch=24, roll=0, cy=-1.3, cz=-0.1, arm=-100, lift=-22, slide=0.3, baz=-120, bel=4, la=95, le=14),
        34: dict(yaw=782, pitch=28, cy=-1.4, arm=-108, lift=-24, baz=-130, bel=2, la=92, le=8),
    }, 3, 34)
    c.key(2, ride=0, gaze=1, right_foot=FRONT, left_foot=BACK)
    c.key(5, "out", ride=1, gaze=0.2, right_foot=KNEES[0], left_foot=KNEES[1])
    c.key(17, ride=1, gaze=0.2, right_foot=KNEES[0], left_foot=KNEES[1])
    c.key(24, "inout", ride=1, gaze=1, right_foot=(0.5, -0.9, 0.9, 0), left_foot=(-0.6, 0.8, 0.7, 40))
    c.key(30, "in", ride=0, right_foot=(0.65, -1.35, 0, -5), left_foot=(-0.8, 1.15, 0, 62))
    c.key(34, ride=0, right_foot=(0.65, -1.35, 0, -5), left_foot=(-0.8, 1.15, 0, 62))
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
        25: dict(pitch=382, yaw=base + 380, cy=-1.15, cz=-1.0, arm=-48, lift=-4, slide=0.7, baz=-44, bel=-1, la=135, le=40),
        31: dict(pitch=400, yaw=base + 392, cy=-1.42, cz=-1.1, arm=-30, lift=-8, bel=-44, baz=-20, la=130, le=48),
        37: dict(pitch=394, yaw=base + 394, cy=-1.2, cz=-0.9, lift=-8, bel=-34, la=115, le=30),
        46: dict(pitch=374, yaw=base + 408, cy=-0.75, cz=-0.2, arm=-70, lift=-22, slide=0.2, baz=-100, bel=14, la=100, le=10),
        54: dict(pitch=368, yaw=base + 418, cy=-0.55, cz=0.1, arm=-57, lift=-40, slide=0.0, baz=-70, bel=8, la=137, le=55),
    }, 2, 54)
    c.key(2, ride=1, gaze=0.3, right_foot=TUCK[0], left_foot=TUCK[1])
    c.key(12, ride=1, gaze=0, right_foot=TUCK[0], left_foot=TUCK[1])
    c.key(17, "out", ride=1, gaze=0.5, right_foot=(0.45, 0.3, 0.3, 0), left_foot=(-0.5, -0.4, 1.3, 0))
    c.key(21, ride=1, right_foot=(0.45, 0.2, 0.3, 0), left_foot=(-0.5, -0.3, 1.2, 0))
    c.key(25, "in", ride=0, gaze=1, right_foot=(0.7, -1.9, 0, -10), left_foot=(-0.85, 1.55, 0, 55))
    c.key(37, right_foot=(0.7, -1.9, 0, -10), left_foot=(-0.85, 1.55, 0, 55))
    c.key(63, "inout", right_foot=FRONT, left_foot=BACK)
    marks(c, spin=4, windup=14, trail_on=4, hit1=25, trail_off=29, cancel=34, recover=46)
    c.guard(63, "inout")
    return c


COMBO = {"m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
AIRS = {"air1": air1, "air2": air2}
CLIPS = {**COMBO, **AIRS}
