"""The two handed spear, any race: idle, walk, the five hit combo and the two air blows (night 2026-12-31).

    cd art/combat/r6
    /mnt/e/tools/fae-py/bin/python3 -B flow_gate.py check --module races6/night_spear.py
    /mnt/e/tools/fae-py/bin/python3 -B races6/night_spear.py                  (writes Data/Clips6Spear.luau)

Measured reference: docs/combat/motion/spear.md. One idea a hit: the rising scoop off the floor, the one handed arrow,
the butt under the chin, two turns into the crane, the whirl and the falling gate.
The right fist is at the rear, the point TIP studs ahead of it, the butt BUTT behind, the left fist leads (grip_at < 0).
"""
import os
import sys
from math import sin, cos, tau, radians, degrees, sqrt, asin, atan2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import moves6 as M
import draw6 as D
import body6 as B
import rigmath as R
from clip6 import Six, fist, pack, lua
from flow6 import Flow
from heavy6 import smooth, way, least_roll
from rigmath import add, sub, mul, dot, size, unit, clamp

TIP, BUTT = 5.5, 3.0
M.TIPS["spear"] = TIP
D.WEAPONS["spear"] = [((.24, .24, TIP - 1.4 + BUTT), (0, 0, (BUTT - (TIP - 1.4)) / 2), D.DARK),
                      ((.14, .6, 1.4), (0, 0, -(TIP - .7)), D.STEEL), ((.42, .42, .35), (0, 0, -(TIP - 1.5)), D.GOLD),
                      ((.36, .36, .4), (0, 0, BUTT - .2), D.GOLD)]

# side on, left foot leading, the rear fist at the hip, the shaft diagonal and the point low ahead
STANCE = {
    "hips": (0.05, -0.42, 0.05, -6, -62, 0), "head": (0, 0, 0),
    "right": fist("right", (0.3, -0.75, 0.1), way(-28, -13), (0, -0.9, -0.4), 0.1),
    "left": fist("left", (0.6, -0.4, -0.7), way(-28, -13)),
    "right_foot": (1.0, 0.8, 0, -55), "left_foot": (-0.7, -1.1, 0, -8),
    "grip": 1, "grip_at": -1.9}

SR, SL = (1.5, B.SHOULDER, 0), (-1.5, B.SHOULDER, 0)
FLOOR = -2.9
G_FAR, G_NEAR = -3.2, -0.75


def left_hand(rp, d, want):
    """Where on the shaft the left fist goes (grip_at), as near to `want` as the arm gets."""
    a = sub(rp, SL)
    b = dot(a, d)
    disc = b * b - (dot(a, a) - 1.92 ** 2)
    if disc > 0:
        lo, hi = b - sqrt(disc), b + sqrt(disc)
        lo, hi = max(lo, G_FAR), min(hi, G_NEAR)
        if lo <= hi:
            return clamp(want, lo, hi)
    return clamp(b, G_FAR, G_NEAR)


