"""Cindren, greatsword: whatever hangs on that blade goes where the fire goes, up."""
from pairlib import STONE, STONE_BEATEN, Pair, gate, heartbeat, jaw


def big():
    """run through from below, carried up over his head on the blade, thrown off it"""
    p = Pair("cindren", "big", "greatsword", "oni", 2.8, dict(meet=12, contact=23, hold=55, cut=60, free=70, length=112), both=True).late(12, 8)
    v, a = p.victim, p.a
    v.lies = True
    v.guard(0)
    v.guard(13)
    # the blow folds it over the blade, then the ground is gone and everything that hangs, hangs
    v.key(18, "out", hips=(0, -0.14, 0.42, -8, 0, 0), chest=(-34, 0, 0), head=(-24, 0, 6), gaze=0.3)
    v.key(20, "out", right=((1.9, 0.1, -1.45), (0.5, 0.2, -0.85)), left=((-1.7, 0.2, -1.6), (0.2, 0.3, -1)))
    v.key(20, "inout", ride=0.15, right_foot=(0.75, 0.15, 0.05, -20, 45), left_foot=(-0.72, -0.25, 0.05, 12, 45))
    v.key(31, "inout", hips=(0, 1.40, -0.62, 24, 5, 3), chest=(20, 2, 4), head=(26, 10, 8), ride=1, gaze=0)
    v.key(29, "inout", right_foot=(0.72, 0.35, 0.30, -16, 40), left_foot=(-0.68, 0.75, 0.10, 14, 44))
    v.key(32, "inout", right=((1.95, -0.55, 0.75), (0.45, -0.75, 0.35), "hips"), left=((-1.75, -0.5, 0.85), (-0.2, -0.9, 0.3), "hips"))
    v.key(38, "inout", hips=(0.03, 1.27, -0.70, 28, -1, -3), chest=(25, -2, -4), head=(34, -6, -6), left_foot=(-0.68, 0.55, 0.22, 14, 44), right_foot=(0.72, 0.60, 0.12, -16, 40))
    v.key(47, "inout", hips=(0, 1.35, -0.64, 25, 4, 2), chest=(21, 2, 3), head=(28, 6, 8), left_foot=(-0.68, 0.80, 0.08, 14, 44), right_foot=(0.72, 0.40, 0.28, -16, 40))
    v.key(38, "inout", right=((1.95, -0.50, 0.80), (0.45, -0.75, 0.35), "hips"), left=((-1.75, -0.45, 0.9), (-0.2, -0.9, 0.3), "hips"))
    v.key(48, "inout", right=((1.95, -0.65, 0.70), (0.45, -0.75, 0.35), "hips"), left=((-1.75, -0.6, 0.75), (-0.2, -0.9, 0.3), "hips"))
    v.key(52, "in", hips=(0.15, 1.60, -0.10, 34, -16, -10), chest=(4, -18, -4), head=(8, 0, 0))
    v.key(58, "out", right=((2.1, 1.1, -0.7), (0.7, 0.6, -0.4), "hips"), left=((-2.0, 0.9, -1.0), (-0.3, 0.8, -0.6), "hips"))
    v.key(64, "out", hips=(0.35, 1.95, 1.45, 60, -34, -12), chest=(-14, -8, 0), head=(-10, 0, 0), right_foot=(0.8, -1.0, 0.7, -18, 10), left_foot=(-0.7, -0.4, 0.3, 14, 10))
    v.key(82, "in", hips=(0.55, -1.05, 3.1, 88, -26, 0), chest=(-6, 0, 0), head=(-22, 8, 0), right_foot=(0.85, -0.8, 0.5, -26, 0), left_foot=(-0.72, -0.5, 0.3, 24, 0))
    v.key(84, "out", right=((2.25, 0.5, -0.4), (0.85, 0.1, 0.1), "hips"), left=((-2.1, 0.6, -0.5), (-0.4, 0.7, -0.5), "hips"))
    v.key(88, "out", hips=(0.58, -0.90, 3.25, 90, -26, 1), chest=(-16, 0, 0))
    v.key(95, "in", hips=(0.6, -1.22, 3.35, 86, -26, 0), chest=(-11, 0, 0), head=(-32, 12, 0), right_foot=(0.85, -0.5, 0.2, -30, 0), left_foot=(-0.72, -0.2, 0, 26, 0))
    v.key(95, "inout", right=((2.2, 0.05, -0.30), (0.88, -0.35, 0.32), "hips"), left=((-2.15, 0.25, -0.35), (-0.3, 0.6, -0.7), "hips"))
    for f, w in ((0, -2), (15, -4), (18, -34), (30, -20), (38, -32), (47, -18), (54, -36), (84, -18), (104, -24)):
        v.extra("Jaw", f, (w, 0, 0))

    if p.made == "wendigo":        # its long skull is out of the way before the blow comes
        for f, turn in ((11, (40, 0, 0)), (18, (46, 0, 6)), (24, (40, 0, 0))):
            v.key(f, "inout", head=turn)
    p.guard(0)
    # down and back, the point already looks for the way up
    a.key(7, "out", hips=(0.15, -1.0, 0.55, -18, -46, 4), chest=(-10, -26, 4), head=(6, 0, 0))
    a.key(8, "out", right=((1.35, -1.30, 0.55), (-0.1, 0.14, -0.99)), grip=1)
    a.key(11, "linear", hips=(0.12, -1.12, 0.45, -20, -50, 4), chest=(-10, -30, 4), right=((1.4, -1.40, 0.68), (-0.12, 0.27, -0.96)))
    a.key(10, left_foot=(-0.65, -0.75, 0, 2))
    a.key(15, left_foot=(-0.45, -1.95, 0, 6))
    a.key(10, right_foot=(0.85, 0.75, 0, -36, 20))
    a.key(13, "linear", hips=(0.06, -1.0, -0.05, -18, -20, 2), chest=(-4, -8, 2))
    a.key(15, "linear", hips=(0, -0.74, -0.50, -16, 20, 0), chest=(4, 20, 0), head=(4, 0, 0))
    p.stab([(15, (-0.10, 0.50, -0.86), 2.9), (20, (-0.10, 0.52, -0.85), 2.95), (31, (-0.10, 0.69, -0.71), 4.0, 8), (39, (-0.08, 0.71, -0.70), 4.1, -6), (47, (-0.09, 0.68, -0.72), 4.15, 10)])
    a.key(20, "out", hips=(0, -0.80, -0.55, -10, 18, 0), chest=(8, 14, 0))
    a.key(21, right_foot=(0.85, 0.75, 0, -36, 40))
    a.key(29, right_foot=(0.85, -0.55, 0, -30, 14))
    a.key(31, "inout", hips=(0, -0.12, -1.40, 3, 8, 0), chest=(14, 4, 0), head=(12, 0, 0))
    a.key(38, "inout", hips=(-0.03, -0.30, -1.36, 6, 12, -2), chest=(13, 8, -2))
    a.key(47, "inout", hips=(0.03, -0.18, -1.36, 6, 4, 1), chest=(15, 0, 1))
    # torn out to his right, the whole back goes with it
    a.key(52, "in", hips=(0.15, -0.55, -1.1, -4, -40, 2), chest=(-2, -34, 4), head=(0, 26, 0), right=((1.95, 0.85, -1.05), (0.84, 0.10, -0.52)))
    a.key(59, "out", hips=(0.2, -0.80, -0.95, -8, -62, 3), chest=(-8, -34, 4), right=((1.85, 0.15, -0.1), (0.74, -0.20, 0.64)))
    a.key(70, "inout", hips=(0.18, -0.85, -0.90, -8, -58, 3), chest=(-10, -30, 4), head=(0, 34, 0), right=((1.8, 0.0, 0.05), (0.68, -0.16, 0.72)), grip=1)
    a.key(82, "inout", hips=(0.1, -0.5, -0.4, -4, -36, 2), chest=(-6, -4, 3), right=((1.65, -0.25, -0.45), (0.62, 0.40, 0.68)), grip=0.3)
    a.key(74, left_foot=(-0.45, -1.95, 0, 6))
    a.key(76, right_foot=(0.85, -0.55, 0, -30, 14))
    a.key(87, left_foot=(-0.65, -0.75, 0, 2))
    a.key(97, right_foot=(0.85, 0.75, 0, -36, 12))
    p.guard(104, "inout")
    a.plant("left", 0, 10).plant("left", 15, 74).plant("right", 0, 21).plant("right", 29, 76).plant("left", 87, 104).plant("right", 97, 104)
    a.within_reach(0.97)
    return p


