"""Forgekin's war hammer abilities, in the stance and standard of night_hammer.py (night 2026-12-31).

    cd art/combat/r6
    /mnt/e/tools/fae-py/bin/python3 -B flow_gate.py check --module races6/night_hammer_skills.py
    /mnt/e/tools/fae-py/bin/python3 -B races6/night_hammer_export.py

One picture each, none in the combo: a pole vault and a ride down on the upright haft (Q); a core tossed up, the hammer
felled sideways on to it and pumped like a lever (E); the haft held up as a lightning rod, a windmill and a ram (R);
two turns of the head above his own and a pile driven down in front (C); the floor torn open upwards, the great weight
held overhead, one slow somersault with it and the longest stop (X).

Hit frames, lengths and marks are those of Data/Kits/forgekin (the old clips of the game fix them in tests/kits.spec).
"""
from math import asin, atan2, degrees, sin, tau

import night_hammer as H
from night_hammer import B, R, Smith, STANCE, BUTT, SR, fist, way, body, reach_row, whirl, smooth
from flow6 import Flow
from rigmath import add, mul, sub, size, unit, clamp

HR, HL = STANCE["right_foot"], STANCE["left_foot"]


def W(yaw, lean, side=0, at=(0, -0.55, 0), fist=(0.6, -0.4, -1.4), head=None, az=None, el=None):
    """A row with everything said from the root: where the middle of him is, where the right fist is, and where the head
    of the hammer is (or az, el of the haft)."""
    torso = body(yaw, lean, side)
    row = dict(yaw=yaw, lean=lean, side=side, x=at[0], y=at[1], z=at[2],
               **reach_row(torso, yaw, sub(torso.back(sub(fist, at)), SR)))
    if head is not None:
        d = unit(sub(head, fist))
        az, el = degrees(atan2(-d[0], -d[2])), degrees(asin(clamp(d[1], -1, 1)))
    row.update(blade=az, tilt=el)
    return row


def turned(rows):
    """Angles of every row by whole turns as near to the row before as they go."""
    last = {}
    for f in sorted(rows):
        for n in ("arm", "blade"):
            if n in rows[f]:
                if n in last:
                    rows[f][n] += 360 * round((last[n] - rows[f][n]) / 360)
                last[n] = rows[f][n]
    return rows


def begin(name, length):
    c = Smith(name, length)
    c.standing = True
    c.guard(0)
    c.key(0, grip=1, grip_at=BUTT)
    return c


def sweep(c, rows, blows=()):
    # Smith.sweep softens low and bent rows, these are written as they are to be seen
    Flow.sweep(c, turned(rows), blows=blows)


def marks(c, **named):
    for m in [m for m in c.marks if m.startswith("trail")]:
        del c.marks[m]
    for name, f in named.items():
        c.mark(name, f)


def heads(c, rows):
    for f, nod, turn in rows:
        c.key(f, "inout", head=(nod, turn, 0))


def feet(c, rows):
    for f, right, left, ride in rows:
        c.key(f, "inout", right_foot=right, left_foot=left, ride=ride, gaze=1 - ride)


