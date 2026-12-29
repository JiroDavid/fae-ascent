"""The clips of the noxling race. How to write one: docs/combat/AUTHORING.md.

A scythe is not swung, it is let fall and then followed: he waits with the weight far out, the hook goes, and the body is
dragged after it. The blade always works towards him. Where the scythe is, is written as six numbers, see scythe().
"""
import hashlib
import json
import os
from math import atan2, cos, radians, sin

import clip as C
import rigmath as R
from clip import Clip, _sample

WEAPON = "scythe"
# the scythe in the ready stance, measured from the hips like every sc()
READY = (1.5, 0.02, -0.82, -90, 74, -72)


def scythe(x, y, z, a, el, dip):
    """Hand, haft and blade. a: how far left of straight ahead the haft points, el: how far up, both in degrees.
    dip rolls the blade: 0 hooks to the left, 90 down, 180 to the right, -90 up."""
    a, el, dip = radians(a), radians(el), radians(dip)
    flat = (-sin(a), 0, -cos(a))
    aim = R.add(R.mul(flat, cos(el)), (0, sin(el), 0))
    up = R.add(R.mul(flat, -sin(el)), (0, cos(el), 0))
    left = (-cos(a), 0, sin(a))
    return (x, y, z), aim, R.sub(R.mul(left, cos(dip)), R.mul(up, sin(dip)))


HIPS = (0.05, -0.32, 0.1, -5, -26, -3)
_at, _aim, _edge = scythe(*READY)
# the same numbers as stance.ready in Data/Kits/noxling.luau, change both together
C.GUARDS["noxling:scythe"] = {
    "hips": list(HIPS), "chest": [-9, 12, 4], "grip": 0,
    "right": [[round(c, 3) for c in R.add(_at, HIPS[:3])], [round(c, 3) for c in _aim], [round(c, 3) for c in _edge]],
    "left": [[-1.6, -0.45, -0.75], [-0.15, -0.35, -0.92], [0.45, -0.2, -0.85]],
    "right_foot": [0.62, 0.6, 0, -38, 10], "left_foot": [-0.55, -0.55, 0, 6]}

ARM, LEG = 1.55, 1.73
# degrees a joint may turn in one frame; above 60 the arm blinks instead of moving
FASTEST = 57
# and how fast an elbow may roll about its arm, in radians
ROLL = 0.3
# along the haft from the butt to the head, then along the blade to its point, in the space of the weapon
HAFT = [(0, 0, 2.18 - i * 0.42) for i in range(17) if abs(2.18 - i * 0.42) > 0.35]
BLADE = [(0, -0.7, -4.2), (0, -1.5, -4.2), (0, -2.2, -4.0), (0, -2.8, -3.65), (0, -3.32, -2.95)]
TIP = BLADE[-1]
SOLID = ("Head", "UpperTorso", "LowerTorso", "RightUpperLeg", "LeftUpperLeg", "RightLowerLeg", "LeftLowerLeg")
VERSION = "2"


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def spline(points, x):
    """Catmull-Rom through all points, x from 0 to len - 1."""
    i = min(int(x), len(points) - 2)
    t = x - i
    b, c = points[i], points[i + 1]
    a = points[i - 1] if i else tuple(2 * p - q for p, q in zip(b, c))
    d = points[i + 2] if i + 2 < len(points) else tuple(2 * q - p for p, q in zip(b, c))
    return tuple(0.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3)
                 for p, q, r, s in zip(a, b, c, d))


def carried(rest, pole, now):
    """Where a pole points after the shortest turn that takes a limb from rest to now."""
    a, b = R.unit(rest), R.unit(now)
    w, c = R.cross(a, b), R.dot(a, b)
    t = R.cross(w, pole)
    return R.add(R.add(pole, t), R.mul(R.cross(w, t), 1 / max(1 + c, 0.02)))


def spun(cf, w):
    """The same place turned by the rotation vector w."""
    angle = R.size(w)
    if angle < 1e-6:
        return cf
    k, s = R.unit(w), sin(angle / 2)
    return (R.from_quat((k[0] * s, k[1] * s, k[2] * s, cos(angle / 2))) * cf.rot()).at(cf.p)


def ball(x, z, turn=0, heel=0, lift=0):
    """A foot by where its ball stands, so it can turn on the ball without sliding."""
    t = radians(turn)
    return (x + 0.4 * sin(t), z + 0.4 * cos(t), lift, turn, heel)


def L(x, y, z, ax, ay, az, px=0.3, py=0.2, pz=-1):
    """The free left hand in the space of the chest: where it is, its side with the thumb, where the knuckles push."""
    arm = (x + 1, y - 0.763, z)
    far = R.size(arm)
    if far > 1.62:
        x, y, z = -1 + arm[0] * 1.62 / far, 0.763 + arm[1] * 1.62 / far, arm[2] * 1.62 / far
    return ((x, y, z), (ax, ay, az), (px, py, pz), "chest")


