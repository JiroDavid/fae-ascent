"""The clips of the cindren race. How to write one: docs/combat/AUTHORING.md.

A greatsword is hauled, never flicked: the hips go, the chest follows, the blade comes last and drags the body on.
Blade is a Clip with four habits that keep a two-handed weapon honest, see there.
"""
from math import atan2, cos, degrees, pi, radians, sin

import clip as C
import rigmath as R
from clip import Clip, _sample

WEAPON = "greatsword"
# the same numbers as stance.ready in Data/Kits/cindren.luau, change both together
C.GUARDS["cindren:greatsword"] = {
    "hips": [0.05, -0.42, 0.05, -3, -22, 2], "chest": [-5, 10, 2], "grip": 0,
    "right": [[1.4, 0, -0.85], [0.3, 0.76, 0.58]], "left": [[-1.35, -0.4, -0.85], [0, 0.1, -1]],
    "right_foot": [0.85, 0.75, 0, -36, 12], "left_foot": [-0.65, -0.75, 0, 2]}
FAR = 5.9                                            # from the hand to the tip
ARM = 1.566                                          # shoulder joint to wrist at full stretch, a little short of straight
FLOOR = R.FLOOR + 0.14


def ball(x, z, turn=0, heel=0, lift=0):
    """A foot by where its ball stands. Feet pivot on the ball, so turning one in place does not slide it."""
    a = radians(turn)
    return (x + 0.4 * sin(a), z + 0.4 * cos(a), lift, turn, heel)


HOME_R, HOME_L = (tuple((*C.guard(WEAPON)[foot], 0)[:5]) for foot in ("right_foot", "left_foot"))

HOME = C.guard(WEAPON)["hips"]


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


def _give(pose, u):
    """The pose with its chest turned and its sword moved by u: chest yaw, hand x y z, blade over its flat, blade over its edge."""
    out = dict(pose)
    chest = pose["chest"]
    out["chest"] = (chest[0], chest[1] + 40 * u[0], chest[2])
    before, after = (R.torso(pose["hips"], c)[1] for c in (chest, out["chest"]))
    out["left"] = after * (before.inv() * pose["left"])
    hand = pose["right"]
    aim = R.mul(hand.z, -1)
    aim = R.unit(R.add(aim, R.add(R.mul(hand.x, u[4] * 0.8), R.mul(hand.y, u[5] * 0.8))))
    out["right"] = R.grasp(R.add(hand.p, tuple(u[1:4])), aim, R.mul(hand.y, -1))
    return out


HALF = {"chest": (1.0, 0.8, 0.5), "head": (0.6, 0.6, 0.6)}
BUTT = C.butt("greatsword")
LEGS = ("RightUpperLeg", "LeftUpperLeg", "RightLowerLeg", "LeftLowerLeg")


