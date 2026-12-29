"""The clips of the umbral race. How to write one: docs/combat/AUTHORING.md, worked example: cindren.py

Umbral fights low and side-on. The right dagger points at the enemy, the left one is held backwards along the forearm,
so the right hand cuts and thrusts while the left hooks, rips and stabs down. The two never swing as mirror images.
"""
from math import sin, cos, radians

import rigmath as rig
from clip import Clip as Plain, blade, guard, lift_heels

WEAPON = "daggers"
# degrees a joint may turn in one frame; above 60 the arm blinks instead of moving
FASTEST = 58
REACH = 1.66
ARM, LEG = 1.56, 1.735
# how far the corner of a knee may sink into the floor
DEEP = 0.18
BLADE = blade(WEAPON)[1]

class Clip(Plain):
    """A clip that keeps itself honest: the hips sink until the feet reach the ground, a step is lifted off it, a blade
    does not dig into it, and no joint turns faster than FASTEST (what would is spread over the frames beside it)."""

    def __init__(self, name, length):
        super().__init__(name, WEAPON, length)
        self.known, self.up = None, None
        # how far a blade tip may go into the ground
        self.sink = -0.1

    def heave(self, frame):
        """How much the hips must rise or sink here: legs reach the ground, knees and seat stay out of it."""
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
        """The knee stays in the plane of the leg, bent forwards or up, so a long lunge cannot flip it."""
        leg = whole.back(rig.sub(ankle.p, whole.point((x, -1, 0))))
        return rig.cross((1, 0, 0.35 if x > 0 else -0.35), rig.unit(leg))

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
                pose[name] = pose[name].at(rig.add(pose[name].p, (0, up, 0)))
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
        for p in out:
            upper = rig.torso(p["hips"], p["chest"])[1]
            for name, x in (("right", 1), ("left", -1)):
                hand, socket = p[name], upper.point((x, 0.563, 0))
                hand = hand.at((hand.p[0], max(hand.p[1], rig.FLOOR + 0.55), hand.p[2]))
                wrist = hand.point((0, 0.125, 0))
                arm = rig.sub(wrist, socket)
                far = rig.clamp(rig.size(arm), 0.63, ARM)
                hand = hand.at(rig.add(hand.p, rig.mul(rig.unit(arm), far - rig.size(arm))))
                aim = rig.mul(hand.z, -1)
                low = (rig.FLOOR - self.sink - hand.p[1]) / BLADE
                if aim[1] < low:
                    flat = max(1e-6, (aim[0] ** 2 + aim[2] ** 2) ** 0.5)
                    wide = max(0, 1 - low * low) ** 0.5
                    new = (aim[0] * wide / flat, low, aim[2] * wide / flat)
                    hand = rig.grasp(hand.p, new, rig.mul(hand.y, -1))
                p[name] = hand
        return out

    def solve(self):
        sides, frames, misses = {}, [], []
        for pose in lift_heels(self.poses()):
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

    def hold_feet(self, frame):
        """Both feet stay where their last key put them until this frame."""
        for name in ("right_foot", "left_foot"):
            last = [k for k in self.tracks[name] if k[0] <= frame][-1]
            self.key(frame, pin=True, **{name: last[1]})
        return self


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


def ball(x, z, turn=0, heel=0, lift=0):
    """A foot by where its ball stands, so it can turn on the ball without sliding."""
    t = radians(turn)
    return (x + 0.4 * sin(t), z + 0.4 * cos(t), lift, turn, heel)


def follow(c, other, frame, turns=0):
    """Begin where the last hit of the combo opens; turns takes whole turns of a spin out again."""
    c.start_from(other, frame)
    for name, i in (("hips", 4), ("right_foot", 3), ("left_foot", 3)):
        v = list(c.tracks[name][0][1])
        v[i] += 360 * turns
        c.key(0, pin=True, **{name: tuple(v)})
    return c


def home(c, frame, turns=0):
    """The guard after whole turns to the left, with the feet turned along so they do not wind back."""
    pose = guard(WEAPON)
    for name in ("right_foot", "left_foot"):
        x, z, lift, turn, *heel = pose[name]
        pose[name] = (x, z, lift, turn + 360 * turns, *heel)
    return c.guard(frame, turns=turns, right_foot=pose["right_foot"], left_foot=pose["left_foot"])


def about(c, frame, x, z):
    """Where a spot beside the turning hips is on the ground."""
    h = c.sample(frame)["hips"]
    t = radians(h[4])
    return h[0] + x * cos(t) + z * sin(t), h[2] - x * sin(t) + z * cos(t)


def sweep(c, first, last, pivot, beside, path, lift=0.3):
    """A spin on the ball of the left foot: the hips circle round it, the foot stays beside them, the right leg mows.
    path: the spots beside the hips the right foot goes through."""
    pose = {f: c.sample(f)["hips"] for f in range(first, last + 1)}
    for f, h in pose.items():
        t = radians(h[4])
        near = min(1, (f - first + 1) / 3)
        x = pivot[0] - (beside[0] * cos(t) + beside[1] * sin(t))
        z = pivot[1] - (-beside[0] * sin(t) + beside[1] * cos(t))
        c.key(f, "linear", hips=(h[0] + (x - h[0]) * near, h[1], h[2] + (z - h[2]) * near, *h[3:]))
    for f, h in pose.items():
        x = (f - first) / (last - first) * (len(path) - 1)
        i = min(int(x), len(path) - 2)
        a, b = path[i], path[i + 1]
        spot = about(c, f, a[0] + (b[0] - a[0]) * (x - i), a[1] + (b[1] - a[1]) * (x - i))
        up = lift * min(1, (f - first) / 2, (last - f) / 2)
        c.key(f, "linear", left_foot=ball(*pivot, h[4] + 20, 25), right_foot=ball(*spot, h[4], 0, up))


