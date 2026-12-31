"""Cindren's heavy greatsword, two hands: idle, walk, the five hit combo and the two air blows (night 2026-12-31).

    cd art/combat/r6
    /mnt/e/tools/fae-py/bin/python3 -B flow_gate.py check --module races6/night_greatsword.py
    /mnt/e/tools/fae-py/bin/python3 -B races6/night_greatsword_export.py

One idea a hit: overhead wheel, rising rip, level spear thrust, two turns of the millstone, the leap and anvil.
The blade is seen 1.3 times bigger in the game (Data/WeaponTypes), so it is drawn and measured that long here.
"""
import os
import sys
from math import sin, cos, tan, pi, tau, radians, degrees, sqrt, asin, atan2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import moves6 as M
import draw6 as D
import body6 as B
import rigmath as R
from clip6 import Six, fist
import flow6
from flow6 import Flow
from heavy6 import smooth, way, least_roll
from rigmath import add, sub, mul, dot, size, unit, clamp

SCALE = 1.3
M.TIPS["greatsword"] = 5.9 * SCALE
if not getattr(D, "_gs_big", False):
    D.WEAPONS["greatsword"] = [(tuple(v * SCALE for v in s), tuple(v * SCALE for v in at), c)
                               for s, at, c in D.WEAPONS["greatsword"]]
    D._gs_big = True

EDGE = (0.7, -0.5, 0.2)
# the fists before the right hip, the blade laid back over the right shoulder, left foot ahead, weight low
STANCE = {
    "hips": (0.05, -0.5, 0.05, -7, -28, 2), "head": (0, 0, 0),
    "right": fist("right", (-0.55, -0.5, -0.7), way(-128, 44), (0, -0.6, -0.8), 0.45),
    "left": fist("left", (0.3, -0.45, -0.85), way(-128, 44)),
    "right_foot": (1.0, 0.8, 0, -38), "left_foot": (-0.75, -1.0, 0, 6),
    "grip": 1, "grip_at": 0.65}



# ---------------------------------------------------------------- two fists, one floor, never a statue
TIP = 5.9 * SCALE
FLOOR_TIP = -2.84
SR, SL = (1.5, B.SHOULDER, 0), (-1.5, B.SHOULDER, 0)
# a held pose may not slide its blade off the line of the blow: the life in a hold is the heave of the body instead
flow6.FEEL["heavy"]["creep"] = 0.15


def ball(p, middle, radius):
    d = sub(p, middle)
    far = size(d)
    return p if far <= radius else add(middle, mul(d, radius / far))


