"""The clips of the zephyrin race. How to write one: docs/combat/AUTHORING.md, worked example: cindren.py

Zephyrin fences: side-on, upright, the point leads and the free arm balances behind. The arm is long before the foot
lands, the hand comes back faster than it went, and every phrase ends in one line that is held.
"""
from math import sin, cos, radians

import clip as base
import rigmath as rig
from clip import Clip as Plain, blade, guard, lift_heels

WEAPON = "rapier"
# degrees a joint may turn in one frame; above 60 the arm blinks instead of moving
FASTEST = 58
ARM, LEG = 1.56, 1.735
# how far a knee may sink into the floor
DEEP = 0.2
BLADE = blade(WEAPON)[1]
SIDES = {"right": 1, "left": -1}

# en garde, the same numbers as stance.ready in Data/Kits/zephyrin.luau
base.GUARDS["zephyrin:rapier"] = {
    "hips": [0, -0.3, 0.05, 1, 40, -3], "chest": [3, 12, -2], "grip": 0,
    "right": [[1.0, 0.3, -1.95], [-0.1, 0.2, -1], [0, -1, -0.3]],
    "left": [[-1.45, 1.6, 0.95], [0.1, 0.35, -1], [-0.2, 1, 0.1]],
    "right_foot": [0.32, -0.8, 0, -4], "left_foot": [-0.42, 0.85, 0, 72, 14],
}


def way(yaw, pitch):
    """A direction: yaw to the right of the enemy, pitch up."""
    y, p = radians(yaw), radians(pitch)
    return (sin(y) * cos(p), sin(p), -cos(y) * cos(p))


def lean(turn, ahead, right):
    """Pitch and roll that tip a body turned to the left by turn towards the enemy and to the right, in degrees."""
    t = radians(turn)
    return -ahead * cos(t) + right * sin(t), -ahead * sin(t) - right * cos(t)


def ball(x, z, turn=0, heel=0, lift=0):
    """A foot by where its ball stands, so it can turn on the ball without sliding."""
    t = radians(turn)
    return (x + 0.4 * sin(t), z + 0.4 * cos(t), lift, turn, heel)


class Clip(Plain):
    """A clip written in fencing terms: body() leans towards the enemy however far it is turned, arm() says where the
    arm and the blade point. It keeps legs on the ground, blades out of it and joints below FASTEST."""

    def __init__(self, name, length):
        super().__init__(name, WEAPON, length)
        self.arms, self.known, self.up = [], None, None

    def body(self, frame, x, y, z, turn, twist=0, tip=(0, 0), bend=(0, 0), ease=None, pin=False, **more):
        """turn: hips to the left. twist: chest on top. tip: hips lean ahead, right. bend: chest leans on top."""
        a, b = lean(turn, *tip), lean(turn + twist, *bend)
        return self.key(frame, ease, pin=pin, hips=(x, y, z, a[0], turn, a[1]), chest=(b[0], twist, b[1]), **more)

    def arm(self, frame, side, at, aim=None, ease=None, pin=True, path="chest"):
        """at: yaw, pitch of the arm and how long it is (1.6 is straight); aim: yaw, pitch of the blade."""
        self.arms.append((frame, side, at, aim, ease, pin, path))
        return self

    def feet(self, frame, right=None, left=None, ease=None):
        for name, spec in (("right_foot", right), ("left_foot", left)):
            if spec:
                self.key(frame, ease, pin=True, **{name: ball(*spec)})
        return self

    def stand(self, frame, *names):
        """Feet stay where their last key put them until this frame."""
        for name in names or ("right_foot", "left_foot"):
            last = [k for k in self.tracks[name] if k[0] <= frame][-1]
            self.key(frame, pin=True, **{name: last[1]})
        return self

    def done(self):
        """Arms are placed when the body has all its keys, they hang on its shoulders."""
        for frame, side, at, aim, ease, pin, path in self.arms:
            pose = Plain.sample(self, frame, resolved=False)
            shoulder = rig.torso(pose["hips"], pose["chest"])[1].point((SIDES[side], 0.563, 0))
            out = way(at[0], at[1])
            hand = rig.add(shoulder, rig.mul(out, at[2]))
            if aim:
                spec = (hand, way(*aim), rig.add(rig.mul(out, 0.6), (0, -0.8, 0)))
            else:
                # an empty hand goes on in the line of the arm
                up = rig.sub((0.2, 1, -0.35), rig.mul(out, rig.dot((0.2, 1, -0.35), out)))
                spec = (hand, up, out)
            self.key(frame, ease, path, pin, **{side: spec})
        self.arms = []
        return self

    # ---- staying honest
    def heave(self, frame):
        """How much the hips must rise or sink here: legs reach the ground, knees and seat stay out of it."""
        pose = Plain.sample(self, frame)
        if pose["ride"] > 0:
            return 0
        hips, up = list(pose["hips"]), 0
        for name, x in (("right_foot", 0.5), ("left_foot", -0.5)):
            while pose[name][2] <= 0.1:
                socket = rig.torso(hips, pose["chest"])[0].point((x, -0.2, 0))
                if rig.size(rig.sub((rig.sole(pose[name], (0, rig.CF())) * rig.FOOT).p, socket)) <= LEG or up < -0.8:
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
        """The knee stays in the plane of the leg and points where the toes do, so a long lunge cannot flip it."""
        leg = rig.unit(whole.back(rig.sub(ankle.p, whole.point((x, -1, 0)))))
        toes = whole.back(rig.mul(ankle.z, -1))
        side = rig.cross(toes, leg)
        plain = rig.cross((1, 0, 0.35 if x > 0 else -0.35), leg)
        # toes along the leg say nothing about the knee
        share = rig.clamp(rig.size(side) * 1.6 - 0.3, 0, 1)
        return rig.add(rig.mul(plain, 1), rig.mul(rig.sub(toes, rig.mul(leg, rig.dot(toes, leg))), share))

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
            for name in SIDES:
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
            for name, x in SIDES.items():
                hand, socket = p[name], upper.point((x, 0.563, 0))
                hand = hand.at((hand.p[0], max(hand.p[1], rig.FLOOR + 0.3), hand.p[2]))
                arm = rig.sub(hand.point((0, 0.125, 0)), socket)
                far = rig.clamp(rig.size(arm), 0.63, ARM)
                hand = hand.at(rig.add(hand.p, rig.mul(rig.unit(arm), far - rig.size(arm))))
                aim = rig.mul(hand.z, -1)
                low = (rig.FLOOR + 0.06 - hand.p[1]) / BLADE
                if name == "right" and aim[1] < low:
                    flat = max(1e-6, (aim[0] ** 2 + aim[2] ** 2) ** 0.5)
                    wide = max(0, 1 - low * low) ** 0.5
                    hand = rig.grasp(hand.p, (aim[0] * wide / flat, low, aim[2] * wide / flat), rig.mul(hand.y, -1))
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


