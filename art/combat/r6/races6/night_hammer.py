"""Forgekin's two handed war hammer: ready, walk, the five hit combo and the two air blows (night 2026-12-31).

    cd art/combat/r6
    /mnt/e/tools/fae-py/bin/python3 -B flow_gate.py check --module races6/night_hammer.py
    /mnt/e/tools/fae-py/bin/python3 -B races6/night_hammer_export.py

One idea a hit: the anvil (over the top), the ricochet (low right to high left), the bellows (a whole turn, level),
ting and tang (a flick up, straight back down), the kicker (turning leap). Numbers: docs/combat/motion/hammer.md.
"""
import os
import sys
from math import sin, cos, pi, tau, radians, degrees, sqrt, asin, atan2, tan

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import moves6 as M
import body6 as B
import rigmath as R
from clip6 import Six, fist, corners
from flow6 import Flow
from heavy6 import smooth, way, least_roll
from rigmath import add, sub, mul, size, unit, clamp

# the head of the drawn mesh (Data/WeaponMeshes): along the haft from the right fist, and its block
HEAD_AT, HEAD = 3.75, (1.3, 2.7, 1.25)
FLOOR = -3.0
BUTT = 0.95
SR, SL = (1.5, B.SHOULDER, 0), (-1.5, B.SHOULDER, 0)

# the guard of the film: feet wide, knees bent, the haft level across his hips, the head out to his right
STANCE = {
    "hips": (0.05, -0.55, 0.05, -10, -24, 2), "head": (4, 16, 0),
    "right": fist("right", (-0.45, -0.62, -0.64), way(-84, 2), (0, -1, 0), 0.25),
    "left": fist("left", (0.45, -0.55, -0.7), way(-84, 2)),
    "right_foot": (1.2, 0.65, 0, -34), "left_foot": (-0.95, -0.85, 0, 8),
    "grip": 1, "grip_at": BUTT}


def ball(p, middle, radius):
    d = sub(p, middle)
    far = size(d)
    return p if far <= radius else add(middle, mul(d, radius / far))


def lowest(hand):
    head = hand * R.move(0, 0, -HEAD_AT)
    return min(c[1] for c in corners(head, HEAD))


class Smith(Flow):
    """A Flow whose fists stay where both arms reach the haft, whose head rests on the floor instead of going into it,
    and whose body heaves in the holds."""

    def __init__(self, name, length, lead=(4, 2)):
        super().__init__("forgekin_" + name, "hammer", length, STANCE, feel="heavy")
        self.lead, self.creep, self.heaves = lead, 0.15, []

    def sweep(self, rows, *args, **more):
        """Stiff legs go under the floor when the hips sit too low: the rows ask for the weight, this keeps it standing."""
        rows = {f: dict(v) for f, v in rows.items()}
        for v in rows.values():
            if v.get("y", 0) < -0.7:
                v["y"] = -0.7 + (v["y"] + 0.7) * 0.5
            if v.get("lean", 0) > 34:
                v["lean"] = 34 + (v["lean"] - 34) * 0.4
        return super().sweep(rows, *args, **more)

    def heave(self, start, end, sink=0.2, back=4):
        self.heaves.append((start, end, sink, back))
        self.made = None
        return self

    def sample(self, frame, resolved=True):
        pose = super().sample(frame, resolved)
        if not resolved:
            return pose
        torso = R.motion(pose["hips"])
        for a, b, sink, back in self.heaves:
            if a < frame < b:
                w = smooth([(a, 0), (a + 9, 1), (b - 8, 1), (b, 0)], frame)
                t = tau * (frame - a) / 28
                h = pose["hips"]
                pose["hips"] = (h[0], h[1] - w * (sink + 0.12 * sin(t)), h[2], h[3] - w * 1.6 * back * sin(t - 0.9),
                                h[4] + w * back * sin(t / 2), h[5])
                new = R.motion(pose["hips"])
                for name in ("right", "left"):
                    pose[name] = new * (torso.inv() * pose[name])
                torso = new
        g, r = pose["grip"], pose["right"]
        if g > 0:
            loc = torso.inv() * r
            other = sub(SL, mul(loc.z, pose["grip_at"]))
            p = loc.p
            for _ in range(30):
                p = ball(ball(p, SR, 2.0), other, 2.05)
            if abs(p[0]) < 1.1 and -1.1 < p[1] < 1.1 and p[2] > -0.8:
                p = (p[0], p[1], -0.8)
            r = torso * loc.at(add(mul(loc.p, 1 - g), mul(p, g)))
        r = self._rest(r)
        pose["right"] = r
        return pose

    def _rest(self, r):
        """The haft tipped up as far as it takes for the head not to go into the floor."""
        for _ in range(4):
            low = lowest(r)
            if low >= FLOOR - 0.02:
                break
            d = mul(r.z, -1)
            flat = size((d[0], 0, d[2]))
            if flat < 1e-3:
                break
            y = clamp(d[1] + (FLOOR - low) / HEAD_AT, -0.99, 0.99)
            k = sqrt(1 - y * y) / flat
            r = (B.carried(d, (d[0] * k, y, d[2] * k)) * r.rot()).at(r.p)
        return r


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


