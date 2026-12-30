"""The Red Cradle: a cage that carries something and protects it. It sways on two root legs, the ribs breathe, the pod
beats; what is seen of the rib trap is the hand closing, not the drop. Timing: docs/combat/RED_CRADLE.md.

    python3 art/mobs/clips_red_cradle.py                     src/shared/Data/MobClips/red_cradle*.luau and the measures
    python3 art/mobs/clips_red_cradle.py --check [clip ...]  only the measures
    python3 art/mobs/clips_red_cradle.py --film N [clip ...] strips of 12 frames, side and front, and the round sheet

It is solved in Blender space (x its left, -y forward, z up) and stored in clip space."""
import json
import math
import os
import subprocess
import sys
from math import cos, exp, pi, sin

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import build  # noqa: E402

KIND = "red_cradle"
MODEL = os.path.join(HERE, "..", "out", "creatures", KIND)
CLIPS = os.path.normpath(os.path.join(HERE, "..", "..", "src", "shared", "Data", "MobClips"))
FPS = 60
# the other leg in front, studs of floor under a part before it is reported
UNDER = -0.25

EASE = {"linear": lambda t: t, "in": lambda t: t ** 2.2, "out": lambda t: 1 - (1 - t) ** 2.2,
        "inout": lambda t: t * t * (3 - 2 * t), "strike": lambda t: t ** 1.6, "heavy": lambda t: 1 - (1 - t) ** 3,
        "back": lambda t: 1 + 2.4 * (t - 1) ** 3 + 1.4 * (t - 1) ** 2}

DEFAULT = dict(root=(0, 0, 0), side=(0, 0, 0), spine=(0, 0, 0, 0), twist=(0,), flare=(0,) * 6, curl=(0,), footL=(0, 0, 0),
               footR=(0, 0, 0), toeL=(0,), toeR=(0,), cord=(0, 0), swing=(0,), sac=(0,), petals=(0,), crawl=(0,), heart=(0,),
               fall=(0, 1.0, -5.4, 22), shake=(0,))
# once the cord is cut the pod lies in front of it
FALLEN = (1, 1.0, -5.4, 22)


class Clip:
    def __init__(self, name, seconds, own=False, loop=False, beat=0.8, breath=1.0, drag=1.0, fn=None):
        self.name, self.length, self.loop = name, round(seconds * FPS), loop
        self.beat, self.breath, self.drag, self.fn = beat, breath, drag, fn
        self.keys, self.marks = {}, {}
        if own:
            self.marks["own"] = 0

    def k(self, t, ease="inout", **channels):
        for n, v in channels.items():
            if n == "flare" and not isinstance(v, (tuple, list)):
                v = (v,) * 6
            v = tuple(v) if isinstance(v, (tuple, list)) else (v,)
            self.keys.setdefault(n, []).append((round(t * FPS), ease, v))
        return self

    def mark(self, name, t):
        self.marks[name] = round(t * FPS)
        return self

    def value(self, name, f):
        if self.fn:
            got = self.fn(f / self.length)
            if name in got:
                v = got[name]
                return tuple(v) if isinstance(v, (tuple, list)) else (v,)
        keys = sorted(self.keys.get(name, ()), key=lambda k: k[0])
        if not keys:
            return DEFAULT[name]
        if f <= keys[0][0]:
            return keys[0][2]
        for a, b in zip(keys, keys[1:]):
            if f <= b[0]:
                t = EASE[b[1]]((f - a[0]) / max(b[0] - a[0], 1))
                return tuple(x + (y - x) * t for x, y in zip(a[2], b[2]))
        return keys[-1][2]


# ---------------------------------------------------------------- the clips

def wave(u, turns=1, lag=0.0):
    return sin(2 * pi * (u * turns - lag))


def idle_fn(u):
    """It stands as if it listened to what it carries: weight from leg to leg, two breaths a round."""
    return dict(root=(.18 * wave(u, 1, .2), -.25 + .16 * wave(u, 2), 2 + 1.5 * wave(u, 1, .35)), side=(.42 * wave(u), 2.6 * wave(u, 1, .08), 2 * wave(u, 1, .3)),
                spine=(0, 1.2 * wave(u, 2, .15), 1.6 * wave(u, 2, .25), 2.2 * wave(u, 2, .35)), swing=(3.5 * wave(u, 1, .3),), cord=(2 * wave(u, 1, .5), 3 * wave(u, 2, .4)))


def gait(speed, duty, high, hips, run=False):
    def made(c):
        seconds = c.length / FPS
        reach = speed * seconds * duty
        c.marks["stride"] = round(speed * seconds, 3)
        c.marks["step1"] = 0
        c.marks["step2"] = c.length // 2
        c.speed, c.duty = speed, duty

        def foot(p):
            if p < duty:
                u = p / duty
                return (0, -reach / 2 + reach * u, 0), 0.0, max(0, u - .75) / .25
            u = (p - duty) / (1 - duty)
            e = u * u * (3 - 2 * u)
            return (0, reach / 2 - reach * e, high * sin(pi * u) ** .8), -14 * sin(pi * u), max(0, 1 - 3 * u)

        def fn(u):
            out = {}
            for side, shift in (("L", 0), ("R", .5)):
                at, toe, heel = foot((u + shift) % 1)
                out["foot" + side] = (at[0], at[1], at[2] + .35 * heel * (1 - (at[2] > 0)))
                out["toe" + side] = toe
            # the weight goes over the standing leg, the body dips as a foot takes it
            over = wave(u, 1, -.25 + (duty - .5) / 2)
            dip = cos(2 * pi * (2 * u - (duty - .5)))
            out["root"] = (.15 * dip, hips - (.34 if run else .24) * dip, (12 if run else 5) + 2 * dip)
            out["side"] = (.75 * over * (.5 if run else 1), 5.5 * over, 5 * wave(u))
            out["spine"] = (0, 1.5 * wave(u, 2, .2), 2.5 * wave(u, 2, .3), 3.5 * wave(u, 2, .4))
            out["twist"] = -2.2 * wave(u)
            out["swing"] = -9 * wave(u, 1, -.05)
            out["cord"] = ((8 if run else 0) + 6 * wave(u, 2, .2), (6 if run else 0) + 8 * wave(u, 2, .38))
            out["flare"] = tuple(2.5 * wave(u, 2, .08 * i) for i in range(6))
            return out
        c.fn = fn
        return c
    return made


def turn(side):
    """The server turns it; the legs find their places again, the far one first."""
    c = Clip(f"turn_{'left' if side > 0 else 'right'}", 1.2)
    first, second = ("R", "L") if side > 0 else ("L", "R")
    for leg, t0 in ((first, .06), (second, .52)):
        c.k(t0, **{"foot" + leg: (0, 0, 0)}).k(t0 + .25, "out", **{"foot" + leg: (.5 * side, -.6, 1.5)}, **{"toe" + leg: -16})
        c.k(t0 + .45, "in", **{"foot" + leg: (0, 0, 0)}, **{"toe" + leg: 0})
    c.k(0, side=(0, 0, 0), root=(0, -.2, 2), twist=0, swing=0)
    c.k(.30, "out", side=(.8 * side * -1 if first == "R" else .8, 6 * side, 9 * side), twist=5 * side, root=(0, -.1, 3), swing=-10 * side)
    c.k(.75, side=(-.6 * side, -5 * side, -3 * side), twist=-2 * side, root=(0, -.35, 3), swing=12 * side)
    c.k(1.2, side=(0, 0, 0), root=(0, -.25, 2), twist=0, swing=0)
    return c.mark("step1", .51).mark("step2", .97)