def follow(c, other, frame, turns=0):
    """Begin where the last hit of the combo opens; turns takes whole turns of a spin out again."""
    c.start_from(other, frame)
    for name, i in (("hips", 4), ("right_foot", 3), ("left_foot", 3)):
        v = list(c.tracks[name][0][1])
        v[i] += 360 * turns
        c.key(0, pin=True, **{name: tuple(v)})
    return c


def home(c, turns=0):
    """The guard after whole turns to the left, with the feet turned along so they do not wind back."""
    pose = guard(WEAPON)
    for name in ("right_foot", "left_foot"):
        x, z, lift, turn, *heel = pose[name]
        pose[name] = (x, z, lift, turn + 360 * turns, *heel)
    c.guard(c.length, turns=turns, right_foot=pose["right_foot"], left_foot=pose["left_foot"])
    return c.done()


def m1_1():
    """First touch: the hand slips back, the arm is long before the foot lands, the free arm drops into the line."""
    c = Clip("m1_1", 34)
    c.guard(0)
    c.body(3, -0.05, -0.4, 0.36, 14, -14, (-6, 3), (-3, 0), "out", head=(0, 4, 0))
    c.body(5, -0.08, -0.44, 0.44, 8, -20, (-8, 3), (-4, 0), "linear")
    c.arm(4, "right", (48, -24, 0.8), (-2, 6), "out").arm(6, "right", (52, -24, 0.74), (-2, 6), "linear")
    c.arm(4, "left", (-62, 22, 1.25), ease="out").arm(6, "left", (-58, 24, 1.25), ease="linear")
    c.feet(4, left=(-0.42, 0.9, 72, 14)).stand(3, "right_foot")
    c.feet(9, (0.15, -2.95, -2), ease="inout").feet(11, left=(-0.42, 0.9, 72, 30))
    c.body(9, -0.32, -0.46, -1.0, 50, 12, (10, -8), (4, -4), "in", pin=True, head=(0, 0, 0))
    c.hit(9)
    c.arm(9, "right", (14, 3, 1.62), (1, 0), "in")
    c.arm(12, "left", (-152, -10, 1.55), ease="out").arm(8, "left", (-100, 30, 1.35), ease="linear")
    c.body(11, -0.36, -0.55, -1.2, 55, 16, (12, -9), (6, -4), "out", pin=True)
    c.mark("trail_on", 6).mark("trail_off", 12)
    c.arm(18, "right", (13, 5, 1.6), (1, 2), "linear").arm(18, "left", (-150, -5, 1.55), ease="linear")
    c.body(18, -0.34, -0.53, -1.17, 54, 14, (10, -8), (5, -4), "linear").stand(18)
    c.mark("recover", 18)
    # the hand first, then the foot
    c.arm(23, "right", (20, -10, 1.15), (-4, 10)).arm(26, "left", (-140, 40, 1.35))
    c.stand(20, "right_foot").stand(25, "left_foot")
    return home(c)


def m1_2():
    """Crosswind: the point drops under the blade, and she comes up out of the lunge onto her toes behind a flicked cut."""
    c = Clip("m1_2", 40)
    follow(c, m1_1(), 16)
    c.body(4, -0.05, -0.85, -0.85, 72, 24, (6, -6), (4, -4), "out")
    c.body(6, -0.06, -0.82, -0.8, 74, 28, (5, -7), (4, -5), "linear")
    c.arm(4, "right", (-38, -30, 1.25), (-62, -24), "out").arm(6, "right", (-42, -32, 1.2), (-70, -22), "linear")
    c.arm(5, "left", (200, 10, 1.4), ease="out")
    c.stand(4).feet(10, (0.35, -1.55, -8, 20), ease="inout")
    c.body(11, 0.05, -0.18, -0.55, 26, -4, (0, 2), (-3, 2), "in", pin=True)
    c.hit(11)
    c.arm(9, "right", (-22, -14, 1.45), (-55, -14), "in")
    c.arm(11, "right", (14, 10, 1.6), (6, 8), "in")
    c.arm(11, "left", (-125, -8, 1.45), ease="inout")
    c.body(14, 0.1, -0.02, -0.5, 4, -16, (-3, 4), (-6, 4), "out", pin=True)
    c.arm(14, "right", (50, 46, 1.58), (62, 52), "out")
    c.feet(14, left=(-0.38, 0.35, 48, 30), ease="inout")
    c.arm(16, "left", (-108, -18, 1.55), ease="out")
    c.mark("trail_on", 7).mark("trail_off", 15)
    c.body(22, 0.1, -0.06, -0.48, -1, -19, (-3, 4), (-6, 4), "linear").stand(22)
    c.arm(22, "right", (55, 50, 1.55), (72, 60), "linear").arm(22, "left", (-106, -14, 1.55), ease="linear")
    c.mark("recover", 22)
    c.arm(30, "right", (34, 14, 1.35), (20, 34)).arm(31, "left", (-135, 30, 1.35))
    c.stand(25, "right_foot").stand(28, "left_foot")
    return home(c)


