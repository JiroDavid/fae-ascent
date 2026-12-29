"""The clips of the felyn race. How to write one: docs/combat/AUTHORING.md

Felyn fights like a big cat: the spine leads, the paws land where the hands were, and the rhythm is never even: two
quick rakes, a twist through the air, three scratches, then a wait that is a little too long. A hand on the ground
carries weight, so it stays where it was put down.
"""
from math import sin, cos, radians, degrees, pi

import clip as base
import rigmath as rig
from clip import Clip as Plain, _sample, blade, guard, lift_heels

WEAPON = "claws"
# the ready stance, the same numbers as stance.ready in Data/Kits/felyn.luau: here too, so the clips do not wait for
# guards.json to be written again
base.GUARDS["felyn:claws"] = {
    "hips": [0, -0.78, 0.15, -36, -16, 3], "chest": [-12, -6, 3], "grip": 0,
    "right": [[1.95, -0.2, -0.55], [0.42, 0.5, -0.76], [0.75, -0.5, -0.4]],
    "left": [[-1.35, -1.95, -2.05], [-0.3, -0.02, -0.95], [-0.2, -1, -0.2]],
    "right_foot": [0.95, 0.75, 0, -34, 22], "left_foot": [-0.8, -0.45, 0, 14],
}
# degrees a joint may turn in one frame; above 60 the arm blinks instead of moving
FASTEST = 58
REACH, ARM, LEG = 1.66, 1.56, 1.735
# how far a knee may sink into the floor
DEEP = 0.17
# a palm on the ground, and up to where a hand counts as carrying weight
PALM, PAW = rig.FLOOR + 0.24, rig.FLOOR + 0.5
BLADE = blade(WEAPON)[1]


class Clip(Plain):
    """A clip that keeps itself honest: the hips sink until the feet reach the ground and rise until the knees are out of
    it, a paw on the ground does not move with them, claws do not dig in, no joint turns faster than FASTEST."""

    def __init__(self, name, length):
        super().__init__(name, WEAPON, length)
        self.known, self.up = None, None
        # how far a claw tip may go into the ground
        self.sink = -0.08

    def heave(self, frame):
        pose = super().sample(frame)
        if pose["ride"] > 0:
            return 0
        hips, up = list(pose["hips"]), 0
        for name, x in (("right_foot", 0.5), ("left_foot", -0.5)):
            while pose[name][2] <= 0.3:
                socket = rig.torso(hips, pose["chest"])[0].point((x, -0.2, 0))
                if rig.size(rig.sub((rig.sole(pose[name], (0, rig.CF())) * rig.FOOT).p, socket)) <= LEG or up < -1:
                    break
                hips[1] -= 0.02
                up -= 0.02
        for _ in range(40):
            whole, deep = rig.motion(hips), 0
            lower = rig.torso(hips, pose["chest"])[0]
            boxes = [(lower, "LowerTorso")]
            for name, x, side in (("right_foot", 0.5, "Right"), ("left_foot", -0.5, "Left")):
                ground = self.plant(pose[name], whole, x, 0)
                thigh, shin = rig.limb({}, lower, side + "Hip", side + "Knee", side + "Ankle", ground.p,
                                       lower.turn(self.knee(ground, whole, x)), True)
                boxes += [(thigh, side + "UpperLeg"), (shin, side + "LowerLeg")]
            for box, part in boxes:
                w, h, d = rig.SIZES[part]
                deep = max(deep, rig.FLOOR - box.p[1] + (abs(box.x[1]) * w + abs(box.y[1]) * h + abs(box.z[1]) * d) / 2)
            if deep <= DEEP:
                break
            hips[1] += 0.03
            up += 0.03
        return up

    @staticmethod
    def plant(spec, whole, x, ride):
        """The ankle of a foot, no further from the hip than the leg is long."""
        socket = whole.point((x, -1, 0))
        foot = rig.sole(spec, (ride, whole)) * rig.FOOT
        leg = rig.sub(foot.p, socket)
        return foot.at(rig.add(socket, rig.mul(rig.unit(leg), rig.clamp(rig.size(leg), 0.46, LEG))))

    @staticmethod
    def knee(ankle, whole, x):
        """The knee stays in the plane of the leg, bent forwards, a little outwards."""
        leg = whole.back(rig.sub(ankle.p, whole.point((x, -1, 0))))
        return rig.cross((1, 0, 0.4 if x > 0 else -0.4), rig.unit(leg))

    @staticmethod
    def free(hand):
        """0 for a paw on the ground, 1 for a hand in the air."""
        return rig.clamp((hand.p[1] - PAW) / 0.5, 0, 1)

    def sample(self, frame, resolved=True):
        pose = super().sample(frame, resolved)
        keys = repr([self.tracks[n] for n in ("hips", "chest", "right_foot", "left_foot", "ride")])
        if self.known != keys:
            up = [self.heave(f) for f in range(self.length + 1)]
            for _ in range(2):
                up = [up[0]] + [(a + 2 * b + c) / 4 for a, b, c in zip(up, up[1:], up[2:])] + [up[-1]]
            # the ends belong to the guard and to the hit before
            up = [u * min(1, f / 3, (self.length - f) / 6) for f, u in enumerate(up)]
            self.known, self.up = keys, up
        up, h = self.up[round(frame)], pose["hips"]
        pose["hips"] = (h[0], h[1] + up, *h[2:])
        if resolved:
            for name in ("right", "left"):
                hand = pose[name]
                pose[name] = hand.at(rig.add(hand.p, (0, up * self.free(hand), 0)))
        return pose

    def poses(self):
        out = [self.sample(f) for f in range(self.length + 1)]
        for name, knee, x in (("right_foot", "right_knee", 0.5), ("left_foot", "left_knee", -0.5)):
            for p in out:
                whole = rig.motion(p["hips"])
                ankle = self.plant(p[name], whole, x, p["ride"])
                p[name], p[knee] = ankle * rig.FOOT.inv(), self.knee(ankle, whole, x)
            balls = [p[name].point((0, 0, -0.4)) for p in out]
            moves = [abs(a[0] - b[0]) + abs(a[2] - b[2]) > 0.008 for a, b in zip(balls, balls[1:])]
            for f, p in enumerate(out[1:-1], 1):
                low = rig.FLOOR + 0.07 - balls[f][1]
                if (moves[f - 1] or moves[f]) and low > 0:
                    p[name] = p[name].at(rig.add(p[name].p, (0, low, 0)))
        before = [{n: p[n] for n in ("right", "left")} for p in out]
        out = lift_heels(out)
        for p, was in zip(out, before):
            upper = rig.torso(p["hips"], p["chest"])[1]
            for name, x in (("right", 1), ("left", -1)):
                hand, socket = p[name], upper.point((x, 0.563, 0))
                if self.free(was[name]) == 0:
                    hand = was[name]
                hand = hand.at((hand.p[0], max(hand.p[1], PALM), hand.p[2]))
                arm = rig.sub(hand.point((0, 0.125, 0)), socket)
                far = rig.clamp(rig.size(arm), 0.63, ARM)
                hand = hand.at(rig.add(hand.p, rig.mul(rig.unit(arm), far - rig.size(arm))))
                aim = rig.mul(hand.z, -1)
                low = (rig.FLOOR - self.sink - hand.p[1]) / BLADE
                if aim[1] < low:
                    flat = max(1e-6, (aim[0] ** 2 + aim[2] ** 2) ** 0.5)
                    wide = max(0, 1 - low * low) ** 0.5
                    hand = rig.grasp(hand.p, (aim[0] * wide / flat, low, aim[2] * wide / flat), rig.mul(hand.y, -1))
                p[name] = hand
        return out

    def solve(self):
        sides, frames, misses = {}, [], []
        for pose in self.poses():
            miss = {}
            frames.append(rig.solve(pose, sides, miss))
            misses.append(miss)
        for name in rig.ORDER:
            quats = [frames[0][name].quat()]
            for t in frames[1:]:
                q = t[name].quat()
                quats.append(q if sum(a * b for a, b in zip(quats[-1], q)) >= 0 else tuple(-c for c in q))
            fixed = {0, len(quats) - 1}
            for _ in range(400):
                calm = True
                for f in range(1, len(quats)):
                    angle = rig.quat_angle(quats[f - 1], quats[f])
                    if angle > FASTEST:
                        calm = False
                        a, b = quats[f - 1], quats[f]
                        too = (angle - FASTEST + 0.5) / angle
                        x, y = (0, too) if f - 1 in fixed else (too, 0) if f in fixed else (too / 2, too / 2)
                        quats[f - 1], quats[f] = rig.slerp(a, b, x), rig.slerp(b, a, y)
                if calm:
                    break
            for t, q in zip(frames, quats):
                t[name] = rig.from_quat(q, t[name].p)
        return frames, misses

    # ---- writing
    def stay(self, frame, *names):
        """Feet or paws stay where their last key put them until this frame."""
        for name in names or ("right_foot", "left_foot"):
            last = [k for k in self.tracks[name] if k[0] <= frame][-1]
            self.key(frame, pin=True, path="root", ease="linear", **{name: last[1]})
        return self

    def whirl(self, first, last, turn, at):
        """The hips on every frame: turn(x) is the rotation (a CF) and at(x) the place, x from 0 to 1. For rolls that
        pitch, yaw and roll cannot say in a straight line."""
        before = _sample(self._track("hips"), first)[3:]
        for f in range(first, last + 1):
            x = (f - first) / (last - first)
            now = [degrees(a) for a in rig.to_euler(turn(x))]
            same = [now, [180 - now[0], now[1] + 180, now[2] + 180]]
            same = [[b + (n - b + 180) % 360 - 180 for n, b in zip(way, before)] for way in same]
            now = min(same, key=lambda way: sum(abs(n - b) for n, b in zip(way, before)))
            before = now
            self.key(f, "linear", pin=True, hips=(*at(x), *now))
        return before


