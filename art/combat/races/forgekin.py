"""The clips of the forgekin race. How to write one: docs/combat/AUTHORING.md.

A war hammer is dropped, not swung: it falls, it bounces, and what comes back out of the ground is the next wind-up.
Between the blows the free hand works the machine in it: racks the haft, pulls a cord, throws a lever, hauls on a chain.
Maul is the two-handed Clip of cindren.py fitted to a hammer, whose head must stay out of floor and body.
"""
from math import atan2, cos, radians, sin

import clip as C
import rigmath as R
from clip import Clip, _sample

WEAPON = "hammer"
# the same numbers as stance.ready in Data/Kits/forgekin.luau, change both together
C.GUARDS["forgekin:hammer"] = {
    "hips": [0.08, -0.34, 0.1, 3, -24, 3], "chest": [3, 6, 4], "grip": 0,
    "right": [[1.4, 0.2, -0.85], [0.52, 0.66, 0.54]], "left": [[-1.6, -0.62, -0.35], [0.45, -0.45, -0.77]],
    "right_foot": [0.95, 0.55, 0, -40], "left_foot": [-0.8, -0.55, 0, 12]}
FAR = 4.75                                           # from the hand to the end of the head
MID = 3.95                                           # to the middle of the head
FLOOR = R.FLOOR + 0.14
FACE = 1.35                                          # from the haft to the face that strikes, the spike bites a little deeper
ARM = 1.566                                          # shoulder joint to wrist at full stretch, a little short of straight
# corners of the head, seen from the hand: -y is the side the knuckles push
HEAD = [(x, y, -d) for d in (3.4, 4.5) for x in (-0.6, 0.6) for y in (-0.65, 1.2)] + [(0, -FACE, -MID), (0, 0, -FAR)]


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
    """The pose with its chest turned and its hammer moved by u: chest yaw, hand x y z, haft sideways, haft up and down."""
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
BUTT = C.butt(WEAPON)
LEGS = ("RightUpperLeg", "LeftUpperLeg", "RightLowerLeg", "LeftLowerLeg")


def lowest(hand):
    """The lowest corner of the hammer head: the block, and the spike on the side the knuckles push."""
    return min(hand.point(q)[1] for q in HEAD)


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
    for d, margin in ((0, 0.4), (0.7, 0.15), (1.1, 0.15), (1.45, 0.15), (BUTT, 0.12), (-0.9, 0.25), (-1.6, 0.25), (-2.4, 0.2), (-3.1, 0.3), (-3.95, 0.75)):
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
    low = R.FLOOR + 0.1 - lowest(hand)
    return bad + (20 * low * low if low > 0 and not deep else 0)


