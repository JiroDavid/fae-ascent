"""Zephyrin's rapier, redrawn (owner, 2027-01-01): guard, five hits of fourteen blows, two air attacks.

    cd art/combat/r6; P=/mnt/e/tools/fae-py/bin/python3
    $P -B races6/rapier_new.py check | film | video | export

Built on the method of katana_two.py. The spec is art/out/work/moves-2027-01-01/rapier.md. A row is written in the
world: the way the sword arm points from the shoulder and how far the fist is out, the way the blade points, the way
the free arm points (azimuth + to her left, 0 = the target, elevation). So the angle between blade and forearm is read
off the row. Hit frames are the ones of Data/Kits/zephyrin.luau.
"""
import os
import re
import subprocess
import sys
from math import asin, atan2, degrees

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import rigmath as R
import body6 as B
import draw6 as D
import katana_two as K
from flow6 import Flow
from heavy6 import way
from clip6 import fist

TIP, FLOOR = 5.0, K.FLOOR
NUM = K.NUM + ("la", "le")
FRONT, BACK = (0.35, -1.25, 0, -4), (-0.5, 1.15, 0, 74)
OUT = os.path.join(HERE, "..", "..", "..", "out", "work", "moves-2027-01-01", "rapier")
DATA = os.path.join(HERE, "..", "..", "..", "..", "src", "shared", "Data")


def wrap(a, near=0.0):
    return a - 360 * round((a - near) / 360)


def torso(yaw, lean, side=0):
    return R.motion((0, 0, 0, -lean, yaw, side)).rot()


def A(yaw, lean, arm, blade, left, y, z=0.0, x=0.0, side=0, nod=0):
    """arm: (azimuth, elevation, shoulder to fist in studs). blade, left: (azimuth, elevation). All in the world."""
    t = torso(yaw, lean, side)
    d = t.back(way(arm[0], arm[1]))
    at = R.add((1.5, B.SHOULDER, 0), R.mul(d, arm[2]))
    l = t.back(way(*left))
    return dict(r=at[0], u=at[1], f=-at[2], az=wrap(blade[0] - yaw), el=blade[1], yaw=yaw, lean=lean, side=side, x=x, y=y,
                z=z, nod=nod, la=wrap(degrees(atan2(-l[0], -l[2])), 90), le=degrees(asin(max(-1, min(1, l[1])))))


def T(yaw, lean, az, el, left, y, z=0.0, bend=21, far=2.0, **more):
    """A thrust: shoulder, arm and blade nearly one line to az, el. The arm is bend degrees under the blade."""
    return A(yaw, lean, (az, el - bend, far), (az, el), left, y, z, **more)


GUARD = A(58, 8, (-18, -42, 1.55), (-20, 10), (150, 48), y=-0.72, z=0.2)
STANCE = {"hips": (0, -.72, .2, -8, 58, 0), "head": (0, 0, 0), "right": fist("right", (0, -.5, -1), (0, .2, -1)),
          "left": fist("left", (-.5, .8, .6), (-.5, .8, .6)), "right_foot": FRONT, "left_foot": BACK}