class Spear(Flow):
    """A Flow whose left fist slides along the shaft to where it reaches (the right one is pulled in if it must), whose
    point and butt stay out of the floor outside `planted` frames, and whose body heaves in the holds."""

    def __init__(self, name, length, feel="medium", loop=False):
        super().__init__(name, "spear", length, STANCE, loop=loop, feel=feel)
        self.heaves, self.planted_tip, self.hips_first = [], (10 ** 6, 10 ** 6), []
        self.creep = 0.15

    def heave(self, start, end, sink=0.16, back=3.0):
        self.heaves.append((start, end, sink, back))
        self.made = None
        return self

    def away(self, pose, torso):
        """How far the right fist has to move (torso space) so the shaft is not in the head or the body."""
        loc = torso.inv() * pose["right"]
        d, p = mul(loc.z, -1), loc.p
        total = (0, 0, 0)
        for _ in range(4):
            worst = None
            for i in range(30):
                t = -BUTT + i * (BUTT + TIP) / 29
                if abs(t) < 0.5:
                    continue
                q = add(add(p, total), mul(d, t))
                for mid, half in (((0, 0, 0), (1.14, 1.12, 0.66)), ((0, 1.62, 0), (0.74, 0.7, 0.74))):
                    r = sub(q, mid)
                    if all(abs(r[k]) < half[k] for k in range(3)):
                        outs = [(half[0] - r[0], (1, 0, 0)), (half[2] + r[2], (0, 0, -1))]
                        if r[2] > 0.3:
                            outs = [(half[2] - r[2], (0, 0, 1)), (half[0] - r[0], (1, 0, 0))]
                        far, n = min(outs)
                        if worst is None or far > worst[0]:
                            worst = (far, n)
            if not worst:
                break
            total = add(total, mul(worst[1], worst[0]))
        return total

    def shift(self, frame):
        stamp = (sum(len(v) for v in self.tracks.values()), len(self.heaves))
        if getattr(self, "pushed", (None,))[0] != stamp:
            raw = []
            for f in range(self.length + 1):
                pose = self.sample(f, raw=True)
                raw.append(self.away(pose, R.motion(pose["hips"])))
            self.pushed = (stamp, raw)
        raw, n = self.pushed[1], self.length
        got = [(3 - abs(k), raw[int(clamp(frame + k, 0, n))]) for k in range(-2, 3)]
        here = raw[int(clamp(frame, 0, n))]
        return tuple(0.5 * here[i] + 0.5 * sum(w * v[i] for w, v in got) / 9 for i in range(3))

    def sample(self, frame, resolved=True, raw=False):
        pose = super().sample(frame, resolved)
        if not resolved:
            return pose
        if self.hips_first:
            h = pose["hips"]
            pose["hips"] = (*h[:4], h[4] + smooth(self.hips_first, frame), h[5])
        torso = R.motion(pose["hips"])
        for a, b, sink, back in self.heaves:
            if a < frame < b:
                w = smooth([(a, 0), (a + 8, 1), (b - 7, 1), (b, 0)], frame)
                t = tau * (frame - a) / 28
                h = pose["hips"]
                pose["hips"] = (h[0], h[1] - w * (sink + 0.09 * sin(t)), h[2], h[3] - w * back * sin(t - 0.9),
                                h[4] + w * back * sin(t / 2), h[5])
                new = R.motion(pose["hips"])
                for name in ("right", "left"):
                    pose[name] = new * (torso.inv() * pose[name])
                torso = new
        if not raw:
            move = self.shift(frame)
            if size(move) > 1e-4:
                loc = torso.inv() * pose["right"]
                pose["right"] = torso * loc.at(add(loc.p, move))
        g = pose["grip"]
        if g > 0:
            loc = torso.inv() * pose["right"]
            d, p = mul(loc.z, -1), loc.p
            # grip_at is negative ahead of the right fist: along d the left fist is -grip_at further
            want = pose["grip_at"]
            for _ in range(10):
                at = left_hand(p, mul(d, -1), want)
                q = sub(add(p, mul(d, -at)), SL)
                far = size(q)
                if far > 1.95:
                    p = sub(p, mul(q, (far - 1.95) / far))
                v = sub(p, SR)
                if size(v) > 2.0:
                    p = add(SR, mul(v, 2.0 / size(v)))
            p = add(mul(loc.p, 1 - g), mul(p, g))
            if abs(p[0]) < 1.1 and -1.1 < p[1] < 1.1 and p[2] > -0.75:
                p = (p[0], p[1], p[2] + g * (-0.75 - p[2]))
            pose["right"] = torso * loc.at(p)
            pose["grip_at"] = left_hand(p, mul(d, -1), want)
        a, b = self.planted_tip
        if not a <= frame <= b:
            for length in (TIP, -BUTT):
                r = pose["right"]
                if r.point((0, 0, -length))[1] < FLOOR:
                    d = mul(r.z, -1)
                    y = clamp((FLOOR - r.p[1]) / length, -0.99, 0.99)
                    flat = unit((d[0], 0, d[2]))
                    k = sqrt(1 - y * y)
                    pose["right"] = (B.carried(d, (flat[0] * k, y, flat[2] * k)) * r.rot()).at(r.p)
        return pose


