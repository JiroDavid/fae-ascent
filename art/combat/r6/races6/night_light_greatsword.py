"""Cindren's light greatsword, one hand, the left arm free: idle, walk, the five hit combo and the two air blows.

    cd art/combat/r6
    /mnt/e/tools/fae-py/bin/python3 -B flow_gate.py check --module races6/night_light_greatsword.py
    /mnt/e/tools/fae-py/bin/python3 -B races6/night_light_greatsword_export.py

One idea a hit: a falling diagonal, a rising backhand, a one armed thrust, a chop that bounces straight back up, a whole
turn with the blade level. In the air a flat spin, then a cartwheel into a stab.
Measured on the one handed sections of docs/combat/motion/greatsword.md. The blade is drawn as long as the mesh.
"""
import os
import sys
from math import sin, tau, radians, degrees, tan, sqrt, pi, cos

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import moves6 as M
import draw6 as D
import body6 as B
import rigmath as R
from clip6 import Six, fist
from flow6 import Flow
from heavy6 import smooth, way, least_roll
from rigmath import add, sub, mul, unit, clamp

W = "light_greatsword"
TIP = 6.1
FLOOR_TIP = -2.84
M.TIPS[W] = TIP
D.WEAPONS[W] = [((.34, 1.25, 5.2), (0, 0, -3.5), D.STEEL), ((.42, 1.8, .34), (0, 0, -.75), D.GOLD),
                ((.28, .28, 1.4), (0, 0, .15), D.DARK), ((.42, .42, .34), (0, 0, .98), D.GOLD)]

# ready: the point trails low, out to the right and ahead, the free hand a little out, left foot forward
STANCE = {
    "hips": (0.05, -0.4, 0.05, -6, -22, 0), "head": (0, 0, 0),
    "right": fist("right", (0.35, -0.85, -0.35), way(-52, -15), (0, -1, 0), 0.2),
    "left": fist("left", (-0.55, -0.8, -0.2), way(0, -80)),
    "right_foot": (0.9, 0.55, 0, -28), "left_foot": (-0.75, -0.8, 0, 6),
    "grip": 0, "grip_at": 0.65}


class One(Flow):
    """A Flow whose point rests on the floor instead of going into it and whose body breathes in the holds."""

    def __init__(self, name, length):
        super().__init__(name, W, length, STANCE, feel="medium")
        self.heaves, self.lead, self.creep = [], (4, 2), 0.2

    def heave(self, start, end, sink=0.17, turn=6.0):
        self.heaves.append((start, end, sink, turn))
        self.made = None
        return self

    def sample(self, frame, resolved=True):
        pose = super().sample(frame, resolved)
        if not resolved:
            return pose
        torso = R.motion(pose["hips"])
        for a, b, sink, turn in self.heaves:
            if a < frame < b:
                w = smooth([(a, 0), (a + 6, 1), (b - 6, 1), (b, 0)], frame)
                t = tau * (frame - a) / 22
                h = pose["hips"]
                pose["hips"] = (h[0], h[1] - w * (sink * 0.5 + sink * sin(t)), h[2], h[3] - w * 1.4 * turn * sin(t - 0.8),
                                h[4] + w * turn * sin(t * 0.8), h[5])
                new = R.motion(pose["hips"])
                for name in ("right", "left"):
                    pose[name] = new * (torso.inv() * pose[name])
                torso = new
        r = pose["right"]
        if r.point((0, 0, -TIP))[1] < FLOOR_TIP:
            d = mul(r.z, -1)
            y = clamp((FLOOR_TIP - r.p[1]) / TIP, -0.99, 0.99)
            flat = unit((d[0], 0, d[2]))
            k = sqrt(1 - y * y)
            pose["right"] = (B.carried(d, (flat[0] * k, y, flat[2] * k)) * r.rot()).at(r.p)
        return pose


def K(yaw, lean, y, arm, lift, blade, tilt, slide=0.35, larm=70, llift=-45, side=0, x=0.0, z=0.0, lslide=0.15):
    """One row. yaw, lean: the chest. arm, lift: the sword arm, seen by the chest (-90 his right). blade, tilt: where the
    point goes in the world (0 ahead, +90 left, tilt over 90 is back over the head). larm, llift: the free arm."""
    return dict(yaw=yaw, lean=lean, side=side, x=x, y=y, z=z, arm=arm, lift=lift, slide=slide, inn=0, blade=blade,
                tilt=tilt, larm=larm, llift=llift, lslide=lslide)