def hand(side, x, y, z, ax, ay, az, push):
    """A hand as if the body stood still, riding along with the chest, never further than the arm is long."""
    arm = (x - side, y - 0.763, z)
    far = rig.size(arm)
    if far > REACH:
        x, y, z = side + arm[0] * REACH / far, 0.763 + arm[1] * REACH / far, arm[2] * REACH / far
    return ((x, y, z), (ax, ay, az), push, "chest") if push else ((x, y, z), (ax, ay, az), "chest")


def R(x, y, z, ax, ay, az, push=None):
    return hand(1, x, y, z, ax, ay, az, push)


def L(x, y, z, ax, ay, az, push=None):
    return hand(-1, x, y, z, ax, ay, az, push)


def paw(x, z, turn=0, y=PALM):
    """A hand that stands on the ground, claws ahead; turn is to the left."""
    t = radians(turn)
    return ((x, y, z), (-sin(t), 0.02, -cos(t)), (0, -1, 0))


def ball(x, z, turn=0, heel=0, lift=0):
    """A foot by where its ball stands, so it can turn on the ball without sliding."""
    t = radians(turn)
    return (x + 0.4 * sin(t), z + 0.4 * cos(t), lift, turn, heel)


def along(points, f):
    """The value at frame f, straight between the frames given."""
    past = max(k for k in points if k <= f + 1e-6)
    ahead = min((k for k in points if k > f + 1e-6), default=past)
    return points[past] if ahead == past else points[past] + (points[ahead] - points[past]) * (f - past) / (ahead - past)


def follow(c, other, frame, turns=0):
    """Begin where the last hit of the combo opens; turns takes whole turns out again."""
    c.start_from(other, frame)
    v = c.tracks["hips"][0][1]
    c.key(0, pin=True, hips=(*v[:4], v[4] + 360 * turns, v[5]))
    return c


def m1_1():
    """Rake: the raised paw goes back a hand further, then down across the face while the front foot hops in."""
    c = Clip("m1_1", 34)
    c.guard(0)
    c.key(3, "out", hips=(0.2, -0.72, 0.42, -22, -44, 8), chest=(2, -28, 10), head=(-4, 6, -8),
          right=R(2.0, 1.75, 0.55, 0.45, 0.7, 0.55), left=L(-1.35, 0.2, -1.4, 0.2, -0.3, -0.85))
    c.key(6, "linear", hips=(0.22, -0.78, 0.5, -22, -50, 9), chest=(5, -34, 12),
          right=R(1.85, 1.9, 0.75, 0.4, 0.55, 0.75), left=L(-1.45, 0.1, -1.3, 0.0, -0.3, -0.9))
    c.key(3, left_foot=ball(-0.7, -0.85, 14))
    c.key(8, "inout", left_foot=ball(-0.65, -1.85, 6))
    c.key(9, "in", hips=(-0.06, -0.81, -0.53, -41, 9, -5), chest=(-13, 7, -9))
    c.key(7, "linear", right=R(1.95, 1.9, 0.35, 0.45, 0.85, 0.35, (0.2, 0.4, -0.9))).key(8, "linear", right=R(2.05, 1.5, -0.65, 0.4, 0.95, -0.1, (0.1, -0.1, -1)))
    c.hit(9, ease="linear", right=((1.75, 0.5, -2.3), (0.2, 0.72, -0.66), (0, -0.35, -1)))
    c.key(10, "linear", hips=(-0.1, -0.9, -0.62, -44, 20, -8), chest=(-16, 16, -12), pin=True)
    c.key(11, "linear", right=R(0.0, 0.7, -1.6, -0.8, 0.45, -0.4, (-0.4, 0.0, -1)))
    c.key(14, "out", hips=(-0.15, -1.0, -0.66, -46, 34, -10), chest=(-18, 30, -14), head=(4, -4, 8),
          right=R(-0.95, 0.35, -1.05, -0.96, 0.1, -0.05, (0, 0.35, -0.9)), left=L(-2.2, -0.9, 0.0, -0.45, -0.35, 0.82))
    c.key(8, "linear", left=L(-1.65, 0.0, -1.0, -0.2, -0.3, -0.9)).key(11, "linear", left=L(-1.75, -0.6, 0.0, -0.6, -0.4, -0.1))
    c.mark("trail_on", 6).mark("trail_off", 14)
    c.key(20, "linear", hips=(-0.16, -1.04, -0.64, -47, 38, -10), chest=(-19, 33, -15),
          right=R(-0.95, 0.25, -1.05, -0.96, 0.08, 0.05, (0, 0.35, -0.9)), left=L(-2.25, -0.95, 0.1, -0.45, -0.3, 0.85))
    c.stay(20, "left_foot")
    c.key(5, right_foot=ball(0.95, 0.35, -34, 22)).key(8, "linear", right_foot=ball(0.95, 0.15, -32, 10, 0.45)).key(11, "linear", right_foot=ball(0.95, 0.0, -30, 32))
    c.stay(20, "right_foot")
    c.mark("recover", 20)
    c.key(26, right=R(0.7, 0.0, -1.55, -0.15, 0.1, -1))
    c.guard(34)
    return c


