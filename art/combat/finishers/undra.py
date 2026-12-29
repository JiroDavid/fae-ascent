"""Undra, tide staff: she carries nothing by force. The water takes it, turns it and puts it down somewhere else."""
from math import cos, radians, sin

from pairlib import BEATEN, KNEEL, SHUT, WIDE, Pair, eyes, jaw, lands

# on the toes of one foot, on both, going with the body
TOE = dict(right_foot=(0.18, -0.05, 0.10, -10, 60), left_foot=(-0.30, 0.45, 0.95, 20, 50))
WAVE = dict(right_foot=(0.40, 0.35, 0.15, -8, 55), left_foot=(-0.34, 0.05, 0.0, 8, 60))


def small():
    """on the end of the staff it goes round her once in a whirlpool, and out of the whirl it flies"""
    p = Pair("undra", "small", "staff", "slime", 2.8, dict(meet=9, contact=15, hold=48, cut=51, free=68, length=96))
    v, a = p.victim, p.a
    far = 4.6
    def turn(f):
        """Degrees round her: slow, fast, and into the throw."""
        t = min(max((f - 17) / 34, 0), 1)
        return 360 * (t * t * (2.0 - 1.0 * t))
    v.key(0, size=(1, 1, 1), at=(0, 0, 0), Root=(0, 0, 0), Top=(0, 0, 0))
    v.key(10, "inout", size=(0.94, 1.10, 0.94), Top=(8, 0, 0))
    v.key(15, "linear", size=(1, 1, 1), at=(0, 0, 0), Root=(0, 0, 0), Top=(0, 0, 0))
    v.key(17, "out", size=(1.05, 0.98, 0.80), at=(0, 0.35, 0.1), Root=(0, 0, 0))
    for f in range(20, 52):
        g, t = turn(f), (f - 17) / 34
        out = far - 0.25 + 0.5 * t
        up = 0.5 + 1.5 * sin(radians(min(t * 1.35, 1) * 90)) + 0.35 * sin(radians(g * 2))
        v.key(f, "linear", at=(out * sin(radians(g)), up, -far + out * cos(radians(g))), Root=(-26 * t, g, 0), size=(1 - 0.14 * t, 1 - 0.08 * t, 1 + 0.30 * t), Top=(-10 * t, 0, 0))
    v.key(61, "out", at=(3.6, 4.2, 2.2), Root=(-190, 392, 0), size=(0.92, 1.18, 0.92), Top=(0, 0, 0))
    v.key(67, "linear", at=(4.4, 3.0, 2.7), Root=(-305, 397, 0))
    v.key(72, "in", at=(5.0, 0.3, 3.0), Root=(-345, 400, 0), size=(0.94, 1.16, 0.94))
    v.key(75, "out", at=(5.1, 0, 3.05), Root=(-360, 400, 0), size=(1.48, 0.42, 1.48))
    v.key(82, "inout", size=(1.18, 0.70, 1.18), Top=(0, 0, 7))
    v.key(96, "inout", size=(1.36, 0.52, 1.36), at=(5.1, 0, 3.05), Root=(-360, 400, 0), Top=(8, 0, 0))
    eyes(v, (0, (0, 0, 0)), (10, WIDE), (15, WIDE), (17, SHUT), (48, SHUT), (52, WIDE), (72, WIDE), (75, SHUT), (96, SHUT))

    p.go((0, 0, 0, -4.6), (96, 0, 0, -4.6))
    p.guard(0)
    a.key(8, "out", hips=(0.1, -0.45, 0.45, 2, -44, 2), chest=(2, -22, 2), head=(0, 20, 0), right=((1.45, -0.6, 0.45), (-0.25, 0.10, -0.95)), grip=1)
    a.key(8, right_foot=(0.5, 0.35, 0, -28, 20), left_foot=(-0.42, -0.9, 0, 4))
    a.key(12, "linear", hips=(0.1, -0.5, 0.45, 2, -48, 2), chest=(2, -26, 2), right=((1.45, -0.65, 0.55), (-0.25, 0.10, -0.95)))
    a.key(17, right_foot=(0.5, 0.35, 0, -28, 45), left_foot=(-0.42, -0.9, 0, 4, 20))
    keys = [(15, (-0.10, -0.14, -0.98), 3.2)]
    for f in range(18, 49, 3):
        g = radians(turn(f))
        keys.append((f, (-sin(g + 0.10), 0.10 + 0.12 * sin(radians(f * 9)), -cos(g + 0.10)), 3.15))
    p.stab(keys)
    p.behind(15, (-14, 8, 0), (-4, 14, 0), (-0.35, -0.35, -1.35), "linear", head=(4, 0, 0))
    a.key(17, ride=0).key(21, ride=1, gaze=0, **TOE)
    for f in range(18, 49, 3):
        g = turn(f)
        c, s = cos(radians(g)), sin(radians(g))
        x, y, z = -0.42, -0.10, -1.30
        t = (f - 18) / 30
        p.behind(f, (-14 + 26 * min(t * 2, 1), g + 6, 0), (6 * t, 10, 0), (x * c + z * s, y, -x * s + z * c), "linear", head=(6 - 14 * t, 12, 0))
    a.key(48, grip=1)
    # the whirl opens, both arms go with it, and the last step stands
    a.key(51, "linear", hips=(0, -0.15, 0.1, -6, 366, 0), chest=(0, 34, 0), right=((-0.35, 0.45, -1.75), (-0.75, 0.25, -0.60)), left=((-1.7, 0.7, 0.2), (-0.7, 0.4, 0.5)), grip=0)
    a.key(58, "out", hips=(-0.05, -0.55, 0.0, -10, 398, 2), chest=(-4, 34, 0), head=(4, -30, 0), right=((-1.35, 0.5, -1.25), (-0.95, 0.20, 0.25)), left=((-1.7, 0.2, 1.1), (-0.3, 0.2, 0.9)))
    a.key(70, "inout", hips=(-0.03, -0.45, 0.02, -8, 390, 2), chest=(-2, 28, 0), head=(2, -26, 0), right=((-1.25, 0.6, -1.35), (-0.85, 0.40, 0.25)), left=((-1.7, 0.1, 1.0), (-0.3, 0.1, 0.9)))
    a.key(50, ride=1, right_foot=(0.45, 0.1, 0.25, -10, 30), left_foot=(-0.45, 0.1, 0.25, 10, 30)).key(53, ride=0)
    a.key(76, gaze=0)
    p.settle(53, 53, turns=1)
    a.key(96, gaze=1)
    a.plant("right", 0, 15).plant("left", 8, 17)
    a.within_reach(0.97)
    return p