def m1_3():
    """Passata: she drops away under the answer, one hand on the ground, and the point comes up from below."""
    c = Clip("m1_3", 48)
    follow(c, m1_2(), 19)
    c.body(5, 0.05, -0.1, -0.3, -10, -24, (-8, 3), (-6, 0), "out", head=(4, 0, 0))
    c.arm(9, "right", (66, 24, 0.8), (2, 4), "inout")
    c.arm(5, "left", (-50, 20, 1.45), ease="out").arm(9, "left", (-40, -30, 1.5), ease="linear")
    c.body(9, 0.0, -0.45, -0.25, -8, -22, (4, 0), (4, 0), "linear")
    c.stand(5).feet(13, (0.45, -2.35, 4), (-0.55, 1.6, 40, 40), ease="inout")
    c.body(14, -0.15, -1.0, -0.9, 32, 22, (32, -6), (18, -4), "in", pin=True, head=(-6, 0, 0))
    c.hit(14)
    c.arm(14, "right", (12, 18, 1.62), (0, 16), "in")
    c.arm(14, "left", (-66, -62, 1.6), ease="out")
    c.body(16, -0.18, -1.08, -0.98, 35, 26, (35, -6), (20, -4), "out", pin=True)
    c.mark("trail_on", 10).mark("trail_off", 17)
    c.body(27, -0.16, -1.04, -0.94, 34, 24, (33, -6), (18, -4), "linear").stand(27)
    c.arm(27, "right", (12, 20, 1.6), (0, 18), "linear").arm(27, "left", (-66, -62, 1.6), ease="linear")
    c.mark("recover", 27)
    c.arm(35, "right", (20, -8, 1.15), (-3, 14)).arm(37, "left", (-120, 10, 1.4))
    c.body(37, 0.0, -0.5, -0.3, 38, 14, (10, 0), (4, 0))
    c.stand(30, "right_foot").stand(33, "left_foot")
    return home(c)


def m1_4():
    """Two for one: springs up and thrusts down over the guard, then the back foot passes and the second goes home low."""
    c = Clip("m1_4", 54)
    follow(c, m1_3(), 24)
    c.body(8, -0.08, -0.12, -0.38, 20, -10, (-3, 0), (-5, 0), "inout", head=(0, 0, 0))
    c.arm(8, "right", (44, 62, 1.05), (-2, -13), "inout")
    c.arm(6, "left", (-95, 20, 1.45), ease="out")
    c.stand(1).feet(8, (0.35, -1.0, -4, 0, 0.45), (-0.45, 0.85, 60, 30), ease="inout")
    c.feet(12, (0.2, -2.1, -3), ease="in")
    c.body(12, -0.35, -0.3, -0.8, 50, 12, (14, -8), (10, -4), "in", pin=True)
    c.hit(12)
    c.arm(12, "right", (12, 26, 1.62), (0, -18), "in")
    c.arm(13, "left", (-140, 48, 1.5), ease="out")
    c.body(14, -0.38, -0.36, -0.86, 53, 14, (16, -8), (11, -4), "out", pin=True)
    # the withdraw is nearly as quick as the thrust
    c.arm(14, "right", (14, 21, 1.6), (0, -20), "out")
    c.arm(18, "right", (66, -28, 0.76), (-12, -8), "inout")
    c.body(18, -0.1, -0.42, -0.55, 24, -22, (2, 0), (2, 0), "linear")
    c.stand(14).feet(22, left=(-0.45, -2.7, 6), ease="inout")
    c.body(22, -0.2, -0.56, -1.4, -14, 24, (14, -4), (6, -2), "strike", pin=True)
    c.hit(22)
    c.arm(19, "right", (72, -30, 0.68), (-15, -9), "linear")
    c.arm(22, "right", (10, 0, 1.62), (2, 1), "in")
    c.arm(18, "left", (-85, 24, 1.4), ease="linear").arm(23, "left", (-104, -6, 1.55), ease="out")
    c.body(24, -0.2, -0.64, -1.5, -18, 30, (16, -4), (7, -2), "out", pin=True)
    c.feet(24, (0.55, -0.2, -42, 38), ease="inout")
    c.mark("trail_on", 9).mark("trail_off", 25)
    c.body(34, -0.2, -0.61, -1.47, -17, 28, (14, -4), (6, -2), "linear").stand(34)
    c.arm(34, "right", (10, 2, 1.6), (2, 3), "linear").arm(34, "left", (-106, -2, 1.55), ease="linear")
    c.mark("recover", 34)
    c.arm(42, "right", (24, -12, 1.15), (-4, 10)).arm(43, "left", (-135, 36, 1.35))
    c.stand(39, "right_foot").stand(36, "left_foot")
    return home(c)


