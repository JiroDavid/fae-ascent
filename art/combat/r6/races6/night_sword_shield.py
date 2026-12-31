"""Sword and shield of the Terran: idle, walk, the five hit combo and the two air blows (night 2026-12-31).

    cd art/combat/r6
    /mnt/e/tools/fae-py/bin/python3 -B flow_gate.py check --module races6/night_sword_shield.py
    /mnt/e/tools/fae-py/bin/python3 -B races6/night_sword_shield_export.py

Measured on docs/combat/motion/sword_shield.md. One idea a hit: the hew (out, over and down), the gate (the rim of the
shield), the delve (a long low thrust), the breach (ripped up off the floor, then round over the head), the millstone
(once round in the air, then a sweep along the floor with the shield punched to the sky).
"""
import os
import sys
from math import asin, atan2, cos, degrees, radians, sin, sqrt, tau

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import body6 as B
import clip as C
import moves6 as M
import rigmath as R
from clip6 import Six, fist
from flow6 import Flow
from heavy6 import least_roll, smooth, way
from rigmath import add, clamp, cross, dot, mul, size, sub, unit
from terran_home import shield

WEAPON = "sword_shield"
M.TIPS[WEAPON] = 4.3
EDGE = (0.1, -0.9, -0.4)
SR = (1.5, B.SHOULDER, 0)
TIP, FLOOR_TIP = 4.3, -2.86
SHIELD = ("gate", "rise", "out", "face", "tip", "bank")


def body(yaw, lean, side=0):
    return R.motion((0, 0, 0, *(degrees(a) for a in R.to_euler(
        R.rx(-radians(lean)) * R.rz(radians(side)) * R.ry(radians(yaw))))))


def reach_row(torso, yaw, arm):
    d = torso.turn(unit(arm))
    az, el = degrees(atan2(-d[0], -d[2])), degrees(asin(clamp(d[1], -1, 1)))
    return dict(arm=(az - yaw + 180) % 360 - 180, lift=el, slide=size(arm) - B.REACH, inn=0)


def P(yaw, lean, hand, blade, tilt, side=0, **rest):
    """A row with the right fist at `hand`, seen by the torso (+x his right, -z ahead of the chest)."""
    return dict(yaw=yaw, lean=lean, side=side, blade=blade, tilt=tilt,
                **reach_row(body(yaw, lean, side), yaw, sub(hand, SR)), **rest)


def L(yaw, lean, az, el, side=0, bend=6, far=1.9, **rest):
    """A contact row: shoulder, arm and blade one line. az, el: where arm and blade go (+ his left)."""
    torso = body(yaw, lean, side)
    d = torso.back(way(az, el))
    out = unit(sub((1, 0, 0), mul(d, d[0])))
    arm = add(mul(d, cos(radians(bend))), mul(out, sin(radians(bend))))
    rest.setdefault("blade", az)
    rest.setdefault("tilt", el)
    return dict(yaw=yaw, lean=lean, side=side, **reach_row(torso, yaw, mul(arm, far)), **rest)


def less(row, deg):
    """The arm a little short of the line: Flow runs the fist ahead of the row, so on the blow it is in line."""
    return dict(row, arm=row["arm"] - deg)


def S(gate, rise, face, tip=0, out=0.0, bank=0):
    """The shield: where its arm points and where its front looks, both counted round from where the chest looks."""
    return dict(gate=gate, rise=rise, out=out, face=face, tip=tip, bank=bank)


def shield_key(torso, yaw, v):
    front = way(yaw + v["face"], v["tip"])
    up = unit(sub((0, 1, 0), mul(front, front[1])))
    lean = radians(v["bank"])
    up = add(mul(up, cos(lean)), mul(cross(front, up), sin(lean)))
    return shield(torso.back(way(yaw + v["gate"], v["rise"])), front, up, v["out"])


# the stance: low behind the shield, the sword carried low and wide on his right with the point ahead of him
READY = P(-34, 7, (2.25, -0.55, -0.75), -58, -9, side=2, x=0.05, y=-0.56, z=0.1)
HOME_SHIELD = S(84, -14, 62, 0, 0.6, -4)


def stance_pose(row, sh):
    torso = body(row["yaw"], row["lean"], row["side"])
    hips = (row["x"], row["y"], row["z"], *(degrees(a) for a in R.to_euler(torso)))
    torso = R.motion(hips)
    arm = torso.back(way(row["yaw"] + row["arm"], row["lift"]))
    return dict(hips=hips, right=fist("right", arm, way(row["blade"], row["tilt"]), EDGE, row["slide"]),
                left=shield_key(torso, row["yaw"], sh))


STANCE = {**stance_pose(READY, HOME_SHIELD), "head": (0, 0, 0),
          "right_foot": (1.05, 0.85, 0, -42), "left_foot": (-0.85, -0.95, 0, 4)}