class Maul(Clip):
    """A Clip where
    - a hand is placed as if the hips stood at home, so it sinks, leaps and lunges with them (turning stays absolute);
    - cut() draws a stroke as one smooth curve of the tip with the speed of the tip written down, edge first;
    - the hands give way when a grip cannot be reached, so both stay on the haft;
    - the head stays on the floor instead of in it, and lies on it between two frames of lies();
    - feet pivot on the ball, travel only while they are up, and lift the heel when the leg is too short;
    - elbows and knees point where a turning arm or leg carries them, so they never flip over."""

    def __init__(self, name, length):
        super().__init__(name, WEAPON, length)
        self.deep, self.rolls, self.room = [], [], None
        self.down, self.tilts = [], {}
        self.heels, self.rise = True, None

    def lies(self, a, b):
        """The head really touches the floor from frame a to b: what reach and room took away is given back by the haft."""
        self.down.append((a, b))
        return self

    def _touch(self, hand, frame):
        for a, b in self.down:
            near = max(a - frame, frame - b, 0)
            if near >= 5:
                continue
            if near == 0:
                tilt = 0.0
                for _ in range(6):
                    tilt += max(-0.2, min(0.2, (lowest(self._tip(hand, tilt)) - R.FLOOR - 0.02) / MID))
                if frame == a or frame == b:
                    self.tilts[a, b, frame == b] = tilt
                return self._tip(hand, tilt)
            late = frame > b
            if (a, b, late) not in self.tilts:
                self.sample(b if late else a)
            # the tilt fades in over the last frames of the fall and out over the first of the bounce
            return self._clear(hand, self.tilts[a, b, late] * (1 - near / 5) ** 2)
        return hand

    def _clear(self, hand, angle):
        out = self._tip(hand, angle)
        for _ in range(4):
            low = R.FLOOR + 0.02 - lowest(out)
            if low <= 0:
                break
            angle -= low / MID
            out = self._tip(hand, angle)
        return out

    @staticmethod
    def _tip(hand, angle):
        aim = R.mul(hand.z, -1)
        flat = (aim[0] ** 2 + aim[2] ** 2) ** 0.5
        if flat < 0.3:
            return hand
        side = (-aim[2] / flat, 0, aim[0] / flat)
        turned = [R.add(R.mul(v, cos(angle)), R.add(R.mul(R.cross(side, v), -sin(angle)), R.mul(side, R.dot(side, v) * (1 - cos(angle)))))
                  for v in (hand.x, hand.y, hand.z)]
        return R.CF(hand.p, *turned)

    def cut(self, start, hit, end, before, at, after, power=2.4, settle=2.6, mark=True, lead=0.0):
        """before, at and after are (where the hand is, where the blade points). The tip gains speed all the way to `at`
        on frame hit, then runs out through after until frame end. lead is
        the share of the way it covers at an even pace, for a blade that is already moving."""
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
        # a blow on the floor has to land on the face, whichever way the arm would like to turn it
        face = at[2] if len(at) > 2 else None
        push = R.mul(place(0)[2], side)
        if face:
            # carried along the stroke without rolling, then the roll that is missing at the end is shared out evenly
            def carry(way):
                out = [R.mul(place(0)[2], way)]
                for f in range(start + 1, hit + 1):
                    old, new = (place(gone((g - start) / (hit - start)))[1] for g in (f - 1, f))
                    out.append(_carried(old, out[-1], new))
                end_aim = place(mid)[1]
                want = R.unit(R.sub(face, R.mul(end_aim, R.dot(face, end_aim))))
                have = R.unit(R.sub(out[-1], R.mul(end_aim, R.dot(out[-1], end_aim))))
                return out, atan2(R.dot(R.cross(have, want), end_aim), R.dot(have, want))
            carried, missing = min((carry(way) for way in (1, -1)), key=lambda c: abs(c[1]))
            push = carried[0]
        first = push
        for f in range(start, end + 1):
            length = gone((f - start) / (hit - start)) if f <= hit else \
                mid + (run[-1] - mid) * (1 - (1 - (f - hit) / (end - hit)) ** settle)
            p, a, edge = place(length)
            if f <= hit:
                push = R.mul(edge, side)
                if face:
                    v, t = carried[f - start], missing * _smooth((f - start) / (hit - start))
                    push = R.add(R.mul(v, cos(t)), R.mul(R.cross(a, v), sin(t)))
            elif face:
                push = face
            elif R.dot(edge, push) > 0.5:
                push = R.unit(R.add(push, edge))
            self.key(f, "linear", pin=True, right=(p, a, push))
        self.rolls.append((start, first, end, push))
        if mark:
            self.mark(f"hit{1 + sum(1 for m in self.marks if m.startswith('hit'))}", hit)
        return self

    def guard(self, frame, ease=None, turns=0, **changes):
        # the guard is where the game holds the hammer, not where the hips take it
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
        self.room, self.tilts = None, {}
        kept = self.tracks
        hips = self._track("hips")
        self.tracks = dict(kept)
        for name in ("right", "left"):
            keys = []
            for frame, value, *rest in kept[name]:
                if not isinstance(value, R.CF) and not isinstance(value[-1], str):
                    if name == "right" and len(value) == 2:
                        # before and after a stroke the hand keeps the turn it needs for it, or the head would roll over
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
        """How much the chest turns and the hammer gives way so that haft, hands and head do not go through each other.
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
                self.tilts = {}
        # lifted heels may have lifted the hands as well, the head goes back to the floor
        poses = C.lift_heels([self.sample(f) for f in range(self.length + 1)])
        self.tilts = {}
        for inside in (True, False):
            for f, pose in enumerate(poses):
                if any(a <= f <= b for a, b in self.down) == inside:
                    pose["right"] = self._touch(pose["right"], f)
        self.tilts = {}
        sides, frames, misses = {}, [], []
        for pose in poses:
            miss = {}
            frames.append(R.solve(pose, sides, miss))
            misses.append(miss)
        return frames, misses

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
        pose["right"] = self._touch(self._hold(pose["right"], pose, upper, frame), frame)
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
            low = R.FLOOR + 0.05 - lowest(hand)
            if low > 0 and not free:
                # the head tips up around the hand until it lies on the ground
                aim = R.mul(hand.z, -1)
                hand = R.grasp(hand.p, R.add(aim, (0, min(0.4, low / 4), 0)), R.mul(hand.y, -1))
            hand = self._near(hand, upper, "Right")
            if pose["grip"] > 0:
                held = self._second(hand, pose["grip_at"])
                away = R.sub(held.point(R.c1("LeftWrist")), upper.point(R.c0("LeftShoulder")))
                far, most = R.size(away), ARM + 1.6 * (1 - pose["grip"])
                if far > most:
                    hand = hand.at(R.sub(hand.p, R.mul(away, 1 - most / far)))
        return hand if free else hand.at(R.add(hand.p, (0, max(0, R.FLOOR - lowest(hand)), 0)))


FREE = "chest"                                       # a loose hand rides along with the chest
BELT = ((-1.55, -0.7, -0.3), (0.4, -0.5, -0.77), FREE)
BACK = ((-1.8, -0.3, 0.45), (-0.25, -0.15, -1), FREE)
WIDE = ((-2.3, 0.45, 0.1), (-0.3, 0.2, -0.9), FREE)
DOWN = (0, -1, 0)


def on_floor(x, z, aim, hips, up=0.0):
    """The hand, told from the hips, when the face of the hammer lies on the floor at x, z and the haft points along aim.
    The flat face is on the back of the hand, the spike on the side of the knuckles."""
    a = R.unit(aim)
    face = R.unit(R.sub(DOWN, R.mul(a, R.dot(DOWN, a))))
    hand = R.sub(R.sub((x, R.FLOOR + up, z), R.mul(a, MID)), R.mul(face, FACE))
    return R.sub(hand, hips[:3]), a, R.mul(face, -1)


def m1_1():
    """Anvil: tipped off the shoulder, dropped on the floor in front, and it comes straight back up."""
    c = Maul("m1_1", 94)
    c.guard(0)
    c.key(4, "out", hips=(0.12, -0.5, 0.25, 6, -36, 4), chest=(10, -18, 5))
    c.key(13, "inout", grip=1)
    c.key(8, "out", right=((1.2, 0.85, -0.4), (0.42, 0.72, 0.55)))
    c.key(15, "out", hips=(0.22, -0.55, 0.45, 9, -46, 4), chest=(16, -30, 8), head=(-4, 8, -4),
          right=((1.0, 1.2, -0.05), (0.42, 0.42, 0.8)))
    c.mark("windup", 15)
    c.key(25, "linear", hips=(0.26, -0.62, 0.52, 11, -50, 4), chest=(19, -34, 9), head=(-6, 10, -5))
    c.key(3, right_foot=HOME_R, left_foot=HOME_L)
    c.key(12, right_foot=HOME_R)
    c.key(18, left_foot=HOME_L)
    c.key(30, left_foot=ball(-1.05, -1.65, 14))
    c.mark("step", 30)
    low = (-0.45, -1.2, -0.55)
    down = on_floor(3.95, -3.85, (0.62, -0.2, -0.76), low)
    c.lies(36, 38)
    c.cut(25, 36, 38,
          [((1.0, 1.25, 0.05), (0.42, 0.2, 0.88)), ((1.0, 1.55, -0.45), (0.4, 0.9, 0.15)), ((1.45, 0.9, -1.1), (0.36, 0.5, -0.79))],
          down, [(R.add(down[0], (0, 0.02, 0)), down[1])], power=2.5)
    c.mark("trail_on", 29)
    c.key(35, "in", hips=(-0.42, -1.05, -0.5, -9, 4, 6))
    c.key(36, "in", chest=(-20, 12, 8), head=(8, 0, -6))
    c.key(39, "out", hips=(*low, -12, 10, 8), chest=(-24, 18, 10))
    c.key(25, grip=1, left=((-1.3, 0.2, -1.0), (0, 0, -1), FREE))
    c.key(31, "inout", grip=0)
    c.key(40, "out", left=((-2.0, 0.75, 0.75), (-0.4, 0.3, -0.8), FREE))
    c.key(60, left=((-2.0, 0.0, 0.2), (-0.3, 0.0, -0.9), FREE))
    c.key(33, right_foot=HOME_R)
    c.key(38, right_foot=ball(0.75, 0.75, -30, 50))
    c.mark("trail_off", 38)
    # the floor gives it back: the head flies up, the arms follow, the body is the last to come along
    c.key(44, "out", right=((1.6, 0.3, -1.3), (0.28, 0.42, -0.86)))
    c.key(42, "linear", hips=(-0.46, -1.22, -0.55, -12, 11, 8), chest=(-23, 18, 10))
    c.key(49, "out", hips=(-0.4, -0.8, -0.42, -1, 10, 3), chest=(-3, 14, 3), head=(0, 0, 0))
    c.key(52, right=((0.95, 0.8, -1.45), (-0.1, 0.84, -0.53)))
    c.key(60, hips=(-0.2, -0.62, -0.28, 2, 18, -3), chest=(4, 22, -5), right=((0.3, 0.8, -1.4), (-0.5, 0.82, -0.28)))
    c.mark("recover", 60)
    c.key(74, hips=(0.0, -0.35, -0.05, 2, -8, 1), chest=(4, 6, 1), right=((0.8, 0.75, -1.3), (0.15, 0.97, -0.05)))
    c.key(62, right_foot=ball(0.75, 0.75, -30, 50))
    c.key(70, right_foot=HOME_R, left_foot=ball(-1.05, -1.65, 14))
    c.key(82, left_foot=HOME_L)
    c.key(74, left=BELT)
    c.guard(94, "inout")
    return c


def whirl(c, first, hit, last, azimuth, lead, height, hips, chest, out=1.35, near=0.5, way=1):
    """The hammer flies round him at arm's length. azimuth(f) is where it points, in degrees to the left of ahead; lead(f)
    how far the body is ahead of it; way is 1 to the left and -1 to the right; height(f) = (hand, rise of the haft); hips(f) = (x, y, z, pitch, roll)."""
    for f in range(first, last + 1):
        a, turn = azimuth(f), lead(f)
        x, y, z, pitch, roll = hips(f)
        twist, bend = chest(f)
        c.key(f, "linear", pin=True, hips=(x, y, z, pitch, a + turn - twist, roll), chest=(bend, twist, 0))
        hand, up = height(f)
        flat, r, h = (1 - up * up) ** 0.5, radians(a), radians(a + turn * 0.6)
        c.key(f, "linear", pin=True, right=((-sin(h) * out + cos(h) * near, hand, -cos(h) * out - sin(h) * near),
                                            (-sin(r) * flat, up, -cos(r) * flat), (-cos(r) * way, 0, sin(r) * way)))


def m1_2():
    """Ricochet: what bounced off the floor is led round the left shoulder and let out flat to the right."""
    c = Maul("m1_2", 90)
    c.start_from(m1_1(), 60)
    c.key(6, "out", hips=(-0.2, -0.75, 0.0, 0, 42, -5), chest=(-2, 34, -6), head=(0, -8, 3))
    c.key(1, grip=0)
    # palm up on the way to the haft, or the wrist snaps round as it closes
    c.key(5, left=((-1.3, 0.5, -0.9), (-0.1, 0.75, -0.6), (-0.3, -0.6, -0.7), FREE))
    c.key(14, "inout", grip=1)
    c.key(18, "linear", head=(0, -14, 4))
    c.mark("windup", 10)
    c.key(2, left_foot=ball(-1.05, -1.65, 14))
    c.key(12, left_foot=ball(-1.4, -0.7, 34))
    c.key(14, right_foot=ball(0.75, 0.75, -30, 50))
    c.key(25, right_foot=ball(1.05, -1.68, -14))
    c.mark("step", 25)

    def swing(f):
        # led round the shoulder, let go, and it only slows down once it is out on the right
        if f <= 18:
            return 92 + 20 * _smooth((f - 11) / 7)
        if f <= 29:
            return 112 - 150 * max(0, (f - 18) / 11) ** 3.3
        return -38 - 44 * (1 - (1 - (f - 29) / 11) ** 1.75)
    whirl(c, 11, 29, 40, swing,
          lambda f: -6 * _smooth((f - 18) / 4) - 12 * _smooth((f - 20) / 7) + 14 * _smooth((f - 30) / 8) + 30 * (_smooth((f - 21) / 8) - _smooth((f - 30) / 9)),
          lambda f: (0.95 - 0.55 * _smooth((f - 21) / 9) - 0.3 * _smooth((f - 30) / 10), 0.64 - 0.78 * _smooth((f - 20) / 9) - 0.28 * _smooth((f - 30) / 9)),
          lambda f: (-0.3 + 0.38 * _smooth((f - 18) / 10) + 0.17 * _smooth((f - 29) / 10), -0.9 - 0.12 * _smooth((f - 20) / 9), 0.15 - 0.85 * _smooth((f - 19) / 11),
                     -1 - 6 * _smooth((f - 20) / 9) + 3 * _smooth((f - 30) / 9), -7 + 13 * _smooth((f - 20) / 14)),
          lambda f: (44 - 54 * _smooth((f - 19) / 10) - 24 * _smooth((f - 29) / 9), -4 - 14 * _smooth((f - 20) / 9) + 18 * _smooth((f - 30) / 9)),
          out=1.55, near=0.75, way=-1)
    c.mark("hit1", 29)
    c.mark("trail_on", 22)
    c.key(29, "in", head=(2, 0, 0))
    c.key(39, "out", head=(0, 12, -4), left_foot=ball(-1.4, -0.7, 24, 40))
    c.key(31, grip=1, left=((-1.2, 0.2, -1.3), (0, 0, -1), FREE))
    c.key(37, "inout", grip=0)
    c.key(42, "out", left=WIDE)
    c.mark("trail_off", 39)
    c.key(54, "linear", hips=(0.28, -0.85, -0.62, -5, -34, 6), chest=(-4, -40, 10), head=(0, 14, -4),
          right=((1.7, -0.05, 0.1), (0.72, -0.36, 0.6)), right_foot=ball(1.05, -1.68, -14), left_foot=ball(-1.4, -0.7, 24, 40),
          left=((-2.1, 0.2, -0.2), (-0.2, 0.1, -0.95), FREE))
    c.mark("recover", 54)
    c.key(70, hips=(0.1, -0.45, -0.2, 0, -26, 3), chest=(2, -8, 5), right=((1.6, 0.15, -0.45), (0.85, 0.35, 0.4)), left=BELT)
    c.key(60, right_foot=ball(1.05, -1.68, -14))
    c.key(76, right_foot=HOME_R)
    c.key(68, left_foot=ball(-1.4, -0.7, 24, 10))
    c.key(82, left_foot=HOME_L)
    c.guard(90, "inout")
    return c


def m1_3():
    """Bellows: dragged low round the right side, scooped up through the front until the heels leave the floor."""
    c = Maul("m1_3", 92)
    c.start_from(m1_2(), 54)
    c.key(6, "out", hips=(0.32, -1.2, -0.2, -9, -54, 9), chest=(-14, -46, 11))
    c.key(12, "inout", grip=1)
    c.key(10, "out", right=((1.45, -0.15, 0.1), (0.58, -0.4, 0.7)))
    c.key(12, "out", hips=(0.4, -1.42, 0.0, -11, -66, 10), chest=(-20, -52, 14), head=(6, 18, -6))
    c.key(20, "linear", hips=(0.42, -1.5, 0.06, -12, -70, 11), chest=(-24, -54, 15), head=(8, 20, -6))
    c.mark("windup", 10)
    c.key(1, right_foot=ball(1.05, -1.68, -14), left_foot=ball(-1.4, -0.7, 24, 40))
    c.key(12, right_foot=ball(1.1, 0.3, -52))
    c.key(18, left_foot=ball(-1.4, -0.7, 24, 20))
    c.key(26, left_foot=ball(-0.85, -1.7, 16))
    c.mark("step", 26)
    c.cut(19, 31, 38,
          [((1.45, -0.2, 0.15), (0.5, -0.4, 0.77)), ((1.65, -0.2, -0.5), (0.86, -0.5, 0.1)), ((1.6, -0.1, -1.1), (0.8, -0.36, -0.48))],
          ((1.3, 0.4, -1.65), (0.52, 0.08, -0.85)),
          [((1.0, 1.2, -1.45), (0.32, 0.72, -0.6)), ((0.8, 1.5, -1.2), (0.16, 0.97, -0.15))], power=4)
    c.mark("scrape", 23)
    c.lies(23, 27)
    c.mark("trail_on", 24)
    c.key(29, "in", hips=(0.0, -0.95, -0.6, -2, 8, -3))
    c.key(31, "in", chest=(12, -26, -4), head=(-4, 0, 2))
    c.key(37, "out", hips=(-0.12, 0.05, -0.85, 9, 26, -5), chest=(16, 26, -8), head=(-8, -8, 0),
          right_foot=ball(0.7, -0.35, -10, 48), left_foot=ball(-0.85, -1.7, 16, 26))
    c.key(30, right_foot=ball(1.1, 0.3, -52, 20), left_foot=ball(-0.85, -1.7, 16))
    c.mark("trail_off", 41)
    c.key(54, "linear", hips=(-0.16, -0.16, -0.6, 13, 30, -6), chest=(20, 26, -9), head=(-6, -10, 0),
          right=((0.75, 1.45, -1.15), (0.12, 0.98, -0.05)), right_foot=ball(0.7, -0.35, -10, 44), left_foot=ball(-0.85, -1.7, 16, 22))
    c.mark("recover", 54)
    c.key(68, hips=(0.0, -0.35, -0.4, 2, 0, 0), chest=(4, 6, 0), head=(0, 0, 0), right=((0.8, 1.1, -1.0), (0.05, 0.98, 0.15)))
    c.key(56, grip=1)
    c.key(70, "inout", grip=0, left=BELT)
    c.key(60, right_foot=ball(0.7, -0.35, -10, 20))
    c.key(72, right_foot=HOME_R, left_foot=ball(-0.85, -1.7, 16))
    c.key(84, left_foot=HOME_L)
    c.guard(92, "inout")
    return c


def m1_4():
    """Ting, tang: it is rapped on the floor twice, left and then right."""
    c = Maul("m1_4", 100)
    c.start_from(m1_3(), 54)
    c.key(7, "out", hips=(-0.15, -0.1, -0.62, 10, 32, -5), chest=(14, 28, -8), right=((-0.05, 1.35, -1.0), (-0.38, 0.88, 0.2)))
    c.key(1, grip=1, grip_at=R.GRIP)
    c.key(11, "inout", grip_at=0.6)
    c.mark("windup", 7)
    c.key(15, "linear", hips=(-0.16, 0.0, -0.68, 10, 36, -5), chest=(14, 32, -8))
    c.key(4, right_foot=ball(0.7, -0.35, -10, 44), left_foot=ball(-0.85, -1.7, 16, 22))
    c.key(19, right_foot=ball(1.15, -1.3, -26), left_foot=ball(-0.85, -1.7, 20))
    one = (0.35, -0.95, 0.1)
    # far enough to the left that his own back does not hide the blow from the camera
    left = on_floor(-4.55, -3.55, (-0.83, -0.2, -0.52), one)
    c.lies(22, 24)
    c.cut(13, 22, 24,
          [((-0.05, 1.2, -0.95), (-0.38, 0.9, 0.1)), ((-0.25, 1.05, -1.3), (-0.62, 0.62, -0.42))],
          left, [(R.add(left[0], (0, 0.02, 0)), left[1])], power=2.8)
    c.mark("trail_on", 16)
    c.key(21, "in", hips=(0.3, -0.85, 0.1, -12, 46, -3))
    c.key(22, "in", chest=(-20, 34, -4), head=(6, 0, 0))
    c.key(24, "out", hips=(*one, -13, 50, -3), chest=(-22, 36, -5))
    # a short bounce, over to the other side and down again with all of him behind it
    c.key(32, "inout", hips=(0.05, -0.2, -0.5, 6, -12, 3), chest=(12, -14, 5), head=(-2, 0, 0))
    c.key(36, "linear", hips=(0.06, -0.14, -0.48, 7, -14, 3), chest=(15, -16, 5))
    c.key(26, "linear", right=((-1.75, 0.6, -1.5), (-0.6, 0.02, -0.8)))
    c.key(28, "linear", right=((-1.0, 0.85, -1.55), (-0.5, 0.45, -0.74)))
    c.key(30, "linear", right=((-0.1, 1.0, -1.45), (-0.25, 0.8, -0.55)))
    c.key(34, "out", right=((0.8, 1.1, -1.25), (0.22, 0.95, -0.1)))
    c.key(25, left_foot=ball(-0.85, -1.7, 20))
    c.key(31, left_foot=ball(-0.85, -1.9, 10, 0, 0.75))
    c.key(38, left_foot=ball(-1.15, -1.95, 14))
    two = (-0.35, -1.28, -0.6)
    right = on_floor(5.0, -2.75, (0.86, -0.2, -0.47), two)
    c.lies(41, 44)
    c.cut(35, 41, 43,
          [((0.8, 1.15, -1.2), (0.24, 0.96, 0.0)), ((0.95, 0.8, -1.55), (0.33, 0.62, -0.7))],
          right, [(R.add(right[0], (0, 0.02, 0)), right[1])], power=2.6)
    c.key(40, "in", hips=(-0.32, -1.18, -0.56, -8, -28, 8))
    c.key(41, "in", chest=(-14, -12, 14), head=(8, 0, -4))
    c.key(44, "out", hips=(*two, -9, -30, 9), chest=(-17, -14, 16))
    c.key(29, grip=1, left=((-1.3, 0.2, -1.0), (0, 0, -1), FREE))
    c.key(38, "inout", grip=0)
    c.key(46, "out", left=((-2.0, 0.9, 0.7), (-0.4, 0.3, -0.8), FREE))
    c.key(63, left=((-1.7, 0.2, -0.7), (-0.1, 0.4, -0.9), FREE))
    c.mark("trail_off", 43)
    c.key(50, "out", right=((1.6, 0.4, -1.3), (0.38, 0.5, -0.78)))
    c.key(53, "out", hips=(0.12, -0.7, -0.45, -1, -18, 2), chest=(0, -16, 2), head=(0, 4, 0))
    c.key(34, right_foot=ball(1.15, -1.3, -26))
    c.key(40, right_foot=ball(0.4, 0.75, -30, 58))
    c.key(50, right_foot=ball(0.4, 0.75, -30, 58))
    c.key(63, "linear", hips=(0.14, -0.6, -0.35, 3, -26, 3), chest=(6, -22, 4), right=((1.25, 0.85, -1.15), (0.42, 0.88, -0.05)),
          left_foot=ball(-1.15, -1.95, 14), right_foot=ball(0.4, 0.75, -30, 34))
    c.mark("recover", 63)
    c.key(78, left=BELT)
    c.key(80, hips=(0.08, -0.35, -0.05, 3, -24, 3), chest=(4, 0, 4), right=((1.4, 0.45, -0.9), (0.5, 0.8, 0.3)))
    c.key(67, right_foot=ball(0.4, 0.75, -30, 34))
    c.key(80, right_foot=HOME_R, left_foot=ball(-1.15, -1.95, 14))
    c.key(92, left_foot=HOME_L)
    c.guard(100, "inout")
    return c


def m1_5():
    """Kicker: racks the haft like a pump, the rocket in the head lights and takes him once round into a home run."""
    c = Maul("m1_5", 128)
    c.start_from(m1_4(), 63)
    # reload: the off hand runs up the haft and slams it back
    c.key(1, grip=0, grip_at=-1.25)
    c.key(9, "inout", grip=1)
    c.key(13, "linear", grip_at=-1.3)
    c.key(17, "in", grip_at=0.95)
    c.mark("rack", 17)
    c.key(9, "out", hips=(0.15, -0.55, -0.15, 3, -34, 3), chest=(4, -18, 4), head=(8, 0, 0), right=((1.45, 0.3, -1.05), (0.45, 0.88, -0.1)))
    c.key(13, "linear", right=((1.42, 0.35, -1.05), (0.43, 0.9, -0.1)))
    c.key(18, "in", hips=(0.2, -0.9, 0.0, -2, -40, 5), chest=(-6, -26, 6), head=(6, 6, 0), right=((1.5, 0.45, -0.9), (0.52, 0.82, 0.2)))
    c.mark("windup", 18)

    def turn(f):
        # laid out to the right, held against the thrust, then it is off
        if f <= 32:
            return -112 - 26 * _smooth((f - 24) / 6)
        if f <= 52:
            return -138 + 468 * ((f - 32) / 20) ** 2.5
        return 330 + 118 * (1 - (1 - (f - 52) / 13) ** 2.2)
    air = lambda f: max(0.0, sin(3.1416 * min(1, max(0, (f - 36) / 14.5))))
    c.key(24, right=((1.75, 0.15, -0.2), (0.86, -0.12, 0.35)))
    whirl(c, 26, 52, 65, turn,
          lambda f: 26 * (1 - _smooth((f - 32) / 8)) + 30 * _smooth((f - 34) / 5) * (1 - _smooth((f - 46) / 6)) + 8 * _smooth((f - 51) / 3) - 8 * _smooth((f - 56) / 9)
          + 42 * (_smooth((f - 44) / 8) - _smooth((f - 53) / 9)),
          lambda f: (0.1 + 0.4 * _smooth((f - 40) / 12) + 0.35 * _smooth((f - 53) / 12), -0.16 + 0.26 * _smooth((f - 40) / 12) + 0.26 * _smooth((f - 53) / 12)),
          lambda f: (0.2 - 0.3 * _smooth((f - 30) / 18), -1.0 + 1.25 * air(f) - 0.05 * _smooth((f - 48) / 5) + 0.25 * _smooth((f - 54) / 10),
                     -0.1 - 0.5 * _smooth((f - 34) / 16), -5 + 6 * _smooth((f - 52) / 10), 5 - 9 * _smooth((f - 40) / 12)),
          lambda f: (-32 + 46 * _smooth((f - 38) / 14) + 12 * _smooth((f - 53) / 8), -6 - 13 * _smooth((f - 44) / 8) + 21 * _smooth((f - 53) / 10)), out=1.6, near=0.65)
    end = [k for k in c.tracks["right"] if k[0] == 65][0][1]
    body = [k for k in c.tracks["hips"] if k[0] == 65][0][1]
    c.mark("hit1", 52)
    c.mark("ignite", 30)
    c.mark("trail_on", 34)
    c.mark("trail_off", 64)
    c.key(24, "inout", gaze=1)
    c.key(38, "inout", gaze=0, head=(0, 22, 0))
    c.key(45, "inout", gaze=0, head=(0, 30, 0))
    c.key(51, "inout", gaze=1, head=(0, 0, 0))
    c.key(1, right_foot=ball(0.4, 0.75, -30, 34), left_foot=ball(-1.15, -1.95, 14))
    c.key(8, right_foot=ball(0.4, 0.75, -30, 30))
    c.key(17, right_foot=ball(1.15, 0.45, -60))
    c.key(20, left_foot=ball(-1.15, -1.95, 14))
    c.key(28, left_foot=ball(-0.7, -1.15, -30))
    # both feet leave the floor and turn with him
    c.key(34, right_foot=ball(1.15, 0.45, -60), left_foot=ball(-0.7, -1.15, -20))
    c.key(37, "linear", ride=0)
    c.key(40, "linear", ride=1)
    c.key(50, "linear", ride=1)
    c.key(52, "linear", ride=0)
    c.key(38, right_foot=ball(1.0, 0.2, 0, 0, 0.35), left_foot=ball(-0.7, -1.0, 0, 0, 0.35))
    c.key(43, right_foot=ball(0.7, 0.35, -6, 0, 0.6), left_foot=ball(-0.6, -0.5, 4, 0, 0.45))
    c.key(50, "linear", right_foot=ball(1.05, 1.0, -30, 0, 1.4), left_foot=ball(-0.8, -1.05, 14, 0, 1.5))
    c.key(51, "linear", right_foot=ball(1.05, 0.7, -32, 0, 1.2), left_foot=ball(-0.82, -1.3, 15, 0, 1.2))
    c.key(52, "linear", right_foot=ball(1.05, 0.5, -34, 10), left_foot=ball(-0.85, -1.55, 16))
    c.mark("step", 52)
    c.key(63, right_foot=ball(1.05, 0.5, 14, 46), left_foot=ball(-0.85, -1.55, 34))
    c.key(84, "linear", hips=(body[0], body[1] - 0.12, body[2] + 0.04, body[3] - 2, body[4] + 6, body[5] - 1), chest=(4, 30, -4),
          right=(R.add(end[0], (0.1, -0.2, 0.16)), R.add(end[1], (-0.05, -0.3, 0.2)), end[2]),
          right_foot=ball(1.05, 0.5, 14, 46), left_foot=ball(-0.85, -1.55, 34))
    c.key(52, grip=1, left=((-1.2, 0.0, -1.2), (0, 0, -1), FREE))
    c.mark("recover", 80)
    c.key(98, hips=(0.0, -0.45, -0.25, 0, 358, 0), chest=(4, 12, 0), right=((0.55, 0.85, -1.35), (-0.15, 0.95, -0.2)))
    c.key(88, grip=1)
    c.key(104, "inout", grip=0, left=BELT)
    c.key(90, right_foot=ball(1.05, 0.5, 14, 20))
    c.key(102, right_foot=(*HOME_R[:3], HOME_R[3], HOME_R[4]), left_foot=ball(-0.85, -1.55, 34))
    c.key(116, left_foot=HOME_L)
    c.key(110, hips=(0.06, -0.36, 0.05, 2, 342, 2), chest=(4, 6, 3), right=((1.2, 0.6, -1.05), (0.35, 0.92, 0.15)))
    c.guard(128, "inout", turns=1)
    return c


def q():
    """Anvil Drop: a slap on the floor beside him throws him into the air, and he comes down with all of it."""
    c = Maul("q", 122)
    c.guard(0)
    c.key(4, "out", hips=(0.15, -0.6, 0.1, -3, -40, 5), chest=(-4, -14, 6), right=((1.6, 0.55, -0.7), (0.66, 0.74, 0.1)))
    c.mark("windup", 5)
    # one hand, down to the right
    low = (0.3, -1.15, 0.05)
    slap = on_floor(5.55, -2.05, (0.9, -0.2, -0.36), low)
    c.lies(12, 13)
    c.cut(5, 12, 13, [((1.6, 0.6, -0.65), (0.66, 0.75, 0.05)), ((1.8, 0.3, -0.75), (0.86, 0.45, -0.2))], slap,
          [(R.add(slap[0], (0, 0.02, 0)), slap[1])], power=2.0, mark=False)
    c.key(12, "in", hips=(*low, -10, -44, 9), chest=(-14, -20, 12), left=((-2.1, 0.5, 0.2), (-0.2, 0.3, -0.9), FREE))
    c.mark("spring", 12)
    c.key(12, right_foot=HOME_R, left_foot=HOME_L)
    c.key(16, right_foot=ball(1.21, 0.24, -30, 40), left_foot=ball(-0.88, -0.94, 10, 40))
    c.key(15, "linear", hips=(0.25, -0.6, 0.05, -6, -40, 6))
    c.key(17, "linear", hips=(0.2, 0.35, 0.0, -2, -34, 4))
    c.key(30, "out", hips=(0.0, 4.9, 0.0, 12, -30, 3), chest=(18, -20, 6), head=(-14, 8, 0))
    c.key(20, right=((1.7, 0.7, -0.8), (0.75, 0.6, 0.1)))
    c.key(26, "inout", right=((0.95, 1.5, -0.4), (0.4, 0.85, 0.4)))
    c.key(34, "inout", right=((0.8, 1.6, -0.1), (0.32, 0.15, 0.93)))
    c.key(18, grip=0, left=((-2.1, 0.7, 0.1), (-0.2, 0.3, -0.9), FREE))
    c.key(29, "inout", grip=1)
    c.key(24, right_foot=ball(0.8, 0.5, -20, 0, 1.9), left_foot=ball(-0.7, -0.7, 5, 0, 2.6))
    c.key(33, right_foot=ball(0.85, 1.9, -20, 45, 5.3), left_foot=ball(-0.7, -1.1, 5, 0, 6.4))
    c.key(39, "linear", hips=(0.0, 5.2, 0.08, 18, -34, 3), chest=(26, -24, 6), head=(-18, 10, 0),
          right_foot=ball(0.85, 2.1, -20, 50, 5.8), left_foot=ball(-0.7, -1.2, 5, 0, 6.8))
    c.mark("apex", 33)
    c.mark("fall", 39)
    c.mark("trail_on", 39)
    land = (-0.45, -1.3, -0.5)
    down = on_floor(3.55, -4.15, (0.54, -0.2, -0.82), land)
    c.lies(48, 50)
    c.lies(66, 67)
    c.lies(75, 84)
    c.cut(37, 48, 50,
          [((0.8, 1.62, -0.05), (0.32, 0.05, 0.95)), ((0.8, 1.9, -0.5), (0.3, 0.92, 0.2)), ((0.85, 1.2, -1.45), (0.32, 0.55, -0.77))],
          down, [(R.add(down[0], (0, 0.02, 0)), down[1])], power=3.2)
    for f, y, lean in ((42, 4.85, 12), (44, 3.7, 3), (46, 1.5, -6), (47, 0.1, -11)):
        c.key(f, "linear", hips=(-0.05 * (f - 39), y, -0.055 * (f - 39), lean, -34 + 4 * (f - 39), 1 + 0.6 * (f - 39)))
    c.key(48, "linear", hips=(*land, -16, 4, 7), chest=(-30, 10, 8), head=(10, 0, -6))
    c.key(44, "in", chest=(6, -12, 2))
    c.key(38, grip=1, left=((-1.5, 0.3, -1.0), (0, 0, -1), FREE))
    c.key(45, "inout", grip=0)
    # the free fist goes into the floor with it
    c.key(48, "in", left=((-1.95, -1.0, -0.95), (-0.2, -0.3, -0.95), DOWN, FREE))
    c.key(62, left=((-1.95, -0.5, -0.8), (-0.1, -0.2, -0.95), DOWN, FREE))
    c.key(45, "linear", right_foot=ball(0.95, 1.1, -26, 25, 2.0), left_foot=ball(-0.85, -1.4, 8, 0, 2.2))
    c.key(47, "linear", right_foot=ball(0.6, 0.9, -30, 35, 0.6), left_foot=ball(-1.1, -1.5, 13, 0, 0.6))
    c.key(48, "linear", right_foot=ball(0.45, 0.9, -30, 50), left_foot=ball(-1.15, -1.75, 14))
    c.key(51, "out", hips=(-0.48, -1.42, -0.52, -18, 6, 8), chest=(-33, 12, 9), right_foot=ball(0.45, 0.9, -30, 55))
    c.mark("trail_off", 50)
    # three bounces, each half of the one before
    lie = on_floor(3.6, -4.05, (0.54, -0.2, -0.82), (-0.35, -1.1, -0.42))
    c.key(58, "out", right=((1.6, 0.5, -1.25), (0.3, 0.55, -0.78)))
    c.key(61, "out", hips=(-0.25, -0.78, -0.25, -3, -2, 4), chest=(-4, 6, 4), head=(0, 0, 0))
    c.key(67, "in", right=lie, hips=(-0.35, -1.1, -0.42, -11, 2, 6), chest=(-19, 10, 6), head=(6, 0, 0))
    c.mark("bounce", 67)
    c.key(71, "out", right=(R.add(lie[0], (0, 0.2, 0.05)), (0.54, -0.04, -0.84), lie[2]), hips=(-0.33, -0.98, -0.36, -8, 0, 5), chest=(-14, 8, 5))
    c.key(75, "in", right=lie, hips=(-0.35, -1.1, -0.42, -10, 0, 5), chest=(-17, 8, 5))
    c.key(84, "linear", right=lie, hips=(-0.34, -1.12, -0.4, -10, -3, 5), chest=(-14, 6, 5), head=(8, 0, 0),
          right_foot=ball(0.45, 0.9, -30, 55), left_foot=ball(-1.15, -1.75, 14))
    c.mark("recover", 80)
    c.key(96, right=((1.15, 0.25, -1.5), (0.5, 0.5, -0.7)), hips=(0.08, -0.6, -0.1, 2, -24, 2), chest=(4, -8, 3), head=(0, 0, 0))
    c.key(94, right_foot=HOME_R, left_foot=ball(-1.15, -1.75, 14))
    c.key(108, left_foot=HOME_L, right=((1.35, 0.5, -1.05), (0.5, 0.82, 0.2)), left=BELT)
    c.guard(122, "inout")
    return c


def e():
    """Spark Turret: a core is flung down to his left, one rap of the hammer drives it in, one pull at the crank wakes it."""
    c = Maul("e", 112)
    c.guard(0)
    c.key(4, "out", hips=(0.05, -0.5, 0.05, -2, -34, 2), chest=(-4, -14, 2), left=((-1.0, 0.1, -1.25), (0.5, 0.3, -0.8), FREE))
    c.key(9, "out", left=((-1.1, 0.8, -1.15), (0.0, 0.8, -0.6), FREE))
    c.key(13, left=((-1.8, 0.2, -1.3), (-0.2, 0.0, -1.0), FREE))
    c.mark("windup", 6)
    c.key(17, "in", hips=(-0.35, -1.05, -0.1, -10, 48, -6), chest=(-12, 26, -10), head=(6, 0, 0),
          left=((-2.3, -0.6, -1.0), (-0.3, -0.8, -0.4), FREE))
    c.mark("throw", 15)
    # the head stays behind and hangs, the arm has to heave it up again
    c.key(8, right=((1.5, 0.05, -0.65), (0.66, 0.4, 0.62)))
    c.key(17, "inout", right=((1.55, -0.1, -0.55), (0.84, -0.12, 0.5)))
    c.key(26, "inout", right=((1.2, 0.75, -0.3), (0.84, 0.35, 0.42)))
    c.key(26, "out", hips=(0.0, -0.45, 0.1, 6, 30, 3), chest=(14, 6, 6), head=(0, 6, 0), left=((-2.2, 0.1, -0.7), (-0.4, 0.0, -0.9), FREE))
    c.key(34, "linear", hips=(0.05, -0.38, 0.15, 8, 27, 4), chest=(18, 2, 7), right=((0.95, 1.6, 0.3), (0.74, 0.55, 0.4)))
    c.key(3, right_foot=HOME_R, left_foot=HOME_L)
    c.key(14, left_foot=ball(-1.5, -0.8, 55))
    c.key(26, right_foot=HOME_R)
    c.key(36, right_foot=ball(0.35, -1.0, 30, 0))
    c.mark("step", 36)
    low = (-0.55, -0.98, -0.45)
    down = on_floor(-5.6, -1.3, (-0.96, -0.2, -0.16), low)
    c.lies(43, 45)
    c.cut(33, 43, 45,
          [((0.95, 1.6, 0.28), (0.74, 0.58, 0.38)), ((0.6, 1.95, -0.3), (0.2, 0.98, 0.05)), ((-0.6, 1.2, -1.1), (-0.65, 0.7, -0.25))],
          down, [(R.add(down[0], (0, 0.02, 0)), down[1])], power=2.6)
    c.mark("trail_on", 36)
    c.key(42, "in", hips=(-0.5, -0.9, -0.42, -10, 66, 0))
    c.key(43, "in", chest=(-18, 28, 0), head=(6, 0, 0), left=((-1.9, 0.5, 0.7), (-0.4, 0.2, -0.8), FREE))
    c.key(46, "out", hips=(*low, -13, 68, 0), chest=(-21, 30, 0))
    c.mark("trail_off", 45)
    c.key(52, "out", right=((-0.6, 0.6, -1.75), (-0.72, 0.62, -0.3)))
    c.key(68, "inout", right=((0.9, 0.0, -1.55), (0.5, -0.5, -0.7)))
    c.key(56, "out", hips=(-0.35, -0.6, -0.2, 0, 52, 0), chest=(2, 6, 2), head=(0, 0, 0))
    # the crank: up at arm's length, then hauled down to the hip
    c.key(60, "out", left=((-1.9, 1.55, -1.35), (-0.2, 0.6, -0.8), FREE))
    c.key(64, "linear", left=((-1.9, 1.6, -1.35), (-0.2, 0.6, -0.8), FREE))
    c.key(64, "linear", hips=(-0.35, -0.5, -0.25, 2, 48, 1), chest=(6, 0, 3))
    c.key(70, "in", left=((-1.7, -0.75, -0.6), (0.1, -0.6, -0.8), FREE), hips=(-0.3, -1.0, 0.0, -4, 60, -5), chest=(-10, 30, -8), head=(4, -6, 0))
    c.mark("crank", 70)
    c.key(82, "linear", left=((-1.65, -0.85, -0.45), (0.15, -0.6, -0.8), FREE), hips=(-0.3, -1.05, 0.02, -4, 62, -5), chest=(-10, 32, -8),
          right=((1.0, 0.0, -1.45), (0.55, -0.5, -0.66)), right_foot=ball(0.35, -1.0, 30), left_foot=ball(-1.5, -0.8, 55))
    c.mark("recover", 80)
    c.key(90, "inout", right=((1.25, 0.6, -1.45), (0.62, 0.2, -0.75)))
    c.key(98, right_foot=HOME_R, hips=(0.05, -0.4, 0.05, 2, -10, 2), chest=(4, 6, 3), head=(0, 0, 0), right=((1.2, 0.6, -1.1), (0.45, 0.85, 0.15)))
    c.key(90, left_foot=ball(-1.5, -0.8, 55))
    c.key(105, left_foot=HOME_L)
    c.guard(112, "inout")
    return c


def r():
    """Magnet Core: held out like a lamp and switched on, it drags at everything, him too; then the poles are swapped and it kicks."""
    c = Maul("r", 124)
    c.guard(0)
    c.key(4, "out", hips=(0.1, -0.5, 0.2, 2, -34, 3), chest=(6, -16, 4), right=((1.25, 0.5, -1.0), (0.42, 0.88, 0.2)))
    c.key(12, "out", hips=(0.1, -0.75, 0.3, 5, -30, 3), chest=(4, -20, 4), right=((1.15, 0.75, -1.35), (0.3, 0.85, -0.42)))
    c.mark("windup", 10)
    # the switch sits on the haft, just above the hand
    c.key(5, left=((-1.2, 0.3, -1.1), (0.3, 0.3, -0.9), FREE))
    c.key(15, "out", left=((0.35, 1.45, -1.55), (0.2, 0.7, -0.6)))
    c.key(20, "linear", left=((0.3, 1.5, -1.5), (0.2, 0.7, -0.6)), hips=(0.1, -0.7, 0.32, 7, -30, 3), chest=(6, -20, 4))
    c.key(26, "in", left=((-1.9, -0.45, 0.1), (-0.3, -0.5, -0.8), FREE))
    c.key(33, "out", left=((-2.1, -0.15, 0.6), (-0.4, -0.2, -0.9), FREE))
    c.key(20, "linear", right=((1.1, 0.8, -1.3), (0.27, 0.88, -0.38)))
    c.key(24, "inout", right=((1.35, 1.55, -0.55), (0.42, 0.8, 0.42)), hips=(0.12, -0.6, 0.4, 13, -34, 4), chest=(16, -26, 6))
    c.hit(28, "in", right=((1.4, 0.8, -1.85), (0.44, 0.24, -0.86)))
    c.key(28, "in", hips=(0.05, -1.05, 0.25, 8, -16, 2), chest=(-4, -14, 2), head=(0, 0, 0))
    c.key(3, right_foot=HOME_R, left_foot=HOME_L)
    c.key(12, right_foot=HOME_R)
    c.key(25, right_foot=ball(1.05, 0.95, -44), left_foot=ball(-0.85, -1.1, 14))
    # it wants to go, his heels say no
    pull = ((33, 0.2, 0), (38, -0.12, 10), (43, 0.18, -8), (48, -0.1, 7))
    for f, z, roll in pull:
        c.key(f, hips=(0.05, -1.12, 0.45 + z, 17 + z * 30, -18 + roll, 2 + roll * 0.5), chest=(-8 - z * 20, -12 + roll, 2),
              right=((1.25, 0.9 + z * 0.5, -1.9 - z), (0.42 - (f - 33) * 0.015 - roll * 0.02, 0.3 + z, -0.89)))
    c.mark("strain", 33)
    c.key(48, left=((-2.0, 0.0, 0.5), (-0.4, -0.2, -0.9), FREE))
    c.mark("trail_on", 60)
    # drawn in to the hip with both hands, then the whole hammer goes forward head first
    c.key(48, grip=0)
    c.key(48, grip_at=-1.1)
    c.key(56, "inout", grip=1)
    c.key(62, grip=1, left=((-1.2, 0.2, -1.2), (0, 0, -1), FREE))
    c.key(68, "inout", grip=0)
    c.key(73, "out", left=((-2.0, 0.5, 0.75), (-0.4, 0.2, -0.8), FREE))
    c.key(57, "out", hips=(0.22, -1.15, 0.8, 4, -58, 4), chest=(0, -34, 4), head=(0, 16, 0))
    c.key(61, "inout", right=((1.55, 0.0, 0.3), (0.72, -0.3, 0.6)))
    c.mark("swap", 54)
    c.key(64, "linear", hips=(0.26, -1.28, 0.95, 4, -66, 5), chest=(-2, -42, 6))
    c.key(57, left_foot=ball(-0.85, -1.1, 14))
    c.key(65, left_foot=ball(-0.7, -1.7, 6))
    c.mark("step", 65)
    c.cut(63, 69, 73, [((1.55, 0.0, 0.35), (0.7, -0.32, 0.65)), ((1.8, 0.05, -0.6), (0.95, -0.2, -0.15))], ((1.5, 0.15, -1.65), (0.48, 0.0, -0.88)),
          [((1.4, 0.55, -1.55), (0.4, 0.35, -0.85))], power=2.2, mark=False)
    c.mark("hit2", 69)
    c.key(69, "in", hips=(-0.15, -0.95, -1.05, -10, 4, -2), chest=(-6, 12, -4), head=(4, 0, 0))
    c.key(72, "out", hips=(-0.15, -0.98, -1.15, -12, 8, -2), chest=(-8, 16, -4), right_foot=ball(1.05, 0.85, -36, 50))
    c.key(61, right_foot=ball(1.05, 0.95, -44))
    c.mark("trail_off", 73)
    # and the kick comes back through the haft
    c.key(77, "out", path="root", right=((1.4, 1.3, -1.0), (0.35, 0.8, -0.48)))
    c.key(79, "out", hips=(0.0, -0.8, -0.65, 0, -10, 1), chest=(6, -10, 2), head=(-2, 0, 0))
    c.key(90, "linear", hips=(0.0, -0.86, -0.62, -1, -13, 1), chest=(3, -12, 2), right=((1.45, 0.85, -1.15), (0.4, 0.5, -0.76)),
          left_foot=ball(-0.7, -1.7, 6), right_foot=ball(1.05, 0.85, -36, 50))
    c.mark("recover", 88)
    c.key(104, hips=(0.06, -0.42, -0.05, 2, -22, 2), chest=(4, 0, 3), right=((1.35, 0.5, -1.05), (0.45, 0.85, 0.05)))
    c.key(106, left=BELT)
    c.key(102, right_foot=HOME_R, left_foot=ball(-0.7, -1.7, 6))
    c.key(116, left_foot=HOME_L)
    c.guard(124, "inout")
    return c


def c_():
    """Iron Plating: rips a cord across his chest, folds up under the plates, then hops and stamps the hammer into the floor."""
    c = Maul("c", 106)
    c.guard(0)
    c.key(6, "inout", hips=(0.1, -0.5, 0.1, -2, -40, 3), chest=(-6, -22, 4), left=((0.1, -0.5, -1.35), (0.6, -0.3, -0.7), FREE))
    c.key(9, "linear", hips=(0.12, -0.6, 0.1, -4, -44, 3), chest=(-9, -26, 5), left=((0.35, -0.6, -1.25), (0.7, -0.3, -0.6), FREE))
    c.mark("windup", 6)
    c.key(16, "in", hips=(-0.1, -0.35, 0.05, 6, 10, -3), chest=(14, 34, -4), head=(-4, -10, 0), left=((-2.45, 1.0, -0.1), (-0.7, 0.4, -0.5), FREE))
    c.mark("cord", 15)
    c.key(8, right=((1.45, 0.3, -0.8), (0.52, 0.72, 0.46)))
    c.key(19, right=((1.75, 0.6, -0.5), (0.72, 0.68, 0.1)))
    # folds up, the plates close on him
    c.key(26, "out", hips=(0.0, -0.95, 0.05, -14, -14, 0), chest=(-26, -10, 0), head=(-10, 0, 0),
          left=((-0.35, 0.25, -1.2), (0.7, 0.5, -0.4), FREE), right=((1.95, 0.8, -0.9), (0.92, 0.3, -0.25)))
    c.key(32, "linear", hips=(0.0, -1.0, 0.06, -15, -15, 0), chest=(-28, -11, 0), right=((1.95, 1.25, -0.95), (0.8, -0.42, -0.36)))
    c.mark("fold", 24)
    # up off the floor with it and straight down like a pile driver
    c.key(36, "linear", hips=(0.0, 0.1, 0.03, -4, -11, 1), chest=(-6, -8, 1))
    c.key(40, "linear", hips=(0.0, 1.9, 0.0, 4, -8, 1), chest=(12, -6, 2), head=(-6, 0, 0))
    c.key(42, "inout", right=((1.6, 2.7, -1.2), (0.12, -0.98, -0.1), (0, 0, -1)))
    c.key(43, "out", hips=(0.0, 2.7, 0.0, 6, -8, 1), chest=(16, -6, 2))
    c.key(44, "linear", hips=(0.0, 2.55, 0.0, 6, -8, 1), chest=(16, -6, 2))
    c.hit(47, right=((1.6, 2.35, -1.3), (0.08, -0.99, -0.08), (0, 0, -1)))
    c.key(47, "in", hips=(0.0, -0.7, 0.0, -4, -8, 1), chest=(-6, -4, 3), head=(4, 4, 0), left=((-0.45, 0.35, -0.98), (0.75, 0.6, -0.2), FREE))
    c.key(3, right_foot=HOME_R, left_foot=HOME_L)
    c.key(33, right_foot=HOME_R, left_foot=HOME_L)
    c.key(36, right_foot=ball(1.15, 0.24, -40, 45), left_foot=ball(-0.88, -0.9, 12, 45))
    c.key(43, right_foot=ball(0.95, 0.5, -34, 30, 3.2), left_foot=ball(-0.85, -0.95, 14, 0, 3.7))
    c.key(47, "in", right_foot=ball(0.9, 0.7, -36, 25), left_foot=ball(-1.05, -1.1, 18))
    c.mark("trail_on", 40)
    c.mark("trail_off", 48)
    c.key(50, "out", hips=(0.0, -0.95, 0.0, -4, -8, 1), chest=(-10, -4, 3))
    c.key(50, "linear", right=((1.6, 2.55, -1.3), (0.08, -0.99, -0.08), (0, 0, -1)))
    c.key(54, "out", right=((1.62, 2.55, -1.3), (0.18, -0.97, -0.12), (0, 0, -1)))
    c.key(58, "out", hips=(0.0, -0.22, 0.0, 4, -8, 1), chest=(11, -4, 3), head=(-8, 4, 0))
    c.key(60, "in", right=((1.6, 1.96, -1.3), (0.08, -0.99, -0.08), (0, 0, -1)))
    c.key(63, "out", right=((1.6, 2.1, -1.3), (0.09, -0.99, -0.07), (0, 0, -1)))
    c.key(66, "in", right=((1.6, 1.98, -1.3), (0.08, -0.99, -0.08), (0, 0, -1)))
    c.key(74, "linear", hips=(0.0, -0.26, 0.0, 3, -11, 1), chest=(8, -6, 3), head=(-6, 6, 0), right=((1.6, 1.98, -1.3), (0.08, -0.99, -0.08), (0, 0, -1)),
          left=((-0.45, 0.35, -0.98), (0.75, 0.6, -0.2), FREE), left_foot=ball(-1.05, -1.1, 18), right_foot=ball(0.9, 0.7, -36, 25))
    c.mark("recover", 72)
    c.key(84, right=((1.85, 1.5, -1.1), (0.75, -0.2, -0.62)))
    c.key(93, right=((1.6, 0.75, -1.0), (0.7, 0.7, -0.1)), hips=(0.06, -0.36, 0.05, 2, -20, 2), chest=(4, 2, 3), head=(0, 0, 0))
    c.key(76, left_foot=ball(-1.05, -1.1, 18), right_foot=ball(0.9, 0.7, -36, 25))
    c.key(86, right_foot=HOME_R)
    c.key(95, left_foot=HOME_L)
    c.guard(106, "inout")
    return c


def x():
    """Worldsplitter: one blow to wake the ground, a chain hauled out of the sky, and down with what hangs on it."""
    c = Maul("x", 226)
    c.guard(0)
    c.key(5, "out", hips=(0.1, -0.6, 0.2, 4, -40, 4), chest=(8, -20, 5), right=((1.4, 0.7, -0.6), (0.5, 0.75, 0.42)))
    c.key(14, "inout", grip=1)
    c.key(18, "out", hips=(0.25, -0.45, 0.5, 10, -56, 5), chest=(18, -36, 9), head=(-4, 12, -5), right=((1.05, 1.3, 0.05), (0.45, 0.3, 0.84)))
    c.mark("windup", 18)
    c.key(34, "linear", hips=(0.3, -0.55, 0.6, 13, -62, 5), chest=(22, -40, 10), head=(-6, 15, -6))
    c.key(3, right_foot=HOME_R, left_foot=HOME_L)
    c.key(16, right_foot=ball(1.1, 0.65, -52))
    c.key(24, left_foot=HOME_L)
    c.key(33, left_foot=ball(-0.8, -1.2, 10, 0, 1.0))
    c.key(41, "in", left_foot=ball(-1.05, -1.8, 14))
    c.mark("step", 41)
    low = (-0.45, -1.15, -0.62)
    down = on_floor(3.4, -4.1, (0.5, -0.2, -0.84), low)
    c.lies(46, 48)
    c.cut(34, 46, 48,
          [((1.05, 1.32, 0.1), (0.45, 0.1, 0.89)), ((1.0, 1.65, -0.45), (0.42, 0.9, 0.12)), ((1.1, 1.0, -1.4), (0.44, 0.5, -0.75))],
          down, [(R.add(down[0], (0, 0.02, 0)), down[1])], power=2.6)
    c.mark("trail_on", 38)
    # the free hand points the way the haft does while it lets go, or it would flip over
    c.key(35, grip=1, left=((-1.3, 0.5, -1.0), (0.1, 0.95, 0.1), (0, 0, 1), FREE))
    c.key(45, "inout", grip=0, left=((-1.6, 0.9, -0.8), (-0.1, 0.95, -0.2), (0, 0, 1), FREE))
    c.key(51, "out", left=((-1.9, 1.7, 0.1), (-0.35, 0.9, -0.2), FREE))
    c.key(45, "in", hips=(-0.4, -1.05, -0.57, -10, 0, 6))
    c.key(46, "in", chest=(-22, 10, 8), head=(8, 0, -4))
    c.key(49, "out", hips=(*low, -13, 6, 8), chest=(-27, 16, 10), right_foot=ball(0.8, 0.85, -40, 52))
    c.key(41, right_foot=ball(1.1, 0.65, -52, 10))
    c.key(46, right_foot=ball(0.8, 0.85, -40, 48))
    c.mark("trail_off", 48)
    c.key(57, "out", right=((1.65, 0.4, -1.25), (0.45, 0.52, -0.72)), hips=(-0.2, -0.75, -0.35, 0, -6, 3), chest=(0, -2, 3), head=(0, 0, 0))
    c.key(68, right=((1.75, 0.2, -0.75), (0.8, 0.55, 0.1)))
    # the free hand goes up, takes hold of something nobody else can see, and hauls
    c.key(66, left=((-1.6, 0.8, -1.2), (-0.1, 0.8, -0.5), FREE))
    c.key(76, "out", hips=(0.0, 0.2, -0.2, 12, -22, -6), chest=(20, -14, -9), head=(26, 0, 0), left=((-1.15, 2.35, -0.55), (0.1, 0.95, -0.2), FREE))
    c.key(84, "linear", hips=(0.0, 0.26, -0.2, 13, -24, -6), chest=(22, -16, -10), left=((-1.15, 2.4, -0.55), (0.1, 0.95, -0.2), FREE), right=((1.85, 0.25, -0.55), (0.85, 0.45, 0.2)))
    c.mark("reach", 76)
    c.key(62, left_foot=ball(-1.05, -1.8, 14), right_foot=ball(0.8, 0.85, -40, 30))
    c.key(74, left_foot=ball(-0.95, -0.95, 14), right_foot=ball(1.1, 0.5, -44, 10))
    c.key(84, left_foot=ball(-0.95, -0.95, 14, 38), right_foot=ball(1.1, 0.5, -44, 38))
    c.key(93, "in", hips=(-0.15, -1.2, 0.1, -10, 14, -6), chest=(-18, 26, -10), head=(16, -6, 0), left=((-1.6, -0.75, -0.55), (0.1, -0.5, -0.85), FREE))
    c.key(85, left_foot=ball(-0.95, -0.95, 14, 20))
    c.key(92, left_foot=ball(-1.05, -1.25, 14), right_foot=ball(0.75, 1.35, -30, 52))
    c.mark("chain", 93)
    c.key(100, "out", hips=(-0.15, -1.3, 0.12, -11, 17, -6), chest=(-20, 28, -10), left=((-1.65, -0.85, -0.35), (0.1, -0.5, -0.85), FREE))
    c.key(93, path="root", right=((1.55, 0.6, -1.0), (0.9, 0.42, 0.1)))
    c.key(100, right=((1.55, 0.6, -1.0), (0.88, 0.46, 0.1)))
    c.key(104, right=((1.5, 0.3, -1.1), (0.6, 0.78, 0.0)))
    # off the floor with both hands on it
    c.key(110, "inout", hips=(0.0, -1.3, 0.1, -12, -10, 0), chest=(-16, -8, 0), head=(0, 0, 0))
    c.key(108, grip=0)
    c.key(118, "inout", grip=1)
    c.mark("leap", 112)
    c.key(104, left_foot=ball(-1.05, -1.25, 14), right_foot=ball(0.75, 1.35, -30, 50))
    c.key(111, left_foot=ball(-1.0, -0.95, 14), right_foot=ball(0.9, 0.6, -40, 20))
    c.key(114, left_foot=ball(-0.95, -0.95, 14, 45), right_foot=ball(1.1, 0.5, -44, 45), hips=(0.0, -0.2, 0.05, -6, -14, 0))
    c.key(127, "out", hips=(0.0, 5.3, 0.1, 14, -26, 2), chest=(20, -18, 5), head=(-10, 6, 0))
    c.key(119, right=((1.2, 1.25, -1.0), (0.45, 0.88, 0.1)))
    c.key(128, "inout", right=((0.8, 1.6, -0.05), (0.32, 0.1, 0.94)))
    c.key(120, left_foot=ball(-0.7, -0.8, 6, 0, 1.4), right_foot=ball(0.85, 0.75, -26, 20, 1.2))
    c.key(129, left_foot=ball(-0.7, -1.1, 4, 0, 6.6), right_foot=ball(0.85, 1.9, -20, 45, 5.6))
    c.key(138, "linear", hips=(0.0, 5.75, 0.2, 21, -30, 2), chest=(29, -22, 5), head=(-16, 8, 0),
          left_foot=ball(-0.7, -1.2, 4, 0, 7.3), right_foot=ball(0.85, 2.1, -20, 50, 6.3))
    c.mark("fall", 136)
    land = (-0.3, -1.3, -0.35)
    split = on_floor(-4.6, -3.7, (-0.8, -0.2, -0.56), land)
    c.lies(148, 151)
    c.lies(170, 171)
    c.lies(179, 190)
    c.key(136, grip=1, left=((-1.5, 0.3, -1.0), (0, 0, -1), FREE))
    c.key(143, "inout", grip=0)
    c.key(148, "in", left=((-1.9, 0.4, 0.7), (-0.4, 0.2, -0.8), FREE))
    c.key(151, "out", left=((-1.9, 0.9, 0.7), (-0.4, 0.5, -0.7), FREE))
    c.key(190, left=((-1.8, 0.0, -0.3), (-0.2, 0.0, -0.9), FREE))
    c.cut(136, 148, 150,
          [((0.8, 1.62, 0.0), (0.32, 0.0, 0.95)), ((0.8, 1.92, -0.5), (0.28, 0.93, 0.2)), ((-0.3, 1.25, -1.35), (-0.45, 0.65, -0.6))],
          split, [(R.add(split[0], (0, 0.02, 0)), split[1])], power=3.2)
    for f, y, lean in ((141, 5.5, 15), (143, 4.5, 6), (145, 2.6, -3), (147, 0.0, -11)):
        c.key(f, "linear", hips=(-0.045 * (f - 138), y, 0.2 - 0.06 * (f - 138), lean, -30 + 7.8 * (f - 138), 1))
    c.key(144, "in", chest=(6, -14, 2))
    c.key(148, "linear", hips=(*land, -12, 50, -2), chest=(-20, 24, -4), head=(6, 0, 0))
    c.key(144, "linear", left_foot=ball(-0.85, -1.4, 8, 0, 3.4), right_foot=ball(0.95, 1.2, -26, 25, 3.0))
    c.key(147, "linear", left_foot=ball(-1.3, -1.3, 34, 0, 0.7), right_foot=ball(0.55, 0.8, -10, 30, 0.7))
    c.key(148, "linear", left_foot=ball(-1.45, -1.45, 42), right_foot=ball(0.6, 0.85, 0, 50))
    c.key(151, "out", hips=(-0.32, -1.42, -0.36, -14, 52, -2), chest=(-24, 26, -5), right_foot=ball(0.6, 0.85, 0, 56))
    # the ground throws him and it back off the floor
    c.key(154, "linear", left_foot=ball(-1.45, -1.45, 42, 10), right_foot=ball(0.6, 0.85, 0, 56))
    c.key(161, "out", hips=(-0.2, 0.25, -0.2, 7, 26, 0), chest=(14, 10, 0), head=(-4, 0, 0), right=((1.0, 0.95, -1.4), (0.3, 0.85, -0.42)))
    c.key(161, left_foot=ball(-1.3, -1.2, 36, 0, 0.8), right_foot=ball(0.7, 0.9, -8, 20, 0.7))
    c.key(170, "in", hips=(-0.25, -0.95, -0.35, -11, 48, -1), chest=(-18, 23, -3), head=(6, 0, 0))
    c.key(168, "in", left_foot=ball(-1.4, -1.15, 42), right_foot=ball(0.65, 0.85, -6, 20))
    lie = on_floor(-4.6, -3.7, (-0.8, -0.2, -0.56), (-0.25, -1.0, -0.35))
    c.key(171, "in", right=lie)
    c.mark("bounce", 171)
    c.key(175, "out", right=(R.add(lie[0], (0, 0.2, 0.05)), (-0.8, -0.04, -0.6), lie[2]), hips=(-0.23, -0.9, -0.32, -9, 46, -1), chest=(-14, 22, -3))
    c.key(179, "in", right=lie, hips=(-0.25, -1.0, -0.35, -11, 48, -1), chest=(-17, 23, -3))
    c.key(190, "linear", right=lie, hips=(-0.25, -1.03, -0.35, -10, 46, -1), chest=(-15, 22, -3), head=(8, 0, 0),
          left_foot=ball(-1.4, -1.15, 42), right_foot=ball(0.65, 0.85, -6, 30))
    c.mark("recover", 186)
    c.key(203, right=((1.15, 0.25, -1.5), (0.5, 0.5, -0.7)), hips=(0.08, -0.6, -0.05, 2, -24, 2), chest=(4, -8, 3), head=(0, 0, 0))
    c.key(200, right_foot=HOME_R, left_foot=ball(-1.4, -1.15, 42))
    c.key(213, left_foot=HOME_L, right=((1.35, 0.5, -1.05), (0.5, 0.82, 0.2)))
    c.key(210, left=BELT)
    c.guard(226, "inout")
    return c


CLIPS = [m1_1, m1_2, m1_3, m1_4, m1_5, q, e, r, c_, x]