def m1_5():
    """Arabesque: one turn on one foot with the blade upright, a breath too long, and then one straight line from the
    point to the toes."""
    c = Clip("m1_5", 78)
    follow(c, m1_4(), 31)
    c.body(5, -0.15, -0.6, -1.45, -34, 4, (2, 0), (0, 0), "out")
    c.arm(5, "right", (40, 6, 1.35), (30, 40), "inout").arm(5, "left", (-70, 0, 1.45), ease="out")
    # round on the ball of the left foot, the right one drawn up to the knee
    foot = (-0.45, -2.7)
    for f, turn, y in ((9, 40, -0.15), (13, 180, 0.02), (17, 310, 0.02), (20, 346, -0.05)):
        c.body(f, -0.25, y, -2.2, turn, -12 if f < 20 else -20, (0, 0), (-4, 0), "linear")
        c.feet(f, left=(*foot, turn + 14, 30), ease="linear")
    c.stand(4)
    for f, turn in ((9, 40), (13, 180), (17, 310)):
        c.arm(f, "right", (-turn + 36, 4 + f, 1.1), (-turn + 60, 86), "linear")
        c.arm(f, "left", (-turn - 50, 30, 1.3), ease="linear")
        if f > 9:
            c.feet(f, (-0.4 + 0.55 * cos(radians(turn)), -2.45 - 0.55 * sin(radians(turn)), turn - 40, 0, 1.1), ease="linear")
    c.mark("windup", 20)
    c.arm(24, "right", (-296, 6, 0.76), (-363, 6), "inout").arm(21, "left", (-398, 24, 1.4), ease="out")
    c.arm(25, "right", (-296, 6, 0.74), (-363, 6), "linear").arm(25, "left", (-394, 26, 1.4), ease="linear")
    c.feet(20, (0.3, -2.4, 350, 0, 0.9), ease="out").feet(25, (0.3, -2.3, 350, 0, 0.85), ease="linear")
    c.body(25, -0.2, -0.2, -1.95, 338, -28, (-8, 0), (-5, 0), "linear")
    c.stand(25, "left_foot")
    c.feet(29, (0.2, -2.75, 356), ease="in")
    c.body(29, -0.2, -0.3, -2.2, 392, 14, (34, -8), (10, -4), "in", pin=True, head=(-4, 0, 0))
    c.hit(29)
    c.arm(29, "right", (-347, 6, 1.62), (-359, 3), "strike")
    c.feet(33, left=(-0.45, 0.3, 385, 0, 2.3), ease="out")
    c.arm(33, "left", (-504, 26, 1.58), ease="out")
    c.body(33, -0.22, -0.26, -2.25, 398, 18, (44, -9), (4, -4), "out", pin=True, head=(-10, 0, 0))
    c.mark("trail_on", 25).mark("trail_off", 33)
    c.body(51, -0.2, -0.22, -2.22, 396, 16, (40, -8), (4, -4), "linear").stand(51)
    c.arm(51, "right", (-347, 9, 1.6), (-359, 6), "linear").arm(51, "left", (-502, 22, 1.58), ease="linear")
    c.feet(51, left=(-0.45, 0.35, 385, 0, 2.15), ease="linear")
    c.mark("recover", 51)
    c.feet(62, left=(-0.45, 0.6, 420), ease="inout")
    c.body(62, -0.02, -0.5, -0.9, 400, 12, (8, 0), (4, 0))
    c.arm(61, "right", (-342, -8, 1.2), (-364, 12)).arm(64, "left", (-500, 36, 1.35))
    c.stand(63, "right_foot").stand(67, "left_foot")
    return home(c, 1)


def q():
    """Skylark thrust: a salute, a dip, and she is the arrow. She slides out of it on one long low line."""
    c = Clip("q", 68)
    c.guard(0)
    c.body(4, 0.02, -0.06, 0.05, 46, 8, (-3, 0), (-5, 0), "out", head=(-3, 0, 0))
    c.arm(4, "right", (4, -20, 0.95), (-6, 82), "out").arm(6, "right", (4, -16, 0.95), (-8, 86), "linear")
    c.arm(5, "left", (-164, -40, 1.45), ease="out")
    c.feet(4, (0.2, -0.75, 0), ease="inout").feet(6, left=(-0.3, 0.1, 74), ease="inout")
    c.body(7, 0.02, -0.04, 0.05, 47, 8, (-3, 0), (-6, 0), "linear").stand(8)
    c.mark("salute", 4)
    c.body(15, -0.1, -0.8, 0.5, 6, -22, (8, 0), (6, 0), "inout")
    c.arm(15, "right", (58, -14, 0.74), (-2, 4), "inout")
    c.arm(14, "left", (-46, 10, 1.4), ease="inout")
    c.feet(14, left=(-0.4, 1.0, 50, 30), ease="inout").stand(15)
    c.mark("gone", 15)
    c.body(19, -0.25, 0.35, -0.75, 46, 16, (66, -6), (10, 0), "in", pin=True, head=(-14, 0, 0))
    c.feet(19, (0.25, 1.5, 20, 0, 2.0), (-0.4, 2.3, 24, 0, 1.7), ease="linear")
    c.hit(19)
    c.arm(19, "right", (10, 5, 1.62), (0, 0), "strike")
    c.arm(19, "left", (-156, 8, 1.58), ease="in")
    c.body(23, -0.25, 0.3, -0.8, 52, 18, (68, -6), (8, 0), "linear", pin=True)
    c.feet(23, (0.25, 0.6, 14, 0, 1.6), (-0.4, 2.3, 24, 0, 1.9), ease="linear")
    c.feet(28, (0.2, -2.75, 0), (-0.5, 1.5, 62, 30), ease="in")
    c.body(29, -0.35, -0.72, -0.95, 56, 14, (18, -8), (10, -4), "inout", head=(-4, 0, 0))
    c.body(33, -0.38, -0.8, -1.02, 58, 16, (21, -9), (11, -4), "out")
    c.arm(29, "right", (13, 7, 1.62), (0, 3), "linear").arm(32, "left", (-158, 34, 1.58), ease="inout")
    c.mark("trail_on", 15).mark("trail_off", 29).mark("land", 28)
    c.body(49, -0.36, -0.74, -1.0, 56, 14, (17, -8), (9, -4), "linear").stand(49)
    c.arm(49, "right", (13, 9, 1.6), (0, 6), "linear").arm(49, "left", (-156, 40, 1.56), ease="linear")
    c.mark("recover", 49)
    c.arm(56, "right", (20, -10, 1.15), (-4, 12)).arm(57, "left", (-145, 46, 1.35))
    c.stand(52, "right_foot").stand(57, "left_foot")
    return home(c)


