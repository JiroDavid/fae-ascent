"""Forgekin, war hammer: a finisher is a job. Mint it, forge it, jack it up."""
from math import cos, radians, sin

from pairlib import BEATEN, KNEEL, SHUT, WIDE, Pair, eyes, jaw, lands


def small():
    """struck flat like a coin, turned under the hammer until the stamp takes, flipped"""
    p = Pair("forgekin", "small", "hammer", "slime", 2.6, dict(meet=9, contact=16, hold=44, cut=48, free=62, length=92), both=True)
    v, a = p.victim, p.a
    v.key(0, size=(1, 1, 1), at=(0, 0, 0), Root=(0, 0, 0), Top=(0, 0, 0))
    v.key(10, "inout", size=(0.93, 1.15, 0.93), Root=(4, 0, 0), Top=(12, 0, 0))
    v.key(16, "linear", size=(1.0, 0.96, 1.0), Root=(0, 0, 0), Top=(0, 0, 0))
    v.key(18, "out", size=(1.62, 0.26, 1.62), at=(0, 0, 0))
    v.key(23, "inout", size=(1.46, 0.40, 1.46), at=(0, 0, 0))
    v.key(29, "in", size=(1.66, 0.24, 1.66), at=(0, 0, 0))
    v.key(35, "inout", size=(1.52, 0.35, 1.52), at=(0, 0, 0))
    v.key(41, "in", size=(1.70, 0.22, 1.70), at=(0, 0, 0))
    v.key(44, "linear", size=(1.68, 0.23, 1.68), at=(0, 0, 0), Root=(0, 0, 0), spin=(0, 0, 0))
    # a coin turns over its edge, twice
    v.key(48, "in", size=(1.45, 0.42, 1.45), at=(0, 1.2, 0.3), Root=(70, 0, 0))
    v.key(45, "linear", spin=(1, 0, 0))
    v.key(60, "out", size=(1.38, 0.46, 1.38), at=(0.1, 4.6, 1.1), Root=(400, 0, 6))
    v.key(74, "in", size=(1.38, 0.46, 1.38), at=(0.2, 0.25, 2.0), Root=(720, 0, 0))
    v.key(77, "out", size=(1.62, 0.28, 1.62), at=(0.2, 0, 2.05))
    v.key(82, "inout", size=(1.40, 0.44, 1.40))
    v.key(92, "inout", size=(1.50, 0.36, 1.50), at=(0.2, 0, 2.05), Root=(720, 0, 0), Top=(0, 0, 0))
    eyes(v, (0, (0, 0, 0)), (10, WIDE), (15, WIDE), (17, SHUT), (50, SHUT), (56, WIDE), (72, WIDE), (76, SHUT), (92, SHUT))

    p.guard(0)
    a.key(0, left_bend=1, left_elbow=(-0.9, -0.55, 0.25))
    a.key(9, "out", hips=(0.05, 0.10, 0.35, 12, -16, 2), chest=(18, -10, 2), head=(-14, 0, 0), right=((0.55, 2.0, -0.85), (-0.04, 0.62, 0.78)), grip=1)
    a.key(12, "linear", hips=(0.05, 0.25, 0.25, 14, -16, 2), chest=(20, -10, 2), right=((0.5, 2.15, -0.80), (-0.04, 0.52, 0.85)))
    a.key(9, left_foot=(-0.7, -0.75, 0.3, 6), right_foot=(0.95, 0.55, 0, -40, 24))
    a.key(16, "in", left_foot=(-0.75, -1.35, 0, 8))
    a.key(15, "linear", hips=(0, -0.40, -0.30, -12, 0, 0), chest=(-4, 0, 0))
    a.key(16, "linear", hips=(0, -0.66, -0.45, -22, 4, 0), chest=(-12, 2, 0), head=(6, 0, 0))
    # the head lies on it; the hands walk round the haft so the stamp turns
    p.stab([(16, (-0.04, -0.58, -0.81), 3.9), (18, (-0.03, -0.66, -0.75), 3.75), (23, (0.08, -0.65, -0.75), 3.8, 12), (29, (0.12, -0.66, -0.73), 3.7, 20), (35, (0.08, -0.65, -0.75), 3.8, 12), (41, (0.02, -0.66, -0.74), 3.7, 2), (44, (0.02, -0.64, -0.75), 3.7, 0)])
    a.key(18, "out", hips=(0, -0.95, -0.55, -30, 4, 0), chest=(-18, 2, 0))
    a.key(23, "inout", hips=(0.16, -0.66, -0.50, -24, -12, 4), chest=(-12, -12, 4))
    a.key(29, "in", hips=(0.20, -0.95, -0.55, -30, -18, 5), chest=(-18, -14, 4))
    a.key(35, "inout", hips=(-0.08, -0.66, -0.50, -24, 8, -2), chest=(-12, 8, -2))
    a.key(41, "in", hips=(-0.08, -0.95, -0.55, -30, 14, -3), chest=(-18, 10, -3))
    a.key(44, "inout", hips=(-0.08, -0.92, -0.42, -29, 18, -3), chest=(-18, 12, -3))
    # knocked up by the rim, thumb up after it
    a.key(48, "in", hips=(0, -0.30, -0.35, 4, 0, 0), chest=(8, -6, 0), head=(16, 0, 0), right=((0.45, 1.25, -1.75), (0.08, 0.72, -0.69)))
    a.key(56, "out", hips=(0.06, -0.12, -0.10, 10, -22, 2), chest=(14, -16, 3), head=(26, 10, 0), right=((1.35, 1.5, -0.55), (0.42, 0.66, 0.62)), grip=0.1)
    a.key(60, "out", left=((-0.95, 1.35, -1.45), (-0.1, 0.75, -0.65), (0.8, 0.1, -0.5)), grip=0)
    a.key(72, "inout", hips=(0.08, -0.25, 0, 5, -24, 3), chest=(6, 2, 4), head=(6, 0, 0), left=((-1.05, 0.9, -1.45), (-0.1, 0.4, -0.9), (0.8, -0.1, -0.5)))
    a.key(62, left_foot=(-0.75, -1.35, 0, 8), right_foot=(0.95, 0.55, 0, -40, 24))
    a.key(73, left_foot=(-0.8, -0.55, 0, 12))
    p.guard(92, "inout")
    a.plant("right", 0, 92).plant("left", 16, 62).plant("left", 73, 92)
    a.within_reach(0.97)
    return p