class Two(Flow):
    """A Flow whose fists are pulled in until both arms reach the handle, whose blade rests on the floor instead of going
    into it, and whose body sinks and heaves in the holds (heaves: (from, to, studs down, degrees of back))."""

    def __init__(self, name, length, feel="heavy", floor=(0, 10000), lead=None):
        super().__init__(name, "greatsword", length, STANCE, feel=feel)
        self.floor_frames, self.heaves, self.lead, self.hips_first, self.arch = floor, [], lead, [], []
        self.alive, self.aim = [], []

    def sweep(self, *args, **more):
        """A level reap needs the hips further ahead of the blade than a chop (self.lead: hips, fist, in frames)."""
        was = flow6.FEEL["heavy"]["lead"]
        flow6.FEEL["heavy"]["lead"] = self.lead or was
        try:
            return super().sweep(*args, **more)
        finally:
            flow6.FEEL["heavy"]["lead"] = was

    def heave(self, start, end, sink=0.25, back=4.5):
        self.heaves.append((start, end, sink, back))
        self.made = None
        return self

    def live(self, start, end, keys=None, turn=1.0):
        """A held end pose that moves where the game camera (behind him) sees it: it turns, rolls, sways and sinks. A nod
        alone is lost from behind. keys: (frames after start, yaw, roll, lean, x, y), added to the pose. turn: the share of
        the yaw and the sway, less where the point is in the ground."""
        span = end - start
        got = [k for k in (keys or HOLD) if k[0] < span - 8]
        self.alive = [(start + k[0], k[1] * turn, k[2], k[3], k[4] * turn, k[5]) for k in got] + [(end, 0, 0, 0, 0, 0)]
        self.made = None
        return self

    def sample(self, frame, resolved=True):
        pose = super().sample(frame, resolved)
        if not resolved:
            return pose
        if self.hips_first:
            h = pose["hips"]
            pose["hips"] = (*h[:4], h[4] + smooth(self.hips_first, frame), h[5])
        torso = R.motion(pose["hips"])
        if self.arch:
            # the chest thrown back against his own hips, also in the middle of a turn (a row's lean is the world's)
            back = smooth(self.arch, frame)
            if abs(back) > 0.01:
                new = torso * R.rx(radians(back))
                h = pose["hips"]
                pose["hips"] = (*h[:3], *(degrees(a) for a in R.to_euler(new)))
                new = R.motion(pose["hips"])
                for name in ("right", "left"):
                    pose[name] = new * (torso.inv() * pose[name])
                torso = new
        for a, b, sink, back in self.heaves:
            if a < frame < b:
                w = smooth([(a, 0), (a + 9, 1), (b - 8, 1), (b, 0)], frame)
                t = tau * (frame - a) / 26
                h = pose["hips"]
                # the shoulders heave with his breath and roll a little over the grip
                pose["hips"] = (h[0], h[1] - w * (sink + 0.13 * sin(t)), h[2], h[3] - w * 1.8 * back * sin(t - 0.9),
                                h[4] + w * back * sin(t / 2), h[5])
                new = R.motion(pose["hips"])
                for name in ("right", "left"):
                    pose[name] = new * (torso.inv() * pose[name])
                torso = new
        if self.alive and self.alive[0][0] < frame < self.alive[-1][0]:
            yaw, roll, lean, x, y = (smooth([(k[0], k[i]) for k in self.alive], frame) for i in range(1, 6))
            h = pose["hips"]
            turned = R.ry(radians(yaw)) * torso.rot() * R.rz(radians(roll)) * R.rx(-radians(lean))
            pose["hips"] = (h[0] + x, h[1] + y, h[2], *(degrees(a) for a in R.to_euler(turned)))
            new = R.motion(pose["hips"])
            for name in ("right", "left"):
                pose[name] = new * (torso.inv() * pose[name])
            torso = new
        if self.aim:
            # the fists and the blade swung round him on their own, so a blow lands beside the body and is seen
            a = smooth(self.aim, frame)
            if abs(a) > 0.01:
                c = torso.p
                turn = R.move(*c) * R.ry(radians(a)) * R.move(-c[0], -c[1], -c[2])
                for name in ("right", "left"):
                    pose[name] = turn * pose[name]
        g = pose["grip"]
        if g > 0:
            loc = torso.inv() * pose["right"]
            other = sub(SL, mul(loc.z, pose["grip_at"]))
            p = loc.p
            for _ in range(16):
                p = ball(ball(p, SR, 2.02), other, 2.3)
            if abs(p[0]) < 1.1 and -1.1 < p[1] < 1.1 and p[2] > -0.75:
                p = (p[0], p[1], p[2] + g * (-0.75 - p[2]))
            pose["right"] = torso * loc.at(add(mul(loc.p, 1 - g), mul(p, g)))
        if self.floor_frames[0] <= frame <= self.floor_frames[1]:
            r = pose["right"]
            if r.point((0, 0, -TIP))[1] < FLOOR_TIP:
                d = mul(r.z, -1)
                y = clamp((FLOOR_TIP - r.p[1]) / TIP, -0.99, 0.99)
                flat = unit((d[0], 0, d[2]))
                k = sqrt(1 - y * y)
                pose["right"] = (B.carried(d, (flat[0] * k, y, flat[2] * k)) * r.rot()).at(r.p)
        return pose


# the hold of a last blow: overshoot at +3, thrown back by +10, then he sinks and heaves from side to side
HOLD = ((0, 0, 0, 0, 0, 0), (3, 0, 0, 7, 0, -0.14), (10, -8, 5, -10, 0.05, 0.14), (20, 10, -9, 8, -0.22, -0.3),
        (31, -10, 9, -8, 0.22, 0.04), (42, 10, -8, 9, -0.2, -0.34), (53, -8, 8, -7, 0.18, -0.02), (64, 7, -6, 8, -0.14, -0.3))


