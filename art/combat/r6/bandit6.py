"""The clips of the bandit, on the six block body (see moves6.py for how they are written and looked at).

    python3 bandit6.py --sheet attack_string [--frames 0,10,20] [--views threeq,side] [--out FILE]
    python3 bandit6.py --check
    python3 bandit6.py --export            writes src/shared/Data/MobClips/bandit.luau

Every attack draws back into a pose that stands still, strikes in two or three frames and stands again. The times of
release and hits are those of src/shared/Data/Mobs.luau.
"""
import os
import sys
from math import sin, cos, pi, tau

from clip6 import Six, fist, pack, HERE
import moves6

DOWN = (0, -1, 0)
L, Rt = "left", "right"


def r(way, aim, push=None, slide=0.0):
    return fist("right", way, aim, push, slide)


def l(way, slide=0.0, aim=(0, 0.3, -1)):
    return fist("left", way, aim, None, slide)


# at ease: the flat of the blade on the shoulder, the other hand on the belt
EASE = {"hips": (0.12, -0.2, 0.0, 3, -14, 4), "head": (0, 4, -3),
        "right": r((0.05, -0.45, -0.88), (0.34, 0.66, 0.66), (0.7, -0.5, 0.2)),
        "left": l((-0.42, -0.88, -0.2)),
        "right_foot": (0.75, 0.2, 0, -24), "left_foot": (-0.62, -0.15, 0, 16)}
# on guard: side on, low, the sword back at the hip with its point at the other, the free hand out in front
READY = {"hips": (0.05, -0.55, 0.05, -12, -36, 0), "head": (0, 0, 0),
         "right": r((0.72, -0.62, -0.1), (-0.2, 0.3, -0.93), DOWN, 0.05),
         "left": l((0.0, -0.3, -0.95), 0.05),
         "right_foot": (0.95, 0.95, 0, -42), "left_foot": (-0.75, -1.05, 0, 4)}


def clip(name, length, home=READY, loop=False):
    c = Six(name, "sword", length, home, loop=loop)
    c.guard(0)
    return c


def idle():
    c = clip("idle", 200, EASE, True)
    # taps the blade on his shoulder, then the weight goes to the other leg
    for f, up in ((22, 0.14), (30, 0), (38, 0.1), (46, 0)):
        c.key(f, "inout", right=r((0.05, -0.45 + up, -0.88), (0.34, 0.66 + up * 1.6, 0.66 - up), (0.7, -0.5, 0.2)))
    c.key(56, "inout", hips=(0.12, -0.24, 0.0, 2, -15, 5), head=(0, 8, -3))
    c.key(104, "inout", hips=(-0.2, -0.2, 0.02, 2, -8, -5), head=(2, -16, 4), left=l((-0.46, -0.86, -0.16)),
          right=r((0.08, -0.5, -0.86), (0.36, 0.64, 0.66), (0.7, -0.5, 0.2)))
    c.key(150, "inout", hips=(-0.2, -0.26, 0.02, 1, -8, -5), head=(2, -22, 4))
    c.guard(200, "inout")
    return c


def ready():
    c = clip("ready", 110, READY, True)
    c.key(55, "inout", hips=(0.0, -0.66, 0.08, -14, -38, 1), right=r((0.72, -0.66, -0.06), (-0.2, 0.26, -0.94), DOWN, 0.05),
          left=l((0.0, -0.36, -0.93), 0.05))
    c.guard(110, "inout")
    return c