# ---------------------------------------------------------------- rows
def body(yaw, lean, side=0):
    return R.motion((0, 0, 0, *(degrees(a) for a in R.to_euler(
        R.rx(-radians(lean)) * R.rz(radians(side)) * R.ry(radians(yaw))))))


def reach_row(torso, yaw, arm):
    d = torso.turn(unit(arm))
    az, el = degrees(atan2(-d[0], -d[2])), degrees(asin(clamp(d[1], -1, 1)))
    return dict(arm=(az - yaw + 180) % 360 - 180, lift=el, slide=size(arm) - B.REACH, inn=0)


def P(yaw, lean, side=0, hand=(0.6, -0.4, -1.2), **rest):
    """A row with the right fist at `hand`, seen by the torso (+x his right, -z ahead of the chest)."""
    return dict(yaw=yaw, lean=lean, side=side, **reach_row(body(yaw, lean, side), yaw, sub(hand, SR)), **rest)


def L(yaw, lean, az, el, side=0, far=2.0, **rest):
    """One line from the right shoulder through the fist to the point."""
    torso = body(yaw, lean, side)
    return dict(yaw=yaw, lean=lean, side=side, **reach_row(torso, yaw, mul(torso.back(way(az, el)), far)), **rest)


# after a blow: driven past it, back off it, then down into it (frame, lean, studs)
BEATS = ((0, 0, 0), (3, 5, -0.1), (9, -6, 0.1), (17, 3, -0.16), (27, -5, -0.04), (37, 3, -0.18))


def settle(hit, end, make, lean, y):
    return {hit + at: make(lean + more, y + up) for at, more, up in BEATS if hit + at <= end}


def feet(c, rows):
    for f, right, left in rows:
        c.key(f, right_foot=right, left_foot=left)


def free(c, frame, d, aim=(0, 0, -1)):
    """The empty left hand, d from its shoulder as the body stands."""
    c.key(frame, left=fist("left", d, aim, None, 0.2, "chest"))


def take(c, previous, cancel):
    c.start_from(previous, cancel, upright=False)
    was = previous.sample(cancel)
    c.key(0, grip=was["grip"], grip_at=was["grip_at"])


def m1_1():
    """Scoop: the point is dragged along the floor behind his right heel and torn forward and up to the chest."""
    c = Spear("spear_m1_1", 52)
    c.lead = (5, 2)
    c.guard(0)
    c.key(0, grip=1, grip_at=-1.9)
    c.hands(8, False, at=-1.9, over=5)
    free(c, 4, (0.3, -0.3, -0.9))
    free(c, 9, (0.1, 0.1, -1.0))
    c.sweep({
        0: {},
        9: P(-134, 14, -6, (1.7, -0.5, 0.0), x=0.15, y=-0.95, z=0.35, blade=-168, tilt=-14),
        12: P(-120, 20, -6, (1.7, -0.7, -0.4), y=-1.25, z=0.0, blade=-140, tilt=-20),
        17: P(-90, 22, 4, (0.5, -0.4, -1.1), x=0, y=-1.15, z=-1.1, blade=-28, tilt=4),
        21: P(-60, 14, 6, (0.6, -0.1, -1.1), y=-0.95, z=-1.2, blade=4, tilt=24),
        34: P(-42, 4, 8, (0.6, 0.25, -1.0), y=-0.85, z=-1.15, blade=28, tilt=36)}, blows=(17,))
    c.hands(17, True, at=-1.9, over=4)
    c.mark("windup", 9)
    c.mark("trail_on", 11)
    c.mark("trail_off", 23)
    c.mark("recover", 34)
    c.guard(52, "inout")
    c.step("left_foot", 3, 8, (-0.75, -1.3, 0, -8), 0.3)
    c.step("left_foot", 10, 17, (-0.8, -2.0, 0, -10), 0.5)
    c.travel(9, 18, 1.8)
    c.mark("cancel", 25)
    return c


