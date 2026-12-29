"""Animals on four legs: the body is keyed like in loose.py, the paws are told where they stand and the legs follow.

Paws FL, FR, BL, BR (front or back, left or right): (x right, z back, lift, heel up in degrees) from where they rest.
ride 0: they stay on the ground whatever the body does. 1: they go with the body, for the air and for lying down."""
import json
import os

import skeleton as S
from math import pi, sin

from loose import Clip as Loose, swing
from skeleton import CF, R

PAWS = ("FL", "FR", "BL", "BR")
FULL = {"F": "Front", "B": "Back", "L": "Left", "R": "Right"}


def axes(way, bend):
    y = R.unit(way)
    z = R.unit(R.sub(bend, R.mul(y, R.dot(bend, y))))
    return CF((0, 0, 0), R.cross(y, z), y, z)


class Animal:
    def __init__(self, kind, joints, springs, tall, long):
        self.kind, self.springs, self.tall, self.long = kind, springs, tall, long
        self.skeleton = S.Skeleton(joints)
        with open(os.path.join(S.HERE, "work", kind + ".points.json")) as f:
            self.points = json.load(f)
        pivot = self.skeleton.pivot
        self.legs = {}
        for paw in PAWS:
            n = FULL[paw[0]] + FULL[paw[1]]
            top, knee, ankle = (pivot[n + p] for p in ("Upper", "Lower", "Foot"))
            low = [q for q in self.points[n + "Foot"] if q[1] < .25]
            ball = (sum(q[0] for q in low) / len(low), 0, min(q[2] for q in low) * .7 + max(q[2] for q in low) * .3)
            line = R.sub(ankle, top)
            bend = R.sub(R.sub(knee, top), R.mul(line, R.dot(R.sub(knee, top), line) / R.dot(line, line)))
            self.legs[paw] = (n, "Chest" if paw[0] == "F" else "Body", top, knee, ankle, ball, bend)
        # the same points, seen from the ball of the paw as the solver does
        self.soles = {}
        for n, _, _, _, ankle, ball, _ in self.legs.values():
            self.soles[n] = [R.sub(R.add(q, (0, 0, 0)), ball) for q in self.points[n + "Foot"]]
        self.centre = R.sub((0, pivot["Spine"][1], pivot["Spine"][2]), pivot["Root"])
        self.clips, self.sinks = [], ()
        self.gives = {}      # part -> how far it may dig in when the body lies on it

    def clip(self, name, length, fn=None):
        c = Clip(self, name, length, fn)
        self.clips.append(c)
        return c

    def lowest(self, frame, parts=None):
        pose = self.skeleton.pose(frame)
        return min(pose[p].point(q)[1] for p in parts or self.points for q in self.points[p])


