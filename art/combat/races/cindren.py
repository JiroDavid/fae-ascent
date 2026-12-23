"""The clips of the cindren race. How to write one: docs/combat/AUTHORING.md.

A greatsword is hauled, never flicked: the hips go, the chest follows, the blade comes last and drags the body on.
Blade is a Clip with four habits that keep a two-handed weapon honest, see there.
"""
from math import cos, radians, sin

import clip as C
import rigmath as R
from clip import Clip, _sample

WEAPON = "greatsword"
FAR = 5.9                                            # from the hand to the tip
ARM = 1.566                                          # shoulder joint to wrist at full stretch, a little short of straight
FLOOR = R.FLOOR + 0.14


def ball(x, z, turn=0, heel=0, lift=0):
    """A foot by where its ball stands. Feet pivot on the ball, so turning one in place does not slide it."""
    a = radians(turn)
    return (x + 0.4 * sin(a), z + 0.4 * cos(a), lift, turn, heel)


HOME_R, HOME_L = (0.65, 0.4, 0, -15, 0), (-0.6, -0.5, 0, 0, 0)


def _smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def _spline(points, x):
    """Catmull-Rom through all points, x from 0 to len - 1."""
    i = min(int(x), len(points) - 2)
    t = x - i
    b, c = points[i], points[i + 1]
    a = points[i - 1] if i else tuple(2 * p - q for p, q in zip(b, c))
    d = points[i + 2] if i + 2 < len(points) else tuple(2 * q - p for p, q in zip(b, c))
    return tuple(0.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3)
                 for p, q, r, s in zip(a, b, c, d))


def _carried(rest, pole, now):
    """Where a pole points after the shortest turn that takes a limb from rest to now."""
    a, b = R.unit(rest), R.unit(now)
    w, c = R.cross(a, b), R.dot(a, b)
    t = R.cross(w, pole)
    return R.add(R.add(pole, t), R.mul(R.cross(w, t), 1 / max(1 + c, 0.02)))