def _crowded(pose, u, deep):
    """How badly things are inside each other, out of reach or away from the pose that was drawn."""
    bad = u[0] ** 2 * 3 + (u[1] ** 2 + u[2] ** 2 + u[3] ** 2) * 0.9 + (u[4] ** 2 + u[5] ** 2) * 2.5
    pose = _give(pose, u)
    upper = R.torso(pose["hips"], pose["chest"])[1]
    skull = upper * R.move(0, 1.386, 0)
    hand, grip = pose["right"], pose["grip"]

    def inside(box, half, at, margin):
        q = box.back(R.sub(at, box.p))
        d = min(h + margin - abs(c) for c, h in zip(q, half))
        return d * d if d > 0 else 0
    for d, margin in ((0, 0.4), (0.7, 0.15), (1.1, 0.15), (1.45, 0.15), (BUTT, 0.12), (-0.9, 0.25), (-1.6, 0.25), (-2.4, 0.2)):
        at = hand.point((0, 0, d))
        bad += (45 if d < 0.5 else 60) * (inside(upper, HALF["chest"], at, margin) + inside(skull, HALF["head"], at, margin))
    for box, half in pose.get("legs", ()):
        for d in (0.5, 0.9, 1.3, BUTT):
            bad += 60 * inside(box, half, hand.point((0, 0, d)), 0.14)
    far = R.size(R.sub(hand.point(R.c1("RightWrist")), upper.point(R.c0("RightShoulder")))) - 1.53
    bad += 45 * far * far if far > 0 else 0
    # nothing passes behind the shoulder on the inside
    q = upper.back(R.sub(hand.p, upper.p))
    behind = min(q[2] + 0.15, 1.2 - q[0], 1.7 - q[1])
    bad += 45 * behind ** 2 if behind > 0 else 0
    # a hand right at its own shoulder makes the arm fold up and swing round
    near = 2.55 - (far + 1.53) * 1.55
    bad += 9 * near ** 2 if near > 0 else 0
    fore = R.add(R.mul(hand.p, 0.6), R.mul(upper.point((1.25, 0.1, -0.4)), 0.4))
    bad += 45 * (inside(upper, HALF["chest"], fore, 0.35) + inside(skull, HALF["head"], fore, 0.45))
    if grip > 0.02:
        at = hand.point((0, 0, pose["grip_at"]))
        shoulder = upper.point(R.c0("LeftShoulder"))
        far = R.size(R.sub(at, shoulder)) - 1.53 - 1.6 * (1 - grip)
        bad += 110 * far * far if far > 0 else 0
        fore = R.add(R.mul(at, 0.6), R.mul(R.add(shoulder, upper.turn((-0.3, -0.5, -0.5))), 0.4))
        bad += 45 * grip * (inside(upper, HALF["chest"], at, 0.35) + inside(skull, HALF["head"], at, 0.5)
                            + inside(skull, HALF["head"], fore, 0.45))
    low = FLOOR - hand.p[1] - hand.z[1] * BUTT
    bad += 45 * low * low if low > 0 else 0
    low = FLOOR - hand.p[1] + hand.z[1] * FAR
    return bad + (20 * low * low if low > 0 and not deep else 0)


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
        self.deep, self.rolls, self.room = [], [], None
        self.heels, self.rise = True, None

    def bury(self, a, b):
        self.deep.append((a, b))
        return self

    def cut(self, start, hit, end, before, at, after, power=2.4, settle=2.6, mark=True, lead=0.0, even=0):
        """before, at and after are (where the hand is, where the blade points). The tip gains speed all the way to `at`
        on frame hit, then runs out through after until frame end. lead is
        the share of the way it covers at an even pace, for a blade that is already moving. even spreads the
        roll of the blade over the stroke, for one that would snap round its own length where the stroke bends."""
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

        def gone(u):
            return mid * (lead * u + (1 - lead) * u ** power)

        # the blade cuts both ways, so the side of the edge that suits the arm leads
        path = [place(mid * k / 12) for k in range(13)]
        side = 1 if sum(R.dot(edge, R.sub(p, (0.9, 0.5, 0))) for p, _, edge in path) >= 0 else -1
        last = mid - gone((hit - start - 1) / (hit - start))
        while settle > 1 and (run[-1] - mid) * (1 - (1 - 1 / (end - hit)) ** settle) > last * 0.7:
            settle -= 0.05
        # which way the edge leads in every frame, told as a roll on a blade carried along the stroke
        strokes = [place(gone((f - start) / (hit - start))) for f in range(start, hit + 1)]
        carried, rolls = [R.mul(strokes[0][2], side)], [0.0]
        for (_, old, _), (_, new, edge) in zip(strokes, strokes[1:]):
            v = _carried(old, carried[-1], new)
            v = R.unit(R.sub(v, R.mul(new, R.dot(v, new))))
            carried.append(v)
            turn = atan2(R.dot(R.cross(v, R.mul(edge, side)), new), R.dot(v, R.mul(edge, side)))
            rolls.append(rolls[-1] + (turn - rolls[-1] + pi) % (2 * pi) - pi)
        for _ in range(even):
            rolls = [rolls[0], *((a + 2 * b + c) / 4 for a, b, c in zip(rolls, rolls[1:], rolls[2:])), rolls[-1]]
        leads = [R.add(R.mul(v, cos(t)), R.mul(R.cross(aim, v), sin(t))) for v, t, (_, aim, _) in zip(carried, rolls, strokes)]
        push = first = leads[0]
        for f in range(start, end + 1):
            length = gone((f - start) / (hit - start)) if f <= hit else \
                mid + (run[-1] - mid) * (1 - (1 - (f - hit) / (end - hit)) ** settle)
            p, a, edge = place(length)
            if f <= hit:
                push = leads[f - start]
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

    def thrust(self, start, hit, a, b, first, last, push, power=2.7):
        """The hand goes in a straight line from a to b with the hips, the blade keeps pointing at the target."""
        for f in range(start, hit + 1):
            x = ((f - start) / (hit - start)) ** power
            at, way = (tuple(p + (q - p) * x for p, q in zip(u, v)) for u, v in ((a, b), (first, last)))
            self.key(f, "linear", pin=True, path="root", right=(at, way, push))
        return self

    def retime(self, *points):
        """points are (old frame, new frame). Everything in between moves along, what is after the last one too."""
        points = [(0, 0), *points]

        def at(f):
            for (a, x), (b, y) in zip(points, points[1:]):
                if f <= b:
                    return x + round((f - a) * (y - x) / (b - a))
            return f + points[-1][1] - points[-1][0]
        self.length = at(self.length)
        self.tracks = {n: [(at(k[0]), *k[1:]) for k in keys] for n, keys in self.tracks.items()}
        self.marks = {n: at(f) for n, f in self.marks.items()}
        self.rolls = [(at(a), p, at(b), q) for a, p, b, q in self.rolls]
        self.deep = [(at(a), at(b)) for a, b in self.deep]
        self.baked = None
        return self

    def hurry(self, start, share):
        """The way back to the guard after start takes only this share of its time."""
        return self.retime((start, start), (self.length, start + round((self.length - start) * share)))

    def _resolve(self):
        if self.baked:
            return self.baked
        self.room = None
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
                                value = (*value[:2], first)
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

    STEP = 2

    def _roomy(self):
        """How much the chest turns and the sword gives way so that handle, hands and head do not go through each other.
        Found by trying, every other frame, for the whole clip at once so it stays a smooth motion."""
        self._resolve()
        if self.room is not None:
            return self.room
        self.room = []
        poses = []
        for f in range(0, self.length + self.STEP + 1, self.STEP):
            pose = self.sample(min(f, self.length), bare=True)
            # turning the chest does not move the legs, so once is enough
            body = R.forward(R.solve(pose, {}, {}))
            pose["legs"] = [(body[part], tuple(s / 2 for s in R.SIZES[part])) for part in LEGS]
            poses.append((pose, any(a <= f <= b for a, b in self.deep)))
        n = len(poses)
        room = [[0.0] * 6 for _ in range(n)]

        fixed = {n - 1, n - 2}

        def cost(i, u):
            c = _crowded(poses[i][0], u, poses[i][1])
            for k in range(6):
                for a, b, e in ((i - 2, i - 1, 1), (i - 1, i + 1, -2), (i + 1, i + 2, 1)):
                    if 0 <= a and b < n:
                        d = u[k] + room[a][k] - 2 * room[b][k] if e == 1 and b < i else \
                            room[a][k] + room[b][k] - 2 * u[k] if e == -2 else u[k] - 2 * room[a][k] + room[b][k]
                        c += 3.5 * d * d
            return c
        for turn in range(26):
            size = 0.3 if turn < 6 else 0.12 if turn < 16 else 0.04
            for i in (range(n) if turn % 2 else range(n - 1, -1, -1)):
                u = room[i]
                if i in fixed:
                    continue
                now = cost(i, u)
                if now < 1e-4:
                    continue
                for k in range(6):
                    for way in (size, -size):
                        u[k] += way
                        then = cost(i, u)
                        if then < now:
                            now = then
                            break
                        u[k] -= way
        self.room = room
        return room

    def solve(self):
        """Deep stances come up by as little as keeps knees and shins out of the floor."""
        if self.rise is None:
            self.rise = [0.0] * (self.length + 1)
            for _ in range(4):
                poses = C.lift_heels([self.sample(f) for f in range(self.length + 1)])
                need = []
                for pose in poses:
                    body = R.forward(R.solve(pose, {}, {}))
                    need.append(max(0, max(C._under(body, side) for side in ("Right", "Left")) - 0.15) if pose["ride"] == 0 else 0)
                if max(need) < 0.02:
                    break
                wide = [max(need[max(0, f - 4):f + 5]) for f in range(len(need))]
                for _ in range(6):
                    wide = [(wide[max(0, f - 1)] + 2 * wide[f] + wide[min(len(wide) - 1, f + 1)]) / 4 for f in range(len(wide))]
                edge = [min(1, f / 6, (self.length - f) / 6) for f in range(len(wide))]
                self.rise = [a + b * e for a, b, e in zip(self.rise, wide, edge)]
        return super().solve()

    def _given(self, pose, frame):
        room, x = self._roomy(), frame / self.STEP
        return _give(pose, _spline([tuple(u) for u in room], min(x, len(room) - 1.001)))

    def sample(self, frame, resolved=True, bare=False):
        pose = super().sample(frame, resolved)
        if not resolved:
            return pose
        if self.rise:
            h = pose["hips"]
            pose["hips"] = (h[0], h[1] + self.rise[min(int(frame), self.length)], *h[2:])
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
        for name in ("right", "left"):
            pose[name] = upper * (before.inv() * pose[name])
        if bare:
            return pose
        pose = self._given(pose, frame)
        upper = R.torso(pose["hips"], pose["chest"])[1]
        pose["right"] = self._hold(pose["right"], pose, upper, frame)
        if pose["grip"] < 1:
            pose["left"] = self._near(pose["left"], upper, "Left")
        for side, s in (("Right", 1), ("Left", -1)):
            hand = pose[side.lower()]
            shoulder = upper.point(R.c0(side + "Shoulder"))
            if side == "Left" and pose["grip"] > 0:
                hand = pose["left"] = R.blend(hand, self._second(pose["right"], pose["grip_at"]), pose["grip"])
                pose["grip"] = 0
            arm = upper.back(R.sub(hand.point(R.c1(side + "Wrist")), shoulder))
            # told by way of an arm held out to the side, so the one direction without an answer is through the neck
            pole = _carried((0.25 * s, -0.35, -0.9), (0.6 * s, -0.8, 0), (0.85 * s, -0.2, -0.5))
            pose[side.lower() + "_elbow"] = _carried((0.85 * s, -0.2, -0.5), pole, arm)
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

    def _hold(self, hand, pose, upper, frame):
        free = any(a <= frame <= b for a, b in self.deep)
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
        return hand if free else hand.at(R.add(hand.p, (0, max(0, FLOOR - hand.p[1] + hand.z[1] * FAR), 0)))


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
          [((0.9, 1.1, 0.3), (0.42, 0.05, 0.9)), ((0.95, 1.4, -0.2), (0.6, 0.78, 0.1)), ((0.95, 1.15, -1.0), (0.48, 0.62, -0.62))],
          ((1.25, 0.5, -1.95), (0.27, -0.38, -0.88)),
          [((0.35, 0.25, -2.0), (-0.5, -0.36, -0.79)), ((-0.35, 0.15, -1.7), (-0.95, -0.27, -0.15)), ((-0.75, 0.15, -1.3), (-0.8, -0.22, 0.56))], power=2.2)
    c.mark("trail_on", 26)
    c.key(31, "in", hips=(-0.1, -0.95, -0.5, -8, -6, -4))
    c.key(32, "in", chest=(-20, -4, -16), head=(6, -6, 8))
    c.key(42, "out", hips=(-0.2, -0.98, -0.62, -12, 38, -6), chest=(-22, 32, -13), right_foot=ball(0.95, 0.75, -30, 38))
    c.mark("trail_off", 38)
    c.key(27, grip=1, left=HIP)
    c.key(32, "inout", grip=0)
    c.key(36, left=((-1.5, 0.1, -0.9), (-0.1, 0.0, -1), FREE))
    c.key(46, "out", left=BACK)
    c.key(54, left=((-1.7, -0.4, 0.38), (-0.25, -0.15, -1), FREE))
    c.key(30, right_foot=ball(0.95, 0.75, -48))
    c.key(54, "linear", hips=(-0.26, -1.05, -0.62, -13, 39, -7), chest=(-23, 26, -14), head=(4, -4, 3),
          right=((-0.8, 0.02, -1.25), (-0.72, -0.27, 0.64)), left_foot=ball(-0.65, -1.85, 14), right_foot=ball(0.95, 0.75, -30, 38))
    c.mark("recover", 54)
    c.key(70, hips=(-0.05, -0.5, -0.2, -3, 6, -1), chest=(-6, 12, -2), right=((0.35, 0.15, -1.6), (-0.75, 0.4, -0.5)))
    c.key(68, right_foot=HOME_R)
    c.key(72, left_foot=ball(-0.65, -1.85, 14))
    c.key(80, right=((0.7, 0.2, -1.25), (-0.25, 0.9, -0.35)))
    c.key(88, left_foot=HOME_L, right=((1.1, 0.2, -1.2), (0.05, 0.99, 0.05)))
    c.guard(96, "inout")
    return c.hurry(54, 0.86)