# after a blow: he is driven past it, thrown back off it, then sinks under the weight and heaves (frame, lean, studs)
BEATS = ((0, 0, 0), (3, 7, -0.16), (10, -11, 0.16), (21, 6, -0.3), (33, -11, -0.06), (44, 5, -0.36), (56, -10, -0.22), (68, 4, -0.36))


def settle(hit, end, make, lean, y):
    """Rows from the hit on, so the next hit of a combo takes over from what is on the screen."""
    return {hit + at: make(lean + more, y + up) for at, more, up in BEATS if hit + at <= end}


def body(yaw, lean, side=0):
    return R.motion((0, 0, 0, *(degrees(a) for a in R.to_euler(
        R.rx(-radians(lean)) * R.rz(radians(side)) * R.ry(radians(yaw))))))


def reach_row(torso, yaw, arm):
    """arm: from the right shoulder to the right fist, seen by the torso, its length is the reach."""
    d = torso.turn(unit(arm))
    az, el = degrees(atan2(-d[0], -d[2])), degrees(asin(clamp(d[1], -1, 1)))
    return dict(arm=(az - yaw + 180) % 360 - 180, lift=el, slide=size(arm) - B.REACH, inn=0)


def P(yaw, lean, side=0, hand=(0.1, -0.2, -1.4), **rest):
    """A row with the right fist at `hand`, seen by the torso (+x his right, -z ahead of the chest)."""
    return dict(yaw=yaw, lean=lean, side=side, **reach_row(body(yaw, lean, side), yaw, sub(hand, SR)), **rest)


def L(yaw, lean, az, el, side=0, bend=20, far=1.8, **rest):
    """A contact row: shoulder, right arm and blade one line (bend degrees at the elbow that is not there, so the left
    arm gets there). az, el: where the arm and blade go, as in heavy6.way."""
    torso = body(yaw, lean, side)
    d = torso.back(way(az, el))
    side_way = unit(sub((-1, 0, 0), mul(d, -d[0])))
    arm = add(mul(d, cos(radians(bend))), mul(side_way, sin(radians(bend))))
    return dict(yaw=yaw, lean=lean, side=side, **reach_row(torso, yaw, mul(arm, far)), **rest)


def over(az, el):
    """blade and tilt for a blade that has come over the top (counted from behind)."""
    return dict(blade=-180 + az, tilt=180 - el)


def idle():
    """He breathes under the weight: it sinks him, he shrugs it back onto the shoulder."""
    n = 180
    c = Six("idle", "greatsword", n, STANCE, loop=True)
    for f in range(0, n + 1, 3):
        a = tau * f / n
        breath, late, shift = sin(2 * a), sin(2 * a - 0.9), sin(a)
        c.key(f, "linear", hips=(0.05 + 0.1 * shift, -0.5 + 0.07 * breath, 0.05, -7 + 2 * breath, -28 + 3 * sin(a - 0.5), 2 + 2 * shift),
              head=(3 - 2.5 * breath, 7 * sin(a + 0.6), 0), grip=1, grip_at=0.65,
              right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"],
              right=fist("right", (-0.55 + 0.04 * shift, -0.5 + 0.06 * late, -0.7), way(-128 + 4 * shift, 44 + 5 * late),
                         (0, -0.6, -0.8), 0.45))
    return c


def walk():
    """A heavy march: long planted steps, the blade riding the shoulder and dropping onto it after every footfall."""
    c = M.stride("walk", 36, dict(
        home=STANCE, duty=0.4, front=-1.35, back=1.45, heel=0.75, lift=0.6, wide=0.48, high=-0.34, bounce=0.16, sway=0.12,
        lean=10, nod=2.5, twist=9, turn=-12, roll=4, drag=1.1, dip=0.09, aim=-128, rock=6, tip=42, swing=8, grip=0.65,
        look=5, across=-0.95, height=-0.62))
    return c