def alert():
    """Somebody is there: it stops breathing, draws the pod up and leans its cage over it, then squares up."""
    c = Clip("alert", 1.6, beat=2.2)
    c.k(0, root=(0, -.25, 2), flare=0, spine=(0, 0, 0, 0), cord=(0, 0), twist=0)
    c.k(.14, "out", root=(.5, -.05, -3), spine=(-2, -3, -3, -4), flare=12)
    c.k(.55, root=(.6, .1, -5), spine=(-3, -4, -4, -5), flare=14)
    c.k(.80, "strike", root=(-.3, -.8, 12), spine=(3, 4, 5, 7), flare=-9, cord=(9, 8), curl=7)
    c.k(1.05, root=(-.2, -.7, 11), spine=(3, 4, 5, 6), flare=-8, cord=(2, 2), curl=6)
    c.k(1.6, root=(0, -.25, 2), spine=(0, 0, 0, 0), flare=0, cord=(0, 0), curl=0)
    return c.mark("stroke1", .14).mark("stroke2", .80)


def flinch(name="flinch", own=False, fallen=False):
    """The cage shuts against the blow and shivers open."""
    c = Clip(name, .5, own, drag=1.6)
    base = dict(root=(0, -.25, 2), spine=(0, 0, 0, 0), flare=0, side=(0, 0, 0), curl=0, petals=0)
    c.k(0, **base)
    c.k(.05, "out", root=(.55, -.5, -4), spine=(-2, -2, -3, -5), flare=(-11, -13, -12, -10, -8, -7), side=(.15, -4, 3), curl=8, petals=-6)
    c.k(.14, flare=(6, 5, 7, 6, 5, 4), side=(-.1, 3, -2), root=(.35, -.4, 0), curl=1)
    c.k(.24, flare=-4, side=(0, -2, 1))
    c.k(.5, **base)
    return c.mark("stroke1", .05)


def stab(name="attack_stab", fallen=False):
    """One leg comes off the floor, hangs where it can be read, and goes in."""
    c = Clip(name, 2.2, fallen, beat=1.4)
    rest = dict(root=(0, -.25, 2), side=(0, 0, 0), spine=(0, 0, 0, 0), footL=(0, 0, 0), toeL=0, flare=0, twist=0, cord=(0, 0), curl=0)
    c.k(0, **rest)
    c.k(.34, "out", root=(.25, -.3, -3), side=(-.9, -7, -6), footL=(1.3, -.4, 3.8), toeL=-26, spine=(-1, -2, -2, -3), flare=(14, 18, 24, 22, 14, 10), twist=-4)
    c.k(.52, "inout", root=(.4, -.1, -6), side=(-1.0, -8, -9), footL=(1.9, -.9, 5.2), toeL=-40, spine=(-2, -3, -3, -4), flare=(20, 28, 36, 34, 22, 14), twist=-6, cord=(8, 6))
    c.k(.70, "linear", root=(.5, -.05, -7), side=(-1.0, -8, -10), footL=(2.0, -.9, 5.5), toeL=-44, twist=-7)
    # the fast part: eight frames
    c.k(.833, "strike", root=(-1.25, -.95, 11), side=(.25, 3, 5), footL=(-.5, -3.7, 0), toeL=14, spine=(3, 3, 3, 3), flare=-5, twist=4, cord=(12, 10))
    c.k(.93, "out", root=(-1.35, -1.15, 13), spine=(4, 4, 4, 4), flare=-9, cord=(-16, -18))
    c.k(1.42, root=(-1.2, -.95, 11), spine=(2, 2, 2, 2), flare=-2, cord=(5, 5), side=(.2, 2, 3))
    c.k(1.58, "in", root=(-.9, -.7, 8), footL=(-.5, -3.7, 0), toeL=8)
    c.k(1.82, footL=(-.1, -1.8, 1.7), toeL=-14, root=(-.3, -.5, 4), side=(-.5, -4, 0))
    c.k(2.02, "in", footL=(0, 0, 0), toeL=0)
    c.k(2.2, **rest)
    return c.mark("glint", .55).mark("release", .70).mark("hit1", .833).mark("recover", 1.05).mark("step1", 2.02)


def trap(name="attack_trap", fallen=False):
    """The hand. It opens slowly, finger after finger, trembles, and shuts in seven frames; the body only follows."""
    c = Clip(name, 3.3, fallen, beat=1.1, breath=0)
    rest = dict(root=(0, -.25, 2), spine=(0, 0, 0, 0), flare=0, curl=0, footL=(0, 0, 0), footR=(0, 0, 0), cord=(0, 0), side=(0, 0, 0), shake=0)
    c.k(0, **rest)
    # gathers in first, so that the opening reads
    c.k(.18, "out", flare=-7, curl=4, root=(0, -.45, 4))
    c.k(.46, "inout", flare=(22, 26, 24, 14, 8, 4), root=(.4, .2, -5), spine=(-3, -3, -3, -4), curl=-6)
    c.k(.62, "inout", flare=(30, 36, 40, 36, 24, 14), root=(.6, .5, -9), spine=(-5, -5, -6, -7), curl=-10, cord=(9, 6))
    c.k(.82, "out", flare=(34, 40, 46, 46, 40, 30), curl=-14, shake=1.0)
    c.k(1.05, "linear", flare=(36, 42, 48, 48, 44, 34), root=(.65, .55, -10), curl=-15, shake=1.3)
    # seven frames from open to shut, the drop is a third of it and comes a little later
    c.k(1.167, "strike", flare=(-7, -9, -11, -11, -10, -8), curl=22, root=(-.7, -.2, 5), spine=(3, 4, 6, 9), shake=0)
    c.k(1.30, "heavy", flare=(-4, -6, -8, -8, -7, -5), curl=20, root=(-1.3, -.9, 9), spine=(4, 5, 7, 9), cord=(-12, -10))
    c.k(1.55, flare=(-7, -9, -11, -11, -10, -8), curl=23, root=(-1.3, -1.05, 9), cord=(7, 6))
    c.k(1.85, flare=(-6, -8, -9, -9, -8, -7), curl=20, shake=.6)
    c.k(2.10, "linear", flare=(-7, -9, -11, -11, -10, -8), curl=23, root=(-1.3, -1.0, 9), shake=0)
    c.k(2.42, "out", flare=(8, 10, 12, 12, 10, 8), curl=-3, root=(-.7, -.8, 6), spine=(1, 1, 2, 3))
    c.k(2.80, flare=(2, 2, 3, 3, 2, 2), curl=0, root=(0, -.1, 1), spine=(0, 0, 0, 0), cord=(0, 0))
    c.k(3.3, **rest)
    return c.mark("release", 1.05).mark("hit1", 1.167).mark("shadow", .62).mark("recover", 1.40).mark("open", 2.10)


def pendulum():
    """It rocks back on its heels, the pod climbs behind it, hangs there, and goes through along the floor."""
    c = Clip("attack_pendulum", 2.9, beat=1.6, drag=.25)
    rest = dict(root=(0, -.25, 2), spine=(0, 0, 0, 0), flare=0, cord=(0, 0), sac=0, side=(0, 0, 0))
    open_front = (20, 24, 30, 36, 46, 48)
    c.k(0, **rest)
    c.k(.30, "out", root=(.8, -.5, -5), cord=(-14, -8), flare=(8, 10, 13, 16, 22, 24))
    c.k(.68, "inout", root=(1.6, -1.1, -12), spine=(-3, -3, 0, 0), cord=(22, 12), sac=6, flare=open_front)
    c.k(.84, "out", root=(1.75, -1.2, -13), cord=(27, 16), sac=8)
    c.k(.95, "linear", root=(1.75, -1.25, -13), cord=(26, 15), sac=8)
    c.k(1.083, "strike", root=(-.2, -2.05, 4), spine=(1, 1, 0, 0), cord=(-6, -2), sac=-4)
    c.k(1.22, "out", root=(-1.3, -1.6, 9), spine=(2, 3, 2, 2), cord=(-62, -30), sac=-22)
    c.k(1.34, "out", cord=(-70, -36), sac=-24)
    c.k(1.72, "inout", root=(-.3, -1.0, 2), cord=(20, 12), sac=6, spine=(0, 0, 0, 0))
    c.k(2.12, root=(.1, -.6, 1), cord=(-18, -12), sac=-6, flare=(6, 8, 10, 12, 16, 18))
    c.k(2.50, cord=(8, 6), sac=2)
    c.k(2.9, **rest)
    return c.mark("release", .95).mark("hit1", 1.083).mark("trail_on", .95).mark("trail_off", 1.34).mark("recover", 1.45)