def m1_2():
    """Out of the low left the blade is dragged behind the hip and ripped up through the front to the high right."""
    c = Blade("m1_2", 94)
    c.start_from(m1_1(), 54)
    c.key(5, "out", hips=(-0.34, -1.02, -0.15, -10, 60, -10), chest=(-20, 36, -13))
    c.key(12, "out", right=((-1.1, 0.0, -0.65), (-0.3, -0.2, 0.93)))
    c.key(19, "linear", hips=(-0.44, -1.12, 0.12, -12, 82, -13), chest=(-26, 52, -16), head=(2, -10, 4))
    c.mark("windup", 12)
    c.key(8, right_foot=ball(0.95, 0.75, -30, 38), left_foot=ball(-0.65, -1.85, 14))
    c.key(21, right_foot=ball(1.5, -2.4, -26))
    c.mark("step", 21)
    c.cut(19, 29, 37,
          [((-1.0, 0.05, -0.75), (-0.45, -0.3, 0.84)), ((-0.8, 0.0, -1.3), (-0.96, -0.28, -0.05)), ((0.3, 0.1, -1.75), (-0.62, 0.06, -0.78))],
          ((1.7, 0.75, -1.5), (0.42, 0.42, -0.8)),
          [((1.5, 1.6, -0.8), (0.56, 0.82, 0.05)), ((1.4, 1.65, -0.4), (0.35, 0.72, 0.6))], power=2.2)
    c.mark("trail_on", 23)
    c.key(28, "in", hips=(0.15, -0.55, -1.05, 6, 4, 5))
    c.key(29, "in", chest=(14, -6, 10), head=(-2, 4, -4))
    c.key(18, grip=0, left=HIP)
    c.key(31, grip=0)
    c.key(38, "inout", grip=1)
    c.key(35, "out", hips=(0.25, -0.35, -1.15, 9, -22, 6), chest=(20, -30, 13), left_foot=ball(-0.75, 0.15, 4, 45), head=(-4, 10, -6))
    c.key(21, left_foot=ball(-0.65, -1.85, 14))
    c.key(29, left_foot=ball(-0.75, 0.15, 4, 45))
    c.mark("trail_off", 36)
    c.key(52, "linear", hips=(0.27, -0.45, -1.1, 6, -28, 5), chest=(15, -37, 11), head=(-3, 8, -5),
          right=((1.4, 1.4, -0.25), (0.38, 0.55, 0.74)), right_foot=ball(1.5, -2.4, -26), left_foot=ball(-0.75, 0.15, 4, 45))
    c.mark("recover", 52)
    c.key(68, hips=(0.08, -0.32, -0.3, 1, -18, 1), chest=(3, -10, 4), right=((1.15, 0.6, -0.55), (0.35, 0.75, 0.55)))
    c.key(62, right_foot=ball(1.5, -2.4, -26))
    c.key(80, right_foot=HOME_R)
    c.key(70, left_foot=ball(-0.6, -0.9, 0), grip=1)
    c.key(82, grip=0)
    c.guard(94, "inout")
    return c.hurry(52, 0.86)


def m1_3():
    """The sword is drawn back to the hip, the other hand sights over it; then the whole body rams it through one point."""
    c = Blade("m1_3", 100)
    c.start_from(m1_2(), 52)
    c.key(1, grip=1)
    c.key(9, "inout", grip=0)
    c.key(8, "out", hips=(0.25, -0.65, 0.15, 2, -44, 2), chest=(2, -40, 3))
    c.key(10, right=((1.4, 0.8, 0.1), (0.5, 0.8, 0.0), (0.6, -0.8, -0.3)), left=((0.2, 0.7, -1.2), (0, 0.4, -1)))
    c.key(21, hips=(0.28, -0.95, 0.5, -2, -52, 2), chest=(-4, -44, 2), head=(0, 10, 0),
          right=((1.5, 0.15, 0.9), (0.42, 0.12, -0.9), (0.15, -1, 0)), left=((0.15, 0.55, -2.0), (-0.3, 0.95, 0.0)))
    c.mark("windup", 19)
    c.key(30, "linear", hips=(0.32, -1.1, 0.95, -2, -60, 2), chest=(-6, -50, 2), head=(0, 12, 0),
          right=((1.5, 0.05, 1.3), (0.42, 0.08, -0.9), (0.15, -1, 0)), left=((0.15, 0.5, -2.05), (-0.3, 0.95, 0.0)))
    c.key(4, right_foot=ball(1.5, -2.4, -26), left_foot=ball(-0.75, 0.15, 4, 45))
    c.key(18, right_foot=ball(0.75, 0.6, -62))
    c.key(15, left_foot=ball(-0.75, 0.15, 4, 45))
    c.key(24, left_foot=ball(-0.55, -0.95, 0, 14))
    c.key(26, left_foot=ball(-0.55, -0.95, 0, 14))
    c.key(35, left_foot=ball(-0.45, -2.75, 4))
    c.key(33, right_foot=ball(0.75, 0.6, -50, 20))
    c.key(41, right_foot=ball(0.75, 0.05, -34, 46))
    c.mark("step", 35)
    for f, z, turn, lean in ((31, 0.92, -58, -2), (32, 0.82, -53, -3), (33, 0.62, -44, -6), (34, 0.25, -30, -10), (35, -0.55, -12, -15), (36, -1.95, 6, -18)):
        c.key(f, "linear", hips=(0.32 - 0.07 * (f - 30), -1.1 + 0.02 * (f - 30), z, lean, turn, 2))
    for f, yaw in ((31, -49), (32, -45), (33, -37), (34, -25), (35, -10), (36, 6)):
        c.key(f, "linear", chest=(-6 - (f - 30), yaw, 2))
    c.key(36, "linear", head=(4, -10, 4))
    c.key(39, "out", hips=(-0.15, -1.02, -2.2, -19, 14, 4), chest=(-13, 15, 3))
    c.key(43, hips=(-0.15, -1.02, -2.0, -18, 15, 4))
    c.thrust(30, 36, (1.75, 0.05, 1.5), (1.6, 0.2, -3.7), (0.42, 0.08, -0.9), (0.25, -0.08, -0.96), (0.15, -1, 0), power=2.8)
    c.mark("hit1", 36)
    c.key(30, left=((0.15, 0.5, -2.05), (-0.3, 0.95, 0.0)))
    c.key(37, "in", left=((-1.0, 0.1, 0.3), (-0.3, 0.3, -0.6)))
    c.mark("trail_on", 31)
    c.key(42, "out", left=((-1.3, 0.5, 1.2), (-0.5, 0.2, -0.6)))
    c.key(43, path="root", right=((1.57, 0.22, -3.7), (0.25, -0.1, -0.96), (0.15, -1, 0)))
    c.key(39, "out", path="root", right=((1.6, 0.22, -3.95), (0.25, -0.08, -0.96), (0.15, -1, 0)))
    c.mark("trail_off", 42)
    c.key(57, "linear", hips=(-0.15, -1.08, -1.75, -14, 17, 4), chest=(-12, 18, 3), path="root",
          right=((1.55, 0.15, -3.6), (0.27, -0.16, -0.95), (0.15, -1, 0)), left=((-1.28, 0.45, 1.15), (-0.5, 0.2, -0.6)),
          left_foot=ball(-0.45, -2.75, 4), right_foot=ball(0.75, 0.05, -34, 46))
    c.mark("recover", 57)
    c.key(74, hips=(0.0, -0.5, -0.75, -3, 0, 0), chest=(-3, 6, 0), right=((1.1, 0.5, -1.25), (0.0, 0.6, -0.8)), left=((-1.5, -0.4, 0.1), (0, -0.1, -1)))
    c.key(72, right_foot=HOME_R)
    c.key(70, left_foot=ball(-0.45, -2.75, 4))
    c.key(90, left_foot=HOME_L)
    c.guard(100, "inout")
    return c.hurry(57, 0.86)


