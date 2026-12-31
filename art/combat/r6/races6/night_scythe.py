"""Noxling's two handed scythe: ready stance, idle, walk, the five hit combo and the two air blows (night 2026-12-31).

    cd art/combat/r6
    /mnt/e/tools/fae-py/bin/python3 -B flow_gate.py check --module races6/night_scythe.py
    /mnt/e/tools/fae-py/bin/python3 -B races6/night_scythe_export.py

One idea a hit: the flat reap, the rip out of the ground, the thrown chop and yank, the double turn, the leap and burial.
The reference is docs/combat/motion/scythe.md. The weapon is drawn and measured as art/weapons/night_great.py builds it.
STANCE is also what night_scythe_finish.py starts and ends in.
"""
import os
import sys
from math import sin, cos, radians, degrees, asin, atan2, tau, pi, sqrt, tan

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import moves6 as M
import draw6 as D
import body6 as B
import rigmath as R
from clip6 import Six, fist
import flow6
from flow6 import Flow
from heavy6 import smooth, way
from noxling_home import least_roll as one_edge_roll
from rigmath import add, sub, mul, dot, size, unit, clamp

GRIP = 1.1
# the new scythe seen from the fist: blade points (y, z), the haft's two ends
EDGE_LINE = ((0.0, -5.5), (-1.2, -5.55), (-2.3, -5.4), (-3.1, -5.05), (-3.65, -4.55), (-4.2, -3.55))
M.TIPS["scythe"] = 5.6
if not getattr(D, "_nox_big", False):
    dark, steel, gold = (46, 40, 52), (190, 196, 214), (170, 140, 80)
    pieces = [((.3, .3, 8.0), (0, 0, -1.6), dark), ((.45, .55, .7), (0, 0, -5.35), gold)]
    for (y0, z0), (y1, z1), wide in zip(EDGE_LINE, EDGE_LINE[1:], (.95, .85, .65, .45, .25)):
        for k in range(4):
            x = (k + 0.5) / 4
            y, z = y0 + (y1 - y0) * x, z0 + (z1 - z0) * x
            pieces.append(((.16, max(.34, abs(y1 - y0) / 4 + .12), wide), (0, y, z), steel))
    D.WEAPONS["scythe"] = pieces
    D._nox_big = True

SR, SL = (1.5, B.SHOULDER, 0), (-1.5, B.SHOULDER, 0)
FLOOR = -2.9
# every point of the weapon that may not go into the floor
LOW = [(0, y, z) for y, z in EDGE_LINE] + [(0, 0, 2.4), (0, 0, -5.7)]


def _rest():
    """At ease: the right hand on the haft with the butt up behind the shoulder, the blade asleep on the floor to the
    right of the right foot, the free claw hanging."""
    aim, edge = way(-52, -18), (0.62, 0.0, -0.78)
    hips = (0.08, -0.34, 0.05, -5, -20, -4)
    torso = R.motion(hips)
    at = torso.point((1.75, -0.45, -0.85))
    return {"hips": hips, "right": torso.inv() * R.grasp(at, aim, edge), "head": (4, 8, 0), "grip": 0, "grip_at": GRIP,
            "left": fist("left", (-0.28, -0.95, -0.12), (0.1, 0.3, -1)),
            "right_foot": (0.95, 0.5, 0, -34), "left_foot": (-0.7, -0.75, 0, 8)}


STANCE = _rest()


# ---------------------------------------------------------------- rows
def body(yaw, lean, side=0):
    return R.motion((0, 0, 0, *(degrees(a) for a in R.to_euler(
        R.rx(-radians(lean)) * R.rz(radians(side)) * R.ry(radians(yaw))))))


def reach_row(torso, yaw, arm):
    d = torso.turn(unit(arm))
    az, el = degrees(atan2(-d[0], -d[2])), degrees(asin(clamp(d[1], -1, 1)))
    return dict(arm=(az - yaw + 180) % 360 - 180, lift=el, slide=size(arm) - B.REACH, inn=0)


def P(yaw, lean, side=0, hand=(0.1, -0.2, -1.4), **rest):
    """A row with the right fist at `hand`, seen by the torso (+x his right, -z ahead of the chest)."""
    return dict(yaw=yaw, lean=lean, side=side, **reach_row(body(yaw, lean, side), yaw, sub(hand, SR)), **rest)


def L(yaw, lean, az, el, side=0, bend=8, far=1.95, **rest):
    """A contact row: shoulder, right arm and haft one line, the blade pointing az, el."""
    torso = body(yaw, lean, side)
    d = torso.back(way(az, el))
    side_way = unit(sub((-1, 0, 0), mul(d, -d[0])))
    arm = add(mul(d, cos(radians(bend))), mul(side_way, sin(radians(bend))))
    return dict(yaw=yaw, lean=lean, side=side, blade=az, tilt=el,
                **reach_row(torso, yaw, mul(arm, far)), **rest)