def small():
    """pinned to the ground from above, stirred like embers, scooped up and over"""
    p = Pair("cindren", "small", "greatsword", "slime", 1.9, dict(meet=12, contact=21, hold=50, cut=54, free=66, length=94), both=True).late(11, 8)
    v, a = p.victim, p.a
    p.aside(boar=(95, 1.15), wolf=(95, 1.0), spitter=(80, 1.2))
    v.key(0, size=(1, 1, 1), at=(0, 0, 0), Root=(0, 0, 0), Top=(0, 0, 0))
    v.key(9, "inout", size=(0.94, 1.12, 0.94), at=(0, 0, 0), Root=(3, 0, 0), Top=(8, 0, 0))
    v.key(13, "linear", size=(1.0, 0.98, 1.0), at=(0, 0, 0), Root=(0, 0, 0), Top=(0, 0, 0))
    v.key(16, "out", size=(1.34, 0.56, 1.34), at=(0, 0, 0.05), Root=(0, 0, 0), Top=(-6, 0, 0))
    v.key(23, "inout", size=(1.10, 0.86, 1.10), at=(0, 0, 0.05), Top=(5, 0, 7))
    v.key(30, "inout", size=(1.22, 0.68, 1.22), at=(0.04, 0, 0.05), Top=(-3, 0, -8))
    v.key(37, "inout", size=(1.13, 0.80, 1.13), at=(-0.04, 0, 0.05), Top=(4, 0, 6))
    v.key(42, "inout", size=(1.28, 0.62, 1.28), at=(0, 0, 0.05), Root=(0, 0, 0), Top=(0, 0, 0))
    # it sticks to the flat of the blade and is thrown long
    v.key(46, "in", size=(0.80, 1.52, 0.80), at=(0, 0.5, 0.35), Root=(14, 0, 0), Top=(-16, 0, 0), spin=(0, 0, 0))
    v.key(47, "linear", spin=(1, 0, 0))
    v.key(58, "out", size=(0.90, 1.22, 0.90), at=(-0.8, 3.4, 3.4), Root=(170, 20, 24), Top=(-8, 0, 0))
    v.key(70, "in", size=(0.94, 1.12, 0.94), at=(-1.2, 0.35, 6.0), Root=(338, 30, 6), Top=(8, 0, 0))
    v.key(73, "out", size=(1.42, 0.46, 1.42), at=(-1.25, 0, 6.3), Root=(360, 30, 0), Top=(0, 0, 0))
    v.key(79, "inout", size=(1.18, 0.70, 1.18), at=(-1.25, 0, 6.35))
    v.key(86, "inout", size=(1.32, 0.56, 1.32), at=(-1.25, 0, 6.35), Root=(360, 30, 0), Top=(10, 0, 0))
    shut = (-130, 0, 0)
    for f, e, how in ((0, (0, 0, 0), "linear"), (9, (18, 0, 0), "out"), (13, (18, 0, 0), "linear"), (15, shut, "linear"), (46, shut, "linear"), (52, (16, 0, 0), "out"),
                      (70, (16, 0, 0), "linear"), (73, shut, "linear"), (86, shut, "linear")):
        v.key(f, how, RightEye=e, LeftEye=e)

    p.guard(0)
    a.key(0, right_bend=1, left_bend=1, left_elbow=(-0.9, -0.55, 0.25))
    # up on his toes, the sword stands on its head over him
    a.key(8, "out", hips=(0.05, 0.12, 0.30, 12, -20, 2), chest=(16, -12, 2), head=(-14, 0, 0), right=((0.60, 1.95, -0.95), (-0.05, 0.70, 0.71)), grip=1)
    a.key(10, "linear", hips=(0.05, 0.15, 0.28, 14, -22, 2), chest=(18, -14, 2), right=((0.55, 2.10, -0.90), (-0.05, 0.58, 0.81)))
    a.key(8, right_foot=(0.85, 0.75, 0, -36, 34), left_foot=(-0.60, -0.90, 0.5, 0))
    a.key(13, "in", left_foot=(-0.62, -1.45, 0, 4))
    a.key(12, "linear", hips=(0, -0.50, -0.45, -14, 0, 0), chest=(-4, 0, 0))
    a.key(13, "linear", hips=(0, -0.78, -0.70, -26, 6, 0), chest=(-14, 4, 0), head=(6, 0, 0))
    a.key(13, right_foot=(0.85, 0.75, 0, -36, 40))
    # the whole weight goes onto the pommel, then the wrists stir
    p.stab([(13, (-0.06, -0.78, -0.62), 3.3), (17, (-0.06, -0.82, -0.57), 2.9), (23, (0.10, -0.83, -0.56), 3.05, 16), (30, (-0.16, -0.80, -0.58), 2.9, -18), (37, (0.08, -0.82, -0.57), 3.05, 14), (42, (-0.04, -0.74, -0.67), 2.9, 0)])
    a.key(17, "out", hips=(0, -0.72, -0.95, -26, 6, 0), chest=(-18, 4, 0))
    a.key(23, "inout", hips=(0.10, -0.62, -0.95, -24, -6, 4), chest=(-18, -8, 4))
    a.key(30, "inout", hips=(-0.12, -0.72, -0.96, -26, 10, -4), chest=(-20, 10, -4))
    a.key(37, "inout", hips=(0.08, -0.64, -0.95, -24, -4, 3), chest=(-18, -6, 3))
    a.key(42, "inout", hips=(0, -0.90, -0.85, -28, -12, 0), chest=(-20, -12, 0))
    a.key(46, "in", hips=(-0.05, -0.28, -0.70, 2, 20, 0), chest=(8, 20, 0), head=(6, 0, 0), right=((-0.25, 1.35, -1.85), (-0.12, 0.72, -0.68)))
    a.key(52, "out", hips=(-0.10, -0.12, -0.55, 8, 40, -3), chest=(14, 24, 0), head=(4, -20, 0), right=((-0.75, 2.0, -0.75), (-0.45, 0.70, 0.55)))
    a.key(60, "inout", hips=(-0.08, -0.22, -0.48, 6, 38, -3), chest=(12, 20, 0), head=(4, -20, 0), right=((-0.72, 1.9, -0.65), (-0.48, 0.58, 0.65)), grip=1)
    a.key(74, "inout", hips=(0.02, -0.45, -0.1, -2, 0, 0), chest=(0, 8, 1), head=(0, 0, 0), right=((0.9, 0.9, -1.2), (0.0, 0.85, 0.52)), grip=0.4)
    a.key(62, left_foot=(-0.62, -1.45, 0, 4), right_foot=(0.85, 0.75, 0, -36, 40))
    a.key(73, left_foot=(-0.65, -0.75, 0, 2), right_foot=(0.85, 0.75, 0, -36, 12))
    p.guard(86, "inout")
    a.plant("right", 0, 62).plant("left", 13, 62).plant("left", 73, 86).plant("right", 73, 86)
    a.within_reach(0.97)
    return p