class Blade(Clip):
    """A Clip where
    - a hand is placed as if the hips stood at home, so it sinks, leaps and lunges with them (turning stays absolute);
    - cut() draws a stroke as one smooth curve of the tip with the speed of the tip written down, edge first;
    - the hands give way when a grip cannot be reached, so both stay on the handle;
    - the tip stays on the floor instead of in it, except between two frames of bury();
    - feet pivot on the ball, travel only while they are up, and lift the heel when the leg is too short;
    - elbows and knees point where a turning arm or leg carries them, so they never flip over."""

    def __init__(self, name, length):
        super().__init__(name, WEAPON, length)
        self.deep, self.rolls, self.nudges = [], [], {}

    def bury(self, a, b):
        self.deep.append((a, b))
        return self

    def cut(self, start, hit, end, before, at, after, power=2.4, settle=2.6, mark=True, hands="root"):
        """before, at and after are (where the hand is, where the blade points). The tip gains speed all the way to `at`
        on frame hit, then runs out through after until frame end."""
        points = [*before, at, *after]
        n, steps = len(points) - 1, 60
        dense = []
        for i in range(n * steps + 1):
            x = i / steps
            p = _spline([q[0] for q in points], x)
            dense.append((p, R.unit(_spline([q[1] for q in points], x))))
        tips = [R.add(p, R.mul(a, FAR)) for p, a in dense]
        run = [0.0]
        for a, b in zip(tips, tips[1:]):
            run.append(run[-1] + R.size(R.sub(b, a)))
        mid = run[len(before) * steps]

        def place(length):
            i = next((k for k in range(1, len(run)) if run[k] >= length), len(run) - 1)
            x = (length - run[i - 1]) / max(run[i] - run[i - 1], 1e-9)
            p, a = (tuple(u + (v - u) * x for u, v in zip(dense[i - 1][k], dense[i][k])) for k in (0, 1))
            lo, hi = max(0, i - 25), min(len(dense) - 1, i + 25)
            return p, R.unit(a), R.unit(R.sub(dense[hi][1], dense[lo][1]))

        # the blade cuts both ways, so the side of the edge that suits the arm leads
        path = [place(mid * k / 12) for k in range(13)]
        side = 1 if sum(R.dot(edge, R.sub(p, (0.9, 0.5, 0))) for p, _, edge in path) >= 0 else -1
        last = mid * (1 - ((hit - start - 1) / (hit - start)) ** power)
        while settle > 1 and (run[-1] - mid) * (1 - (1 - 1 / (end - hit)) ** settle) > last * 0.8:
            settle -= 0.05
        push = R.mul(place(0)[2], side)
        first = push
        for f in range(start, end + 1):
            length = mid * ((f - start) / (hit - start)) ** power if f <= hit else \
                mid + (run[-1] - mid) * (1 - (1 - (f - hit) / (end - hit)) ** settle)
            p, a, edge = place(length)
            if f <= hit:
                push = R.mul(edge, side)
            elif R.dot(edge, push) > 0.5:
                push = R.unit(R.add(push, edge))
            self.key(f, "linear", pin=True, right=(p, a, push))
        self.rolls.append((start, first, end, push))
        if mark:
            self.mark(f"hit{1 + sum(1 for m in self.marks if m.startswith('hit'))}", hit)
        return self

    def guard(self, frame, ease=None, turns=0, **changes):
        # the guard is where the game holds the sword, not where the hips take it
        pose = {**C.guard(self.weapon), **changes}
        for name in ("right", "left"):
            pose[name] = (R.sub(pose[name][0], pose["hips"][:3]), pose[name][1])
        return super().guard(frame, ease, turns, **{**changes, "right": pose["right"], "left": pose["left"]})

    def drive(self, start, hit, a, b, aim, push, power=2.6):
        """A thrust: the hand goes from a to b as the chest sees it, the blade keeps pointing at the target all the way."""
        hips, chest = self._track("hips"), self._track("chest")
        for f in range(start, hit + 1):
            x = ((f - start) / (hit - start)) ** power
            h = _sample(hips, f)
            upper = R.torso(h, _sample(chest, f))[1]
            at = upper.point(tuple(p + (q - p) * x for p, q in zip(a, b)))
            way = aim(x) if callable(aim) else aim
            self.key(f, "linear", pin=True, right=(R.sub(at, h[:3]), way, push))
        return self

    def _resolve(self):
        if self.baked:
            return self.baked
        self.nudges = {}
        kept = self.tracks
        hips = self._track("hips")
        self.tracks = dict(kept)
        for name in ("right", "left"):
            keys = []
            for frame, value, *rest in kept[name]:
                if not isinstance(value, R.CF) and not isinstance(value[-1], str):
                    if name == "right" and len(value) == 2:
                        # before and after a stroke the hand keeps the turn it needs for it, or the blade would roll over
                        for start, first, end, last in self.rolls:
                            if start - 9 <= frame < start:
                                value = (*value, first)
                            elif end < frame <= end + 32:
                                value = (*value[:2], last)
                    value = (R.add(value[0], _sample(hips, frame)[:3]), *value[1:])
                keys.append((frame, value, *rest))
            self.tracks[name] = keys
        try:
            return super()._resolve()
        finally:
            self.tracks = kept

    @staticmethod
    def _second(hand, down):
        """The other hand on the handle, turned like the first one."""
        return hand * R.move(0, 0, down)

    def _nudge(self, frame):
        """How far the limits move the leading hand at a frame, seen from the chest."""
        self._resolve()
        if frame not in self.nudges:
            asked = Clip.sample(self, frame)
            upper = R.torso(asked["hips"], asked["chest"])[1]
            self.nudges[frame] = R.sub(self.sample(frame, nudged=True)[0].p, upper.inv().point(asked["right"].p))
        return self.nudges[frame]

    def sample(self, frame, resolved=True, nudged=False):
        pose = super().sample(frame, resolved)
        if not resolved:
            return pose
        tracks = self._resolve()
        whole = R.motion(pose["hips"])
        for side, name in (("Right", "right_foot"), ("Left", "left_foot")):
            pose[name] = self._stand(tracks[name], frame, pose["ride"])
        # legs too short for the stance: first the heels come up, then the hips sink
        for _ in range(12):
            worst = 0
            for side, name in (("Right", "right_foot"), ("Left", "left_foot")):
                lower = R.torso(pose["hips"], pose["chest"])[0]
                short, way = self._heel(pose, name, side, lower, whole)
                h = pose["hips"]
                pose["hips"] = (*R.add(h[:3], R.mul(way, short)), *h[3:])
                worst = max(worst, short)
            if worst < 0.001:
                break
        lower, upper = R.torso(pose["hips"], pose["chest"])
        whole = R.motion(pose["hips"])
        for side, name in (("Right", "right_foot"), ("Left", "left_foot")):
            foot = R.sole(pose[name], (pose["ride"], whole))
            hip = lower.point(R.c0(side + "Hip"))
            away = R.sub(foot.point((0, 0.25, 0)), hip)
            far = R.size(away)
            if far > 1.735:
                foot = foot.at(R.sub(foot.p, R.mul(away, 1 - 1.735 / far)))
            elif far < 0.5:
                foot = foot.at(R.add(foot.p, R.mul(R.unit(away), 0.5 - far)))
            pose[name] = foot
            leg = lower.back(R.sub(foot.point((0, 0.25, 0)), hip))
            pose[side.lower() + "_knee"] = _carried((0, -1, 0), (0.22 if side == "Right" else -0.22, 0, -1), leg)
        # the weight of the body may have moved the hands since they were placed
        before = R.torso(super().sample(frame)["hips"], pose["chest"])[1]
        pose["right"] = self._hold(upper * (before.inv() * pose["right"]), pose, upper, frame)
        if nudged:
            return upper.inv() * pose["right"], pose, upper
        # what the limits did to the hands is spread over the frames around it, so nothing is pushed away in one frame
        at, total = (0, 0, 0), 0
        for off, weight in ((-3, 1), (-2, 2), (-1, 3), (0, 4), (1, 3), (2, 2), (3, 1)):
            if 0 <= frame + off <= self.length:
                at = R.add(at, R.mul(self._nudge(frame + off), weight))
                total += weight
        own = (upper.inv() * pose["right"]).p
        moved = R.sub(R.mul(at, 1 / total), self._nudge(frame))
        pose["right"] = self._hold(pose["right"].at(upper.point(R.add(own, moved))), pose, upper, frame, False)
        if pose["grip"] < 1:
            pose["left"] = self._near(upper * (before.inv() * pose["left"]), upper, "Left")
        for side, s in (("Right", 1), ("Left", -1)):
            hand = pose[side.lower()]
            shoulder = upper.point(R.c0(side + "Shoulder"))
            if side == "Left" and pose["grip"] > 0:
                hand = pose["left"] = R.blend(hand, self._second(pose["right"], pose["grip_at"]), pose["grip"])
                pose["grip"] = 0
            arm = upper.back(R.sub(hand.point(R.c1(side + "Wrist")), shoulder))
            pose[side.lower() + "_elbow"] = _carried((0.25 * s, -0.35, -0.9), (0.6 * s, -0.8, 0), arm)
        return pose

    def _stand(self, keys, frame, ride):
        frames = [k[0] for k in keys]
        if frame <= frames[0]:
            return keys[0][1]
        if frame >= frames[-1]:
            return keys[-1][1]
        i = max(k for k in range(len(keys)) if frames[k] <= frame)
        p, q = keys[i][1], keys[i + 1][1]
        x = (frame - frames[i]) / (frames[i + 1] - frames[i])

        def toe(v):
            a = radians(v[3])
            return v[0] - 0.4 * sin(a), v[1] - 0.4 * cos(a)
        a, b = toe(p), toe(q)
        far = ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5
        flat = p[2] < 0.02 and q[2] < 0.02
        if flat and far > 0.015 and ride < 0.5:
            go = _smooth((x - 0.14) / 0.7)
            lift = min(_smooth(x / 0.3), _smooth((1 - x) / 0.24)) * min(0.6, max(0.2, far * 0.32))
        elif flat:
            go, lift = _smooth(x), 0
        else:
            # leaving or meeting the ground happens straight up or down
            lift = p[2] + (q[2] - p[2]) * _smooth(x)
            go = _smooth((x - 0.15) / 0.85) if p[2] < 0.02 else _smooth(x / 0.8) if q[2] < 0.02 else _smooth(x)
        turn, heel = p[3] + (q[3] - p[3]) * go, p[4] + (q[4] - p[4]) * _smooth(x)
        return ball(a[0] + (b[0] - a[0]) * go, a[1] + (b[1] - a[1]) * go, turn, heel, lift)

    @staticmethod
    def _heel(pose, name, side, lower, whole):
        """A leg that is too short: a foot behind the body goes up on its toes, and the hips are asked for the rest."""
        foot = pose[name]
        held = max(0, 1 - foot[2] / 0.3) * (1 - pose["ride"])
        if held <= 0:
            return 0, (0, 0, 0)
        hip = lower.point(R.c0(side + "Hip"))

        def leg(heel):
            sole = R.sole((*foot[:4], heel), (pose["ride"], whole))
            return R.sub(sole.point((0, 0.25, 0)), hip), sole
        way, sole = leg(foot[4])
        short = R.size(way) - 1.735
        if short <= 0:
            return 0, (0, 0, 0)
        behind = _smooth(R.dot(way, sole.z) * 1.4)
        heel = max(foot[4], min(52, foot[4] + short * 170 * behind))
        pose[name] = (*foot[:4], heel)
        way = leg(heel)[0]
        return max(0, R.size(way) - 1.735) * held, R.unit(way)

    @staticmethod
    def _near(hand, upper, side, reach=ARM):
        shoulder = upper.point(R.c0(side + "Shoulder"))
        away = R.sub(hand.point(R.c1(side + "Wrist")), shoulder)
        far = R.size(away)
        far = max(far, 0.01)
        near = max(0.66, min(reach, far))
        return hand if near == far else hand.at(R.sub(hand.p, R.mul(away, 1 - near / far)))

    def _hold(self, hand, pose, upper, frame, roomy=True):
        free = any(a <= frame <= b for a, b in self.deep)
        # the handle goes round the chest, not into it
        for behind, share in ((1.6, 1), (pose["grip_at"], pose["grip"])):
            at = upper.back(R.sub(hand.point((0, 0, behind)), upper.p))
            deep = min(at[2] + 0.66, 0.4 - at[2], 0.5, 1.05 - abs(at[0]), 0.95 - abs(at[1]))
            if deep > 0 and roomy:
                hand = hand.at(R.sub(hand.p, R.mul(upper.z, deep * share)))
        for _ in range(40):
            low = hand.p[1] - hand.z[1] * FAR - FLOOR
            if low < 0 and not free:
                # the blade tips up around the hand until it lies on the ground
                y = max(-0.97, min(0.97, (FLOOR - hand.p[1]) / FAR))
                aim = R.mul(hand.z, -1)
                flat = (aim[0] ** 2 + aim[2] ** 2) ** 0.5 or 1
                k = (1 - y * y) ** 0.5 / flat
                hand = R.grasp(hand.p, (aim[0] * k, y, aim[2] * k), R.mul(hand.y, -1))
            hand = self._near(hand, upper, "Right")
            if pose["grip"] > 0:
                held = self._second(hand, pose["grip_at"])
                away = R.sub(held.point(R.c1("LeftWrist")), upper.point(R.c0("LeftShoulder")))
                far, most = R.size(away), ARM + 1.6 * (1 - pose["grip"])
                if far > most:
                    hand = hand.at(R.sub(hand.p, R.mul(away, 1 - most / far)))
        return hand


def _thin(values, rebuild, off, fine, still=()):
    """Which frames to keep. A blend may be further off where everything moves fast, nobody sees it there,
    except on still frames, where a foot is on the ground."""
    pace = [0] + [off(a, b) for a, b in zip(values, values[1:])]
    loose = 1 if still == () else 3
    pace = [fine if i in still else fine * loose * (1 + min(max(pace[max(0, i - 1):i + 3]) / (fine * loose * 14), 3))
            for i in range(len(values))]
    keep, stack = {0, len(values) - 1}, [(0, len(values) - 1)]
    while stack:
        a, b = stack.pop()
        worst, where = max(((off(rebuild(values[a], values[b], (i - a) / (b - a)), values[i]) / pace[i], i)
                            for i in range(a + 1, b)), default=(0, a))
        if worst > 1 or (b - a > 1 and off(values[a], values[b]) > 80):
            where = where if worst > 1 else (a + b) // 2
            keep.add(where)
            stack += [(a, where), (where, b)]
    return sorted(keep)