class Reaper(Clip):
    """A Clip that knows its scythe:
    - sc() places it by numbers that can be blended without the blade ever rolling the wrong way round;
    - reap() draws a stroke through several such places with the speed of the point written down;
    - the left hand slides along the haft to where it can hold it (grip), and is free otherwise;
    - haft and blade are led around the body and over the floor by a smooth nudge;
    - feet pivot on the ball and travel only while they are up, hips sink until the feet reach."""

    ROUNDS, AIR = 48, 0.16

    def __init__(self, name, length, turning=False):
        super().__init__(name, WEAPON, length)
        # turning: the places of the scythe turn with the hips, for a spin
        self.turning, self.path, self.deep = turning, [], []
        # fixed: spots the hand stays at; seed: the nudge the hit before ended with; first: where its left hand held on
        self.fixed, self.seed, self.first, self.done = [], None, None, None
        self.ways, self.bends = {}, None
        self.heels = True

    # ---- writing
    def key(self, *a, **k):
        self.done, self.ways = None, {}
        return super().key(*a, **k)

    def sc(self, frame, x, y, z, a, el, dip, ease=None):
        self.path = sorted([k for k in self.path if k[0] != frame] + [(frame, (x, y, z, a, el, dip), ease or "flow")],
                           key=lambda k: k[0])
        self.done = None
        return self

    def plant(self, first, last, x, y, z):
        """From first to last the hand stays at this spot in the world: the butt stands in the ground."""
        self.fixed.append((first, last, (x, y, z)))
        return self

    def bury(self, first, last):
        """The point may be in the ground between these frames."""
        self.deep.append((first, last))
        return self

    def reap(self, start, hit, end, before, at, after, power=2.6, settle=2.6, mark=True, lead=0.0):
        """The point falls through the places in before, gains speed all the way to `at` on frame hit and runs out through
        after until frame end. lead is the share of the way it covers at an even pace. before may start with None for
        where the scythe already is."""
        if before[0] is None:
            before = [self._place(start), *before[1:]]
        points = [*before, at, *after]
        dense = [spline(points, i / 60) for i in range((len(points) - 1) * 60 + 1)]
        run, last = [0.0], None
        for p in dense:
            hand, aim, edge = scythe(*p)
            tip = R.add(hand, R.add(R.mul(aim, -TIP[2]), R.mul(edge, -TIP[1])))
            if last:
                run.append(run[-1] + R.size(R.sub(tip, last)))
            last = tip
        mid = run[len(before) * 60]

        def place(length):
            i = next((k for k in range(1, len(run)) if run[k] >= length), len(run) - 1)
            x = (length - run[i - 1]) / max(run[i] - run[i - 1], 1e-9)
            return tuple(p + (q - p) * x for p, q in zip(dense[i - 1], dense[i]))

        def gone(u):
            return mid * (lead * u + (1 - lead) * u ** power)
        fast = mid - gone((hit - start - 1) / (hit - start))
        # after the blow the point is never quicker than in it
        while settle > 1 and (run[-1] - mid) * (1 - (1 - 1 / (end - hit)) ** settle) > fast * 0.75:
            settle -= 0.05
        for f in range(start, end + 1):
            length = gone((f - start) / (hit - start)) if f <= hit else \
                mid + (run[-1] - mid) * (1 - (1 - (f - hit) / (end - hit)) ** settle)
            self.sc(f, *place(length), "linear")
        if mark:
            self.mark(f"hit{1 + sum(1 for m in self.marks if m.startswith('hit'))}", hit)
        return self

    def guard(self, frame, ease=None, turns=0, over=False, a=0, dip=0, **changes):
        """over: the haft comes home over the top from the left. a, dip: whole turns, to blend on the short way."""
        pose = C.guard(WEAPON)
        feet = {}
        for name in ("right_foot", "left_foot"):
            x, z, lift, turn, *heel = pose[name]
            feet[name] = (x, z, lift, turn + 360 * turns, *heel)
        super().guard(frame, ease, turns, **{**feet, **changes})
        p = self._turned(READY, -HIPS[4]) if self.turning else READY
        self.sc(frame, *self._other(p, over, a, dip), "inout" if frame else None)
        return self

    @staticmethod
    def _other(p, over, a, dip):
        """Different numbers for the same place."""
        x, y, z, turn, el, roll = p
        if over:
            turn, el, roll = turn + 180, 180 - el, roll + 180
        return x, y, z, turn + 360 * a, el, roll + 360 * dip

    @staticmethod
    def _turned(p, by):
        t = radians(by)
        x, y, z, a, el, dip = p
        return (x * cos(t) + z * sin(t), y, z * cos(t) - x * sin(t), a + by, el, dip)

    def follow(self, other, frame, over=False, a=0, dip=0):
        """Begin where the combo hit before this one opens."""
        pose = other.sample(frame)
        upper = R.torso(pose["hips"], pose["chest"])[1]
        h = pose["hips"]
        back = 360 * round(h[4] / 360)
        feet = other._feet(frame)
        for name in C.REST:
            value = pose[name]
            if name == "hips":
                value = (*h[:4], h[4] - back, h[5])
            elif name in C.FEET:
                x, z, lift, turn, heel = C._foot(feet[name])
                value = (x, z, lift, turn - back, heel)
            elif name in C.HANDS:
                value = upper.inv() * value
            elif name == "grip":
                value = _sample(other._track("grip"), frame)
            elif name.endswith(("elbow", "knee")):
                continue
            self.key(0, pin=True, **{name: value})
        p = other._place(frame)
        if other.turning:
            p = self._turned(p, h[4])
        p = (*p[:3], p[3] - back, *p[4:])
        if self.turning:
            p = self._turned(p, back - h[4])
        self.sc(0, *self._other(p, over, a, dip))
        push, turn, _, grip = other._ready()[frame]
        self.seed, self.first = (push, turn), grip
        return self

    def stay(self, frame, *feet):
        """The foot is still where its last key put it."""
        for foot in feet or ("right_foot", "left_foot"):
            self.key(frame, **{foot: [k for k in self.tracks[foot] if k[0] <= frame][-1][1]})
        return self

    def swivel(self, foot, first, last, x, z, offset=0, heel=18):
        """The foot turns on its ball with the hips."""
        for f in range(first, last + 1):
            self.key(f, "linear", **{foot: ball(x, z, _sample(self._track("hips"), f)[4] + offset, heel, 0.021)})
        return self

    def carry(self, foot, first, last, path, offset=0):
        """The foot is carried round by the hips. path: (frame, right of them, behind them, height)"""
        for f in range(first, last + 1):
            i = max(k for k in range(len(path) - 1) if path[k][0] <= f)
            t = min(1, (f - path[i][0]) / (path[i + 1][0] - path[i][0]))
            x, z, up = C._hermite([p[0] for p in path], [p[1:] for p in path], i, t)
            h = _sample(self._track("hips"), f)
            a = radians(h[4])
            self.key(f, "linear", **{foot: (h[0] + x * cos(a) + z * sin(a), h[2] - x * sin(a) + z * cos(a),
                                            max(up, 0.021), h[4] + offset, 0)})
        return self

    # ---- reading
    def _place(self, frame):
        return _sample(self.path, frame)

    def _feet(self, frame):
        ride = _sample(self._track("ride"), frame)[0]
        return {name: self._stand(self._track(name), frame, ride) for name in C.FEET}

    @staticmethod
    def _stand(keys, frame, ride):
        frames = [k[0] for k in keys]
        if frame <= frames[0]:
            return keys[0][1]
        if frame >= frames[-1]:
            return keys[-1][1]
        i = max(k for k in range(len(keys)) if frames[k] <= frame)
        p, q = keys[i][1], keys[i + 1][1]
        x = (frame - frames[i]) / (frames[i + 1] - frames[i])
        if keys[i + 1][2] == "linear" or ride > 0.5:
            x = x if keys[i + 1][2] == "linear" else smooth(x)
            return tuple(a + (b - a) * x for a, b in zip(p, q))

        def toe(v):
            a = radians(v[3])
            return v[0] - 0.4 * sin(a), v[1] - 0.4 * cos(a)
        a, b = toe(p), toe(q)
        far = ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5
        if p[2] < 0.02 and q[2] < 0.02:
            go, lift = smooth(x), 0
            if far > 0.015:
                go = smooth((x - 0.14) / 0.7)
                lift = min(smooth(x / 0.3), smooth((1 - x) / 0.24)) * min(0.6, max(0.2, far * 0.32))
        else:
            # leaving or meeting the ground happens straight up or down
            lift = p[2] + (q[2] - p[2]) * smooth(x)
            go = smooth((x - 0.15) / 0.85) if p[2] < 0.02 else smooth(x / 0.8) if q[2] < 0.02 else smooth(x)
        turn, heel = p[3] + (q[3] - p[3]) * go, p[4] + (q[4] - p[4]) * smooth(x)
        return ball(a[0] + (b[0] - a[0]) * go, a[1] + (b[1] - a[1]) * go, turn, heel, lift)

    def _bare(self, frame, sink=(0.0, 0.0, 0.0)):
        """The pose as it was written, both hands as frames, the hips moved by sink, and how much the hand is held."""
        pose = super().sample(frame)
        h = pose["hips"]
        pose.update(self._feet(frame))
        place = self._place(frame)
        at, aim, edge = scythe(*(self._turned(place, h[4]) if self.turning else place))
        at, held = R.add(at, R.add(h[:3], sink)), 0
        for first, last, spot in self.fixed:
            # six frames to get there and to let go
            near = min(1, max(0, (frame - first) / 6 + 1) ** 3, smooth(max(0, (last - frame) / 6 + 1)))
            at = R.add(R.mul(at, 1 - near), R.mul(spot, near))
            held = max(held, near)
        pose["right"] = R.grasp(at, aim, edge)
        pose["hips"] = (*R.add(h[:3], sink), *h[3:])
        pose["left"] = pose["left"].at(R.add(pose["left"].p, sink))
        return pose, held

    @staticmethod
    def _short(pose):
        """Which way the hips have to go so that both legs reach, after the heels have done what they can."""
        out = (0.0, 0.0, 0.0)
        if pose["ride"] > 0.5:
            return out
        whole = R.motion(pose["hips"])
        lower = R.torso(pose["hips"], pose["chest"])[0]
        for name, side in (("right_foot", "Right"), ("left_foot", "Left")):
            hip, foot = lower.point(R.c0(side + "Hip")), pose[name]
            heels = (0, 15, 30, 42) if foot[2] < 0.1 else (0,)
            ways = [R.sub(R.sole((*foot[:4], max(foot[4], up)), (0, whole)).point((0, 0.25, 0)), hip) for up in heels]
            way = min(ways, key=R.size)
            if R.size(way) > LEG:
                out = R.add(out, R.mul(R.unit(way), R.size(way) - LEG))
        return out

    @staticmethod
    def _soft(line, keep):
        return [line[0]] + [tuple(b * keep + (a + c) * (1 - keep) / 2 for a, b, c in zip(*three))
                            for three in zip(line, line[1:], line[2:])] + [line[-1]]

    def _grips(self, hands, uppers, asked):
        """Where the left hand holds the haft in every frame: within reach, near where it is asked to be, sliding slowly."""
        spots = [i * 0.08 for i in range(-24, 25) if abs(i) > 6]
        cost, back = None, []
        for f, (hand, upper, (want, on)) in enumerate(zip(hands, uppers, asked)):
            shoulder, here = upper.point(R.c0("LeftShoulder")), []
            for s in spots:
                held = hand.point((0, 0, s))
                far = R.size(R.sub(held, shoulder))
                behind = upper.back(R.sub(held, upper.p))[2]
                bad = 40 * max(0, far - ARM) ** 2 + 6 * max(0, 0.75 - far) + 0.12 * abs(s - want) + 4 * max(0, behind + 0.35)
                here.append(bad * on + (30 * abs(s - self.first) * on if f == 0 and self.first is not None else 0))
            if cost is None:
                cost = here
                continue
            slip = 1.0 if on > 0.02 else 0.0
            step, new = [], []
            for s, h in zip(spots, here):
                costs = [c + slip * (14 * (t - s) ** 2 + (7 if t * s < 0 else 0)) for c, t in zip(cost, spots)]
                k = min(range(len(spots)), key=costs.__getitem__)
                step.append(k)
                new.append(h + costs[k])
            back.append(step)
            cost = new
        j = min(range(len(spots)), key=cost.__getitem__)
        out = [spots[j]]
        for step in reversed(back):
            j = step[j]
            out.append(spots[j])
        out.reverse()
        for _ in range(8):
            out = [out[0]] + [(a + 2 * b + c) / 4 if a * c > 0 else b for a, b, c in zip(out, out[1:], out[2:])] + [out[-1]]
        return out

    def _ready(self):
        """For every frame: the nudge of the scythe (push and turn, in the space of the chest), how far the hips go for the legs and
        where the left hand holds on."""
        if self.done is not None:
            return self.done
        n = self.length + 1
        asked = [(_sample(self._track("grip_at"), f)[0], _sample(self._track("grip"), f)[0]) for f in range(n)]
        # worked out once per version of a clip, it takes a few seconds
        told = json.dumps([VERSION, self.path, self.turning, self.fixed, self.deep, self.seed, self.first,
                           [[(k[0], [round(c, 5) for v in (k[1].p, k[1].x, k[1].y) for c in v] if isinstance(k[1], R.CF) else k[1],
                              k[2], k[4]) for k in self._track(t)] for t in C.REST]])
        saved = os.path.join(C.HERE, "out", "clean", "nox_" + hashlib.md5(told.encode()).hexdigest() + ".json")
        if os.path.exists(saved):
            with open(saved) as f:
                self.done = [(tuple(a), tuple(b), tuple(c), d) for a, b, c, d in json.load(f)]
            return self.done
        sink = [(0.0,) * 3] * n
        for _ in range(9):
            need = [self._short(self._bare(f, sink[f])[0]) for f in range(n)]
            if max(map(R.size, need)) < 0.015:
                break
            wide = [max(need[max(0, f - 2):f + 3], key=R.size) for f in range(n)]
            for _ in range(4):
                wide = self._soft(wide, 0.5)
            sink = [R.add(d, R.mul(w, min(1, f / 5, (n - 1 - f) / 5))) for f, (d, w) in enumerate(zip(sink, wide))]
        hands, uppers, boxes, free = [], [], [], []
        for f in range(n):
            pose, held = self._bare(f, sink[f])
            body = R.forward(R.solve(pose, {}))
            hands.append(pose["right"])
            free.append(1 - held)
            uppers.append(R.torso(pose["hips"], pose["chest"])[1])
            boxes.append([(body[p], R.SIZES[p]) for p in SOLID])
        a, b = self.seed or ((0.0,) * 3, (0.0,) * 3)
        push, turn = ([R.mul(v, max(0, 1 - f / 10)) for f in range(n)] for v in (a, b))

        def placed(f):
            return spun(hands[f], uppers[f].turn(turn[f])).at(R.add(hands[f].p, uppers[f].turn(push[f])))
        grips = None
        for turn_no in range(self.ROUNDS):
            if turn_no % 16 == 0:
                grips = self._grips([placed(f) for f in range(n)], uppers, asked)
            for f in range(1, n - 1):
                hand, u = placed(f), uppers[f]
                low = any(a <= f <= b for a, b in self.deep)
                p, t = push[f], turn[f]
                for group in (HAFT, BLADE):
                    worst = None
                    for spot in group:
                        at = hand.point(spot)
                        under = R.FLOOR + 0.1 - at[1]
                        if under > 0 and not low and not (free[f] < 1 and spot[2] > 1.5) and (not worst or under > worst[0]):
                            worst = (under, (0, 1, 0), at)
                        for box, size in boxes[f]:
                            v = box.back(R.sub(at, box.p))
                            room = [s / 2 + self.AIR - abs(c) for c, s in zip(v, size)]
                            if min(room) > (worst[0] if worst else 0):
                                axis = room.index(min(room))
                                way = (box.x, box.y, box.z)[axis]
                                worst = (min(room), R.mul(way, 1 if v[axis] > 0 else -1), at)
                    if worst:
                        deep, way, at = worst
                        arm = R.sub(at, hand.p)
                        p = R.add(p, u.back(R.mul(way, deep * 0.4 * free[f])))
                        t = R.add(t, u.back(R.mul(R.cross(arm, way), deep * 0.7 / max(R.dot(arm, arm), 0.3))))
                # both arms have to reach
                for side, spot, share in (("Right", (0, 0.125, 0), 1.0), ("Left", (0, 0.1, grips[f]), 0.6 * asked[f][1] ** 2)):
                    line = R.sub(hand.point(spot), u.point(R.c0(side + "Shoulder")))
                    far = R.size(line)
                    if far > ARM:
                        p = R.add(p, u.back(R.mul(line, -(far - ARM) / far * share * free[f])))
                push[f], turn[f] = p, t
            keep = 0.45 + 0.5 * turn_no / self.ROUNDS
            push, turn = self._soft(push, keep), self._soft(turn, keep)
        push, turn = self._soft(push, 0.6), self._soft(turn, 0.6)
        self.done = list(zip(push, turn, sink, grips))
        os.makedirs(os.path.dirname(saved), exist_ok=True)
        fresh = f"{saved}.{os.getpid()}"
        with open(fresh, "w") as f:
            json.dump(self.done, f)
        try:
            os.replace(fresh, saved)
        except PermissionError:
            # another render on Windows reads it right now, it wrote the same
            os.remove(fresh)
        return self.done

    def _way(self, frame):
        """The left hand takes hold with the thumb to the head or to the butt, whichever turns it less."""
        on = [_sample(self._track("grip"), f)[0] > 0 for f in range(self.length + 1)]
        a = max((f for f in range(frame) if not on[f]), default=0)
        b = min((f for f in range(frame, self.length + 1) if not on[f]), default=self.length)
        if (a, b) not in self.ways:
            same = 0
            for f in (a, b):
                if not on[f]:
                    pose, _ = self._bare(f, self._ready()[f][2])
                    same += R.dot(pose["left"].z, pose["right"].z)
            self.ways[a, b] = -1 if same >= 0 else 1
        return self.ways[a, b]

    def solve(self):
        """No joint turns further than FASTEST in one frame, what would is spread over the frames beside it."""
        frames, misses = super().solve()
        for name in R.ORDER:
            quats = [frames[0][name].quat()]
            for t in frames[1:]:
                q = t[name].quat()
                quats.append(q if sum(a * b for a, b in zip(quats[-1], q)) >= 0 else tuple(-c for c in q))
            last, eased = len(quats) - 1, set()
            for _ in range(400):
                calm = True
                for f in range(1, last + 1):
                    angle = R.quat_angle(quats[f - 1], quats[f])
                    if angle > FASTEST:
                        calm = False
                        if angle > FASTEST + 12:
                            eased.update(range(f - 2, f + 2))
                        a, b, too = quats[f - 1], quats[f], (angle - FASTEST + 0.5) / angle
                        x, y = (0, too) if f == 1 else (too, 0) if f == last else (too / 2, too / 2)
                        quats[f - 1], quats[f] = R.slerp(a, b, x), R.slerp(b, a, y)
                if calm:
                    break
            # a spread turn is rounded off, but never on the blow itself
            blows = {h + d for n, h in self.marks.items() if n.startswith("hit") for d in (-2, -1, 0)}
            for _ in range(4):
                old = list(quats)
                for f in eased - blows:
                    if 0 < f < last:
                        quats[f] = R.slerp(old[f], R.slerp(old[f - 1], old[f + 1], 0.5), 0.5)
            for t, q in zip(frames, quats):
                t[name] = R.from_quat(q, t[name].p)
        return frames, misses

    def _elbows(self):
        """How far each elbow is turned about the line from shoulder to hand, on top of its own rule, so that it never flips over
        when the hand crosses the chest."""
        done = self._ready()
        if self.bends and self.bends[0] is done:
            return self.bends[1]
        self.bends = (done, None)
        poses = [self.sample(f) for f in range(self.length + 1)]
        out = {}
        for low in ("right", "left"):
            real, last = [0.0], None
            for pose in poses:
                line, pole = R.unit(pose[low + "_line"]), pose[low + "_elbow"]
                pole = R.unit(R.sub(pole, R.mul(line, R.dot(pole, line))))
                if last:
                    was = carried(last[0], last[1], line)
                    real.append(real[-1] + atan2(R.dot(R.cross(was, pole), line), R.dot(was, pole)))
                last = line, pole
            now = list(real)
            for _ in range(400):
                rough = [f for f in range(1, len(now)) if abs(now[f] - now[f - 1]) > ROLL]
                if not rough:
                    break
                near = {g for f in rough for g in range(f - 2, f + 2) if 0 < g < len(now) - 1}
                now = [(now[f - 1] + 2 * now[f] + now[f + 1]) / 4 if f in near else now[f] for f in range(len(now))]
            out[low] = [a - b for a, b in zip(now, real)]
        self.bends = (done, out)
        return out

    def sample(self, frame, resolved=True):
        frame = round(frame)
        push, turn, sink, grip = self._ready()[frame]
        pose, _ = self._bare(frame, sink)
        lower, upper = R.torso(pose["hips"], pose["chest"])
        hand = pose["right"]
        hand = pose["right"] = spun(hand, upper.turn(turn)).at(R.add(hand.p, upper.turn(push)))
        if pose["grip"] > 0:
            at = hand.point((0, 0, grip))
            held = R.grasp(at, R.mul(hand.z, self._way(frame)), R.sub(at, upper.point(R.c0("LeftShoulder"))))
            pose["left"] = R.blend(pose["left"], held, smooth(pose["grip"]))
        pose["grip"] = 0
        whole = R.motion(pose["hips"])
        for side, s in (("Right", 1), ("Left", -1)):
            low = side.lower()
            line = R.sub(pose[low].point(R.c1(side + "Wrist")), upper.point(R.c0(side + "Shoulder")))
            far = R.size(line)
            pose[low] = pose[low].at(R.add(pose[low].p, R.mul(R.unit(line), R.clamp(far, 0.66, ARM) - far)))
            # told by way of an arm held out to the side, so the one direction without an answer is through the neck
            pole = carried((0.25 * s, -0.35, -0.9), (0.6 * s, -0.8, 0), (0.85 * s, -0.2, -0.5))
            here = upper.back(line)
            pole = carried((0.85 * s, -0.2, -0.5), pole, here)
            bends = self._elbows()
            if bends:
                k, by = R.unit(here), bends[low][frame]
                pole = R.add(R.add(R.mul(pole, cos(by)), R.mul(R.cross(k, pole), sin(by))), R.mul(k, R.dot(k, pole) * (1 - cos(by))))
            else:
                pose[low + "_line"] = here
            pose[low + "_elbow"] = pole
            foot = R.sole(C._foot(pose[low + "_foot"]), (pose["ride"], whole))
            leg = lower.back(R.sub(foot.point((0, 0.25, 0)), lower.point(R.c0(side + "Hip"))))
            pose[low + "_knee"] = carried((0, -1, 0), (0.25 * s, 0, -1), leg)
        return pose