def q():
    """Anvil Drop: he plants the head and vaults off it, rides the upright haft down and drives it in like a pile."""
    c = begin("q", 122)
    sweep(c, {
        0: {},
        5: W(-20, -8, 0, (0, -0.35, 0.2), (0.7, 0.7, -1.3), az=-20, el=38),
        12: W(-8, 36, 0, (0, -1.15, -0.2), (0.6, -0.2, -1.7), head=(1.4, -2.7, -4.2)),
        18: W(-6, 44, 0, (0.1, 0.6, -0.9), (0.6, 0.1, -2.0), head=(1.2, -2.7, -3.6)),
        25: W(-6, 30, 0, (0.1, 3.4, -1.0), (0.7, 2.4, -2.0), head=(1.2, -1.2, -2.6)),
        33: W(-16, -8, 0, (0, 5.2, -0.5), (0.8, 5.0, -2.0), head=(1.2, 1.3, -2.2)),
        39: W(-20, -14, 0, (0, 5.4, -0.4), (0.8, 5.4, -1.9), head=(1.2, 1.7, -2.1)),
        44: W(-16, 12, 0, (0, 3.2, -0.5), (0.8, 3.2, -2.0), head=(1.3, -0.5, -2.2)),
        48: W(-12, 26, 0, (0, -0.4, -0.5), (0.8, 1.5, -1.7), head=(1.5, -2.8, -2.5)),
        52: W(-10, 40, 0, (0, -1.2, -0.5), (0.8, 0.7, -1.9), head=(1.8, -2.8, -3.2)),
        60: W(-14, -8, 0, (0, -0.3, -0.1), (0.8, 1.0, -1.5), head=(2.0, 2.6, -4.0)),
        67: W(-10, 36, 0, (0, -1.15, -0.4), (0.8, -0.2, -1.9), head=(2.0, -2.8, -3.9)),
        71: W(-10, 26, 0, (0, -0.9, -0.3), (0.8, 0.1, -1.8), head=(2.0, -2.2, -4.1)),
        78: W(-12, 30, 0, (0, -1.0, -0.3), (0.8, -0.1, -1.8), head=(2.0, -2.8, -4.0)),
        92: W(-60, -4, -4, (0.1, -0.4, 0.2), (1.0, 0.1, -1.4), az=-150, el=24),
        104: W(-52, 0, -4, (0.05, -0.45, 0.15), (1.0, -0.1, -1.4), az=-140, el=12)}, blows=(48,))
    c.key(48, grip_at=BUTT)
    feet(c, ((5, HR, HL, 0),
             (12, (1.0, 0.7, 0, -30), (-0.9, -0.9, 0, 10), 0),
             (18, (0.8, 0.9, 0.2, 0), (-0.8, 0.4, 0.3, 0), 1),
             (25, (0.6, 1.6, 1.2, 0), (-0.6, 2.1, 0.9, 0), 1),
             (33, (0.9, -0.9, 1.5, 0), (-0.9, -0.5, 1.2, 0), 1),
             (39, (1.0, 1.2, 1.2, 0), (-1.0, 0.6, 1.4, 0), 1),
             (45, (1.2, 1.4, 0.7, -20), (-1.1, -0.2, 0.6, 0), 1),
             (48, (1.5, 0.9, 0, -40), (-1.5, -0.8, 0, 30), 0),
             (84, (1.5, 0.9, 0, -40), (-1.5, -0.8, 0, 30), 0),
             (96, (1.2, 0.65, 0.3, -34), (-0.95, -0.85, 0, 8), 0),
             (102, HR, HL, 0)))
    heads(c, ((5, -8, 0), (12, 14, 0), (25, -10, 0), (33, 8, 0), (41, 24, 0), (50, 14, 0), (64, -4, 0), (70, 10, 0),
              (92, 0, 0)))
    c.guard(122, "inout")
    c.heave(68, 82, 0.08, 3)
    marks(c, windup=5, spring=12, apex=33, fall=39, trail_on=39, trail_off=50, bounce=67, recover=80)
    return c


