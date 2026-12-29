"""The first moves for the six block body.

    python3 moves6.py --sheet m1_1 [--frames 0,10,20] [--views game,side] [--px 230] [--out FILE]     (numpy, Pillow)
    python3 moves6.py --check                 reach and floor of every clip
    python3 moves6.py --export                writes src/shared/Data/Clips6.luau

What makes them read, measured frame by frame on the owner's reference films: a slow pull back that keeps creeping, the
blow itself in two to four frames of sixty with the hips a frame ahead of the blade, then the pose stands for a third of a
second and only settles. Legs are wide, the torso turns a hundred degrees, the free arm throws itself the other way.
"""
import os
import sys

from clip6 import Six, fist, pack, lua, HERE
import clip6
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


def idle():
    """Weight goes from one leg to the other, the shoulder lifts the blade a little with every breath."""
    c = Six("idle", "greatsword", 168, SWORD, loop=True)
    c.guard(0)
    c.key(42, "inout", hips=(0.1, -0.5, 0.12, -7, -31, 3), head=(2, 3, 0),
          right=fist("right", (0.05, -0.56, -0.84), (0.31, 0.69, 0.65), (0.7, -0.5, 0.2)),
          left=fist("left", (0.1, -0.52, -0.86), (0.1, 0.6, -0.8)))
    c.key(84, "inout", hips=(0.0, -0.4, 0.08, -4, -28, 1), head=(0, -3, 0),
          right=fist("right", (0.05, -0.47, -0.88), (0.29, 0.74, 0.61), (0.7, -0.5, 0.2)),
          left=fist("left", (0.12, -0.42, -0.92), (0.1, 0.6, -0.8)))
    c.key(126, "inout", hips=(-0.04, -0.5, 0.08, -7, -29, 1), head=(2, -2, 0),
          right=fist("right", (0.05, -0.55, -0.84), (0.3, 0.7, 0.65), (0.7, -0.5, 0.2)),
          left=fist("left", (0.1, -0.5, -0.87), (0.1, 0.6, -0.8)))
    c.guard(168, "inout")
    return c


def m1_1():
    """Dragged out behind him at arm's length, free hand on the enemy, then all of it comes round and down to the left."""
    c = Six("m1_1", "greatsword", 90, SWORD)
    c.guard(0)
    # back: the hips go first, the blade falls off the shoulder last
    c.key(9, "out", hips=(0.15, -0.55, 0.35, 3, -58, 4))
    c.key(17, "out", hips=(0.22, -0.66, 0.5, 7, -76, 6), head=(0, 4, -4))
    c.key(8, "inout", right=fist("right", (0.75, -0.1, -0.5), (0.45, 0.85, 0.3), (0.6, -0.2, -0.7)))
    c.key(18, "out", right=fist("right", (0.9, 0.35, 0.25), (0.62, 0.62, 0.5), (0.5, 0.2, -0.8), 0.2))
    c.key(15, "out", left=fist("left", (-0.55, 0.1, -0.85), (0, 0.4, -1), None, 0.1))
    c.key(27, "linear", hips=(0.26, -0.72, 0.56, 8, -82, 7), left=fist("left", (-0.6, 0.14, -0.8), (0, 0.4, -1), None, 0.16),
          right=fist("right", (0.88, 0.45, 0.32), (0.62, 0.55, 0.58), (0.5, 0.2, -0.8), 0.25))
    c.mark("windup", 17)
    c.key(18, right_foot=(1.0, 0.8, 0, -60), left_foot=(-0.75, -0.95, 0, 0))
    c.key(20, left_foot=(-0.75, -0.95, 0, 0))
    c.key(28, "in", left_foot=(-0.75, -2.1, 0, 14))
    c.mark("step", 28)
    # the blow: 28 to 33
    c.mark("trail_on", 28)
    c.key(30, "linear", hips=(0.0, -0.8, -0.1, -6, -34, 0), right=fist("right", (0.75, 0.75, -0.25), (0.66, 0.75, -0.05), (0.3, 0.1, -0.9), 0.3))
    c.key(31, "linear", hips=(-0.1, -0.9, -0.4, -15, -4, -4), left=fist("left", (-0.9, -0.1, -0.3), (0, 0, -1), None, 0.1),
          right=fist("right", (0.55, 0.5, -0.8), (0.72, 0.3, -0.62), (0, -0.4, -0.9), 0.4))
    c.hit(32, "linear", hips=(-0.18, -1.0, -0.6, -23, 26, -8), head=(4, 0, 6),
          right=fist("right", (0.2, 0.0, -1.0), (0.3, -0.2, -0.93), (-0.6, -0.6, 0), 0.5))
    c.key(33, "linear", hips=(-0.22, -1.05, -0.68, -28, 48, -9),
          right=fist("right", (-0.35, -0.2, -0.95), (-0.55, -0.3, -0.75), (-0.6, -0.6, 0.4), 0.5))
    c.key(35, "out", hips=(-0.25, -1.1, -0.72, -31, 66, -9), left=fist("left", (-0.65, 0.1, 0.75), (0, 0.3, 1), None, 0.15),
          right=fist("right", (-0.6, -0.35, -0.8), (-0.95, -0.3, 0.08), (-0.2, -0.6, 0.8), 0.4), right_foot=(1.0, 0.8, 0, -20))
    c.mark("trail_off", 36)
    # it stands, only the weight sinks
    c.key(39, "out", hips=(-0.24, -1.06, -0.7, -28, 62, -8), right=fist("right", (-0.58, -0.38, -0.8), (-0.93, -0.28, 0.2), (-0.2, -0.6, 0.8), 0.36),
          left=fist("left", (-0.7, 0.0, 0.72), (0, 0.3, 1), None, 0.12))
    c.key(56, "linear", hips=(-0.25, -1.12, -0.7, -29, 64, -8), head=(6, 0, 4),
          right=fist("right", (-0.58, -0.42, -0.78), (-0.92, -0.3, 0.24), (-0.2, -0.6, 0.8), 0.34),
          left=fist("left", (-0.7, -0.06, 0.7), (0, 0.3, 1), None, 0.1), left_foot=(-0.75, -2.1, 0, 14), right_foot=(1.0, 0.8, 0, -20))
    c.mark("recover", 50)
    c.key(70, hips=(0, -0.55, -0.15, -8, 10, -1), right=fist("right", (0.0, -0.1, -1), (-0.45, 0.88, -0.1), (0.2, -0.3, -0.9), 0.1))
    c.key(70, left_foot=(-0.75, -2.1, 0, 14), right_foot=(1.0, 0.8, 0, -20))
    c.guard(90, "inout")
    return c


