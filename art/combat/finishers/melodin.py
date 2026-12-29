"""Melodin, lute: she never touches it. One finger gives the beat, and whatever hears it has to follow."""
from pairlib import BEATEN, KNEEL, SHUT, WIDE, Pair, eyes, jaw, lands

# the lute as she carries it, and thrown up beside her head
PLAY = ((-1.55, 0.25, -1.0), (0.90, -0.35, -0.10), (0, 1, 0.1))
UP = ((-1.75, 1.5, -0.9), (0.55, 0.78, -0.15), (-0.2, 0.3, -0.9))


def small():
    """a drum that jumps higher on every beat until the last one is too much for it"""
    p = Pair("melodin", "small", "lute", "slime", 3.4, dict(meet=8, contact=14, hold=48, cut=51, free=66, length=96))
    v, a = p.victim, p.a
    v.key(0, size=(1, 1, 1), at=(0, 0, 0), Root=(0, 0, 0), Top=(0, 0, 0))
    v.key(9, "inout", size=(0.96, 1.08, 0.96), Top=(0, 0, 10))
    v.key(14, "linear", size=(1.0, 1.0, 1.0), Top=(0, 0, 4))
    # beats at 14, 26 and 38: flat on the beat, up between them, the other way round every time
    for f, up, s in ((14, 0.9, 1), (26, 1.7, -1), (38, 2.6, 1)):
        v.key(f + 2, "out", size=(1.40, 0.56, 1.40), at=(0, 0, 0), Top=(0, 0, 0))
        v.key(f + 4, "linear", size=(0.80, 1.44, 0.80), at=(0, 0.25, 0), Root=(0, 0, 3 * s))
        v.key(f + 7, "out", size=(0.96, 1.08, 0.96), at=(0.25 * s, up, 0), Root=(0, 40 * s, 14 * s), Top=(0, 0, 16 * s))
        if f < 38:
            v.key(f + 11, "in", size=(0.90, 1.18, 0.90), at=(0, 0.2, 0), Root=(0, 0, 0), Top=(0, 0, -6 * s))
    v.key(48, "linear", size=(1.06, 0.94, 1.06), at=(0.2, 2.75, 0), Root=(0, 60, 6), Top=(0, 0, 0))
    v.key(51, "linear", size=(1.36, 1.26, 0.62), at=(0.1, 2.8, 0.7), Root=(-20, 30, 0))
    v.key(60, "out", size=(0.94, 1.14, 0.94), at=(-0.6, 4.2, 3.6), Root=(-200, 20, 20))
    v.key(66, "linear", at=(-0.8, 3.0, 4.9), Root=(-300, 14, 10))
    v.key(71, "in", size=(0.94, 1.16, 0.94), at=(-0.95, 0.3, 5.7), Root=(-350, 10, 0))
    v.key(74, "out", size=(1.46, 0.44, 1.46), at=(-1.0, 0, 5.85), Root=(-360, 10, 0))
    v.key(81, "inout", size=(1.18, 0.70, 1.18), at=(-1.0, 0, 5.85), Top=(0, 0, 7))
    v.key(96, "inout", size=(1.34, 0.54, 1.34), at=(-1.0, 0, 5.85), Root=(-360, 10, 0), Top=(8, 0, 0))
    eyes(v, (0, (0, 0, 0)), (9, WIDE), (15, WIDE), (17, SHUT), (20, WIDE), (26, WIDE), (28, SHUT), (32, WIDE), (38, WIDE), (40, SHUT), (44, WIDE), (71, WIDE), (74, SHUT), (96, SHUT))

    p.go((0, 0, 0, -5.2), (96, 0, 0, -5.2))
    p.guard(0)
    a.key(9, "out", hips=(0.15, -0.15, 0.30, 6, -34, -6), chest=(8, -16, 6), head=(-4, 24, -4), right=((1.45, 1.75, 0.1), (0.1, 0.95, 0.25), (0, 0.2, -1)), left=PLAY)
    a.key(9, right_foot=(0.52, 0.3, 0, -24, 10), left_foot=(-0.62, -0.7, 0.3, 14, 0))
    # down on the beat with the knee, up between, the hip goes to the other side each time
    for f, s in ((14, 1), (26, -1), (38, 1)):
        a.key(f, "in" if f > 14 else "linear", hips=(-0.06 * s, -0.62, -0.50, -14, 10 * s, 5 * s), chest=(-10, 6 * s, 3 * s), head=(12, 0, -8 * s))
        a.key(f, "in", left=((-1.65, -0.35, -1.05), (0.95, -0.20, -0.10), (0, 1, 0.1)))
        a.key(f + 6, "out", hips=(-0.12 * s, 0.10, -0.25, 4, -10 * s, -7 * s), chest=(6, -12 * s, -6 * s), head=(-6, 0, 8 * s), left=((-1.70, 0.75, -0.9), (0.80, 0.30, -0.10), (0, 1, 0.1)))
        a.key(f, right_foot=(0.52, 0.3, 0, -24, 30 if s > 0 else 5), left_foot=(-0.55, -1.0, 0, 14, 0 if s > 0 else 25))
    a.key(48, "inout", hips=(0.1, 0.05, 0.0, 8, 4, -4), chest=(10, 6, 2), head=(-6, 0, 0), left=((-1.9, 1.2, 0.0), (0.35, 0.90, 0.2), (0, 0.2, -1)))
    p.point([(14, 1.45, (0, -0.25, 0)), (20, 1.1, (0.1, 0.75, 0)), (26, 1.45, (0, -0.25, 0)), (32, 1.1, (0.1, 0.75, 0)), (38, 1.45, (0, -0.25, 0)), (45, 1.2, (0.1, 0.5, 0)), (48, 1.3, (0.1, 0.15, 0))])
    # the last chord with everything
    a.key(51, "linear", hips=(0, -0.55, -0.65, -16, 26, 2), chest=(-12, 30, 0), head=(12, -20, 0), left=((-0.85, 0.25, -2.15), (0.55, 0.25, -0.80), (0, 1, 0.1)))
    a.key(57, "out", hips=(0, -0.75, -0.75, -20, 40, 3), chest=(-14, 34, 0), head=(14, -30, 0), right=((1.7, -0.2, 0.9), (0.7, -0.4, 0.6), (0.3, -0.6, -0.6)), left=((-0.65, 0.3, -2.25), (0.70, 0.30, -0.65), (0, 1, 0.1)))
    a.key(70, "inout", hips=(0, -0.60, -0.65, -16, 34, 3), chest=(-12, 30, 0), head=(10, -28, 0), right=((1.75, -0.1, 0.8), (0.7, -0.2, 0.6), (0.3, -0.7, -0.5)), left=((-0.75, 0.4, -2.15), (0.70, 0.40, -0.60), (0, 1, 0.1)))
    a.key(70, left_foot=(-0.55, -1.0, 0, 14, 0), right_foot=(0.52, 0.3, 0, -24, 30))
    p.settle(84, 78)
    a.plant("right", 0, 70).plant("left", 14, 70)
    a.within_reach(0.97)
    return p