def m1_1():
    """Slit: a flick from beside the ear down across the throat, right hand, the front foot stamps in."""
    c = Clip("m1_1", 34)
    c.guard(0)
    c.key(3, "out", hips=(0.12, -0.62, 0.22, -4, -14, 3), chest=(2, -26, 6), head=(0, 6, -4),
          left=L(-0.45, 0.15, -1.3, -0.75, -0.1, 0.65))
    c.key(4, "linear", right=R(1.7, 1.25, 0.25, 0.45, 0.7, 0.55))
    c.key(6, "linear", hips=(0.16, -0.7, 0.3, -4, -22, 4), chest=(5, -36, 8),
          right=R(1.6, 1.35, 0.4, 0.45, 0.55, 0.7), left=L(-0.35, 0.2, -1.35, -0.75, -0.1, 0.65))
    c.key(4, right_foot=ball(0.5, -1.1, 0), left_foot=ball(-0.8, 0.35, 40))
    c.key(9, "inout", right_foot=ball(0.35, -1.75, 5))
    c.key(9, "in", hips=(-0.1, -0.78, -0.42, -17, 0, 5), chest=(-12, -2, 9))
    c.hit(10, ease="in", right=R(2.55, 0.85, -0.75, 0.8, -0.12, -0.58))
    c.key(8, "linear", right=R(1.75, 1.4, 0.2, 0.6, 0.65, 0.3))
    c.key(1, "linear", right=R(1.75, 0.5, -1.0, 0.35, 0.35, -0.85))
    c.key(2, "linear", right=R(1.85, 0.85, -0.5, 0.5, 0.75, -0.4))
    c.key(10, "inout", left=L(-1.8, -0.5, -0.1, -0.5, -0.25, 0.83))
    c.key(11, "out", hips=(-0.1, -0.83, -0.5, -16, 14, 3), chest=(-12, 8, 4), right=R(2.1, 0.65, -1.2, 0.3, -0.15, -0.94), pin=True)
    c.key(13, "linear", right=R(0.9, 0.35, -1.6, -0.45, -0.12, -0.88))
    c.key(16, "out", right=R(-1.15, 0.2, -1.2, -0.95, 0.12, 0.2))
    c.key(14, "out", left=L(-1.6, -0.6, 0.1, -0.15, -0.75, 0.6),
          hips=(-0.12, -0.9, -0.6, -16, 39, -4), chest=(-13, 34, -10))
    c.mark("trail_on", 7).mark("trail_off", 14)
    c.key(20, "linear", right=R(-1.1, 0.05, -1.15, -0.95, 0.02, 0.28), left=L(-1.65, -0.6, 0.2, -0.15, -0.8, 0.55),
          hips=(-0.12, -0.94, -0.58, -16, 41, -4), chest=(-14, 36, -10), right_foot=ball(0.35, -1.75, 5),
          left_foot=ball(-0.8, 0.35, 40, 25))
    c.mark("recover", 20)
    c.key(26, right=R(0.7, 0.4, -1.6, -0.3, 0.3, -0.9))
    c.guard(34)
    return c


def m1_2():
    """Backfang: out of the turned back, the reversed blade hooks up through the ribs while the back foot passes."""
    c = Clip("m1_2", 38)
    follow(c, m1_1(), 18)
    c.key(3, "out", hips=(-0.2, -1.05, -0.3, -20, 54, 2), chest=(-16, 44, 8), head=(4, 0, 0),
          right=R(0.1, -0.1, -1.4, -0.85, 0.2, -0.45), left=L(-1.7, -0.8, 0.7, -0.35, -0.2, 0.9))
    c.key(6, "linear", hips=(-0.22, -0.95, -0.28, -20, 57, 2), chest=(-17, 47, 9),
          left=L(-1.65, -0.8, 0.85, -0.3, -0.1, 0.95))
    c.key(3, right_foot=ball(0.35, -1.75, 5))
    c.key(4, left_foot=ball(-0.8, 0.35, 40, 25))
    c.key(10, "inout", left_foot=ball(-0.45, -1.9, 10))
    c.key(10, "in", hips=(0.05, -0.72, -0.62, -8, -2, -5), chest=(-2, -6, -10))
    c.hit(11, ease="in", left=L(-1.85, 1.0, -1.35, -0.92, 0.0, 0.3))
    c.key(8, "inout", right=R(1.2, -0.3, -1.15, 0.0, 0.0, -1.0))
    c.key(12, "linear", right=R(1.5, -0.3, -0.9, 0.2, 0.0, -0.98))
    c.key(8, "linear", hips=(-0.12, -0.84, -0.42, -15, 36, 0))
    c.key(12, "out", hips=(0.12, -0.6, -0.72, -4, -16, -6), chest=(4, -18, -12), pin=True)
    c.key(15, "out", hips=(0.15, -0.5, -0.75, -2, -26, -6), chest=(8, -28, -12),
          left=L(-2.0, 1.9, -0.6, -0.87, 0.02, 0.48), right=R(1.6, -0.6, -0.4, 0.25, -0.1, -0.96),
          right_foot=ball(0.7, 0.1, -30, 30))
    c.mark("trail_on", 8).mark("trail_off", 15)
    c.key(22, "linear", hips=(0.15, -0.62, -0.7, -4, -31, -5), chest=(5, -34, -9),
          left=L(-2.0, 1.75, -0.4, -0.85, -0.1, 0.5), right=R(1.65, -0.65, -0.25, 0.3, -0.15, -0.94),
          right_foot=ball(0.7, 0.1, -30, 30), left_foot=ball(-0.45, -1.9, 10))
    c.mark("recover", 22)
    c.key(27, left=L(-1.9, 1.0, -0.7, -0.85, -0.1, 0.5))
    c.key(31, hips=(0.04, -0.62, -0.3, -8, 0, 2), chest=(-4, -8, 2), left=L(-1.6, 0.3, -0.95, -0.8, 0, 0.6),
          right=R(1.35, -0.5, -0.9, 0.1, 0.1, -1))
    c.key(24, left_foot=ball(-0.45, -1.9, 10)).key(27, right_foot=ball(0.7, 0.1, -30, 30))
    c.guard(38)
    return c


def m1_3():
    """Reap: drops under the enemy's guard, spins on the front foot and mows the ankles, leg first, blade behind it."""
    c = Clip("m1_3", 50)
    follow(c, m1_2(), 20)
    c.key(7, "inout", left=L(-0.2, 0.3, -1.4, -0.7, 0.1, 0.6))
    c.key(4, "out", hips=(0, -1.0, -0.8, -16, -60, 4), chest=(-12, -30, 6), head=(0, 10, 0),
          right=R(0.15, 0.1, -1.4, -0.85, 0.2, -0.5))
    c.key(2, "linear", right=R(1.7, -0.4, -0.95, 0.35, 0.0, -0.93))
    c.key(3, "linear", right=R(0.9, -0.1, -1.4, -0.3, 0.15, -0.94))
    c.key(8, "inout", hips=(-0.05, -1.05, -0.85, -20, -100, 0), chest=(-14, -10, 0), right=R(0.0, 0.1, -1.4, -0.9, 0.2, -0.1))
    c.key(11, "linear", hips=(-0.08, -1.07, -0.85, -18, -205, -3), chest=(-14, 16, 0), right=R(-0.1, 0.1, -1.35, -0.95, 0.15, 0.1))
    c.key(14, "linear", hips=(-0.1, -1.10, -0.85, -14, -320, -7), chest=(-14, -4, -10), pin=True)
    c.hit(15, ease="in", right=R(2.6, 0.0, -0.4, 0.82, 0.0, -0.52), left=L(-2.0, 0.0, 0.3, -0.75, 0.05, 0.65))
    c.key(11, "linear", left=L(-0.3, 0.4, -1.4, -0.75, 0.15, 0.6))
    c.key(14, "linear", left=L(-1.65, 0.3, -1.1, -0.95, 0.1, 0.25))
    c.key(15, "linear", hips=(-0.1, -1.15, -0.82, -11, -350, -5), chest=(-10, -14, -6), pin=True)
    c.key(20, "out", hips=(0, -1.24, -0.5, -12, -386, -4), chest=(-10, -34, -10),
          right=R(2.2, -0.2, 0.55, 0.9, 0.0, 0.45), left=L(-1.9, -0.05, 0.75, -0.5, 0.05, 0.86))
    c.key(28, "linear", hips=(0, -1.2, -0.44, -10, -391, -3), chest=(-6, -40, -8),
          right=R(2.15, 0.05, 0.75, 0.85, 0.12, 0.5), left=L(-1.95, 0.15, 0.8, -0.5, 0.15, 0.85))
    # the neck does not chase the enemy through the blind half of the spin
    c.key(5, "linear", gaze=1).key(8, "inout", gaze=0.15).key(12, "linear", gaze=0.15).key(15, "out", gaze=1)
    c.mark("trail_on", 10).mark("trail_off", 20).mark("recover", 28)
    c.key(38, hips=(0, -0.8, -0.3, -12, -352, -2), chest=(-10, -10, -1), right=R(1.45, 0.1, -1, 0.1, 0.1, -1),
          left=L(-1.1, 0, -1, -0.5, -0.1, 0.8))
    sweep(c, 6, 18, (-0.2, -1.2), (-0.4, -0.6), ((1.0, 0.3), (2.2, -0.8), (2.75, -1.0), (2.45, -0.1)))
    c.hold_feet(28)
    c.key(35, right_foot=ball(0.75, -1.0, -350, 0)).key(37, right_foot=ball(0.75, -1.0, -350, 0))
    c.key(34, left_foot=c.sample(28)["left_foot"])
    home(c, 50, -1)
    return c