class Bearer(Flow):
    """A Flow with the shield beside the sweep, a body that can arch against itself and breathes in its holds."""

    def __init__(self, name, length, feel="medium"):
        super().__init__("terran_" + name, WEAPON, length, STANCE, feel=feel, free=False)
        self.srows, self.arch, self.heaves = {0: dict(HOME_SHIELD)}, [], []
        self.lead, self.aloft, self.hips_first, self.floor_from = (3.2, 1.2), [], [], 0

    def _plant(self):
        """Flow replans the feet of a clip that travels, which drops keys in the air: they go back in afterwards."""
        fresh = (self.steps or self.travels) and getattr(self, "planted", None) != (len(self.steps), len(self.travels))
        super()._plant()
        if fresh:
            for first, last, keys in self.aloft:
                for i, name in enumerate(("right_foot", "left_foot")):
                    kept = [k for k in self.tracks[name] if not first <= k[0] <= last]
                    mine = [(f, C._foot(pair[i]), "inout", True, "chest") for f, *pair in keys]
                    self.tracks[name] = sorted(kept + mine, key=lambda k: k[0])

    def start_from(self, other, frame, **more):
        super().start_from(other, frame, upright=True)
        self.srows = {0: other.srow(frame)}
        return self

    def srow(self, f):
        return {n: smooth(sorted((k, r[n]) for k, r in self.srows.items()), f) for n in SHIELD}

    def draw(self, rows, blows):
        """rows: { frame: (sword row, shield row or None) }"""
        sword = {f: r for f, (r, _) in rows.items() if r is not None}
        self.srows.update({f: s for f, (_, s) in rows.items() if s is not None})
        self.sweep(sword, {0: self.edge} if getattr(self, "edge", None) else {0: EDGE}, blows=blows)
        for f in range(1, max(sword) + 1):
            hips = next(k[1] for k in self.tracks["hips"] if k[0] == f)
            self.key(f, "linear", left=shield_key(R.motion(hips), self.state[f]["yaw"], self.srow(f - 0.7)))
        return self

    def heave(self, start, end, sink=0.12, back=2.5):
        self.heaves.append((start, end, sink, back))
        self.made = None
        return self

    def sample(self, frame, resolved=True):
        pose = super().sample(frame, resolved)
        if not resolved:
            return pose
        if self.hips_first:
            # the hips alone are round before anything they carry
            h = pose["hips"]
            pose["hips"] = (*h[:4], h[4] + smooth(self.hips_first, frame), h[5])
        torso = R.motion(pose["hips"])
        h = pose["hips"]
        y, pitch, turn, bend = h[1], h[3], h[4], 0
        if self.arch:
            bend = smooth(self.arch, frame)
        for a, b, sink, back in self.heaves:
            if a < frame < b:
                w = smooth([(a, 0), (a + 6, 1), (b - 6, 1), (b, 0)], frame)
                t = tau * (frame - a) / 24
                y -= w * sink * (0.6 + 0.4 * sin(t))
                pitch -= w * back * sin(t - 0.8)
                turn += w * back * 1.4 * sin(t / 2)
        if abs(bend) < 0.01 and y == h[1]:
            return self.floored(pose) if frame >= self.floor_from else pose
        pose["hips"] = (h[0], y, h[2], pitch, turn, h[5])
        if abs(bend) >= 0.01:
            new = R.motion(pose["hips"]) * R.rx(radians(bend))
            pose["hips"] = (*pose["hips"][:3], *(degrees(a) for a in R.to_euler(new)))
        new = R.motion(pose["hips"])
        for name in ("right", "left"):
            pose[name] = new * (torso.inv() * pose[name])
        return self.floored(pose) if frame >= self.floor_from else pose

    def floored(self, pose):
        """A blade rests on the floor, it does not go into it."""
        hand = pose["right"]
        if hand.point((0, 0, -TIP))[1] < FLOOR_TIP:
            d = mul(hand.z, -1)
            y = clamp((FLOOR_TIP - hand.p[1]) / TIP, -0.99, 0.99)
            flat = unit((d[0], 0, d[2]))
            k = sqrt(1 - y * y)
            pose["right"] = (B.carried(d, (flat[0] * k, y, flat[2] * k)) * hand.rot()).at(hand.p)
        return pose


def rest(yaw_turns=0):
    r = dict(READY)
    r["yaw"] += 360 * yaw_turns
    r["blade"] += 360 * yaw_turns
    return r