def spill():
    """Three beats of the pod, faster each time, and it bursts open under itself."""
    c = Clip("attack_spill", 2.9, beat=0)
    rest = dict(root=(0, -.25, 2), flare=0, petals=0, heart=0, spine=(0, 0, 0, 0), sac=0, cord=(0, 0), shake=0)
    c.k(0, **rest)
    c.k(.20, "out", root=(0, -.6, 3), flare=9)
    for t, size in ((.30, 1.0), (.66, 1.3), (.93, 1.7)):
        c.k(t - .10, "inout", petals=-7 * size, heart=-.1 * size)
        c.k(t, "out", petals=13 * size, heart=.22 * size, flare=9 + 6 * size, spine=(0, 0, -1.5 * size, -2 * size))
        c.mark(f"stroke{1 + (t > .5) + (t > .8)}", t)
    c.k(1.05, "inout", petals=-14, heart=-.25, flare=6, shake=.8, root=(0, -.3, 0))
    c.k(1.15, "linear", petals=-15, heart=-.25, root=(0, -.25, 0))
    c.k(1.267, "strike", petals=62, heart=-.55, root=(0, -1.7, 8), flare=26, spine=(2, 3, 4, 5), cord=(3, 4), shake=0)
    c.k(1.40, "out", petals=72, root=(0, -2.0, 9), flare=30, heart=-.4)
    c.k(1.75, petals=64, heart=-.55, flare=24, root=(0, -1.9, 8))
    c.k(2.10, petals=66, heart=-.45, flare=26)
    c.k(2.55, "inout", petals=14, heart=0, flare=6, root=(0, -.7, 4), spine=(0, 0, 1, 1))
    c.k(2.9, **rest)
    return c.mark("drum", .30).mark("release", 1.15).mark("hit1", 1.267).mark("recover", 1.55).mark("open", 1.40)


def lines(name="attack_lines", fallen=False):
    """It stamps both legs in, one and then the other, and pushes down into them: the roots run."""
    c = Clip(name, 3.3, fallen, beat=1.5)
    rest = dict(root=(0, -.25, 2), spine=(0, 0, 0, 0), flare=0, footL=(0, 0, 0), footR=(0, 0, 0), toeL=0, toeR=0, side=(0, 0, 0), crawl=0, cord=(0, 0), shake=0, curl=0)
    c.k(0, **rest)
    for leg, sx, t in (("L", 1, .14), ("R", -1, .44)):
        c.k(t - .12, **{"foot" + leg: (0, 0, 0)})
        c.k(t + .10, "out", **{"foot" + leg: (.5 * sx, -.5, 2.0), "toe" + leg: -24}, side=(-.7 * sx, -5 * sx, 0))
        c.k(t + .26, "in", **{"foot" + leg: (1.0 * sx, -1.1, 0), "toe" + leg: 8}, side=(.3 * sx, 2 * sx, 0))
    c.mark("step1", .40).mark("step2", .70)
    c.k(.72, side=(0, 0, 0), root=(.2, -.3, -3), spine=(-2, -3, -3, -4), flare=16)
    c.k(.90, "out", root=(.5, 0, -8), spine=(-4, -5, -5, -6), flare=22, cord=(8, 6), shake=.5)
    c.k(1.02, "strike", root=(-.8, -2.0, 16), spine=(4, 4, 5, 6), flare=-12, curl=10, crawl=38, cord=(-8, -6), shake=0)
    c.k(1.16, "out", root=(-.9, -2.25, 18), flare=-14, crawl=44, cord=(-16, -10))
    for i, t in enumerate((1.45, 1.70, 1.95, 2.20)):
        c.k(t, root=(-.85 - .12 * (i % 2), -2.2 + .12 * (i % 2), 17), flare=-13 + 5 * (i % 2), crawl=40 + 6 * (i % 2), shake=.7, cord=(4 - 8 * (i % 2), 3 - 6 * (i % 2)))
    c.k(2.45, "in", root=(-.6, -1.6, 11), crawl=16, flare=-5, curl=4, shake=0)
    for leg, sx, t in (("L", 1, 2.45), ("R", -1, 2.72)):
        c.k(t, **{"foot" + leg: (1.0 * sx, -1.1, 0)})
        c.k(t + .18, "out", **{"foot" + leg: (.5 * sx, -.5, 1.4), "toe" + leg: -18})
        c.k(t + .38, "in", **{"foot" + leg: (0, 0, 0), "toe" + leg: 0})
    c.k(3.3, **rest)
    return c.mark("release", .90).mark("hit1", 1.02).mark("trail_on", .90).mark("trail_off", 2.30).mark("recover", 1.30)


def brood():
    """The pod strains twice, unevenly, and splits wide; while it is open the core is bare."""
    c = Clip("attack_brood", 3.5, beat=0, breath=.5)
    rest = dict(root=(0, -.25, 2), flare=0, petals=0, heart=0, spine=(0, 0, 0, 0), crawl=0, side=(0, 0, 0), shake=0, cord=(0, 0))
    c.k(0, **rest)
    c.k(.26, "out", petals=12, heart=.2, root=(.2, -.2, -3), flare=12, side=(.3, 3, 0))
    c.k(.40, "in", petals=-6, heart=0)
    c.k(.72, "out", petals=22, heart=.35, flare=24, root=(.5, .15, -7), spine=(-2, -3, -3, -4), side=(-.3, -3, 0), shake=.5)
    c.k(.84, "in", petals=2, heart=.05)
    c.k(1.10, "out", petals=-12, heart=-.3, flare=34, root=(.6, .25, -9), shake=1.0, side=(0, 0, 0))
    c.k(1.217, "strike", petals=84, heart=.55, flare=42, root=(.2, -.5, -4), crawl=34, shake=0, cord=(6, 8))
    c.k(1.35, "out", petals=92, heart=.65, flare=44, crawl=40, cord=(-7, -9))
    for i, t in enumerate((1.75, 2.15, 2.55)):
        c.k(t, petals=82 + 8 * (i % 2), heart=.45 + .15 * (i % 2), flare=38 + 5 * (i % 2), crawl=30 + 10 * (i % 2), root=(.2, -.7 - .15 * (i % 2), -2), cord=(3, 3))
    c.k(3.05, "inout", petals=16, heart=.1, flare=4, crawl=6, root=(0, -.6, 4), spine=(0, 0, 1, 1))
    c.k(3.22, "in", petals=-8, heart=0, flare=-6)
    c.k(3.5, **rest)
    return c.mark("release", 1.10).mark("hit1", 1.217).mark("open", 1.35).mark("recover", 1.50)


def stagger():
    c = Clip("stagger", .8, drag=1.4)
    rest = dict(root=(0, -.25, 2), spine=(0, 0, 0, 0), flare=0, side=(0, 0, 0), footR=(0, 0, 0), curl=0)
    c.k(0, **rest)
    c.k(.08, "out", root=(1.2, -.7, -10), spine=(-3, -4, -5, -7), flare=(18, 24, 20, 10, 4, 2), side=(.6, -8, 8))
    c.k(.26, "out", footR=(-.4, 1.3, 1.0))
    c.k(.40, "in", footR=(-.6, 2.2, 0), root=(1.4, -1.0, -6), side=(-.4, 5, -4), flare=-9, curl=7)
    c.k(.55, "inout", flare=4, side=(.2, -2, 2))
    c.k(.8, footR=(0, 0, 0), **{k: v for k, v in rest.items() if k != "footR"})
    return c.mark("stroke1", .08).mark("step1", .40)