def free(arm, lift, slide=0.3, aim=None, tilt=0):
    """The left claw: flung arm degrees round from where the chest looks (+ his left), lift up."""
    return dict(larm=arm, llift=lift, lslide=slide, lblade=aim if aim is not None else arm, ltilt=tilt)


def ball(p, middle, radius):
    d = sub(p, middle)
    far = size(d)
    return p if far <= radius else add(middle, mul(d, radius / far))


class Reap(Flow):
    """A Flow for one edged blade: the edge leads and is never taken for the back, both fists are pulled onto the haft,
    no point of the blade goes under the floor, the haft runs out through the fist at full reach (stretch), and the body
    heaves in the holds."""

    def __init__(self, name, length, feel="heavy"):
        super().__init__(name, "scythe", length, STANCE, feel=feel, free=False)
        self.heaves, self.slides, self.floor, self.handed, self.flying = [], [], (0, length), 0.0, []
        self.creep, self.lead = 0.15, (4.5, 1.2)

    def guard(self, frame, ease=None, turns=0, **changes):
        self.edge = None
        super().guard(frame, ease, turns, **changes)
        if frame == 0:
            self.edge = mul(self.sample(0)["right"].y, -1)
        return self

    def start_from(self, other, frame, **more):
        super().start_from(other, frame, **more)
        self.edge = mul(other.sample(frame)["right"].y, -1)
        self.handed = other.out(frame)
        return self

    def out(self, f):
        """Studs the haft stands out of the fist, with what the hit before handed over."""
        own = smooth(self.slides, f) if self.slides else 0
        return own + self.handed * max(0.0, 1 - f / 10)

    def sweep(self, rows, edges=None, ledges=None, blows=()):
        plain = flow6.least_roll
        if self.edge is None:
            self.edge = mul(self.sample(min(rows))["right"].y, -1)
        first = min(rows)
        edges = {first: self.edge, **(edges or {})}
        flow6.least_roll = one_edge_roll
        try:
            return super().sweep(rows, edges, ledges, blows)
        finally:
            flow6.least_roll = plain

    def heave(self, start, end, sink=0.2, back=4):
        self.heaves.append((start, end, sink, back))
        self.made = None
        return self

    def split(self, start, end, right, left):
        """Legs flung apart in the air (step and travel write the feet themselves, so this goes on top)."""
        self.flying.append((start, end, right, left))
        self.made = None
        return self

    def stretch(self, *keys):
        """(frame, studs): the haft runs out through the fist, the blade reaches that much further."""
        self.slides += keys
        self.slides.sort()
        self.made = None
        return self

    def sample(self, frame, resolved=True):
        pose = super().sample(frame, resolved)
        if not resolved:
            return pose
        torso = R.motion(pose["hips"])
        for a, b, right, left in self.flying:
            if a < frame < b:
                w = smooth([(a, 0), (a + 6, 1), (b - 6, 1), (b, 0)], frame)
                for name, spec in (("right_foot", right), ("left_foot", left)):
                    was = tuple(pose[name]) + (0,) * (5 - len(pose[name]))
                    pose[name] = tuple(p + (q - p) * w for p, q in zip(was, (*spec, 0, 0, 0, 0, 0)[:5]))
                pose["ride"] = max(pose["ride"], w)
        for a, b, sink, back in self.heaves:
            if a < frame < b:
                w = smooth([(a, 0), (a + 8, 1), (b - 8, 1), (b, 0)], frame)
                t = tau * (frame - a) / 24
                h = pose["hips"]
                pose["hips"] = (h[0], h[1] - w * (sink + 0.11 * sin(t)), h[2], h[3] - w * 1.6 * back * sin(t - 0.9),
                                h[4] + w * back * sin(t / 2), h[5])
                new = R.motion(pose["hips"])
                for name in ("right", "left"):
                    pose[name] = new * (torso.inv() * pose[name])
                torso = new
        if self.floor[0] <= frame <= self.floor[1]:
            out = self.out(frame)
            for _ in range(3):
                r = pose["right"]
                low, q = min((r.point((q[0], q[1], q[2] - out))[1], q) for q in LOW)
                if low >= FLOOR:
                    break
                d = unit(sub(r.point((q[0], q[1], q[2] - out)), r.p))
                far = size((q[0], q[1], q[2] - out))
                y = clamp(d[1] + (FLOOR - low) / far, -0.99, 0.99)
                flat = unit((d[0], 0, d[2]))
                k = sqrt(1 - y * y)
                pose["right"] = (B.carried(d, (flat[0] * k, y, flat[2] * k)) * r.rot()).at(r.p)
        g = pose["grip"]
        if g > 0:
            loc = torso.inv() * pose["right"]
            at = pose["grip_at"]
            while True:
                # where one square arm cannot get there, the left fist comes up the haft towards the right one
                other = sub(SL, mul(loc.z, at))
                p = loc.p
                for _ in range(16):
                    p = ball(ball(p, SR, 2.02), other, 1.93)
                if at <= 0.25 or size(sub(p, other)) <= 1.95 and size(sub(p, SR)) <= 2.1:
                    break
                at -= 0.1
            pose["grip_at"] = at
            if abs(p[0]) < 1.1 and -1.1 < p[1] < 1.1 and p[2] > -0.8:
                p = (p[0], p[1], p[2] + (-0.8 - p[2]))
            pose["right"] = torso * loc.at(add(mul(loc.p, 1 - g), mul(p, g)))
        return pose

    def frames(self):
        if getattr(self, "made", None):
            return self.made
        made = super().frames()
        # the haft stands out of both fists by the same amount, so the left one holds it that much further down
        for f, parts in enumerate(made):
            parts["grip_at"] += self.out(f) if self.out(f) > 0.01 else 0
        return made

    def _solve(self, pose, done):
        parts, miss = super()._solve(pose, done)
        if self.slides or self.handed:
            out = self.out(len(done))
            if out > 0.01:
                cf = parts["RW"]
                parts["RW"] = cf.at(add(cf.p, mul(cf.z, -out)))
        return parts, miss