def e():
    """Spark Turret: the head stands on the floor while the left hand tosses the core up; he hoists the hammer upright,
    steps far out to his left and fells it sideways on to the core, then pumps the haft like a lever to wind it up."""
    c = begin("e", 112)
    nest = (-5.5, -2.75, -1.0)
    down = dict(yaw=58, lean=18, side=20, at=(-1.5, -1.15, -0.4), fist=(-2.05, -0.8, -1.15), head=nest)
    pump = dict(yaw=40, lean=-6, side=0, at=(-0.9, -0.35, -0.2), fist=(-1.9, 0.6, -1.2), head=nest)
    sweep(c, {
        0: {},
        7: W(-20, 16, -4, (0.1, -0.85, 0), (1.5, -0.6, -1.1), head=(3.2, -2.8, -3.0)),
        15: W(10, -10, 4, (0, -0.3, 0), (1.5, -0.4, -1.0), head=(3.2, -2.8, -2.8)),
        24: W(-10, 0, -8, (0.3, -0.5, 0.1), (1.1, 0.9, -1.4), az=-70, el=62),
        33: W(-22, -6, -20, (0.55, -0.4, 0.2), (1.0, 1.9, -1.0), az=-96, el=58),
        37: W(0, -2, -10, (0.2, -0.45, 0), (0.3, 2.2, -1.4), az=-90, el=78),
        40: W(30, 8, 8, (-0.6, -0.7, -0.2), (-0.9, 1.7, -1.6), az=90, el=60),
        43: W(**down),
        47: W(**{**down, "side": 26, "at": (-1.6, -1.25, -0.4)}),
        56: W(**pump),
        63: W(**{**down, "lean": 26, "side": 14}),
        70: W(**{**pump, "yaw": 30, "lean": -4, "side": 2, "at": (-1.0, -0.55, -0.2)}),
        77: W(**{**down, "yaw": 66, "lean": 28}),
        82: W(**{**down, "yaw": 62}),
        94: W(-6, 4, 0, (0, -0.6, 0), (0.3, -0.1, -1.6), az=30, el=30)}, blows=(43,))
    c.key(4, grip=1)
    c.key(7, "out", grip=0, left=fist("left", (0.3, -0.7, -0.65), (0.3, 0.6, -0.7)))
    c.key(11, "in", left=fist("left", (-0.35, -0.75, -0.55), (-0.2, 0.3, -0.9), None, 0.4))
    c.key(15, "out", left=fist("left", (-0.35, 0.85, -0.45), (-0.2, 0.8, -0.5), None, 0.7))
    c.key(20, left=fist("left", (-0.4, 0.8, -0.45), (-0.2, 0.8, -0.5), None, 0.6))
    c.key(27, "inout", grip=1)
    c.key(30, grip_at=BUTT)
    c.key(43, grip_at=0.9)
    c.key(100, grip_at=BUTT)
    feet(c, ((4, HR, HL, 0),
             (30, (1.35, 0.6, 0, -30), (-0.9, -0.6, 0, 20), 0),
             (36, (1.35, 0.6, 0, -30), (-1.6, -0.8, 1.1, 50), 0),
             (42, (1.1, 0.5, 0, -10), (-2.9, -0.8, 0, 70), 0),
             (84, (1.1, 0.5, 0, -10), (-2.9, -0.8, 0, 70), 0),
             (94, (1.2, 0.65, 0, -30), (-1.4, -0.85, 0.7, 30), 0),
             (102, HR, HL, 0)))
    heads(c, ((7, 8, 20), (15, -24, 16), (24, -8, 30), (33, -6, 34), (43, 16, 4), (56, 4, 0), (63, 18, 0), (70, -10, 16),
              (78, 14, 0), (96, 0, 0)))
    c.guard(112, "inout")
    marks(c, windup=6, throw=15, step=36, trail_on=36, trail_off=45, crank=70, recover=80)
    return c


