"""The clips of the melodin race. How to write one: docs/combat/AUTHORING.md, worked example: cindren.py

She dances and the fight keeps her time: 120 beats a minute, 30 frames a beat, and every blow falls on a beat or on the
half between two. The combo keeps that count from hit to hit, also over the seams (hits at 14 | +30 | +30 | +30 +15 | +45).
The lute hangs by its neck in the left hand, the bowl is the heavy end. Hands are written in the space of the chest."""
import hashlib
import json
import os
from math import cos, radians, sin

import clip as C
import rigmath as R
from clip import Clip

WEAPON = "lute"
UP = (0, 1, 0.1)
PICK = (-0.75, -0.1, -0.4)
VERSION = "10"
REACH = 1.56
SOLID = ("Head", "UpperTorso", "LowerTorso", "RightUpperLeg", "LeftUpperLeg", "RightLowerLeg", "LeftLowerLeg")

# stance.ready of Data/Kits/melodin.luau, the same numbers. guards.json gets them from there when guards.luau runs again
C.GUARDS["melodin:lute"] = {
    "hips": [0.16, -0.12, 0.05, 1, -20, -5], "chest": [4, 8, 9], "grip": 0,
    "left": [[-1.6, 0.6, -0.98], [0.9, -0.42, -0.08], list(UP)],
    "right": [[1.42, -0.02, -0.98], list(PICK), [-0.5, -0.8, -0.2]],
    "right_foot": [0.52, 0.2, 0, -24], "left_foot": [-0.62, -0.5, 0, 16, 24],
}


def at(x, y, z, ax, ay, az, *push):
    """A hand in the space of the chest: where it is, where it points, where the knuckles push."""
    return ((x, y, z), (ax, ay, az), *push, "chest")


def lute(x, y, z, ax, ay, az, push=UP):
    return at(x, y, z, ax, ay, az, push)


def pick(x, y, z, *push):
    """The playing hand, fingers towards the strings."""
    return at(x, y, z, *PICK, push or (-0.5, -0.8, -0.2))


def world(x, y, z, hips, chest, ax, ay, az, push=UP):
    """The lute pointed in the world, for a blow that has to go where the enemy is."""
    upper = R.torso(hips, chest)[1]
    return at(x, y, z, *upper.back((ax, ay, az)), upper.back(push))


def _within(cf, shoulder, side):
    arm = R.sub(cf.point(R.c1(side + "Wrist")), shoulder)
    far = R.size(arm)
    return cf.at(R.sub(cf.p, R.mul(R.unit(arm), far - R.clamp(far, 0.68, REACH))))


def _plain(v):
    return [_plain(i) for i in v] if isinstance(v, (list, tuple)) else round(v, 5) + 0.0 if isinstance(v, float) else v


class Dance(Clip):
    """A clip whose lute stays out of the body and the floor: where a pose comes too close, the left hand and the way
    the lute points give way a little, spread softly over the frames around it."""
    ROUNDS, AIR = 40, 0.2

    def __init__(self, name, length):
        super().__init__(name, WEAPON, length)
        self.heels, self.shifts = True, None

    def key(self, *a, **k):
        self.shifts = None
        return super().key(*a, **k)

    def _posed(self, frame, shift):
        pose = super().sample(frame)
        upper = R.torso(pose["hips"], pose["chest"])[1]
        if shift:
            push, turn, drop = shift
            h = pose["hips"]
            pose["hips"] = (h[0], h[1] + drop, *h[2:])
            for name in C.HANDS:
                pose[name] = R.move(0, drop, 0) * pose[name]
            upper = R.torso(pose["hips"], pose["chest"])[1]
            hand = pose["left"]
            aim = R.unit(R.add(R.mul(hand.z, -1), upper.turn(turn)))
            pose["left"] = R.grasp(R.add(hand.p, upper.turn(push)), aim, R.mul(hand.y, -1))
        for name, side in (("right", "Right"), ("left", "Left")):
            pose[name] = _within(pose[name], upper.point(R.c0(side + "Shoulder")), side)
        if pose["grip"] > 0:
            # the right fist closes over the neck from above, as near to where grip_at asks as the arm allows
            hand, shoulder, best = pose["left"], upper.point(R.c0("RightShoulder")), None
            for i in range(20, 90):
                spot = hand.point((0, 0, -i * 0.02))
                held = R.grasp(spot, hand.z, R.sub(spot, shoulder))
                far = R.size(R.sub(held.point(R.c1("RightWrist")), shoulder))
                cost = max(0, far - REACH, 0.7 - far) * 50 + abs(i * 0.02 + pose["grip_at"])
                if best is None or cost < best[0]:
                    best = (cost, held)
            pose["right"] = R.blend(pose["right"], best[1], pose["grip"])
            pose["grip"] = 0
        return pose

    def _worst(self, pose, sides):
        miss = {}
        body = R.forward(R.solve(pose, sides, miss))
        hand = body["LeftHand"] * R.CF(R.WEAPON_AT)
        worst = (0, None, 0)
        for i in range(31):
            t = -1.9 + 6.0 * i / 30
            if abs(t) < 0.45:
                continue
            p = hand.point((0, 0, -t))
            if R.FLOOR + 0.12 - p[1] > worst[0]:
                worst = (R.FLOOR + 0.12 - p[1], (0, 1, 0), t)
            for part in SOLID:
                box = body[part]
                v = box.back(R.sub(p, box.p))
                room = [s / 2 + self.AIR - abs(c) for c, s in zip(v, R.SIZES[part])]
                if min(room) > worst[0]:
                    axis = room.index(min(room))
                    worst = (min(room), R.mul((box.x, box.y, box.z)[axis], 1 if v[axis] > 0 else -1), t)
        return worst, max(miss["RightFoot"], miss["LeftFoot"])

    def _clean(self):
        told = json.dumps([_plain([[t, self._track(t)] for t in C.REST if t not in C.HANDS]),
                           _plain([[[k[0], k[1].p, k[1].quat(), k[2], k[4]] for k in self._resolve()[h]] for h in C.HANDS])])
        saved = os.path.join(C.HERE, "out", "clean", "melodin_" + hashlib.md5((told + VERSION).encode()).hexdigest() + ".json")
        if os.path.exists(saved):
            with open(saved) as f:
                self.shifts = json.load(f)
            return
        n = self.length + 1

        def soft(line, keep):
            return [line[0], *(R.add(R.mul(line[f], keep), R.mul(R.add(line[f - 1], line[f + 1]), (1 - keep) / 2))
                               for f in range(1, n - 1)), line[-1]]
        push, turn, drop = [(0.0,) * 3] * n, [(0.0,) * 3] * n, [0.0] * n
        for turn_no in range(self.ROUNDS):
            sides, clean = {}, True
            for f in range(1, n - 1):
                pose = self._posed(f, (push[f], turn[f], drop[f]))
                (deep, way, t), miss = self._worst(pose, sides)
                if miss > 0.04:
                    # a foot is out of reach: the hips give way
                    drop[f] = max(-0.4, drop[f] - miss * 0.8)
                    clean = False
                if deep > 0:
                    way = R.torso(pose["hips"], pose["chest"])[1].back(R.mul(way, deep))
                    push[f] = R.add(push[f], R.mul(way, 0.45))
                    turn[f] = R.add(turn[f], R.mul(way, 0.7 / t))
                    clean = False
            if clean:
                break
            keep = 0.5 + 0.4 * turn_no / self.ROUNDS
            push, turn = soft(push, keep), soft(turn, keep)
            drop = [0.0, *((drop[f] * 2 + drop[f - 1] + drop[f + 1]) / 4 for f in range(1, n - 1)), 0.0]
        push, turn = soft(push, 0.6), soft(turn, 0.6)
        self.shifts = list(zip(push, turn, drop))
        os.makedirs(os.path.dirname(saved), exist_ok=True)
        fresh = f"{saved}.{os.getpid()}"
        with open(fresh, "w") as f:
            json.dump(self.shifts, f)
        try:
            os.replace(fresh, saved)
        except PermissionError:
            # another run is writing the same numbers
            os.remove(fresh)

    def sample(self, frame, resolved=True):
        if not resolved:
            return super().sample(frame, False)
        if self.shifts is None:
            self._clean()
        return self._posed(frame, self.shifts[round(frame)])

    # ---- writing
    def follow(self, other, frame):
        """Begin where the hit before this one opens, whole turns taken off."""
        pose = other.sample(frame)
        upper = R.torso(pose["hips"], pose["chest"])[1]
        h = pose["hips"]
        pose["hips"] = (*h[:4], (h[4] + 180) % 360 - 180, h[5])
        for name in C.REST:
            self.key(0, pin=True, **{name: upper.inv() * pose[name] if name in C.HANDS else pose[name]})
        for foot in C.FEET:
            v = self.tracks[foot][0][1]
            if v[2] > 0.02 and v[2] < 0.06:
                self.key(0, pin=True, **{foot: (v[0], v[1], 0, v[3], v[4])})
        return self

    def yaw(self, frame):
        return C._sample(self._track("hips"), frame)[4]

    def stay(self, frame, *feet):
        """The foot is still where its last key put it."""
        for foot in feet or C.FEET:
            self.key(frame, **{foot: [k for k in self.tracks[foot] if k[0] <= frame][-1][1]})
        return self

    def toe(self, frame, *feet, heel=30):
        """Up on the ball where the foot stands, the moment before it leaves the floor."""
        for foot in feet or C.FEET:
            x, z, _, turn, _ = [k for k in self.tracks[foot] if k[0] <= frame][-1][1]
            self.key(frame - 3, **{foot: (x, z, 0, turn, 0)})
            self.key(frame, "linear", **{foot: (x, z, 0.021, turn, heel)})
        return self

    def land(self, foot, frame, x, z, turn, heel=0):
        """Straight down onto its place, so it does not scrape."""
        self.key(frame - 3, **{foot: (x, z, 0.14, turn, 0)})
        return self.key(frame, "in", **{foot: (x, z, 0, turn, heel)})

    def pivot(self, foot, first, last, ball, offset=0, heel=18):
        """The foot turns on its ball with the hips. ball: the x, z that stays on the floor."""
        for f in range(first, last + 1):
            turn = self.yaw(f) + offset
            a = radians(turn)
            self.key(f, "linear", **{foot: (ball[0] + 0.4 * sin(a), ball[1] + 0.4 * cos(a), 0.021, turn, heel)})
        return self

    def carry(self, foot, first, last, centre, path, offset=0):
        """The free foot goes round with the hips. path: (frame, degrees left of the hips, studs out, height)"""
        times, values = [p[0] for p in path], [p[1:] for p in path]
        for f in range(first, last + 1):
            i = max(0, min(len(times) - 2, sum(t <= f for t in times) - 1))
            bearing, far, up = C._hermite(times, values, i, R.clamp((f - times[i]) / (times[i + 1] - times[i]), 0, 1))
            turn = self.yaw(f)
            a = radians(turn + bearing)
            self.key(f, "linear", **{foot: (centre[0] - far * sin(a), centre[1] - far * cos(a), max(up, 0.021), turn + offset, 0)})
        return self

    def unwind(self, frame, *feet):
        """The same foot, counted from zero again after a whole turn."""
        for foot in feet:
            x, z, up, turn, heel = [k for k in self.tracks[foot] if k[0] <= frame][-1][1]
            self.key(frame + 1, "linear", **{foot: (x, z, up if up > 0.05 else 0, (turn + 180) % 360 - 180, heel)})
        return self