def flip_over(c):
    """The hit before may hold the blade as 'behind, gone over the top'. The same direction, counted from the front."""
    s = c.seam
    if s and s["tilt"] > 90:
        s["blade"], s["tilt"] = s["blade"] + 180, 180 - s["tilt"]
    if s:
        s["blade"] -= 360 * round(s["blade"] / 360)


def feet(c, rows):
    for f, right, left in rows:
        c.key(f, right_foot=right, left_foot=left)


def m1_1():
    """Wheel: the tip drops past his right heel, goes up behind him and over, and comes down ahead and to his right."""
    c = Two("m1_1", 90)
    c.guard(0)
    c.key(0, grip=1, grip_at=0.65)

    def down(lean, y):
        back = 40 - lean
        return L(-52, lean, -34, -14 + 0.5 * back, bend=5, x=0, y=y, z=-1.0, **over(-33, -14 + back))

    c.sweep({
        0: {},
        10: P(-78, 8, -8, (0.9, -0.55, -0.9), x=0.2, y=-1.0, z=0.35, blade=-164, tilt=-4),
        18: P(-108, -6, -6, (0.8, 0.1, -0.9), y=-0.75, z=0.5, blade=-182, tilt=30),
        26: P(-92, -22, 0, (0.45, 1.7, -0.55), y=-0.42, z=0.35, blade=-180, tilt=74),
        29: P(-66, 4, 0, (0.3, 1.6, -0.9), z=-0.45, blade=-200, tilt=122),
        **settle(32, 60, down, 40, -1.22),
        74: P(-24, 12, 0, (0.3, -0.35, -1.25), y=-0.75, z=-0.4, blade=-154, tilt=140)}, blows=(32,))
    c.key(30, head=(-6, 0, 0))
    c.key(36, "out", head=(12, 0, 0))
    c.key(43, head=(-4, 0, 0))
    c.key(54, head=(10, 0, 0))
    c.mark("windup", 18)
    c.mark("step", 26)
    c.mark("trail_on", 26)
    c.mark("trail_off", 37)
    c.mark("recover", 58)
    c.guard(90, "inout")
    c.step("right_foot", 21, 31, (0.9, -1.9, 0, -5), 0.7)
    c.travel(23, 33, 2.4)
    c.mark("cancel", 46)
    return c


def m1_2():
    """Rip: dragged out of the ground to his left hip and torn up to the sky on the right; he rises with it."""
    c = Two("m1_2", 88)
    c.start_from(m1_1(), 46)
    flip_over(c)
    c.key(0, grip=1, grip_at=0.65)
    c.sweep({
        0: {},
        4: P(96, 30, 8, (0.0, -0.4, -1.6), x=-0.2, y=-1.45, z=-0.85, blade=80, tilt=-7),
        6: P(90, 26, 9, (-0.15, -0.6, -1.15), x=-0.2, y=-1.45, z=-0.95, blade=150, tilt=-10),
        20: P(116, 19, 14, (-0.95, -0.55, -0.45), x=-0.25, y=-1.68, z=-0.4, blade=168, tilt=15),
        23: P(80, 18, 8, (-0.2, -0.3, -1.7), y=-1.45, z=-0.6, blade=120, tilt=-4),
        25: P(36, 18, 4, (-0.15, -0.3, -1.95), y=-1.2, z=-0.8, blade=92, tilt=-2),
        29: L(-50, 8, -40, 16, side=-4, bend=14, far=1.9, x=0, y=-0.8, z=-1.5, blade=-38, tilt=18),
        34: P(-78, -8, -10, (0.45, 0.6, -1.2), x=0.2, y=-0.35, z=-1.3, blade=-104, tilt=46),
        52: P(-90, -13, -12, (0.55, 0.95, -0.95), y=-0.55, z=-1.2, blade=-128, tilt=56)}, blows=(29,))
    c.key(20, head=(14, 0, 0))
    c.key(34, "out", head=(-12, 0, 0))
    c.mark("windup", 14)
    c.mark("step", 23)
    c.mark("trail_on", 23)
    c.mark("trail_off", 36)
    c.mark("recover", 58)
    c.guard(88, "inout")
    c.step("left_foot", 20, 29, (-0.9, -2.1, 0, -14), 0.6)
    c.step("right_foot", 31, 40, (1.0, 0.5, 0, -62), 0.15)
    c.travel(21, 30, 2.55)
    c.mark("cancel", 44)
    c.heave(44, 76, 0.22, 4)
    return c