def m1_2():
    """From where it lies: coils a last bit further, then the blade is torn up through the middle to the high right."""
    c = Six("m1_2", "greatsword", 88, SWORD)
    c.start_from(m1_1(), 52)
    c.key(12, "out", hips=(-0.35, -0.95, -0.3, -24, 88, -10), head=(4, -6, 4),
          right=fist("right", (-0.7, -0.45, -0.6), (-0.72, -0.35, 0.6), (-0.7, -0.6, -0.4), 0.3),
          left=fist("left", (-0.8, 0.2, 0.5), (0, 0.3, 1), None, 0.1))
    c.key(24, "linear", hips=(-0.4, -1.0, -0.2, -25, 98, -11), head=(4, -8, 4),
          right=fist("right", (-0.7, -0.5, -0.55), (-0.55, -0.38, 0.74), (-0.7, -0.6, -0.4), 0.3))
    c.mark("windup", 12)
    c.key(13, left_foot=(-0.75, -2.1, 0, 14), right_foot=(1.0, 0.8, 0, -20))
    c.key(24, "inout", right_foot=(1.35, -2.3, 0, -20))
    c.mark("step", 23)
    c.mark("trail_on", 25)
    c.key(27, "linear", hips=(-0.05, -0.95, -0.7, -12, 52, -4),
          right=fist("right", (-0.35, -0.5, -0.8), (-0.9, -0.4, -0.2), (-0.2, 0.3, -0.9), 0.4))
    c.key(28, "linear", hips=(0.05, -0.8, -0.95, -4, 24, 0),
          right=fist("right", (0.05, -0.3, -0.95), (-0.55, -0.22, -0.8), (0.4, 0.7, -0.5), 0.5))
    c.hit(29, "linear", hips=(0.15, -0.6, -1.1, 4, -8, 4), head=(-3, 0, -4), left=fist("left", (-0.6, -0.6, -0.5), (0, 0, -1), None, 0),
          right=fist("right", (0.4, 0.25, -0.9), (0.28, 0.3, -0.91), (0.5, 0.8, 0.2), 0.55))
    c.key(30, "linear", hips=(0.2, -0.45, -1.18, 9, -34, 6),
          right=fist("right", (0.6, 0.75, -0.4), (0.62, 0.75, -0.2), (0.3, 0.2, 0.9), 0.5))
    c.key(32, "out", hips=(0.25, -0.36, -1.22, 14, -54, 8), left=fist("left", (-0.75, -0.55, -0.35), (0, -0.4, -1), None, 0.1),
          right=fist("right", (0.85, 0.7, 0.05), (0.66, 0.62, 0.42), (0.2, -0.5, 0.8), 0.4))
    c.mark("trail_off", 34)
    c.key(37, "out", hips=(0.24, -0.42, -1.2, 11, -50, 7), head=(-2, 4, -5),
          right=fist("right", (0.87, 0.64, 0.1), (0.6, 0.6, 0.52), (0.2, -0.5, 0.8), 0.32),
          left=fist("left", (-0.72, -0.62, -0.3), (0, -0.4, -1), None, 0.05))
    c.key(54, "linear", hips=(0.24, -0.48, -1.18, 10, -52, 7),
          right=fist("right", (0.88, 0.58, 0.16), (0.58, 0.57, 0.57), (0.2, -0.5, 0.8), 0.28), head=(-2, 4, -5),
          left=fist("left", (-0.7, -0.66, -0.28), (0, -0.4, -1), None, 0.03), right_foot=(1.35, -2.3, 0, -20))
    c.key(30, left_foot=(-0.75, 0.3, 0, 40))
    c.key(56, left_foot=(-0.75, 0.3, 0, 40))
    c.mark("recover", 48)
    c.key(56, right_foot=(1.35, -2.3, 0, -20))
    c.guard(88, "inout")
    c.key(72, right_foot=(1.0, 0.8, 0, -38))
    return c