def boss():
    """up over its knee, the blade from above through the breastbone, off again with both feet"""
    p = Pair("cindren", "boss", "greatsword", "bramble_witch", 3.2, dict(meet=12, contact=46, hold=80, cut=85, free=114, length=140), both=True, blows=(0.5, 0.5))
    v, a = p.victim, p.a
    down = dict(hips=(0, -0.98, 0.20, 2, -4, 2), chest=(-14, 4, 3), head=(-6, 6, 4), right=((1.75, -1.15, -0.70), (0.70, -0.40, -0.45)), left=((-1.35, -1.30, -0.95), (0.1, -0.5, -1)),
                right_foot=(0.70, 1.30, 0.10, -10, 58), left_foot=(-0.80, -0.75, 0, 14, 0))
    v.guard(0)
    v.key(0, **down)
    v.key(30, "inout", **{**down, "chest": (-6, 4, 2), "head": (16, 4, 2)})
    v.key(44, "inout", chest=(2, 0, 0), head=(22, 0, 0), hips=down["hips"])
    v.key(46, "linear", chest=(4, 0, 0))
    v.key(50, "out", hips=(0, -1.12, 0.42, 16, 0, 0), chest=(20, 0, 0), head=(34, 0, 6))
    v.key(52, "out", right=((2.15, 0.05, -0.55), (0.8, 0.3, -0.4)), left=((-2.0, 0.15, -0.85), (-0.4, 0.5, -0.8)))
    v.key(62, "inout", hips=(0.03, -1.08, 0.38, 12, 2, 2), chest=(15, 2, 3), head=(24, 8, 4))
    v.key(72, "inout", hips=(-0.03, -1.12, 0.42, 15, -2, -2), chest=(19, -2, -3), head=(30, -6, -4))
    v.key(80, "inout", hips=(0, -1.06, 0.36, 11, 0, 0), chest=(14, 0, 0), head=(20, 0, 0), right=((2.1, -0.15, -0.65), (0.8, 0.2, -0.45)), left=((-1.95, 0.0, -0.95), (-0.4, 0.4, -0.8)))
    v.key(86, "expo", hips=(0, -1.18, 0.48, 20, 0, 0), chest=(24, 0, 0), head=(-6, 0, 0))
    v.key(100, "inout", hips=(0, -1.02, 0.22, -4, 0, 0), chest=(-24, 0, 0), head=(-20, 0, 0), right=down["right"], left=down["left"])
    v.key(114, "inout", **{**down, "chest": (-28, 4, 3), "head": (-24, 6, 6)})
    v.key(127, "inout", chest=(-22, 4, 3), head=(-18, 6, 6))
    v.key(140, "inout", **{**down, "chest": (-26, 4, 3), "head": (-24, 6, 8)})
    for f in (46, 50, 80, 86, 114):
        v.key(f, "inout", right_foot=down["right_foot"], left_foot=down["left_foot"])

    p.go((0, 0, 0, -5.2), (12, 0, 0, -4.9), (22, 0, 0, -4.7), (39, 0, 4.4, -3.6), (46, 0, 1.7, -2.7), (84, 0, 1.7, -2.7), (97, 0, 3.0, -4.9), (112, 0, 0, -6.6), (140, 0, 0, -6.6))
    at = lambda x, y, z: p.spot(x, y, z)        # studs over the ground
    p.guard(0)
    a.key(0, left_bend=1, left_elbow=(-0.9, -0.55, 0.25))
    # runs in low, the last step is on its knee
    a.key(8, "out", hips=(0.1, -0.70, 0.20, -20, -26, 2), chest=(-10, -8, 2), right=((1.5, -0.7, 0.2), (0.35, -0.05, 0.93)))
    a.key(20, "inout", hips=(0, -0.80, -0.35, -24, -10, 0), chest=(-12, -16, 0), right=((1.45, -0.95, 0.15), (0.45, -0.02, 0.89)), left=((-1.2, -0.6, -1.3), (0, 0.1, -1)), grip=0)
    a.key(8, right_foot=(0.7, 0.2, 0.2, -20, 10))
    a.key(20, left_foot=(-0.45, -1.05, 0.12, 0, 0), right_foot=(0.6, 0.3, 0.1, -10, 40))
    a.key(26, "out", hips=(0, 1.1, -1.0, -8, 0, 0), chest=(4, -6, 0), left_foot=(-0.4, -0.95, 0.3, 0, 40), right_foot=(0.45, -1.9, 2.3, 0, 0))
    a.key(27, "inout", right=((1.0, 2.2, -1.6), (0.0, 0.35, -0.94)), left=((-0.9, 1.9, -1.9), (0, 0.2, -1)))
    a.key(37, "out", hips=(0, 4.7, -1.7, 18, 0, 0), chest=(20, 0, 0), head=(-22, 0, 0), right=((0.45, 6.9, -2.2), (0.0, 0.62, 0.78)), grip=1)
    a.key(38, "inout", left_foot=(-0.6, -0.7, 3.0, 0, 20), right_foot=(0.55, -1.4, 4.4, 0, 0))
    a.key(41, "linear", hips=(0, 4.75, -1.8, 21, 0, 0), chest=(23, 0, 0), right=((0.40, 7.0, -2.2), (0.0, 0.50, 0.86)))
    # both feet land on its thigh and hip as the point goes in
    a.key(46, "in", hips=(0.05, 1.95, -2.05, -22, 4, 0), chest=(-12, 2, 0), head=(6, 0, 0), left_foot=(-0.85, -2.95, 2.55, 14, 0), right_foot=(0.80, -2.75, 2.65, -14, 0))
    p.stab([(46, (-0.16, -0.60, -0.78), 3.1), (50, (-0.18, -0.62, -0.76), 2.75), (62, (-0.08, -0.65, -0.75), 2.95, 14), (72, (-0.24, -0.62, -0.75), 2.75, -14), (80, (-0.14, -0.58, -0.80), 2.85)])
    a.key(50, "out", hips=(0, 1.75, -2.1, -30, 4, 0), chest=(-20, 2, 0))
    a.key(62, "inout", hips=(0.06, 1.88, -2.1, -26, -6, 3), chest=(-18, -6, 3))
    a.key(72, "inout", hips=(-0.06, 1.72, -2.1, -31, 8, -3), chest=(-20, 8, -3))
    a.key(80, "inout", hips=(0, 1.65, -2.0, -30, -4, 0), chest=(-20, -4, 0))
    a.key(80, left_foot=(-0.85, -2.95, 2.55, 14, 0), right_foot=(0.80, -2.75, 2.65, -14, 0))
    # kicks off, the blade comes out with him
    a.key(85, "in", hips=(0, 2.9, -1.5, 10, 14, 0), chest=(10, 18, 0), head=(4, 0, 0), right=((-0.35, 4.6, -2.6), (-0.25, 0.60, -0.76)))
    a.key(86, "linear", left_foot=(-0.75, -2.75, 2.65, 10, 20), right_foot=(0.75, -2.55, 2.75, -10, 20))
    a.key(94, "out", hips=(0, 3.9, 0.0, 34, 20, 0), chest=(18, 10, 0), head=(-18, 0, 0), right=((0.4, 6.3, -0.1), (0.1, 0.75, 0.66)), left_foot=(-0.55, -1.2, 3.3, 0, 10), right_foot=(0.6, -1.7, 3.0, 0, 10))
    a.key(108, "in", hips=(0, -0.30, 1.15, -12, -20, 0), chest=(0, -10, 0), head=(0, 0, 0), right=((1.7, 0.4, 0.8), (0.75, -0.10, 0.65)), grip=0.2)
    a.key(106, "in", left_foot=(-0.65, 0.55, 0, 0, 0))
    a.key(108, "in", right_foot=(0.85, 2.05, 0, -36, 12))
    a.key(113, "out", hips=(0.05, -1.0, 1.35, -22, -34, 2), chest=(-10, -18, 3), right=((1.65, -0.85, 1.35), (0.66, -0.12, 0.74)), left=((-1.3, -1.0, 0.1), (0.1, -0.1, -1)), grip=0)
    a.key(122, "inout", hips=(0.05, -0.85, 1.40, -18, -34, 2), chest=(-10, -14, 3))
    p.guard(140, "inout")
    a.key(107, left_foot=(-0.65, 0.65, 0, 2, 0))
    a.info["ground"] = "none"
    a.plant("left", 107, 140).plant("right", 110, 140)
    a.within_reach(0.97)
    return p