def m1_3():
    """Piercing Ember: down out of the sky to a level blade beside his cheek, a long aim, then all of him is a spear."""
    c = Two("m1_3", 94)
    c.start_from(m1_2(), 44)
    flip_over(c)
    c.key(0, grip=1, grip_at=0.65)

    def lance(lean, y):
        back = 31 - lean
        return L(-64, lean, -42, 7 + 0.5 * back, bend=8, far=2.0, x=0, y=y, z=-1.65, blade=-42, tilt=6 + 0.8 * back)

    c.sweep({
        0: {},
        11: P(-86, -6, -4, (0.6, 0.55, -1.0), x=0.2, y=-0.8, z=0.1, blade=-30, tilt=22),
        18: P(-98, -9, 0, (0.8, 0.4, -0.8), y=-0.95, z=0.4, blade=-12, tilt=12),
        28: P(-110, -14, 4, (1.0, 0.15, -0.55), x=0.25, y=-1.2, z=0.8, blade=-4, tilt=3),
        32: P(-86, 6, 2, (0.8, 0.1, -0.9), y=-1.05, z=0.0, blade=-4, tilt=1),
        **settle(36, 66, lance, 31, -1.28)}, blows=(36,), edges={f: (0, 1, 0) for f in (36, 44, 52)})
    c.mark("windup", 16)
    c.mark("step", 29)
    c.mark("trail_on", 31)
    c.mark("trail_off", 41)
    c.mark("recover", 62)
    c.guard(94, "inout")
    c.step("right_foot", 5, 16, (1.0, 1.5, 0, -72), 0.5)
    c.step("right_foot", 29, 37, (0.8, -2.5, 0, 4), 0.45)
    c.step("left_foot", 29, 37, (-0.6, 1.8, 0, 10), 0.3)
    c.travel(29, 38, 3.4)
    c.mark("cancel", 50)
    return c


def m1_4():
    """Millstone: two whole turns to the right, hips first. A leaping reap at the chest, then one that skims the floor."""
    c = Two("m1_4", 106)
    # the second turn: the hips are round before the blade is (a few frames ahead, then they wait for it)
    c.hips_first = [(21, 0), (24, -30), (28, 0), (32, -105), (36, 0), (42, 0)]
    c.lead = (4, 2)
    c.start_from(m1_3(), 50)
    flip_over(c)
    c.key(0, grip=1, grip_at=0.65)
    front = (0.0, -0.2, -1.5)
    c.sweep({
        0: {},
        4: P(60, 16, 4, (-0.1, -0.3, -1.6), blade=60, tilt=6),
        8: P(72, 12, 8, (0.05, -0.4, -1.4), x=-0.15, y=-1.45, z=-0.6, blade=152, tilt=-10),
        21: P(118, 20, 14, (-0.95, -0.55, -0.45), x=-0.25, y=-1.7, z=0.05, blade=170, tilt=15),
        27: P(45, 12, -4, front, x=0, y=-0.7, z=-0.6, blade=-6, tilt=2),
        31: P(-70, 12, -6, front, blade=-88, tilt=6),
        34: P(-70, 12, -8, front, y=0.2, z=-0.7, blade=-140, tilt=10),
        38: dict(yaw=-200),
        42: L(-290, 30, -350, -6, side=4, bend=14, y=-1.4, z=-1.0, blade=-350, tilt=-4),
        48: P(-450, 30, 12, (0.1, -0.4, -1.4), y=-1.45, z=-1.0, blade=-456, tilt=0),
        55: P(-456, 22, 10, (0.1, -0.35, -1.35), y=-1.3, z=-1.0, blade=-474, tilt=6),
        66: P(-462, 30, 10, (0.1, -0.45, -1.35), y=-1.55, z=-1.0, blade=-488, tilt=0)}, blows=(27, 42))
    c.aim = [(36, 0), (41, -48), (45, -48), (53, 0)]
    c.mark("windup", 15)
    c.mark("trail_on", 22)
    c.mark("trail_off", 48)
    c.mark("recover", 72)
    c.guard(106, "inout", turns=-1)
    c.step("right_foot", 5, 15, (0.9, -1.0, 0, 10), 0.4)
    c.step("left_foot", 12, 19, (-1.0, 0.6, 0, 50), 0.3)
    c.step("left_foot", 23, 34, (-0.9, -0.3, 0, 0), 1.0)
    c.step("right_foot", 25, 39, (0.95, 0.2, 0, 0), 1.2)
    c.step("right_foot", 41, 47, (0.9, -1.9, 0, 0), 0.3)
    c.step("left_foot", 44, 50, (-1.1, 0.9, 0, 50), 0.2)
    c.key(21, ride=0, gaze=1)
    c.key(26, "inout", ride=1, gaze=0)
    c.key(33, ride=1, gaze=0)
    c.key(39, "inout", ride=0, gaze=1)
    c.travel(20, 29, 2.0)
    c.travel(33, 44, 1.6)
    c.mark("cancel", 54)
    c.heave(54, 90, 0.22, 4)
    return c