def m1_3():
    """The blade goes level beside the cheek, the free hand lies along it, and the whole body is thrown behind the point."""
    c = Six("m1_3", "greatsword", 94, SWORD)
    c.start_from(m1_2(), 52)
    c.key(14, "out", hips=(0.2, -0.75, -0.15, 2, -78, 4), head=(0, 4, -4),
          right=fist("right", (0.55, 0.1, 0.6), (-0.06, 0.03, -1), (0, -1, 0), 0.1),
          left=fist("left", (-0.35, 0.05, -0.9), (0, 0.2, -1), None, 0.3))
    c.key(30, "linear", hips=(0.24, -0.86, 0.1, 4, -88, 5), head=(0, 4, -4),
          right=fist("right", (0.6, 0.08, 0.75), (-0.05, 0.02, -1), (0, -1, 0), 0.2),
          left=fist("left", (-0.4, 0.05, -0.88), (0, 0.2, -1), None, 0.4))
    c.mark("windup", 14)
    c.key(2, right_foot=(1.35, -2.3, 0, -20), left_foot=(-0.75, 0.3, 0, 40))
    c.key(14, right_foot=(0.8, 1.3, 0, -65), left_foot=(-0.75, 0.3, 0, 40))
    c.key(20, "inout", left_foot=(-0.6, -0.9, 0, 0))
    c.key(26, left_foot=(-0.6, -0.9, 0, 0))
    c.mark("trail_on", 31)
    c.key(33, "linear", hips=(0.1, -0.9, -0.7, -12, -40, 0),
          right=fist("right", (0.5, -0.05, -0.6), (-0.06, 0.02, -1), (0, -1, 0), 0.1))
    c.key(35, "linear", hips=(-0.05, -1.0, -1.35, -20, 22, -4), left=fist("left", (-0.95, 0.1, 0.1), (0, 0, 1), None, 0.1),
          right=fist("right", (0.05, 0.28, -0.98), (-0.06, 0.0, -1), (0, -1, 0), 0.5))
    c.hit(36, "linear", hips=(-0.1, -1.05, -1.65, -24, 52, -6), head=(6, 0, 4),
          right=fist("right", (0.35, 0.35, -0.98), (-0.04, -0.02, -1), (0, -1, 0), 0.7))
    c.key(34, "in", left_foot=(-0.6, -2.9, 0, 6))
    c.key(37, "out", hips=(-0.12, -1.08, -1.8, -27, 64, -7), left=fist("left", (-0.75, 0.3, 0.6), (0, 0.2, 1), None, 0.2),
          right=fist("right", (0.62, 0.36, -0.8), (-0.03, -0.03, -1), (0, -1, 0), 0.7))
    c.mark("trail_off", 40)
    c.key(43, "out", hips=(-0.1, -1.08, -1.66, -25, 60, -6), head=(6, 0, 4),
          right=fist("right", (0.6, 0.32, -0.8), (-0.03, -0.03, -1), (0, -1, 0), 0.62),
          left=fist("left", (-0.75, 0.2, 0.62), (0, 0.2, 1), None, 0.15))
    c.key(58, "linear", hips=(-0.1, -1.13, -1.62, -25, 60, -6), head=(6, 0, 4),
          right=fist("right", (0.6, 0.28, -0.8), (-0.03, -0.05, -1), (0, -1, 0), 0.58),
          left=fist("left", (-0.76, 0.14, 0.6), (0, 0.2, 1), None, 0.12), left_foot=(-0.6, -2.9, 0, 6), right_foot=(0.8, 1.3, 0, -65))
    c.key(36, right_foot=(0.8, 0.9, 0, -40))
    c.key(60, right_foot=(0.8, 0.9, 0, -40), left_foot=(-0.6, -2.9, 0, 6))
    c.mark("recover", 53)
    c.key(76, hips=(0, -0.55, -0.4, -6, -10, 0), right=fist("right", (0.2, -0.2, -0.95), (0.05, 0.9, -0.4), (0.5, -0.5, 0.2)))
    c.guard(94, "inout")
    return c