def m1_1():
    """Beckon: the free hand calls the enemy closer while the scythe sinks away behind him, then the hook is there."""
    c = Reaper("m1_1", 80)
    c.guard(0)
    c.key(4, "out", hips=(0.14, -0.45, 0.28, -4, -44, 3), chest=(-8, -14, 6), head=(0, 6, -6),
          left=L(-1.9, 0.5, -1.0, 0.0, 0.9, -0.3, -0.8, 0.4, -0.5))
    c.sc(6, 1.7, 0.0, -0.2, -112, 46, -30, "out")
    c.key(14, hips=(0.2, -0.62, 0.42, -3, -58, 5), chest=(-9, -30, 9), head=(3, 10, -8),
          left=L(-2.5, 1.0, -0.6, 0.2, 0.3, -0.9, -0.9, 0.3, 0.1))
    c.sc(14, 1.6, -0.1, 0.35, -138, 12, 0)
    c.mark("windup", 14)
    c.key(20, "linear", hips=(0.2, -0.68, 0.46, -3, -62, 5), chest=(-10, -34, 10), left=L(-2.3, 1.35, -0.5, 0.3, 0.5, -0.8, -0.2, 1, 0.4))
    c.sc(19, 1.55, -0.15, 0.45, -146, 6, 0, "linear")
    c.stay(15, "left_foot")
    c.key(24, left_foot=ball(-0.85, -1.45, 8))
    c.key(23, "linear", hips=(0.1, -0.72, 0.1, -7, -2, -1), chest=(-12, 2, -3))
    c.key(26, "linear", hips=(-0.08, -0.72, -0.4, -12, 16, -10), chest=(-14, 22, -16), head=(0, 0, 0))
    c.reap(19, 26, 38, [None, (1.9, 0.05, -0.75, -98, 4, -6)], (1.8, 0.3, -1.25, -42, 5, -4),
           [(0.95, 0.65, -1.5, 34, 18, -20), (-0.1, 0.5, -1.35, 88, 18, -18), (-0.45, 0.4, -1.12, 114, 25, -14)], power=3.2, settle=3.4)
    c.key(27, "in", left=L(-2.1, 0.1, -0.1, -0.7, 0.1, 0.6))
    c.key(32, "out", hips=(-0.15, -0.82, -0.5, -10, 30, -8), chest=(-14, 32, -12), left=L(-2.05, -0.55, 0.45, -0.6, -0.3, 0.7),
          right_foot=(0.62, 0.6, 0, -38, 36))
    c.key(48, "linear", hips=(-0.17, -0.86, -0.5, -10, 36, -8), chest=(-15, 38, -13), left=L(-2.1, -0.45, 0.4, -0.6, -0.25, 0.7))
    c.sc(48, -0.48, 0.42, -1.12, 116, 27, -14, "linear")
    c.mark("trail_on", 22).mark("trail_off", 33).mark("recover", 48)
    c.key(63, hips=(0, -0.5, -0.1, -6, 4, -3), chest=(-10, 20, 0), left=L(-1.7, -0.2, -0.4, -0.4, -0.2, -0.5))
    c.sc(63, 0.75, 0.35, -1.25, 104, 66, 50)
    c.stay(60)
    c.key(73, left_foot=C.GUARDS["noxling:scythe"]["left_foot"])
    c.guard(80, over=True)
    return c