def home(c, first, last, feet=("left_foot", "right_foot"), turns=0):
    """Back to the ready stance: the hips first, one foot after the other, the lute last."""
    g = C.guard(WEAPON)
    span = last - first
    h = g["hips"]
    c.stay(first + round(span * 0.12), feet[0])
    c.key(first + round(span * 0.5), **{feet[0]: g[feet[0]]})
    c.stay(first + round(span * 0.45), feet[1])
    c.key(first + round(span * 0.85), **{feet[1]: g[feet[1]]})
    c.key(first + round(span * 0.62), hips=(h[0] - 0.1, h[1] - 0.12, h[2], h[3], h[4] + 360 * turns + 6, h[5] + 3))
    c.guard(last, "inout", turns=turns)
    return c


def m1_1():
    """Downbeat: the hip pops out to the right, then the whole body drops left onto the beat and the strum with it."""
    c = Dance("m1_1", 46)
    c.guard(0)
    c.key(5, "out", hips=(0.38, 0.02, 0.12, 4, -34, 7), chest=(8, -12, -8), head=(0, 4, 6),
          left=lute(-1.6, 0.35, -1.0, 0.9, 0.12, -0.35), right=at(1.75, 1.2, -0.75, -0.5, 0.4, -0.7))
    c.key(9, hips=(0.46, 0.06, 0.16, 6, -42, 9), chest=(12, -20, -10),
          left=lute(-1.5, 0.3, -1.05, 0.84, 0.36, -0.35), right=at(1.8, 1.6, -0.45, -0.4, 0.6, -0.6))
    c.key(4, "out", left_foot=(-0.45, -0.45, 0.4, 0))
    c.key(9, left_foot=(-0.55, -0.6, 0.6, 4))
    c.mark("windup", 9)
    c.mark("trail_on", 10)
    c.key(13, "in", left_foot=(-1.25, -0.95, 0, 26))
    c.key(13, "in", hips=(-0.42, -0.46, -0.3, -5, -16, -10), chest=(-8, -4, 13), head=(0, 0, -6))
    c.hit(14, left=lute(-1.95, 0.9, -0.95, 0.84, -0.44, -0.3), right=at(2.25, -0.4, -0.6, 0.7, -0.55, -0.3))
    c.key(18, "out", hips=(-0.54, -0.6, -0.32, -4, -12, -13), chest=(-6, 0, 17),
          left=lute(-2.0, 1.0, -0.88, 0.8, -0.54, -0.24), right=at(2.35, -0.25, 0.1, 0.9, -0.35, 0.2),
          right_foot=(0.52, 0.2, 0, -24, 34))
    c.mark("trail_off", 17)
    c.key(28, "linear", hips=(-0.58, -0.58, -0.3, -3, -10, -14), chest=(-4, 2, 19),
          left=lute(-2.0, 1.04, -0.86, 0.8, -0.56, -0.22), right=at(2.38, -0.05, 0.15, 0.95, -0.2, 0.2))
    c.mark("recover", 28)
    return home(c, 28, 46)