def _pack(clip, frames, plain=C.pack):
    """Feet that stand need finer keys than an arm in full swing."""
    if not isinstance(clip, Blade):
        return plain(clip, frames)
    raw = {"length": round(clip.length / C.FPS, 4), "fps": C.FPS, "joints": {},
           "marks": {n: round(f / C.FPS, 4) for n, f in sorted(clip.marks.items(), key=lambda m: m[1])}}
    bodies = [R.forward(t) for t in frames]
    down = {side: {f for f, b in enumerate(bodies) if b[side + "Foot"].point((0, -0.15, -0.4))[1] < R.FLOOR + 0.08}
            for side in ("Right", "Left")}
    for name in R.ORDER:
        quats = []
        for t in frames:
            q = t[name].quat()
            quats.append(tuple(-v for v in q) if quats and sum(i * j for i, j in zip(quats[-1], q)) < 0 else q)
        leg = name.endswith(("Hip", "Knee", "Ankle"))
        still = down["Right" if name.startswith("Right") else "Left"] if leg else down["Right"] | down["Left"] if name == "Root" else ()
        fine = 0.11 if name == "Root" else 0.18 if leg else 1.1 if name.startswith("Right") else 1.6
        keep = _thin(quats, R.slerp, R.quat_angle, fine, still)
        raw["joints"][name] = [n for i in keep for n in [i] + [round(v * C.QUAT) for v in quats[i]]]
    places = [t["Root"].p for t in frames]
    keep = _thin(places, lambda a, b, x: R.add(R.mul(a, 1 - x), R.mul(b, x)), lambda a, b: R.size(R.sub(a, b)), 0.005, down["Right"] | down["Left"])
    raw["root"] = [n for i in keep for n in [i] + [round(v * C.STUDS) for v in places[i]]]
    return raw


C.pack = _pack


FREE = "chest"                                       # a loose hand rides along with the chest
# where the off hand goes when the sword has crossed to its side: two arms on one handle would go through the ribs there
BACK = ((-1.75, -0.35, 0.45), (-0.25, -0.15, -1), FREE)
HIP = ((-1.3, -0.75, -0.35), (0.1, -0.35, -1), FREE)


def m1_1():
    """Hauled up over the right shoulder, thrown down across the body to the left."""
    c = Blade("m1_1", 96)
    c.guard(0)
    c.key(4, "out", hips=(0.08, -0.45, 0.2, 2, -32, 2), chest=(5, -22, 3))
    c.key(2, grip=0)
    c.key(12, "inout", grip=1)
    c.key(7, "out", right=((1.1, 0.75, -0.3), (0.3, 0.85, 0.45)))
    c.key(14, "out", hips=(0.18, -0.62, 0.42, 5, -44, 3), chest=(12, -38, 7), head=(0, 6, -4))
    c.key(17, "out", right=((0.95, 1.05, 0.25), (0.4, 0.45, 0.8)))
    c.mark("windup", 17)
    c.key(23, "linear", hips=(0.22, -0.7, 0.48, 6, -49, 3), chest=(14, -43, 8), head=(0, 8, -5))
    c.key(3, right_foot=HOME_R, left_foot=HOME_L)
    c.key(13, right_foot=ball(0.95, 0.75, -48), left_foot=ball(-0.6, -0.9, -8, 24))
    c.key(19, left_foot=ball(-0.6, -0.9, -8, 24))
    c.key(28, left_foot=ball(-0.65, -1.85, 14))
    c.mark("step", 28)
    c.cut(23, 32, 39,
          [((0.9, 1.1, 0.3), (0.42, 0.05, 0.9)), ((0.95, 1.4, -0.2), (0.66, 0.74, 0.1)), ((0.8, 1.1, -0.9), (0.45, 0.5, -0.74))],
          ((0.15, 0.4, -1.35), (-0.42, -0.26, -0.87)),
          [((-0.75, 0.15, -0.8), (-0.97, -0.22, -0.05))], power=2.2)
    c.mark("trail_on", 26)
    c.key(30, "in", hips=(-0.1, -0.85, -0.5, -10, 24, -5))
    c.key(32, "in", chest=(-16, 14, -9), head=(4, -6, 4))
    c.key(38, "out", hips=(-0.2, -1.0, -0.6, -12, 38, -6), chest=(-20, 34, -12), right_foot=ball(0.95, 0.75, -30, 38))
    c.mark("trail_off", 38)
    c.key(31, grip=1, left=HIP)
    c.key(37, "inout", grip=0)
    c.key(41, "out", left=BACK)
    c.key(54, left=((-1.7, -0.4, 0.38), (-0.25, -0.15, -1), FREE))
    c.key(30, right_foot=ball(0.95, 0.75, -48))
    c.key(54, "linear", hips=(-0.2, -0.95, -0.56, -11, 34, -5), chest=(-18, 31, -11), head=(4, -4, 3),
          right=((-0.72, 0.18, -0.8), (-0.97, -0.24, 0.03)), left_foot=ball(-0.65, -1.85, 14), right_foot=ball(0.95, 0.75, -30, 38))
    c.mark("recover", 54)
    c.key(70, hips=(-0.05, -0.5, -0.2, -3, 6, -1), chest=(-6, 12, -2), right=((0.2, 0.15, -1.2), (-0.6, 0.45, -0.66)))
    c.key(68, right_foot=HOME_R)
    c.key(72, left_foot=ball(-0.65, -1.85, 14))
    c.key(80, right=((0.7, 0.2, -1.25), (-0.25, 0.9, -0.35)))
    c.key(88, left_foot=HOME_L, right=((1.1, 0.2, -1.2), (0.05, 0.99, 0.05)))
    c.guard(96, "inout")
    return c


def m1_2():
    """Out of the low left the blade is dragged behind the hip and ripped up through the front to the high right."""
    c = Blade("m1_2", 94)
    c.start_from(m1_1(), 54)
    c.key(8, "out", hips=(-0.3, -1.05, -0.2, -8, 54, -7), chest=(-14, 42, -8))
    c.key(12, "out", right=((-0.95, 0.1, -0.35), (-0.72, -0.35, 0.6)))
    c.key(19, "linear", hips=(-0.34, -1.12, -0.1, -8, 60, -8), chest=(-15, 46, -9), head=(2, -10, 4))
    c.mark("windup", 12)
    c.key(8, right_foot=ball(0.95, 0.75, -30, 38), left_foot=ball(-0.65, -1.85, 14))
    c.key(21, right_foot=ball(0.95, -1.35, -28))
    c.mark("step", 21)
    c.cut(19, 29, 37,
          [((-0.9, 0.05, -0.2), (-0.6, -0.34, 0.72)), ((-1.0, 0.05, -0.75), (-0.96, -0.28, -0.05)), ((-0.35, 0.2, -1.25), (-0.62, 0.0, -0.78))],
          ((0.55, 0.7, -1.15), (0.28, 0.44, -0.86)),
          [((1.2, 1.35, -0.4), (0.82, 0.56, -0.05)), ((1.15, 1.35, 0.1), (0.72, 0.45, 0.55))], power=2.2)
    c.mark("trail_on", 23)
    c.key(27, "in", hips=(0.1, -0.5, -0.7, 2, -8, 4))
    c.key(29, "in", chest=(6, -16, 8), head=(-2, 4, -4))
    c.key(18, grip=0, left=HIP)
    c.key(27, "inout", grip=1)
    c.key(35, "out", hips=(0.2, -0.3, -0.72, 6, -30, 5), chest=(14, -40, 12), left_foot=ball(-0.65, -1.0, 6, 40), head=(-4, 10, -6))
    c.key(24, left_foot=ball(-0.65, -1.85, 14))
    c.mark("trail_off", 36)
    c.key(52, "linear", hips=(0.2, -0.38, -0.68, 5, -27, 4), chest=(12, -36, 11), head=(-3, 8, -5),
          right=((1.15, 1.28, 0.12), (0.72, 0.38, 0.62)), right_foot=ball(0.95, -1.35, -28), left_foot=ball(-0.65, -1.0, 6, 40))
    c.mark("recover", 52)
    c.key(68, hips=(0.08, -0.32, -0.3, 1, -18, 1), chest=(3, -10, 4), right=((1.15, 0.6, -0.55), (0.35, 0.75, 0.55)))
    c.key(64, right_foot=ball(0.95, -1.35, -28))
    c.key(80, right_foot=HOME_R)
    c.key(70, left_foot=ball(-0.6, -0.9, 0), grip=1)
    c.key(82, grip=0)
    c.guard(94, "inout")
    return c