def m1_4():
    """Double fang: springs up, the reversed blade stabs down over the shoulder, the right one answers to the throat."""
    c = Clip("m1_4", 56)
    follow(c, m1_3(), 26, 1)
    c.key(3, "out", hips=(-0.05, -0.55, -0.35, 4, -34, -6), chest=(8, -26, -8), head=(-4, 0, 4),
          left=L(-1.35, 2.2, 0.15, -0.1, 0.75, 0.3, (-0.8, -0.2, -0.6)), right=R(1.75, -0.4, 0.5, 0.4, -0.1, 0.9))
    c.key(5, "linear", hips=(-0.05, -0.42, -0.3, 6, -38, -7), chest=(12, -30, -9), left=L(-1.3, 2.25, 0.35, -0.1, 0.65, 0.6))
    c.hold_feet(3)
    c.key(9, "inout", left_foot=ball(-0.45, -1.75, 10)).key(8, right_foot=ball(0.8, 0.4, -25, 20))
    c.key(9, "in", hips=(0.05, -0.85, -0.7, -16, -4, -4), chest=(-12, -4, -8))
    c.hit(10, ease="in", left=L(-2.35, 1.15, -0.95, -0.75, -0.5, -0.45))
    c.key(12, "out", hips=(-0.05, -0.98, -0.75, -22, -14, 5), chest=(-18, -20, -4),
          left=L(-2.3, 0.45, -0.95, -0.72, -0.62, -0.3))
    c.key(10, "linear", right=R(2.2, -0.35, 0.35, 0.85, 0.05, 0.5))
    c.key(15, "inout", right=R(2.1, 0.2, 0.6, 0.95, 0.0, -0.1))
    c.key(18, "linear", hips=(-0.05, -1.05, -0.7, -22, -20, 5), chest=(-15, -28, 0), left=L(-2.2, 0.45, -0.95, -0.75, -0.4, -0.5))
    c.key(19, "inout", right=R(1.85, 0.1, 1.05, 0.2, 0.05, -0.98))
    c.key(20, "linear", right=R(1.85, 0.25, 1.3, 0.22, 0.05, -0.97))
    c.key(21, "linear", right=R(2.05, 0.38, 0.65, 0.34, 0.08, -0.94)).key(22, "linear", right=R(2.3, 0.68, -0.35, 0.5, 0.15, -0.85))
    c.key(17, right_foot=ball(0.8, 0.4, -25, 20))
    c.key(22, "inout", right_foot=ball(0.45, -2.2, 5))
    c.key(20, left_foot=ball(-0.45, -1.75, 10)).key(26, left_foot=ball(-0.85, 0.2, 55, 30))
    c.key(22, "in", hips=(-0.05, -0.86, -1.0, -16, -2, 5), chest=(-12, -8, 9))
    c.hit(23, ease="in", right=R(2.45, 1.05, -1.25, 0.66, 0.22, -0.72), left=L(-2.3, 0.1, -0.35, -0.9, 0.3, 0.0))
    c.key(24, "out", hips=(-0.05, -0.86, -1.25, -18, 4, 6), chest=(-15, -4, 11), pin=True)
    c.key(27, "out", right=R(2.48, 1.2, -1.22, 0.68, 0.28, -0.68), left=L(-2.35, 0.1, -0.2, -0.92, 0.32, 0.1))
    c.mark("trail_on", 7).mark("trail_off", 27)
    c.key(30, "inout", right=R(2.45, 1.05, -1.2, 0.66, 0.24, -0.7), left=L(-2.3, 0.05, -0.2, -0.92, 0.3, 0.1))
    c.key(36, "linear", hips=(-0.03, -0.91, -1.12, -19, 8, 5), chest=(-18, 2, 9),
          right=R(2.35, 0.75, -1.15, 0.62, 0.14, -0.77), left=L(-2.2, 0.0, -0.3, -0.92, 0.22, 0.0),
          left_foot=ball(-0.85, 0.2, 55, 30), right_foot=ball(0.45, -2.2, 5))
    c.mark("recover", 36)
    c.key(46, hips=(0.02, -0.65, -0.6, -12, 30, 0), chest=(-8, 14, 0), right=R(1.5, 0.1, -1.2, 0.2, 0.1, -0.95),
          left=L(-1.5, -0.1, -0.5, -0.6, -0.15, 0.75))
    c.key(41, right_foot=ball(0.45, -2.2, 5))
    home(c, 56)
    return c


