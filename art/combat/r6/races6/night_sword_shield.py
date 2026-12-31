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
        6: (P(-58, 0, (3.3, 0.1, -0.3), -98, 8, side=-3, x=0.15, y=-0.55, z=0.25), S(30, -4, 26, 0, 0.3)),
        11: (P(-70, -10, (2.6, 2.0, 0.0), -88, 82, side=-4, x=0.15, y=-0.35, z=0.4), S(52, 6, 30, 0, 0.45)),
        15: (P(-66, -13, (2.0, 2.3, 0.3), -22, 138, side=-3, x=0.1, y=-0.4, z=0.4), S(56, 10, 34, 0, 0.45)),
        17: (P(-30, 0, (2.0, 2.3, -0.3), -26, 108, side=-1, x=0.05, y=-0.6, z=0.0), None),
        20: (L(2, 22, -34, 12, x=0, y=-0.95, z=-0.45), S(92, -8, 76, 0, 0.3)),
        23: (less(L(32, 30, 14, -12, bend=10, y=-1.1, z=-0.6), 8), S(108, -4, 96, 0, 0.5, 6)),
        26: (P(58, 33, (0.0, -0.45, -1.7), 82, -20, side=4, y=-1.18, z=-0.65), S(116, -4, 106, 0, 0.55, 9)),
        30: (P(66, 34, (-0.1, -0.5, -1.6), 108, -24, side=5, y=-1.15, z=-0.65), S(118, -6, 108, 0, 0.5, 10)),
        37: (P(60, 26, (0.0, -0.45, -1.6), 98, -18, side=3, y=-0.95, z=-0.55), S(96, -14, 88, 0, 0.3, 4)),
        52: (rest(), HOME_SHIELD)}, blows=(20,))
    c.key(10, head=(-6, 0, 0))
    c.key(22, "out", head=(12, 0, 0))
    c.key(33, head=(2, 0, 0))
    c.hips_first = [(10, 0), (16, 22), (20, 12), (25, 0)]
    c.step("left_foot", 11, 19, (-0.8, -2.3, 0, 0), 0.9)
    c.step("right_foot", 15, 23, (1.0, 0.6, 0, -30), 0.2)
    c.travel(13, 22, 2.2)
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
        5: (P(80, 18, (0.3, -0.7, -1.3), 76, -18, side=5, x=-0.1, y=-1.25, z=-0.6), S(112, -2, 104, 0, 0.55, 14)),
        10: (P(58, 8, (1.0, -0.5, -1.2), 40, -14, side=0, y=-0.9, z=-0.6), S(96, 24, 60, 0, 0.7, 30)),
        16: (P(-34, 14, (2.7, 0.3, 0.3), -118, 8, side=-4, y=-0.85, z=-0.7), S(-22, 34, -36, 0, 0.7, 62)),
        20: (P(-64, 14, (2.9, 0.4, 0.7), -152, 14, side=-6, y=-0.9, z=-0.75), S(-34, 30, -52, 0, 0.7, 62)),
        28: (P(-78, 16, (2.8, 0.1, 0.8), -168, 2, side=-6, y=-1.05, z=-0.75), S(-28, 22, -40, 0, 0.6, 50)),
        38: (P(-66, 10, (2.6, -0.3, 0.2), -140, -6, side=-3, y=-0.9, z=-0.8), S(6, -4, -4, 0, 0.3, 20)),
        45: (rest(), HOME_SHIELD)}, blows=(16,))
    c.key(12, head=(4, 0, 0))
    c.key(18, "out", head=(-4, 0, 0))
    c.step("right_foot", 7, 15, (0.85, -1.5, 0, -20), 0.6)
    c.step("left_foot", 20, 30, (-1.0, -0.2, 0, 10), 0.2)
    c.travel(9, 18, 2.0)
    c.heave(26, 42, 0.12, 2.5)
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
        7: (P(-90, -4, (2.9, 0.45, -0.1), -65, 6, side=0, x=0.25, y=-0.95, z=0.25), S(62, 2, 70, 0, 0.45)),
        12: (P(-100, -12, (3.0, 0.6, 0.4), -65, 7, side=2, x=0.3, y=-1.1, z=0.65), S(78, 6, 86, 0, 0.7)),
        15: (P(-78, 0, (2.8, 0.55, -0.3), -65, 4, x=0.15, y=-1.1, z=0.0), S(84, 4, 90, 0, 0.6)),
        19: (L(42, 30, -40, 2, bend=4, far=2.0, x=0, y=-1.2, z=-0.8), S(128, -34, 140, 0, 0.7, 0)),
        24: (L(58, 34, -39, 0, bend=4, far=2.0, y=-1.3, z=-0.9), S(136, -30, 150, 0, 0.7, -6)),
        33: (L(54, 30, -42, -3, bend=8, far=1.9, y=-1.22, z=-0.85), S(130, -34, 144, 0, 0.55, -4)),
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
        32: (L(8, 14, -46, 24, side=6, x=-0.1, y=-0.9, z=-0.8), S(104, -8, 100, 0, 0.6)),
        35: (L(38, 16, -8, 18, side=7, bend=10, x=-0.15, y=-1.0, z=-0.85), S(118, -6, 112, 0, 0.7, 8)),
        44: (P(70, 18, (-0.2, 0.3, -1.6), 98, 6, side=6, x=-0.2, y=-1.15, z=-0.85), S(126, -12, 118, 0, 0.6, 10)),
        56: (P(38, 16, (0.3, -0.3, -1.6), 56, -8, side=3, y=-0.95, z=-0.9), S(80, -18, 76, 0, 0.35)),
        64: (rest(), HOME_SHIELD)}, blows=(16, 32))
    c.key(10, head=(10, 0, 0))
    c.key(19, "out", head=(-12, 0, 0))
    c.key(33, "out", head=(6, 0, 0))
    c.key(48, head=(0, 0, 0))
    c.step("right_foot", 2, 9, (1.1, 0.8, 0, -50), 0.3)
    c.step("right_foot", 13, 21, (1.0, 0.4, 0, -40), 0.2)
    c.step("left_foot", 9, 16, (-0.8, -1.9, 0, 0), 0.4)
    c.step("right_foot", 24, 32, (0.9, -2.1, 0, -5), 0.8)
    c.step("left_foot", 27, 36, (-1.0, 0.6, 0, 35), 0.2)
    c.travel(10, 19, 2.4)
    c.travel(24, 34, 2.4)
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
    c.spin(11, 28, turns=-1, arm=-68, lift=4, air=2.7, feet=tuck, land=((1.15, 0.9, 0, -35), (-0.95, -1.5, 0, 10)))
    c.aloft = [(12, 31, [(14, (0.9, -0.3, 0.6, -10), (-0.8, 0.3, 0.5, 0)), (18, *tuck), (25, *tuck),
                         (27, (1.1, 0.7, 1.8, -30), (-0.9, -1.2, 1.8, 8)), (29, (1.1, 0.8, 1.6, -32), (-0.9, -1.3, 1.6, 8)),
                         (31, (1.15, 0.9, 0.7, -35), (-0.95, -1.5, 0.6, 10))])]
    c.step("left_foot", 14, 30, (-0.95, -1.5, 0, 10), 0.2)
    c.step("right_foot", 15, 31, (1.15, 0.9, 0, -35), 0.2)
    c.draw({
        0: ({}, None),
        7: (P(62, 30, (0.2, -0.5, -1.7), 74, -10, side=4, x=-0.15, y=-1.45, z=-0.9), S(96, -16, 90, 0, 0.3)),
        12: (P(20, 4, (2.6, 0.5, -0.6), -48, 6, y=-0.5, z=-0.8), S(70, 14, 60, 0, 0.6)),
        22: (P(30, -8, (2.4, 0.9, -0.6), -35, 10, side=0, x=0, y=-0.2, z=-0.9), S(112, 22, 90, 0, 0.7)),
        29: (P(56, 16, (0.3, -0.2, -1.8), 74, 0, y=-0.95, z=-1.1), S(60, 30, 46, 0, 0.6)),
        34: (L(-8, 34, -34, -17, bend=4, far=2.0, side=-4, x=0, y=-1.4, z=-1.2), S(40, 74, 30, 40, 0.6)),
        38: (L(-40, 30, -76, -19, bend=4, far=2.0, side=-6, y=-1.5, z=-1.2), S(28, 84, 24, 56, 0.7)),
        45: (L(-46, 23, -84, -9, bend=5, far=2.0, side=-3, y=-1.2, z=-1.15), S(30, 86, 26, 60, 0.7)),
        53: (L(-52, 31, -96, -18, bend=10, far=1.85, side=-7, y=-1.62, z=-1.15), S(22, 72, 18, 42, 0.55)),
        64: (P(-44, 16, (2.4, -0.4, -0.4), -86, -12, y=-1.0, z=-0.6), S(18, 16, 26, 10, 0.3)),
        75: (rest(), HOME_SHIELD)}, blows=(34,))
    c.arch = [(0, 0), (11, 0), (18, -16), (25, -10), (31, 0), (84, 0)]
    c.key(8, head=(14, 0, 0))
    c.key(20, head=(-6, 0, 0))
    c.key(35, "out", head=(14, 0, 0))
    c.key(55, head=(2, 0, 0))
    c.travel(12, 28, 2.4)
    c.travel(28, 36, 1.8)
    c.heave(48, 70, 0.14, 3)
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
        11: (W(-18, 30, 0.55, roll=-8), H(-128, 14, -135, -4, 0.6), S(-36, -4, -16, 0, -0.2)),
        14: (W(-24, 215, 0.75, roll=-12), H(-112, 18, -118, -6, 0.7), S(-40, -4, -20, 0, -0.2)),
        17: (W(-14, 364, 0.6, roll=-6), H(-46, 10, -44, -12, 0.7), S(30, -2, 44, 0, 0.2)),
        20: (W(4, 410, 0.3), H(8, -8, 16, -20, 0.6), S(96, 16, 90, 0, 0.7)),
        26: (W(8, 428, 0.0), H(32, -16, 46, -18, 0.4), S(112, 20, 102, 0, 0.7)),
        34: (W(2, 392, -0.2), H(-20, -26, -20, -14, 0.2), S(50, -6, 56, 0, 0.3))}, 3, 34)
    c.key(0, pin=True, right_foot=HANG_R, left_foot=HANG_L)
    c.key(3, ride=0, right_foot=HANG_R, left_foot=HANG_L)
    c.key(9, "inout", ride=1, gaze=0, right_foot=TUCK[0], left_foot=TUCK[1])
    c.key(17, ride=1, gaze=0, right_foot=TUCK[0], left_foot=TUCK[1])
    c.key(23, "out", ride=0, gaze=1, right_foot=(1.2, 1.1, 0.6, -35), left_foot=(-1.0, -1.3, 0.5, 0))
    c.key(33, right_foot=(1.2, 1.0, 0.5, -35), left_foot=(-1.0, -1.2, 0.5, 0), head=(4, 0, 0))
    c.key(7, head=(6, 0, 0))
    c.hips_first = [(7, 0), (11, 30), (14, 24), (17, 4), (21, 0)]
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
        3: (W(0, 428, 0.15), H(-30, 6, -40, 0, 0.4), S(80, 14, 76, 0, 0.6)),
        8: (W(-24, 376, 0.55, cz=0.3), H(-40, 78, -10, 114, 0.5), S(30, 50, 26, 30, 0.3)),
        12: (W(36, 360, 1.7), H(-6, 82, 0, 108, 0.55), S(-20, -10, 4, 0, -0.2)),
        16: (W(138, 360, 2.8, cz=-0.2), H(-8, 80, 0, 96, 0.65), S(-20, -14, 4, 0, -0.2)),
        20: (W(248, 360, 2.5, cz=-0.3), H(-10, 74, 0, 80, 0.65), S(-10, -16, 6, 0, -0.1)),
        24: (W(348, 360, 1.4, cz=-0.4), H(-26, 88, -6, 122, 0.55), S(30, -30, 24, -10, 0.4)),
        27: (W(378, 356, 0.4, cz=-0.6), H(-30, 60, -12, 96, 0.55), S(44, -40, 34, -20, 0.6)),
        30: (W(402, 348, -1.35, cz=-0.95), H(-34, 4, -30, 3, 0.7), S(56, -30, 44, -14, 0.7)),
        35: (W(414, 344, -1.75, cz=-1.0), H(-46, 0, -46, 6, 0.7), S(66, -24, 52, -8, 0.7)),
        41: (W(390, 348, -1.25, cz=-0.9), H(-52, 10, -58, 12, 0.6), S(58, -16, 44, 0, 0.6)),
        49: (W(404, 343, -1.55, cz=-0.95), H(-56, -6, -66, 0, 0.65), S(70, -26, 56, -8, 0.6)),
        60: (W(372, 336, -0.75, cz=-0.4), H(-48, -26, -58, -4, 0.3), S(30, -18, 34, 0, 0.3))}, 3, 60)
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
    c.heave(36, 58, 0.14, 2.5)
    c.standing = True
    for name, f in (("windup", 8), ("spin", 11), ("trail_on", 12), ("hit1", 30), ("trail_off", 35), ("recover", 50)):
        c.mark(name, f)
    c.guard(75, "inout")
    return c


COMBO = {"m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
AIRS = {"air1": air1, "air2": air2}
CLIPS = {**COMBO, "idle": idle, "walk": walk, **AIRS}