def m1_2():
    """Rip: out of the crouch the other paw comes up from the ground, through the ribs and past the chin, onto the toes."""
    c = Clip("m1_2", 38)
    follow(c, m1_1(), 17)
    c.key(3, "out", hips=(-0.25, -1.12, -0.35, -50, 50, -12), chest=(-20, 34, -14), head=(6, -8, 10),
          left=L(-1.7, -0.8, 0.95, -0.4, -0.4, 0.8), right=R(-0.2, -0.3, -1.4, -0.7, -0.4, -0.6, (0.6, 0.3, -0.7)))
    c.key(6, "linear", hips=(-0.26, -1.16, -0.3, -51, 54, -13), chest=(-20, 38, -15),
          left=L(-1.65, -0.8, 0.75, -0.35, -0.45, 0.85))
    c.stay(4, "left_foot", "right_foot")
    c.key(9, "inout", right_foot=ball(1.1, -1.15, -22))
    c.key(9, "in", hips=(0.0, -0.66, -0.6, -24, 0, 13), chest=(-6, -6, 20))
    c.hit(10, ease="in", left=L(-2.1, 1.35, -0.95, -0.4, 0.8, -0.45, (0, 1, -0.3)))
    c.key(8, "linear", left=L(-1.9, -0.7, -0.3, -0.4, -0.65, -0.6, (0, 0.3, -1)))
    c.key(6, "linear", right=R(1.0, 0.3, -1.4, -0.1, 0.2, -0.95)).key(8, "linear", right=R(1.9, -0.1, -0.7, 0.6, 0.0, -0.7)).key(10, "linear", right=R(1.75, -0.85, 0.25, 0.6, -0.65, 0.45))
    c.key(11, "linear", hips=(0.05, -0.38, -0.7, -10, -14, 9), chest=(8, -14, 14), pin=True)
    c.key(12, "linear", left=L(-1.35, 1.95, -0.95, 0.1, 0.95, -0.1, (0, 0.6, -0.8)))
    c.key(15, "out", hips=(0.1, -0.12, -0.72, 2, -28, 9), chest=(16, -26, 13), head=(-6, 4, -6),
          left=L(-0.7, 2.35, -0.45, 0.4, 0.8, 0.45, (0, 0.8, 0.3)), right=R(1.85, -0.55, 0.5, 0.45, -0.35, 0.8))
    c.key(14, left_foot=ball(-0.65, -1.85, 6)).key(15, "out", left_foot=ball(-0.65, -1.85, 6, 38), right_foot=ball(1.1, -1.15, -22, 25))
    c.mark("trail_on", 7).mark("trail_off", 15)
    c.key(22, "linear", hips=(0.1, -0.16, -0.7, 4, -31, 9), chest=(18, -30, 14), left=L(-0.65, 2.35, -0.3, 0.42, 0.72, 0.55, (0, 0.8, 0.3)),
          right=R(1.9, -0.55, 0.6, 0.5, -0.3, 0.8), left_foot=ball(-0.65, -1.85, 6, 38), right_foot=ball(1.1, -1.15, -22, 25))
    c.mark("recover", 22)
    c.guard(38)
    return c


def m1_3():
    """Corkscrew: dives off both legs and rolls once round his own spine, a paw on every half turn."""
    c = Clip("m1_3", 56)
    follow(c, m1_2(), 19)
    c.key(4, "inout", hips=(0.0, -1.0, -0.4, -42, -16, 6), chest=(-14, -14, 4), head=(6, 0, 0), right=R(1.6, -0.6, 0.3, 0.4, -0.4, 0.8))
    c.key(7, "inout", left=L(-0.6, 0.7, -1.3, 0.6, 0.6, -0.5))
    c.key(6, "linear", hips=(0.0, -1.06, -0.4, -46, -10, 6), chest=(-14, -14, 4), right=R(1.6, -0.55, 0.4, 0.4, -0.35, 0.85))
    c.stay(6, "left_foot", "right_foot")
    c.key(6, ride=0).key(10, "linear", ride=1)
    c.key(8, "linear", right_foot=ball(0.7, -1.0, -14, 0, 0.4), left_foot=ball(-0.6, -1.6, 6, 0, 0.6)).key(9, "linear", left_foot=(-0.55, -0.6, 0.8, 0, 0))
    c.key(10, "linear", right_foot=(0.5, 0.5, 0.35, 0, 0), left_foot=(-0.5, 0.0, 0.1, 0, 0))

    # gathers, half a turn at once, floats, and the other half
    turns = {8: 0, 10: 0.03, 11: 0.08, 12: 0.11, 13: 0.25, 14: 0.43, 15: 0.52, 16: 0.56, 17: 0.59, 18: 0.62, 19: 0.68,
             20: 0.79, 21: 0.91, 22: 0.98, 25: 1}

    def roll(x):
        lean = -74 + 14 * x
        return rig.rz(2 * pi * along(turns, 8 + 17 * x)) * rig.rx(radians(lean)) * rig.ry(radians(-10 * (1 - x)))

    def fly(x):
        return (0.0, -0.8 + 0.25 * x + 2.3 * sin(pi * min(1, x * 1.02)) ** 0.8, -0.35 - 0.75 * x)
    c.whirl(8, 25, roll, fly)
    c.key(9, "linear", chest=(-8, -20, 0), gaze=1).key(11, "linear", gaze=0.2)
    c.key(11, "linear", right=R(1.5, 1.7, 0.7, 0.4, 0.5, 0.75), left=L(-0.6, 0.8, -1.3, 0.4, 0.85, -0.3))
    c.key(12, "linear", right=R(1.5, 1.55, 1.0, 0.25, 0.3, 0.9))
    c.key(13, "linear", chest=(-6, 24, 0))
    c.hit(14, ease="in", right=R(2.3, 1.5, -0.7, 0.75, 0.6, -0.4, (-0.4, 0.8, 0.3)), left=L(-2.35, 1.2, -0.3, -0.9, 0.35, -0.1))
    c.key(16, "linear", right=R(2.45, 1.0, -0.6, 0.85, 0.3, -0.45, (-0.4, 0.8, 0.3)), left=L(-1.9, 1.3, 0.3, -0.6, 0.6, 0.4, (-0.5, -0.1, -0.8)), chest=(-4, 30, 0))
    c.key(19, "linear", right=R(2.2, 1.6, -0.5, 0.6, 0.75, -0.3)).key(21, "linear", right=R(2.1, 1.5, -0.7, 0.75, 0.4, 0.45))
    c.key(18, "linear", left=L(-1.6, 1.8, 0.4, -0.5, 0.75, 0.45, (-0.5, 0, -0.85)))
    c.key(19, "linear", left=L(-1.7, 1.7, 0.75, -0.4, 0.45, 0.8, (-0.7, 0, -0.5)))
    c.key(20, "linear", chest=(-6, -22, 0))
    c.hit(21, ease="in", left=L(-2.35, 1.5, -0.55, -0.8, 0.5, 0.3, (-0.5, 0.2, -0.8)))
    c.key(14, "linear", right_foot=(0.75, 0.2, 0.05, 0, 0), left_foot=(-0.75, 0.65, 0.2, 0, 0))
    c.key(20, "linear", right_foot=(0.6, -0.4, 0.75, 0, 0), left_foot=(-0.5, 0.55, 0.25, 0, 0))
    c.key(23, "out", left=L(-2.1, 1.3, -1.0, -0.6, 0.4, 0.6, (-0.5, 0.2, -0.8)), right=R(2.1, 1.4, -0.8, 0.7, 0.4, 0.5))
    c.key(24, "linear", gaze=0.5)
    # down on the front paws first, the back legs swing under
    c.key(25, "linear", left=L(-1.55, 1.25, -1.35, -0.05, 0.75, -0.65), right=R(1.35, 1.6, -1.2, 0.0, 0.95, -0.4)).key(27, "linear", path="root", left=paw(-1.75, -2.85, 24)).key(27, "in", path="root", right=paw(1.6, -2.6, -26))
    c.key(26, "linear", hips=(0.0, -0.5, -1.15, -66, 0, 352), chest=(-6, 0, 0), ride=0.6)
    c.key(28, "linear", ride=0, gaze=1, right_foot=ball(1.0, -0.35, -26, 30), left_foot=ball(-1.0, 0.55, 26, 40))
    c.key(31, "out", hips=(0.0, -1.05, -0.85, -58, 4, 356), chest=(-16, 6, -4), head=(8, 0, 0))
    c.key(38, "inout", hips=(0.06, -0.88, -0.8, -52, 8, 351), chest=(-6, 10, -8), head=(4, 10, -4),
          right_foot=ball(1.0, -0.35, -26, 30), left_foot=ball(-1.0, 0.55, 26, 40))
    c.stay(37, "right", "left")
    c.mark("trail_on", 11).mark("trail_off", 24).mark("land", 27).mark("recover", 38)
    pose = guard(WEAPON)
    c.guard(56, hips=(*pose["hips"][:5], pose["hips"][5] + 360))
    return c