def idle():
    """Low and alive: he breathes into the shield, shifts his weight back and forth and the point draws a small circle."""
    n = 168
    c = Six("terran_idle", WEAPON, n, STANCE, loop=True)
    for f in range(0, n + 1, 3):
        a = tau * f / n
        breath, late, shift = sin(3 * a), sin(3 * a - 1.0), sin(a)
        row = dict(READY, yaw=READY["yaw"] + 4 * sin(a - 0.5), lean=7 + 3 * breath, side=2 + 2.5 * shift,
                   x=0.05 + 0.14 * shift, y=-0.56 - 0.1 * breath, z=0.1 - 0.08 * sin(a + 1.0),
                   blade=READY["blade"] + 12 * sin(3 * a + 0.8), tilt=READY["tilt"] + 10 * late, lift=READY["lift"] + 8 * late)
        sh = dict(HOME_SHIELD, rise=-14 + 7 * late, gate=84 + 5 * shift, face=62 - 4 * sin(a - 0.5), bank=-4 - 3 * breath)
        c.key(f, "linear", head=(3 - 2.5 * breath, 6 * sin(a + 0.6), 0), right_foot=STANCE["right_foot"],
              left_foot=STANCE["left_foot"], **stance_pose(row, sh))
    return c


def walk():
    """The shield travels in front like a wall and takes every step, the sword hangs low and swings behind it."""
    n = 34
    c = M.stride("terran_walk", n, dict(
        weapon=WEAPON, home=STANCE, duty=0.38, front=-1.25, back=1.35, heel=0.7, lift=0.55, wide=0.55, high=-0.34,
        bounce=0.16, sway=0.13, lean=9, nod=2.5, twist=9, turn=-20, roll=4, drag=1.0, dip=0, aim=0, rock=0, tip=0,
        swing=0, grip=0, look=4))
    c.tracks["right"], c.tracks["left"] = [], []
    for f in range(n + 1):
        a = tau * f / n
        sink, rock = cos(2 * (a - 0.38 * tau / 2) - 1.0), sin(a - 0.6)
        torso = R.motion(c.sample(f, resolved=False)["hips"])
        yaw = -20 - 9 * cos(a)
        arm = way(-62 + 10 * rock, -52 - 5 * sink)
        c.key(f, "linear", grip=0,
              right=fist("right", torso.back(arm), way(-42 + 12 * rock, -6 - 8 * sink), EDGE, 0.15),
              left=shield_key(torso, yaw, S(68 + 3 * rock, -20 - 6 * sink, 46 + 3 * rock, 3 * sink, 0.6, -6 + 4 * rock)))
    return c


def m1_1():
    """Hew: the sword goes out wide, up and behind him in one big round, the front foot stamps and it all falls on the
    far side of the shield."""
    c = Bearer("m1_1", 56)
    c.guard(0)
    c.lead = (3.2, 2.3)
    c.draw({
        0: ({}, None),
        6: (P(-58, 0, (3.3, 0.1, -0.3), -98, 8, side=-3, x=0.15, y=-0.55, z=0.25), S(30, -4, 26, 0, 0.2)),
        11: (P(-60, -8, (2.9, 1.8, 0.0), -90, 72, side=-4, x=0.15, y=-0.35, z=0.3), S(52, 6, 30, 0, 0.2)),
        15: (P(-42, -10, (2.4, 2.3, 0.0), -30, 108, side=-2, x=0.1, y=-0.4, z=0.2), S(60, 10, 40, 0, 0.2)),
        17: (P(-30, -6, (2.4, 2.35, -0.4), -22, 90, side=-1, x=0.1, y=-0.55, z=0.0), S(70, 6, 56, 0, 0.2)),
        20: (L(-4, 28, -30, -10, bend=8, x=0.1, y=-0.8, z=-0.45), S(99, -2, 94, 0, 0.2)),
        23: (L(10, 40, -38, -21, bend=12, x=0.1, y=-0.95, z=-0.6), S(85, 0, 80, 0, 0.2)),
        30: (P(20, 40, (2.0, -0.7, -1.4), -46, -18, side=4, y=-0.95, z=-0.6), S(75, 0, 70, 0, 0.2)),
        37: (P(14, 26, (2.2, -0.7, -1.2), -56, -10, side=3, y=-0.8, z=-0.55), S(80, -2, 76, 0, 0.2)),
        52: (rest(), HOME_SHIELD)}, blows=(20,))
    c.key(10, head=(-6, 0, 0))
    c.key(22, "out", head=(12, 0, 0))
    c.key(33, head=(2, 0, 0))
    c.hips_first = [(10, 0), (16, 22), (20, 12), (25, 0)]
    c.step("left_foot", 8, 17, (-0.8, -1.9, 0, 0), 1.5)
    c.step("right_foot", 10, 17, (1.15, 0.3, 0, -30), 0.4)
    c.travel(10, 18, 1.8)
    c.heave(28, 46, 0.14, 3)
    for name, f in (("windup", 11), ("step", 18), ("trail_on", 14), ("trail_off", 26), ("recover", 40)):
        c.mark(name, f)
    c.guard(56, "inout")
    return c