def m1_3():
    """One hand sights along the blade, the other draws it back level with the eyes; then everything goes through one point."""
    c = Blade("m1_3", 100)
    c.start_from(m1_2(), 52)
    c.key(1, grip=1)
    c.key(9, "inout", grip=0)
    c.key(8, "out", hips=(0.25, -0.65, 0.15, 2, -44, 2), chest=(2, -40, 3))
    c.key(9, right=((1.15, 1.05, 0.5), (0.45, 0.6, -0.5), (0.6, -0.8, -0.3)), left=((0.2, 0.7, -1.2), (0, 0.4, -1)))
    c.key(18, "out", hips=(0.28, -0.95, 0.45, 3, -52, 2), chest=(2, -44, 2), head=(0, 10, 0),
          right=((1.15, 0.8, 1.1), (-0.1, 0.0, -1), (0.15, -1, 0)), left=((0.15, 0.55, -2.0), (-0.3, 0.95, 0.0)))
    c.mark("windup", 18)
    c.key(28, "linear", hips=(0.3, -1.05, 0.55, 4, -56, 2), chest=(2, -47, 2), head=(0, 12, 0),
          right=((1.2, 0.75, 1.15), (-0.06, -0.02, -1), (0.15, -1, 0)), left=((0.15, 0.5, -2.05), (-0.3, 0.95, 0.0)))
    c.key(4, right_foot=ball(0.95, -1.35, -28), left_foot=ball(-0.65, -1.0, 6, 40))
    c.key(16, right_foot=ball(0.75, 1.0, -62))
    c.key(17, left_foot=ball(-0.65, -1.0, 6, 40))
    c.key(24, left_foot=ball(-0.55, -0.95, 0, 14))
    c.key(34, left_foot=ball(-0.45, -2.45, 4))
    c.key(32, right_foot=ball(0.75, 1.0, -62))
    c.mark("step", 34)
    c.key(35, "in", hips=(0.05, -0.95, -0.9, -10, 12, 0))
    c.key(37, "in", chest=(-9, 28, -4), head=(4, -12, 2))
    c.key(41, "out", hips=(0.0, -1.05, -1.2, -13, 20, 0), chest=(-12, 38, -5))
    c.drive(28, 36, (1.05, 0.5, -1.2), (1.75, 0.5, -1.15), lambda x: (-0.06 + 0.02 * x, -0.02 + 0.08 * x, -1), (0.15, -1, 0))
    c.mark("hit1", 36)
    c.key(28, left=((0.15, 0.5, -2.05), (-0.3, 0.95, 0.0)))
    c.key(37, "in", left=((-1.0, 0.1, 0.3), (-0.3, 0.3, -0.6)))
    c.mark("trail_on", 31)
    c.key(42, "out", left=((-1.3, 0.5, 1.2), (-0.5, 0.2, -0.6)))
    c.key(41, "out", right_foot=ball(0.75, 1.0, -40, 46), path="root", right=((0.62, 0.35, -2.05), (-0.05, 0.1, -1), (0.15, -1, 0)))
    c.mark("trail_off", 42)
    c.key(57, "linear", hips=(0.0, -1.0, -1.12, -12, 17, 0), chest=(-11, 37, -5), path="root",
          right=((0.63, 0.32, -1.98), (-0.05, 0.07, -1), (0.15, -1, 0)), left=((-1.28, 0.45, 1.15), (-0.5, 0.2, -0.6)),
          left_foot=ball(-0.45, -2.45, 4), right_foot=ball(0.75, 1.0, -40, 46))
    c.mark("recover", 57)
    c.key(74, hips=(0.0, -0.5, -0.35, -3, 0, 0), chest=(-3, 6, 0), right=((0.9, 0.15, -1.15), (-0.1, 0.55, -0.8)), left=((-1.5, -0.4, 0.1), (0, -0.1, -1)))
    c.key(72, right_foot=HOME_R)
    c.key(74, left_foot=ball(-0.45, -2.45, 4))
    c.key(90, left_foot=HOME_L)
    c.guard(100, "inout")
    return c


def m1_4():
    """The weight of the sword takes over: one level cut, a whole turn behind it, and a second one at the shins."""
    c = Blade("m1_4", 118)
    c.start_from(m1_3(), 57)
    c.key(8, grip=0)
    c.key(16, "inout", grip=1)
    c.key(9, "out", hips=(0.1, -0.75, -0.6, -4, -20, 2), chest=(0, -20, 2), right=((1.15, 0.5, -0.95), (0.6, 0.1, -0.8)))

    # the azimuth of the blade, in degrees to the left of straight ahead: everything else follows from it
    def blade(f):
        if f <= 27:
            return -112 + 124 * ((f - 16) / 11) ** 2.1
        if f <= 46:
            w = (f - 27) / 19
            return 12 + 370 * (0.72 * w + 0.28 * w ** 3)
        w = (f - 46) / 9
        return 382 + 76 * (1 - (1 - w) ** 2.4)
    for f in range(16, 56):
        a = blade(f)
        # the body leads while it hauls and is caught up by the blade on both hits
        late = 26 * (1 - _smooth((f - 21) / 6)) if f <= 27 else 26 * _smooth((f - 28) / 5) * (1 - _smooth((f - 40) / 6))
        heading = a + late - 6 * _smooth((f - 46) / 9)
        twist = -34 + 50 * _smooth((f - 19) / 8) if f <= 27 else 16 - 26 * _smooth((f - 28) / 5) + 40 * _smooth((f - 41) / 7)
        low = _smooth((f - 34) / 11)
        x = _smooth((f - 16) / 11)
        c.key(f, "linear", pin=True, chest=(2 - 8 * x - 14 * low, twist, 3 - 6 * x),
              hips=(0.15 - 0.2 * x, -0.85 - 0.35 * low, -0.3 - 0.15 * x, -8 * x - 4 * low, heading - twist, 3 - 6 * x))
        up = 0.04 - 0.36 * low
        flat, r, h = (1 - up * up) ** 0.5, radians(a), radians(heading + (a - heading) * 0.7)
        out = 1.3 + 0.1 * low
        right = ((-sin(h) * out, 0.42 - 0.12 * low, -cos(h) * out), (-sin(r) * flat, up, -cos(r) * flat), (-cos(r), 0, sin(r)))
        c.key(f, "linear", pin=True, right=right)
        yaw = heading - twist
        if 20 <= f <= 46:
            c.key(f, "linear", left_foot=ball(-0.45, -1.3, yaw + 12, 10))
        if 29 <= f <= 43:
            t, up_ = radians(yaw), sin(3.1416 * (f - 28) / 16) ** 0.6 * 0.5
            near = _smooth((f - 28) / 7)
            c.key(f, "linear", right_foot=ball(0.75 + (cos(t) * 0.95 + sin(t) * 0.75 - 0.8) * near,
                                               1.0 + (cos(t) * 0.75 - sin(t) * 0.95 - 1.4) * near, yaw - 30, 34 - 24 * near, up_))
    end = right
    c.mark("windup", 16)
    c.mark("hit1", 27)
    c.mark("hit2", 46)
    c.mark("trail_on", 21)
    c.mark("trail_off", 54)
    c.key(5, left_foot=ball(-0.45, -2.45, 4), right_foot=ball(0.75, 1.0, -40, 46))
    c.key(16, left_foot=ball(-0.45, -1.3, -20, 10))
    c.key(14, right_foot=ball(0.75, 1.0, -46, 20))
    c.key(28, right_foot=ball(0.75, 1.0, -30, 34))
    c.key(45, right_foot=ball(0.95, 0.7, 322, 12))
    c.mark("step", 45)
    c.key(20, "inout", gaze=1)
    c.key(29, "inout", gaze=0, head=(0, 20, 0))
    c.key(40, "inout", gaze=0, head=(0, 34, 0))
    c.key(47, "inout", gaze=1, head=(6, -4, 0))
    c.key(43, grip=1, left=HIP)
    c.key(50, "inout", grip=0)
    c.key(55, "out", left=BACK)
    c.key(68, "linear", left=((-1.7, -0.4, 0.38), (-0.25, -0.15, -1), FREE), hips=(-0.06, -1.14, -0.42, -11, 420, -3), chest=(-19, 27, -3), head=(5, -3, 0),
          right=(R.add(end[0], (0, 0.04, 0)), R.add(end[1], (0, 0.03, 0.05)), end[2]),
          left_foot=ball(-0.45, -1.3, 372, 10), right_foot=ball(0.95, 0.7, 322, 30))
    c.mark("recover", 68)
    c.key(86, hips=(-0.05, -0.55, -0.15, -4, 366, -1), chest=(-6, 12, -2), right=((0.0, 0.2, -1.3), (-0.7, 0.4, -0.55)))
    c.key(84, right_foot=ball(0.95, 0.7, 322, 30), left_foot=ball(-0.45, -1.3, 372, 10))
    c.key(97, right_foot=(0.65, 0.4, 0, 345, 0))
    c.key(102, left_foot=(-0.6, -0.5, 0, 360, 0))
    c.key(101, right=((0.85, 0.2, -1.2), (-0.12, 0.95, -0.25)))
    c.guard(118, "inout", turns=1, right_foot=(0.65, 0.4, 0, 345, 0), left_foot=(-0.6, -0.5, 0, 360, 0))
    return c