def big():
    """hammered onto its back, held on the anvil with a boot, and the piston in the haft goes off"""
    p = Pair("forgekin", "big", "hammer", "oni", 2.6, dict(meet=11, contact=18, hold=50, cut=53, free=70, length=110), both=True)
    v, a = p.victim, p.a
    v.lies = True
    v.guard(0)
    v.guard(12)
    v.key(18, "inout", hips=(0.04, -0.20, 0.10, 2, -6, 0), chest=(2, 0, 0), head=(14, 0, 0))
    v.key(17, "inout", left=((-1.35, 0.6, -1.2), (0.2, 0.8, -0.6)))
    v.key(21, "linear", hips=(0, -0.75, -0.10, 36, 0, 0), chest=(-34, 0, 0), head=(-30, 0, 0), ride=0.5, gaze=0.2)
    v.key(25, "linear", hips=(0, -1.18, -0.80, 84, 0, 0), chest=(-20, 0, 0), head=(-4, 0, 0), ride=1, gaze=0, right_foot=(1.0, -1.0, 0.55, -30, 10), left_foot=(-0.95, -0.95, 0.5, 26, 10))
    v.key(26, "out", right=((2.3, 0.9, -0.6), (0.9, 0.3, -0.1), "hips"), left=((-2.2, 1.0, -0.7), (-0.6, 0.7, -0.3), "hips"))
    v.key(30, "out", hips=(0, -1.12, -0.86, 88, 0, 0), chest=(-2, 0, 0), head=(-30, 0, 0))
    v.key(38, "inout", hips=(0, -1.20, -0.86, 86, 0, 1), chest=(-14, 0, 2), head=(-16, 6, 0), right=((2.2, 0.3, -0.7), (0.85, 0.3, -0.3), "hips"), left=((-2.0, 0.6, -1.0), (0.1, 0.8, -0.6), "hips"))
    v.key(44, "inout", hips=(0, -1.16, -0.86, 88, 0, -1), chest=(-6, 0, -2), head=(-26, -6, 0), left=((-1.7, 0.5, -1.25), (0.4, 0.6, -0.6), "hips"))
    v.key(50, "inout", hips=(0, -1.20, -0.86, 86, 0, 0), chest=(-12, 0, 0), head=(-18, 0, 0))
    # driven into the ground and thrown back by it
    v.key(53, "linear", hips=(0, -1.26, -0.78, 86, 0, 0), chest=(-22, 0, 0), head=(12, 0, 0))
    v.key(62, "out", hips=(0, -0.10, -0.40, 98, 4, 2), chest=(26, 0, 0), head=(20, 0, 0), right=((2.35, 0.8, 0.0), (0.9, 0.3, 0.2), "hips"), left=((-2.3, 0.9, 0.0), (-0.8, 0.5, 0.2), "hips"), right_foot=(0.9, -0.1, 0.1, -26, 0), left_foot=(-0.85, 0.1, 0, 24, 0))
    lands(v, 73, 0, -0.35, 4, up=0.8)
    v.key(110, "linear", hips=(0, -1.22, -0.15, 86, 4, 0))
    jaw(v, (0, -2), (17, -14), (20, -36), (30, -30), (38, -14), (44, -28), (50, -16), (54, -40), (73, -14), (110, -24))

    p.guard(0)
    a.key(0, right_bend=1, left_bend=1, left_elbow=(-0.9, -0.1, -0.4))
    a.key(18, left_elbow=(-0.9, -0.1, -0.4))
    a.key(26, left_elbow=(-0.9, -0.5, 0.2))
    # hauled up behind the head, both feet leave the floor with it
    a.key(5, "out", hips=(0.1, -0.70, 0.25, -6, -30, 3), chest=(-6, -14, 4), right=((1.35, 0.0, -0.1), (0.55, 0.30, 0.78)), grip=0.5)
    a.key(12, "out", hips=(0.05, 0.75, -0.10, 16, -14, 2), chest=(22, -8, 2), head=(-16, 0, 0), right=((0.55, 2.75, -1.0), (-0.04, 0.55, 0.83), (0, 0.83, -0.55)), grip=1)
    a.key(14, "linear", hips=(0.05, 0.85, -0.25, 18, -14, 2), chest=(24, -8, 2), right=((0.5, 2.9, -1.0), (-0.04, 0.42, 0.90), (0, 0.9, -0.42)))
    # the head of the hammer comes over the top, as many degrees in every frame
    for f, up, at in ((15, 122, (0.45, 3.0, -1.35)), (16, 86, (0.35, 2.85, -1.75)), (17, 47, (0.3, 2.4, -2.1))):
        u = radians(up)
        a.key(f, "linear", right=(at, (-0.08, sin(u), -cos(u)), (0, -cos(u), -sin(u))))
    a.key(6, right_foot=(0.95, 0.55, 0, -40, 10), left_foot=(-0.8, -0.55, 0, 12, 10))
    a.key(12, right_foot=(0.9, 0.35, 0.75, -30, 20), left_foot=(-0.7, -0.2, 1.0, 10, 10))
    a.key(18, "in", right_foot=(0.95, 0.35, 0, -36, 16), left_foot=(-0.75, -1.25, 0, 10, 0))
    a.key(17, "linear", hips=(0, -0.05, -0.25, -6, 2, 0), chest=(4, 0, 0))
    a.key(18, "linear", hips=(0, -0.30, -0.25, -14, 6, 0), chest=(-4, 4, 0), head=(4, 0, 0))
    p.stab([(18, (-0.16, 0.10, -0.98), 3.9), (21, (-0.16, 0.0, -0.99), 3.9), (25, (-0.18, -0.34, -0.93), 4.1), (31, (-0.18, -0.56, -0.81), 4.4, 6), (38, (-0.22, -0.55, -0.81), 4.2, -4), (44, (-0.18, -0.57, -0.80), 4.4, 4), (50, (-0.21, -0.55, -0.81), 4.15)])
    a.key(25, "inout", hips=(0, -0.42, -1.15, -24, 8, 0), chest=(-12, 6, 0))
    a.key(27, left_foot=(-0.75, -1.25, 0, 10, 0))
    a.key(35, left_foot=(-0.42, -2.85, 1.75, 8, 0))
    a.key(27, right_foot=(0.95, 0.35, 0, -36, 30))
    a.key(32, "inout", hips=(0.05, -0.20, -1.40, -16, 4, 0), chest=(-10, 0, 0))
    a.key(38, "inout", hips=(0, -0.34, -1.55, -22, 0, 0), chest=(-14, -4, 0))
    a.key(28, right_foot=(0.95, 0.35, 0, -36, 30))
    a.key(33, right_foot=(0.9, -0.85, 0, -34, 18))
    # the free hand finds the cord, tight, and pulls
    a.key(36, "inout", grip=1)
    a.key(41, "inout", grip=0, left=((-1.05, 0.2, -2.75), (0.4, -0.5, -0.8), (0.5, -0.6, 0.2)))
    a.key(45, "inout", hips=(0.02, -0.26, -1.50, -18, -8, 1), chest=(-12, -10, 0))
    a.key(48, "linear", left=((-1.1, 0.25, -2.70), (0.4, -0.45, -0.8), (0.5, -0.6, 0.2)))
    a.key(50, "in", hips=(0, -0.32, -1.42, -18, 4, 0), chest=(-10, 10, 0), left=((-1.75, 0.75, -1.2), (-0.1, 0.1, -1), (0.5, -0.6, 0.2)))
    a.key(53, "linear", hips=(0.05, -0.15, -1.0, 2, -10, 0), chest=(8, -14, 0), head=(4, 0, 0), right=((0.85, 1.95, -1.55), (0.12, 0.55, -0.83)), left=((-2.05, 1.0, -0.4), (-0.6, 0.4, -0.6)))
    a.key(53, left_foot=(-0.42, -2.85, 1.75, 8, 0))
    # the recoil carries the hammer up and him a step back
    a.key(62, "out", hips=(0.10, -0.25, 0.10, 14, -34, 3), chest=(16, -26, 4), head=(-4, 20, 0), right=((1.45, 1.65, 0.05), (0.38, 0.40, 0.83)), left=((-1.9, 0.6, -0.9), (-0.3, 0.2, -1)))
    a.key(62, left_foot=(-0.8, -0.95, 0, 12, 0))
    a.key(57, right_foot=(0.9, -0.85, 0, -34, 18))
    a.key(66, right_foot=(0.95, 0.55, 0, -40, 0))
    a.key(76, "inout", hips=(0.10, -0.60, 0.20, 2, -36, 3), chest=(4, -16, 4), head=(0, 12, 0), right=((1.45, 0.55, -0.2), (0.45, 0.45, 0.77)))
    a.key(80, left_foot=(-0.8, -0.95, 0, 12, 0))
    a.key(90, left_foot=(-0.8, -0.55, 0, 12, 0))
    p.guard(110, "inout")
    a.plant("right", 0, 7).plant("left", 0, 7).plant("left", 18, 27).plant("right", 18, 28).plant("right", 33, 57).plant("left", 62, 80).plant("right", 66, 110).plant("left", 90, 110)
    a.within_reach(0.97)
    return p