def e():
    """Hundred petals: five touches from five places, each a small step deeper, one drawn circle, and the last one stays."""
    c = Clip("e", 98)
    c.guard(0)
    c.body(4, -0.05, -0.38, 0.3, 24, -6, (-5, 0), (-3, 0), "out")
    c.arm(5, "right", (46, 6, 0.8), (-4, 6), "out").arm(9, "right", (48, 8, 0.76), (-4, 7), "linear")
    c.arm(6, "left", (-140, 48, 1.4), ease="out")
    c.body(8, -0.08, -0.42, 0.2, 26, -4, (-4, 0), (-3, 0), "linear")
    c.stand(6).feet(12, (0.25, -1.7, -2), ease="inout")
    # arm yaw and pitch, blade yaw and pitch, hips x, y, z and turn, how far the hand comes back before it
    touches = [(12, (12, 20), (0, 8), (-0.2, -0.34, -0.15, 40), 0),
               (18, (22, -2), (5, -6), (-0.1, -0.46, -0.38, 36), 0.95),
               (24, (2, 14), (-6, 8), (-0.42, -0.44, -0.54, 45), 1.0),
               (30, (18, 32), (4, 15), (-0.2, -0.3, -0.86, 40), 0.66),
               (36, (8, -10), (0, -7), (-0.35, -0.58, -1.14, 52), 0.66)]
    before = None
    for i, (f, at, aim, (x, y, z, turn), back) in enumerate(touches):
        if before:
            _, at0, aim0, (x0, y0, z0, _), _ = before
            c.arm(f - 3, "right", ((at0[0] + at[0]) / 2 + 32, (at0[1] + at[1]) / 2 - 8, back),
                  ((aim0[0] + aim[0]) / 2, (aim0[1] + aim[1]) / 2 + 2), "linear")
            c.body(f - 3, (x0 + x) / 2, (y0 + y) / 2 + 0.05, z0 + 0.04 + 0.04 * i, turn - 14, -2 - 2 * i, (4, x * 10), (2, 0), "linear")
        c.body(f, x, y, z, turn, 12, (8, x * 24), (4, x * 16), "in" if i < 3 else "strike", pin=True)
        c.hit(f)
        c.arm(f, "right", (*at, 1.62), aim, "in" if i < 3 else "strike")
        c.arm(f, "left", (-146 - 8 * (i % 2), 46 - 6 * i, 1.45), ease="inout")
        before = touches[i]
    c.stand(12).stand(19, "right_foot").feet(24, (0.2, -2.25, -2), ease="inout")
    c.stand(25).feet(30, left=(-0.45, 0.55, 70, 14), ease="inout").stand(31).feet(36, (0.15, -2.8, -2), ease="inout")
    # up and back, the point draws one slow circle
    c.stand(37)
    c.body(45, -0.05, -0.1, 0.0, 16, -18, (-7, 0), (-7, 0), "inout", head=(0, 0, 0))
    c.feet(45, (0.3, -0.75, -6, 25), ease="inout").feet(47, left=(-0.4, 0.75, 60, 20), ease="inout")
    c.arm(43, "right", (44, -20, 1.2), (14, -12), "inout").arm(48, "right", (56, 16, 0.95), (18, 24), "linear")
    c.arm(53, "right", (56, 14, 0.76), (-2, 14), "out")
    c.arm(44, "left", (-80, 38, 1.45), ease="inout").arm(52, "left", (-50, 28, 1.4), ease="linear")
    c.body(54, -0.05, -0.32, 0.36, 2, -26, (-9, 0), (-6, 0), "linear")
    c.arm(55, "right", (58, 10, 0.7), (-3, 11), "linear")
    c.mark("windup", 45).stand(53)
    c.feet(59, (0.15, -2.95, -2), ease="inout")
    c.body(59, -0.32, -0.46, -1.0, 52, 14, (12, -8), (4, -4), "in", pin=True)
    c.hit(59)
    c.arm(59, "right", (13, 14, 1.62), (1, 11), "strike")
    c.body(61, -0.36, -0.55, -1.14, 56, 18, (15, -9), (-4, -4), "out", pin=True, head=(-6, 0, 0))
    c.arm(63, "left", (-148, 58, 1.56), ease="out")
    c.mark("trail_on", 9).mark("trail_off", 63)
    c.body(78, -0.34, -0.52, -1.1, 55, 17, (13, -8), (-6, -4), "linear").stand(78)
    c.arm(78, "right", (13, 17, 1.6), (1, 15), "linear").arm(78, "left", (-146, 64, 1.54), ease="linear")
    c.mark("recover", 78)
    c.arm(86, "right", (20, -8, 1.15), (-4, 12)).arm(88, "left", (-145, 48, 1.35))
    c.stand(82, "right_foot").stand(88, "left_foot")
    return home(c)


