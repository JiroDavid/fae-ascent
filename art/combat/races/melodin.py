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
VERSION = "22"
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


# the strum as the camera behind her sees it: the bowl out past the right shoulder, the hand gone on through and out of its way
def bowl(tip=0.0, x=-0.95, y=0.5, z=-1.32):
    return lute(x, y, z, 0.92, 0.1 + tip, -0.36)


STRINGS = at(1.35, -0.45, -1.2, -0.1, -0.5, -0.8)
OPEN = at(2.2, 1.2, -0.3, 0.75, 0.6, -0.2)
HIGH = at(1.95, 1.45, -0.35, 0.4, 0.8, -0.2)
# half way out of the strings, where the hand is on the beat itself. It opens over the two frames after, one was a blink
THROUGH = (1.95, 0.4, -0.98, 0.5, 0.1, -0.75)


def strum(c, frame, left, out, *push):
    c.hit(frame, left=left, right=at(*THROUGH, *push))
    c.key(frame + 2, "out", right=out)


def wide(c, first, last):
    """The right elbow points out while the hand goes round the strings, straight down is where the arm itself passes."""
    c.key(first, right_elbow=(1, 0, 0.3))
    c.key(last, "linear", right_elbow=(1, 0, 0.3))
    c.key(last + 10, right_elbow=C.REST["right_elbow"])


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
          left=lute(-1.35, 0.35, -1.1, 0.76, 0.6, -0.25), right=at(1.8, 1.6, -0.45, -0.4, 0.6, -0.6))
    c.key(4, "out", left_foot=(-0.45, -0.45, 0.4, 0))
    c.key(9, left_foot=(-0.55, -0.6, 0.6, 4))
    c.key(11, "linear", left=lute(-1.35, 0.35, -1.1, 0.75, 0.62, -0.24), right=at(1.8, 1.1, -0.8, -0.1, 0.0, -0.9))
    wide(c, 6, 32)
    c.mark("windup", 9)
    c.mark("trail_on", 10)
    c.key(13, "in", left_foot=(-1.25, -0.95, 0, 26))
    c.key(13, "in", hips=(-0.6, -0.5, -0.3, -5, -16, -16), chest=(-8, -4, 20), head=(0, 0, -6))
    c.key(13, "linear", right=STRINGS)
    strum(c, 14, bowl(-0.4, x=-0.55), OPEN)
    c.key(18, "out", hips=(-0.76, -0.66, -0.34, -4, -8, -20), chest=(-6, 4, 27),
          left=bowl(-0.52, x=-0.5), right=at(2.05, 1.6, -0.05, 0.6, 0.8, 0.0), right_foot=(0.52, 0.2, 0, -24, 34))
    c.key(23, hips=(-0.62, -0.44, -0.3, -2, -14, -13), chest=(-3, -2, 18), left=bowl(-0.38, x=-0.52), right=at(2.2, 1.25, -0.1, 0.75, 0.6, 0.0))
    c.mark("trail_off", 17)
    c.key(28, "inout", hips=(-0.68, -0.58, -0.32, -3, -11, -17), chest=(-5, 1, 23),
          left=bowl(-0.46, x=-0.52), right=at(2.12, 1.45, -0.05, 0.7, 0.7, 0.05))
    c.mark("recover", 28)
    return home(c, 28, 46)