def L(yaw, lean, az, el, side=0, bend=10, far=1.95, **rest):
    """A contact row: shoulder, right arm and haft one line. az, el: where they go."""
    torso = body(yaw, lean, side)
    d = torso.back(way(az, el))
    across = unit(sub((-1, 0, 0), mul(d, -d[0])))
    arm = add(mul(d, cos(radians(bend))), mul(across, sin(radians(bend))))
    return dict(yaw=yaw, lean=lean, side=side, **reach_row(torso, yaw, mul(arm, far)), **rest)


# after a slam: driven on, the head rings off the floor, then the weight takes him down again (frame, lean, studs)
BEATS = ((0, 0, 0), (3, 7, -0.2), (10, -17, 0.45), (17, 6, -0.14), (25, -5, 0.04), (36, 4, -0.22), (47, -7, 0.0),
         (58, 2, -0.2))


def settle(hit, end, make, lean, y):
    return {hit + at: make(lean + more, y + up, -more) for at, more, up in BEATS if hit + at <= end}


def flip_over(c):
    """The hit before may hold the haft as 'behind, gone over the top'. The same direction, counted from the front."""
    s = c.seam
    if s and s["tilt"] > 90:
        s["blade"], s["tilt"] = s["blade"] + 180, 180 - s["tilt"]
    if s:
        s["blade"] -= 360 * round(s["blade"] / 360)


def marks(c, **at):
    for name, f in at.items():
        c.mark(name, f)


# ---------------------------------------------------------------- ready and walk
def idle():
    """The head hangs heavy out to his right; he lets it sink, then hefts it and catches it again in both fists."""
    n = 192
    c = Six("forgekin_idle", "hammer", n, STANCE, loop=True)
    for f in range(0, n + 1, 3):
        a = tau * f / n
        breath, shift = sin(2 * a), sin(a)
        heft = smooth([(0, 0), (96, 0), (114, -0.25), (132, 1), (146, -0.35), (160, 0.1), (172, 0), (n, 0)], f)
        sink = smooth([(0, 0), (96, 0), (116, 1), (130, -0.4), (148, 1.2), (164, -0.2), (176, 0), (n, 0)], f)
        c.key(f, "linear",
              hips=(0.05 + 0.1 * shift, -0.55 + 0.07 * breath - 0.14 * sink, 0.05, -10 + 2 * breath - 4 * sink,
                    -24 + 3 * sin(a - 0.5) - 4 * heft, 2 + 2 * shift),
              head=(4 - 2 * breath, 16 + 7 * sin(a + 0.6), 0), grip=1, grip_at=BUTT,
              right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"],
              right=fist("right", (-0.45, -0.62 + 0.04 * sin(2 * a - 0.8) + 0.2 * heft, -0.64),
                         way(-84 + 4 * shift, 2 + 3 * sin(2 * a - 1.1) + 24 * heft), (0, -1, 0), 0.25))
    return c


def walk():
    """The haft rests on his right shoulder, the head behind; every step drops its weight on to him."""
    c = M.stride("forgekin_walk", 36, dict(
        weapon="hammer", home=STANCE, across=-0.62, height=-0.22, duty=0.4, front=-1.3, back=1.4, heel=0.7, lift=0.55,
        wide=0.55, high=-0.34, bounce=0.16, sway=0.14, lean=9, nod=2.5, twist=8, turn=-10, roll=4, drag=1.1, dip=0.1,
        aim=-154, rock=5, tip=38, swing=8, grip=BUTT, look=5))
    return c


