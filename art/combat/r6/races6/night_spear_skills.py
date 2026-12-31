"""The two handed spear: the five abilities, in the stance and standard of night_spear.py (night 2026-12-31).

    cd art/combat/r6
    /mnt/e/tools/fae-py/bin/python3 -B flow_gate.py check --module races6/night_spear_skills.py
    /mnt/e/tools/fae-py/bin/python3 -B races6/night_spear_skills.py           (writes Data/Clips6SpearSkills.luau)

One picture each, none of them in the combo: a pole vault round the planted shaft and a ring at the shins (q), the
spear whirled over his head and shoved out as a bar (e), a cast over the head like a fishing line and a haul over the
shoulder with his back turned (r), a leaping crescent and a dragon that climbs back up (c), a kneel, a wind, a rip into
the sky, a hang and the fall (x). Lengths and hit frames are the ones the kit borrows.
"""
import os
import sys
from math import sin, cos, radians

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import night_spear as S
import rigmath as R
from night_spear import P, L, body, reach_row, free, Spear, STANCE
from rigmath import add, sub

HOME_R, HOME_L = STANCE["right_foot"], STANCE["left_foot"]
BOTH = -1.9


def begin(name, length, feel="medium"):
    c = Spear("spear_" + name, length, feel=feel)
    c.guard(0)
    c.key(0, grip=1, grip_at=BOTH)
    return c


def feet(c, rows):
    """(frame, right, left, ride): ride 1 takes the feet with the body."""
    for f, right, left, *ride in rows:
        c.key(f, right_foot=right, left_foot=left, ride=ride[0] if ride else 0)


def marks(c, **at):
    for name, f in at.items():
        c.mark(name, f)


def heads(c, *rows):
    for f, nod in rows:
        c.key(f, "inout", head=(nod, 0, 0))


def W(yaw, lean, side, at, fist, **rest):
    """A row with the body at `at` and the right fist at a point of the world, both seen from the root."""
    torso = body(yaw, lean, side)
    arm = sub(sub(fist, at), torso.turn(S.SR))
    return dict(yaw=yaw, lean=lean, side=side, x=at[0], y=at[1], z=at[2], **reach_row(torso, yaw, torso.back(arm)), **rest)


