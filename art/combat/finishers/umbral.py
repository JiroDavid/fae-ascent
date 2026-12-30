"""Umbral, twin daggers: nobody has seen the blow. By the time it is felt he stands on the other side with his back turned."""
from later import done, later
from pairlib import BEATEN, KNEEL, SHUT, STONE, STONE_BEATEN, WIDE, Pair, eyes, gate, heartbeat, jaw, lands


def small():
    """hooked in passing and dragged along the ground by the blade that caught it"""
    p = Pair("umbral", "small", "daggers", "slime", 2.4, dict(meet=7, contact=21, hold=50, cut=53, free=66, length=94))
    later(p, 7, 8)
    v, a = p.victim, p.a
    p.aside(boar=(38, 1.6), wolf=(0, .8), spitter=(0, .9))
    v.key(0, size=(1, 1, 1), at=(0, 0, 0), Root=(0, 0, 0), Top=(0, 0, 0))
    v.key(8, "inout", size=(0.94, 1.12, 0.94), Top=(10, 0, 0))
    v.key(13, "linear", size=(1, 1, 1), at=(0, 0, 0), Root=(0, 0, 0), Top=(0, 0, 0))
    # it stretches after the hand that has it, the skirt comes behind
    v.key(16, "linear", size=(0.90, 0.92, 1.24), at=(0.05, 0, 0.75), Root=(-8, 0, 0), Top=(-26, 0, 8))
    v.key(28, "linear", size=(0.88, 0.80, 1.42), at=(0.15, 0, 3.7), Root=(-6, 0, 0), Top=(-22, 0, 10))
    v.key(38, "out", size=(0.96, 0.88, 1.18), at=(0.2, 0, 5.1), Root=(-4, 0, 0), Top=(-12, 0, 6))
    v.key(42, "inout", size=(1.06, 0.90, 1.06), at=(0.2, 0, 5.25), Root=(0, 0, 0), Top=(4, 0, 0))
    v.key(45, "linear", size=(0.78, 1.52, 0.80), at=(0.3, 0.15, 5.35), Root=(0, -90, 0), Top=(0, 0, -16))
    v.key(57, "out", size=(0.86, 1.32, 0.86), at=(0.5, 0.5, 5.9), Root=(0, -620, 0), Top=(0, 0, 0))
    v.key(66, "in", size=(1.0, 0.96, 1.0), at=(0.55, 0, 6.05), Root=(0, -720, 0))
    v.key(70, "out", size=(1.46, 0.44, 1.46), at=(0.55, 0, 6.05))
    v.key(77, "inout", size=(1.24, 0.64, 1.24), Top=(6, 0, 8))
    v.key(86, "inout", size=(1.38, 0.52, 1.38), at=(0.55, 0, 6.05), Root=(0, -720, 0), Top=(10, 0, 0))
    eyes(v, (0, (0, 0, 0)), (8, WIDE), (13, WIDE), (15, SHUT), (44, SHUT), (47, WIDE), (66, WIDE), (69, SHUT), (86, SHUT))

    p.go((0, 0, 0, -4.1), (8, 1.0, 0, -3.2), (32, 1.6, 0, 3.2), (56, 2.0, 0, 5.8), (86, 2.0, 0, 5.8))
    p.guard(0)
    a.key(6, "out", hips=(-1.10, -1.05, -0.35, -34, 24, 4), chest=(-14, 14, 0), head=(16, 0, 0), right=((0.20, -0.9, -0.2), (0.5, -0.1, 0.85)), left=((-2.60, -0.6, 0.0), (-0.5, -0.1, 0.85)))
    a.key(6, left_foot=(-1.60, 0.55, 0, 20, 25), right_foot=(-0.50, -1.6, 0.2, -6, 0))
    a.key(13, "linear", hips=(-2.2, -1.05, -2.8, -38, -6, -6), chest=(-14, -16, 0), head=(18, 0, 0))
    p.stab([(13, (0.78, -0.25, -0.57), 1.45), (18, (0.90, -0.24, -0.10), 1.5), (28, (0.92, -0.22, 0.30), 1.55), (38, (0.92, -0.18, 0.34), 1.45), (42, (0.96, -0.16, 0.15), 1.4)])
    a.key(13, left=((-4.05, -1.6, -3.1), (-0.5, 0.1, -0.85)), right_foot=(-2.15, -2.2, 0.12, 0, 20), left_foot=(-2.85, -2.8, 0.45, 10, 0))
    a.key(19, "linear", hips=(-2.6, -0.95, -4.5, -26, -30, -4), chest=(-16, -26, 0), left_foot=(-3.25, -5.9, 0.12, 20, 0), right_foot=(-2.25, -3.3, 0.35, -40, 40))
    # one long skid on the left foot, the right knee under him, the free hand scratches the floor
    a.key(28, "linear", hips=(-2.75, -1.10, -7.4, -20, -40, -6), chest=(-18, -30, -4), left=((-4.35, -2.2, -7.2), (-0.5, 0.0, 0.85)), left_foot=(-3.45, -8.9, 0.12, 24, 0), right_foot=(-2.05, -6.2, 0.16, -50, 52))
    a.key(38, "out", hips=(-2.80, -1.05, -8.85, -18, -34, -4), chest=(-16, -24, -4), left=((-4.35, -2.1, -8.5), (-0.5, 0.0, 0.85)), left_foot=(-3.45, -10.2, 0, 24, 0), right_foot=(-2.05, -7.4, 0, -50, 52))
    a.key(42, "inout", hips=(-2.75, -1.15, -9.05, -20, -20, -2), chest=(-14, -10, 0), left=((-4.05, -0.9, -9.7), (0.7, 0.1, -0.7)), left_foot=(-3.45, -10.2, 0, 24, 0), right_foot=(-2.05, -7.4, 0, -50, 52))
    a.key(45, "linear", hips=(-2.80, -0.85, -9.45, -8, 24, 2), chest=(-4, 30, 0), head=(0, -26, 0), right=((-2.55, 0.35, -10.9), (-0.45, 0.15, -0.88)), left=((-4.25, -0.5, -9.0), (-0.7, 0.0, 0.7)))
    a.key(50, "out", hips=(-2.25, -0.95, -9.85, -14, 44, 3), chest=(-10, 38, 0), head=(4, -30, 0), right=((-3.50, 0.35, -10.6), (-0.95, 0.1, 0.3)), left=((-3.55, -0.7, -8.8), (-0.4, -0.1, 0.9)))
    a.key(60, "inout", hips=(-2.10, -0.95, -10.2, -16, 40, 3), chest=(-12, 30, 0), head=(4, -20, 0), right=((-3.40, 0.2, -11.1), (-0.95, 0.05, 0.3)), left=((-3.50, -0.8, -9.4), (-0.4, -0.1, 0.9)))
    p.guard(86, "inout")
    ends = {n: a.tracks[n][-1][1] for n in ("right_foot", "left_foot")}
    a.key(51, right_foot=(-1.7, -9.0, 0.5, -25, 30))
    a.key(56, right_foot=ends["right_foot"])
    a.key(61, left_foot=(-3.1, -10.2, 0.35, 30, 25))
    a.key(66, left_foot=ends["left_foot"])
    a.key(45, right_foot=(-2.05, -7.4, 0, -50, 52))
    a.key(56, left_foot=(-3.45, -10.2, 0, 24, 30))
    a.plant("left", 38, 55).plant("right", 38, 45).plant("right", 56, 86).plant("left", 66, 86)
    a.within_reach(0.97)
    return done(p)