def m1_2():
    """Backbeat: she steps across, lets the bowl sink behind the right hip and slings it up over the left shoulder."""
    c = Dance("m1_2", 50)
    c.follow(m1_1(), 28)
    c.key(4, "out", hips=(-0.2, -0.6, -0.2, -6, -20, 2), chest=(-8, -14, 6),
          left=lute(-0.75, -0.1, -1.35, 0.9, -0.42, 0.05), right=at(2.15, 0.0, 0.15, 0.8, -0.45, 0.15))
    c.key(9, hips=(0.1, -0.72, -0.1, -8, -44, 4), chest=(-10, -36, 9), head=(0, 6, -4),
          left=lute(-0.55, -0.2, -1.35, 0.92, -0.38, 0.0), right=at(2.1, 0.5, 0.3, 0.9, 0.0, 0.3))
    c.key(2, right_elbow=(0.3, -0.5, 1))
    c.key(9, "linear", right_elbow=(0.3, -0.5, 1))
    c.key(14, right_elbow=C.REST["right_elbow"])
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
    c.key(9, "linear", hips=back, chest=turned, head=(0, -4, 0), left=world(-1.85, 0.2, -0.6, back, turned, -0.25, 0.2, -1.0))
    c.key(5, "inout", right=at(1.85, 0.0, -0.6, 0.2, -0.3, -0.9))
    back, turned = (-0.08, -0.5, 0.28, 0, 34, -4), (3, 18, -4)
    c.key(12, "inout", hips=back, chest=turned, left=world(-1.75, -0.35, 0.72, back, turned, -0.5, 0.3, -0.95),
          right=at(0.2, 0.55, -1.3, -0.7, 0.2, -0.6))
    c.mark("windup", 9)
    c.mark("trail_on", 12)
    c.key(7, left_foot=(-0.8, -0.2, 0.45, 26))
    c.key(11, left_foot=(-0.75, -0.5, 0.5, 16))
    c.key(16, "in", left_foot=(-0.55, -1.75, 0, 6))
    c.stay(4, "right_foot")
    c.key(9, right_foot=(0.6, 0.35, 0, -46))
    lean, bust = (0.32, -0.66, -1.0, -12, -12, 9), (-11, -16, 10)
    half, open_ = (-0.02, -0.54, -0.02, -4, 12, -1), (0, 6, -3)
    c.key(14, "in", hips=half, chest=open_, left=world(-1.78, -0.28, 0.6, half, open_, -0.55, 0.32, -0.95))
    c.key(16, "linear", hips=lean, chest=bust, head=(2, 0, 0))
    c.hit(16, "in", left=world(-2.2, 0.95, -1.35, lean, bust, -0.88, 0.5, -0.62))
    c.key(18, "inout", right=at(2.15, 1.1, 0.6, 0.7, 0.5, 0.5))
    c.key(16, "in", right_foot=(0.6, 0.35, 0, -46, 34))
    lean, bust = (0.36, -0.8, -1.12, -12, -15, 10), (-9, -19, 11)
    c.key(20, "out", hips=lean, chest=bust, left=world(-2.2, 1.0, -1.35, lean, bust, -0.9, 0.54, -0.6),
          right_foot=(0.6, 0.35, 0, -46, 36))
    c.key(22, "out", right=at(2.05, 1.5, 0.6, 0.6, 0.75, 0.3))
    c.mark("trail_off", 19)
    lean, bust = (0.12, -0.74, -0.96, -9, -13, 6), (-6, -15, 8)
    c.key(30, "linear", hips=lean, chest=bust, left=world(-2.2, 1.0, -1.3, lean, bust, -0.88, 0.55, -0.6),
          right=at(2.15, 1.35, 0.5, 0.7, 0.65, 0.3))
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
    c.key(13, "in", hips=(-0.17, -0.25, -0.78, -1, -20, 2), chest=(1, 6, 4), head=(0, 10, 0))
    c.hit(16, "in", left=lute(-2.45, 0.7, -0.2, -0.98, 0.06, -0.15))
    c.key(14, "linear", hips=(-0.19, -0.19, -0.79, 0, -34, 2)).key(15, "linear", hips=(-0.2, -0.12, -0.8, 0, -62, 3))
    c.key(16, "linear", hips=(-0.22, -0.05, -0.8, 1, -104, 3), chest=(3, -18, 5), right=at(2.2, 0.95, -0.2, 0.9, 0.4, 0))
    c.key(23, "linear", hips=(-0.2, 0.05, -0.75, 3, -236, 3), chest=(5, -6, 5),
          left=lute(-2.4, 0.9, -0.1, -0.95, 0.25, -0.1), right=at(1.9, 1.7, -0.2, 0.5, 0.8, 0))
    c.key(28, "linear", hips=(-0.05, -0.05, -0.6, 4, -328, 5), chest=(8, -10, -2),
          left=lute(-1.75, 0.7, -1.0, 0.0, 0.75, -0.65), right=at(1.75, 0.6, -1.0, -0.1, 0.1, -0.9))
    c.key(31, "in", hips=(0.2, -0.7, -0.5, -8, -384, 6), chest=(-10, -14, -8), head=(4, 0, 0))
    c.hit(31, "linear", left=bowl(-0.3, y=0.35), right=at(1.95, 1.5, -0.35, 0.4, 0.8, -0.2))
    c.key(35, "out", hips=(0.28, -0.9, -0.5, -9, -394, 10), chest=(-12, -22, -16),
          left=bowl(-0.44, y=0.32), right=at(1.8, 2.0, 0.0, 0.2, 1, 0.05))
    c.mark("trail_off", 34)
    c.key(48, "inout", hips=(0.3, -0.74, -0.46, -6, -386, 7), chest=(-6, -16, -10),
          left=bowl(-0.22, y=0.4), right=at(1.95, 1.75, 0.15, 0.4, 0.9, 0.1))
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
          left=lute(0.0, 1.5, -0.85, 0.74, 0.5, 0.44, (0, 0.6, 1)))
    c.key(24, "linear", hips=(0.03, 1.02, 0.1, 16, -30, 3), chest=(24, -26, 4),
          left=lute(0.05, 1.5, -0.82, 0.7, 0.46, 0.54, (0, 0.6, 1)))
    c.mark("windup", 18)
    c.mark("trail_on", 24)
    c.toe(9)
    c.key(18, "out", right_foot=(0.85, 0.65, 1.55, -26, 15), left_foot=(-0.7, 0.35, 1.9, 16, 20))
    c.key(24, "linear", right_foot=(0.88, 0.55, 1.45, -28, 15), left_foot=(-0.7, 0.2, 2.0, 16, 10))
    c.key(27, "linear", right_foot=(0.85, 0.85, 0.4, -36, 15), left_foot=(-0.75, -1.1, 0.4, 14, 0))
    c.key(28, "linear", right_foot=(0.85, 0.85, 0, -36, 20), left_foot=(-0.75, -1.3, 0, 14))
    c.key(27, "linear", hips=(0.0, -0.45, -0.5, -10, 4, 0))
    c.key(28, "linear", hips=(0.05, -0.8, -0.6, -14, -24, 2), chest=(-34, -10, -4), head=(20, 0, 0))
    c.hit(28, left=lute(-0.1, -0.05, -1.2, 0.62, -0.1, -0.78))
    c.key(31, "out", hips=(0.05, -0.92, -0.66, -16, -28, 2), chest=(-39, -13, -5), left=lute(-0.1, -0.15, -1.18, 0.62, -0.14, -0.77),
          right_foot=(0.85, 0.85, 0, -36, 34))
    c.mark("trail_off", 31)
    # wood on stone springs back
    c.key(37, "out", hips=(0.05, -0.76, -0.55, -10, -22, 2), chest=(-22, -8, -2), left=lute(-0.1, 0.05, -1.2, 0.66, 0.06, -0.75), head=(8, 0, 0))
    c.key(50, "inout", hips=(0.05, -0.86, -0.55, -13, -26, 2), chest=(-28, -11, -2), left=lute(-0.1, -0.02, -1.2, 0.65, -0.04, -0.76))
    c.mark("recover", 50)
    c.key(50, "linear", grip=1)
    c.key(56, "inout", grip=0)
    c.key(58, right=at(0.9, 0.2, -1.5, -0.7, -0.1, -0.5))
    c.key(66, hips=(0.05, -0.35, -0.2, -2, -14, -1), chest=(0, 2, 4), head=(0, 0, 0),
          left=lute(-1.4, 0.45, -1.2, 0.7, -0.2, -0.65))
    c.stay(54, "right_foot")
    c.key(66, right_foot=(0.52, 0.2, 0, -24))
    c.stay(64, "left_foot")
    c.key(77, left_foot=(-0.62, -0.5, 0, 16, 24))
    c.guard(84, "inout")
    return c