class Stab(K.Cut):
    def __init__(self, name, length, rows, after=None, loop=False, hits=(), home=True):
        """after: (clip, frame) this one goes on from."""
        Flow.__init__(self, "zephyrin_" + name, "rapier", length, STANCE, loop=loop, feel="light")
        self.grips, self.lefts, self.saya = [(0, 0)], (), None
        rows = dict(rows)
        if after:
            at = after[0].values(after[1])
            turns = at["yaw"] - wrap(at["yaw"])
            at["yaw"] -= turns
            rows[0] = {**at, **rows.get(0, {})}
        else:
            rows[0] = {**GUARD, **rows.get(0, {})}
        if home:
            rows[length] = {**GUARD, **rows.get(length, {})}
        # angles never go the long way round between two rows
        before = None
        for f in sorted(rows):
            rows[f] = dict(rows[f])
            if before:
                rows[f]["az"] = wrap(rows[f]["az"], before["az"])
                rows[f]["la"] = wrap(rows[f]["la"], before["la"])
            before = rows[f]
        self.cut_rows = rows
        self.num = {k: K.pchip([(f, r[k]) for f, r in sorted(rows.items())], length) for k in NUM}
        for f in range(length + 1):
            v = self.values(f)
            self.key(f, "linear", hips=(v["x"], v["y"], v["z"], -v["lean"], v["yaw"], v["side"]), head=(v["nod"], 0, 0),
                     gaze=1, ride=0)
        if after:
            after[0].frames()
            was = after[0].sample(after[1])
            self.key(0, right_foot=was["right_foot"], left_foot=was["left_foot"])
        for i, h in enumerate(hits):
            self.mark(f"hit{i + 1}", h)

    def frames(self):
        if getattr(self, "made", None):
            return self.made
        out = super().frames()
        was = None
        for f, p in enumerate(out):
            p["grip"] = 0.0
            p["grip_at"] = 0.8
            t = p["Torso"]
            # the free arm, straight out of its shoulder
            d = tuple(K.away(self.num["la"][f], self.num["le"][f]))
            goal = t.point(R.add((-1.5, B.SHOULDER, 0), R.mul(d, 1.5)))
            block, held, _ = B.arm(t, "L", R.grasp(goal, t.turn(d), (0, -1, 0)), was)
            was = t.inv() * block
            p["LA"], p["LW"] = block, held
        return out


def feet(c, rows):
    """For the air: (frame, right, left), each x, z, height, toes, as the hips see them; they go round with her."""
    f = [r[0] for r in rows]
    n = c.length
    now = {}
    for i, name in ((1, "right_foot"), (2, "left_foot")):
        cols = [K.pchip([(r[0], r[i][k]) for r in rows], n) for k in range(4)]
        now[name] = cols
    for frame in range(n + 1):
        yaw = c.num["yaw"][frame] - 58
        cs, sn = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
        spec = {}
        for name, cols in now.items():
            x, z, h, toe = (float(col[frame]) for col in cols)
            spec[name] = (float(x * cs + z * sn), float(-x * sn + z * cs), h, float(wrap(toe + yaw)))
        c.key(frame, "linear", **spec)


def step(c, *steps):
    for foot, a, b, to, lift in steps:
        c.step(foot + "_foot", a, b, to, lift)


def marks(c, **m):
    for k, f in m.items():
        c.mark(k, f)
    return c


# ---------------------------------------------------------------- the guard
def idle():
    """Side on and low, the point at the face, the free hand high behind. She bounces twice and the point draws a ring."""
    n = 150
    rows = {}
    for f in range(0, n + 1, 3):
        a = 2 * np.pi * f / n
        b, late = np.sin(2 * a), np.sin(2 * a - 1.0)
        rows[f] = A(58 + 3 * np.sin(a), 8 + 2 * late, (-18 + 2 * np.sin(a), -42 + 5 * late, 1.55),
                    (-20 + 6 * np.cos(a), 10 + 6 * np.sin(a)), (150 + 5 * np.sin(a), 48 + 9 * np.sin(2 * a - 1.8)),
                    y=-0.72 + 0.1 * b, z=0.2 + 0.1 * np.sin(a - 0.8), x=0.05 * np.sin(a))
    c = Stab("idle", n, rows, loop=True, home=False)
    for f in range(0, n + 1, 15):
        c.key(f, right_foot=FRONT, left_foot=BACK)
    return c