def heads(c, *rows):
    for f, pitch in rows:
        c.key(f, head=(pitch, 0, 0))


def finish(c, windup, trail_on, trail_off, recover, cancel, ease="inout"):
    c.mark("windup", windup)
    c.marks["trail_on"] = trail_on
    c.marks["trail_off"] = trail_off
    c.mark("recover", recover)
    c.mark("cancel", cancel)
    c.guard(c.length, ease)


def m1_1():
    """Flick Cleave: thrown up over the right shoulder and brought down across him to low left."""
    c = One("m1_1", 56)
    c.guard(0)
    c.sweep({
        0: {},
        5: K(-48, -2, -0.6, -68, 16, -118, 30, 0.2, 35, -25, z=0.2),
        10: K(-76, -10, -0.42, -62, 58, -152, 58, 0.25, 20, -5, -6, z=0.35, lslide=0.4),
        12: K(-46, 0, -0.6, -55, 52, -98, 52, 0.4, 45, -15, z=0.05),
        15: K(-8, 20, -0.95, -54, -6, -32, -7, 0.65, 108, -30, 4, z=-0.55),
        19: K(40, 28, -1.2, -66, -30, 84, -17, 0.55, 128, -18, 7, z=-0.7),
        24: K(72, 18, -0.85, 10, -16, 112, -8, 0.45, 122, -30, 5, z=-0.65),
        31: K(56, 25, -1.05, 4, -22, 106, -12, 0.45, 112, -40, 6, z=-0.65),
        38: K(70, 14, -0.75, 18, -14, 132, -6, 0.4, 100, -46, 4, z=-0.6)}, blows=(15,))
    heads(c, (10, -8), (16, 10), (24, -4), (38, 4))
    finish(c, 10, 12, 20, 40, 25)
    c.step("right_foot", 6, 14, (0.95, -1.75, 0, -4), 0.55)
    c.step("left_foot", 17, 25, (-1.0, 0.35, 0, 34), 0.2)
    c.travel(7, 17, 1.9)
    c.heave(27, 46)
    return c


def m1_2():
    """Turnabout: a backhand dragged up from low left to high right, the body opening after it."""
    c = One("m1_2", 60)
    c.start_from(m1_1(), 25)
    c.sweep({
        0: {},
        5: K(92, 24, -1.3, 24, -34, 136, -15, 0.3, 140, -20, 4, z=-0.6),
        9: K(98, 20, -1.3, 18, -30, 154, -13, 0.25, 150, -15, 3, z=-0.55),
        12: K(56, 16, -1.05, 6, -14, 74, -2, 0.55, 122, -25, z=-0.8),
        15: K(4, 6, -0.75, -2, 10, -34, 12, 0.7, 92, -30, -5, z=-0.95),
        19: K(-42, -6, -0.45, 0, 32, -118, 36, 0.6, 54, -22, -8, z=-0.9),
        25: K(-84, -12, -0.3, -62, 50, -142, 58, 0.45, 40, -30, -9, z=-0.8),
        32: K(-72, -4, -0.65, -58, 44, -128, 48, 0.4, 48, -42, -5, z=-0.8),
        42: K(-76, -9, -0.45, -60, 48, -134, 54, 0.4, 44, -40, -7, z=-0.8)}, blows=(15,))
    heads(c, (6, 10), (17, -8), (32, 4))
    finish(c, 9, 12, 20, 42, 27)
    c.mark("carried", 0)
    c.step("left_foot", 6, 14, (-0.95, -2.0, 0, -16), 0.5)
    c.step("right_foot", 17, 27, (1.05, 0.35, 0, -58), 0.2)
    c.travel(7, 17, 2.4)
    c.heave(29, 50)
    return c