def feet(c, frame, right=None, left=None, ease=None):
    got = {}
    if right:
        got["right_foot"] = right
    if left:
        got["left_foot"] = left
    c.key(frame, ease, **got)


def done(c, recover, cancel, on, off):
    c.mark("trail_on", on)
    c.mark("trail_off", off)
    c.mark("recover", recover)
    c.mark("cancel", cancel)


# ---------------------------------------------------------------- at ease and on the way
def idle():
    """He hangs on nothing: the body sinks and drifts, the blade stays asleep where it lies."""
    n = 192
    c = Six("noxling_idle", "scythe", n, STANCE, loop=True)
    home = STANCE["hips"]
    base = R.motion(home) * STANCE["right"]
    for f in range(0, n + 1, 3):
        a = tau * f / n
        breath, late, shift = sin(2 * a), sin(2 * a - 0.9), sin(a)
        hips = (home[0] + 0.12 * shift, home[1] + 0.09 * breath, home[2], home[3] + 2.4 * breath,
                home[4] + 4 * sin(a - 0.5), home[5] + 2.5 * shift)
        torso = R.motion(hips)
        hand = base.at(add(base.p, (0.1 * shift, 0.07 * late, 0.03 * sin(a))))
        hand = (B.carried(mul(base.z, -1), add(mul(base.z, -1), (0.015 * late, 0.035 * late, 0))) * hand.rot()).at(hand.p)
        c.key(f, "linear", hips=hips, right=torso.inv() * hand, grip=0, grip_at=GRIP,
              head=(4 - 3 * breath, 8 + 7 * sin(a + 0.6), 0), right_foot=STANCE["right_foot"],
              left_foot=STANCE["left_foot"],
              left=fist("left", (-0.28 - 0.06 * late, -0.95, -0.12 - 0.06 * sin(a)), (0.1, 0.3, -1)))
    return c


def walk():
    """The drag: the haft low at his right hip, the long blade skating behind him and hopping at every footfall, the free
    claw swinging against it."""
    n = 36
    c = M.stride("noxling_walk", n, dict(
        weapon="scythe", home=STANCE, free=0.55, duty=0.38, front=-1.35, back=1.45, heel=0.75, lift=0.55, wide=0.45,
        high=-0.34, bounce=0.16, sway=0.12, lean=13, nod=2.5, twist=10, turn=-6, roll=3.5, look=6))
    edge = (0.75, 0.65, 0.1)
    for f in range(n + 1):
        a = tau * f / n
        sink = cos(2 * (a - pi * 0.38) - 1.2)
        hips = c.sample(f)["hips"]
        torso = R.motion(hips)
        hand = torso.point((1.85, -0.65 - 0.14 * sink, 0.05 - 0.3 * sin(a - 0.4)))
        aim = way(-158 + 7 * sin(a - 0.7), -15 - 4 * sink)
        c.key(f, "linear", right=torso.inv() * R.grasp(hand, aim, edge))
    return c


