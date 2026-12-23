"""The clips of the undra race. How to write one: docs/combat/AUTHORING.md, worked example: cindren.py

The tide staff never stops: every wind-up is the rest of the circle before it, both ends are used and the free hand
leads the water. The five combo hits chain, each starts where the one before opens.
Hands are written in the space of the chest ("chest" at the end of a pose), so the staff stays clear of the body."""
import hashlib
import json
import os
from math import cos, radians, sin

import clip as C
import rigmath as R
from clip import Clip, _sample, _foot

WEAPON = "staff"
# degrees a kept key may be off. Planted feet under a body that never rests need finer keys than the default or they
# shiver, arms get by with fewer, which keeps the file under its limit
LEGS, ARMS, HIPS = 0.1, 1.12, 0.0018
REACH = 1.55
VERSION = "4"
SOLID = ("Head", "UpperTorso", "LowerTorso", "RightUpperLeg", "LeftUpperLeg", "RightLowerLeg", "LeftLowerLeg")


def _plain(value):
    return [_plain(v) for v in value] if isinstance(value, (list, tuple)) else round(value, 5) + 0.0 if isinstance(value, float) else value


def _within(cf, shoulder, side):
    """The hand moved along its arm until the arm is long enough, or no longer folded shut."""
    wrist = cf.point(R.c1(side + "Wrist"))
    arm = R.sub(wrist, shoulder)
    far = R.size(arm)
    return cf.at(R.sub(cf.p, R.mul(R.unit(arm), far - R.clamp(far, 0.68, REACH))))


class Tide(Clip):
    """A clip that keeps itself clean: arms never over-reach, the left hand slides along the staff to where it can hold
    it, and the whole staff, butt end too, is led around the body and over the floor by a smooth nudge."""
    # frames the nudge is spread over, and the air left between the staff and the body
    ROUNDS, AIR = 40, 0.2

    def __init__(self, name, length):
        super().__init__(name, WEAPON, length)
        self.nudges = None

    def key(self, *a, **k):
        self.nudges = None
        return super().key(*a, **k)

    def _bare(self, frame, nudge=None):
        pose = super().sample(frame)
        if nudge:
            push, turn, drop = nudge
            h = pose["hips"]
            pose["hips"] = (h[0], h[1] + drop, *h[2:])
            for name in ("right", "left"):
                pose[name] = pose[name].at(R.add(pose[name].p, (0, drop, 0)))
        upper = R.torso(pose["hips"], pose["chest"])[1]
        if nudge:
            hand = pose["right"]
            aim = R.unit(R.add(R.mul(hand.z, -1), upper.turn(turn)))
            push = R.add(hand.p, upper.turn(push))
            pose["right"] = R.grasp(push, aim, R.mul(hand.y, -1))
        for name, side in (("right", "Right"), ("left", "Left")):
            pose[name] = _within(pose[name], upper.point(R.c0(side + "Shoulder")), side)
        if pose["grip"] > 0:
            shoulder, hand = upper.point(R.c0("LeftShoulder")), pose["right"]
            best = None
            for i in range(-80, 106):
                at = hand.point((0, 0, i * 0.02))
                held = R.grasp(at, R.mul(hand.z, -1), R.sub(at, shoulder))
                far = R.size(R.sub(held.point(R.c1("LeftWrist")), shoulder))
                cost = max(0, far - REACH, 0.7 - far) * 50 + abs(i * 0.02 - pose["grip_at"])
                if abs(i * 0.02) > 0.45 and (best is None or cost < best[0]):
                    best = (cost, i * 0.02)
            pose["grip_at"] = best[1]
        return pose

    def _touch(self, pose, sides):
        """The deepest point of the staff in the body or the floor: how to push it out and how far along it is."""
        miss = {}
        body = R.forward(R.solve(pose, sides, miss))
        hand = body["RightHand"] * R.CF(R.WEAPON_AT)
        worst = (0, None, 0)
        for i in range(37):
            t = -2.3 + 7.35 * i / 36
            if abs(t) < 0.3:
                continue
            p = hand.point((0, 0, -t))
            if R.FLOOR + 0.2 - p[1] > worst[0]:
                worst = (R.FLOOR + 0.2 - p[1], (0, 1, 0), t)
            for part in SOLID:
                box = body[part]
                v = box.back(R.sub(p, box.p))
                room = [s / 2 + self.AIR - abs(c) for c, s in zip(v, R.SIZES[part])]
                if min(room) > worst[0]:
                    axis = room.index(min(room))
                    way = (box.x, box.y, box.z)[axis]
                    worst = (min(room), R.mul(way, 1 if v[axis] > 0 else -1), t)
        return worst, max(miss["RightFoot"], miss["LeftFoot"])

    def _clean(self):
        # worked out once per version of a clip, it takes a few seconds
        told = json.dumps([_plain([[t, self._track(t)] for t in C.REST if t not in C.HANDS]),
                           _plain([[[k[0], k[1].p, k[1].quat(), k[2], k[4]] for k in self._resolve()[h]] for h in C.HANDS])])
        saved = os.path.join(C.HERE, "out", "clean", hashlib.md5((told + VERSION).encode()).hexdigest() + ".json")
        if os.path.exists(saved):
            with open(saved) as f:
                self.nudges = json.load(f)
            return
        n = self.length + 1

        def soft(line, keep):
            return [line[0], *(R.add(R.mul(line[f], keep), R.mul(R.add(line[f - 1], line[f + 1]), (1 - keep) / 2))
                               for f in range(1, n - 1)), line[-1]]
        push, turn, drop = [(0.0,) * 3] * n, [(0.0,) * 3] * n, [0.0] * n
        for turn_no in range(self.ROUNDS):
            sides, clean = {}, True
            for f in range(1, n - 1):
                pose = self._bare(f, (push[f], turn[f], drop[f]))
                (deep, way, t), miss = self._touch(pose, sides)
                if miss > 0.04:
                    drop[f] = max(-0.4, drop[f] - miss * 0.8)
                    clean = False
                if deep > 0:
                    upper = R.torso(pose["hips"], pose["chest"])[1]
                    way = upper.back(R.mul(way, deep))
                    push[f] = R.add(push[f], R.mul(way, 0.45))
                    turn[f] = R.add(turn[f], R.mul(way, 0.75 / t))
                    clean = False
            if clean:
                break

            # soft at first, then only as much as it takes to stay clear
            keep = 0.5 + 0.4 * turn_no / self.ROUNDS
            push, turn = soft(push, keep), soft(turn, keep)
            drop = [0.0, *((drop[f] * 2 + drop[f - 1] + drop[f + 1]) / 4 for f in range(1, n - 1)), 0.0]
        for _ in range(2):
            push, turn = soft(push, 0.5), soft(turn, 0.5)
        self.nudges = list(zip(push, turn, drop))
        os.makedirs(os.path.dirname(saved), exist_ok=True)
        fresh = f"{saved}.{os.getpid()}"
        with open(fresh, "w") as f:
            json.dump(self.nudges, f)
        os.replace(fresh, saved)

    def sample(self, frame, resolved=True):
        if not resolved:
            return super().sample(frame, False)
        if self.nudges is None:
            self._clean()
        return self._bare(frame, self.nudges[round(frame)])

    def follow(self, other, frame):
        """Begin where the combo hit before this one opens, whole turns taken off."""
        pose = other.sample(frame)
        upper = R.torso(pose["hips"], pose["chest"])[1]
        h = pose["hips"]
        pose["hips"] = (*h[:4], (h[4] + 180) % 360 - 180, h[5])
        for name in C.REST:
            self.key(0, pin=True, **{name: upper.inv() * pose[name] if name in C.HANDS else pose[name]})
        return self

    def yaw(self, frame):
        return _sample(self._track("hips"), frame)[4]

    def stay(self, frame, *feet):
        """The foot is still where its last key put it."""
        for foot in feet or ("right_foot", "left_foot"):
            self.key(frame, **{foot: [k for k in self.tracks[foot] if k[0] <= frame][-1][1]})
        return self

    def pivot(self, foot, first, last, ball, offset=0, heel=14):
        """The foot turns on its ball with the hips; ball is the x, z that stays on the floor."""
        for f in range(first - 1, last + 1):
            turn = self.yaw(f) + offset
            a = radians(turn)
            self.key(f, "linear", **{foot: (ball[0] + 0.4 * sin(a), ball[1] + 0.4 * cos(a), 0.021 if f >= first else 0, turn, heel)})
        return self

    def peel(self, foot, frame):
        """The foot leaves the floor straight up, before it travels."""
        self.stay(frame, foot)
        x, z, _, turn, _ = _sample(self._track(foot), frame)
        return self.key(frame + 2, "out", **{foot: (x, z, 0.12, turn, 0)})

    def orbit(self, foot, first, last, centre, path, offset=0):
        """The foot is carried round by the hips. path: (frame, degrees left of the hips, how far out, height)"""
        for f in range(first, last + 1):
            bearing, far, up = C._hermite([p[0] for p in path], [p[1:] for p in path], *_between(path, f))
            turn = self.yaw(f)
            a = radians(turn + bearing)
            self.key(f, "linear", **{foot: (centre[0] - far * sin(a), centre[1] - far * cos(a), max(up, 0.021), turn + offset, 0)})
        return self

    def unwind(self, frame, *feet):
        """The same foot, counted from zero again after a whole turn."""
        for foot in feet:
            x, z, up, turn, heel = _sample(self._track(foot), frame)
            self.key(frame + 1, "linear", **{foot: (x, z, up if up > 0.05 else 0, (turn + 180) % 360 - 180, heel)})
        return self

    def land(self, foot, frame):
        """Straight down from where the foot is, onto the floor."""
        x, z, _, turn, _ = [k for k in self.tracks[foot] if k[0] <= frame][-1][1]
        return self.key(frame, "in", **{foot: (x, z, 0, turn, 0)})