def m1_2():
    """Exhume: the blade rolls over at his heel and is torn up out of the ground, the weight lifts him onto his toes."""
    c = Reaper("m1_2", 80)
    c.follow(m1_1(), 48)
    c.key(5, "out", hips=(-0.18, -0.95, -0.4, -14, 46, -4), chest=(-14, 38, -8), head=(4, -4, 4))
    c.sc(7, -0.42, 0.45, -1.15, 128, 16, -88, "linear")
    c.key(8, "inout", grip=1, grip_at=-0.7)
    c.key(8, left=L(-1.5, -0.3, -0.9, -0.5, 0.2, -0.6))
    c.key(14, hips=(-0.2, -1.0, -0.32, -16, 54, -3), chest=(-18, 42, -6))
    c.sc(15, -0.35, -0.05, -1.15, 140, -2, -188)
    c.mark("windup", 14)
    c.key(18, "linear", hips=(-0.2, -1.05, -0.32, -17, 57, -3), chest=(-19, 44, -6), grip=1)
    c.sc(18, -0.35, -0.05, -1.1, 146, -4, -170, "linear")
    c.stay(13, "right_foot")
    c.key(23, right_foot=ball(0.85, -1.55, -12))
    c.key(20, "linear", grip=1)
    c.key(23, "linear", grip=0, left=L(-1.6, 0.3, -1.2, -0.6, 0.2, -0.6))
    c.key(24, "in", hips=(0.1, -0.62, -0.68, 3, 0, 5), chest=(10, -4, 12), head=(0, 0, 0))
    c.reap(18, 25, 32, [None, (-0.1, -0.05, -1.35, 100, -4, -162)], (0.5, 0.35, -1.45, 40, 8, -154),
           [(1.3, 0.72, -1.3, -12, 22, -150), (1.65, 1.05, -0.95, -46, 36, -144)], power=4)
    c.key(26, "in", left=L(-2.3, -0.1, -0.2, -0.8, -0.2, 0.4))
    c.key(32, "out", hips=(0.2, -0.12, -0.55, 7, -34, 8), chest=(14, -26, 12), head=(-4, 4, 0),
          left=L(-1.9, -0.45, 0.35, -0.6, -0.4, 0.6), left_foot=ball(-0.85, -1.45, 8, 34))
    c.key(48, "linear", hips=(0.22, -0.1, -0.5, 9, -40, 9), chest=(17, -30, 13), left=L(-1.95, -0.3, 0.4, -0.7, -0.3, 0.6))
    c.sc(48, 1.68, 1.1, -0.88, -52, 41, -143, "linear")
    c.mark("trail_on", 21).mark("trail_off", 33).mark("recover", 48)
    c.stay(54)
    c.key(62, hips=(0.1, -0.3, -0.2, 0, -30, 0), chest=(0, -4, 4))
    c.key(66, left_foot=C.GUARDS["noxling:scythe"]["left_foot"])
    c.stay(63, "right_foot")
    c.key(76, right_foot=C.GUARDS["noxling:scythe"]["right_foot"])
    c.guard(80)
    return c


def m1_3():
    """Harrow: straight down over the head, the point bites into the ground, and he hangs himself on the haft to rip it home."""
    c = Reaper("m1_3", 104)
    c.follow(m1_2(), 48, over=True)
    c.key(6, "out", hips=(0.15, 0.0, 0.0, 10, -30, 5), chest=(16, -16, 6), head=(-6, 0, 0),
          left=L(-0.6, 1.5, -1.0, 0.2, 0.7, 0.5))
    c.sc(7, 1.15, 1.7, -0.3, 34, 128, 78, "out")
    c.key(10, "inout", grip=1, grip_at=0.7)
    c.key(14, hips=(0.1, 0.08, 0.12, 13, -22, 3), chest=(20, -8, 3))
    c.sc(14, 1.15, 1.85, -0.45, 10, 132, 90)
    c.mark("windup", 14)
    c.key(22, "linear", hips=(0.08, 0.1, 0.18, 15, -20, 3), chest=(24, -6, 3))
    c.sc(22, 1.15, 1.9, -0.25, 10, 144, 90, "linear")
    c.key(22, "linear", grip=1)
    c.key(26, "linear", grip=0, left=L(-1.7, 1.2, -1.0, -0.5, 0.4, -0.5))
    c.key(30, "in", left=L(-2.1, 0.1, 0.4, -0.7, 0, 0.6))
    c.stay(10, "left_foot")
    c.key(22, left_foot=ball(-0.75, -1.5, 6, 0, 0.7))
    c.key(28, "in", left_foot=ball(-0.8, -1.8, 6))
    c.key(8, right_foot=ball(0.85, -0.6, -20))
    c.key(29, "in", hips=(0.0, -0.55, -0.7, -14, 6, 0), chest=(-18, 4, 0), head=(10, 0, 0))
    c.reap(22, 30, 34, [None, (1.4, 2.05, -0.6, -20, 84, 78)], (1.88, 0.95, -0.85, -58, -30, 46),
           [(1.88, 0.97, -0.85, -58, -29, 44)], power=3.2)
    c.bury(28, 50)
    c.key(34, "out", hips=(0.0, -0.66, -0.8, -17, 8, 0), chest=(-23, 6, 0), right_foot=ball(0.85, -0.6, -20, 34))
    c.key(42, "inout", hips=(0.08, -0.8, -0.4, -10, 4, 2), chest=(-18, 2, 2), head=(6, 0, 0), right_foot=ball(0.85, -0.6, -20, 10))
    c.sc(47, 1.88, 1.05, -0.85, -58, -31, 45, "inout")
    c.key(42, "inout", left=L(-1.9, 0.0, -0.4, -0.6, 0.2, 0.2))
    c.key(49, left=L(-1.1, 0.5, -1.4, 0.1, 0.8, -0.4))
    c.key(50, "in", hips=(0.3, -0.88, 0.5, 9, -38, 8), chest=(8, -22, 10), head=(-4, 6, 0))
    c.stay(38, "right_foot")
    c.stay(42, "left_foot")
    c.key(50, left_foot=ball(-0.8, -1.3, 6))
    c.key(47, right_foot=ball(1.0, 0.55, -48))
    c.reap(47, 50, 60, [None, (1.9, 1.05, -0.4, -54, 2, 28)], (1.82, 0.85, 0.4, -42, 36, 16),
           [(1.75, 0.95, 0.15, -36, 48, 10), (1.7, 1.0, 0.1, -52, 54, -4)], power=2.8)
    c.key(56, "out", hips=(0.36, -0.95, 0.45, 13, -48, 11), chest=(12, -32, 13), left=L(-0.8, 0.75, -1.45, 0.3, 0.9, -0.2, 0.2, 0.6, -0.8))
    c.key(68, "linear", hips=(0.38, -0.97, 0.36, 14, -52, 11), chest=(13, -36, 13), left=L(-0.7, 0.7, -1.45, 0.3, 0.9, -0.1, 0.2, 0.7, -0.7))
    c.sc(68, 1.7, 1.0, 0.1, -60, 59, -9, "linear")
    c.mark("trail_on", 25).mark("bite", 30).mark("trail_off", 57).mark("recover", 68)
    c.key(84, hips=(0.15, -0.5, 0.15, -2, -32, 0), chest=(-4, 2, 5), head=(0, 0, 0))
    c.sc(77, 1.86, 0.75, -0.4, -72, 78, -30)
    c.sc(86, 1.65, 0.25, -0.8, -84, 68, -55)
    c.stay(72)
    c.key(86, left_foot=C.GUARDS["noxling:scythe"]["left_foot"])
    c.stay(86, "right_foot")
    c.key(98, right_foot=C.GUARDS["noxling:scythe"]["right_foot"])
    c.guard(104)
    return c


