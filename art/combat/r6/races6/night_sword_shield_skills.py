"""Sword and shield of the Terran: the five abilities, in the stance and standard of night_sword_shield.py (night
2026-12-31).

    cd art/combat/r6
    /mnt/e/tools/fae-py/bin/python3 -B flow_gate.py check --module races6/night_sword_shield_skills.py
    /mnt/e/tools/fae-py/bin/python3 -B races6/night_sword_shield_export.py

One picture each, none of them in the combo: a flat ram behind the shield that ends flinging it to the sky (Q), a knock on
the shield, the sword whirled over his head and raised from behind the planted shield (E), the wrestler's stomp with both
arms spread (R), the rim ploughed through the ground and torn up (C), sword and shield dug under a hill that he heaves out,
spins up, staggers under and leaps to drive down (X).

Frames, hits and marks are those of the kit: tests/kits.spec holds it to the old clips of Data/Clips/terran.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import night_sword_shield as G

HOME = G.STANCE
P, L, S, READY, SHIELD0 = G.P, G.L, G.S, G.READY, G.HOME_SHIELD
RF, LF = HOME["right_foot"], HOME["left_foot"]


def home(turns=0, blade_turns=0):
    r = G.rest(turns)
    r["blade"] += 360 * blade_turns
    return r


def begin(name, length, feel="heavy"):
    c = G.Bearer(name, length, feel=feel)
    c.guard(0)
    return c


def feet(c, rows):
    """(frame, right, left, ride): ride 1, the legs hang from the chest (in the air, or going round)."""
    for f, right, left, *ride in rows:
        c.key(f, ride=ride[0] if ride else 0, right_foot=right, left_foot=left)


def done(c, marks, turns=0):
    c.guard(c.length, "inout", turns=turns)
    for name, f in marks.items():
        c.mark(name, f)
    return c


def q():
    """Shield Bash: snaps small behind the rim, goes flat as a thrown log with the shield first and the sword straight out
    behind, then heaves the shield to the sky and lets the blade come through late."""
    c = begin("q", 70)
    c.draw({
        0: ({}, None),
        6: (P(-14, 12, (2.2, -0.5, 0.0), -100, -6, x=0.1, y=-1.0, z=0.3), S(16, -6, 16, 0, 0.0)),
        11: (P(-4, 20, (2.3, -0.3, 0.7), -140, -4, side=-4, x=0.2, y=-1.35, z=0.55), S(2, -8, 4, 0, -0.15)),
        15: (P(-32, 30, (2.8, -0.5, 0.8), -150, -8, x=0.1, y=-1.05, z=-0.6), S(74, 6, 32, 0, 0.6)),
        20: (P(-22, 34, (2.9, -0.55, 0.9), -152, -3, side=-3, x=0, y=-1.05, z=-1.1), S(72, 16, 26, 0, 0.8)),
        25: (P(-24, 30, (2.9, -0.55, 0.9), -156, -5, y=-1.1, z=-1.15), S(70, 12, 28, 0, 0.75)),
        29: (P(-28, 6, (2.8, -0.6, 0.6), -144, -10, side=4, y=-0.7, z=-1.0), S(62, 34, 32, 14, 0.6)),
        34: (P(2, -16, (2.8, 0.2, -0.3), -96, 2, side=8, y=-0.35, z=-0.9), S(36, 80, 20, 54, 0.8)),
        40: (P(30, 2, (1.4, 0.7, -1.5), 14, 26, side=4, y=-0.85, z=-0.9), S(62, 34, 50, 16, 0.6)),
        46: (P(30, 16, (2.4, 0.5, -1.0), -52, 22, y=-1.15, z=-0.9), S(80, -4, 66, 0, 0.5, 8)),
        56: (P(12, 14, (2.4, -0.2, -1.1), -62, -4, y=-1.0, z=-0.7), S(92, -12, 76, 0, 0.45)),
        66: (home(), SHIELD0)}, blows=(20,))
    feet(c, [(2, RF, LF),
             (7, (0.95, 1.0, 0, -40), (-0.8, -0.6, 0, 5)),
             (11, (0.95, 1.1, 0, -40), (-0.8, -0.6, 0, 5)),
             (15, (0.9, 2.3, 0.9, -30), (-0.7, -1.6, 1.0, 0)),
             (18, (0.9, 2.4, 0.7, -40), (-0.6, -2.3, 0.7, 0)),
             (20, (0.9, 1.6, 0, -55), (-0.6, -2.7, 0, 0)),
             (27, (0.9, 1.6, 0, -55), (-0.6, -2.7, 0, 0)),
             (33, (1.1, 0.8, 0, -40), (-0.7, -2.4, 0, 0)),
             (50, (1.1, 0.8, 0, -40), (-0.7, -2.4, 0, 0)),
             (60, (1.05, 0.85, 0.3, -42), (-0.85, -0.95, 0, 4))])
    c.key(7, head=(-6, 0, 0))
    c.key(20, "out", head=(-18, 0, 0))
    c.key(34, "out", head=(14, 0, 0))
    c.key(50, head=(0, 0, 0))
    c.hips_first = [(3, 0), (8, -62), (12, -31), (18, 0)]
    # the kit's dash carries him, no root travel may be drawn under it
    c.standing = True
    c.heave(44, 62, 0.14, 2.5)
    return done(c, dict(windup=7, push=12, trail_on=14, step=20, hit1=20, trail_off=24, heave=28, recover=42))


def e():
    """Mountain's Oath: rings the shield, whirls the sword once flat over his head while the shield goes up, then drops to
    a knee behind the planted shield and holds the sword to the sky."""
    c = begin("e", 112)

    def up(blade, lean, side, x=0.0, y=-0.2, hand=(1.5, 2.3, -0.3), tilt=8):
        return P(-6, lean, hand, blade, tilt, side=side, x=x, y=y, z=0.0)

    c.draw({
        0: ({}, None),
        7: (P(-48, -2, (2.9, 0.5, 0.2), -112, 24, x=0.15, y=-0.7, z=0.2), S(48, 0, 46, 0, 0.3)),
        13: (L(6, 12, 62, 4, bend=30, far=1.6, x=-0.05, y=-0.9, z=-0.4), S(-6, 4, -8, 0, 0.35)),
        18: (up(-40, -4, 6, y=-0.55, hand=(2.2, 1.4, -0.6), tilt=30), S(12, 36, 10, 16, 0.6)),
        22: (up(60, -8, 9, x=-0.1), S(24, 70, 10, 40, 0.8)),
        26: (up(170, -12, 2), S(30, 78, 10, 48, 0.8)),
        30: (up(270, -8, -8, x=0.1), S(30, 80, 10, 50, 0.8)),
        34: (up(330, -16, -2, y=0.15, hand=(2.0, 2.4, 0.2), tilt=55), S(20, 70, 6, 30, 0.8)),
        36: (P(-10, -10, (2.0, 2.5, -0.4), 340, 90, x=0.1, y=0.05, z=-0.2), S(34, 40, 16, 20, 0.6)),
        40: (P(-20, 24, (2.6, -0.4, -0.7), 332, 86, x=0.2, y=-1.2, z=-0.5), S(70, -34, 46, -6, 0.6)),
        46: (P(-16, 14, (2.7, 0.1, -0.6), 328, 76, x=0.2, y=-0.95, z=-0.45), S(70, -26, 48, -4, 0.6)),
        55: (P(-32, 28, (2.7, -0.4, -0.5), 296, 40, side=-6, x=0.2, y=-1.3, z=-0.45), S(66, -44, 44, -8, 0.6)),
        66: (P(-6, -8, (2.2, 2.4, -0.2), 312, 82, side=5, x=0.1, y=-0.35, z=-0.3), S(50, 40, 30, 24, 0.6)),
        76: (P(-22, -6, (2.9, 1.7, -0.4), 274, 52, side=2, y=-0.5, z=-0.3), S(70, 26, 44, 10, 0.5)),
        88: (P(-40, 14, (2.9, 0.2, -0.6), 256, 8, side=-3, y=-0.95, z=-0.2), S(72, -18, 52, 0, 0.4)),
        96: (P(-34, 8, (2.4, -0.5, -0.8), 296, -8, y=-0.65, z=0.0), S(80, -14, 60, 0, 0.3)),
        104: (home(0, 1), SHIELD0)}, blows=(40,))
    feet(c, [(2, RF, LF),
             (13, (1.05, 0.85, 0, -42), (-0.85, -1.1, 0, 4)),
             (24, (0.9, 0.55, 0, -25), (-0.8, -0.6, 0, 0)),
             (32, (0.95, 0.3, 0.9, -25), (-0.8, -0.6, 0, 0)),
             (36, (1.15, 0.6, 1.6, -28), (-0.8, -0.8, 0, 0)),
             (40, (1.25, 1.35, 0, -30), (-0.85, -1.7, 0, 0)),
             (80, (1.25, 1.35, 0, -30), (-0.85, -1.7, 0, 0)),
             (94, (1.1, 0.9, 0.3, -40), (-0.85, -1.0, 0, 4))])
    c.key(13, "out", head=(10, 0, 0))
    c.key(28, head=(18, 0, 0))
    c.key(42, "linear", head=(-22, 0, 0))
    c.key(66, head=(-14, 0, 0))
    c.key(80, head=(12, 0, 0))
    c.heave(78, 94, 0.08, 2)
    c.standing = True
    return done(c, dict(clang=13, windup=24, trail_on=34, step=39, hit1=40, trail_off=45, recover=66))


def r():
    """Earthquake: the wrestler. Both arms spread, the right leg swung high and held there, trembling, and then foot,
    rim and point all come down together."""
    c = begin("r", 112)

    def high(side, lean, x, y, arm, tilt, yaw=-4):
        return P(yaw, lean, (3.3, arm, -0.1), -92, tilt, side=side, x=x, y=y, z=0.0)

    c.draw({
        0: ({}, None),
        9: (P(-6, 30, (2.2, -0.9, -1.0), -60, -16, side=-8, x=0.3, y=-1.4, z=0.0), S(40, -34, 30, 0, 0.5)),
        18: (high(24, 0, -0.65, -0.45, 1.0, 30), S(88, 12, 40, 0, 0.8)),
        23: (high(32, -6, -0.9, -0.2, 1.6, 55), S(90, 34, 40, 14, 0.8)),
        27: (high(28, -4, -0.85, -0.35, 1.4, 48), S(90, 27, 40, 10, 0.8)),
        32: (high(38, -12, -1.0, -0.05, 2.0, 74), S(92, 48, 40, 20, 0.8)),
        35: (high(20, 4, -0.4, 0.05, 1.7, 40), S(80, 40, 40, 10, 0.8)),
        38: (P(0, 32, (2.9, -0.5, -0.8), -52, -52, side=-6, x=0.2, y=-1.5, z=-0.3), S(58, -46, 44, -12, 0.75)),
        46: (P(0, 24, (2.9, -0.4, -0.8), -54, -44, side=-5, x=0.2, y=-1.3, z=-0.3), S(58, -40, 44, -8, 0.6)),
        52: (P(-16, -2, (2.9, 1.1, -0.6), -82, 26, side=6, x=-0.1, y=-0.6, z=-0.2), S(72, 6, 56, 10, 0.6)),
        60: (P(6, 36, (2.9, -0.6, -0.8), -44, -52, side=-8, x=0.3, y=-1.62, z=-0.35), S(56, -48, 42, -14, 0.75)),
        70: (P(-6, 14, (2.9, 0.1, -0.8), -62, -18, side=2, y=-0.9, z=-0.3), S(62, -20, 50, 0, 0.6)),
        78: (P(-18, -2, (2.9, 1.3, -0.5), -88, 40, side=6, x=-0.1, y=-0.45, z=-0.2), S(80, 18, 56, 10, 0.6)),
        88: (P(-36, 4, (3.1, 1.0, 0.1), -122, 14, side=-2, y=-0.55, z=-0.1), S(92, 6, 60, 0, 0.5)),
        96: (P(-32, 14, (2.6, -0.4, -0.7), -70, -14, side=-3, y=-0.85, z=0.0), S(80, -20, 58, 0, 0.4)),
        104: (home(), SHIELD0)}, blows=(38,))
    feet(c, [(2, RF, LF),
             (9, (1.2, 0.0, 0, -20), (-1.0, -0.2, 0, 14)),
             (13, (1.2, 0.0, 0, -20), (-1.0, -0.2, 0, 14)),
             (20, (1.6, -0.7, 1.4, -20), (-1.0, -0.2, 0, 14)),
             (32, (1.8, -0.8, 2.2, -20), (-1.0, -0.2, 0, 14)),
             (36, (1.9, -1.1, 1.0, -28), (-1.0, -0.2, 0, 14)),
             (38, (1.8, -1.1, 0, -28), (-1.2, 0.1, 0.15, 28)),
             (41, (1.8, -1.1, 0, -28), (-1.5, 0.3, 0, 28)),
             (78, (1.8, -1.1, 0, -28), (-1.5, 0.3, 0, 28)),
             (92, (1.3, 0.2, 0.4, -36), (-1.1, -0.4, 0, 10))])
    c.key(20, head=(2, 0, 0))
    c.key(32, head=(10, 0, 0))
    c.key(39, "out", head=(-16, 0, 0))
    c.key(64, head=(6, 0, 0))
    c.heave(62, 70, 0.08, 2)
    c.key(55, head=(12, 0, 0))
    c.key(61, "out", head=(-14, 0, 0))
    c.standing = True
    return done(c, dict(windup=20, trail_on=32, step=38, hit1=38, trail_off=42, recover=64))


def cc():
    """Raise the Ramparts: the rim is stabbed down behind his left, ploughed forward in a low charge, and torn out up to
    the sky with the sword flung low behind him."""
    c = begin("c", 116)
    c.draw({
        0: ({}, None),
        8: (P(20, 8, (2.9, 0.5, -0.5), -56, 22, x=-0.1, y=-0.8, z=0.1), S(80, 14, 60, 0, 0.5)),
        14: (P(40, 24, (3.1, -0.1, 0.2), -90, -2, side=5, x=-0.15, y=-1.1, z=0.2), S(58, -46, 62, 0, 0.6)),
        23: (P(46, 28, (3.1, 0.0, 0.3), -106, 4, side=6, x=-0.15, y=-1.2, z=0.3), S(62, -48, 66, 0, 0.6)),
        28: (P(24, 32, (2.9, -0.3, 0.6), -140, -4, side=4, x=-0.1, y=-1.2, z=-0.7), S(40, -52, 36, 0, 0.6)),
        32: (P(2, 28, (2.8, -0.4, 0.7), -160, -8, x=0, y=-1.2, z=-0.9), S(20, -52, 10, 0, 0.6)),
        36: (P(-48, -12, (2.7, -0.9, 0.7), -156, -30, side=-6, y=-0.3, z=-0.8), S(48, 80, 44, 30, 0.6)),
        43: (P(-62, -16, (2.8, -0.7, 0.9), -170, -24, side=-8, y=-0.15, z=-0.7), S(70, 84, 56, 44, 0.6)),
        52: (P(-34, 16, (2.7, -0.6, 0.4), -118, -20, side=-2, y=-0.75, z=-0.75), S(56, 46, 50, 10, 0.5)),
        62: (P(-22, 24, (2.8, -0.6, 0.0), -96, -24, side=2, y=-1.05, z=-0.7), S(62, 16, 56, 0, 0.5)),
        72: (P(-56, -8, (2.9, 0.8, 0.3), -132, 30, side=-7, y=-0.3, z=-0.75), S(56, 72, 48, 32, 0.6)),
        84: (P(-46, 4, (3.0, 0.9, -0.1), -92, 34, side=-3, y=-0.55, z=-0.5), S(72, 28, 54, 6, 0.5)),
        96: (P(-36, 12, (2.6, -0.2, -0.6), -68, 0, side=2, y=-0.9, z=-0.2), S(80, -8, 60, 0, 0.4)),
        104: (home(), SHIELD0)}, blows=(36,))
    c.key(10, head=(2, 0, 0))
    c.key(20, head=(-6, 0, 0))
    c.key(38, "out", head=(18, 0, 0))
    c.key(52, head=(-6, 0, 0))
    c.key(62, "out", head=(16, 0, 0))
    c.key(74, head=(4, 0, 0))
    c.hips_first = [(18, 0), (23, -54), (29, -27), (35, 0)]
    c.step("right_foot", 3, 11, (1.15, -0.6, 0, -10), 0.4)
    c.step("left_foot", 6, 14, (-0.95, 0.9, 0, 30), 0.3)
    c.step("left_foot", 23, 28, (-0.8, -1.9, 0, 0), 0.5)
    c.step("right_foot", 27, 33, (0.9, -1.2, 0, -15), 0.5)
    c.step("left_foot", 31, 36, (-0.9, -1.8, 0, 0), 0.3)
    c.step("right_foot", 32, 37, (1.15, 1.0, 0, -40), 0.2)
    c.travel(24, 37, 6.0)
    c.heave(86, 100, 0.08, 2)
    return done(c, dict(dig=14, windup=15, step=25, trail_on=26, hit1=36, trail_off=42, recover=60))


def x():
    """Fall of the Mountain: stamps, drives sword and shield under the hill, four yanks, goes once round as he rips it up,
    stands under it with both arms to the sky, staggers two steps, leaps turning and drives it down with the shield."""
    c = begin("x", 226)

    def dig(yaw, lean, side, y, tilt, rise, z=-0.5):
        return (P(yaw, lean, (2.9, -0.6, -0.6), yaw - 72, tilt, side=side, x=0, y=y, z=z),
                S(30, rise, 24, -16, 0.6))

    def turn(yaw, lean, y, hand, rel, tilt, sh, side=0, z=0.0):
        """A row in a turn: the blade is given from where the chest looks."""
        return (P(yaw, lean, hand, yaw + rel, tilt, side=side, x=0, y=y, z=z), sh)

    def bear(yaw, lean, y, side=0, x=0.0, lift=0.0, tilt=66, rel=-34):
        """Under the hill: the flat of the shield holds it up, the sword beside it."""
        return (P(yaw, lean, (2.4, 2.2 + lift, -0.5), yaw + rel, tilt, side=side, x=x, y=y, z=0.0),
                S(34, 74 + 10 * lift, 10, 72, 0.6))

    rows = {
        0: ({}, None),
        11: (P(-20, -10, (2.4, 1.9, 0.0), -40, 70, side=10, x=-0.3, y=-0.3, z=0.1), S(60, 62, 30, 30, 0.8)),
        20: (P(-6, 14, (2.4, 2.1, -0.3), -10, 100, side=-4, x=0.1, y=-1.1, z=-0.1), S(30, 72, 10, 50, 0.8)),
        28: dig(0, 30, 0, -1.15, -16, -34),
        33: dig(14, 2, 10, -0.55, 10, -8, 0.1),
        38: dig(2, 32, 3, -1.2, -18, -32),
        42: dig(-18, -4, -12, -0.45, 16, 0, 0.15),
        47: dig(-3, 33, -3, -1.2, -18, -30),
        52: dig(18, -8, 13, -0.35, 26, 8, 0.25),
        57: dig(4, 34, 4, -1.2, -16, -30),
        62: dig(36, 26, 6, -1.15, -14, -26),
        65: turn(0, 36, -1.55, (2.9, -0.5, -0.4), -70, -28, S(20, -30, 20, -10, 0.7)),
        69: turn(-130, 14, -0.8, (3.2, 0.3, -0.2), -90, 0, S(60, 8, 40, 0, 0.8), -10),
        73: turn(-270, -2, -0.3, (3.0, 1.4, -0.3), -80, 34, S(56, 46, 30, 30, 0.8), -6),
        76: bear(-360, -14, -0.25),
        84: bear(-348, 6, -1.0, 2, 0, -0.4, 34, -60),
        92: bear(-374, -14, -0.4, 14, -0.35, 0.15, 82, -20),
        100: bear(-340, 14, -1.2, -4, -0.2, -0.45, 24, -68),
        110: bear(-386, -8, -0.5, -15, 0.4, 0.15, 76, -26),
        119: bear(-350, 12, -1.2, 4, 0.2, -0.35, 28, -62),
        128: (P(-325, 16, (2.6, 1.7, 0.1), -355, 52, x=0, y=-1.7, z=0.2), S(38, 58, 14, 56, 0.7)),
        134: turn(-400, 0, 0.5, (2.8, 1.8, -0.2), -70, 40, S(40, 66, 14, 50, 0.8)),
        141: turn(-560, -8, 2.5, (3.0, 1.7, 0.0), -90, 36, S(62, 62, 30, 40, 0.8)),
        147: turn(-690, -24, 2.9, (2.2, 2.4, 0.6), -175, 40, S(14, 86, 4, 70, 0.8), 0, 0.3),
        151: turn(-715, -20, 2.3, (2.2, 2.3, 0.7), -185, 34, S(10, 88, 2, 72, 0.8), 0, 0.2),
        156: (P(-738, 34, (2.7, 0.7, 0.9), -885, 36, side=-4, x=0, y=-1.2, z=-1.2), S(36, -20, 14, -12, 0.9)),
        163: (P(-740, 42, (2.8, 0.9, 0.9), -894, 46, side=-6, y=-1.4, z=-1.3), S(36, -24, 14, -16, 0.9)),
        172: (P(-732, 22, (2.7, 0.3, 0.9), -874, 14, side=0, y=-0.85, z=-1.1), S(40, -4, 16, 4, 0.9)),
        178: (P(-742, 46, (2.8, 0.7, 1.0), -896, 30, side=-7, y=-1.45, z=-1.3), S(34, -26, 14, -18, 0.9)),
        188: (P(-738, 38, (2.7, 0.5, 1.0), -884, 22, side=-4, y=-1.3, z=-1.2), S(36, -22, 14, -12, 0.85)),
        197: (P(-726, 10, (3.0, 1.9, -0.3), -780, 70, side=4, y=-0.7, z=-0.8), S(64, -8, 40, 0, 0.7)),
        208: (P(-744, 14, (2.6, -0.5, 0.0), -826, -16, y=-0.95, z=-0.4), S(70, -20, 48, -8, 0.6)),
        218: (home(-2, 0), SHIELD0)}
    c.draw(rows, blows=(76, 156))
    wide = ((1.55, 0.2, 0, -25), (-1.35, -0.4, 0, 20))
    low = ((1.2, -2.2, 0, -8), (-1.2, 0.9, 0, 30))
    tuck = ((0.9, -0.5, 1.6, -10), (-0.8, 0.7, 1.2, 0))
    feet(c, [(2, RF, LF),
             (12, (1.4, 0.1, 1.6, -20), LF),
             (20, (1.55, 0.2, 0, -25), LF),
             (23, (1.55, 0.2, 0, -25), (-1.3, -0.7, 0.6, 15)),
             (28, *wide),
             (62, *wide),
             (66, (1.1, 0.2, 0.3, -20), (-0.8, -0.2, 0.9, 10), 1),
             (72, (1.1, 0.2, 0.8, -20), (-0.8, -0.2, 0.3, 10), 1),
             (77, *wide),
             (86, *wide),
             (90, (1.55, 0.2, 0, -25), (-1.5, -1.0, 1.3, 20)),
             (94, (1.55, 0.2, 0, -25), (-1.3, -1.5, 0, 20)),
             (101, (1.55, 0.2, 0, -25), (-1.3, -1.5, 0, 20)),
             (105, (1.8, -0.7, 1.7, -20), (-1.3, -1.5, 0, 20)),
             (110, (1.5, -1.1, 0, -20), (-1.3, -1.5, 0, 20)),
             (128, (1.5, -0.9, 0, -25), (-1.35, -0.5, 0, 20)),
             (135, *tuck, 1),
             (148, *tuck, 1),
             (152, (1.2, -0.7, 1.4, -10), (-1.1, 0.9, 1.6, 20), 1),
             (156, *low),
             (192, *low),
             (200, (1.15, -1.0, 0.4, -20), (-1.0, -0.2, 0, 20)),
             (214, (1.05, 0.85, 0, -42), (-0.85, -0.95, 0, 4))])
    for f, nod in ((11, 8), (28, -14), (42, 16), (47, -12), (52, 20), (57, -10), (76, 24), (94, 2), (110, -10),
                   (128, -6), (147, 18), (156, -20), (172, 8), (179, -16), (192, -4), (198, 14), (208, 4)):
        c.key(f, head=(nod, 0, 0))
    c.heave(112, 126, 0.06, 2)
    c.hips_first = [(56, 0), (66, -70), (72, -36), (78, 0), (128, 0), (142, -76), (149, -56), (155, 0)]
    c.standing = True
    return done(c, dict(step=20, stamp=28, windup=28, trail_on=66, hit1=76, trail_off=84, load=110, fall=140, hit2=156,
                        recover=188), turns=-2)


CLIPS = {"q": q, "e": e, "r": r, "c": cc, "x": x}