def m1_4():
    """The weight of the sword takes over: one level cut, a whole turn behind it, and a second one at the shins."""
    c = Blade("m1_4", 118)
    c.start_from(m1_3(), 57)
    c.key(8, grip=0)
    c.key(16, "inout", grip=1)
    c.key(9, "linear", hips=(0.1, -0.75, -0.6, -4, -20, 2), chest=(0, -20, 2), right=((1.3, 0.5, -0.55), (0.93, 0.1, -0.35)))

    # the azimuth of the blade, in degrees to the left of straight ahead: everything else follows from it
    # it never stops between the hits: caught by the first one, slow for a breath, then faster than before
    pace = [16 * 0.72 ** k + 9 for k in range(19)]
    rise = [((k + 1) / 19) ** 3.6 for k in range(19)]
    push = (360 - sum(pace)) / sum(rise)

    def blade(f):
        if f <= 27:
            return -145 + 97 * ((f - 16) / 11) ** 4.6
        if f <= 46:
            return -48 + sum(p + push * r for p, r in list(zip(pace, rise))[:int(f) - 27]) + (f % 1) * (pace[min(18, int(f) - 27)] + push * rise[min(18, int(f) - 27)])
        w = (f - 46) / 9
        return 312 + 156 * (1 - (1 - w) ** 2.2)
    # fifteen frames from hit to hit, drawn on the nineteen of the formulas and closed up by the retime below
    for f in [*range(16, 28), *(27 + (k + 1) * 19 / 15 for k in range(15)), *range(47, 56)]:
        a = blade(f)
        # the body leads while it hauls and is caught up by the blade on both hits
        late = 26 * (1 - _smooth((f - 21) / 6)) if f <= 27 else 26 * _smooth((f - 28) / 5) * (1 - _smooth((f - 40) / 6))
        heading = a + late - 6 * _smooth((f - 46) / 9)
        twist = -34 + 50 * _smooth((f - 19) / 8) if f <= 27 else 16 - 26 * _smooth((f - 28) / 5) + 30 * _smooth((f - 41) / 7)
        low = _smooth((f - 34) / 11)
        x = _smooth((f - 16) / 11)
        c.key(f, "linear", pin=True, chest=(2 - 17 * x - 15 * low, twist, 3 - 6 * x),
              hips=(0.15 - 0.2 * x, -0.85 - 0.25 * x - 0.1 * low, -0.3 - 0.15 * x, -8 * x - 4 * low, heading - twist, 3 - 6 * x))
        up = 0.04 - 0.34 * low
        flat, r, h = (1 - up * up) ** 0.5, radians(a), radians(heading + (a - heading) * 0.7)
        out = 1.3 + 0.5 * low
        near = 0.95 * _smooth((f - 17) / 6) * (1 - 0.2 * _smooth((f - 47) / 7))
        right = ((-sin(h) * out + cos(h) * near, 0.42 + 0.3 * x - 0.95 * low, -cos(h) * out - sin(h) * near), (-sin(r) * flat, up, -cos(r) * flat), (-cos(r) * 0.8, 0.6 * _smooth((f - 22) / 5), sin(r) * 0.8))
        c.key(f, "linear", pin=True, right=right)
        yaw = heading - twist
        if 20 <= f <= 46:
            c.key(f, "linear", left_foot=ball(-0.45, -1.3, yaw + 12, 10))
        if 29 <= f <= 43:
            t, up_ = radians(yaw), sin(3.1416 * (f - 28) / 16) ** 0.6 * 0.5
            near = _smooth((f - 28) / 7)
            c.key(f, "linear", right_foot=ball(0.75 + (cos(t) * 0.95 + sin(t) * 0.75 - 0.8) * near,
                                               0.6 + (cos(t) * 0.75 - sin(t) * 0.95 - 1.0) * near, yaw - 30 + 15 * near, 34 - 24 * near, up_))
    end = right
    c.mark("windup", 16)
    c.mark("hit1", 27)
    c.mark("hit2", 46)
    c.mark("trail_on", 21)
    c.mark("trail_off", 54)
    c.key(5, left_foot=ball(-0.45, -2.75, 4), right_foot=ball(0.75, 0.05, -34, 46))
    c.key(16, left_foot=ball(-0.45, -1.3, -20, 10))
    c.key(14, right_foot=ball(0.75, 0.6, -46, 20))
    c.key(28, right_foot=ball(0.75, 0.6, -30, 34))
    c.key(46, right_foot=ball(0.5, 0.65, 305, 12))
    c.mark("step", 45)
    c.key(20, "inout", gaze=1)
    c.key(29, "inout", gaze=0, head=(0, 20, 0))
    c.key(40, "inout", gaze=0, head=(0, 34, 0))
    c.key(47, "inout", gaze=1, head=(6, -4, 0))
    c.key(18, grip=1, left=HIP)
    c.key(26, "inout", grip=0, left=BACK)
    c.key(46, left=BACK)
    c.key(55, "out", left=BACK)
    c.key(68, "linear", left=((-1.7, -0.4, 0.38), (-0.25, -0.15, -1), FREE), hips=(-0.1, -1.06, -0.46, -12, 398, -4), chest=(-24, 22, -6), head=(5, -3, 0),
          right=(R.add(end[0], (0.1, -0.12, -0.35)), R.add(end[1], (0.12, -0.02, 0.12)), end[2]),
          left_foot=ball(-0.45, -1.3, 350, 10), right_foot=ball(0.5, 0.65, 305, 24))
    c.mark("recover", 68)
    c.key(86, hips=(-0.05, -0.55, -0.15, -4, 366, -1), chest=(-6, 12, -2), right=((0.4, 0.4, -1.6), (-0.7, 0.45, -0.5)))
    c.key(74, right_foot=ball(0.5, 0.65, 305, 24))
    c.key(80, left_foot=ball(-0.45, -1.3, 350, 10))
    c.key(97, right_foot=(*HOME_R[:3], HOME_R[3] + 360, HOME_R[4]))
    c.key(102, left_foot=(*HOME_L[:3], HOME_L[3] + 360, HOME_L[4]))
    c.key(101, right=((1.15, 0.4, -1.2), (0.0, 0.95, -0.2)))
    c.guard(118, "inout", turns=1, right_foot=(*HOME_R[:3], HOME_R[3] + 360, HOME_R[4]), left_foot=(*HOME_L[:3], HOME_L[3] + 360, HOME_L[4]))
    return c.retime((27, 27), (46, 42), (68, 64), (118, 106))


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
    c.key(29, "out", hips=(0.05, 0.0, 0.35, 13, -12, 0), chest=(22, -8, 2), head=(-12, 4, 0))
    c.key(29, "inout", right=((0.75, 1.8, -0.3), (0.36, 0.1, 0.93)))
    c.mark("windup", 29)
    c.key(40, "linear", hips=(0.05, 0.2, 0.42, 17, -15, 0), chest=(26, -10, 2), head=(-14, 5, 0))
    c.key(8, right_foot=ball(0.55, 0.85, -55, 24), left_foot=ball(-0.45, -1.3, -10, 10))
    c.key(20, right_foot=ball(0.7, 0.75, -30))
    c.key(24, left_foot=ball(-0.45, -1.3, 10, 14))
    c.key(38, left_foot=ball(-0.5, -1.45, 0, 0, 1.25))
    c.key(43, left_foot=ball(-0.5, -1.9, 2, 0, 0.9))
    c.key(48, left_foot=ball(-0.5, -2.05, 4))
    c.mark("step", 48)
    c.cut(40, 50, 53,
          [((0.75, 1.75, -0.2), (0.38, -0.12, 0.92)), ((0.5, 1.95, -0.45), (0.16, 0.88, 0.45)), ((0.8, 1.4, -1.45), (0.2, 0.76, -0.62))],
          ((1.5, 0.3, -2.35), (0.3, -0.47, -0.83)),
          [((1.5, 0.28, -2.35), (0.3, -0.47, -0.83))], power=2.5)
    c.mark("trail_on", 43)
    # two hands bring it over; held on to longer, the left arm would pull the blade away to the side
    c.key(43, grip=1, left=HIP)
    c.key(49, "inout", grip=0)
    c.key(50, "in", left=((-1.7, 0.2, 0.1), (-0.4, 0.0, -1), FREE))
    c.key(56, "out", left=((-1.85, 0.3, 0.5), (-0.5, 0.1, -1), FREE))
    c.key(76, left=((-1.75, -0.1, 0.4), (-0.4, -0.1, -1), FREE))
    c.key(48, "in", hips=(-0.1, -1.3, -0.85, -15, -8, 0))
    c.key(51, "in", chest=(-20, -16, -10), head=(6, 0, 0))
    c.key(53, "out", hips=(-0.1, -1.6, -0.95, -15, -10, 0), chest=(-22, -15, -8), head=(-4, 0, 0))
    c.key(42, right_foot=ball(0.7, 0.75, -30, 20))
    c.key(50, right_foot=ball(0.7, 0.62, -30, 40))
    c.mark("trail_off", 54)
    # the ground throws the blade back a little and the body feels it
    c.key(56, "out", right=((1.45, 0.85, -2.25), (0.32, -0.39, -0.86)), hips=(-0.1, -1.26, -0.82, -16, -10, 0), chest=(-20, -14, -6), head=(-2, 0, 0))
    c.key(61, "in", right=((1.5, 0.28, -2.35), (0.3, -0.47, -0.83)), hips=(-0.1, -1.4, -0.86, -16, -11, 0), chest=(-19, -15, -4), head=(2, 0, 0))
    c.key(65, "out", right=((1.45, 1.0, -2.25), (0.32, -0.44, -0.84)))
    c.key(69, "in", right=((1.5, 0.28, -2.35), (0.3, -0.47, -0.83)))
    c.key(76, "linear", right=((1.45, 0.93, -2.2), (0.33, -0.48, -0.81)), hips=(-0.1, -1.42, -0.82, -17, -14, 0), chest=(-14, -16, -3),
          head=(8, 0, 0), left_foot=ball(-0.5, -2.05, 4), right_foot=ball(0.7, 0.62, -30, 40))
    c.mark("recover", 76)
    # and it has to be pulled out again
    c.key(92, hips=(0.1, -0.7, -0.1, 3, -18, 1), chest=(2, -14, 2), head=(0, 4, 0), right=((1.6, 0.3, -1.5), (0.05, -0.12, -0.98)))
    c.key(84, right=((1.65, 0.35, -1.95), (0.3, -0.34, -0.89)))
    c.key(88, right_foot=HOME_R)
    c.key(92, left_foot=ball(-0.5, -2.05, 4))
    c.key(108, left_foot=HOME_L)
    c.key(92, left=HIP)
    c.key(112, hips=(0.05, -0.35, 0.0, 2, -16, 1), chest=(2, -4, 2), right=((1.45, 0.45, -1.1), (0.4, 0.8, -0.35)))
    c.guard(132, "inout")
    return c.retime((29, 24), (40, 36), (50, 46), (76, 72), (132, 111))