# ---------------------------------------------------------------- Q
def q():
    """Planted Spear: the butt is stamped down, he swings once round the shaft with his legs out, rips it off the floor
    and reaps a ring round his shins, ending low with the point out behind."""
    c = begin("q", 88)
    c.lead = (4, 2)
    c.standing = True
    pole = (0.0, -1.5)

    def orbit(deg, y, lean=4, side=0, r=1.35):
        a = radians(deg)
        at = (pole[0] + r * sin(a), y, pole[1] + r * cos(a))
        return W(deg, lean, side, at, (pole[0] + 0.25 * cos(a), y + 0.45, pole[1] - 0.25 * sin(a)),
                 blade=deg + (0 if deg < 180 else 0), tilt=88)

    ring = dict(x=0.0, z=-0.2)
    c.sweep({
        0: {},
        4: P(-30, -4, 0, (0.9, 1.0, -1.2), y=-0.2, x=0, z=-0.1, blade=-30, tilt=70),
        8: orbit(0, -1.15, lean=22),
        11: orbit(30, -0.5, lean=4, side=8),
        14: orbit(95, 0.75, lean=-10, side=20),
        18: orbit(185, 1.25, lean=-14, side=24),
        22: orbit(275, 0.8, lean=-6, side=18),
        25: orbit(340, -0.4, lean=14, side=4),
        28: P(326, 26, -6, (2.2, -0.2, -0.3), y=-1.35, blade=232, tilt=-4, **ring),
        32: P(470, 30, -8, (2.7, -0.5, -0.7), y=-1.6, blade=442, tilt=-14, **ring),
        37: P(600, 26, -8, (2.7, -0.4, -0.6), y=-1.55, blade=565, tilt=-10, **ring),
        43: P(665, 30, -4, (0.9, -0.5, -1.3), y=-1.75, blade=652, tilt=-12, **ring),
        50: P(668, 12, -4, (1.5, 0.3, -1.2), y=-1.05, blade=668, tilt=34, **ring),
        57: P(650, -10, 6, (1.3, 1.5, -0.8), y=-0.25, blade=640, tilt=66, **ring),
        62: P(646, -14, 8, (1.3, 1.6, -0.7), y=-0.2, blade=634, tilt=74, **ring),
        70: P(664, 24, -4, (1.3, 0.0, -1.1), y=-1.55, blade=668, tilt=-8, **ring),
        75: P(664, 18, -2, (1.0, -0.2, -1.2), y=-1.3, blade=672, tilt=-12, **ring)}, blows=(32,))
    wide = ((1.25, 0.85, 0, -45), (-1.1, -1.15, 0, 0))
    feet(c, [(3, HOME_R, HOME_L), (8, (1.0, 0.6, 0, -30), (-0.7, -0.8, 0, 0)),
             (11, (0.6, 0.6, 0.4, 0), (-0.6, -0.6, 0.6, 0), 1),
             (15, (1.6, 1.6, 2.0, 0), (0.0, 1.4, 1.5, 0), 1),
             (19, (1.9, 1.7, 2.3, 0), (0.2, 1.8, 1.8, 0), 1),
             (23, (1.0, 0.8, 1.0, 0), (-0.6, 0.6, 1.0, 0), 1),
             (27, (1.3, 0.7, 0, -40), (-1.2, -0.7, 0, 20)),
             (46, (1.3, 0.7, 0, -40), (-1.2, -0.7, 0, 20)),
             (55, (1.0, 0.6, 0, -40), (-0.3, -0.5, 1.5, 0)), (62, (1.0, 0.6, 0, -40), (-0.3, -0.5, 1.6, 0)),
             (69, (1.3, 0.7, 0, -40), (-1.2, -0.9, 0, 10))])
    free(c, 30, (-1.0, 0.1, 0.0), (-1, 0, 0))
    c.hands(27, False, at=BOTH, over=3)
    free(c, 40, (-0.9, 0.4, 0.1), (-1, 0, 0))
    c.hands(72, True, at=-0.9, over=6)
    heads(c, (8, 14), (16, -8), (32, 12), (48, 4), (66, -6))
    marks(c, windup=6, trail_on=26, trail_off=42, recover=74)
    c.guard(88, "inout", turns=2)
    return c


# ---------------------------------------------------------------- E
def e():
    """Wide Berth: low, the spear whirled flat over his head, gathered to the chest as a bar and shoved out with the
    whole of him, then thrown open and tall."""
    c = begin("e", 90)
    c.standing = True

    def heli(deg, y, lean=8):
        return P(-20, lean, 0, (1.1, 1.75, -0.7), y=y, x=0, z=0.1, blade=deg, tilt=12)

    def bar(lean, z, y, out):
        return P(-6, lean, 0, (1.25, 0.35, -out), y=y, x=0, z=z, blade=448, tilt=2)

    c.sweep({
        0: {},
        8: P(-50, 26, 0, (0.9, -0.2, -1.2), y=-1.45, x=0, z=0.2, blade=40, tilt=8),
        12: heli(-10, -1.3),
        17: heli(125, -1.1),
        21: heli(262, -1.05),
        25: heli(395, -1.2, 0),
        29: bar(34, 0.55, -1.6, 0.85),
        31: bar(34, 0.3, -1.65, 0.9),
        34: bar(30, -1.7, -1.1, 2.0),
        38: bar(40, -2.0, -1.55, 2.05),
        43: bar(18, -1.6, -1.1, 1.6),
        47: bar(32, -2.0, -1.4, 2.05),
        52: P(-4, -14, 0, (1.9, 1.5, -0.5), y=-0.15, x=0, z=-0.9, blade=446, tilt=16),
        58: P(-2, -18, 0, (2.1, 1.65, -0.95), y=-0.05, x=0, z=-0.8, blade=444, tilt=20),
        70: P(-24, 4, 0, (1.8, 0.4, -0.9), y=-0.6, x=0, z=-0.4, blade=390, tilt=18)}, blows=(34,))
    for f, g in ((27, BOTH), (30, -2.6), (48, -2.6), (56, -2.6)):
        c.key(f, "inout", grip=1, grip_at=g)
    c.hands(11, False, at=BOTH, over=4)
    free(c, 13, (-0.9, -0.3, -0.5))
    free(c, 22, (-1.0, 0.1, -0.2), (-1, 0, 0))
    c.hands(30, True, at=-2.6, over=3)
    c.hands(62, False, at=-2.2, over=4)
    free(c, 62, (-1.0, 0.5, 0.0), (-1, 0, 0))
    c.hands(80, True, at=BOTH, over=8)
    split = ((1.25, 1.0, 0, -35), (-0.8, -2.5, 0, 0))
    feet(c, [(3, HOME_R, HOME_L), (9, (1.4, 0.6, 0, -40), (-1.3, -0.7, 0, 10)),
             (28, (1.4, 0.6, 0, -40), (-1.3, -0.7, 0, 10)), (31, (1.35, 0.8, 0, -35), (-0.9, -1.8, 0.5, 0)),
             (33, *split), (47, *split), (53, (1.3, -0.3, 0.3, -30), (-1.3, -2.1, 0, 10)),
             (58, (1.35, -0.6, 0, -30), (-1.3, -2.0, 0, 10)), (72, (1.35, -0.3, 0, -30), (-1.0, -1.6, 0, 5))])
    heads(c, (8, 14), (20, -4), (31, 18), (35, -6), (56, -14), (72, 0))
    marks(c, windup=8, swirl=12, trail_on=14, trail_off=40, recover=68)
    c.guard(90, "inout")
    return c