# ---------------------------------------------------------------- the combo
def m1_1():
    """Anvil: the head drops behind his right heel, goes up and over in one wheel, and he folds into the floor."""
    c = Smith("m1_1", 100)
    c.guard(0)
    c.key(0, grip=1, grip_at=BUTT)

    def down(lean, y, back):
        return L(-48, lean, -30, -25 + 1.3 * back, bend=4, x=0, y=y, z=-1.15, blade=-210, tilt=216 - 1.3 * back)

    c.sweep({
        0: {},
        11: P(-76, 10, -8, (0.85, -0.55, -0.9), x=0.25, y=-1.15, z=0.3, blade=-152, tilt=-14),
        18: P(-50, -6, -4, (0.55, 0.75, -0.95), y=-0.8, z=0.45, blade=-178, tilt=30),
        23: P(-22, -22, 0, (0.3, 1.65, -0.55), x=0, y=-0.4, z=0.45, blade=-190, tilt=36),
        27: P(-28, 2, 0, (0.3, 1.6, -1.0), y=-0.7, z=-0.4, blade=-204, tilt=108),
        **settle(30, 72, down, 47, -1.55),
        84: P(-30, 18, 0, (0.35, -0.3, -1.35), y=-0.9, z=-0.7, blade=-190, tilt=190)}, blows=(30,))
    c.key(23, head=(-12, 0, 0))
    c.key(33, "out", head=(16, 0, 0))
    c.key(41, head=(0, 0, 0))
    c.key(55, head=(12, 0, 0))
    marks(c, windup=18, step=25, trail_on=24, trail_off=34, recover=72)
    c.guard(100, "inout")
    c.step("right_foot", 20, 29, (1.0, -2.1, 0, -8), 0.8)
    c.travel(21, 31, 2.6)
    c.mark("cancel", 54)
    c.heave(54, 82, 0.1, 3)
    return c


def m1_2():
    """Ricochet: the floor throws the head back, he rides it past his right heel and scoops it up over his left shoulder."""
    c = Smith("m1_2", 96, lead=(6.5, 3))
    c.start_from(m1_1(), 54)
    flip_over(c)
    c.key(0, grip=1, grip_at=BUTT)
    c.sweep({
        0: {},
        6: P(-56, 26, -4, (0.4, -0.45, -1.45), x=0.15, y=-1.2, z=-0.8, blade=-62, tilt=2),
        13: P(-92, 22, -12, (0.85, -0.7, -1.0), x=0.3, y=-1.5, z=-0.35, blade=-156, tilt=-20),
        18: P(-74, 24, -8, (0.6, -0.75, -1.4), x=0.1, y=-1.55, z=-0.8, blade=-106, tilt=-22),
        22: L(-58, 16, -30, 4, bend=8, x=0, y=-1.05, z=-1.4, blade=-30, tilt=6),
        27: P(-6, -4, 8, (-0.1, 0.35, -1.55), x=-0.2, y=-0.55, z=-1.4, blade=74, tilt=36),
        34: P(52, -16, 12, (-0.5, 1.05, -1.0), x=-0.25, y=-0.35, z=-1.25, blade=118, tilt=52),
        46: P(70, -10, 10, (-0.6, 0.9, -0.95), y=-0.6, z=-1.2, blade=134, tilt=44),
        60: P(74, -13, 11, (-0.6, 0.95, -0.95), y=-0.5, blade=138, tilt=48)}, blows=(22,))
    c.key(13, head=(14, 14, 0))
    c.key(30, "out", head=(-10, -6, 0))
    marks(c, windup=12, step=16, trail_on=15, trail_off=30, recover=66)
    c.guard(96, "inout")
    c.step("left_foot", 12, 21, (-1.0, -2.2, 0, -16), 0.65)
    c.step("right_foot", 23, 33, (1.1, 0.4, 0, -60), 0.15)
    c.travel(14, 24, 2.9)
    c.mark("cancel", 48)
    c.heave(48, 78, 0.14, 4)
    return c