def m1_2():
    """Backbeat: she steps across, lets the bowl sink behind the right hip and slings it up over the left shoulder."""
    c = Dance("m1_2", 50)
    c.follow(m1_1(), 28)
    c.key(4, "out", hips=(-0.2, -0.6, -0.2, -6, -20, 2), chest=(-8, -14, 6),
          left=lute(-0.75, -0.1, -1.35, 0.9, -0.42, 0.05), right=at(2.1, 0.1, 0.15, 0.8, -0.4, 0.3))
    c.key(9, hips=(0.1, -0.72, -0.1, -8, -44, 4), chest=(-10, -36, 9), head=(0, 6, -4),
          left=lute(-0.55, -0.2, -1.35, 0.92, -0.38, 0.0), right=at(2.1, 0.5, 0.3, 0.9, 0.0, 0.3))
    c.key(12, "linear", hips=(0.12, -0.76, -0.12, -8, -46, 4), chest=(-10, -39, 9))
    c.mark("windup", 9)
    c.mark("trail_on", 12)
    c.stay(2, "right_foot")
    c.key(10, right_foot=(0.55, -0.85, 0, -22))
    c.toe(10, "left_foot")
    c.key(12, "linear", left_foot=(-1.25, -0.93, 0.12, 26))
    c.key(15, "in", hips=(-0.05, -0.2, -0.55, 4, 14, -4), chest=(6, 18, -8), head=(0, 0, 0))
    c.hit(16, left=lute(-1.6, 0.6, -1.25, 0.38, 0.05, -0.92))
    c.key(16, "in", right=at(2.2, -0.35, 0.35, 0.8, -0.5, 0.4))
    c.key(15, "in", left_foot=(-1.05, -0.35, 0.35, 30))
    c.key(20, "out", hips=(-0.1, 0.02, -0.6, 7, 34, -7), chest=(12, 32, -14), head=(-2, -6, 0),
          left=lute(-2.05, 1.35, -0.75, -0.55, 0.68, -0.42), right=at(2.1, -0.5, 0.45, 0.7, -0.6, 0.3),
          left_foot=(-1.3, 0.2, 0.85, 40), right_foot=(0.55, -0.85, 0, -22, 16))
    c.mark("trail_off", 19)
    c.key(30, "linear", hips=(-0.12, 0.0, -0.56, 7, 38, -8), chest=(13, 36, -15),
          left=lute(-2.05, 1.45, -0.7, -0.6, 0.7, -0.35), right=at(2.1, -0.58, 0.42, 0.7, -0.6, 0.3),
          left_foot=(-1.3, 0.25, 0.75, 40))
    c.mark("recover", 30)
    c.key(39, left_foot=(-0.62, -0.5, 0, 16, 24))
    c.stay(34, "right_foot")
    c.key(45, right_foot=(0.52, 0.2, 0, -24))
    c.key(40, hips=(0.05, -0.25, -0.1, 1, -10, -2), chest=(2, 6, 4),
          left=lute(-1.75, 0.8, -1.0, 0.45, 0.3, -0.85), right=at(1.6, -0.4, -0.9, -0.3, -0.4, -0.7))
    c.guard(50, "inout")
    return c


def m1_3():
    """Cue: the lute slides back under the arm like a billiard cue and the whole bowl is driven straight ahead."""
    c = Dance("m1_3", 52)
    c.follow(m1_2(), 30)
    c.key(4, left_elbow=(-1, 0, 0.3))
    c.key(36, "linear", left_elbow=(-1, 0, 0.3))
    c.key(52, left_elbow=C.REST["left_elbow"])
    back, turned = (-0.12, -0.35, 0.12, 0, 26, -4), (2, 14, -4)
    c.key(5, "out", hips=back, chest=turned, head=(0, -4, 0), left=world(-1.85, 0.2, -0.6, back, turned, 0.1, 0.1, -1.0))
    c.key(5, "inout", right=at(1.85, 0.0, -0.6, 0.2, -0.3, -0.9))
    back, turned = (-0.08, -0.5, 0.42, 0, 34, -4), (3, 18, -4)
    c.key(11, hips=back, chest=turned, left=world(-1.8, 0.0, 0.1, back, turned, 0.12, 0.1, -1.0),
          right=at(0.2, 0.55, -1.3, -0.7, 0.2, -0.6))
    c.mark("windup", 9)
    c.mark("trail_on", 12)
    c.key(7, left_foot=(-0.8, -0.2, 0.45, 26))
    c.key(11, left_foot=(-0.75, -0.5, 0.5, 16))
    c.key(15, "in", left_foot=(-0.55, -1.75, 0, 6))
    c.stay(4, "right_foot")
    c.key(9, right_foot=(0.6, 0.35, 0, -46))
    lean, bust = (-0.05, -0.62, -0.8, -9, -20, 0), (-6, -22, 0)
    c.key(15, "in", hips=lean, chest=bust, head=(2, 0, 0))
    c.hit(16, left=world(-1.95, 0.85, -1.55, lean, bust, -0.24, 0.16, -1.0))
    c.key(18, "inout", right=at(1.95, 0.75, 0.75, 0.6, 0.2, 0.7))
    c.key(16, "in", right_foot=(0.6, 0.35, 0, -46, 34))
    lean, bust = (-0.05, -0.74, -0.92, -11, -25, 0), (-8, -28, 0)
    c.key(20, "out", hips=lean, chest=bust, left=world(-1.95, 0.9, -1.55, lean, bust, -0.24, 0.24, -1.0),
          right_foot=(0.6, 0.35, 0, -46, 36))
    c.key(22, "out", right=at(1.95, 0.95, 0.9, 0.6, 0.4, 0.6))
    c.mark("trail_off", 19)
    lean, bust = (-0.05, -0.76, -0.86, -10, -23, 0), (-7, -25, 0)
    c.key(30, "linear", hips=lean, chest=bust, left=world(-1.98, 0.9, -1.45, lean, bust, -0.24, 0.32, -1.0),
          right=at(1.95, 1.05, 0.85, 0.6, 0.5, 0.5))
    c.mark("recover", 30)
    return home(c, 30, 52, ("right_foot", "left_foot"))


def m1_4():
    """Twirl: the arm stays out and the thrust becomes a turn on one toe. The bowl hits on the way past, and again half a
    beat later when she stamps home and strums."""
    c = Dance("m1_4", 66)
    c.follow(m1_3(), 30)
    c.key(2, left_foot=(-0.55, -1.75, 0, 6))
    c.key(10, left_foot=(-0.43, -0.95, 0, 6))
    c.key(5, "out", hips=(-0.1, -0.5, -0.65, -4, -2, 2), chest=(-4, 14, 4), head=(0, 4, 0),
          left=lute(-2.2, 0.45, -0.75, -0.75, 0.1, -0.65), right=at(0.7, 0.5, -1.45, -0.8, 0.2, -0.5))
    c.key(9, "linear", hips=(-0.12, -0.45, -0.7, -3, 6, 2), chest=(-3, 22, 4),
          left=lute(-2.3, 0.5, -0.5, -0.95, 0.12, -0.3))
    c.mark("windup", 7)
    c.mark("trail_on", 11)
    c.key(14, "in", hips=(-0.2, -0.1, -0.8, 0, -66, 2), chest=(2, -14, 4), head=(0, 10, 0))
    c.hit(16, "linear", left=lute(-2.45, 0.7, -0.2, -0.98, 0.06, -0.15))
    c.key(16, "linear", hips=(-0.22, -0.05, -0.8, 1, -100, 3), chest=(3, -16, 5), right=at(2.2, 0.95, -0.2, 0.9, 0.4, 0))
    c.key(23, "linear", hips=(-0.2, 0.05, -0.75, 3, -236, 3), chest=(5, -6, 5),
          left=lute(-2.4, 0.9, -0.1, -0.95, 0.25, -0.1), right=at(1.9, 1.7, -0.2, 0.5, 0.8, 0))
    c.key(28, "linear", hips=(-0.05, -0.05, -0.6, 4, -334, 5), chest=(8, -10, -2),
          left=lute(-1.9, 0.6, -0.9, 0.05, 0.4, -0.9), right=at(1.75, 1.75, -0.4, -0.2, 0.7, -0.6))
    c.key(31, "in", hips=(0.2, -0.7, -0.5, -8, -384, 6), chest=(-10, -14, -8), head=(4, 0, 0))
    c.hit(31, left=lute(-1.8, 0.8, -1.05, 0.88, -0.3, -0.34), right=at(2.2, -0.45, -0.75, 0.6, -0.6, -0.4))
    c.key(35, "out", hips=(0.26, -0.84, -0.5, -9, -392, 8), chest=(-12, -20, -12),
          left=lute(-1.8, 0.9, -1.0, 0.86, -0.4, -0.3), right=at(2.35, -0.3, -0.1, 0.9, -0.35, 0))
    c.mark("trail_off", 34)
    c.key(48, "linear", hips=(0.28, -0.8, -0.48, -8, -394, 8), chest=(-10, -22, -12),
          left=lute(-1.8, 0.95, -1.0, 0.86, -0.44, -0.27), right=at(2.38, -0.1, 0.05, 0.95, -0.2, 0.1))
    c.mark("recover", 48)
    c.key(12, gaze=1)
    c.key(16, "linear", gaze=0, head=(0, 40, 0))
    c.key(23, "linear", gaze=0, head=(0, -30, 0))
    c.key(27, "linear", gaze=1, head=(0, 0, 0))
    c.pivot("left_foot", 11, 29, (-0.47, -1.35), 16, 22)
    c.unwind(29, "left_foot")
    c.stay(8, "right_foot")
    c.carry("right_foot", 11, 28, (-0.3, -0.9), [(11, -140, 1.3, 0.25), (16, -120, 1.2, 0.7), (23, -110, 0.75, 1.0), (28, -100, 1.0, 0.6)], -30)
    c.unwind(28, "right_foot")
    c.key(31, "in", right_foot=(1.05, -0.15, 0, -42))
    return home(c, 48, 66, ("left_foot", "right_foot"), turns=-1)


