"""Terran, sword and shield: earth. He is small, he is heavier than anything he meets, and nothing goes round him."""
from pairlib import BEATEN, KNEEL, SHUT, WIDE, Pair, eyes, jaw, lands


def face(x, y, z):
    """A key for the shield hand: the shield lies across the forearm and looks where told."""
    return lambda at: (at, (1, 0, 0), (0, -z, y) if abs(y) + abs(z) else (0, -1, 0))


AHEAD, ABOVE, BELOW = face(0, 0, 1), face(0, -1, 0), face(0, 1, 0)


def small():
    """scooped up on the shield, carried over his head like a sack of stones, and put down under it"""
    p = Pair("terran", "small", "sword_shield", "slime", 2.3, dict(meet=8, contact=16, hold=47, cut=51, free=68, length=96))
    v, a = p.victim, p.a
    p.aside(boar=(95, 1.6), wolf=(95, 1.4))
    v.key(0, size=(1, 1, 1), at=(0, 0, 0), Root=(0, 0, 0), Top=(0, 0, 0))
    v.key(9, "inout", size=(0.95, 1.10, 0.95), Top=(8, 0, 0))
    v.key(11, "linear", size=(1.10, 0.86, 1.10), at=(0, 0.1, 0), Top=(0, 0, 0))
    v.key(16, "out", size=(0.86, 1.30, 0.86), at=(0, 4.0, -2.2), Root=(-8, 0, 0), Top=(8, 0, 0))
    # it comes to lie on the shield and hangs over the rim; every step shakes it
    v.key(21, "in", size=(1.34, 0.66, 1.34), at=(0, 5.0, -3.3), Root=(0, 0, 0), Top=(0, 0, 0))
    v.key(26, "out", size=(1.12, 0.92, 1.12), at=(0, 4.95, -3.3), Top=(0, 0, 8))
    v.key(33, "in", size=(1.32, 0.68, 1.32), at=(0, 4.75, -3.3), Top=(0, 0, 0))
    v.key(37, "out", size=(1.14, 0.90, 1.14), at=(0, 4.85, -3.3), Top=(0, 0, -8))
    v.key(47, "inout", size=(1.24, 0.76, 1.24), at=(0, 4.7, -3.4), Top=(0, 0, 0))
    v.key(52, "in", size=(1.0, 1.10, 1.0), at=(0, 1.0, 0.4), Root=(34, 0, 0), Top=(-10, 0, 0))
    v.key(54, "linear", size=(1.62, 0.22, 1.62), at=(0, 0, 0.7), Root=(0, 0, 0), Top=(0, 0, 0))
    v.key(64, "linear", size=(1.60, 0.24, 1.60), at=(0, 0, 0.7))
    v.key(70, "out", size=(1.16, 0.80, 1.16), at=(0, 0, 0.7), Top=(0, 0, 6))
    v.key(78, "inout", size=(1.42, 0.48, 1.42), Top=(0, 0, 0))
    v.key(96, "inout", size=(1.36, 0.52, 1.36), at=(0, 0, 0.7), Root=(0, 0, 0), Top=(8, 0, 0))
    eyes(v, (0, (0, 0, 0)), (9, WIDE), (19, WIDE), (21, SHUT), (25, WIDE), (47, WIDE), (53, SHUT), (96, SHUT))

    p.go((0, 0, 0, -3.8), (96, 0, 0, -3.8))
    p.guard(0)
    # the shield goes in under it like a spade
    a.key(8, "out", hips=(0.1, -1.25, 0.25, -30, 24, 2), chest=(-16, 16, 0), head=(22, -10, 0), left=((-0.75, -2.3, -1.35), (1, 0, 0), (0, -0.35, 0.94)), right=((1.6, -1.3, 0.6), (0.3, -0.35, -0.9)))
    a.key(11, "linear", hips=(0.05, -1.30, -0.35, -36, 8, 0), chest=(-16, 6, 0), left=((-0.55, -2.4, -2.45), (1, 0, 0), (0, -0.1, 1)))
    a.key(9, right_foot=(0.95, 0.75, 0, -42, 25), left_foot=(-0.8, -0.95, 0, 6))
    a.key(16, "out", hips=(0, -0.25, -0.35, 6, 0, 0), chest=(12, 0, 0), head=(18, 0, 0), left=((-0.85, 1.75, -1.0), (1, 0, 0), (0, 0, -1)))
    p.stab([(16, (-0.42, 0.88, -0.20), 2.5), (21, (-0.45, 0.86, 0.12), 1.9), (33, (-0.45, 0.86, 0.12), 1.85), (47, (-0.45, 0.86, 0.10), 1.85)])
    # the weight arrives: knees, then two short heavy steps on the spot
    for f, y, r in ((21, -0.85, 3), (26, -0.45, -4), (33, -0.80, -4), (37, -0.42, 4), (47, -0.85, 0)):
        c = p.chest(f)
        a.key(f, "in" if f in (21, 33) else "inout", hips=(0.0, y, 0.05, 2, 0, r), chest=(4, 0, -r), head=(22, 0, 0), left=((-0.80, c[1] - 1.55, c[2] + 0.1), (1, 0, 0), (0, 0, -1)))
    a.key(22, left_foot=(-0.8, -0.95, 0, 14)).key(27, left_foot=(-0.95, -0.6, 0.75, 16)).key(33, left_foot=(-0.95, -0.55, 0, 16))
    a.key(20, right_foot=(0.95, 0.75, 0, -42, 10)).key(24, right_foot=(0.95, 0.60, 0, -30, 0)).key(33, right_foot=(0.95, 0.60, 0, -30, 0)).key(38, right_foot=(1.0, 0.45, 0.75, -26, 0)).key(44, right_foot=(1.0, 0.40, 0, -26, 0))
    # down with it, the shield on top and he on the shield
    a.key(51, "in", hips=(0, -0.25, -0.6, -18, 0, 0), chest=(-14, 0, 0), head=(16, 0, 0), left=((-0.55, 0.75, -2.3), (1, 0, 0), (0, 0.6, 0.8)), right=((1.75, 0.6, 0.3), (0.6, 0.7, 0.4)))
    a.key(54, "linear", hips=(0, -1.25, -1.60, -44, 0, 0), chest=(-22, 0, 0), head=(26, 0, 0), left=((-0.55, -2.05, -3.75), (1, 0, 0), (0, 0, 1)), right=((1.9, -0.6, -0.6), (0.7, 0.55, 0.5)))
    a.key(64, "inout", hips=(0, -1.32, -1.62, -46, 6, 0), chest=(-22, 4, 0), left=((-0.55, -2.08, -3.75), (1, 0, 0), (0, 0, 1)))
    a.key(50, left_foot=(-0.95, -0.55, 0, 16)).key(54, left_foot=(-0.95, -2.2, 0, 10))
    a.key(54, right_foot=(1.0, 0.40, 0, -26, 35)).key(66, right_foot=(1.0, 0.40, 0, -26, 45))
    a.key(73, "inout", hips=(0.05, -0.75, -0.8, -18, 0, 0), chest=(-10, 4, 0), head=(12, 0, 0), left=((-1.05, -0.6, -2.4), (0.98, 0, -0.1), (0, -0.7, 0.7)))
    a.key(70, left_foot=(-0.95, -2.2, 0, 10, 15))
    p.settle(75, 80)
    a.plant("left", 9, 22).plant("right", 0, 20).plant("left", 33, 50).plant("right", 24, 33).plant("right", 44, 66).plant("left", 54, 70)
    a.within_reach(0.97)
    return p