def m1_4():
    """Frenzy: three scratches out of the crouch, short, short, long, hopping forward with every one."""
    c = Clip("m1_4", 52)
    follow(c, m1_3(), 32)
    h = c.tracks["hips"][0][1]
    c.key(0, pin=True, hips=(*h[:5], h[5] - 360))
    c.key(3, "out", hips=(0.1, -0.85, -0.6, -36, -22, 4), chest=(-6, -14, 4), right=R(1.95, 0.9, -0.1, 0.55, 0.6, 0.2),
          left=L(-1.6, 0.25, -1.1, -0.2, 0.2, -0.95))
    c.key(5, "linear", right=R(1.75, 1.2, 0.8, 0.45, 0.3, 0.85))
    c.key(6, "in", hips=(0.0, -0.9, -0.95, -42, 0, 0), chest=(-10, 6, -4))
    c.hit(7, ease="in", right=R(2.4, 1.5, -0.7, 0.6, 0.8, 0.1, (0, 0.3, -1)), left=L(-1.9, 0.55, -0.2, -0.6, 0.35, -0.35))
    c.key(9, "linear", right=R(1.5, 1.35, -1.5, -0.1, 0.55, -0.85, (-1, -0.2, 0))).key(8, "linear", left=L(-1.9, 0.75, 0.35, -0.6, 0.4, 0.3))
    c.key(9, "linear", left=L(-1.8, 0.95, 0.85, -0.45, 0.35, 0.8), hips=(-0.05, -0.98, -1.0, -44, 16, 6), chest=(-10, 14, 4))
    c.key(12, "in", hips=(0.15, -1.05, -1.2, -36, -14, -10), chest=(-8, -12, -12))
    c.hit(12, ease="in", left=L(-2.45, 1.6, -0.5, -0.85, 0.85, -0.1, (0.3, -0.5, 0.7)))
    c.key(14, "out", left=L(-2.45, 1.2, -0.6, -0.95, 0.5, -0.1, (0.5, -0.5, 0.5)))
    c.key(18, "inout", left=L(-1.7, 0.9, -1.3, -0.1, 0.6, -0.75))
    c.key(15, "out", hips=(0.15, -1.1, -1.05, -48, -30, 8), chest=(-16, -26, 8))
    c.key(17, "linear", hips=(0.15, -1.12, -1.05, -48, -34, 8), chest=(-16, -30, 8))
    c.key(17, "inout", right=R(1.85, -0.6, 0.55, 0.55, -0.35, 0.75, (0.1, -0.9, -0.5)))
    c.key(20, "in", hips=(0.0, -0.75, -1.35, -32, -6, 8), chest=(-6, -8, 14))
    c.hit(21, ease="in", right=R(2.3, 1.75, -0.9, 0.5, 0.85, -0.2, (0, 0.3, -1)), left=L(-2.2, 0.3, -0.7, -0.8, 0.3, -0.45))
    c.key(23, "linear", right=R(1.2, 2.1, -0.95, -0.1, 0.95, -0.3, (-0.3, 0, -1)))
    c.key(26, "out", hips=(-0.1, -0.6, -1.42, -22, 18, -10), chest=(4, 14, -12), head=(0, -4, 8),
          right=R(0.1, 2.2, -0.6, -0.6, 0.8, 0.1, (0, 0.1, -1)), left=L(-2.3, -0.4, 0.5, -0.8, -0.35, 0.5))
    c.key(34, "linear", hips=(-0.1, -0.66, -1.4, -24, 21, -10), chest=(4, 17, -13), right=R(0.05, 2.15, -0.55, -0.64, 0.72, 0.2, (0, 0.1, -1)),
          left=L(-2.3, -0.4, 0.6, -0.8, -0.3, 0.55))
    # every scratch has a hop of its own
    c.key(2, right_foot=ball(1.0, -0.35, -26, 30), left_foot=ball(-1.0, 0.55, 26, 40))
    c.key(6, "inout", left_foot=ball(-0.8, -1.5, 12))
    c.key(7, right_foot=ball(1.0, -0.35, -26, 30)).key(11, "inout", right_foot=ball(0.85, -2.0, -10))
    c.key(15, left_foot=ball(-0.8, -1.5, 12)).key(20, "inout", left_foot=ball(-0.85, -2.75, 10))
    c.key(24, right_foot=ball(0.85, -2.0, -10, 25))
    c.stay(34, "left_foot", "right_foot")
    c.mark("trail_on", 4).mark("trail_off", 26).mark("recover", 34)
    c.guard(52)
    return c


def m1_5():
    """Maul: rears up on the hind legs, stands there a beat too long, and comes down with both paws and all the weight."""
    c = Clip("m1_5", 78)
    follow(c, m1_4(), 32)
    c.key(5, "linear", right=R(1.0, 2.2, -0.9, 0.2, 0.95, -0.1), left=L(-1.9, 0.9, -0.6, -0.5, 0.8, -0.1))
    c.key(9, "out", hips=(0.0, 0.05, -0.85, 14, -10, 4), chest=(22, -8, 4), head=(-18, 0, 0),
          right=R(1.75, 2.2, -0.2, 0.4, 0.9, 0.2), left=L(-1.75, 2.1, -0.3, -0.5, 0.85, 0.15))
    c.key(19, "linear", hips=(0.0, 0.16, -0.72, 19, -14, 5), chest=(28, -12, 5), head=(-24, 0, 0),
          right=R(1.55, 2.35, -0.05, 0.35, 0.9, 0.35), left=L(-1.55, 2.3, -0.15, -0.45, 0.88, 0.25))
    c.key(2, right_foot=ball(0.85, -2.0, -10, 25), left_foot=ball(-0.85, -2.75, 10))
    c.key(8, "inout", left_foot=ball(-0.75, -1.3, 16, 20)).key(10, "inout", right_foot=ball(0.8, -0.6, -22, 25))
    c.stay(19)
    c.mark("windup", 9)
    # off the ground, knees up, everything folds forward over the paws
    c.key(23, "linear", right_foot=ball(0.75, -0.75, -16, 0, 0.8), left_foot=ball(-0.7, -1.0, 12, 0, 0.95))
    c.key(23, "inout", hips=(0.0, 0.5, -0.85, -8, -10, 2), chest=(8, -8, 3))
    c.key(23, "linear", right=R(1.7, 2.35, 0.3, 0.35, 0.8, 0.45), left=L(-1.6, 2.2, 0.2, -0.45, 0.8, 0.35))
    c.key(26, "in", hips=(0.0, -0.6, -0.98, -56, -14, -8), chest=(-18, -4, -10), head=(18, 0, 0))
    c.hit(27, ease="in", right=((2.3, -1.35, -2.35), (0.62, -0.25, -0.72), (0, -1, -0.2)), left=((-1.75, 0.6, -2.7), (-0.5, 0.45, -0.75), (0, -1, -0.2)))
    c.key(27, "linear", right_foot=ball(1.05, 0.05, -24, 25), left_foot=ball(-1.0, 0.25, 22, 30))
    c.key(28, "linear", hips=(0.0, -0.8, -1.0, -60, -10, -3), chest=(-20, 0, -4), pin=True)
    # the claws are dragged back through the dirt, the right one further
    c.key(28, "linear", path="root", right=paw(1.85, -2.9, -12)).key(30, "linear", path="root", left=paw(-1.5, -3.1, 10))
    c.key(37, "out", path="root", right=paw(2.4, -1.95, -52), left=paw(-1.45, -2.95, 10))
    c.key(37, "out", hips=(0.1, -0.52, -0.2, -84, -4, 3), chest=(8, -6, 2), head=(10, 0, -6))
    c.key(48, "linear", hips=(0.12, -0.46, -0.1, -87, -10, 8), chest=(10, -22, 14), head=(14, 12, -16))
    c.stay(48, "right", "left")
    c.stay(52, "right_foot", "left_foot")
    c.mark("trail_on", 22).mark("trail_off", 33).mark("land", 28).mark("recover", 48)
    c.guard(78)
    return c