def _unturned(clip):
    """A clip that ends one turn on, told as if it had not turned."""
    for name, back in (("hips", 4), ("right_foot", 3), ("left_foot", 3)):
        clip.tracks[name] = [(f, tuple(v - 360 if i == back else v for i, v in enumerate(value)), *rest)
                             for f, value, *rest in clip.tracks[name]]
    clip.baked = None
    return clip


def m1_5():
    """The finisher: heaved overhead until it hangs down the back, held there, then brought down with the body behind it."""
    c = Blade("m1_5", 132)
    c.start_from(_unturned(m1_4()), 68)
    c.key(9, "out", hips=(-0.1, -1.0, -0.25, -6, 34, -3), chest=(-10, 22, -4))
    c.key(12, right=((-0.75, 0.75, -0.95), (-0.75, 0.5, -0.4)))
    c.key(10, grip=0, left=HIP)
    c.key(19, "inout", grip=1)
    c.key(20, hips=(0.0, -0.4, 0.1, 6, 0, 0), chest=(10, 0, 0), right=((0.35, 1.55, -0.95), (-0.25, 0.95, -0.1)))
    c.key(29, "out", hips=(0.05, 0.0, 0.35, 13, -12, 0), chest=(22, -8, 2), head=(-12, 4, 0), right=((0.75, 1.8, -0.3), (0.36, 0.1, 0.93)))
    c.mark("windup", 29)
    c.key(40, "linear", hips=(0.05, 0.06, 0.42, 16, -15, 0), chest=(26, -10, 2), head=(-14, 5, 0))
    c.key(8, right_foot=ball(0.95, 0.7, -38, 30), left_foot=ball(-0.45, -1.3, 12, 10))
    c.key(20, right_foot=ball(0.7, 0.75, -30))
    c.key(24, left_foot=ball(-0.45, -1.3, 10, 14))
    c.key(38, left_foot=ball(-0.5, -1.45, 0, 0, 1.25))
    c.key(43, left_foot=ball(-0.5, -1.9, 2, 0, 0.9))
    c.key(48, left_foot=ball(-0.5, -2.05, 4))
    c.mark("step", 48)
    c.cut(40, 50, 56,
          [((0.75, 1.75, -0.2), (0.38, -0.12, 0.92)), ((0.5, 1.95, -0.45), (0.16, 0.88, 0.45)), ((0.2, 1.5, -1.0), (0.03, 0.8, -0.6))],
          ((0.1, 0.35, -1.45), (-0.02, -0.36, -0.93)),
          [((0.05, 0.27, -1.4), (-0.02, -0.38, -0.92))], power=2.1)
    c.mark("trail_on", 43)
    c.key(48, "in", hips=(0.0, -0.75, -0.65, -14, 4, 0))
    c.key(50, "in", chest=(-30, 4, 0), head=(10, 0, 0))
    c.key(54, "out", hips=(0.0, -1.2, -0.75, -18, 8, 0), chest=(-36, 4, 0), head=(12, 0, 0))
    c.key(42, right_foot=ball(0.7, 0.75, -30, 20))
    c.key(50, right_foot=ball(0.7, 0.75, -30, 45))
    c.mark("trail_off", 54)
    # the ground throws the blade back a little and the body feels it
    c.key(59, "out", right=((0.05, 0.35, -1.42), (-0.02, -0.26, -0.96)), hips=(0.0, -1.1, -0.72, -16, 7, 0), chest=(-31, 4, 0))
    c.key(64, "in", right=((0.05, 0.25, -1.4), (-0.02, -0.4, -0.92)), hips=(0.0, -1.18, -0.75, -17, 7, 0), chest=(-35, 4, 0))
    c.key(76, "linear", right=((0.05, 0.27, -1.4), (-0.02, -0.4, -0.92)), hips=(0.0, -1.12, -0.7, -16, 6, 0), chest=(-32, 4, 0),
          head=(8, 0, 0), left_foot=ball(-0.5, -2.05, 4), right_foot=ball(0.7, 0.75, -30, 45))
    c.mark("recover", 76)
    # and it has to be pulled out again
    c.key(92, hips=(0.1, -0.7, -0.1, 3, -18, 1), chest=(2, -14, 2), head=(0, 4, 0), right=((0.9, 0.1, -1.05), (0.25, -0.05, -0.96)))
    c.key(88, right_foot=HOME_R)
    c.key(92, left_foot=ball(-0.5, -2.05, 4))
    c.key(108, left_foot=HOME_L)
    c.key(76, grip=1)
    c.key(86, "inout", grip=0, left=HIP)
    c.key(112, hips=(0.05, -0.35, 0.0, 2, -16, 1), chest=(2, -4, 2), right=((1.2, 0.1, -1.0), (0.35, 0.8, -0.35)))
    c.guard(132, "inout")
    return c


def q():
    """Ember Cleave: wound up behind the left shoulder, let go with one hand, the body thrown open behind it."""
    c = Blade("q", 86)
    c.guard(0)
    c.key(3, "out", hips=(-0.1, -0.5, 0.1, -2, 24, -3), chest=(-4, 20, -4))
    c.key(12, left=HIP)
    c.key(19, left=((-1.25, -0.8, -0.1), (0.1, -0.35, -1), FREE))
    c.key(11, "out", hips=(-0.25, -0.95, 0.3, -5, 54, -6), chest=(-8, 42, -6), head=(2, -12, 4))
    c.key(2, right=((1.05, 0.25, -1.25), (0.15, 0.93, 0.3)))
    c.key(5, right=((0.5, 0.35, -1.5), (-0.25, 0.92, -0.35)))
    c.key(9, right=((-0.45, 0.6, -1.25), (-0.85, 0.52, 0.05)))
    c.key(13, "out", right=((-0.85, 0.75, -0.45), (-0.5, 0.3, 0.8)))
    c.mark("windup", 13)
    c.key(17, "linear", hips=(-0.28, -1.02, 0.34, -6, 60, -7), chest=(-9, 46, -7), head=(2, -14, 5))
    c.key(2, right_foot=HOME_R, left_foot=HOME_L)
    c.key(9, left_foot=ball(-0.9, 0.35, 40))
    c.key(10, right_foot=HOME_R)
    c.key(20, right_foot=ball(0.75, -1.95, -12))
    c.mark("step", 20)
    c.cut(16, 25, 33,
          [((-0.85, 0.7, -0.35), (-0.45, 0.2, 0.87)), ((-1.0, 0.6, -0.8), (-0.98, 0.1, -0.05)), ((-0.3, 0.5, -1.3), (-0.65, 0.03, -0.75))],
          ((0.8, 0.5, -1.35), (0.4, 0.0, -0.92)),
          [((1.8, 0.6, -0.5), (0.95, 0.05, -0.1)), ((2.0, 0.75, 0.6), (0.6, 0.12, 0.8))], power=2.1)
    c.mark("trail_on", 18)
    c.key(23, "in", hips=(0.1, -0.95, -0.6, -8, -8, 4))
    c.key(25, "in", chest=(-6, -16, 5), head=(2, 6, -2))
    c.key(32, "out", hips=(0.2, -1.1, -0.7, -9, -24, 6), chest=(4, -34, 8), head=(2, 14, -5), left_foot=ball(-0.9, 0.35, 20, 40),
          left=((-2.2, 0.9, 0.3), (-0.2, 0.4, -1), FREE))
    c.key(23, left_foot=ball(-0.9, 0.35, 40))
    c.mark("trail_off", 33)
    c.key(48, "linear", hips=(0.2, -1.04, -0.66, -8, -22, 5), chest=(3, -31, 7), head=(2, 12, -5),
          right=((2.0, 0.66, 0.56), (0.62, 0.06, 0.78)), left=((-2.2, 0.8, 0.3), (-0.2, 0.35, -1), FREE),
          right_foot=ball(0.75, -1.95, -12), left_foot=ball(-0.9, 0.35, 20, 40))
    c.mark("recover", 48)
    c.key(66, hips=(0.08, -0.45, -0.25, -2, -18, 1), chest=(-2, -6, 3), right=((1.5, 0.3, -0.3), (0.5, 0.5, 0.7)),
          left=((-1.7, -0.5, -0.1), (0, -0.1, -1), FREE))
    c.key(54, right_foot=ball(0.75, -1.95, -12))
    c.key(70, right_foot=HOME_R)
    c.key(66, left_foot=ball(-0.9, 0.35, 20, 0))
    c.key(80, left_foot=HOME_L)
    c.guard(86, "inout")
    return c