def m1_4():
    """Widow's turn: he lets the scythe pull him round, leaning away from it, and it comes past at the height of a neck."""
    c = Reaper("m1_4", 100, turning=True)
    c.follow(m1_3(), 68)
    c.key(8, "out", hips=(0.25, -0.8, 0.2, 6, -60, 8), chest=(2, -34, 8), head=(0, 10, 0), left=L(-0.9, 0.3, -1.4, 0.3, 0.5, -0.8))
    c.sc(8, 1.75, 0.35, 0.2, -40, 14, 0, "out")
    c.mark("windup", 8)
    c.key(15, "in", hips=(0.15, -0.8, 0.1, 2, -30, 9), chest=(0, -20, 8))
    c.key(22, "linear", hips=(-0.05, -0.64, -0.3, 0, 32, 12), chest=(0, -16, 8))
    c.key(29, "linear", hips=(-0.15, -0.5, -0.5, 0, 128, 13), chest=(0, -26, 8), left=L(-2.2, 0.8, -0.3, -0.9, 0.2, 0))
    c.key(34, "linear", hips=(-0.05, -0.7, -0.55, -4, 212, 4)).key(36, "linear", hips=(0.02, -0.9, -0.58, -6, 280, -2))
    c.key(38, "linear", hips=(0.1, -1.12, -0.6, -8, 368, -8), chest=(-10, 4, -14))
    c.key(8, gaze=1).key(18, "linear", gaze=0.3, head=(0, 40, 0)).key(27, "linear", gaze=0.2, head=(0, 55, 0)).key(33, "linear", gaze=1, head=(0, 0, 0))
    c.sc(15, 1.95, 0.85, -0.35, -66, 50, -2)
    c.sc(22, 1.9, 0.6, -0.4, -112, 10, 0)
    c.reap(29, 38, 50, [(2.0, 0.6, 0.1, -112, -4, 6), (1.95, 0.62, -0.6, -88, -4, 10)], (1.45, 1.0, -1.2, -4, 18, 4),
           [(0.95, 1.3, -1.25, 30, 27, -4), (0.55, 1.6, -1.05, 60, 36, -16)], lead=0.2)
    c.key(39, "in", left=L(-2.2, 0.5, 0.2, -0.9, 0.1, 0.4))
    c.key(44, "out", hips=(-0.1, -0.5, -0.7, 4, 386, -8), chest=(12, 18, -10), left=L(-2.15, 0.2, 0.6, -0.8, 0, 0.6))
    c.key(62, "linear", hips=(-0.1, -0.45, -0.68, 6, 392, -8), chest=(16, 22, -11), left=L(-2.1, 0.3, 0.55, -0.8, 0.1, 0.6))
    c.sc(62, 0.5, 1.65, -1.0, 68, 40, -18, "linear")
    c.mark("trail_on", 24).mark("trail_off", 45).mark("recover", 62)
    c.key(11, left_foot=ball(-0.8, -1.3, -28, 12))
    c.swivel("left_foot", 14, 37, -0.8, -1.3, 10)
    c.stay(13, "right_foot")
    c.carry("right_foot", 14, 34, [(14, 0.75, 0.75, 0.15), (22, 0.9, 0.5, 0.4), (34, 0.7, -0.5, 0.3)], -10)
    c.key(38, "in", right_foot=ball(1.2, -1.7, 345))
    c.key(42, left_foot=ball(-0.8, -1.3, 385, 24))
    c.stay(68)
    c.key(80, hips=(0, -0.5, -0.2, -6, 350, -3), chest=(-9, 18, 2))
    c.key(82, right_foot=(0.62, 0.6, 0, 322, 10))
    c.stay(82, "left_foot")
    c.key(94, left_foot=(-0.55, -0.55, 0, 366))
    c.sc(82, 1.0, 0.5, -1.25, 75, 70, 60)
    c.guard(100, turns=1, over=True)
    return c


def m1_5():
    """Last rites: the scythe goes over his head and hangs there far too long, one slow step, then it falls through everything."""
    c = Reaper("m1_5", 126)
    c.follow(m1_4(), 62)
    c.key(8, "out", hips=(0.0, -0.4, -0.35, 0, 20, -2), chest=(4, 14, -2), head=(-2, 0, 2))
    c.sc(8, 0.6, 1.1, -1.2, 74, 48, 0, "out")
    c.sc(18, 1.2, 1.6, -0.6, -30, 76, 0)
    c.key(12, left=L(-0.7, 1.0, -1.4, 0.3, 0.9, 0))
    c.key(19, "inout", grip=1, grip_at=0.75)
    c.key(24, hips=(0.15, -0.05, 0.25, 9, -40, 6), chest=(14, -26, 8), head=(-8, 8, -8))
    c.sc(27, 1.45, 1.6, -0.1, -112, 58, 14)
    c.mark("windup", 27)
    c.key(38, "linear", hips=(0.18, 0.0, 0.32, 12, -48, 7), chest=(19, -32, 10), head=(-10, 12, -12), grip=1)
    c.sc(38, 1.45, 1.65, 0.1, -128, 52, 18, "linear")
    c.stay(8, "right_foot")
    c.key(20, right_foot=ball(0.7, 0.55, -38))
    c.stay(16, "left_foot")
    c.key(30, left_foot=ball(-0.6, -1.0, 4, 0, 0.75))
    c.key(39, "linear", left_foot=ball(-0.6, -1.15, 4, 0, 0.8))
    c.key(44, "in", left_foot=ball(-0.95, -1.88, 10))
    c.key(41, "linear", grip=1)
    c.key(44, "linear", grip=0, left=L(-2.0, -0.1, -0.4, -0.6, 0.0, 0.4))
    c.key(45, "in", hips=(-0.05, -0.98, -0.8, -18, 12, -6), chest=(-24, 14, -11), head=(4, 0, 0))
    c.reap(38, 46, 62, [None, (1.9, 1.6, 0.0, -92, 66, 22)], (1.55, 0.95, -1.2, -10, 18, 36),
           [(1.15, 0.45, -1.45, 26, -2, 36), (0.35, 0.05, -1.4, 74, -12, 18), (-0.45, -0.05, -1.1, 116, 0, 0), (-0.55, 0.1, -0.95, 138, 6, -8)], power=3.8)
    c.key(48, "in", left=L(-2.0, -0.2, 0.7, -0.7, 0, 0.6))
    c.key(54, "out", hips=(-0.2, -1.12, -1.0, -20, 44, -8), chest=(-22, 38, -14), head=(2, 0, 4), left=L(-2.05, -0.25, 0.95, -0.6, 0.0, 0.7),
          right_foot=ball(0.7, 0.2, -38, 40))
    c.key(76, "linear", hips=(-0.22, -1.24, -0.96, -20, 52, -8), chest=(-24, 46, -14), left=L(-2.1, -0.3, 0.9, -0.7, 0.1, 0.7))
    c.sc(76, -0.6, 0.15, -0.9, 146, 10, -8, "linear")
    c.mark("trail_on", 41).mark("trail_off", 55).mark("recover", 76)
    c.key(98, hips=(0, -0.6, -0.35, -8, 10, -3), chest=(-12, 24, 0), head=(0, 0, 0))
    c.sc(87, -0.1, -0.1, -1.45, 128, 22, 6, "linear")
    c.sc(98, 0.7, 0.35, -1.25, 108, 62, 46)
    c.stay(94)
    c.key(108, left_foot=C.GUARDS["noxling:scythe"]["left_foot"])
    c.stay(108, "right_foot")
    c.key(120, right_foot=C.GUARDS["noxling:scythe"]["right_foot"])
    c.guard(126, over=True)
    return c