def big():
    """asked to dance: it steps when she steps and lifts what she lifts, and at the end she lets go of the hand"""
    p = Pair("melodin", "big", "lute", "oni", 3.6, dict(meet=9, contact=17, hold=53, cut=57, free=73, length=110))
    v, a = p.victim, p.a
    v.lies = True
    v.guard(0)
    v.guard(15)
    v.key(19, "out", hips=(0, 0.02, 0.0, 6, 0, 0), chest=(10, 0, 0), head=(26, 0, 0), gaze=0.2, right=((2.0, 0.2, -0.9), (0.6, 0.6, -0.5)), left=((-1.9, 0.3, -1.0), (-0.4, 0.7, -0.6)))
    # left, right, left: on the toes, the high arm goes over the head, the free leg out to the side
    up, low = ((1.55, 2.30, -0.35), (-0.3, 0.9, -0.2)), ((2.35, -0.15, 0.3), (0.85, -0.2, 0.3))
    for f, s in ((23, 1), (35, -1), (47, 1)):
        flip = lambda q: tuple((-w[0], *w[1:]) for w in q)
        v.key(f + 5, "out", hips=(0.42 * s, 0.10, 0.02, 4, 34 * s, -9 * s), chest=(8, 20 * s, -14 * s), head=(16, 0, -16 * s),
              right=up if s > 0 else low, left=flip(low) if s > 0 else flip(up))
        stand, free = (0.50, 0.05, 0.0, -10, 40), (1.45, 0.10, 0.45, -26, 30)
        v.key(f + 4, "inout", right_foot=stand if s > 0 else free, left_foot=(-free[0], *free[1:3], 26, 30) if s > 0 else (-0.50, 0.05, 0.0, 10, 40))
        v.key(f + 10, "inout", hips=(0.10 * s, -0.24, 0.02, 0, 10 * s, 0), chest=(0, 6 * s, 0), head=(8, 0, 0))
        v.key(f + 9, "inout", right_foot=(0.62, 0.0, 0, -14, 0), left_foot=(-0.62, 0.0, 0, 14, 0))
    v.key(57, "linear", hips=(0, 0.05, 0.45, 16, 0, 0), chest=(-14, 0, 0), head=(-20, 0, 0), ride=0.6, right=((2.1, 0.4, -1.3), (0.6, 0.4, -0.7)), left=((-2.0, 0.5, -1.4), (-0.4, 0.5, -0.8)))
    v.key(64, "inout", hips=(0.05, 0.35, 1.7, 52, 8, 4), chest=(-10, 0, 0), head=(-12, 0, 0), ride=1, gaze=0, right_foot=(0.8, -0.8, 0.6, -20, 20), left_foot=(-0.7, -0.4, 0.4, 14, 20))
    lands(v, 76, 0.1, 2.9, 10)
    v.key(110, "linear", hips=(0.1, -1.22, 3.1, 86, 10, 0))
    jaw(v, (0, -2), (16, -4), (20, -30), (28, -14), (34, -30), (40, -14), (46, -32), (53, -18), (59, -40), (76, -14), (110, -24))

    p.go((0, 0, 0, -5.6), (57, 0, 0, -5.6), (74, 0, 0, -5.6), (110, 0, 0, -5.6))
    p.guard(0)
    # a bow, and the hand held out
    a.key(10, "out", hips=(0.1, -0.35, 0.35, -26, -24, -3), chest=(-20, -10, 4), head=(20, 10, 0), right=((1.7, -0.5, 0.5), (0.7, -0.3, 0.6), (0.2, -0.6, -0.7)), left=((-1.7, -0.1, 0.1), (0.5, -0.2, 0.8), (0, 1, 0.1)))
    a.key(10, right_foot=(0.52, 0.2, 0, -24, 25), left_foot=(-0.62, -0.7, 0, 14, 0))
    a.key(17, "linear", hips=(0, -0.35, -0.45, -8, 14, 0), chest=(0, 16, 0), head=(0, -10, 0), left=((-1.85, 0.5, -0.2), (0.4, 0.75, 0.5), (0, 0.5, -0.8)))
    # she mirrors it: one long side, one foot off the ground
    for f, s in ((23, 1), (35, -1), (47, 1)):
        a.key(min(f + 5, 53), "out", hips=(-0.42 * s, 0.10, -0.45, 2, -16 * s, 9 * s), chest=(8, 6 * s, 10 * s), head=(-4, 0, 14 * s),
              left=UP if s > 0 else ((-1.95, 0.0, -0.4), (0.60, -0.55, 0.45), (0, 1, 0.1)))
        a.key(min(f + 4, 52), right_foot=(1.25, -0.25, 0.45, -30, 20) if s > 0 else (0.25, -0.35, 0, -16, 40), left_foot=(-0.35, -0.55, 0, 10, 40) if s > 0 else (-1.35, -0.45, 0.45, 30, 20))
        if f < 47:
            a.key(f + 11, "inout", hips=(-0.05 * s, -0.40, -0.35, -4, 4 * s, 0), chest=(-2, 4 * s, 0), head=(4, 0, 0), left=PLAY)
            a.key(f + 10, right_foot=(0.45, -0.15, 0, -20, 0), left_foot=(-0.50, -0.60, 0, 14, 0))
    p.point([(17, 1.45), (23, 1.2, (0, -0.2, 0)), (28, 1.35, (0, 0.45, 0)), (34, 1.2, (0, -0.2, 0)), (40, 1.35, (0, 0.45, 0)), (46, 1.2, (0, -0.2, 0)), (55, 1.35, (0, 0.45, 0))])
    # once round herself, and the chord is behind her
    a.key(57, "linear", hips=(0, -0.10, -0.55, 0, -150, 0), chest=(4, -34, 0), head=(0, -10, 0), gaze=0, left=((1.75, 0.3, -1.1), (0.80, 0.30, -0.45), (0, 1, 0.1)))
    a.key(63, "out", hips=(0, -0.65, -0.35, -10, -300, 0), chest=(-6, -20, 0), head=(4, 0, 0), right=((1.5, 1.7, -0.3), (0.4, 0.9, -0.1), (0.3, -0.1, -0.9)), left=((-1.5, -0.4, 0.5), (0.2, -0.3, 0.9), (0, 1, 0.1)))
    a.key(76, "inout", hips=(0, -0.75, -0.25, -24, -352, 0), chest=(-20, 0, 4), head=(14, 0, 0), right=((1.75, 0.3, 0.6), (0.8, 0.1, 0.5), (0.2, -0.8, -0.4)), left=((-1.55, -0.6, -0.5), (0.7, -0.5, 0.3), (0, 1, 0.1)))
    a.key(53, right_foot=(0.7, -0.4, 0.3, -40, 20), left_foot=(-0.35, -0.55, 0, 10, 50))
    a.key(17, gaze=1).key(80, gaze=0).key(110, gaze=1)
    p.settle(64, 61, turns=-1)
    a.key(57, right_foot=(0.35, 0.05, 0.45, -170, 20), left_foot=(-0.25, -0.55, 0.05, -120, 50))
    a.plant("right", 0, 15)
    a.within_reach(0.97)
    return p