_pack, _thin = C.pack, C._thin


def _fewest(values, rebuild, error, far):
    """The same promise as clip._thin with about a third fewer keys: the cheapest chain of spans that stay in bounds."""
    last = len(values) - 1
    cost, back = [0] + [last + 1] * last, [0] * (last + 1)
    for a in range(last):
        misses = 0
        for b in range(a + 1, min(last, a + 60) + 1):
            if far(values[a], values[b]) and b > a + 1:
                break
            if all(error(rebuild(values[a], values[b], (i - a) / (b - a)), values[i]) <= 1 for i in range(a + 1, b)):
                if cost[a] + 1 < cost[b]:
                    cost[b], back[b] = cost[a] + 1, a
            else:
                misses += 1
                if misses > 3:
                    break
    keep = [last]
    while keep[-1]:
        keep.append(back[keep[-1]])
    keep.reverse()
    return [0] if len(keep) == 2 and error(values[0], values[-1]) < 0.1 else keep


def _keys(flat):
    return {flat[i]: flat[i + 1:i + 5] for i in range(0, len(flat), 5)}


def _finer(c, frames):
    if not isinstance(c, Tide):
        return _pack(c, frames)
    usual = C.WITHIN_DEGREES, C.WITHIN_STUDS
    C._thin = _fewest
    try:
        C.WITHIN_DEGREES = ARMS
        raw = _pack(c, frames)
        C.WITHIN_DEGREES, C.WITHIN_STUDS = LEGS, HIPS
        fine = _pack(c, frames)
        raw["root"] = fine["root"]
        raw["joints"]["Root"] = fine["joints"]["Root"]
        for side in ("Right", "Left"):
            soles = [R.forward(t)[side + "Foot"].point((0, -0.15, -0.4))[1] for t in frames]
            down = [y < R.FLOOR + 0.06 for y in soles]
            for name in (side + "Hip", side + "Knee", side + "Ankle"):
                exact, loose = _keys(fine["joints"][name]), _keys(raw["joints"][name])
                merged = {}
                for f in range(len(frames)):
                    near = any(down[max(0, f - 1):f + 2])
                    key = exact.get(f) if near else loose.get(f)
                    edge = near != any(down[max(0, f):f + 3]) or near != any(down[max(0, f - 2):f + 1])
                    if key or edge or f == 0:
                        merged[f] = key or [round(c * C.QUAT) for c in frames[f][name].quat()]
                raw["joints"][name] = [n for f, q in merged.items() for n in (f, *q)]
    finally:
        (C.WITHIN_DEGREES, C.WITHIN_STUDS), C._thin = usual, _thin
    return raw


C.pack = _finer


def elbow(c, first=4, last=10):
    """The right elbow stays under the hand, so the forearm never flips over while the staff goes round."""
    if not c.tracks["right_elbow"] or c.tracks["right_elbow"][0][1] == C.REST["right_elbow"]:
        c.key(first, "linear", right_elbow=(0.75, -1, -0.3))
    return c.key(c.length - last, "linear", right_elbow=(0.75, -1, -0.3))


def shaft(right, hips, chest, along):
    """Where the left hand holds the same staff, some studs nearer to the tip."""
    (x, y, z), aim = right[0], R.unit(right[1])
    return at(x + aim[0] * along, y + aim[1] * along, z + aim[2] * along, -0.9, 0.2, 0)


def _between(path, f):
    for i in range(len(path) - 1):
        if f <= path[i + 1][0]:
            return i, (f - path[i][0]) / (path[i + 1][0] - path[i][0])
    return len(path) - 2, 1.0


def to(x, y, z, hips, chest, ax, ay, az, *push):
    """The same with the staff pointed in the world, for a blow that has to go where the enemy is."""
    return at(x, y, z, *R.torso(hips, chest)[1].back((ax, ay, az)), *push)


def at(x, y, z, ax, ay, az, *push):
    """A hand in the space of the chest: where it is, where the staff points, and where the knuckles push."""
    return ((x, y, z), (ax, ay, az), *push, "chest")


def m1_1():
    """Ebb: the tip falls back past the shoulder, circles low and rises across the target from right to left."""
    c = Tide("m1_1", 52)
    c.guard(0)
    c.key(3, "out", hips=(0.08, -0.2, 0.12, 0, -28, 0), chest=(0, -14, 3))
    c.key(5, "linear", right=at(1.85, 0.2, -0.6, 0.75, 0.6, 0.25))
    c.key(4, "out", left=at(-0.7, 0.5, -1.3, 0.2, 0.7, -0.7))
    c.key(9, hips=(0.18, -0.45, 0.32, -2, -46, 3), chest=(-3, -30, 7), head=(0, 6, -4),
          left=at(-0.35, 0.6, -1.35, 0.5, 0.6, -0.6))
    c.key(9, right=at(2.1, 0.1, -0.5, 0.97, 0.2, 0.1))
    c.mark("windup", 9)
    c.key(13, hips=(0.14, -0.52, 0.24, -4, -36, 2), chest=(-6, -31, 6))
    c.key(14, "linear", right=at(1.95, -0.2, -0.65, 0.88, -0.26, -0.35))
    c.stay(9, "left_foot")
    c.key(15, left_foot=(-1.1, -1.1, 0, 14))
    c.mark("trail_on", 13)
    c.key(12, "linear", left=at(-1.4, 0.5, -1.15, -0.2, 0.5, -0.8))
    c.key(14, "linear", left=at(-2.2, 0.42, -0.42, -0.75, 0.3, -0.4))
    c.key(16, "in", hips=(-0.15, -0.66, -0.4, -5, 14, -4), chest=(-13, 22, -13), head=(0, 0, 0),
          left=at(-2.38, 0.36, 0.38, -0.88, 0.05, 0.35))
    c.hit(17, right=at(1.5, 0.4, -1.35, 0.22, 0.2, -0.95))
    c.key(20, "out", hips=(-0.2, -0.5, -0.42, -2, 30, -5), chest=(2, 32, -11),
          right=at(0.75, 0.8, -1.35, -0.62, 0.42, -0.66), left=at(-2.2, -0.1, 0.75, -0.8, -0.2, 0.6),
          right_foot=(0.5, 0.1, 0, -20, 28))
    c.mark("trail_off", 20)
    c.key(30, "linear", hips=(-0.22, -0.54, -0.42, -1, 34, -6), chest=(4, 41, -13),
          right=at(0.45, 0.95, -1.3, -0.9, 0.34, 0.0), left=at(-2.2, 0.0, 0.7, -0.8, -0.2, 0.6))
    c.mark("recover", 30)
    c.key(41, hips=(-0.02, -0.2, -0.15, 0, 6, 0), chest=(0, 14, -2),
          right=at(1.2, 0.7, -1.2, 0.05, 0.97, 0.0), left=at(-1.7, 0.1, -0.5, -0.3, 0.6, -0.7))
    c.stay(38)
    c.key(46, left_foot=(-0.45, -0.3, 0, 0))
    c.key(48, right_foot=(0.5, 0.2, 0, -20))
    elbow(c)
    c.guard(52, "inout")
    return c


