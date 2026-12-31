"""The first moves for the six block body.

    python3 moves6.py --sheet m1_1 [--frames 0,10,20] [--views game,side] [--px 230] [--out FILE]     (numpy, Pillow)
    python3 moves6.py --check                 reach and floor of every clip
    python3 moves6.py --check --gate          exit 1 past the limits (gate6.py)
    python3 moves6.py --export                writes src/shared/Data/Clips6.luau

What makes them read, measured frame by frame on the owner's reference films: a slow pull back that keeps creeping, the
blow itself in two to four frames of sixty with the hips a frame ahead of the blade, then the pose stands for a third of a
second and only settles. Legs are wide, the torso turns a hundred degrees, the free arm throws itself the other way.
"""
import importlib
import math
import os
import re
import sys

from clip6 import Six, fist, pack, lua, HERE
import clip6
from heavy6 import Heavy, way
from hammer6 import HAMMER, hammer_idle, hammer_1, hammer_2, hammer_3, hammer_4, hammer_5
import skills6
import body6 as B
import rigmath as R

DOWN, UP = (0, -1, 0), (0, 1, 0)

# ---------------------------------------------------------------- greatsword (cindren)
# the blade lies on the shoulder, the fist in front of it carries the handle; the free fist is up
SWORD = {
    "hips": (0.05, -0.42, 0.1, -5, -30, 2), "head": (0, 0, 0),
    "right": fist("right", (0.05, -0.5, -0.86), (0.3, 0.72, 0.62), (0.7, -0.5, 0.2)),
    "left": fist("left", (0.1, -0.45, -0.9), (0.1, 0.6, -0.8)),
    "right_foot": (1.0, 0.8, 0, -38), "left_foot": (-0.75, -0.95, 0, 6)}


# in both hands in front of the belly, leaning over his right shoulder: the same hold when he stands and when he walks
LEAN = (-38, 47)


def idle():
    """He stands ready, both fists low. The weight pulls the tip down with every breath out."""
    from math import sin, tau
    n = 168
    c = Six("idle", "greatsword", n, SWORD, loop=True)
    for f in range(0, n + 1, 4):
        a = tau * f / n
        breath, late, shift = sin(2 * a), sin(2 * a - 0.7), sin(a)
        c.key(f, "linear", hips=(0.06 * shift, -0.4 + 0.05 * breath, 0.05, -7 + 1.2 * breath, -20 + 2 * shift, 1.5 * shift),
              head=(2 - breath, 6 * sin(a + 0.6), 0), grip=1, grip_at=0.6,
              right_foot=(0.85, 0.75, 0, -30), left_foot=(-0.7, -0.85, 0, 4),
              right=fist("right", (-1.0 + 0.02 * shift, -0.5 + 0.035 * late, -0.88), way(LEAN[0] + 2 * shift, LEAN[1] + 2.5 * late), (0, -0.6, -0.8), 0.7))
    return c


def m1_1():
    """Hauled out from behind his right side: the back foot steps through and the blade comes nearly once round him."""
    c = Heavy("m1_1", "greatsword", 90, SWORD)
    c.guard(0)
    c.key(0, grip=0, grip_at=1.0)
    c.key(8, "inout", grip=1)
    c.sweep({
        0: dict(yaw=-30, lean=5, side=0, x=0.05, y=-0.42, z=0.1, arm=0, lift=-30, blade=-154, tilt=47, slide=0),
        10: dict(yaw=-82, lean=-4, side=-6, x=0.15, y=-0.66, z=0.4, arm=24, lift=-2, blade=-186, tilt=24, slide=0.0),
        22: dict(yaw=-100, lean=-8, side=-8, x=0.2, y=-0.85, z=0.55, arm=30, lift=4, blade=-206, tilt=6, slide=0.0),
        26: dict(yaw=-78, lean=2, y=-0.95, z=0.2, arm=26, blade=-204, tilt=0),
        29: dict(yaw=-18, lean=16, side=0, z=-0.4, arm=4, lift=2, blade=-140, tilt=-4, slide=0.3),
        31: dict(yaw=28, arm=0, blade=-48, tilt=-7),
        32: dict(yaw=46, lean=24, z=-0.9, arm=2, lift=-4, blade=4, tilt=-8, slide=0.6),
        33: dict(yaw=60, arm=16, blade=54),
        35: dict(yaw=80, arm=36, blade=112, y=-1.05, tilt=-8),
        39: dict(yaw=93, lean=26, side=8, x=-0.1, z=-1.05, arm=48, lift=-8, blade=142, tilt=-8, slide=0.65),
        56: dict(yaw=95, lean=28, side=9, y=-1.16, z=-1.05, arm=50, lift=-11, blade=147, tilt=-11, slide=0.6),
        72: dict(yaw=38, lean=8, side=0, x=0, y=-0.7, z=-0.4, arm=20, lift=10, blade=172, tilt=62, slide=0.1),
        85: {**skills6.HOME, "blade": 206, "tilt": 47}}, {0: skills6.EDGE, 85: skills6.EDGE})
    c.mark("windup", 17)
    c.key(20, right_foot=(1.0, 0.85, 0, -50), left_foot=(-0.7, -1.1, 0, 0))
    c.key(31, "inout", right_foot=(0.75, -2.5, 0, 25), left_foot=(-0.7, 0.3, 0, 30))
    c.key(37, "out", left_foot=(-0.75, 0.75, 0, 65))
    c.mark("step", 28)
    c.mark("trail_on", 28)
    c.mark("hit1", 32)
    c.mark("trail_off", 36)
    c.key(39, "out", head=(4, 0, 0))
    c.key(56, right_foot=(0.75, -2.5, 0, 25), left_foot=(-0.75, 0.75, 0, 65), head=(6, 0, 0), grip=1)
    c.mark("recover", 50)
    c.key(66, "inout", grip=0)
    c.key(72, right_foot=(0.75, -2.5, 0, 25))
    c.guard(90, "inout")
    return c