def m1_3():
    """Ember Point: the grip drawn back to his hip while the free hand sights, then one straight line from hand to point."""
    c = One("m1_3", 62)
    c.start_from(m1_2(), 27)
    c.sweep({
        0: {},
        6: K(-70, 2, -0.85, -105, -20, -72, 22, 0.0, 30, -5, z=0.15, lslide=0.35),
        11: K(-86, 4, -1.15, -116, -30, -92, 3, -0.35, 72, 2, z=0.55, lslide=0.6),
        13: K(-40, 12, -1.2, -100, -20, -70, 1, 0.1, 82, -2, z=0.0, lslide=0.55),
        16: K(46, 22, -1.35, -88, -1, -40, -1, 0.75, 128, -8, -4, x=-0.15, z=-0.95, lslide=0.6),
        20: K(68, 27, -1.45, -108, 0, -40, -2, 0.75, 140, 2, -5, x=-0.2, z=-1.15, lslide=0.6),
        27: K(56, 21, -1.25, -96, -4, -39, -3, 0.65, 126, -14, -3, x=-0.15, z=-1.0, lslide=0.5),
        34: K(64, 25, -1.4, -104, -3, -40, -3, 0.65, 134, -8, -4, x=-0.15, z=-1.05, lslide=0.5),
        44: K(46, 18, -1.15, -76, -12, -30, -7, 0.5, 112, -30, -2, z=-0.9)}, blows=(16,))
    heads(c, (11, -4), (17, -6), (30, 3))
    finish(c, 11, 13, 20, 44, 29)
    c.mark("carried", 0)
    c.step("right_foot", 7, 15, (0.55, -2.7, 0, 6), 0.4)
    c.step("left_foot", 18, 28, (-0.8, 0.75, 0, 70), 0.1)
    c.travel(9, 18, 2.6)
    c.heave(31, 52, 0.2, 7)
    return c


def m1_4():
    """Double Stoke: a hop, the blade falls from behind his head, strikes the ground and goes straight back up."""
    c = One("m1_4", 74)
    c.start_from(m1_3(), 29)
    c.sweep({
        0: {},
        5: K(20, -2, -0.7, -48, 30, -34, 46, 0.3, 70, -20, z=-0.3),
        10: K(-30, -18, -0.1, -18, 76, -34, 142, 0.35, 40, -5, z=-0.2, lslide=0.4),
        12: K(-20, -6, -0.2, -20, 68, -34, 100, 0.55, 60, -10, z=-0.45),
        15: K(2, 27, -1.3, -36, -18, -34, -15, 0.65, 122, -12, z=-0.8),
        18: K(8, 36, -1.55, -42, -30, -34, -20, 0.55, 132, -4, z=-0.85),
        22: K(14, 34, -1.6, -48, -34, -34, -21, 0.45, 112, -30, z=-0.8),
        25: K(8, 24, -1.35, -44, -22, -34, -14, 0.55, 100, -40, z=-0.85),
        29: K(0, -2, -0.65, -26, 34, -34, 46, 0.7, 86, -50, z=-0.95),
        33: K(-6, -18, -0.2, -20, 70, -34, 70, 0.6, 62, -42, z=-0.9),
        39: K(-14, -14, -0.25, -30, 72, -44, 88, 0.45, 44, -30, z=-0.85),
        46: K(-30, 4, -0.8, -46, 40, -90, 76, 0.3, 50, -40, z=-0.85),
        56: K(-40, -2, -0.6, -52, 34, -114, 58, 0.3, 52, -48, z=-0.8)}, blows=(15, 29))
    heads(c, (9, -12), (17, 14), (24, 6), (33, -14), (48, 4))
    finish(c, 10, 11, 35, 56, 42)
    c.mark("carried", 0)
    c.step("left_foot", 4, 13, (-0.95, -1.3, 0, -4), 1.0)
    c.step("right_foot", 6, 15, (1.05, 0.45, 0, -40), 0.8)
    c.step("right_foot", 21, 29, (0.85, -1.8, 0, -6), 0.45)
    c.step("left_foot", 33, 41, (-1.0, 0.55, 0, 30), 0.2)
    c.travel(6, 16, 1.9)
    c.travel(21, 31, 1.7)
    c.heave(44, 68)
    return c