def m1_2():
    """Backwash: gathered at the left shoulder with both hands, then thrown out flat to the right as the arms open."""
    c = Tide("m1_2", 56)
    c.follow(m1_1(), 30)
    c.key(8, "out", hips=(-0.2, -0.52, -0.06, -2, 46, -4), chest=(-3, 42, -8), head=(0, -8, 3))
    # one small loop behind the shoulder, the staff never waits
    loop = [(4, 0.3, 0.75, -1.25, -0.55, 0.82, 0.12), (8, 0.22, 0.6, -1.25, -0.5, 0.58, 0.64),
            (12, 0.12, 0.5, -1.22, -0.84, 0.22, 0.5), (15, 0.08, 0.5, -1.22, -0.93, 0.32, 0.18)]
    for f, *place in loop:
        c.key(f, "out" if f == 4 else "linear", right=at(*place))
    c.key(4, left=at(-2.0, 0.3, -0.75, -0.8, 0.2, -0.3))
    c.key(8, left=shaft(at(*loop[1][1:]), None, None, 0.75))
    c.key(8, "hold", grip=1, grip_at=-0.75)
    c.mark("windup", 8)
    c.key(14, "linear", hips=(-0.2, -0.62, -0.08, -3, 48, -4), chest=(-7, 46, -10))
    c.key(15, "linear", grip=1)
    c.key(15, "linear", left=shaft(at(*loop[3][1:]), None, None, 0.75))
    c.key(16, "linear", grip=0)
    c.stay(8)
    c.key(16, right_foot=(1.2, -1.0, 0, -30))
    c.mark("trail_on", 15)
    c.key(17, "in", hips=(0.02, -0.68, -0.28, -6, 16, 0))
    c.key(18, "linear", hips=(0.22, -0.72, -0.48, -8, -4, 2), chest=(-14, -8, 6), head=(0, 0, 0))
    c.hit(19, right=to(1.7, 0.5, -1.3, (0, 0, 0, -6, -12, 2), (-7, -14, 5), 0.82, 0.02, -0.57))
    c.key(21, "linear", right=to(2.0, 0.5, -0.95, (0, 0, 0, -5, -24, 3), (-3, -24, 7), 0.96, 0.02, -0.26))
    c.key(19, "linear", left=at(-2.25, 0.8, -0.45, -0.9, 0.4, -0.1))
    c.key(23, "out", hips=(0.32, -0.74, -0.52, -4, -30, 3), chest=(-2, -30, 9),
          right=to(2.1, 0.45, -0.75, (0, 0, 0, -4, -30, 3), (-2, -30, 9), 0.93, 0.08, 0.36), left=at(-2.3, 0.75, 0.3, -0.9, 0.2, 0.3),
          left_foot=(-0.55, -0.85, 0, 8, 30))
    c.mark("trail_off", 22)
    c.key(32, "linear", hips=(0.35, -0.77, -0.5, -3, -34, 3), chest=(-1, -35, 10),
          right=to(2.15, 0.5, -0.65, (0, 0, 0, -3, -34, 3), (-1, -35, 10), 0.8, 0.38, 0.46), left=at(-2.3, 0.7, 0.4, -0.9, 0.1, 0.4))
    c.mark("recover", 32)
    c.key(43, hips=(0.1, -0.35, -0.2, -1, -24, 1), chest=(0, -8, 2), right=at(1.75, 0.2, -0.8, 0.45, 0.88, 0.0),
          left=at(-1.6, 0.4, -0.7, -0.2, 0.8, -0.5))
    c.stay(36, "left_foot")
    c.key(43, left_foot=(-0.45, -0.3, 0, 0))
    c.stay(43, "right_foot")
    c.key(53, right_foot=(0.5, 0.2, 0, -20))
    elbow(c)
    c.guard(56, "inout")
    return c


def m1_3():
    """Heel: the tip dives behind the shoulder, the butt end comes over the top and chops down in front."""
    c = Tide("m1_3", 58)
    c.follow(m1_2(), 32)
    c.key(9, "out", hips=(0.25, -0.3, -0.12, 5, -34, 5), chest=(12, -24, 8), head=(-6, 4, 0),
          right=at(1.75, 1.75, -0.35, 0.5, -0.8, 0.25), left=at(-0.9, 0.9, -1.35, -0.1, 0.6, -0.8))
    c.stay(4, "left_foot")
    c.key(6, left_foot=(-0.45, -0.32, 0.25, 0))
    c.key(9, left_foot=(-0.5, -0.4, 0.55, 0))
    c.stay(8, "right_foot")
    c.key(13, right_foot=(0.85, -0.55, 0, -24))
    c.mark("windup", 9)
    c.key(14, "linear", hips=(0.18, -0.14, -0.05, 6, -30, 5), chest=(15, -24, 9),
          right=at(1.7, 1.95, -0.3, 0.42, -0.88, 0.1), left_foot=(-0.5, -0.8, 0.6, 2))
    c.key(18, "in", left_foot=(-0.55, -1.75, 0, 8))
    c.mark("trail_on", 15)
    c.key(19, "in", hips=(-0.05, -0.78, -0.85, -14, 16, -4), chest=(-16, 20, -6), head=(8, 0, 0))
    c.hit(20, right=to(0.75, 0.55, -1.4, (0, 0, 0, -14, 16, -4), (-16, 20, -6), 0.66, 0.4, 0.63))
    c.key(20, "in", left=at(-2.35, 0.65, 0.5, -0.9, 0.3, 0.3))
    c.key(24, "out", hips=(-0.1, -0.92, -0.88, -16, 24, -5), chest=(-19, 26, -8),
          right=to(0.7, 0.2, -1.4, (0, 0, 0, -16, 24, -5), (-19, 26, -8), 0.58, 0.7, 0.42), left=at(-2.3, 0.8, 0.75, -0.8, 0.4, 0.5),
          right_foot=(0.85, -0.55, 0, -24, 32))
    c.mark("trail_off", 23)
    c.key(33, "linear", hips=(-0.1, -0.98, -0.84, -15, 21, -5), chest=(-18, 22, -8),
          right=to(0.75, 0.25, -1.4, (0, 0, 0, -15, 21, -5), (-18, 22, -8), 0.86, 0.42, 0.3), left=at(-2.25, 0.95, 0.75, -0.75, 0.5, 0.45))
    c.mark("recover", 33)
    c.key(45, hips=(0, -0.45, -0.35, -4, -4, -1), chest=(-4, 6, 0), right=at(1.55, 0.0, -0.95, 0.1, 0.98, 0.0),
          left=at(-1.6, 0.2, -0.6, -0.1, 0.8, -0.6))
    c.stay(37, "right_foot")
    c.key(46, right_foot=(0.5, 0.2, 0, -20))
    c.stay(46, "left_foot")
    c.key(55, left_foot=(-0.45, -0.3, 0, 0))
    elbow(c)
    c.guard(58, "inout")
    return c