def q():
    """Widow's crescent: the scythe wheels over his head on one hand while the other picks the victim, then a long reach
    on the wrong foot lets the edge fly off it."""
    c = Reaper("q", 90)
    c.guard(0)
    c.key(4, "out", hips=(0.1, -0.5, 0.2, -2, -34, 4), chest=(-6, -8, 6), left=L(-1.1, 0.6, -1.45, 0.1, 0.9, -0.4, 0.2, 0.5, -1))
    c.sc(5, 1.55, 1.1, -0.4, -112, 54, -34, "out")
    c.key(11, hips=(0.05, -0.18, 0.3, 6, -26, 2), chest=(10, -6, 0), head=(-4, 0, -6), left=L(-1.45, 0.9, -1.5, -0.1, 0.8, -0.5, 0.2, 0.4, -1))
    c.sc(11, 1.5, 2.05, -0.2, -114, 2, -2, "linear")
    c.mark("windup", 11)
    c.sc(13, 1.45, 2.12, -0.2, -80, -14, 0, "linear")
    c.sc(16, 1.45, 2.2, -0.25, -29, -2, 0, "linear")
    c.sc(20, 1.25, 2.2, -0.35, 41, 14, 0, "linear")
    c.sc(24, 1.2, 2.2, -0.2, 112, 11, 0, "linear")
    c.key(23, hips=(0.05, -0.3, 0.45, 8, -46, 5), chest=(12, -26, 6), head=(-2, 6, -8), left=L(-1.45, 0.95, -1.5, -0.1, 0.8, -0.5, 0.2, 0.4, -1))
    c.stay(3, "left_foot")
    c.key(11, left_foot=ball(-0.7, 0.45, 30))
    c.stay(18, "right_foot")
    c.key(28, right_foot=ball(0.75, -1.75, 0))
    c.key(29, "in", hips=(0.0, -0.78, -0.6, -15, 6, -7), chest=(-16, 10, -14), head=(0, 0, 0))
    c.reap(24, 30, 42, [None, (1.9, 1.7, -0.6, 258, 14, 0)], (1.75, 0.95, -1.05, 328, 16, -14),
           [(1.0, 0.75, -1.5, 390, 4, 8), (0.1, 0.55, -1.4, 444, 6, 4), (-0.35, 0.45, -1.1, 474, 10, 0)], power=2.6, lead=0.42)
    c.key(31, "in", left=L(-2.0, 0.5, 0.3, -0.8, 0.2, 0.5))
    c.key(37, "out", hips=(-0.08, -0.86, -0.75, -14, 34, -8), chest=(-14, 34, -10), left=L(-2.0, 0.1, 0.8, -0.7, 0, 0.7),
          left_foot=ball(-0.7, 0.45, 30, 36))
    c.key(52, "linear", hips=(-0.1, -0.9, -0.74, -14, 40, -8), chest=(-17, 43, -12), left=L(-2.05, 0.25, 0.75, -0.7, 0.1, 0.7))
    c.sc(52, -0.47, 0.45, -1.06, 481, 11, -5, "linear")
    c.mark("trail_on", 12).mark("trail_off", 38).mark("recover", 52)
    c.key(68, hips=(0, -0.5, -0.2, -6, 4, -3), chest=(-9, 20, 0), left=L(-1.7, -0.2, -0.4, -0.4, -0.2, -0.5))
    c.sc(68, 0.75, 0.45, -1.25, 462, 68, 50)
    c.stay(60)
    c.key(74, right_foot=C.GUARDS["noxling:scythe"]["right_foot"])
    c.stay(72, "left_foot")
    c.key(86, left_foot=C.GUARDS["noxling:scythe"]["left_foot"])
    c.guard(90, over=True, a=1)
    return c


def e():
    """Gravepull: the scythe stands by itself while his claw goes down for them, brings the dead hands up, and then
    everything is torn to him, fist first, blade after."""
    c = Reaper("e", 110)
    c.guard(0)
    c.key(5, "out", hips=(0.08, -0.12, 0.15, 4, -30, 0), chest=(8, -4, 2), left=L(-1.5, 1.6, -0.9, -0.1, 0.9, 0.2, 0.2, 0.3, -1))
    c.sc(8, 1.62, -0.5, -0.8, -90, 84, -72, "in")
    c.plant(10, 46, 1.62, -0.81, -0.68)
    c.mark("stamp", 10)
    c.key(15, hips=(-0.12, -0.8, -0.2, -28, 6, 2), chest=(-34, 2, 4), head=(14, 0, 4), left=L(-1.55, 0.1, -1.6, -0.1, -0.7, -0.7, 0, -1, -0.4))
    c.key(20, "linear", hips=(-0.14, -0.83, -0.22, -30, 8, 2), chest=(-38, 4, 4), left=L(-1.5, 0.05, -1.6, 0.3, -0.6, -0.7, 0, -1, -0.2))
    c.mark("windup", 15)
    c.stay(8, "left_foot")
    c.key(14, left_foot=ball(-0.85, -1.3, 14))
    c.key(8, right_foot=ball(0.6, 0.5, -30, 8))
    c.key(29, "in", hips=(-0.02, -0.72, -0.34, 4, -4, 1), chest=(14, -10, 7), head=(-4, 0, -4))
    c.key(26, "in", left=L(-1.35, 0.1, -1.6, -0.1, 0.4, -0.9, 0.3, 0.8, -0.4))
    c.striker(1, "LeftHand")
    c.hit(30, ease="linear", left=L(-2.2, 1.75, -0.75, -0.35, 0.9, -0.2, 0.2, 0.3, 1))
    c.key(34, "out", hips=(0.0, -0.62, -0.36, 4, -2, 1), chest=(16, -6, 8), head=(-8, 0, -6), left=L(-1.95, 2.25, -0.4, -0.15, 0.95, 0.15, 0.2, 0.1, 1))
    # the claw closes, the weight goes back, nothing gives yet
    for i, f in enumerate((39, 42, 45, 48)):
        s = 1 if i % 2 else -1
        c.key(f, "inout", hips=(-0.05 - 0.03 * s, -0.72 - 0.06 * i, -0.2 + 0.04 * i, 6 + i, 2 * s, 2 + 2 * s), chest=(12 + 2 * i, -3 - 3 * s - 4 * i, 5 - 2 * s),
              left=L(-1.85 + 0.1 * i, (1.45, 1.1, 1.25, 0.8)[i], -1.1, 0.0, 0.9, 0.0, 0.3, 0.1, 1))
    c.key(53, "linear", hips=(0.0, -0.45, -0.25, -2, -14, 3), chest=(0, -28, 6), left=L(-1.3, 1.2, -1.5, 0.2, 0.9, -0.1, 0.3, 0.1, 1))
    c.sc(47, 1.62, -0.35, -0.7, -90, 84, -72, "linear")
    c.sc(53, 1.85, 0.5, -0.75, -86, 78, -40, "inout")
    c.stay(48)
    c.key(57, right_foot=ball(0.9, 0.55, -10))
    c.stay(56, "left_foot")
    c.key(63, left_foot=ball(-0.82, -0.68, 24))
    c.key(61, "in", hips=(0.1, -0.7, 0.1, -7, 30, -7), chest=(-15, 32, -8), head=(0, 0, 0), left=L(-2.45, 0.2, 0.15, -0.3, 0.3, -0.9))
    c.reap(53, 62, 72, [None, (1.7, 1.35, -0.5, -66, 74, 0)], (1.75, 0.95, -1.0, -60, 10, -60),
           [(1.3, 0.6, -1.3, 20, 0, 52), (0.75, 0.45, -1.25, 62, -4, 44)], power=3.2)
    c.key(68, "out", hips=(0.12, -0.78, 0.12, -10, 42, -9), chest=(-22, 34, -10), left=L(-1.95, -0.1, 0.65, -0.4, 0.2, -0.8))
    c.key(80, "linear", hips=(0.12, -0.74, 0.12, -10, 45, -9), chest=(-22, 37, -10), left=L(-1.95, -0.05, 0.6, -0.4, 0.2, -0.8))
    c.sc(80, 0.7, 0.45, -1.22, 66, -3, 40, "linear")
    c.mark("trail_on", 56).mark("trail_off", 69).mark("recover", 80)
    c.key(94, hips=(0.05, -0.5, 0.1, -4, -8, -2), chest=(-9, 14, 2), left=L(-1.7, -0.3, -0.3, -0.3, -0.2, -0.9))
    c.sc(94, 1.2, 0.45, -1.2, 72, 68, 62)
    c.stay(84)
    c.key(97, left_foot=C.GUARDS["noxling:scythe"]["left_foot"])
    c.stay(96, "right_foot")
    c.key(107, right_foot=C.GUARDS["noxling:scythe"]["right_foot"])
    c.guard(110, over=True)
    return c