# ---------------------------------------------------------------- the combo
def m1_1():
    """Beckon. Wound up until the blade stands out behind his left shoulder, then one flat reap through 340 degrees, the
    left claw letting go so the right arm and the haft make one line."""
    c = Reap("noxling_m1_1", 80)
    c.guard(0)
    c.hands(11, True, at=GRIP, over=8)
    c.hands(17, True, at=GRIP)
    c.hands(21, False, over=3)
    c.sweep({
        0: {},
        7: P(-52, 10, -6, (0.7, -0.5, -1.1), y=-0.9, z=0.15, x=0.15, blade=-118, tilt=2, **free(20, -30)),
        16: P(-102, -2, -12, (1.25, 0.15, -0.7), y=-1.25, z=0.55, x=0.3, blade=-188, tilt=20, **free(35, -20)),
        20: P(-106, -4, -12, (1.3, 0.2, -0.65), y=-1.35, z=0.55, x=0.3, blade=-199, tilt=21, **free(40, -18)),
        26: L(8, 24, -46, -3, x=0, y=-1.25, z=-0.95, **free(120, 5, 0.6)),
        31: L(78, 27, 66, -3, side=6, y=-1.35, z=-1.15, **free(168, 14, 0.6)),
        37: L(106, 28, 138, 5, side=10, bend=14, x=-0.2, y=-1.4, z=-1.15, **free(150, 6, 0.5)),
        46: P(108, 25, 10, (-0.45, -0.35, -1.5), x=-0.2, y=-1.3, z=-1.05, blade=154, tilt=2, **free(105, -24)),
        55: P(104, 29, 9, (-0.5, -0.45, -1.45), y=-1.48, z=-1.05, blade=157, tilt=-2, **free(80, -35)),
    }, edges={26: (-0.75, 0.65, -0.1), 31: (-0.3, 0.75, 0.6)}, blows=(26,))
    c.stretch((0, 0), (20, 0), (26, 0.9), (37, 0.8), (50, 0), (80, 0))
    c.key(19, head=(-4, 0, 0))
    c.key(28, "out", head=(10, 0, 0))
    c.key(55, head=(4, 0, 0))
    c.mark("windup", 14)
    c.step("left_foot", 5, 14, (-0.9, 0.3, 0, 20), 0.35)
    c.step("right_foot", 18, 28, (1.05, -2.3, 0, 15), 0.85)
    c.travel(19, 29, 3.0)
    done(c, 54, 45, 20, 36)
    c.guard(80, "inout")
    c.heave(46, 74, 0.14, 3)
    return c


def m1_2():
    """Exhume. He folds over the point, scrapes it round the floor from behind his left heel and tears it up out of the
    ground into the sky on his right, coming off his back toes."""
    c = Reap("noxling_m1_2", 80)
    c.start_from(m1_1(), 45)
    c.hands(6, True, at=GRIP, over=6)
    c.hands(25, True, at=GRIP)
    c.hands(31, False, over=5)
    c.sweep({
        0: {},
        8: P(112, 40, 14, (-0.55, -0.85, -1.15), x=-0.35, y=-1.85, z=-0.75, blade=168, tilt=-24),
        16: P(98, 44, 10, (-0.4, -0.95, -1.25), x=-0.3, y=-1.95, z=-0.7, blade=137, tilt=-33),
        21: P(48, 34, 4, (0.0, -0.7, -1.8), y=-1.6, z=-0.9, blade=52, tilt=-29),
        25: L(-14, 8, -32, 17, x=0, y=-0.9, z=-1.3),
        30: P(-74, -12, -10, (0.7, 0.8, -1.3), x=0.25, y=-0.2, z=-1.35, blade=-90, tilt=55, **free(140, -15)),
        37: P(-94, -24, -14, (0.75, 1.6, -0.7), x=0.3, y=0.22, z=-1.2, blade=-132, tilt=68, **free(190, -12, 0.6)),
        46: P(-100, -20, -13, (0.7, 1.7, -0.55), x=0.3, y=0.08, z=-1.15, blade=-150, tilt=62, **free(192, -24, 0.5)),
        56: P(-90, -12, -10, (0.65, 1.3, -0.8), y=-0.35, z=-1.05, blade=-140, tilt=58, **free(130, -30)),
    }, edges={9: (-0.5, 0.05, -0.85), 15: (-0.6, 0.05, -0.8), 38: (-1, -0.35, 0), 46: (-1, -0.4, 0), 56: (-1, -0.4, 0)}, blows=(25,))
    c.stretch((0, 0), (18, 0), (25, 0.7), (36, 1.1), (50, 0.2), (80, 0))
    c.key(14, head=(16, 0, 0))
    c.key(33, "out", head=(-16, 0, 0))
    c.mark("windup", 14)
    c.step("left_foot", 17, 26, (-0.95, -2.25, 0, -18), 0.7)
    c.step("right_foot", 29, 37, (1.1, 0.35, 0.45, -55), 0.55)
    c.travel(18, 28, 2.8)
    done(c, 55, 45, 18, 34)
    c.guard(80, "inout")
    c.heave(46, 74, 0.12, 3)
    return c