def m1_2():
    """Torn back out of the coil, from low behind his left heel up and round to the right; the free arm is thrown off it."""
    c = Heavy("m1_2", "greatsword", 88, SWORD)
    c.start_from(m1_1(), 52)
    off = fist("left", (-0.95, 0.12, -0.2), (-1, 0, -0.2), None, 0.25)
    c.sweep({
        0: dict(yaw=95, lean=28, side=9, x=-0.1, y=-1.15, z=-1.05, arm=50, lift=-10, blade=146, tilt=-10, slide=0.6),
        12: dict(yaw=108, lean=24, side=6, y=-1.2, z=-0.7, arm=50, lift=-13, blade=166, tilt=-11, slide=0.5),
        21: dict(yaw=113, lean=20, side=4, y=-1.25, z=-0.6, arm=50, lift=-14, blade=178, tilt=-11, slide=0.45),
        24: dict(yaw=92, y=-1.15, arm=52, blade=178, tilt=-11),
        26: dict(yaw=52, lean=14, z=-0.8, arm=48, lift=-12, blade=140, tilt=-10, slide=0.5),
        28: dict(yaw=-2, arm=20, blade=52, tilt=-4),
        29: dict(yaw=-26, lean=8, side=0, y=-0.85, z=-1.1, arm=6, lift=4, blade=0, tilt=8, slide=0.65),
        30: dict(yaw=-46, arm=-12, blade=-50, tilt=17),
        32: dict(yaw=-74, arm=-36, blade=-108, tilt=26),
        36: dict(yaw=-92, lean=6, side=-8, x=0.1, y=-0.8, z=-1.2, arm=-50, lift=22, blade=-140, tilt=28, slide=0.7),
        54: dict(yaw=-95, lean=5, side=-9, y=-0.92, z=-1.2, arm=-53, lift=17, blade=-148, tilt=19, slide=0.62)})
    c.mark("windup", 12)
    c.key(26, "linear", grip=1)
    c.key(30, "inout", grip=0)
    c.key(26, left=off)
    c.key(32, "out", left=off)
    c.key(54, "linear", left=fist("left", (-0.95, 0.02, -0.2), (-1, -0.1, -0.2), None, 0.2))
    c.key(19, right_foot=(0.75, -2.5, 0, 25), left_foot=(-0.75, 0.75, 0, 65))
    c.key(29, "inout", left_foot=(-0.75, -2.5, 0, -25), right_foot=(0.75, 0.2, 0, -30))
    c.key(35, "out", right_foot=(0.8, 0.75, 0, -65))
    c.mark("step", 23)
    c.mark("trail_on", 25)
    c.mark("hit1", 29)
    c.mark("trail_off", 34)
    c.key(36, "out", head=(-2, 0, 0))
    c.key(56, left_foot=(-0.75, -2.5, 0, -25), right_foot=(0.8, 0.75, 0, -65))
    c.mark("recover", 48)
    c.guard(88, "inout")
    return c


