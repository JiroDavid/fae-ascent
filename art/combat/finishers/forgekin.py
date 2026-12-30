"""Forgekin, war hammer: a finisher is a job. Mint it, forge it, jack it up."""
from math import cos, radians, sin

from pairlib import BEATEN, KNEEL, SHUT, STONE, STONE_BEATEN, WIDE, Pair, eyes, gate, heartbeat, jaw, lands


def slow(p, after, by):
    """p.late for a scene that also places him with behind(): the hammer needs a longer pull back than these beats had."""
    p.late(after, by)
    behind = p.behind

    def later(frame, *args, **more):
        p._real = True
        behind(frame + by if frame > after else frame, *args, **more)
        p._real = False
        return p
    p.behind = later
    return p


def small():
    """struck flat like a coin, turned under the hammer until the stamp takes, flipped"""
    p = Pair("forgekin", "small", "hammer", "slime", 2.6, dict(meet=9, contact=20, hold=48, cut=52, free=66, length=96), both=True)
    slow(p, 10, 4)
    v, a = p.victim, p.a
    p.aside(boar=(95, 1.2), wolf=(95, 1.1), spitter=(80, 1.1))
    # the face of the hammer lies on it. A thick body keeps him upright, on the flat slime he bends down
    p.rest = {"slime": 1.95, "wolf": 2.9, "boar": 2.85, "spitter": 2.25}[p.guest]
    low = 0.6 if p.guest == "slime" else 0.1

    def bow(x, y, z, pitch, yaw, roll):
        return (x, y * (.35 + .65 * low), z, pitch * (.45 + .55 * low), yaw, roll)

    def bend(pitch, yaw, roll):
        return (pitch * (.3 + .7 * low), yaw, roll)

    def press(f, ease, turn, chest, down, up={"slime": .3, "spitter": .6}.get(p.guest, .3)):
        p.behind(f, bow(0, 0, 0, *turn)[3:], chest, (-.12, up - .1 * down, -1.32 + .25 * abs(up)), ease)

    def flat(y, z):
        return (y * .65 if p.guest == "slime" else {"wolf": .04, "boar": .32, "spitter": .35}[p.guest] + (y + .58) * .5), z
    v.key(0, size=(1, 1, 1), at=(0, 0, 0), Root=(0, 0, 0), Top=(0, 0, 0))
    v.key(10, "inout", size=(0.93, 1.15, 0.93), Root=(4, 0, 0), Top=(12, 0, 0))
    v.key(13, "inout", size=(0.93, 1.15, 0.93), Root=(4, 0, 0), Top=(12, 0, 0))
    v.key(16, "linear", size=(1.25, 0.50, 1.25), Root=(0, 0, 0), Top=(0, 0, 0))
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
    a.key(0, left_bend=1, right_bend=1, left_elbow=(-0.9, -0.55, 0.25))
    a.key(9, "out", hips=(0.05, 0.10, 0.35, 12, -16, 2), chest=(18, -10, 2), head=(-14, 0, 0), right=((0.55, 2.0, -0.85), (-0.04, 0.62, 0.78)), grip=1)
    a.key(12, "linear", hips=(0.05, 0.25, 0.25, 14, -16, 2), chest=(20, -10, 2), right=((0.5, 2.15, -0.80), (-0.04, 0.52, 0.85)))
    a.key(9, left_foot=(-0.7, -0.75, 0.3, 6), right_foot=(0.95, 0.55, 0, -40, 24))
    a.key(16, "in", left_foot=(-0.75, -0.95, 0, 8))
    # the head lies on it; the hands walk round the haft so the stamp turns
    p.stab([(f, (x - .2, *flat(y, -.8)), d, twist * .35) for f, x, y, d, twist in ((16, -.04, -.52, 3.95, 0), (18, -.03, -.60, 3.9, 0), (23, .08, -.58, 3.9, 12), (29, .12, -.60, 3.85, 20), (35, .08, -.58, 3.9, 12), (41, .02, -.60, 3.85, 2), (44, .02, -.58, 3.9, 0))])
    press(16, "linear", (-14, 4, 0), bend(-8, 2, 0), 0, .3 if p.guest == "slime" else .5)
    press(18, "out", (-30, 4, 0), bend(-18, 2, 0), 1)
    press(23, "inout", (-24, -12, 4), bend(-12, -12, 4), 0)
    press(29, "in", (-30, -18, 5), bend(-18, -14, 4), 1)
    press(35, "inout", (-24, 8, -2), bend(-12, 8, -2), 0)
    press(41, "in", (-30, 14, -3), bend(-18, 10, -3), 1)
    press(44, "inout", (-29, 18, -3), bend(-18, 12, -3), 0)
    # knocked up by the rim, thumb up after it
    a.key(52, right_bend=1).key(60, right_bend=0)
    a.key(48, "inout", hips=(0, -0.42, -0.30, 0, 6, 0), chest=(6, -4, 0), head=(16, 0, 0))
    a.key(48, "in", right=((0.45 if p.guest == "spitter" else 0.75, 1.25, -1.75), (0.08, 0.72, -0.69), (0, -0.69, -0.72)))
    a.key(56, "out", hips=(0.06, -0.12, -0.10, 10, -22, 2), chest=(14, -16, 3), head=(26, 10, 0), right=((1.35, 1.5, -0.55), (0.42, 0.66, 0.62)), grip=0.1)
    a.key(60, "out", left=((-0.95, 1.35, -1.45), (-0.1, 0.75, -0.65), (0.8, 0.1, -0.5)), grip=0)
    a.key(72, "inout", hips=(0.08, -0.25, 0, 5, -24, 3), chest=(6, 2, 4), head=(6, 0, 0), left=((-1.05, 0.9, -1.45), (-0.1, 0.4, -0.9), (0.8, -0.1, -0.5)))
    a.key(62, left_foot=(-0.75, -0.95, 0, 8), right_foot=(0.95, 0.55, 0, -40, 24))
    a.key(73, left_foot=(-0.8, -0.55, 0, 12))
    p.guard(92, "inout")
    a.plant("right", 0, 92).plant("left", 16, 62).plant("left", 73, 92)
    a.within_reach(0.97)
    return p