# ---------------------------------------------------------------- R
def r():
    """Hooked Point: the spear cast over his head like a line, the point landing far out, then he turns his back, takes
    the shaft over the shoulder and hauls with his whole weight."""
    c = begin("r", 96)
    c.lead = (4, 0.5)
    c.hips_first = [(5, 0), (11, 18), (17, 0)]

    def cast(lean, y, tip):
        return L(34, lean, -38, tip, far=2.05, x=-0.1, y=y, z=-1.8, blade=-38, tilt=tip)

    def over(yaw, lean, y, z, tilt, hand=(0.6, 1.0, -1.0)):
        return P(yaw, lean, 0, hand, y=y, z=z, x=0, blade=0, tilt=tilt)

    c.sweep({
        0: {},
        7: P(-52, -12, -4, (2.0, 1.5, 0.3), y=-0.6, x=0.2, z=0.8, blade=-20, tilt=118),
        11: P(-62, -18, -6, (2.1, 1.4, 0.7), y=-0.75, x=0.2, z=1.0, blade=-20, tilt=158),
        14: P(-20, -6, 0, (1.5, 1.9, -0.3), y=-0.35, x=0, z=0.8, blade=-26, tilt=82),
        18: cast(38, -1.5, -13),
        24: cast(42, -1.65, -15),
        30: P(56, 34, 4, (0.7, -0.2, -1.5), y=-1.7, x=-0.1, z=-1.5, blade=-6, tilt=-8),
        35: P(70, 40, 6, (0.5, -0.4, -1.5), y=-1.75, x=-0.1, z=-1.6, blade=0, tilt=-6),
        37: P(96, 36, 4, (0.3, 0.2, -1.55), y=-1.55, z=-1.4, x=-0.1, blade=0, tilt=2),
        40: over(125, 20, -1.2, -0.7, 8, (-0.2, 1.0, -1.2)),
        43: over(176, 38, -1.55, 0.7, 26, (-0.1, 0.9, -1.4)),
        48: over(186, 48, -1.75, 1.05, 14, (-0.1, 0.7, -1.4)),
        55: over(166, 14, -1.15, 0.6, 44, (0.1, 1.0, -1.3)),
        62: over(192, 46, -1.8, 1.0, 12, (0.1, 0.65, -1.65)),
        72: over(140, 10, -0.8, 0.5, 40, (0.5, 0.6, -1.3)),
        82: P(20, 0, 4, (1.2, 0.3, -1.2), y=-0.6, z=0.1, x=0, blade=10, tilt=30)}, blows=(18, 43))
    c.key(4, grip=1, grip_at=BOTH)
    c.hands(12, False, at=BOTH, over=4)
    free(c, 82, (-0.4, -0.3, -0.9))
    free(c, 12, (-0.2, 0.1, -1.0))
    free(c, 18, (-0.6, -0.1, 0.8), (0, 0, 1))
    free(c, 26, (-0.6, 0.1, 0.8), (0, 0, 1))
    c.hands(38, True, at=-1.6, over=6)
    c.hands(74, False, at=-1.6, over=4)
    c.hands(92, True, at=BOTH, over=4)
    lunge = ((1.1, 1.3, 0, -60), (-0.7, -2.9, 0, 0))
    haul = ((0.9, -1.9, 0, 150), (-0.9, 1.9, 0, 165))
    feet(c, [(3, HOME_R, HOME_L), (10, (1.0, 1.0, 0, -60), (-0.6, -0.5, 0.5, -10)), (14, (1.0, 1.1, 0, -60), (-0.7, -1.8, 1.0, 0)),
             (18, *lunge), (34, *lunge), (38, (0.3, -0.6, 0.6, 80), (-0.7, -1.6, 0, 40)), (43, *haul), (62, *haul),
             (76, (1.0, 0.8, 0.3, -10), (-0.8, -0.4, 0, 60)), (84, HOME_R, HOME_L)])
    heads(c, (10, -8), (20, 14), (35, 4), (43, 20), (60, 10), (80, 0))
    marks(c, windup=10, trail_on=12, trail_off=48, recover=74)
    c.guard(96, "inout")
    return c