def r():
    """Withering hex: the haft is driven into the ground, he glides once around it bent double, one claw scratching the
    ring into the floor, and pulls the curse up out of it."""
    c = Reaper("r", 118, turning=True)
    pole = (1.0, -0.78, -1.0)
    c.guard(0)
    c.key(5, "out", hips=(0.05, -0.05, 0.05, 3, -12, 0), chest=(6, 0, 0), head=(-4, 0, 0))
    c.sc(8, 1.3, 0.75, -0.9, -40, 88, -58, "out")
    c.key(8, left=L(-1.6, 0.1, -1.2, -0.5, 0.5, -0.4))
    c.key(17, "linear", hips=(0.02, 0.0, 0.05, 7, -4, 0), chest=(12, 0, 0), left=L(-1.75, 0.35, -1.25, -0.5, 0.5, -0.4), right_foot=ball(0.87, 0.285, -38, 30), left_foot=ball(-0.59, -0.95, 6, 26))
    c.sc(20, 1.28, 1.5, -1.0, -26, 90, -58, "linear")
    c.key(20, "linear", hips=(0.0, -0.08, 0.05, 8, -4, 0), chest=(14, 0, 0))
    c.key(22, "linear", hips=(-0.06, -0.25, 0.03, 0, 0, 2), chest=(2, 4, 2))
    c.mark("windup", 8)
    c.key(20, "linear", left=L(-1.8, 0.45, -1.2, -0.5, 0.5, -0.4)).key(25, "linear", left=L(-2.35, 0.5, 0.45, -0.8, 0.2, 0.6))
    c.key(24, "linear", hips=(-0.12, -0.68, 0.12, -10, 6, 2), chest=(-16, 10, 2), head=(6, 0, 0))
    c.sc(22, 1.32, 1.15, -0.95, -24, 90, -58, "linear")
    c.sc(24, 1.15, 0.27, -1.0, -20, 90, -58, "linear")
    c.hit(24, right_foot=ball(0.87, 0.285, -38, 12), left_foot=ball(-0.59, -0.95, 6))
    c.plant(24, 62, *pole)
    c.key(28, "out", hips=(-0.12, -0.72, 0.12, -11, 2, 2), chest=(-18, 8, 2))
    c.key(32, "inout", left=L(-1.9, -0.55, -0.7, -0.5, -0.8, -0.2, -0.3, -1, 0))
    # once around the haft, hanging away from it
    first, last = 28, 58
    for f in range(first, last + 1):
        u = (f - first) / (last - first)
        turn = 360 * (0.3 * u + 0.7 * smooth(u))
        t, near = radians(turn), smooth(min(1, u * 5, (1 - u) * 6))
        x, z = -pole[0], -0.08 - pole[2]
        far = 1 + 0.04 * near
        c.key(f, "linear", hips=(pole[0] + far * (x * cos(t) + z * sin(t)), -0.66 + 0.11 * near, pole[2] + far * (z * cos(t) - x * sin(t)),
                                 -11 - 13 * near, turn, 2 + 20 * near))
    c.key(36, chest=(-24, 14, 12), head=(4, 30, 0), gaze=0.2, left=L(-2.0, -0.6, -0.35, -0.5, -0.8, 0.1, -0.3, -1, 0))
    c.key(57, "inout", chest=(-17, 10, 4))
    c.key(52, "linear", chest=(-24, 10, 12), head=(4, 20, 0), gaze=0.4, left=L(-2.0, -0.6, -0.35, -0.5, -0.8, 0.1, -0.3, -1, 0))
    c.key(27, ride=0).key(29, ride=1).key(54, "linear", ride=1).key(56, "inout", ride=0)
    c.stay(27)
    c.key(29, right_foot=(0.5, 0.85, 1.05, -10, 0), left_foot=(-0.35, 0.3, 1.5, 10, 0))
    c.key(54, right_foot=(0.5, 0.95, 1.05, -10, 0), left_foot=(-0.4, 0.1, 1.3, 10, 0))
    c.key(55, "linear", right_foot=(0.5, 0.95, 1.05, 350, 0), left_foot=(-0.4, 0.1, 1.3, 370, 0))
    c.key(57, "out", right_foot=ball(0.8, 0.75, 330, 14), left_foot=ball(-0.7, -0.95, 366))
    c.mark("circle", 30).mark("windup2", 58)
    c.key(62, "inout", hips=(-0.1, -0.95, 0.06, -18, 367, 3), chest=(-28, 14, 3), head=(8, 0, 0), gaze=1, left=L(-1.7, -0.7, -0.9, -0.4, -0.8, -0.4, -0.3, -1, 0))
    c.key(66, "in", hips=(-0.1, -0.25, -0.22, 7, 371, 7), chest=(16, 6, 11), head=(-6, 0, -4))
    c.key(64, "in", left=L(-1.75, 0.3, -1.4, -0.3, 0.4, -0.8, 0.2, 0.8, -0.4))
    c.striker(2, "LeftHand")
    c.hit(66, ease="linear", left=L(-2.05, 2.0, -0.35, -0.3, 0.9, 0.1, 0.2, 0.2, 1))
    c.key(71, "out", hips=(-0.1, -0.2, -0.22, 8, 374, 8), chest=(19, 10, 12), head=(-8, 0, -8), left=L(-2.0, 2.2, -0.35, -0.3, 0.9, -0.05, 0.2, 0.3, 0.9))
    c.key(84, "linear", hips=(-0.08, -0.34, -0.1, 7, 379, 5), chest=(17, 16, 9), left=L(-2.15, 1.8, -0.7, -0.45, 0.65, -0.3, 0.2, 0.7, 0.5))
    # the haft is torn out of the ground with the curse
    c.sc(62, 0.68, -0.6, -0.95, -20, 90, -58, "linear")
    c.sc(66, 1.2, 0.7, -0.95, -46, 64, -58, "in")
    c.sc(71, 1.3, 0.85, -0.9, -52, 60, -58, "out")
    c.sc(84, 1.25, 0.7, -0.95, -48, 64, -60, "linear")
    c.mark("trail_on", 32).mark("trail_off", 57).mark("recover", 84)
    c.key(98, hips=(0.02, -0.45, 0.02, -2, 336, -2), chest=(-4, 6, 4), head=(0, 0, 0), left=L(-1.8, 0.4, -0.7, -0.4, 0.2, -0.8))
    c.stay(90)
    c.key(101, right_foot=(0.62, 0.6, 0, 322, 10))
    c.stay(100, "left_foot")
    c.key(112, left_foot=(-0.55, -0.55, 0, 366))
    c.guard(118, turns=1)
    return c


def c_():
    """Soul sip: one flat reap as wide as he can reach, and with the same turn he leans back and drinks what it opened."""
    c = Reaper("c", 104)
    c.guard(0, over=True)
    c.key(5, "out", hips=(-0.05, -0.42, 0.1, -4, 4, -2), chest=(-6, 18, -2), left=L(-1.5, 0.1, -1.1, -0.4, 0.6, -0.5))
    c.sc(6, 0.7, 0.75, -1.25, 98, 72, 128, "linear")
    c.key(10, "inout", grip=1, grip_at=-0.7)
    c.key(14, hips=(-0.2, -0.85, 0.15, -10, 48, -5), chest=(-16, 40, -8), head=(4, -6, 4))
    c.sc(14, -0.3, 0.35, -1.2, 126, 10, 184)
    c.mark("windup", 14)
    c.key(21, "linear", hips=(-0.22, -0.92, 0.2, -11, 54, -5), chest=(-18, 45, -8), grip=1)
    c.sc(20, -0.35, 0.3, -1.1, 138, 4, 186, "linear")
    c.stay(4, "left_foot")
    c.key(13, left_foot=ball(-0.75, 0.3, 40, 8))
    c.stay(17, "right_foot")
    c.key(26, right_foot=ball(0.95, -1.75, -12))
    c.key(23, "linear", grip=1).key(26, "linear", grip=0, left=L(-1.9, 0.2, -0.9, -0.6, 0.2, -0.6))
    c.key(27, "in", hips=(0.05, -0.98, -0.55, -12, 2, -5), chest=(-20, 4, -13), head=(0, 0, 0))
    c.reap(20, 28, 42, [None, (0.0, 0.25, -1.4, 94, -2, 196)], (0.65, 0.12, -1.45, 40, 0, 204),
           [(1.55, 0.4, -1.2, -14, 5, 200), (1.9, 0.5, -0.95, -38, 8, 194), (1.95, 0.55, -0.85, -46, 10, 190)], power=2.9, settle=4.2)
    c.key(28, "in", left=L(-2.25, 0.0, 0.2, -0.8, 0.1, 0.3))
    c.key(36, "out", hips=(0.15, -0.78, -0.55, -2, -4, 6), chest=(4, -2, 10), head=(2, 0, 0),
          left=L(-1.7, 0.7, -1.2, -0.5, 0.4, -0.7, 0.2, 0.7, -0.5), left_foot=ball(-0.75, 0.3, 40, 34))
    # the cupped hand carries it to his mouth while the scythe hangs out behind him
    c.key(50, "inout", hips=(0.1, -0.45, -0.3, 10, -8, 4), chest=(20, -4, 6), head=(26, 10, 6), gaze=0.4,
          left=L(-0.75, 1.35, -1.15, 0.5, 0.75, 0.4, 0.3, 0.3, 1))
    c.sc(50, 1.95, 0.55, -0.82, -48, 9, 189, "linear")
    c.key(62, "linear", hips=(0.1, -0.38, -0.25, 11, -8, 4), chest=(21, -3, 6), head=(32, 10, 8), gaze=0.3,
          left=L(-0.65, 1.5, -1.05, 0.5, 0.75, 0.5, 0.3, 0.3, 1))
    c.sc(62, 1.97, 0.45, -0.8, -48, 4, 189, "linear")
    c.key(55, "inout", head=(34, 10, 8)).key(58, "inout", head=(29, 10, 8))
    c.mark("trail_on", 23).mark("drink", 44).mark("trail_off", 40).mark("recover", 62)
    c.key(82, hips=(0.1, -0.4, 0, -2, -28, 0), chest=(-2, 2, 4), head=(0, 0, 0), gaze=1, left=L(-1.6, 0.1, -0.9, -0.2, 0.2, -0.9))
    c.sc(72, 1.95, 0.8, -0.75, -62, 62, 226)
    c.sc(82, 1.65, 0.4, -0.5, -100, 64, 270)
    c.stay(72)
    c.key(86, right_foot=C.GUARDS["noxling:scythe"]["right_foot"])
    c.stay(86, "left_foot")
    c.key(98, left_foot=C.GUARDS["noxling:scythe"]["left_foot"])
    c.guard(104, dip=1)
    return c