def big():
    """hammered onto its back, held on the anvil with a boot, and the piston in the haft goes off"""
    p = Pair("forgekin", "big", "hammer", "oni", 2.6, dict(meet=11, contact=21, hold=53, cut=56, free=71, length=113), both=True)
    slow(p, 12, 3)
    v, a = p.victim, p.a
    v.lies = True
    p.rest = 2.6 if p.made == "wendigo" else 2.35                # the face of the hammer on its chest
    back = 44 if p.made == "wendigo" else 26        # a long jaw has to get out of the way of it
    v.guard(0)
    v.guard(12)
    v.key(18, "inout", hips=(0.04, -0.20, 0.10, 4, -6, 0), chest=(4, 0, 0), head=(back, 0, 0))
    v.key(17, "inout", left=((-1.35, 0.6, -1.2), (0.2, 0.8, -0.6)))
    v.key(21, "linear", hips=(0, -0.75, -0.10, 36, 0, 0), chest=(-26, 0, 0), head=(back, 0, 0), ride=0.5, gaze=0.2)
    v.key(25, "linear", hips=(0, -1.18, -0.80, 84, 0, 0), chest=(-14, 0, 0), head=(30, 0, 0), ride=1, gaze=0, right_foot=(1.0, -1.0, 0.55, -30, 10), left_foot=(-0.95, -0.95, 0.5, 26, 10))
    v.key(26, "out", right=((2.3, 0.9, -0.6), (0.9, 0.3, -0.1), "hips"), left=((-2.2, 1.0, -0.7), (-0.6, 0.7, -0.3), "hips"))
    v.key(30, "out", hips=(0, -1.12, -0.86, 88, 0, 0), chest=(-2, 0, 0), head=(4, 0, 0))
    v.key(38, "inout", hips=(0, -1.20, -0.86, 86, 0, 1), chest=(-14, 0, 2), head=(8, 6, 0), right=((2.2, 0.3, -0.7), (0.85, 0.3, -0.3), "hips"), left=((-2.0, 0.6, -1.0), (0.1, 0.8, -0.6), "hips"))
    v.key(44, "inout", hips=(0, -1.16, -0.86, 88, 0, -1), chest=(-6, 0, -2), head=(4, -6, 0), left=((-1.7, 0.5, -1.25), (0.4, 0.6, -0.6), "hips"))
    v.key(50, "inout", hips=(0, -1.20, -0.86, 86, 0, 0), chest=(-12, 0, 0), head=(6, 0, 0))
    # driven into the ground and thrown back by it
    v.key(53, "linear", hips=(0, -1.26, -0.78, 86, 0, 0), chest=(-22, 0, 0), head=(12, 0, 0))
    v.key(62, "out", hips=(0, -0.10, -0.40, 98, 4, 2), chest=(26, 0, 0), head=(20, 0, 0), right=((2.35, 0.8, 0.0), (0.9, 0.3, 0.2), "hips"), left=((-2.3, 0.9, 0.0), (-0.8, 0.5, 0.2), "hips"), right_foot=(0.9, -0.1, 0.1, -26, 0), left_foot=(-0.85, 0.1, 0, 24, 0))
    lands(v, 73, 0, -0.35, 4, up=0.8)
    v.key(110, "linear", hips=(0, -1.22, -0.15, 86, 4, 0))
    jaw(v, (0, -2), (17, -14), (20, -36), (30, -30), (38, -14), (44, -28), (50, -16), (54, -40), (73, -14), (110, -24))

    if p.made == "wendigo":        # its long skull is out of the way before the blow comes
        for f, turn in ((8, (30, 0, 0)), (12, (44, 0, 0))):
            v.key(f, "inout", head=turn)
        for f in (25, 38, 50):
            v.key(f, right_foot=(1.6, -0.8, 0.3, -40, 10), left_foot=(-1.5, -0.6, 0.3, 40, 10))
        for f, lift in ((0, 0), (18, 0), (24, 60), (54, 60), (64, 0)):
            v.extra("Flap", f, (lift, 0, 0))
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
    a.key(18, "in", right_foot=(0.95, 0.35, 0, -36, 16), left_foot=(-0.75, -1.1, 0, 10, 0))
    a.key(17, "linear", hips=(0, -0.05, -0.25, -6, 2, 0), chest=(4, 0, 0))
    p.stab([(18, (-0.12, 0.66, -0.75), 3.9), (21, (-0.14, 0.50, -0.86), 4.1), (25, (-0.18, 0.22, -0.96), 4.5), (31, (-0.18, 0.12, -0.98), 4.5, 3), (38, (-0.22, 0.17, -0.96), 4.45, -2), (44, (-0.18, 0.11, -0.98), 4.5, 3), (50, (-0.21, 0.16, -0.96), 4.45)])
    p.behind(18, (-14, 6, 0), (-4, 4, 0), (-.15, .6, -1.0), "linear", head=(4, 0, 0))
    p.behind(25, (-24, 8, 0), (-12, 6, 0), (-.15, .6, -1.0), "inout")
    a.key(27, left_foot=(-0.75, -1.1, 0, 10, 0))
    a.key(35, left_foot=(-0.42, -2.85, 1.75, 8, 0))
    a.key(27, right_foot=(0.95, 0.35, 0, -36, 30))
    p.behind(31, (-16, 4, 0), (-10, 0, 0), (-.15, .6, -1.0), "inout")
    p.behind(38, (-22, 0, 0), (-14, -4, 0), (-.15, .6, -1.0), "inout")
    a.key(28, right_foot=(0.95, 0.35, 0, -36, 30))
    a.key(33, right_foot=(0.9, -0.85, 0, -34, 18))
    # the free hand finds the cord, tight, and pulls
    a.key(36, "inout", grip=1)
    a.key(41, "inout", grip=0, left=((-1.05, 0.2, -2.75), (0.4, -0.5, -0.8), (-0.5, 0.6, -0.6)))
    p.behind(44, (-18, -8, 1), (-12, -10, 0), (-.15, .6, -1.0), "inout")
    a.key(48, "linear", left=((-1.1, 0.25, -2.70), (0.4, -0.45, -0.8), (-0.5, 0.6, -0.6)))
    p.behind(50, (-18, 4, 0), (-10, 10, 0), (-.15, .6, -1.0), "in", left=((-1.75, 0.75, -1.2), (-0.1, 0.1, -1), (-0.5, 0.6, -0.2)))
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
    p = Pair("forgekin", "boss", "hammer", "bramble_witch", 3.6, dict(meet=12, contact=30, hold=65, cut=69, free=94, length=130), both=False, blows=(0.5, 0.5))
    slow(p, 13, 8)
    v, a = p.victim, p.a
    v.guard(0)
    v.key(0, **KNEEL)
    v.key(22, "inout", **{**KNEEL, "chest": (-8, 2, 2), "head": (6, 0, 2)})
    v.key(25, "out", hips=(0, -0.92, 0.30, 6, 0, 0), chest=(-26, 0, 0), head=(-30, 0, 4))
    left, right = ((-1.8, -0.2, -1.3), (0.1, 0.2, -1)), ((2.05, -0.5, -0.9), (0.7, 0.1, -0.6))
    v.key(27, "out", left=left, right=right)
    # three teeth: up, and a little back down each time
    for f, up, lean in ((33, 0, 0), (36, 0.30, 5), (43, 0.24, 4), (46, 0.56, 10), (53, 0.50, 9), (56, 0.78, 11)):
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
    p.rest = 0.55        # the head of the hammer stays under her breastbone, not in it
    p.stab([(22, (-0.16, 0.42, -0.90), 5.6), (27, (-0.18, 0.49, -0.86), 5.65), (33, (-0.18, 0.49, -0.87), 5.6), (36, (-0.17, 0.57, -0.82), 5.6), (43, (-0.17, 0.54, -0.84), 5.55), (46, (-0.16, 0.62, -0.78), 5.6), (53, (-0.16, 0.59, -0.80), 5.6), (57, (-0.15, 0.60, -0.79), 5.8)])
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