def m1_3():
    """The blade comes level beside his cheek, then shoulder, arm and blade are thrown forward in one line, as far as he goes."""
    c = Heavy("m1_3", "greatsword", 94, SWORD)
    c.start_from(m1_2(), 52)
    c.sweep({
        0: dict(yaw=-95, lean=5, side=-9, x=0.1, y=-0.91, z=-1.2, arm=-53, lift=18, blade=-147, tilt=20, slide=0.62),
        8: dict(yaw=-88, lean=2, y=-0.8, z=-0.5, arm=-70, lift=10, blade=-70, tilt=6, slide=0.3),
        16: dict(yaw=-94, lean=-5, side=0, y=-0.85, z=0.1, arm=-86, lift=6, blade=-4, tilt=1, slide=0.15),
        30: dict(yaw=-103, lean=-9, y=-0.98, z=0.4, arm=-88, lift=8, blade=0, tilt=0, slide=0.25),
        33: dict(yaw=-50, lean=6, z=-0.5, arm=-78, lift=0, slide=-0.3),
        35: dict(yaw=22, lean=20, z=-1.4, arm=-58, slide=0.2),
        36: dict(yaw=52, lean=24, y=-1.1, z=-1.75, arm=-58, lift=4, tilt=-2, slide=0.7),
        38: dict(yaw=74, lean=26, y=-1.15, z=-2.0, arm=-73, blade=0, lift=5, slide=0.7),
        44: dict(yaw=74, lean=24, z=-1.86, arm=-73, tilt=-2, slide=0.62),
        58: dict(yaw=74, lean=25, y=-1.22, z=-1.84, arm=-73, lift=2, tilt=-5, slide=0.58)})
    c.key(15, "inout", left=fist("left", (-0.95, 0.05, 0.1), (-1, 0.1, 0), None, 0.3))
    c.key(30, "linear", left=fist("left", (-0.95, 0.08, 0.15), (-1, 0.1, 0), None, 0.4))
    c.key(36, "linear", left=fist("left", (-0.95, 0.15, 0.2), (-1, 0.1, 0), None, 0.3))
    c.key(58, "linear", left=fist("left", (-0.95, 0.02, 0.2), (-1, -0.1, 0), None, 0.2))
    c.mark("windup", 14)
    c.key(2, left_foot=(-0.75, -2.5, 0, -25), right_foot=(0.8, 0.75, 0, -65))
    c.key(14, left_foot=(-0.7, -1.5, 0, -15), right_foot=(0.8, 1.3, 0, -70))
    c.key(27, left_foot=(-0.7, -1.5, 0, -15), right_foot=(0.8, 1.3, 0, -70))
    c.key(36, "inout", right_foot=(0.65, -3.5, 0, 5), left_foot=(-0.65, 0.2, 0, 50))
    c.key(42, "out", left_foot=(-0.65, 0.45, 0, 60))
    c.mark("trail_on", 31)
    c.mark("hit1", 36)
    c.mark("trail_off", 40)
    c.key(60, right_foot=(0.65, -3.5, 0, 5), left_foot=(-0.65, 0.45, 0, 60))
    c.mark("recover", 53)
    c.key(76, hips=(0, -0.6, -0.4, -6, 0, 0), right=fist("right", (0.2, -0.2, -0.95), (0.05, 0.9, -0.4), (0.5, -0.5, 0.2)))
    c.guard(94, "inout")
    return c


def m1_4():
    """The millstone: he hangs off the blade and it takes him round once and a half, until he sits low on the front leg."""
    c = Heavy("m1_4", "greatsword", 106, SWORD)
    c.start_from(m1_3(), 55)
    c.key(9, "inout", grip=1)
    c.sweep({
        0: dict(yaw=74, lean=25, side=0, x=0.1, y=-1.21, z=-1.84, arm=-73, lift=2, blade=0, tilt=-5, slide=0.58),
        10: dict(yaw=92, lean=12, y=-1.0, z=-1.2, arm=10, lift=-4, blade=92, tilt=2, slide=0.3),
        18: dict(yaw=108, lean=6, y=-1.1, z=-0.8, arm=42, lift=-6, blade=156, tilt=-4, slide=0.4),
        22: dict(yaw=108, lean=6, y=-1.15, z=-0.75, arm=44, blade=166, tilt=-6),
        25: dict(yaw=46, lean=8, y=-0.9, arm=38, blade=104, tilt=-3, slide=0.5),
        27: dict(yaw=-24, lean=6, y=-0.5, z=-1.0, arm=28, lift=0, blade=0, tilt=2, slide=0.7),
        32: dict(yaw=-168, lean=4, arm=30, blade=-142, tilt=4),
        37: dict(yaw=-286, lean=6, y=-0.45, arm=28, blade=-262, tilt=2),
        42: dict(yaw=-386, lean=12, y=-0.6, z=-1.1, arm=22, lift=-8, blade=-360, tilt=-10, slide=0.7),
        44: dict(yaw=-418, arm=-18, blade=-438),
        47: dict(yaw=-446, lean=20, y=-1.38, z=-1.2, side=-6, arm=-46, lift=-12, blade=-492, tilt=-14, slide=0.7),
        52: dict(yaw=-454, lean=20, y=-1.4, side=-8, arm=-52, lift=-12, blade=-508, tilt=-15),
        66: dict(yaw=-455, lean=21, y=-1.46, side=-8, z=-1.2, arm=-53, lift=-15, blade=-510, tilt=-18, slide=0.62)})
    c.mark("windup", 14)
    off = fist("left", (-0.9, -0.45, -0.3), (-1, -0.3, -0.2), None, 0.25)
    c.key(43, "linear", grip=1, left=off)
    c.key(47, "out", grip=0, left=off)
    c.key(66, "linear", left=fist("left", (-0.88, -0.52, -0.3), (-1, -0.3, -0.2), None, 0.2))
    c.key(1, right_foot=(0.65, -3.5, 0, 5), left_foot=(-0.65, 0.45, 0, 60))
    c.key(13, right_foot=(0.7, -2.4, 0, 25), left_foot=(-0.65, 0.45, 0, 60))
    c.key(22, right_foot=(0.7, -2.4, 0, 25), left_foot=(-0.7, 0.6, 0, 60), ride=0)
    c.key(27, "inout", ride=1, right_foot=(1.0, -0.3, 0, 0), left_foot=(-1.0, 0.3, 0, 0))
    c.key(42, ride=1, right_foot=(1.0, 0.3, 0, 0), left_foot=(-1.0, -0.3, 0, 0))
    c.key(46, "inout", ride=0, left_foot=(-0.8, -2.8, 0, -20), right_foot=(0.85, 0.6, 0, -60))
    c.key(68, left_foot=(-0.8, -2.8, 0, -20), right_foot=(0.85, 0.6, 0, -60))
    c.mark("trail_on", 22)
    c.mark("hit1", 27)
    c.mark("hit2", 42)
    c.mark("trail_off", 47)
    c.mark("recover", 60)
    c.guard(106, "inout", turns=-1)
    return c