def r():
    """Gathering gale: arms wide, one turn that winds the air up, shut tight on the toes, and a deep bow that lets go."""
    c = Clip("r", 88)
    c.guard(0)
    c.body(5, 0.05, -0.3, 0.1, -14, -26, (-2, 0), (-8, 0), "out", head=(0, 6, 0))
    c.arm(5, "right", (104, 4, 1.58), (128, 2), "out").arm(5, "left", (-86, 10, 1.55), ease="out")
    c.body(8, 0.05, -0.34, 0.1, -20, -30, (-2, 0), (-9, 0), "linear").stand(6)
    c.arm(8, "right", (110, 6, 1.58), (138, 4), "linear").arm(8, "left", (-84, 12, 1.55), ease="linear")
    c.mark("open", 5)
    # round on the right foot, the left one swings wide and closes in
    pivot = (0.32, -1.2)
    for f, turn, y, wide in ((13, 60, -0.28, 1.5), (18, 200, -0.15, 1.3), (23, 330, 0.0, 0.7)):
        c.body(f, 0.1, y, -0.85, turn, -14, (0, 0), (-6, 0), "linear")
        c.feet(f, (*pivot, turn - 10, 26), ease="linear")
        t = radians(turn)
        c.feet(f, left=(pivot[0] - 0.2 - wide * cos(t), pivot[1] + 0.35 + wide * sin(t), turn + 40, 0, 0.7), ease="linear")
        c.arm(f, "right", (-turn + 78, 6 + f, 1.56), (-turn + 108, 4 + f), "linear")
        c.arm(f, "left", (-turn - 100, 12 + f, 1.5), ease="linear")
    c.body(26, 0.1, 0.05, -0.85, 392, 8, (0, 0), (-4, 0), "in", pin=True, head=(-4, 0, 0))
    c.feet(26, (*pivot, 358, 30), (-0.12, -0.75, 432, 30), ease="inout")
    c.hit(26)
    c.arm(26, "right", (-14, -14, 0.95), (-8, 84), "in").arm(27, "left", (-20, -22, 1.0), ease="in")
    c.body(39, 0.1, 0.1, -0.85, 398, 10, (-2, 0), (-8, 0), "linear").stand(38)
    c.arm(39, "right", (-14, 6, 0.95), (-8, 86), "linear").arm(39, "left", (-20, -4, 1.0), ease="linear")
    c.mark("shut", 26)
    c.arm(42, "right", (8, 58, 1.35), (-4, 70), "out").arm(42, "left", (-40, 40, 1.3), ease="out")
    c.feet(46, left=(-0.75, 0.75, 402, 40), ease="inout")
    c.body(46, 0, -0.8, -0.35, 372, -14, (18, 0), (16, 0), "in", pin=True, head=(4, 0, 0))
    c.hit(46)
    c.arm(46, "right", (52, -20, 1.6), (36, -18), "in").arm(47, "left", (-112, 30, 1.56), ease="out")
    c.body(50, 0, -0.95, -0.25, 362, -24, (22, 0), (22, 0), "out", pin=True)
    c.arm(50, "right", (92, -8, 1.58), (104, -4), "out")
    c.mark("trail_on", 6).mark("trail_off", 51)
    c.body(68, 0, -0.9, -0.25, 360, -26, (20, 0), (18, 0), "linear", head=(-4, 0, 0)).stand(68)
    c.arm(68, "right", (96, -2, 1.56), (110, 4), "linear").arm(68, "left", (-110, 40, 1.56), ease="linear")
    c.mark("recover", 68)
    c.body(78, 0.02, -0.4, -0.05, 392, 0, (4, 0), (4, 0))
    c.arm(77, "right", (44, -4, 1.35), (30, 14)).arm(78, "left", (-135, 44, 1.4))
    c.stand(71, "right_foot").stand(77, "left_foot")
    return home(c, 1)