def m1_3():
    """Bellows: the weight carries him round, one whole level turn at the waist with the arms as long as they go."""
    c = Smith("m1_3", 100, lead=(6, 3))
    c.start_from(m1_2(), 48)
    flip_over(c)
    c.key(0, grip=1, grip_at=BUTT)
    out = (0.05, -0.15, -1.65)
    c.sweep({
        0: {},
        7: P(92, 8, 10, (-0.3, 0.1, -1.2), x=-0.2, y=-1.0, z=-0.5, blade=148, tilt=24),
        14: P(150, 16, 12, (-0.1, -0.35, -1.35), x=0, y=-1.35, z=-0.4, blade=154, tilt=4),
        20: P(212, 8, 8, out, y=-1.05, z=-0.5, blade=160, tilt=-2),
        26: P(268, 4, -4, out, y=-0.9, z=-0.9, blade=206, tilt=2),
        32: L(294, 14, 322, -3, bend=6, x=0, y=-1.15, z=-1.3, blade=322, tilt=-3),
        37: P(338, 16, -10, out, x=0.2, y=-1.2, z=-1.2, blade=416, tilt=8),
        44: P(398, 12, -12, (0.6, 0.0, -1.3), x=0.25, y=-1.25, z=-1.15, blade=482, tilt=30),
        64: P(418, 10, -12, (0.75, 0.15, -1.15), y=-1.15, blade=506, tilt=40)}, blows=(32,))
    c.key(14, head=(6, 30, 0))
    c.key(20, head=(0, -40, 0))
    c.key(32, "out", head=(8, 0, 0))
    marks(c, windup=12, scrape=15, step=24, trail_on=18, trail_off=40, recover=68)
    c.guard(100, "inout", turns=1)
    c.step("left_foot", 6, 14, (-0.8, -0.6, 0, 40), 0.3)
    c.step("right_foot", 16, 28, (0.9, -0.9, 0, 0), 1.0)
    c.step("left_foot", 24, 33, (-1.2, 0.9, 0, 40), 0.6)
    c.step("right_foot", 34, 40, (1.15, -1.5, 0, -20), 0.2)
    c.travel(22, 34, 3.0)
    c.mark("cancel", 56)
    c.heave(56, 80, 0.14, 4)
    return c


def m1_4():
    """Ting, tang: a flick along the floor that throws the head up over him, and with no reset it comes straight down."""
    c = Smith("m1_4", 108, lead=(6, 3))
    c.start_from(m1_3(), 56)
    flip_over(c)
    c.key(0, grip=1, grip_at=BUTT)

    def down(lean, y, back):
        return L(38, lean, 70, -30 + 1.4 * back, bend=4, x=0, y=y, z=-0.9, blade=70, tilt=-44 + 1.4 * back)

    c.sweep({
        0: {},
        6: P(116, 26, 10, (-0.3, -0.6, -1.1), x=-0.2, y=-1.55, z=-0.7, blade=158, tilt=-22),
        13: P(102, 30, 10, (-0.2, -0.75, -1.15), x=-0.2, y=-1.65, z=-0.6, blade=114, tilt=-22),
        17: P(52, 30, 4, (0.0, -0.7, -1.45), y=-1.5, z=-0.8, blade=82, tilt=-22),
        20: L(36, 14, 70, 10, bend=8, x=0, y=-1.05, z=-1.0, blade=70, tilt=10),
        26: P(16, -6, -4, (0.35, 0.95, -1.25), x=0.15, y=-0.45, z=-0.8, blade=44, tilt=46),
        31: P(-20, -20, -4, (0.3, 1.85, -0.95), x=0.1, y=-0.35, z=-0.6, blade=10, tilt=128),
        37: P(30, -10, 0, (0.45, 1.85, -1.55), y=-0.4, z=-0.8, blade=40, tilt=92),
        40: P(44, 16, 0, (0.1, 1.6, -1.4), y=-0.8, z=-1.0, blade=66, tilt=66),
        **settle(42, 84, down, 52, -1.65),
        94: P(24, 18, 0, (0.3, -0.3, -1.35), y=-0.9, z=-0.6, blade=60, tilt=-20)}, blows=(20, 42))
    c.key(13, head=(16, 0, 0))
    c.key(29, head=(-14, 0, 0))
    c.key(45, "out", head=(18, 0, 0))
    c.key(55, head=(2, 0, 0))
    # his fists slide together for the hold, the head is far out to his left
    c.key(38, grip_at=BUTT)
    c.key(44, "inout", grip_at=0.45)
    c.key(82, grip_at=0.45)
    c.key(100, "inout", grip_at=BUTT)
    marks(c, windup=12, step=16, trail_on=13, trail_off=46, recover=82)
    c.guard(108, "inout")
    c.step("left_foot", 10, 19, (-0.95, -2.0, 0, -10), 0.5)
    c.step("right_foot", 31, 41, (1.05, -2.0, 0, -14), 1.0)
    c.step("left_foot", 43, 50, (-1.3, 0.3, 0, 50), 0.2)
    c.travel(12, 21, 3.2)
    c.travel(35, 44, 2.8)
    c.mark("cancel", 66)
    c.heave(66, 90, 0.1, 3)
    return c