def m1_3():
    """Harrow. One hand cocks it behind him while the claw points at the man, a hop, the point is thrown down as far as
    arm and haft go, he hangs on it folded, and throws himself back to drag it home through him."""
    c = Reap("noxling_m1_3", 104)
    c.lead = (5, 1.2)
    c.start_from(m1_2(), 45)
    c.hands(8, False, over=6)
    c.hands(34, False)
    c.hands(50, True, at=GRIP, over=4)
    c.sweep({
        0: {},
        11: P(-82, -18, -6, (1.1, 1.55, -0.2), x=0.1, y=-0.75, z=-0.1, blade=-182, tilt=52, **free(62, 10, 0.55)),
        19: P(-64, -30, 0, (0.8, 2.0, 0.15), x=0, y=0.55, z=0.25, **over_top(-6, 158), **free(30, 26, 0.65)),
        25: P(-52, -28, 0, (0.7, 2.05, 0.1), y=0.7, z=0.0, **over_top(-14, 150), **free(34, 24, 0.65)),
        30: L(-34, 44, -40, -24, bend=4, far=2.05, x=0, y=-1.45, z=-1.6, **free(150, 20, 0.5)),
        39: L(-32, 49, -38, -24, bend=4, far=2.05, y=-1.65, z=-1.6, **free(158, 8, 0.4)),
        44: L(-36, 40, -6, -26, bend=10, y=-1.55, z=-1.25, **free(80, -20)),
        47: dict(blade=14),
        50: L(20, -14, 44, -20, bend=30, far=1.6, y=-0.95, z=0.35, **free(60, -30)),
        55: P(64, -20, -8, (0.2, -0.6, -0.9), x=-0.1, y=-0.95, z=0.8, blade=86, tilt=-18),
        66: P(96, -6, -6, (-0.35, -0.6, -1.0), x=-0.15, y=-1.3, z=0.65, blade=132, tilt=1),
        78: P(104, 0, -4, (-0.45, -0.55, -1.05), y=-1.35, z=0.55, blade=150, tilt=4),
    }, edges={31: (0.85, -0.5, 0), 40: (0.85, -0.5, 0), 47: (0, 1, 0), 50: (0, 1, 0), 62: (0, 1, 0), 66: (0, 1, 0), 78: (0, 1, 0)}, blows=(30, 50))
    c.stretch((0, 0), (24, 0), (30, 1.3), (44, 1.1), (50, 0.2), (58, 0), (104, 0))
    c.key(10, head=(-8, 0, 0))
    c.key(33, "out", head=(14, 0, 0))
    c.key(52, "out", head=(-14, 0, 0))
    c.key(66, head=(4, 0, 0))
    c.mark("windup", 18)
    c.mark("bite", 30)
    c.step("right_foot", 3, 10, (1.0, 0.7, 0, -50), 0.3)
    c.step("left_foot", 17, 29, (-1.05, -2.2, 0, -5), 1.3)
    c.step("right_foot", 19, 31, (1.1, 0.55, 0, -40), 1.1)
    c.step("left_foot", 47, 54, (-0.95, -0.6, 0, 20), 0.6)
    c.step("right_foot", 50, 58, (1.0, 1.7, 0, -35), 0.5)
    c.travel(20, 31, 3.2)
    c.travel(45, 55, -1.4)
    done(c, 80, 66, 24, 57)
    c.guard(104, "inout")
    c.heave(32, 44, 0.08, 2)
    c.heave(62, 96, 0.14, 3)
    return c


def over_top(az, el):
    """blade and tilt for a blade that has gone over the top: el past 90 is behind him."""
    return dict(blade=-180 + az, tilt=180 - el)