def arm(angle, out=0.3, reach=1.45):
    """The right arm on a big wheel: 0 is up, 90 across the strings, 180 down, 270 far out behind her. The wheel stands
    askew so the camera behind her sees it as a wheel and not as a line."""
    a = radians(angle)
    way = (-0.5 * sin(a), cos(a), -0.87 * sin(a))
    return at(1 + out + reach * way[0], 0.56 + reach * way[1], reach * way[2], *way, (0.2 + 0.5 * cos(a), sin(a), 0.87 * cos(a)))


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
    c.key(39, right=at(2.1, 0.35, -0.7, 0.5, 0.3, -0.8, (-0.5, 0.6, -0.1)))
    for f, angle in ((5, 28), (8, 125), (11, 215), (14, 310), (16, 372), (18, 445), (21, 545), (24, 638), (27, 730), (29, 825)):
        c.key(f, "linear", right=arm(angle))
    c.key(9, hips=(-0.15, -0.55, 0.0, -5, 4, -3), chest=(-6, 6, -4))
    c.key(15, hips=(0.05, -0.2, 0.15, 6, -14, 2), chest=(8, -10, 4), left=lute(-1.65, 0.5, -1.05, 0.84, -0.26, -0.4))
    c.key(20, hips=(0.0, -0.6, 0.0, -5, -2, 0), chest=(-8, 2, 0))
    c.key(26, hips=(0.1, -0.16, 0.24, 12, -34, 4), chest=(18, -20, 6), head=(-10, 4, 0),
          left=lute(-1.6, 0.45, -1.1, 0.88, 0.22, -0.35))
    c.mark("windup", 12)
    c.mark("trail_on", 25)
    c.key(29, "in", hips=(-0.05, -0.85, -0.3, -8, -26, -5), chest=(-12, -14, 14), head=(6, 0, 0))
    strum(c, 30, bowl(-0.3, x=-0.6), at(2.2, 1.2, -0.3, 0.75, 0.6, -0.2, (-0.5, 0.6, -0.1)), (0, 1, 0))
    c.key(34, "out", hips=(-0.1, -1.0, -0.32, -9, -20, -8), chest=(-15, -10, 20),
          left=bowl(-0.44, x=-0.55), right=at(2.12, 1.4, -0.15, 0.7, 0.7, -0.05, (-0.5, 0.6, -0.1)))
    c.mark("trail_off", 33)
    c.key(66, right=at(1.6, 0.6, -1.1, -0.2, 0.3, -0.9))
    c.mark("rally", 42)
    c.key(45, "out", hips=(-0.12, -0.12, -0.05, 5, -4, 4), chest=(12, -4, 13), head=(10, 0, -6),
          left=lute(-1.75, 0.55, -1.0, 0.8, -0.55, -0.25), right=at(1.35, 2.1, -0.1, -0.05, 1, 0, (0, 0, -1)))
    c.key(51, hips=(-0.05, -0.62, -0.04, -4, -10, 0), chest=(-4, -10, 4), right=at(1.75, 0.75, -0.95, 0.1, 0.9, -0.4, (0, 0, -1)))
    c.key(57, "out", hips=(-0.14, -0.1, -0.03, 7, -6, 5), chest=(15, -6, 15),
          left=lute(-1.75, 0.62, -1.0, 0.8, -0.5, -0.3), right=at(1.35, 2.12, 0.0, -0.05, 1, 0.05, (0, 0, -1)))
    c.mark("recover", 58)
    return home(c, 58, 86)