def m1_5():
    """Both fists on the handle: up until it hangs down his back and bends him over backwards, and then all of him goes down."""
    c = Heavy("m1_5", "greatsword", 111, SWORD)
    c.start_from(m1_4(), 60)
    c.key(8, "linear", grip=0, grip_at=1.0)
    c.key(17, "inout", grip=1)
    c.sweep({
        0: dict(yaw=-95, lean=21, side=-8, x=0.1, y=-1.43, z=-1.2, arm=-53, lift=-14, blade=30, tilt=196, slide=0.65, inn=0),
        12: dict(yaw=-52, lean=6, side=-2, y=-0.8, z=-0.6, arm=-34, lift=42, blade=14, tilt=172, slide=0.4),
        24: dict(yaw=-14, lean=-14, side=0, x=0, y=-0.42, z=0.2, arm=8, lift=104, blade=0, tilt=196, slide=0.3, inn=36),
        39: dict(yaw=-14, lean=-24, y=-0.5, z=0.5, arm=8, lift=118, blade=0, tilt=226, slide=0.3, inn=38),
        42: dict(yaw=-8, lean=-6, y=-0.5, z=0.0, arm=8, lift=118, tilt=214, inn=38),
        44: dict(lean=22, y=-0.8, z=-0.8, lift=96, tilt=140, slide=0.7),
        45: dict(lean=36, lift=58, tilt=78),
        46: dict(yaw=4, lean=46, y=-1.25, z=-1.4, arm=14, lift=4, tilt=12, slide=0.7),
        47: dict(lift=-22, tilt=-8),
        49: dict(yaw=6, lean=54, y=-1.42, z=-1.55, arm=16, lift=-34, tilt=-9, slide=0.6, inn=24),
        55: dict(lean=50, y=-1.34, z=-1.5, lift=-32, tilt=-8, slide=0.6),
        74: dict(yaw=6, lean=52, side=0, x=0, y=-1.4, z=-1.5, arm=16, lift=-34, blade=0, tilt=-8, slide=0.6, inn=24)})
    c.mark("windup", 24)
    c.key(4, left_foot=(-0.8, -2.8, 0, -20), right_foot=(0.85, 0.6, 0, -60))
    c.key(18, left_foot=(-0.8, -1.5, 0, 0), right_foot=(0.9, 1.0, 0, -30))
    c.key(37, left_foot=(-0.8, -1.5, 0, 0), right_foot=(0.9, 1.0, 0, -30))
    c.key(45, "in", right_foot=(0.9, -2.9, 0, -5), left_foot=(-0.8, 0.0, 0, 15))
    c.key(50, "out", left_foot=(-0.8, 0.4, 0, 20))
    c.mark("trail_on", 41)
    c.mark("hit1", 46)
    c.mark("trail_off", 49)
    c.key(30, head=(-8, 0, 0))
    c.key(49, "linear", head=(14, 0, 0))
    c.key(76, right_foot=(0.9, -2.9, 0, -5), left_foot=(-0.8, 0.4, 0, 20), grip=1, head=(12, 0, 0))
    c.mark("recover", 66)
    c.key(86, "inout", grip=0)
    c.key(92, hips=(0, -0.6, -0.25, -8, -10, 0), right=fist("right", (0.0, -0.2, -0.95), (0.0, 0.9, -0.3), (0.4, -0.5, 0.2), 0.1))
    c.guard(111, "inout")
    return c