# ---------------------------------------------------------------- the combo
def m1_1():
    """Needle: tap, tap, and the long lunge. Each time the arm hangs loaded at the hip and then is one line."""
    load = A(20, -2, (-80, -76, 1.15), (-14, 8), (25, -5), y=-0.62, z=0.35)
    one = T(70, 8, -20, 15, (170, 6), y=-0.75, z=-0.25, far=1.85)
    two = T(82, 22, -12, 2, (180, -8), y=-1.15, z=-0.5)
    end = T(92, 36, -20, 12, (172, -4), y=-1.25, z=-0.65)
    c = Stab("m1_1", 40, {
        3: load, 6: one, 8: one,
        10: A(28, 0, (-65, -72, 1.15), (-10, 10), (45, 0), y=-0.75, z=0.2), 12: two, 14: two,
        17: A(0, -10, (-105, -52, 1.45), (-14, 6), (-10, 14), y=-0.95, z=0.55, nod=4),
        19: A(20, 0, (-85, -64, 1.35), (-18, 8), (30, 8), y=-1.15, z=0.25),
        22: end, 27: end,
        31: T(80, 22, -18, 10, (160, 22), y=-1.1, z=-0.45, bend=30, far=1.6)}, hits=(6, 12, 22))
    c.travel(3, 6, 0.4)
    c.travel(9, 12, 0.4)
    c.travel(18, 22, 1.4)
    step(c, ("right", 3, 6, (.35, -1.7, 0, -4), .35), ("left", 7, 10, (-.55, 1.35, 0, 74), .08),
         ("right", 9, 12, (.35, -1.8, 0, -4), .35), ("left", 13, 16, (-.5, 1.05, 0, 74), .08),
         ("right", 17, 22, (.4, -2.15, 0, 0), .65), ("left", 20, 24, (-.65, 1.65, 0, 70), .03),
         ("left", 29, 35, (*BACK[:2], 0, 74), .15), ("right", 32, 39, (*FRONT[:2], 0, -4), .25))
    return marks(c, windup=3, trail_on=4, trail_off=25, recover=30)


def m1_2():
    """Crosswind: a long flat cut across, once over her head on her toes, and back down the other way."""
    wound = A(-28, 12, (38, -12, 1.5), (112, 8), (-105, -5), y=-1.25)
    a = A(56, 10, (-10, 0, 2.0), (-34, 14), (105, 5), y=-1.0, z=-0.25)
    high = A(100, -6, (-78, 55, 1.8), (-175, 42), (105, -40), y=-0.45)
    b = A(22, 18, (-34, -14, 2.0), (-62, -6), (150, 35), y=-1.3, z=-0.45)
    salute = A(40, 2, (-15, -28, 1.15), (0, 72), (150, -50), y=-0.6)
    c = Stab("m1_2", 36, {
        3: A(16, 16, (8, -46, 1.35), (56, -2), (-50, -20), y=-1.3), 7: A(20, 12, (6, -12, 1.8), (46, 10), (40, 0), y=-1.1, z=-0.1),
        5: wound, 6: A(-26, 12, (40, -12, 1.5), (116, 8), (-108, -5), y=-1.27),
        9: a, 11: A(84, 4, (-52, 6, 1.95), (-90, 16), (80, -20), y=-0.8),
        13: high, 14: A(70, -6, (-40, 55, 1.6), (-215, 44), (90, -30), y=-0.5),
        15: A(46, 2, (12, 36, 1.7), (52, 42), (130, 5), y=-0.85),
        17: b, 19: A(8, 20, (-46, -28, 1.9), (-86, -14), (148, 38), y=-1.38, z=-0.45),
        22: A(10, 19, (-48, -30, 1.9), (-90, -16), (148, 38), y=-1.34, z=-0.42),
        27: salute, 30: salute}, after=(m1_1(), 26), hits=(9, 17))
    c.travel(3, 9, 0.6)
    c.travel(13, 17, 0.8)
    step(c, ("left", 1, 8, (-.45, -.9, 0, 30), .45), ("right", 11, 17, (.6, -1.95, 0, 8), .6),
         ("left", 14, 19, (-.75, 1.4, 0, 70), .15), ("left", 25, 30, (*BACK[:2], 0, 74), .15),
         ("right", 29, 35, (*FRONT[:2], 0, -4), .2))
    return marks(c, windup=5, trail_on=7, trail_off=20, recover=26)