# ---------------------------------------------------------------- C
def cleave():
    """Dragon Sweep: a long coil, a leap with the spear over his head and a crescent down to a split on the floor; out of
    the hold he drags the point back and climbs with it, turning, to the sky."""
    c = begin("c", 116, feel="heavy")

    def down(lean, y):
        back = 44 - lean
        return L(4, lean, -40, -14 + 0.6 * back, far=1.8, y=y, z=-1.9, x=0, blade=-220, tilt=194 - 0.6 * back)

    def sky(lean, y):
        back = -16 - lean
        return P(20, lean, -6, (1.0, 1.7, -1.2), y=y, z=-2.0, x=0, blade=-214, tilt=116 + back)

    c.sweep({
        0: {},
        12: P(-64, 26, -6, (2.7, -0.4, 0.2), y=-1.5, z=0.6, x=0.2, blade=-165, tilt=-12),
        20: P(-50, 8, 0, (1.9, 0.8, 0.5), y=-1.0, z=0.9, x=0.1, blade=-200, tilt=12),
        26: P(-30, -20, 0, (1.5, 1.9, -0.3), y=0.9, z=1.0, x=0, blade=-208, tilt=80),
        32: P(-18, -8, 0, (0.8, 2.0, -0.7), y=1.2, z=1.7, x=0, blade=-208, tilt=104),
        35: down(44, -1.7),
        39: down(52, -1.85),
        46: down(38, -1.65),
        52: P(50, 34, 4, (0.4, -0.5, -1.4), y=-1.75, z=-1.7, x=0, blade=-100, tilt=190),
        58: P(128, 28, 6, (1.3, -0.6, -0.6), y=-1.6, z=-1.6, x=0, blade=-4, tilt=194),
        62: P(72, 16, 0, (2.3, -0.4, -0.6), y=-0.9, z=-1.8, x=0, blade=-118, tilt=192),
        66: sky(-16, 0.3),
        72: sky(-24, 0.8),
        78: P(40, -6, -6, (0.6, 1.8, -0.8), y=-0.1, z=-1.9, x=0, blade=-250, tilt=100),
        86: P(-10, 18, 0, (1.6, 0.9, -1.1), y=-1.35, z=-1.8, x=0, blade=-236, tilt=150),
        92: P(-40, 24, -4, (1.7, -0.2, -0.9), y=-1.55, z=-1.6, x=0, blade=-216, tilt=184),
        100: P(-56, 4, 0, (1.6, -0.5, -0.5), y=-0.7, z=-1.0, x=0, blade=-208, tilt=193)}, blows=(35, 66))
    c.hips_first = [(52, 0), (57, -24), (63, -10), (68, 0)]
    c.hands(50, False, at=BOTH, over=5)
    free(c, 60, (-0.6, -0.4, -0.6))
    free(c, 68, (-0.9, -0.3, 0.6), (-1, 0, 0))
    free(c, 86, (-0.9, -0.1, 0.4), (-1, 0, 0))
    c.hands(100, True, at=BOTH, over=9)
    c.hands(6, False, at=BOTH, over=3)
    free(c, 10, (-0.3, -0.2, -0.95))
    free(c, 20, (-0.5, 0.3, -0.8))
    c.hands(29, True, at=-1.3, over=5)
    c.lead = (1.5, 0.5)
    for f, g in ((46, -1.0), (56, BOTH)):
        c.key(f, "inout", grip=1, grip_at=g)
    split = ((1.25, 1.2, 0, -50), (-0.85, -3.2, 0, 0))
    feet(c, [(3, HOME_R, HOME_L), (10, (1.3, 0.9, 0, -55), (-0.9, -1.0, 0, -5)), (21, (1.3, 0.9, 0, -55), (-0.9, -1.0, 0, -5)),
             (27, (0.8, 0.9, 1.4, 0), (-0.8, -0.2, 2.0, 0), 1), (31, (0.9, 0.8, 1.6, 0), (-0.8, -0.9, 1.8, 0), 1),
             (35, *split), (50, *split), (58, (1.2, -0.2, 0, -30), (-0.9, -3.0, 0, 40)),
             (62, (1.1, -0.8, 0.3, -20), (-0.9, -2.8, 0, 10)), (68, (0.7, -1.0, 1.7, 0), (-0.6, -2.4, 0.4, 0)),
             (74, (0.7, -1.0, 2.0, 0), (-0.6, -2.4, 0.8, 0)), (79, (1.2, -1.0, 0, -30), (-0.8, -2.9, 0, 0)),
             (94, (1.2, -1.0, 0, -30), (-0.8, -2.9, 0, 0)), (106, HOME_R, HOME_L)])
    heads(c, (12, 14), (28, -20), (37, 22), (52, 8), (68, -22), (84, -10), (100, 0))
    marks(c, windup=12, trail_on=24, trail_off=72, recover=96)
    c.guard(116, "inout")
    return c