def m1_5():
    """Anvil: hauled up behind him, a leap with his whole body bent backwards, and all of it falls on one spot."""
    c = Two("m1_5", 111)
    c.start_from(m1_4(), 54)
    flip_over(c)
    c.key(0, grip=1, grip_at=0.65)

    def felled(lean, y):
        back = 52 - lean
        return L(-52, lean, -34, -24 + 0.6 * back, bend=3, x=0, y=y, z=-1.0, **over(-33, -19 + back))

    c.sweep({
        0: {},
        12: P(-40, 28, 4, (0.5, -0.6, -1.2), x=0.1, y=-1.55, z=-0.6, blade=-156, tilt=-8),
        22: P(-30, 12, 2, (0.65, 0.5, -1.45), y=-0.8, blade=-172, tilt=-26),
        31: P(-40, -6, 0, (0.35, 1.6, -0.8), x=0, y=0.9, z=-0.35, blade=-180, tilt=-22),
        37: P(-60, -24, 0, (0.35, 1.8, -0.45), y=2.0, z=-0.3, blade=-180, tilt=34),
        40: P(-72, -34, 0, (0.4, 1.75, -0.2), y=2.3, z=-0.4, blade=-180, tilt=66),
        43: P(-68, 8, 0, (0.3, 1.6, -0.9), y=0.9, z=-0.8, blade=-202, tilt=118),
        **settle(46, 90, felled, 52, -0.7),
        100: P(-18, 14, 0, (0.3, -0.35, -1.25), y=-0.8, z=-0.5, blade=-156, tilt=140)}, blows=(46,),
        edges={f: (0, 1, 0) for f in (46, 50, 56)})
    c.key(34, head=(-14, 0, 0))
    c.key(50, "out", head=(6, 0, 0))
    c.key(57, head=(-12, 0, 0))
    c.key(68, head=(8, 0, 0))
    c.key(80, head=(-10, 0, 0))
    c.live(46, 101)
    c.mark("windup", 24)
    c.mark("trail_on", 36)
    c.mark("trail_off", 50)
    c.mark("recover", 80)
    c.guard(111, "inout")
    c.step("left_foot", 4, 13, (-0.95, -0.9, 0, 0), 0.3)
    c.step("right_foot", 27, 45, (1.0, -0.65, 0, 0), 1.6)
    c.step("left_foot", 29, 46, (-1.0, 1.7, 0, 35), 1.9)
    c.travel(31, 47, 3.8)
    c.mark("cancel", 65)
    return c


# ---------------------------------------------------------------- the air: drawn frame by frame round the middle of him
AIR = ("pitch", "yaw", "roll", "cx", "cy", "cz", "arm", "lift", "slide", "baz", "bel", "inn")
TUCK = ((0.55, -0.75, 2.05, 0), (-0.55, -0.35, 1.8, 0))