class Clip(Loose):
    def __init__(self, animal, name, length, fn=None):
        super().__init__(name, length, animal.springs, animal.centre)
        self.animal, self.fn, self.other, self.miss, self.lies = animal, fn, PAWS + ("ride",), [], False

    def value(self, name, f):
        got = super().value(name, f)
        return (*got, 0)[:4] if name in PAWS else got

    def squash(self):
        return None

    def frames(self):
        a = self.animal
        out = super().frames()
        solid = [p for p in a.points if p in ("Body", "Chest", "Neck", "Head") and p not in a.sinks]
        for f, frame in enumerate(out):
            ride = self.value("ride", f)[0]
            if self.lies:
                under = max(-a.lowest(frame, [p]) - a.gives.get(p, 0) for p in solid)
                if under > .04:
                    frame["Root"] = frame["Root"].at(R.add(frame["Root"].p, (0, under - .04, 0)))
            else:
                # a low head: the neck gives before the snout goes into the ground
                for _ in range(4):
                    under = -a.lowest(frame, [p for p in ("Head", "Jaw") if p in a.points])
                    if under < .03:
                        break
                    frame["Neck"] = R.rx(min(.5, (under + .03) / 1.7)) * frame["Neck"]
            pose = a.skeleton.pose(frame)
            miss = {}
            m_feet = a.soles
            for paw in PAWS:
                name, under, top, knee, ankle, ball, bend = a.legs[paw]
                x, z, lift, heel = self.value(paw, f)
                body = pose[under]
                turn = R.rx(-R.radians(heel))
                stand = turn.at((ball[0] + x, lift, ball[2] + z))
                foot = R.blend(stand, body * stand, ride) if ride > 0 else stand
                under_ = -min(foot.point(q)[1] for q in m_feet[name])
                if under_ > 0:
                    foot = foot.at(R.add(foot.p, (0, under_, 0)))
                reach = R.sub(ankle, ball)
                goal = foot.point(reach)
                start = body.point(top)
                l1, l2 = R.size(R.sub(knee, top)), R.size(R.sub(ankle, knee))
                line = R.sub(goal, start)
                far = R.size(line)
                most = (l1 + l2) * .995
                if far > most:
                    miss[paw] = far - most
                    line, far = R.mul(line, most / far), most
                far = max(far, abs(l1 - l2) * 1.02 + .02)
                hint = body.turn(bend)
                along = R.unit(line)
                out_ = R.unit(R.sub(hint, R.mul(along, R.dot(hint, along))))
                d = (l1 * l1 - l2 * l2 + far * far) / (2 * far)
                h = max(l1 * l1 - d * d, 0) ** .5
                mid = R.add(start, R.add(R.mul(along, d), R.mul(out_, h)))
                end = R.add(start, R.mul(along, far))
                w1 = axes(R.sub(mid, start), out_) * axes(R.sub(knee, top), bend).inv()
                w2 = axes(R.sub(end, mid), out_) * axes(R.sub(ankle, knee), bend).inv()
                frame[name + "Upper"] = body.rot().inv() * w1
                frame[name + "Lower"] = w1.inv() * w2
                frame[name + "Foot"] = w2.inv() * foot.rot()
            if self.lies:
                under = -a.lowest(frame, [p for p in a.points if "Upper" in p or "Lower" in p or p in ("Head", "Tail", "Tail2") and p not in a.sinks])
                if under > .06:
                    frame["Root"] = frame["Root"].at(R.add(frame["Root"].p, (0, under - .06, 0)))
            self.miss.append(miss)
        loop = self.name in ("idle", "walk", "run", "downed", "pinned")
        if self.lies or self.name == "kneel":
            S.prop(a.skeleton, a.points, out, "Neck", [p for p in ("Head", "Jaw") if p in a.points], loop=loop)
        if loop:
            out[-1] = dict(out[0])
        return out


def step(p, stride, duty, lift, heel=38, front=0.0):
    """One paw through a gait, p 0..1. On the ground for duty of it."""
    p %= 1
    reach = stride * duty
    if p < duty:
        x = p / duty
        return (0, front - reach / 2 + reach * x, 0, max(0, (x - .65) / .35) ** 1.5 * heel)
    x = (p - duty) / (1 - duty)

    return (0, front + swing(stride, duty, x), lift * max(0, sin(pi * x)) ** .85, heel * max(0, 1 - x * 2.2) - heel * .35 * max(0, sin(pi * x)) * (x > .5) * (x - .5) * 2)


ZERO = dict(at=(0, 0, 0), ride=(0, 0, 0), spin=(0, 0, 0), Root=(0, 0, 0), Spine=(0, 0, 0), Neck=(0, 0, 0), Head=(0, 0, 0), Jaw=(0, 0, 0), Tail=(0, 0, 0),
            FL=(0, 0, 0, 0), FR=(0, 0, 0, 0), BL=(0, 0, 0, 0), BR=(0, 0, 0, 0))