def e():
    """Furnace Road: the tip is dragged round through the ground and torn out of it in front, up to the sky."""
    c = Blade("e", 120)
    c.guard(0)
    c.key(4, "out", hips=(0.12, -0.5, 0.15, -2, -34, 2), chest=(-2, -22, 2))
    c.key(2, grip=0)
    c.key(13, "inout", grip=1)
    c.key(8, "out", right=((1.35, 0.35, -0.1), (0.55, 0.35, 0.75)))
    c.key(17, "out", hips=(0.25, -1.1, 0.4, -8, -58, 6), chest=(-10, -40, 6), head=(2, 14, -6), right=((1.0, 0.1, 0.55), (0.4, -0.38, 0.83)))
    c.mark("windup", 17)
    c.key(30, "linear", hips=(0.3, -1.2, 0.5, -9, -66, 7), chest=(-12, -46, 7), head=(2, 18, -7))
    c.key(3, right_foot=HOME_R, left_foot=HOME_L)
    c.key(14, right_foot=ball(1.0, 0.85, -58), left_foot=ball(-0.6, -0.9, -14, 20))
    c.key(26, left_foot=ball(-0.6, -0.9, -14, 24))
    c.key(37, left_foot=ball(-0.75, -1.95, 10))
    c.mark("step", 37)
    c.cut(30, 44, 53,
          [((0.95, 0.05, 0.65), (0.3, -0.36, 0.87)), ((1.35, 0.0, -0.1), (0.95, -0.34, 0.2)), ((1.0, 0.0, -0.9), (0.75, -0.34, -0.6))],
          ((0.4, 0.5, -1.5), (0.1, 0.28, -0.95)),
          [((0.25, 1.2, -1.2), (0.03, 0.72, -0.66)), ((0.25, 1.75, -0.5), (0.03, 0.97, 0.15))], power=2.4, settle=2.2)
    c.mark("scrape", 32)
    c.mark("trail_on", 34)
    c.key(41, "in", hips=(-0.05, -1.0, -0.45, -10, 2, -2))
    c.key(44, "in", chest=(-10, 6, -3), head=(4, -4, 0))
    c.key(51, "out", hips=(0.0, 0.12, -0.85, 10, 4, 0), chest=(20, 2, 0), head=(-14, 0, 0),
          right_foot=ball(0.6, -0.55, -20, 45), left_foot=ball(-0.75, -1.95, 6, 40))
    c.key(42, right_foot=ball(1.0, 0.85, -58), left_foot=ball(-0.75, -1.95, 10))
    c.mark("trail_off", 54)
    c.key(66, "linear", hips=(0.0, 0.04, -0.82, 9, 3, 0), chest=(18, 2, 0), head=(-12, 0, 0), right=((0.25, 1.7, -0.45), (0.05, 0.95, 0.25)),
          left_foot=ball(-0.75, -1.95, 6, 36), right_foot=ball(0.6, -0.55, -20, 42))
    c.mark("recover", 66)
    c.key(73, right=((0.75, 1.5, -0.7), (0.3, 0.92, 0.2)))
    c.key(80, hips=(0.0, -0.6, -0.6, -3, -8, 0), chest=(4, -10, 3), head=(0, 0, 0), right=((0.95, 1.0, -0.7), (0.4, 0.7, 0.55)),
          left_foot=ball(-0.75, -1.95, 6), right_foot=ball(0.6, -0.55, -20))
    c.key(94, hips=(0.05, -0.42, -0.25, -1, -14, 0), chest=(0, -2, 3), right=((1.15, 0.5, -0.75), (0.2, 0.7, 0.66)))
    c.key(94, right_foot=HOME_R, grip=1)
    c.key(92, left_foot=ball(-0.75, -1.95, 6))
    c.key(107, left_foot=HOME_L, grip=0)
    c.guard(120, "inout")
    return c


def r():
    """Phoenix Breath: on one knee with the forehead to the blade, then up off the ground with both arms open like wings."""
    c = Blade("r", 122)
    c.guard(0)
    c.key(4, "out", hips=(0.0, -0.5, 0.0, -6, -6, 0), chest=(-8, 0, 0), head=(6, 0, 0))
    c.key(6, grip=0)
    c.key(18, "inout", grip=1)
    c.key(9, right=((0.75, 0.3, -1.3), (0.0, 0.98, 0.15)))
    c.key(20, "out", hips=(0.0, -1.3, 0.1, -6, 4, 0), chest=(-6, 2, 0), head=(-10, 0, 0), right=((0.2, 0.2, -1.5), (0.0, 0.98, -0.16)))
    c.mark("windup", 20)
    c.key(33, "linear", hips=(0.0, -1.42, 0.14, -8, 6, 0), chest=(-10, 2, 0), head=(-14, 0, 0), right=((0.2, 0.15, -1.5), (0.0, 0.98, -0.18)))
    c.key(3, right_foot=HOME_R, left_foot=HOME_L)
    c.key(14, right_foot=ball(0.65, 0.75, -10, 48), left_foot=ball(-0.65, -1.0, 4))
    c.key(33, right_foot=ball(0.65, 0.75, -10, 50), left_foot=ball(-0.65, -1.0, 4))
    c.cut(33, 42, 52,
          [((0.2, 0.15, -1.5), (0.0, 0.98, -0.18)), ((0.3, 0.35, -1.5), (0.05, 0.55, -0.83)), ((0.9, 0.5, -1.4), (0.5, -0.05, -0.86)), ((1.6, 0.9, -0.8), (0.95, 0.2, -0.2))],
          ((1.95, 1.3, -0.1), (0.72, 0.58, 0.36)),
          [((1.95, 1.4, 0.05), (0.62, 0.62, 0.46))], power=1.8)
    c.mark("trail_on", 36)
    c.key(33, grip=1)
    c.key(38, "inout", grip=0)
    c.key(36, left=((-0.5, 0.2, -1.2), (0, 0.3, -1), FREE))
    c.key(42, "in", left=((-2.2, 1.3, -0.4), (-0.2, 0.7, -0.7), FREE))
    c.key(39, "in", hips=(0.0, -0.2, -0.1, 4, 0, 0))
    c.key(42, "linear", hips=(0.0, 0.7, -0.15, 12, -2, 0))
    c.key(42, "in", chest=(24, -2, 0), head=(26, 0, 0))
    c.key(52, "out", hips=(0.0, 1.55, -0.1, 16, -4, 0), chest=(30, -3, 0), head=(32, 0, 0), left=((-2.2, 1.45, -0.3), (-0.2, 0.75, -0.6), FREE))
    c.key(38, right_foot=ball(0.65, 0.75, -10, 50), left_foot=ball(-0.65, -1.0, 4, 30))
    c.key(46, left_foot=ball(-0.55, -1.15, 0, 0, 1.6), right_foot=ball(0.6, 0.95, -10, 0, 0.7))
    c.key(54, left_foot=ball(-0.55, -1.0, 0, 0, 2.5), right_foot=ball(0.6, 1.1, -10, 0, 1.4))
    c.mark("trail_off", 54)
    c.key(66, "linear", hips=(0.0, 1.45, -0.05, 14, -4, 0), chest=(28, -3, 0), head=(29, 0, 0),
          right=((1.95, 1.3, 0.05), (0.66, 0.56, 0.48)), left=((-2.2, 1.35, -0.3), (-0.2, 0.7, -0.65), FREE))
    c.key(66, left_foot=ball(-0.55, -1.0, 0, 0, 2.35), right_foot=ball(0.6, 1.1, -10, 0, 1.3))
    c.mark("recover", 66)
    c.key(77, "in", hips=(0.0, -0.1, 0.0, 2, -8, 0))
    c.key(77, left_foot=ball(-0.6, -0.9, 0), right_foot=ball(0.754, 0.014, -15))
    c.mark("land", 77)
    c.key(85, "out", hips=(0.0, -0.95, -0.05, -8, -10, 0), chest=(-8, 0, 0), head=(4, 0, 0), right=((1.75, 0.4, -0.6), (0.7, 0.25, 0.65)),
          left=((-1.95, 0.0, -0.4), (0, 0, -1), FREE))
    c.key(102, hips=(0.0, -0.35, 0.0, -1, -12, 0), chest=(-2, 2, 1), right=((1.35, 0.15, -0.75), (0.35, 0.6, 0.65)), left=((-1.5, -0.6, -0.25), (0, -0.2, -1), FREE))
    c.guard(122, "inout")
    return c