def m1_5():
    """Vanishing cross: hops out of reach, waits with crossed arms a beat too long, then is through the enemy."""
    c = Clip("m1_5", 74)
    follow(c, m1_4(), 32)
    c.key(3, "linear", left=L(-1.3, 0.5, -1.2, 0.2, 0.6, -0.75))
    c.key(5, "out", hips=(0, -0.45, 0.2, 0, 12, 0), chest=(-6, 6, 0), head=(6, 0, 0),
          right=R(-0.1, 0.35, -1.5, -0.75, 0.4, -0.1), left=L(-0.1, 0.85, -1.4, 0.6, 0.7, 0.1))
    c.key(5, right_foot=ball(0.55, -0.9, 5, 0, 0.5), left_foot=ball(-0.7, 0.9, 35, 0, 0.45))
    c.key(9, "in", hips=(0, -0.97, 0.65, -24, -10, 0), chest=(-20, -8, 0),
          right_foot=ball(0.75, -0.65, -10), left_foot=ball(-0.75, 1.55, 30, 30))
    c.key(9, "out", right=R(-0.4, 0.95, -1.35, -0.8, 0.58, 0.05), left=L(0.25, 1.45, -1.35, 0.72, 0.68, 0.05))
    c.mark("windup", 10)
    c.key(17, "linear", hips=(0, -1.12, 0.8, -28, -26, 0), chest=(-20, -26, 0), head=(2, 0, 0),
          right=R(-0.45, 0.9, -1.25, -0.82, 0.52, 0.2), left=L(0.3, 1.45, -1.25, 0.74, 0.64, 0.2),
          right_foot=ball(0.75, -0.65, -10), left_foot=ball(-0.75, 1.55, 30, 30))
    # both feet leave the ground, it is a pounce and not a step
    c.key(20, "linear", right_foot=ball(0.75, -0.4, -10, 0, 0.75), left_foot=ball(-0.6, 0.1, 20, 0, 0.9))
    c.key(23, "inout", left_foot=ball(-0.35, -2.5, 8, 0, 0.12)).key(24, "linear", left_foot=ball(-0.35, -2.5, 8))
    c.key(22, "linear", right=R(-0.6, 0.6, -1.2, -0.85, 0.4, 0.3), left=L(0.35, 1.3, -1.25, 0.75, 0.6, 0.3))
    c.key(21, "inout", hips=(0, -0.45, -0.2, -20, 0, 0))
    c.key(23, "in", hips=(0, -0.77, -1.2, -20, 14, 2), chest=(-8, 2, 7))
    c.hit(24, ease="in", right=R(2.4, 1.75, -0.45, 0.75, 0.65, -0.1), left=L(-2.45, -0.15, -0.3, -0.9, -0.42, 0.05))
    c.key(24, "linear", hips=(0, -0.88, -1.33, -19, 0, 3), chest=(-4, -8, 10), pin=True)
    c.key(26, "out", hips=(0, -0.97, -1.4, -20, -14, 4), chest=(-2, -20, 12), pin=True)
    c.key(25, "linear", right_foot=ball(0.8, 0.1, -20, 35))
    c.key(29, "out", hips=(0, -0.95, -1.42, -20, -24, 5), chest=(5, -28, 16), head=(-8, 0, 0),
          right=R(2.35, 1.6, 0.15, 0.78, 0.6, 0.2), left=L(-2.35, -0.45, 0.25, -0.8, -0.5, 0.3),
          right_foot=ball(0.8, 0.1, -20, 35))
    c.mark("trail_on", 20).mark("trail_off", 29)
    c.key(46, "linear", hips=(0, -0.98, -1.42, -23, -26, 5), chest=(-4, -32, 13), head=(-4, 0, 0),
          right=R(2.35, 1.1, 0.5, 0.82, 0.3, 0.48), left=L(-2.35, 0.15, 0.75, -0.76, 0.0, 0.65),
          right_foot=ball(0.8, 0.1, -20, 35), left_foot=ball(-0.35, -2.5, 8))
    c.mark("recover", 46)
    c.key(60, hips=(0, -0.69, -0.6, -10, 14, 0), chest=(-8, -2, 2), right=R(1.6, 0.1, -0.9, 0.2, 0.2, -0.95),
          left=L(-1.5, 0.3, -0.7, -0.7, 0.1, 0.7))
    c.key(50, left_foot=ball(-0.35, -2.5, 8)).key(54, right_foot=ball(0.8, 0.1, -20, 35))
    home(c, 74)
    return c


def q():
    """Blackglass rush: a sprinter's crouch, gone, and a long skid behind the enemy. Then the blade is flicked clean and
    the wound opens."""
    c = Clip("q", 74)
    c.guard(0)
    c.key(4, "out", hips=(0, -1.15, 0.5, -26, 16, 0), chest=(-20, 26, -6), head=(8, 0, 0),
          right=R(-0.35, 0.0, -1.45, -0.95, 0.05, 0.3), left=L(-1.5, -0.6, -0.9, -0.5, 0.35, 0.8),
          right_foot=ball(0.5, -0.8, 5), left_foot=ball(-0.7, 1.5, 25, 40))
    c.key(11, "linear", hips=(0, -1.20, 0.65, -34, 22, 0), chest=(-15, 34, -8), head=(4, 0, 0),
          right=R(-0.45, 0.2, -1.45, -0.93, 0.1, 0.35), left=L(-1.5, -0.65, -0.95, -0.5, 0.35, 0.8),
          right_foot=ball(0.5, -0.8, 5), left_foot=ball(-0.7, 1.5, 25, 40))
    c.mark("windup", 5).mark("gone", 11)
    c.key(13, "linear", right_foot=ball(0.6, -0.55, -5, 0, 0.35), left_foot=ball(-0.65, 0.4, 10, 0, 0.6))
    c.key(16, "linear", left_foot=ball(-0.35, -2.1, -20, 0, 0.12)).key(17, "linear", left_foot=ball(-0.35, -2.2, -20))
    c.key(16, "in", hips=(0, -0.95, -0.7, -22, -26, 4), chest=(-10, -14, 6), pin=True)
    c.hit(17, ease="in", right=R(2.2, 0.55, -1.0, 0.65, 0.12, -0.75))
    c.key(19, "inout", left=L(-1.75, 0.35, -1.38, -0.82, 0.25, 0.42))
    c.key(18, "out", hips=(0, -1.08, -0.8, -20, -40, 5), chest=(-6, -24, 8), pin=True)
    c.key(22, "out", hips=(0, -1.21, -0.8, -16, -52, 6), chest=(0, -32, 10),
          right=R(2.5, 0.75, -0.1, 0.85, 0.35, 0.1), left=L(-1.75, 0.1, -1.45, -0.9, 0.2, 0.3),
          right_foot=ball(0.8, 1.05, -60, 20, 0))
    c.mark("trail_on", 13).mark("trail_off", 22)
    c.key(31, "linear", hips=(0, -1.21, -0.76, -18, -56, 6), chest=(-6, -37, 9),
          right=R(2.5, 0.95, 0.1, 0.8, 0.5, 0.25), left=L(-1.75, 0.0, -1.45, -0.9, 0.15, 0.35),
          right_foot=ball(0.8, 1.05, -60, 20), left_foot=ball(-0.35, -2.2, -20))
    # the blade goes up slowly and comes down like a whip
    c.key(37, "inout", hips=(0, -0.8, -0.72, 0, -58, 2), chest=(10, -30, 4), gaze=0.2, head=(0, -34, 0),
          right=R(1.7, 2.0, 0.2, 0.3, 0.85, 0.4), left=L(-1.5, -0.3, -0.9, -0.6, 0.1, 0.75))
    c.key(39, "linear", left=L(-1.7, -0.1, -1.0, -0.7, 0.0, 0.7), right=R(1.7, 2.0, 0.35, 0.3, 0.75, 0.55))
    c.key(41, "linear", right=R(1.5, 1.3, -1.3, 0.2, 0.75, -0.6))
    c.hit(42, right=R(1.35, 0.35, -1.9, 0.05, -0.3, -0.95, (0.9, -0.3, 0.2)), left=L(-1.6, 0.0, 0.45, -0.3, 0.15, 0.94),
          ease="in")
    c.key(42, "out", hips=(0, -0.72, -0.7, 0, -62, 3), chest=(-6, -46, 6), gaze=0.1, head=(4, -44, 0), pin=True,
          right_foot=ball(0.8, 1.05, -60, 20))
    c.key(45, "out", right=R(1.4, -0.1, -1.85, 0.1, -0.5, -0.86, (0.9, -0.3, 0.2)), left=L(-1.65, 0.05, 0.55, -0.35, 0.2, 0.92))
    c.key(54, "linear", hips=(0, -0.82, -0.7, -2, -65, 3), chest=(-10, -50, 6), gaze=0.1, head=(8, -50, 0),
          right=R(1.5, 0.1, -1.7, 0.2, -0.38, -0.9, (0.9, -0.3, 0.2)), left=L(-1.65, -0.05, 0.4, -0.35, 0.1, 0.93),
          right_foot=ball(0.8, 1.05, -60, 20), left_foot=ball(-0.35, -2.2, -20))
    c.mark("recover", 54)
    c.key(64, hips=(0, -0.55, -0.25, -4, -38, 0), chest=(-3, -20, 0))
    home(c, 74)
    return c