def m1_3():
    """Passata: a hop back into the coil, under the guard with a hand to the floor, then up at the face on her toes."""
    low = T(74, 44, -24, -1, (115, -72), y=-1.35, z=-0.55)
    up = T(82, -6, -22, 36, (165, -34), y=-0.5, z=-0.4)
    c = Stab("m1_3", 44, {
        5: A(-18, 20, (-75, -75, 1.15), (-6, 0), (0, 12), y=-0.7, z=0.2),
        9: A(14, 40, (-55, -60, 1.25), (-8, 6), (30, -40), y=-1.3, z=0.1, nod=-6),
        13: low, 15: low,
        17: A(34, 30, (-60, -68, 1.25), (-10, 22), (80, -50), y=-1.35),
        21: up, 24: up,
        30: T(84, -12, -22, 42, (160, -42), y=-0.4, z=-0.35),
        36: A(66, 4, (-20, -35, 1.5), (-18, 22), (150, 20), y=-0.75)}, after=(m1_2(), 22), hits=(13, 21))
    c.travel(5, 13, 1.4)
    c.travel(17, 21, 0.6)
    step(c, ("right", 2, 7, (.35, -1.2, 0, -4), .7), ("left", 2, 6, (-.5, .9, 0, 74), .7),
         ("left", 8, 13, (-.6, 1.75, 0, 60), .15), ("right", 9, 13, (.45, -1.65, 0, 0), .4),
         ("right", 17, 21, (.35, -1.4, 0, -4), .35), ("left", 18, 24, (-.45, .95, 0, 70), .5),
         ("left", 30, 37, (*BACK[:2], 0, 74), .15), ("right", 34, 42, (*FRONT[:2], 0, -4), .2))
    return marks(c, windup=5, trail_on=11, trail_off=25, recover=30)


def m1_4():
    """Hundred Stitches: a hop in, then five stitches, centre, high, low, to her left, to her right. The arm comes all the
    way back to hang at the hip between each, and the chest turns with it."""
    def back(yaw, lean, y, left, el=8, az=-8):
        return A(yaw, lean, (yaw - 118, -66, 1.15), (az - 8, el), left, y=y)
    centre = T(82, 14, -20, 10, (175, 0), y=-1.05, z=-0.3)
    high = T(90, -8, -18, 38, (170, 38), y=-0.55, z=-0.25)
    low = T(86, 34, -20, -6, (170, -45), y=-1.45, z=-0.35)
    left = T(86, 8, 10, 22, (-160, 15), y=-1.1, z=-0.3)
    right = T(60, 30, -46, 10, (145, 0), y=-1.45, z=-0.85)
    c = Stab("m1_4", 50, {
        5: A(28, -8, (-80, 42, 1.3), (-10, -8), (20, 15), y=-0.25, z=0.1, nod=4),
        8: A(24, -6, (-72, 30, 1.2), (-8, -4), (25, 10), y=-0.4),
        11: back(30, 4, -1.2, (50, -10)),
        14: centre, 15: centre, 16: back(38, 6, -0.95, (80, 0), el=10),
        19: high, 20: high, 21: back(36, 14, -1.2, (80, -10), el=2),
        24: low, 25: low, 26: back(34, 8, -1.05, (75, 0), el=14),
        29: left, 30: left, 32: A(24, 10, (-85, -55, 1.35), (-34, 10), (80, 5), y=-1.0),
        34: right, 38: right,
        43: A(62, 16, (-30, -38, 1.5), (-26, 14), (150, 25), y=-1.0, z=-0.2)}, after=(m1_3(), 26),
        hits=(14, 19, 24, 29, 34))
    c.travel(4, 11, 1.3)
    c.travel(31, 34, 0.7)
    step(c, ("right", 2, 11, (.35, -1.5, 0, -4), 1.0), ("left", 3, 11, (-.55, 1.2, 0, 74), .9),
         ("right", 12, 14, (.35, -1.9, 0, -4), .25), ("right", 16, 19, (.35, -1.55, 0, -4), .3),
         ("right", 21, 24, (.4, -2.15, 0, 0), .3), ("left", 26, 29, (-.75, 1.35, 0, 90), .25),
         ("right", 30, 34, (.5, -2.5, 0, 6), .6), ("left", 32, 35, (-.7, 1.75, 0, 62), .05),
         ("left", 40, 45, (*BACK[:2], 0, 74), .15), ("right", 43, 49, (*FRONT[:2], 0, -4), .25))
    return marks(c, windup=5, trail_on=12, trail_off=37, recover=42)