def m1_4():
    """Eddy: down on one leg, once round with the staff low, a hit on the way out and a higher one coming home."""
    c = Tide("m1_4", 71)
    c.follow(m1_3(), 33)
    c.key(9, "out", hips=(0.05, -0.8, -0.55, -4, -36, 4), chest=(-6, -30, 8), head=(0, 8, -4),
          right=at(2.1, 0.0, -0.45, 0.95, 0.15, 0.1), left=at(-0.6, 0.3, -1.3, 0.4, 0.5, -0.7))
    c.key(14, "linear", hips=(0.0, -0.92, -0.6, -6, -40, 4), chest=(-8, -33, 8),
          right=at(2.05, -0.3, -0.5, 0.95, -0.2, -0.05))
    c.mark("windup", 9)
    c.stay(11, "left_foot")
    c.peel("right_foot", 9)
    c.mark("trail_on", 15)
    c.key(18, "in", hips=(-0.2, -0.95, -0.85, -8, 14, -3), chest=(-9, 22, -4), head=(0, 0, 0))
    c.hit(19, right=at(1.8, -0.3, -1.0, 0.3, -0.18, -0.93))
    c.key(20, "in", left=at(-2.4, 0.95, 0.2, -0.9, 0.3, 0.2))
    c.key(23, "linear", hips=(-0.4, -0.98, -0.95, -7, 112, -4), chest=(-6, 34, -6),
          right=at(1.75, -0.2, -1.05, 0.15, -0.1, -0.98))
    c.key(28, "linear", hips=(-0.45, -0.85, -0.93, -5, 246, -4), chest=(-4, 10, -2),
          right=at(2.05, 0.0, -0.75, 0.75, -0.05, -0.65), left=at(-2.2, 0.5, 0.2, -0.9, 0.1, 0.3))
    c.key(31, "linear", hips=(-0.35, -0.42, -0.8, 4, 384, -5), chest=(12, 28, -9))
    c.hit(31, right=at(1.7, 0.95, -1.3, 0.1, 0.22, -0.97))
    c.key(35, "out", hips=(-0.33, -0.42, -0.75, 6, 398, -6), chest=(13, 38, -11),
          right=at(1.1, 1.3, -1.3, -0.35, 0.72, -0.6), left=at(-2.2, 0.2, 0.7, -0.8, -0.1, 0.6))
    c.mark("trail_off", 35)
    c.key(47, "out", hips=(-0.33, -0.48, -0.72, 4, 402, -6), chest=(8, 42, -12),
          right=at(1.2, 1.35, -1.25, 0.12, 0.9, -0.42), left=at(-2.1, 1.5, -0.55, -0.7, 0.7, -0.2))
    c.mark("recover", 47)
    c.key(18, gaze=1)
    c.key(21, "linear", gaze=0, head=(0, 25, 0))
    c.key(26, "linear", gaze=0, head=(0, 40, 0))
    c.key(30, "linear", gaze=1, head=(0, 0, 0))
    c.pivot("left_foot", 17, 31, (-0.45, -1.15), 4, 12)
    c.unwind(31, "left_foot")
    c.orbit("right_foot", 14, 31, (-0.4, -0.9), [(14, -145, 1.3, 0.2), (18, -115, 1.8, 0.3), (25, -95, 1.6, 0.45), (31, -140, 1.25, 0.2)], -20)
    c.unwind(31, "right_foot")
    c.land("right_foot", 34)
    c.stay(51)
    c.key(58, hips=(-0.1, -0.3, -0.3, 0, 366, 0), chest=(0, 14, -2),
          right=at(1.2, 0.6, -1.2, 0.05, 0.98, 0.0), left=at(-1.7, 0.1, -0.5, -0.3, 0.6, -0.7))
    c.key(59, right_foot=(0.5, 0.2, 0, -20))
    c.stay(58, "left_foot")
    c.key(68, left_foot=(-0.45, -0.3, 0, 0))
    elbow(c)
    c.guard(71, "inout", turns=1)
    return c


def m1_5():
    """Breaker: the staff wheels overhead while she rises on a wave, then falls over the top into a long lunge."""
    c = Tide("m1_5", 84)
    c.follow(m1_4(), 47)
    up = (0, 1, 0)
    c.key(6, "out", hips=(-0.2, -0.4, -0.3, 2, 30, -3), chest=(6, 20, -4), head=(-4, 0, 0),
          right=at(0.9, 1.9, -0.8, -0.8, 0.12, 0.6, up))
    c.key(8, left=at(-1.95, 0.8, -0.7, -0.6, 0.6, -0.5))
    c.key(10, "linear", right=at(1.0, 2.15, -0.5, 0.3, 0.12, 0.95, up))
    c.key(14, "linear", hips=(0.05, -0.1, 0.1, 6, -10, 2), chest=(12, -14, 4),
          right=at(1.05, 2.2, -0.35, 0.95, 0.12, -0.3, up))
    c.key(18, "linear", right=at(1.0, 2.2, -0.4, -0.35, 0.12, -0.95, up))
    c.mark("windup", 18)
    c.key(22, "linear", hips=(0.15, 0.35, 0.15, 10, -34, 4), chest=(18, -30, 8), head=(-8, 6, 0),
          right=at(1.1, 2.2, -0.2, -0.75, 0.2, 0.6, up), left=at(-0.7, 1.1, -1.25, 0, 0.6, -0.8))
    c.key(26, "linear", hips=(0.12, 0.3, 0.0, 9, -32, 4), chest=(18, -32, 8),
          right=at(1.35, 2.2, 0.0, 0.1, 0.35, 0.93))
    c.stay(9, "right_foot")
    c.stay(10, "left_foot")
    c.key(16, right_foot=(0.55, 0.3, 0, -26, 10))
    c.key(18, right_foot=(0.55, 0.3, 0.021, -26, 30))
    c.key(23, right_foot=(0.55, 0.25, 0.45, -26))
    c.key(20, left_foot=(-0.45, -0.7, 0.6, 0))
    c.key(26, left_foot=(-0.5, -1.0, 0.8, 0))
    c.key(30, "linear", left_foot=(-0.55, -1.85, 0, 6), right_foot=(0.6, 0.45, 0, -34, 20))
    c.key(18, left_knee=C.REST["left_knee"])
    c.key(26, "linear", left_knee=(-0.35, 0.9, -1))
    c.key(54, "linear", left_knee=(-0.35, 0.9, -1))
    c.key(66, "linear", left_knee=C.REST["left_knee"])
    c.mark("trail_on", 26)
    c.key(29, "in", hips=(0.0, -0.25, -0.4, -3, -6, 0))
    c.key(31, "linear", hips=(-0.08, -0.85, -0.95, -14, 18, -3), chest=(-12, 14, -4), head=(6, 0, 0))
    c.hit(31, right=to(1.45, 0.95, -1.3, (0, 0, 0, -14, 18, -3), (-12, 14, -4), -0.62, -0.2, -0.76))
    c.key(30, "linear", left=at(-2.4, 0.2, 0.45, -0.85, -0.1, 0.4))
    c.key(36, "out", hips=(-0.1, -1.0, -1.05, -15, 24, -4), chest=(-13, 20, -5),
          right=to(1.45, 0.85, -1.3, (0, 0, 0, -15, 24, -4), (-13, 20, -5), -0.86, -0.36, -0.36), left=at(-2.2, 0.05, 0.95, -0.8, -0.1, 0.6),
          right_foot=(0.6, 0.45, 0, -34, 34))
    c.mark("trail_off", 34)
    c.key(48, "out", hips=(-0.1, -1.1, -1.0, -15, 19, -4), chest=(-16, 14, -5),
          right=to(1.45, 0.9, -1.3, (0, 0, 0, -15, 19, -4), (-16, 14, -5), -0.93, -0.1, -0.36), left=at(-2.3, 0.35, 0.8, -0.85, 0.1, 0.5))
    c.mark("recover", 48)
    c.stay(54)
    c.key(64, hips=(0, -0.45, -0.3, -4, -10, 0), chest=(-2, -6, 2),
          right=at(1.85, -0.1, -0.75, 0.75, 0.3, -0.55), left=at(-1.5, 0.3, -0.9, -0.1, 0.8, -0.6))
    c.key(63, right_foot=(0.5, 0.2, 0, -20))
    c.stay(66, "left_foot")
    c.key(76, left_foot=(-0.45, -0.3, 0, 0))
    elbow(c)
    c.guard(84, "inout")
    return c


