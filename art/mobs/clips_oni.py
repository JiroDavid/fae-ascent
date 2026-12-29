"""How the Oni moves: a heavy drinker's calm, then the whole back behind one blow. The club is dragged, hauled, never waved.
Space: +x his right, +y up, -z forward, the floor at -3, angles pitch yaw roll. One unit is 1.5 studs in the game."""
from math import cos, pi, sin

import home
from loose import swing
from biped import Biped

STANCE = {
    "hips": (0.05, -0.24, 0.05, -9, -14, 0), "chest": (-15, -8, 2), "head": (8, 2, 0), "gaze": (1,),
    "right": ((1.85, -0.72, -0.30), (0.62, -0.52, -0.58)), "left": ((-1.62, -0.72, -0.62), (0.25, -0.1, -1)),
    "grip": (0,), "grip_at": (0.62,), "ride": (0,),
    "right_foot": (0.82, 0.42, 0, -28, 0), "left_foot": (-0.78, -0.42, 0, 14, 0),
    "right_elbow": (0.9, -0.5, 0.6), "left_elbow": (-0.9, -0.6, 0.6), "right_knee": (0.45, 0, -1), "left_knee": (-0.45, 0, -1),
}


def make(joints):
    m = Biped(joints, weapon=(4.1, 0.95), stance=STANCE, extras=("Jaw", "Flap"), kind="oni", ball=.72, sizes={
        "UpperTorso": (2.1, 1.9, 1.5), "LowerTorso": (1.7, 0.7, 1.2), "Head": (1.1, 1.0, 1.2), "RightHand": (0.6, 0.6, 0.7), "LeftHand": (0.6, 0.8, 0.7)})
    clips = []

    def add(c):
        clips.append(c)
        return c

    def tilt(a, b, x):
        return tuple(p + (q - p) * x for p, q in zip(a, b))

    # ------------------------------------------------ loops
    def idle(f):
        t = 2 * pi * f / 192
        b, slow = sin(2 * t), sin(t)
        s = STANCE
        look = max(0, sin(t - 0.9)) ** 3
        return {"hips": (0.05 + 0.05 * slow, -0.25 - 0.035 * b, 0.05, -9 - b, -14 + 2 * slow, -1.5 * slow),
                "chest": (-15 + 4.5 * sin(2 * t - 0.5), -8 - 3 * slow, 2 + 1.5 * slow), "head": (8 - 3 * sin(2 * t - 0.9), 2 + 12 * look, 7 * look),
                "right": ((1.85, -0.72 + 0.05 * sin(2 * t - 0.6), -0.30), (0.62, -0.53, -0.58)),
                "left": ((-1.64 - 0.05 * sin(2 * t - 0.7), -0.72 + 0.10 * sin(2 * t - 0.8), -0.62 - 0.05 * slow), (0.25 + 0.1 * slow, -0.1 - 0.12 * sin(2 * t - 1.2), -1))}
    c = add(m.made("idle", 192, idle))
    for f, a in ((0, -2), (48, -7), (96, -2), (144, -8), (192, -2)):
        c.extra("Jaw", f, (a, 0, 0))

    def leg(p, stride, duty, lift, side, wide, turn):
        """p 0..1: on the ground for duty of the time, moving back with it; then through the air."""
        p %= 1
        reach = stride * duty
        if p < duty:
            x = p / duty
            z = -reach / 2 + reach * x
            return (side * wide, z, 0, turn, max(0, (x - 0.62) / 0.38) ** 1.5 * 42)
        x = (p - duty) / (1 - duty)
        # leaves toe first with the heel still up, comes down flat
        return (side * wide, swing(stride, duty, x), lift * max(0, sin(pi * x)) ** 0.85, turn * (1 - 0.3 * sin(pi * x)), 42 * max(0, 1 - x * 2.4))

    WALK, WALK_STRIDE = 72, 3.0

    def walk(f):
        p = f / WALK
        t = 2 * pi * p
        # p = 0: his left foot comes down in front
        return {"hips": (0.14 * sin(t), -0.36 + 0.08 * cos(2 * t - 2.4), 0, -12, 13 * cos(t), 4 * sin(t)),
                "chest": (-14 + 2.5 * cos(2 * t - 1.8), -20 * cos(t - 0.35) - 6, -5 * sin(t - 0.3)), "head": (10 - 2 * cos(2 * t - 1.2), 0, 2 * sin(t)),
                "right": ((1.80 + 0.06 * sin(t), -0.80 + 0.05 * cos(2 * t), 0.12 - 0.22 * cos(t - 0.3)), (0.62, -0.46, 0.50)),
                "left": ((-1.62, -0.78 + 0.14 * abs(sin(t)), -0.35 + 0.72 * cos(t - 0.35)), (0.3, -0.25 + 0.3 * cos(t), -1)),
                "left_foot": leg(p, WALK_STRIDE, 0.60, 0.42, -1, 0.62, 10), "right_foot": leg(p + 0.5, WALK_STRIDE, 0.60, 0.42, 1, 0.66, -14)}
    c = add(m.made("walk", WALK, walk))
    c.mark("stride", 0)
    c.stride = WALK_STRIDE
    for f in (0, 72):
        c.extra("Jaw", f, (-3, 0, 0))

    def run_pose(p, stride, low=0.0, wide=0.0):
        """low 0 is his run, 1 is the charge with the horns down."""
        t = 2 * pi * p
        return {"hips": (0.08 * sin(t), -0.34 - 0.22 * low + 0.17 * cos(2 * t - 2.9), 0, -26 - 22 * low, 17 * cos(t), 4 * sin(t)),
                "chest": (-14 - 10 * low + 5 * cos(2 * t - 2.4), -27 * cos(t - 0.4) * (1 - .45 * low) - 4, -5 * sin(t - 0.3)), "head": (10 - 34 * low, 0, 2 * sin(t)),
                "right": (tilt((1.75, -0.62 + 0.10 * cos(2 * t - 2), 0.50 - 0.30 * cos(t - 0.3)), (1.72, -0.55 + 0.08 * cos(2 * t - 2), 0.85), low), (0.42, -0.18 + 0.05 * cos(2 * t), 0.9)),
                "left": (tilt((-1.50, -0.45 + 0.30 * abs(sin(t)), -0.30 + 0.75 * cos(t - 0.35)), (-1.45, -1.05 + 0.08 * cos(2 * t), -0.75 - 0.35 * cos(t)), low), (0.25, -0.1, -1)),
                "left_foot": leg(p, stride, 0.38, 0.72, -1, 0.50 + wide, 6), "right_foot": leg(p + 0.5, stride, 0.38, 0.72, 1, 0.54 + wide, -8)}
    RUN, RUN_STRIDE = 36, 4.9
    c = add(m.made("run", RUN, lambda f: run_pose(f / RUN, RUN_STRIDE)))
    c.stride = RUN_STRIDE
    for f, a in ((0, -10), (18, -4), (36, -10)):
        c.extra("Jaw", f, (a, 0, 0))

    # ------------------------------------------------ attacks
    # swing: the club goes round behind him, the left hand measures the distance, then hips, chest, arm, stone
    c = add(m.clip("attack_swing", 96))
    c.guard(0)
    c.key(5, "out", hips=(0.16, -0.34, 0.16, -4, -30, 2), chest=(-4, -26, 4), head=(4, 8, 0))
    c.key(9, "out", right=((2.0, 0.10, 0.75), (0.75, 0.10, 0.65)), left=((-0.75, 0.35, -1.75), (0.3, 0.8, -0.7)))
    c.key(16, "out", hips=(0.26, -0.44, 0.26, 2, -42, 4), chest=(2, -44, 8), head=(2, 16, -4), left_foot=(-0.70, -0.62, 0, 4, 0))
    c.key(20, "out", right=((2.0, 0.55, 1.10), (0.86, 0.22, 0.45)), left=((-0.55, 0.50, -1.95), (0.3, 0.9, -0.5)))
    c.key(33, "linear", hips=(0.30, -0.50, 0.30, 3, -47, 5), chest=(4, -50, 9), head=(0, 20, -5), right=((1.95, 0.62, 1.22), (0.80, 0.27, 0.55)), left=((-0.45, 0.45, -2.0), (0.3, 0.9, -0.5)))
    c.key(33, left_foot=(-0.70, -0.62, 0, 4, 0), right_foot=(0.82, 0.42, 0, -28, 0))
    c.key(38, "in", hips=(0.05, -0.46, -0.10, -8, -14, 0), chest=(-6, -28, 2), left=((-1.5, 0.1, -1.2), (0.1, 0.2, -1)))
    c.key(38, "in", right=((2.0, 0.25, 0.05), (0.98, 0.10, 0.05)), left_foot=(-0.72, -1.05, 0.34, 6, 0))
    c.key(41, left_foot=(-0.74, -1.30, 0, 10, 0), right_foot=(0.88, 0.80, 0, -34, 35))
    c.hit(43, hips=(-0.10, -0.52, -0.42, -14, 24, -3), chest=(-10, 26, -5), head=(4, -10, 4), right=((0.75, -0.20, -1.72), (0.10, -0.12, -1)))
    c.key(46, "linear", right=((-0.55, -0.12, -1.95), (-0.90, 0.02, -0.55)), left=((-1.85, 0.05, 0.35), (-0.4, 0.2, -1)))
    c.key(50, "out", hips=(-0.16, -0.50, -0.40, -12, 46, -5), chest=(-6, 50, -8), head=(2, -28, 5), right=((-1.45, 0.42, -1.10), (-0.88, 0.42, 0.62)), left=((-1.75, -0.05, 0.70), (-0.6, 0.1, -0.8)))
    c.key(58, "out", hips=(-0.16, -0.50, -0.36, -10, 50, -5), chest=(-4, 56, -8), right=((-1.38, 0.62, -0.95), (-0.70, 0.58, 0.74)))
    c.mark("release", 37).mark("trail_on", 38).mark("trail_off", 48).mark("recover", 57)
    c.key(66, "inout", hips=(-0.10, -0.38, -0.30, -14, 30, -2), chest=(-14, 30, -4), head=(8, -14, 0), right=((0.25, -0.20, -1.95), (-0.30, 0.05, -1)), left=((-1.8, -0.35, 0.1), (-0.1, 0, -1)))
    c.key(66, left_foot=(-0.74, -1.30, 0, 10, 0), right_foot=(0.88, 0.80, 0, -34, 35))
    c.key(80, "inout", hips=(0.05, -0.34, -0.02, -14, 0, 0), chest=(-20, -2, 0), right=((1.80, -0.60, -1.05), (0.45, -0.48, -0.85)))
    c.key(78, right_foot=(0.88, 0.45, 0, -28, 0), left_foot=(-0.74, -1.30, 0, 10, 0))
    c.key(92, right_foot=(0.88, 0.45, 0, -28, 0), left_foot=(-0.78, -0.42, 0, 14, 0))
    c.guard(96, "inout")
    for f, a in ((0, -2), (18, -14), (36, -20), (43, -34), (56, -26), (72, -4), (96, -2)):
        c.extra("Jaw", f, (a, 0, 0))

    # slam: up on his toes with both hands, a long breath at the top, then he falls into it
    c = add(m.clip("attack_slam", 138))
    c.guard(0)
    c.key(8, "out", hips=(0, -0.62, 0.05, -20, 0, 0), chest=(-22, -4, 0), head=(16, 0, 0), right=((0.95, -0.95, -1.35), (0.35, -0.55, -0.9)), left=((-0.2, -0.95, -1.5), (0.3, 0, -1)), grip=0)
    c.key(14, "inout", grip=1)
    c.key(16, right_foot=(0.92, 0.35, 0, -26, 0), left_foot=(-0.92, -0.20, 0, 22, 0))
    c.key(26, "inout", hips=(0, -0.20, 0.05, 2, 0, 0), chest=(4, 0, 0), head=(6, 0, 0), right=((0.40, 0.95, -1.35), (0.05, 0.75, -0.75)))
    c.key(38, "out", hips=(0, 0.02, 0.20, 12, 0, 0), chest=(20, 0, 0), head=(-14, 0, 0), right=((0.28, 2.35, -0.10), (0.04, 0.72, 0.72)), right_foot=(0.92, 0.35, 0, -26, 18), left_foot=(-0.92, -0.20, 0, 22, 12))
    c.key(56, "linear", hips=(0, 0.06, 0.26, 15, 0, 0), chest=(25, 0, 0), head=(-18, 0, 0), right=((0.26, 2.38, 0.06), (0.03, 0.52, 0.86)), right_foot=(0.92, 0.35, 0, -26, 24), left_foot=(-0.92, -0.20, 0, 22, 18))
    c.key(61, "in", hips=(0, -0.10, -0.10, -6, 0, 0), chest=(4, 0, 0), head=(-4, 0, 0), right=((0.26, 2.05, -1.05), (0.02, 0.98, -0.25)), left_foot=(-0.92, -0.62, 0.18, 20, 0))
    c.key(64, left_foot=(-0.92, -0.95, 0, 20, 0), right_foot=(0.92, 0.35, 0, -26, 30))
    c.hit(66, hips=(0, -0.72, -0.48, -34, 0, 0), chest=(-34, 0, 0), head=(26, 0, 0), right=((0.24, -1.42, -2.05), (0.0, -0.30, -1)), path="root")
    c.key(69, "out", hips=(0, -0.80, -0.50, -37, 0, 0), chest=(-38, 0, 0), right=((0.24, -1.30, -2.05), (0.0, -0.20, -1)), path="root")
    c.key(73, "inout", hips=(0, -0.76, -0.50, -35, 0, 0), chest=(-34, 0, 0), right=((0.24, -1.44, -2.05), (0.0, -0.29, -1)), path="root")
    c.key(92, "linear", hips=(0, -0.70, -0.46, -33, 0, 0), chest=(-30, 0, 0), head=(20, 0, 0), right=((0.24, -1.43, -2.04), (0.0, -0.29, -1)), path="root")
    c.mark("release", 59).mark("trail_on", 60).mark("trail_off", 68).mark("recover", 92)
    c.key(98, "out", hips=(0, -0.66, -0.15, -22, 6, 0), chest=(-26, 4, 0), head=(14, 0, 0), right=((0.35, -1.25, -1.72), (0.03, -0.32, -1)), grip=1)
    c.key(98, left_foot=(-0.92, -0.95, 0, 20, 0), right_foot=(0.92, 0.35, 0, -26, 10))
    c.key(110, "inout", hips=(0.05, -0.48, 0.10, -16, -4, 0), chest=(-20, -6, 0), right=((0.95, -0.95, -1.45), (0.30, -0.38, -0.95)), grip=0.8)
    c.key(118, "inout", grip=0, left_foot=(-0.78, -0.42, 0, 14, 0), right_foot=(0.92, 0.35, 0, -26, 0))
    c.guard(138, "inout")
    for f, a in ((0, -2), (12, -4), (36, -30), (56, -36), (64, -8), (66, -4), (74, -22), (92, -10), (138, -2)):
        c.extra("Jaw", f, (a, 0, 0))

    # charge: head down, one foot scrapes the ground twice, then everything runs
    def ground(f):
        return run_pose(((f - 54) / 17.0 + 0.80) % 1, 6.6, 1.0, 0.05)
    c = add(m.clip("attack_charge", 156))
    c.guard(0)
    c.key(10, "out", hips=(0, -0.30, 0.25, 6, 0, 0), chest=(14, 0, 0), head=(-20, 0, 0), right=((1.95, -0.35, 0.15), (0.75, -0.35, 0.40)), left=((-1.95, 0.05, -0.05), (-0.4, 0.4, -1)))
    c.key(20, "linear", hips=(0, -0.28, 0.30, 8, 0, 0), chest=(17, 0, 0), head=(-24, 0, 0))
    c.key(30, "inout", hips=(0, -0.58, 0.20, -36, -6, 0), chest=(-26, 0, 0), head=(-30, 0, 0), right=((1.72, -0.72, 0.85), (0.42, -0.24, 0.9)), left=((-1.25, -0.95, -1.20), (0.3, 0, -1)))
    c.key(20, right_foot=(0.82, 0.42, 0, -28, 0), left_foot=(-0.78, -0.42, 0, 14, 0))
    c.key(25, right_foot=(0.70, -0.20, 0.42, -10, 0))
    c.key(31, "in", right_foot=(0.72, 0.95, 0.02, -10, 25))
    c.key(37, right_foot=(0.70, -0.20, 0.42, -10, 0))
    c.key(43, "in", right_foot=(0.72, 1.05, 0.02, -10, 25))
    c.key(42, "linear", hips=(0, -0.66, 0.32, -40, 4, 0), chest=(-28, 2, 0), head=(-32, 0, 0))
    c.key(50, "inout", hips=(0, -0.74, 0.40, -42, 0, 0), chest=(-28, 0, 0), head=(-34, 0, 0), right=((1.72, -0.58, 0.92), (0.42, -0.20, 0.9)), left=((-1.35, -1.15, -1.0), (0.3, 0.1, -1)))
    c.key(50, right_foot=(0.72, 1.05, 0, -10, 30), left_foot=(-0.70, -0.42, 0, 10, 0))
    for f in range(54, 106, 1):
        pose = ground(f)
        c.key(f, "linear", **{k: pose[k] for k in ("hips", "chest", "head", "right", "left", "right_foot", "left_foot")})
    c.key(110, "out", hips=(0, -0.70, 0.45, 14, 22, 4), chest=(0, 16, 4), head=(-4, -14, 0), right=((1.85, -0.35, 0.10), (0.92, -0.25, 0.1)), left=((-1.75, 0.45, -0.85), (-0.2, 0.7, -0.8)))
    c.key(109, "out", left_foot=(-0.70, -0.85, 0, -38, 0), right_foot=(0.95, 0.15, 0, -50, 0))
    c.key(122, "out", hips=(0, -0.78, 0.35, 8, 26, 3), chest=(-8, 18, 3), head=(4, -18, 0), right=((1.85, -0.62, -0.25), (0.78, -0.40, -0.35)))
    c.key(122, left_foot=(-0.70, -0.85, 0, -38, 0), right_foot=(0.95, 0.15, 0, -50, 0))
    c.key(134, "inout", hips=(0.05, -0.42, 0.10, -18, 0, 0), chest=(-26, -2, 0), head=(14, 0, 0), left=((-1.55, -0.85, -0.75), (0.25, -0.1, -1)))
    c.key(138, left_foot=(-0.78, -0.42, 0, 14, 0), right_foot=(0.95, 0.15, 0, -50, 0))
    c.guard(156, "inout")
    c.mark("release", 54).mark("recover", 105).mark("step1", 31).mark("step2", 43)
    for f, a in ((0, -2), (10, -36), (22, -38), (30, -6), (52, -6), (60, -28), (104, -28), (114, -10), (134, -18), (156, -2)):
        c.extra("Jaw", f, (a, 0, 0))

    # ------------------------------------------------ taking blows. way: where the blow pushes him
    ways = {"front": (0, 1), "back": (0, -1), "right": (-1, 0), "left": (1, 0)}
    s = STANCE

    def shifted(base, *d):
        return tuple(a + b for a, b in zip(base, d))

    for side, (x, z) in ways.items():
        c = add(m.clip("hit_light_" + side, 21))
        c.guard(0)
        yaw = -14 if side in ("front", "right") else 14
        c.key(2, "expo", hips=shifted(s["hips"], x * .26, -.08, z * .26, z * 13, yaw * .6, -x * 12), chest=(-15 + z * 28, -8 + yaw * 1.5, 2 - x * 24), head=(8 + z * 24, yaw, -x * 24))
        c.key(3, "expo", right=((1.95 + x * .4, -0.45, -0.25 + z * .5), (0.70, -0.40 + z * .1, -0.45)), left=((-1.85 + x * .4, -0.25, -0.60 + z * .5), (0.1, 0.4, -1)))
        c.key(8, "inout", hips=shifted(s["hips"], x * .20, -.10, z * .20, z * 8, yaw * .4, -x * 8), chest=(-15 + z * 14, -8 + yaw, 2 - x * 12), head=(8 + z * 8, yaw * .4, -x * 8))
        c.key(14, "inout", hips=shifted(s["hips"], -x * .04, -.05, -z * .04, -z * 3, 0, x * 2), chest=(-15 - z * 5, -8, 2 + x * 4), head=(8 - z * 4, 0, x * 3))
        c.guard(21, "inout")
        for f, a in ((0, -2), (3, -22), (12, -8), (21, -2)):
            c.extra("Jaw", f, (a, 0, 0))

    for side, (x, z) in ways.items():
        c = add(m.clip("hit_heavy_" + side, 48))
        c.guard(0)
        yaw = -26 if side in ("front", "right") else 26
        c.key(2, "expo", hips=shifted(s["hips"], x * .5, -.16, z * .5, z * 24, yaw * .7, -x * 22), chest=(-15 + z * 38, -8 + yaw * 1.4, 2 - x * 32), head=(8 + z * 30, yaw * .8, -x * 30))
        c.key(4, "expo", right=((2.25 + x * .5, 0.15, 0.05 + z * .7), (0.85, 0.05 + z * .15, -0.25)), left=((-2.15 + x * .5, 0.45, -0.35 + z * .7), (-0.3, 0.8, -0.6)))
        # the foot on the far side catches him
        if side == "front":
            a, b = {"right_foot": (0.86, 1.15, 0, -34, 0)}, {"left_foot": (-0.78, 0.15, 0, 14, 0)}
        elif side == "back":
            a, b = {"left_foot": (-0.78, -1.25, 0, 10, 0)}, {"right_foot": (0.80, -0.35, 0, -20, 0)}
        elif side == "right":
            a, b = {"left_foot": (-1.55, -0.30, 0, 24, 0)}, {"right_foot": (0.25, 0.42, 0, -20, 0)}
        else:
            a, b = {"right_foot": (1.60, 0.35, 0, -36, 0)}, {"left_foot": (-0.20, -0.42, 0, 8, 0)}
        first, second = next(iter(a)), next(iter(b))
        c.key(3, **{first: s[first]})
        c.key(11, **a)
        c.key(11, **{second: s[second]})
        c.key(18, **b)
        c.key(12, "out", hips=shifted(s["hips"], x * .62, -.42, z * .62, z * 12, yaw * .5, -x * 11), chest=(-15 + z * 10, -8 + yaw, 2 - x * 12), head=(8 + z * 2, yaw * .3, -x * 8))
        c.key(16, "inout", right=((1.95 + x * .6, -0.62, -0.30 + z * .6), (0.66, -0.42, -0.50)), left=((-1.75 + x * .6, -0.55, -0.60 + z * .6), (0.1, 0.1, -1)))
        c.key(24, "inout", hips=shifted(s["hips"], x * .55, -.40, z * .55, -8, yaw * .2, -x * 3), chest=(-28, -8, 2), head=(16, 0, 0))
        c.key(28, **a)
        c.key(28, **b)
        c.key(38, **{first: s[first]})
        c.key(38, **b)
        c.guard(48, "inout")
        for f, w in ((0, -2), (3, -34), (16, -12), (30, -16), (48, -2)):
            c.extra("Jaw", f, (w, 0, 0))

    # dazed on his feet: knees go, the club is what holds him up
    c = add(m.clip("stagger", 48))
    c.guard(0)
    c.key(4, "expo", hips=(0.1, -0.35, 0.40, 14, -30, 6), chest=(12, -26, 10), head=(22, -20, 14), right=((2.15, -0.10, 0.1), (0.80, -0.2, -0.3)), left=((-2.1, 0.35, -0.2), (-0.2, 0.7, -0.7)))
    c.key(4, right_foot=s["right_foot"])
    c.key(13, right_foot=(1.0, 0.95, 0, -36, 0))
    c.key(20, "inout", hips=(-0.15, -0.62, 0.30, -14, 8, -6), chest=(-32, 10, -8), head=(-14, 14, -14), right=((1.75, -0.80, -0.30), (0.45, -0.58, -0.62)), left=((-1.35, -1.25, -0.70), (0.2, -0.4, -1)))
    c.key(33, "inout", hips=(0.16, -0.66, 0.32, -16, -10, 5), chest=(-34, -8, 6), head=(-18, -12, 12), right=((1.80, -0.85, -0.25), (0.45, -0.56, -0.62)), left=((-1.40, -1.35, -0.60), (0.2, -0.5, -1)))
    c.key(48, "inout", hips=(-0.04, -0.68, 0.32, -16, 2, -3), chest=(-36, 2, -4), head=(-20, 4, -8), right=((1.75, -0.86, -0.28), (0.45, -0.55, -0.62)), left=((-1.36, -1.38, -0.62), (0.2, -0.5, -1)))
    for f, w in ((0, -2), (4, -30), (20, -14), (34, -20), (48, -16)):
        c.extra("Jaw", f, (w, 0, 0))

    # on one knee, both hands on the club that stands in the ground in front of him
    KNEEL = dict(hips=(0.0, -1.02, 0.30, -10, -8, 0), chest=(-34, 4, 3), head=(-22, 6, 8), right=((1.35, 0.15, -1.35), (0.60, -0.78, -0.30)),
                 left=((-1.05, -1.35, -1.25), (0.3, -0.5, -1)), grip=0.0, right_foot=(0.62, 1.42, 0.12, -6, 62), left_foot=(-0.72, -0.72, 0, 12, 0))
    c = add(m.clip("kneel", 18))
    c.guard(0)
    c.key(3, "expo", hips=(0.05, -0.30, 0.28, 8, -18, 2), chest=(2, -14, 4), head=(20, -10, 6))
    c.key(9, right=((1.75, 0.35, -1.0), (0.65, -0.55, -0.45)), right_foot=(0.70, 1.30, 0.10, -10, 50))
    c.key(14, "in", **{k: v for k, v in KNEEL.items() if k in ("hips", "chest", "head", "right", "left", "right_foot", "left_foot")})
    c.key(18, "out", **{**KNEEL, "chest": (-38, 4, 3), "head": (-26, 6, 8)})
    for f, w in ((0, -2), (4, -28), (18, -14)):
        c.extra("Jaw", f, (w, 0, 0))

    # ------------------------------------------------ off his feet
    LIE = dict(hips=(0, -1.22, 0.55, 86, 6, 0), chest=(-12, 4, 0), head=(-34, 12, 0), gaze=0.0, ride=1.0,
               right=((2.2, 0.05, -0.30), (0.88, -0.35, 0.32), "hips"), left=((-2.15, 0.25, -0.35), (-0.3, 0.6, -0.7), "hips"),
               right_foot=(0.85, -0.55, 0.22, -30, 0), left_foot=(-0.72, -0.20, 0.0, 26, 0))
    c = add(m.clip("launched", 37))
    c.lies = True
    c.guard(0)
    c.key(2, "expo", hips=(0, 0.5, 0.2, 26, -10, 0), chest=(24, -10, 0), head=(26, 0, 0), ride=0.6)
    c.key(4, "expo", right=((2.3, 0.3, 0.2), (0.8, 0.3, -0.3), "hips"), left=((-2.2, 0.7, 0.0), (-0.4, 0.8, -0.4), "hips"))
    c.key(8, "out", ride=1, gaze=0, right_foot=(0.75, -0.75, 0.55, -20, 0), left_foot=(-0.65, -0.15, 0.35, 16, 0))
    c.key(16, "out", hips=(0, 3.1, 0.42, 72, -4, 3), chest=(-12, 0, 0), head=(-20, 0, 0))
    c.key(20, "flow", right=((2.0, 1.2, -0.9), (0.7, 0.6, -0.4), "hips"), left=((-1.9, 1.3, -1.0), (-0.3, 0.9, -0.4), "hips"), right_foot=(0.80, -1.15, 0.85, -20, 0), left_foot=(-0.70, -0.85, 0.65, 16, 0))
    c.key(33, "in", **{k: LIE[k] for k in ("hips", "right_foot", "left_foot")})
    c.key(33, "in", chest=(-8, 4, 0), head=(-26, 12, 0))
    c.key(35, "out", right=LIE["right"], left=LIE["left"])
    c.key(37, "out", **LIE)
    for f, w in ((0, -2), (3, -34), (30, -20), (37, -26)):
        c.extra("Jaw", f, (w, 0, 0))

    def downed(f):
        b = sin(2 * pi * f / 90)
        out = dict(LIE)
        out["chest"] = (-12 + 3 * b, 4, 0)
        out["head"] = (-34 - 2 * b, 12, 0)
        return out
    c = add(m.made("downed", 90, downed))
    c.lies = True
    for f, w in ((0, -26), (45, -18), (90, -26)):
        c.extra("Jaw", f, (w, 0, 0))

    c = add(m.clip("rise", 36))
    c.lies = True
    c.key(0, **LIE)
    for n in ("grip", "grip_at", "right_elbow", "left_elbow", "right_knee", "left_knee"):
        c.key(0, **{n: s[n]})
    # rolls up over his seat, one hand behind him, then the feet are under him
    c.key(10, "inout", hips=(0.0, -1.30, 0.45, 42, 10, -8), chest=(-30, 6, 0), head=(-26, 0, 0), left=((-1.35, 0.1, -1.15), (0.2, 0.4, -1), "hips"), right=((2.0, -0.2, -0.3), (0.72, -0.35, -0.3), "hips"))
    c.key(9, ride=0.55, gaze=0.3)
    c.key(17, "inout", ride=0, gaze=1)
    c.key(12, right_foot=(0.90, -0.62, 0.10, -28, 0), left_foot=(-0.85, -0.85, 0.05, 20, 0))
    c.key(18, "inout", hips=(0, -1.06, 0.18, -22, 0, 0), chest=(-34, 0, 0), head=(6, 0, 0), right=((1.85, -1.15, -0.85), (0.60, -0.30, -0.70)), left=((-1.25, -1.30, -1.30), (0.2, -0.1, -1)), right_foot=(0.92, -0.30, 0, -28, 0), left_foot=(-0.85, -0.70, 0, 18, 0))
    c.key(27, "inout", hips=(0.02, -0.50, 0.05, -20, -8, 0), chest=(-26, -4, 0), head=(10, 0, 0), right_foot=(0.82, 0.42, 0, -28, 0))
    c.guard(36, "inout")
    for f, w in ((0, -26), (18, -20), (36, -2)):
        c.extra("Jaw", f, (w, 0, 0))

    # driven face down into the ground
    FACE = dict(hips=(0, -1.32, -0.35, -84, 0, 4), chest=(-4, 0, 4), head=(18, 34, 0), gaze=0.0, ride=1.0,
                right=((2.0, 0.85, -0.45), (0.80, 0.55, -0.30), "hips"), left=((-1.95, 0.95, -0.20), (-0.3, 0.9, 0.2), "hips"),
                right_foot=(0.80, 0.10, 0.0, -30, 0), left_foot=(-0.72, 0.30, 0.25, 20, 0))
    c = add(m.clip("slammed", 8))
    c.lies = True
    c.guard(0)
    c.key(2, "linear", ride=0.7, gaze=0, hips=(0, -0.45, -0.15, -42, 0, 2), chest=(-26, 0, 0), head=(-14, 6, 0))
    c.key(5, "in", **FACE)
    c.key(8, "out", **{**FACE, "hips": (0, -1.28, -0.35, -83, 0, 4), "chest": (2, 0, 4)})
    for f, w in ((0, -2), (5, -30), (8, -18)):
        c.extra("Jaw", f, (w, 0, 0))

    # held on a blade: arched, on his toes, shaking
    def pinned(f):
        t = 2 * pi * f / 60
        q = 0.02 * sin(9 * t)
        return dict(hips=(q, -0.28 + 0.03 * sin(t), 0.12, 16 + 1.5 * sin(t), -6, 2), chest=(20 + 3 * sin(t + .4), -6, 2 + 2 * sin(9 * t) * .4), head=(24 + 4 * sin(2 * t), 0, 8), gaze=0.2,
                    right=((2.05, -0.75 + q, 0.35), (0.55, -0.65, 0.25)), left=((-1.75, 0.10 + 0.08 * sin(3 * t), -0.75), (0.2, 0.7, -0.8)),
                    right_foot=(0.82, 0.55, 0, -28, 30), left_foot=(-0.78, -0.30, 0, 14, 22))
    c = add(m.made("pinned", 60, pinned))
    for f, w in ((0, -30), (30, -22), (60, -30)):
        c.extra("Jaw", f, (w, 0, 0))

    # death: the club drops, both knees, then the face
    c = add(m.clip("death", 54))
    c.lies = True
    c.guard(0)
    c.key(3, "expo", hips=(0.05, -0.20, 0.30, 16, -16, 3), chest=(18, -12, 4), head=(28, 0, 6), right=((2.1, -0.2, 0.0), (0.75, -0.4, -0.3)), left=((-1.9, 0.3, -0.4), (-0.1, 0.7, -0.7)))
    c.key(14, "in", hips=(0, -1.05, 0.25, -4, -4, 0), chest=(-8, 0, 0), head=(-18, 0, 4), right=((1.75, -1.35, -0.25), (0.70, -0.40, -0.35)), left=((-1.45, -1.35, -0.30), (0.1, -0.5, -1)))
    c.key(14, right_foot=(0.66, 1.25, 0.12, -10, 60), left_foot=(-0.66, 1.15, 0.12, 10, 60))
    c.key(24, "inout", hips=(0, -1.08, 0.20, -12, 0, 0), chest=(-18, 0, 2), head=(-30, 0, 6))
    c.key(24, ride=0, gaze=0.3)
    c.key(37, "in", ride=1, gaze=0, hips=FACE["hips"], chest=(-6, 0, 4), head=(12, 30, 0), right=FACE["right"], left=FACE["left"], right_foot=(0.72, 0.15, 0.15, -14, 0), left_foot=(-0.72, 0.25, 0.10, 14, 0))
    c.key(42, "out", hips=(0, -1.22, -0.35, -82, 0, 5), chest=(3, 0, 4))
    c.key(48, "in", hips=(0, -1.32, -0.35, -84, 0, 4), chest=(-3, 0, 4), head=(18, 36, 0), right_foot=(0.78, 0.10, 0.0, -26, 0), left_foot=(-0.74, 0.20, 0.0, 22, 0))
    c.key(54, "linear", hips=(0, -1.33, -0.35, -84, 0, 4))
    for f, w in ((0, -2), (4, -34), (24, -22), (54, -14)):
        c.extra("Jaw", f, (w, 0, 0))
    home.oni(m, add, STANCE)
    return m, clips