def r():
    """Magnet Core: a wide stance and the head held straight up, the pull dragging at it; he swaps the poles with one
    windmill of the haft in front of him and rams the head out low to the front."""
    c = begin("r", 124)
    rod = dict(yaw=-14, lean=-14, side=0, at=(0, -0.75, 0.3), fist=(0.9, 0.7, -1.5), az=-90, el=86)
    ram = dict(yaw=36, lean=30, side=0, at=(0.1, -1.15, -1.1), fist=(1.9, -0.7, -2.3), az=-48, el=2)
    sweep(c, {
        0: {},
        10: W(-44, 18, 0, (0, -1.1, 0.2), (1.0, -1.0, -1.3), az=-110, el=-12),
        21: W(-20, 4, 0, (0, -0.85, 0.1), (0.9, -0.1, -1.6), az=-90, el=36),
        28: W(**rod),
        33: W(**{**rod, "lean": -24, "at": (0, -1.05, 0.7), "fist": (0.9, 0.3, -1.0), "el": 100}),
        38: W(**{**rod, "lean": -10, "at": (0, -0.8, 0.25), "el": 80}),
        43: W(**{**rod, "lean": -26, "at": (0, -1.1, 0.75), "fist": (0.9, 0.35, -1.0), "el": 104}),
        49: W(**{**rod, "lean": -12, "at": (0, -0.9, 0.35), "el": 86}),
        52: W(**{**rod, "lean": -4, "fist": (0.6, 1.0, -2.0)}),
        55: W(0, 2, 0, (0, -0.5, 0), (0.6, 1.2, -2.1), az=-90, el=15),
        58: W(2, 4, 0, (0, -0.55, 0), (0.5, 1.0, -2.2), az=-15, el=-18),
        61: W(8, 4, 0, (0, -0.55, 0.1), (0.4, 1.1, -2.1), az=85, el=2),
        64: W(-16, 4, 0, (0.1, -0.7, 0.3), (0.9, 1.2, -1.7), az=0, el=82),
        67: W(-46, 8, 0, (0.2, -1.0, 0.5), (1.7, -0.5, -0.9), az=-108, el=4),
        69: W(**{**ram, "el": 0, "az": -48}),
        73: W(**{**ram, "az": -48, "lean": 36, "at": (0.1, -1.25, -1.35), "fist": (1.6, -0.85, -2.95), "el": -3}),
        88: W(**{**ram, "el": 0}),
        102: W(-10, 8, 0, (0, -0.6, -0.2), (0.6, -0.2, -1.6), az=-20, el=20)}, blows=(28, 69))
    c.key(54, grip_at=BUTT)
    c.key(57, grip_at=0.5)
    c.key(62, grip_at=0.5)
    c.key(66, grip_at=1.2)
    c.key(100, grip_at=BUTT)
    feet(c, ((3, HR, HL, 0),
             (10, (1.5, 0.5, 0, -40), (-1.5, -0.3, 0, 40), 0),
             (28, (1.6, 0.4, 0, -40), (-1.6, -0.4, 0, 40), 0),
             (54, (1.6, 0.4, 0, -40), (-1.6, -0.4, 0, 40), 0),
             (62, (1.2, 1.3, 0, -55), (-1.2, -0.3, 0, 30), 0),
             (65, (1.2, 1.3, 0, -55), (-1.0, -1.4, 0.8, 0), 0),
             (69, (1.1, 1.2, 0, -60), (-0.8, -3.0, 0, 0), 0),
             (90, (1.1, 1.2, 0, -60), (-0.8, -3.0, 0, 0), 0),
             (100, (1.2, 0.65, 0.4, -34), (-0.9, -1.9, 0, 8), 0),
             (108, HR, HL, 0)))
    heads(c, ((10, 12, 0), (28, -22, -10), (33, -28, 0), (38, -16, 8), (43, -28, -6), (54, -8, 0), (64, 0, 24),
              (69, 12, 0), (88, 8, 0), (102, 0, 0)))
    c.guard(124, "inout")
    c.heave(30, 52, 0.12, 4)
    c.heave(72, 94, 0.1, 3)
    marks(c, windup=10, strain=33, swap=54, trail_on=56, step=65, trail_off=73, recover=88)
    return c