def q():
    """Healing Rain: she scoops the water off the floor in one round sweep and lifts it to the sky on one leg."""
    c = Tide("q", 88)
    c.guard(0)
    c.key(4, "out", hips=(-0.05, -0.35, -0.1, -4, 8, 0), chest=(-6, 12, 0),
          right=at(1.35, 0.1, -1.1, -0.35, 0.8, -0.5), left=at(-1.6, 0.2, -0.9, -0.4, 0.1, -0.9))
    c.key(11, hips=(-0.15, -0.8, -0.25, -10, 32, -3), chest=(-12, 26, -6), head=(8, -4, 0),
          right=at(0.45, 0.05, -1.3, -0.85, -0.35, -0.35), left=at(-2.1, 0.0, 0.1, -0.8, -0.3, 0.3))
    c.key(18, "linear", hips=(0.05, -0.95, -0.2, -10, 0, 0), chest=(-14, -4, 0),
          right=at(1.45, -0.15, -1.2, 0.2, -0.2, -0.95))
    c.key(25, "out", hips=(0.25, -0.85, 0.15, -4, -34, 4), chest=(-8, -28, 8), head=(4, 6, -4),
          right=at(2.05, -0.2, -0.6, 0.93, -0.3, 0.0), left=at(-0.9, -0.2, -1.4, 0.1, -0.4, -0.9))
    c.mark("windup", 11)
    c.mark("scoop", 14)
    c.key(28, "linear", hips=(0.28, -0.9, 0.2, -3, -38, 4), chest=(-6, -32, 9),
          right=at(2.12, 0.1, -0.45, 0.9, -0.42, 0.18), left=at(-0.8, -0.3, -1.4, 0.1, -0.5, -0.9))
    c.mark("trail_on", 28)
    c.stay(5)
    c.key(12, left_foot=(-0.75, -0.55, 0, 14))
    c.key(20, right_foot=(0.6, 0.25, 0, -32))
    c.stay(26, "left_foot")
    c.key(33, "out", left_foot=(-0.85, -0.35, 1.85, 24))
    c.stay(28, "right_foot")
    c.key(32, "linear", right_foot=(0.6, 0.25, 0, -32, 26))
    c.key(30, "linear", hips=(0.33, -0.55, 0.14, 0, -28, 2), chest=(0, -22, 5))
    c.key(32, "linear", hips=(0.4, 0.05, 0.05, 6, -2, -3), chest=(12, 4, -5), head=(14, 0, 0), gaze=0.6)
    c.key(30, "linear", right=at(2.08, 0.82, -0.48, 0.98, -0.12, 0.15))
    c.hit(32, "linear", right=at(1.24, 2.28, -0.12, 0.14, 0.99, 0.0))
    c.key(32, "in", left=at(-2.4, 0.75, -0.3, -0.95, 0.1, -0.2))
    c.key(37, "out", hips=(0.42, 0.2, 0.02, 9, 8, -4), chest=(16, 12, -8), head=(20, 0, 0), gaze=0.5,
          right=at(1.05, 2.3, 0.0, -0.42, 0.88, 0.2), left=at(-2.4, 0.95, -0.1, -0.95, 0.2, 0.1))
    c.mark("trail_off", 38)
    c.key(46, right=at(1.0, 2.3, -0.12, -0.3, 0.94, -0.15))
    c.key(54, "linear", hips=(0.4, 0.15, 0.03, 8, 14, -4), chest=(15, 16, -8), head=(18, 0, 0),
          right=at(1.1, 2.3, -0.12, 0.12, 0.98, -0.12), left=at(-2.4, 1.1, -0.15, -0.95, 0.3, 0.0))
    c.mark("recover", 54)
    c.key(54, left_foot=(-0.85, -0.38, 1.75, 24), right_foot=(0.6, 0.25, 0, -32, 24))
    c.key(64, left_foot=(-0.5, -0.8, 0, 6), right_foot=(0.6, 0.25, 0, -32))
    c.key(66, hips=(0.05, -0.5, -0.25, -3, 10, -1), chest=(-4, 8, -2), head=(0, 0, 0), gaze=1,
          right=at(1.9, 0.8, -0.8, 0.8, 0.55, -0.2), left=at(-1.7, 0.1, -0.7, -0.6, 0.2, -0.6))
    c.stay(68, "right_foot")
    c.key(76, right_foot=(0.5, 0.2, 0, -20))
    c.stay(76, "left_foot")
    c.key(84, left_foot=(-0.45, -0.3, 0, 0))
    c.key(76, right=at(1.75, 0.1, -0.8, 0.35, 0.92, -0.15))
    c.guard(88, "inout")
    return c


def e():
    """Bubble Shell: a tall turn on one toe folds shut over the hip, then both arms are thrown open and the shell with them."""
    c = Tide("e", 90)
    c.guard(0)
    c.key(5, "out", hips=(-0.1, -0.5, -0.1, -4, 26, -2), chest=(-4, 26, -4), head=(0, -8, 0),
          right=at(0.7, 0.4, -1.3, -0.7, 0.6, -0.4), left=at(-1.9, 0.4, -0.5, -0.8, 0.3, -0.3))
    c.key(8, "linear", hips=(-0.12, -0.52, -0.12, -4, 24, -2), chest=(-4, 28, -4))
    c.mark("windup", 5)
    c.mark("swirl", 10)
    c.key(12, "linear", hips=(-0.2, -0.05, -0.3, 0, -60, 2), chest=(2, -16, 4))
    c.key(15, "linear", right=at(2.1, 0.7, -0.4, 0.95, 0.25, -0.05))
    c.key(12, "linear", left=at(-2.2, 0.95, -0.45, -0.95, 0.3, -0.1))
    c.key(18, "linear", hips=(-0.3, 0.12, -0.4, 3, -210, 3), chest=(6, -22, 6),
          right=at(2.1, 0.95, 0.2, 0.93, 0.35, 0.15), left=at(-2.15, 1.3, 0.1, -0.9, 0.5, 0.1))
    c.key(24, "linear", hips=(-0.25, 0.1, -0.35, 2, -322, 2), chest=(4, -6, 2),
          right=at(1.55, 0.95, -1.05, 0.35, 0.2, -0.9), left=at(-1.5, 1.0, -1.1, -0.3, 0.9, 0.0))
    c.key(9, gaze=1)
    c.key(12, "linear", gaze=0, head=(0, -30, 0))
    c.key(20, "linear", gaze=0, head=(0, -40, 0))
    c.key(26, "linear", gaze=1, head=(0, 0, 0))
    c.pivot("left_foot", 8, 26, (-0.3, -0.65), 10, 22)
    c.peel("right_foot", 6)
    c.orbit("right_foot", 11, 24, (-0.25, -0.35), [(11, -100, 0.9, 0.6), (15, -60, 0.65, 1.0), (24, -80, 0.8, 0.9)], -20)
    c.unwind(24, "right_foot")
    c.unwind(26, "left_foot")
    c.mark("trail_on", 27)
    # folded shut over the left hip, then both arms are thrown open and the shell with them
    c.key(29, left=at(-0.6, 0.0, -1.05, 0.3, 0.6, -0.7), right=at(0.05, 0.6, -1.3, -0.85, 0.1, -0.4))
    c.key(30, "linear", right=at(0.05, 0.6, -1.3, -0.8, 0.05, -0.5))
    c.key(32, "linear", right=at(1.2, 0.72, -1.4, 0.05, 0.25, -0.96), left=at(-1.5, 0.35, -1.35, -0.2, 0.75, -0.5))
    c.key(29, "linear", left_foot=(-0.6, -0.45, 0.35, 14))
    c.key(33, "in", left_foot=(-0.75, -1.35, 0, 4), right_foot=(0.85, 0.75, 0, -58))
    c.key(30, "linear", hips=(0.0, -0.5, 0.05, -4, -336, -2), chest=(-10, 34, -8), head=(4, -6, 0))
    c.key(34, "in", hips=(0.05, -1.05, -0.5, -4, -392, 3), chest=(-3, -26, 6))
    c.hit(34, "linear", right=at(2.2, 0.95, -0.15, 0.8, 0.56, -0.1))
    c.key(34, "linear", left=at(-2.4, 1.3, -0.35, -0.55, 0.83, 0.0))
    c.key(38, "out", hips=(0.05, -1.18, -0.6, -5, -397, 4), chest=(-2, -34, 8), head=(4, 0, 0),
          right=at(2.2, 1.05, 0.15, 0.8, 0.58, 0.14), left=at(-2.44, 1.36, -0.25, -0.55, 0.83, 0.0))
    # arms and chest go on opening for as long as the shell swells
    c.key(56, hips=(0.05, -1.05, -0.5, -2, -389, 2), chest=(3, -22, 5), head=(6, 0, 0),
          right=at(2.15, 1.3, 0.15, 0.66, 0.74, 0.12), left=at(-2.3, 1.6, -0.1, -0.65, 0.75, 0.1))
    c.mark("trail_off", 37)
    c.mark("recover", 56)
    c.stay(60)
    c.key(69, right_foot=(0.5, 0.2, 0, -20))
    c.stay(69, "left_foot")
    c.key(78, left_foot=(-0.45, -0.3, 0, 0))
    c.key(70, hips=(0.05, -0.4, 0.0, 0, -366, 1), chest=(0, 2, 0), right=at(1.6, 0.4, -0.95, 0.4, 0.9, -0.2),
          left=at(-1.8, 0.4, -0.6, -0.4, 0.7, -0.4))
    elbow(c)
    c.guard(90, "inout", turns=-1)
    return c