def q():
    """Pounce: front low, seat high, a wriggle, and he is in the air; the right paw lands first and he skids in sideways."""
    c = Clip("q", 72)
    c.guard(0)
    c.key(4, "out", path="root", right=paw(1.1, -2.35, -8), left=paw(-1.1, -2.6, 8))
    c.key(4, "out", hips=(0.0, -0.42, 0.55, -92, -4, 4), chest=(6, -4, 3), head=(6, 0, 0))
    c.key(3, right_foot=ball(0.95, 0.35, -34, 22), left_foot=ball(-0.8, -0.85, 14))
    c.key(7, "inout", left_foot=ball(-0.85, 0.45, 20, 18), right_foot=ball(0.95, 0.35, -28, 18))
    c.key(7, "inout", hips=(0.38, -0.38, 0.62, -95, 10, -14), chest=(8, 8, -8))
    c.key(10, "inout", hips=(-0.36, -0.38, 0.68, -96, -11, 14), chest=(8, -8, 8))
    c.key(13, "inout", hips=(0.04, -0.75, 0.8, -84, 0, 0), chest=(-2, 0, 0), head=(2, 0, 0))
    c.stay(13, "right", "left")
    c.stay(14, "right_foot", "left_foot")
    c.mark("windup", 4).mark("leap", 15)
    c.key(14, ride=0).key(17, "linear", ride=1)
    c.key(17, "linear", right_foot=(0.45, 0.35, 0.05, 0, 0), left_foot=(-0.5, 0.75, 0.35, 0, 0))
    c.key(20, "out", hips=(0.0, 1.05, -0.4, -74, -20, 10), chest=(18, -18, 8), head=(0, 0, 0))
    c.key(20, "linear", right=R(1.85, 2.0, 0.5, 0.35, 0.8, 0.45), left=L(-1.2, 2.3, -0.7, 0.05, 0.95, -0.3))
    c.key(17, "linear", right=R(1.5, 1.6, -0.9, 0.2, 0.9, -0.3), left=L(-1.3, 1.9, -0.9, -0.1, 0.9, -0.4))
    c.key(22, "linear", right=R(1.5, 1.7, 1.0, 0.0, -0.1, 1))
    c.key(22, "linear", right_foot=(0.5, 0.75, 0.6, 0, 0), left_foot=(-0.5, -0.5, 0.9, 0, 0))
    c.key(23, "in", hips=(0.0, 0.55, -0.85, -52, 14, -4), chest=(-8, 8, -6))
    c.hit(24, ease="in", right=((2.1, 0.65, -2.1), (0.6, 0.25, -0.7), (0, -0.35, -1)), left=L(-1.4, 0.0, -0.9, 0.1, -0.5, -0.8))
    c.key(24, "linear", hips=(0.0, 0.25, -0.95, -48, 30, -8), chest=(-14, 16, -10), pin=True)
    c.key(23, ride=0.8).key(27, "linear", ride=0)
    c.key(27, "linear", right_foot=ball(0.35, -1.55, 34), left_foot=ball(-1.5, 1.35, 80, 20))
    c.key(28, "in", hips=(-0.1, -0.95, -0.55, -34, 62, -16), chest=(-16, 14, -10))
    c.key(28, "linear", path="root", right=paw(1.5, -2.6, -30))
    c.key(33, "out", hips=(-0.15, -1.15, -0.35, -34, 72, -20), chest=(-14, 16, -10), head=(4, -6, 0),
          left=L(-2.1, 1.7, 0.5, -0.6, 0.75, 0.35))
    c.key(46, "linear", hips=(-0.15, -1.1, -0.3, -32, 69, -18), chest=(-12, 14, -9), head=(6, -8, 4),
          left=L(-2.1, 1.55, 0.6, -0.62, 0.65, 0.45))
    c.stay(44, "right", "right_foot", "left_foot")
    c.mark("trail_on", 20).mark("trail_off", 29).mark("land", 28).mark("recover", 46)
    c.guard(72)
    return c


def e():
    """Open wounds: both claws go in, a foot is set against the prey, he hauls, and everything comes open at once."""
    c = Clip("e", 78)
    c.guard(0)
    c.key(4, "out", hips=(0.0, -0.45, 0.4, -4, -10, 0), chest=(12, -8, 0), head=(-8, 0, 0),
          right=R(1.75, -0.1, 0.9, 0.35, 0.1, 0.9), left=L(-1.75, 0.0, 0.85, -0.35, 0.2, 0.9))
    c.key(9, "linear", hips=(0.0, -0.55, 0.52, -2, -12, 0), chest=(17, -10, 0),
          right=R(1.7, 0.0, 1.1, 0.35, 0.15, 0.9, (0.3, -1, 0)), left=L(-1.7, 0.1, 1.05, -0.35, 0.25, 0.9, (-0.3, -1, 0)))
    c.key(4, left_foot=ball(-0.8, -0.85, 14)).key(12, "inout", left_foot=ball(-0.55, -1.6, 6))
    c.key(12, "in", hips=(0.0, -0.75, -0.85, -26, -16, 0), chest=(-14, -8, 0))
    c.key(11, "linear", right=R(2.0, 0.2, 0.5, 0.7, 0.1, -0.2, (0.3, -1, 0)), left=L(-2.0, 0.1, 0.5, -0.7, 0.1, -0.2, (-0.3, -1, 0)))
    c.hit(13, ease="in", right=((1.95, 0.95, -1.9), (0.25, 0.35, -0.9), (0.3, -1, 0)), left=((-1.6, 0.0, -2.6), (-0.25, 0.0, -0.95), (-0.3, -1, 0)))
    c.key(14, "linear", hips=(0.0, -0.8, -1.0, -30, -18, 0), chest=(-18, -8, 0), pin=True)
    # stuck: the foot goes up against it, the back rounds, the head jerks from side to side
    c.key(15, right_foot=ball(0.95, 0.35, -34, 22))
    c.key(20, "inout", right_foot=(1.6, -2.0, 1.55, -16, -110))
    c.key(19, "out", path="root", right=((1.9, 0.85, -1.95), (0.2, 0.32, -0.9), (0.3, -1, 0)), left=((-1.55, -0.05, -2.55), (-0.2, 0.05, -0.95), (-0.3, -1, 0)),
          hips=(-0.1, -0.7, -0.75, -16, -12, 5), chest=(-26, -4, 8), head=(6, 0, 14))
    c.key(23, "inout", path="root", right=((1.88, 0.85, -1.85), (0.2, 0.32, -0.9), (0.3, -1, 0)), left=((-1.55, -0.1, -2.5), (-0.2, 0.05, -0.95), (-0.3, -1, 0)),
          hips=(-0.12, -0.78, -0.6, -10, -28, -6), chest=(-26, -12, -8), head=(6, 0, -14))
    c.key(28, "inout", path="root", right=((1.85, 0.8, -1.75), (0.18, 0.32, -0.9), (0.3, -1, 0)), left=((-1.5, -0.1, -2.35), (-0.18, 0.08, -0.95), (-0.3, -1, 0)),
          hips=(-0.12, -0.85, -0.45, -6, -22, 2), chest=(-32, -8, 3), head=(10, 0, 0))
    c.stay(28, "right_foot", "left_foot")
    c.key(29, "linear", hips=(0.0, -0.4, 0.05, 6, 6, 0), chest=(0, -10, 0), right=R(1.75, 0.7, -1.4, 0.1, 0.1, -1, (0.7, -0.7, 0)), left=L(-1.4, 0.25, -1.5, -0.05, 0.05, -1, (-0.7, -0.7, 0)))
    c.hit(30, ease="in", right=R(2.35, 1.05, -0.9, 0.75, 0.2, -0.6, (0.6, -0.5, 0.6)), left=L(-2.3, 0.5, -0.95, -0.8, -0.1, -0.55, (-0.6, -0.5, 0.6)))
    c.key(31, "linear", hips=(0.0, -0.2, 0.25, 14, 20, 0), chest=(22, -14, 0), head=(-12, 0, 0), pin=True)
    c.key(34, "out", right=R(2.5, 1.5, 0.35, 0.75, 0.5, 0.42, (0, 0.2, 1)), left=L(-2.4, 0.1, 0.5, -0.8, -0.35, 0.5, (0, 0.2, 1)))
    c.key(30, "linear", right_foot=(1.5, -1.8, 1.7, -18, -80)).key(36, "inout", right_foot=ball(1.0, 0.75, -36, 12))
    c.key(30, left_foot=ball(-0.55, -1.6, 6)).key(38, "inout", left_foot=ball(-0.95, 0.0, 22))
    c.key(41, "inout", path="root", left=paw(-1.75, -1.35, 34))
    c.key(40, "out", hips=(0.0, -1.0, 0.45, -50, 14, 12), chest=(-4, 16, 12), head=(2, 0, -8),
          right=R(2.3, 1.75, 0.55, 0.8, 0.5, 0.4, (0, 0.2, 1)))
    c.key(52, "linear", hips=(0.0, -1.04, 0.42, -52, 17, 13), chest=(-6, 18, 12), head=(2, 0, -12),
          right=R(2.35, 1.65, 0.5, 0.84, 0.42, 0.38, (0, 0.2, 1)))
    c.stay(52, "left")
    c.stay(52, "right_foot", "left_foot")
    c.mark("stuck", 14).mark("trail_on", 28).mark("trail_off", 36).mark("recover", 52)
    c.guard(78)
    return c