def m1_5():
    """Flare Wheel: coiled with the blade level behind his hip, then a whole turn and a half and a skid to a stop."""
    c = One("m1_5", 90)
    c.lead = (2, 1)
    c.start_from(m1_4(), 42)
    c.sweep({
        0: {},
        8: K(-70, 12, -1.15, -52, -26, -138, -6, 0.3, 10, -12, z=0.0, lslide=0.4),
        14: K(-96, 18, -1.45, -66, -24, -172, -8, 0.25, -5, -6, -6, z=0.3, lslide=0.5),
        18: K(-55, 20, -1.4, -88, -10, -176, -5, 0.45, 20, -10, -4, z=0.0, lslide=0.5),
        22: K(120, 14, -0.8, -92, -4, -4, -1, 0.65, 100, -5, 6, z=-0.5),
        25: K(280, 12, -0.4, -86, -5, 180, -3, 0.65, 100, -5, 8, z=-0.7),
        28: K(378, 16, -0.55, -86, -8, 330, -8, 0.7, 108, -10, 6, z=-0.85),
        32: K(440, 24, -1.2, -102, -18, 424, -13, 0.65, 122, -12, 4, z=-0.9),
        38: K(472, 20, -1.3, -30, -12, 488, -6, 0.55, 132, -8, 3, z=-0.9),
        46: K(470, 16, -1.1, -30, -14, 476, -2, 0.5, 118, -24, 2, z=-0.85),
        54: K(408, 6, -0.85, -50, -8, 330, 34, 0.2, 80, -44, z=-0.7),
        66: K(336, -4, -0.45, -44, -20, 220, 40, 0.0, 66, -56, z=-0.5),
        74: K(340, 2, -0.6, -44, -24, 222, 36, 0.0, 60, -60, z=-0.4)}, blows=(28,))
    heads(c, (14, 8), (30, -6), (40, 8), (66, -6))
    c.mark("windup", 14)
    c.marks["trail_on"], c.marks["trail_off"] = 19, 34
    c.mark("recover", 66)
    c.mark("cancel", 50)
    c.mark("carried", 0)
    c.guard(90, "inout", turns=1)
    c.step("left_foot", 5, 13, (-0.8, -0.95, 0, 0), 0.35)
    c.key(17, ride=0, gaze=1)
    c.key(21, "inout", ride=1, gaze=0, right_foot=(0.85, -0.2, 0.8, 0), left_foot=(-0.85, 0.35, 0.55, 0))
    c.key(29, ride=1, gaze=0, right_foot=(0.95, -0.35, 0.65, 0), left_foot=(-0.95, 0.45, 0.8, 0))
    c.key(34, "out", ride=0, gaze=1, right_foot=(1.15, -0.95, 0, -20), left_foot=(-1.05, 1.0, 0, 46))
    c.key(58, ride=0, gaze=1, right_foot=(1.15, -0.95, 0, -20), left_foot=(-1.05, 1.0, 0, 46))
    c.travel(17, 36, 3.0)
    c.heave(52, 58, 0.05, 2)
    c.heave(56, 82, 0.1, 3)
    return c


def idle():
    """He waits with the point just off the floor; the weight turns him a little with every breath."""
    n = 192
    c = Six("idle", W, n, STANCE, loop=True)
    for f in range(0, n + 1, 3):
        a = tau * f / n
        breath, late, shift = sin(2 * a), sin(2 * a - 0.9), sin(a)
        c.key(f, "linear", grip=0, hips=(0.05 + 0.09 * shift, -0.4 + 0.07 * breath, 0.05, -6 + 2.2 * breath,
                                         -22 + 4 * sin(a - 0.5), 1.5 * shift),
              head=(2 - 2.5 * breath, 8 * sin(a + 0.6), 0),
              right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"],
              right=fist("right", (0.35 + 0.03 * shift, -0.85, -0.35 - 0.06 * late), way(-52 + 5 * shift, -11 + 2 * late),
                         (0, -1, 0), 0.2),
              left=fist("left", (-0.55 - 0.08 * breath, -0.8, -0.2 + 0.06 * late), way(0, -80)))
    return c


def walk():
    """The blade rides on his right shoulder and drops into it after every step, the free arm swings."""
    n = 36
    c = M.stride("walk", n, dict(
        weapon=W, home=STANCE, duty=0.42, front=-1.35, back=1.45, heel=0.75, lift=0.65, wide=0.5, high=-0.28, bounce=0.14,
        sway=0.1, lean=9, nod=2.5, twist=11, turn=-8, roll=3.5, look=4, free=0.5))
    for f in range(n + 1):
        a = tau * f / n
        sink = cos(2 * (a - pi * 0.42) - 1.3)
        roll = sin(a - 0.5)
        c.key(f, "linear", grip=0,
              right=fist("right", (0.25, -0.62 - 0.05 * sink, -0.75), way(-138 + 6 * roll, 36 - 7 * sink), (0, -1, 0), 0.05))
    return c