def big():
    """gone from in front of it, then behind its shoulder with both blades in; it turns round to look for him and falls"""
    p = Pair("umbral", "big", "daggers", "oni", 2.0, dict(meet=8, contact=25, hold=56, cut=60, free=68, length=110))
    later(p, 8, 6)
    v, a = p.victim, p.a
    v.lies = True
    v.guard(0)
    # it looks after the shadow on its left
    v.key(8, "inout", head=(4, 10, 0), hips=(0.05, -0.22, 0.05, -8, 4, 0))
    v.key(15, "inout", hips=(0, -0.20, 0.0, -4, 14, 0), chest=(-8, 18, 0), head=(4, 34, 0))
    v.key(19, "linear", hips=(0, -0.20, 0.0, -4, 14, 0), chest=(-4, 16, 0))
    v.key(22, "out", hips=(0.10, -0.10, -0.38, 8, 8, 4), chest=(24, 6, 6), head=(30, 0, 6), gaze=0.2)
    v.key(24, "out", right=((2.2, 0.35, 0.2), (0.7, 0.5, -0.3)), left=((-2.1, 0.6, 0.0), (-0.5, 0.8, -0.3)))
    v.key(26, left_foot=(-0.70, -0.95, 0, 10, 0), right_foot=(0.82, 0.42, 0, -28, 30))
    v.key(32, "inout", hips=(0.06, -0.35, -0.45, -2, -4, 4), chest=(12, -4, 5), head=(14, -6, 8), left=((-1.3, 1.6, 0.3), (0.2, 0.8, 0.5)))
    v.key(42, "in", hips=(0, -1.08, -0.35, 2, 4, 0), chest=(10, 4, -2), head=(16, 6, -6), right=((2.1, -0.5, 0.0), (0.7, -0.5, -0.2)), left=((-1.35, 1.45, 0.25), (0.2, 0.8, 0.5)))
    v.key(42, right_foot=(0.62, 0.95, 0.12, -10, 60), left_foot=(-0.62, 0.75, 0.12, 8, 60))
    v.key(50, "inout", hips=(0, -1.04, -0.35, 0, 2, 2), chest=(6, 2, 2), head=(8, 4, 4))
    v.key(54, "linear", hips=(-0.05, -0.92, -0.45, -4, 30, 0), chest=(16, 30, 0), head=(24, 0, 0), ride=0.3)
    v.key(56, "out", right=((2.2, 0.5, 0.1), (0.8, 0.4, -0.3), "hips"), left=((-2.1, 0.5, 0.0), (-0.6, 0.6, -0.3), "hips"))
    v.key(66, "inout", hips=(0.05, -0.55, -0.55, 6, 160, -4), chest=(4, 20, 0), head=(4, 20, 0), ride=1, gaze=0, right_foot=(0.6, 0.1, 0.05, -20, 20), left_foot=(-0.6, -0.2, 0.05, 14, 10))
    lands(v, 82, 0, -0.55, 180)
    v.key(104, "linear", hips=(0, -1.22, -0.35, 86, 180, 0))
    jaw(v, (0, -2), (18, -8), (21, -38), (34, -22), (42, -32), (50, -18), (55, -36), (82, -14), (104, -24))

    if p.made == "wendigo":        # its long arm goes up, he comes under it
        for f in (19, 24, 32, 42, 50):
            v.key(f, "out", left=((-2.0, 1.6, -1.3), (-0.2, 0.8, -0.6)))
    p.go((0, 0, 0, -4.4), (10, -1.6, 0, -2.0), (20, -1.4, 0, 0.0), (52, -1.4, 0, 0.0), (66, 0, 0, 4.6), (104, 0, 0, 4.6))
    # further from a broader back, and upright beside it
    off = 1 if p.tall else 0
    p.guard(0)
    # past its left side, low
    a.key(5, "out", hips=(0.35, -1.10, 0.10, -36, -34, -6), chest=(-16, -16, 0), head=(20, 10, 0), left=((-1.0, -1.4, 0.1), (-0.3, -0.2, 0.93)), right=((1.8, -1.2, 0.4), (0.3, -0.1, 0.95)))
    a.key(4, left_foot=(-0.45, -0.6, 0.3, -6, 20), right_foot=(1.1, 0.1, 0.45, -30, 30)).key(10, left_foot=(1.2, -2.6, 0.5, 10, 40))
    a.key(8, right_foot=(1.9, -1.6, 0, -20, 10), hips=(1.5, -1.05, -1.6, -40, -26, -4))
    a.key(12, "linear", hips=(2.75 + .35 * off, -1.0, -3.9, -36, 20, 10), chest=(-14, 10, 0), left=((1.9, -1.2, -2.7), (-0.1, -0.2, 0.97)), right=((3.9, -0.9, -2.9), (0.3, 0, 0.95)))
    a.key(12, left_foot=(2.6, -4.7, 0, 30, 10), right_foot=(3.2, -2.6, 0.7, 0, 40))
    a.key(12, gaze=0)
    a.key(68, gaze=0).key(104, gaze=1)
    # round behind its shoulder: from the front he is still seen, and so is the blade
    into = (-0.74, -0.20, 0.64)
    a.key(16, "linear", hips=(2.95 + .40 * off, -0.35, -5.4, -20, 80, 8), chest=(-6, 10, 0), head=(10, 10, 0), right=((3.3, 1.5, -6.2), (-0.3, 0.45, 0.6)), left=((1.7, 1.2, -6.3), (-0.5, 0.5, 0.5)))
    a.key(16, right_foot=(3.3, -5.6, 0.5, 90, 40), left_foot=(2.4, -6.3, 0.5, 110, 20))
    p.stab([(19, into, 1.55 + .35 * off), (22, into, 1.5 + .4 * off), (32, (-0.72, -0.26, 0.64), 1.6 + .35 * off, 10), (42, (-0.75, -0.24, 0.62), 1.5 + .4 * off, -8), (50, (-0.74, -0.20, 0.64), 1.55 + .4 * off, 6)])
    near = lambda f, x, y, z: (p.by(f, x, y, z), (-0.62, -0.62, -0.48))
    for f, ease, turn, chest in ((19, "linear", (-12, 126, 0), (-8, -8, 0)), (24, "out", (-14, 124, 0), (-10 + 14 * off, -10, 0)), (32, "inout", (-13, 130, 3), (-12 + 16 * off, -6, 2)), (42, "inout", (-14, 128, 0), (-11 + 23 * off, -6, 0)), (50, "inout", (-11, 128, 0), (-9 + 23 * off, -4, 0))):
        p.behind(f, turn, chest, (-1.02 - .08 * off, 0.12 + .08 * off, 0.98 + .12 * off), ease, head=(4, 0, 0), left=near(f, 1.55, 1.25, 0.95))
    c = p.chest(24)
    a.key(20, right_foot=(1.55, c[2] - 2.6, 1.25, 110, 30), left_foot=(2.75, c[2] - 1.2, 1.25, 140, 30))
    a.key(34, right_foot=(1.55, c[2] - 2.6, 0.9, 110, 30), left_foot=(2.75, c[2] - 1.2, 0.9, 140, 30))
    a.key(42, "in", right_foot=(1.70, c[2] - 2.5, 0, 110, 20), left_foot=(3.05, c[2] - 1.0, 0, 140, 20))
    # both blades out and wide, already turning away
    a.key(54, "linear", hips=(1.7, -0.45, -6.75, -6, 190, 2), chest=(0, 26, 0), head=(0, 0, 0), left=((2.9, 0.7, -5.9), (0.8, 0.2, 0.55)), right=((0.2, 0.9, -7.4), (-0.85, 0.15, -0.5)))
    a.key(62, "out", hips=(0.4, -1.05, -8.2, -24, 330, -2), chest=(-12, 16, 0), head=(6, 0, 0), right=((2.0, -0.6, -7.8), (0.75, -0.1, 0.65)), left=((-1.3, -0.5, -7.8), (-0.75, -0.1, 0.65)))
    a.key(74, "inout", hips=(0, -1.0, -8.75, -22, 340, -1), chest=(-12, 10, 0), right=((1.75, -0.6, -8.4), (0.75, -0.1, 0.65)), left=((-1.75, -0.6, -8.3), (-0.75, -0.1, 0.65)))
    a.key(54, right_foot=(1.70, c[2] - 2.5, 0, 110, 30), left_foot=(3.05, c[2] - 1.0, 0, 140, 30))
    a.key(58, left_foot=(1.6, -7.6, 0.45, 270, 25)).key(61, right_foot=(1.4, -7.9, 0.4, 250, 25))
    p.settle(68, 65, turns=1)
    a.plant("right", 42, 54).plant("left", 42, 54)
    a.within_reach(0.97)
    return done(p)