def boss():
    """rammed under the breastbone, the butt in the ground, and jacked up tooth by tooth until it lets go"""
    p = Pair("forgekin", "boss", "hammer", "bramble_witch", 3.6, dict(meet=12, contact=22, hold=57, cut=61, free=86, length=122), both=False, blows=(0.5, 0.5))
    v, a = p.victim, p.a
    v.guard(0)
    v.key(0, **KNEEL)
    v.key(22, "inout", **{**KNEEL, "chest": (-8, 2, 2), "head": (6, 0, 2)})
    v.key(25, "out", hips=(0, -0.92, 0.30, 6, 0, 0), chest=(-26, 0, 0), head=(-30, 0, 4))
    left, right = ((-1.8, -0.2, -1.3), (0.1, 0.2, -1)), ((2.05, -0.5, -0.9), (0.7, 0.1, -0.6))
    v.key(27, "out", left=left, right=right)
    # three teeth: up, and a little back down each time
    for f, up, lean in ((33, 0, 0), (36, 0.30, 5), (43, 0.24, 4), (46, 0.56, 10), (53, 0.50, 9), (56, 0.80, 16)):
        v.key(f, "out" if f in (36, 46, 56) else "inout", hips=(0, -0.92 + up, 0.30 - up * 0.55, 6 + lean * 0.5, 0, (f % 3 - 1) * 1.5), chest=(-10 + 2.0 * lean, 0, 0), head=(-14 + 2.6 * lean, 0, (f % 3 - 1) * 5))
    v.key(57, "linear", left=left, right=right)
    v.key(61, "in", hips=(0, 0.02, 0.10, 20, 0, 0), chest=(20, 0, 0), head=(24, 0, 0), left=((-2.1, 0.8, -0.6), (-0.5, 0.7, -0.5)), right=((2.25, 0.5, -0.4), (0.8, 0.4, -0.3)))
    v.key(72, "in", hips=(0, -0.98, 0.20, -6, 0, 0), chest=(-20, 0, 0), head=(-34, 0, 0))
    v.key(75, "out", left=KNEEL["left"], right=KNEEL["right"])
    v.key(80, "out", **{**KNEEL, "hips": (0, -1.0, 0.24, 0, -4, 2), "chest": (-32, 4, 3), "head": (-14, 6, 6)})
    v.key(122, "inout", **{**KNEEL, **BEATEN})
    for f in (57, 72):
        v.key(f, "inout", right_foot=KNEEL["right_foot"], left_foot=KNEEL["left_foot"])
    jaw(v, (0, -8), (22, -8), (25, -34), (36, -20), (46, -28), (56, -34), (62, -40), (74, -12), (122, -18))

    p.guard(0)
    a.key(0, left_bend=1, left_elbow=(-0.9, -0.55, 0.25))
    a.key(8, "out", hips=(0.15, -0.75, 0.45, -8, -46, 3), chest=(-6, -28, 3), head=(4, 10, 0), right=((1.6, -0.7, 0.75), (-0.05, 0.12, -0.99)), left=((-0.7, -0.5, -1.35), (0.2, 0, -1)))
    a.key(19, "linear", hips=(0.15, -0.80, 0.35, -10, -52, 3), chest=(-6, -32, 3), right=((1.62, -0.75, 1.1), (-0.05, 0.16, -0.98)))
    a.key(16, left_foot=(-0.8, -0.55, 0, 12, 0))
    a.key(22, "in", left_foot=(-0.75, -1.65, 0, 10, 0))
    a.key(21, "linear", hips=(0.06, -0.82, -0.15, -12, -8, 2), chest=(0, 0, 2))
    a.key(22, "linear", hips=(0.02, -0.85, -0.45, -14, 14, 0), chest=(4, 10, 0), head=(4, 0, 0))
    p.stab([(22, (-0.16, 0.42, -0.90), 5.6), (27, (-0.18, 0.50, -0.85), 5.45), (33, (-0.18, 0.52, -0.84), 5.4), (36, (-0.17, 0.60, -0.79), 5.4), (43, (-0.17, 0.59, -0.79), 5.35), (46, (-0.16, 0.67, -0.73), 5.4), (53, (-0.16, 0.66, -0.73), 5.35), (57, (-0.15, 0.73, -0.67), 5.4)])
    a.key(22, right_foot=(0.95, 0.55, 0, -40, 20))
    a.key(28, right_foot=(1.0, 0.65, 0, -40, 48))
    # the lever is his left arm: all the way up, all the way down, the whole man goes with it
    for f, top in ((29, True), (35, False), (40, True), (46, False), (51, True), (56, False)):
        p.behind(f, (-4, 14, 6) if top else (-22, -8, -6), (6, 10, 5) if top else (-12, -8, -5), (0.05, -1.10, -0.85) if top else (0.05, -0.80, -1.08), "inout", head=(10, -8, 0) if top else (4, 16, 0),
                 left=((-1.70, 2.45, -0.60), (-0.25, 0.95, -0.2), "hips") if top else ((-1.70, -1.05, -0.75), (-0.2, -0.95, -0.25), "hips"))
    # he knocks the pawl out and lets it come down
    a.key(61, "in", hips=(0.10, -0.50, -0.15, 0, -30, 3), chest=(4, -30, 4), head=(2, 16, 0), right=((1.75, 0.15, -0.35), (0.72, 0.18, -0.66)), left=((-1.7, 0.2, -1.2), (-0.3, 0.2, -1)))
    a.key(68, "out", hips=(0.2, -0.62, 0.42, 6, -58, 4), chest=(8, -34, 5), head=(0, 30, 0), right=((1.85, 0.35, 0.55), (0.62, 0.22, 0.75)))
    a.key(84, "inout", hips=(0.18, -0.60, 0.38, 2, -52, 4), chest=(4, -26, 4), head=(0, 26, 0), right=((1.8, 0.2, 0.5), (0.58, 0.26, 0.77)))
    a.key(64, left_foot=(-0.75, -1.65, 0, 10, 0))
    a.key(74, left_foot=(-0.8, -0.55, 0, 12, 0))
    a.key(86, right_foot=(1.0, 0.65, 0, -40, 48))
    a.key(96, right_foot=(0.95, 0.55, 0, -40, 0))
    p.guard(122, "inout")
    a.plant("left", 0, 16).plant("left", 22, 64).plant("right", 28, 86).plant("left", 74, 122).plant("right", 96, 122)
    a.within_reach(0.97)
    return p