def q():
    """Ember Cleave: wound up behind the left shoulder, let go with one hand, the body thrown open behind it."""
    c = Blade("q", 86)
    c.guard(0)
    c.key(3, "out", hips=(-0.1, -0.5, 0.1, -2, 24, -3), chest=(-4, 20, -4))
    c.key(12, left=HIP)
    c.key(19, left=((-1.25, -0.8, -0.1), (0.1, -0.35, -1), FREE))
    c.key(11, "out", hips=(-0.25, -0.95, 0.3, -5, 56, -6), chest=(-8, 42, -6), head=(2, -12, 4))
    c.key(3, right=((1.0, 0.35, -1.2), (0.05, 0.93, 0.35)))
    c.key(6, right=((0.45, 0.55, -1.45), (-0.3, 0.9, 0.3)))
    c.key(9, right=((-0.3, 0.7, -1.3), (-0.62, 0.72, 0.3)))
    c.key(13, "out", right=((-0.8, 0.75, -0.7), (-0.8, 0.45, 0.4)))
    c.mark("windup", 13)
    c.key(17, "linear", hips=(-0.28, -1.02, 0.34, -6, 60, -7), chest=(-9, 46, -7), head=(2, -14, 5))
    c.key(2, right_foot=HOME_R, left_foot=HOME_L)
    c.key(9, left_foot=ball(-1.2, 0.5, 40))
    c.key(10, right_foot=HOME_R)
    c.key(20, right_foot=ball(0.75, -1.95, -12))
    c.mark("step", 20)
    c.cut(17, 25, 33,
          [((-0.85, 0.7, -0.6), (-0.8, 0.32, 0.5)), ((-1.0, 0.6, -0.8), (-0.99, 0.12, -0.05)), ((-0.3, 0.6, -1.3), (-0.62, 0.14, -0.77))],
          ((1.8, 0.7, -1.4), (0.76, 0.07, -0.64)),
          [((2.0, 0.6, -0.55), (0.97, 0.03, -0.02)), ((2.15, 0.65, 0.55), (0.6, -0.12, 0.8))], power=2.1, lead=0.08, even=6)
    c.mark("trail_on", 19)
    c.key(24, "in", hips=(0.1, -1.25, -0.78, -12, -8, 3))
    c.key(25, "in", chest=(-24, -24, 13), head=(2, 6, -2))
    c.key(32, "out", hips=(0.2, -1.18, -0.72, -11, -24, 6), chest=(-2, -34, 8), head=(2, 14, -5), left_foot=ball(-1.2, 0.5, 20, 40),
          left=((-2.2, 0.9, 0.3), (-0.2, 0.4, -1), FREE))
    c.key(27, left=((-2.1, 0.55, 0.3), (-0.25, 0.3, -1), FREE))
    c.key(23, left_foot=ball(-1.2, 0.5, 40))
    c.mark("trail_off", 33)
    c.key(48, "linear", hips=(0.24, -1.16, -0.68, -9, -29, 7), chest=(-7, -41, 11), head=(4, 12, -5),
          right=((2.1, 0.42, 0.55), (0.45, -0.08, 0.88)), left=((-2.15, 0.65, 0.4), (-0.2, 0.25, -1), FREE),
          right_foot=ball(0.75, -1.95, -12), left_foot=ball(-1.2, 0.5, 20, 40))
    c.mark("recover", 48)
    c.key(66, hips=(0.08, -0.45, -0.25, -2, -18, 1), chest=(-2, -6, 3), right=((1.5, 0.3, -0.3), (0.5, 0.5, 0.7)),
          left=((-1.7, -0.5, -0.1), (0, -0.1, -1), FREE))
    c.key(54, right_foot=ball(0.75, -1.95, -12))
    c.key(70, right_foot=HOME_R)
    c.key(66, left_foot=ball(-1.2, 0.5, 20, 0))
    c.key(80, left_foot=HOME_L)
    c.guard(86, "inout")
    return c.retime((13, 9), (17, 10), (25, 18), (33, 26), (48, 35), (86, 61))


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
    c.key(14, right_foot=ball(0.95, 0.7, -58), left_foot=ball(-0.6, -0.9, -14, 20))
    c.key(26, left_foot=ball(-0.6, -0.9, -14, 24))
    c.key(37, left_foot=ball(-0.75, -1.95, 10))
    c.mark("step", 37)
    c.cut(33, 44, 53,
          [((0.95, 0.05, 0.65), (0.3, -0.36, 0.87)), ((1.35, -0.1, -0.1), (0.95, -0.5, 0.2)), ((1.65, -0.1, -0.95), (0.86, -0.5, -0.4))],
          ((2.05, 0.6, -1.55), (0.62, 0.52, -0.6)),
          [((1.6, 1.35, -1.3), (0.42, 0.74, -0.5)), ((0.85, 1.85, -0.55), (0.06, 0.93, 0.36))], power=4.8, settle=2.2, lead=0.28, even=6)
    c.mark("scrape", 35)
    c.bury(31, 41)
    c.mark("trail_on", 36)
    c.key(41, "in", hips=(-0.05, -0.95, -0.55, -6, 2, -2))
    c.key(44, "in", chest=(20, -8, -4), head=(-2, 4, 10))
    c.key(51, "out", hips=(0.0, 0.12, -0.85, 10, 4, 0), chest=(20, 2, 0), head=(-14, 0, 0),
          right_foot=ball(0.6, -0.55, -20, 45), left_foot=ball(-0.75, -1.95, 6, 40))
    c.key(42, right_foot=ball(0.95, 0.7, -58), left_foot=ball(-0.75, -1.95, 10))
    c.mark("trail_off", 54)
    c.key(66, "linear", hips=(0.0, -0.06, -0.82, 7, 3, 0), chest=(14, 2, 0), head=(-10, 0, 0), right=((0.75, 1.62, -0.5), (0.1, 0.89, 0.43)),
          left_foot=ball(-0.75, -1.95, 6, 36), right_foot=ball(0.6, -0.55, -20, 42))
    c.key(59, right=((0.8, 1.75, -0.5), (0.08, 0.96, 0.2)))
    c.mark("recover", 66)
    c.key(80, hips=(0.0, -0.6, -0.6, -3, -8, 0), chest=(4, -10, 3), head=(0, 0, 0), right=((0.95, 1.0, -0.7), (0.4, 0.7, 0.55)),
          left_foot=ball(-0.75, -1.95, 6), right_foot=ball(0.6, -0.55, -20))
    c.key(94, hips=(0.05, -0.42, -0.25, -1, -14, 0), chest=(0, -2, 3), right=((1.15, 0.5, -0.75), (0.2, 0.7, 0.66)))
    c.key(94, right_foot=HOME_R, grip=1)
    c.key(92, left_foot=ball(-0.75, -1.95, 6))
    c.key(107, left_foot=HOME_L, grip=0)
    c.guard(120, "inout")
    return c.hurry(66, 0.88)