def boss():
    """over its head without a sound, both daggers down behind the collar, and off its back into the dark"""
    p = Pair("umbral", "boss", "daggers", "bramble_witch", 3.0, dict(meet=10, contact=40, hold=73, cut=77, free=102, length=132), blows=(0.5, 0.5))
    v, a = p.victim, p.a
    v.guard(0)
    v.key(0, **KNEEL)
    v.key(20, "inout", **{**KNEEL, "chest": (-6, 4, 2), "head": (14, 4, 2)})
    v.key(32, "inout", chest=(0, 0, 0), head=(26, 0, 0), hips=KNEEL["hips"])
    v.key(40, "linear", chest=(-4, 0, 0), head=(10, 0, 0))
    v.key(44, "out", hips=(0, -0.92, 0.10, -8, 0, 0), chest=(-22, 0, 0), head=(-8, 0, 6))
    v.key(47, "out", right=((1.7, 0.9, 0.1), (0.1, 0.9, 0.3)), left=((-1.6, 1.0, 0.1), (0.0, 0.9, 0.3)))
    v.key(56, "inout", hips=(0.06, -0.90, 0.14, -4, 6, 4), chest=(-18, 8, 5), head=(2, 8, 6))
    v.key(66, "inout", hips=(-0.06, -0.98, 0.10, -7, -6, -4), chest=(-23, -8, -5), head=(-6, -8, -6), right=((1.75, 0.8, 0.0), (0.1, 0.9, 0.3)), left=((-1.7, 0.8, 0.0), (0.0, 0.9, 0.3)))
    v.key(73, "inout", hips=(0, -0.96, 0.14, -4, 0, 0), chest=(-17, 0, 0), head=(0, 0, 0))
    v.key(77, "linear", hips=(0, -0.98, 0.30, 6, 0, 0), chest=(10, 0, 0), head=(26, 0, 0), right=((2.2, 0.4, -0.2), (0.8, 0.4, -0.3)), left=((-2.1, 0.5, -0.3), (-0.6, 0.6, -0.4)))
    v.key(92, "in", **{**KNEEL, "hips": (0, -0.95, 0.12, -8, -4, 2), "chest": (-38, 4, 3), "head": (-20, 6, 4)})
    v.key(132, "inout", **{**KNEEL, **BEATEN})
    jaw(v, (0, -8), (32, -4), (40, -8), (43, -38), (56, -22), (66, -32), (73, -18), (79, -36), (94, -10), (132, -18))

    p.go((0, 0, 0, -5.0), (12, 0, 0, -4.4), (32, -0.4, 4.4, -1.1), (42, -1.2, 2.6, 0.4), (74, -1.2, 2.6, 0.5), (88, -0.6, 1.8, 3.4), (102, 0, 0, 6.0), (132, 0, 0, 6.0))
    p.guard(0)
    a.key(8, "out", hips=(0, -1.15, -0.1, -34, 10, 0), chest=(-16, 6, 0), head=(24, 0, 0), right=((1.2, -1.5, 0.3), (0.35, -0.2, 0.92)), left=((-1.3, -1.5, 0.3), (-0.35, -0.2, 0.92)))
    a.key(8, left_foot=(-0.55, 0.45, 0, 20, 45), right_foot=(0.5, -1.0, 0, 0, 10))
    a.key(13, "in", hips=(0, -0.55, -0.9, -20, 0, 0), chest=(-4, 0, 0), right_foot=(0.5, -1.0, 0, 0, 45), left_foot=(-0.45, -0.4, 0.9, 0, 20))
    a.key(13, gaze=0)
    a.key(100, gaze=0).key(132, gaze=1)
    # over the horns, turning as he goes
    a.key(22, "out", hips=(0.1, 4.3, -2.9, -50, -40, 10), chest=(-22, -10, 0), head=(20, 0, 0), right=((1.2, 4.4, -4.0), (0.3, 0.1, -0.9)), left=((-1.1, 4.6, -3.7), (-0.3, 0.2, -0.9)), right_foot=(0.7, -1.6, 4.0, -20, 20), left_foot=(-0.2, -1.9, 4.4, 20, 20))
    a.key(31, "inout", hips=(0, 6.1, -5.4, -30, -140, 0), chest=(4, -10, 0), head=(0, 0, 0), right=((-1.3, 8.3, -6.0), (0.1, 0.8, 0.5)), left=((1.0, 8.3, -6.2), (0.1, 0.8, 0.5)), right_foot=(-0.5, -6.0, 4.6, -140, 20), left_foot=(0.7, -5.6, 4.7, -150, 20))
    a.key(36, "linear", hips=(0, 5.4, -6.8, -14, -178, 0), chest=(14, 0, 0), right=((-0.9, 8.0, -6.7), (0.1, 0.5, -0.8)), left=((0.8, 8.0, -6.7), (-0.1, 0.5, -0.8)))
    a.key(40, "linear", hips=(*p.by(40, 1.75, 1.85, -2.0), -32, -188, 6), chest=(-16, 0, 0), head=(4, 0, 0), left=(p.by(40, 2.7, 1.5, -0.5), (-0.62, -0.62, 0.48)))
    p.stab([(40, (-0.40, -0.80, 0.45), 1.85), (44, (-0.42, -0.78, 0.47), 1.75), (56, (-0.36, -0.80, 0.47), 1.85, 14), (66, (-0.47, -0.76, 0.45), 1.75, -12), (73, (-0.42, -0.78, 0.47), 1.85)])
    for f in (44, 56, 66, 73):
        a.key(f, "inout", left=(p.by(f, 2.6, 1.35, -0.45), (-0.62, -0.62, 0.48)))
    a.key(41, right_foot=(0.75, -6.9, 2.4, -170, 10), left_foot=(2.35, -6.7, 2.0, 170, 10))
    for f, x in ((44, 0), (56, 0.1), (66, -0.1), (73, 0)):
        c = p.chest(f)
        a.key(f, "inout", hips=(1.75 + x, c[1] + 1.9, c[2] - 1.9, -33, -188 + 40 * x, 6 + 40 * x), chest=(-22, 0, 0),
              right_foot=(0.75, c[2] - 1.7, c[1] + 3.0 - 1.35, -170, 10), left_foot=(2.35, c[2] - 1.5, c[1] + 3.0 - 1.7, 170, 10))
    a.key(77, "linear", hips=(1.5, 3.0, -7.6, -4, -184, 4), chest=(10, 0, 0), head=(4, 0, 0), right=((-0.4, 4.4, -7.6), (-0.7, 0.6, -0.3)), left=((3.3, 4.2, -7.4), (0.7, 0.6, -0.3)))
    a.key(78, right_foot=(0.75, -6.9, 2.4, -170, 30), left_foot=(2.2, -6.7, 2.0, 170, 30))
    a.key(87, "out", hips=(0.7, 3.9, -9.4, 60, -190, 0), chest=(16, 0, 0), right=((-1.2, 3.7, -9.9), (-0.8, 0.0, -0.5)), left=((2.5, 3.7, -9.9), (0.8, 0.0, -0.5)), right_foot=(0.2, -7.6, 4.6, -180, 0), left_foot=(1.2, -7.9, 4.0, -180, 0))
    a.key(98, "in", hips=(0, -0.55, -11.0, 0, -300, 0), chest=(-6, -14, 0), right=((0.9, 0.2, -9.8), (0.6, 0.1, 0.8)), left=((-1.3, 0.2, -10.4), (-0.7, 0.1, 0.7)))
    a.key(103, "out", hips=(0, -0.95, -11.05, -28, -350, 0), chest=(-16, -12, 0), head=(10, 0, 0), right=((1.8, -1.0, -10.5), (0.8, -0.1, 0.6)), left=((-1.8, -1.0, -10.6), (-0.8, -0.1, 0.6)))
    a.key(112, "inout", hips=(0, -1.0, -11.0, -24, -350, 0), chest=(-14, -10, 0), right=((1.8, -0.9, -10.5), (0.8, -0.1, 0.6)), left=((-1.8, -0.9, -10.6), (-0.8, -0.1, 0.6)))
    p.guard(132, "inout", turns=-1)
    for n in ("right_foot", "left_foot"):
        k = a.tracks[n][-1]
        a.key(132, **{n: (*k[1][:3], k[1][3] - 360, *k[1][4:])})
        a.key(97 if n[0] == "r" else 100, **{n: (*k[1][:3], k[1][3] - 360, *k[1][4:])})
    a.info["ground"] = "none"
    a.plant("right", 98, 132).plant("left", 100, 132)
    a.within_reach(0.97)
    return p