def m1_4():
    """The millstone: thrown out to full length he goes round once and a bit with it, and comes to rest low, one hand down."""
    c = Six("m1_4", "greatsword", 106, SWORD)
    c.start_from(m1_3(), 55)
    c.key(10, "out", hips=(0.15, -0.7, -0.5, 0, -40, 4))
    c.key(9, right=fist("right", (0.75, 0.0, -0.55), (0.7, 0.3, -0.6), (0.6, 0, 0.7), 0.1))
    c.key(17, "out", hips=(0.2, -0.95, -0.1, -4, -84, 5), head=(0, 6, -4),
          right=fist("right", (0.85, 0.0, 0.4), (0.35, 0.02, 0.93), (0.8, 0, -0.5), 0.3),
          left=fist("left", (0.3, 0.1, -0.95), (0, 0.4, -1), None, 0.2))
    c.key(22, "linear", hips=(0.22, -1.02, 0.0, -4, -92, 5),
          right=fist("right", (0.85, 0.0, 0.48), (0.25, 0.02, 0.97), (0.8, 0, -0.5), 0.35),
          left=fist("left", (0.32, 0.1, -0.95), (0, 0.4, -1), None, 0.25))
    c.mark("windup", 14)
    c.key(1, right_foot=(0.8, 0.9, 0, -40), left_foot=(-0.6, -2.9, 0, 6))
    c.key(13, left_foot=(-0.8, -1.5, 0, 0), right_foot=(0.8, 0.9, 0, -40))
    c.key(22, right_foot=(0.95, 0.9, 0, -50), left_foot=(-0.8, -1.5, 0, 0))
    c.key(22, ride=0)
    c.key(27, "inout", ride=1)
    c.key(42, ride=1)
    c.key(47, "inout", ride=0)
    c.mark("trail_on", 22)

    def out(yaw, tilt, slide=0.32):
        """Arm and blade in one line, sideways out of a body that is turned by yaw."""
        a = R.radians(yaw)
        way = (R.cos(a), tilt, -R.sin(a))
        return fist("right", (0.97, tilt * 0.6, -0.25), way, (-R.sin(a), 0, -R.cos(a)), slide)
    c.key(25, "linear", hips=(0.05, -0.95, -0.4, -8, -30, 0), right=out(-40, 0.02), left=fist("left", (-0.8, 0.2, -0.5), (0, 0, -1)))
    c.hit(27, "linear", hips=(-0.05, -0.9, -0.75, -10, 40, -4), right=out(50, 0.04), left=fist("left", (-0.95, 0.15, 0.2), (0, 0, 1), None, 0.2),
          left_foot=(-0.8, -0.9, 0, 0), right_foot=(0.8, 0.9, 0, 0))
    for f, yaw in ((30, 130), (33, 205), (36, 280), (39, 345)):
        c.key(f, "linear", hips=(-0.05, -0.8 - (f - 27) * 0.012, -0.85, -6, yaw, -6), right=out(yaw + 8, 0.06 - (f - 27) * 0.01))
    c.key(39, left=fist("left", (-0.95, 0.15, 0.2), (0, 0, 1), None, 0.2))
    c.hit(42, "linear", hips=(-0.1, -1.1, -0.95, -18, 412, -8), right=fist("right", (0.6, -0.1, -0.8), (0.25, -0.3, -0.92), (-0.8, 0, -0.3), 0.6))
    c.key(44, "linear", hips=(-0.2, -1.3, -1.0, -28, 442, -10), right=fist("right", (-0.1, -0.3, -0.95), (-0.88, -0.22, -0.42), (-0.4, 0, 0.9), 0.6))
    c.key(46, "out", hips=(-0.25, -1.42, -1.0, -34, 462, -10), head=(10, -8, 6),
          right=fist("right", (-0.55, -0.35, -0.8), (-0.82, -0.12, 0.56), (0.5, 0, 0.8), 0.45),
          left=fist("left", (-0.35, -0.95, 0.15), (0, -0.2, 1), None, 0.1))
    c.key(43, left_foot=(-1.0, -2.2, 0, 10), right_foot=(1.1, 0.9, 0, -30))
    c.mark("trail_off", 47)
    c.key(52, "out", hips=(-0.24, -1.36, -0.98, -31, 456, -9), head=(8, -8, 6),
          right=fist("right", (-0.55, -0.38, -0.8), (-0.8, -0.12, 0.6), (0.5, 0, 0.8), 0.4),
          left=fist("left", (-0.4, -0.93, 0.1), (0, -0.2, 1), None, 0.05))
    c.key(66, "linear", hips=(-0.24, -1.42, -0.96, -32, 457, -9), head=(8, -8, 6),
          right=fist("right", (-0.55, -0.42, -0.78), (-0.78, -0.12, 0.62), (0.5, 0, 0.8), 0.38),
          left=fist("left", (-0.4, -0.93, 0.1), (0, -0.2, 1), None, 0.05), left_foot=(-1.0, -2.2, 0, 10), right_foot=(1.1, 0.9, 0, -30))
    c.mark("recover", 60)
    c.key(85, hips=(0, -0.6, -0.25, -8, 372, -1), right=fist("right", (0.05, -0.15, -1), (-0.4, 0.9, -0.1), (0.2, -0.3, -0.9), 0.1),
          left_foot=(-1.0, -2.2, 0, 10))
    c.guard(106, "inout", turns=1)
    return c