def big():
    """a waterspout: it stands on the end of the staff in the air and spins until she lets the water go"""
    p = Pair("undra", "big", "staff", "oni", 3.0, dict(meet=10, contact=17, hold=52, cut=56, free=72, length=108))
    v, a = p.victim, p.a
    v.lies = True
    v.guard(0)
    v.guard(15)
    v.key(20, "out", hips=(0, -0.05, 0.10, -4, 10, 0), chest=(-26, 0, 0), head=(-20, 0, 4), gaze=0.2)
    v.key(22, "out", right=((2.1, 0.0, -1.0), (0.7, 0.1, -0.7), "hips"), left=((-2.0, 0.1, -1.1), (-0.5, 0.2, -0.8), "hips"), ride=0.3)
    def spin(f):
        t = min(max((f - 20) / 36, 0), 1)
        return 10 + 710 * t * t * (1.9 - 0.9 * t)
    for f in range(24, 57, 2):
        t = (f - 22) / 30
        rise = 1.05 * min(1, max(0, t * 1.9)) ** 0.7
        v.key(f, "linear", hips=(0.03 * sin(f * 0.9), rise + 0.05 * sin(f * 0.7), 0.05, 4 * sin(f * 0.5), spin(f), 5 * cos(f * 0.5)), chest=(-6, -14 * min(1, t * 2), 0), head=(10, 10, 6))
    # what hangs is thrown outwards by the turning
    v.key(34, "inout", ride=1, gaze=0, right=((2.55, 0.55, 0.35), (0.92, 0.15, 0.3), "hips"), left=((-2.45, 0.6, 0.35), (-0.9, 0.2, 0.3), "hips"), right_foot=(1.15, 0.15, 0.45, -30, 35), left_foot=(-1.10, 0.25, 0.55, 30, 35))
    v.key(52, "inout", right=((2.5, 1.0, 0.45), (0.85, 0.4, 0.3), "hips"), left=((-2.4, 1.0, 0.45), (-0.85, 0.45, 0.3), "hips"), right_foot=(1.25, 0.20, 0.60, -30, 35), left_foot=(-1.20, 0.30, 0.70, 30, 35))
    v.key(60, "inout", hips=(-0.1, 1.15, 0.35, 34, 735, 6), chest=(-10, 0, 0), head=(-10, 0, 0))
    lands(v, 72, -0.35, 1.0, 738)
    v.key(108, "linear", hips=(-0.35, -1.22, 1.20, 86, 738, 0))
    jaw(v, (0, -2), (16, -6), (20, -36), (32, -20), (44, -34), (52, -24), (59, -38), (72, -14), (108, -24))

    # it turns about its chest, not about its hips, or the staff would be stirred
    for _ in range(2):
        off = {f: p.chest(f) for f in range(24, 57, 2)}
        for f, c in off.items():
            i = next(i for i, k in enumerate(v.tracks["hips"]) if k[0] == f)
            k = v.tracks["hips"][i]
            v.tracks["hips"][i] = (f, (k[1][0] + c[0] / 1.5, k[1][1], k[1][2] + (c[2] + 5.6) / 1.5, *k[1][3:]), *k[2:])
        v.baked, p._seen = None, None
    p.go((0, 0, 0, -5.2), (12, 0, 0, -5.2), (24, 0, 0, -4.4), (56, 0, 0, -4.4), (72, 0, 0, -5.0), (108, 0, 0, -5.0))
    p.guard(0)
    # low, the staff behind her like something drawn out of a well
    a.key(10, "out", hips=(0.1, -0.95, 0.55, -10, -50, 3), chest=(-6, -24, 2), head=(8, 22, 0), right=((1.4, -1.3, 0.6), (-0.20, 0.25, -0.95)), grip=1)
    a.key(13, "linear", hips=(0.1, -1.0, 0.55, -10, -54, 3), chest=(-6, -28, 2), right=((1.4, -1.35, 0.7), (-0.20, 0.30, -0.93)))
    a.key(10, right_foot=(0.5, 0.45, 0, -28, 24), left_foot=(-0.42, -0.5, 0, 4))
    a.key(14, left_foot=(-0.42, -0.5, 0.05, 4)).key(17, left_foot=(-0.45, -1.7, 0, 6))
    p.stab([(17, (-0.06, 0.45, -0.89), 3.9), (21, (-0.05, 0.52, -0.85), 3.7), (30, (-0.04, 0.74, -0.67), 4.0, 20), (38, (0.02, 0.77, -0.64), 4.1, -10), (46, (-0.06, 0.76, -0.65), 4.0, 14), (52, (-0.03, 0.78, -0.62), 4.1)])
    p.behind(17, (-12, 14, 0), (0, 16, 0), (-0.40, -0.45, -1.35), "linear", head=(4, 0, 0))
    p.behind(21, (-10, 10, 0), (2, 12, 0), (-0.45, -0.35, -1.30), "out")
    p.behind(30, (6, 8, 0), (12, 6, 0), (-0.45, 0.10, -1.32), head=(10, 0, 0))
    p.behind(38, (8, 2, 3), (14, -4, 2), (-0.40, 0.20, -1.30))
    p.behind(46, (7, 10, -3), (13, 8, -2), (-0.50, 0.08, -1.32))
    p.behind(52, (10, 4, 0), (16, 0, 0), (-0.45, 0.22, -1.28))
    a.key(20, right_foot=(0.5, 0.45, 0, -28, 45)).key(28, right_foot=(0.6, -0.95, 0, -24, 25))
    # drawn out and round in one sweep: the water falls with it
    a.key(56, "linear", hips=(0.05, -0.35, -0.75, -2, -34, 2), chest=(4, -34, 3), head=(4, 26, 0), right=((1.85, 0.7, -0.4), (0.70, 0.62, 0.35)), left=((-1.2, 0.9, -1.9), (-0.2, 0.5, -0.85)), grip=0)
    a.key(62, "in", hips=(0, -0.8, -0.95, -14, 10, 0), chest=(-10, 14, 0), head=(6, 0, 0), right=((0.4, 0.4, -2.5), (-0.25, -0.35, -0.90)), left=((-1.8, 0.2, -0.6), (-0.6, -0.1, 0.7)))
    a.key(68, "out", hips=(0, -0.95, -0.95, -16, 26, 0), chest=(-12, 26, 0), head=(8, -14, 0), right=((-0.35, -0.7, -2.4), (-0.70, -0.45, -0.55)), left=((-1.75, -0.3, -0.2), (-0.5, -0.3, 0.8)))
    a.key(78, "inout", hips=(0, -0.8, -0.85, -14, 22, 0), chest=(-10, 22, 0), head=(6, -12, 0), right=((-0.25, -0.5, -2.35), (-0.70, -0.35, -0.60)), left=((-1.75, -0.3, -0.2), (-0.5, -0.3, 0.8)))
    a.key(82, left_foot=(-0.45, -1.7, 0, 6), right_foot=(0.6, -0.95, 0, -24, 10))
    p.settle(100, 91)
    a.plant("right", 0, 20).plant("right", 28, 82).plant("left", 0, 13).plant("left", 17, 82)
    a.within_reach(0.97)
    return p