def boss():
    """a lullaby: it rocks, it sinks, she walks up to it on the beat and puts it out with one fingertip"""
    p = Pair("melodin", "boss", "lute", "bramble_witch", 5.4, dict(meet=12, contact=24, hold=60, cut=64, free=90, length=130), blows=(0.3, 0.7))
    v, a = p.victim, p.a
    v.guard(0)
    v.key(0, **KNEEL)
    v.key(24, "inout", **{**KNEEL, "chest": (-6, 2, 2), "head": (12, 0, 2)})
    for f, s, low in ((36, 1, 0), (48, -1, 0.5), (60, 1, 1)):
        v.key(f, "inout", hips=(0.10 * s * (1 - low * 0.7), -0.94 - 0.02 * low, 0.20, 2, 6 * s, 5 * s * (1 - low * 0.6)), chest=(-10 - 16 * low, 8 * s * (1 - low), 14 * s * (1 - low * 0.8)), head=(4 - 26 * low, 4 * s, 18 * s * (1 - low * 0.5)), gaze=1 - low)
    v.key(48, "inout", right=((1.95, -1.25, -0.4), (0.4, -0.8, -0.3)), left=((-1.7, -1.35, -0.6), (-0.2, -0.8, -0.5)))
    v.key(64, "linear", hips=(0, -0.90, 0.40, 10, 0, 0), chest=(6, 0, 0), head=(20, 0, 0), right=((2.1, -0.6, -0.5), (0.7, 0.0, -0.4)), left=((-2.0, -0.6, -0.6), (-0.5, 0.0, -0.6)))
    v.key(70, "out", hips=(0, -0.93, 0.34, 8, 0, 0), chest=(2, 0, 0), head=(22, 0, 0))
    v.key(88, "in", **{**KNEEL, "hips": (0, -0.96, 0.20, 0, -4, 2), "chest": (-34, 4, 3), "head": (-26, 6, 6)})
    v.key(130, "inout", **{**KNEEL, **BEATEN})
    v.key(96, gaze=0).key(130, gaze=1)
    jaw(v, (0, -8), (24, -8), (36, -16), (42, -8), (50, -18), (60, -10), (66, -36), (80, -20), (90, -8), (130, -18))

    p.go((0, 0, 0, -7.6), (24, 0, 0, -7.6), (34, 0, 0, -7.0), (46, 0, 0, -6.0), (58, 0, 0, -5.1), (68, 0, 0, -5.1), (90, 0, 0, -6.2), (130, 0, 0, -6.2))
    p.guard(0)
    a.key(12, "out", hips=(0.15, -0.10, 0.20, 6, -30, -6), chest=(8, -14, 6), head=(-6, 20, -8), right=((1.6, 1.5, 0.2), (0.4, 0.9, 0.1), (0, 0.1, -1)), left=PLAY)
    a.key(18, "inout", hips=(0.15, -0.05, 0.25, 8, -34, -7), chest=(10, -16, 6), right=((1.55, 1.75, 0.3), (0.3, 0.95, 0.1), (0, 0.1, -1)))
    # one step, one beat, the whole body sways with the lute
    a.key(24, "linear", hips=(0, -0.25, -0.35, -6, 10, 0), chest=(0, 12, 0), head=(4, 0, 0))
    for f, s in ((36, 1), (48, -1)):
        a.key(f, "inout", hips=(-0.16 * s, -0.30, -1.0 if s > 0 else -2.1, -4, 14 * s, 5 * s), chest=(0, 10 * s, 6 * s), head=(4, 0, 12 * s), left=((-1.65, 0.55 if s > 0 else 0.0, -1.0), (0.90, 0.10 * s, -0.10), (0, 1, 0.1)))
    a.key(60, "inout", hips=(0, -0.20, -2.95, -6, 8, -2), chest=(-2, 14, -2), head=(2, 0, -8), left=((-1.75, 0.0, -0.3), (0.8, -0.3, 0.4), (0, 1, 0.1)))
    a.key(24, right_foot=(0.52, 0.2, 0, -24, 20), left_foot=(-0.62, -0.5, 0, 16, 24))
    a.key(25, right_foot=(0.52, 0.2, 0, -24, 25)).key(30, right_foot=(0.45, -0.75, 0.35, -12, 10)).key(35, right_foot=(0.40, -1.65, 0, -8, 0))
    a.key(36, left_foot=(-0.62, -0.5, 0, 16, 35)).key(42, left_foot=(-0.45, -1.65, 0.35, 10, 10)).key(47, left_foot=(-0.40, -2.65, 0, 8, 0))
    a.key(48, right_foot=(0.40, -1.65, 0, -8, 35)).key(53, right_foot=(0.42, -2.6, 0.35, -8, 10)).key(58, right_foot=(0.40, -3.45, 0, -6, 0))
    p.point([(24, 1.45), (30, 1.25, (0, 0.4, 0)), (36, 1.4, (0, -0.1, 0)), (42, 1.25, (0, 0.4, 0)), (48, 1.4, (0, -0.1, 0)), (54, 1.2, (0, 0.35, 0.1)), (60, 1.0, (0.05, 0.1, 0.1))])
    # the fingertip, and nothing more
    c = p.chest(64)
    a.key(64, "linear", hips=(0.0, -0.18, -2.95, -8, 16, 0), chest=(-4, 18, 0), head=(2, -10, 0), right=((0.55, c[1], c[2] + 2.0), (-0.05, 0.05, -1)))
    a.key(70, "out", hips=(0.0, -0.15, -2.90, -4, 12, 0), chest=(0, 14, 0), right=((0.75, c[1] + 0.35, c[2] + 2.3), (0.0, 0.5, -0.85)), left=((-1.7, 0.1, -2.7), (0.85, -0.2, 0.2), (0, 1, 0.1)))
    # turns on her heel before it has fallen
    a.key(68, gaze=1).key(78, gaze=0).key(104, gaze=0).key(130, gaze=1)
    a.key(82, "inout", hips=(0.05, -0.25, -2.0, 2, 150, 2), chest=(2, 16, 4), head=(0, 10, 4), right=((-1.4, 0.2, -2.6), (-0.7, 0.2, -0.3), (0.3, -0.8, 0.3)), left=((1.6, 0.5, -1.4), (-0.6, 0.3, 0.7), (0, 1, 0.1)))
    a.key(96, "inout", hips=(0.0, -0.15, -1.45, 4, 180, 5), chest=(4, 8, 6), head=(-4, 0, 6), right=((-1.45, -0.1, -0.7), (0.4, -0.3, 0.8), (0.4, -0.8, 0.2)), left=((1.65, 0.45, -0.7), (-0.9, -0.2, 0.2), (0, 1, 0.1)))
    a.key(72, right_foot=(0.40, -3.45, 0, -6, 20), left_foot=(-0.40, -2.65, 0, 8, 30))
    a.key(78, left_foot=(-0.1, -2.3, 0.3, 90, 20)).key(83, left_foot=(0.45, -1.45, 0, 170, 0), right_foot=(0.40, -3.45, 0, 60, 45))
    a.key(89, right_foot=(-0.1, -2.2, 0.35, 150, 20)).key(95, right_foot=(-0.45, -1.25, 0, 190, 0)).key(106, left_foot=(0.45, -1.45, 0, 170, 10))
    p.settle(122, 114, turns=1)
    a.key(118, right_foot=(0.1, -1.3, 0.2, 300, 20)).key(110, right_foot=(-0.45, -1.25, 0, 190, 30))
    a.plant("left", 0, 36).plant("right", 0, 25).plant("right", 35, 48).plant("left", 47, 72).plant("right", 58, 72).plant("left", 83, 106).plant("right", 95, 110)
    a.within_reach(0.97)
    return p