def m1_5():
    """Arabesque: wound across herself, one turn on the left foot with the arm long and level, the blade drawn and dead
    still, the run through to one line on one leg, the blade flicked down and the salute."""
    def turn(yaw, y=-1.0, lean=8, rel=-28, el=2):
        return A(yaw, lean, (yaw - 58, -6, 2.0), (yaw + rel, el), (yaw + 100, 8), y=y)
    coil = A(-330, -6, (-424, 20, 1.35), (-352, 32), (-338, 8), y=-1.1, z=0.3)
    line = T(-280, 38, -382, 10, (-178, 12), y=-0.8, z=-0.8)
    flick = A(-320, 12, (-392, -48, 1.85), (-412, -30), (-230, -58), y=-0.95)
    salute = A(-300, -4, (-375, -22, 1.15), (-360, 78), (-175, -62), y=-0.4)
    end = A(58 - 360, 8, (-378, -42, 1.55), (-380, 10), (-210, 48), y=-0.72, z=0.2)
    c = Stab("m1_5", 80, {
        8: A(100, 16, (62, -18, 1.4), (128, -8), (5, -10), y=-1.3),
        11: turn(70, -1.2, rel=0), 14: turn(-40, -0.75), 18: turn(-180, -0.6, lean=2), 21: turn(-260, -0.8),
        24: A(-300, 10, (-406, -10, 2.0), (-384, 10), (-200, 8), y=-1.15, z=-0.3),
        28: coil, 31: coil,
        36: line, 40: line,
        50: T(-277, 40, -381, 12, (-176, 16), y=-0.85, z=-0.85),
        55: flick, 59: flick,
        68: salute, 72: salute,
        80: end}, after=(m1_4(), 38), hits=(24, 36), home=False)
    c.travel(10, 24, 0.8)
    c.travel(31, 37, 3.2)
    step(c, ("left", 2, 9, (0, -.15, 0, 40), .2), ("right", 3, 8, (-.25, -.75, 0, 20), .35),
         ("right", 10, 13, (.9, -.1, 1.1, -40), .2), ("right", 13, 16, (.1, .9, 1.2, -180), .1),
         ("right", 16, 19, (-.9, .1, 1.2, 90), .1), ("right", 19, 24, (.4, -1.5, 0, 0), .6),
         ("left", 19, 25, (-.55, 1.1, 0, 74), .2),
         ("right", 31, 36, (.15, -1.05, 0, 0), .5), ("left", 32, 37, (-.35, 2.05, 2.3, 60), .3),
         ("left", 51, 57, (-.45, .85, 0, 60), .1), ("left", 61, 67, (-.35, -.35, 0, 40), .15),
         ("right", 62, 68, (.35, -.55, 0, -4), .15),
         ("left", 72, 78, (*BACK[:2], 0, 74), .15), ("right", 74, 80, (*FRONT[:2], 0, -4), .2))
    return marks(c, windup=8, trail_on=11, trail_off=43, flick=55, recover=70)