def c_():
    """Cinderfall: off the ground, once round with the blade as a wheel, still for a breath, then straight down through the floor."""
    c = Blade("c", 132)
    c.guard(0)
    c.key(4, "out", hips=(0.05, -0.6, 0.1, -6, -20, 0), chest=(-8, -10, 0))
    c.key(2, grip=0)
    c.key(11, "inout", grip=1)
    c.key(12, "out", hips=(0.1, -1.3, 0.25, -16, -26, 2), chest=(-18, -18, 2), head=(-10, 6, 0), right=((1.0, 0.35, -0.45), (0.5, 0.1, 0.85)))
    c.key(15, "linear", hips=(0.1, -1.36, 0.25, -17, -27, 2), chest=(-20, -20, 2), right=((1.0, 0.3, -0.35), (0.45, -0.05, 0.9)))
    c.mark("windup", 12)
    c.key(15, right_foot=HOME_R, left_foot=HOME_L)
    c.key(20, right_foot=ball(0.754, 0.014, -15, 45), left_foot=ball(-0.6, -0.9, 0, 45))
    c.key(18, "linear", hips=(0.04, -0.62, 0.1, -13, -18, 1), right=((0.85, 0.75, -1.1), (0.6, 0.55, 0.5)))
    c.key(20, "linear", hips=(0.0, 0.1, 0.0, -10, -10, 0), chest=(8, -6, 0), head=(0, 0, 0))
    c.mark("leap", 20)
    c.key(22, "linear", hips=(0.0, 1.6, 0.0, -14, -5, 0))
    c.key(23, right=((0.6, 1.5, -0.9), (0.1, 0.95, 0.1), (-0.95, 0.1, -0.2), "hips"))
    c.key(25, "linear", hips=(0.0, 3.8, 0.0, -34, 0, 0), chest=(-10, 0, 0))
    c.key(20, "linear", ride=0)
    c.key(22, "linear", ride=1)
    c.key(22, right_foot=ball(0.72, 0.1, -12, 50, 0.02), left_foot=ball(-0.58, -0.7, 0, 50, 0.02))
    c.key(26, right_foot=ball(0.5, 0.1, -5, 0, 0.7), left_foot=ball(-0.5, -0.9, 0, 0, 1.1))
    c.key(27, right=((0.4, 1.3, -1.1), (0.0, 0.45, -0.9), (-0.95, 0.1, -0.2), "hips"))
    c.key(31, "linear", hips=(0.0, 5.5, 0.0, -150, 0, 0), chest=(-22, 0, 0),
          right_foot=ball(0.5, -0.6, 0, 0, 1.3), left_foot=ball(-0.5, -0.8, 0, 0, 1.5))
    c.key(36, "linear", hips=(0.0, 5.75, 0.0, -285, 0, 0), chest=(-18, 0, 0), right=((0.35, 1.05, -1.2), (0.0, 0.1, -1), (-0.95, 0.1, -0.2), "hips"),
          right_foot=ball(0.5, -0.5, 0, 0, 1.2), left_foot=ball(-0.5, -0.8, 0, 0, 1.45))
    c.key(43, "out", hips=(0.0, 5.6, 0.0, -350, 0, 0), chest=(14, 0, 0), head=(8, 0, 0), right=((0.3, 1.35, -1.15), (0.0, -0.9, -0.42), (-0.95, 0.1, -0.2), "hips"),
          right_foot=ball(0.55, 0.75, -10, 0, 0.7), left_foot=ball(-0.5, -0.6, 0, 0, 1.4))
    c.mark("apex", 43)
    c.key(52, "linear", hips=(0.0, 5.55, 0.0, -342, 0, 0), chest=(20, 0, 0), head=(10, 0, 0), right=((0.3, 1.5, -1.05), (0.0, -0.92, -0.38), (-0.95, 0.1, -0.2), "hips"),
          right_foot=ball(0.55, 0.85, -10, 0, 0.85), left_foot=ball(-0.5, -0.65, 0, 0, 1.6))
    c.mark("trail_on", 52)
    c.key(57, "in", hips=(0.0, 0.0, -0.2, -372, 0, 0))
    c.key(58, "linear", hips=(0.0, -0.6, -0.26, -374, 0, 0))
    c.key(56, "linear", ride=1)
    c.key(56, right_foot=ball(0.6, 0.55, -10, 30, 0.1), left_foot=ball(-0.66, -1.15, 3, 0, 0.12))
    c.key(57, "linear", right_foot=ball(0.63, 0.72, -10, 40, 0), left_foot=ball(-0.7, -1.45, 4), ride=0)
    c.hit(58, {"right": "strike", "*": "in"}, chest=(-22, 0, 0), head=(-4, 0, 0), right=((0.15, 0.7, -1.55), (0.0, -0.84, -0.54), (-0.95, 0.1, -0.2)))
    c.key(56, "in", chest=(-4, 0, 0), right=((0.15, 0.95, -1.45), (0.0, -0.88, -0.47), (-0.95, 0.1, -0.2)))
    c.bury(20, 104)
    c.key(62, "out", hips=(0.0, -1.35, -0.32, -376, 0, 0), chest=(-32, 0, 0), head=(-10, 0, 0), right=((0.12, 0.65, -1.5), (0.0, -0.84, -0.54), (-0.95, 0.1, -0.2)))
    c.mark("trail_off", 62)
    c.key(84, "linear", hips=(0.0, -1.3, -0.3, -375, 0, 0), chest=(-29, 0, 0), head=(-2, 0, 0), right=((0.12, 0.67, -1.5), (0.0, -0.84, -0.54), (-0.95, 0.1, -0.2)),
          left_foot=ball(-0.7, -1.45, 4), right_foot=ball(0.63, 0.72, -10, 45))
    c.mark("recover", 84)
    c.key(100, hips=(0.0, -0.45, 0.0, -362, -6, 0), chest=(4, -6, 0), head=(0, 0, 0), right=((0.4, 1.1, -1.3), (0.05, -0.6, -0.8)))
    c.key(98, right_foot=HOME_R)
    c.key(100, left_foot=ball(-0.7, -1.45, 4))
    c.key(116, left_foot=HOME_L)
    c.key(108, grip=1)
    c.key(116, grip=0, hips=(0.0, -0.3, 0.05, -360, -12, 0), chest=(2, 0, 1), right=((1.0, 0.35, -1.15), (0.25, 0.75, -0.6)))
    c.guard(132, "inout", hips=(0, -0.18, 0, -360, -12, 0))
    return c


