"""The clips of the terran race. How to write one: docs/combat/AUTHORING.md

Sword and shield, carried like masonry: a foot is planted, the hips turn on it, the shield or the sword arrives last.
Whatever arm does not strike is thrown the other way as a counterweight. Every follow-through is the next wind-up.
Hands are written as if the hips stood at home, so they sink, lunge and rise with the body; turning is absolute."""
import hashlib
import json
import os
from math import cos, radians, sin

import clip as C
import rigmath as R
from clip import Clip, _sample

WEAPON = "sword_shield"
# the same numbers as stance.ready in Data/Kits/terran.luau, change both together
C.GUARDS["terran:sword_shield"] = {
    "hips": [0.05, -0.5, 0.08, -4, -28, 1], "chest": [-5, 8, 2], "grip": 0,
    "right": [[1.8, -0.35, -0.5], [0.42, 0.72, -0.55]], "left": [[-1.15, -0.2, -1.2], [0.97, 0, -0.24], [0, -1, 0]],
    "right_foot": [0.95, 0.75, 0, -42, 0], "left_foot": [-0.8, -0.8, 0, 6, 0]}
FAR = 3.46                                           # from the hand to the tip
REACH = 1.55                                         # shoulder to wrist, a little short of straight


def ball(x, z, turn=0, heel=0, lift=0):
    """A foot by where its ball stands. Feet pivot on the ball, so turning one in place does not slide it."""
    a = radians(turn)
    return (x + 0.4 * sin(a), z + 0.4 * cos(a), lift, turn, heel)


def shield(x, y, z, face, up=(0, 1, 0)):
    """The left hand by where the shield is, where its front looks and where its top is."""
    face = R.unit(face)
    up = R.unit(R.sub(up, R.mul(face, R.dot(up, face))))
    return ((x, y, z), R.cross(face, up), R.mul(up, -1))


def sword(x, y, z, ax, ay, az, *push):
    return ((x, y, z), (ax, ay, az), *push)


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


def _soft(line, rounds):
    for _ in range(rounds):
        line = [R.mul(R.add(R.add(line[max(0, f - 1)], line[min(len(line) - 1, f + 1)]), R.mul(line[f], 2)), 1 / 4)
                for f in range(len(line))]
    return line


BUTT = C.butt(WEAPON)
SOLID = ("Head", "UpperTorso", "LowerTorso", "RightUpperLeg", "LeftUpperLeg", "RightLowerLeg", "LeftLowerLeg")
ELBOW, KNEE = (0.45, -0.75, -0.5), (0, -1, -0.15)