def m1_5():
    """Kicker: down on one knee, wound to his left, then the thruster takes him up and round and everything lands."""
    c = Smith("m1_5", 134, lead=(3, 1.5))
    c.start_from(m1_4(), 66)
    flip_over(c)
    c.key(0, grip=1, grip_at=0.45)
    c.key(12, "inout", grip_at=BUTT)

    def felled(lean, y, back):
        return L(-426, lean, -392, -26 + 1.3 * back, bend=3, x=0, y=y, z=-1.15, blade=-572, tilt=214 - 1.3 * back)

    c.sweep({
        0: {},
        4: P(28, 32, 2, (0.2, -0.5, -1.4), x=0, y=-1.45, z=-0.9, blade=56, tilt=-16),
        10: P(36, 26, 4, (-0.05, -0.55, -1.5), x=-0.1, y=-1.5, z=-0.8, blade=58, tilt=-18),
        19: P(70, 22, 8, (-0.2, -0.55, -1.4), x=-0.2, y=-1.7, z=-0.4, blade=116, tilt=-14),
        29: P(84, 26, 10, (-0.3, -0.65, -1.3), x=-0.25, y=-1.9, z=-0.25, blade=128, tilt=-6),
        36: P(34, 16, 0, (0.0, -0.2, -1.6), x=0, y=-0.9, z=-0.6, blade=56, tilt=2),
        42: P(-158, -4, -8, (0.1, 0.1, -1.6), y=0.8, z=-0.8, blade=-155, tilt=14),
        48: P(-370, -26, 0, (0.3, 1.7, -0.5), y=1.95, z=-0.8, blade=-470, tilt=34),
        51: P(-402, 8, 0, (0.3, 1.6, -1.0), y=0.9, z=-1.0, blade=-565, tilt=112),
        **settle(54, 100, felled, 53, -1.6),
        112: P(-396, 14, 0, (0.3, -0.2, -1.3), y=-0.9, z=-0.6, blade=-520, tilt=160),
        122: P(-384, 4, 0, (0.5, -0.1, -1.1), y=-0.6, z=-0.2, blade=-500, tilt=150)}, blows=(54,))
    c.key(19, head=(14, -20, 0))
    c.key(46, head=(-16, 0, 0))
    c.key(58, "out", head=(18, 0, 0))
    c.key(70, head=(-4, 0, 0))
    c.key(88, head=(12, 0, 0))
    marks(c, rack=12, ignite=29, windup=30, trail_on=32, trail_off=58, recover=104)
    c.guard(134, "inout", turns=-1)
    c.step("right_foot", 4, 12, (1.1, 1.5, 0, -55), 0.4)
    c.step("left_foot", 16, 23, (-0.95, -1.2, 0, 20), 0.3)
    c.step("right_foot", 33, 42, (0.8, -0.4, 0, 0), 1.9)
    c.step("left_foot", 34, 45, (-0.8, 0.3, 0, 0), 2.0)
    c.step("right_foot", 45, 53, (1.15, -2.3, 0, -8), 1.6)
    c.step("left_foot", 46, 54, (-1.2, 1.2, 0, 34), 1.5)
    c.key(31, ride=0, gaze=1)
    c.key(36, "inout", ride=1, gaze=0)
    c.key(48, ride=1, gaze=0)
    c.key(53, "inout", ride=0, gaze=1)
    c.travel(40, 56, 4.2)
    c.mark("cancel", 76)
    c.heave(16, 32, 0.12, 7)
    c.heave(76, 102, 0.1, 3)
    return c


# ---------------------------------------------------------------- the air: drawn round the middle of him
AIR = ("pitch", "yaw", "roll", "cx", "cy", "cz", "arm", "lift", "slide", "baz", "bel", "inn")