def m1_2():
    """Gate: the shield, left behind him by the hew, is swung round at the height of a head and stops dead like a door."""
    c = Bearer("m1_2", 52)
    c.start_from(m1_1(), 27)
    c.draw({
        0: ({}, None),
        5: (P(46, 16, (2.4, -0.7, -0.7), -66, -18, side=4, x=-0.05, y=-0.9, z=-0.5), S(104, 4, 90, 0, 0.15)),
        10: (P(8, 6, (2.9, -0.4, 0.1), -106, -16, side=0, y=-0.5, z=-0.5), S(96, 18, 66, 0, 0.1)),
        16: (P(-26, 6, (2.9, -0.5, 0.4), -150, -12, side=-3, y=-0.22, z=-0.6), S(94, 28, 30, 0, 0.2)),
        20: (P(-36, 7, (2.9, -0.5, 0.5), -160, -12, side=-4, y=-0.3, z=-0.65), S(102, 26, 40, 0, 0.2)),
        28: (P(-58, 15, (2.9, -0.2, 0.5), -172, 12, side=-6, y=-0.6, z=-0.65), S(100, 10, 66, 0, 0.2)),
        38: (P(-50, 8, (2.6, -0.4, 0.2), -130, -8, side=-3, y=-0.6, z=-0.6), S(60, -2, 46, 0, 0.2)),
        45: (rest(), HOME_SHIELD)}, blows=(16,))
    c.key(12, head=(4, 0, 0))
    c.key(18, "out", head=(-4, 0, 0))
    c.step("left_foot", 8, 16, (-1.05, -0.15, 0, 5), 0.5)
    c.step("right_foot", 9, 16, (1.05, -0.05, 0, -25), 0.8)
    c.travel(9, 16, 2.2)
    c.hips_first = [(2, 0), (6, -40), (10, -52), (14, -30), (17, 0)]
    c.heave(26, 42, 0.16, 3)
    for name, f in (("windup", 6), ("step", 14), ("trail_on", 10), ("trail_off", 20), ("recover", 36)):
        c.mark(name, f)
    c.guard(52, "inout")
    return c


def m1_3():
    """Delve: he sits back on the rear leg with the sword level by his cheek and the shield out as a sight, then the shield
    is thrown back and the whole of him goes down the blade."""
    c = Bearer("m1_3", 58)
    c.start_from(m1_2(), 24)
    c.draw({
        0: ({}, None),
        7: (P(-90, -4, (2.9, 0.45, -0.1), -65, 6, side=0, x=0.25, y=-0.95, z=0.25), S(70, 2, 76, 0, 0.2)),
        12: (P(-100, -12, (3.0, 0.6, 0.4), -65, 7, side=2, x=0.3, y=-1.1, z=0.65), S(84, 4, 90, 0, 0.3)),
        15: (P(-78, 0, (2.8, 0.55, -0.3), -65, 4, x=0.15, y=-1.1, z=0.0), S(96, 2, 90, 0, 0.3)),
        19: (L(42, 30, -40, 2, bend=4, far=2.0, x=0, y=-1.0, z=-0.8), S(54, 0, 48, 0, 0.45)),
        24: (L(58, 34, -39, 0, bend=4, far=2.0, y=-1.1, z=-0.85), S(40, 2, 32, 0, 0.45)),
        33: (L(54, 30, -42, -3, bend=8, far=1.9, y=-1.0, z=-0.8), S(46, -2, 36, 0, 0.35)),
        43: (P(12, 14, (1.6, -0.3, -1.5), -40, 14, y=-0.85, z=-0.6), S(60, -16, 74, 0, 0.3)),
        51: (rest(), HOME_SHIELD)}, blows=(19,))
    c.key(10, head=(6, 0, 0))
    c.key(20, "out", head=(-10, 0, 0))
    c.key(36, head=(0, 0, 0))
    c.hips_first = [(10, 0), (14, 16), (18, 4), (22, 0)]
    c.step("left_foot", 3, 11, (-0.8, -1.4, 0, 0), 0.3)
    c.step("right_foot", 13, 20, (0.75, -2.3, 0, 6), 0.4)
    c.step("left_foot", 16, 23, (-0.9, 0.7, 0, 40), 0.15)
    c.travel(13, 22, 4.6)
    c.heave(30, 46, 0.1, 2)
    for name, f in (("windup", 10), ("step", 19), ("trail_on", 15), ("trail_off", 24), ("recover", 40)):
        c.mark(name, f)
    c.guard(58, "inout")
    return c