def e():
    """Knife fan: a flat backhand throw out of the turned body, then a leaping twist and the second fan from above."""
    c = Clip("e", 72)
    c.guard(0)
    c.key(5, "linear", hips=(0.1, -0.75, 0.3, -8, -34, 4), chest=(-6, -32, 4), head=(0, 8, 0),
          
          right_foot=ball(0.6, 0.6, -40), left_foot=ball(-0.5, -0.9, -10))
    c.key(9, "out", hips=(0.14, -0.85, 0.4, -10, -52, 4), chest=(-8, -46, 5))
    c.key(6, "out", left=L(0.3, 0.05, -1.45, 0.95, 0.05, 0.25))
    c.key(10, "linear", left=L(0.4, 0.05, -1.42, 0.92, 0.05, 0.38))
    c.key(8, "inout", right=R(1.75, 0.1, -0.9, 0.45, -0.1, -0.88))
    c.key(4, "linear", left=L(-0.5, 0.0, -1.5, 0.35, 0.0, -0.93))
    c.key(6, left_foot=ball(-0.5, -0.9, -10)).key(11, "inout", left_foot=ball(-0.75, -1.8, 15))
    c.key(12, "in", hips=(0, -0.8, -0.35, -10, 10, -3), chest=(-4, 10, -4))
    c.hit(13, ease="in", left=L(-1.7, 1.05, -1.45, -0.45, 0.2, -0.87), right=R(2.35, -0.1, -0.35, 0.92, 0.38, -0.1))
    c.key(14, "linear", left=L(-2.35, 1.1, -0.75, -0.85, 0.25, -0.35))
    c.key(16, "out", left=L(-2.45, 1.2, -0.45, -0.95, 0.25, 0.15))
    c.key(14, "out", hips=(-0.05, -0.8, -0.45, -10, 24, -4), chest=(-2, 28, -5), pin=True)
    c.key(19, "inout", left=L(-2.1, 0.7, 0.2, -0.85, 0.1, 0.4))
    c.key(17, "out", right=R(1.5, -0.1, 0.2, 0.4, 0.3, 0.8),
          hips=(-0.05, -0.90, -0.4, -12, 40, -4), chest=(-4, 34, -5))
    c.mark("throw1", 13).mark("trail_on", 9).mark("trail_off", 17)
    c.key(16, right_foot=ball(0.6, 0.6, -40), left_foot=ball(-0.75, -1.8, 15))
    # up and round, legs folded under the body
    c.key(20, "in", ride=0, hips=(-0.05, -0.7, -0.4, -4, 90, -8), right_foot=ball(0.6, -0.4, 40, 0, 0.6), left_foot=ball(-0.75, -1.5, 60, 0, 0.1))
    c.key(23, ride=1, right_foot=(0.45, 0.4, 1.3, 0, 0), left_foot=(-0.45, 0.1, 0.8, 0, 0))
    c.key(26, hips=(0, 1.15, -0.3, 4, 235, -16), chest=(6, 0, 0), right=R(1.5, 1.7, 0.2, 0.3, 0.9, 0.1, (0.8, 0, -0.3)),
          left=L(-1.4, -0.1, -0.9, -0.4, 0.1, 0.9))
    c.key(31, hips=(0, 1.2, -0.45, 8, 335, -4), chest=(14, -32, 4), right=R(1.6, 1.95, 0.5, 0.35, 0.65, 0.65),
          left=L(-0.9, 1.0, -1.45, -0.7, 0.5, 0.4), right_foot=(0.55, -0.7, 2.0, 0, 0), left_foot=(-0.55, 1.1, 1.0, 0, 0))
    c.key(32, "linear", right=R(1.65, 1.9, 0.6, 0.35, 0.55, 0.75))
    c.key(35, "in", hips=(0, 0.8, -0.7, -10, 354, 8), chest=(-8, -14, 14), pin=True)
    c.hit(36, ease="in", right=R(2.55, 1.15, -0.55, 0.72, -0.1, -0.68), left=L(-2.0, 0.0, 0.3, -0.6, -0.15, 0.78))
    c.key(37, "out", hips=(0, 0.5, -0.8, -16, 360, 8), chest=(-18, -8, 12), pin=True)
    c.key(38, "linear", right=R(2.3, 0.3, -1.0, 0.45, -0.5, -0.74))
    c.key(36, ride=0.6, right_foot=(1.1, -0.5, 1.7, -25, 0), left_foot=(-0.95, 1.1, 0.8, 15, 0))
    c.key(40, "in", ride=0, right_foot=ball(0.45, -2.2, 365, 0, 0.35), left_foot=ball(-0.85, 0.7, 400, 0, 0.4))
    c.key(42, "linear", right_foot=ball(0.45, -2.2, 365), left_foot=ball(-0.85, 0.85, 400, 30))
    c.key(41, "in", hips=(0, -0.72, -0.75, -16, 384, 4), chest=(-16, 4, 5))
    c.key(41, "out", right=R(2.25, -0.3, -1.05, 0.5, -0.12, -0.85), left=L(-2.35, -0.1, 0.2, -0.9, 0.0, 0.45))
    c.mark("throw2", 36).mark("land", 41)
    c.key(44, "out", hips=(0, -0.95, -0.7, -14, 388, 4), chest=(-14, 6, 5))
    c.key(54, "linear", hips=(0, -0.85, -0.66, -11, 391, 4), chest=(-10, 14, 6), right=R(2.3, -0.05, -0.95, 0.55, 0.05, -0.83),
          left=L(-2.35, 0.1, 0.3, -0.9, 0.1, 0.45), right_foot=ball(0.45, -2.2, 365), left_foot=ball(-0.85, 0.85, 400, 30))
    c.mark("recover", 54)
    home(c, 72, 1)
    return c