def r():
    """Phoenix Breath: on one knee with the forehead to the blade, then up off the ground with both arms open like wings."""
    c = Blade("r", 122)
    c.guard(0)
    c.key(4, "out", hips=(0.0, -0.5, 0.0, -6, -6, 0), chest=(-8, 0, 0), head=(6, 0, 0))
    c.key(6, grip=0)
    c.key(21, "inout", grip=1)
    c.key(9, right=((0.6, 0.3, -1.4), (0.0, 0.98, 0.15)))
    c.key(15, right=((0.5, 0.6, -1.5), (-0.1, 0.99, 0.0)))
    c.key(20, "out", hips=(0.0, -1.0, 0.1, -8, 10, 0), chest=(-12, 6, 0), head=(-18, 0, 0), right=((0.45, 0.75, -1.5), (-0.14, 0.98, -0.1)))
    c.mark("windup", 20)
    c.key(33, "linear", hips=(0.0, -1.1, 0.16, -10, 16, 0), chest=(-20, 10, 0), head=(-32, 0, 0), right=((0.45, 0.75, -1.55), (-0.14, 0.98, -0.06)))
    c.key(3, right_foot=HOME_R, left_foot=HOME_L)
    c.key(14, right_foot=ball(0.65, 0.75, -10, 48), left_foot=ball(-0.75, -1.25, 4))
    c.key(33, right_foot=ball(0.65, 0.75, -10, 50), left_foot=ball(-0.75, -1.25, 4))
    c.cut(33, 42, 52,
          [((0.45, 0.75, -1.55), (-0.14, 0.98, -0.06)), ((0.4, 0.8, -1.55), (0.08, 0.55, -0.83)), ((0.9, 0.5, -1.4), (0.5, -0.05, -0.86)), ((1.6, 0.9, -0.8), (0.95, 0.2, -0.2))],
          ((2.0, 1.35, 0.15), (0.86, 0.48, 0.18)),
          [((2.0, 1.75, 0.45), (0.6, 0.68, 0.45)), ((2.0, 1.7, 0.5), (0.42, 0.66, 0.65))], power=1.8, even=6)
    c.mark("trail_on", 36)
    c.key(35, grip=1)
    c.key(41, "inout", grip=0)
    c.key(33, left=((-0.9, 0.2, -1.2), (0, 0.4, -0.9), FREE))
    c.key(46, "in", left=((-3.1, 2.3, 0.3), (-0.8, 0.6, 0.05), FREE))
    c.key(36, "inout", hips=(0.0, -1.3, 0.1, -12, 14, 0))
    c.key(40, "in", hips=(0.0, -0.15, -0.1, 4, 0, 0))
    c.key(42, "linear", hips=(0.0, 0.95, -0.15, 5, -2, 0))
    c.key(42, "in", chest=(28, -2, 0), head=(26, 0, 0))
    c.key(52, "out", hips=(0.0, 1.55, -0.1, 7, -4, 0), chest=(32, -3, 0), head=(32, 0, 0), left=((-3.15, 2.2, 0.45), (-0.8, 0.58, 0.1), FREE))
    c.key(36, left_foot=ball(-0.75, -1.25, 4))
    c.key(40, right_foot=ball(0.65, 0.75, -10, 50), left_foot=ball(-0.75, -1.25, 4, 45))
    c.key(46, left_foot=ball(-0.55, -0.8, 0, 0, 1.4), right_foot=ball(0.6, 1.1, -10, 0, 0.7))
    c.key(54, left_foot=ball(-0.55, -0.4, 0, 0, 2.3), right_foot=ball(0.6, 1.3, -10, 0, 1.4))
    c.mark("trail_off", 54)
    c.key(66, "linear", hips=(0.0, 1.35, 0.05, 9, -8, 0), chest=(22, -6, 0), head=(24, 0, 0),
          right=((2.0, 1.2, 0.1), (0.78, 0.36, 0.5)), left=((-2.85, 1.65, 0.6), (-0.8, 0.55, -0.1), FREE))
    c.key(66, left_foot=ball(-0.55, -0.7, 0, 0, 2.0), right_foot=ball(0.6, 1.35, -10, 0, 1.35))
    c.mark("recover", 66)
    c.key(77, "in", hips=(0.0, -0.3, 0.0, 0, -8, 0), right=((1.9, 0.6, -0.1), (0.8, 0.05, 0.55)), left=((-2.1, 0.55, 0.35), (-0.6, 0.35, -0.6), FREE))
    c.key(77, left_foot=ball(-0.6, -0.9, 0), right_foot=ball(0.754, 0.014, -15))
    c.mark("land", 77)
    c.key(85, "out", hips=(0.0, -1.2, -0.05, -8, -10, 0), chest=(-10, 0, 0), head=(4, 0, 0), right=((1.75, 0.4, -0.6), (0.7, 0.25, 0.65)),
          left=((-1.95, 0.0, -0.4), (0, 0, -1), FREE))
    c.key(102, hips=(0.0, -0.35, 0.0, -1, -12, 0), chest=(-2, 2, 1), right=((1.35, 0.15, -0.75), (0.35, 0.6, 0.65)), left=((-1.5, -0.6, -0.25), (0, -0.2, -1), FREE))
    c.guard(122, "inout")
    return c.hurry(86, 0.76)