def m1_5():
    """Encore: both fists close on the neck, she hops up behind the beat, waits, and breaks the lute over the stage."""
    c = Dance("m1_5", 84)
    c.follow(m1_4(), 48)
    c.key(1, "hold", grip=0)
    c.key(1, "hold", grip_at=-0.5)
    c.key(4, right=at(1.5, 0.1, -1.1, 0.0, -0.1, -1))
    c.key(8, right=at(0.6, 0.3, -1.25, -0.8, 0.1, -0.4))
    c.key(10, right_elbow=(1, -0.5, 0.1), left_elbow=(-1, -0.5, 0.1))
    c.key(54, "linear", right_elbow=(1, -0.5, 0.1), left_elbow=(-1, -0.5, 0.1))
    c.key(68, right_elbow=C.REST["right_elbow"], left_elbow=C.REST["left_elbow"])
    c.key(11, "inout", grip=1)
    c.key(5, "out", hips=(0.2, -0.8, -0.2, -6, -20, 4), chest=(-10, -10, 0), left=lute(-0.6, 0.3, -1.2, 0.92, 0.0, -0.4))
    c.key(12, hips=(0.1, 0.35, 0.05, 6, -26, 2), chest=(12, -16, 2), head=(-6, 4, 0),
          left=lute(-0.35, 1.35, -1.0, 0.84, 0.5, 0.15, (0, 0.3, 1)))
    c.key(18, "out", hips=(0.05, 0.95, 0.12, 13, -28, 3), chest=(20, -22, 4), head=(-14, 6, 0),
          left=lute(-0.1, 1.53, -0.8, 0.76, 0.46, 0.44, (0, 0.6, 1)))
    c.key(24, "linear", hips=(0.03, 1.02, 0.1, 16, -30, 3), chest=(24, -26, 4),
          left=lute(-0.1, 1.56, -0.74, 0.73, 0.4, 0.54, (0, 0.6, 1)))
    c.mark("windup", 18)
    c.mark("trail_on", 24)
    c.toe(9)
    c.key(18, "out", right_foot=(0.85, 0.65, 1.55, -26, 15), left_foot=(-0.7, 0.35, 1.9, 16, 20))
    c.key(24, "linear", right_foot=(0.88, 0.55, 1.45, -28, 15), left_foot=(-0.7, 0.2, 2.0, 16, 10))
    c.key(27, "linear", right_foot=(0.95, 0.55, 0.4, -36, 15), left_foot=(-0.75, -1.1, 0.4, 14, 0))
    c.key(28, "linear", right_foot=(0.95, 0.55, 0, -36, 20), left_foot=(-0.75, -1.3, 0, 14))
    c.key(27, "linear", hips=(0.0, -0.45, -0.5, -10, 4, 0))
    c.key(28, "linear", hips=(0.0, -0.8, -0.6, -16, 0, 2), chest=(-22, 2, -4), head=(14, 0, 0))
    c.hit(28, left=lute(-0.25, 0.0, -1.0, 0.8, -0.18, -0.56))
    c.key(31, "out", hips=(0.0, -0.92, -0.66, -18, 3, 2), chest=(-26, 4, -5), left=lute(-0.25, -0.1, -0.98, 0.82, -0.2, -0.52),
          right_foot=(0.95, 0.55, 0, -36, 34))
    c.mark("trail_off", 31)
    # wood on stone springs back
    c.key(37, "out", hips=(0.0, -0.78, -0.55, -12, -2, 2), chest=(-15, -2, -2), left=lute(-0.25, 0.1, -1.0, 0.84, 0.0, -0.5), head=(8, 0, 0))
    c.key(50, "linear", hips=(0.0, -0.84, -0.55, -13, -5, 2), chest=(-17, -4, -2), left=lute(-0.25, 0.05, -1.0, 0.85, -0.06, -0.48))
    c.mark("recover", 50)
    c.key(51, "linear", grip=1)
    c.key(60, "inout", grip=0)
    c.key(58, right=at(0.9, 0.2, -1.5, -0.7, -0.1, -0.5))
    c.key(66, hips=(0.05, -0.35, -0.2, -2, -14, -1), chest=(0, 2, 4), head=(0, 0, 0),
          left=lute(-1.4, 0.45, -1.2, 0.7, -0.2, -0.65))
    c.stay(54, "right_foot")
    c.key(66, right_foot=(0.52, 0.2, 0, -24))
    c.stay(64, "left_foot")
    c.key(77, left_foot=(-0.62, -0.5, 0, 16, 24))
    c.guard(84, "inout")
    return c


def arm(angle, out=0.55, reach=1.45):
    """The right arm on a big wheel beside her: 0 is up, 90 ahead, 180 down, 270 behind."""
    a = radians(angle)
    way = (0.0, cos(a), -sin(a))
    return at(1 + out, 0.56 + reach * way[1], reach * way[2], *way, (0.2, -way[2], way[1]))