def whirl(c, rows, first, last):
    """rows as in Heavy.sweep, but the middle of the torso is placed (cx, cy, cz), and arm, lift, baz, bel (the fist and
    the blade) are seen by the torso, so they go round with it however it turns. bel over 90 leans over backwards."""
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
        reach = unit(add(way(v["arm"], v["lift"]), (-tan(radians(v["inn"])), 0, 0)))
        hand = add(joint, mul(torso.turn(reach), B.REACH + v["slide"]))
        path.append((f, hips, torso, hand, aim))
    go = []
    for i, p in enumerate(path):
        a, b = path[max(0, i - 1)][4], path[min(len(path) - 1, i + 1)][4]
        go.append((p[0], p[4], tuple((y - x) / 2 for x, y in zip(a, b))))
    edges = least_roll(go, None, getattr(c, "edge", None))
    for (f, hips, torso, hand, aim), e in zip(path, edges):
        c.key(f, "linear", hips=hips, right=torso.inv() * R.grasp(hand, aim, e))
    c.edge = edges[-1]


def air1():
    """Wheel of Cinders: knees to his chest and head over heels twice with the blade out, then he opens and cuts down."""
    c = Two("air1", 57, floor=(37, 57))
    c.guard(0)
    c.key(0, grip=1, grip_at=0.65)
    whirl(c, {
        2: dict(pitch=-4, yaw=-30, roll=2, cx=0, cy=-0.4, cz=0, arm=30, lift=-15, slide=0.4, baz=-140, bel=40, inn=0),
        9: dict(pitch=-30, yaw=0, roll=0, cy=0.35, cz=0.3, arm=8, lift=100, slide=0.4, baz=180, bel=55, inn=36),
        13: dict(pitch=45, cy=0.7, cz=0, lift=90, bel=78),
        18: dict(pitch=215, cy=1.0, cz=-0.2, lift=60, slide=0.55, bel=62, inn=20),
        24: dict(pitch=390, cy=0.95, lift=62, bel=64),
        29: dict(pitch=545, cy=0.6, cz=-0.3, lift=70, bel=70),
        33: dict(pitch=640, cy=0.45, lift=112, bel=112, inn=38),
        38: dict(pitch=766, cy=-2.0, cz=-0.8, arm=20, lift=24, slide=0.6, bel=188, inn=14),
        40: dict(pitch=776, cy=-2.3, cz=-0.85, lift=20, bel=194, inn=10),
        44: dict(pitch=756, cy=-1.95, cz=-0.75, lift=12, bel=190, inn=10),
        49: dict(pitch=732, yaw=-14, cy=-0.6, cz=-0.4, arm=34, lift=-6, slide=0.4, bel=140, inn=0),
    }, 2, 49)
    c.key(2, ride=0, gaze=1, right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"])
    c.key(8, "out", ride=0, right_foot=(0.9, 0.8, 0.3, -20), left_foot=(-0.7, -0.7, 0.7, 0))
    c.key(14, "inout", ride=1, gaze=0, right_foot=TUCK[0], left_foot=TUCK[1])
    c.key(29, ride=1, gaze=0, right_foot=TUCK[0], left_foot=TUCK[1])
    c.key(36, "out", ride=1, gaze=1, right_foot=(1.1, 0.9, 0.5, -30), left_foot=(-1.0, -1.3, 0.4, 0))
    c.key(39, ride=0, right_foot=(1.1, 0.9, 0, -35), left_foot=(-0.95, -1.4, 0, 0))
    c.key(46, right_foot=(1.1, 0.9, 0, -35), left_foot=(-0.95, -1.4, 0, 0))
    c.key(9, head=(-20, 0, 0))
    c.key(20, head=(25, 0, 0))
    c.key(34, head=(10, 0, 0))
    c.key(40, "out", head=(4, 0, 0))
    c.mark("spin", 11)
    c.mark("trail_on", 12)
    c.mark("hit1", 38)
    c.mark("trail_off", 42)
    c.mark("recover", 45)
    c.guard(57, "inout", turns=0)
    return c


def air2():
    """Earthsplitter: one flat turn carries the blade up, he hangs bent like a bow, then drops on one knee with all of it."""
    c = Two("air2", 105, floor=(41, 105))
    c.guard(0)
    c.key(0, grip=1, grip_at=0.65)
    whirl(c, {
        2: dict(pitch=6, yaw=-34, roll=2, cx=0, cy=-0.45, cz=0, arm=20, lift=-20, slide=0.4, baz=-140, bel=30, inn=0),
        6: dict(pitch=14, yaw=-62, roll=-8, cy=-0.55, arm=-30, lift=-10, slide=0.6, baz=-112, bel=4),
        13: dict(pitch=4, yaw=100, roll=4, cy=0.3, arm=-30, lift=0, slide=0.7, baz=-60, bel=8),
        19: dict(pitch=-6, yaw=270, roll=6, cy=0.8, arm=-14, lift=45, baz=-20, bel=45, inn=14),
        25: dict(pitch=-22, yaw=360, roll=0, cy=1.05, cz=0.1, arm=4, lift=96, slide=0.45, baz=0, bel=104, inn=36),
        31: dict(pitch=-32, yaw=360, cy=1.1, lift=112, baz=0, bel=150),
        36: dict(pitch=-24, cy=1.0, cz=-0.1, lift=108, bel=140),
        40: dict(pitch=14, cy=0.35, cz=-0.6, lift=100, slide=0.65, baz=-22, bel=88),
        43: dict(pitch=46, yaw=350, cy=-1.0, cz=-1.0, arm=10, lift=22, slide=0.7, baz=-20, bel=24, inn=14),
        46: dict(pitch=58, yaw=350, cy=-1.5, cz=-1.1, lift=26, slide=0.6, bel=40),
        53: dict(pitch=40, cy=-1.05, lift=36, bel=28),
        62: dict(pitch=57, yaw=354, cy=-1.5, lift=26, bel=42),
        72: dict(pitch=39, yaw=349, cy=-1.25, lift=34, bel=29),
        84: dict(pitch=52, yaw=352, cy=-1.6, lift=26, bel=40),
        92: dict(pitch=14, yaw=346, roll=1, cy=-0.6, cz=-0.3, arm=30, lift=0, slide=0.4, baz=-20, bel=60, inn=0),
    }, 2, 92)
    c.key(2, ride=0, gaze=1, right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"])
    c.key(7, ride=0, right_foot=(1.0, 0.7, 0, -40), left_foot=(-0.8, -0.8, 0, 0))
    c.key(13, "out", ride=1, gaze=0, right_foot=(0.9, 0.2, 0.7, 0), left_foot=(-0.8, -0.2, 1.0, 0))
    c.key(21, ride=1, gaze=0, right_foot=(0.8, 0.4, 0.9, 0), left_foot=(-0.8, -0.2, 1.2, 0))
    c.key(31, "inout", ride=1, gaze=1, right_foot=(0.75, 1.3, 1.0, 0), left_foot=(-0.75, 0.7, 1.4, 0))
    c.key(39, ride=1, right_foot=(0.9, 0.9, 0.6, 0), left_foot=(-0.9, -0.9, 0.8, 0))
    c.key(43, "in", ride=0, right_foot=(1.1, 1.3, 0, -30), left_foot=(-1.0, -1.5, 0, 0))
    c.key(80, right_foot=(1.1, 1.3, 0, -30), left_foot=(-1.0, -1.5, 0, 0))
    c.key(10, head=(0, 0, 0))
    c.key(31, head=(-10, 0, 0))
    c.key(47, "out", head=(12, 0, 0))
    c.live(43, 92, turn=0.8)
    c.mark("trail_on", 6)
    c.mark("hit1", 43)
    c.mark("trail_off", 49)
    c.mark("recover", 80)
    c.guard(105, "inout", turns=1)
    return c


COMBO = {"m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
OTHERS = {"idle": idle, "walk": walk, "air1": air1, "air2": air2}
CLIPS = COMBO