def reactions(m, extra, limp, stiff=1.0, side=1, lie=96, drop=-2.4, fly=4.6, call=20, bow=.72):
    """The blows, the falls and the end, the same anatomy for every animal. extra: joint -> value when hurt, 0 to 1.
    limp: how the paws hang when it lies. side: 1 lies on its right, stiff: a heavy neck throws less, call: jaw on a cry."""
    k = stiff

    def hurt(w):
        return {j: tuple(v * w for v in a) for j, a in extra.items()}
    base = dict(ZERO, **hurt(0))
    ways = {"front": (0, 1), "back": (0, -1), "left": (1, 0), "right": (-1, 0)}
    for name, (x, z) in ways.items():
        def tip(back, roll, yaw=0):
            return (back * z, yaw * x, -roll * x)
        c = m.clip("hit_light_" + name, 21)
        c.key(0, **base)
        c.key(2, "linear", at=(.26 * x, -.06, .34 * z), Root=tip(5, 9, -6), Spine=tip(12 * k, 8, -13), Neck=tip(20 * k, 12, -20 * k), Head=tip(20 * k, 18, -12 * k), Jaw=(-call, 0, 0), Tail=(-22 * z - 10, 22 * x, 0), **hurt(1))
        c.key(5, "out", at=(.32 * x, -.12, .42 * z), Root=tip(5, 8, -5), Spine=tip(9 * k, 6, -10), Neck=tip(12 * k, 8, -12), Head=tip(8 * k, 8, -4), Jaw=(-call * .6, 0, 0), Tail=(10, 0, 0), **hurt(.8))
        c.key(12, "inout", at=(.10 * x, -.08, .12 * z), Root=tip(-1, -2), Spine=tip(-4, -2, 3), Neck=tip(-8, -4, 6), Head=tip(-6, -3), Jaw=(-4, 0, 0), Tail=(6, 0, 0), **hurt(.4))
        c.key(21, "inout", **base)

        c = m.clip("hit_heavy_" + name, 48)
        c.key(0, **base)
        c.key(2, "linear", at=(.50 * x, .04, .55 * z), Root=tip(9, 15, -9), Spine=tip(17 * k, 13, -20), Neck=tip(28 * k, 16, -28 * k), Head=tip(28 * k, 22, -18 * k), Jaw=(-call * 1.5, 0, 0), Tail=(-30 * z - 14, 32 * x, 0), **hurt(1))
        c.key(8, "out", at=(.95 * x, -.18, 1.0 * z), Root=tip(10, 17, -10), Spine=tip(12 * k, 12, -16), Neck=tip(12 * k, 10, -16), Head=tip(4, 6, -6), Jaw=(-call, 0, 0), Tail=(16, 10 * x, 0), **hurt(1))
        c.key(17, "inout", at=(1.05 * x, -.42, 1.05 * z), Root=tip(-3, -4, 4), Spine=(-7, 5 * x, 4 * x), Neck=(-20 * k, 8 * x, 6 * x), Head=(-14 * k, 0, 10 * x), Jaw=(-8, 0, 0), Tail=(20, 0, 0), **hurt(.7))
        c.key(30, "inout", at=(.6 * x, -.20, .6 * z), Root=tip(1, 2), Spine=(-3, 0, 0), Neck=(-8, 0, -5), Head=(-4, -8, -4), Jaw=(-3, 0, 0), Tail=(8, 0, 0), **hurt(.3))
        c.key(48, "inout", **base)
        # the legs of the side it is thrown to catch it one after the other
        order = {"front": ("BL", "BR", "FL", "FR"), "back": ("FR", "FL", "BR", "BL"), "left": ("FR", "BR", "FL", "BL"), "right": ("FL", "BL", "FR", "BR")}[name]
        for i, paw in enumerate(order):
            a = 2 + i * 3
            c.key(a, **{paw: (0, 0, 0, 0)})
            c.key(a + 3, "linear", **{paw: (.6 * x, .6 * z, .30, 12)})
            c.key(a + 6, "out", **{paw: (1.12 * x, 1.12 * z, 0, 0)})
            b = 24 + i * 4
            c.key(b, "linear", **{paw: (1.12 * x, 1.12 * z, 0, 0)})
            c.key(b + 4, "linear", **{paw: (.5 * x, .5 * z, .24, 14)})
            c.key(b + 8, "out", **{paw: (0, 0, 0, 0)})

    c = m.clip("stagger", 48)
    c.key(0, **base)
    c.key(3, "out", at=(0, -.05, .30), Root=(6, 0, 0), Spine=(10 * k, 0, 0), Neck=(20 * k, 0, 0), Head=(22 * k, 0, 0), Jaw=(-call, 0, 0), Tail=(-10, 0, 0), **hurt(1))
    c.key(12, "inout", at=(.28, -.35, .42), Root=(1, 0, -9), Spine=(-4, -8, -7), Neck=(-12, -14, -12), Head=(-12, -10, -18), Jaw=(-10, 0, 0), Tail=(22, 0, 0), **hurt(1))
    c.key(23, "inout", at=(-.26, -.42, .34), Root=(-2, 0, 9), Spine=(-7, 8, 6), Neck=(-18, 14, 12), Head=(-14, 12, 18), **hurt(1))
    c.key(34, "inout", at=(.14, -.44, .22), Root=(-3, 0, -5), Spine=(-7, -5, -3), Neck=(-20, -9, -8), Head=(-14, -6, -12), **hurt(1))
    c.key(48, "inout", at=(0, -.46, .16), Root=(-4, 0, 2), Spine=(-7, 0, 2), Neck=(-20, 3, 3), Head=(-12, 0, 5), Jaw=(-12, 0, 0), Tail=(26, 0, 0), **hurt(1))
    for paw, a, to in (("FR", 5, (.42, .10)), ("BL", 9, (-.30, .30)), ("FL", 17, (-.45, -.05)), ("BR", 24, (.28, .22))):
        c.key(a, **{paw: (0, 0, 0, 0)})
        c.key(a + 3, "linear", **{paw: (to[0] * .6, to[1] * .6, .28, 14)})
        c.key(a + 7, "out", **{paw: (to[0], to[1], 0, 0)})

    # the front legs fold: chest on the ground, haunches still up, the neck lies open
    fold = dict(at=(0, -bow, -.10), Root=(-19, 0, 3), Spine=(-5, 0, 3), Neck=(-6, 6, 6), Head=(8, 6, 12), Jaw=(-14, 0, 0), Tail=(34, 0, 0), FL=(-.12, 1.02, .10, 74), FR=(.12, .92, .10, 74), BL=(-.12, .10, 0, 0), BR=(.12, .22, 0, 0))
    c = m.clip("kneel", 18)
    c.key(0, **base)
    c.key(3, "out", at=(0, .05, .22), Root=(5, 0, 0), Spine=(8, 0, 0), Neck=(16 * k, 0, 0), Head=(14 * k, 0, 0), Jaw=(-call, 0, 0), **hurt(1))
    c.key(5, FL=(0, .3, .2, 30), FR=(0, .2, .1, 20))
    c.key(12, "in", **dict(fold, at=(0, .04 - bow, -.12), Neck=(-16, 6, 4), Head=(0, 6, 8)))
    c.key(18, "out", **fold, **hurt(1))

    s = side
    lying = dict(at=(.35 * s, drop, 0), Root=(0, 0, -lie * s), Spine=(-3, 0, -4 * s), Neck=(-10, 0, -12 * s), Head=(-4, 0, -10 * s), Jaw=(-16, 0, 0), Tail=(12, 0, 0), ride=(1, 0, 0), spin=(1, 0, 0), **limp)
    c = m.clip("launched", 37)
    c.lies = True
    c.key(0, **dict(base, spin=(1, 0, 0)))
    c.key(2, "linear", at=(0, .55, .10), Root=(10, 0, -4 * s), Spine=(14 * k, 0, 0), Neck=(24 * k, 0, 0), Head=(26 * k, 0, 0), Jaw=(-call * 1.5, 0, 0), ride=(.5, 0, 0), Tail=(-20, 0, 0), **hurt(1))
    c.key(5, ride=(1, 0, 0), FL=(0, -.2, .1, 10), FR=(0, .1, .2, 20), BL=(0, .3, .1, 10), BR=(0, .2, .1, 0))
    c.key(15, "out", at=(.1 * s, fly, .05), Root=(26, -10 * s, -58 * s), Spine=(-10, 0, -8 * s), Neck=(-10, 0, -10 * s), Head=(-12, 0, -8 * s))
    c.key(18, "inout", FL=(-.1, .5, .8, 40), FR=(.1, .2, .9, 50), BL=(-.1, -.4, .8, 30), BR=(.1, -.1, .7, 20))
    c.key(32, "in", at=(.3 * s, .1, 0), Root=(6, -4 * s, -(lie + 14) * s), Spine=(4, 0, 6 * s), Neck=(8, 0, 14 * s), Head=(6, 0, 12 * s))
    c.key(33, "linear", **{n: lying[n] for n in ("at", "Root", "Spine")})
    c.key(37, "out", **lying, **hurt(1))
    c = m.clip("downed", 90)
    c.lies = True
    c.fn = lambda f, d=lying: dict(d, Spine=(d["Spine"][0] + 1.5 * sin(2 * pi * f / 90), 0, d["Spine"][2]), Neck=(d["Neck"][0] + 2.5 * sin(2 * pi * f / 90 - .6), 0, d["Neck"][2]), Jaw=(-14 - 4 * sin(2 * pi * f / 90), 0, 0), **hurt(1))

    c = m.clip("rise", 36)
    c.lies = True
    c.key(0, **lying, **hurt(1))
    c.key(8, "inout", at=(.30 * s, -1.75, .05), Root=(4, 0, -44 * s), Spine=(8, 0, 10 * s), Neck=(10, 0, 20 * s), Head=(4, 0, 16 * s))
    c.key(15, "inout", at=(.12 * s, -1.12, .10), Root=(7, 0, -9 * s), Spine=(5, 0, 2 * s), Neck=(8, 0, 4 * s), Head=(0, 0, 4 * s), Tail=(10, 0, 0))
    c.key(6, ride=(1, 0, 0))
    c.key(15, "inout", ride=(0, 0, 0), spin=(0, 0, 0))
    c.key(15, "inout", FL=(-.05, .10, 0, 0), FR=(.05, .25, 0, 0), BL=(-.1, .1, 0, 0), BR=(.1, .15, 0, 0))
    c.key(24, "inout", at=(0, -.35, .12), Root=(5, 0, 0), Spine=(3, 0, 0), Neck=(-6, 0, 0), Head=(-6, 0, 0), Jaw=(-4, 0, 0))
    # shakes the dust off
    c.key(28, "linear", Spine=(0, 0, 7), Neck=(-4, 0, 12), Head=(-2, 0, 16), at=(0, -.10, .04))
    c.key(31, "linear", Spine=(0, 0, -5), Neck=(-2, 0, -9), Head=(0, 0, -12))
    c.key(36, "inout", **base)

    c = m.clip("slammed", 8)
    c.lies = True
    splay = dict(FL=(-.62, -.45, 0, 0), FR=(.70, -.30, 0, 0), BL=(-.62, .45, 0, 0), BR=(.55, .60, 0, 0))
    c.key(0, **base)
    c.key(3, "in", at=(0, -1.0, 0), Root=(-8, 0, 0), Spine=(-8, 0, 0), Neck=(-14, 0, 0), Head=(4, 0, 0), Jaw=(-call * 1.4, 0, 0), Tail=(-34, 0, 0), **hurt(1))
    c.key(5, "linear", at=(0, drop, 0), Root=(0, 0, 2), Spine=(-1, 0, 2), Neck=(-34, 0, 4), Head=(20, 0, 6), **splay)
    c.key(8, "out", at=(0, drop + .5, 0), Root=(-1, 0, 2), Spine=(0, 0, 2), Neck=(-28, 0, 5), Head=(16, 0, 9), Jaw=(-12, 0, 0), Tail=(14, 0, 0))

    def pinned(f):
        t = 2 * pi * f / 60
        return dict(at=(.03 * sin(5 * t), -.74 + .05 * sin(t), .22), Root=(-7 + 2 * sin(t), 0, 4 + sin(5 * t)), Spine=(7 + 3 * sin(t + .5), 5, 3), Neck=(17 * k + 5 * sin(t + .9), 0, 8 + 5 * sin(2 * t)), Head=(14 * k + 4 * sin(2 * t), 5 * sin(t), 8), Jaw=(-call - 5 * sin(2 * t), 0, 0),
                    Tail=(24 + 5 * sin(3 * t), 0, 0), FL=(-.45, -.40, 0, 0), FR=(.40, .05, 0, 0), BL=(-.20, .35, 0, 0), BR=(.20, .15, 0, 0), **hurt(1))
    m.clip("pinned", 60, pinned)

    c = m.clip("death", 54)
    c.lies = True
    c.key(0, **base)
    c.key(3, "out", at=(0, .10, .40), Root=(9, 0, -3 * s), Spine=(15 * k, 0, 0), Neck=(26 * k, 0, 0), Head=(26 * k, 0, 0), Jaw=(-call * 1.5, 0, 0), Tail=(-16, 0, 0), **hurt(1))
    c.key(14, "inout", at=(.10 * s, -.40, .30), Root=(-6, 0, -6 * s), Spine=(-4, 0, -5 * s), Neck=(-8, 0, 8 * s), Head=(-6, 0, 10 * s), Jaw=(-10, 0, 0), Tail=(20, 0, 0))
    c.key(6, FL=(0, 0, 0, 0), FR=(0, 0, 0, 0), BL=(0, 0, 0, 0), BR=(0, 0, 0, 0), ride=(0, 0, 0), spin=(0, 0, 0))
    c.key(15, "inout", FL=(-.1, .5, .05, 40), FR=(.1, .85, .10, 70), BL=(0, 0, 0, 0), BR=(0, 0, 0, 0))
    c.key(20, "inout", at=(.18 * s, -.85, .15), Root=(-14, 0, -14 * s), Spine=(-4, 0, -6 * s), Neck=(10, 0, -4 * s), Head=(10, 0, -6 * s))
    c.key(18, ride=(0, 0, 0), spin=(0, 0, 0))
    c.key(32, "in", ride=(1, 0, 0), spin=(1, 0, 0), **limp)
    c.key(33, "in", at=(.35 * s, drop, 0), Root=(0, 0, -(lie + 5) * s), Spine=(-3, 0, 4 * s), Neck=(6, 0, 16 * s), Head=(4, 0, 12 * s), Tail=(-12, 0, 0))
    c.key(39, "out", **{n: lying[n] for n in ("at", "Root", "Spine", "Neck", "Head", "Tail")})
    c.key(54, "inout", Jaw=(-7, 0, 0), Neck=(-16, 0, -12 * s), **hurt(.2))