def big():
    """a plough: the shield in its belly, the sword past the rim, and it goes backwards for as long as he likes"""
    p = Pair("terran", "big", "sword_shield", "oni", 2.4, dict(meet=9, contact=15, hold=50, cut=54, free=70, length=106))
    v, a = p.victim, p.a
    v.lies = True
    far = 6.4
    def way(f):
        """How far they have come: fast at once, slower and slower."""
        t = min(max((f - 15) / 35, 0), 1)
        return far * (1 - (1 - t) ** 1.9)
    v.guard(0)
    v.guard(13)
    v.key(18, "out", hips=(0, -0.20, 0.30 + way(18) / 1.5, -14, 0, 0), chest=(-26, 0, 0), head=(-10, 0, 0), gaze=0.3)
    v.key(19, "out", right=((1.8, -0.2, -1.5), (0.4, 0.0, -0.9), "hips"), left=((-1.7, -0.1, -1.6), (-0.2, 0.1, -1), "hips"))
    for f in range(20, 51, 3):
        t = (f - 20) / 30
        shake = 2.5 * (1 - t) * (1 if (f // 3) % 2 else -1)
        v.key(f, "flow", hips=(0, -0.28 - 0.10 * t, 0.32 + way(f) / 1.5, -16 + 12 * t, shake, shake), chest=(-26 + 10 * t, shake, 0), head=(-6 + 14 * t, 0, 2 * shake))
        # both heels plough
        v.key(f, "flow", right_foot=(0.80, -0.75 + way(f) / 1.5, 0.0, -14, 0), left_foot=(-0.76, -0.45 + way(f) / 1.5, 0.0, 14, 0))
    end = far / 1.5
    v.key(36, "inout", right=((2.1, 0.6, -0.9), (0.6, 0.6, -0.5), "hips"), left=((-2.0, 0.4, -1.0), (-0.5, 0.5, -0.7), "hips"))
    v.key(54, "linear", hips=(0, -0.02, 0.75 + end, 20, 0, 0), chest=(4, 0, 0), head=(-14, 0, 0), ride=0.6)
    v.key(61, "inout", hips=(0, 0.45, 2.1 + end, 52, -6, -4), chest=(-10, 0, 0), head=(-12, 0, 0), ride=1, gaze=0, right_foot=(0.8, -0.8, 0.6, -20, 20), left_foot=(-0.7, -0.4, 0.4, 14, 20))
    lands(v, 73, 0, 3.4 + end, -8)
    v.key(106, "linear", hips=(0, -1.22, 3.6 + end, 86, -8, 0))
    jaw(v, (0, -2), (14, -6), (18, -38), (30, -24), (40, -34), (50, -20), (56, -40), (73, -14), (106, -24))

    at = -4.6
    p.go((0, 0, 0, at), (12, 0, 0, at), *((f, 0, 0, at + way(f)) for f in range(18, 51, 4)), (54, 0, 0, at + far), (106, 0, 0, at + far))
    p.guard(0)
    a.key(0, right_bend=1, left_bend=1)
    a.key(8, "out", hips=(0.1, -1.0, 0.45, -16, -40, 2), chest=(-10, -14, 2), head=(12, 26, 0), left=((-0.65, -0.1, -0.95), (0.95, 0, -0.3), (0, -1, 0)), right=((1.7, -0.9, 0.7), (0.0, 0.05, -1)))
    a.key(8, right_foot=(0.95, 0.75, 0, -42, 30), left_foot=(-0.8, -0.8, 0, 6))
    a.key(12, "linear", hips=(0.05, -1.05, -0.1, -26, -34, 0), chest=(-12, -12, 0), left=((-0.6, -0.1, -1.6), (1, 0, 0), (0, -1, 0)))
    p.stab([(15, (-0.22, 0.42, -0.88), 2.35), (20, (-0.20, 0.40, -0.90), 2.1), (32, (-0.20, 0.36, -0.91), 2.05, 6), (50, (-0.20, 0.34, -0.92), 2.1)])
    # leaning on it with the whole man: hips low, the legs drive behind him
    for f in range(15, 51, 5):
        t = (f - 15) / 35
        g = way(f)
        drive = 0.06 * (1 if (f // 5) % 2 else -1)
        a.key(f, "linear" if f == 15 else "flow", hips=(0, -0.95 + drive + 0.12 * t, -1.05 - g, -30 + 8 * t, 6, 0), chest=(-10 + 4 * t, 6, 0), head=(20, 0, 0), left=((-0.55, -0.15, -2.45 - g), (1, 0, 0), (0, -1, 0)))
    # four steps in it, the last one stamped
    steps = [("left", 10, 15, -1.75), ("right", 15, 21, None), ("left", 21, 28, None), ("right", 28, 36, None), ("left", 37, 46, None)]
    for side, up, down, z in steps:
        s = 1 if side == "right" else -1
        ahead = (-0.95 if s < 0 else -0.35)
        z = z if z is not None else -1.05 - way(min(down + 3, 50)) + ahead
        n = side + "_foot"
        old = a.tracks[n][-1][1]
        a.key(up, **{n: (*old[:4], 30)})
        a.key((up + down) // 2, **{n: (0.85 * s, (old[1] + z) / 2, 0.35, -14 * s, 15)})
        a.key(down, **{n: (0.85 * s, z, 0, -14 * s, 0)})
        a.plant(side, down, next((u for q, u, _, _ in steps if q == side and u > down), 74))
    g = far
    a.key(54, "linear", hips=(0, -0.45, -1.35 - g, -12, 26, 0), chest=(0, 26, 0), head=(8, -26, 0), left=((-0.15, 0.55, -2.95 - g), (1, 0, -0.25), (0, -0.9, -0.4)), right=((1.6, -0.6, -0.2 - g), (0.5, -0.35, -0.75)))
    a.key(60, "out", hips=(0, -0.55, -1.40 - g, -14, 34, 0), chest=(-4, 30, 0), head=(8, -34, 0), left=((-0.05, 0.75, -2.9 - g), (1, 0, -0.35), (0, -0.85, -0.5)), right=((1.55, -0.9, 0.2 - g), (0.55, -0.6, -0.55)))
    a.key(72, "inout", hips=(0, -0.60, -1.20 - g, -12, 24, 0), chest=(-4, 22, 0), head=(6, -26, 0), left=((-0.35, 0.35, -2.7 - g), (1, 0, -0.3), (0, -0.95, -0.2)), right=((1.65, -0.8, 0.1 - g), (0.55, -0.5, -0.65)))
    a.key(74, **{n: (*a.tracks[n][-1][1][:4], 15) for n in ("right_foot", "left_foot")})
    p.settle(83, 90)
    a.plant("right", 0, 15)
    a.within_reach(0.97)
    return p


def boss():
    """chisel and mallet: the sword is set, the shield drives it in, blow by blow"""
    p = Pair("terran", "boss", "sword_shield", "bramble_witch", 3.6, dict(meet=12, contact=22, hold=58, cut=63, free=90, length=128), blows=(0.4, 0.6))
    v, a = p.victim, p.a
    v.guard(0)
    v.key(0, **KNEEL)
    v.key(22, "inout", **{**KNEEL, "chest": (-6, 2, 2), "head": (10, 0, 2)})
    v.key(25, "out", hips=(0, -0.94, 0.26, 5, 0, 0), chest=(2, 0, 0), head=(4, 0, 0))
    v.key(27, "out", right=((2.1, -0.2, -0.8), (0.7, 0.2, -0.5)), left=((-2.0, -0.1, -0.9), (-0.5, 0.3, -0.7)))
    # every blow goes through all of it and it never quite comes back
    for f, back in ((34, 7), (45, 13), (56, 20)):
        v.key(f - 1, "inout", hips=(0, -0.94, 0.16 + back * 0.010, 1 + back * 0.3, 0, 0), chest=(-10 + back * 0.8, 0, 0), head=(-4 + back, 0, 0))
        v.key(f + 3, "inout", hips=(0, -0.93, 0.28 + back * 0.012, 5 + back * 0.4, 0, 0), chest=(2 + back * 0.9, 0, 0), head=(-16 + back, 0, 6 if f == 45 else -6))
    v.key(46, "out", right=((2.25, 0.4, -0.5), (0.8, 0.5, -0.3)), left=((-2.1, 0.5, -0.6), (-0.6, 0.6, -0.4)))
    v.key(63, "linear", hips=(0, -0.90, 0.02, -10, 0, 0), chest=(-16, 0, 0), head=(24, 0, 0), right=((2.1, -0.2, -1.0), (0.7, 0.2, -0.6)), left=((-2.0, -0.1, -1.1), (-0.5, 0.3, -0.8)))
    v.key(70, "out", hips=(0, -0.92, 0.30, 8, 0, 0), chest=(6, 0, 0), head=(26, 0, 0))
    v.key(86, "in", **{**KNEEL, "hips": (0, -0.96, 0.20, 0, -4, 2), "chest": (-34, 4, 3), "head": (-20, 6, 4)})
    v.key(128, "inout", **{**KNEEL, **BEATEN})
    jaw(v, (0, -8), (22, -8), (25, -30), (32, -12), (36, -36), (43, -16), (47, -38), (54, -18), (58, -42), (72, -30), (88, -10), (128, -18))

    p.go((0, 0, 0, -5.8), (12, 0, 0, -5.8), (22, 0, 0, -4.9), (34, 0, 0, -3.9), (45, 0, 0, -3.1), (57, 0, 0, -2.2), (64, 0, 0, -2.2), (84, 0, 0, -3.6), (128, 0, 0, -3.6))
    p.guard(0)
    a.key(12, "out", hips=(0.1, -0.85, 0.45, -8, -48, 2), chest=(-4, -20, 2), head=(8, 30, 0), right=((1.5, -0.1, 0.55), (-0.05, 0.05, -1)), left=((-0.7, 0.1, -1.15), (0.9, 0, -0.4), (0, -1, 0)))
    a.key(18, "linear", hips=(0.1, -0.95, 0.40, -10, -50, 2), chest=(-4, -24, 2), right=((1.5, -0.1, 0.75), (-0.05, 0.05, -1)))
    a.key(12, right_foot=(0.95, 0.75, 0, -42, 20), left_foot=(-0.8, -0.8, 0, 6))
    deep = [(22, 2.75), (27, 2.65), (34, 2.70), (38, 2.50), (45, 2.55), (49, 2.32), (56, 2.36), (58, 2.15)]
    p.stab([(f, (-0.08, 0.16, -0.98), d) for f, d in deep])
    p.behind(22, (-14, 10, 0), (-4, 10, 0), (-0.25, 0.05, -1.45), "linear", head=(8, 0, 0), left=((-1.5, -0.2, -0.6), (0.6, 0, -0.8), (0, -1, 0)))
    a.key(18, left_foot=(-0.8, -0.8, 0, 6)).key(22, left_foot=(-0.75, -1.9, 0, 4))
    # a step before every blow, the back foot follows
    for name, up, down, z, yaw in (("right_foot", 19, 25, -1.5, -40), ("left_foot", 34, 38, -3.2, 4), ("right_foot", 38, 43, -2.75, -36), ("left_foot", 45, 49, -4.05, 4), ("right_foot", 49, 54, -3.3, -36), ("right_foot", 60, 68, -2.8, -42)):
        old = a.tracks[name][-1][1]
        x = 0.95 if name[0] == "r" else -0.75
        a.key(up, **{name: (*old[:4], 25)}).key((up + down) // 2, **{name: (x, (old[1] + z) / 2, 0.3, yaw, 15)}).key(down, **{name: (x, z, 0, yaw, 0)})
    # the shield swings wide on his left and comes down on the pommel
    for f in (34, 45, 57):
        hand = next(k[1][0] for k in a.tracks["right"] if k[0] == f)
        last = f == 57
        pull = next(k[1][0] for k in a.tracks["right"] if k[0] == f - 5)
        p.behind(f - 5, (-6, 14, 3), (0, 12, 4), (-0.28, 0.05, -1.25), "inout", head=(4, -24, 0))
        a.key(f - 5, "inout", left=((-2.15, 0.65 + 0.3 * last, pull[2] + 1.55), (0.55, 0.1, -0.83), (0.3, -0.95, 0.1)))
        p.behind(f - 1, (-12, 4, -1), (-5, 0, -1), (-0.16, 0.02, -1.25), "inout", head=(8, -4, 0))
        p.behind(f, (-14, 0, -2), (-6, -4, -2), (-0.12, 0.0, -1.22), "linear", head=(10, 8, 0))
        if not last:
            p.behind(f + 3, (-18, 0, 0), (-8, -2, 0), (-0.12, 0.0, -1.30), "out")
        a.key(f, "in", left=((-0.35, hand[1] - 0.05, hand[2] + 0.42), (1, 0, 0), (0, -1, 0)))
    # foot against it, and the chisel comes out
    a.key(60, "inout", hips=(0.05, -0.50, -4.5, 0, -10, 0), chest=(4, -10, 0))
    a.key(63, "linear", hips=(0.1, -0.70, -3.4, 2, -46, 0), chest=(6, -30, 0), head=(0, 40, 0), right=((1.85, 0.5, -2.9), (0.35, 0.45, -0.82)), left=((-0.75, 0.2, -5.45), (0.95, 0, -0.3), (0, -1, 0)))
    a.key(70, "out", hips=(0.1, -0.85, -3.45, -2, -54, 0), chest=(2, -32, 0), head=(2, 46, 0), right=((1.7, 1.0, -2.6), (0.45, 0.80, -0.40)), left=((-0.65, 0.1, -5.2), (0.95, 0, -0.3), (0, -1, 0)))
    a.key(84, "inout", hips=(0.1, -0.80, -2.5, -4, -46, 0), chest=(0, -26, 0), head=(2, 40, 0), right=((1.75, 0.9, -1.6), (0.45, 0.80, -0.40)), left=((-0.75, 0.05, -4.0), (0.95, 0, -0.3), (0, -1, 0)))
    a.key(72, left_foot=(-0.75, -4.05, 0, 4, 20)).key(77, left_foot=(-0.8, -3.7, 0.3, 4, 10))
    a.key(89, right_foot=(0.95, -2.8, 0, -42, 20)).key(93, right_foot=(0.95, -2.0, 0.3, -42, 10))
    p.settle(97, 83)
    a.plant("right", 0, 19).plant("left", 0, 18).plant("left", 22, 34).plant("right", 25, 38).plant("left", 38, 45).plant("right", 43, 49).plant("right", 54, 60).plant("left", 49, 72).plant("right", 68, 89)
    a.within_reach(0.97)
    return p