def r():
    """Undertow: the staff is cast out like a line, stirs the water at its far end and hauls it all back in."""
    c = Tide("r", 96)
    c.guard(0)
    c.key(4, "out", hips=(0.1, -0.2, 0.2, 4, -30, 2), chest=(6, -20, 4),
          right=at(1.8, 0.9, -0.5, 0.35, 0.8, 0.5), left=at(-1.0, 0.7, -1.3, -0.1, 0.5, -0.9))
    c.key(9, hips=(0.2, -0.35, 0.42, 10, -44, 4), chest=(14, -34, 8), head=(-6, 6, 0),
          right=at(2.0, 1.5, 0.1, 0.5, 0.1, 0.85), left=at(-0.6, 0.9, -1.4, 0.1, 0.5, -0.9))
    c.key(13, "linear", hips=(0.22, -0.38, 0.45, 11, -46, 4), chest=(16, -36, 8),
          right=at(2.0, 1.6, 0.15, 0.5, -0.1, 0.86))
    c.mark("windup", 9)
    c.stay(9, "left_foot")
    c.key(17, left_foot=(-0.5, -1.18, 0, 8))
    c.stay(10, "right_foot")
    c.key(14, "linear", right_foot=(0.55, 0.55, 0.35, -20, 45))
    c.key(18, "linear", right_foot=(0.6, 0.98, 0.85, -20, 56))
    c.key(23, "linear", right_foot=(0.65, 1.0, 0.8, -24, 55))
    c.key(29, "in", right_foot=(0.8, 0.45, 0, -40))
    c.mark("trail_on", 14)
    c.key(15, "in", hips=(0.05, -0.34, -0.1, 0, -20, 1), chest=(4, -8, 2))
    c.key(17, "linear", hips=(-0.16, -0.34, -0.88, -15, 12, -3), chest=(-14, 24, -5), head=(4, 0, 0))
    c.hit(18, right=to(1.55, 0.65, -1.25, (0, 0, 0, -16, 12, -3), (-14, 24, -5), -0.58, 0.24, -0.78),
          left=at(-1.9, 0.5, 0.0, -0.8, 0.3, 0.3))
    c.key(21, "out", hips=(-0.2, -0.4, -1.0, -17, 16, -4), chest=(-14, 27, -6),
          right=to(1.5, 0.65, -1.25, (0, 0, 0, -17, 16, -4), (-14, 27, -6), -0.45, -0.22, -0.86),
          left=at(-2.1, 0.8, 0.5, -0.8, 0.5, 0.3))
    # the ring at the far end draws the whirlpool
    c.mark("whirl", 22)
    # one and a half round loops, evenly spaced
    for i in range(1, 8):
        a = radians(-60 + 75 * i)
        c.key(21 + 2 * i, "linear", right=to(1.5, 0.75, -1.2, (0, 0, 0, -11, 14, -3), (-11, 24, -4), -0.5 + 0.46 * cos(a), -0.05 + 0.32 * sin(a), -0.84))
    c.key(28, hips=(0.12, -0.7, -0.8, -11, 14, -3), chest=(-10, 22, -4), left=at(-2.2, 1.0, 0.3, -0.8, 0.5, 0.2))
    c.key(35, hips=(0.05, -0.85, -0.7, -12, 14, -2), chest=(-14, 30, -4), left=at(-1.7, 0.95, -0.9, -0.4, 0.5, -0.7))
    c.stay(36, "right_foot")
    c.key(39, "in", right_foot=(0.95, 0.75, 0, -48))
    c.key(41, "linear", right=to(1.3, 0.6, -1.3, (0, 0, 0, -10, 8, 0), (-14, 26, -4), -0.74, -0.28, -0.6))
    # the hips fall back first, the staff follows
    c.key(42, "in", hips=(0.32, -1.0, 0.72, 10, -42, 6), chest=(8, -12, 5), head=(-4, 8, 0))
    c.hit(43, right=to(1.95, -0.2, -0.75, (0, 0, 0, 9, -44, 6), (7, -15, 5), 0.94, -0.2, -0.2))
    c.key(42, "in", left=at(-1.5, 0.75, -1.2, -0.2, 0.5, -0.8))
    c.key(52, "out", hips=(0.4, -1.1, 0.82, 14, -52, 8), chest=(12, -34, 10), head=(-8, 14, 0),
          right=at(2.2, 0.3, -0.45, 0.97, -0.05, 0.15), left=at(-1.2, 0.6, -1.3, 0.0, 0.6, -0.7))
    c.stay(36, "left_foot")
    c.key(44, left_foot=(-0.5, -1.18, 0, 8))
    c.mark("trail_off", 47)
    c.key(60, "linear", hips=(0.42, -1.12, 0.84, 15, -55, 8), chest=(13, -38, 11),
          right=at(2.2, 0.4, -0.3, 0.95, 0.0, 0.3), left=at(-1.1, 0.75, -1.3, 0.0, 0.7, -0.6),
          left_foot=(-0.5, -1.18, 0, 8))
    c.mark("recover", 60)
    c.key(74, hips=(0.15, -0.45, 0.2, 2, -26, 2), chest=(2, -12, 3), head=(0, 0, 0),
          right=at(1.8, 0.4, -0.7, 0.5, 0.86, 0.1), left=at(-1.3, 0.3, -1.1, -0.1, 0.8, -0.6))
    c.key(73, left_foot=(-0.45, -0.3, 0, 0))
    c.stay(75, "right_foot")
    c.key(86, right_foot=(0.5, 0.2, 0, -20))
    elbow(c)
    c.guard(96, "inout")
    return c