class Stone(Clip):
    """A Clip whose hands travel with the hips, never over-reach, and strike along one smooth curve (sweep).
    It also keeps itself clean: hips come down when a leg is too short, a lifted foot stays within reach, the sword is
    led around the body, elbows and knees point where a turning limb carries them, so they never flip over."""

    def __init__(self, name, length):
        super().__init__(name, WEAPON, length)
        self.heels, self.rolls, self.care = True, [], None

    # ---- writing
    def guard(self, frame, ease=None, turns=0, **changes):
        pose = {**C.guard(self.weapon), **changes}
        for name in ("right", "left"):
            pose[name] = (R.sub(pose[name][0], pose["hips"][:3]), *pose[name][1:])
        return super().guard(frame, ease, turns, **{**changes, "right": pose["right"], "left": pose["left"]})

    def follow(self, other, frame):
        """Begin where the combo hit before this one opens, whole turns taken off."""
        pose = other.sample(frame)
        upper = R.torso(pose["hips"], pose["chest"])[1]
        h = pose["hips"]
        turns = round(h[4] / 360) * 360
        pose["hips"] = (*h[:4], h[4] - turns, h[5])
        for name in C.REST:
            if not name.endswith(("elbow", "knee")):
                self.key(0, pin=True, **{name: upper.inv() * pose[name] if name in C.HANDS else pose[name]})
        return self

    def stay(self, frame, *feet):
        """The foot is still where its last key put it."""
        for foot in feet or ("right_foot", "left_foot"):
            self.key(frame, **{foot: [k for k in self.tracks[foot] if k[0] <= frame][-1][1]})
        return self

    def step(self, foot, a, b, to, lift=0.42):
        """Stands until a, is lifted clear of the floor and set down flat at its new place on b."""
        self.stay(a, foot)
        x, z, _, turn, _ = _sample(self._track(foot), a)
        mid = tuple(p + (q - p) * 0.55 for p, q in zip((x, z), to))
        self.key((a + b) // 2, "out", **{foot: (*mid, lift, (turn + to[3]) / 2, 0)})
        return self.key(b, "in", **{foot: to})

    def sweep(self, hand, start, hit, end, before, at, after, power=2.6, settle=2.6, lead=0.0):
        """One stroke as a curve through poses of the hand: it gains speed all the way to `at` on frame hit, then runs
        out through after. A sword leads with its edge, a shield keeps the turn it was given."""
        points = [*before, at, *after]
        steps, far = 60, FAR if hand == "right" else 1.0
        dense = []
        for i in range((len(points) - 1) * steps + 1):
            part = [_spline([q[k] for q in points], i / steps) for k in range(len(at))]
            dense.append((part[0], *(R.unit(p) for p in part[1:])))
        ends = [R.add(d[0], R.mul(d[1], far)) if hand == "right" else d[0] for d in dense]
        run = [0.0]
        for a, b in zip(ends, ends[1:]):
            run.append(run[-1] + R.size(R.sub(b, a)))
        mid = run[len(before) * steps]

        def place(length):
            i = next((k for k in range(1, len(run)) if run[k] >= length), len(run) - 1)
            x = (length - run[i - 1]) / max(run[i] - run[i - 1], 1e-9)
            now = [tuple(u + (v - u) * x for u, v in zip(p, q)) for p, q in zip(dense[i - 1], dense[i])]
            lo, hi = max(0, i - 25), min(len(dense) - 1, i + 25)
            return now, R.unit(R.sub(dense[hi][1], dense[lo][1]))

        def gone(u):
            return mid * (lead * u + (1 - lead) * u ** power)
        last = mid - gone((hit - start - 1) / (hit - start))
        while settle > 1 and (run[-1] - mid) * (1 - (1 - 1 / (end - hit)) ** settle) > last * 0.75:
            settle -= 0.05
        side, push, first = 1, None, None
        if hand == "right" and len(at) == 2:
            path = [place(mid * k / 12) for k in range(13)]
            side = 1 if sum(R.dot(edge, R.sub(p[0], (0.9, 0.5, 0))) for p, edge in path) >= 0 else -1
        for f in range(start, end + 1):
            length = gone((f - start) / (hit - start)) if f <= hit else \
                mid + (run[-1] - mid) * (1 - (1 - (f - hit) / (end - hit)) ** settle)
            now, edge = place(length)
            if hand == "right" and len(at) == 2:
                edge = R.mul(edge, side)
                if push is None or f <= hit:
                    push = edge
                elif R.dot(edge, push) > 0.5:
                    push = R.unit(R.add(push, edge))
                first = first or push
                now = (*now, push)
            self.key(f, "linear", pin=True, **{hand: tuple(now)})
        if first:
            self.rolls.append((start, first, end, push))
        return self

    def blow(self, frame):
        """The mark of a hit whose keys sweep() already wrote."""
        return self.mark(f"hit{1 + sum(1 for m in self.marks if m.startswith('hit'))}", frame)

    def yaw(self, frame):
        return _sample(self._track("hips"), frame)[4]

    def pivot(self, foot, a, b, x, z, offset=0, heel=10):
        """The foot turns on its ball with the hips."""
        for f in range(a, b + 1):
            self.key(f, "linear", **{foot: ball(x, z, self.yaw(f) + offset, heel)})
        return self

    def unwind(self, frame, *feet):
        """The same foot, counted from zero again after a whole turn."""
        for foot in feet:
            x, z, up, turn, heel = _sample(self._track(foot), frame)
            self.key(frame + 1, "linear", **{foot: (x, z, up, (turn + 180) % 360 - 180, heel)})
        return self

    # ---- reading
    def _resolve(self):
        if self.baked:
            return self.baked
        kept, hips = self.tracks, self._track("hips")
        self.tracks = dict(kept)
        for name in ("right", "left"):
            keys = []
            for frame, value, *rest in kept[name]:
                if not isinstance(value, R.CF) and not isinstance(value[-1], str):
                    if name == "right" and len(value) == 2:
                        # before and after a stroke the hand keeps the turn it has in it, or the blade would roll over
                        for start, first, end, last in self.rolls:
                            if start - 12 <= frame < start:
                                value = (*value, first)
                            elif end < frame <= end + 14 and frame < self.length:
                                value = (*value[:2], last)
                    value = (R.add(value[0], _sample(hips, frame)[:3]), *value[1:])
                keys.append((frame, value, *rest))
            self.tracks[name] = keys
        try:
            return super()._resolve()
        finally:
            self.tracks = kept

    def key(self, *a, **k):
        self.care = None
        return super().key(*a, **k)

    def _bare(self, frame):
        pose = super().sample(frame)
        return self._within(pose)

    @staticmethod
    def _within(pose):
        """Hands come along their arm until it is long enough, or no longer folded shut."""
        upper = R.torso(pose["hips"], pose["chest"])[1]
        for name, side in (("right", "Right"), ("left", "Left")):
            hand, shoulder = pose[name], upper.point(R.c0(side + "Shoulder"))
            arm = R.sub(hand.point(R.c1(side + "Wrist")), shoulder)
            far = R.size(arm)
            pose[name] = hand.at(R.sub(hand.p, R.mul(R.unit(arm), far - R.clamp(far, 0.72, REACH))))
        return pose

    def _poles(self, pose):
        lower, upper = R.torso(pose["hips"], pose["chest"])
        for name, side, m in (("right", "Right", 1), ("left", "Left", -1)):
            arm = upper.back(R.sub(pose[name].p, upper.point(R.c0(side + "Shoulder"))))
            if pose[name + "_elbow"] == C.REST[name + "_elbow"]:
                pose[name + "_elbow"] = _carried((ELBOW[0] * m, *ELBOW[1:]), C.REST[name + "_elbow"], arm)
            foot = R.sole(pose[name + "_foot"], (0, R.CF())).p
            leg = lower.back(R.sub(foot, lower.point(R.c0(side + "Hip"))))
            if pose[name + "_knee"] == C.REST[name + "_knee"]:
                pose[name + "_knee"] = _carried(KNEE, C.REST[name + "_knee"], leg)
        return pose

    def _cared(self, pose, f):
        shift, right_foot, left_foot, push = (line[f] for line in self.care)
        pose["hips"] = (*R.add(pose["hips"][:3], shift), *pose["hips"][3:])
        for name in C.HANDS:
            pose[name] = pose[name].at(R.add(pose[name].p, shift))
        pose["right"] = pose["right"].at(R.add(pose["right"].p, push))
        for name, by in (("right_foot", right_foot), ("left_foot", left_foot)):
            x, z, up, turn, heel = pose[name]
            pose[name] = (x + by[0], z + by[2], max(0, up + by[1]), turn, heel)
        return self._poles(self._within(pose))

    ROUNDS = 16

    def _look_after(self):
        """Worked out by trying, once per version of a clip: it takes some seconds."""
        n = self.length + 1
        zero = [(0.0, 0.0, 0.0)] * n
        self.care = [zero, zero, zero, zero]
        plain = [self._bare(f) for f in range(n)]

        def told(value):
            return [told(v) for v in value] if isinstance(value, (list, tuple)) else \
                [told(v) for v in (value.p, value.quat())] if isinstance(value, R.CF) else round(value, 4) + 0.0
        name = hashlib.md5(json.dumps(["5", [[told(v) for v in p.values() if not isinstance(v, str)] for p in plain]]).encode()).hexdigest()
        saved = os.path.join(C.HERE, "out", "clean", f"terran_{name}.json")
        if os.path.exists(saved):
            with open(saved) as f:
                self.care = json.load(f)
            return
        edge = [min(1, f / 5, (n - 1 - f) / 5) for f in range(n)]
        for _ in range(self.ROUNDS):
            raw = [self._cared(dict(plain[f]), f) for f in range(n)]
            shift, away, clean = list(zero), list(zero), True
            feet = {"right_foot": list(zero), "left_foot": list(zero)}
            sides = {}
            for f, pose in enumerate(C.lift_heels(raw)):
                miss = {}
                body = R.forward(R.solve(pose, sides, miss))
                for name, side in (("right_foot", "Right"), ("left_foot", "Left")):
                    gap = miss[side + "Foot"]
                    if gap < 0.03:
                        continue
                    clean = False
                    hip = body[side + "UpperLeg"].point(R.c1(side + "Hip"))
                    way = R.unit(R.sub(R.sole(pose[name], (0, R.CF())).p, hip))
                    if raw[f][name][2] > 0.1:
                        feet[name][f] = R.mul(way, -gap)
                    else:
                        shift[f] = R.add(shift[f], R.mul((way[0], way[1] * 0.3, way[2]), gap * 1.5))
                hand = body["RightHand"] * R.CF(R.WEAPON_AT)
                worst = 0.0
                for t in (-BUTT, -0.75, 0.8, 1.2, 1.7, 2.2, 2.8, 3.4):
                    p = hand.point((0, 0, -t))
                    for part in SOLID:
                        box = body[part]
                        v = box.back(R.sub(p, box.p))
                        room = [d / 2 + 0.06 - abs(q) for q, d in zip(v, R.SIZES[part])]
                        if min(room) > max(worst, 0.02):
                            k = room.index(min(room))
                            worst = min(room)
                            away[f] = R.mul((box.x, box.y, box.z)[k], worst * (1 if v[k] > 0 else -1))
                clean = clean and worst == 0
            if clean:
                break
            more = [_soft(shift, 6), _soft(feet["right_foot"], 1), _soft(feet["left_foot"], 1), _soft(away, 3)]
            self.care = [[R.add(a, R.mul(b, 1.3 * e)) for a, b, e in zip(old, new, edge)] for old, new in zip(self.care, more)]
        self.care = [[[round(c, 5) for c in v] for v in line] for line in self.care]
        os.makedirs(os.path.dirname(saved), exist_ok=True)
        with open(f"{saved}.{os.getpid()}", "w") as f:
            json.dump(self.care, f)
        os.replace(f"{saved}.{os.getpid()}", saved)

    def sample(self, frame, resolved=True):
        if not resolved:
            return super().sample(frame, False)
        if self.care is None:
            self._look_after()
        return self._cared(self._bare(frame), round(frame))


FRONT = (-0.24, 0, -0.97)


def m1_1():
    """Hew: the front foot stamps, then a short steep cut falls over the rim of the shield."""
    c = Stone("m1_1", 48)
    c.guard(0)
    c.key(3, "out", hips=(0.2, -0.42, 0.25, 1, -40, 4), chest=(6, -20, 6), head=(0, 4, -3),
          right=sword(1.75, 1.35, 0.1, 0.42, 0.8, 0.42), left=shield(-0.85, 0.42, -1.45, (-0.1, 0, -1), (0.1, 1, 0)))
    c.key(8, hips=(0.24, -0.4, 0.32, 2, -45, 4), chest=(9, -26, 8), head=(0, 6, -4))
    c.mark("windup", 8)
    c.stay(3, "left_foot").key(7, "out", left_foot=ball(-0.8, -1.7, 4, 0, 0.5))
    c.key(11, "in", left_foot=ball(-0.85, -1.82, 6))
    c.mark("step", 11)
    c.key(12, "in", hips=(0.05, -0.62, -0.35, -5, -12, 0))
    c.key(12, "in", chest=(-4, -10, 2))
    c.key(14, "out", hips=(-0.09, -0.72, -0.59, -8, 7, -3))
    c.sweep("right", 7, 15, 22,
            [sword(1.65, 1.55, 0.15, 0.45, 0.62, 0.64), sword(1.6, 1.55, -0.5, 0.42, 0.9, -0.1)],
            sword(1.42, 0.68, -1.42, 0.5, 0.24, -0.83),
            [sword(0.4, -0.1, -1.75, -0.3, -0.42, -0.85), sword(-0.35, -0.35, -1.6, -0.86, -0.32, -0.4)])
    c.mark("trail_on", 11)
    c.blow(15)
    c.key(15, "linear", hips=(-0.1, -0.74, -0.62, -9, 10, -3), chest=(-13, 14, -6), head=(4, 0, 0))
    c.key(10, left=shield(-1.05, 0.4, -1.4, (-0.3, 0, -1), (0.1, 1, 0)))
    c.key(16, "in", left=shield(-2.0, 0.15, -0.15, (-0.9, 0, -0.45), (-0.2, 1, 0)))
    c.key(20, "out", hips=(-0.16, -0.8, -0.72, -11, 24, -5), chest=(-15, 26, -9),
          left=shield(-2.0, 0.7, 0.4, (-0.95, 0, 0.05), (-0.25, 1, 0)))
    c.stay(12, "right_foot").key(18, "out", right_foot=ball(0.95, 0.4, -30, 26))
    c.mark("trail_off", 20)
    c.key(28, "linear", hips=(-0.17, -0.78, -0.7, -10, 28, -5), chest=(-13, 30, -9),
          right=sword(-0.4, -0.33, -1.58, -0.89, -0.28, -0.36), left=shield(-1.95, 0.75, 0.5, (-0.95, 0, 0.15), (-0.28, 1, 0)))
    c.mark("recover", 28)
    c.key(38, hips=(-0.02, -0.62, -0.25, -5, -8, 0), chest=(-6, 10, 0), right=sword(1.25, -0.5, -1.35, 0.1, 0.25, -0.96),
          left=shield(-1.6, -0.05, -0.85, (-0.6, 0, -0.8)))
    c.step("left_foot", 31, 42, ball(-0.8, -1.2, 6))
    c.stay(42, "left_foot")
    c.key(42, right_foot=ball(0.95, 0.4, -36, 6))
    c.guard(48, "inout")
    return c


def m1_2():
    """Gate: the shield, left behind on the left, is swung shut like a door with the hips behind it."""
    c = Stone("m1_2", 50)
    c.follow(m1_1(), 26)
    c.key(4, "out", hips=(-0.15, -0.7, -0.55, -6, 38, -5), chest=(-8, 32, -8), head=(0, -6, 3),
          left=shield(-1.95, 0.1, 0.65, (-0.9, 0.05, 0.1), (-0.35, 1, 0)), right=sword(-0.1, -0.25, -1.65, -0.76, 0.0, -0.65))
    c.key(8, "linear", hips=(-0.15, -0.62, -0.55, -6, 42, -5), chest=(-8, 35, -8))
    c.mark("windup", 7)
    c.step("right_foot", 1, 10, ball(1.15, -0.55, -20))
    c.mark("step", 10)
    c.key(12, "in", hips=(0.05, -0.8, -0.75, -8, 4, 0))
    c.key(13, "in", chest=(-8, 4, 0))
    c.sweep("left", 5, 15, 21,
            [shield(-1.95, 0.15, 0.7, (-0.9, 0.05, -0.2), (-0.35, 1, 0)), shield(-2.05, 0.55, -0.6, (-0.35, 0.05, -1), (-0.1, 1, 0))],
            shield(-0.75, 1.3, -1.65, (0.3, 0.1, -1), (0.42, 1, 0)),
            [shield(0.6, 1.1, -1.7, (0.8, 0.05, -0.7), (0.5, 1, 0)), shield(0.78, 0.95, -1.42, (0.95, 0, -0.45), (0.55, 1, 0))],
            power=2.5)
    c.mark("trail_on", 10)
    c.blow(15)
    c.sweep("right", 5, 15, 21, [sword(-0.1, -0.25, -1.65, -0.76, 0.0, -0.65), sword(1.4, -0.7, -1.7, 0.3, 0.0, -0.93),
                                 sword(1.9, -0.75, -1.0, 0.7, 0.05, -0.7)],
            sword(2.0, -0.7, -0.3, 0.9, 0.25, -0.3), [sword(1.9, -0.65, 0.05, 0.92, 0.35, 0.05)], power=1.9)
    c.key(15, "linear", hips=(0.22, -0.66, -0.95, -8, -24, 4), chest=(-6, -22, 6), head=(0, 0, 0))
    c.key(20, "out", hips=(0.3, -0.72, -0.98, -8, -38, 5), chest=(-6, -32, 8))
    c.stay(10, "left_foot").key(18, "out", left_foot=ball(-0.85, -1.95, -16, 14))
    c.mark("trail_off", 19)
    c.key(29, "linear", hips=(0.31, -0.78, -0.94, -7, -41, 5), chest=(-6, -34, 8),
          left=shield(0.7, 0.85, -1.45, (0.9, 0, -0.5), (0.5, 1, 0)), right=sword(1.88, -0.62, 0.1, 0.9, 0.38, 0.1))
    c.mark("recover", 29)
    c.key(39, hips=(0.1, -0.6, -0.4, -5, -34, 2), chest=(-5, -8, 4), left=shield(-0.75, 0.1, -1.45, (0.05, 0, -1), (0.12, 1, 0)),
          right=sword(1.95, -0.6, 0.1, 0.8, 0.35, 0.0))
    c.stay(29, "right_foot").key(38, right_foot=ball(0.95, 0.4, -40))
    c.stay(37, "left_foot").key(46, left_foot=ball(-0.8, -1.2, 6))
    c.guard(50, "inout")
    return c


def m1_3():
    """Delve: folds up low behind the shield, then the door flies open and the point goes through."""
    c = Stone("m1_3", 56)
    c.follow(m1_2(), 28)
    low = (0, -1, 0)
    c.key(6, "out", hips=(0.3, -1.02, -0.3, -4, -46, 5), chest=(-10, -26, 6), head=(4, 4, 0),
          right=sword(1.7, -0.1, 0.75, 0.12, 0.05, -1, low))
    c.key(8, "inout", left=shield(-0.5, 0.65, -1.55, (0.05, 0.1, -1), (0.15, 1, 0)))
    c.key(11, "linear", hips=(0.32, -1.1, -0.2, -5, -52, 5), chest=(-11, -28, 6))
    c.mark("windup", 9)
    c.stay(5, "left_foot").key(10, "out", left_foot=ball(-0.8, -2.1, 0, 0, 0.45))
    c.key(14, "in", left_foot=ball(-0.8, -2.4, 4))
    c.mark("step", 14)
    c.mark("trail_on", 14)
    c.key(15, "in", hips=(0.1, -0.85, -0.95, -8, -14, 1))
    c.key(16, "in", chest=(-9, -8, 2))
    c.key(14, "in", left=shield(-0.95, 0.55, -1.5, (-0.35, 0.05, -1), (0, 1, 0)))
    c.key(18, "linear", hips=(-0.4, -0.86, -1.42, -11, 26, 8), chest=(-8, 18, 9), head=(2, 0, 0))
    c.sweep("right", 14, 18, 22, [sword(1.7, -0.08, 1.2, 0.12, 0.05, -1, low), sword(1.65, 0.4, -0.45, 0.2, 0.1, -1, low), sword(1.62, 0.75, -1.0, 0.38, 0.25, -0.9, low)],
            sword(1.5, 1.0, -1.3, 0.5, 0.36, -0.79, low), [sword(1.48, 1.15, -1.35, 0.5, 0.42, -0.76, low)], power=1.9)
    c.blow(18)
    c.key(18, "in", left=shield(-2.05, 0.5, 0.1, (-0.95, 0, -0.2), (-0.3, 1, 0)))
    c.stay(12, "right_foot").key(19, "out", right_foot=ball(1.05, -0.45, -34, 36))
    c.key(22, "out", hips=(-0.45, -0.94, -1.5, -13, 31, 8), chest=(-9, 22, 10),
          left=shield(-1.95, 0.45, 0.6, (-0.95, 0, 0.15), (-0.4, 1, 0)))
    c.mark("trail_off", 21)
    c.key(32, "linear", hips=(-0.45, -0.96, -1.46, -12, 33, 8), chest=(-8, 24, 10), right=sword(1.45, 1.05, -1.3, 0.48, 0.36, -0.8, low))
    c.mark("recover", 32)
    c.key(43, hips=(0, -0.7, -0.6, -6, -4, 0), chest=(-6, 4, 0), right=sword(1.75, -0.25, -1.1, 0.25, 0.4, -0.88, low),
          left=shield(-1.6, 0, -0.8, (-0.6, 0, -0.8)))
    c.step("left_foot", 34, 44, ball(-0.8, -1.2, 6))
    c.step("right_foot", 44, 53, C.guard(WEAPON)["right_foot"])
    c.guard(56, "inout")
    return c


def m1_4():
    """Breach: a backhand cut knocks the guard aside, the boot goes through the gap."""
    c = Stone("m1_4", 70)
    c.follow(m1_3(), 31)
    c.key(5, "out", hips=(-0.1, -0.92, -1.15, -8, 40, -4), chest=(-8, 30, -8), head=(0, -4, 2),
          left=shield(-1.9, 0.1, 0.35, (-0.95, 0, -0.1), (-0.3, 1, 0)))
    c.key(4, right=sword(0.75, 0.35, -1.85, -0.3, 0.12, -0.94, (0.5, -0.85, 0)))
    c.key(8, "linear", hips=(-0.1, -0.95, -1.1, -8, 44, -4), chest=(-8, 32, -8))
    c.mark("windup", 7)
    c.step("right_foot", 2, 11, ball(1.0, -0.9, -24, 8))
    c.key(12, "in", hips=(-0.1, -0.8, -1.25, -5, 8, 0))
    c.key(13, "in", chest=(-4, 6, 0))
    c.sweep("right", 8, 15, 22, [sword(-0.05, -0.08, -1.75, -0.8, 0.0, -0.6), sword(0.75, 0.15, -1.7, -0.3, 0.02, -0.95)],
            sword(1.6, 0.6, -1.3, 0.62, 0.22, -0.74),
            [sword(2.1, 1.0, -0.2, 0.85, 0.5, 0.15), sword(1.95, 1.15, 0.35, 0.68, 0.6, 0.42)])
    c.mark("trail_on", 10)
    c.blow(15)
    c.key(15, "linear", hips=(-0.12, -0.62, -1.3, -2, -12, 2), chest=(0, -14, 5), head=(0, 0, 0),
          left=shield(-1.4, 0.2, -1.1, (-0.35, 0, -1), (-0.1, 1, 0)))
    c.mark("trail_off", 20)
    # the knee comes up beside the shield, the body leans away from it
    c.key(20, "out", hips=(-0.5, -0.4, -1.15, 6, -16, 12), chest=(4, -16, 10),
          left=shield(-1.75, 0.55, -0.75, (-0.7, 0, -0.75), (-0.2, 1, 0)))
    c.stay(14, "right_foot").key(18, "in", right_foot=(1.2, -1.1, 0.7, -24, 0))
    c.key(21, "out", right_foot=(1.2, -1.75, 1.35, -14, -20))
    c.key(22, "linear", right_foot=(1.0, -2.0, 1.6, -8, -34), hips=(-0.55, -0.36, -1.1, 7, -17, 13), chest=(6, -14, 12))
    c.key(24, "in", hips=(-0.62, -0.31, -1.25, 6, -2, 16))
    c.key(23, "linear", right_foot=(1.0, -1.85, 1.7, -8, -40))
    c.key(26, "linear", right_foot=(2.5, -3.9, 2.7, -14, -98), hips=(-0.75, -0.22, -1.7, 4, 40, 26), chest=(-2, -14, 14), head=(-4, 0, -6))
    c.striker(2, "RightFoot")
    c.hit(26, "in", right=sword(1.0, 2.2, 0.3, 0.45, 0.75, 0.45))
    c.key(26, "in", left=shield(-2.2, 0.0, 0.4, (-0.9, 0.05, -0.35), (-0.35, 1, 0)))
    c.key(30, "linear", right_foot=(2.5, -3.92, 2.67, -14, -97), hips=(-0.75, -0.24, -1.75, 4, 42, 26), chest=(-3, -13, 14))
    c.key(35, "inout", right_foot=(0.9, -2.7, 0.8, -14, -50), hips=(-0.2, -0.5, -1.5, 5, 6, 6))
    c.key(39, "in", right_foot=ball(1.0, -2.25, -14))
    c.mark("step", 39)
    c.key(41, "out", hips=(0.2, -0.85, -1.5, -8, -14, 2), chest=(-10, -12, 4), head=(0, 0, 0),
          right=sword(1.9, -0.1, 0.45, 0.8, 0.0, 0.55), left=shield(-1.0, 0.2, -1.4, (-0.05, 0, -1), (0.1, 1, 0)))
    c.key(44, "linear", hips=(0.2, -0.88, -1.48, -8, -18, 2), chest=(-10, -14, 4))
    c.stay(39, "left_foot")
    c.mark("recover", 44)
    c.key(54, hips=(0.1, -0.6, -0.7, -5, -24, 1), chest=(-6, 0, 2), right=sword(1.95, -0.35, -0.2, 0.75, 0.5, -0.2))
    c.step("right_foot", 45, 55, ball(1.0, 0.3, -40))
    c.step("left_foot", 54, 65, C.guard(WEAPON)["left_foot"])
    c.guard(70, "inout")
    return c


def m1_5():
    """Millstone: coils to the right, then the whole body turns once round the front foot and the shield comes with it."""
    c = Stone("m1_5", 80)
    c.follow(m1_4(), 43)
    c.key(6, "out", hips=(0.35, -0.95, -1.35, -8, -48, 4), chest=(-8, -34, 8), head=(0, 10, -4),
          left=shield(0.3, 0.55, -1.5, (0.7, 0, -0.7), (0.25, 1, 0)), right=sword(1.7, 0.0, 0.75, 0.45, 0.25, 0.86))
    c.key(12, "linear", hips=(0.4, -1.0, -1.35, -9, -56, 4), chest=(-9, -38, 8))
    c.mark("windup", 11)
    # one push that never lets up: every frame turns further than the one before
    for f in range(13, 29):
        x = (f - 12) / 16
        c.key(f, "linear", hips=(0.4 - 0.3 * x, -1.0 + 0.55 * x - 0.28 * x * x, -1.35 - 0.35 * x, -9 + 4 * x, -56 + 384 * x ** 2.5, 4 - 10 * x),
              chest=(-9 + 5 * x, -38 + 14 * x + 30 * max(0, (x - 0.7) / 0.3) ** 1.5, 8 - 16 * x))
    c.key(33, "out", hips=(0.0, -0.95, -1.72, -9, 384, -6), chest=(-8, 24, -8))
    # arms ride on the chest: the shield is held in, then swings out on its own weight
    c.key(16, "linear", left=((0.15, 0.75, -1.62), (0.75, 0, 0.5), (0, -1, 0), "chest"),
          right=((1.6, -0.2, 0.2), (0.5, 0.25, 0.8), "chest"))
    c.key(23, "linear", left=((-1.3, 0.35, -1.45), (0.95, 0.05, -0.1), (0.1, -1, 0), "chest"),
          right=((1.6, -0.2, 0.35), (0.35, 0.3, 0.87), "chest"))
    c.striker(1, "LeftHand")
    c.hit(28, "in", left=((-2.1, 0.75, -1.05), (0.72, 0.1, -0.68), (0.3, -1, 0), "chest"),
          right=((2.0, 0.1, 0.1), (0.9, 0.3, 0.3), "chest"))
    c.key(33, "out", left=((-2.3, 0.65, -0.1), (-0.3, 0.1, -0.93), (0.4, -1, 0), "chest"),
          right=((2.05, 0.15, 0.1), (0.92, 0.3, 0.2), "chest"))
    c.mark("trail_on", 20)
    c.mark("trail_off", 32)
    c.key(17, "linear", gaze=1)
    c.key(19, "linear", gaze=0)
    c.key(23, "linear", gaze=0)
    c.key(30, "linear", gaze=1, head=(0, 0, 0))
    c.pivot("right_foot", 13, 31, 1.0, -2.25, 34, 10)
    c.unwind(31, "right_foot")
    c.stay(13, "left_foot")
    # the free leg is swung round by the hips and stamps down as the shield lands
    for f in range(16, 27):
        x = (f - 16) / 10
        h = _sample(c._track("hips"), f)
        a = radians(h[4] + 125 - 55 * x)
        far = 1.0 + 0.45 * sin(3.1416 * x)
        c.key(f, "linear", left_foot=(h[0] - far * sin(a), h[2] - far * cos(a), 0.25 + 0.4 * sin(3.1416 * x), h[4] + 20 - 14 * x, -30 * x))
    c.key(28, "in", left_foot=ball(-0.9, -2.5, 366))
    c.mark("step", 28)
    c.stay(31, "left_foot")
    c.unwind(31, "left_foot")
    c.key(46, "linear", hips=(0.0, -1.0, -1.7, -9, 390, -6), chest=(-8, 28, -8))
    c.key(46, "linear", left=((-2.3, 0.6, 0.0), (-0.38, 0.1, -0.9), (0.4, -1, 0), "chest"),
          right=((2.0, 0.1, 0.15), (0.9, 0.26, 0.28), "chest"))
    c.mark("recover", 46)
    c.key(60, hips=(0.05, -0.65, -0.9, -5, 346, 0), chest=(-6, 8, 0), left=shield(-1.6, 0.05, -0.85, (-0.6, 0, -0.8)),
          right=sword(1.95, -0.4, 0.1, 0.8, 0.45, 0.2))
    c.step("left_foot", 47, 57, ball(-0.85, -1.4, 6))
    c.step("right_foot", 56, 67, ball(1.0, 0.35, -42))
    c.step("left_foot", 67, 77, C.guard(WEAPON)["left_foot"])
    c.guard(80, "inout", turns=1)
    return c


def q():
    """Landslide: loads on the back leg, leaves the ground for a moment and arrives shoulder first, then heaves."""
    c = Stone("q", 70)
    c.guard(0)
    c.key(4, "out", hips=(0.2, -0.8, 0.35, -5, 12, 3), chest=(-6, 18, 4), head=(0, -4, 0),
          left=shield(-1.6, 0.1, -0.35, (-0.6, 0, -0.8), (-0.15, 1, 0)), right=sword(1.95, -0.25, -0.1, 0.8, 0.3, -0.5))
    c.key(11, hips=(0.25, -1.0, 0.45, -8, 20, 3), chest=(-9, 22, 4))
    c.mark("windup", 7)
    c.stay(6, "left_foot").key(11, "out", left_foot=(-0.75, -1.0, 0.35, 4, 0))
    c.stay(11, "right_foot").key(14, "in", right_foot=ball(0.95, 0.4, -40, 45))
    c.key(17, "out", right_foot=(1.05, 0.6, 0.35, -36, 30))
    c.key(16, "linear", left_foot=(-0.7, -2.1, 0.6, 2, -30))
    c.key(20, "in", left_foot=ball(-0.7, -2.35, 0))
    c.mark("push", 12)
    c.mark("step", 20)
    c.key(17, "in", hips=(0.1, -0.5, -0.8, -14, -14, 2), chest=(-10, 0, 4))
    c.key(20, "linear", hips=(-0.05, -0.75, -1.45, -18, -40, 4), chest=(-8, -24, 8), head=(6, 6, 0))
    c.sweep("left", 11, 20, 24, [shield(-1.6, 0.05, -0.3, (-0.6, 0, -0.8), (-0.15, 1, 0)), shield(-1.2, 0.3, -1.1, (-0.15, 0.05, -1), (0.1, 1, 0))],
            shield(-0.6, 0.3, -1.72, (0.12, 0.1, -1), (0.15, 1, 0)), [shield(-0.6, 0.38, -1.75, (0.12, 0.15, -1), (0.15, 1, 0))], power=3)
    c.sweep("right", 12, 20, 26, [sword(1.95, -0.25, -0.1, 0.8, 0.3, -0.5), sword(2.05, -0.05, 0.3, 0.95, 0.05, 0.25)],
            sword(1.85, -0.35, 0.85, 0.55, -0.3, 0.78), [sword(1.75, -0.4, 0.95, 0.4, -0.3, 0.86)], power=2.2)
    c.mark("trail_on", 14)
    c.blow(20)
    c.step("right_foot", 20, 27, ball(1.05, -0.4, -34, 24), 0.2)
    c.key(25, "linear", hips=(-0.05, -0.92, -1.5, -19, -44, 4), chest=(-10, -26, 8))
    # and up: whoever is on the shield goes with it
    c.key(33, "out", hips=(0, -0.74, -1.65, -8, -30, 6), chest=(4, -20, 10), head=(0, 4, 0), left=shield(-0.6, 0.72, -1.95, (0.1, 0.35, -1), (0.3, 1, 0.2)))
    c.mark("heave", 28)
    c.mark("trail_off", 24)
    c.key(44, "linear", hips=(0, -0.8, -1.6, -8, -32, 6), chest=(3, -21, 10), left=shield(-0.65, 0.62, -1.92, (0.1, 0.32, -1), (0.32, 1, 0.2)),
          right=sword(1.8, -0.35, 0.85, 0.45, -0.25, 0.86))
    c.mark("recover", 42)
    c.key(56, hips=(0.05, -0.62, -0.6, -5, -28, 1), chest=(-5, 2, 2), left=shield(-1.05, 0.1, -1.4, (-0.1, 0, -1), (0.05, 1, 0)),
          right=sword(1.95, -0.45, 0.0, 0.85, 0.4, -0.05))
    c.step("left_foot", 44, 55, ball(-0.8, -1.2, 6))
    c.step("right_foot", 55, 66, C.guard(WEAPON)["right_foot"])
    c.guard(70, "inout")
    return c


def e():
    """Mountain's Oath: the sword rings on the shield, both go up to the sky, then the shield is planted and holds."""
    c = Stone("e", 112)
    c.guard(0)
    c.key(4, "out", hips=(0.12, -0.35, 0.15, 2, -34, 3), chest=(6, -14, 4), left=shield(-0.75, 0.25, -1.4, (0.15, 0, -1), (0.05, 1, 0)),
          right=sword(1.95, 0.85, -0.3, 0.8, 0.6, 0.1))
    c.key(8, hips=(0.14, -0.36, 0.2, 3, -38, 3), chest=(8, -18, 4))
    c.key(13, "strike", hips=(0, -0.5, -0.1, -4, -12, 0), chest=(-6, 2, -2), right=sword(1.15, 0.35, -1.7, -0.68, 0.42, -0.6),
          left=shield(-0.85, 0.3, -1.45, (0.15, 0, -1), (0, 1, 0)))
    c.mark("clang", 13)
    c.key(17, "out", right=sword(1.75, 0.7, -1.2, 0.25, 0.85, -0.45), left=shield(-1.1, 0.15, -1.25, (0, 0, -1), (0, 1, 0)))
    c.key(29, "out", hips=(0.05, 0.02, 0.22, 7, -20, 0), chest=(14, -6, 0), head=(6, 0, 0),
          right=sword(1.7, 1.95, -0.2, 0.42, 0.9, 0.12), left=shield(-1.6, 1.85, -0.45, (-0.15, 0.3, -1), (-0.15, 1, 0.3)))
    c.mark("windup", 24)
    c.key(33, "linear", hips=(0.05, 0.06, 0.26, 8, -22, 0), chest=(17, -7, 0))
    c.stay(26, "left_foot").key(33, "out", left_foot=(-0.8, -1.5, 0.75, 4, 0)).key(39, "in", left_foot=ball(-1.0, -1.95, 6))
    c.stay(20, "right_foot").key(33, "linear", right_foot=ball(0.95, 0.4, -34, 8)).key(40, "in", right_foot=ball(0.95, 0.85, -20, 54))
    c.mark("step", 39)
    c.key(38, "in", hips=(0.05, -0.75, -0.3, -4, -20, 0))
    c.sweep("right", 32, 40, 47, [sword(1.7, 1.95, -0.15, 0.42, 0.88, 0.2), sword(1.75, 1.7, -0.7, 0.42, 0.88, -0.25)],
            sword(2.0, 0.95, -0.95, 0.88, -0.3, -0.36), [sword(2.0, 0.78, -0.9, 0.84, -0.46, -0.28)])
    c.sweep("left", 31, 40, 43, [shield(-1.6, 1.9, -0.4, (-0.15, 0.3, -1), (-0.15, 1, 0.3)), shield(-1.4, 1.3, -1.2, (-0.05, 0.1, -1), (-0.05, 1, 0.1))],
            shield(-1.15, -0.55, -1.45, (0, 0.05, -1), (0, 1, 0.05)), [shield(-1.15, -0.8, -1.5, (0, 0.05, -1), (0, 1, 0.05))])
    c.mark("trail_on", 34)
    c.blow(40)
    c.key(40, "linear", hips=(0.08, -1.05, -0.55, -9, -30, 0), chest=(-9, 14, 2), head=(0, 0, 0))
    c.key(43, "linear", hips=(0.08, -1.1, -0.58, -11, -32, 0), chest=(-13, 16, 2))
    c.key(49, "out", hips=(0.08, -1.05, -0.55, -8, -34, 0), chest=(-7, 16, 2))
    c.mark("trail_off", 45)
    c.key(66, "linear", hips=(0.08, -1.05, -0.55, -7, -36, 0), chest=(-4, 16, 2), left=shield(-1.15, -0.8, -1.5, (0, 0.05, -1), (0, 1, 0.05)),
          right=sword(2.0, 0.7, -0.88, 0.84, -0.43, -0.3))
    c.mark("recover", 66)
    c.key(84, hips=(0.05, -0.6, -0.2, -4, -24, 1), chest=(-4, 4, 1), left=shield(-1.2, 0.05, -1.35, (-0.15, 0, -1)),
          right=sword(1.85, 0.0, -0.8, 0.4, 0.5, -0.75))
    c.step("right_foot", 70, 84, C.guard(WEAPON)["right_foot"])
    c.step("left_foot", 88, 102, C.guard(WEAPON)["left_foot"])
    c.guard(112, "inout")
    return c


def r():
    """Earthquake: one leg goes up like a wrestler's, hangs there, and the whole body follows it down."""
    c = Stone("r", 112)
    c.guard(0)
    c.key(4, "out", hips=(0.3, -0.75, 0.1, -6, -14, -5), chest=(-6, 0, -6), left=shield(-1.5, -0.1, -1.1, (-0.4, 0, -1)),
          right=sword(1.9, -0.2, -0.6, 0.75, 0.35, -0.55))
    c.key(8, "linear", hips=(0.25, -0.82, 0.08, -7, -14, -6), chest=(-7, 0, -7))
    c.key(20, "out", hips=(-0.75, -0.22, 0.0, 2, -10, 15), chest=(4, -6, 10), head=(0, 0, -10),
          left=shield(-1.95, 0.25, -0.75, (-0.75, 0.05, -0.65), (-0.35, 1, 0)), right=sword(1.75, 1.7, -0.3, 0.6, 0.78, 0.1))
    c.stay(8, "right_foot")
    c.key(9, "linear", right_knee=C.REST["right_knee"]).key(14, "linear", right_knee=(1, 0.7, -0.5))
    c.key(14, "in", right_foot=(1.45, 0.4, 0.7, -50, 0))
    c.key(22, "out", right_foot=(2.05, -0.6, 2.0, -52, -20))
    c.mark("windup", 20)
    c.key(30, "linear", hips=(-0.8, -0.1, -0.02, 4, -13, 18), chest=(8, -9, 12), right_foot=(2.1, -0.7, 2.25, -52, -20),
          left=shield(-1.95, 0.35, -0.7, (-0.75, 0.05, -0.65), (-0.4, 1, 0)), right=sword(1.75, 1.8, -0.15, 0.55, 0.82, 0.2))
    c.stay(8, "left_foot").key(24, "linear", left_foot=ball(-0.85, -1.22, 6, 0)).key(34, "linear", left_foot=ball(-0.85, -1.22, 6, 18)).key(38, "in", left_foot=ball(-0.85, -1.22, 6))
    c.key(34, "linear", hips=(-0.45, 0.0, -0.1, 4, -10, 10), right_foot=(1.95, -1.0, 1.9, -40, -50))
    c.key(37, "linear", right_knee=(0.8, 0.3, -0.8)).key(40, "linear", right_knee=(0.6, 0, -1))
    c.key(38, "in", right_foot=ball(1.55, -1.45, -28), hips=(0.2, -0.95, -0.45, -12, -4, -4))
    c.key(37, "in", chest=(-6, -6, -2))
    c.sweep("right", 30, 38, 44, [sword(1.75, 1.8, -0.15, 0.55, 0.82, 0.2), sword(1.95, 1.4, -0.6, 0.75, 0.62, -0.2)],
            sword(2.05, 0.05, -0.75, 0.82, -0.22, -0.52), [sword(1.95, -0.1, -0.7, 0.8, -0.3, -0.5)], power=2.4)
    c.key(38, "strike", left=shield(-2.0, 0.05, -0.65, (-0.75, -0.1, -0.65), (-0.45, 1, 0)), chest=(-14, -4, 0), head=(6, 0, 0))
    c.mark("trail_on", 32)
    c.mark("step", 38)
    c.blow(38)
    c.key(41, "out", hips=(0.22, -1.12, -0.5, -16, -4, -4), chest=(-18, -4, 0))
    c.key(45, "inout", hips=(0.2, -0.92, -0.46, -11, -5, -4), chest=(-10, -5, 0))
    c.key(51, "inout", hips=(0.2, -1.05, -0.48, -13, -6, -4), chest=(-13, -6, 0))
    c.mark("trail_off", 42)
    c.key(66, "linear", hips=(0.2, -1.0, -0.46, -11, -10, -3), chest=(-8, -9, 1), left=shield(-1.95, 0.08, -0.7, (-0.7, -0.05, -0.7), (-0.4, 1, 0)),
          right=sword(1.95, -0.05, -0.7, 0.8, -0.22, -0.55))
    c.mark("recover", 64)
    c.key(84, hips=(0.1, -0.62, -0.1, -5, -22, 0), chest=(-5, 2, 1), left=shield(-1.5, -0.05, -1.05, (-0.4, 0, -1)),
          right=sword(1.95, -0.3, -0.5, 0.7, 0.45, -0.5))
    c.step("right_foot", 70, 86, C.guard(WEAPON)["right_foot"], 0.5)
    c.guard(112, "inout")
    return c


def c_():
    """Raise the Ramparts: the rim is ploughed through the ground from far behind and torn up, and the walls come along."""
    c = Stone("c", 116)
    c.guard(0)
    c.key(4, "out", hips=(-0.1, -0.7, 0.25, -6, 26, -3), chest=(-8, 24, -6), head=(0, -4, 0), left=shield(-1.95, 0.35, 0.2, (-0.95, 0, -0.1), (-0.3, 1, 0)),
          right=sword(1.0, 0.1, -1.7, 0.1, 0.5, -0.85))
    c.key(14, "in", hips=(-0.2, -0.78, 0.0, -10, 44, -6), chest=(-14, 32, -12), left=shield(-1.95, -1.1, 0.7, (-0.9, 0, 0.1), (-0.5, 1, -0.2)),
          right=sword(0.6, 0.15, -1.75, -0.2, 0.5, -0.82))
    c.mark("dig", 14)
    c.mark("windup", 15)
    c.key(20, "linear", hips=(-0.2, -0.84, -0.1, -11, 48, -6), chest=(-15, 34, -12))
    c.stay(14, "left_foot").key(20, "out", left_foot=(-0.85, -1.6, 0.4, 6, 0)).key(25, "in", left_foot=ball(-0.9, -1.7, 6))
    c.mark("step", 25)
    c.key(28, "in", hips=(-0.05, -0.72, -0.6, -10, 14, -3), chest=(-12, 14, -8))
    c.sweep("left", 17, 36, 44,
            [shield(-1.95, -0.9, 0.72, (-0.9, 0.05, -0.1), (-0.5, 1, -0.2)), shield(-2.1, -0.62, -0.35, (-0.55, 0.2, -0.85), (-0.4, 1, 0.2))],
            shield(-1.1, 1.55, -1.35, (0.0, 0.62, -0.8), (0.1, 0.85, 0.55)),
            [shield(-0.95, 1.95, -0.85, (0.05, 0.85, -0.5), (0.2, 0.5, 0.85))], power=3.0)
    c.sweep("right", 22, 36, 44, [sword(0.7, 0.2, -1.75, -0.1, 0.45, -0.87), sword(1.8, 0.0, -0.9, 0.85, 0.1, -0.5)],
            sword(2.0, -0.35, 0.5, 0.8, -0.3, 0.5), [sword(1.75, -0.45, 0.9, 0.45, -0.35, 0.82)], power=2.6)
    c.mark("trail_on", 26)
    c.blow(36)
    c.key(36, "linear", hips=(0.15, -0.25, -0.95, 3, -26, 6), chest=(6, -20, 8), head=(4, 0, 0))
    c.key(41, "out", hips=(0.2, -0.2, -0.98, 9, -34, 8), chest=(16, -26, 10))
    c.stay(30, "right_foot").key(38, "out", right_foot=ball(1.0, -0.1, -36, 32))
    c.mark("trail_off", 42)
    c.key(62, "linear", hips=(0.2, -0.34, -0.96, 7, -39, 8), chest=(10, -31, 9), left=shield(-1.0, 1.6, -1.05, (0.05, 0.72, -0.65), (0.2, 0.65, 0.72)),
          right=sword(1.75, -0.45, 0.88, 0.48, -0.3, 0.82))
    c.mark("recover", 60)
    c.key(78, hips=(0.05, -0.62, -0.5, -5, -28, 1), chest=(-6, 2, 2), left=shield(-1.15, 0.25, -1.35, (-0.1, 0, -1)), right=sword(1.95, -0.4, 0.0, 0.85, 0.4, -0.1))
    c.step("left_foot", 66, 80, ball(-0.8, -1.2, 6))
    c.step("right_foot", 82, 98, C.guard(WEAPON)["right_foot"])
    c.guard(116, "inout")
    return c


def x():
    """Fall of the Mountain: digs under it, tears it out, staggers with it over his head, and lets it come down."""
    c = Stone("x", 226)
    c.guard(0)
    under, hold = (0, -0.3, -1), (0, 1, -0.25)
    c.key(4, "out", hips=(0, -0.3, 0.2, 2, -10, 0), chest=(6, -4, 0), left=shield(-1.95, 0.55, -0.6, (-0.7, 0, -0.7), (-0.4, 1, 0)),
          right=sword(1.95, 0.55, -0.6, 0.85, 0.5, -0.1))
    c.key(12, hips=(0, -0.2, 0.25, 4, -6, 0), chest=(10, -2, 0), left=shield(-2.0, 0.95, -0.5, (-0.7, 0.1, -0.7), (-0.5, 1, 0)),
          right=sword(2.0, 0.95, -0.4, 0.8, 0.6, 0.0))
    c.step("right_foot", 8, 20, ball(1.35, -0.4, -24), 0.7)
    c.step("left_foot", 20, 28, ball(-1.35, -1.0, 20), 0.7)
    c.mark("step", 20)
    c.mark("stamp", 28)
    c.key(28, "in", hips=(0, -1.12, -0.35, -16, 0, 0), chest=(-20, 0, 0), head=(10, 0, 0),
          left=shield(-1.65, -0.35, -1.35, under, (-0.5, 1, -0.3)), right=sword(1.6, -0.2, -1.45, 0.72, -0.22, -0.65))
    c.mark("windup", 28)
    # he strains against it: every pull a little further than the one before
    for i, f in enumerate(range(33, 62, 5)):
        up = i % 2
        c.key(f, "inout", hips=(0.05 * (1 if up else -1), -1.2 + 0.32 * up + 0.012 * i, -0.35, -17 + up * 2, 2 * (1 if up else -1), 0),
              chest=(-21 + up * 7, 0, 4 * (1 if up else -1)), head=(8 - 3 * up, 0, 0))
    c.key(60, "linear", left=shield(-1.65, -0.3, -1.4, under, (-0.5, 1, -0.3)), right=sword(1.6, -0.1, -1.5, 0.74, -0.08, -0.67))
    c.sweep("left", 60, 76, 84, [shield(-1.65, -0.3, -1.4, under, (-0.5, 1, -0.3)), shield(-1.85, 0.3, -1.3, (0, 0.45, -1), (-0.4, 1, 0.3))],
            shield(-1.5, 1.8, -0.75, (0, 0.9, -0.5), (-0.3, 0.5, 0.9)), [shield(-1.4, 2.05, -0.35, hold, (-0.3, 0.2, 1))], power=2.6)
    c.sweep("right", 60, 76, 84, [sword(1.6, -0.15, -1.5, 0.72, -0.2, -0.65), sword(1.9, 0.4, -1.2, 0.85, 0.3, -0.45)],
            sword(1.7, 1.85, -0.6, 0.45, 0.88, -0.15), [sword(1.6, 2.05, -0.3, 0.8, 0.55, -0.3)], power=2.6)
    c.mark("trail_on", 66)
    c.key(70, "in", hips=(0, -0.7, -0.25, -6, 0, 0), chest=(-10, 0, 0))
    c.key(76, "linear", hips=(0, -0.12, -0.1, 5, 0, 0), chest=(8, 0, 0), head=(4, 0, 0))
    c.blow(76)
    c.key(81, "out", hips=(0, 0.05, 0, 8, 0, 0), chest=(14, 0, 0))
    c.mark("trail_off", 84)
    # and now it weighs on him
    both = dict(left=shield(-1.4, 2.0, -0.35, hold, (-0.3, 0.2, 1)), right=sword(1.6, 2.0, -0.3, 0.9, 0.2, -0.4))
    c.key(92, "inout", hips=(-0.15, -0.62, 0.05, 2, 4, 4), chest=(4, 2, 3), **both)
    c.key(102, "inout", hips=(0.28, -0.45, 0, 4, -5, -6), chest=(6, -3, -5), **both)
    c.step("left_foot", 98, 110, ball(-1.4, -1.55, 16), 0.45)
    c.mark("load", 110)
    c.key(112, "in", hips=(-0.15, -0.72, -0.2, 0, 4, 4), chest=(2, 2, 4), **both)
    c.key(122, "inout", hips=(-0.05, -0.68, -0.18, 1, 2, 2), chest=(4, 0, 2))
    c.key(140, "out", hips=(0, 0.0, 0.05, 11, 0, 0), chest=(20, 0, 0), head=(-8, 0, 0),
          left=shield(-1.3, 2.05, 0.0, (0, 1, 0.1), (-0.3, -0.1, 1)), right=sword(1.4, 2.1, 0.1, 0.1, 0.75, 0.65))
    c.mark("fall", 140)
    c.key(146, "linear", hips=(0, 0.06, 0.08, 13, 0, 0), chest=(23, 0, 0))
    c.stay(138, "right_foot").key(146, "out", right_foot=(1.4, -1.1, 0.7, -22, 0)).key(154, "in", right_foot=ball(1.4, -2.1, -16))
    c.key(152, "in", hips=(0, -0.5, -0.5, -4, 0, 0), chest=(0, 0, 0))
    c.sweep("right", 144, 156, 163, [sword(1.4, 2.1, 0.1, 0.1, 0.75, 0.65), sword(1.45, 1.95, -0.75, 0.15, 0.95, -0.25)],
            sword(1.85, 0.25, -1.45, 0.72, -0.1, -0.68), [sword(1.85, 0.1, -1.45, 0.72, -0.24, -0.65)])
    c.sweep("left", 144, 156, 161, [shield(-1.3, 2.05, 0.0, (0, 1, 0.1), (-0.3, -0.1, 1)), shield(-1.45, 1.7, -0.9, (-0.05, 0.8, -0.6), (-0.2, 0.6, 0.8))],
            shield(-1.7, 0.05, -1.5, (-0.35, 0.1, -1), (-0.3, 1, 0.1)), [shield(-1.7, -0.05, -1.5, (-0.35, 0.0, -1), (-0.3, 1, 0))])
    c.blow(156)
    c.key(156, "linear", hips=(0, -1.0, -1.05, -14, 6, 0), chest=(-18, 9, 0), head=(8, 0, 0))
    c.key(160, "out", hips=(0, -1.15, -1.1, -18, 9, 0), chest=(-25, 13, 0))
    c.key(166, "inout", hips=(0, -1.05, -1.05, -15, 8, 0), chest=(-19, 11, 0))
    c.key(190, "linear", hips=(0.04, -0.96, -1.0, -12, 2, 1), chest=(-11, 5, 2), left=shield(-1.7, -0.02, -1.5, (-0.35, 0, -1), (-0.3, 1, 0)),
          right=sword(1.88, -0.02, -1.38, 0.76, -0.24, -0.6))
    c.mark("recover", 188)
    c.key(206, hips=(0.05, -0.62, -0.3, -5, -20, 1), chest=(-5, 2, 1), left=shield(-1.25, 0.05, -1.35, (-0.2, 0, -1)), right=sword(1.85, -0.15, -0.8, 0.45, 0.5, -0.72))
    c.step("right_foot", 188, 204, C.guard(WEAPON)["right_foot"], 0.5)
    c.step("left_foot", 205, 218, C.guard(WEAPON)["left_foot"])
    c.guard(226, "inout")
    return c


CLIPS = [m1_1, m1_2, m1_3, m1_4, m1_5, q, e, r, c_, x]