def giant():
    """he does not go up to it: the hammer takes its knee, the gate comes down to him, and he forges what is in it"""
    p = Pair("forgekin", "giant", "hammer", "thorn_golem", 3.8, dict(meet=12, contact=40, hold=74, cut=78, free=106, length=140), both=True, blows=(0.4, 0.6))
    v, a = p.victim, p.a
    LOW = dict(hips=(0, -1.12, .10, -24, -4, 2), chest=(-26, -2, 2), head=(26, 4, 2), right=((2.05, -2.62, -1.70), (0, 0, -1), (0, -1, -.1)), left=((-2.05, -2.62, -1.60), (0, 0, -1), (0, -1, -.1)))
    v.key(0, **STONE)
    v.key(14, "inout", hips=(.03, -1.04, .32, -4, -6, 2), chest=(-14, -4, 3), head=(0, 6, 4))
    # the leg goes from under it
    v.key(21, "linear", hips=(-.10, -1.02, .30, -4, 10, -8), chest=(-6, 10, -10), head=(16, -8, -8), left_foot=(-.84, -.62, 0, 12, 0))
    v.key(24, right=((2.45, -.90, -.90), (.6, .2, -.8)), left=((-2.45, -.70, -1.10), (-.5, .3, -.8)))
    v.key(27, "out", left_foot=(-1.02, .30, .10, 22, 40))
    v.key(33, "in", **LOW)
    v.key(37, "out", chest=(-22, -2, 2), head=(30, 4, 2))
    v.key(40, "linear", chest=(-22, 0, 0), hips=(0, -1.10, .10, -22, 0, 0))
    # pushed back on every stroke of the ram, and it comes again
    for f, back in ((46, 1), (53, .35), (58, 1.1), (66, .45), (71, 1.2), (74, 1.0)):
        v.key(f, "out" if back >= 1 else "inout", hips=(0, -1.10 + .03 * back, .10 + .14 * back, -22 + 7 * back, 0, 2 * back), chest=(-22 + 9 * back, 0, -3 * back), head=(28 + 6 * back, 0, 5 * back))
    v.key(74, "inout", right=LOW["right"], left=LOW["left"])
    v.key(84, "out", hips=(0, -.86, .62, 24, 0, 0), chest=(20, 0, 0), head=(30, 0, 0), right=((2.70, .30, -.10), (.8, .5, -.2)), left=((-2.70, .45, -.20), (-.8, .5, -.2)))
    v.key(108, "in", **STONE_BEATEN)
    v.key(116, "out", chest=(-27, -4, 5), head=(-22, 6, 10))
    v.key(140, "inout", **STONE_BEATEN)
    gate(v, (0, 24, 17), (21, 24, 17), (29, 70, 62, "out"), (36, 100, 94), (74, 104, 98), (79, 126, 120, "out"), (108, 36, 30, "in"), (116, 50, 42), (140, 46, 38))
    heartbeat(v, (0, .4, 0), (22, 1, 10), (40, 1, 0), (43, 2.4, 25), (53, 1, 0), (56, 2.4, -25), (66, 1, 0), (69, 2.6, 25), (78, 3, -30), (98, .3, 0), (140, 0, 0))
    jaw(v, (0, -4), (21, -30), (33, -12), (42, -40), (53, -18), (57, -40), (66, -18), (70, -42), (80, -48), (108, -14), (140, -20))

    p.go((0, 0, 0, -8.8), (12, -1.2, 0, -7.4), (26, -1.2, 0, -7.4), (36, -.1, 0, -9.0), (76, 0, 0, -8.8), (92, 0, 0, -9.4), (140, 0, 0, -9.4))
    at = p.spot
    p.guard(0)
    # wide and low against the leg
    a.key(12, "out", hips=(*at(-.9, 2.35, -7.9), 0, -58, 3), chest=(-4, -34, 2), head=(0, 60, 0), right=(at(-3.0, 2.8, -8.7), (0.75, 0.10, 0.65)), grip=1)
    a.key(10, right_foot=p.foot(-2.1, -8.2, 0, -44, 0)).key(12, left_foot=p.foot(-.5, -6.9, 0, -10, 0))
    a.key(15, "linear", hips=(*at(-.9, 2.25, -7.9), 0, -64, 3), chest=(-4, -38, 2), right=(at(-2.9, 2.7, -8.9), (0.66, 0.10, 0.74)))
    a.key(20, "linear", hips=(*at(-1.1, 2.2, -7.2), -12, 6, -2), chest=(-8, 22, 0), head=(4, -16, 0), right=(at(-1.5, 2.1, -5.8), (0.10, -0.06, -1)))
    a.key(24, "out", hips=(*at(-1.1, 2.3, -7.2), -8, 44, -4), chest=(-4, 36, 0), head=(2, -50, 0), right=(at(-.1, 2.6, -6.2), (-0.92, 0.10, -0.35)))
    a.key(20, right_foot=p.foot(-2.1, -8.2, 0, -44, 40)).key(27, left_foot=p.foot(-.5, -6.9, 0, -10, 15))
    a.key(25, right_foot=p.foot(-1.7, -8.7, .5, -36, 20)).key(32, left_foot=p.foot(.2, -7.7, .5, 0, 10))
    # out from under it, and the head of the hammer to the front
    a.key(29, right_foot=p.foot(-.95, -9.0, 0, -30, 0)).key(35, left_foot=p.foot(.6, -8.3, 0, 8, 0))
    a.key(33, "inout", hips=(*at(.1, 2.2, -9.3), 0, -34, 0), chest=(0, -20, 0), head=(8, 30, 0), right=(at(-1.0, 2.4, -8.9), (-0.10, 0.12, -1)))
    p.stab([(40, (-0.02, 0.18, -0.98), 5.35), (46, (-0.02, 0.24, -0.97), 5.05), (53, (-0.02, 0.18, -0.98), 5.3, 5), (58, (-0.02, 0.25, -0.97), 5.05), (66, (-0.02, 0.20, -0.98), 5.3, -5), (71, (-0.02, 0.26, -0.97), 5.0), (74, (-0.02, 0.24, -0.97), 5.1)])
    for f, on in ((40, 1), (46, 1), (53, 0), (58, 1), (66, 0), (71, 1), (74, 0)):
        p.behind(f, (-14 - 10 * on, -14 + 10 * on, 0), (-6 - 6 * on, -10 + 14 * on, 0), (-.35, -.50 - .1 * on, -.95 - .30 * on), "linear" if f == 40 else "out" if on else "inout", head=(16, 6, 0))
    a.key(74, left_foot=p.foot(.6, -8.3, 0, 8, 0), right_foot=p.foot(-.95, -9.0, 0, -30, 0))
    # from under the sill, straight up
    a.key(78, "linear", hips=(*at(-.1, 2.9, -8.6), 6, 12, 0), chest=(12, 14, 0), head=(18, -10, 0), right=(at(-.5, 5.0, -7.6), (0.0, 0.62, -0.78)))
    a.key(86, "out", hips=(*at(-.1, 3.0, -8.9), 14, 6, 0), chest=(20, 6, 0), head=(-6, 0, 0), right=(at(-.5, 7.4, -9.0), (0.05, 0.60, 0.80)))
    a.key(102, "inout", hips=(*at(-.1, 2.5, -9.5), -4, -30, 0), chest=(-4, -16, 0), head=(0, 30, 0), right=(at(-1.6, 3.4, -9.6), (0.40, 0.70, 0.60)))
    a.key(98, grip=1).key(112, grip=0)
    p.settle(100, 108)
    a.plant("right", 10, 20).plant("left", 12, 27).plant("right", 29, 74).plant("left", 35, 74)
    a.within_reach(0.97)
    return p