def m1_5():
    """Both fists on the handle: up over his head until it hangs down his back, a breath, and straight down into the ground."""
    c = Six("m1_5", "greatsword", 111, SWORD)
    c.start_from(m1_4(), 60)
    h = c.tracks["hips"][0]
    c.key(0, pin=True, hips=(*h[1][:4], h[1][4] - 360, h[1][5]))
    c.key(14, "inout", hips=(0, -0.6, -0.3, -4, 10, 0), right=fist("right", (-0.35, 0.1, -0.95), (0.1, 0.9, -0.3), (0, 0, -1), 0.4))
    c.key(10, grip=0, grip_at=1.0)
    c.key(17, "inout", grip=1)
    c.key(26, "out", hips=(0, -0.38, 0.35, 15, -12, 0), head=(-6, 4, 0), right=fist("right", (-0.42, 0.9, -0.1), (0.05, 0.45, 0.9), (0, 0.9, -0.45), 0.5))
    c.key(40, "linear", hips=(0, -0.42, 0.45, 19, -14, 0), head=(-8, 4, 0), right=fist("right", (-0.42, 0.9, 0.0), (0.05, 0.25, 0.97), (0, 0.97, -0.25), 0.5))
    c.mark("windup", 24)
    c.key(12, right_foot=(1.0, 0.9, 0, -30), left_foot=(-0.9, -1.0, 0, 8))
    c.key(38, left_foot=(-0.9, -1.0, 0, 8))
    c.key(45, "in", left_foot=(-0.9, -2.2, 0, 8))
    c.mark("trail_on", 41)
    c.key(43, "linear", hips=(0, -0.55, -0.1, 0, -6, 0), right=fist("right", (-0.42, 0.85, -0.5), (0, 0.95, 0.3), (0, 0.3, -0.95), 0.5))
    c.key(45, "linear", hips=(0, -0.9, -0.7, -26, 0, 0), right=fist("right", (-0.45, 0.35, -0.95), (0, 0.45, -0.9), (0, -0.9, -0.4), 0.55))
    c.hit(46, "linear", hips=(0, -1.15, -0.95, -40, 2, 0), head=(14, 0, 0), right=fist("right", (-0.45, 0.0, -1), (0, -0.2, -0.98), (0, -1, 0.2), 0.55))
    c.key(48, "out", hips=(0, -1.25, -1.0, -44, 2, 0), right=fist("right", (-0.45, -0.05, -1), (0, -0.24, -0.97), (0, -1, 0.2), 0.5))
    c.mark("trail_off", 49)
    c.key(54, "out", hips=(0, -1.17, -0.96, -40, 2, 0), head=(12, 0, 0), right=fist("right", (-0.45, -0.05, -1), (0, -0.23, -0.97), (0, -1, 0.2), 0.45))
    c.key(74, "linear", hips=(0, -1.22, -0.95, -41, 2, 0), head=(12, 0, 0), right=fist("right", (-0.45, -0.08, -1), (0, -0.22, -0.97), (0, -1, 0.2), 0.45),
          left_foot=(-0.9, -2.2, 0, 8), right_foot=(1.0, 0.9, 0, -30), grip=1)
    c.mark("recover", 66)
    c.key(84, "inout", grip=0)
    c.key(90, hips=(0, -0.55, -0.2, -8, -10, 0), right=fist("right", (0.0, -0.2, -0.95), (0.0, 0.9, -0.3), (0.4, -0.5, 0.2), 0.1))
    c.guard(111, "inout")
    return c