def q():
    """Battle Hymn: she plants wide, the arm turns two windmills, each faster, and falls through the strings. Then the fist
    goes up for everybody to see."""
    c = Dance("q", 86)
    c.guard(0)
    c.key(3, "out", hips=(0.1, -0.3, 0.05, -4, -14, 0), chest=(-6, -6, 2), left=lute(-1.65, 0.5, -1.05, 0.84, -0.3, -0.4))
    c.key(8, left_foot=(-1.25, -0.6, 0, 26))
    c.stay(9, "right_foot")
    c.key(15, right_foot=(1.15, 0.25, 0, -34))
    # the elbow stays outside the wheel, or it flips as the arm goes over
    c.key(3, right_elbow=(1, 0, 0.05))
    c.key(60, "linear", right_elbow=(1, 0, 0.05))
    c.key(39, right=at(1.75, 0.35, -1.25, 0.1, 0.4, -0.9))
    for f, angle in ((4, 100), (8, 190), (12, 290), (15, 370), (18, 455), (21, 545), (24, 638), (27, 728), (29, 800)):
        c.key(f, "linear", right=arm(angle))
    c.key(9, hips=(-0.15, -0.55, 0.0, -5, 4, -3), chest=(-6, 6, -4))
    c.key(15, hips=(0.05, -0.2, 0.15, 6, -14, 2), chest=(8, -10, 4), left=lute(-1.65, 0.5, -1.05, 0.88, -0.12, -0.35))
    c.key(20, hips=(0.0, -0.6, 0.0, -5, -2, 0), chest=(-8, 2, 0))
    c.key(26, hips=(0.1, -0.16, 0.24, 12, -34, 4), chest=(18, -20, 6), head=(-10, 4, 0),
          left=lute(-1.6, 0.45, -1.1, 0.88, 0.22, -0.35))
    c.mark("windup", 12)
    c.mark("trail_on", 25)
    c.key(29, "in", hips=(-0.05, -0.85, -0.3, -8, -22, -5), chest=(-12, -8, 6), head=(6, 0, 0))
    c.hit(30, left=lute(-1.95, 0.85, -1.0, 0.88, -0.36, -0.28), right=at(2.15, -0.6, -0.75, 0.5, -0.75, -0.4))
    c.key(34, "out", hips=(-0.08, -0.98, -0.32, -9, -18, -6), chest=(-15, -6, 8),
          left=lute(-2.0, 0.95, -0.92, 0.86, -0.46, -0.22), right=at(2.2, -0.65, 0.4, 0.7, -0.6, 0.4))
    c.mark("trail_off", 33)
    c.mark("rally", 42)
    c.key(45, "out", hips=(0.0, -0.3, -0.05, 6, -8, 2), chest=(14, -10, 4), head=(8, 0, 0),
          left=lute(-1.75, 0.75, -1.0, 0.8, -0.55, -0.25), right=at(1.45, 2.05, -0.1, -0.1, 1, -0.05, (0, 0, -1)))
    c.key(58, "linear", hips=(0.02, -0.34, -0.03, 7, -11, 2), chest=(16, -13, 5),
          left=lute(-1.75, 0.78, -1.0, 0.8, -0.56, -0.22), right=at(1.5, 2.08, 0.0, -0.05, 1, 0.05, (0, 0, -1)))
    c.mark("recover", 58)
    return home(c, 58, 86)


def e():
    """Allegro: a jig. Down on the right with the left knee high, up on the left, then a leap with both heels clicked."""
    c = Dance("e", 94)
    c.guard(0)
    c.key(5, "out", hips=(-0.05, 0.1, 0.05, 4, 6, -6), chest=(6, 6, -8), right=at(1.6, 1.0, -0.95, -0.5, 0.2, -0.7),
          left=lute(-1.7, 0.4, -1.05, 0.88, 0.08, -0.35))
    c.key(8, hips=(-0.1, 0.24, 0.02, 6, 2, -8), chest=(8, 2, -10), right=at(1.65, 1.35, -0.7, -0.4, 0.4, -0.7),
          left=lute(-1.65, 0.4, -1.05, 0.86, 0.24, -0.35))
    c.mark("windup", 8)
    c.stay(1, "right_foot")
    c.key(7, right_foot=(0.8, 0.1, 0.55, -26))
    c.key(4, "linear", left_foot=(-0.62, -0.5, 0.021, 16, 36))
    c.key(13, "in", right_foot=(1.0, -0.05, 0, -26))
    c.key(8, left_foot=(-0.55, -0.45, 0.4, 14))
    c.key(9, left_knee=(-0.9, 0.8, -0.8))
    c.key(24, left_knee=(-0.9, 0.8, -0.8))
    c.key(29, left_knee=C.REST["left_knee"])
    c.key(14, "in", left_foot=(-0.8, -0.6, 1.5, 28))
    c.mark("trail_on", 9)
    c.key(13, "in", hips=(0.55, -0.35, -0.1, -4, -16, 9), chest=(-6, -14, -14), head=(0, 0, 4))
    c.hit(14, left=lute(-2.0, 0.95, -0.92, 0.82, -0.52, -0.26), right=at(2.2, -0.45, -0.6, 0.7, -0.6, -0.3))
    c.key(18, "out", hips=(0.6, -0.42, -0.1, -4, -20, 10), chest=(-7, -18, -16), right=at(2.35, -0.25, 0.0, 0.9, -0.35, 0.1),
          left_foot=(-0.85, -0.6, 1.7, 30))
    # over to the other side, the lute swings up this time
    c.key(23, hips=(0.1, 0.2, -0.1, 0, -6, 2), chest=(0, -4, -2), right=at(1.5, -0.85, -0.95, 0.1, -0.7, -0.6),
          left=lute(-1.45, 0.25, -1.2, 0.85, -0.42, -0.4))
    c.key(28, "in", left_foot=(-0.95, -0.3, 0, 22))
    c.stay(20, "right_foot")
    c.key(23, right_foot=(0.9, 0.05, 0.35, -26))
    c.key(29, "in", right_foot=(0.75, 1.15, 1.35, -20))
    c.key(28, "in", hips=(-0.6, -0.28, -0.25, -3, 22, -10), chest=(4, 18, 14), head=(0, 0, -4))
    c.hit(29, left=lute(-1.75, 0.55, -1.05, 0.62, 0.42, -0.66), right=at(1.55, 1.1, -1.05, -0.2, 0.7, -0.6))
    c.key(33, "out", hips=(-0.66, -0.4, -0.25, -4, 27, -12), chest=(5, 22, 17),
          left=lute(-1.75, 0.6, -1.0, 0.52, 0.62, -0.58), right=at(1.6, 1.75, -0.6, 0.1, 0.9, -0.3))
    # down, and up like a spring
    c.key(39, hips=(-0.2, -0.85, -0.1, -10, 6, 2), chest=(-14, 4, 0), head=(6, 0, 0),
          left=lute(-1.55, 0.25, -1.15, 0.85, -0.3, -0.45), right=at(1.6, -0.9, -0.6, 0, -0.9, -0.3))
    c.stay(31, "left_foot")
    c.key(38, right_foot=(0.6, 0.15, 0, -24))
    c.stay(39)
    c.key(42, "linear", left_foot=(-0.95, -0.3, 0.021, 22, 38), right_foot=(0.6, 0.15, 0.021, -24, 38))
    c.key(43, hips=(0.0, 0.4, -0.1, 0, -2, 6), chest=(2, -2, 2))
    c.key(46, left=lute(-1.5, 0.35, -1.15, 0.86, -0.42, -0.35), right=at(1.7, -0.3, -1.0, 0, -0.2, -0.9))
    c.key(48, "linear", right=at(1.85, 0.8, -0.95, 0.2, 0.4, -0.8))
    c.key(50, "out", hips=(0.1, 2.15, -0.1, 4, -14, 19), chest=(12, -10, 12), head=(4, 0, -8))
    c.key(46, left_foot=(-0.3, 0.2, 1.75, 16), right_foot=(0.85, 0.2, 1.8, -20))
    c.key(50, "in", left_foot=(1.0, 0.25, 2.75, 34), right_foot=(1.55, 0.2, 2.55, -30))
    c.hit(50, left=lute(-1.85, 1.0, -0.85, 0.75, 0.45, -0.5), right=at(1.95, 1.75, -0.1, 0.4, 0.9, 0))
    c.key(54, "linear", hips=(0.12, 2.2, -0.1, 5, -17, 21), chest=(14, -12, 14),
          left=lute(-1.9, 1.1, -0.8, 0.7, 0.56, -0.44), right=at(2.0, 1.85, 0.05, 0.4, 0.9, 0),
          left_foot=(1.0, 0.25, 2.85, 34), right_foot=(1.55, 0.2, 2.65, -30))
    c.mark("trail_off", 53)
    c.key(62, "in", hips=(0.05, -0.2, -0.05, -2, -14, 2), chest=(0, -4, 2), head=(0, 0, 0))
    c.key(62, "in", left_foot=(-0.55, -0.55, 0, 16), right_foot=(0.6, 0.3, 0, -26))
    c.key(67, "out", hips=(0.05, -0.62, -0.05, -6, -16, 0), chest=(-8, -4, 2),
          left=lute(-1.65, 0.6, -1.05, 0.84, -0.42, -0.3), right=at(1.95, 0.2, -0.7, 0.6, 0.1, -0.7))
    c.mark("land", 62)
    c.mark("recover", 67)
    c.stay(72, "right_foot")
    c.stay(76, "left_foot")
    c.key(80, right_foot=(0.52, 0.2, 0, -24))
    c.key(86, left_foot=(-0.62, -0.5, 0, 16, 24))
    c.guard(94, "inout")
    return c