def m1_2():
    """Arrow: a small circle, the whole spear drawn back to the ear, then the front hand lets go and he is one line."""
    c = Spear("spear_m1_2", 56)
    take(c, m1_1(), 25)

    def arrow(lean, y):
        return L(30, lean, -30, 1 + 0.35 * (28 - lean), far=2.05, x=-0.1, y=y, z=-1.75, blade=-30, tilt=0.35 * (28 - lean))

    c.sweep({
        0: {},
        6: P(-48, -2, 2, (1.3, 0.3, -0.9), y=-0.7, z=-0.35, blade=-20, tilt=46),
        9: P(-70, -5, 0, (1.9, 0.35, -0.9), y=-0.85, z=0.1, blade=-14, tilt=24),
        12: P(-92, -8, 0, (2.0, 0.35, -0.75), x=0.25, y=-0.95, z=0.5, blade=-24, tilt=6),
        15: P(-100, -10, -3, (2.0, 0.4, 0.5), x=0.3, y=-0.95, z=0.7, blade=-26, tilt=2),
        **settle(19, 40, arrow, 30, -1.3)}, blows=(19,))
    c.hands(19, False, at=-1.0, over=4)
    free(c, 17, (-0.3, 0.0, -0.95))
    free(c, 19, (-0.75, 0.15, 0.65), (0, 0, 1))
    free(c, 24, (-0.7, 0.3, 0.65), (0, 0, 1))
    free(c, 33, (-0.6, -0.1, 0.5))
    c.hands(51, True, at=-1.9, over=8)
    c.mark("windup", 12)
    c.mark("trail_on", 16)
    c.mark("trail_off", 23)
    c.mark("recover", 36)
    c.guard(56, "inout")
    c.step("left_foot", 4, 10, (-0.7, -1.0, 0, -8), 0.3)
    c.step("left_foot", 14, 19, (-0.75, -2.5, 0, 6), 0.55)
    c.travel(14, 21, 2.0)
    c.mark("cancel", 27)
    return c


def m1_3():
    """Chin: sinks onto the pulled spear, then the butt comes up on the right side as the rear foot walks through."""
    c = Spear("spear_m1_3", 58)
    take(c, m1_2(), 27)
    c.sweep({
        0: {},
        9: P(-68, 24, -6, (1.3, -0.8, -0.6), x=0.15, y=-1.5, z=-0.3, blade=4, tilt=10),
        13: P(-20, 24, -6, (1.4, -0.9, -0.8), y=-1.5, z=-0.6, blade=50, tilt=4),
        20: P(42, -8, 4, (1.4, 0.5, -1.4), x=-0.1, y=-0.65, z=-1.2, blade=140, tilt=-34),
        24: P(52, -14, 6, (1.4, 0.75, -1.3), y=-0.5, z=-1.2, blade=148, tilt=-42),
        40: P(56, -8, 6, (1.4, 0.65, -1.25), y=-0.7, z=-1.15, blade=152, tilt=-38)}, blows=(20,))
    c.hands(14, True, at=-1.6, over=7)
    c.key(6, head=(8, 0, 0))
    c.mark("windup", 10)
    c.mark("trail_on", 14)
    c.mark("trail_off", 25)
    c.mark("recover", 42)
    c.guard(58, "inout")
    c.step("right_foot", 11, 20, (0.85, -1.9, 0, 0), 0.6)
    c.step("left_foot", 24, 30, (-0.9, 0.2, 0, -50), 0.15)
    c.travel(12, 21, 1.8)
    c.mark("cancel", 28)
    return c