def boss():
    """the tide comes in: three waves, she stands higher on each, and under the third it stays down"""
    p = Pair("undra", "boss", "staff", "bramble_witch", 3.8, dict(meet=12, contact=22, hold=58, cut=62, free=88, length=126), blows=(0.5, 0.5))
    v, a = p.victim, p.a
    v.guard(0)
    v.key(0, **KNEEL)
    v.key(22, "inout", **{**KNEEL, "chest": (-6, 2, 2), "head": (14, 0, 2)})
    v.key(26, "out", hips=(0, -0.92, 0.28, 6, 0, 0), chest=(6, 0, 0), head=(22, 0, 4))
    v.key(28, "out", right=((2.1, 0.3, -0.9), (0.7, 0.5, -0.5)), left=((-2.0, 0.4, -1.0), (-0.5, 0.5, -0.7)))
    # washed back, comes up against it, washed further
    for f, back in ((32, 4), (37, 15), (44, 8), (49, 22), (55, 17), (58, 20)):
        v.key(f, "out" if f in (37, 49) else "inout", hips=(0, -0.94 - back * 0.004, 0.22 + back * 0.012, 2 + back * 0.55, 0, 3 if f in (37, 44) else -3), chest=(-8 + back, 0, 3 if f in (37, 44) else -3), head=(6 + back * 0.8, 0, 6 if f in (32, 44) else -6))
    v.key(48, "inout", right=((2.25, -0.3, -0.3), (0.8, 0.2, -0.3)), left=((-2.1, -0.2, -0.4), (-0.6, 0.3, -0.5)))
    v.key(62, "linear", hips=(0, -0.98, 0.52, 18, 0, 0), chest=(22, 0, 0), head=(34, 0, 0), right=((2.35, 0.3, 0.0), (0.8, 0.4, -0.2)), left=((-2.2, 0.4, -0.1), (-0.6, 0.6, -0.3)))
    v.key(78, "inout", **{**KNEEL, "hips": (0, -0.96, 0.22, 0, -4, 2), "chest": (-34, 4, 3), "head": (-22, 6, 4)})
    v.key(126, "inout", **{**KNEEL, **BEATEN})
    jaw(v, (0, -8), (22, -8), (26, -36), (33, -18), (38, -34), (45, -20), (50, -36), (58, -26), (64, -38), (80, -12), (126, -18))

    p.go((0, 0, 0, -6.2), (12, 0, 0, -6.2), (24, 0, 0.6, -5.2), (32, 0, 0.7, -5.2), (37, 0, 2.0, -5.0), (44, 0, 1.8, -5.0), (50, 0, 3.6, -4.6), (58, 0, 3.6, -4.6), (64, 0, 3.4, -4.8), (88, 0, 0, -6.6), (126, 0, 0, -6.6))
    p.guard(0)
    a.key(10, "out", hips=(0.1, -0.75, 0.55, -4, -46, 3), chest=(0, -22, 2), head=(4, 20, 0), right=((1.4, -0.5, 0.5), (-0.20, 0.10, -0.97)), grip=1)
    a.key(15, "linear", hips=(0.1, -0.85, 0.6, -4, -50, 3), chest=(0, -26, 2), right=((1.4, -0.55, 0.6), (-0.20, 0.10, -0.97)))
    a.key(10, right_foot=(0.5, 0.35, 0, -28, 24), left_foot=(-0.42, -0.5, 0, 4))
    a.key(16, ride=0, right_foot=(0.5, 0.35, 0, -28, 50), left_foot=(-0.42, -0.5, 0, 4, 10)).key(21, ride=1, **WAVE)
    a.key(19, "linear", hips=(0.08, -0.7, 0.35, -6, -44, 3), right=((1.4, -0.45, 0.95), (-0.22, 0.12, -0.97)))
    p.stab([(22, (-0.05, 0.02, -1.0), 3.6), (26, (-0.05, 0.0, -1.0), 3.4), (32, (-0.05, -0.04, -1.0), 3.7), (37, (-0.03, -0.32, -0.95), 3.4, 10), (44, (-0.05, -0.30, -0.95), 3.75, 0), (50, (0.0, -0.66, -0.75), 3.4, -10), (58, (-0.03, -0.68, -0.73), 3.7)])
    p.behind(22, (-14, 14, 0), (-2, 16, 0), (-0.40, -0.25, -1.40), "linear", head=(4, 0, 0))
    p.behind(26, (-14, 10, 0), (-4, 12, 0), (-0.40, -0.20, -1.38), "out")
    p.behind(32, (4, 16, 0), (6, 10, 0), (-0.45, -0.10, -1.20), head=(0, 0, 0))
    p.behind(37, (-22, 8, 0), (-10, 10, 0), (-0.40, -0.55, -1.25), "out", head=(8, 0, 0))
    p.behind(44, (2, 16, 0), (4, 10, 0), (-0.45, -0.35, -1.15), head=(0, 0, 0))
    p.behind(50, (-30, 6, 0), (-14, 8, 0), (-0.40, -0.95, -0.98), "out", head=(14, 0, 0))
    p.behind(58, (-14, 14, 0), (-6, 12, 0), (-0.45, -0.85, -0.90), head=(8, 0, 0))
    a.key(37, right_foot=(0.42, 0.75, 0.35, -8, 60), left_foot=(-0.36, 0.25, 0.10, 8, 60)).key(44, **WAVE).key(50, right_foot=(0.42, 0.85, 0.40, -8, 60), left_foot=(-0.36, 0.35, 0.15, 8, 60)).key(58, **WAVE)
    # both arms open and the water goes out from under her
    a.key(62, "linear", hips=(0, 3.6, -1.3, 8, 0, 0), chest=(16, -8, 0), head=(-10, 0, 0), right=((1.85, 5.0, -1.2), (0.45, 0.85, 0.1)), left=((-1.8, 4.9, -1.3), (-0.7, 0.6, -0.2)), grip=0)
    a.key(70, "out", hips=(0, 3.3, -1.1, 4, 6, 0), chest=(12, 0, 0), head=(-4, 0, 0), right=((1.9, 4.3, -1.0), (0.45, 0.88, 0.1)), left=((-1.9, 4.2, -1.0), (-0.8, 0.4, -0.2)))
    a.key(84, "in", hips=(0, 0.35, 0.2, -4, 4, 0), chest=(2, 4, 0), right=((1.7, 0.7, -0.4), (0.35, 0.92, 0.0)), left=((-1.75, 0.6, -0.3), (-0.8, 0.1, -0.3)))
    a.key(84, ride=1, **WAVE).key(87, ride=0)
    p.settle(87, 87)
    a.key(92, "out", hips=(0, -0.55, 0.45, -8, -8, 0), chest=(-6, 4, 0), right=((1.65, -0.2, -0.3), (0.3, 0.93, -0.1)))
    a.plant("right", 0, 16).plant("left", 0, 16)
    a.within_reach(0.97)
    return p