def r():
    """Lullaby: a slow waltz. She rocks the lute to one side, turns once on her toes, sinks into a curtsy with the last
    chord and lays a finger on her lips."""
    c = Dance("r", 118)
    cradle = (0.35, 1, -0.1)
    c.guard(0)
    c.key(4, "out", hips=(-0.25, -0.2, 0.05, 0, 6, -6), chest=(2, 10, -10), head=(4, 0, 10),
          left=lute(-1.55, 0.85, -1.0, 0.8, -0.55, -0.2), right=at(1.55, 0.35, -1.15, -0.6, 0.1, -0.6))
    c.key(18, hips=(-0.62, -0.42, 0.1, 3, 24, -13), chest=(6, 22, -16), head=(6, 0, 14), gaze=0.6,
          left=lute(-1.5, 1.05, -1.0, 0.68, -0.72, -0.12), right=at(1.75, 1.05, -0.8, -0.4, 0.5, -0.6))
    c.mark("windup", 18)
    c.stay(3, "left_foot")
    c.key(13, left_foot=(-1.2, -0.45, 0, 28))
    c.key(20, right_foot=(0.52, 0.2, 0, -24, 34))
    c.key(27, "linear", hips=(-0.64, -0.46, 0.08, 3, 26, -13), chest=(7, 24, -17))
    c.stay(23, "right_foot")
    c.key(31, right_foot=(0.95, -0.35, 0, -20))
    c.mark("trail_on", 28)
    c.key(33, "in", hips=(0.4, -0.55, -0.25, -4, -12, 9), chest=(-6, -14, 14), head=(4, 0, -8), gaze=0.8)
    c.hit(34, left=lute(-1.55, 0.6, -1.15, 0.8, -0.3, -0.55), right=at(1.0, -0.6, -1.45, -0.5, -0.5, -0.6))
    c.key(42, "out", hips=(0.55, -0.62, -0.25, -4, -26, 12), chest=(-6, -22, 18),
          left=lute(-1.55, 0.75, -1.1, 0.8, -0.5, -0.4), right=at(2.2, -0.3, -0.5, 0.85, -0.3, -0.3), left_foot=(-1.2, -0.45, 0, 28, 36))
    # once round, tall and slow, the lute held close
    c.mark("turn", 46)
    c.key(48, "linear", hips=(0.4, -0.15, -0.3, 0, -70, 5), chest=(4, -14, 6), gaze=0.4)
    c.key(54, "linear", hips=(0.3, -0.02, -0.3, 2, -160, 3), chest=(8, -8, 2), gaze=0, head=(6, -20, 6),
          left=lute(-1.45, 1.1, -1.0, 0.6, -0.78, -0.18), right=at(2.2, 1.2, -0.3, 0.8, 0.6, 0))
    c.key(61, "linear", hips=(0.25, 0.1, -0.3, 2, -290, 2), chest=(8, 0, 0), gaze=0, head=(6, 0, 4),
          right=at(1.8, 1.85, -0.3, 0.2, 0.9, -0.2))
    c.key(66, "linear", hips=(0.15, -0.1, -0.25, 0, -368, 0), chest=(4, 6, 0), gaze=1, head=(4, 0, 0),
          right=at(1.5, 1.6, -0.8, -0.3, 0.6, -0.7), left=lute(-1.5, 0.8, -1.1, 0.75, -0.3, -0.55))
    c.pivot("right_foot", 45, 66, (1.087, -0.726), 30, 30)
    c.unwind(66, "right_foot")
    c.key(45, "linear", left_foot=(-1.2, -0.45, 0.16, 28, 0))
    c.carry("left_foot", 48, 64, (0.35, -0.4), [(48, 160, 1.4, 0.25), (55, 150, 0.95, 0.55), (64, 172, 1.1, 0.3)], 60)
    c.unwind(64, "left_foot")
    c.land("left_foot", 71, -0.35, 0.95, 34, 40)
    # the curtsy
    c.key(69, left=lute(-1.6, 0.6, -1.1, 0.82, 0.24, -0.48))
    c.key(71, "in", hips=(0.1, -0.88, -0.1, -10, -364, -3), chest=(-14, -2, -4), head=(12, 0, 6))
    c.hit(72, left=lute(-1.95, 0.85, -0.98, 0.88, -0.3, -0.3), right=at(2.2, -0.5, -0.65, 0.6, -0.6, -0.4))
    c.key(78, "out", hips=(0.08, -1.0, -0.08, -12, -358, -4), chest=(-17, 2, -5),
          left=lute(-2.0, 0.9, -0.92, 0.86, -0.42, -0.25), right=at(2.42, 0.1, -0.15, 1, 0.05, 0.0))
    c.mark("trail_off", 76)
    c.mark("hush", 86)
    c.key(87, "inout", hips=(0.08, -0.82, -0.1, -6, -334, -5), chest=(-6, 24, -6), head=(4, -4, 12),
          right=at(0.35, 0.95, -1.05, -0.25, 0.95, 0.15, (0, 0.1, 1)), left=lute(-2.0, 0.55, -0.9, 0.5, -0.45, -0.72))
    c.key(98, "linear", hips=(0.08, -0.86, -0.1, -7, -332, -6), chest=(-7, 26, -7), head=(5, -4, 15),
          right=at(0.35, 0.95, -1.05, -0.25, 0.95, 0.15, (0, 0.1, 1)))
    c.mark("recover", 98)
    c.stay(100, "left_foot")
    c.key(109, left_foot=(-0.62, -0.5, 0, 16, 24))
    c.stay(107, "right_foot")
    c.key(115, right_foot=(0.52, 0.2, 0, -24))
    c.guard(118, "inout", turns=-1)
    return c