def m1_4():
    """Breach: the point drops behind him and scrapes the floor, rips up to the sky, and without a stop goes round over
    his head and flat through the height of a neck."""
    c = Bearer("m1_4", 72)
    c.start_from(m1_3(), 28)
    c.draw({
        0: ({}, None),
        5: (P(6, 24, (2.1, -0.9, -0.2), -100, -26, side=-4, x=0.1, y=-1.25, z=-0.7), S(70, -10, 60, 0, 0.4)),
        11: (P(-62, 26, (2.4, -0.8, 0.8), -158, -20, side=-8, x=0.15, y=-1.35, z=-0.2), S(52, 0, 32, 0, 0.6)),
        16: (L(-6, 4, -38, 16, x=0, y=-0.8, z=-0.5), S(92, -14, 80, 0, 0.3)),
        20: (P(24, -13, (1.7, 2.3, -0.9), -38, 80, side=4, y=-0.25, z=-0.6), S(110, -30, 96, 0, 0.45)),
        25: (P(-58, -10, (2.0, 2.1, 0.4), -138, 32, side=-2, y=-0.4, z=-0.5), S(70, 12, 46, 0, 0.5)),
        32: (L(8, 4, -46, 24, side=4, x=-0.05, y=-0.2, z=-0.6), S(88, 0, 82, 0, 0.3)),
        35: (L(38, 6, -8, 22, side=5, bend=10, x=-0.1, y=-0.22, z=-0.6), S(60, 0, 52, 0, 0.3)),
        44: (P(52, 4, (0.8, 2.1, -1.0), 116, 58, side=5, x=-0.15, y=-0.35, z=-0.65), S(38, -4, 30, 0, 0.3)),
        56: (P(8, 18, (2.6, 0.3, -1.0), -30, 34, side=0, y=-1.0, z=-0.6), S(76, -8, 62, 0, 0.2)),
        64: (rest(), HOME_SHIELD)}, blows=(16, 32))
    c.key(10, head=(10, 0, 0))
    c.key(19, "out", head=(-12, 0, 0))
    c.key(33, "out", head=(6, 0, 0))
    c.key(48, head=(0, 0, 0))
    c.step("right_foot", 2, 9, (1.1, 0.8, 0, -50), 0.3)
    c.step("right_foot", 13, 21, (1.0, 0.4, 0, -40), 0.2)
    c.step("left_foot", 9, 16, (-0.8, -1.9, 0, 0), 0.4)
    c.step("right_foot", 24, 31, (0.85, -0.9, 0, -10), 0.8)
    c.step("left_foot", 25, 32, (-0.9, 0.15, 0, 20), 0.3)
    c.travel(10, 19, 2.4)
    c.travel(23, 31, 2.0)
    c.heave(40, 60, 0.12, 2.5)
    for name, f in (("windup", 11), ("step", 30), ("trail_on", 11), ("trail_off", 36), ("recover", 54)):
        c.mark(name, f)
    c.guard(72, "inout")
    return c