def r():
    """Hunter's mark: down on one knee, one claw points at the prey, the other is drawn past the cheek like an arrow."""
    c = Clip("r", 74)
    c.guard(0)
    c.key(4, "out", hips=(0.05, -0.85, 0.25, -10, -58, 0), chest=(-6, -14, 2), head=(0, 8, -8),
          right=((0.45, -0.35, -1.55), (-0.1, 0.0, -1), (0, -1, 0)), left=((-0.35, -0.1, -2.1), (-0.05, 0.1, -1), (0, -1, 0)))
    c.key(7, "linear", right=((1.75, 0.1, -0.9), (0.1, 0.1, -1), (0.2, -1, 0)))
    c.key(4, left_foot=ball(-0.8, -0.85, 14)).key(9, "inout", left_foot=ball(-0.45, -1.5, 0))
    c.key(9, right_foot=ball(0.95, 0.35, -34, 22)).key(13, "inout", right_foot=ball(0.95, 1.15, -58, 45))
    c.key(15, "out", hips=(0.05, -1.15, 0.3, -24, -58, 6), chest=(-8, -18, 8), head=(6, 12, -12),
          right=((1.45, 0.4, 0.8), (-0.05, 0.14, -1), (0.3, -1, 0)), left=((-0.95, -0.2, -1.6), (-0.12, 0.12, -1), (0, -1, 0)))
    c.key(22, "linear", hips=(0.05, -1.18, 0.42, -22, -63, 8), chest=(-6, -22, 10), head=(8, 14, -14),
          right=((1.6, 0.5, 1.0), (-0.03, 0.18, -1), (0.3, -1, 0)), left=((-1.0, -0.12, -1.5), (-0.1, 0.16, -1), (0, -1, 0)))
    c.stay(22, "left_foot", "right_foot")
    # the elbow is up and back as with a bow, straight down is where the arm itself goes past
    c.key(4, right_elbow=base.REST["right_elbow"]).key(8, right_elbow=(0.6, 0.2, 1)).key(22, "linear", right_elbow=(0.6, 0.2, 1))
    c.key(28, "linear", right_elbow=base.REST["right_elbow"])
    c.key(26, "in", hips=(-0.05, -0.8, -1.0, -38, -12, -6), chest=(-10, 0, -8), head=(0, 0, 0))
    c.hit(27, ease="in", path="root", right=((2.0, 0.25, -2.75), (0.5, 0.45, -0.74), (0, -0.35, -1)))
    c.key(25, "linear", path="root", right=((1.7, 0.5, 1.35), (0.15, 0.1, 1), (0.3, -1, 0)))
    c.key(25, "linear", left=L(-1.8, 0.6, -1.1, -0.4, 0.2, -0.85)).key(27, "linear", left=L(-1.9, 0.5, -0.1, -0.6, 0.15, -0.2))
    c.key(29, "linear", left=L(-1.9, 0.3, 0.5, -0.5, 0.05, 0.8))
    c.key(28, "linear", hips=(-0.1, -0.78, -1.25, -46, 2, -10), chest=(-14, 6, -10), pin=True)
    c.key(33, "out", left=L(-1.85, 0.2, 0.7, -0.45, 0.0, 0.9))
    # long over one leg, the other one stretched out behind
    c.key(27, "linear", right_foot=ball(1.15, -1.9, -6)).key(24, "linear", right_foot=ball(0.7, 0.2, -30, 0, 0.35))
    c.key(26, left_foot=ball(-0.45, -1.5, 0, 20))
    c.key(33, "inout", left_foot=(-0.9, 1.35, 0.75, 30, 0))
    c.key(33, "out", hips=(0.05, -0.55, -1.3, -56, 16, -14), chest=(-4, 12, -12), head=(4, 0, 8),
          right=R(2.2, 1.7, 0.35, 0.6, 0.55, 0.5, (0.2, 0.3, -1)))
    c.key(46, "linear", hips=(0.08, -0.62, -1.27, -56, 24, -20), chest=(-6, 18, -15), head=(6, 0, 16),
          right=R(2.25, 1.6, 0.35, 0.64, 0.45, 0.55, (0.2, 0.3, -1)), left=L(-1.85, 0.1, 0.75, -0.4, -0.05, 0.92), left_foot=(-1.05, 1.45, 1.2, 38, 0))
    c.stay(50, "right_foot")
    c.key(56, "inout", left_foot=ball(-0.8, -0.45, 14))
    c.mark("draw", 8).mark("full", 16).mark("trail_on", 23).mark("trail_off", 33).mark("recover", 46)
    c.guard(74)
    return c