def c():
    """Arrow of Song: she stands side on, the lute upright in her fist like a bow. The string comes back to the cheek, one
    long breath, and the note is let go."""
    c = Dance("c", 108)
    face = (0, 0, -1)
    c.guard(0)
    c.key(4, "out", hips=(0.05, 0.12, 0.0, 2, -44, 2), chest=(2, -8, 0),
          left=lute(-1.6, 0.5, -1.1, 0.5, 0.5, -0.7, (-0.6, 0.6, -0.4)), right=at(0.3, 0.4, -1.5, -0.8, 0.1, -0.4))
    c.key(10, "out", hips=(0.0, -0.4, 0.1, -2, -82, 0), chest=(0, -4, -4), head=(0, 12, 0),
          left=lute(-2.35, 0.55, -0.75, 0.08, 0.95, 0.24, face), right=at(-1.3, 0.55, -1.25, -0.9, 0.0, -0.2))
    c.mark("windup", 10)
    c.key(6, left_foot=(-0.35, -0.75, 0.5, 0))
    c.key(11, "in", left_foot=(-0.15, -1.3, 0, -4))
    c.stay(4, "right_foot")
    c.key(7, right_foot=(0.35, 0.6, 0.3, -52))
    c.key(11, right_foot=(0.15, 0.95, 0, -82))
    c.stay(12, "right_foot")
    c.mark("draw", 13)
    c.key(24, "out", hips=(0.02, -0.62, 0.35, 0, -88, 4), chest=(4, -6, -7),
          left=lute(-2.45, 0.7, -0.7, 0.04, 0.95, 0.3, face), right=at(0.85, 0.72, -1.0, -0.98, 0.0, -0.1, (0, -0.3, -1)))
    c.key(37, "linear", hips=(0.03, -0.7, 0.45, 1, -90, 5), chest=(6, -9, -9),
          left=lute(-2.47, 0.74, -0.68, 0.02, 0.95, 0.32, face), right=at(1.05, 0.74, -0.95, -0.98, 0.0, -0.1, (0, -0.3, -1)))
    c.mark("trail_on", 36)
    c.hit(38, "linear", left=lute(-2.5, 0.72, -0.6, -0.5, 0.82, 0.26, face), right=at(1.75, 0.95, -0.7, -0.7, 0.55, -0.45))
    c.key(39, "linear", hips=(0.0, -0.66, 0.12, -2, -84, 0), chest=(2, 4, -2))
    c.key(43, "out", hips=(0.0, -0.6, -0.1, -3, -78, -3), chest=(2, 8, 2), head=(0, 14, 0),
          left=lute(-2.45, 0.65, -0.5, -0.82, 0.52, 0.22, face), right=at(2.35, 1.15, 0.1, 0.85, 0.5, 0.2),
          right_foot=(0.15, 0.95, 0, -82, 22))
    c.mark("trail_off", 42)
    c.key(66, "linear", hips=(0.0, -0.54, -0.14, -3, -76, -3), chest=(2, 9, 2),
          left=lute(-2.45, 0.7, -0.5, -0.78, 0.58, 0.22, face), right=at(2.4, 1.05, 0.15, 0.9, 0.35, 0.2))
    c.mark("recover", 66)
    c.key(80, hips=(0.1, -0.25, 0.0, 0, -46, -1), chest=(2, 2, 2), head=(0, 0, 0),
          left=lute(-1.9, 0.6, -1.1, 0.2, 0.45, -0.85, (-0.4, 0.8, -0.4)), right=at(1.8, 0.1, -0.8, 0.0, 0.0, -1))
    c.stay(70, "right_foot")
    c.key(82, right_foot=(0.52, 0.2, 0, -24))
    c.stay(82, "left_foot")
    c.key(95, left_foot=(-0.62, -0.5, 0, 16, 24))
    c.key(94, left=lute(-1.65, 0.55, -1.05, 0.85, -0.2, -0.4))
    c.guard(108, "inout")
    return c