def c_():
    """Iron Plating: the cord ripped out to his left, he curls, swings the head twice round above his own while the plates
    fly in, and drives it straight down before him into a squat."""
    c = begin("c", 106)
    pile = dict(yaw=-6, lean=30, side=0, at=(0, -1.15, -0.1), fist=(0.7, -0.1, -1.8), head=(1.3, -2.8, -3.4))
    top = dict(side=0, at=(0, -0.5, 0), fist=(0.4, 2.0, -0.8))
    whirls = {29: W(10, -8, el=18, az=-30, **top), 33: W(-6, -10, el=14, az=150, **top),
              37: W(10, -8, el=18, az=330, **top), 41: W(-14, -14, el=30, az=510, **top)}
    sweep(c, {
        0: {},
        7: W(14, 22, 0, (0, -0.9, 0), (1.6, -0.5, -1.0), head=(3.0, -2.8, -2.6)),
        15: W(-24, -6, 4, (0, -0.4, 0.1), (1.6, -0.3, -0.9), head=(3.0, -2.8, -2.6)),
        24: W(-70, 30, 0, (0.1, -1.2, 0.1), (0.3, -0.7, -1.4), az=-90, el=4),
        **whirls,
        44: W(0, -18, 0, (0, -0.2, 0.1), (0.5, 1.9, -1.0), az=720 - 8, el=84),
        47: {**W(**pile), "blade": W(**pile)["blade"] + 720},
        51: {**W(**{**pile, "lean": 36, "at": (0, -1.25, -0.1), "fist": (0.7, -0.3, -1.8)}), "blade": W(**pile)["blade"] + 720},
        62: {**W(**{**pile, "lean": -16, "at": (0, -0.3, 0.1), "fist": (0.6, 0.8, -1.5), "head": (1.2, -2.8, -3.0)}),
             "blade": W(**pile)["blade"] + 720},
        74: {**W(**{**pile, "lean": -18, "at": (0, -0.3, 0.1), "fist": (0.6, 0.85, -1.5), "head": (1.2, -2.8, -3.0)}),
             "blade": W(**pile)["blade"] + 720},
        90: W(-30, 6, 0, (0, -0.6, 0), (0.9, -0.4, -1.5), az=720 - 60, el=8)}, blows=(47,))
    c.key(4, grip=1)
    c.key(7, "out", grip=0, left=fist("left", (0.75, -0.55, -0.4), (0.6, 0.1, -0.8), None, 0.1))
    c.key(10, left=fist("left", (0.75, -0.55, -0.4), (0.6, 0.1, -0.8), None, 0.1))
    c.key(15, "in", left=fist("left", (-0.95, 0.3, 0.2), (-0.9, 0.3, 0.1), None, 0.7))
    c.key(19, left=fist("left", (-0.9, 0.35, 0.3), (-0.9, 0.3, 0.1), None, 0.6))
    c.key(25, "inout", grip=1)
    feet(c, ((4, HR, HL, 0),
             (20, (1.1, 0.6, 0, -34), (-1.0, -0.6, 0, 20), 0),
             (40, (1.1, 0.4, 0, -30), (-1.1, -0.4, 0, 20), 0),
             (43, (1.2, 0.3, 0.6, -30), (-1.2, -0.3, 0.6, 30), 0),
             (47, (1.6, 0.1, 0, -45), (-1.6, -0.1, 0, 45), 0),
             (84, (1.6, 0.1, 0, -45), (-1.6, -0.1, 0, 45), 0),
             (94, (1.2, 0.65, 0.3, -34), (-0.95, -0.85, 0.3, 8), 0),
             (100, HR, HL, 0)))
    heads(c, ((7, 14, -20), (15, -10, 26), (24, 20, 0), (33, -20, 0), (44, -16, 0), (49, 20, 0), (62, -12, 8), (74, -10, 8),
              (92, 0, 0)))
    c.guard(106, "inout", turns=0)
    c.heave(60, 76, 0.1, 3)
    marks(c, windup=6, cord=15, fold=24, trail_on=28, trail_off=50, recover=72)
    return c