def c_():
    """Cinderfall: off the ground, once round with the blade as a wheel, still for a breath, then straight down through the floor."""
    c = Blade("c", 132)
    c.guard(0)
    c.key(4, "out", hips=(0.05, -0.6, 0.1, -6, -20, 0), chest=(-8, -10, 0))
    c.key(2, grip=0)
    c.key(11, "inout", grip=1)
    c.key(12, "out", hips=(0.1, -1.3, 0.25, -16, -26, 2), chest=(-18, -18, 2), head=(-10, 6, 0), right=((1.0, 0.35, -0.45), (0.5, 0.1, 0.85)))
    c.key(14, "linear", hips=(0.1, -1.36, 0.25, -17, -27, 2), chest=(-20, -20, 2), right=((1.0, 0.3, -0.35), (0.45, -0.05, 0.9)))
    c.mark("windup", 12)
    c.key(15, right_foot=HOME_R, left_foot=HOME_L)
    c.key(20, right_foot=ball(0.754, 0.014, -15, 45), left_foot=ball(-0.6, -0.9, 0, 45))
    c.key(18, "linear", hips=(0.04, -0.62, 0.1, -13, -18, 1), right=((0.85, 0.75, -1.1), (0.6, 0.55, 0.5)))
    c.key(20, "linear", hips=(0.0, 0.1, 0.0, -10, -10, 0), chest=(8, -6, 0), head=(0, 0, 0))
    c.mark("leap", 20)
    # the wheel is one hand's work, the other tucks in
    c.key(16, grip=1, left=((-1.2, -0.2, -1.0), (0.1, 0.1, -1), FREE))
    c.key(24, "inout", grip=0)
    c.key(38, grip=0, left=((-1.1, 0.0, -1.1), (0.1, 0.2, -1), FREE))
    c.key(22, "linear", hips=(0.0, 1.6, 0.0, -14, -5, 0))
    c.key(23, right=((0.6, 1.5, -0.9), (0.1, 0.95, 0.1), (-0.95, 0.1, -0.2), "hips"))
    c.key(25, "linear", hips=(0.0, 4.9, 0.0, -34, 0, 0), chest=(-8, 0, 0))
    c.key(20, "linear", ride=0)
    c.key(22, "linear", ride=1)
    c.key(22, right_foot=ball(0.72, 0.1, -12, 50, 0.02), left_foot=ball(-0.58, -0.7, 0, 50, 0.02))
    c.key(26, right_foot=ball(0.5, 0.1, -5, 0, 0.7), left_foot=ball(-0.5, -0.9, 0, 0, 1.1))
    c.key(27, right=((0.6, 1.2, -1.6), (0.0, 0.45, -0.9), (-0.95, 0.1, -0.2), "hips"))
    c.key(31, right=((0.65, 0.7, -1.1), (0.0, 0.35, -0.95), (-0.95, 0.1, -0.2), "hips"))
    c.key(31, "linear", hips=(0.0, 5.9, 0.0, -125, 0, 0), chest=(-6, 0, 0),
          right_foot=ball(0.5, -0.6, 0, 0, 1.3), left_foot=ball(-0.5, -0.8, 0, 0, 1.5))
    c.key(36, "linear", hips=(0.0, 5.9, 0.0, -270, 0, 0), chest=(-6, 0, 0), right=((0.65, 1.05, -1.65), (0.0, 0.1, -1), (-0.95, 0.1, -0.2), "hips"),
          right_foot=ball(0.5, -0.5, 0, 0, 1.2), left_foot=ball(-0.5, -0.8, 0, 0, 1.45))
    c.key(43, "out", hips=(0.0, 5.8, 0.0, -350, 0, 0), chest=(10, 0, 0), head=(-4, 0, 0), right=((0.7, 1.4, -1.4), (0.0, -0.9, -0.42), (-0.95, 0.1, -0.2), "hips"),
          right_foot=ball(0.55, 0.75, -10, 0, 0.7), left_foot=ball(-0.5, -0.6, 0, 0, 1.4))
    c.mark("apex", 43)
    c.key(52, "linear", hips=(0.0, 5.95, 0.0, -347, 0, 0), chest=(14, 6, 0), head=(-10, 0, 0), right=((1.3, 1.85, -1.3), (0.12, -0.98, -0.14), (-0.95, 0.1, -0.2), "hips"),
          right_foot=ball(0.55, 0.85, -10, 0, 0.85), left_foot=ball(-0.5, -0.65, 0, 0, 1.6))
    c.mark("trail_on", 52)
    for f, high, lean, turn in ((54, 5.7, -354, 0), (55, 5.1, -358, 1), (56, 4.0, -362, 3), (57, 2.2, -366, 5), (58, -0.5, -370, 8)):
        c.key(f, "linear", hips=(-0.025 * turn, high, -0.025 * turn, lean, turn, 0))
    c.key(59, "linear", hips=(-0.24, -0.85, -0.28, -370, 10, 0))
    c.key(57, "linear", ride=1)
    c.key(57, right_foot=ball(0.6, 0.45, -10, 30, 0.12), left_foot=ball(-0.66, -0.95, 3, 0, 0.14))
    c.key(58, "linear", right_foot=ball(0.63, 0.72, -10, 40, 0), left_foot=ball(-0.7, -1.3, 4), ride=0)
    c.key(57, "linear", chest=(-26, 6, 0))
    c.hit(58, {"right": "strike", "*": "in"}, chest=(-40, 7, 0), head=(10, 0, 0), right=((1.75, 1.35, -1.6), (0.26, -0.96, -0.1), (-0.95, 0.1, -0.2)))
    c.key(54, "inout", chest=(0, 6, 0), right=((1.35, 1.75, -1.45), (0.2, -0.97, -0.1), (-0.95, 0.1, -0.2)))
    # the free hand takes aim at the ground, then is thrown back by the blow; the blade stands where the camera sees it
    c.key(46, "inout", left=((-1.5, -0.55, -1.75), (-0.1, -0.6, -0.8), FREE))
    c.key(54, "linear", left=((-1.5, -0.65, -1.75), (-0.1, -0.65, -0.75), FREE))
    c.key(58, "in", left=((-1.95, 0.1, 0.6), (-0.4, 0.0, -1), FREE))
    c.key(64, "out", left=((-1.95, 0.35, 0.85), (-0.3, -0.1, -1), FREE))
    c.key(84, left=((-1.75, -0.45, 0.35), (-0.25, -0.15, -1), FREE))
    c.key(92, left=HIP)
    c.bury(20, 104)
    c.key(63, "out", hips=(-0.25, -1.15, -0.32, -370, 12, 0), chest=(-46, 8, 0), head=(-6, 0, 0), right=((1.8, 1.4, -1.6), (0.26, -0.96, -0.12), (-0.95, 0.1, -0.2)))
    c.key(68, "inout", hips=(-0.25, -0.94, -0.33, -370, 12, 0), chest=(-35, 8, 0), head=(-2, 0, 0))
    c.key(76, "inout", hips=(-0.26, -1.14, -0.34, -371, 12, 0), chest=(-40, 9, 0), head=(4, 0, 0))
    c.mark("trail_off", 62)
    c.key(84, "linear", hips=(-0.26, -1.1, -0.34, -372, 12, 0), chest=(-32, 9, 0), head=(14, 0, 0), right=((1.8, 1.42, -1.58), (0.26, -0.96, -0.12), (-0.95, 0.1, -0.2)),
          left_foot=ball(-0.7, -1.3, 4), right_foot=ball(0.63, 0.72, -10, 45))
    c.mark("recover", 84)
    # out along its own line before it swings up
    c.key(94, right=((1.5, 2.0, -1.35), (0.18, -0.97, -0.15), (-0.95, 0.1, -0.2)))
    c.key(100, hips=(0.0, -0.45, 0.0, -362, -6, 0), chest=(4, -6, 0), head=(0, 0, 0), right=((0.9, 1.0, -1.5), (0.05, -0.6, -0.8)))
    c.key(98, right_foot=HOME_R)
    c.key(100, left_foot=ball(-0.7, -1.3, 4))
    c.key(116, left_foot=HOME_L)
    c.key(116, hips=(0.0, -0.3, 0.05, -360, -12, 0), chest=(2, 0, 1), right=((1.3, 0.6, -1.25), (0.3, 0.75, -0.6)))
    c.guard(132, "inout", hips=(*HOME[:3], HOME[3] - 360, *HOME[4:]))
    return c.retime((14, 10), (43, 39), (52, 42), (58, 48), (84, 72), (132, 116))