def c_():
    """Spirit maw: his two arms are the jaws of something much bigger. They open, wait, snap shut, and shake the prey."""
    c = Clip("c", 96)
    c.guard(0)
    c.key(5, "out", hips=(0.0, -1.0, 0.3, -46, 0, 0), chest=(-26, 0, 0), head=(-10, 0, 0),
          right=((0.55, -0.9, -1.9), (-0.55, 0.3, -0.75), (0, -1, 0)), left=((-0.55, -1.3, -1.9), (0.55, 0.1, -0.8), (0, 1, 0)))
    c.key(14, "out", hips=(0.0, -0.7, 0.35, -26, -14, 12), chest=(-4, -12, 12), head=(-4, 0, -6),
          right=((1.0, 1.6, -1.1), (0.0, 0.72, -0.7), (0, -0.5, -1)), left=((-0.8, -1.9, -2.0), (0.0, -0.12, -1), (0, 1, -0.2)))
    c.key(26, "linear", hips=(0.0, -0.62, 0.5, -20, -18, 14), chest=(4, -16, 14), head=(-8, 0, -10),
          right=((1.0, 1.95, -0.6), (0.05, 0.93, -0.35), (0, -0.4, -1)), left=((-0.85, -2.1, -1.85), (-0.03, -0.14, -1), (0, 1, -0.2)))
    c.key(4, left_foot=ball(-0.8, -0.85, 14)).key(12, "inout", left_foot=ball(-0.95, -1.35, 16))
    c.key(8, right_foot=ball(0.95, 0.35, -34, 22)).key(15, "inout", right_foot=ball(1.05, 0.85, -34, 20))
    c.stay(26, "left_foot").stay(33, "left_foot").key(39, "inout", left_foot=ball(-1.75, -1.55, 34))
    c.stay(43, "right_foot").key(49, "inout", right_foot=ball(1.75, -0.75, -30))
    c.key(28, "linear", right=((1.05, 1.95, -0.55), (0.05, 0.93, -0.35), (0, -0.4, -1)), left=((-0.95, -2.2, -1.75), (-0.05, -0.12, -1), (0, 1, -0.2)))
    c.key(29, "in", hips=(0.0, -0.75, -0.8, -34, -14, 8), chest=(-12, -8, 8), head=(6, 0, 0))
    c.hit(30, ease="in", right=((1.85, 1.35, -1.95), (-0.7, 0.2, -0.65), (0, -0.8, -0.6)), left=((-1.7, -0.3, -2.4), (0.55, 0.55, -0.6), (0, 1, 0)))
    c.key(31, "linear", hips=(0.0, -0.8, -0.95, -38, -16, 8), chest=(-16, -8, 8), head=(10, 0, 0), pin=True)
    c.key(36, "linear", hips=(0.15, -0.8, -0.85, -34, -24, 10), chest=(-14, -16, 8),
          right=((2.3, 1.1, -1.1), (0.75, 0.2, -0.65), (0, -0.8, -0.6)), left=((-1.2, -0.5, -2.6), (0.6, 0.4, -0.7), (0, 1, 0)))
    c.key(38, "in", hips=(-0.45, -0.68, -0.95, -34, 42, -16), chest=(-14, 18, -12), head=(4, 0, -16))
    c.hit(39, ease="in", right=((0.35, 1.75, -2.35), (-0.7, 0.5, -0.5), (0, -0.7, -0.7)), left=((-2.3, -0.55, -1.8), (-0.65, 0.2, -0.75), (0, 1, -0.2)))
    c.key(42, "out", hips=(-0.6, -0.7, -0.93, -34, 52, -20), chest=(-14, 24, -14),
          right=((0.3, 1.9, -2.35), (-0.72, 0.6, -0.4), (0, -0.7, -0.7)), left=((-2.4, -0.5, -1.5), (-0.75, 0.2, -0.6), (0, 1, -0.2)))
    c.key(46, "linear", right=((0.22, 1.8, -2.3), (-0.76, 0.5, -0.4), (0, -0.7, -0.7)), left=((-2.4, -0.5, -1.45), (-0.76, 0.2, -0.58), (0, 1, -0.2)))
    c.key(48, "in", hips=(0.45, -0.85, -1.0, -34, -34, 16), chest=(-14, -20, 12), head=(4, 0, 16))
    c.hit(49, ease="in", right=((2.2, 1.0, -1.45), (0.7, 0.6, -0.35), (0, -0.35, -1)), left=((-1.1, -1.2, -2.6), (-0.3, 0.1, -0.9), (0, 1, -0.2)))
    # let go of it over the shoulder
    c.key(52, "linear", hips=(0.2, -0.75, -0.75, -20, -42, 14), chest=(2, -28, 14), head=(-6, 0, 10))
    c.key(59, "out", hips=(0.2, -0.45, -0.45, 0, -46, 12), chest=(16, -30, 14), head=(-10, 4, 8),
          right=R(2.0, 2.0, 0.4, 0.55, 0.75, 0.4), left=L(-1.3, 0.9, -1.45, 0.1, 0.6, -0.8))
    c.key(68, "linear", hips=(0.2, -0.5, -0.42, -2, -48, 12), chest=(14, -32, 14), head=(-8, 4, 6),
          right=R(2.05, 1.85, 0.5, 0.6, 0.65, 0.48), left=L(-1.35, 0.8, -1.4, 0.05, 0.5, -0.86))
    c.stay(70, "left_foot", "right_foot")
    c.mark("maw", 8)
    c.mark("trail_on", 26).mark("trail_off", 58).mark("recover", 68)
    c.guard(96)
    return c