def m1_4():
    """Widow's Turn. Two whole turns to the right: the first skims his ankles, the second comes round at the chest with
    him laid out behind it and the claw thrown the other way."""
    c = Reap("noxling_m1_4", 100)
    c.lead = (5.5, 2.2)
    c.start_from(m1_3(), 66)
    c.hands(10, True, at=GRIP, over=8)
    c.hands(16, True, at=GRIP)
    c.hands(22, False)
    c.sweep({
        0: {},
        12: P(122, 26, 6, (-0.55, -0.7, -1.0), x=-0.2, y=-1.75, z=0.2, blade=178, tilt=-12, **free(40, -20)),
        18: P(96, 24, 0, (0.4, -0.5, -1.7), y=-1.75, z=-0.3, blade=104, tilt=-18, **free(110, -5, 0.5)),
        24: L(-6, 26, -30, -22, y=-1.8, z=-0.8, x=0, **free(165, 8, 0.6)),
        31: L(-178, 8, -212, 0, y=-0.7, z=-0.9, **free(180, 16, 0.7)),
        38: L(-350, 27, -392, 5, side=-8, bend=4, far=2.05, y=-1.15, z=-1.1, **free(155, 20, 0.7)),
        45: L(-450, 20, -500, 10, side=-6, y=-1.2, z=-1.05, **free(130, 5, 0.6)),
        54: P(-478, 16, -4, (0.8, -0.1, -1.4), y=-1.4, z=-1.0, blade=-556, tilt=8, **free(70, -20)),
        68: P(-486, 24, -2, (0.75, -0.3, -1.35), y=-1.6, z=-0.95, blade=-572, tilt=2, **free(55, -30)),
    }, blows=(38,))
    c.stretch((0, 0), (17, 0), (24, 0.8), (31, 0.6), (38, 1.3), (50, 0.9), (60, 0), (100, 0))
    c.mark("windup", 14)
    c.step("right_foot", 3, 11, (0.9, -0.8, 0, 15), 0.45)
    c.step("left_foot", 13, 22, (-0.95, -1.4, 0, 30), 0.5)
    c.key(23, ride=0, gaze=1)
    c.key(29, "inout", ride=1, gaze=0)
    c.key(33, ride=1, gaze=0)
    c.step("right_foot", 23, 39, (1.05, -2.4, 0, 5), 1.5)
    c.step("left_foot", 27, 43, (-1.15, 0.65, 0, 45), 1.3)
    c.key(40, "inout", ride=0, gaze=1)
    c.travel(16, 26, 1.6)
    c.travel(30, 40, 2.4)
    done(c, 74, 60, 16, 48)
    c.guard(100, "inout", turns=-1)
    c.heave(56, 90, 0.16, 3)
    return c


def m1_5():
    """Last Rites. He curls round the haft until there is almost nothing of him, bursts into the air opened wide with the
    scythe hanging down his back, and buries all of it in one spot. Then he rips it out over his shoulder."""
    c = Reap("noxling_m1_5", 126)
    c.start_from(m1_4(), 60)
    c.hands(10, True, at=GRIP, over=8)
    c.sweep({
        0: {},
        11: P(-30, 46, 6, (1.15, -0.55, -0.85), x=0.1, y=-1.95, z=-0.5, blade=-150, tilt=0),
        20: P(-26, 52, 6, (1.15, -0.6, -0.8), y=-2.1, z=-0.4, blade=-158, tilt=3),
        29: P(-20, 2, 0, (0.45, 1.3, -1.2), x=0, y=0.7, z=-0.6, blade=-150, tilt=38),
        35: P(-52, -34, 0, (0.5, 2.0, -0.2), y=2.5, z=-0.4, **over_top(-12, 128)),
        40: P(-60, -40, 0, (0.15, 2.0, 0.1), y=2.8, z=-0.6, **over_top(-20, 176)),
        43: P(-48, 6, 0, (0.1, 1.9, -0.9), y=1.3, z=-1.1, **over_top(-28, 92)),
        46: L(-34, 42, -44, -26, bend=14, far=1.7, x=0, y=-1.35, z=-1.3),
        52: L(-30, 54, -44, -26, bend=14, far=1.7, y=-1.75, z=-1.3),
        61: L(-44, 36, -44, -26, bend=18, far=1.7, y=-1.25, z=-1.2),
        73: L(-28, 50, -44, -26, bend=14, far=1.7, y=-1.65, z=-1.3),
        86: P(-66, 2, -4, (0.8, 0.3, -1.1), y=-1.0, z=-0.7, blade=-60, tilt=30),
        96: P(-86, -16, -8, (0.9, 1.3, -0.4), y=-0.45, z=-0.4, blade=-150, tilt=54),
        106: P(-60, -6, -6, (1.3, 0.3, -0.8), y=-0.6, z=-0.3, blade=-140, tilt=22),
        116: {k: v for k, v in flow6.fields(c._home()).items() if k in flow6.BODY + flow6.RIGHT},
    }, edges={11: (1, 0.1, 0), 20: (1, 0.1, 0), 47: (0.85, -0.5, 0), 62: (0.85, -0.5, 0), 74: (0.85, -0.5, 0)}, blows=(46,))
    c.stretch((0, 0), (38, 0), (46, 1.4), (74, 1.2), (88, 0), (126, 0))
    c.key(12, head=(22, 0, 0))
    c.key(20, head=(26, 0, 0))
    c.key(34, "out", head=(-18, 0, 0))
    c.key(50, "out", head=(12, 0, 0))
    c.key(84, head=(6, 0, 0))
    c.mark("windup", 16)
    c.step("left_foot", 3, 12, (-0.75, -0.9, 0, 5), 0.3)
    c.step("right_foot", 6, 14, (0.8, 0.1, 0, -20), 0.3)
    c.key(23, ride=0, gaze=1)
    c.key(30, "out", ride=1, gaze=0)
    c.key(40, ride=1, gaze=0)
    c.step("right_foot", 24, 45, (1.2, -2.5, 0, 0), 2.2)
    c.step("left_foot", 24, 46, (-1.2, 1.3, 0, 35), 3.0)
    c.key(45, "inout", ride=0, gaze=1)
    c.travel(33, 47, 4.4)
    c.split(25, 45, (1.5, -1.7, 1.1, 0), (-1.4, 1.8, 1.0, 0))
    done(c, 96, 71, 36, 52)
    c.guard(126, "inout")
    c.heave(52, 84, 0.08, 3)
    return c