# posture broken: both knees out, the cage on the floor and gaping, the pod spilled open in front of it
DOWN = dict(root=(-.7, -3.55, 15), spine=(4, 5, 5, 4), flare=(20, 26, 34, 34, 28, 20), curl=-6, cord=(-34, -40),
            footL=(1.3, .5, 0), footR=(-1.3, .5, 0), petals=48, crawl=58, heart=-.3, side=(0, 0, 0), twist=0, shake=0)


def down_keys(c, t, ease="inout", **changes):
    return c.k(t, ease, **{**DOWN, **changes})


def kneel(name="kneel", fallen=False):
    c = Clip(name, 5.0, fallen, beat=0, breath=0, drag=.6)
    c.k(0, root=(0, -.25, 2), spine=(0, 0, 0, 0), flare=0, curl=0, cord=(0, 0), footL=(0, 0, 0), footR=(0, 0, 0), petals=0, crawl=0, heart=0, side=(0, 0, 0), twist=0, shake=0)
    c.k(.10, "out", root=(.9, .1, -9), spine=(-3, -4, -5, -6), flare=(30, 34, 30, 22, 14, 10), side=(.2, -4, 3))
    down_keys(c, .34, "in", root=(-.9, -3.8, 18), flare=(30, 36, 44, 44, 38, 28), petals=62)
    down_keys(c, .48, "out", root=(-.6, -3.2, 13), flare=(14, 18, 24, 24, 20, 14), petals=40)
    for i, t in enumerate((.66, 1.3, 1.95, 2.6, 3.25, 3.9, 4.55, 5.0)):
        x = (-1) ** i
        down_keys(c, t, root=(-.7, -3.55 + .22 * x, 15 - 1.5 * x), flare=tuple(v + 4.5 * x for v in DOWN["flare"]),
                  spine=(4, 5 - x, 5 - x, 4 - x), petals=48 + 6 * x, heart=-.3 + .12 * x, side=(.15 * x, 1.5 * x, 0))
    return c.mark("fall", .34).mark("stroke1", .34)


def rise(name="rise", fallen=False):
    c = Clip(name, 1.7, fallen, beat=1.4)
    down_keys(c, 0, "linear")
    c.k(.22, "out", petals=12, crawl=20, heart=0)
    # the ribs take the floor like fingers and push
    c.k(.34, "inout", flare=(-6, -4, -2, -2, -4, -6), curl=10, cord=(-20, -20))
    c.k(.62, "inout", root=(-.3, -2.4, 14), spine=(3, 4, 5, 6), footL=(1.3, .5, 0), footR=(-1.3, .5, 0))
    c.k(.78, "out", footL=(.8, .2, 1.1))
    c.k(.95, "in", footL=(0, 0, 0), root=(.3, -1.0, 2), side=(.5, 4, 0))
    c.k(1.10, "out", footR=(-.8, .2, 1.1), flare=(20, 26, 28, 24, 16, 10), curl=-8, root=(.5, -.2, -8), spine=(-3, -3, -4, -5), side=(0, 0, 0), cord=(10, 8))
    c.k(1.28, "in", footR=(0, 0, 0))
    c.k(1.44, "strike", flare=(-8, -10, -12, -12, -10, -8), curl=8, root=(-.2, -.6, 5), spine=(1, 2, 2, 3), cord=(-4, -4))
    c.k(1.7, root=(0, -.25, 2), spine=(0, 0, 0, 0), flare=0, curl=0, cord=(0, 0), crawl=0, petals=0, heart=0, side=(0, 0, 0), footL=(0, 0, 0), footR=(0, 0, 0))
    return c.mark("step1", .95).mark("step2", 1.28).mark("stroke1", 1.44)


def pinned_fn(u):
    """Under a finisher: thrown back on its haunches, the cage forced wide, the pod bare towards whoever strikes."""
    s = sin(2 * pi * u * 7)
    return dict(root=(.9, -3.2 + .06 * s, -15 + 1.2 * sin(2 * pi * u * 5)), side=(.1 * s, 2 * sin(2 * pi * u * 6), 0),
                spine=(-3, -4 + s, -4, -5 - s), flare=tuple(36 + 7 * sin(2 * pi * (u * (2 + i % 2) + i * .17)) for i in range(6)),
                curl=-12, cord=(-44 + 3 * s, -30), footL=(1.6, -1.2, 0), footR=(-1.6, -1.2, 0), petals=56 + 10 * max(0, sin(4 * pi * u)),
                crawl=30 + 16 * sin(2 * pi * u * 3), heart=.3 + .2 * s)


def cut():
    """Phase 2. It strains, the cord parts, the pod falls in front of it and it throws its ribs about looking for it."""
    c = Clip("roar", 2.8, True, beat=1.0, drag=.3)
    hang = (0, 1.0, -5.4, 22)
    c.k(0, root=(0, -.25, 2), spine=(0, 0, 0, 0), flare=0, cord=(0, 0), fall=hang, petals=0, crawl=0, side=(0, 0, 0), shake=0, curl=0, twist=0)
    c.k(.30, "out", root=(.6, .3, -8), spine=(-4, -5, -6, -7), flare=(14, 18, 22, 22, 18, 12), cord=(-8, -12), shake=.6)
    c.k(.72, "inout", root=(1.2, .6, -15), spine=(-5, -7, -8, -10), flare=(26, 30, 36, 36, 30, 22), cord=(-26, -30), shake=1.4)
    c.k(.92, "linear", root=(1.25, .65, -16), cord=(-28, -32), fall=hang, shake=1.6)
    # it parts: the frame goes back, the pod goes down
    c.k(1.02, "out", root=(2.0, -.4, -22), flare=(40, 46, 52, 50, 42, 30), cord=(34, 50), shake=0)
    c.k(1.28, "in", fall=(1, 1.0, -5.4, 30))
    c.k(1.38, "out", fall=(1, 1.05, -5.5, 16), petals=34, root=(1.4, -1.1, -10))
    c.k(1.52, "inout", fall=FALLEN, petals=16, crawl=36)
    c.k(1.60, "inout", root=(.3, -1.5, 4), spine=(2, 3, 5, 7), side=(-1.0, -9, -14), twist=-9, flare=(30, 4, 34, 6, 30, 4), cord=(-18, -34))
    c.k(1.95, "inout", side=(1.0, 9, 14), twist=9, flare=(4, 34, 6, 36, 4, 28), cord=(24, 30), crawl=50)
    c.k(2.30, "inout", side=(-.6, -5, -7), twist=-5, flare=(24, 8, 26, 8, 22, 10), cord=(-10, -16), crawl=38)
    c.k(2.8, root=(.3, -.55, -6), spine=(-3, 2, 5, 9), flare=(10, 30, 6, 26, 12, 20), cord=(14, 24), side=(0, 0, 0), twist=0, crawl=44, petals=18, fall=FALLEN)
    return c.mark("glint", .72).mark("release", .92).mark("stroke1", 1.02).mark("hit1", 1.02).mark("fall", 1.28)


def phase2_fn(u):
    """Only what differs for good: the cut cord, ribs that no longer agree, and the pod on the floor, crawling."""
    creep = wave(u, 2)
    return dict(root=(.3, -.55, -6), spine=(-3, 2, 5, 9), flare=tuple(v + 3 * wave(u, 2, .13 * i) for i, v in enumerate((10, 30, 6, 26, 12, 20))),
                cord=(14 + 9 * wave(u, 1), 24 + 12 * wave(u, 1, .2)), swing=8 * wave(u, 1, .1), petals=18 + 9 * wave(u, 4),
                crawl=34 + 20 * wave(u, 4, .1), heart=.12 * wave(u, 4, .25), fall=(1, 1.0 + .5 * wave(u), -5.4 + .25 * creep, 22 + 7 * wave(u, 2, .25)))


# closed over what lies there, as far as the cage still reaches
LAST = dict(root=(-1.0, -2.0, 17), spine=(5, 6, 8, 9), flare=(-7, -9, -11, -11, -10, -8), curl=22, cord=(-30, -46),
            footL=(.9, .2, 0), footR=(-.9, .2, 0), crawl=0, side=(0, -5, 0), twist=0, shake=0)