def x():
    """Falling Sun: a rising turn lifts him off the ground, the blade lights a sun and drags it down with him."""
    c = Blade("x", 230)
    c.guard(0)
    c.key(4, "out", hips=(0.1, -0.6, 0.15, -3, -30, 2), chest=(-4, -20, 2))
    c.key(2, grip=0)
    c.key(13, "inout", grip=1)
    c.key(8, "out", right=((1.35, 0.35, -0.1), (0.6, 0.25, 0.75)))
    c.key(16, "out", hips=(0.2, -1.5, 0.3, -8, -58, 5), chest=(-10, -52, 4), head=(0, 22, -4), right=((1.3, 0.95, 0.35), (0.5, 0.36, 0.79)))
    c.key(24, "linear", hips=(0.2, -1.6, 0.32, -9, -62, 5), chest=(-11, -58, 4))
    c.mark("windup", 16)
    c.key(3, right_foot=HOME_R, left_foot=HOME_L)
    c.key(13, right_foot=ball(1.05, 0.7, -50))
    # one turn with the blade climbing round him in a spiral
    for f in range(24, 57):
        t = (f - 24) / 32
        a = -150 + 392 * t ** 1.5 * (1.35 - 0.35 * t * t)
        heading = -120 + 475 * t ** 1.5
        twist = -58 + 68 * _smooth(t * 1.4)
        rise = _smooth(((f - 24) / 26 - 0.15) / 0.85)
        roll = _smooth((f - 46) / 10)
        if f > 24:
            c.key(f, "linear", pin=True, chest=(-11 + 13 * t, twist, 4 - 4 * t),
                  hips=(0.2 - 0.2 * t, -1.6 + 3.82 * rise, 0.32 - 0.32 * t, -9 + 11 * t, heading - twist, 5 - 5 * t))
        up = -0.42 * t + 0.44 * (1 - _smooth(t * 1.85)) + 0.2 * sin(3.1416 * t)
        flat, r, h = (1 - up * up) ** 0.5, radians(a), radians(heading + max(-60, min(60, a - heading)) * 0.6)
        c.key(f, "linear", pin=True, right=((-sin(h) * 1.2, 0.95 - 0.6 * _smooth(t * 1.8), -cos(h) * 1.2), (-sin(r) * flat, up, -cos(r) * flat), (-cos(r) * (1 - roll) + 0.55 * roll, 0.45 * roll, sin(r) * (1 - roll) - 0.7 * roll)))
    c.mark("trail_on", 28)
    c.key(24, grip=1, left=HIP)
    c.key(31, "inout", grip=0)
    c.key(36, left=((-2.2, 0.25, -0.1), (-0.3, 0.1, -1), FREE))
    c.key(48, left=((-2.15, 0.35, 0.0), (-0.3, 0.1, -1), FREE))
    c.key(58, "out", left=((-0.9, 0.3, -1.5), (0, 0.4, -0.9), FREE))
    c.key(24, "inout", gaze=1)
    c.key(32, "inout", gaze=0, head=(0, 20, 0))
    c.key(42, "inout", gaze=0, head=(0, 20, 0))
    c.key(56, "inout", gaze=1, head=(0, 0, 0))
    c.key(24, right_foot=ball(1.05, 0.7, -50), left_foot=HOME_L)
    c.key(28, "linear", right_foot=ball(1.05, 0.7, -50, 30), left_foot=ball(-0.6, -0.9, 14, 30))
    c.key(32, "linear", right_foot=ball(0.8, 0.5, -20, 0, 0.6), left_foot=ball(-0.55, -0.6, 10, 0, 0.6), ride=0)
    c.key(37, "linear", ride=1)
    c.key(38, right_foot=ball(0.55, 0.3, -10, 0, 0.75), left_foot=ball(-0.5, -0.3, 0, 0, 0.7))
    # drawn in, then the blade goes up into the sky and lights it
    c.key(60, "out", hips=(0.0, 2.0, 0.0, -10, 336, 4), chest=(-18, -30, 4), head=(4, 14, 0),
          right_foot=ball(0.5, -0.5, -10, 0, 1.3), left_foot=ball(-0.5, -0.9, 0, 0, 1.5))
    c.cut(56, 67, 72,
          [((0.85, 0.35, -0.85), (0.8, -0.42, 0.43)), ((1.5, 0.5, -0.4), (0.98, 0.05, -0.2)), ((1.1, 1.2, -1.0), (0.62, 0.72, -0.4))],
          ((0.85, 1.95, -0.1), (0.05, 0.99, 0.02)), [((0.8, 2.0, 0.05), (-0.06, 0.98, 0.16))], power=5.5, lead=0.62)
    c.key(65, "in", hips=(0.0, 2.6, 0.0, 6, 358, 0))
    c.key(67, "in", chest=(18, 2, 0), head=(18, 0, 0))
    c.key(68, "in", left=((-2.2, 0.3, -0.7), (-0.1, 0.9, -0.5), FREE))
    c.key(67, right_foot=ball(0.5, 0.45, -10, 0, 0.35), left_foot=ball(-0.5, -0.95, 0, 0, 1.3))
    c.key(75, "out", hips=(0.0, 3.4, 0.0, 13, 366, 0), chest=(25, 4, 0), head=(24, 0, 0), left=((-2.3, 0.55, -0.6), (-0.1, 0.9, -0.4), FREE),
          right_foot=ball(0.5, 0.75, -10, 0, 0.6), left_foot=ball(-0.5, -1.0, 0, 0, 1.6))
    c.key(98, "linear", hips=(0.0, 4.05, 0.0, 19, 354, 0), chest=(34, -4, 0), head=(26, 0, 0), left=((-2.25, 0.75, -0.65), (-0.1, 0.9, -0.4), FREE),
          right=((0.85, 1.95, 0.0), (0.0, 0.99, 0.08)), right_foot=ball(0.5, 0.7, -10, 0, 0.5), left_foot=ball(-0.5, -1.0, 0, 0, 1.45))
    # the other hand takes hold and the whole weight hangs behind the head
    c.key(98, grip=0)
    c.key(110, "inout", grip=1)
    c.key(118, "inout", hips=(0.0, 4.0, 0.3, 20, 348, 0), chest=(28, -8, 0), head=(-8, 4, 0), right=((0.15, 1.34, -0.7), (0.26, 0.1, 0.95)),
          right_foot=ball(0.55, 0.8, -10, 0, 0.8), left_foot=ball(-0.5, -0.9, 0, 0, 1.9))
    c.mark("fall", 112)
    c.key(126, "linear", hips=(0.0, 4.1, 0.36, 23, 345, 0), chest=(31, -10, 0), head=(-10, 5, 0))
    c.cut(126, 138, 146,
          [((0.38, 1.58, -0.4), (0.38, -0.12, 0.92)), ((0.6, 1.95, -0.4), (0.2, 0.87, 0.45)), ((1.0, 1.5, -1.4), (0.24, 0.77, -0.59))],
          ((1.65, 0.3, -2.4), (0.34, -0.55, -0.76)),
          [((1.65, 0.5, -2.4), (0.34, -0.45, -0.82)), ((1.65, 0.3, -2.4), (0.34, -0.55, -0.76))], power=2.4, mark=False)
    c.key(137, "in", hips=(0.0, 0.2, -0.3, -10, 354, 0))
    c.key(138, "linear", hips=(-0.15, -0.8, -0.45, -14, 351, 1))
    c.key(138, "in", chest=(-29, -14, -8), head=(6, 0, 0))
    c.key(139, "linear", hips=(-0.16, -1.15, -0.38, -13, 350, 1))
    c.key(126, right_foot=ball(0.55, 0.85, -10, 0, 0.9), left_foot=ball(-0.5, -0.9, 0, 0, 2.0))
    c.key(136, "linear", ride=1)
    c.key(136, right_foot=ball(0.65, 0.6, -18, 30, 0.1), left_foot=ball(-0.66, -1.2, 5, 0, 0.12))
    c.key(137, "linear", ride=0)
    c.key(137, "linear", right_foot=ball(0.8, 0.7, -20, 38, 0.12), left_foot=ball(-0.7, -1.38, 6))
    c.mark("hit2", 138)
    c.key(133, grip=1)
    c.key(139, "inout", grip=0)
    c.key(140, left=((-0.6, 0.3, -1.3), (0, -0.3, -0.9), FREE))
    c.key(146, "out", hips=(-0.15, -1.25, -0.45, -17, 349, 0), chest=(-29, -17, -6), head=(-6, 6, 0), left=((-0.8, -1.2, -1.45), (-0.1, -0.3, -0.95)))
    # the blow comes back up through him, then he breathes over the sword
    c.key(152, "inout", hips=(-0.15, -1.08, -0.45, -14, 349, 0), chest=(-22, -17, -5), head=(-2, 6, 0))
    c.key(163, "inout", hips=(-0.15, -1.27, -0.48, -18, 348, 0), chest=(-27, -18, -5), head=(-10, 6, 0))
    c.mark("trail_off", 146)
    c.key(172, "linear", hips=(-0.15, -1.22, -0.48, -20, 347, 0), chest=(-20, -18, -4), head=(-4, 6, 0), left=((-0.8, -1.2, -1.42), (-0.1, -0.3, -0.95)),
          right=((1.65, 0.3, -2.4), (0.34, -0.55, -0.76)), right_foot=ball(0.8, 0.7, -20, 38, 0.12), left_foot=ball(-0.7, -1.38, 6))
    c.mark("recover", 172)
    c.key(196, hips=(0.0, -0.4, -0.1, -2, 349, 0), chest=(4, -6, 2), head=(0, 0, 0), left=((-1.5, -0.4, -0.4), (-0.1, -0.2, -1)),
          right=((1.45, 0.2, -0.55), (0.75, 0.35, 0.5)))
    c.key(190, right_foot=HOME_R)
    c.key(192, left_foot=ball(-0.7, -1.38, 6))
    c.key(210, left_foot=HOME_L)
    c.guard(230, "inout", turns=1, right_foot=HOME_R, left_foot=HOME_L)
    return c.hurry(172, 0.8)


CLIPS = [m1_1, m1_2, m1_3, m1_4, m1_5, q, e, r, c_, x]