def whirl(c, rows, first, last):
    """rows place the middle of the torso (cx, cy, cz); arm, lift (the fist) and baz, bel (the haft) are seen by the
    torso, so they go round with it however it turns. bel over 90 leans over backwards."""
    tracks = {n: [(f, r[n]) for f, r in sorted(rows.items()) if n in r] or [(first, 0)] for n in AIR}
    path = []
    for f in range(first, last + 1):
        v = {n: smooth(tracks[n], f) for n in AIR}
        if v["cy"] < -1:
            v["cy"] = -1 + (v["cy"] + 1) * 0.45
        turn = R.ry(radians(v["yaw"])) * R.rx(-radians(v["pitch"])) * R.rz(radians(v["roll"]))
        ang = tuple(degrees(a) for a in R.to_euler(turn))
        off = R.motion((0, 0, 0, *ang)).p
        hips = (v["cx"] - off[0], v["cy"] - off[1], v["cz"] - off[2], *ang)
        torso = R.motion(hips)
        aim = torso.turn(way(v["baz"], v["bel"]))
        joint = torso.point(SR)
        reach = unit(add(way(v["arm"], v["lift"]), (-tan(radians(v["inn"])), 0, 0)))
        path.append((f, hips, torso, add(joint, mul(torso.turn(reach), B.REACH + v["slide"])), aim))
    go = []
    for i, p in enumerate(path):
        a, b = path[max(0, i - 1)][4], path[min(len(path) - 1, i + 1)][4]
        go.append((p[0], p[4], tuple((y - x) / 2 for x, y in zip(a, b))))
    edges = least_roll(go, None, getattr(c, "edge", None))
    for (f, hips, torso, hand, aim), e in zip(path, edges):
        c.key(f, "linear", hips=hips, right=torso.inv() * R.grasp(hand, aim, e))
    c.edge = edges[-1]


TUCK = ((0.6, -0.8, 1.9, 0), (-0.6, -0.3, 1.6, 0))