def c():
    """Tidal Wave: hauled up from the floor behind her, then shoved away with both arms, the staff upright before her like a wall."""
    c = Tide("c", 116)
    c.guard(0)
    c.key(5, "out", hips=(0.15, -0.4, 0.2, -2, -36, 2), chest=(-4, -22, 5),
          right=at(1.85, 0.0, -0.75, 0.7, 0.6, 0.2), left=at(-0.8, 0.5, -1.35, 0.1, 0.4, -0.9))
    c.key(13, hips=(0.35, -0.95, 0.5, -6, -58, 5), chest=(-10, -38, 10), head=(4, 12, -4),
          right=at(2.1, -0.1, -0.4, 0.93, -0.3, 0.15), left=at(-0.5, 0.4, -1.4, 0.4, 0.2, -0.9))
    c.mark("windup", 13)
    c.key(28, "linear", hips=(0.42, -1.1, 0.62, -8, -66, 6), chest=(-13, -42, 12), head=(4, 16, -4),
          right=at(2.15, -0.15, -0.1, 0.9, -0.3, 0.35), left=at(-0.35, 0.35, -1.4, 0.5, 0.1, -0.9))
    c.stay(2, "right_foot")
    c.key(12, right_foot=(0.9, 0.85, 0, -50))
    c.stay(23, "left_foot")
    c.key(32, left_foot=(-0.55, -1.5, 0, 6))
    c.mark("trail_on", 30)
    c.key(35, "in", hips=(-0.03, -0.55, -0.5, -3, 4, -1), chest=(0, 6, -2), head=(0, 0, 0))
    c.key(33, "in", right=at(2.05, -0.15, -0.5, 0.9, -0.4, -0.1))
    c.hit(35, "linear", right=to(1.75, 0.3, -1.1, (0, 0, 0, -3, 4, -1), (0, 6, -2), 0.6, 0.2, -0.77))
    c.key(36, "linear", left=at(-1.9, 0.2, -0.3, -0.8, 0.0, 0.1))
    c.key(40, "out", hips=(-0.05, 0.0, -0.75, 6, 14, -2), chest=(14, 14, -6), head=(-4, 0, 0),
          right=at(1.2, 2.1, -0.4, 0.15, 0.95, 0.3), left=at(-1.9, 0.6, 0.5, -0.8, 0.3, 0.4))
    c.key(47, "linear", hips=(-0.03, 0.02, -0.7, 7, 10, -2), chest=(15, 6, -4),
          right=at(1.3, 2.05, -0.3, 0.3, 0.9, 0.35), left=at(-1.7, 1.0, -0.6, -0.5, 0.6, -0.3))
    c.mark("gather", 47)
    # the second wave: weight back, front knee up, staff upright at the shoulder
    c.key(56, hips=(0.2, -0.5, 0.2, 6, -26, 3), chest=(6, -24, 5), head=(-2, 6, 0),
          left=at(-0.9, 0.75, -1.35, 0.1, 0.8, -0.6))
    c.stay(33, "right_foot")
    c.key(41, right_foot=(0.7, -0.05, 0, -30))
    c.stay(46, "right_foot")
    c.key(54, right_foot=(0.8, 0.6, 0, -40))
    c.stay(48, "left_foot")
    c.key(56, left_foot=(-0.45, -0.75, 0.9, 0))
    c.key(52, "linear", right=at(1.8, 1.4, -0.2, 0.75, 0.2, 0.62))
    c.key(60, "linear", hips=(0.22, -0.58, 0.28, 7, -29, 3), chest=(7, -27, 5), left_foot=(-0.45, -0.7, 0.95, 0),
          right=at(1.9, 0.7, -0.4, 0.62, 0.3, 0.72), left=at(-1.5, 0.25, -0.75, -0.2, 0.7, -0.6))
    c.key(65, "in", left_foot=(-0.6, -1.95, 0, 6))
    c.key(63, "in", hips=(0.12, -0.72, -0.4, 1, -16, 1), chest=(1, -14, 2),
          right=at(1.95, 0.75, -0.45, 0.5, 0.5, 0.7))
    c.key(65, "linear", hips=(0.0, -0.95, -1.05, -10, 6, -2), chest=(-8, 14, -3), head=(4, 0, 0))
    c.hit(66, right=to(1.85, 0.95, -1.22, (0, 0, 0, -10, 6, -2), (-8, 14, -3), 0.3, 0.9, -0.32), left=at(-1.75, 0.95, -1.32, -0.1, 0.85, -0.5))
    c.key(61, "linear", right_foot=(0.8, 0.6, 0, -40, 2))
    c.key(66, "linear", right_foot=(0.8, 0.6, 0, -40, 32))
    c.key(70, "out", hips=(-0.02, -1.06, -1.08, -13, 9, -2), chest=(-10, 16, -3),
          right=to(1.8, 1.0, -1.27, (0, 0, 0, -13, 9, -2), (-10, 16, -3), 0.22, 0.86, -0.46), left=at(-1.7, 1.0, -1.37, -0.1, 0.85, -0.5), right_foot=(0.8, 0.6, 0, -40, 40))
    c.mark("trail_off", 69)
    c.key(82, "linear", hips=(-0.02, -1.16, -1.0, -7, 2, -2), chest=(-2, 6, 0),
          right=to(1.85, 0.95, -1.2, (0, 0, 0, -7, 2, -2), (-2, 6, 0), 0.34, 0.92, -0.18), left=at(-1.8, 1.15, -1.25, -0.2, 0.9, -0.4))
    c.mark("recover", 82)
    c.key(91, left=at(-1.7, 0.5, -0.8, -0.5, 0.5, -0.6))
    c.key(92, hips=(0.0, -0.6, -0.55, -4, -10, 0), chest=(-2, -4, 0), head=(0, 0, 0),
          right=at(1.45, 0.75, -1.0, -0.4, 0.88, 0.1))
    c.stay(87, "right_foot")
    c.key(96, right_foot=(0.5, 0.2, 0, -20))
    c.stay(97, "left_foot")
    c.key(108, left_foot=(-0.45, -0.3, 0, 0))
    elbow(c)
    c.guard(116, "inout")
    return c