def sprint():
    """Thrown forward over his own feet, the blade dragged out behind him. One cycle is two steps."""
    c = Six("sprint", "greatsword", 28, SWORD, loop=True)
    n = 28

    def at(f):
        """The right foot lands at 0, the left one half a cycle later."""
        from math import sin, cos, pi, tau
        a = tau * f / n
        bounce = 0.17 * cos(2 * a - 0.9)
        hips = (0.10 * sin(a), -0.32 + bounce, 0.1, -40 + 4 * cos(2 * a), 17 * cos(a) - 6, 5 * sin(a))

        def foot(phase, x):
            t = (phase % 1)
            if t < 0.42:                                     # on the ground, from ahead to behind
                k = t / 0.42
                return (x, -1.35 + 3.15 * k, max(0, k - 0.72) * 1.6, 0)
            k = (t - 0.42) / 0.58                             # up behind him and through under the hip
            s = k * k * (3 - 2 * k)
            return (x, 1.8 - 3.15 * s, 0.45 * (1 - k) + 1.0 * sin(pi * k) ** 0.8, 0)
        swing = cos(a)
        return dict(hips=hips, head=(6, 0, -3 * sin(a)),
                    right_foot=foot(f / n, 0.42), left_foot=foot(f / n + 0.5, -0.42),
                    right=fist("right", (0.62, -0.42 - 0.05 * swing, 0.62), (0.72, -0.27 + 0.05 * cos(2 * a), 0.63), DOWN, 0.1),
                    left=fist("left", (-0.32 - 0.12 * swing, -0.45 + 0.1 * abs(swing), -0.85 * swing - 0.1), (0, 0.3, -1), None, 0.05))
    for f in range(n + 1):
        c.key(f, "linear", **at(f))
    c.mark("right", 0)
    c.mark("left", n // 2)
    return c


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


CLIPS = [idle, sprint, m1_1, m1_2, m1_3, m1_4, m1_5, roll, dagger_idle, dagger_flip, dagger_swap]
OUT = os.path.join(HERE, "..", "..", "..", "src", "shared", "Data", "Clips6.luau")


def value(args, name, other):
    return args[args.index(name) + 1] if name in args else other


def main(args):
    names = {f.__name__: f for f in CLIPS}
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
            tip = [p["RW"].point((0, 0, -5.9 if c.weapon == "greatsword" else -2.2)) for p in frames]
            deep = min((t[1], f) for f, t in enumerate(tip))
            print(f"{name:12} {c.length:4}  low {low[0]:.2f} f{low[1]}  tip {deep[0]:.2f} f{deep[1]}  "
                  + "  ".join(f"{k} {v:.2f} f{f}" for k, (v, f) in worst.items() if v > 0.1))
    if "--export" in args:
        text = ["--!strict", "-- generated by art/combat/r6/moves6.py, never edited by hand: clips for the six block body (client/Body6.luau).",
                "-- a track is flat { frame, x, y, z (studs x 1000), qx, qy, qz, qw (x 10000), ... }, 60 frames a second",
                "return {"]
        text += [lua(name, pack(make())) for name, make in names.items()]
        text += ["} :: { [string]: any }", ""]
        with open(OUT, "w", newline="\n") as f:
            f.write("\n".join(text))
        print(os.path.getsize(OUT), "characters")


if __name__ == "__main__":
    main(sys.argv[1:])