# ---------------------------------------------------------------- the air, drawn frame by frame round the middle of him
AIR = ("pitch", "yaw", "roll", "cx", "cy", "cz", "arm", "lift", "slide", "baz", "bel", "larm", "llift")


def A(**kw):
    return kw


def whirl(c, rows, first, last):
    """The middle of the torso is placed (cx, cy, cz); arms and blade are as the torso sees them and go round with it."""
    tracks = {n: [(f, r[n]) for f, r in sorted(rows.items()) if n in r] or [(first, 0)] for n in AIR}
    path = []
    for f in range(first, last + 1):
        v = {n: smooth(tracks[n], f) for n in AIR}
        turn = R.ry(radians(v["yaw"])) * R.rx(-radians(v["pitch"])) * R.rz(radians(v["roll"]))
        ang = tuple(degrees(a) for a in R.to_euler(turn))
        off = R.motion((0, 0, 0, *ang)).p
        hips = (v["cx"] - off[0], v["cy"] - off[1], v["cz"] - off[2], *ang)
        torso = R.motion(hips)
        aim = torso.turn(way(v["baz"], v["bel"]))
        joint = torso.point((1.5, B.SHOULDER, 0))
        hand = add(joint, mul(torso.turn(way(v["arm"], v["lift"])), B.REACH + v["slide"]))
        path.append((f, hips, torso, hand, aim, way(v["larm"], v["llift"])))
    go = []
    for i, p in enumerate(path):
        a, b = path[max(0, i - 1)][4], path[min(len(path) - 1, i + 1)][4]
        go.append((p[0], p[4], tuple((y - x) / 2 for x, y in zip(a, b))))
    edges = least_roll(go, None, getattr(c, "edge", None))
    for (f, hips, torso, hand, aim, other), e in zip(path, edges):
        c.key(f, "linear", hips=hips, right=torso.inv() * R.grasp(hand, aim, e),
              left=fist("left", other, other, None, 0.15, space="chest"))
    c.edge = edges[-1]