# ---------------------------------------------------------------- the air
def air1():
    """Swallow Stitch: knees drawn up, three thrusts down and forward, each lifting her, then once round and a fourth."""
    def load(yaw, lean, y):
        return A(yaw, lean, (yaw - 100, -70, 1.1), (-10, -10), (40, 10), y=y)
    one = T(70, 24, -22, -12, (172, 25), y=0.1)
    two = T(86, 34, -22, -26, (172, 45), y=0.42, z=-0.25)
    three = T(68, 26, -20, -16, (178, 20), y=0.72)

    def turn(yaw, y):
        return A(yaw, 10, (yaw - 56, -12, 2.0), (yaw - 82, -6), (yaw + 100, 12), y=y)
    cut = A(-300, 22, (-368, -32, 2.0), (-386, -10), (-200, 20), y=0.55)
    c = Stab("air1", 42, {
        4: load(22, 6, -0.25), 8: one, 10: load(36, 20, 0.15), 13: two, 15: load(40, 14, 0.45), 18: three, 20: three,
        22: A(104, 12, (60, -10, 1.5), (6, -6), (10, -10), y=0.65),
        25: turn(-70, 0.85),
        28: cut,
        31: A(-322, 20, (-355, -34, 1.9), (-320, -22), (-200, 10), y=0.25),
        36: A(-308, 30, (-376, -44, 1.6), (-374, -6), (-215, 40), y=-1.2),
        42: A(58 - 360, 8, (-378, -42, 1.55), (-380, 10), (-210, 48), y=-0.72, z=0.2)}, hits=(8, 13, 18, 28), home=False)
    ground = ((.35, -1.25, 0, -4), (-.5, 1.15, 0, 74))
    tuck = ((.5, -.85, 1.15, 0), (-.5, .75, .75, 40))
    feet(c, [(0, *ground), (4, *tuck),
             (8, (.45, -1.5, .9, 0), (-.5, 1.4, 1.2, 40)), (10, (.5, -.8, 1.35, 0), (-.5, .6, 1.0, 40)),
             (13, (.45, -.55, .75, 0), (-.5, 1.75, 1.9, 40)), (15, (.5, -.9, 1.4, 0), (-.5, .6, 1.3, 40)),
             (18, (.45, -1.65, 1.15, 0), (-.5, 1.3, 1.1, 40)), (23, (.4, -.4, 1.2, 0), (-.4, .5, 1.3, 40)),
             (28, (.5, -1.4, .8, 0), (-.55, 1.2, 1.1, 40)), (36, (.6, -1.6, 0, 0), (-.6, 1.4, 0, 60)),
             (42, *ground)])
    return marks(c, trail_on=5, hit1=8, trail_off=31, recover=34)


def air2():
    """Downdraft: drawn up tall with the point at the sky, once round as she tips over, and down behind the point to one
    knee with the blade standing in the floor."""
    def screw(yaw, y, lean, el):
        return A(yaw, lean, (yaw - 62, el - 22, 1.9), (yaw - 74, el), (yaw + 140, -el * .6), y=y)
    stuck = T(74, 38, -14, -52, (168, 42), y=-1.3, z=-0.6, bend=-22, far=1.9)
    c = Stab("air2", 63, {
        5: A(20, 4, (-70, -40, 1.4), (-20, 30), (30, 10), y=-0.2),
        10: A(36, -20, (-57, 57, 2.0), (-16, 82), (150, -45), y=0.55, z=0.2, nod=-6),
        13: A(30, -18, (-66, 53, 2.0), (-34, 76), (150, -40), y=0.62, z=0.2),
        17: screw(-120, 0.6, 4, 18),
        21: screw(-280, 0.45, 24, -30),
        25: {**stuck, "yaw": stuck["yaw"] - 360}, 28: {**stuck, "yaw": stuck["yaw"] - 360, "y": -1.44, "lean": 42},
        40: {**stuck, "yaw": stuck["yaw"] - 360, "y": -1.34, "lean": 38},
        50: A(-300, 14, (-380, -38, 1.6), (-389, -3), (-215, 20), y=-1.0),
        63: A(58 - 360, 8, (-378, -42, 1.55), (-380, 10), (-210, 48), y=-0.72, z=0.2)}, after=(air1(), 32),
        hits=(25,), home=False)
    ground = ((.35, -1.25, 0, -4), (-.5, 1.15, 0, 74))
    knee = ((.5, -1.9, 0, 0), (-.55, 1.7, 0, 50))
    feet(c, [(0, (.55, -1.5, .2, 0), (-.6, 1.3, .2, 60)), (10, (.4, -.5, 1.2, 0), (-.4, 1.0, .25, 30)),
             (13, (.4, -.5, 1.25, 0), (-.4, 1.05, .3, 30)), (18, (.45, -.6, 1.3, 0), (-.45, .8, 1.0, 40)),
             (22, (.5, -1.5, .7, 0), (-.5, 1.5, 1.2, 40)), (25, *knee), (40, *knee), (63, *ground)])
    return marks(c, windup=10, dive=17, trail_on=17, hit1=25, trail_off=30, recover=46)