def stride(name, n, pace):
    """One cycle, two steps, on stiff legs. The right foot lands at 0. pace: see walk and sprint."""
    from math import sin, cos, pi, tau
    p = pace
    c = Six(name, p.get("weapon", "greatsword"), n, p.get("home", SWORD), loop=True)
    duty = p["duty"]

    def foot(phase, x):
        t = phase % 1
        if t < duty:                                          # it stands on the ground and the body goes over it
            k = t / duty
            return (x, p["front"] + (p["back"] - p["front"]) * k, max(0, k - 0.75) * p["heel"], 0)
        k = (t - duty) / (1 - duty)                           # up behind him, through under the hip, reaches out and comes down
        s = k * k * (3 - 2 * k)
        s += 0.10 * sin(pi * k) ** 2 * k
        return (x, p["back"] + (p["front"] - p["back"]) * s, p["heel"] * 0.25 * (1 - k) ** 2 + p["lift"] * sin(pi * k ** 0.8) ** 1.2, 0)

    def at(f):
        a = tau * f / n
        # lowest when the weight is over the foot, highest between two steps
        load = cos(2 * (a - pi * duty))
        # above 0 while the right leg is ahead; the shoulders go against it
        ahead = cos(a)
        hips = (p["sway"] * sin(a), p["high"] - p["bounce"] * load, 0,
                -p["lean"] - p["nod"] * cos(2 * a - 2.4), p["turn"] - p["twist"] * ahead, p["roll"] * sin(a))
        if p.get("free"):
            # nothing in his hands: the arms go against the legs, from the shoulder, a little more behind him than ahead
            def pump(side, ahead):
                t = p["free"] * ahead - 0.22
                go = (0.2 * (1 if side == "right" else -1) - (0.16 if side == "right" else -0.16) * max(0, ahead), -cos(t), -sin(t))
                return fist(side, go, go, None, 0.1)
            late = cos(a - 0.25)
            return dict(hips=hips, head=(p["look"], -0.7 * (p["turn"] - p["twist"] * ahead), -0.6 * p["roll"] * sin(a)), grip=0,
                        right_foot=foot(f / n, p["wide"]), left_foot=foot(f / n + 0.5, -p["wide"]), right=pump("right", -late), left=pump("left", late))
        # both fists on the handle in front of the belly, the blade up ahead of him. It is heavy: it sinks a moment after
        # each foot lands, comes up again between the steps, and rocks a little from side to side with the shoulders
        sink = cos(2 * (a - pi * duty) - p["drag"])
        rock = sin(a - 0.5)
        right = fist("right", (p.get("across", -1.13) + 0.03 * rock, p.get("height", -0.42) - p["dip"] * sink, -0.9), way(p["aim"] + p["rock"] * rock, p["tip"] - p["swing"] * sink),
                     (0, -0.6, -0.8), 0.7)
        return dict(hips=hips, head=(p["look"], -0.7 * (p["turn"] - p["twist"] * ahead), -0.6 * p["roll"] * sin(a)), grip=1, grip_at=p["grip"],
                    right_foot=foot(f / n, p["wide"]), left_foot=foot(f / n + 0.5, -p["wide"]), right=right)
    for f in range(n + 1):
        c.key(f, "linear", **at(f))
    c.mark("right", 0)
    c.mark("left", n // 2)
    return c


def walk():
    """An easy jog with the sword held up in front of him in both hands."""
    return stride("walk", 32, dict(
        duty=0.34, front=-1.2, back=1.4, heel=0.7, lift=0.55, wide=0.42, high=-0.22, bounce=0.1, sway=0.07,
        lean=6, nod=1, twist=7, turn=-5, roll=2, drag=0.9, dip=0.03, aim=LEAN[0], rock=4, tip=LEAN[1], swing=3.5, grip=0.6, look=3))


def run():
    """Every race sprints like this: the weapon is on his back and both arms pump."""
    return stride("run", 28, dict(
        weapon="claws", home=LOW, free=1.0,
        duty=0.26, front=-1.4, back=1.95, heel=1.25, lift=1.0, wide=0.36, high=-0.3, bounce=0.18, sway=0.07,
        lean=26, nod=2, twist=14, turn=0, roll=3, look=16))


def hammer_walk():
    """The haft across him in both hands, the head up beside his right shoulder."""
    return stride("forgekin_walk", 34, dict(
        weapon="hammer", home=HAMMER, across=-0.95, height=-0.62,
        duty=0.36, front=-1.15, back=1.3, heel=0.65, lift=0.5, wide=0.5, high=-0.26, bounce=0.12, sway=0.1,
        lean=8, nod=1.5, twist=6, turn=-8, roll=3, drag=1.0, dip=0.05, aim=-34, rock=4, tip=52, swing=5, grip=0.75, look=4))


def roll():
    """Down over the leading shoulder, one full turn that can be counted, and up into the run."""
    c = Six("roll", "greatsword", 38, SWORD)
    trail = (0.86, 0.02, 0.5)
    c.guard(0)
    c.key(0, head=(0, 0, 0))
    # dives: the free arm reaches for the floor, the blade is laid out flat to the side
    c.key(6, "out", hips=(0, -1.0, -0.5, -58, -10, 0), left=fist("left", (0.15, -0.35, -0.95), (0, 0, -1), None, 0.2),
          right=fist("right", (0.95, -0.2, 0.1), trail, DOWN, 0.1), right_foot=(0.6, 1.4, 0.15, 0), left_foot=(-0.6, -0.2, 0, 0), head=(-20, 0, 0))
    c.key(4, ride=0)
    c.key(10, "inout", ride=1)
    turn = ((10, -118), (14, -182), (18, -238), (22, -292), (26, -338))
    for f, pitch in turn:
        c.key(f, "linear" if f > 10 else "in", hips=(0, -1.0, -0.4, pitch, 0, 0), right=fist("right", (0.95, -0.2, -0.1), trail, DOWN, 0.1))
    c.key(11, "out", left=fist("left", (0.35, -0.75, -0.6), (0, 0, -1)), head=(-38, 0, 0),
          right_foot=(0.45, -1.5, 2.3, 0), left_foot=(-0.45, -1.6, 2.0, 0))
    c.key(23, left=fist("left", (0.35, -0.75, -0.6), (0, 0, -1)), head=(-38, 0, 0),
          right_foot=(0.45, -1.6, 1.9, 0), left_foot=(-0.45, -1.7, 1.5, 0))
    c.tumble(6, 30, 5)
    c.key(24, ride=1)
    c.key(29, "inout", ride=0)
    c.key(30, "out", hips=(0, -1.15, -0.3, -376, -14, 0), head=(4, 0, 0), right_foot=(0.8, 0.9, 0, -20), left_foot=(-0.6, -1.3, 0, 0),
          left=fist("left", (-0.35, -0.6, -0.8), (0, 0, -1)), right=fist("right", (0.85, -0.45, 0.2), (0.8, 0.05, 0.6), DOWN, 0.1))
    c.key(38, "out", hips=(0.05, -0.75, 0.0, -370, -24, 1), head=(2, 0, 0), right_foot=(0.95, 0.85, 0, -30), left_foot=(-0.7, -1.1, 0, 4),
          left=fist("left", (0.0, -0.5, -0.88), (0.1, 0.4, -0.9)), right=fist("right", (0.6, -0.5, -0.3), (0.6, 0.3, 0.74), (0.7, -0.5, 0.2)))
    c.mark("open", 28)
    c.mark("recover", 34)
    return c


# ---------------------------------------------------------------- daggers (umbral)
LOW = {
    "hips": (0.05, -0.62, 0.05, -20, 24, 0), "head": (0, 0, 0),
    "right": fist("right", (0.6, -0.35, -0.75), (0.42, 0.8, -0.42), None, 0.12),
    "left": fist("left", (-0.62, -0.5, -0.55), (-0.88, 0.12, 0.42), (-0.2, -0.6, -0.6), 0.12),
    "right_foot": (0.8, -1.05, 0, -6), "left_foot": (-0.95, 0.85, 0, 42)}


def dagger_idle():
    c = Six("dagger_idle", "daggers", 120, LOW, loop=True)
    c.guard(0)
    c.key(60, "inout", hips=(0.0, -0.74, 0.08, -23, 27, 1), head=(3, 3, 0),
          right=fist("right", (0.56, -0.42, -0.74), (0.38, 0.78, -0.48), None, 0.12),
          left=fist("left", (-0.6, -0.57, -0.52), (-0.86, 0.06, 0.48), (-0.2, -0.6, -0.6), 0.12))
    c.guard(120, "inout")
    return c


def dagger_flip():
    """Thrown up off a dip of the knees, two and a half turns, caught low out of the air; then once round in the fist."""
    c = Six("dagger_flip", "daggers", 150, LOW)
    c.guard(0)
    # the dip
    c.key(16, "out", hips=(0.05, -0.92, 0.05, -24, 10, 2), head=(2, 6, 0),
          right=fist("right", (0.12, -0.88, -0.45), (0.0, 0.25, -0.97), None, 0.05))
    c.key(20, "linear", hips=(0.05, -0.95, 0.05, -24, 9, 2), right=fist("right", (0.12, -0.9, -0.42), (0.0, 0.2, -0.98), None, 0.05))
    # the throw, the hand goes on after it
    c.key(25, "linear", hips=(0.05, -0.5, 0.0, -8, 20, -2), head=(10, 4, 0), right=fist("right", (0.12, 0.1, -1), (0.0, 0.75, -0.66), None, 0.15))
    c.key(29, "out", hips=(0.05, -0.36, 0.0, -3, 24, -3), head=(26, 2, 0), right=fist("right", (0.18, 0.75, -0.65), (0.0, 0.9, -0.3), None, 0.12))
    c.key(39, "inout", hips=(0.03, -0.46, 0.02, -7, 22, -1), head=(38, -4, 0), right=fist("right", (0.25, 0.25, -0.95), (0.0, 0.9, -0.4)))
    c.key(50, "inout", hips=(0.03, -0.5, 0.02, -9, 20, 0), head=(26, -4, 0), right=fist("right", (0.15, 0.28, -0.95), (0.0, 0.7, -0.7), None, 0.1))
    # the catch gives way under it
    c.key(54, "linear", hips=(0.04, -0.56, 0.03, -12, 17, 0), head=(10, -2, 0), right=fist("right", (0.12, 0.02, -1), (0.0, 0.45, -0.9), None, 0.1))
    c.key(60, "out", hips=(0.05, -0.86, 0.05, -23, 11, 2), head=(0, 4, 0), right=fist("right", (0.15, -0.62, -0.78), (0.0, 0.35, -0.94)))
    c.toss(25, 54, "R", "R", 3.1, -3)
    c.key(74, "inout", hips=(0.05, -0.6, 0.05, -18, 16, 0), right=fist("right", (0.3, -0.12, -0.95), (0.05, 0.5, -0.86), None, 0.1))
    # round in the fist, forearm still
    c.twirl(76, 98, "R", -2)
    c.key(98, "linear", hips=(0.05, -0.62, 0.05, -18, 17, 0), head=(4, 4, 0), right=fist("right", (0.3, -0.14, -0.95), (0.05, 0.5, -0.86), None, 0.1))
    c.key(108, "out", hips=(0.05, -0.7, 0.05, -21, 30, 0), head=(0, 0, 0), right=fist("right", (0.0, -0.3, -0.95), (-0.65, 0.5, -0.57), None, 0.15))
    c.key(122, "linear", hips=(0.05, -0.72, 0.05, -21, 31, 0), right=fist("right", (0.0, -0.32, -0.95), (-0.65, 0.5, -0.57), None, 0.12))
    c.guard(150, "inout")
    c.key(100, left=LOW["left"])
    return c


def dagger_swap():
    """Both change hands: the right one over the top, the left one straight across under it."""
    c = Six("dagger_swap", "daggers", 110, LOW)
    c.guard(0)
    c.key(14, "out", hips=(0, -0.86, 0.05, -22, 6, 0), head=(0, 6, 0), right=fist("right", (0.1, -0.85, -0.5), (0.0, 0.3, -0.95)),
          left=fist("left", (-0.05, -0.75, -0.65), (0.0, 0.25, -0.97), None, 0.05))
    c.key(20, "linear", hips=(0, -0.52, 0.0, -9, 0, 0), head=(12, 0, 0), right=fist("right", (-0.05, 0.05, -1), (-0.2, 0.8, -0.55), None, 0.15),
          left=fist("left", (-0.05, -0.6, -0.8), (0.0, 0.25, -0.97), None, 0.05))
    c.key(28, "out", head=(30, 8, 0), right=fist("right", (-0.1, 0.35, -0.95), (-0.2, 0.9, -0.4), None, 0.1))
    c.key(27, "inout", left=fist("left", (0.35, -0.3, -0.9), (0.6, 0.35, -0.72), None, 0.2))
    c.key(33, "linear", left=fist("left", (0.62, -0.08, -0.8), (0.75, 0.3, -0.6), None, 0.4), hips=(0, -0.55, 0.0, -10, -8, 0))
    c.key(41, "inout", right=fist("right", (-0.05, -0.25, -0.95), (0.3, 0.45, -0.84), None, 0.2))
    c.key(47, "out", hips=(0, -0.55, 0.0, -10, 8, 0), head=(22, 12, 0), left=fist("left", (0.05, 0.25, -0.97), (0.0, 0.8, -0.6), None, 0.1),
          right=fist("right", (0.2, -0.45, -0.85), (0.1, 0.5, -0.86)))
    c.key(52, "linear", left=fist("left", (0.02, 0.0, -1), (0.0, 0.5, -0.86), None, 0.08), head=(8, 8, 0))
    c.key(59, "out", hips=(0, -0.84, 0.05, -21, 16, 0), head=(0, 4, 0), left=fist("left", (-0.05, -0.62, -0.78), (0.0, 0.3, -0.95)))
    c.toss(20, 52, "R", "L", 2.7, -2)
    c.toss(33, 41, "L", "R", 0.25, 0, )
    c.key(76, "inout", left=fist("left", (-0.25, -0.35, -0.9), (-0.3, 0.6, -0.7), None, 0.05), hips=(0.03, -0.62, 0.05, -18, 22, 0))
    c.guard(110, "inout")
    c.swaps = True
    return c


def q():
    return skills6.ember_cleave(SWORD)


def e():
    return skills6.furnace_road(SWORD)


def r():
    return skills6.phoenix_breath(SWORD)


def c():
    return skills6.cinderfall(SWORD)


def x():
    return skills6.falling_sun(SWORD)


def rolled(frames, fist="RW"):
    """How far the weapon turns round its own length from frame to frame, in degrees: a blade that does is spinning."""
    out = [0]
    for a, b in zip(frames, frames[1:]):
        a, b = a[fist], b[fist]
        axis = R.cross(a.z, b.z)
        up = a.y
        if R.size(axis) > 1e-6:
            k, cos, sin = R.unit(axis), R.dot(a.z, b.z), R.size(axis)
            up = R.add(R.add(R.mul(up, cos), R.mul(R.cross(k, up), sin)), R.mul(k, R.dot(k, up) * (1 - cos)))
        t = math.degrees(math.atan2(R.dot(b.z, R.cross(up, b.y)), R.dot(up, b.y)))
        out.append(min(abs(t), 180 - abs(t)))
    return out


CLIPS = [q, e, r, c, x, idle, walk, run, m1_1, m1_2, m1_3, m1_4, m1_5, roll, dagger_idle, dagger_flip, dagger_swap,
         hammer_idle, hammer_walk, hammer_1, hammer_2, hammer_3, hammer_4, hammer_5]
# what belongs to a race other than cindren carries its name
KEYS = {"hammer_idle": "forgekin_idle", "hammer_walk": "forgekin_walk",
        **{f"hammer_{i}": f"forgekin_m1_{i}" for i in range(1, 6)}}
OUT = os.path.join(HERE, "..", "..", "..", "src", "shared", "Data", "Clips6.luau")


def value(args, name, other):
    return args[args.index(name) + 1] if name in args else other


TIPS = {"greatsword": 5.9, "daggers": 2.2, "claws": 2.2, "rapier": 5.0, "scythe": 4.6, "staff": 4.9, "sword_shield": 3.7, "lute": 4.1,
        # where the trail ends in Data/Looks
        "katana": 4.3, "light_greatsword": 5.6, "dual_blades": 4.3, "spear": 6.0, "umbrella": 5.2, "fan": 3.0}


def named(race, name):
    """The clips of cindren came first and have no race in front."""
    return name if race == "cindren" else f"{race}_{name}"


def kit_times(race):
    """What the kit of a race asks of its clips: { clip: (length, [hits]) } in frames."""
    text = open(os.path.join(HERE, "..", "..", "..", "src", "shared", "Data", "Kits", race + ".luau")).read()
    out = {}
    for block in re.findall(r"\n\t\t" + race + r"_\w+ = \{\n(.*?)\n\t\t\},", text, re.S):
        rows = dict(re.findall(r"^\t\t\t(\w+) = (.+),$", block, re.M))
        hits = [float(rows["hit"])] + [float(x) for x in re.findall(r"[\d.]+", rows.get("again", ""))] if "hit" in rows else []
        out[rows["clip"].strip('"')] = (float(rows["duration"]) * 60, [h * 60 for h in hits])
    return out


def of_race(race, part):
    """The clips of races6/<race>_combo.py or <race>_skills.py, only that file is read."""
    sys.path.insert(0, os.path.join(HERE, "races6"))
    module = importlib.import_module(f"{race}_{part}")
    return {named(race, name): make for name, make in module.CLIPS.items()}


def main(args):
    race, part = value(args, "--race", None), value(args, "--part", "combo")
    names = of_race(race, part) if race else {KEYS.get(f.__name__, f.__name__): f for f in CLIPS}
    if "--sheet" in args:
        import draw6 as D
        name = args[args.index("--sheet") + 1]
        c = names[name]()
        frames = c.frames()
        which = [int(f) for f in value(args, "--frames", "").split(",") if f] or [round(i * c.length / 11) for i in range(12)]
        px, cells = int(value(args, "--px", 230)), []
        hits = {f for m, f in c.marks.items() if m.startswith("hit")}
        for view in value(args, "--views", "game,side").split(","):
            for f in which:
                s = D.Shot(px, view, fov=float(value(args, "--fov", 46)))
                s.floor()
                s.body(frames[f], c.weapon, "--black" in args)
                bad = " ".join(f"{k}{m:.1f}" for k, m in c.misses[f].items() if m > 0.2)
                cells.append(s.done(f"{name} f{f} {bad}", f in hits))
        D.sheet(cells, int(value(args, "--cols", len(which))), value(args, "--out", f"{name}.jpg"))
    if "--check" in args:
        for name, make in names.items():
            c = make()
            frames = c.frames()
            worst = {k: max((m[k], f) for f, m in enumerate(c.misses)) for k in c.misses[0]}
            low = min((clip6.low(p), f) for f, p in enumerate(frames))
            tip = [p["LW" if c.weapon == "lute" else "RW"].point((0, 0, -TIPS.get(c.weapon, 2.2))) for p in frames]
            deep = min((t[1], f) for f, t in enumerate(tip))
            turns = rolled(frames, "LW" if c.weapon == "lute" else "RW")
            spin = max((sum(turns[f:f + 6]), f) for f in range(len(turns)))
            if c.weapon == "hammer":
                deep = min((q[1], f) for f, p in enumerate(frames) for q in clip6.corners(p["RW"] * R.move(0, 0, -3.7), (1.1, 2.7, 1.3)))
            print(f"{name:15} {c.length:4}  low {low[0]:.2f} f{low[1]}  tip {deep[0]:.2f} f{deep[1]}  roll in 0.1 s {spin[0]:.0f} f{spin[1]}  "
                  + "  ".join(f"{k} {v:.2f} f{f}" for k, (v, f) in worst.items() if v > 0.1))
            wants = kit_times(race).get(name[len(named(race, "")):]) if race and race != "move" else None
            if wants:
                hits = sorted(f for m, f in c.marks.items() if m.startswith("hit"))
                if abs(wants[0] - c.length) > 1 or len(hits) != len(wants[1]) or any(abs(a - b) > 1 for a, b in zip(hits, wants[1])):
                    print(f"  WRONG TIMES: the kit wants length {wants[0]:.0f} and hits {[round(h) for h in wants[1]]}, this has {c.length} and {hits}")
    if "--gate" in args:
        import gate6
        sys.exit(gate6.run(names, race))
    if "--export" in args:
        text = ["--!strict", "-- generated by art/combat/r6/moves6.py, never edited by hand: clips for the six block body (client/Body6.luau).",
                "-- a track is flat { frame, x, y, z (studs x 1000), qx, qy, qz, qw (x 10000), ... }, 60 frames a second",
                "return {"]
        # a script may not be longer than 200000 characters, so there are a few files
        def home(n):
            return "Forgekin" if n.startswith("forgekin_") else "Skills" if n in ("q", "e", "r", "c", "x") else ""
        for part in (({"skills": "Skills", "combo": ""}.get(part, part.capitalize()),) if race else ("", "Skills", "Forgekin")):
            out = OUT.replace("Clips6", "Clips6" + (race.capitalize() if race else "") + part)
            mine = [n for n in names if race or home(n) == part]
            body = text + [lua(n, pack(names[n]())) for n in mine] + ["} :: { [string]: any }", ""]
            with open(out, "w", newline="\n") as f:
                f.write("\n".join(body))
            size = os.path.getsize(out)
            assert size < 200000, out
            print(os.path.basename(out), size, "characters")


if __name__ == "__main__":
    main(sys.argv[1:])