def steps(name, way, home, n=44, studs=1.7, share=0.6, lift=0.42, sway=1.0, lean=0.0):
    """Walks one way with both feet kept under the hips they belong to. stride: what the ground does in one loop."""
    c = Six(name, "sword", n, home, loop=True)
    rf, lf, h = home["right_foot"], home["left_foot"], home["hips"]

    def foot(base, t):
        t %= 1
        if t < share:
            k = 0.5 - t / share
            up = 0
        else:
            x = (t - share) / (1 - share)
            k = -0.5 + x * x * (3 - 2 * x)
            up = lift * sin(pi * x)
        return (base[0] + way[0] * studs * k, base[1] + way[1] * studs * k, up, base[3])
    for f in range(n + 1):
        a = tau * f / n
        c.key(f, "linear", hips=(h[0] + 0.07 * sway * sin(a), h[1] - 0.05 + 0.08 * cos(2 * a - 0.8), h[2], h[3] + lean + 2 * cos(2 * a),
                                 h[4] + 5 * sway * cos(a), h[5] + 3 * sway * sin(a)),
              right_foot=foot(rf, f / n), left_foot=foot(lf, f / n + 0.5), head=home["head"])
        dip = 0.05 * cos(2 * a)
        c.key(f, "linear", right=(tuple(p + (0, dip, 0)[i] for i, p in enumerate(home["right"][0])), *home["right"][1:]),
              left=(tuple(p + (0, dip, 0.12 * sway * cos(a))[i] for i, p in enumerate(home["left"][0])), *home["left"][1:]))
    c.stride = studs / share
    c.mark("foot1", 0)
    c.mark("foot2", n // 2)
    return c


def stroll():
    return steps("stroll", (0, -1), {**EASE, "right_foot": (0.55, 0, 0, -10), "left_foot": (-0.55, 0, 0, 10)}, 60, 2.1, lean=-3)


def walk():
    return steps("walk", (0, -1), {**READY, "right_foot": (0.7, 0.5, 0, -25), "left_foot": (-0.6, -0.5, 0, 4)}, 44, 2.1, lean=-3)


def walk_back():
    return steps("walk_back", (0, 1), {**READY, "right_foot": (0.75, 0.6, 0, -30), "left_foot": (-0.65, -0.6, 0, 4)}, 44, 1.7, lean=4)


def walk_left():
    return steps("walk_left", (-1, 0), READY, 44, 1.5)


def walk_right():
    return steps("walk_right", (1, 0), READY, 44, 1.5)


def run():
    home = {**READY, "hips": (0, -0.4, 0, -30, -18, 0), "head": (4, 0, 0),
            "right": r((0.7, -0.5, 0.52), (0.62, -0.18, 0.76), DOWN, 0.1),
            "left": l((-0.3, -0.5, -0.8)), "right_foot": (0.42, 0.2, 0, 0), "left_foot": (-0.42, 0.2, 0, 0)}
    c = steps("run", (0, -1), home, 28, 3.6, 0.42, 1.05, 1.6)
    for f in range(29):
        k = cos(tau * f / 28)
        c.key(f, "linear", left=l((-0.35 - 0.1 * k, -0.5 + 0.1 * abs(k), -0.8 * k - 0.1), 0.05))
    return c


def alert():
    """Sees you: the head snaps round first, then the sword comes off the shoulder in one cut through the air."""
    c = clip("alert", 60, EASE)
    c.key(7, "out", head=(-4, 0, 0), hips=(0.1, -0.1, 0.05, 6, -10, 2))
    c.key(18, "linear", hips=(0.12, -0.16, 0.12, 8, -24, 3), right=r((0.3, -0.05, -0.9), (0.35, 0.86, 0.35), (0.7, -0.5, 0.2), 0.1))
    c.key(20, right_foot=EASE["right_foot"], left_foot=EASE["left_foot"])
    c.mark("trail_on", 21)
    c.key(25, "linear", hips=(0.0, -0.5, -0.1, -10, 18, -3), right=r((-0.05, -0.3, -0.95), (-0.45, -0.35, -0.8), (-0.6, -0.6, 0), 0.2))
    c.key(27, "out", hips=(0.0, -0.6, -0.1, -14, 24, -4), right=r((-0.35, -0.6, -0.7), (-0.75, -0.6, 0.15), (-0.5, -0.6, 0.4), 0.15),
          left=l((-0.75, -0.4, 0.45)))
    c.mark("trail_off", 29)
    c.key(38, "linear", hips=(0.0, -0.62, -0.08, -13, 23, -4), right=r((-0.35, -0.62, -0.7), (-0.74, -0.62, 0.18), (-0.5, -0.6, 0.4), 0.13))
    c.guard(60, "inout", **READY)
    return c


def attack_string():
    """Down from the shoulder, back across, and then the one that waits: over his head, and it hangs there."""
    c = clip("attack_string", 210)
    # one
    c.key(10, "out", hips=(0.15, -0.5, 0.3, 4, -66, 4))
    c.key(20, "out", hips=(0.2, -0.62, 0.42, 7, -80, 6), head=(0, 4, -4), left=l((-0.5, 0.1, -0.85), 0.1),
          right=r((0.75, 0.62, 0.3), (0.45, 0.7, 0.55), (0.6, 0.1, -0.7), 0.15))
    c.key(35, "linear", hips=(0.22, -0.7, 0.5, 9, -86, 7), left=l((-0.55, 0.14, -0.82), 0.16),
          right=r((0.72, 0.7, 0.36), (0.48, 0.62, 0.62), (0.6, 0.1, -0.7), 0.2))
    c.mark("windup", 20)
    c.mark("glint1", 25)
    c.key(28, left_foot=(-0.75, -1.05, 0, 4), right_foot=(0.95, 0.95, 0, -60))
    c.key(37, "in", left_foot=(-0.75, -2.0, 0, 12))
    c.mark("release", 37)
    c.mark("trail_on", 36)
    c.key(39, "linear", hips=(0.0, -0.8, -0.1, -8, -34, 0), right=r((0.7, 0.8, -0.3), (0.6, 0.8, -0.1), (0.3, 0.1, -0.9), 0.25))
    c.key(41, "linear", hips=(-0.12, -0.95, -0.45, -18, 14, -6), left=l((-0.9, -0.1, 0), 0.1),
          right=r((0.35, 0.2, -0.95), (0.55, 0.05, -0.83), (-0.4, -0.7, 0), 0.4))
    c.hit(42, "linear", hips=(-0.18, -1.0, -0.58, -23, 34, -8), head=(4, 0, 6),
          right=r((0.05, -0.1, -1.0), (0.0, -0.3, -0.95), (-0.6, -0.6, 0), 0.45))
    c.key(44, "out", hips=(-0.24, -1.06, -0.68, -28, 62, -9), left=l((-0.65, 0.1, 0.75), 0.15, (0, 0.3, 1)),
          right=r((-0.65, -0.4, -0.75), (-0.92, -0.35, 0.05), (-0.2, -0.6, 0.8), 0.4))
    c.mark("trail_off", 46)
    c.key(52, "linear", hips=(-0.25, -1.04, -0.68, -27, 62, -8), right=r((-0.66, -0.42, -0.74), (-0.9, -0.33, 0.12), (-0.2, -0.6, 0.8), 0.38),
          left=l((-0.68, 0.04, 0.72), 0.12, (0, 0.3, 1)))
    # two: coils on and comes back level
    c.key(60, "out", hips=(-0.3, -0.98, -0.6, -20, 84, -9), head=(2, -6, 4), left=l((-0.8, 0.15, 0.5), 0.1, (0, 0.3, 1)),
          right=r((-0.72, -0.05, -0.65), (-0.75, 0.1, 0.66), (-0.7, -0.5, -0.4), 0.3))
    c.key(63, "linear", hips=(-0.3, -1.0, -0.58, -20, 88, -9), right=r((-0.72, -0.04, -0.62), (-0.7, 0.1, 0.71), (-0.7, -0.5, -0.4), 0.3))
    c.mark("trail_on2", 64)
    c.key(56, left_foot=(-0.75, -2.0, 0, 12), right_foot=(0.95, 0.95, 0, -40))
    c.key(65, "inout", right_foot=(1.2, -1.6, 0, -16))
    c.key(67, "linear", hips=(0.0, -0.9, -0.85, -13, 30, -2), right=r((-0.2, 0.0, -0.97), (-0.75, 0.08, -0.65), (-0.2, 0.2, -0.9), 0.4))
    c.hit(69, "linear", hips=(0.12, -0.82, -1.05, -8, -18, 3), head=(0, 0, -3), left=l((-0.7, -0.4, -0.5), 0.05),
          right=r((0.4, 0.1, -0.95), (0.35, 0.12, -0.93), (0.6, 0.2, -0.5), 0.45))
    c.key(71, "out", hips=(0.2, -0.78, -1.1, -4, -52, 5), left=l((-0.45, -0.5, -0.75), 0.05),
          right=r((0.95, 0.15, -0.1), (0.85, 0.2, 0.48), (0.4, 0, 0.9), 0.35))
    c.mark("trail_off2", 73)
    c.key(80, "linear", hips=(0.2, -0.82, -1.08, -5, -54, 5), right=r((0.95, 0.12, -0.06), (0.8, 0.18, 0.57), (0.4, 0, 0.9), 0.32))
    # three: up and back, and waits
    c.key(96, "inout", hips=(0.1, -0.5, -0.6, 14, -40, 3), head=(-8, 6, 0), left=l((-0.35, 0.35, -0.9), 0.2),
          right=r((0.5, 1.0, 0.0), (0.06, 0.55, 0.83), (0, 0.8, -0.5), 0.3))
    c.key(119, "linear", hips=(0.12, -0.42, -0.5, 20, -46, 4), head=(-12, 8, 0), left=l((-0.4, 0.42, -0.86), 0.28),
          right=r((0.45, 1.0, 0.12), (0.02, 0.28, 0.96), (0, 0.9, -0.3), 0.36))
    c.mark("glint2", 106)
    c.key(84, right_foot=(1.2, -1.6, 0, -16), left_foot=(-0.75, -1.8, 0, 12))
    c.key(98, "inout", left_foot=(-0.8, 0.0, 0, 20), right_foot=(1.0, 0.2, 0, -45))
    c.key(114, left_foot=(-0.8, 0.0, 0, 20), right_foot=(1.0, 0.2, 0, -45))
    c.key(123, "in", left_foot=(-0.85, -2.3, 0, 8))
    c.mark("trail_on3", 120)
    c.key(123, "linear", hips=(0.05, -0.7, -0.75, -4, -20, 0), right=r((0.45, 0.95, -0.45), (0.02, 0.95, 0.2), (0, 0.3, -0.95), 0.4))
    c.key(125, "linear", hips=(0, -1.05, -1.0, -30, 10, -2), left=l((-0.85, -0.3, 0.3), 0.1, (0, 0.3, 1)),
          right=r((0.1, 0.35, -1.0), (0.02, 0.35, -0.93), (0, -0.9, -0.4), 0.5))
    c.hit(126, "linear", hips=(0, -1.22, -1.15, -42, 22, -3), head=(14, 0, 3),
          right=r((-0.05, -0.12, -1), (0.0, -0.3, -0.95), (0, -1, 0.2), 0.5))
    c.key(128, "out", hips=(0, -1.32, -1.2, -47, 26, -3), left=l((-0.7, -0.05, 0.8), 0.15, (0, 0.3, 1)),
          right=r((-0.05, -0.24, -1), (0, -0.33, -0.94), (0, -1, 0.2), 0.45))
    c.mark("trail_off3", 130)
    c.mark("slam1", 126)
    # stuck there with his weight on it: the opening
    c.key(136, "out", hips=(0, -1.22, -1.16, -43, 24, -3), head=(12, 0, 3), right=r((-0.05, -0.2, -1), (0, -0.32, -0.94), (0, -1, 0.2), 0.42))
    c.key(166, "linear", hips=(0, -1.3, -1.14, -45, 24, -3), head=(16, 0, 3), left=l((-0.7, -0.15, 0.75), 0.1, (0, 0.3, 1)),
          right=r((-0.05, -0.22, -1), (0, -0.33, -0.94), (0, -1, 0.2), 0.42), left_foot=(-0.85, -2.3, 0, 8), right_foot=(1.0, 0.2, 0, -45))
    c.mark("recover", 134)
    c.key(188, hips=(0, -0.8, -0.4, -16, -8, 0), head=(8, 0, 0), right=r((0.4, -0.55, -0.75), (-0.05, -0.05, -1), DOWN, 0.1))
    c.guard(210, "inout")
    return c


def attack_lunge():
    """Sinks onto the back leg with the point at your chest, stays there, and is thrown along behind it."""
    c = clip("attack_lunge", 132)
    c.key(16, "out", hips=(0.25, -0.95, 0.7, 2, -80, 6), head=(0, 2, -4), left=l((-0.3, 0.05, -0.95), 0.3),
          right=r((0.6, 0.05, 0.72), (-0.05, 0.02, -1), (0, -1, 0), 0.15))
    c.key(41, "linear", hips=(0.3, -1.1, 0.9, 5, -92, 8), head=(0, 4, -4), left=l((-0.36, 0.08, -0.92), 0.4),
          right=r((0.62, 0.04, 0.8), (-0.05, 0.02, -1), (0, -1, 0), 0.28))
    c.mark("windup", 16)
    c.mark("glint1", 28)
    c.key(14, right_foot=(0.95, 1.6, 0, -62), left_foot=(-0.65, -0.8, 0, 2))
    c.key(42, right_foot=(0.95, 1.6, 0, -62), left_foot=(-0.65, -0.8, 0, 2))
    c.mark("release", 43)
    c.mark("trail_on", 43)
    c.key(47, "in", hips=(0.15, -0.9, 0.1, -16, -66, 2), left_foot=(-0.6, -1.4, 0.7, 0), right_foot=(0.9, 2.0, 0.1, -40))
    c.key(52, "linear", hips=(0.0, -0.95, -0.7, -22, -20, -2), left=l((-0.8, 0.1, -0.4), 0.1),
          right=r((0.5, 0.0, -0.55), (-0.05, 0.02, -1), (0, -1, 0), 0.1))
    c.hit(55, "linear", hips=(-0.1, -1.12, -1.5, -28, 50, -6), head=(8, 0, 4), left=l((-0.85, 0.2, 0.4), 0.2, (0, 0.2, 1)),
          right=r((0.3, 0.32, -0.98), (-0.03, 0.0, -1), (0, -1, 0), 0.7), left_foot=(-0.6, -2.7, 0, 6), right_foot=(0.85, 0.7, 0, -45))
    c.key(57, "out", hips=(-0.12, -1.16, -1.66, -31, 62, -7), left=l((-0.75, 0.3, 0.6), 0.2, (0, 0.2, 1)),
          right=r((0.55, 0.34, -0.85), (-0.02, -0.02, -1), (0, -1, 0), 0.7))
    c.mark("trail_off", 60)
    c.key(64, "out", hips=(-0.1, -1.14, -1.52, -28, 58, -6), right=r((0.55, 0.28, -0.85), (-0.02, -0.03, -1), (0, -1, 0), 0.6))
    c.key(90, "linear", hips=(-0.1, -1.22, -1.48, -29, 58, -6), head=(12, 0, 4), left=l((-0.78, 0.12, 0.58), 0.12, (0, 0.2, 1)),
          right=r((0.55, 0.22, -0.85), (-0.02, -0.08, -1), (0, -1, 0), 0.55), left_foot=(-0.6, -2.7, 0, 6), right_foot=(0.85, 0.7, 0, -45))
    c.mark("recover", 64)
    c.key(110, hips=(0, -0.7, -0.4, -12, -10, 0), right=r((0.5, -0.4, -0.7), (-0.1, 0.2, -0.97), DOWN, 0.1))
    c.guard(132, "inout")
    return c


def attack_riposte():
    """What follows a blow he has turned aside: short, flat, from where the sword already is."""
    c = clip("attack_riposte", 96)
    c.key(9, "out", hips=(0.2, -0.7, 0.2, 0, -84, 5), head=(0, 4, -4), left=l((-0.35, 0.0, -0.93), 0.15),
          right=r((0.9, 0.12, 0.3), (0.55, 0.12, 0.82), (0.8, 0, -0.5), 0.2))
    c.key(25, "linear", hips=(0.22, -0.78, 0.28, 0, -92, 6), right=r((0.88, 0.14, 0.38), (0.45, 0.12, 0.88), (0.8, 0, -0.5), 0.26))
    c.mark("windup", 9)
    c.mark("glint1", 13)
    c.mark("release", 27)
    c.mark("trail_on", 27)
    c.key(20, left_foot=(-0.75, -1.05, 0, 4), right_foot=(0.95, 0.95, 0, -60))
    c.key(29, "in", left_foot=(-0.75, -2.0, 0, 12))
    c.key(30, "linear", hips=(0.0, -0.85, -0.2, -8, -20, 0), right=r((0.85, 0.1, -0.5), (0.85, 0.05, -0.5), (0.3, 0, -0.9), 0.35))
    c.hit(32, "linear", hips=(-0.15, -0.95, -0.6, -15, 34, -5), head=(2, 0, 4), left=l((-0.9, 0.1, 0.2), 0.15, (0, 0.2, 1)),
          right=r((0.1, 0.0, -1), (0.05, -0.02, -1), (-0.8, 0, 0), 0.5))
    c.key(34, "out", hips=(-0.2, -0.98, -0.66, -18, 64, -7), right=r((-0.72, -0.05, -0.75), (-0.94, 0.0, 0.3), (-0.2, 0, 0.9), 0.4))
    c.mark("trail_off", 36)
    c.key(62, "linear", hips=(-0.2, -1.04, -0.66, -19, 64, -7), head=(8, 0, 4), left=l((-0.9, 0.0, 0.3), 0.1, (0, 0.2, 1)),
          right=r((-0.72, -0.1, -0.73), (-0.9, -0.06, 0.4), (-0.2, 0, 0.9), 0.36), left_foot=(-0.75, -2.0, 0, 12), right_foot=(0.95, 0.95, 0, -40))
    c.mark("recover", 40)
    c.guard(96, "inout")
    return c


# the blade slanted in front of him, the free hand against its back
WALL = {"hips": (0.0, -0.72, 0.15, -6, -14, 0), "head": (4, 0, 0),
        "right": r((-0.25, -0.12, -0.96), (-0.62, 0.78, -0.08), (0.2, 0, -1), 0.25),
        "left": fist("left", (-0.12, 0.62, -0.78), (-0.62, 0.78, -0.08), (0.2, 0, -1), 0.2),
        "right_foot": (1.0, 0.95, 0, -34), "left_foot": (-0.85, -0.85, 0, 8)}


def guard():
    c = Six("guard", "sword", 60, WALL, loop=True)
    c.guard(0)
    c.key(30, "inout", hips=(0.0, -0.8, 0.17, -7, -15, 0))
    c.guard(60, "inout")
    return c


def parry():
    """Takes the blow on the flat and throws it off to his right; his own arm is already on the way back."""
    c = Six("parry", "sword", 30, WALL)
    c.guard(0)
    c.key(2, "linear", hips=(0.0, -0.8, 0.3, 2, -20, 2))
    c.key(5, "linear", hips=(0.1, -0.6, -0.1, 2, -44, 4), left=l((-0.6, -0.1, -0.7), 0.05),
          right=r((0.45, 0.35, -0.85), (0.55, 0.8, -0.2), (0.7, 0, -0.7), 0.35))
    c.key(9, "out", hips=(0.15, -0.58, -0.1, 4, -58, 5), right=r((0.75, 0.3, -0.45), (0.75, 0.62, 0.15), (0.7, 0, -0.7), 0.3))
    c.key(20, "linear", hips=(0.16, -0.62, -0.05, 4, -60, 5), right=r((0.78, 0.26, -0.4), (0.74, 0.58, 0.25), (0.7, 0, -0.7), 0.28))
    c.guard(30, "inout", **READY)
    c.mark("trail_on", 2)
    c.mark("trail_off", 9)
    return c


def hurt(name, length, way, far):
    """way: yaw, pitch and roll the blow throws the body into, in degrees; far: how hard."""
    c = clip(name, length)
    yaw, pitch, roll = way
    a = max(3, round(length * 0.16))
    c.key(a, "out", hips=(roll * -0.012 * far, -0.5 - 0.12 * far, 0.35 * far * (1 if pitch >= 0 else -1), pitch, -36 + yaw, roll), head=(-pitch * 0.8, yaw * 0.4, -roll),
          left=l((-0.95, -0.05 + 0.1 * far, -0.1), 0.1), right=r((0.95, -0.3 + 0.12 * far, 0.2), (0.7, 0.35, -0.3), DOWN, 0.1))
    c.key(round(length * 0.5), "linear", hips=(roll * -0.012 * far, -0.56 - 0.14 * far, 0.38 * far * (1 if pitch >= 0 else -1), pitch * 0.85, -36 + yaw * 0.9, roll),
          head=(-pitch * 0.4, yaw * 0.3, -roll), left=l((-0.9, -0.2, -0.2), 0.05), right=r((0.92, -0.4, 0.15), (0.7, 0.2, -0.4), DOWN, 0.1))
    if far > 1:
        back = 1 if pitch >= 0 else -1
        c.key(a + 6, "out", right_foot=(1.05, 0.95 + 0.9 * back, 0, -40))
        c.key(length - 8, right_foot=(1.05, 0.95 + 0.9 * back, 0, -40))
    c.guard(length, "inout")
    return c


def hit_light_front():
    return hurt("hit_light_front", 21, (-16, 14, 5), 1)


def hit_light_back():
    return hurt("hit_light_back", 21, (12, -34, 0), 1)


def hit_light_left():
    return hurt("hit_light_left", 21, (-26, 2, -14), 1)


def hit_light_right():
    return hurt("hit_light_right", 21, (26, 2, 14), 1)


def hit_heavy_front():
    return hurt("hit_heavy_front", 48, (-30, 26, 8), 1.9)


def hit_heavy_back():
    return hurt("hit_heavy_back", 48, (18, -48, 0), 1.9)


def hit_heavy_left():
    return hurt("hit_heavy_left", 48, (-46, 10, -22), 1.8)


def hit_heavy_right():
    return hurt("hit_heavy_right", 48, (46, 10, 22), 1.8)


def stagger():
    c = hurt("stagger", 60, (-30, 26, 8), 1.9)
    return c


KNEE = {"hips": (0.05, -1.35, 0.1, -26, -12, 4), "head": (24, 0, 6), "right": r((0.4, -0.1, -0.9), (0.3, -0.56, -0.78), (0, -0.8, 0.5), 0.1),
        "left": l((-0.55, -0.8, -0.25)), "right_foot": (0.7, 1.7, 0, -10), "left_foot": (-0.7, -1.0, 0, 6)}


def kneel():
    """His guard is gone: thrown back, down on one knee, only the sword in the ground keeps him up."""
    c = clip("kneel", 108)
    c.key(5, "out", hips=(0.1, -0.4, 0.5, 24, -44, 8), head=(-18, 0, -6), left=l((-0.9, 0.3, 0.1), 0.2),
          right=r((0.95, 0.5, 0.1), (0.7, 0.7, 0.2), DOWN, 0.2))
    c.key(12, "linear", hips=(0.1, -0.55, 0.6, 16, -40, 8))
    c.key(8, "out", right_foot=(1.0, 1.7, 0, -30))
    c.key(20, "in", **{k: v for k, v in KNEE.items()})
    c.mark("slam1", 20)
    c.key(24, "out", hips=(0.05, -1.46, 0.1, -32, -12, 5), head=(32, 0, 8))
    for f in (44, 64, 84):
        up = 0.1 if f != 64 else 0
        c.key(f, "inout", hips=(0.05, -1.42 + up, 0.1, -30 + up * 40, -12, 5), head=(28 - up * 80, 0, 7))
    c.key(88, **{k: KNEE[k] for k in ("right", "left", "right_foot", "left_foot")})
    c.guard(108, "inout")
    return c


FLAT = {"hips": (0, -1.42, 0.2, 86, -6, 0), "head": (6, 14, 0), "right": r((0.95, 0.05, 0.12), (0.8, 0.0, -0.3), (0, 0, 1)),
        "left": l((-0.92, 0.1, 0.15), 0, (-1, 0.1, 0)), "right_foot": (0.7, -0.25, 0, 0), "left_foot": (-0.65, -0.1, 0, 0)}


def lying(c, f, ease="out", up=0.0, pitch=86, **more):
    h = FLAT["hips"]
    c.key(f, ease, **{**FLAT, "hips": (h[0], h[1] + up, h[2], pitch, h[4], h[5]), "ride": 1, **more})
    return c


def launched():
    """Off his feet and onto his back. The floor is under him at the end."""
    c = clip("launched", 37)
    c.key(4, "out", hips=(0, 0.3, 0.2, 22, -30, 6), head=(20, 0, 0), left=l((-0.6, 0.2, -0.9)), right=r((0.6, 0.2, -0.9), (0.6, 0.5, -0.5)),
          right_foot=(0.7, 0.4, 0, 0), left_foot=(-0.6, -0.8, 0, 0))
    c.key(6, "out", ride=1)
    c.key(16, "out", hips=(0, 1.7, 0.2, 62, -14, 0), right_foot=(0.7, -0.6, 0.5, 0), left_foot=(-0.6, -1.0, 0.2, 0))
    lying(c, 34, "in", 0.0, 92)
    lying(c, 37, "out", 0.12, 88)
    c.mark("slam1", 34)
    return c


def slammed():
    c = clip("slammed", 9)
    c.key(2, ride=1)
    lying(c, 7, "in", 0, 92)
    lying(c, 9, "out", 0.1, 88)
    c.mark("slam1", 7)
    return c


def downed():
    c = Six("downed", "sword", 60, FLAT, loop=True)
    lying(c, 0)
    lying(c, 30, "inout", 0.05, 84, head=(10, 10, 0))
    lying(c, 60, "inout")
    return c


def rise():
    c = Six("rise", "sword", 36, FLAT)
    lying(c, 0)
    c.key(10, "inout", hips=(0.1, -1.4, 0.3, 44, 14, 8), head=(30, 0, 0), left=l((-0.6, -0.75, 0.4)), right_foot=(0.8, -1.2, 0, 0), left_foot=(-0.6, -0.6, 0, 0))
    c.key(12, ride=0)
    c.key(22, "inout", hips=(0.05, -1.3, 0.1, -30, -10, 4), head=(6, 0, 0), right=r((0.5, -0.6, -0.6), (0.1, -0.8, -0.6)), left=l((-0.5, -0.8, -0.4)),
          right_foot=(0.9, 1.2, 0, -30), left_foot=(-0.7, -0.9, 0, 6))
    c.guard(36, "inout", **READY)
    return c


def pinned():
    c = Six("pinned", "sword", 60, KNEE, loop=True)
    c.guard(0)
    c.key(30, "inout", hips=(0.05, -1.42, 0.1, -30, -12, 5), head=(30, 0, 8))
    c.guard(60, "inout")
    return c


def death_full():
    """One step back that does not hold, both knees, the sword falls out of the hand, and forward onto his face."""
    c = clip("death_full", 132)
    c.key(6, "out", hips=(0.05, -0.4, 0.5, 26, -50, 10), head=(-22, 0, -8), left=l((-0.85, 0.4, -0.1), 0.2), right=r((0.95, 0.35, 0.1), (0.7, 0.7, 0.1), DOWN, 0.2))
    c.key(10, "out", right_foot=(1.0, 1.8, 0, -30))
    c.key(20, "linear", hips=(0.1, -0.6, 0.6, 14, -40, 8), head=(-6, 0, -4))
    c.key(34, "in", hips=(0.1, -1.62, 0.5, -6, -20, 3), head=(18, 0, 4), left=l((-0.45, -0.88, -0.1)), right=r((0.6, -0.78, -0.2), (0.3, -0.2, -0.93)),
          right_foot=(0.65, 2.0, 0, 0), left_foot=(-0.65, 1.9, 0, 0))
    c.mark("slam1", 34)
    c.key(38, "out", hips=(0.1, -1.7, 0.5, -10, -18, 3), head=(26, 0, 6))
    c.key(60, "linear", hips=(0.12, -1.66, 0.45, -14, -14, 5), head=(30, 0, 9))
    c.key(58, right=r((0.6, -0.8, -0.1), (0.35, -0.15, -0.92)))
    c.key(62, right_foot=(0.65, 2.0, 0, 0), left_foot=(-0.65, 1.9, 0, 0), ride=0)
    c.key(78, "in", hips=(0.15, -1.48, -0.6, -88, -8, 0), head=(-10, 40, 0), left=l((-0.75, 0.5, -0.3), 0, (0, 1, 0)), right=r((0.8, 0.5, 0.1), (0.8, 0.0, -0.6)),
          right_foot=(0.6, 0.25, 0, 0), left_foot=(-0.6, 0.1, 0, 0), ride=1)
    c.mark("slam2", 78)
    c.key(82, "out", hips=(0.15, -1.38, -0.6, -84, -8, 0))
    c.key(88, "in", hips=(0.15, -1.46, -0.6, -88, -8, 0))
    c.key(132, "linear", hips=(0.15, -1.48, -0.6, -88, -8, 0))
    return c


CLIPS = [idle, stroll, ready, alert, walk, walk_back, walk_left, walk_right, run, attack_string, attack_lunge, attack_riposte, guard, parry,
         hit_light_front, hit_light_back, hit_light_left, hit_light_right, hit_heavy_front, hit_heavy_back, hit_heavy_left, hit_heavy_right,
         stagger, kneel, launched, slammed, downed, rise, pinned, death_full]
OUT = os.path.join(HERE, "..", "..", "..", "src", "shared", "Data", "MobClips", "bandit.luau")
NAMES = {"RW": "Sword"}


def block(make):
    c = make()
    raw = pack(c)
    marks = dict(raw["marks"])
    if hasattr(c, "stride"):
        marks["stride"] = round(c.stride, 4)
    text = [f"\t{c.name} = {{", f"\t\tlength = {raw['length']},", "\t\tfps = 60,",
            "\t\tmarks = { " + ", ".join(f"{k} = {v}" for k, v in sorted(marks.items(), key=lambda m: (m[1], m[0]))) + " }," if marks else "\t\tmarks = {},"]
    turns, moves = [], []
    for name, flat in raw["tracks"].items():
        name = NAMES.get(name, name)
        q = [n for i in range(0, len(flat), 8) for n in (flat[i], *flat[i + 4:i + 8])]
        p = [n for i in range(0, len(flat), 8) for n in flat[i:i + 4]]
        turns.append(f"\t\t\t{name} = {{ {', '.join(map(str, q))} }},")
        moves.append(f"\t\t\t{name} = {{ {', '.join(map(str, p))} }},")
    return "\n".join(text + ["\t\tjoints = {", *turns, "\t\t},", "\t\tat = {", *moves, "\t\t},", "\t},"])


def export():
    """Two files, a module may not be longer than 200,000 characters."""
    halves = [[], []]
    for make in CLIPS:
        halves[0 if sum(map(len, halves[0])) < 130000 else 1].append(block(make))
    note = ("--!strict\n-- generated by art/combat/r6/bandit6.py, never edited by hand: joints turn (quaternions x 10000), "
            "at moves them (studs x 1000)\n")
    files = {OUT.replace(".luau", "_2.luau"): note + "return {\n" + "\n".join(halves[1]) + "\n} :: { [string]: any }\n",
             OUT: note + 'local more = require("./bandit_2")\nlocal clips: { [string]: any } = {\n' + "\n".join(halves[0])
             + "\n}\nfor name, clip in more do\n\tclips[name] = clip\nend\nreturn clips\n"}
    for path, text in files.items():
        with open(path, "w", newline="\n") as f:
            f.write(text)
        print(os.path.basename(path), os.path.getsize(path), "characters")


if __name__ == "__main__":
    if "--export" in sys.argv:
        export()
    else:
        moves6.CLIPS = CLIPS
        moves6.main(sys.argv[1:])