def m1_5():
    """Millstone: sinks, leaps and goes once round with the sword flat and far out, lands low and reaps along the floor
    while the shield is punched straight up to the sky."""
    c = Bearer("m1_5", 84)
    c.start_from(m1_4(), 42)
    tuck = ((0.9, -0.9, 1.5, -10), (-0.8, 0.5, 0.9, 0))
    c.spin(11, 28, turns=1, arm=-68, lift=4, air=2.7, feet=tuck, land=((1.35, 0.15, 0, -35), (-1.2, -1.35, 0, 15)))
    c.aloft = [(12, 31, [(14, (0.9, -0.3, 0.6, -10), (-0.8, 0.3, 0.5, 0)), (18, *tuck), (25, *tuck),
                         (27, (1.1, 0.7, 1.8, -30), (-0.9, -1.2, 1.8, 8)), (29, (1.1, 0.8, 1.6, -32), (-0.9, -1.3, 1.6, 8)),
                         (31, (1.35, 0.15, 0.7, -35), (-1.2, -1.35, 0.6, 15))])]
    c.step("left_foot", 14, 33, (-1.2, -1.35, 0, 15), 0.2)
    c.step("right_foot", 15, 33, (1.35, 0.15, 0, -35), 0.2)
    c.draw({
        0: ({}, None),
        7: (P(-50, 30, (2.8, -0.4, 0.3), -112, -10, side=-4, x=0.1, y=-1.2, z=-0.7), S(96, -6, 90, 0, 0.2)),
        12: (P(-30, 4, (2.6, 0.5, -0.6), -80, 6, y=-0.5, z=-0.8), S(70, 14, 60, 0, 0.3)),
        22: (P(-30, -8, (2.4, 0.9, -0.6), -90, 10, side=0, x=0, y=-0.2, z=-0.9), S(112, 22, 90, 0, 0.3)),
        28: (P(-48, 16, (2.9, 0.1, 0.1), -116, -4, y=-1.0, z=-1.0), S(56, 56, 46, 0, 0.3)),
        31: (L(-56, 24, -124, -16, bend=4, far=2.0, side=-4, x=0.1, y=-1.0, z=-0.6), S(44, 80, 44, 0, 0.25)),
        34: (L(-30, 26, -70, -20, bend=4, far=2.0, x=0, y=-1.15, z=-0.65), S(40, 85, 30, 0, 0.25)),
        37: (L(28, 26, -8, -21, bend=4, far=2.0, side=2, y=-1.2, z=-0.65), S(12, 85, -28, 0, 0.25)),
        40: (L(82, 24, 70, -19, bend=6, far=2.0, side=4, y=-1.2, z=-0.65), S(0, 84, -82, 0, 0.25)),
        46: (L(116, 20, 116, -15, bend=8, far=2.0, side=6, y=-1.05, z=-0.55), S(-20, 72, -110, 0, 0.25)),
        54: (P(94, 8, (2.6, 0.0, -1.0), 136, 8, side=2, y=-0.7, z=-0.45), S(20, 36, -60, 0, 0.3)),
        62: (P(2, 12, (2.6, 0.2, -0.8), -6, 12, side=-2, y=-0.9, z=-0.7), S(80, 16, 40, 0, 0.3)),
        75: (rest(), HOME_SHIELD)}, blows=(34,))
    c.arch = [(0, 0), (11, 0), (18, -16), (25, -10), (31, 0), (84, 0)]
    c.key(8, head=(14, 0, 0))
    c.key(20, head=(-6, 0, 0))
    c.key(35, "out", head=(14, 0, 0))
    c.key(55, head=(2, 0, 0))
    c.travel(12, 27, 1.6)
    c.travel(27, 33, 1.8)
    c.heave(60, 74, 0.1, 2)
    for name, f in (("windup", 9), ("spin", 11), ("step", 30), ("trail_on", 12), ("trail_off", 40), ("recover", 62)):
        c.mark(name, f)
    c.guard(84, "inout")
    return c


# ---------------------------------------------------------------- the air
AIR = ("pitch", "yaw", "roll", "cx", "cy", "cz", "arm", "lift", "slide", "baz", "bel")
# tucked, the legs to one side
TUCK = ((0.95, -0.7, 1.9, 0), (-0.25, 0.45, 1.5, 0))
HANG_R, HANG_L = (0.95, 0.75, 0.45, -30), (-0.75, -0.55, 0.35, 4)


def whirl(c, rows, first, last):
    """rows: { frame: (body, sword, shield) }. The middle of the torso is placed and fist, blade and shield are given as
    the torso sees them, so they go round with it however it turns."""
    flat = {f: {**b, **s} for f, (b, s, _) in rows.items()}
    tracks = {n: [(f, r[n]) for f, r in sorted(flat.items()) if n in r] or [(first, 0)] for n in AIR}
    shields = {n: [(f, s[n]) for f, (_, _, s) in sorted(rows.items())] for n in SHIELD}
    path = []
    for f in range(first, last + 1):
        v = {n: smooth(tracks[n], f) for n in AIR}
        turn = R.ry(radians(v["yaw"])) * R.rx(-radians(v["pitch"])) * R.rz(radians(v["roll"]))
        ang = tuple(degrees(a) for a in R.to_euler(turn))
        off = R.motion((0, 0, 0, *ang)).p
        hips = (v["cx"] - off[0], v["cy"] - off[1], v["cz"] - off[2], *ang)
        torso = R.motion(hips)
        aim = torso.turn(way(v["baz"], v["bel"]))
        hand = add(torso.point(SR), mul(torso.turn(way(v["arm"], v["lift"])), B.REACH + v["slide"]))
        sv = {n: smooth(shields[n], f) for n in SHIELD}
        front = way(sv["face"], sv["tip"])
        up = unit(sub((0, 1, 0), mul(front, front[1])))
        lean = radians(sv["bank"])
        up = add(mul(up, cos(lean)), mul(cross(front, up), sin(lean)))
        left = shield(way(sv["gate"], sv["rise"]), front, up, sv["out"], space="chest")
        path.append((f, hips, torso, hand, aim, left))
    go = []
    for i, p in enumerate(path):
        a, b = path[max(0, i - 1)][4], path[min(len(path) - 1, i + 1)][4]
        go.append((p[0], p[4], mul(sub(b, a), 0.5)))
    edges = least_roll(go, None, EDGE)
    for (f, hips, torso, hand, aim, left), e in zip(path, edges):
        c.key(f, "linear", hips=hips, right=torso.inv() * R.grasp(hand, aim, e), left=left)
    c.edge = edges[-1]