def seen(c, f):
    """The pose at f as a row of whirl."""
    p = c.sample(f)
    torso = R.motion(p["hips"])
    hand = torso.inv() * p["right"]
    a, aim = sub(hand.p, SR), mul(hand.z, -1)
    d = unit(a)
    pitch = -degrees(atan2(torso.y[2], torso.y[1]))
    yaw = degrees(atan2(torso.z[0], torso.x[0]))
    return dict(pitch=pitch, yaw=yaw, roll=0, cx=torso.p[0], cy=torso.p[1], cz=torso.p[2],
                arm=degrees(atan2(-d[0], -d[2])), lift=degrees(asin(clamp(d[1], -1, 1))), slide=size(a) - B.REACH, inn=0,
                baz=degrees(atan2(-aim[0], -aim[2])), bel=degrees(asin(clamp(aim[1], -1, 1))))


def x():
    """Worldsplitter: the head dragged behind him and torn up out of the floor in front, held straight up while the great
    hammer comes to it, the weight forcing him down, then one slow somersault with it and everything at once."""
    c = begin("x", 226)
    up = dict(yaw=0, lean=-10, side=0, at=(0, -0.45, 0.1), fist=(0.5, 2.2, -1.0), az=0, el=88)
    sweep(c, {
        0: {},
        10: W(-44, 26, 0, (0.1, -1.1, 0), (1.2, -0.9, -0.9), az=-130, el=-22),
        22: W(-66, 32, -4, (0.2, -1.2, 0.3), (1.5, -1.0, -0.1), az=-170, el=-24),
        36: W(-70, 30, -4, (0.2, -1.25, 0.35), (2.05, -1.0, -0.15), az=-167, el=-27),
        38: W(-52, 32, -2, (0.1, -1.2, -0.2), (2.3, -1.0, -0.9), az=-142, el=-27),
        41: W(-26, 34, 0, (0, -1.2, -0.6), (2.0, -1.0, -2.5), az=-108, el=-28),
        46: W(-4, 30, 0, (0, -1.1, -1.0), (1.2, -0.7, -3.1), az=-24, el=-24),
        51: W(14, 2, 0, (0, -0.6, -1.0), (0.3, 0.9, -2.6), az=0, el=30),
        58: W(10, -16, 0, (0, -0.35, -0.8), (0.4, 2.2, -1.6), az=0, el=70),
        66: W(**{**up, "at": (0, -0.35, -0.4), "el": 100}),
        71: W(**{**up, "lean": -16, "at": (0, -0.3, 0.15)}),
        76: W(**up),
        84: W(**{**up, "lean": -18, "at": (0, -0.35, 0.15), "el": 93}),
        93: W(**{**up, "yaw": -8, "lean": 10, "side": -6, "at": (0, -1.05, 0.1), "fist": (0.7, 1.4, -1.2), "el": 72, "az": -40}),
        99: W(**{**up, "yaw": 8, "lean": -4, "side": 5, "at": (0, -0.95, 0.1), "fist": (0.4, 1.7, -1.1), "el": 98, "az": 40}),
        104: W(**{**up, "lean": 14, "at": (0, -1.2, 0), "fist": (0.5, 1.3, -1.3), "el": 66}),
        110: W(**{**up, "lean": 26, "at": (0, -1.25, 0.2), "fist": (0.5, 1.2, -1.5), "el": 62})}, blows=(46,))
    air = {
        110: seen(c, 110),
        115: dict(pitch=-8, yaw=0, cx=0, cy=0.7, cz=0, arm=0, lift=86, slide=0.6, baz=0, bel=96, inn=30),
        122: dict(pitch=-26, yaw=-8, cy=3.2, cz=0.2, lift=104, bel=128, inn=34),
        128: dict(pitch=0, yaw=-10, cy=4.0, cz=0.3, lift=108, bel=140),
        134: dict(pitch=90, yaw=0, cy=4.2, cz=0.1, lift=104, bel=124),
        139: dict(pitch=190, yaw=20, cy=3.7, cz=-0.2, lift=100, bel=116, inn=28),
        144: dict(pitch=300, yaw=56, cy=2.2, cz=-0.6, arm=4, lift=78, bel=80, inn=22),
        148: dict(pitch=392, yaw=88, cy=-2.3, cz=-0.8, arm=6, lift=8, slide=0.7, baz=4, bel=-20, inn=12),
    }
    whirl(c, air, 110, 148)
    crash = dict(yaw=86, lean=30, side=0, at=(-0.9, -1.3, -0.5), fist=(-2.5, -1.0, -1.5), head=(-6.0, -3.0, -2.2))

    def flat(**more):
        return W(**{**crash, **more})

    sweep(c, {
        148: flat(),
        152: flat(lean=46, at=(-0.9, -1.4, -0.9)),
        163: flat(lean=34, at=(-0.9, -1.2, -0.8)),
        171: flat(lean=14, at=(-0.6, -0.8, -0.6), fist=(-2.3, -0.1, -1.4), head=(-5.6, -0.8, -2.2)),
        177: flat(lean=40),
        186: flat(lean=34, at=(-0.9, -1.2, -0.8)),
        200: W(-30, 4, -4, (0, -0.6, 0), (0.9, -0.1, -1.6), az=-60, el=40),
        212: W(-60, -4, -4, (0.1, -0.45, 0.1), (1.0, 0.1, -1.3), az=-150, el=22)})
    c.key(110, grip=1, grip_at=BUTT)
    c.key(148, grip_at=0.9)
    c.key(200, grip_at=BUTT)
    feet(c, ((3, HR, HL, 0),
             (12, (1.2, 1.1, 0, -55), (-0.9, -1.0, 0, 0), 0),
             (36, (1.3, 1.3, 0, -60), (-0.9, -1.1, 0, 0), 0),
             (42, (1.2, 1.0, 0, -40), (-0.9, -2.4, 0.7, 0), 0),
             (46, (1.2, 1.0, 0, -30), (-0.9, -2.8, 0, 0), 0),
             (58, (1.3, 0.3, 0.6, -30), (-1.1, -2.2, 0, 10), 0),
             (66, (1.5, -0.1, 0, -40), (-1.4, -1.0, 0, 30), 0),
             (110, (1.6, -0.1, 0, -40), (-1.5, -0.9, 0, 30), 0),
             (115, (0.8, 0.6, 0.2, 0), (-0.8, -0.1, 0.2, 0), 1),
             (124, (0.6, 1.7, 0.5, 0), (-0.6, 0.6, 1.2, 0), 1),
             (134, (0.7, 1.9, 0.6, 0), (-0.7, 1.2, 1.1, 0), 1),
             (141, (0.6, -0.8, 1.6, 0), (-0.6, -0.4, 1.5, 0), 1),
             (145, (1.0, 0.6, 0.8, 0), (-1.0, -0.8, 0.8, 0), 1),
             (148, (1.4, 0.9, 0, -20), (-1.7, -1.7, 0, 45), 0),
             (190, (1.4, 0.9, 0, -20), (-1.7, -1.7, 0, 45), 0),
             (200, (1.2, 0.65, 0.4, -34), (-1.3, -1.2, 0, 30), 0),
             (214, HR, HL, 0)))
    heads(c, ((10, 16, 30), (36, 16, 40), (46, 8, 0), (58, -20, 0), (76, -34, 0), (84, -36, 0), (93, -6, -14), (99, -18, 12),
              (110, 10, 0), (124, -14, 0), (136, 10, 0), (146, 22, 0), (152, 24, 0), (163, 8, 0), (171, -12, 0),
              (178, 16, 0), (200, 0, 0)))
    c.guard(226, "inout")
    c.heave(75, 93, 0.1, 4)
    c.heave(150, 171, 0.08, 3)
    c.heave(176, 190, 0.08, 3)
    marks(c, windup=18, trail_on=38, step=41, reach=76, chain=93, leap=112, fall=136, hit2=148, bounce=171, recover=186)
    c.marks["trail_off"] = 150
    return c


CLIPS = {"q": q, "e": e, "r": r, "c": c_, "x": x}