def m1_4():
    """Coil: one arm out, two turns to the left. A flat cut at the waist, then the second comes up into a crane."""
    c = Spear("spear_m1_4", 71)
    c.lead = (4, 2)
    c.hips_first = [(7, 0), (13, 34), (19, 56), (23, 0), (27, 24), (31, 18), (36, 0)]
    take(c, m1_3(), 28)
    if c.seam["blade"] > -60:
        c.seam["blade"] -= 360
    out = (2.9, 0.1, -0.6)
    c.sweep({
        0: {},
        4: P(14, 6, 0, (2.7, 1.1, -1.2), blade=-220, tilt=28),
        9: P(-72, 16, -8, (2.6, -0.3, 0.2), x=0.1, y=-1.3, z=-0.4, blade=-196, tilt=-8),
        19: P(28, 16, -8, (2.9, 0.1, -0.9), x=0, y=-1.0, z=-1.2, blade=-28, tilt=-2),
        25: P(222, 14, -4, out, y=-1.25, z=-1.2, blade=166, tilt=-14),
        31: P(382, 4, 8, (2.6, 0.4, -1.1), y=-0.75, z=-1.3, blade=322, tilt=14),
        36: P(446, -4, 10, (1.6, 0.9, -1.1), y=-0.45, z=-1.3, blade=405, tilt=40),
        54: P(452, -6, 10, (1.2, 0.95, -1.0), y=-0.6, z=-1.3, blade=418, tilt=50)}, blows=(19, 31))
    c.hands(8, False, at=-1.6, over=4)
    free(c, 9, (0.2, 0.0, -1.0))
    free(c, 16, (-1.0, 0.1, 0.1), (-1, 0, 0))
    free(c, 30, (-1.0, 0.25, 0.1), (-1, 0, 0))
    free(c, 40, (-0.7, 0.3, -0.5))
    # a travelling clip takes its feet from step() alone: they walk round under the turn, then the crane
    c.step("left_foot", 10, 17, (-0.9, -0.5, 0, 20), 0.6)
    c.step("right_foot", 13, 21, (1.0, 0.7, 0, -40), 0.9)
    c.step("left_foot", 22, 29, (-0.8, -0.7, 0, 0), 0.5)
    c.step("right_foot", 25, 36, (0.6, -0.55, 1.3, 0), 0.8)
    c.step("right_foot", 58, 66, (1.0, 0.8, 0, -55), 0.2)
    c.mark("windup", 9)
    c.mark("trail_on", 12)
    c.mark("trail_off", 37)
    c.mark("recover", 52)
    c.guard(71, "inout", turns=1)
    c.travel(12, 20, 1.6)
    c.travel(22, 32, 1.0)
    c.mark("cancel", 43)
    return c


def m1_5():
    """Gate: a hop, the spear wheels over his head, hangs behind him, and he falls down the length of it."""
    c = Spear("spear_m1_5", 84, feel="heavy")
    take(c, m1_4(), 43)
    start = c.seam["blade"]

    def gate(lean, y):
        back = 30 - lean
        return P(-106, lean, -8, (0.7, 1.0, -1.0), x=0, y=y, z=-1.6, blade=308, tilt=-37 + 0.6 * back)

    c.sweep({
        0: {},
        8: P(20, 16, 0, (1.3, 0.8, -1.0), y=-1.15, z=-0.6, blade=start + 70, tilt=20),
        13: P(30, -2, 0, (0.7, 1.7, -0.8), y=-0.2, z=-0.6, blade=190, tilt=16),
        18: P(-10, -8, 0, (0.9, 1.8, -0.5), y=0.55, z=-0.7, blade=310, tilt=30),
        23: P(-66, -20, 0, (1.3, 1.6, 0.1), x=0.1, y=0.9, z=-0.6, blade=360, tilt=78),
        26: P(-74, -22, 0, (1.3, 1.6, 0.1), y=0.8, z=-0.8, blade=352, tilt=56),
        **settle(31, 49, gate, 20, -1.4),
        59: P(-60, 4, 0, (1.0, 0.3, -1.1), y=-0.95, z=-1.3, blade=354, tilt=44),
        70: P(-62, 6, 0, (0.9, 0.0, -1.0), y=-0.8, z=-1.0, blade=356, tilt=36)}, blows=(31,))
    c.hands(8, False, at=-1.6, over=5)
    free(c, 10, (-0.5, 0.2, -0.8))
    free(c, 18, (-0.9, 0.5, 0.0), (-1, 0, 0))
    free(c, 24, (-0.4, 0.6, -0.7))
    c.hands(28, True, at=-2.1, over=4)
    c.key(24, head=(-10, 0, 0))
    c.key(33, "out", head=(14, 0, 0))
    c.key(44, head=(-2, 0, 0))
    c.mark("windup", 14)
    c.mark("trail_on", 24)
    c.mark("trail_off", 35)
    c.mark("recover", 64)
    c.guard(84, "inout")
    c.step("right_foot", 2, 9, (0.9, 0.4, 0, -30), 0.3)
    c.step("right_foot", 13, 30, (1.1, 1.0, 0, -60), 1.5)
    c.step("left_foot", 14, 31, (-0.7, -2.7, 0, 0), 1.7)
    c.travel(16, 33, 2.8)
    c.heave(36, 54, 0.24, 4.5)
    c.mark("cancel", 45)
    return c