def x():
    """Wild hunt: he calls the pack, runs the prey down with it from three sides, and wheels out of the sky onto it."""
    c = Clip("x", 196)
    c.guard(0)
    c.key(6, "out", path="root", right=paw(1.05, -1.9, -10), left=paw(-1.05, -2.05, 10))
    c.key(6, "out", hips=(0.0, -0.9, 0.2, -64, 0, 0), chest=(-20, 0, 0), head=(-34, 0, 0), gaze=0.3)
    c.key(14, "linear", hips=(0.0, -0.95, 0.25, -66, 0, 0), chest=(-26, 0, 0), head=(-40, 0, 0), gaze=0.2)
    c.key(4, left_foot=ball(-0.8, -0.85, 14)).key(9, "inout", left_foot=ball(-0.85, -0.1, 18))
    c.stay(14, "right", "left")
    # the howl
    c.key(26, "inout", hips=(0.0, -0.18, 0.1, 10, 0, 0), chest=(16, 0, 0), head=(30, 0, 0), gaze=0,
          right=R(2.3, 0.3, 0.3, 0.8, -0.1, 0.4), left=L(-2.3, 0.2, 0.3, -0.8, -0.15, 0.4))
    c.key(20, "linear", right=R(1.5, -0.4, -0.95, 0.4, -0.7, -0.5), left=L(-1.5, -0.4, -0.95, -0.4, -0.7, -0.5))
    c.key(36, "linear", hips=(0.0, -0.05, 0.16, 14, 4, 3), chest=(21, 3, 9), head=(40, 0, 5),
          right=R(2.45, 1.1, 0.3, 0.8, 0.45, 0.35), left=L(-2.3, 0.1, 0.4, -0.75, -0.3, 0.45))
    c.key(48, "linear", hips=(0.0, -0.02, 0.2, 16, -4, -3), chest=(24, -4, 7), head=(42, 0, -6),
          right=R(2.4, 1.4, 0.25, 0.75, 0.6, 0.2), left=L(-2.35, 0.2, 0.35, -0.78, -0.2, 0.4))
    c.stay(48, "right_foot", "left_foot")
    c.mark("howl", 26)
    # down, and off
    c.key(56, "out", hips=(0.0, -0.95, 0.75, -72, -12, 0), chest=(-10, -10, 0), head=(4, 0, 0), gaze=1)
    c.key(55, "linear", right=paw(1.1, -1.9, -12), left=paw(-1.0, -2.2, 6))
    c.key(62, "linear", hips=(0.0, -1.0, 0.9, -74, -16, 0), chest=(-10, -12, 0))
    c.stay(61, "right", "left").stay(63, "right_foot", "left_foot")
    c.mark("coil", 56).mark("run", 64)
    c.key(52, right_elbow=base.REST["right_elbow"]).key(56, right_elbow=(1, 0, 0.3)).key(64, "linear", right_elbow=(1, 0, 0.3)).key(70, right_elbow=base.REST["right_elbow"])
    # one: low past the left side, right paw across
    c.key(67, "linear", right=R(2.0, 0.5, 0.6, 0.7, 0.35, 0.6), left=L(-1.3, 0.9, -1.4, 0.0, 0.3, -1))
    c.key(67, "linear", hips=(-0.6, -0.45, -0.2, -58, -26, 14), chest=(0, -22, 8),
          right_foot=(0.3, 0.9, 0.7, -20, 0), left_foot=(-1.2, -0.2, 0.6, 0, 0))
    c.key(70, "linear", right=R(1.9, 0.5, 0.9, 0.3, -0.3, 0.9))
    c.key(70, "in", hips=(-1.3, -0.95, -0.9, -46, 8, 0), chest=(-10, 8, -4), left_foot=ball(-1.72, -1.45, 10), right_foot=ball(-0.4, 0.7, -20, 30))
    c.hit(72, ease="in", right=((0.75, 0.2, -2.0), (0.35, 0.65, -0.6), (0, -0.35, -1)))
    c.key(74, "linear", right=R(0.5, 1.2, -1.5, -0.6, 0.85, -0.5, (-1, -0.3, 0)))
    c.key(77, "out", hips=(-1.4, -1.05, -1.0, -48, 40, -12), chest=(-14, 28, -10),
          right=R(-0.7, 0.0, -1.2, -0.95, 0.0, 0.2, (-1, -0.3, 0)), left=L(-1.9, -0.2, 0.5, -0.6, -0.2, 0.8))
    c.stay(78, "left_foot").key(77, right_foot=ball(-0.4, 0.7, -20, 30))
    # two: up on the right, left paw over the top
    c.key(82, "out", hips=(0.5, 0.75, -0.7, -26, 44, 14), chest=(10, 26, 10), left=L(-1.7, 2.1, 0.6, -0.4, 0.65, 0.65),
          right=R(0.9, 0.2, -1.5, 0.0, 0.2, -1), right_foot=(1.0, -0.2, 1.6, 0, 0), left_foot=(-0.2, 1.3, 1.3, 20, 0))
    c.key(85, "in", hips=(1.2, 0.55, -1.1, -38, 4, 2), chest=(-8, -6, 2))
    c.hit(86, ease="in", left=((-1.2, 1.4, -1.9), (-0.6, 0.35, -0.72), (0.6, -0.8, 0)))
    c.key(90, "out", left=L(-0.7, 0.9, -1.55, 0.55, 0.5, -0.65, (0.6, -0.8, 0)), right=R(1.95, 0.3, 0.6, 0.6, 0.2, 0.75),
          hips=(1.4, -0.75, -1.1, -52, -28, 10), chest=(-16, -26, 10), right_foot=ball(2.0, -1.3, -16), left_foot=ball(0.6, 0.6, 10, 30))
    c.key(88, "linear", right_foot=ball(2.0, -1.3, -16, 0, 0.3), left_foot=ball(0.5, 0.4, 10, 0, 0.7))
    # three: a whirl through the middle, both paws out
    c.key(94, "linear", hips=(1.1, -0.8, -1.0, -50, -40, 8), chest=(-14, -28, 8))
    c.stay(94, "right_foot", "left_foot")
    c.key(97, "linear", right=R(2.1, 0.5, 0.2, 0.9, 0.2, 0.3), left=L(-2.1, 0.5, 0.0, -0.9, 0.2, -0.2), chest=(-4, -10, 0), gaze=0.3)

    # slow, and the fastest part of it goes across the front with the hit
    yaws = {95: -50, 98: -18, 100: 10, 101: 28, 102: 72, 103: 125, 104: 176, 105: 220, 106: 262, 107: 306, 108: 350}

    def spin(x):
        return rig.ry(radians(along(yaws, 95 + 13 * x))) * rig.rx(radians(-36 + 6 * x)) * rig.rz(radians(10 - 20 * x))
    c.whirl(95, 108, spin, lambda x: (1.1 - 1.1 * x, -0.8 + 0.12 * x + 1.0 * sin(pi * x), -1.0 - 0.3 * x))
    c.key(94, ride=0).key(97, "linear", ride=1).key(105, ride=1).key(109, "linear", ride=0)
    c.key(98, "linear", right_foot=(0.6, 0.3, 0.6, 0, 0), left_foot=(-0.6, 0.6, 0.4, 0, 0)).key(105, "linear", right_foot=(0.6, -0.3, 0.5, 0, 0), left_foot=(-0.6, 0.6, 0.4, 0, 0))
    c.hit(103, ease="linear", right=R(2.5, 0.75, -0.5, 0.9, 0.1, -0.35), left=L(-2.45, 0.6, 0.4, -0.9, 0.1, 0.35))
    c.key(109, "linear", right_foot=ball(0.75, -1.3, 340), left_foot=ball(-0.85, 0.1, 385, 20))
    c.key(111, "out", hips=(0.0, -1.0, -1.1, -52, 354, 0), chest=(-20, 4, 0), gaze=1,
          right=R(1.7, -0.4, 0.5, 0.4, -0.5, 0.75), left=L(-1.7, -0.4, 0.5, -0.4, -0.5, 0.75))
    # out of the sky, once over himself
    c.key(114, "linear", hips=(0.0, -1.02, -1.05, -50, 354, 0)).stay(114, "right_foot", "left_foot")
    c.key(114, ride=0).key(118, "linear", ride=1)
    c.key(118, "linear", right_foot=(0.45, 0.2, 0.2, 0, 0), left_foot=(-0.45, 0.3, 0.5, 0, 0))
    c.key(118, "linear", hips=(0.0, 1.2, -0.7, 6, 358, 0), chest=(20, 0, 0),
          right=R(1.5, 2.3, 0.1, 0.25, 0.95, 0.2), left=L(-1.5, 2.3, 0.1, -0.25, 0.95, 0.2))
    c.key(124, "out", hips=(0.0, 3.5, -0.4, 24, 364, 6), chest=(32, 6, 4), head=(-16, 0, 0),
          right=R(1.9, 2.1, 0.6, 0.55, 0.5, 0.65), left=L(-1.8, 2.0, 0.55, -0.6, 0.55, 0.6),
          right_foot=(0.5, 0.9, 0.9, 0, 0), left_foot=(-0.5, 0.4, 0.5, 0, 0))
    c.key(131, "linear", hips=(0.0, 3.85, -0.35, 28, 367, 7))
    c.mark("peak", 124)
    c.key(127, "linear", chest=(35, 7, 4), right=R(1.9, 2.05, 0.7, 0.55, 0.45, 0.7), left=L(-1.8, 1.95, 0.6, -0.6, 0.5, 0.65))
    c.key(131, "linear", chest=(8, 4, 2), right=R(1.7, 2.1, -0.6, 0.45, 0.85, -0.1), left=L(-1.7, 2.0, -0.6, -0.45, 0.85, -0.1))
    c.key(136, "linear", chest=(-24, 0, 0), right=R(1.1, 0.9, -1.45, 0.2, 0.75, -0.6), left=L(-1.1, 0.8, -1.45, -0.2, 0.75, -0.6),
          right_foot=(0.45, -0.75, 1.3, 0, 0), left_foot=(-0.45, -0.6, 1.2, 0, 0), gaze=0)

    def wheel(x):
        return rig.ry(radians(367 - 34 * x)) * rig.rx(radians(28 - 440 * x)) * rig.rz(radians(7 * (1 - x)))
    c.whirl(131, 142, wheel, lambda x: (0.0, 3.85 - 3.6 * x ** 1.7, -0.35 - 0.75 * x))
    c.key(140, "linear", right=R(1.75, 2.2, 0.2, 0.35, 0.9, 0.3), left=L(-1.9, 1.7, -0.4, -0.5, 0.8, -0.1), chest=(6, -6, 0))
    c.key(139, "linear", right_foot=(0.6, -0.4, 0.9, 0, 0), left_foot=(-0.6, -0.1, 0.8, 0, 0), ride=1).key(143, "linear", ride=0, gaze=1)
    c.key(143, "linear", right_foot=ball(1.4, -0.5, 328, 0, 0.25), left_foot=ball(-1.45, 0.3, 392, 0, 0.25))
    c.hit(143, ease="in", right=((2.5, -1.0, -1.7), (0.85, -0.25, -0.4), (0, -0.4, -1)), left=L(-1.6, 2.25, 0.35, -0.3, 0.8, 0.55))
    c.key(145, "linear", right_foot=ball(1.4, -0.25, 326, 20), left_foot=ball(-1.4, 0.25, 394, 30))
    c.key(145, "linear", path="root", right=paw(2.05, -2.45, -40))
    c.key(146, "out", hips=(0.0, -0.98, -0.9, -422, 332, 4), chest=(-14, -8, 6), head=(-6, 0, 0), left=L(-1.65, 2.2, 0.55, -0.35, 0.65, 0.7))
    c.key(166, "linear", hips=(0.0, -0.9, -0.88, -416, 336, 7), chest=(-4, -4, 9), left=L(-1.75, 2.1, 0.7, -0.4, 0.55, 0.78), head=(12, 0, -6))
    c.key(154, "inout", head=(8, 0, 0))
    c.stay(168, "right").stay(170, "right_foot", "left_foot")
    c.mark("trail_on", 68).mark("trail_off", 146).mark("recover", 166)
    pose = guard(WEAPON)
    h = pose["hips"]
    turned = {n: (*pose[n][:3], pose[n][3] + 360, *pose[n][4:]) for n in ("right_foot", "left_foot")}
    c.guard(196, hips=(*h[:3], h[3] - 360, h[4] + 360, h[5]), **turned)
    return c


CLIPS = [m1_1, m1_2, m1_3, m1_4, m1_5, q, e, r, c_, x]