# ---------------------------------------------------------------- X
def x():
    """Heaven Splitter: down on one knee behind the upright spear, up through two wheels over his head, a rip from the
    floor to the sky that takes him off it, two turns up there, a dead stop with the point down, and the fall."""
    c = begin("x", 210, feel="heavy")
    c.standing = True

    def kneel(y, lean, blade=-20):
        return P(-24, lean, 0, (0.55, 0.2, -1.35), y=y, x=0, z=0.0, blade=blade, tilt=86)

    def heli(deg, y, lean):
        return P(-20, lean, 0, (1.1, 1.8, -0.6), y=y, x=0, z=0.1, blade=deg, tilt=14)

    def high(yaw, lean, y):
        return P(yaw, lean, -6, (0.9, 1.95, -0.9), y=y, x=0, z=-0.9, blade=696, tilt=82)

    def pin(lean, y, tilt):
        return P(-12, lean, 0, (0.45, 0.8, -1.55), y=y, x=0, z=-0.5, blade=-6, tilt=tilt)

    c.sweep({
        0: {},
        12: kneel(-1.7, 20),
        22: kneel(-1.85, 27),
        32: kneel(-1.8, 24),
        40: heli(20, -1.2, 0),
        46: heli(165, -0.8, -8),
        51: heli(330, -0.7, -10),
        56: heli(520, -0.8, -8),
        60: heli(660, -1.0, 4),
        66: P(-85, -20, -6, (1.6, -0.2, 0.5), y=-1.4, x=0.2, z=0.6, blade=560, tilt=-14),
        75: P(-96, 30, -8, (1.7, -0.6, 0.0), y=-1.8, x=0.2, z=0.5, blade=548, tilt=-18),
        80: P(-60, 30, 0, (1.2, -0.6, -1.0), y=-1.5, x=0, z=-0.6, blade=650, tilt=-24),
        85: high(-16, -12, 0.9),
        93: high(10, -24, 2.7),
        105: P(130, -6, 8, (2.4, 1.1, -0.5), y=3.1, x=0, z=-0.8, blade=830, tilt=20),
        118: P(360, 8, -8, (2.5, 0.6, -0.5), y=3.3, x=0, z=-0.8, blade=1080, tilt=4),
        130: P(560, -2, 8, (2.3, 1.2, -0.5), y=3.2, x=0, z=-0.8, blade=1270, tilt=24),
        139: P(704, -18, 0, (0.6, 1.9, -0.8), y=3.4, x=0, z=-0.6, blade=1438, tilt=20),
        144: P(708, -20, 0, (0.6, 1.95, -0.8), y=3.5, x=0, z=-0.6, blade=1440, tilt=-30),
        149: P(708, 14, 0, (0.7, 1.5, -1.3), y=2.8, x=0, z=-0.8, blade=1436, tilt=-52),
        156: P(708, 22, 0, (0.7, 1.7, -1.3), y=-1.45, x=0, z=-0.9, blade=1410, tilt=-38),
        162: P(708, 30, 0, (0.7, 1.55, -1.3), y=-1.7, x=0, z=-0.9, blade=1410, tilt=-36),
        172: P(708, 18, 0, (0.7, 1.7, -1.3), y=-1.4, x=0, z=-0.9, blade=1410, tilt=-40),
        190: P(704, 24, 0, (0.7, 1.65, -1.3), y=-1.5, x=0, z=-0.9, blade=1410, tilt=-38)}, blows=(85, 156))
    for f, g in ((36, -1.2), (80, BOTH), (85, -1.4), (98, -1.4), (138, -1.4), (156, -0.95), (164, -1.0), (192, -1.0)):
        c.key(f, "inout", grip_at=g)
    c.hands(39, False, at=-1.2, over=4)
    free(c, 41, (-0.9, -0.2, -0.5))
    free(c, 52, (-1.0, 0.1, -0.2), (-1, 0, 0))
    c.hands(70, False, at=BOTH)
    c.hands(84, True, at=-1.4, over=4)
    c.hands(99, False, at=-1.4, over=4)
    free(c, 101, (-1.0, 0.3, 0.0), (-1, 0, 0))
    free(c, 128, (-1.0, 0.5, 0.0), (-1, 0, 0))
    c.hands(140, True, at=-1.4, over=6)
    knee = ((1.0, 1.7, 0, -20), (-0.9, -1.5, 0, 0))
    wide = ((1.3, 1.1, 0, -50), (-1.0, -1.6, 0, 0))
    land = ((1.0, 1.6, 0, -20), (-0.9, -1.9, 0, 0))
    feet(c, [(3, HOME_R, HOME_L), (11, *knee), (33, *knee), (41, *wide), (80, *wide),
             (87, (0.6, 0.6, 1.0, 0), (-0.6, -0.5, 0.6, 0), 1),
             (94, (0.7, 1.4, 1.2, 0), (-0.6, -0.2, 2.0, 0), 1),
             (118, (0.9, 0.8, 1.9, 0), (-0.8, 0.8, 0.7, 0), 1),
             (139, (0.6, 1.0, 1.6, 0), (-0.6, -0.4, 2.0, 0), 1),
             (146, (0.6, 1.5, 1.4, 0), (-0.6, 0.9, 1.6, 0), 1),
             (152, (1.0, 1.4, 1.2, -20), (-0.9, -1.4, 1.2, 0), 1),
             (156, *land), (190, *land), (200, HOME_R, HOME_L)])
    heads(c, (12, 24), (30, 18), (40, -6), (75, 14), (88, -28), (118, 0), (144, 22), (158, 26), (186, 16), (198, -4))
    c.heave(3, 34, 0.1, 3.5)
    marks(c, windup=22, trail_on=40, rise=78, wheel=99, fall=146, trail_off=162, recover=192)
    c.guard(210, "inout", turns=2)
    return c


CLIPS = {"q": q, "e": e, "r": r, "c": cleave, "x": x}


def export():
    path = os.path.join(HERE, "..", "..", "..", "..", "src", "shared", "Data", "Clips6SpearSkills.luau")
    out = ["--!strict",
           "-- generated by art/combat/r6/races6/night_spear_skills.py, never edited by hand: the spear's abilities for the",
           "-- six block body (client/Body6.luau). a track is flat { frame, x, y, z (studs x 1000), qx, qy, qz, qw (x 10000), ... }",
           "return {"]
    out += [S.block("spear_" + n, make()) for n, make in CLIPS.items()] + ["} :: { [string]: any }", ""]
    with open(path, "w", newline="\n") as f:
        f.write("\n".join(out))
    chars = os.path.getsize(path)
    assert chars < 200000, chars
    print(path, chars, "characters")


if __name__ == "__main__":
    export()