def air1():
    """Sparkfall: wound up, then round twice with the blade flat at arm's length, and out of it low."""
    c = One("air1", 46)
    c.guard(0)
    c.key(0, grip=0)
    whirl(c, {
        2: A(pitch=6, yaw=-40, roll=2, cx=0, cy=-0.45, cz=0, arm=-80, lift=-20, slide=0.3, baz=-100, bel=-4, larm=40, llift=-40),
        6: A(pitch=16, yaw=-86, roll=10, cy=-0.55, arm=-112, lift=-6, baz=-146, bel=6, larm=-10, llift=-10, slide=0.45),
        11: A(pitch=8, yaw=90, roll=-6, cy=0.35, arm=-94, lift=2, slide=0.65, baz=-112, bel=0, larm=60, llift=-55),
        15: A(pitch=12, yaw=262, roll=-12, cy=0.6, arm=-88, lift=4, baz=-94, larm=85, llift=-30),
        18: A(pitch=16, yaw=418, roll=-12, cy=0.55, arm=-86, lift=0, slide=0.7, baz=-88, bel=-14, larm=95, llift=-20),
        23: A(pitch=12, yaw=566, roll=-6, cy=0.35, arm=-90, lift=2, baz=-92, bel=0, larm=92, llift=-25),
        29: A(pitch=10, yaw=655, roll=0, cy=-0.15, arm=-82, lift=-10, slide=0.5, baz=-86, bel=-10, larm=100, llift=-30),
        34: A(pitch=20, yaw=692, cy=-0.7, arm=-60, lift=-28, slide=0.3, baz=-66, bel=-6, larm=80, llift=-45),
        38: A(pitch=6, yaw=698, cy=-0.45, arm=-30, lift=-50, slide=0.2, baz=-40, bel=-12, larm=20, llift=-70),
    }, 2, 38)
    c.key(2, ride=0, gaze=1, right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"])
    c.key(9, "out", ride=1, gaze=0, right_foot=(0.75, -0.25, 0.9, 0), left_foot=(-0.7, 0.55, 0.5, 0))
    c.key(26, ride=1, gaze=0, right_foot=(0.8, -0.1, 1.1, 0), left_foot=(-0.75, 0.6, 0.7, 0))
    c.key(34, "out", ride=0, gaze=1, right_foot=(1.0, 0.7, 0.1, -28), left_foot=(-0.9, -0.95, 0.1, 6))
    heads(c, (6, -6), (18, 8), (30, 0))
    c.mark("spin", 8)
    c.mark("trail_on", 9)
    c.mark("hit1", 18)
    c.mark("trail_off", 26)
    c.mark("recover", 34)
    c.mark("cancel", 24)
    c.guard(46, "inout")
    return c


def air2():
    """Comet Drop: a cartwheel with the blade out, he hangs arched over it, and stabs down across onto one knee."""
    c = One("air2", 75)
    c.guard(0)
    c.key(0, grip=0)
    whirl(c, {
        2: A(pitch=4, yaw=-24, roll=2, cx=0, cy=-0.45, cz=0, arm=-60, lift=-35, slide=0.3, baz=-80, bel=-18, larm=50, llift=-45),
        6: A(pitch=2, yaw=-10, roll=30, cy=-0.3, arm=-96, lift=-30, slide=0.55, baz=-96, bel=-30, larm=100, llift=20),
        10: A(pitch=0, yaw=0, roll=-50, cy=0.45, arm=-90, lift=25, slide=0.65, baz=-90, bel=25, larm=90, llift=15),
        14: A(roll=-170, cy=0.95, lift=48, bel=48, llift=40),
        18: A(roll=-285, cy=1.05, lift=45, bel=50, llift=25),
        22: A(pitch=-22, roll=-360, cy=1.2, arm=-40, lift=78, slide=0.6, baz=-30, bel=118, larm=55, llift=10),
        25: A(pitch=-4, yaw=8, cy=0.75, cz=-0.3, arm=-35, lift=70, baz=-28, bel=88, larm=75, llift=-5),
        30: A(pitch=42, yaw=16, cy=-1.0, cz=-0.9, arm=-42, lift=14, slide=0.7, baz=-46, bel=20, larm=120, llift=-5),
        35: A(pitch=52, yaw=20, cy=-1.15, cz=-0.95, lift=18, bel=30, larm=132, llift=8),
        43: A(pitch=38, yaw=14, cy=-0.95, lift=4, bel=14, larm=112, llift=-20),
        52: A(pitch=47, yaw=17, cy=-1.1, lift=12, bel=24, larm=122, llift=-15),
        62: A(pitch=18, yaw=-2, cy=-0.8, cz=-0.4, arm=-40, lift=-20, slide=0.4, baz=-46, bel=4, larm=80, llift=-45),
    }, 2, 62)
    c.key(2, ride=0, gaze=1, right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"])
    c.key(9, "out", ride=1, gaze=0, right_foot=(1.0, 0.0, 0.3, 0), left_foot=(-1.0, 0.0, 0.3, 0))
    c.key(21, ride=1, gaze=0, right_foot=(0.95, 0.5, 0.6, 0), left_foot=(-0.9, 0.2, 0.9, 0))
    c.key(26, ride=1, right_foot=(1.0, -0.6, 0.5, 0), left_foot=(-0.95, 0.9, 0.7, 20))
    c.key(30, "in", ride=0, gaze=1, right_foot=(0.95, -1.5, 0, -6), left_foot=(-1.0, 1.45, 0, 42))
    c.key(54, right_foot=(0.95, -1.5, 0, -6), left_foot=(-1.0, 1.45, 0, 42))
    heads(c, (22, -12), (31, 12), (44, -6), (52, 6))
    c.mark("spin", 8)
    c.mark("trail_on", 8)
    c.mark("hit1", 30)
    c.mark("trail_off", 33)
    c.mark("recover", 55)
    c.mark("cancel", 38)
    c.heave(34, 58, 0.1, 3)
    c.guard(75, "inout")
    return c


COMBO = {"m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
OTHERS = {"idle": idle, "walk": walk, "air1": air1, "air2": air2}
CLIPS = COMBO