def c_():
    """Cyclone: the blade starts on the ground, she winds up around it into the air, and lands with the storm sent."""
    c = Clip("c", 84)
    c.guard(0)
    c.body(6, 0.05, -0.95, 0.15, -34, -30, (10, 8), (12, 6), "out", head=(0, 6, 0))
    c.arm(6, "right", (128, -34, 1.5), (142, -24), "out").arm(6, "left", (-40, 4, 1.5), ease="out")
    c.feet(6, (0.6, -0.95, -34), ease="inout").feet(5, left=(-0.5, 0.95, 30, 30), ease="inout")
    c.body(11, 0.05, -1.05, 0.15, -44, -34, (12, 8), (13, 6), "linear").stand(11)
    c.arm(11, "right", (138, -34, 1.5), (154, -23), "linear").arm(11, "left", (-34, 6, 1.5), ease="linear")
    c.mark("windup", 6)
    c.body(17, 0, -0.55, -0.1, 60, -20, (4, 0), (0, 0), "in")
    c.arm(17, "right", (20, -14, 1.58), (54, -10), "linear").arm(17, "left", (-170, 0, 1.5), ease="linear")
    c.stand(13).feet(17, (0.55, -1.0, 40, 40, 0.05), (-0.3, 0.6, 60, 45, 0.3), ease="linear")
    c.body(23, 0, 1.15, -0.2, 225, -12, (0, 0), (-8, 0), "linear")
    c.arm(23, "right", (-160, 40, 1.56), (-120, 40), "linear").arm(23, "left", (20, -30, 1.35), ease="linear")
    c.feet(23, (0.05, -0.3, 225, 0, 1.35), (0.15, 0.25, 245, 0, 1.9), ease="linear")
    c.body(29, 0, 1.35, -0.35, 330, -22, (-6, 0), (-12, 0), "linear")
    c.arm(29, "right", (-300, 76, 1.5), (-320, 70), "linear").arm(29, "left", (-62, -6, 1.5), ease="linear")
    c.feet(29, (0.35, -0.5, 335, 0, 1.4), (-0.35, 0.5, 350, 0, 2.2), ease="linear")
    c.arm(32, "right", (-318, 80, 1.45), (-190, 78), "linear")
    c.body(35, -0.1, -0.14, -0.4, 388, 14, (4, -4), (4, 0), "in", pin=True)
    c.feet(35, (0.25, -1.5, 352), (-0.4, 0.7, 420, 10), ease="in")
    c.hit(36)
    c.arm(36, "right", (-342, 8, 1.62), (-354, 2), "in").arm(37, "left", (-510, -10, 1.4), ease="inout")
    # the front leg stays long, she leans away from what she let go
    c.body(41, -0.15, -0.42, 0.12, 392, 12, (-12, -6), (-8, -3), "out", pin=True, head=(4, 0, 0))
    c.feet(41, (0.25, -1.75, 350), ease="inout")
    c.arm(41, "right", (-342, 14, 1.62), (-354, 6), "linear")
    c.mark("trail_on", 11).mark("trail_off", 40).mark("land", 35)
    c.arm(44, "left", (-500, 62, 1.5), ease="out")
    c.body(62, -0.13, -0.38, 0.14, 390, 10, (-13, -6), (-9, -3), "linear").stand(62)
    c.arm(62, "right", (-342, 17, 1.6), (-354, 11), "linear").arm(62, "left", (-498, 68, 1.48), ease="linear")
    c.mark("recover", 62)
    c.arm(71, "right", (-346, -10, 1.2), (-364, 12)).arm(74, "left", (-160, 40, 1.35))
    c.stand(67, "right_foot").stand(72, "left_foot")
    return home(c, 1)