# ---------------------------------------------------------------- the air
AIR = ("pitch", "yaw", "roll", "cx", "cy", "cz", "arm", "lift", "slide", "baz", "bel", "inn", "larm", "llift")


def whirl(c, rows, first, last, edge_roll=True):
    """The middle of the torso is placed (cx, cy, cz); arm, lift, baz, bel and the claw (larm, llift) are seen by the
    torso, so they go round with it however it turns. bel over 90 leans over backwards."""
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
        hand = add(torso.point(SR), mul(torso.turn(unit(add(way(v["arm"], v["lift"]), (-tan(radians(v["inn"])), 0, 0)))),
                                        B.REACH + v["slide"]))
        claw = add(torso.point(SL), mul(torso.turn(way(v["larm"], v["llift"])), B.REACH + 0.4))
        path.append((f, hips, torso, hand, aim, claw, torso.turn(way(v["larm"], v["llift"]))))
    go = []
    for i, p in enumerate(path):
        a, b = path[max(0, i - 1)][4], path[min(len(path) - 1, i + 1)][4]
        go.append((p[0], p[4], tuple((y - x) / 2 for x, y in zip(a, b))))
    edges = one_edge_roll(go, {first: c.edge} if c.edge else None, c.edge)
    for (f, hips, torso, hand, aim, claw, reach), e in zip(path, edges):
        c.key(f, "linear", hips=hips, right=torso.inv() * R.grasp(hand, aim, e),
              left=torso.inv() * R.grasp(claw, reach, torso.turn((0, -1, 0))))
    c.edge = edges[-1]