COMBO = {"m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
CANCELS = (26, 22, 26, 38, 54)
AIRS = {"air1": air1, "air2": air2}
ALL = {"idle": idle, **COMBO, **AIRS}


def check():
    for name, make in ALL.items():
        c = make()
        fr = c.frames()
        rw = [p["RW"] for p in fr]
        y = np.array([w.y for w in rw])
        z = np.array([w.z for w in rw])
        at = np.array([w.p for w in rw])
        tip = at - z * TIP
        run = tip.copy()
        run[:, 2] -= [c.moved(f) for f in range(len(fr))]
        arm = np.array([p["RA"].y for p in fr])
        bend = np.degrees(np.arccos(np.clip((z * arm).sum(1), -1, 1)))
        inhand = [(p["RA"].inv() * p["RW"]).quat() for p in fr]
        turn = [R.quat_angle(a, b) for a, b in zip(inhand, inhand[1:])]
        jump = [R.quat_angle(a["RA"].quat(), b["RA"].quat()) for a, b in zip(fr, fr[1:])]
        bad = [(f, int(round(b))) for f, b in enumerate(bend) if not 19.5 <= b <= 105.5]
        low = min(min(p[k].point((sx, sy, sz))[1] for sx in (-.5, .5) for sy in (-1, 1) for sz in (-.5, .5))
                  for p in fr for k in ("RL", "LL"))
        print(f"{name:5} tip low {tip[:, 1].min():.2f} foot low {low:.2f} in hand: sum {sum(turn):.0f} most {max(turn):.0f}"
              f" arm most {max(jump):.0f}@{int(np.argmax(jump))} tip path {np.linalg.norm(np.diff(run, axis=0), axis=1).sum():.0f}"
              f" travel {c.moved(c.length):.1f}\n      outside 20-105 ({len(bad)}): {bad[:14]}")
        for k, f in sorted(c.marks.items(), key=lambda m: m[1]):
            if k.startswith("hit"):
                d = -z[f]
                back = fist_travel = 0.0
                shoulder = [p["Torso"].point((1.5, B.SHOULDER, 0)) for p in fr]
                rel = np.array([np.subtract(at[i], shoulder[i]) for i in range(len(fr))])
                fist_travel = max(np.linalg.norm(rel[f] - rel[g]) for g in range(max(0, f - 5), f))
                print(f"      {k} f{f} bend {bend[f]:.0f} az {degrees(atan2(-d[0], -d[2])):.0f} el {degrees(asin(d[1])):.0f}"
                      f" tip y {tip[f, 1]:.1f} fist moved {fist_travel:.1f} tip still {np.linalg.norm(tip[min(f + 2, c.length)] - tip[f]):.2f}")


SHOTS = {"game": dict(fov=46, look=(0, -.7, -1.2)), "side": dict(fov=50, look=(0, -.7, -1.8))}


def film(only=None, step_=2, px=230):
    os.makedirs(OUT, exist_ok=True)
    for name, make in ALL.items():
        if only and name not in only:
            continue
        c = make()
        fr = c.frames()
        hits = [v for k, v in c.marks.items() if k.startswith("hit")]
        for view in ("game", "side"):
            frames = sorted(set(range(0, 31 if name == "idle" else c.length + 1, 10 if name == "idle" else step_)) | set(hits))
            cells = []
            for f in frames:
                s = D.Shot(px, view, **SHOTS[view])
                s.floor(c.moved(f))
                s.body(fr[f], "rapier")
                cells.append(s.done(f"{name} f{f} {view}", f in hits))
            D.sheet(cells, 6, os.path.join(OUT, f"{name}_{view}.jpg"))


def video():
    """The guard, the chain at its cancel frames and the two air blows, game and side, full speed then a quarter."""
    from PIL import Image
    tmp = os.path.join(OUT, "frames")
    os.makedirs(tmp, exist_ok=True)
    seq, base = [], 0.0
    fr = idle().frames()
    seq += [(fr[f], 0, "guard") for f in range(30)]
    names = ["1 needle", "2 crosswind", "3 passata", "4 hundred stitches", "5 arabesque"]
    for i, (n, make) in enumerate(COMBO.items()):
        c = make()
        fr = c.frames()
        end = CANCELS[i] if i < 4 else c.length
        hits = [v for k, v in c.marks.items() if k.startswith("hit")]
        seq += [(fr[f], base + c.moved(f), names[i] + ("  *" if any(0 <= f - h < 4 for h in hits) else "")) for f in range(end)]
        base += c.moved(end)
    for n, end in (("air1", 32), ("air2", 63)):
        c = AIRS[n]()
        fr = c.frames()
        seq += [(fr[f], base, n) for f in range(end)]
    for i, (p, shift, label) in enumerate(seq):
        im = Image.new("RGB", (960, 480))
        for k, view in enumerate(("game", "side")):
            d = D.Shot(480, view, **SHOTS[view])
            d.floor(shift)
            d.body(p, "rapier")
            im.paste(d.done(label if k == 0 else "side").convert("RGB"), (480 * k, 0))
        im.save(os.path.join(tmp, f"{i:04d}.png"))
    out = os.path.join(OUT, "preview.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "60", "-i", os.path.join(tmp, "%04d.png"),
                    "-filter_complex", "[0]split[a][b];[b]setpts=4*PTS[c];[a][c]concat=n=2:v=1,fps=60", "-c:v", "libx264",
                    "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], check=True)
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    os.rmdir(tmp)
    print(out, os.path.getsize(out), len(seq), "frames")


def export():
    """Replaces the blocks of the redrawn clips and leaves the others (walk) as they are; may be run as often as one likes."""
    for file, clips in (("Clips6Zephyrin.luau", {"idle": idle, **COMBO}), ("Clips6ZephyrinAir.luau", AIRS)):
        path = os.path.join(DATA, file)
        with open(path) as f:
            text = f.read()
        for name, make in clips.items():
            text, n = re.subn(r"\n\tzephyrin_%s = \{\n.*?\n\t\}," % name,
                              lambda _: "\n" + K.block("zephyrin_" + name, make()), text, flags=re.S)
            assert n == 1, name
        text = re.sub(r"-- generated by [^\n]*", "-- generated by art/combat/r6/races6/rapier_new.py export (walk: moves6.py), "
                      "never edited by hand: clips for the six block", text, count=1)
        assert len(text) < 200000, (file, len(text))
        with open(path, "w", newline="\n") as f:
            f.write(text)
        print(file, len(text))


if __name__ == "__main__":
    if sys.argv[1] == "film":
        film(sys.argv[2:] or None)
    else:
        {"check": check, "video": video, "export": export}[sys.argv[1]]()