def x():
    """Black eclipse: he rises drawing one slow ring with the blade until the moon is dark, hooks it, hangs his whole
    weight on it while it does not move, and then it does."""
    c = Reaper("x", 218)
    c.guard(0)
    c.key(6, "out", hips=(0.0, -0.75, 0.05, -14, -12, 0), chest=(-20, 2, 0), head=(-10, 0, 0), left=L(-1.7, -0.5, -0.6, -0.3, -0.9, 0, 0, 0, -1))
    c.sc(8, 1.5, 0.1, -0.95, -84, 70, -60, "out")
    c.key(16, "linear", hips=(0.0, -0.95, 0.05, -18, -8, 0), chest=(-26, 0, 0), head=(-14, 0, 0))
    c.mark("windup", 6).mark("rise", 16)
    c.stay(15)
    c.key(19, "linear", right_foot=ball(0.87, 0.285, -38, 34, 0.02), left_foot=ball(-0.59, -0.95, 6, 32, 0.02))
    c.key(34, right_foot=(0.45, 0.35, 1.7, -14, 0), left_foot=(-0.4, -0.05, 1.35, 6, 0))
    c.key(56, right_foot=(0.4, 0.8, 4.0, -10, 0), left_foot=(-0.35, 0.05, 3.5, 6, 0))
    c.key(78, right_foot=(0.6, 1.55, 4.5, -18, 0), left_foot=(-0.45, -0.25, 3.5, 10, 0))
    c.key(34, hips=(0.0, 0.7, 0.05, -4, -10, -2), chest=(-6, 0, 0), head=(-8, 0, 0), left=L(-1.9, -0.2, -0.3, -0.5, -0.8, 0.1, 0, 0, -1))
    c.key(56, hips=(0.0, 2.75, 0.0, 6, -6, 2), chest=(8, 0, 2), head=(4, 0, 0), left=L(-2.1, 0.7, -0.2, -0.8, 0.3, 0.2))
    # the ring: the haft draws a cone round the upright, the point runs ahead of it
    for f, a, el in ((22, -96, 66), (30, -62, 62), (35, -28, 42), (40, 14, 30), (47, 90, 30), (53, 165, 34), (59, 216, 36), (65, 244, 46), (71, 266, 66)):
        c.sc(f, 1.3 - 0.3 * sin(radians(a)), 0.6 + min(1, (f - 22) / 26) * 1.45, -0.45 - 0.2 * cos(radians(a)), a, el, -40 + min(1, (f - 22) / 20) * 40, "flow")
    c.mark("ring", 24).mark("trail_on", 24)
    c.key(70, hips=(0.0, 3.0, 0.05, -4, -8, 3), chest=(-6, -4, 2), head=(6, 0, 0), left=L(-1.3, 0.5, -1.4, -0.1, 0.5, -0.8))
    c.key(75, "in", hips=(0.0, 3.35, 0.0, 8, -4, 2), chest=(18, 0, 2), head=(14, 0, 0))
    c.hit(76, ease="linear", left=L(-2.4, 1.2, 0.0, -0.9, 0.4, 0.1))
    c.sc(76, 1.0, 2.25, -0.25, 300, 88, 0, "in")
    c.key(82, "out", hips=(0.0, 3.55, 0.0, 14, 0, 2), chest=(28, 4, 3), head=(22, 0, 0), left=L(-2.35, 1.35, 0.4, -0.85, 0.4, 0.4))
    c.key(94, "linear", hips=(0.0, 3.6, 0.05, 14, 3, 2), chest=(29, 7, 3), head=(24, 0, 0))
    c.sc(94, 1.0, 2.28, -0.15, 352, 92, 4, "linear")
    # hooked: the haft falls back behind the moon
    c.key(98, left=L(-1.2, 1.7, -0.9, 0.2, 0.7, 0.5))
    c.key(106, "inout", hips=(0.05, 3.75, 0.2, 18, -12, 3), chest=(30, -12, 4), head=(8, 0, 0),
          right_foot=(0.55, 1.2, 4.6, -14, 0), left_foot=(-0.45, 0.45, 4.6, 10, 0))
    c.sc(108, 1.15, 2.05, 0.0, 366, 124, 90, "inout")
    c.mark("hook", 108)
    c.key(118, "in", hips=(0.05, 3.35, 0.1, -5, 0, 0), chest=(-5, 0, 0), head=(14, 0, 0),
          right_foot=(0.65, 0.7, 3.7, -14, 0), left_foot=(-0.5, -0.5, 3.4, 6, 0))
    c.key(125, right_foot=(0.65, -1.0, 2.75, -14, 0), left_foot=(-0.45, -1.4, 3.1, 6, 0))
    c.reap(110, 118, 128, [None], (1.2, 1.35, -0.95, 366, 84, 64), [(1.2, 1.75, -0.75, 366, 84, 62), (1.2, 2.2, -0.45, 366, 84, 60)], power=3.4)
    # it does not give; he hangs there and shakes
    c.key(125, hips=(0.1, 2.3, -0.3, 14, 4, 7), chest=(8, 0, 4), head=(12, 0, 0), left=L(-2.0, -0.2, -0.7, -0.4, -0.5, -0.6))
    for i, f in enumerate((127, 130, 133, 136)):
        s = 1 if i % 2 else -1
        c.key(f, "inout", hips=(0.1 + 0.04 * s, 2.28 - 0.03 * i, -0.24 + 0.08 * i, 11 - 4 * i, 4 + 3 * s, 6 + 3 * s), chest=(6 - 3 * i, -4 * s, 3 - 3 * s))
    c.sc(137, 1.2, 2.12, -0.5, 366, 80, 62, "linear")
    c.key(136, right_foot=(0.65, 0.1, 2.5, -14, 0), left_foot=(-0.5, -0.8, 2.65, 6, 0))
    c.mark("fall", 138)
    c.key(141, left=L(-1.4, 1.3, -1.2, -0.3, 0.6, -0.6))
    c.key(144, "linear", hips=(0.0, 1.2, -0.4, -16, 4, 0), chest=(-16, 4, 0), head=(14, 0, 0),
          right_foot=(0.7, 0.6, 2.2, -20, 10), left_foot=(-0.6, -1.0, 2.2, 6, 0))
    c.key(149, "in", hips=(0.0, -0.85, -0.65, -18, 10, 2), chest=(-24, 8, 2), head=(12, 0, 0))
    c.key(149, "linear", right_foot=ball(0.85, 0.55, -30, 30), left_foot=ball(-0.8, -1.7, 8))
    c.reap(138, 150, 156, [None, (1.5, 1.95, -0.7, 346, 66, 72)], (1.8, 1.55, -0.9, 308, -12, 50), [(1.8, 1.53, -0.9, 308, -15, 50)], power=3.4)
    c.bury(149, 178)
    c.key(150, "in", left=L(-2.2, 0.5, 0.6, -0.7, 0.3, 0.6))
    c.key(155, "out", hips=(0.0, -0.98, -0.75, -21, 14, 2), chest=(-30, 10, 2), head=(16, 0, 0), left=L(-2.0, 0.9, 0.9, -0.6, 0.5, 0.6))
    c.key(166, "inout", hips=(0.0, -0.84, -0.7, -18, 12, 2), chest=(-26, 8, 2), left=L(-2.05, 0.6, 0.8, -0.65, 0.4, 0.65))
    c.key(180, "linear", hips=(0.02, -1.0, -0.68, -20, 10, 2), chest=(-31, 6, 2), head=(6, 0, 0), left=L(-2.05, 0.4, 0.75, -0.7, 0.3, 0.65))
    c.sc(180, 1.8, 1.5, -0.88, 308, -15, 50, "linear")
    c.mark("trail_off", 156).mark("recover", 180)
    c.key(198, hips=(0.05, -0.5, -0.2, -6, -16, 0), chest=(-8, 6, 2), head=(0, 0, 0), left=L(-1.7, -0.1, -0.4, -0.3, 0, -0.9))
    c.sc(198, 1.68, 0.6, -0.75, 326, 48, 10)
    c.sc(207, 1.78, 0.35, -1.05, 300, 70, -36)
    c.stay(188)
    c.key(202, left_foot=C.GUARDS["noxling:scythe"]["left_foot"])
    c.stay(202, "right_foot")
    c.key(214, right_foot=C.GUARDS["noxling:scythe"]["right_foot"])
    c.guard(218, a=1)
    return c


CLIPS = [m1_1, m1_2, m1_3, m1_4, m1_5, q, e, r, c_, x]