# ---------------------------------------------------------------- the air
TUCK = ((0.55, -0.75, 2.05, 0), (-0.55, -0.35, 1.8, 0))


def air1():
    """Falling Feather: knees up, one whole turn with the arm and the shaft in one flat line, then he opens."""
    c = Spear("spear_air1", 51)
    c.hips_first = [(5, 0), (11, 40), (18, 45), (28, 30), (36, 0)]
    c.guard(0)
    c.key(0, grip=1, grip_at=-1.9)

    def flat(yaw, lean=8, y=-0.3, **rest):
        return P(yaw, lean, -6, (2.9, 0.45, -0.7), y=y, x=0, z=-0.2, **rest)

    c.sweep({
        0: {},
        7: P(-90, 14, -8, (2.3, 0.0, 0.3), y=-0.55, z=0.1, x=0, blade=-188, tilt=18),
        14: flat(-27, blade=-126, tilt=10, y=0.1),
        20: flat(73, blade=-20, tilt=8, y=0.35),
        26: flat(185, blade=92, tilt=12, y=0.35),
        32: flat(291, lean=2, blade=200, tilt=18, y=0.15),
        40: P(320, -10, 10, (2.2, 0.9, -0.9), y=0.0, z=-0.2, blade=335, tilt=32)}, blows=(20,))
    c.hands(6, False, at=-1.9, over=4)
    free(c, 7, (0.1, 0.0, -1.0))
    free(c, 14, (-1.0, 0.2, 0.1), (-1, 0, 0))
    free(c, 34, (-0.9, 0.5, -0.1), (-1, 0, 0))
    c.hands(45, True, at=-1.9, over=7)
    c.key(2, ride=0, gaze=1, right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"])
    c.key(9, "out", ride=1, gaze=0.4, right_foot=(0.6, -0.7, 1.9, 0), left_foot=(-0.8, 0.6, 0.4, 0))
    c.key(30, ride=1, gaze=0.2, right_foot=(0.6, -0.8, 1.9, 0), left_foot=(-0.9, 0.9, 0.3, 0))
    c.key(38, "out", ride=1, gaze=1, right_foot=(1.2, 0.9, 0.7, -30), left_foot=(-1.0, -1.1, 0.5, 0))
    c.key(45, "inout", ride=0, gaze=1, right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"])
    c.standing = True
    c.mark("spin", 8)
    c.mark("trail_on", 12)
    c.mark("trail_off", 30)
    c.mark("recover", 36)
    c.guard(51, "inout", turns=1)
    return c


AIR = ("pitch", "yaw", "roll", "cx", "cy", "cz", "arm", "lift", "slide", "baz", "bel", "inn")


def whirl(c, rows, first, last):
    """The middle of the torso is placed (cx, cy, cz); fist (arm, lift) and blade (baz, bel) are seen by the torso, so
    they go round with it however it turns."""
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
        path.append((f, hips, torso, hand, aim))
    go = []
    for i, p in enumerate(path):
        a, b = path[max(0, i - 1)][4], path[min(len(path) - 1, i + 1)][4]
        go.append((p[0], p[4], tuple((y - x) / 2 for x, y in zip(a, b))))
    edges = least_roll(go, None, getattr(c, "edge", None))
    for (f, hips, torso, hand, aim), e in zip(path, edges):
        c.key(f, "linear", hips=hips, right=torso.inv() * R.grasp(hand, aim, e))
    c.edge = edges[-1]


def air2():
    """Nail Down: head over heels, a half twist, a dead hang, then he drops behind the point and kneels on the shaft."""
    c = Spear("spear_air2", 78, feel="heavy")
    c.guard(0)
    c.key(0, grip=1, grip_at=-1.9)
    c.planted_tip = (31, 62)
    whirl(c, {
        2: dict(pitch=4, yaw=-50, roll=0, cx=0, cy=-0.5, cz=0, arm=10, lift=-55, slide=0.1, baz=55, bel=-4),
        6: dict(pitch=50, yaw=-30, cy=0.4, arm=20, lift=-20, baz=70, bel=6, slide=0.3),
        12: dict(pitch=190, yaw=-10, cy=1.0, cz=-0.2, arm=25, lift=-10, baz=85, bel=8),
        18: dict(pitch=352, yaw=40, cy=0.9, arm=10, lift=40, baz=40, bel=50, slide=0.4),
        23: dict(pitch=338, yaw=130, cy=1.3, cz=0.1, arm=20, lift=100, baz=40, bel=72, slide=0.5),
        27: dict(pitch=330, yaw=280, cy=1.55, cz=0.3, arm=30, lift=108, baz=50, bel=66, slide=0.45),
        30: dict(pitch=346, yaw=272, cy=1.3, cz=-0.2, arm=45, lift=90, baz=62, bel=10),
        34: dict(pitch=390, yaw=292, cy=-1.3, cz=-1.0, arm=40, lift=94, slide=0.4, baz=36, bel=-27),
        38: dict(pitch=394, yaw=292, cy=-1.5, cz=-1.05, arm=40, lift=92, baz=36, bel=-29),
        45: dict(pitch=386, yaw=294, cy=-1.3, cz=-1.0, arm=40, lift=96, baz=36, bel=-27),
        55: dict(pitch=390, yaw=294, cy=-1.42, cz=-1.0, arm=40, lift=94, baz=36, bel=-29),
        62: dict(pitch=382, yaw=290, cy=-1.2, cz=-0.8, arm=40, lift=20, slide=0.3, baz=62, bel=6),
    }, 2, 62)
    c.key(2, ride=0, gaze=1, right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"])
    c.key(8, "out", ride=1, gaze=0, right_foot=TUCK[0], left_foot=TUCK[1])
    c.key(18, ride=1, gaze=0, right_foot=TUCK[0], left_foot=TUCK[1])
    c.key(26, "out", ride=1, gaze=0.5, right_foot=(0.6, 0.9, 1.2, 0), left_foot=(-0.6, -0.5, 1.7, 0))
    c.key(33, "in", ride=0, gaze=1, right_foot=(1.0, 0.9, 0, -30), left_foot=(-0.8, -1.9, 0, 0))
    c.key(60, ride=0, gaze=1, right_foot=(1.0, 0.9, 0, -30), left_foot=(-0.8, -1.9, 0, 0))
    c.key(8, head=(-15, 0, 0))
    c.key(30, head=(6, 0, 0))
    c.key(36, "out", head=(26, 0, 0))
    c.key(56, head=(18, 0, 0))
    c.key(70, head=(0, 0, 0))
    c.standing = True
    c.mark("spin", 8)
    c.mark("trail_on", 28)
    c.mark("hit1", 34)
    c.mark("trail_off", 38)
    c.mark("recover", 64)
    c.guard(78, "inout", turns=1)
    return c


# ---------------------------------------------------------------- standing and going
def idle():
    """Ready: low and side on. The point draws a slow small circle, as if feeling for the other man."""
    n = 168
    c = Spear("spear_idle", n, loop=True)
    for f in range(0, n + 1, 3):
        a = tau * f / n
        breath, late, shift = sin(2 * a), sin(2 * a - 0.9), sin(a)
        c.key(f, "linear", hips=(0.05 + 0.09 * shift, -0.44 + 0.06 * breath, 0.05 - 0.08 * cos(a), -6 + 1.6 * breath, -62 + 3 * sin(a - 0.5), 1.5 * shift),
              head=(2 - 2 * breath, 5 * sin(a + 0.6), 0), grip=1, grip_at=-1.9,
              right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"],
              right=fist("right", (0.3 + 0.03 * shift, -0.75 + 0.04 * late, 0.1), way(-28 + 3.5 * sin(2 * a), -13 + 3.5 * cos(2 * a)),
                         (0, -0.9, -0.4), 0.1))
    return c


def walk():
    """Side on as he stands, the spear held the same way, riding each footfall."""
    n = 32
    base = M.stride("spear_walk", n, dict(
        weapon="spear", home=STANCE, duty=0.36, front=-1.25, back=1.4, heel=0.7, lift=0.55, wide=0.4, high=-0.26,
        bounce=0.11, sway=0.08, lean=9, nod=1.5, twist=5, turn=-56, roll=3, drag=1.0, dip=0.04, aim=-28, rock=0, tip=-6,
        swing=0, grip=-1.9, look=3))
    c = Spear("spear_walk", n, loop=True)
    for name, keys in base.tracks.items():
        c.tracks[name] = list(keys)
    c.marks.update(base.marks)
    for f in range(n + 1):
        late = sin(2 * tau * f / n - 1.0)
        c.key(f, "linear", grip=1, grip_at=-1.9,
              right=fist("right", (0.3, -0.75 + 0.06 * late, 0.1), way(-28 + 3 * sin(tau * f / n), -7 + 4 * late), (0, -0.9, -0.4), 0.1))
    return c


COMBO = {"m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
AIRS = {"air1": air1, "air2": air2}
CLIPS = {**COMBO, "air1": air1, "air2": air2, "idle": idle, "walk": walk}


# ---------------------------------------------------------------- the game's file
def block(name, clip):
    raw = pack(clip)
    raw.pop("travel", None)
    text = lua(name, raw)
    if getattr(clip, "travels", None):
        last = min(clip.length, max(b for _, b, _ in clip.travels) + 2)
        flat = []
        for f in sorted(set(range(0, last + 1, 2)) | {last}):
            flat += [f, 0, -round(clip.moved(f) * 1000)]
        assert text.endswith("\n\t},")
        text = text[:-4] + "\n\t\ttravel = { " + ", ".join(map(str, flat)) + " },\n\t},"
    return text


def export():
    path = os.path.join(HERE, "..", "..", "..", "..", "src", "shared", "Data", "Clips6Spear.luau")
    out = ["--!strict",
           "-- generated by art/combat/r6/races6/night_spear.py, never edited by hand: the spear's clips for the six block",
           "-- body (client/Body6.luau). a track is flat { frame, x, y, z (studs x 1000), qx, qy, qz, qw (x 10000), ... }",
           "return {"]
    out += [block("spear_" + n, make()) for n, make in CLIPS.items()] + ["} :: { [string]: any }", ""]
    with open(path, "w", newline="\n") as f:
        f.write("\n".join(out))
    chars = os.path.getsize(path)
    assert chars < 200000, chars
    print(path, chars, "characters")


if __name__ == "__main__":
    export()