def x():
    """Heaven's edge: she salutes the sky, goes up to meet it, brings the storm down on her point, cuts it from both
    sides and ends the phrase with one thrust through its eye."""
    c = Clip("x", 214)
    c.guard(0)
    c.body(5, 0, -0.04, 0.05, 48, 8, (-2, 0), (-5, 0), "out", head=(-6, 0, 0))
    c.arm(5, "right", (-8, -18, 0.95), (-10, 85), "out").arm(6, "left", (170, -42, 1.45), ease="out")
    c.feet(5, (0.2, -0.6, 0), ease="inout").feet(8, left=(-0.25, 0.1, 74), ease="inout")
    c.body(22, 0, -0.02, 0.05, 50, 8, (-3, 0), (-9, 0), "linear", head=(-12, 0, 0)).stand(22)
    c.arm(22, "right", (-8, -6, 0.95), (-10, 88), "linear").arm(22, "left", (170, -40, 1.45), ease="linear")
    c.mark("salute", 5)
    # the blade falls away, she sinks and the wind takes her
    c.body(34, 0, -0.95, 0.1, 6, -24, (10, 4), (12, 0), "inout", head=(0, 0, 0))
    c.arm(32, "right", (70, -40, 1.5), (92, -34), "inout").arm(38, "right", (92, -36, 1.5), (116, -30), "linear")
    c.arm(34, "left", (-60, -10, 1.5), ease="inout")
    c.feet(32, (0.45, -0.9, -8), (-0.45, 0.7, 40, 30), ease="inout")
    c.body(39, 0, -1.05, 0.1, -4, -28, (12, 4), (14, 0), "linear").stand(39)
    c.mark("lift", 40)
    c.body(48, 0, 1.4, 0, 110, -10, (0, 0), (-6, 0), "in", gaze=0.5)
    c.body(58, 0, 3.6, 0, 290, -6, (-3, 0), (-12, 0), "linear", gaze=0.2)
    c.body(68, 0, 4.5, 0, 392, 6, (-6, 0), (-16, 0), "out", head=(26, 0, 0), gaze=0.2)
    c.feet(43, (0.4, -0.7, 10, 0, 0.7), (-0.35, 0.6, 50, 0, 0.4), ease="in")
    c.feet(48, (0.2, -0.3, 110, 0, 2.0), (-0.2, 0.3, 130, 0, 1.7), ease="linear")
    c.feet(58, (0.1, -0.35, 290, 0, 4.4), (-0.1, 0.25, 310, 0, 3.8), ease="linear")
    c.feet(68, (0.25, -0.65, 385, 0, 5.4), (-0.15, 0.35, 410, 0, 4.4), ease="out")
    c.arm(46, "right", (-20, -10, 1.55), (6, 0), "linear").arm(52, "right", (-150, 24, 1.55), (-120, 30), "linear")
    c.arm(58, "right", (-250, 58, 1.55), (-230, 66), "linear").arm(66, "right", (-346, 82, 1.6), (-350, 87), "out")
    c.arm(48, "left", (-190, 0, 1.45), ease="linear").arm(58, "left", (-380, -20, 1.4), ease="linear")
    c.arm(68, "left", (-500, -34, 1.55), ease="out")
    c.mark("peak", 68)
    c.body(80, 0, 4.8, 0, 398, 8, (-8, 0), (-19, 0), "linear", head=(32, 0, 0), gaze=0.2)
    c.feet(82, (0.25, -0.75, 385, 0, 5.8), (-0.15, 0.45, 410, 0, 4.6), ease="linear")
    c.arm(76, "right", (-346, 84, 1.6), (-350, 88), "linear").arm(82, "left", (-502, -28, 1.55), ease="linear")
    # over and down behind the point
    c.body(88, 0, 4.6, -0.3, 396, 6, (24, 0), (6, 0), "inout", head=(0, 0, 0), gaze=0.6)
    c.arm(89, "right", (-338, 4, 0.85), (-360, -16), "inout").arm(88, "left", (-520, 40, 1.5), ease="linear")
    c.feet(87, (0.25, 0.4, 385, 0, 5.4), (-0.25, 1.3, 400, 0, 5.6), ease="linear")
    c.body(91, -0.05, 4.0, -0.5, 392, 0, (40, 0), (12, 0), "linear", gaze=0.6)
    c.feet(92, (0.3, -0.7, 368, 0, 2.5), (-0.35, 1.6, 400, 0, 3.4), ease="linear")
    c.body(94, -0.2, -0.6, -0.95, 398, 14, (30, -6), (16, -3), "in", pin=True, gaze=1)
    c.feet(94, (0.25, -2.4, 362, 0, 0.45), (-0.5, 1.0, 420, 40, 0.5), ease="linear").feet(95, (0.25, -2.6, 362), ease="linear").feet(97, left=(-0.5, 1.0, 420, 40), ease="out")
    c.hit(94)
    c.arm(94, "right", (-348, -24, 1.6), (-358, -30), "in")
    c.body(97, -0.25, -0.72, -0.95, 400, 14, (34, -6), (20, -3), "out", pin=True)
    c.arm(98, "left", (-506, 62, 1.55), ease="out")
    c.body(104, -0.22, -0.69, -0.95, 402, 16, (32, -6), (18, -3), "linear").stand(104)
    c.arm(104, "right", (-348, -23, 1.6), (-358, -28), "linear")
    # one: a glide to the left and a long cut that opens to the right
    c.arm(109, "right", (-410, -6, 1.3), (-440, 4), "out").arm(110, "left", (-470, 10, 1.45), ease="inout")
    c.feet(110, (-0.85, -1.9, 366), ease="inout").stand(107, "left_foot").feet(114, left=(-1.5, 0.75, 420, 30), ease="inout")
    c.body(110, -0.85, -0.6, -0.7, 432, 26, (4, -8), (4, -4), "out")
    c.body(116, -0.8, -0.45, -0.95, 382, -10, (6, 4), (2, 4), "in", pin=True)
    c.hit(116)
    c.arm(116, "right", (-338, 5, 1.62), (-338, 4), "in")
    c.body(120, -0.75, -0.42, -0.95, 362, -20, (4, 6), (-2, 6), "out", pin=True)
    c.arm(120, "right", (-292, 22, 1.58), (-280, 22), "out").arm(119, "left", (-468, -14, 1.55), ease="out")
    # two: across to the right, and the same road back from high to low
    c.stand(118).feet(126, (1.0, -1.7, 352), ease="inout").stand(122, "left_foot").feet(129, left=(0.1, 0.85, 400, 30), ease="inout")
    c.body(126, 0.75, -0.2, -0.65, 352, -28, (-4, 4), (-6, 2), "out")
    c.arm(126, "right", (-300, 58, 1.5), (-300, 80), "out")
    c.body(132, 0.7, -0.75, -0.95, 404, 6, (10, 0), (8, 0), "in", pin=True)
    c.hit(132)
    c.arm(132, "right", (-368, -4, 1.62), (-364, -4), "in").arm(134, "left", (-520, 30, 1.5), ease="out")
    c.body(136, 0.65, -0.85, -0.95, 424, 20, (12, -4), (10, -4), "out", pin=True)
    c.arm(136, "right", (-410, -30, 1.55), (-424, -26), "out")
    # everything goes quiet, the point finds the eye
    c.stand(138).feet(148, (0.3, -0.7, 354, 20), ease="inout").feet(145, left=(-0.4, 0.9, 412, 20), ease="inout")
    c.body(148, 0.05, -0.15, 0.2, 370, -20, (-8, 0), (-6, 0), "inout")
    c.arm(143, "right", (-392, 10, 1.2), (-400, 30), "inout").arm(149, "right", (-312, 26, 0.8), (-362, 6), "inout")
    c.arm(149, "left", (-398, 26, 1.42), ease="inout")
    c.body(162, 0.05, -0.4, 0.42, 362, -26, (-11, 0), (-6, 0), "linear").stand(161)
    c.arm(162, "right", (-310, 20, 0.74), (-362, 5), "linear").arm(162, "left", (-394, 28, 1.42), ease="linear")
    c.mark("still", 149)
    c.feet(166, (0.15, -2.9, 358), ease="in")
    c.body(166, -0.34, -0.5, -1.05, 412, 14, (14, -8), (8, -4), "in", pin=True)
    c.hit(166)
    c.arm(166, "right", (-347, 6, 1.62), (-359, 3), "strike")
    c.arm(170, "left", (-506, 30, 1.58), ease="out")
    c.body(169, -0.38, -0.6, -1.2, 416, 18, (17, -9), (8, -4), "out", pin=True, head=(-6, 0, 0))
    c.mark("trail_on", 42).mark("trail_off", 171)
    c.body(192, -0.36, -0.57, -1.16, 415, 16, (15, -8), (6, -4), "linear").stand(192)
    c.arm(192, "right", (-347, 9, 1.6), (-359, 7), "linear").arm(192, "left", (-504, 36, 1.56), ease="linear")
    c.mark("recover", 192)
    c.arm(201, "right", (-346, -10, 1.15), (-364, 14)).arm(203, "left", (-510, 48, 1.35))
    c.stand(196, "right_foot").stand(203, "left_foot")
    return home(c, 1)


CLIPS = [m1_1, m1_2, m1_3, m1_4, m1_5, q, e, r, c_, x]