def death(name="death", seconds=1.6):
    c = Clip(name, seconds, True, beat=0, breath=0, drag=.3)
    c.k(0, root=(.3, -.55, -6), spine=(-3, 2, 5, 9), flare=(10, 30, 6, 26, 12, 20), cord=(14, 24), fall=FALLEN, petals=18, crawl=44, heart=0,
        curl=0, side=(0, 0, 0), footL=(0, 0, 0), footR=(0, 0, 0), shake=0, twist=0)
    return c


def death_short():
    c = death()
    c.k(.14, "out", root=(1.3, -.2, -16), flare=(34, 40, 44, 44, 36, 26), cord=(30, 44), side=(.4, -6, 6))
    c.k(.62, "in", root=(-.9, -3.8, 20), spine=(4, 6, 8, 10), flare=(14, 20, 24, 26, 20, 14), cord=(-30, -44), side=(0, -10, 0),
        footL=(1.4, .5, 0), footR=(-1.4, .5, 0), crawl=10, petals=8)
    c.k(.82, "out", root=(-.8, -3.4, 17), flare=(22, 28, 34, 34, 28, 20))
    c.k(1.2, "in", root=(-.9, -3.75, 19), flare=(8, 10, 12, 12, 10, 8), crawl=0, petals=0, heart=-.3)
    c.k(1.6, root=(-.9, -3.8, 19.5), flare=(6, 8, 9, 9, 7, 6), curl=6)
    return c.mark("fall", .62)


def death_full():
    """The last thing it does is what it was made for: it goes down over the pod and shuts its ribs around it."""
    c = death("death_full", 4.6)
    c.k(.20, "out", root=(1.3, .1, -16), flare=(34, 40, 46, 46, 38, 28), cord=(30, 44), side=(.4, -6, 6), shake=1.2)
    c.k(.70, "inout", root=(.6, -.8, -4), spine=(0, 0, 0, 0), flare=(18, 24, 28, 28, 22, 16), shake=.5, side=(-.3, 4, -3))
    # the legs give one at a time
    c.k(1.05, "in", root=(-.2, -2.0, 6), side=(.7, 9, 0), footR=(-.7, .2, 0))
    c.k(1.25, "out", root=(-.2, -1.8, 5))
    c.k(1.70, "in", root=(-1.0, -3.0, 14), side=(0, -5, 0), footL=(.9, .2, 0), footR=(-.9, .2, 0), spine=(3, 4, 5, 6), shake=0)
    c.k(2.00, "inout", flare=(24, 30, 36, 36, 30, 22), curl=-10, petals=6)
    # and draws it in under itself
    c.k(2.00, "linear", fall=FALLEN)
    c.k(3.20, "inout", **LAST, petals=-6, heart=0, fall=(1, .2, -2.6, 8))
    c.k(3.55, "out", root=(-1.05, -1.9, 17), flare=(-3, -4, -5, -5, -4, -3), petals=6, heart=.15)
    c.k(3.90, "in", **LAST, petals=-14, heart=-.35)
    c.k(4.6, **LAST, petals=-14, heart=-.35)
    return c.mark("stroke1", 2.2).mark("stroke2", 2.9).mark("stroke3", 3.55).mark("fall", 1.70)


def sleep_fn(u):
    """Folded down on itself like a basket nobody has lifted for years, the ribs shut round the pod."""
    b = wave(u)
    return dict(root=(-.3, -2.3 + .1 * b, 9 + .6 * b), spine=(3, 4, 6, 7), flare=tuple(v + 2 * wave(u, 1, .05 * i) for i, v in enumerate((-6, -8, -10, -10, -9, -7))),
                curl=12, cord=(-3, -6), footL=(1.1, .4, 0), footR=(-1.1, .4, 0), petals=-9 + 2 * b, heart=-.15)


def wake():
    c = Clip("wake", 2.8, beat=1.2, breath=.4)
    s = sleep_fn(0)
    c.k(0, "linear", **s)
    # one finger first, then its neighbours
    c.k(.30, "out", flare=(-9, -12, -14, -14, -12, 18))
    c.k(.48, "in", flare=(-9, -12, -14, -14, -12, -8))
    c.k(.80, "out", flare=(-9, -12, -6, 20, 24, 10), heart=.25, petals=4)
    c.k(1.15, "inout", flare=(10, 18, 30, 26, 8, 0), curl=-4, root=(-.2, -2.2, 8))
    c.k(1.55, "inout", root=(0, -1.9, 10), spine=(2, 3, 4, 5), flare=(20, 26, 30, 30, 26, 18), curl=-8, cord=(-14, -20), footL=(1.1, .4, 0), footR=(-1.1, .4, 0))
    c.k(1.75, "out", footL=(.7, .2, 1.2))
    c.k(1.92, "in", footL=(0, 0, 0), side=(.5, 4, 0))
    c.k(2.10, "out", footR=(-.7, .2, 1.2), root=(.6, .3, -10), spine=(-3, -4, -5, -6), flare=(32, 38, 44, 44, 38, 28), curl=-13, cord=(12, 10), petals=18, heart=.4)
    c.k(2.26, "in", footR=(0, 0, 0))
    c.k(2.45, "strike", flare=(-9, -12, -14, -14, -12, -10), curl=10, root=(-.4, -.9, 9), spine=(2, 3, 4, 6), petals=-4, heart=0, cord=(-6, -6), side=(0, 0, 0))
    c.k(2.8, root=(0, -.25, 2), spine=(0, 0, 0, 0), flare=0, curl=0, cord=(0, 0), petals=0, footL=(0, 0, 0), footR=(0, 0, 0), side=(0, 0, 0))
    return c.mark("stroke1", .30).mark("stroke2", 1.15).mark("step1", 1.92).mark("step2", 2.26).mark("stroke3", 2.45)


def all_clips():
    out = [Clip("idle", 4.0, loop=True, beat=.75, fn=idle_fn),
           gait(3.6, .64, 1.5, -.35)(Clip("walk", 2.0, loop=True, beat=1.0)),
           gait(7.5, .54, 1.9, -.75, True)(Clip("run", 1.2, loop=True, beat=1.7)),
           turn(1), turn(-1), alert(), flinch(), stagger(), stab(), trap(), pendulum(), spill(), lines(), brood(),
           kneel(), rise(), Clip("pinned", 1.0, loop=True, beat=3.0, breath=0, fn=pinned_fn), cut(),
           Clip("phase2", 4.0, loop=True, beat=0, breath=0, drag=0, fn=phase2_fn), stab("attack_stab2", True), trap("attack_trap2", True),
           lines("attack_lines2", True), kneel("kneel2", True), rise("rise2", True), death_short(), death_full(),
           Clip("sleep", 5.0, loop=True, beat=.4, breath=0, fn=sleep_fn), wake()]
    for c in out:
        # the second phase: the pod is on the floor and stays where it lies, whatever the frame does
        if c.name in ("attack_stab2", "attack_trap2", "attack_lines2", "kneel2", "rise2"):
            c.k(0, "linear", fall=FALLEN)
            if c.name in ("kneel2", "rise2"):
                c.k(0, "linear", cord=(14, 24))
    return out


# ---------------------------------------------------------------- the rest of the work runs inside Blender