def air1():
    """Hanging Moon. Knees drawn up, the scythe out at the full length of one arm, two whole turns with him lying over,
    so the ring it draws tips like a moon."""
    c = Reap("noxling_air1", 57)
    c.floor = (50, 57)
    c.guard(0)
    whirl(c, {
        2: dict(pitch=4, yaw=-30, roll=2, cx=0, cy=-0.3, cz=0, arm=-20, lift=-25, slide=0.3, baz=-120, bel=0, larm=40, llift=-30),
        8: dict(pitch=14, yaw=-78, roll=-14, cy=0.4, arm=-105, lift=10, slide=0.6, baz=-150, bel=12, larm=10, llift=-10),
        15: dict(pitch=20, yaw=110, roll=18, cy=0.9, arm=-82, lift=4, slide=0.7, baz=-108, bel=4, larm=100, llift=10),
        22: dict(pitch=24, yaw=398, roll=20, cy=1.05, cz=-0.3, arm=-66, lift=0, slide=0.7, baz=-72, bel=-4, larm=104, llift=20),
        30: dict(pitch=-12, yaw=590, roll=-22, cy=1.0, cz=0, arm=-78, lift=8, baz=-86, bel=8, larm=96, llift=24),
        38: dict(pitch=18, yaw=752, roll=14, cy=0.7, arm=-70, lift=0, slide=0.6, baz=-100, bel=-6, larm=90, llift=5),
        46: dict(pitch=10, yaw=738, roll=6, cy=-0.1, arm=-30, lift=-22, slide=0.3, baz=-130, bel=4, larm=50, llift=-20),
        50: dict(pitch=6, yaw=726, roll=2, cy=-0.4, cz=0, arm=-10, lift=-30, slide=0.2, baz=-100, bel=-16, larm=30, llift=-40),
    }, 2, 50)
    c.stretch((0, 0), (10, 0.6), (22, 1.3), (38, 1.1), (48, 0), (57, 0))
    c.key(2, ride=0, gaze=1, right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"])
    c.key(9, "out", ride=1, gaze=0, right_foot=(0.6, -0.5, 1.3, 0), left_foot=(-0.6, 0.6, 1.0, 0))
    c.key(18, ride=1, right_foot=(0.6, -0.7, 1.4, 0), left_foot=(-0.6, 0.9, 0.9, 0))
    c.key(30, ride=1, right_foot=(0.7, 0.9, 0.9, 0), left_foot=(-0.5, -0.6, 1.4, 0))
    c.key(44, ride=1, gaze=0, right_foot=(0.8, 0.5, 0.5, -20), left_foot=(-0.8, -0.5, 0.7, 0))
    c.key(50, "in", ride=0, gaze=1, right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"])
    c.key(8, head=(0, 25, 0))
    c.key(22, head=(8, -10, 0))
    c.mark("windup", 8)
    c.mark("spin", 9)
    c.mark("trail_on", 9)
    c.mark("hit1", 22)
    c.mark("trail_off", 42)
    c.mark("recover", 44)
    c.mark("cancel", 28)
    c.guard(57, "inout", turns=0)
    return c


def air2():
    """Gravefall. Two somersaults balled up round the haft, a dead stop bent back like a bow with the blade under his
    heels, then he folds shut and the point goes into the ground far ahead of him."""
    c = Reap("noxling_air2", 81)
    c.floor = (30, 81)
    c.guard(0)
    whirl(c, {
        2: dict(pitch=-6, yaw=-20, roll=0, cx=0, cy=-0.2, cz=0, arm=10, lift=40, slide=0.3, baz=-170, bel=40, inn=10, larm=30, llift=20),
        6: dict(pitch=50, yaw=0, cy=0.7, arm=6, lift=92, slide=0.4, baz=0, bel=108, inn=34, larm=-10, llift=85),
        12: dict(pitch=300, cy=1.5, lift=80, bel=86, llift=70),
        18: dict(pitch=570, cy=1.9, lift=84, bel=92),
        23: dict(pitch=692, cy=1.85, cz=0.2, lift=108, bel=142, slide=0.6),
        28: dict(pitch=676, cy=1.9, cz=0.3, lift=120, bel=178, inn=36, larm=-14, llift=110),
        31: dict(pitch=728, cy=0.7, cz=-0.4, arm=8, lift=92, baz=0, bel=88, larm=20, llift=20),
        34: dict(pitch=772, cy=-1.55, cz=-1.3, arm=10, lift=34, slide=0.7, baz=-16, bel=14, inn=14, larm=130, llift=30),
        40: dict(pitch=782, cy=-1.85, cz=-1.35, lift=30, bel=14, larm=145, llift=34),
        48: dict(pitch=764, cy=-1.55, lift=32, bel=8, larm=120, llift=0),
        58: dict(pitch=776, cy=-1.75, lift=30, bel=14, larm=110, llift=-10),
        68: dict(pitch=728, yaw=-30, cy=-0.6, cz=-0.4, arm=40, lift=20, slide=0.4, baz=-130, bel=50, inn=0, larm=40, llift=-30),
    }, 2, 68)
    c.stretch((0, 0), (20, 0.3), (28, 0.8), (34, 1.4), (58, 1.2), (68, 0), (81, 0))
    c.key(2, ride=0, gaze=1, right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"])
    c.key(7, "out", ride=1, gaze=0, right_foot=(0.55, -0.75, 1.9, 0), left_foot=(-0.55, -0.35, 1.7, 0))
    c.key(20, ride=1, gaze=0, right_foot=(0.55, -0.75, 1.9, 0), left_foot=(-0.55, -0.35, 1.7, 0))
    c.key(26, "out", ride=1, gaze=1, right_foot=(0.7, 1.5, 1.1, 0), left_foot=(-0.7, 1.0, 1.7, 0))
    c.key(30, ride=1, right_foot=(0.9, 0.3, 0.8, 0), left_foot=(-0.9, -0.3, 1.0, 0))
    c.key(34, "in", ride=0, right_foot=(1.2, 1.3, 0, -30), left_foot=(-1.1, -1.7, 0, 0))
    c.key(62, right_foot=(1.2, 1.3, 0, -30), left_foot=(-1.1, -1.7, 0, 0))
    c.key(27, head=(-14, 0, 0))
    c.key(36, "out", head=(14, 0, 0))
    c.key(56, head=(6, 0, 0))
    c.mark("windup", 16)
    c.mark("spin", 4)
    c.mark("trail_on", 6)
    c.mark("hit1", 34)
    c.mark("trail_off", 40)
    c.mark("recover", 56)
    c.mark("cancel", 42)
    c.guard(81, "inout", turns=0)
    return c


COMBO = {"m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
OTHERS = {"idle": idle, "walk": walk, "air1": air1, "air2": air2}
CLIPS = COMBO