def W(pitch, yaw, cy, cz=0.0, cx=0.0, roll=0.0):
    return dict(pitch=pitch, yaw=yaw, roll=roll, cx=cx, cy=cy, cz=cz)


def H(arm, lift, baz, bel, slide=0.3):
    return dict(arm=arm, lift=lift, slide=slide, baz=baz, bel=bel)


def air1():
    """Scarp: he winds up to the right and goes once round like a flung stone, leaning away from a sword held flat at the
    end of his arm, the shield hugged to his chest until he stops and throws it open."""
    c = Bearer("air1", 42)
    c.floor_from = 999
    c.guard(0)
    whirl(c, {
        3: (W(4, -52, -0.3, cz=0.05), H(-75, -16, -100, 0), S(20, -16, 28)),
        7: (W(10, -100, -0.1, cz=0.15), H(-118, 6, -140, 8, 0.4), S(-12, -2, -8, 0, -0.1)),
        11: (W(-16, 30, 1.45, roll=-8), H(-150, 8, -156, 0, 0.7), S(-36, -4, -16, 0, -0.2)),
        14: (W(-20, 215, 1.75, roll=-12), H(-150, 6, -158, 0, 0.7), S(-40, -4, -20, 0, -0.2)),
        17: (W(-12, 364, 1.25, roll=-6), H(-52, 2, -52, -2, 0.7), S(30, -2, 44, 0, 0.1)),
        20: (W(4, 410, 0.45), H(-114, -4, -120, -8, 0.6), S(92, 14, 86, 0, 0.25)),
        26: (W(8, 428, 0.0), H(-132, -6, -138, -2, 0.6), S(46, -8, 48, 0, 0.2)),
        34: (W(2, 392, -0.2), H(-96, -20, -100, -10, 0.3), S(24, -16, 32, 0, 0.1))}, 3, 34)
    c.key(0, pin=True, right_foot=HANG_R, left_foot=HANG_L)
    c.key(3, ride=0, right_foot=HANG_R, left_foot=HANG_L)
    c.key(9, "inout", ride=1, gaze=0, right_foot=TUCK[0], left_foot=TUCK[1])
    c.key(17, ride=1, gaze=0, right_foot=TUCK[0], left_foot=TUCK[1])
    c.key(23, "out", ride=0, gaze=1, right_foot=(1.2, 1.1, 0.6, -35), left_foot=(-1.0, -1.3, 0.5, 0))
    c.key(33, right_foot=(1.2, 1.0, 0.5, -35), left_foot=(-1.0, -1.2, 0.5, 0), head=(4, 0, 0))
    c.key(7, head=(6, 0, 0))
    c.hips_first = [(5, 0), (9, 64), (11, 112), (14, 84), (17, 14), (21, 0)]
    c.standing = True
    for name, f in (("windup", 7), ("spin", 8), ("trail_on", 9), ("hit1", 17), ("trail_off", 22), ("recover", 28)):
        c.mark(name, f)
    c.guard(42, "inout", right_foot=HANG_R, left_foot=HANG_L)
    return c