def x():
    """Grand Finale: stamp, stamp, a turn that lifts her off the floor. One chord over everybody, three more on the half
    beats as she sways in the air, and she comes down on both knees with the last."""
    c = Dance("x", 236)
    c.guard(0)
    c.key(4, "out", hips=(-0.1, 0.05, 0.1, 5, 4, -6), chest=(8, 4, -8), right=at(1.8, 1.5, -0.6, 0, 0.7, -0.6),
          left=lute(-1.7, 0.5, -1.05, 0.86, 0.1, -0.35))
    c.key(9, hips=(-0.12, 0.15, 0.1, 6, 8, -7), chest=(10, 8, -10), right_foot=(0.8, -0.1, 1.2, -20))
    # stamp right
    c.key(15, "in", hips=(0.45, -0.6, -0.1, -6, -24, 8), chest=(-10, -18, -10), right_foot=(1.0, -0.2, 0, -34),
          right=at(1.45, -0.7, -1.4, -0.5, -0.5, -0.6), left=lute(-1.6, 0.6, -1.1, 0.8, -0.45, -0.4))
    c.mark("stamp1", 15)
    c.key(24, hips=(0.4, 0.05, 0.05, 5, -8, 6), chest=(8, 2, 6), right=at(1.7, 1.5, -0.6, -0.1, 0.7, -0.6),
          left=lute(-1.65, 0.45, -1.1, 0.86, 0.15, -0.4))
    c.stay(16, "left_foot")
    c.key(24, left_foot=(-0.7, -0.6, 1.2, 14))
    # stamp left
    c.key(30, "in", hips=(-0.45, -0.65, -0.15, -6, 8, -9), chest=(-9, 4, 12), left_foot=(-1.05, -0.5, 0, 30),
          right=at(2.2, -0.45, -0.6, 0.6, -0.6, -0.3), left=lute(-1.95, 0.9, -0.95, 0.84, -0.44, -0.28))
    c.mark("stamp2", 30)
    c.mark("windup", 30)
    # gather and turn up off the floor
    c.key(45, hips=(-0.1, -1.0, -0.2, -12, 40, -3), chest=(-16, 30, -4), head=(10, -10, 0),
          left=lute(-1.9, 0.2, -0.9, -0.2, -0.1, -0.95), right=at(0.6, -0.1, -1.4, -0.8, -0.2, -0.4))
    c.key(51, "linear", hips=(-0.08, -1.04, -0.2, -12, 44, -3), chest=(-17, 33, -4))
    c.mark("rise", 54)
    c.stay(33, "right_foot")
    c.key(41, right_foot=(0.6, 0.1, 0, -20))
    c.stay(52)
    c.key(56, "linear", right_foot=(0.6, 0.1, 0.021, -20, 38), left_foot=(-1.05, -0.5, 0.021, 30, 38))
    c.key(57, "linear", hips=(0, -0.1, -0.1, -4, -10, 0), chest=(-4, 10, 0), left=lute(-2.3, 0.4, -0.5, -0.9, 0.0, -0.3),
          right=at(2.1, 0.3, -0.5, 0.8, 0.1, -0.4))
    c.key(65, "linear", hips=(0, 1.9, 0, 2, -170, 0), chest=(4, -4, 0), left=lute(-2.45, 0.8, -0.2, -0.95, 0.2, -0.1),
          right=at(2.3, 1.0, -0.2, 0.9, 0.3, 0))
    c.key(74, "linear", hips=(0, 3.2, 0, 2, -312, 0), chest=(4, -6, 0), left=lute(-2.0, 0.9, -0.9, -0.2, 0.4, -0.9),
          right=at(1.7, 1.7, -0.5, 0, 0.8, -0.5))
    c.key(80, "linear", hips=(0, 3.55, 0.1, 6, -362, 0), chest=(6, -10, 0), left=lute(-1.6, 0.5, -1.15, 0.8, 0.1, -0.55))
    c.key(54, gaze=1)
    c.key(60, "linear", gaze=0, head=(0, -20, 0))
    c.key(74, "linear", gaze=0, head=(0, 0, 0))
    c.key(80, "linear", gaze=1)
    c.key(62, "linear", right_foot=(0.4, 0.4, 1.4, -60), left_foot=(-0.4, 0.3, 1.5, 0))
    c.key(70, "linear", right_foot=(0.3, 0.35, 3.0, -30), left_foot=(-0.3, 0.1, 3.4, 10))
    c.key(81, "linear", left=lute(-1.6, 0.5, -1.15, 0.75, 0.05, -0.6), right=at(1.85, 0.9, -1.05, 0.1, 0.4, -0.9))
    # the chord over everybody
    c.key(83, "in", hips=(0, 3.75, 0, 12, -352, -2), chest=(20, 6, 0), head=(8, 0, 0))
    c.hit(84, left=lute(-2.1, 1.35, -0.6, 0.12, 0.96, -0.2), right=at(1.9, 1.85, -0.1, 0.5, 0.85, 0.05))
    c.key(84, "in", right_foot=(0.95, 0.9, 3.9, -20, 30), left_foot=(-0.75, -0.2, 4.6, 16, 0))
    c.key(98, "out", hips=(0, 3.95, 0, 14, -350, -3), chest=(24, 8, 0),
          left=lute(-2.15, 1.45, -0.45, -0.08, 0.98, -0.08), right=at(2.1, 1.75, 0.15, 0.7, 0.7, 0.1),
          right_foot=(1.0, 1.0, 4.1, -20, 30), left_foot=(-0.75, -0.25, 4.85, 16, 0))
    # sway left, right, left on the half beats
    c.key(108, hips=(0.25, 3.7, 0, 4, -378, 10), chest=(4, -14, 8), head=(0, 0, 0),
          left=lute(-1.6, 0.45, -1.1, 0.86, 0.2, -0.4), right=at(1.7, 1.45, -0.6, -0.2, 0.6, -0.7),
          right_foot=(0.6, 0.5, 4.2, -30), left_foot=(-0.3, -0.5, 4.8, 0))
    c.key(113, "in", hips=(-0.55, 3.45, -0.2, -5, -376, -15), chest=(-6, -4, 17))
    c.hit(114, left=lute(-1.95, 0.95, -0.92, 0.84, -0.46, -0.24), right=at(2.25, -0.45, -0.5, 0.7, -0.6, -0.2))
    c.key(114, "in", right_foot=(1.1, 0.6, 3.9, -30), left_foot=(-0.8, 0.0, 4.4, 20))
    c.key(121, "out", hips=(-0.45, 3.65, -0.2, -3, -374, -9), chest=(-4, -2, 9), right=at(2.1, -0.75, -0.2, 0.6, -0.7, 0.1),
          left=lute(-1.6, 0.45, -1.1, 0.8, -0.5, -0.4))
    c.key(128, "in", hips=(0.55, 3.55, -0.2, -2, -384, 14), chest=(4, -16, -16))
    c.hit(129, left=lute(-1.75, 0.6, -1.05, 0.66, 0.4, -0.62), right=at(1.6, 1.2, -1.0, -0.2, 0.7, -0.6))
    c.key(129, "in", right_foot=(0.85, 0.2, 4.4, -20), left_foot=(-0.9, 0.7, 3.8, 20))
    c.key(136, "out", hips=(0.45, 3.8, -0.1, 4, -380, 8), chest=(8, -12, -8), right=at(1.7, 1.75, -0.5, 0, 0.8, -0.5),
          left=lute(-1.65, 0.5, -1.1, 0.78, 0.3, -0.5))
    c.key(141, "linear", right=at(2.0, 0.5, -1.05, 0.4, -0.3, -0.85))
    c.key(143, "in", hips=(-0.3, 3.9, -0.2, -12, -384, -6), chest=(-20, -8, 6), head=(6, 0, 0))
    c.hit(144, left=lute(-1.95, 0.9, -0.95, 0.88, -0.36, -0.28), right=at(2.1, -0.75, -0.5, 0.5, -0.8, -0.2))
    c.key(144, "in", right_foot=(0.8, 1.0, 4.3, -30, 20), left_foot=(-0.5, -0.8, 5.1, 10))
    # one windmill while she waits at the top
    c.key(144, right_elbow=C.REST["right_elbow"])
    c.key(149, "linear", right_elbow=(1, 0, 0.05))
    c.key(176, "linear", right_elbow=(1, 0, 0.05))
    c.key(204, "linear", right_elbow=(1, 0, 0.05))
    c.key(216, right_elbow=C.REST["right_elbow"])
    for f, angle in ((149, 215), (154, 290), (159, 355), (166, 375)):
        c.key(f, "linear", right=arm(angle))
    c.key(160, "out", hips=(0, 4.55, 0.15, 14, -372, 2), chest=(22, -14, 2), head=(-14, 4, 0),
          left=lute(-1.6, 0.45, -1.1, 0.86, 0.25, -0.4), right_foot=(0.55, 1.1, 5.3, -14, 30), left_foot=(-0.5, 0.6, 5.7, 10, 20))
    c.key(167, "linear", hips=(0, 4.6, 0.18, 16, -374, 2), chest=(25, -16, 2),
          right_foot=(0.55, 1.15, 5.35, -14, 30), left_foot=(-0.5, 0.7, 5.75, 10, 20))
    c.mark("fall", 167)
    c.mark("trail_on", 168)
    # down on both knees, leaning far back under the lute
    c.key(172, "in", hips=(0, 0.9, 0.05, 10, -362, 0), chest=(10, -4, 0), head=(0, 0, 0),
          right_foot=(0.62, 1.15, 1.7, -8, 0), left_foot=(-0.62, 1.1, 1.8, 8, 0))
    c.key(174, "linear", hips=(0, -0.72, 0.0, 16, -364, 0), chest=(10, -4, 0), head=(2, 0, 0),
          right_foot=(0.72, 0.95, 0.45, -8, 0), left_foot=(-0.72, 0.95, 0.45, 8, 0))
    c.hit(174, "in", left=lute(-1.95, 0.85, -0.98, 0.9, -0.3, -0.28), right=at(2.2, -0.5, -0.6, 0.6, -0.6, -0.3))
    c.key(179, "out", hips=(0, -0.76, 0.1, 24, -366, 0), chest=(20, -4, 0), head=(10, 0, 0),
          left=lute(-1.8, 0.8, -1.0, 0.76, -0.55, -0.3), right=at(1.8, 0.4, -0.7, 0.4, 0.4, -0.7))
    c.mark("trail_off", 177)
    c.key(188, "out", hips=(0, -0.74, 0.1, 26, -368, 0), chest=(24, -6, 0), right=at(1.75, 1.9, -0.1, 0.3, 1, 0, (0, 0, -1)))
    c.key(202, "linear", hips=(0, -0.74, 0.1, 24, -370, 0), chest=(22, -6, 0), left=lute(-1.8, 0.85, -1.0, 0.74, -0.58, -0.28),
          right=at(1.8, 1.92, 0.0, 0.3, 1, 0.05, (0, 0, -1)))
    c.mark("recover", 202)
    c.stay(203)
    c.key(211, hips=(0.0, -0.75, -0.1, -8, -364, 0), chest=(-10, 0, 0), head=(4, 0, 0), right=at(1.7, 0.4, -1.0, 0.0, 0, -1),
          left=lute(-1.65, 0.6, -1.05, 0.84, -0.4, -0.35))
    c.land("left_foot", 212, -0.62, -0.7, 12)
    c.stay(213, "right_foot")
    c.land("right_foot", 222, 0.52, 0.2, -24)
    c.stay(223, "left_foot")
    c.key(231, left_foot=(-0.62, -0.5, 0, 16, 24))
    c.guard(236, "inout", turns=-1)
    return c


CLIPS = [m1_1, m1_2, m1_3, m1_4, m1_5, q, e, r, c, x]