def giant():
    """it strikes at him and gives him a bridge: up the arm, off the elbow, and the blade through the open gate to the hilt"""
    p = Pair("cindren", "giant", "greatsword", "thorn_golem", 3.6, dict(meet=12, contact=44, hold=78, cut=83, free=112, length=142), both=True, blows=(0.5, 0.5))
    v, a = p.victim, p.a
    v.key(0, **STONE)
    # the left fist comes down on the spot where he stood
    v.key(7, "out", hips=(.05, -1.00, .30, 2, 10, -3), chest=(-4, 14, -4), head=(4, -6, 0), left=((-2.10, .55, -1.00), (-.1, .8, -.6)))
    v.key(14, "in", hips=(0, -1.08, .22, -18, -8, 3), chest=(-28, -14, 6), head=(16, 8, 0), left=((-1.35, -2.62, -1.95), (0, 0, -1), (0, -1, -.1)))
    v.key(27, "inout", hips=(0, -1.07, .23, -17, -8, 3), chest=(-26, -14, 6), head=(20, 14, 0), left=((-1.35, -2.62, -1.95), (0, 0, -1), (0, -1, -.1)))
    v.key(37, "inout", hips=(0, -1.02, .30, -6, -4, 0), chest=(-10, -6, 0), head=(26, 4, 0), left=((-1.90, -2.20, -1.45), (-.1, -.2, -1)))
    v.key(44, "linear", hips=(0, -1.00, .32, 0, 0, 0), chest=(-4, 0, 0), head=(20, 0, 0))
    v.key(50, "out", hips=(0, -.92, .46, 12, 0, 0), chest=(8, 0, 0), head=(30, 0, 6), right=((2.45, -.55, -.50), (.7, .3, -.6)), left=((-2.40, -.30, -.80), (-.6, .4, -.6)))
    v.key(61, "inout", hips=(.03, -.96, .42, 9, 3, 2), chest=(4, 4, 4), head=(20, 8, 6))
    v.key(70, "inout", hips=(-.03, -.92, .46, 12, -3, -2), chest=(8, -4, -4), head=(28, -8, -4))
    v.key(78, "inout", hips=(0, -.95, .42, 9, 0, 0), chest=(4, 0, 0), head=(20, 0, 0), right=((2.30, -.90, -.60), (.6, .1, -.7)), left=((-2.25, -.75, -.90), (-.5, .2, -.7)))
    v.key(84, "expo", hips=(0, -.86, .54, 17, 0, 0), chest=(16, 0, 0), head=(26, 0, 0), right=((2.60, -.20, -.10), (.8, .3, -.4)), left=((-2.60, .0, -.40), (-.7, .4, -.4)))
    v.key(108, "in", **STONE_BEATEN)
    v.key(116, "out", chest=(-28, -4, 5), head=(-24, 6, 10))
    v.key(142, "inout", **STONE_BEATEN)
    gate(v, (0, 24, 17), (42, 24, 17), (46, 112, 106, "out"), (54, 96, 92), (78, 100, 96), (84, 124, 118, "out"), (112, 40, 34, "in"), (120, 52, 44), (142, 48, 40))
    heartbeat(v, (0, .4, 0), (20, .8, 6), (44, 1, 0), (47, 2, 30), (56, 1, -14), (66, 1.6, 20), (78, 1, 0), (84, 2.4, -30), (100, .3, 0), (142, 0, 0))
    jaw(v, (0, -4), (8, -26), (16, -8), (44, -10), (49, -44), (61, -20), (70, -36), (78, -16), (85, -46), (112, -14), (142, -20))

    p.go((0, 0, 0, -8.6), (12, -1.2, 0, -8.0), (20, -3.1, 0.8, -6.1), (28, -3.4, 2.8, -5.2), (36, -1.6, 5.0, -5.4), (44, 0, 3.4, -4.6), (82, 0, 3.4, -4.6), (98, 0, 3.0, -6.6), (112, 0, 0, -8.6), (142, 0, 0, -8.6))
    at = p.spot
    fist, elbow = p.on(20, "LeftHand", -3.7, -5.4), p.on(24, "LeftLowerArm", -4.4, -3.6)
    p.guard(0)
    a.key(0, left_bend=1, left_elbow=(-0.9, -0.55, 0.25))
    a.key(8, "out", hips=(*at(-0.9, 2.2, -8.5), -18, -30, -6), chest=(-10, -10, -4), right=((*at(-2.2, 2.2, -8.6),), (0.35, -0.05, 0.93)))
    a.key(16, "linear", hips=(*at(-2.9, 2.7, -7.2), -26, -10, 0), chest=(-10, -10, 0), head=(20, 0, 0), right=((*at(-4.2, 2.3, -7.4),), (0.35, -0.10, 0.93)), left=((*at(-1.7, 2.9, -6.0),), (0, 0.1, -1)), grip=0)
    a.key(8, right_foot=(*[at(-1.8, 0, -8.6)[i] for i in (0, 2)], 0, -20, 10))
    a.key(14, right_foot=(*[at(-1.8, 0, -8.6)[i] for i in (0, 2)], 0, -20, 45))
    a.key(12, left_foot=(*[at(-2.3, 0, -9.0)[i] for i in (0, 2)], 0, 0, 40))
    p.tread("left", 17, 22, fist, heel=10)
    p.tread("right", 23, 27, elbow, heel=15)
    a.key(21, "linear", hips=(*at(-3.4, 4.6, -5.3), -24, 4, 2), chest=(-10, 4, 0), right=((*at(-4.8, 4.2, -6.2),), (0.3, -0.2, 0.93)))
    a.key(27, "linear", hips=(*at(-3.9, 6.6, -4.3), -10, 0, 0), chest=(4, 0, 0), right=((*at(-4.2, 8.6, -4.8),), (0.1, 0.4, 0.9)), left=((*at(-2.6, 8.2, -5.2),), (0, 0.4, -0.9)))
    a.key(36, "out", hips=(*at(-1.4, 9.6, -5.0), 18, -4, 0), chest=(20, 0, 0), head=(-20, 0, 0), right=((*at(-1.0, 12.0, -4.6),), (0.0, 0.62, 0.78)), grip=1)
    a.key(30, ride=0).key(35, ride=1, right_foot=(0.55, 0.9, 0.7, 0, 40), left_foot=(-0.45, 0.2, 0.4, 0, 30))
    p.stab([(44, (0.0, -0.42, -0.90), 3.6), (50, (0.0, -0.36, -0.93), 3.1), (61, (0.05, -0.30, -0.95), 3.3, 8), (70, (-0.05, -0.34, -0.93), 3.05, -8), (78, (0.0, -0.32, -0.94), 3.2)])
    p.behind(44, (-24, 4, 0), (-14, 2, 0), (0.05, -0.55, -1.25), "in", head=(8, 0, 0))
    p.behind(50, (-34, 4, 0), (-20, 2, 0), (0.05, -0.55, -1.25), "out")
    p.behind(61, (-26, -6, 3), (-16, -6, 3), (0.05, -0.60, -1.15))
    p.behind(70, (-34, 8, -3), (-20, 8, -3), (0.05, -0.55, -1.22))
    p.behind(78, (-28, -4, 0), (-18, -4, 0), (0.05, -0.60, -1.15))
    a.key(44, "in", right_foot=(0.85, -0.9, 1.0, -10, 0), left_foot=(-0.75, 0.2, 0.7, 10, 20))
    a.key(83, "in", hips=(*at(0, 7.6, -5.4), 12, 14, 0), chest=(10, 18, 0), head=(4, 0, 0), right=((*at(0.3, 9.2, -5.6),), (-0.25, 0.60, -0.76)))
    a.key(93, "out", hips=(*at(0, 8.4, -6.6), 110, 0, 0), chest=(12, 0, 0), right=((*at(-0.3, 9.4, -8.0),), (0.1, -0.3, 0.95)), right_foot=(0.55, 0.9, 1.2, 0, 40), left_foot=(-0.55, 0.7, 1.2, 0, 40))
    a.key(108, "in", hips=(*at(0, 2.7, -8.4), 346, -20, 0), chest=(-4, -10, 0), head=(6, 0, 0), right=((*at(-1.7, 3.2, -8.8),), (0.75, -0.10, 0.65)), grip=0.2, gaze=0)
    a.key(105, ride=1).key(109, ride=0)
    a.key(114, "out", hips=(*at(0, 2.2, -8.5), 336, -34, 2), chest=(-10, -18, 3), right=((*at(-1.65, 1.9, -8.2),), (0.66, -0.12, 0.74)), left=((*at(1.3, 1.7, -9.0),), (0.1, -0.1, -1)), grip=0)
    p.settle(109, 109, flips=1)
    a.key(44, gaze=0).key(142, gaze=1)
    a.info["ground"] = "none"
    a.plant("right", 8, 14)
    a.within_reach(0.97)
    return p
