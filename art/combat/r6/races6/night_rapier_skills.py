"""Zephyrin's rapier abilities, night 2026-12-31, from the same guard as night_rapier.py.

    cd art/combat/r6
    /mnt/e/tools/fae-py/bin/python3 -B flow_gate.py check --module races6/night_rapier_skills.py
    /mnt/e/tools/fae-py/bin/python3 -B races6/night_rapier_export.py

q  Skylark Thrust: blade to her face, folded into a ball, then one flat line and a flourish with her back to them
e  Hundred Petals: five whipped cuts that never stop (the point draws a flower), a crouch and one huge sweep
r  Gathering Gale: a whole turn with the blade out, the blade stood up tall on her toes, a deep court bow
c  Cyclone: the point wheeled twice over her head, one straight diagonal to the sky, cast forward
x  Heaven's Edge: a kneeling salute, a spinning leap, the dive onto the point, a cross of two cuts, the last lunge
Hit times and lengths are the kit's.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
from night_rapier import P, T, GUARD, FRONT, BACK, rapier, feet, marks

OUT = (-2.9, 0.2, 0.2)
UPBACK = (-2.6, 1.4, 0.7)
BEHIND = (-2.3, -0.7, 1.0)


def begin(name, length):
    c = rapier("zephyrin_" + name, length)
    c.guard(0)
    return c


def turned(row, blade):
    """The same row, the blade counted whole turns further round, so it does not wind back."""
    return {**row, "blade": row["blade"] + blade}


# ---------------------------------------------------------------- Q
def q():
    c = begin("q", 65)
    c.standing = True  # the kit's dash carries her, the clip has no travel of its own
    coil = dict(x=0.1, z=0.5)
    c.sweep({
        0: {},
        5: P(8, -5, (0.85, 0.7, -1.55), 4, 84, (-2.4, -0.6, 0.6), x=0, y=-0.3, z=0.1),
        8: P(6, -6, (0.85, 0.75, -1.55), 2, 88, (-2.45, -0.6, 0.6), x=0, y=-0.25, z=0.1),
        13: P(-22, 40, (2.0, -0.75, 0.4), -4, 2, (-1.1, -0.9, -1.45), y=-1.7, **coil),
        15: P(-28, 46, (2.0, -0.75, 0.55), -6, 1, (-1.05, -0.9, -1.45), y=-1.8, **coil),
        19: T(62, 56, -30, 0, BEHIND, far=2.05, x=0, y=-0.85, z=-0.9),
        24: T(64, 58, -30, -1, BEHIND, far=2.05, x=0, y=-0.9, z=-1.0),
        29: T(60, 40, -40, -16, UPBACK, bend=2, x=0, y=-1.25, z=-0.7),
        36: T(-20, 20, -122, -6, (-2.7, 1.8, -0.1), bend=3, x=0, y=-1.1, z=-0.2),
        43: T(-30, 24, -138, -12, (-2.75, 1.95, 0.1), bend=3, x=0, y=-1.4, z=-0.1),
        50: T(-12, 20, -116, -14, (-2.8, 1.6, 0.1), bend=8, x=0, y=-1.3, z=0),
        57: P(48, 12, (2.45, -0.3, -0.4), -48, 2, (-2.75, 0.7, 0.45), x=0, y=-0.85, z=0.15),
        65: GUARD}, blows=(19,))
    feet(c, (5, (0.3, -0.45, 0, 0), (-0.35, 0.35, 0, 60)), (9, (0.3, -0.45, 0, 0), (-0.35, 0.35, 0, 60)),
         (13, (0.55, -0.95, 0, -5), (-0.6, 1.05, 0, 50)), (15, (0.55, -0.95, 0, -5), (-0.6, 1.05, 0, 50)),
         (19, (0.4, -1.9, 0.2, 0), (-0.45, 1.9, 0.35, 70)), (25, (0.4, -1.9, 0.15, 0), (-0.45, 1.95, 0.4, 70)),
         (30, (0.45, -1.7, 0, 10), (-0.5, 1.2, 0, 70)), (37, (0.65, -0.9, 0, -20), (-0.7, 1.0, 0, 60)),
         (51, (0.65, -0.9, 0, -20), (-0.7, 1.0, 0, 60)), (59, FRONT, BACK))
    marks(c, trail_on=15, trail_off=29, recover=49)
    c.guard(65, "inout")
    return c


# ---------------------------------------------------------------- E
def e():
    c = begin("e", 98)
    c.lead = (5, 2.5)

    def jab(az, el, y, l=OUT):
        yaw = 94 if az > 0 else 34
        return T(yaw, 12 if el > 0 else 22, az, el, l, x=0, y=y, z=-0.9)

    def hip(az, el, y, yaw=-16):
        return P(yaw, 4, (2.35, -0.85, 0.75), az, el, (-1.5, 0.3, -1.45), x=0.15, y=y, z=0.15)

    high, low = (-0.3, 31), (-1.2, -8)
    ends = ((48, high), (-42, low), (48, high), (-42, low), (48, high))
    rows = {0: {}}
    for i, (az, (y, el)) in enumerate(ends):
        h = 12 + 8 * i
        rows[h - 4] = hip(az * 0.6, el * 0.4, (y - 0.95) / 2)
        rows[h] = jab(az, el, y, OUT if i % 2 else UPBACK)
        rows[h + 1] = jab(az, el, y, OUT if i % 2 else UPBACK)
    rows.update({
        49: hip(-30, 6, -1.0),
        53: P(-34, 30, (2.6, -0.1, 0.9), -120, 4, (-1.0, 0.2, -1.55), x=0.2, y=-1.45, z=0.2),
        57: P(-52, 32, (2.55, -0.05, 1.0), -138, 4, (-0.95, 0.25, -1.55), x=0.25, y=-1.6, z=0.3),
        62: T(26, 18, -52, 10, (-2.8, 0.4, 0.5), x=0, y=-1.05, z=-1.0),
        66: T(96, 12, 48, 14, (-2.7, -0.4, 0.9), side=8, x=-0.1, y=-0.85, z=-1.0),
        69: T(132, 10, 96, 16, (-2.7, -0.5, 0.9), side=10, x=-0.15, y=-0.85, z=-0.9),
        73: T(138, 14, 104, 8, (-2.7, -0.5, 0.9), side=10, bend=6, x=-0.15, y=-1.0, z=-0.85),
        80: T(112, 14, 66, -16, (-2.6, -0.2, 0.7), side=6, bend=18, far=1.65, x=-0.1, y=-1.0, z=-0.6),
        88: P(76, 10, (2.45, -0.3, -0.4), -44, -10, (-2.75, 0.4, 0.45), x=0, y=-0.85, z=0),
        98: GUARD})
    c.sweep(rows, blows=(12, 20, 28, 36, 44, 62))
    c.step("right_foot", 7, 12, (0.4, -1.8, 0, 0), 0.4)
    c.step("left_foot", 15, 20, (-0.75, 0.55, 0, 40), 0.3)
    c.step("right_foot", 23, 28, (0.8, -1.55, 0, -30), 0.4)
    c.step("left_foot", 31, 36, (-0.6, 1.3, 0, 70), 0.3)
    c.step("right_foot", 39, 44, (0.3, -0.95, 0, 0), 0.35)
    c.step("left_foot", 39, 44, (-0.35, 0.6, 0, 60), 0.2)
    c.step("right_foot", 47, 54, (0.6, 0.35, 0, -40), 0.45)
    c.step("left_foot", 48, 55, (-0.65, -1.15, 0, 10), 0.3)
    c.step("right_foot", 56, 62, (0.55, -2.3, 0, 10), 0.75)
    c.step("left_foot", 61, 68, (-0.7, 1.45, 0, 80), 0.4)
    c.travel(9, 13, 0.7)
    c.travel(25, 29, 0.7)
    c.travel(58, 64, 2.6)
    marks(c, trail_on=9, windup=51, trail_off=66, recover=78)
    c.guard(98, "inout")
    return c


# ---------------------------------------------------------------- R
def r():
    c = begin("r", 88)
    c.standing = True
    c.lead = (5, 2.5)
    c.spin(7, 22, turns=1, arm=-80, lift=-14, air=0.3,
           feet=((0.35, -0.3, 0.05, 0), (-0.55, 0.35, 0.85, 40)), land=((0.3, -0.35, 0, 0), (-0.25, 0.25, 0, 50)))
    tall = (-2.55, -0.35, 0.25)

    def stood(y, lean, el):
        return P(16, lean, (0.95, 0.9, -1.55), 2, el, tall, x=0, y=y, z=0)

    def bow(y, lean, yaw, az, el):
        return P(yaw, lean, (2.9, 0.75, -0.2), az, el, (-2.4, -0.3, 1.45), x=0, y=y, z=-0.3)

    def ring(y, az, el, side):
        return P(16, -10, (1.2, 1.7, -1.1), az, el, tall, side=side, x=0, y=y, z=0)

    c.sweep({
        0: {},
        3: P(12, 18, (2.5, -0.5, -0.5), -70, -22, (-2.8, 0.2, 0.3), x=0.05, y=-1.15, z=0.1),
        7: P(0, 20, (2.6, -0.45, 0.1), -100, -18, (-2.85, 0.4, 0.2), x=0.1, y=-1.25, z=0.1),
        22: P(56, 4, (2.6, 0.3, -0.5), -30, 16, (-2.85, 0.5, 0.2), x=0, y=-0.6, z=0),
        26: ring(0.0, 0, 66, 0),
        29: ring(0.06, 90, 56, 7),
        32: ring(0.12, 180, 66, 0),
        35: ring(0.16, 270, 56, -7),
        38: ring(0.18, 360, 66, 0),
        42: turned(P(20, -16, (1.9, 2.0, -0.4), 40, 70, (-2.8, 0.7, -0.2), x=0, y=0.15, z=0.1), 360),
        46: turned(bow(-1.0, 38, 46, -88, 0), 360),
        49: turned(bow(-1.2, 46, 52, -96, -3), 360),
        52: turned(bow(-1.12, 43, 50, -97, -1), 360),
        56: turned(bow(-1.0, 36, 46, -90, 4), 360),
        66: turned(P(44, 16, (2.8, -0.2, -0.4), -66, 14, (-2.7, 0.9, 0.6), x=0, y=-0.75, z=0), 360),
        77: turned(P(56, 12, (2.5, -0.4, -0.3), -44, -4, (-2.75, 0.4, 0.45), x=0, y=-0.95, z=0.15), 360),
        88: turned(GUARD, 360)}, blows=(26, 46))
    feet(c, (3, FRONT, BACK), (31, (0.3, -0.35, 0, 0), (-0.25, 0.25, 0, 50)),
         (40, (0.3, -0.35, 0, 0), (-0.25, 0.25, 0, 50)), (46, (0.35, -1.7, 0, 0), (-0.55, 2.0, 0, 70)),
         (56, (0.35, -1.7, 0, 0), (-0.55, 2.0, 0, 70)), (66, (0.35, -1.2, 0, 0), (-0.55, 1.1, 0, 65)), (82, FRONT, BACK))
    c.key(26, head=(0, 0, 0))
    c.key(38, head=(10, 0, 0))
    c.key(48, "inout", head=(-16, 0, 0))
    c.key(56, head=(-12, 0, 0))
    c.key(68, "inout", head=(0, 0, 0))
    marks(c, open=5, trail_on=6, shut=26, trail_off=51, recover=68)
    c.guard(88, "inout")
    return c


# ---------------------------------------------------------------- C
def c_():
    c = begin("c", 81)
    c.lead = (4, 2)
    rows = {
        0: {},
        # sunk, the blade level beside her head, pointing left
        5: P(30, 20, (1.5, 1.0, -1.45), 100, 6, (-2.7, -0.2, 0.6), x=0, y=-1.5, z=0.2),
        8: P(22, 22, (1.5, 1.05, -1.45), 118, 8, (-2.7, -0.2, 0.6), x=0, y=-1.6, z=0.25),
    }
    # two wheels over her head, the body rising under them
    for i, (f, az) in enumerate(((11, 30), (13, -50), (15, -135), (17, -220), (19, -305), (21, -395), (23, -490), (25, -585))):
        a = i / 7
        sway = (1, 0, -1, 0)[i % 4]
        rows[f] = P(30 + 14 * sway, 4 - 8 * a, (1.6 + 0.25 * sway, 2.0, -0.55), az, 14 + 10 * a,
                    (-2.8, 0.1 + 0.5 * a, 0.3), side=6 * sway, x=0.1 * sway, y=-1.0 + 0.9 * a, z=0.1)
    up = P(62, -16, (1.9, 2.2, -0.15), -700, 86, (-2.1, -0.8, 0.9), x=0, y=0.2, z=0)
    cast = turned(T(44, 42, -30, 0, UPBACK, bend=1, far=2.05, x=0, y=-1.3, z=-1.25), -720)
    rows.update({
        26: {**up, "tilt": 90},
        29: {**up, "blade": -712, "tilt": 100},
        33: cast,
        36: turned(T(56, 44, -18, -6, UPBACK, x=0, y=-1.4, z=-1.3), -720),
        43: turned(T(78, 16, 34, 30, (-2.5, 0.3, 0.9), bend=10, far=1.85, x=0, y=-1.0, z=-0.6), -720),
        50: turned(T(90, -2, 46, 42, (-2.3, -0.5, 1.0), bend=20, far=1.6, x=0, y=-0.7, z=-0.1), -720),
        58: turned(P(52, -12, (1.9, 1.2, -1.3), -10, 70, (-2.7, -0.2, 0.7), x=0, y=-0.65, z=0.2), -720),
        69: turned(P(48, 8, (2.6, 0.0, -0.4), -70, -10, (-2.75, 0.8, 0.45), x=0, y=-1.0, z=0.15), -720),
        81: turned(GUARD, -720),
    })
    c.sweep(rows, blows=(33,))
    c.step("right_foot", 2, 6, (0.75, -0.7, 0, -20), 0.3)
    c.step("left_foot", 3, 8, (-0.75, 0.7, 0, 50), 0.25)
    c.step("left_foot", 22, 28, (-0.45, 0.9, 0, 60), 0.4)
    c.step("right_foot", 28, 33, (0.45, -2.2, 0, 0), 0.8)
    c.step("left_foot", 36, 43, (-0.65, 1.35, 0, 75), 0.2)
    c.travel(28, 34, 1.6)
    marks(c, windup=6, trail_on=8, trail_off=37, recover=59)
    c.key(27, head=(14, 0, 0))
    c.key(33, head=(0, 0, 0))
    c.guard(81, "inout")
    return c


# ---------------------------------------------------------------- X
def x():
    c = begin("x", 214)
    c.standing = True
    c.lead = (2.8, 1.4)
    # the leap: two turns with the blade out and raised
    c.spin(46, 66, turns=2, arm=-70, lift=38, feet=((0.45, -0.3, 0.5, 0), (-0.45, 0.25, 1.2, 20)),
           land=((0.45, -0.2, 0.7, 0), (-0.45, 0.5, 0.2, 20)))
    low_left = (-2.3, -0.8, 0.8)

    def knelt(y, lean, el):
        return P(10, lean, (0.9, 0.7, -1.55), 2, el, (-2.8, -0.3, 0.4), x=0, y=y, z=0.2)

    def peak(y, lean, el):
        return P(30, lean, (1.75, 2.25, 0.0), 0, el, (-2.7, -0.1, 0.5), x=0, y=y, z=0.1)

    def plunge(lean, y, el, yaw=30):
        return T(yaw, lean, -28, el, UPBACK, bend=2, x=0, y=y, z=-1.0)

    def drawn(y, z, yaw, az):
        # the hilt at her ribs, the blade out level to the side where both show, the free hand aiming
        return P(yaw, -8, (2.7, -0.1, 0.5), az, 6, (-1.3, 0.7, -1.65), x=0.15, y=y, z=z)

    c.sweep({
        0: {},
        6: knelt(-1.2, 8, 80),
        12: knelt(-1.6, 16, 89),
        18: knelt(-1.35, 0, 93),
        24: knelt(-1.55, 6, 91),
        32: P(-20, 30, (2.3, -0.4, 0.8), -140, -10, (-1.0, -0.2, -1.55), x=0.15, y=-1.45, z=0.2),
        39: P(-34, 36, (2.2, -0.5, 0.9), -156, -12, (-0.95, -0.2, -1.55), x=0.2, y=-1.65, z=0.3),
        46: P(30, -4, (2.3, 1.4, -0.3), -40, 38, (-2.8, 0.5, 0.2), x=0, y=1.0, z=0),
        66: P(30, -8, (2.1, 1.9, -0.2), -20, 60, (-2.8, 0.4, 0.2), x=0, y=3.5, z=0),
        70: peak(3.8, -18, 90),
        79: peak(4.1, -26, 98),
        84: P(20, 20, (1.9, 2.0, -0.6), 0, 40, (-2.8, 0.4, 0.3), x=0, y=4.2, z=0),
        88: plunge(70, 3.6, -48),
        91: plunge(66, 1.5, -50),
        94: plunge(36, -1.05, -32),
        98: plunge(38, -1.2, -28),
        102: plunge(42, -1.4, -24),
        106: plunge(28, -0.95, -24),
        # the first stroke of the cross: from high on her left down through him to low right
        111: P(104, 4, (0.8, 1.7, -1.3), 100, 54, (-2.6, -0.2, 0.7), x=-0.15, y=-0.8, z=-0.4),
        116: T(28, 22, -28, 2, low_left, x=0, y=-1.15, z=-1.0),
        120: T(-20, 30, -86, -28, UPBACK, side=-10, x=0.15, y=-1.45, z=-0.9),
        # the second: from high on her right down to low left
        127: P(-24, -6, (2.5, 1.7, 0.2), -104, 56, (-1.2, 0.3, -1.5), x=0.2, y=-0.7, z=-0.3),
        132: T(40, 22, -28, 2, low_left, x=0, y=-1.15, z=-1.1),
        136: T(108, 30, 84, -18, UPBACK, side=10, x=-0.15, y=-1.3, z=-0.9),
        140: T(112, 30, 90, -19, UPBACK, side=10, x=-0.15, y=-1.32, z=-0.85),
        149: drawn(-1.2, 0.4, -6, -78),
        155: drawn(-1.4, 0.6, -14, -86),
        162: drawn(-1.55, 0.75, -22, -96),
        166: T(48, 38, -42, 0, (-2.95, 0.1, 0.4), bend=2, far=2.05, x=0, y=-1.65, z=-1.9),
        176: T(49, 39, -42, 0, (-2.95, 0.15, 0.45), bend=2, far=2.05, x=0, y=-1.68, z=-1.95),
        181: T(38, 28, -62, -8, (-2.8, 0.5, 0.5), bend=6, far=1.9, x=0, y=-1.4, z=-1.55),
        186: T(28, 20, -78, -10, (-2.7, 0.7, 0.6), bend=10, far=1.8, x=0, y=-1.25, z=-1.3),
        193: P(30, -4, (1.9, 1.3, -1.3), 8, 80, (-2.5, -0.6, 0.6), x=0, y=-0.6, z=-0.7),
        203: P(58, 8, (2.45, -0.3, -0.5), -40, 6, (-2.75, 0.6, 0.45), x=0, y=-0.95, z=-0.1),
        214: GUARD}, blows=(94, 116, 132, 166))
    feet(c, (6, (0.45, -1.3, 0, 0), (-0.5, 1.45, 0, 30)), (26, (0.45, -1.3, 0, 0), (-0.5, 1.45, 0, 30)),
         (33, (0.75, 0.4, 0, -30), (-0.7, -0.9, 0, 10)), (40, (0.75, 0.4, 0, -30), (-0.7, -0.9, 0, 10)))
    c.key(42, ride=0, right_foot=(0.6, 0.2, 0, -20), left_foot=(-0.6, -0.5, 0, 10))
    c.key(72, ride=1, right_foot=(0.45, -0.2, 0.7, 0), left_foot=(-0.45, 0.5, 0.2, 20))
    c.key(82, ride=1, right_foot=(0.45, 0.3, 0.3, 0), left_foot=(-0.45, -0.4, 1.3, 0))
    c.key(88, ride=1, right_foot=(0.45, 0.4, 0.2, 0), left_foot=(-0.45, 0.7, 0.5, 20))
    c.key(91, ride=1, right_foot=(0.5, -0.9, 0.3, 0), left_foot=(-0.6, 1.0, 0.4, 40))
    c.key(94, "in", ride=0, right_foot=(0.7, -2.1, 0, -10), left_foot=(-0.85, 1.0, 0, 55))
    feet(c, (107, (0.7, -2.1, 0, -10), (-0.85, 1.0, 0, 55)), (111, (0.75, -0.3, 0.3, -30), (-0.75, -0.6, 0, 10)),
         (113, (0.7, -1.4, 0.7, -10), (-0.75, 0.1, 0.6, 30)),
         (116, (0.6, -2.3, 0, 0), (-0.7, 0.9, 0, 60)), (122, (0.7, -2.1, 0, -10), (-0.7, 0.7, 0, 50)),
         (127, (0.75, 0.2, 0, -40), (-0.65, -1.2, 0.3, 0)), (132, (0.5, -2.4, 0, 10), (-0.75, 0.6, 0, 60)),
         (141, (0.5, -2.4, 0, 10), (-0.75, 0.6, 0, 60)), (149, (0.45, -1.0, 0, 0), (-0.6, 1.6, 0, 70)),
         (162, (0.45, -0.95, 0, 0), (-0.6, 1.7, 0, 70)), (166, (0.35, -3.9, 0, 0), (-0.55, 1.0, 0, 80)),
         (178, (0.35, -3.9, 0, 0), (-0.55, 1.0, 0, 80)), (193, (0.35, -2.8, 0.7, 0), (-0.45, 0.7, 0, 80)),
         (198, (0.35, -1.25, 0, -4), (-0.45, 0.8, 0.3, 74)), (204, FRONT, BACK))
    c.key(12, "inout", head=(12, 0, 0))
    c.key(26, head=(12, 0, 0))
    c.key(39, "inout", head=(-4, 0, 0))
    c.key(68, "inout", head=(18, 0, 0))
    c.key(80, head=(20, 0, 0))
    c.key(90, "inout", head=(0, 0, 0))
    marks(c, salute=5, lift=40, trail_on=42, peak=68, still=149, trail_off=171, recover=192)
    c.guard(214, "inout")
    return c


CLIPS = {"q": q, "e": e, "r": r, "c": c_, "x": x}