def r():
    """Smoke veil: the bomb is held up, smashed on the ground, and the body goes backwards over its own smoke."""
    c = Clip("r", 72)
    c.guard(0)
    c.key(4, "out", hips=(0.05, -0.25, 0.2, 8, -14, 0), chest=(12, -20, 6), head=(-4, 0, 0),
          left=L(-0.2, 0.75, -1.35, -0.85, 0.3, 0.4))
    c.key(3, "linear", right=R(1.95, 0.7, -0.95, 0.75, 0.05, -0.65))
    c.key(6, "linear", right=R(2.2, 1.75, -0.35, 0.95, 0.1, 0.2))
    c.key(8, "linear", right=R(1.95, 2.35, 0.1, 0.5, -0.2, 0.83))
    c.key(9, "linear", hips=(0.05, -0.12, 0.28, 11, -20, 0), chest=(18, -26, 7),
          right=R(1.95, 2.4, 0.2, 0.5, -0.25, 0.8), left=L(-0.15, 0.8, -1.35, -0.85, 0.3, 0.45))
    c.key(3, right_foot=ball(1.0, -1.0, -15), left_foot=ball(-0.7, 0.5, 40, 25))
    c.key(8, right_foot=ball(1.0, -1.0, -15)).key(13, "inout", right_foot=ball(1.65, -1.0, -40))
    c.key(10, left_foot=ball(-0.7, 0.5, 40, 30))
    c.key(11, "inout", hips=(0.05, -0.18, 0.2, 9, -20, 0), chest=(19, -28, 6))
    c.key(13, "linear", hips=(0.08, -0.75, -0.2, -6, -16, -6), chest=(-6, -28, -7))
    c.key(12, "linear", right=R(1.95, 2.35, 0.35, 0.45, 0.0, 0.89))
    c.hit(14, ease="in", right=R(2.5, -0.4, -1.0, 0.97, 0.15, 0.15, (0.2, 0.9, -0.35)))
    c.key(10, "linear", left=L(-0.25, 0.75, -1.35, -0.85, 0.3, 0.42))
    c.key(14, "in", left=L(-2.3, 1.35, -0.6, -0.85, 0.5, -0.1))
    c.key(14, "linear", hips=(0.15, -1.08, -0.42, -13, -16, -11), chest=(-32, -24, -16), pin=True)
    c.key(20, "linear", hips=(0.15, -1.18, -0.38, -13, -14, -11), chest=(-37, -20, -14), right=R(2.42, -0.2, -0.9, 0.96, 0.2, 0.2, (0.2, 0.9, -0.35)),
          left=L(-2.25, 1.45, -0.6, -0.85, 0.52, -0.05), right_foot=ball(1.65, -1.0, -40), left_foot=ball(-0.7, 0.5, 40, 30))
    c.mark("smash", 14)
    # backwards over the smoke
    c.key(25, "in", hips=(0, -0.2, 0.1, 20, 6, 0), chest=(20, 0, 0), right=R(1.5, 1.6, -0.6, 0.2, 0.9, 0.2),
          left=L(-1.5, 1.4, -0.7, -0.3, 0.2, 0.9), ride=0, right_foot=ball(0.5, -1.0, 0, 30), left_foot=ball(-0.6, 0.45, 20, 40))
    c.key(28, ride=1, right_foot=(0.45, -0.5, 0.9, 0, 0), left_foot=(-0.45, -0.1, 0.6, 0, 0))
    c.key(32, hips=(0, 2.2, 0.9, 185, 2, 0), chest=(4, 0, 0), right=R(2.1, 0.9, -0.7, 0.8, 0.4, -0.2),
          left=L(-1.9, 0.6, -0.9, -0.7, 0.2, 0.6), right_foot=(0.6, 0.5, 0.45, 0, 0), left_foot=(-0.5, -0.8, 1.35, 0, 0))
    c.key(38, hips=(0, 0.6, 1.5, 318, 0, 0), chest=(-24, 0, 0), ride=1)
    c.key(42, "in", ride=0, right_foot=ball(2.45, 0.8, -70), left_foot=ball(-0.8, 1.5, 25, 25),
          hips=(-0.2, -1.0, 1.5, 336, -14, 6), chest=(-18, -12, 8))
    c.mark("land", 42)
    c.key(42, "out", right=R(2.1, 0.45, -1.2, -0.55, 0.3, -0.75), left=L(-2.2, -0.5, 0.2, -0.7, 0.2, 0.65))
    c.key(45, "out", hips=(-0.3, -1.38, 1.45, 340, -30, 5), chest=(-24, -20, 7), head=(6, 0, 0))
    c.key(54, "linear", hips=(-0.3, -1.34, 1.42, 344, -34, 4), chest=(-14, -24, 6), head=(8, 0, 0), right=R(2.1, 0.6, -1.2, -0.6, 0.35, -0.7),
          left=L(-2.2, -0.45, 0.25, -0.7, 0.2, 0.68), right_foot=ball(2.45, 0.8, -70), left_foot=ball(-0.8, 1.5, 25, 25))
    c.mark("recover", 54)
    c.guard(72, hips=(0, -0.55, 0, 350, 24, 0))
    return c


def c_():
    """Mirror of night: both blades go into his own shadow, it holds on, and he tears two of himself out of it."""
    c = Clip("c", 78)
    c.sink = -0.1
    c.guard(0)
    c.key(4, "out", hips=(0, -0.2, 0.1, 8, 6, 0), chest=(14, 4, 0), right=R(1.0, 2.1, -0.5, 0.1, 0.2, -0.95),
          left=L(-1.7, 1.5, -0.7, -0.4, 0.2, -0.9), right_foot=ball(0.6, -0.75, 0), left_foot=ball(-0.6, 0.7, 30, 20))
    c.key(7, "linear", hips=(0, -0.3, 0.1, 10, 6, 0), chest=(18, 4, 0), right=R(0.95, 2.2, -0.3, 0.1, 0.4, -0.9),
          left=L(-1.75, 1.6, -0.55, -0.45, 0.35, -0.8))
    c.key(12, "in", hips=(0, -1.12, -0.25, -32, 8, 0), chest=(-28, 6, 0), head=(-10, 0, 0),
          right=((1.75, -1.06, -1.95), (0.12, -0.96, -0.25)), left=((-1.7, -1.02, -2.0), (-0.3, -0.92, -0.2)))
    c.key(10, "linear", left=L(-1.4, 0.9, -1.2, -0.3, -0.5, -0.8))
    c.mark("stab", 12)
    # the blades are stuck: the legs push, the back bends, the right shoulder pulls first
    c.key(16, "out", path="root", hips=(0, -1.2, -0.2, -33, 6, 0), chest=(-32, 4, 0), right=((1.75, -1.06, -1.95), (0.12, -0.96, -0.25)), left=((-1.7, -1.02, -2.0), (-0.3, -0.92, -0.2)))
    c.key(20, "inout", path="root", hips=(0.04, -1.02, 0.02, -34, 1, -4), chest=(-24, -2, -5), head=(-18, 0, 4), gaze=0.4, right=((1.75, -1.06, -1.95), (0.12, -0.96, -0.25)), left=((-1.7, -1.02, -2.0), (-0.3, -0.92, -0.2)))
    c.key(23, "linear", path="root", hips=(0.03, -1.1, -0.13, -36, 0, -3), chest=(-33, 2, 2), head=(-18, 0, -4), right=((1.75, -1.06, -1.95), (0.12, -0.96, -0.25)), left=((-1.7, -1.02, -2.0), (-0.3, -0.92, -0.2)))
    c.key(26, "linear", path="root", hips=(0.05, -1.0, 0.04, -33, -2, -4), chest=(-24, -5, -6), head=(-16, 0, 4), gaze=0.4,
          right=((1.75, -1.06, -1.95), (0.12, -0.96, -0.25)), left=((-1.7, -1.02, -2.0), (-0.3, -0.92, -0.2)),
          right_foot=ball(0.6, -0.75, 0))
    c.key(26, right_foot=ball(0.6, -0.75, 0)).key(34, "inout", right_foot=ball(1.65, -1.0, -32))
    c.key(27, left_foot=ball(-0.6, 0.7, 30, 20)).key(35, "inout", left_foot=ball(-1.25, 1.5, 45, 20))
    c.key(29, "in", hips=(0.05, -0.38, 0.0, -4, -24, -2), chest=(4, -14, -4), gaze=0.5, head=(4, 0, 0))
    c.hit(30, ease="in", right=R(2.05, 1.7, -0.7, 0.78, 0.55, -0.28))
    c.key(25, "linear", path="root", left=((-1.7, -1.02, -2.0), (-0.3, -0.92, -0.2)))
    # the left blade lets go a beat before the right one, both are out when it cuts
    c.key(29, "in", left=L(-2.35, 0.55, -0.4, -0.92, 0.15, -0.1, (-0.32, 0.94, 0.15)))
    c.key(31, "out", hips=(0.05, -0.2, 0.1, 2, -20, -2), chest=(17, -10, -5), pin=True)
    c.key(35, "out", left=L(-2.35, 0.85, -0.2, -0.92, 0.3, 0.1))
    c.key(36, "out", hips=(0.05, -0.12, 0.16, 0, -14, 0), chest=(26, -8, -4), head=(4, 0, 0), gaze=0.3,
          right=R(2.2, 1.95, -0.35, 0.82, 0.5, -0.25), left=L(-2.35, 0.95, -0.1, -0.92, 0.35, 0.15),
          right_foot=ball(1.65, -1.0, -32))
    c.mark("trail_on", 26).mark("trail_off", 36)
    c.key(48, "linear", hips=(0.03, -0.3, 0.14, 0, -16, 0), chest=(27, -10, -4), head=(-14, 0, 0), gaze=0.6,
          right=R(2.3, 1.85, -0.3, 0.86, 0.45, -0.22), left=L(-2.25, 1.35, 0.4, -0.85, 0.42, 0.35),
          left_foot=ball(-1.25, 1.5, 45, 20), right_foot=ball(1.65, -1.0, -32))
    c.mark("recover", 48)
    c.key(62, hips=(0, -0.6, 0, -4, -10, 0), chest=(0, -4, 0), gaze=1, head=(0, 0, 0), right=R(1.7, 0.3, -0.7, 0.4, 0.2, -0.9),
          left=L(-1.6, 0.0, -0.3, -0.7, -0.1, 0.7))
    home(c, 78)
    return c