def e():
    """Allegro: a jig. Down on the right with the left knee high, up on the left, then a leap with both heels clicked."""
    c = Dance("e", 103)
    c.guard(0)
    c.key(5, "out", hips=(-0.05, 0.1, 0.05, 4, 6, -6), chest=(6, 6, -8), right=at(1.6, 1.0, -0.95, -0.5, 0.2, -0.7),
          left=lute(-1.7, 0.4, -1.05, 0.88, 0.08, -0.35))
    c.key(8, hips=(-0.1, 0.24, 0.02, 6, 2, -8), chest=(8, 2, -10), right=at(1.65, 1.35, -0.7, -0.4, 0.4, -0.7),
          left=lute(-1.45, 0.4, -1.1, 0.7, 0.62, -0.3))
    c.key(11, "linear", left=lute(-1.4, 0.4, -1.1, 0.68, 0.66, -0.3), right=at(1.75, 1.0, -0.8, -0.1, 0.0, -0.9))
    wide(c, 6, 26)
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
    c.key(13, "linear", right=STRINGS)
    strum(c, 14, bowl(-0.35), HIGH)
    c.key(18, "out", hips=(0.6, -0.42, -0.1, -4, -20, 10), chest=(-7, -18, -16), left=bowl(-0.48), right=at(1.85, 1.95, 0.0, 0.25, 1, 0.05),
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
    c.key(51, "linear", left_foot=(-0.95, -0.3, 0.021, 22, 38), right_foot=(0.6, 0.15, 0.021, -24, 38))
    c.key(52, hips=(0.0, 0.4, -0.1, 0, -2, 6), chest=(2, -2, 2))
    c.key(56, left=lute(-1.45, 0.25, -1.15, 0.8, -0.58, -0.25), right=at(1.7, -0.3, -1.0, 0, -0.2, -0.9))
    c.key(57, "linear", right=at(1.85, 0.8, -0.95, 0.2, 0.4, -0.8))
    c.key(59, "out", hips=(0.1, 2.15, -0.1, 4, -14, 19), chest=(12, -10, 12), head=(4, 0, -8))
    c.key(55, left_foot=(-0.3, 0.2, 1.75, 16), right_foot=(0.85, 0.2, 1.8, -20))
    c.key(59, "in", left_foot=(1.0, 0.25, 2.75, 34), right_foot=(1.55, 0.2, 2.55, -30))
    c.hit(59, left=lute(-1.85, 1.0, -0.85, 0.75, 0.45, -0.5), right=at(1.95, 1.75, -0.1, 0.4, 0.9, 0))
    c.key(63, "linear", hips=(0.12, 2.2, -0.1, 5, -17, 21), chest=(14, -12, 14),
          left=lute(-1.9, 1.1, -0.8, 0.7, 0.56, -0.44), right=at(2.0, 1.85, 0.05, 0.4, 0.9, 0),
          left_foot=(1.0, 0.25, 2.85, 34), right_foot=(1.55, 0.2, 2.65, -30))
    c.mark("trail_off", 62)
    c.key(71, "in", hips=(0.05, -0.2, -0.05, -2, -14, 2), chest=(0, -4, 2), head=(0, 0, 0))
    c.key(71, "in", left_foot=(-0.55, -0.55, 0, 16), right_foot=(0.6, 0.3, 0, -26))
    c.key(76, "out", hips=(0.05, -0.62, -0.05, -6, -16, 0), chest=(-8, -4, 2),
          left=lute(-1.65, 0.6, -1.05, 0.84, -0.42, -0.3), right=at(1.95, 0.2, -0.7, 0.6, 0.1, -0.7))
    c.mark("land", 71)
    c.mark("recover", 76)
    c.key(84, hips=(0.0, -0.12, -0.02, 1, -18, 5), chest=(2, 2, -4))
    c.key(92, hips=(0.18, -0.34, 0.02, -2, -22, -4), chest=(0, 6, 6))
    c.stay(81, "right_foot")
    c.stay(85, "left_foot")
    c.key(89, right_foot=(0.52, 0.2, 0, -24))
    c.key(95, left_foot=(-0.62, -0.5, 0, 16, 24))
    c.guard(103, "inout")
    return c


def r():
    """Lullaby: a slow waltz. She rocks the lute to one side, turns once on her toes, sinks into a curtsy with the last
    chord and lays a finger on her lips."""
    c = Dance("r", 125)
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
    c.key(27, "linear", hips=(-0.78, -0.54, 0.06, 4, 30, -17), chest=(9, 28, -22), left=lute(-1.5, 1.12, -1.0, 0.62, -0.78, -0.08), right=at(1.8, 1.3, -0.65, -0.3, 0.7, -0.5))
    c.stay(23, "right_foot")
    c.key(31, right_foot=(0.95, -0.35, 0, -20))
    c.mark("trail_on", 28)
    c.key(33, "in", hips=(0.4, -0.55, -0.25, -4, -12, 9), chest=(-6, -14, 14), head=(4, 0, -8), gaze=0.8)
    c.hit(34, left=lute(-1.35, 0.55, -1.2, 0.86, -0.28, -0.42), right=at(2.15, 0.95, -0.45, 0.7, 0.5, -0.35))
    c.key(42, "out", hips=(0.55, -0.62, -0.25, -4, -26, 12), chest=(-6, -22, 18),
          left=lute(-1.55, 0.75, -1.1, 0.8, -0.5, -0.4), right=at(2.38, 0.8, -0.1, 0.9, 0.3, -0.05), left_foot=(-1.2, -0.45, 0, 28, 36))
    # once round, tall and slow, the lute held close
    c.mark("turn", 46)
    c.key(48, "linear", hips=(0.4, -0.15, -0.3, 0, -70, 5), chest=(4, -14, 6), gaze=0.4)
    c.key(54, "linear", hips=(0.3, -0.02, -0.3, 2, -160, 3), chest=(8, -8, 2), gaze=0, head=(6, -20, 6),
          left=lute(-1.45, 1.1, -1.0, 0.6, -0.78, -0.18), right=at(2.2, 1.2, -0.3, 0.8, 0.6, 0))
    c.key(68, "linear", hips=(0.25, 0.1, -0.3, 2, -290, 2), chest=(8, 0, 0), gaze=0, head=(6, 0, 4),
          right=at(1.8, 1.85, -0.3, 0.2, 0.9, -0.2))
    c.key(73, "linear", hips=(0.15, -0.1, -0.25, 0, -368, 0), chest=(4, 6, 0), gaze=1, head=(4, 0, 0),
          right=at(1.5, 1.6, -0.8, -0.3, 0.6, -0.7), left=lute(-1.5, 0.8, -1.1, 0.75, -0.3, -0.55))
    c.pivot("right_foot", 45, 73, (1.087, -0.726), 30, 20)
    c.unwind(73, "right_foot")
    c.key(45, "linear", left_foot=(-1.2, -0.45, 0.16, 28, 0))
    c.carry("left_foot", 48, 71, (0.35, -0.4), [(48, 160, 1.4, 0.25), (55, 150, 0.95, 0.55), (71, 172, 1.1, 0.3)], 60)
    c.unwind(71, "left_foot")
    c.land("left_foot", 78, -0.38, 0.85, 34, 40)
    # the curtsy
    c.key(76, left=lute(-1.35, 0.6, -1.15, 0.68, 0.62, -0.38), right=at(1.7, 0.7, -1.0, 0.0, 0.0, -0.9))
    wide(c, 70, 90)
    c.key(78, "in", hips=(0.1, -0.84, -0.1, -14, -380, -3), chest=(-14, -12, -4), head=(12, 0, 6))
    strum(c, 79, bowl(-0.28), OPEN)
    c.key(85, "out", hips=(0.08, -0.88, -0.08, -17, -376, -5), chest=(-18, -8, -8),
          left=bowl(-0.4), right=at(2.4, 0.9, 0.25, 0.95, 0.3, 0.2))
    c.mark("trail_off", 83)
    c.mark("hush", 93)
    c.key(94, "inout", hips=(0.08, -0.8, -0.1, -4, -396, -5), chest=(-4, -26, -4), head=(4, -14, 8), gaze=0,
          right=at(0.2, 1.3, -1.02, -0.4, 0.88, 0.1, (0, 0.1, 1)), left=lute(-1.9, 0.4, -0.9, 0.62, -0.7, -0.35))
    c.key(105, "linear", hips=(0.12, -0.88, -0.1, -6, -401, -7), chest=(-6, -29, -6), head=(6, -14, 12),
          right=at(0.2, 1.3, -1.02, -0.4, 0.88, 0.1, (0, 0.1, 1)), left=lute(-1.9, 0.45, -0.9, 0.66, -0.62, -0.42))
    c.key(92, right_elbow=(1, 0.2, 0.1))
    c.key(105, "linear", right_elbow=(1, 0.2, 0.1))
    c.key(115, gaze=1, right_elbow=C.REST["right_elbow"])
    c.mark("recover", 105)
    c.stay(107, "left_foot")
    c.key(116, left_foot=(-0.62, -0.5, 0, 16, 24))
    c.stay(114, "right_foot")
    c.key(122, right_foot=(0.52, 0.2, 0, -24))
    c.guard(125, "inout", turns=-1)
    return c


def c():
    """Arrow of Song: she stands side on, the lute upright in her fist like a bow. The string comes back to the cheek, one
    long breath, and the note is let go."""
    c = Dance("c", 108)
    face = (0, 0, -1)
    c.guard(0)
    c.key(4, "out", hips=(0.05, 0.12, 0.0, 2, -44, 2), chest=(2, -8, 0),
          left=lute(-1.6, 0.5, -1.1, 0.5, 0.5, -0.7, (-0.6, 0.6, -0.4)), right=at(0.3, 0.4, -1.5, -0.8, 0.1, -0.4))
    c.key(10, "out", hips=(0.0, -0.4, 0.1, -2, -56, 0), chest=(0, -4, -4), head=(0, 8, 0),
          left=lute(-2.35, 0.6, -0.8, 0.0, 0.96, 0.22, face), right=at(-0.9, 0.55, -1.35, -0.9, 0.0, -0.3))
    c.key(9, right_elbow=(1, 0.7, 0.5))
    c.key(60, "linear", right_elbow=(1, 0.7, 0.5))
    c.key(80, right_elbow=C.REST["right_elbow"])
    c.mark("windup", 10)
    c.key(6, left_foot=(-0.35, -0.75, 0.5, 0))
    c.key(11, "in", left_foot=(-0.15, -1.3, 0, -4))
    c.stay(4, "right_foot")
    c.key(7, right_foot=(0.35, 0.6, 0.3, -52))
    c.key(11, right_foot=(0.4, 0.8, 0, -72))
    c.mark("draw", 13)
    c.key(24, "out", hips=(0.02, -0.62, 0.35, 0, -62, 4), chest=(4, -8, -7),
          left=lute(-2.4, 0.72, -0.72, -0.06, 0.95, 0.28, face), right=at(0.75, 0.85, -1.05, -0.85, 0.0, -0.5, (0, -0.3, -1)))
    c.key(37, "linear", hips=(0.04, -0.74, 0.52, 1, -66, 6), chest=(8, -14, -10),
          left=lute(-2.4, 0.78, -0.7, -0.12, 0.94, 0.3, face), right=at(1.05, 0.9, -0.92, -0.85, 0.0, -0.5, (0, -0.3, -1)))
    c.mark("trail_on", 36)
    c.hit(38, "linear", left=lute(-2.45, 0.72, -0.62, -0.6, 0.76, 0.22, face), right=at(2.2, 1.15, -0.65, 0.65, 0.5, -0.5))
    c.key(37, "linear", chest=(6, -4, -10))
    c.key(38, "linear", hips=(0.0, -0.7, 0.34, -1, -64, 3), chest=(8, -10, -7))
    c.key(41, "out", hips=(-0.05, -0.6, -0.08, 2, -58, -2), chest=(17, -26, 2),
          left=lute(-2.45, 0.8, -0.55, -0.97, 0.2, 0.05, face))
    c.key(47, "inout", hips=(0.0, -0.6, 0.12, 4, -62, -2), chest=(13, -20, 2), head=(0, 14, 0),
          left=lute(-2.45, 0.72, -0.6, -0.8, 0.56, 0.14, face), right=at(2.3, 1.05, -0.4, 0.85, 0.4, -0.2))
    c.mark("trail_off", 42)
    c.key(66, "inout", hips=(0.0, -0.64, 0.12, 0, -58, -3), chest=(5, -4, 0),
          left=lute(-2.4, 0.6, -0.7, -0.7, 0.66, 0.18, face), right=at(2.25, 0.8, -0.75, 0.8, 0.1, -0.5))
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
    beats as she sways in the air, and she comes down into a wide lunge with the last."""
    c = Dance("x", 242)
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
    c.key(45, hips=(-0.1, -0.88, -0.2, -12, 40, -3), chest=(-16, 30, -4), head=(10, -10, 0),
          left=lute(-1.9, 0.2, -0.9, -0.2, -0.1, -0.95), right=at(0.6, -0.1, -1.4, -0.8, -0.2, -0.4))
    c.key(51, "linear", hips=(-0.08, -0.92, -0.2, -12, 44, -3), chest=(-17, 33, -4))
    wide(c, 114, 126)
    c.mark("rise", 54)
    c.stay(33, "right_foot")
    c.key(41, right_foot=(0.6, 0.1, 0, -20))
    c.stay(52)
    c.key(62, "linear", right_foot=(0.6, 0.1, 0.021, -20, 38), left_foot=(-1.05, -0.5, 0.021, 30, 38))
    c.key(63, "linear", hips=(0, -0.1, -0.1, -4, -10, 0), chest=(-4, 10, 0), left=lute(-2.3, 0.4, -0.5, -0.9, 0.0, -0.3),
          right=at(2.1, 0.3, -0.5, 0.8, 0.1, -0.4))
    c.key(71, "linear", hips=(0, 1.9, 0, 2, -170, 0), chest=(4, -4, 0), left=lute(-2.45, 0.8, -0.2, -0.95, 0.2, -0.1),
          right=at(2.3, 1.0, -0.2, 0.9, 0.3, 0))
    c.key(80, "linear", hips=(0, 3.2, 0, 2, -312, 0), chest=(4, -6, 0), left=lute(-2.0, 0.9, -0.9, -0.2, 0.4, -0.9),
          right=at(1.7, 1.7, -0.5, 0, 0.8, -0.5))
    c.key(86, "linear", hips=(0, 3.55, 0.1, 6, -362, 0), chest=(6, -10, 0), left=lute(-1.6, 0.5, -1.15, 0.8, 0.1, -0.55))
    c.key(54, gaze=1)
    c.key(66, "linear", gaze=0, head=(0, -20, 0))
    c.key(80, "linear", gaze=0, head=(0, 0, 0))
    c.key(86, "linear", gaze=1)
    c.key(68, "linear", right_foot=(0.4, 0.4, 1.4, -60), left_foot=(-0.4, 0.3, 1.5, 0))
    c.key(76, "linear", right_foot=(0.3, 0.35, 3.0, -30), left_foot=(-0.3, 0.1, 3.4, 10))
    c.key(87, "linear", left=lute(-1.6, 0.5, -1.15, 0.75, 0.05, -0.6), right=at(1.85, 0.9, -1.05, 0.1, 0.4, -0.9))
    # the chord over everybody
    c.key(89, "in", hips=(0, 3.75, 0, 12, -352, -2), chest=(20, 6, 0), head=(8, 0, 0))
    c.hit(90, left=lute(-2.1, 1.35, -0.6, 0.12, 0.96, -0.2), right=at(1.9, 1.85, -0.1, 0.5, 0.85, 0.05))
    c.key(90, "in", right_foot=(0.95, 0.9, 3.9, -20, 30), left_foot=(-0.75, -0.2, 4.6, 16, 0))
    c.key(104, "out", hips=(0, 3.95, 0, 14, -350, -3), chest=(24, 8, 0),
          left=lute(-2.15, 1.45, -0.45, -0.08, 0.98, -0.08), right=at(2.1, 1.75, 0.15, 0.7, 0.7, 0.1),
          right_foot=(1.0, 1.0, 4.1, -20, 30), left_foot=(-0.75, -0.25, 4.85, 16, 0))
    # sway left, right, left on the half beats
    c.key(114, hips=(0.25, 3.7, 0, 4, -378, 10), chest=(4, -14, 8), head=(0, 0, 0),
          left=lute(-1.35, 0.55, -1.1, 0.5, 0.82, -0.22), right=at(1.7, 1.45, -0.6, -0.2, 0.6, -0.7),
          right_foot=(0.6, 0.5, 4.2, -30), left_foot=(-0.3, -0.5, 4.8, 0))
    c.key(119, "in", hips=(-0.55, 3.45, -0.2, -5, -376, -15), chest=(-6, -4, 17))
    c.key(117, "linear", left=lute(-1.35, 0.55, -1.1, 0.47, 0.84, -0.2), right=at(1.8, 0.9, -0.95, 0.0, 0.0, -0.9))
    c.key(119, "linear", right=STRINGS)
    strum(c, 120, bowl(-0.38, x=-0.55), at(2.05, 1.55, -0.2, 0.55, 0.8, -0.1))
    c.key(120, "in", right_foot=(1.1, 0.6, 3.9, -30), left_foot=(-0.8, 0.0, 4.4, 20))
    c.key(127, "out", hips=(-0.45, 3.65, -0.2, -3, -374, -9), chest=(-4, -2, 9), right=at(1.85, 1.9, -0.1, 0.25, 1, 0.0),
          left=lute(-1.4, 0.3, -1.2, 0.85, -0.45, -0.25))
    c.key(131, right=at(1.7, -0.3, -1.0, 0.1, -0.3, -0.9), left=lute(-1.4, 0.2, -1.2, 0.8, -0.56, -0.2))
    c.key(134, "in", hips=(0.55, 3.55, -0.2, -2, -384, 14), chest=(4, -16, -16))
    c.hit(135, left=lute(-1.8, 0.75, -1.0, 0.6, 0.66, -0.45), right=at(1.8, 1.5, -0.7, 0.1, 0.8, -0.5))
    c.key(135, "in", right_foot=(0.85, 0.2, 4.4, -20), left_foot=(-0.9, 0.7, 3.8, 20))
    c.key(142, "out", hips=(0.45, 3.8, -0.1, 4, -380, 8), chest=(8, -12, -8), right=at(1.6, 1.3, -0.8, -0.2, 0.7, -0.6),
          left=lute(-1.5, 0.4, -1.2, 0.45, -0.1, -0.88))
    c.key(147, "linear", right=at(1.8, 0.6, -1.05, 0.2, 0.1, -0.9), left=lute(-1.4, 0.35, -1.25, 0.5, -0.2, -0.84))
    c.key(149, "linear", left=lute(-1.95, 0.55, -1.05, -0.25, 0.1, -0.95), right=at(2.2, 0.8, -0.6, 0.6, 0.3, -0.5))
    c.key(149, "in", hips=(-0.35, 3.9, -0.2, 2, -346, -20), chest=(4, 10, -6), head=(4, 0, 10))
    c.hit(150, left=lute(-2.2, 0.7, -0.75, -0.9, 0.3, -0.3), right=at(2.35, 1.0, -0.1, 0.9, 0.4, 0.0, (0.45, -0.8, -0.35)))
    c.key(150, "in", right_foot=(1.35, 0.1, 4.2, -60, 0), left_foot=(-0.35, 0.3, 4.6, 10))
    # one windmill while she waits at the top
    c.key(150, right_elbow=(0.2, -1, 0.3))
    c.key(155, "inout", right=at(2.3, 0.1, -0.35, 0.8, -0.5, -0.2, (0.2, -0.4, -0.9)))
    c.key(161, "linear", right_elbow=(1, 0, 0.05))
    c.key(182, "linear", right_elbow=(1, 0, 0.05))
    c.key(210, "linear", right_elbow=(1, 0, 0.05))
    c.key(222, right_elbow=C.REST["right_elbow"])
    for f, angle in ((161, 190), (164, 255), (168, 335), (172, 375)):
        c.key(f, "linear", right=arm(angle))
    c.key(166, "out", hips=(0, 4.55, 0.15, 14, -372, 2), chest=(22, -14, 2), head=(-14, 4, 0),
          left=lute(-1.5, 1.1, -1.0, 0.5, 0.8, 0.2, (0, 0.3, 1)), right_foot=(0.55, 1.1, 5.3, -14, 30), left_foot=(-0.5, 0.6, 5.7, 10, 20))
    c.key(176, "linear", left=lute(-1.45, 1.3, -0.9, 0.36, 0.84, 0.4, (0, 0.4, 1)))
    c.key(173, "linear", hips=(0, 4.6, 0.18, 16, -374, 2), chest=(25, -16, 2),
          right_foot=(0.55, 1.15, 5.35, -14, 30), left_foot=(-0.5, 0.7, 5.75, 10, 20))
    c.mark("fall", 173)
    c.mark("trail_on", 174)
    # the lute stays up until she is almost down, then everything lands at once
    c.key(178, "in", hips=(0, 0.9, 0.0, -8, -374, 0), chest=(-8, -8, 0), head=(0, 0, 0),
          right_foot=(0.9, 0.0, 1.5, -20, 0), left_foot=(-0.8, 1.0, 1.7, 10, 0))
    c.key(180, "linear", hips=(0.1, -0.92, -0.35, -18, -384, -4), chest=(-34, -12, 6), head=(6, 0, 0),
          right_foot=(1.3, -0.6, 0, -38, 0), left_foot=(-0.92, 0.95, 0, 18, 36))
    c.hit(180, "in", left=lute(-0.7, 0.3, -1.38, 0.68, 0.02, -0.72), right=at(1.75, 1.75, 0.65, 0.4, 0.8, 0.4))
    c.key(185, "out", hips=(0.12, -0.95, -0.38, -20, -388, -5), chest=(-39, -16, 8), head=(10, 0, 0),
          left=lute(-0.7, 0.2, -1.36, 0.68, -0.02, -0.7), right=at(1.6, 1.95, 0.55, 0.3, 0.95, 0.15))
    c.mark("trail_off", 183)
    c.key(196, "inout", hips=(0.12, -0.84, -0.24, 4, -380, 3), chest=(16, -6, 12), head=(8, 0, -4), left=lute(-1.6, 0.6, -1.1, 0.84, -0.42, -0.3),
          right=at(1.35, 2.1, -0.1, 0.0, 1, 0, (0, 0, -1)))
    c.key(208, "linear", hips=(0.14, -0.82, -0.24, 6, -382, 4), chest=(21, -9, 15), left=lute(-1.65, 0.7, -1.05, 0.82, -0.5, -0.26),
          right=at(1.35, 2.12, 0.05, 0.0, 1, 0.08, (0, 0, -1)))
    c.mark("recover", 208)
    c.stay(209)
    c.key(217, hips=(0.0, -0.75, -0.1, -8, -364, 0), chest=(-10, 0, 0), head=(4, 0, 0), right=at(1.7, 0.4, -1.0, 0.0, 0, -1),
          left=lute(-1.65, 0.6, -1.05, 0.84, -0.4, -0.35))
    c.key(213, left_foot=(-0.8, 0.2, 0.35, 14))
    c.land("left_foot", 218, -0.62, -0.7, 12)
    c.stay(219, "right_foot")
    c.key(223, right_foot=(0.95, -0.2, 0.3, -30))
    c.land("right_foot", 228, 0.52, 0.2, -24)
    c.stay(229, "left_foot")
    c.key(237, left_foot=(-0.62, -0.5, 0, 16, 24))
    c.guard(242, "inout", turns=-1)
    return c


CLIPS = [m1_1, m1_2, m1_3, m1_4, m1_5, q, e, r, c, x]