def air1():
    """Rivet wheel: two level turns in the air, knees up in the first, the head always late, and out it goes."""
    c = Smith("air1", 72)
    c.guard(0)
    c.key(0, grip=1, grip_at=BUTT)
    whirl(c, {
        2: dict(pitch=0, yaw=-30, roll=2, cx=0, cy=-0.4, cz=0, arm=-10, lift=-24, slide=0.4, baz=-110, bel=0, inn=0),
        9: dict(pitch=18, yaw=-72, roll=-8, cy=0.3, arm=-40, lift=-20, slide=0.3, baz=-150, bel=12),
        15: dict(pitch=10, yaw=80, roll=12, cy=1.05, arm=-20, lift=-4, slide=0.55, baz=-140, bel=2, inn=6),
        23: dict(pitch=6, yaw=330, roll=16, cy=1.3, arm=-24, lift=0, slide=0.6, baz=-112, bel=-4),
        31: dict(pitch=-4, yaw=530, roll=10, cy=1.15, arm=-30, lift=2, slide=0.65, baz=-90, bel=2),
        38: dict(pitch=8, yaw=704, roll=-6, cy=0.7, cz=-0.4, arm=8, lift=-12, slide=0.7, baz=26, bel=-14),
        44: dict(pitch=14, yaw=768, roll=-16, cy=0.35, cz=-0.45, arm=44, lift=-14, baz=82, bel=-16),
        52: dict(pitch=10, yaw=776, roll=-10, cy=-0.1, cz=-0.3, arm=48, lift=-20, slide=0.5, baz=102, bel=-12),
        62: dict(pitch=4, yaw=712, roll=0, cy=-0.45, cz=-0.1, arm=-16, lift=-34, slide=0.3, baz=-70, bel=-6),
    }, 2, 62)
    c.key(2, ride=0, gaze=1, right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"])
    c.key(12, "inout", ride=1, gaze=0, right_foot=TUCK[0], left_foot=TUCK[1])
    c.key(23, ride=1, gaze=0, right_foot=TUCK[0], left_foot=TUCK[1])
    c.key(38, "out", ride=1, gaze=0, right_foot=(1.2, 1.4, 0.9, 0), left_foot=(-1.1, -1.0, 0.5, 0))
    c.key(48, ride=1, gaze=1, right_foot=(1.1, 0.9, 0.6, -20), left_foot=(-1.0, -1.0, 0.5, 0))
    c.key(58, ride=0, right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"])
    c.key(9, head=(8, 30, 0))
    c.key(38, "out", head=(6, 0, 0))
    marks(c, windup=9, spin=12, trail_on=12, hit1=38, trail_off=46, recover=56)
    c.guard(72, "inout")
    return c


def air2():
    """Drop forge: he throws himself head over heels twice with the hammer as the rim of the wheel, stops dead stretched
    out at the top, and comes down under all of it."""
    c = Smith("air2", 114)
    c.guard(0)
    c.key(0, grip=1, grip_at=BUTT)
    whirl(c, {
        2: dict(pitch=0, yaw=-24, roll=2, cx=0, cy=-0.45, cz=0, arm=0, lift=-20, slide=0.4, baz=-90, bel=10, inn=0),
        7: dict(pitch=-26, yaw=0, roll=0, cy=0.3, cz=0.3, arm=6, lift=98, slide=0.45, baz=0, bel=122, inn=34),
        11: dict(pitch=40, cy=0.8, cz=0, lift=92, bel=92, inn=24),
        17: dict(pitch=232, cy=1.15, cz=-0.2, lift=66, slide=0.55, bel=66, inn=18),
        23: dict(pitch=452, cy=1.2, lift=64, bel=68),
        28: dict(pitch=626, cy=1.15, cz=-0.1, lift=92, bel=100, inn=30),
        33: dict(pitch=692, cy=1.45, cz=0.1, lift=112, slide=0.65, bel=146, inn=36),
        37: dict(pitch=700, cy=1.4, lift=114, bel=160),
        40: dict(pitch=728, cy=0.5, cz=-0.6, lift=104, bel=130),
        43: dict(pitch=752, cy=-0.9, cz=-0.95, arm=14, lift=60, slide=0.7, bel=62, inn=20),
        46: dict(pitch=772, cy=-2.1, cz=-1.05, lift=2, bel=-10, inn=14),
        50: dict(pitch=780, cy=-2.45, lift=-4, bel=-16),
        57: dict(pitch=756, cy=-1.85, lift=14, bel=8),
        65: dict(pitch=773, cy=-2.3, lift=4, bel=-10),
        76: dict(pitch=757, cy=-1.95, lift=12, bel=4),
        88: dict(pitch=769, cy=-2.2, lift=6, bel=-6),
        100: dict(pitch=732, yaw=-12, cy=-0.9, cz=-0.4, arm=4, lift=-10, slide=0.4, baz=-30, bel=20, inn=0),
    }, 2, 100)
    c.key(2, ride=0, gaze=1, right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"])
    c.key(7, "out", ride=0, right_foot=(0.9, 0.8, 0.5, -20), left_foot=(-0.7, -0.6, 0.9, 0))
    c.key(12, "inout", ride=1, gaze=0, right_foot=TUCK[0], left_foot=TUCK[1])
    c.key(25, ride=1, gaze=0, right_foot=TUCK[0], left_foot=TUCK[1])
    c.key(34, "out", ride=1, gaze=1, right_foot=(0.8, 1.6, 0.8, 0), left_foot=(-0.8, 1.1, 1.2, 0))
    c.key(40, ride=1, right_foot=(1.0, 1.0, 0.7, -20), left_foot=(-0.9, -1.0, 0.9, 0))
    c.key(45, "in", ride=0, right_foot=(1.35, 1.2, 0, -30), left_foot=(-1.15, -1.5, 0, 6))
    c.key(90, right_foot=(1.35, 1.2, 0, -30), left_foot=(-1.15, -1.5, 0, 6))
    c.key(8, head=(-20, 0, 0))
    c.key(20, head=(24, 0, 0))
    c.key(35, head=(16, 0, 0))
    c.key(48, "out", head=(14, 0, 0))
    c.key(58, head=(-6, 0, 0))
    c.key(68, head=(10, 0, 0))
    marks(c, windup=7, spin=8, trail_on=9, hit1=46, trail_off=52, recover=90)
    c.guard(114, "inout")
    return c


COMBO = {"m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
OTHERS = {"idle": idle, "walk": walk, "air1": air1, "air2": air2}
CLIPS = COMBO