def x():
    """Moonlit Deluge: one slow round gathers the tide, she rises with it under the moon, wheels the staff
    and comes down with the whole sea behind the point."""
    c = Tide("x", 210)
    up = (0, 1, 0)
    c.guard(0)
    c.key(5, "out", hips=(0.05, -0.4, 0.0, -4, -30, 2), chest=(-4, -20, 4),
          right=at(1.8, 0.1, -0.8, 0.7, 0.5, -0.2), left=at(-1.2, 0.8, -1.1, -0.1, 0.8, -0.5))
    c.key(12, hips=(0.05, -0.85, -0.1, -8, -46, 4), chest=(-10, -30, 8), head=(4, 10, 0),
          right=at(2.05, -0.2, -0.6, 0.93, -0.3, -0.05), left=at(-1.3, 1.6, -0.9, -0.2, 0.9, -0.2))
    c.mark("windup", 12)
    c.key(12, gaze=1)
    c.key(20, "linear", gaze=0, head=(4, 20, 0))
    c.key(40, "linear", gaze=0, head=(0, 25, 0))
    c.key(48, "linear", gaze=1, head=(0, 0, 0))
    c.key(18, "in", hips=(-0.05, -0.92, -0.2, -8, -20, 4), chest=(-10, -14, 6))
    c.key(26, "linear", hips=(-0.12, -0.84, -0.26, -7, 18, 3), chest=(-8, -4, 3))
    c.key(33, "linear", hips=(-0.17, -0.75, -0.3, -6, 90, 1), chest=(-7, 4, 1))
    c.key(40, "linear", hips=(-0.22, -0.64, -0.33, -5, 198, -1), chest=(-6, 12, -2))
    c.key(46, "linear", hips=(-0.25, -0.55, -0.35, -4, 318, -3), chest=(-4, 18, -4),
          right=at(2.1, 0.1, -0.75, 0.98, -0.05, 0.05), left=at(-1.7, 1.9, -0.2, -0.5, 0.9, 0.2))
    c.mark("trail_on", 16)
    c.pivot("left_foot", 16, 48, (-0.3, -0.7), 0, 14)
    c.peel("right_foot", 12)
    c.orbit("right_foot", 17, 44, (-0.2, -0.35), [(17, -130, 1.2, 0.2), (28, -105, 1.5, 0.35), (40, -110, 1.2, 0.3), (44, -120, 0.9, 0.05)], -20)
    c.unwind(44, "right_foot")
    c.land("right_foot", 47)
    c.unwind(48, "left_foot")
    # sinks once more, then the water lifts her
    c.key(56, hips=(0.0, -0.95, -0.1, -10, 372, 0), chest=(-16, 6, 0), head=(6, 0, 0),
          right=at(1.35, -0.1, -1.2, 0.15, -0.1, -0.98), left=at(-1.3, -0.1, -1.2, -0.2, -0.3, -0.9))
    c.key(60, "linear", hips=(0.0, -1.0, -0.08, -11, 370, 0), chest=(-18, 4, 0),
          right=at(1.4, -0.25, -1.15, 0.2, -0.12, -0.97), left=at(-1.4, -0.25, -1.15, -0.2, -0.4, -0.9))
    c.mark("rise", 62)
    c.stay(49, "right_foot")
    c.key(54, right_foot=(0.5, 0.2, 0, -20))
    c.stay(53, "left_foot")
    c.key(58, left_foot=(-0.45, -0.3, 0, 0))
    c.stay(61)
    c.key(66, "linear", right_foot=(0.5, 0.2, 0.021, -20, 34), left_foot=(-0.45, -0.3, 0.021, 0, 30))
    c.key(72, "in", right_foot=(0.47, 0.35, 1.5, -15), left_foot=(-0.42, -0.25, 1.75, 0))
    c.key(77, "linear", right_foot=(0.45, 0.45, 2.75, -12), left_foot=(-0.4, -0.3, 3.4, 0))
    c.key(84, "out", right_foot=(0.95, 1.3, 3.8, -20, 40), left_foot=(-0.8, 0.85, 4.1, 20, 40))
    c.key(66, hips=(0.0, -0.15, 0.0, -3, 364, 0))
    c.key(76, hips=(0.0, 2.3, 0.0, 2, 356, 0), chest=(2, -14, 2), head=(6, 0, 0),
          right=at(2.0, 0.3, -0.7, 0.9, -0.3, -0.2), left=at(-2.1, 0.2, -0.4, -0.9, -0.2, -0.2))
    c.key(80, "linear", right=at(2.1, 0.2, -0.4, 0.9, -0.42, 0.1))
    c.key(84, "out", hips=(0.0, 3.3, 0.0, 9, 362, -2), chest=(26, 4, -4), head=(8, 0, 0))
    c.key(82, "in", right=at(2.05, 0.9, -0.5, 0.97, -0.05, 0.15))
    c.key(84, "linear", right=at(1.75, 1.85, -0.35, 0.66, 0.74, -0.05))
    c.hit(85, "linear", right=to(1.2, 2.25, -0.2, (0, 0, 0, 9, 362, -2), (26, 4, -4), 0.12, 0.98, -0.1, (-0.5, 0, -0.85)), left=at(-2.45, 1.15, 0.05, -0.9, 0.4, 0.1))
    c.key(94, "out", hips=(0.0, 3.6, 0.0, 12, 366, -3), chest=(29, 8, -6), head=(14, 0, 0), gaze=0.7,
          right=to(1.05, 2.3, -0.1, (0, 0, 0, 12, 366, -3), (29, 8, -6), -0.08, 0.98, 0.12, (-0.5, 0, -0.85)), left=at(-2.15, 1.5, 0.35, -0.8, 0.5, 0.3))
    c.key(104, hips=(0.0, 3.5, 0.0, 10, 360, -1), chest=(12, -4, 0), head=(8, 0, 0),
          right=at(1.05, 2.25, -0.3, 0.7, 0.6, 0.35, up))
    # the wheel over her head, quicker and quicker
    c.mark("wheel", 108)
    turn, f = 60, 108
    for i, gap in enumerate((5, 5, 4, 4, 3, 3, 3, 3)):
        turn += 100
        f += gap
        a = radians(turn)
        c.key(f, "linear", right=at(1.0, 2.25, -0.35, 0.99 * cos(a), 0.12, -0.99 * sin(a), up))
    c.key(122, "linear", hips=(0.0, 3.7, 0.0, 6, 364, 2), chest=(8, 10, 0), left=at(-2.2, 1.1, -0.2, -0.9, 0.3, 0.0))
    c.key(104, right_foot=(0.35, 0.5, 4.0, -8), left_foot=(-0.3, -0.35, 4.9, 0))
    c.key(122, right_foot=(0.35, 0.45, 4.15, -8), left_foot=(-0.3, -0.35, 5.1, 0))
    # coiled at the top of the wave
    c.key(143, "out", hips=(0.0, 4.2, 0.25, 16, 322, 4), chest=(20, -28, 8), head=(-12, 8, 0), gaze=1,
          right=at(1.7, 2.0, 0.25, 0.25, 0.75, 0.6), left=at(-0.7, 1.0, -1.35, 0, 0.3, -0.9),
          right_foot=(0.4, 0.95, 4.9, -12), left_foot=(-0.35, -0.3, 5.6, 0))
    c.key(149, "linear", hips=(0.0, 4.35, 0.32, 20, 316, 4), chest=(32, -31, 8),
          right=at(1.75, 2.0, 0.35, 0.3, 0.55, 0.78), right_foot=(0.4, 1.0, 5.0, -12), left_foot=(-0.35, -0.25, 5.75, 0))
    c.mark("fall", 150)
    c.key(130, left_knee=C.REST["left_knee"])
    c.key(140, left_elbow=C.REST["left_elbow"])
    c.key(154, "linear", left_elbow=(-0.4, -1, 0))
    c.key(179, "linear", left_elbow=(-0.4, -1, 0))
    c.key(191, "linear", left_elbow=C.REST["left_elbow"])
    c.key(146, "linear", left_knee=(-0.35, 0.9, -1))
    c.key(181, "linear", left_knee=(-0.35, 0.9, -1))
    c.key(192, "linear", left_knee=C.REST["left_knee"])
    c.key(154, "in", hips=(0.0, 1.0, -0.2, 2, 352, 2), chest=(4, -6, 2))
    c.key(156, "linear", hips=(0.0, -1.1, -0.6, -14, 374, -2), chest=(-18, 16, -4), head=(8, 0, 0))
    c.key(153, "in", right_foot=(0.55, 0.95, 2.4, -15, 40), left_foot=(-0.45, -0.7, 2.8, 4))
    c.key(156, "linear", right_foot=(0.65, 0.9, 0, -20, 42), left_foot=(-0.6, -1.45, 0, 8))
    # both hands drive the head of the staff into the floor
    down = to(0.3, 0.95, -1.2, (0, 0, 0, -14, 374, -2), (-18, 16, -4), -0.42, -0.79, -0.44, (-0.9, 0.3, 0))
    c.key(155, "linear", right=to(0.8, 1.35, -1.1, (0, 0, 0, -6, 363, 0), (-7, 5, -1), -0.36, -0.12, -0.92, (-0.9, 0.3, 0)))
    c.hit(156, "linear", right=down)
    c.key(155, "linear", left=at(0.1, 0.95, -1.1, -0.7, 0.3, -0.5))
    c.key(156, "linear", left=shaft(down, None, None, 0.65))
    c.key(156, "hold", grip=1, grip_at=-0.65)
    c.key(160, "out", hips=(0.0, -1.28, -0.68, -20, 380, -3), chest=(-24, 20, -6), head=(16, 0, 0),
          right=to(0.24, 1.0, -1.2, (0, 0, 0, -20, 380, -3), (-24, 20, -6), -0.45, -0.77, -0.45, (-0.9, 0.3, 0)), right_foot=(0.65, 0.9, 0, -20, 58))
    c.mark("trail_off", 160)
    # the water she stands in lifts her a little and lets her down again
    c.key(168, hips=(0.0, -1.02, -0.6, -14, 376, -2), chest=(-15, 14, -4), head=(8, 0, 0),
          right=to(0.24, 1.0, -1.2, (0, 0, 0, -14, 376, -2), (-15, 14, -4), -0.38, -0.79, -0.48, (-0.9, 0.3, 0)))
    c.key(178, hips=(0.0, -1.14, -0.58, -16, 372, -2), chest=(-17, 8, -3), head=(8, 0, 0),
          right=to(0.16, 0.96, -1.14, (0, 0, 0, -16, 372, -2), (-17, 8, -3), -0.47, -0.77, -0.43, (-0.9, 0.3, 0)))
    c.key(178, "linear", left=shaft(to(0.16, 0.96, -1.14, (0, 0, 0, -16, 372, -2), (-17, 8, -3), -0.47, -0.77, -0.43), None, None, 0.65))
    c.key(179, "hold", grip=0)
    c.key(184, right=at(1.3, 0.6, -1.2, 0.1, 0.1, -0.98))
    c.mark("recover", 178)
    c.stay(181)
    c.key(190, hips=(0.05, -0.5, -0.25, -4, 350, 0), chest=(-2, -6, 2), head=(0, 0, 0),
          right=at(1.95, 0.0, -0.75, 0.85, 0.2, -0.4), left=at(-1.6, 0.5, -0.8, -0.2, 0.8, -0.4))
    c.key(190, right_foot=(0.5, 0.2, 0, -20))
    c.stay(191, "left_foot")
    c.key(202, left_foot=(-0.45, -0.3, 0, 0))
    c.guard(210, "inout", turns=1)
    return c


CLIPS = [m1_1, m1_2, m1_3, m1_4, m1_5, q, e, r, c, x]