def air2():
    """Rockfall: opens wide, curls head over heels with the sword leading the wheel, then lands behind the shield driven
    down ahead of him with the sword slammed beside it."""
    c = Bearer("air2", 75)
    c.start_from(air1(), 22)
    # in the air there is no floor under the blade
    c.floor_from = 27
    c.edge = EDGE
    whirl(c, {
        3: (W(0, 428, 0.15), H(-60, 6, -68, 0, 0.5), S(58, 10, 60, 0, 0.15)),
        8: (W(-24, 376, 0.55, cz=0.3), H(-40, 78, -10, 114, 0.5), S(30, 50, 26, 30, 0.15)),
        12: (W(36, 360, 1.7), H(-6, 82, 0, 108, 0.55), S(-20, -10, 4, 0, -0.2)),
        16: (W(138, 360, 2.8, cz=-0.2), H(-8, 80, 0, 96, 0.65), S(-20, -14, 4, 0, -0.2)),
        20: (W(248, 360, 2.5, cz=-0.3), H(-10, 74, 0, 80, 0.65), S(-10, -16, 6, 0, -0.1)),
        24: (W(348, 360, 1.4, cz=-0.4), H(-26, 88, -6, 122, 0.55), S(30, -30, 24, -10, 0.3)),
        27: (W(374, 356, 0.4, cz=-0.6), H(-40, 56, -30, 80, 0.55), S(56, -20, 70, -10, 0.3)),
        30: (W(384, 350, -1.25, cz=-0.8), H(-58, -6, -56, -10, 0.7), S(72, -16, 86, 0, 0.45)),
        34: (W(388, 348, -1.55, cz=-0.85), H(-68, -10, -70, -10, 0.7), S(80, -18, 90, 0, 0.45)),
        40: (W(368, 354, -1.0, cz=-0.75), H(-56, 16, -60, 26, 0.6), S(66, 6, 80, 0, 0.3)),
        45: (W(378, 348, -1.2, cz=-0.75), H(-66, -2, -74, 2, 0.6), S(76, -8, 80, 0, 0.3)),
        50: (W(364, 340, -0.55, cz=-0.5), H(-44, -10, -44, 14, 0.4), S(56, 8, 56, 0, 0.3)),
        60: (W(368, 334, -0.6, cz=-0.4), H(-48, -26, -58, -4, 0.3), S(36, -14, 40, 0, 0.3))}, 3, 60)
    c.key(3, ride=0, gaze=1, right_foot=(1.2, 1.0, 0.5, -35), left_foot=(-1.0, -1.2, 0.5, 0))
    c.key(9, "out", ride=0, right_foot=(0.9, 0.7, 0.3, -20), left_foot=(-0.8, -0.8, 0.7, 0))
    c.key(14, "inout", ride=1, gaze=0, right_foot=TUCK[0], left_foot=TUCK[1])
    c.key(21, ride=1, gaze=0, right_foot=TUCK[0], left_foot=TUCK[1])
    c.key(26, "out", ride=0, gaze=1, right_foot=(1.2, 1.1, 0.5, -35), left_foot=(-1.1, -1.5, 0.5, 10))
    c.key(29, "in", ride=0, right_foot=(1.3, 1.2, 0, -40), left_foot=(-1.15, -1.6, 0, 20))
    c.key(48, right_foot=(1.3, 1.2, 0, -40), left_foot=(-1.15, -1.6, 0, 20), head=(-14, 0, 0))
    c.key(9, head=(-16, 0, 0))
    c.key(21, head=(20, 0, 0))
    c.key(31, "out", head=(-4, 0, 0))
    c.heave(52, 68, 0.1, 2)
    c.standing = True
    for name, f in (("windup", 8), ("spin", 11), ("trail_on", 12), ("hit1", 30), ("trail_off", 35), ("recover", 50)):
        c.mark(name, f)
    c.guard(75, "inout")
    return c


# ---------------------------------------------------------------- the kit's times
# The clips above are drawn on their own beat. The kit's times are also those of the old 15 joint clips, which the tests
# hold it to (tests/kits.spec), so each one is played on the kit's beat: (frame in the game, frame as drawn). The blow
# itself keeps its drawn speed, the wind-up and the way back give and take.
BEATS = {
    "m1_1": ((0, 0), (9, 14), (15, 20), (23, 27), (48, 56)),
    "m1_2": ((0, 0), (9, 10), (15, 16), (24, 24), (50, 52)),
    "m1_3": ((0, 0), (12, 13), (18, 19), (27, 28), (56, 58)),
    "m1_4": ((0, 0), (9, 10), (15, 16), (19, 20), (23, 26), (26, 32), (38, 42), (70, 72)),
    "m1_5": ((0, 0), (9, 11), (14, 20), (22, 28), (28, 34), (43, 46), (80, 84)),
    "air1": ((0, 0), (10, 11), (16, 17), (22, 22), (42, 42)),
}


def along(x, knots, to):
    """Piecewise straight through (game, drawn) pairs, to the side `to` (1: drawn from game, 0: back)."""
    for a, b in zip(knots, knots[1:]):
        if x <= b[1 - to]:
            return a[to] + (b[to] - a[to]) * (x - a[1 - to]) / (b[1 - to] - a[1 - to])
    return knots[-1][to]


class Timed(Bearer):
    def __init__(self, drawn, knots):
        Flow.__init__(self, drawn.name, WEAPON, knots[-1][0], STANCE, feel=drawn.feel, free=False)
        self.drawn, self.knots = drawn, knots
        self.marks = {n: round(along(f, knots, 0)) for n, f in drawn.marks.items()}
        self.first_blocks, self.seam = drawn.first_blocks, drawn.seam
        self.travels = [(along(a, knots, 0), along(b, knots, 0), d) for a, b, d in drawn.travels]
        self.standing = getattr(drawn, "standing", False)

    def sample(self, frame, resolved=True):
        return self.drawn.sample(along(frame, self.knots, 1), resolved)

    def moved(self, frame):
        return self.drawn.moved(along(frame, self.knots, 1))


def timed(name, make):
    return lambda: Timed(make(), BEATS[name]) if name in BEATS else make()


DRAWN = {"m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5, "air1": air1, "air2": air2}
COMBO = {n: timed(n, f) for n, f in DRAWN.items() if n.startswith("m1_")}
AIRS = {n: timed(n, DRAWN[n]) for n in ("air1", "air2")}
CLIPS = {**COMBO, "idle": idle, "walk": walk, **AIRS}