def giant():
    """a shadow falls from its own arch: he hangs head down before the gate, both knives in what burns there"""
    p = Pair("umbral", "giant", "daggers", "thorn_golem", 3.6, dict(meet=10, contact=38, hold=72, cut=76, free=106, length=138), blows=(0.4, 0.6))
    v, a = p.victim, p.a
    v.key(0, **STONE)
    # it grabs at him and has nothing in its hand
    v.key(9, "out", hips=(.03, -1.02, .32, -2, -10, 2), chest=(-12, -12, 3), head=(2, 8, 4), right=((2.35, -.20, -.70), (.4, .5, -.8)))
    v.key(17, "in", hips=(.03, -1.06, .26, -12, 8, 2), chest=(-24, 14, 0), head=(-6, -4, 0), right=((.45, -1.95, -2.20), (-.7, -.2, -.7)))
    v.key(30, "inout", hips=(.03, -1.04, .30, -6, 0, 0), chest=(-14, 2, 0), head=(16, 0, 0), right=((1.30, -1.50, -1.75), (-.2, .1, -1)))
    v.key(38, "linear", hips=(0, -1.02, .30, -2, 0, 0), chest=(-8, 0, 0), head=(26, 0, 0))
    v.key(44, "out", hips=(0, -.98, .38, 4, 0, 0), chest=(0, 0, 0), head=(32, 0, 4), right=((2.50, -.60, -.60), (.7, .3, -.6)), left=((-2.60, -.30, .05), (-.8, .4, .0)))
    # both hands come for him and do not reach him, the arch is in their way
    v.key(56, "inout", hips=(.04, -1.00, .34, 1, 5, 3), chest=(-4, 7, 4), head=(26, 6, 8), right=((2.60, .50, -.10), (.7, .7, .0)), left=((-2.62, .10, .0), (-.8, .6, .0)))
    v.key(66, "inout", hips=(-.04, -.98, .37, 4, -5, -3), chest=(1, -7, -4), head=(32, -6, -8), right=((2.62, .15, .0), (.8, .6, .0)), left=((-2.60, .35, .30), (-.8, .5, .3)))
    v.key(72, "inout", hips=(0, -1.0, .34, 1, 0, 0), chest=(-4, 0, 0), head=(26, 0, 0))
    v.key(72, "inout", right=((2.60, .15, .30), (.8, .4, .3)), left=((-2.60, .20, .30), (-.8, .4, .3)))
    v.key(77, "expo", hips=(0, -.88, .52, 16, 0, 0), chest=(14, 0, 0), head=(24, 0, 0))
    v.key(83, "out", right=((2.65, .00, -.20), (.8, .4, -.4)), left=((-2.65, .10, -.30), (-.8, .4, -.4)))
    v.key(102, "in", **STONE_BEATEN)
    v.key(110, "out", chest=(-27, -4, 5), head=(-22, 6, 10))
    v.key(138, "inout", **STONE_BEATEN)
    gate(v, (0, 24, 17), (34, 24, 17), (39, 96, 90, "out"), (48, 84, 80), (72, 88, 84), (77, 122, 116, "out"), (102, 36, 30, "in"), (110, 50, 42), (138, 46, 38))
    heartbeat(v, (0, .4, 0), (38, 1, 0), (41, 2.2, 28), (52, 1, -14), (62, 1.8, 20), (72, 1, 0), (77, 2.8, -30), (94, .3, 0), (138, 0, 0))
    jaw(v, (0, -4), (10, -22), (17, -10), (38, -12), (42, -44), (56, -22), (66, -38), (72, -18), (78, -46), (102, -14), (138, -20))

    p.go((0, 0, 0, -8.6), (10, 0, 0, -8.2), (18, 0, 1.2, -7.2), (30, 0, 7.2, -5.2), (38, 0, 6.2, -4.0), (74, 0, 6.2, -4.0), (92, 0, 2.6, -7.4), (104, 0, 0, -8.8), (138, 0, 0, -8.8))
    at = p.spot
    p.guard(0)
    a.key(9, "out", hips=(*at(.2, 1.9, -8.5), -34, 20, 0), chest=(-14, 10, 0), head=(26, 0, 0), right=(at(-1.7, 2.1, -7.9), (0.3, -0.1, 0.93)), left=(at(2.0, 2.1, -7.9), (-0.3, -0.1, 0.93)))
    a.key(8, right_foot=p.foot(-.6, -7.7, 0, -8, 0), left_foot=p.foot(.6, -9.2, 0, 10, 35))
    a.key(14, "linear", hips=(*at(.1, 2.0, -8.0), -30, 0, 0), chest=(-10, 0, 0))
    a.key(14, right_foot=p.foot(-.6, -7.7, 0, -8, 25), left_foot=p.foot(.6, -9.2, 0, 10, 50))
    # up past its hand, over once, and it is its own arch he hangs from
    a.key(24, "linear", hips=(*at(0, 8.2, -7.0), -70, 40, 0), chest=(-20, 0, 0), head=(0, 0, 0), right=(at(-1.1, 8.9, -6.2), (0.5, 0.5, 0.7)), left=(at(1.1, 8.9, -6.2), (-0.5, 0.5, 0.7)))
    a.key(15, ride=0).key(20, ride=1, gaze=0, right_foot=(0.5, 0.7, 1.1, 0, 40), left_foot=(-0.45, 0.4, 0.8, 0, 40))
    a.key(32, "linear", hips=(*at(0, 11.6, -5.7), -158, 0, 0), chest=(4, 0, 0), right=(at(-1.7, 9.4, -5.6), (0.4, 0.75, 0.5)), left=(at(1.7, 9.4, -5.6), (-0.4, 0.75, 0.5)))
    p.stab([(38, (-0.12, -0.42, -0.90), 1.45), (44, (-0.10, -0.45, -0.89), 1.35), (56, (-0.12, -0.36, -0.92), 1.5, 8), (66, (-0.10, -0.42, -0.90), 1.35, -8), (72, (-0.12, -0.38, -0.92), 1.45)])
    p.stab([(38, (0.12, -0.42, -0.90), 1.45), (44, (0.10, -0.45, -0.89), 1.35), (56, (0.12, -0.36, -0.92), 1.5, -8), (66, (0.10, -0.42, -0.90), 1.35, 8), (72, (0.12, -0.38, -0.92), 1.45)], side="left")
    for f, tilt, roll, bend in ((38, -176, 0, 0), (44, -184, 0, 1), (56, -178, 6, 0), (66, -181, -3, 1), (72, -178, 0, 0)):
        p.behind(f, (tilt, 0, roll), (8, 0, 0), (.25, -.62 + .06 * bend, -1.24), "linear" if f == 38 else "inout", head=(-16, 0, 0))
    a.key(36, right_foot=(0.55, 0.55, 0.55, 0, 40), left_foot=(-0.55, 0.55, 0.55, 0, 40)).key(72, right_foot=(0.55, 0.55, 0.55, 0, 40), left_foot=(-0.55, 0.55, 0.55, 0, 40))
    # torn out to both sides, and he lets himself fall
    a.key(76, "linear", hips=(*at(0, 10.0, -4.9), -190, 0, 0), chest=(14, 0, 0), right=(at(-2.2, 8.4, -4.7), (0.9, 0.1, 0.3)), left=(at(2.2, 8.4, -4.7), (-0.9, 0.1, 0.3)))
    a.key(88, "out", hips=(*at(0, 8.2, -7.0), -290, 0, 0), chest=(-18, 0, 0), right=(at(-1.7, 7.6, -7.8), (0.8, -0.2, 0.5)), left=(at(1.7, 7.6, -7.8), (-0.8, -0.2, 0.5)))
    a.key(88, right_foot=(0.45, 0.6, 1.3, 0, 40), left_foot=(-0.45, 0.6, 1.3, 0, 40))
    a.key(101, "in", hips=(*at(0, 2.6, -8.6), -372, 0, 0), chest=(-8, 0, 0), right=(at(-1.8, 2.9, -8.6), (0.5, -0.2, 0.85)), left=(at(1.8, 2.9, -8.6), (-0.5, -0.2, 0.85)))
    a.key(98, ride=1).key(102, ride=0)
    a.key(107, "out", hips=(*at(0, 1.85, -8.7), -392, 0, 0), chest=(-12, 0, 0), head=(20, 0, 0))
    p.settle(102, 102, flips=-1)
    a.key(138, gaze=1)
    a.info["ground"] = "none"
    a.plant("right", 8, 14).plant("left", 8, 14)
    a.within_reach(0.97)
    return p