def x():
    """Thousand shadows: he is lifted by the dark, folds up, bursts open, strikes from three sides and falls on them."""
    c = Clip("x", 196)
    c.guard(0)
    c.key(5, "out", hips=(0, -0.95, 0.1, -20, 4, 0), chest=(-22, 4, 0), head=(-14, 0, 0), gaze=0.3,
          right=R(0.2, 0.0, -1.6, -0.95, -0.1, -0.2), left=L(-0.2, 0.35, -1.65, 0.95, 0.1, -0.2),
          right_foot=ball(0.5, -0.8, 0), left_foot=ball(-0.55, 0.5, 20))
    c.key(3, "linear", left=L(-1.0, 0.2, -1.5, 0.0, -0.1, -1))
    c.key(14, "linear", hips=(0, -1.05, 0.1, -22, 2, 0), chest=(-24, 2, 0), head=(-18, 0, 0),
          right_foot=ball(0.5, -0.8, 0), left_foot=ball(-0.55, 0.5, 20))
    c.key(24, "inout", right=R(1.7, 0.1, -1.2, 0.5, -0.1, -0.85), left=L(-1.7, 0.1, -1.2, -0.5, -0.15, -0.85))
    # lifted, arms hanging away from the body, the head stays down
    c.key(40, "inout", hips=(0, 1.3, 0, 6, 0, 3), chest=(8, 0, 4), head=(-34, 0, 0), gaze=0,
          right=R(2.0, -0.05, 0.1, 0.35, -0.85, 0.2), left=L(-2.0, -0.15, 0.2, -0.3, -0.85, 0.3),
          right_foot=(0.35, 0.1, 1.25, -8, 0), left_foot=(-0.3, 0.35, 1.55, 8, 0))
    c.key(50, "linear", hips=(0, 1.65, 0, 9, 10, -4), chest=(15, 6, -5), head=(-38, 0, 0),
          right=R(2.05, 0.1, 0.15, 0.4, -0.8, 0.25), left=L(-2.05, 0.0, 0.25, -0.35, -0.8, 0.35),
          right_foot=(0.35, 0.15, 1.5, -8, 0), left_foot=(-0.3, 0.4, 1.8, 8, 0))
    c.mark("lift", 16)
    # folds shut
    c.key(53, "linear", left=L(-1.3, 0.3, -1.1, -0.1, -0.3, -0.95), right=R(1.0, 0.3, -1.3, 0.2, 0.2, -0.95))
    c.key(57, "out", hips=(0, 1.9, 0.2, -22, 24, 0), chest=(-30, 18, 0), head=(10, 0, 0), gaze=1,
          right=R(-0.35, 0.65, -1.2, -0.6, 0.75, 0.3), left=L(0.3, 0.2, -1.4, 0.88, 0.25, 0.3),
          right_foot=(0.45, -0.7, 2.7, 0, 0), left_foot=(-0.45, 0.2, 2.4, 0, 0))
    c.key(66, "linear", left=L(0.25, 0.2, -1.4, 0.9, 0.2, 0.2))
    c.key(65, "linear", hips=(0, 2.05, 0.3, -26, 32, 0), chest=(-34, 24, 0),
          right_foot=(0.45, -0.7, 2.9, 0, 0), left_foot=(-0.45, 0.2, 2.6, 0, 0))
    c.mark("fold", 57)
    c.key(68, "linear", left=L(-0.9, 0.1, -1.6, -0.3, -0.1, -0.95))
    c.key(69, "in", hips=(0, 2.1, -0.2, 10, -4, 0), chest=(26, -4, 3))
    c.hit(70, ease="in", right=R(2.2, 1.2, -0.75, 0.8, 0.35, -0.45), left=L(-2.2, 0.0, -0.7, -0.85, -0.35, -0.35),
          right_foot=(0.9, -0.8, 3.3, -20, 0), left_foot=(-0.8, 1.6, 1.9, 15, 0))
    c.key(74, "out", hips=(0, 2.1, -0.2, 16, -14, 7), chest=(30, -12, 9), right=R(2.3, 1.6, 0.15, 0.75, 0.6, 0.15),
          right_foot=(0.95, -0.9, 3.4, -20, 0), left_foot=(-0.85, 1.9, 2.0, 15, 0))
    c.key(78, "out", left=L(-2.3, -0.3, 0.4, -0.75, -0.55, 0.3))
    c.key(80, "linear", hips=(0, 2.15, -0.15, 18, -17, 8), chest=(33, -14, 10))
    # one: low on the left, a backhand that opens to the right
    c.key(80, "linear", right=R(2.4, 0.4, -0.3, 0.85, 0.0, -0.5))
    c.key(83, "linear", right=R(1.4, 0.6, -1.25, -0.2, 0.3, -0.9), left=L(-2.0, 0.0, -0.4, -0.85, 0.0, 0.0))
    c.key(83, "linear", hips=(-1.1, 0.4, -0.7, 0, 10, 4), chest=(12, 2, 6), right_foot=(-0.6, 0.3, 0.9, -10, 0), left_foot=(-1.6, -0.6, 0.8, 0, 0))
    c.key(86, "out", hips=(-1.7, -0.95, -1.0, -22, 30, 0), chest=(-16, 30, 0), head=(0, 0, 0),
          right=R(-0.3, 0.3, -1.35, -0.92, 0.2, 0.2), left=L(-1.6, 0.4, -1.1, -0.5, 0.6, -0.6),
          right_foot=(-0.95, -1.95, 0, -14, 0), left_foot=(-2.5, 1.0, 0, 25, 20))
    c.key(90, "in", hips=(-1.5, -0.90, -1.3, -20, -8, -6), chest=(-14, -14, -10))
    c.hit(91, ease="in", right=R(2.35, 0.25, -0.95, 0.65, 0.05, -0.75), left=L(-0.9, 0.35, -1.35, 0.45, 0.6, -0.6))
    c.key(95, "out", hips=(-1.45, -0.80, -1.25, -18, -20, -7), chest=(-8, -26, -10), right=R(2.4, 1.1, 0.0, 0.8, 0.5, 0.2),
          right_foot=(-0.95, -1.95, 0, -14, 0), left_foot=(-2.5, 1.0, 0, 25, 20))
    # two: high on the right, the reversed blade
    c.key(96, "linear", right_foot=(-0.8, -1.6, 0.4, -12, 0), left_foot=(-2.2, 0.7, 0.4, 25, 10))
    c.key(99, "linear", right=R(1.5, 0.4, -1.3, 0.1, 0.1, -1))
    c.key(98, "linear", hips=(0.4, -0.2, -1.2, -12, 48, 0), right_foot=(0.6, 0, 0.6, 0, 0), left_foot=(-0.6, -0.9, 0.8, 20, 0))
    c.key(101, "out", hips=(1.7, 0.5, -1.0, -6, 58, 0), chest=(4, 34, -6), left=L(-1.7, -0.3, 0.5, -0.4, -0.3, 0.85),
          right=R(0.2, 0.2, -1.4, -0.8, 0.2, -0.4), right_foot=(2.2, -0.9, 0.9, 20, 0), left_foot=(1.2, 0.6, 1.4, 50, 0))
    c.key(105, "in", hips=(1.6, 0.75, -1.4, 2, -8, -4), chest=(6, -12, -16))
    c.hit(106, ease="in", left=L(-2.4, 1.3, -0.8, -0.9, 0.4, -0.2), right=R(2.2, 0.5, 0.4, 0.8, 0.15, 0.55),
          right_foot=(2.5, -1.7, 1.9, 10, 0))
    c.key(103, "inout", right=R(2.0, 0.3, -0.7, 0.85, 0.05, -0.5))
    c.key(110, "out", hips=(1.5, 0.95, -1.5, 6, -26, -5), chest=(10, -26, -18), left=L(-1.9, 2.1, -0.4, -0.85, 0.35, 0.35),
          right_foot=(2.3, -1.2, 2.0, 10, 0), left_foot=(0.9, -1.6, 1.6, 0, 0))
    # up over them, one blade pointing the way, the other drawn back over the head
    c.key(113, "inout", hips=(1.0, 0.45, -1.2, -12, -8, 0), chest=(-14, -8, 0), right_foot=(1.6, -0.6, 2.0, 10, 0), left_foot=(0.5, 0.2, 2.2, 0, 0))
    c.key(120, "out", hips=(0, 4.2, -0.4, 14, -24, 6), chest=(18, -26, 8), head=(-10, 0, 0),
          right=R(1.35, 2.2, 0.3, 0.2, 0.75, 0.6), left=L(-0.8, 0.9, -1.55, -0.2, -0.35, -0.9),
          right_foot=(0.5, 1.3, 4.6, 0, 0), left_foot=(-0.5, -0.4, 5.3, 0, 0))
    c.key(131, "inout", hips=(0, 4.65, -0.35, 20, -34, 7), chest=(26, -36, 9), right=R(1.35, 2.1, 0.75, 0.25, 0.3, 0.9),
          left=L(-0.75, 0.85, -1.6, -0.15, -0.4, -0.9), right_foot=(0.5, 1.5, 5.0, 0, 0), left_foot=(-0.5, -0.5, 5.7, 0, 0))
    c.mark("peak", 120)
    c.key(135, "linear", right_foot=ball(1.2, -1.6, -28, 0, 3.0))
    c.key(137, "linear", right_foot=ball(1.2, -1.6, -28, 0, 1.5), left_foot=ball(-1.1, 1.85, 30, 0, 0.9))
    c.key(135, "linear", left=L(-1.3, 0.95, -1.35, -0.4, 0.0, -0.9))
    c.key(134, "linear", right=R(1.45, 2.2, 0.6, 0.3, 0.35, 0.9))
    c.key(138, "in", hips=(0.1, -0.44, -1.0, -15, -10, -10), chest=(-26, -14, -14), pin=True)
    c.key(138, "linear", right_foot=ball(1.2, -1.6, -28), left_foot=ball(-1.1, 1.85, 30, 45))
    c.hit(138, ease="in", right=((2.6, -0.95, -1.9), (0.6, -0.78, -0.18)), left=L(-2.1, 1.4, 0.3, -0.8, 0.6, 0.1, (-0.2, 0.3, -0.9)))
    c.key(142, "out", path="root", right=((2.6, -0.95, -1.9), (0.6, -0.78, -0.18)), hips=(0.1, -0.42, -1.0, -16, -14, -12), chest=(-30, -20, -17))
    c.key(144, "out", left=L(-1.8, 1.5, 0.95, -0.5, 0.5, 0.7, (-0.5, 0.1, -0.8)))
    c.mark("trail_on", 66).mark("trail_off", 142)
    c.key(160, "linear", path="root", hips=(0.1, -0.5, -0.98, -15, -17, -11), chest=(-27, -26, -15), head=(20, 0, 0),
          right=((2.6, -0.95, -1.9), (0.6, -0.78, -0.18)), left=L(-1.85, 1.15, 1.05, -0.5, 0.3, 0.8),
          right_foot=ball(1.2, -1.6, -28), left_foot=ball(-1.1, 1.85, 30, 45))
    c.mark("recover", 160)
    c.key(174, "inout", hips=(0, -0.55, -0.6, 0, -10, 0), chest=(2, -12, 4), right=R(2.0, 0.1, -0.3, 0.7, -0.2, -0.6),
          left=L(-1.9, 0.0, -0.2, -0.7, -0.3, 0.5))
    c.key(166, right_foot=ball(1.2, -1.6, -28))
    home(c, 196)
    return c


CLIPS = [m1_1, m1_2, m1_3, m1_4, m1_5, q, e, r, c_, x]