def x():
    """Falling Sun: a rising turn lifts him off the ground, the blade lights a sun and drags it down with him."""
    c = Blade("x", 230)
    c.guard(0)
    c.key(4, "out", hips=(0.1, -0.6, 0.15, -3, -30, 2), chest=(-4, -20, 2))
    c.key(2, grip=0)
    c.key(13, "inout", grip=1)
    c.key(8, "out", right=((1.35, 0.35, -0.1), (0.6, 0.25, 0.75)))
    c.key(16, "out", hips=(0.2, -1.2, 0.3, -8, -58, 5), chest=(-10, -40, 4), head=(0, 16, -4), right=((1.0, 0.1, 0.55), (0.45, -0.3, 0.8)))
    c.key(24, "linear", hips=(0.2, -1.28, 0.32, -9, -64, 5), chest=(-11, -44, 4))
    c.mark("windup", 16)
    c.key(3, right_foot=HOME_R, left_foot=HOME_L)
    c.key(13, right_foot=ball(0.95, 0.6, -50))
    # one turn with the blade climbing round him in a spiral
    for f in range(24, 51):
        t = (f - 24) / 26
        a = -150 + 392 * t ** 1.25
        heading = -108 + 463 * t ** 1.25
        twist = -44 + 54 * _smooth(t * 1.4)
        rise = _smooth((t - 0.15) / 0.85)
        if f > 24:
            c.key(f, "linear", pin=True, chest=(-11 + 13 * t, twist, 4 - 4 * t),
                  hips=(0.2 - 0.2 * t, -1.28 + 3.5 * rise, 0.32 - 0.32 * t, -9 + 11 * t, heading - twist, 5 - 5 * t))
        up = -0.3 + 0.34 * sin(3.1416 * t) - 0.12 * t
        flat, r, h = (1 - up * up) ** 0.5, radians(a), radians(heading + max(-60, min(60, a - heading)) * 0.6)
        c.key(f, "linear", pin=True, right=((-sin(h) * 1.2, 0.1 + 0.25 * t, -cos(h) * 1.2), (-sin(r) * flat, up, -cos(r) * flat), (-cos(r), 0, sin(r))))
    c.mark("trail_on", 28)
    c.key(24, grip=1, left=HIP)
    c.key(31, "inout", grip=0)
    c.key(36, left=((-2.2, 0.25, -0.1), (-0.3, 0.1, -1), FREE))
    c.key(48, left=((-2.15, 0.35, 0.0), (-0.3, 0.1, -1), FREE))
    c.key(58, "out", left=((-0.9, 0.3, -1.5), (0, 0.4, -0.9), FREE))
    c.key(24, "inout", gaze=1)
    c.key(32, "inout", gaze=0, head=(0, 20, 0))
    c.key(42, "inout", gaze=0, head=(0, 20, 0))
    c.key(51, "inout", gaze=1, head=(0, 0, 0))
    c.key(24, right_foot=ball(0.95, 0.6, -50), left_foot=HOME_L)
    c.key(28, "linear", right_foot=ball(0.95, 0.6, -50, 30), left_foot=ball(-0.6, -0.9, 14, 30))
    c.key(32, "linear", right_foot=ball(0.8, 0.5, -20, 0, 0.6), left_foot=ball(-0.55, -0.6, 10, 0, 0.6), ride=0)
    c.key(37, "linear", ride=1)
    c.key(38, right_foot=ball(0.55, 0.3, -10, 0, 0.3), left_foot=ball(-0.5, -0.3, 0, 0, 0.3))
    # drawn in, then the blade goes up into the sky and lights it
    c.key(56, "out", hips=(0.0, 2.05, 0.0, -10, 326, 4), chest=(-18, -36, 4), head=(4, 14, 0),
          right_foot=ball(0.5, -0.5, -10, 0, 1.3), left_foot=ball(-0.5, -0.9, 0, 0, 1.5))
    c.key(60, "linear", hips=(0.0, 1.95, 0.0, -12, 322, 4), chest=(-21, -40, 4))
    c.cut(58, 67, 72,
          [((1.0, 0.25, 0.5), (0.72, -0.5, 0.48)), ((1.5, 0.5, -0.4), (0.98, 0.05, -0.2)), ((1.1, 1.2, -1.0), (0.62, 0.72, -0.4))],
          ((0.85, 1.95, -0.1), (0.05, 0.99, 0.02)), [((0.8, 2.0, 0.05), (-0.06, 0.98, 0.16))], power=1.8)
    c.key(65, "in", hips=(0.0, 2.6, 0.0, 6, 358, 0))
    c.key(67, "in", chest=(18, 2, 0), head=(18, 0, 0))
    c.key(68, "in", left=((-2.2, 0.3, -0.7), (-0.1, 0.9, -0.5), FREE))
    c.key(67, right_foot=ball(0.5, 0.45, -10, 0, 0.35), left_foot=ball(-0.5, -0.95, 0, 0, 1.3))
    c.key(75, "out", hips=(0.0, 3.4, 0.0, 13, 366, 0), chest=(25, 4, 0), head=(24, 0, 0), left=((-2.3, 0.55, -0.6), (-0.1, 0.9, -0.4), FREE),
          right_foot=ball(0.5, 0.75, -10, 0, 0.6), left_foot=ball(-0.5, -1.0, 0, 0, 1.6))
    c.key(98, "linear", hips=(0.0, 3.6, 0.0, 11, 362, 0), chest=(22, 2, 0), head=(22, 0, 0), left=((-2.25, 0.75, -0.65), (-0.1, 0.9, -0.4), FREE),
          right=((0.85, 1.95, 0.0), (0.0, 0.99, 0.08)), right_foot=ball(0.5, 0.7, -10, 0, 0.5), left_foot=ball(-0.5, -1.0, 0, 0, 1.45))
    # the other hand takes hold and the whole weight hangs behind the head
    c.key(98, grip=0)
    c.key(110, "inout", grip=1)
    c.key(118, "inout", hips=(0.0, 4.0, 0.3, 20, 348, 0), chest=(28, -8, 0), head=(-8, 4, 0), right=((0.78, 1.75, -0.1), (0.38, 0.1, 0.92)),
          right_foot=ball(0.55, 0.8, -10, 0, 0.8), left_foot=ball(-0.5, -0.9, 0, 0, 1.9))
    c.mark("fall", 112)
    c.key(126, "linear", hips=(0.0, 4.1, 0.36, 23, 345, 0), chest=(31, -10, 0), head=(-10, 5, 0))
    c.cut(126, 138, 146,
          [((0.78, 1.7, 0.0), (0.4, -0.12, 0.91)), ((0.6, 1.95, -0.4), (0.2, 0.87, 0.45)), ((0.45, 1.5, -1.1), (0.1, 0.78, -0.62))],
          ((0.5, 0.45, -1.4), (0.12, -0.34, -0.93)),
          [((0.75, 0.3, -1.2), (0.55, -0.34, -0.76)), ((1.15, 0.3, -0.75), (0.85, -0.33, -0.4))], power=1.9, mark=False)
    c.key(137, "in", hips=(0.0, -0.1, -0.3, -10, 366, 0))
    c.key(138, "linear", hips=(0.0, -0.52, -0.36, -13, 366, 0))
    c.key(138, "in", chest=(-26, 2, 0), head=(6, 0, 0))
    c.key(139, "linear", hips=(0.0, -0.86, -0.38, -14, 364, 0))
    c.key(126, right_foot=ball(0.55, 0.85, -10, 0, 0.9), left_foot=ball(-0.5, -0.9, 0, 0, 2.0))
    c.key(136, "linear", ride=1)
    c.key(136, right_foot=ball(0.65, 0.6, -18, 30, 0.1), left_foot=ball(-0.66, -1.2, 5, 0, 0.12))
    c.key(137, "linear", ride=0)
    c.key(137, "linear", right_foot=ball(0.7, 0.75, -20, 40), left_foot=ball(-0.7, -1.5, 6))
    c.mark("hit2", 138)
    c.key(133, grip=1)
    c.key(139, "inout", grip=0, left=((-0.6, 0.3, -1.3), (0, -0.3, -0.9), FREE))
    c.key(146, "out", hips=(0.0, -1.35, -0.45, -16, 352, 0), chest=(-32, -14, 0), head=(-6, 6, 0), left=((-0.8, -1.2, -1.45), (-0.1, -0.3, -0.95)))
    c.mark("trail_off", 146)
    c.key(172, "linear", hips=(0.0, -1.28, -0.42, -15, 351, 0), chest=(-29, -14, 0), head=(0, 6, 0), left=((-0.8, -1.2, -1.42), (-0.1, -0.3, -0.95)),
          right=((1.17, 0.32, -0.7), (0.88, -0.33, -0.34)), right_foot=ball(0.7, 0.75, -20, 45), left_foot=ball(-0.7, -1.5, 6))
    c.mark("recover", 172)
    c.key(196, hips=(0.0, -0.4, -0.1, -2, 349, 0), chest=(4, -6, 2), head=(0, 0, 0), left=((-1.5, -0.4, -0.4), (-0.1, -0.2, -1)),
          right=((1.45, 0.2, -0.55), (0.75, 0.35, 0.5)))
    c.key(190, right_foot=HOME_R)
    c.key(192, left_foot=ball(-0.7, -1.5, 6))
    c.key(210, left_foot=HOME_L)
    c.guard(230, "inout", turns=1, right_foot=HOME_R, left_foot=HOME_L)
    return c


CLIPS = [m1_1, m1_2, m1_3, m1_4, m1_5, q, e, r, c_, x]