def inside(args):
    import bpy
    import numpy as np
    from mathutils import Matrix, Quaternion, Vector

    import red_cradle as B
    import skeleton as S
    sys.path.insert(0, os.path.join(HERE, "..", "combat"))
    import clip as C
    import rigmath as R

    bpy.ops.wm.open_mainfile(filepath=os.path.join(MODEL, KIND + ".blend"))
    with open(os.path.join(MODEL, KIND + ".rig.json")) as f:
        card = json.load(f)
    body = {p: bpy.context.scene.objects[p] for p in card["parts"]}
    # the card is not sorted, a parent has to be worked out before what hangs on it
    joints, placed = [], {"HumanoidRootPart"}
    while len(joints) < len(card["joints"]):
        for j in card["joints"]:
            if j["parent"] in placed and j["child"] not in placed:
                joints.append(j)
                placed.add(j["child"])
    pivot = {j["name"]: Vector(j["pivot"]) for j in joints}
    child = {j["name"]: j["child"] for j in joints}
    parent = {j["child"]: j["parent"] for j in joints}
    # enough of each mesh to know how low it comes
    ways = [Vector((sin(a) * cos(b), cos(a) * cos(b), sin(b))) for b in (-1.57, -1.0, -.5, 0, .5, 1.0, 1.57) for a in (i * pi / 8 for i in range(16))]
    pts = {}
    for p, o in body.items():
        co = np.array([v.co for v in o.data.vertices])
        keep = sorted({int(np.argmax(co @ np.array(w))) for w in ways})
        pts[p] = co[keep]

    def rot(axis, deg):
        return Matrix.Rotation(math.radians(deg), 4, Vector(axis))

    def about(p, m):
        return Matrix.Translation(p) @ m @ Matrix.Translation(-p)

    def moved(part, m):
        a = np.array(m)
        return pts[part] @ a[:3, :3].T + a[:3, 3]

    def low(part, m):
        return float(moved(part, m)[:, 2].min())

    def channels(clip):
        n = clip.length + 1
        ch = {name: [list(clip.value(name, f)) for f in range(n)] for name in DEFAULT}
        secs = clip.length / FPS
        # the breath and the heart, a whole number of each in a loop so it closes
        breaths = max(1, round(secs / 2.4)) / secs
        beats = (max(1, round(secs * clip.beat)) / secs) if clip.beat else 0
        for f in range(n):
            t = f / FPS
            edge = 1.0 if clip.loop else min(1.0, t / .2, (secs - t) / .2)
            for i in range(6):
                ch["flare"][f][i] += clip.breath * edge * 3.2 * sin(2 * pi * (t * breaths - .045 * i))
                sh = ch["shake"][f][0]
                ch["flare"][f][i] += sh * 1.7 * sin(2 * pi * (t * 11 + .27 * i))
            if beats:
                ph = (t * beats) % 1
                p = exp(-((ph - .12) / .06) ** 2) + .6 * exp(-((ph - .32) / .06) ** 2)
                ch["petals"][f][0] += 7 * p * edge
                ch["heart"][f][0] += .09 * p * edge
        return ch

    def frame_of(clip, ch, f, lag):
        v = {k: ch[k][f] for k in ch}
        back, up, lean = v["root"]
        sx, roll, yaw = v["side"]
        lc, ls = lag[f]
        shake = v["shake"][0]
        for drop in range(40):
            out, short = {}, 0.0
            r = about(pivot["Root"], rot((0, 0, 1), yaw) @ rot((0, 1, 0), roll) @ rot((1, 0, 0), lean))
            out["Spine1"] = Matrix.Translation((sx, back, up - drop * .08)) @ r
            twist = v["twist"][0]
            for n, a in zip(range(2, 6), v["spine"]):
                out[f"Spine{n}"] = out[f"Spine{n - 1}"] @ about(pivot[f"Spine{n}"], rot((0, 0, 1), twist) @ rot((1, 0, 0), a + .5 * shake * sin(f * 1.9 + n)))
            for side, s, key in (("Left", 1, "L"), ("Right", -1, "R")):
                m = lambda p: Vector((s * p.x, p.y, p.z))
                hip, knee, ankle = m(B.HIP), m(B.KNEE), m(B.ANKLE)
                start = out["Spine1"] @ hip
                want = ankle + Vector(v["foot" + key])
                a, b = (knee - hip).length, (ankle - knee).length
                way = want - start
                d = min(max(way.length, abs(a - b) + .05), a + b - .03)
                short = max(short, way.length - d)
                u = way.normalized()
                # the knee keeps pointing out and forward
                pole = Vector((s * 1.0, -.45, .35))
                bend = pole - u * pole.dot(u)
                k = (a * a + d * d - b * b) / (2 * a * d)
                mid = start + u * a * k + bend.normalized() * a * math.sqrt(max(0, 1 - k * k))
                end = start + u * d
                out[f"Leg{side}Upper"] = aim(hip, knee, start, mid, pole)
                out[f"Leg{side}Lower"] = aim(knee, ankle, mid, end, pole)
                out[f"Leg{side}Foot"] = Matrix.Translation(end) @ rot((1, 0, 0), v["toe" + key][0]) @ Matrix.Translation(-ankle)
            if short <= .02:
                break
        flare = v["flare"]
        curl = v["curl"][0]
        for i in range(6):
            for side, s in (("Left", 1), ("Right", -1)):
                rib = f"Rib{i + 1}{side}"
                # front and back ribs bend towards each other as they shut
                out[rib] = out[parent[rib]] @ about(pivot[rib], rot((0, 1, 0), -s * flare[i]) @ rot((1, 0, 0), curl * (i - 2.5) / 2.5))
        c1, c2 = v["cord"]
        hang = lean + sum(v["spine"][:3])
        swing = v["swing"][0] + ls
        out["Cord1"] = out["Spine4"] @ about(pivot["Cord1"], rot((1, 0, 0), c1 + lc - hang) @ rot((0, 1, 0), swing - roll))
        out["Cord2"] = out["Cord1"] @ about(pivot["Cord2"], rot((1, 0, 0), c2 + lc * .8) @ rot((0, 1, 0), swing * .7))
        sac = out["Cord2"] @ about(pivot["Sac"], rot((1, 0, 0), v["sac"][0] + lc * .5))
        w, fx, fy, tip = v["fall"]
        petals, crawl, heart = v["petals"][0], v["crawl"][0], v["heart"][0]

        def pod(sac):
            made = {"Sac": sac}
            for side, s in (("Left", 1), ("Right", -1)):
                p = pivot[f"Sac{side}"]
                away = Vector((p.x - B.SAC.x, p.y - B.SAC.y, 0)).normalized()
                made[f"Sac{side}"] = sac @ about(p, Matrix.Rotation(math.radians(petals), 4, Vector((0, 0, -1)).cross(away)))
                q = pivot[f"SacRoot{side}"]
                made[f"SacRoot{side}"] = sac @ about(q, rot((0, 1, 0), -s * crawl))
            made["Core"] = sac @ Matrix.Translation((0, 0, heart))
            return made
        if w > 0:
            there = Matrix.Translation((fx, fy, pivot["Sac"].z)) @ rot((1, 0, 0), tip) @ Matrix.Translation(-pivot["Sac"])
            lowest = min(low(p, m) for p, m in pod(there).items())
            there = Matrix.Translation((0, 0, -lowest + (.45 if clip.name == "phase2" else 0))) @ there
            w = min(w, 1)
            q = sac.to_quaternion().slerp(there.to_quaternion(), w)
            a, b = sac @ pivot["Sac"], there @ pivot["Sac"]
            sac = Matrix.Translation(a.lerp(b, w)) @ q.to_matrix().to_4x4() @ Matrix.Translation(-pivot["Sac"])
        out.update(pod(sac))
        return out, max(0.0, -min(low(p, out[p]) for p in pod(sac)))

    def aim(a0, a1, b0, b1, pole):
        """The turn and place that lays the bone a0-a1 on b0-b1 without rolling about it."""
        def base(x0, x1):
            y = (x1 - x0).normalized()
            z = (pole - y * pole.dot(y)).normalized()
            return Matrix((y.cross(z), y, z)).transposed().to_4x4()
        return Matrix.Translation(b0) @ base(b0, b1) @ base(a0, a1).inverted() @ Matrix.Translation(-a0)

    def lagged(clip, ch):
        """What hangs is late: the pod trails behind what the frame does."""
        n = len(ch["root"])
        if not clip.drag:
            return [(0.0, 0.0)] * n
        out = []
        for index, source, gain in ((0, [r[0] for r in ch["root"]], -5.0), (1, [s[0] for s in ch["side"]], -5.0)):
            at = (lambda i: i % (n - 1)) if clip.loop else (lambda i: min(max(i, 0), n - 1))
            goal = [max(-16, min(16, (source[at(f + 1)] - source[at(f - 1)]) * 30 * gain * clip.drag)) for f in range(n)]
            x, v, got = goal[0] if clip.loop else 0.0, 0.0, [0.0] * n
            w, damp, dt = 2 * pi * 1.15, .2, 1 / FPS
            for lap in range(4 if clip.loop else 1):
                for f in range(n - 1 if clip.loop else n):
                    v += (w * w * (goal[f] - x) - 2 * damp * w * v) * dt
                    x += v * dt
                    got[f] = x
            if clip.loop:
                got[-1] = got[0]
            else:
                # it has come to rest when the clip hands over
                got = [g * min(1.0, (n - 1 - f) / 18) for f, g in enumerate(got)]
            out.append(got)
        return list(zip(*out))

    def rear(clip, frames):
        """The rear roots drag: whatever the pelvis does their tips stay on the floor."""
        n = len(frames)
        for side in ("Left", "Right"):
            part, found, last = f"Root{side}", [], 0.0
            for f in frames:
                def gap(a):
                    return low(part, f["Spine1"] @ about(pivot[part], rot((1, 0, 0), a)))
                grid = [(a, gap(a)) for a in range(-84, 85, 6)]
                roots = [a0 + (a1 - a0) * g0 / (g0 - g1) for (a0, g0), (a1, g1) in zip(grid, grid[1:]) if (g0 < 0) != (g1 < 0)]
                last = min(roots, key=lambda a: abs(a - last)) if roots else min(grid, key=lambda g: abs(g[1]) + abs(g[0] - last) * .01)[0]
                found.append(last)
            at = (lambda i: i % (n - 1)) if clip.loop else (lambda i: min(max(i, 0), n - 1))
            soft = [sum(found[at(i + d)] for d in range(-2, 3)) / 5 for i in range(n)]
            for f, a in zip(frames, soft):
                f[part] = f["Spine1"] @ about(pivot[part], rot((1, 0, 0), a))

    def ground(clip, frames):
        """A rib that would go into the floor is held out by it."""
        n = len(frames)
        for i in range(1, 7):
            for side, s in (("Left", 1), ("Right", -1)):
                rib = f"Rib{i}{side}"

                def turned(f, a):
                    over = f[parent[rib]]
                    at = over @ pivot[rib]
                    return about(at, rot(over.to_3x3() @ Vector((0, 1, 0)), -s * a)) @ f[rib]
                need = []
                for f in frames:
                    best = (low(rib, f[rib]), 0)
                    a = 0
                    while best[0] < UNDER + .05 and a < 90:
                        a += 3
                        best = max(best, (low(rib, turned(f, a)), a))
                    need.append(best[1])
                if not any(need):
                    continue
                at = (lambda j: j % (n - 1)) if clip.loop else (lambda j: min(max(j, 0), n - 1))
                top = [max(need[at(j + d)] for d in range(-4, 5)) for j in range(n)]
                for j, f in enumerate(frames):
                    a = max(sum(top[at(j + d)] for d in range(-4, 5)) / 9, need[j])
                    if a > .2:
                        f[rib] = turned(f, a)

    def solve(clip):
        ch = channels(clip)
        lag = lagged(clip, ch)
        frames, need = [], []
        for f in range(clip.length + 1):
            out, under = frame_of(clip, ch, f, lag)
            frames.append(out)
            need.append(under)
        n = len(frames)
        if any(need):
            # the pod lies on the floor, not in it; neighbours lead up to the lift
            at = (lambda i: i % (n - 1)) if clip.loop else (lambda i: min(max(i, 0), n - 1))
            top = [max(need[at(i + d)] for d in range(-3, 4)) for i in range(n)]
            for i, fr in enumerate(frames):
                up = max(sum(top[at(i + d)] for d in range(-3, 4)) / 7, need[i])
                if up > .001:
                    for p in ("Sac", "SacLeft", "SacRight", "Core", "SacRootLeft", "SacRootRight"):
                        fr[p] = Matrix.Translation((0, 0, up)) @ fr[p]
        ground(clip, frames)
        rear(clip, frames)
        return frames, ch

    M = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))

    def turns(world):
        """Blender places of the parts -> joint turns in clip space."""
        out = {}
        for j in joints:
            name, p = j["name"], pivot[j["name"]]
            over = world.get(parent[child[name]], Matrix())
            t = Matrix.Translation(-p) @ over.inverted() @ world[child[name]] @ Matrix.Translation(p)
            t = M @ t @ M.inverted()
            q = t.to_quaternion()
            out[name] = ((q.x, q.y, q.z, q.w), tuple(t.translation))
        return out

    def mix(a, b, x):
        return R.add(R.mul(a, 1 - x), R.mul(b, x))

    def thin_places(places, within):
        return C._thin(places, mix, lambda a, b: R.size(R.sub(a, b)) / within, lambda a, b: False)

    def store(clip, frames):
        data = [turns(w) for w in frames]
        raw = {"length": round(clip.length / FPS, 4), "fps": FPS,
               "marks": {n: round(f / FPS, 4) if n != "stride" else f for n, f in clip.marks.items()}, "joints": {}, "at": {}}
        for j in joints:
            name = j["name"]
            quats = []
            for d in data:
                q = d[name][0]
                if quats and sum(i * k for i, k in zip(quats[-1], q)) < 0:
                    q = tuple(-c for c in q)
                quats.append(q)
            room = 0.12 if "Leg" in name else 0.6 if name.startswith("Sac") or name == "Core" else 0.35
            keep = set(C._thin(quats, R.slerp, R.quat_angle, lambda a, b: R.quat_angle(a, b) > C.WIDEST, [room] * len(quats)))
            places = [d[name][1] for d in data]
            moves = name != "Root" and max(R.size(p) for p in places) > .02
            if moves:
                keep |= set(thin_places(places, .02))
            keep = sorted(keep)
            if len(keep) == 1 and R.quat_angle(quats[0], (0, 0, 0, 1)) < 0.1 and not moves:
                continue
            raw["joints"][name] = [v for i in keep for v in [i] + [round(c * C.QUAT) for c in quats[i]]]
            if moves:
                raw["at"][name] = [v for i in keep for v in [i] + [round(c * C.STUDS) for c in places[i]]]
        places = [d["Root"][1] for d in data]
        raw["root"] = [v for i in thin_places(places, .012) for v in [i] + [round(c * C.STUDS) for c in places[i]]]
        return raw

    def replay(raw, f):
        """What the game draws at a frame, back as Blender places of the parts."""
        def line(flat):
            a, b, x = C._flat(flat, 4, f)
            return Vector([(p + (q - p) * x) / 1000 for p, q in zip(flat[a + 1:a + 4], flat[b + 1:b + 4])])
        out = {}
        for j in joints:
            name, p = j["name"], pivot[j["name"]]
            over = out.get(parent[child[name]], Matrix())
            flat = raw["joints"].get(name)
            t = Matrix()
            if flat:
                a, b, x = C._flat(flat, 5, f)
                q = R.slerp(flat[a + 1:a + 5], flat[b + 1:b + 5], x) if x else flat[a + 1:a + 5]
                t = Quaternion((q[3], q[0], q[1], q[2])).normalized().to_matrix().to_4x4()
            move = raw["root"] if name == "Root" else raw["at"].get(name)
            if move:
                t = Matrix.Translation(line(move)) @ t
            out[child[name]] = over @ Matrix.Translation(p) @ (M.inverted() @ t @ M) @ Matrix.Translation(-p)
        return out

    def ball(world, side, s):
        ankle = Vector((s * B.ANKLE.x, B.ANKLE.y, B.ANKLE.z))
        return world[f"Leg{side}Foot"] @ ankle

    def measure(clip, raw, ch):
        frames = [replay(raw, f) for f in range(clip.length + 1)]
        lows = {p: min((low(p, fr[p]), f) for f, fr in enumerate(frames)) for p in body}
        under = [f"{p} {v:.2f} at {f / FPS:.2f}" for p, (v, f) in lows.items() if v < UNDER]
        slide, speed = 0.0, getattr(clip, "speed", 0)
        for side, s, key in (("Left", 1, "L"), ("Right", -1, "R")):
            start = None
            for f, fr in enumerate(frames):
                at = ball(fr, side, s)
                if speed:
                    # on the floor the body goes on at its speed
                    at = at + Vector((0, -speed * f / FPS, 0))
                    planted = ((f / clip.length + (0 if key == "L" else .5)) % 1) < clip.duty - .01
                else:
                    planted = abs(ch["foot" + key][f][2]) < .001 and (f == 0 or max(abs(a - b) for a, b in zip(ch["foot" + key][f], ch["foot" + key][f - 1])) < .001)
                if not planted:
                    start = None
                elif start is None:
                    start = at
                else:
                    slide = max(slide, math.hypot(at.x - start.x, at.y - start.y))
        keys = sum(len(j) // 5 for j in raw["joints"].values())
        print(f"mob {clip.name:16s} {raw['length']:.2f} s {keys:4d} keys slide {slide:.2f}  " + " ".join(f"{n}={v}" for n, v in raw["marks"].items() if n != "own"))
        if under:
            print("!! under the floor: " + ", ".join(under))
        at = clip.marks.get("hit1")
        if at and clip.name.startswith("attack"):
            fr = frames[at]
            if "stab" in clip.name:
                p = moved("LegLeftFoot", fr["LegLeftFoot"])
                tip = p[p[:, 2].argmin()]
                print(f"mob   stab tip forward {-tip[1]:.1f} to its left {tip[0]:.1f}")
            elif "trap" in clip.name:
                wide = [np.concatenate([moved(f"Rib{i}{s}", x[f"Rib{i}{s}"]) for i in range(1, 7) for s in ("Left", "Right")]) for x in (frames[clip.marks["release"]], fr)]
                now = np.concatenate([moved(p, frames[clip.marks["recover"]][p]) for p in body if p.startswith("Rib")])
                print(f"mob   trap: ribs {wide[0][:, 0].max() - wide[0][:, 0].min():.1f} wide before, {wide[1][:, 0].max() - wide[1][:, 0].min():.1f} at the blow; shut over forward "
                      f"{-now[:, 1].max():.1f} to {-now[:, 1].min():.1f}, half width {now[:, 0].max():.1f}")
            elif "pendulum" in clip.name:
                for f in (clip.marks["release"], at, round(at + .14 * FPS)):
                    p = np.concatenate([moved(n, frames[f][n]) for n in ("Sac", "SacLeft", "SacRight")])
                    print(f"mob   pod at {f / FPS:.2f}: lowest {p[:, 2].min():.1f} forward {-p[:, 1].mean():.1f}")
        if clip.loop:
            a, b = turns(frames[0]), turns(frames[-1])
            seam = max(R.quat_angle(a[n][0], b[n][0]) for n in a)
            jump = max(R.size(R.sub(a[n][1], b[n][1])) for n in a)
            if seam > 1.0 or jump > .05:
                print(f"!! the loop jumps by {seam:.1f} degrees, {jump:.2f} studs")

    def files(raws):
        S.WHOLE = 150000
        bare = {k: {x: y for x, y in v.items() if x != "at"} for k, v in raws.items()}
        texts = S.files(KIND, bare)
        for name, text in texts.items():
            text = text.replace("generated by art/mobs/animate.py from", "generated by")
            for clip, raw in raws.items():
                head = f"\t{clip} = {{\n"
                if raw["at"] and head in text:
                    line = "\t\tat = {\n" + "".join(f'\t\t\t{j} = "{C.text(v, 3)}",\n' for j, v in raw["at"].items()) + "\t\t},\n"
                    text = text.replace(head, head + line, 1)
            texts[name] = text
        return texts

    made = {c.name: c for c in all_clips()}
    film = args[args.index("--film") + 1] if "--film" in args else None
    named = [a for a in args if a in made]
    raws = {}
    for name in named or made:
        clip = made[name]
        frames, ch = solve(clip)
        raws[name] = store(clip, frames)
        measure(clip, raws[name], ch)

    if film:
        import look
        import stage
        look.stage(back=(.50, .56, .62))
        s = bpy.context.scene
        s.eevee.taa_render_samples = 4
        for o in list(s.collection.objects):
            if o.type == "MESH" and o.name not in body and not o.name.startswith("ground"):
                o.hide_render = True
        man = stage.block_player()
        cam = look.camera((0, 0, 6), 0, 0, 90, ortho=24)
        cu = bpy.data.curves.new("label", "FONT")
        label = bpy.data.objects.new("label", cu)
        label.parent = cam
        s.collection.objects.link(label)
        cu.materials.append(look.plain("ink", (0.02, 0.02, 0.02)))
        cu.materials.append(look.plain("hot", (0.9, 0.12, 0.0), True))
        label.visible_shadow = False
        size = 300
        strips = os.path.join(MODEL, "strips", f"round{film}")
        os.makedirs(strips, exist_ok=True)
        look.SHOTS = strips
        attacks, others = [], []
        for name, raw in raws.items():
            clip = made[name]
            picks = [round(i * clip.length / 11) for i in range(12)]
            must = [clip.marks[k] for k in ("release", "hit1") if k in clip.marks]
            for h in must:
                if h not in picks:
                    i = min(range(1, 11), key=lambda i: abs(picks[i] - h) + (999 if picks[i] in must else 0))
                    picks[i] = h
            picks.sort()
            rows = {"side": [], "front": []}
            for f in picks:
                world = replay(raw, f)
                for part, o in body.items():
                    o.matrix_world = world[part]
                for view, yaw, down, stand in (("side", 90, 6, (5, -11, 0)), ("front", 0, 9, (-10, -3, 0))):
                    reach = 26.0
                    stage.stand(man, stand, 0)
                    look.camera((0, -1.0 if view == "side" else 0, 7.0), yaw, down, 90, ortho=reach)
                    cu.body = f"{name if f == picks[0] else ''} {f / FPS:.2f} " + " ".join(k for k, v in clip.marks.items() if v == f and k not in ("own", "stride"))
                    cu.size = reach * 0.06
                    label.location = (-reach * 0.48, reach * 0.43, -5)
                    label.matrix_parent_inverse = Matrix()
                    for sp in cu.body_format:
                        sp.material_index = 1 if f == clip.marks.get("hit1") else 0
                    rows[view].append(look.shoot(size, size))
            look.sheet([rows["side"][:6], rows["side"][6:], rows["front"][:6], rows["front"][6:]], f"{KIND}_{name}.jpg")
            (attacks if name.startswith("attack") else others).append([p[::2, ::2] for p in rows["side"]])
            (attacks if name.startswith("attack") else others).append([p[::2, ::2] for p in rows["front"]])
        look.SHOTS = os.path.join(HERE, "..", "out", "review", "creatures")
        for label_, rows in (("attacks", attacks), ("other", others)):
            if rows and not named:
                look.sheet(rows, f"{KIND}_clips_{label_}_round{film}.jpg")
        return
    if "--check" in args or named:
        return
    texts = files(raws)
    for name, text in texts.items():
        with open(os.path.join(CLIPS, name + ".luau"), "w", newline="\n") as f:
            f.write(text)
    old = len(texts) + 1
    while os.path.exists(os.path.join(CLIPS, f"{KIND}_{old}.luau")):
        os.remove(os.path.join(CLIPS, f"{KIND}_{old}.luau"))
        old += 1
    print(f"mob {KIND}: {len(raws)} clips, " + ", ".join(f"{n} {len(t)}" for n, t in texts.items()) + " characters")


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    else:
        build.blender(os.path.abspath(__file__), sys.argv[1:], keep=("mob ", "!!", "sheet ", "look "))
