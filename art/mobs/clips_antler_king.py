"""The Antler King (docs/combat/CREATURES.md 2.6, timing: docs/combat/ANTLER_KING.md). Age, mass and dignity: he walks as
if nothing had ever hurried him, and the charge is a landslide. The crown leads or lags the neck.

    python3 art/mobs/king.py            clips -> src/shared/Data/MobClips/antler_king*.luau, measurements

Channels as in fourleg.py, with a fifth value for a paw (its heading, degrees to the left) and rf, rb: the front or the hind
pair goes with the body instead of standing on the ground."""
from math import cos, pi, sin

import fourleg
import skeleton as S
from fourleg import FULL, PAWS, ZERO, Animal, axes
from loose import EASE, Clip as Loose, swing
from skeleton import CF, R

S.LOOPS = S.LOOPS + ("sleep", "turn_left", "turn_right")

# the crown is heavy: it arrives after the head and settles. Banners, moss and the sword are one mesh with it
SPRINGS = (("Tail", ("Root",), 2.2, 0.30, 0.30, 18), ("AntlerLeft", ("Root", "Spine", "Neck", "Head"), 2.3, 0.30, 0.05, 5),
           ("AntlerRight", ("Root", "Spine", "Neck", "Head"), 3.6, 0.35, 0.03, 3))

# seconds. to: how far the target may be. travel and sweep as in Mobs.luau. hits are the server's blows
ATTACKS = {
    "sweep": dict(label="Crown Sweep", style="melee", phase=1, warn=0.80, release=0.80, hits=(0.90,), duration=2.40, track=0.60,
                  damage=1.0, blow="heavy", shape='{ kind = "cone", radius = 14, half = 80 }', reach=14, arc=160, to=12, cooldown=4, weight=4,
                  recovery=1.50, parry="no", block="no", dodge="roll back out of reach", jump="yes"),
    "feint": dict(label="False Crown", style="melee", phase=1, warn=1.00, release=1.00, hits=(1.10,), duration=2.52, track=0.80,
                  damage=1.1, blow="heavy", shape='{ kind = "cone", radius = 14, half = 80 }', reach=14, arc=160, to=12, cooldown=8, weight=3,
                  recovery=1.42, parry="yes, on the second swing", block="yes, the second swing", dodge="roll on the second swing", jump="yes"),
    "rear": dict(label="Rear", style="melee", phase=1, warn=1.00, release=1.00, hits=(1.10, 1.75), duration=2.95, track=0.85,
                 damage=1.2, blow="heavy", shape='{ kind = "circle", ahead = 5, radius = 6.5 }', reach=11.5, arc=75, to=9, cooldown=7, weight=3,
                 recovery=1.20, parry="yes, both hooves", block="yes", dodge="out, sideways or back", jump="no"),
    "kick": dict(label="Back Kick", style="melee", phase=1, warn=0.55, release=0.55, hits=(0.63,), duration=1.90, track=0.40,
                 damage=0.9, blow="light", shape='{ kind = "circle", ahead = -8, radius = 5 }', reach=13, arc=70, to=10, cooldown=5, weight=5,
                 recovery=1.27, parry="yes", block="yes", dodge="roll aside", jump="no"),
    "roots": dict(label="Root Call", style="cast", phase=1, warn=0.95, release=0.95, hits=(1.10, 1.80), duration=3.20, track=0.70,
                  damage=1.0, blow="heavy", shape='{ kind = "ring", inner = 6, radius = 20 }', reach=20, arc=360, to=40, cooldown=11, weight=3,
                  recovery=1.40, parry="no", block="no", dodge="step into the gap between the rings", jump="yes, over a ring"),
    "charge": dict(label="Charge", style="charge", phase=1, warn=1.00, release=1.00, hits=(), duration=3.60, track=0.90,
                   damage=1.4, blow="heavy", shape='{ kind = "strip", length = 56, half = 3.5 }', reach=56, arc=0, to=60, cooldown=10, weight=4,
                   recovery=1.20, parry="no", block="no", dodge="dodge sideways", jump="no",
                   travel=(1.00, 2.40, 48), sweep=(1.05, 2.20, 4)),
    "leap": dict(label="Leap", style="leap", phase=1, warn=0.85, release=0.85, hits=(1.55,), duration=3.10, track=0.70,
                 damage=1.6, blow="heavy", shape='{ kind = "circle", ahead = 3, radius = 7 }', reach=10, arc=360, to=48, cooldown=10, weight=3,
                 recovery=1.55, parry="no", block="no", dodge="roll off the landing", jump="yes, the ring that runs out",
                 travel=(0.85, 1.55, 46), wave=(30, 36)),
    "charge_turn": dict(label="Charge, turning once", style="charge", phase=2, warn=0.90, release=0.90, hits=(), duration=5.00, track=0.80,
                        damage=1.4, blow="heavy", shape='{ kind = "strip", length = 56, half = 3.5 }', reach=56, arc=0, to=60, cooldown=12, weight=4,
                        recovery=1.10, parry="no", block="no", dodge="dodge sideways, twice", jump="no",
                        travel=(0.90, 3.80, 80), sweep=(0.95, 3.70, 4), steps=((0.90, 1.90, 0.5), (2.80, 3.80, 0.5))),
    "thrash": dict(label="Broken Crown", style="melee", phase=2, warn=0.62, release=0.62, hits=(0.72, 1.55), duration=2.90, track=0.45,
                   damage=1.0, blow="heavy", shape='{ kind = "cone", radius = 14, half = 80 }', reach=14, arc=160, to=12, cooldown=7, weight=4,
                   recovery=1.35, parry="yes, both", block="yes", dodge="roll back, the second comes late", jump="yes"),
}
# bounds: (from, to, studs) the server carries him during a blow (Data/BossFights), all four hooves off the ground.
# slides: the same, but on braced hooves
for name, bounds in (("sweep", [(.60, .90, 9)]), ("feint", [(.85, 1.10, 9)]), ("rear", [(.85, 1.08, 6), (1.45, 1.74, 6)]),
                     ("kick", [(.70, 1.00, -7)]), ("thrash", [(.45, .70, 7), (1.25, 1.52, 7)])):
    ATTACKS[name]["bounds"] = bounds
ATTACKS["charge"]["slides"] = [(2.40, 2.80, 8)]
TURN = 40.0         # degrees a second the server turns him, the turn clips are drawn for it
STRIDE = {"walk": 5.0, "run": 16.0}


def lerp(a, b, w):
    return tuple(p + (q - p) * w for p, q in zip(a, b))


class Clip(fourleg.Clip):
    def __init__(self, animal, name, length, fn=None):
        super().__init__(animal, name, length, fn)
        self.other = PAWS + ("ride", "rf", "rb", "kf")
        self.knelt = []
        self.props, self.turns, self.planted = True, 0.0, {p: (0.0, 0.0, 0.0, 0.0, 0.0) for p in PAWS}
        self.bounds = []
        self.stood = {p: 0 for p in PAWS}
        for p in PAWS:
            self.keys[p] = [(0, "linear", self.planted[p])]

    def value(self, name, f):
        got = Loose.value(self, name, f)
        up = 0.0
        for first, last, _ in self.bounds:
            u = (f / 60 - first) / (last - first)
            up = max(up, sin(pi * u) if 0 < u < 1 else 0.0)
        if name == "at" and up:
            return (got[0], got[1] + .7 * up, got[2])
        if name not in PAWS:
            return got
        x, z, lift, heel, yaw = (tuple(got) + (0, 0, 0, 0, 0))[:5]
        return (x, z, lift + 1.5 * up, heel + 25 * up, yaw)

    def put(self, paw, first, last, x, z, lift=1.0, heel=30, yaw=0.0, ease="inout"):
        """Pick a hoof up at first and set it down at x, z at last. It does not move in between steps."""
        was = self.planted[paw]
        to = (x, z, 0.0, 0.0, yaw)
        self.key(first, "linear", **{paw: was})
        mid = lerp(was, to, .5)
        self.key(first + (last - first) * .5, "out", **{paw: (mid[0], mid[1], lift, heel, mid[4])})
        self.key(last, ease, **{paw: to})
        self.planted[paw] = to
        return self

    def home(self, first, length=20, order=("FR", "BL", "FL", "BR"), gap=8):
        """Every hoof back under him, one after the other."""
        for i, paw in enumerate(order):
            if any(abs(v) > .02 for v in self.planted[paw][:2]):
                self.put(paw, first + i * gap, first + i * gap + length, 0, 0, .7, 26)
        return self

    def frames(self):
        a = self.animal
        out = Loose.frames(self)
        for f, frame in enumerate(out):
            ride = self.value("ride", f)[0]
            pose = a.skeleton.pose(frame)
            low = min(pose[part].point(q)[1] for part in ("Body", "Chest") for q in a.points[part])
            if low < -.35:
                frame["Root"] = frame["Root"].at(R.add(frame["Root"].p, (0, -.35 - low, 0)))
                pose = a.skeleton.pose(frame)
            down = self.value("kf", f)[0]
            miss = {}
            for paw in PAWS:
                name, under, top, knee, ankle, ball, bend = a.legs[paw]
                x, z, lift, heel, yaw = self.value(paw, f)
                body = pose[under]
                turn = R.ry(R.radians(yaw)) * R.rx(-R.radians(heel))
                stand = turn.at((ball[0] + x, lift, ball[2] + z))
                r = max(ride, self.value("rf" if paw[0] == "F" else "rb", f)[0])
                foot = R.blend(stand, body * turn.at((ball[0] + x, lift, ball[2] + z)), r) if r > 0 else stand
                low = -min(foot.point(q)[1] for q in a.soles[name])
                if low > 0:
                    foot = foot.at(R.add(foot.p, (0, low, 0)))
                goal = foot.point(R.sub(ankle, ball))
                start = body.point(top)
                l1, l2 = R.size(R.sub(knee, top)), R.size(R.sub(ankle, knee))
                line = R.sub(goal, start)
                far = R.size(line)
                most = (l1 + l2) * .999
                if far > most:
                    miss[paw] = far - most
                    line, far = R.mul(line, most / far), most
                far = max(far, abs(l1 - l2) * 1.02 + .02)
                # the front knee bends forward, the hock backward, whatever the rest pose barely says
                rest = (0, 0, -1) if paw[0] == "F" else (0, 0, 1)
                hint = body.turn(rest)
                along = R.unit(line)
                side = R.unit(R.sub(hint, R.mul(along, R.dot(hint, along))))
                d = (l1 * l1 - l2 * l2 + far * far) / (2 * far)
                h = max(l1 * l1 - d * d, 0) ** .5
                mid = R.add(start, R.add(R.mul(along, d), R.mul(side, h)))
                end = R.add(start, R.mul(along, far))
                if down > 0 and paw[0] == "F":
                    # on his knees: the knee rests on the ground and the shin lies back from it
                    up = min(max(start[1] - .55, .2), l1 * .995)
                    on = (mid[0], start[1] - up, start[2] - (l1 * l1 - up * up) ** .5)
                    back = (end[0], .55, on[2] + (l2 * l2 - min((on[1] - .45) ** 2, l2 * l2 * .9)) ** .5)
                    mid = R.add(mid, R.mul(R.sub(on, mid), down))
                    end = R.add(end, R.mul(R.sub(back, end), down))
                    if down > .5:
                        miss.pop(paw, None)
                        foot = R.blend(foot, R.rx(R.radians(-132)).at((end[0], .5, end[2] + .5)), down)
                w1 = axes(R.sub(mid, start), side) * axes(R.sub(knee, top), rest).inv()
                w2 = axes(R.sub(end, mid), side) * axes(R.sub(ankle, knee), rest).inv()
                frame[name + "Upper"] = body.rot().inv() * w1
                frame[name + "Lower"] = w1.inv() * w2
                frame[name + "Foot"] = w2.inv() * foot.rot()
            self.miss.append(miss)
            if down > .15:
                self.knelt.append(f)
        if self.props:
            S.prop(a.skeleton, a.points, out, "Neck", [p for p in ("Head", "Jaw", "AntlerLeft", "AntlerRight")], loop=S.loops(self.name))
        if self.name in S.LOOPS:
            out[-1] = dict(out[0])
        return out


class King(Animal):
    def clip(self, name, length, fn=None):
        c = Clip(self, name, length, fn)
        self.clips.append(c)
        return c


def step(p, stride, duty, lift, heel, x=0.0, front=0.0):
    """One hoof through a gait at p. On the ground for duty of it, going back at the body's own speed."""
    p %= 1
    reach = stride * duty
    if p < duty:
        u = p / duty
        return (x, front - reach / 2 + reach * u, 0, max(0, (u - .82) / .18) ** 2 * heel * .35, 0)
    u = (p - duty) / (1 - duty)
    high = max(0, sin(pi * u)) ** .8
    return (x, front + swing(stride, duty, u), lift * high, heel * .35 * max(0, 1 - u * 3) + heel * high * max(0, 1 - u * 1.2), 0)


def beats(c, a):
    """The marks the server's numbers come from, straight out of the table."""
    c.mark("release", round(a["release"] * 60))
    for i, t in enumerate(a["hits"]):
        c.mark(f"hit{i + 1}", round(t * 60))
    c.mark("recover", round((a["duration"] - a["recovery"]) * 60))
    if "sweep" in a:
        c.mark("trail_on", round(a["sweep"][0] * 60)).mark("trail_off", round(a["sweep"][1] * 60))
    elif a["hits"]:
        c.mark("trail_on", round(a["hits"][0] * 60) - 6).mark("trail_off", round(a["hits"][-1] * 60) + 4)


def stand(**more):
    """Stood square: the legs are nearly straight at rest, so he carries himself a little low."""
    got = dict(at=(0, -.16, 0), Root=(0, 0, 0), Spine=(0, 0, 0), Neck=(0, 0, 0), Head=(0, 0, 0), Jaw=(0, 0, 0), ride=(0, 0, 0))
    got.update(more)
    return got


def gaits(m):
    def idle(f):
        n = 420
        t = 2 * pi * f / n
        breath = sin(3 * t)
        lean = sin(t)
        u = f / n

        def step(x):
            x = min(max(x, 0), 1)
            return x * x * (3 - 2 * x)
        # he looks for somebody: one side, holds, then the other. Once a loop the crown tips right over and snaps back
        look = max(-1.0, min(1.0, 1.7 * sin(t - 1.2)))
        cock = step((u - .43) / .09) - step((u - .60) / .022)
        got = stand(at=(.7 * lean, -.48 + .20 * breath - .08 * abs(lean), 0), Root=(1.2 * breath, 0, 5.0 * lean), Spine=(3.0 * sin(3 * t - .4), -4 * lean, -2.0 * lean),
                    Neck=(-4 + 6.0 * sin(3 * t - .9), 22 * look, 0), Head=(5 * sin(3 * t - 1.7), 24 * max(-1.0, min(1.0, 1.7 * sin(t - 1.6))), 9 * sin(t - .6) + 24 * cock),
                    Jaw=(-2 - 6 * max(0, sin(3 * t)), 0, 0), Tail=(5, 22 * max(0, sin(9 * t)) * max(0, sin(2 * t)), 0))
        return got
    c = m.clip("idle", 420, idle)
    # once a loop the right forehoof reaches out, drags back through the leaves and is set down again
    c.put("FR", 228, 252, .05, -1.3, 1.0)
    c.key(258, "linear", FR=(.05, -1.3, 0, 0, 0))
    c.key(284, "linear", FR=(.05, .4, 0, 22, 0))
    c.planted["FR"] = (.05, .4, 0, 0, 0)
    c.key(290, FR=c.planted["FR"])
    c.put("FR", 300, 330, 0, 0, .7, 24)
    c.scrape = [(258, 291)]
    fn = c.fn

    def pawing(f, was=fn):
        got = was(f)
        w = max(0, sin(pi * max(0, min(1, (f - 225) / 125))))
        got["Neck"] = (got["Neck"][0] - 9 * w, got["Neck"][1] - 4 * w, got["Neck"][2])
        got["Head"] = (got["Head"][0] - 6 * w, got["Head"][1], got["Head"][2] - 5 * w)
        return got
    c.fn = pawing

    def walk(f, n=72):
        p = f / n
        t = 2 * pi * p
        s = STRIDE["walk"]
        # lateral sequence, three hooves on the ground most of the time: near hind, near fore, off hind, off fore
        feet = {"BL": step(p, s, .66, .75, 34), "FL": step(p - .25, s, .66, 1.15, 62), "BR": step(p - .5, s, .66, .75, 34), "FR": step(p - .75, s, .66, 1.15, 62)}
        return stand(at=(.36 * sin(t + .6), -.62 + .22 * cos(2 * t + .3), 0), Root=(2.2 * sin(2 * t), 3.5 * sin(t), 4.5 * sin(t + .5)),
                     Spine=(2.6 * sin(2 * t + 1), -5 * sin(t), -6.0 * sin(t + .5)), Neck=(-6 + 10 * sin(2 * t + 1.9), -6 * sin(t), 2.4 * sin(t)),
                     Head=(2 - 7.0 * sin(2 * t + 1.1), 10 * sin(t - .5), 4.0 * sin(t - .7)), Jaw=(-3 - 3 * max(0, sin(2 * t)), 0, 0), Tail=(4, 14 * sin(t - .8), 0), **feet)
    m.clip("walk", 72, walk).stride = STRIDE["walk"]

    def gallop(f, n=44):
        p = f / n
        g = cos(2 * pi * (p - .85))      # 1: gathered, hinds under the chest; -1: stretched
        s = STRIDE["run"]
        feet = {paw: step(p - o, s, .20, lift, heel, front=z) for paw, o, lift, heel, z in
                (("BL", .02, 1.9, 50, -.7), ("BR", .14, 1.9, 50, -.7), ("FL", .45, 2.8, 78, .1), ("FR", .57, 2.8, 78, .1))}
        return stand(at=(0, -1.15 + .65 * cos(4 * pi * (p - .42)) + .15 * g, .25 * g), Root=(10 * g - 1, 0, 2.5 * sin(2 * pi * p)), Spine=(-15 * g, 0, -2.5 * sin(2 * pi * p)),
                     Neck=(-16 + 11 * g, 0, 2 * sin(2 * pi * p)), Head=(-5 - 6 * g, 0, 3), Jaw=(-9 - 4 * g, 0, 0), Tail=(-26 + 16 * g, 5 * sin(2 * pi * p), 0), **feet)
    m.clip("run", 44, gallop).stride = STRIDE["run"]

    for name, sign in (("turn_left", 1), ("turn_right", -1)):
        n = 96
        arc = TURN * n / 60          # degrees he comes round in one loop
        c = m.clip(name, n)
        c.turns = sign * TURN

        def turn(f, sign=sign, n=n, arc=arc, c=c):
            p = f / n
            t = 2 * pi * p
            got = stand(at=(.05 * sin(t), -.42 + .06 * cos(4 * pi * p), 0), Root=(0, 0, 2.0 * sin(t)), Spine=(.8 * sin(2 * t), 6 * sign, -1.5 * sin(t)),
                        Neck=(-5 + 2 * sin(2 * t), 14 * sign, 0), Head=(1 - 1.5 * sin(2 * t - 1), 10 * sign, -3 * sign), Jaw=(-2, 0, 0), Tail=(5, -8 * sign, 0))
            duty = .68
            for paw, o in (("BL", 0), ("FL", .25), ("BR", .5), ("FR", .75)):
                q = (p - o) % 1
                half = arc * duty / 2
                if q < duty:
                    ang, lift, heel = half - arc * duty * (q / duty), 0.0, 0.0
                else:
                    u = (q - duty) / (1 - duty)
                    ang = -half + 2 * half * (u * u * (3 - 2 * u))
                    # leave and land at the ground's own pace
                    ang += arc * (1 - duty) * (u * (1 - u) * (1 - u) - u * u * (1 - u)) * -1
                    lift, heel = (1.0 if paw[0] == "F" else .7) * sin(pi * u) ** .8, 30 * sin(pi * u)
                ball = c.animal.legs[paw][5]
                at = R.ry(R.radians(ang * sign)).turn((ball[0], 0, ball[2]))
                got[paw] = (at[0] - ball[0], at[2] - ball[2], lift, heel, ang * sign)
            return got
        c.fn = turn


def waking(m):
    def sleep(f):
        t = 2 * pi * f / 360
        return stand(at=(0, -.46 + .11 * sin(t), .1), Root=(-2, 0, 0), Spine=(-2 + 2.8 * sin(t), 0, 0), Neck=(-31 + 4 * sin(t - .7), 0, 4), Head=(-9 + 2.5 * sin(t - 1.4), 0, 5),
                     Jaw=(0, 0, 0), Tail=(0, 0, 0))
    m.clip("sleep", 360, sleep)

    c = m.clip("wake", 210)
    low = stand(at=(0, -.42, .1), Root=(-2, 0, 0), Spine=(-2, 0, 0), Neck=(-31, 0, 4), Head=(-9, 0, 5))
    c.key(0, **low)
    c.key(30, "inout", **dict(low, Head=(-6, 14, 2)))
    c.key(78, "inout", **stand(Neck=(5, 8, 0), Head=(-4, 16, 0)))
    c.key(105, **stand(Neck=(5, 8, 0), Head=(-4, 16, 0)))
    # the bellow: chin up, the crown laid back along the withers
    c.key(126, "out", **stand(at=(0, -.65, -.2), Root=(3, 0, 0), Spine=(4, 0, 0), Neck=(18, 0, 0), Head=(20, 0, 0), Jaw=(-30, 0, 0), Tail=(14, 0, 0)))
    c.key(162, "linear", **stand(at=(0, -.65, -.25), Root=(3, 0, 0), Spine=(5, 0, 0), Neck=(20, -5, 0), Head=(22, -4, 0), Jaw=(-34, 0, 0), Tail=(16, 0, 0)))
    c.key(186, "inout", **stand(Neck=(-9, 0, 0), Head=(-3, 0, 0), Jaw=(-3, 0, 0)))
    c.key(210, "inout", **stand())
    c.put("FL", 60, 92, -.45, -.5, .7).home(178, 22)

    c = m.clip("alert", 108)
    c.key(0, **stand())
    c.key(10, "out", **stand(Neck=(2, 0, 0), Head=(-2, 0, 0)))
    c.key(34, "out", **stand(at=(0, -.42, .25), Root=(2, 0, 0), Spine=(3, 0, 0), Neck=(27, 0, 0), Head=(-20, 0, 0), Tail=(20, 0, 0)))
    c.key(66, **stand(at=(0, -.42, .25), Root=(2, 0, 0), Spine=(3, 0, 0), Neck=(27, 6, 0), Head=(-20, 8, 0), Tail=(20, 0, 0)))
    # then he lowers the crown and shows it, side on
    c.key(96, "inout", **stand(at=(0, -.32, 0), Spine=(-3, 8, 0), Neck=(-14, 14, -6), Head=(-8, 10, -14), Jaw=(-8, 0, 0)))
    c.key(108, **stand(at=(0, -.32, 0), Spine=(-3, 8, 0), Neck=(-14, 14, -6), Head=(-8, 10, -14), Jaw=(-8, 0, 0)))


def hurts(m):
    c = m.clip("flinch", 24)
    c.key(0, **stand())
    c.key(4, "out", **stand(at=(0, -.95, .36), Root=(3, 0, -7), Spine=(8, 0, -7), Neck=(20, 10, -16), Head=(14, 8, -22), Jaw=(-18, 0, 0), Tail=(24, 14, 0)))
    c.key(10, "inout", **stand(at=(0, -.36, .2), Root=(-1, 0, 2), Spine=(-3, 0, 3), Neck=(-9, -5, 6), Head=(-8, -4, 9), Tail=(0, -8, 0)))
    c.key(24, "inout", **stand())

    c = m.clip("stagger", 48)
    c.key(0, **stand())
    c.key(6, "out", **stand(at=(0, -1.0, .6), Root=(3, 0, -3), Spine=(6, 4, -4), Neck=(16, 8, -10), Head=(12, 8, -14), Jaw=(-18, 0, 0)))
    c.key(22, "inout", **stand(at=(.2, -.65, .5), Root=(-2, 0, 3), Spine=(-4, -3, 3), Neck=(-18, -10, 9), Head=(-8, -8, 14), Jaw=(-10, 0, 0)))
    c.key(48, "inout", **stand())
    c.put("BL", 3, 14, -.3, .7, .6).put("FR", 8, 20, .45, .6, .7).home(28, 14, gap=3)

    # posture broken: the forelegs give, he comes down on the knees of them and the crown drives into the ground
    broke = stand(at=(0, -1.15, -.3), Root=(-15, 0, 4), Spine=(-7, 0, 4), Neck=(-26, -4, 14), Head=(-6, -4, 24), Jaw=(-20, 0, 0), Tail=(22, 0, 0))
    knees = dict(FL=(-.25, 1.6, .35, 74, 0), FR=(.25, 1.4, .35, 74, 0), BL=(-.45, .55, 0, 0, 0), BR=(.45, -.15, 0, 0, 0))

    def down(c, at):
        c.key(at - 12, "linear", kf=(0, 0, 0))
        c.key(at, "in", kf=(1, 0, 0))
        c.key(at, "in", **broke)
        for paw, to in knees.items():
            if paw[0] == "F":
                c.key(at, "in", **{paw: to})
                c.planted[paw] = to
        c.put("BL", at - 16, at - 4, *knees["BL"][:2], .7, 20).put("BR", at - 8, at + 8, *knees["BR"][:2], .7, 20)

    n = 270
    c = m.clip("kneel", n)
    c.key(0, **stand())
    c.key(7, "out", **stand(at=(0, -.95, .4), Root=(4, 0, 0), Spine=(6, 0, 0), Neck=(20, 0, -6), Head=(14, 0, -8), Jaw=(-28, 0, 0)))
    for paw in PAWS:
        c.key(7, **{paw: (0, 0, 0, 0, 0)})
    c.key(18, "linear", FL=(-.2, 1.1, .9, 50, 0), FR=(.2, .9, .8, 46, 0))
    down(c, 30)
    c.key(30, "in", **dict(broke, Neck=(-4, -4, 10), Head=(8, -4, 18)))
    # the neck lands after the knees, and bounces once
    c.key(40, "in", **dict(broke, Neck=(-30, -4, 15), Head=(-9, -4, 27)))
    c.key(47, "out", **dict(broke, Neck=(-23, -4, 13), Head=(-3, -4, 22)))
    c.key(56, "inout", **broke)
    for i, f in enumerate(range(92, n - 18, 36)):
        c.key(f, "inout", **dict(broke, at=(0, -1.02, -.3), Spine=(-3.5, 0, 4), Neck=(-20, -4, 12), Jaw=(-28, 0, 0)))
        c.key(f + 18, "inout", **broke)
    c.key(n, **broke, kf=(1, 0, 0))
    for paw, to in knees.items():
        c.key(n, **{paw: to})
    c.mark("finish", 40)

    # the server gives a rise 0.6 s: one heave, the head first, then the forelegs one at a time
    c = m.clip("rise", 36)
    c.key(0, **broke, kf=(1, 0, 0))
    c.key(8, "linear", kf=(1, 0, 0))
    c.key(20, "inout", kf=(0, 0, 0))
    for paw, to in knees.items():
        c.planted[paw] = to
        c.keys[paw] = [(0, "linear", to)]
    c.key(10, "out", **dict(broke, at=(0, -1.2, .1), Root=(-12, 0, 3), Neck=(4, -2, 6), Head=(4, 0, 8), Jaw=(-26, 0, 0)))
    c.key(24, "inout", **stand(at=(0, -.55, .2), Root=(3, 0, 0), Neck=(10, 0, -3), Head=(-6, 0, -4), Jaw=(-12, 0, 0)))
    c.key(36, "inout", **stand())
    c.put("FL", 6, 18, 0, 0, 1.2, 40).put("FR", 14, 27, 0, 0, 1.2, 40).put("BL", 22, 32, 0, 0, .4, 16).put("BR", 26, 36, 0, 0, .4, 16)

    def pinned(f):
        t = 2 * pi * f / 120
        got = dict(broke, Spine=(-7 + 1.8 * sin(t), 2 * sin(2 * t), 4), Neck=(-22 + 3 * sin(t + .8), -4 + 5 * sin(2 * t), 12), Head=(-2 + 3 * sin(t + .2), -4 + 4 * sin(2 * t - .5), 18),
                   Jaw=(-24 - 7 * sin(3 * t), 0, 0), Tail=(24 + 5 * sin(3 * t), 0, 0), at=(.05 * sin(2 * t), -1.15 + .04 * sin(t), -.3))
        got.update(knees, kf=(1, 0, 0))
        return got
    m.clip("pinned", 120, pinned)

    def roar(name, n, breaks):
        c = m.clip(name, n)
        c.key(0, **stand())
        if breaks:
            # phase two: he drives the old beam into the ground and wrenches until it gives
            c.key(30, "inout", **stand(at=(0, -.5, .5), Root=(3, 0, 0), Neck=(16, 18, 0), Head=(8, 14, -10), Jaw=(-12, 0, 0)))
            c.key(42, "in", **stand(at=(0, -1.0, -.5), Root=(-9, 0, 5), Spine=(-8, 8, 6), Neck=(-34, 26, 14), Head=(-10, 16, 34), Jaw=(-20, 0, 0)))
            c.key(58, **stand(at=(0, -1.0, -.5), Root=(-9, 0, 5), Spine=(-8, 8, 6), Neck=(-34, 26, 14), Head=(-10, 16, 34), Jaw=(-24, 0, 0)))
            c.key(72, "inout", **stand(at=(0, -1.05, -.1), Root=(-10, 0, -1), Spine=(-9, -6, -2), Neck=(-34, 8, 4), Head=(-12, -6, 14), Jaw=(-26, 0, 0)))
            c.key(84, "inout", **stand(at=(0, -1.1, -.5), Root=(-10, 0, 5), Spine=(-8, 10, 6), Neck=(-35, 24, 14), Head=(-10, 16, 36), Jaw=(-28, 0, 0)))
            c.key(90, "snap", **stand(at=(0, -.95, .1), Root=(4, 0, -6), Spine=(8, -12, -8), Neck=(24, -22, -14), Head=(14, -18, -30), Jaw=(-36, 0, 0), Tail=(24, 0, 0)))
            c.mark("shed", 87)
            c.key(120, "inout", **stand(Neck=(10, -6, -5), Head=(4, -4, -12), Jaw=(-10, 0, 0)))
            up = 140
        else:
            c.key(26, "inout", **stand(at=(0, -.5, .1), Root=(-4, 0, 0), Neck=(-22, 0, 0), Head=(-10, 0, 0), Jaw=(-6, 0, 0)))
            up = 62
        c.key(up, "out", **stand(at=(0, -.65, -.2), Root=(3, 0, 0), Spine=(5, 0, 0), Neck=(20, 0, 0), Head=(22, 0, 0), Jaw=(-32, 0, 0), Tail=(16, 0, 0)))
        for i, f in enumerate(range(up + 6, n - 36, 6)):
            s = 1 if i % 2 else -1
            c.key(f, "inout", **stand(at=(0, -.65, -.2), Root=(3, 0, 0), Spine=(5, 0, 0), Neck=(20, 2.5 * s, 0), Head=(22, 2 * s, 2 * s), Jaw=(-34 - 2 * s, 0, 0), Tail=(16, 0, 0)))
        c.key(n - 18, "inout", **stand(Neck=(-8, 0, 0), Head=(-2, 0, 0), Jaw=(-4, 0, 0)))
        c.key(n, "inout", **stand())
        c.put("FL", 8, 30, -.6, -.6, .9).put("FR", 16, 38, .6, -.2, .9).home(n - 46, 18, gap=8)
    roar("roar", 156, False)
    roar("roar2", 186, True)

    for name, n in (("death", 132), ("death_full", 300)):
        slow = n / 300 if name == "death_full" else .55
        k = (lambda f: round(f)) if name == "death_full" else (lambda f: round(f * n / 300))
        c = m.clip(name, n)
        c.key(0, **stand())
        c.key(k(24), "out", **stand(at=(0, -.95, .3), Root=(4, 0, 0), Spine=(8, 0, -3), Neck=(24, 6, -6), Head=(20, 4, -8), Jaw=(-36, 0, 0), Tail=(20, 0, 0)))
        c.key(k(54), **stand(at=(0, -.95, .3), Root=(3, 0, 0), Spine=(7, 0, -3), Neck=(20, 4, -6), Head=(18, 3, -8), Jaw=(-28, 0, 0)))
        # he stays on his feet longer than he should
        c.key(k(100), "inout", **stand(at=(-.3, -.9, .2), Root=(-3, 0, 5), Spine=(-4, -4, 5), Neck=(-12, -8, 4), Head=(-8, -10, 8), Jaw=(-10, 0, 0)))
        for paw in PAWS:
            c.key(0, **{paw: (0, 0, 0, 0, 0)})
        c.key(k(100), "linear", FL=(0, 0, 0, 0, 0), FR=(0, 0, 0, 0, 0))
        c.key(k(120), "linear", FL=(-.2, 1.1, .9, 50, 0), FR=(.2, .9, .8, 46, 0))
        down(c, k(138))
        c.key(k(180), "inout", **dict(broke, Neck=(-18, -4, 10), Head=(0, -4, 16)))
        # then the hind quarters go, and the weight rolls onto the side of the broken antler
        flat = stand(at=(-.6, -3.4, -.3), Root=(-4, 0, 62), Spine=(-3, 0, 8), Neck=(-20, -8, -4), Head=(-8, -8, -6), Jaw=(-18, 0, 0), Tail=(10, 0, 0))
        c.key(k(186), "linear", kf=(1, 0, 0), rf=(0, 0, 0), rb=(0, 0, 0))
        for paw in ("BL", "BR"):
            c.key(k(192), "linear", **{paw: (knees[paw][0], knees[paw][1], 1.1, 24, 0)})
        c.key(k(214), "inout", kf=(0, 0, 0), rf=(1, 0, 0), rb=(1, 0, 0))
        c.key(k(228), "in", **dict(flat, Neck=(-8, -6, 4)))
        for paw, to in (("FR", (.6, 1.6, 1.3, 70, 0)), ("FL", (-.9, 1.5, .2, 74, 0)), ("BR", (1.0, -.7, .9, 40, 0)), ("BL", (-.9, -1.1, 0, 30, 0))):
            c.key(k(228), "in", **{paw: to})
            c.key(n, **{paw: to})
        c.key(k(244), "linear", **flat)
        c.key(k(258), "out", **dict(flat, Neck=(-16, -8, -2), Head=(-4, -8, -2)))
        c.key(k(276), "inout", **flat)
        c.key(n, **dict(flat, Jaw=(-6, 0, 0)))
        c.mark("fall", k(228))


def attacks(m):
    def start(name):
        a = ATTACKS[name]
        n = round(a["duration"] * 60)
        c = m.clip("attack_" + name, n)
        c.bounds = a.get("bounds", [])
        beats(c, a)
        c.key(0, **stand())
        return c, n, lambda t: round(t * 60)

    def warped(*knots):
        def F(t):
            for (a, b), (c_, d) in zip(knots, knots[1:]):
                if t <= c_:
                    return round((b + (d - b) * (t - a) / (c_ - a)) * 60)
            return round((t - knots[-1][0] + knots[-1][1]) * 60)
        return F

    # the roll is not mirrored to his right and behind, then the whole neck throws it across to his left
    # the roll is not mirrored: it is always the long left beam that has to stay down by the grass
    def cocked(side, k=1.0):
        return stand(at=(.45 * side * k, -.95, .55), Root=(-5, -9 * side * k, 3), Spine=(-6, -13 * side * k, 4), Neck=(-27, -30 * side * k, 11),
                     Head=(-7, -20 * side * k, 28), Jaw=(-9, 0, 0), Tail=(10, 12 * side, 0))

    def across(side, k=1.0):
        return stand(at=(-.45 * side, -1.0, -.75), Root=(-6, 12 * side * k, 2), Spine=(-7, 17 * side * k, 3), Neck=(-28, 38 * side * k, 8),
                     Head=(-7, 28 * side * k, 22), Jaw=(-18, 0, 0), Tail=(14, -18 * side, 0))

    c, n, F = start("sweep")
    c.key(F(.12), "inout", **stand(at=(0, -.3, -.1), Neck=(6, 5, 0), Head=(3, 4, 0)))
    c.key(F(.55), "inout", **cocked(1))
    c.key(F(.80), "linear", **cocked(1, 1.12))
    c.key(F(.90), "linear", **across(1, .08))
    c.key(F(1.02), "out", **across(1, 1.25))
    c.key(F(1.35), "inout", **across(1, 1.12))
    c.key(F(2.05), "inout", **stand(at=(0, -.45, 0), Neck=(-10, 4, 0), Head=(-2, 3, -3)))
    c.key(n, "inout", **stand())
    c.put("FR", F(.14), F(.44), .75, -.3, .9).put("BL", F(.30), F(.58), -.45, .5, .6)
    c.put("FL", F(.66), F(.86), -1.1, -1.25, 1.0, 40).home(F(1.65), 20, gap=6)

    # a swing he starts and does not finish, then the true one from the other side
    c, n, _ = start("feint")
    F = warped((0, 0), (.45, .38), (.58, .50), (.70, .60), (1.04, .90), (1.18, 1.00), (1.28, 1.10), (2.70, 2.52))
    c.key(F(.45), "inout", **cocked(1, .9))
    c.key(F(.58), "in", **across(1, .1))
    # checked: the head stops in front, hangs, and goes back the other way
    c.key(F(.70), "out", **stand(at=(-.2, -.9, -.2), Root=(-5, 3, 0), Spine=(-6, 5, 0), Neck=(-24, 12, 0), Head=(-6, 8, 4), Jaw=(-6, 0, 0)))
    c.key(F(1.04), "inout", **cocked(-1))
    c.key(F(1.18), "linear", **cocked(-1, 1.12))
    c.key(F(1.28), "linear", **across(-1, .08))
    c.key(F(1.40), "out", **across(-1, 1.25))
    c.key(F(1.72), "inout", **across(-1, 1.12))
    c.key(F(2.40), "inout", **stand(at=(0, -.45, 0), Neck=(-10, -4, 0), Head=(-2, -3, 3)))
    c.key(n, "inout", **stand())
    c.put("FR", F(.14), F(.40), .7, -.4, .9).put("FL", F(.74), F(1.00), -.75, -.3, .9).put("FR", F(1.04), F(1.24), 1.1, -1.25, 1.0, 40).home(F(2.0), 20, gap=6)

    # up, and it stays up: the longest wait he gives. Two blows, the second half a rise later
    c, n, _ = start("rear")
    F = warped((0, 0), (.28, .22), (.70, .55), (1.35, 1.00), (1.45, 1.10), (2.10, 1.75), (3.30, 2.95))
    tuck = dict(FL=(-.1, 1.1, 2.4, 80, 0), FR=(.1, .5, 3.0, 66, 0))
    high = stand(at=(0, -.75, 1.0), Root=(34, 0, 0), Spine=(6, 0, 0), Neck=(-14, 0, 0), Head=(-24, 0, 0), Jaw=(-20, 0, 0), Tail=(22, 0, 0))
    hit = stand(at=(0, -1.0, -1.2), Root=(-9, 0, 0), Spine=(-5, 0, 0), Neck=(-20, 0, 0), Head=(-4, 0, 0), Jaw=(-14, 0, 0), Tail=(-6, 0, 0))
    half = stand(at=(0, -.8, .2), Root=(17, 0, 0), Spine=(3, 0, 0), Neck=(-9, 0, 0), Head=(-12, 0, 0), Jaw=(-16, 0, 0), Tail=(14, 0, 0))
    c.key(F(.28), "inout", **stand(at=(0, -1.0, .6), Root=(-3, 0, 0), Spine=(-3, 0, 0), Neck=(-16, 0, 0), Head=(-4, 0, 0)))
    c.put("BL", F(.02), F(.24), -.3, -1.0, .8).put("BR", F(.20), F(.44), .3, -1.2, .8)
    c.key(F(.28), **{"FL": (0, 0, 0, 0, 0), "FR": (0, 0, 0, 0, 0)}, rf=(0, 0, 0))
    c.key(F(.42), "linear", FL=(0, 0, .9, 40, 0), FR=(0, 0, .9, 40, 0))
    c.key(F(.50), "inout", rf=(1, 0, 0))
    c.key(F(.70), "inout", **high, **tuck)
    c.key(F(1.35), "linear", **dict(high, Root=(39, 0, 0), Neck=(-18, 0, 0), Head=(-28, 0, 0)), FL=(-.1, .7, 3.0, 70, 0), FR=(.1, 1.0, 2.5, 82, 0), rf=(1, 0, 0))
    land = dict(FL=(-.25, -1.9, 0, 0, 0), FR=(.25, -1.6, 0, 0, 0))
    c.key(F(1.40), "linear", rf=(1, 0, 0), **{k: (v[0], v[1], .9, 20, 0) for k, v in land.items()})
    c.key(F(1.42), "linear", **hit, rf=(0, 0, 0), **{k: (v[0], v[1], .5, 12, 0) for k, v in land.items()})
    c.key(F(1.45), "in", **hit, **land, rf=(0, 0, 0))
    c.key(F(1.58), **hit, **land, rf=(0, 0, 0))
    c.key(F(1.68), "out", **{k: (v[0], v[1], 1.0, 40, 0) for k, v in land.items()})
    c.key(F(1.78), "inout", rf=(1, 0, 0))
    c.key(F(1.90), "inout", **half, FL=(-.15, .5, 2.2, 74, 0), FR=(.15, .4, 2.4, 70, 0))
    c.key(F(2.00), "linear", rf=(1, 0, 0))
    land = dict(FL=(-.45, -2.2, 0, 0, 0), FR=(.45, -2.3, 0, 0, 0))
    c.key(F(2.05), "linear", rf=(1, 0, 0), **{k: (v[0], v[1], .9, 20, 0) for k, v in land.items()})
    c.key(F(2.07), "linear", **dict(hit, at=(0, -1.15, -1.3)), rf=(0, 0, 0), **{k: (v[0], v[1], .5, 12, 0) for k, v in land.items()})
    c.key(F(2.10), "in", **dict(hit, at=(0, -1.15, -1.3)), **land, rf=(0, 0, 0))
    c.key(F(2.45), "out", **dict(hit, at=(0, -1.0, -1.2), Neck=(-26, 0, 0)), **land, rf=(0, 0, 0))
    c.planted["FL"], c.planted["FR"] = land["FL"], land["FR"]
    c.key(F(2.95), "inout", **stand(at=(0, -.4, -.3), Neck=(-6, 0, 0)))
    c.key(n, "inout", **stand())
    c.home(F(2.42), 18, order=("FL", "BR", "FR", "BL"), gap=6)

    # he looks back over his shoulder, drops his weight forward and lets both hinds fly
    c, n, F = start("kick")
    look_ = stand(at=(-.2, -.6, -.7), Root=(-4, 0, 0), Spine=(-3, -8, 0), Neck=(-4, -46, -4), Head=(-8, -40, -8), Tail=(-10, 0, 0), Jaw=(-4, 0, 0))
    c.key(F(.32), "inout", **look_)
    c.put("FL", F(.06), F(.30), -.3, -.5, .7).put("FR", F(.16), F(.40), .3, -.3, .7)
    c.key(F(.55), "inout", **dict(look_, at=(-.1, -1.05, -1.0), Root=(-9, 0, 0), Neck=(-20, -34, -4)))
    c.put("BL", F(.20), F(.38), -.1, -1.1, .8, 24).put("BR", F(.34), F(.52), .1, -.9, .8, 24)
    c.key(F(.54), "linear", rb=(0, 0, 0), BL=c.planted["BL"], BR=c.planted["BR"])
    out_ = stand(at=(0, -.9, -1.0), Root=(-25, 0, 0), Spine=(-2, 0, 0), Neck=(-10, -16, 0), Head=(-6, -10, 0), Jaw=(-20, 0, 0), Tail=(30, 0, 0))
    c.key(F(.57), "linear", BL=(-.1, -1.0, .8, 30, 0), BR=(.1, -.8, .8, 30, 0), rb=(0, 0, 0))
    c.key(F(.61), "linear", rb=(1, 0, 0))
    c.key(F(.63), "out", **out_, BL=(-.2, 4.0, 3.2, 55, 0), BR=(.2, 4.2, 3.5, 55, 0), rb=(1, 0, 0))
    c.key(F(.76), "out", **dict(out_, Root=(-28, 0, 0)), BL=(-.25, 4.3, 3.6, 60, 0), BR=(.25, 4.4, 3.9, 60, 0))
    c.key(F(.92), "linear", rb=(1, 0, 0))
    c.key(F(1.00), "linear", BL=(-.2, .4, 1.1, 30, 0), BR=(.2, .5, 1.1, 30, 0), rb=(0, 0, 0))
    c.key(F(1.06), "in", BL=(-.2, .4, 0, 0, 0), BR=(.2, .5, 0, 0, 0))
    c.planted["BL"], c.planted["BR"] = (-.2, .4, 0, 0, 0), (.2, .5, 0, 0, 0)
    c.key(F(1.06), "out", **stand(at=(0, -.9, -.5), Root=(-2, 0, 0), Neck=(-14, -6, 0)))
    c.key(F(1.50), "inout", **stand(at=(0, -.4, -.1), Neck=(-4, 0, 0)))
    c.key(n, "inout", **stand())
    c.home(F(1.14), 18, gap=7)

    # the crown is set into the earth, and twice he drives it deeper
    c, n, F = start("roots")
    low = stand(at=(0, -1.6, -.4), Root=(-11, 0, 0), Spine=(-9, 0, 0), Neck=(-33, 0, 8), Head=(-13, 0, 20), Jaw=(-8, 0, 0), Tail=(14, 0, 0))
    c.key(F(.45), "inout", **stand(at=(0, -.3, .3), Root=(3, 0, 0), Neck=(17, 0, 0), Head=(10, 0, 0), Jaw=(-16, 0, 0)))
    c.key(F(.95), "in", **low)
    c.key(F(1.10), "in", **dict(low, at=(0, -1.95, -.7), Neck=(-37, 0, 10), Head=(-16, 0, 26), Jaw=(-22, 0, 0)))
    c.key(F(1.45), "out", **dict(low, at=(0, -1.55, -.3), Neck=(-30, 6, 4), Head=(-10, 6, 12)))
    c.key(F(1.70), **dict(low, at=(0, -1.45, -.2), Neck=(-27, 2, 3), Head=(-9, 2, 10)))
    c.key(F(1.80), "in", **dict(low, at=(0, -2.0, -.7), Neck=(-37, -6, -6), Head=(-16, -6, -20), Jaw=(-24, 0, 0)))
    c.key(F(2.20), "out", **dict(low, at=(0, -1.8, -.6), Neck=(-35, -5, -4), Head=(-14, -5, -14)))
    c.key(F(2.70), "inout", **stand(at=(0, -.6, 0), Neck=(2, 0, 0), Head=(2, 0, 0)))
    c.key(n, "inout", **stand())
    c.put("FL", F(.30), F(.62), -1.0, -1.2, 1.1, 40).put("FR", F(.50), F(.82), 1.0, -.7, 1.1, 40).home(F(2.35), 20, gap=8)

    # charge: twice he paws, then everything goes at once
    def gallop(p):
        g = cos(2 * pi * (p - .85))
        return dict(at=(0, -1.2 + .45 * cos(4 * pi * (p - .42)) + .1 * g, 0), Root=(6 * g - 2, 0, 2 * sin(2 * pi * p)), Spine=(-9 * g, 0, -2 * sin(2 * pi * p)),
                    Neck=(-27 + 7 * g, 0, 2 * sin(2 * pi * p)), Head=(-6 - 4 * g, 0, 6), Jaw=(-12, 0, 0), Tail=(-34 + 10 * g, 0, 0))

    ready = stand(at=(0, -1.15, .9), Root=(-4, 0, 0), Spine=(-6, 0, 0), Neck=(-29, 0, 0), Head=(-8, 0, 6), Jaw=(-10, 0, 0), Tail=(-30, 0, 0))

    def scrapes(c, starts):
        c.put("FL", 8, 24, -.6, -.3, .7)
        for a, long in starts:
            c.key(a, "linear", FR=c.planted["FR"])
            c.key(a + long * .30, "out", FR=(.1, -1.3, 1.5, 34, 0))
            c.key(a + long * .46, "in", FR=(.1, -1.5, 0, 10, 0))
            c.key(a + long * .50, "linear", FR=(.1, -1.5, 0, 0, 0))
            # the drag: the hoof is meant to slide here
            c.key(a + long * .78, "linear", FR=(.15, .5, 0, 26, 0))
            c.key(a + long, "out", FR=(.15, .1, 0, 0, 0))
            c.planted["FR"] = (.15, .1, 0, 0, 0)
            c.scrape.append((a + long * .5, a + long))

    def run_into(c, F, first, last, far, from_, stop, down_at):
        """A gallop between two frames covering far studs. Footfalls are places on the ground that the server carries him
        past; stop: where each hoof braces, body frame, at down_at."""
        length = (last - first) / 60
        strides = max(1, round(far / 16.0))
        stride, period, duty = far / strides, (last - first) / strides, .20
        gone = lambda f: far * min(max((f - first) / (last - first), 0), 1)
        offset = {"BL": .02, "BR": .14, "FL": .45, "FR": .57}
        for i, (paw, at) in enumerate(offset.items()):
            front = -.4 if paw[0] == "B" else -.1
            start = from_[paw]
            # (lift off, set down, place on the ground)
            swings, free = [], first + i * 2
            for k in range(strides):
                td = first + (k + at) * period
                lo = td + duty * period
                if lo > last:
                    break
                td = max(td, free + 8)
                swings.append((free, td, start[0], front - stride * duty / 2 - gone(td)))
                free = max(lo, td + 2)
            swings.append((min(free, down_at - 10), down_at - (3 - i) * 2, stop[paw][0], stop[paw][1] - far))
            keys = []
            was = (start[0], start[1])
            for lo, td, x, z in swings:
                lo, td = round(lo), round(td)
                for f in range(keys[-1][0] + 1 if keys else first, td + 1):
                    u = min(max((f - lo) / max(td - lo, 1), 0), 1)
                    w = u * u * (3 - 2 * u)
                    high = sin(pi * u) ** .8 if 0 < u < 1 else 0
                    keys.append((f, "linear", (was[0] + (x - was[0]) * w, was[1] + (z - was[1]) * w + gone(f), (2.2 if paw[0] == "F" else 1.6) * high,
                                                (70 if paw[0] == "F" else 45) * high, 0)))
                was = (x, z)
            c.keys[paw] = sorted([k for k in c.keys[paw] if k[0] < first or k[0] > down_at] + keys, key=lambda k: k[0])
            c.planted[paw] = stop[paw]
        channels = {}
        for f in range(first, last + 1):
            g = gallop((f - first) / period)
            w = min(1, (f - first) / 10)
            for name_ in ("at", "Root", "Spine", "Neck", "Head", "Jaw", "Tail"):
                channels.setdefault(name_, []).append((f, "linear", lerp(from_.get(name_, (0, 0, 0)), g[name_], w)))
        for name_, keys in channels.items():
            c.keys[name_] = sorted([k for k in c.keys.get(name_, []) if not first <= k[0] <= last] + keys, key=lambda k: k[0])

    braced = dict(FL=(-.6, -2.0, 0, 0, 0), FR=(.6, -1.6, 0, 0, 0), BL=(-.4, -1.1, 0, 0, 0), BR=(.4, -1.5, 0, 0, 0))

    def skid(c, F, at, dir_=1):
        """Out of the gallop: the hinds come under, the forelegs brace, the crown swings on."""
        c.key(at, "out", **stand(at=(0, -1.35, .5), Root=(8, 7 * dir_, 4 * dir_), Spine=(-4, 12 * dir_, 4 * dir_), Neck=(-6, 20 * dir_, 6 * dir_),
                                 Head=(4, 16 * dir_, 10 * dir_), Jaw=(-18, 0, 0), Tail=(20, 0, 0)))

    c, n, F = start("charge")
    c.scrape = []
    c.key(F(.16), "out", **stand(at=(0, -.3, -.2), Neck=(9, 0, 0), Head=(6, 0, 0)))
    c.key(F(.45), "inout", **ready)
    c.key(F(1.00), "linear", **dict(ready, at=(0, -1.25, 1.1), Neck=(-30, 0, 0)))
    scrapes(c, ((F(.30), F(.34)), (F(.66), F(.30))))
    c.key(F(1.00), "linear", FL=c.planted["FL"], FR=c.planted["FR"], BL=(0, 0, 0, 0, 0), BR=(0, 0, 0, 0, 0))
    run_into(c, F, F(1.00), F(2.40), 48.0, dict(ready, FL=c.planted["FL"], FR=c.planted["FR"], BL=(0, 0), BR=(0, 0)), braced, F(2.58))
    skid(c, F, F(2.58))
    c.key(F(2.85), "inout", **stand(at=(0, -.8, .3), Spine=(-3, 8, 0), Neck=(-16, 12, 4), Head=(-4, 8, 8), Jaw=(-22, 0, 0)))
    c.key(F(3.10), "inout", **stand(at=(0, -.5, .1), Spine=(2, 2, 0), Neck=(-10, 4, 0), Head=(0, 2, 2), Jaw=(-12, 0, 0)))
    c.key(n, "inout", **stand())
    c.home(F(2.72), 20, order=("FL", "BR", "FR", "BL"), gap=9)

    c, n, F = start("charge_turn")
    c.scrape = []
    c.key(F(.40), "inout", **ready)
    c.key(F(.90), "linear", **dict(ready, at=(0, -1.25, 1.1)))
    scrapes(c, ((F(.28), F(.52)),))
    c.key(F(.90), "linear", FL=c.planted["FL"], FR=c.planted["FR"], BL=(0, 0, 0, 0, 0), BR=(0, 0, 0, 0, 0))
    run_into(c, F, F(.90), F(1.90), 40.0, dict(ready, FL=c.planted["FL"], FR=c.planted["FR"], BL=(0, 0), BR=(0, 0)), braced, F(2.05))
    skid(c, F, F(2.05))
    # he rears half up on the hinds to bring the forequarters round, the server turns him under it
    c.key(F(2.05), "linear", rf=(0, 0, 0))
    c.key(F(2.20), "inout", rf=(1, 0, 0))
    pivot = stand(at=(0, -1.0, .9), Root=(24, 24, 6), Spine=(4, 18, 4), Neck=(-12, 34, 8), Head=(-10, 26, 14), Jaw=(-24, 0, 0), Tail=(20, 0, 0))
    c.key(F(2.38), "inout", **pivot, FL=(-.2, .8, 2.2, 70, 0), FR=(.2, .3, 2.7, 62, 0))
    c.bounds = [(2.36, 2.68, 0)]
    c.key(F(2.52), "linear", rf=(1, 0, 0))
    c.key(F(2.64), "linear", FL=(-.6, -.4, 1.0, 20, 0), FR=(.5, .1, 1.0, 20, 0), rf=(0, 0, 0))
    c.key(F(2.70), "in", **ready, FL=(-.6, -.4, 0, 0, 0), FR=(.5, .1, 0, 0, 0), rf=(0, 0, 0))
    c.planted["FL"], c.planted["FR"] = (-.6, -.4, 0, 0, 0), (.5, .1, 0, 0, 0)
    c.key(F(2.80), "linear", **ready)
    c.put("BL", F(2.20), F(2.55), -.3, -.2, .9).put("BR", F(2.45), F(2.76), .3, 0, .9)
    c.key(F(2.80), "linear", FL=c.planted["FL"], FR=c.planted["FR"], BL=c.planted["BL"], BR=c.planted["BR"])
    run_into(c, F, F(2.80), F(3.80), 40.0, dict(ready, FL=c.planted["FL"], FR=c.planted["FR"], BL=c.planted["BL"], BR=c.planted["BR"]), braced, F(3.98))
    skid(c, F, F(3.98), -1)
    c.key(F(4.30), "inout", **stand(at=(0, -.8, .3), Spine=(-3, -8, 0), Neck=(-16, -12, -4), Head=(-4, -8, -8), Jaw=(-22, 0, 0)))
    c.key(n, "inout", **stand())
    c.home(F(4.10), 20, order=("FL", "BR", "FR", "BL"), gap=9)

    # leap: he sinks until the belly brushes the ground, and the hill comes down on you
    def hold(c, paw, first, last, at, far):
        """A standing hoof while the server carries him: it goes back under him as fast as he goes."""
        a = ATTACKS["leap"]["travel"]
        for f in range(first, last + 1):
            u = min(max((f / 60 - a[0]) / (a[1] - a[0]), 0), 1)
            c.key(f, "linear", **{paw: (at[0], at[1] + a[2] * u * u * (3 - 2 * u) - far, 0, at[3], at[4])})

    c, n, F = start("leap")
    # nose to the sky: the charge warns with the head down, this one with the head up
    crouch = stand(at=(0, -1.9, .8), Root=(7, 0, 0), Spine=(-4, 0, 0), Neck=(14, 0, 0), Head=(16, 0, 0), Jaw=(-20, 0, 0), Tail=(25, 0, 0))
    c.key(F(.55), "inout", **crouch)
    c.key(F(.85), "linear", **dict(crouch, at=(0, -2.1, 1.0), Neck=(17, 0, 0), Head=(18, 0, 0)))
    c.put("BL", F(.14), F(.40), -.35, -.9, .7).put("BR", F(.28), F(.54), .35, -1.0, .7).put("FL", F(.40), F(.66), -.6, -.3, .7).put("FR", F(.48), F(.74), .6, -.4, .7)
    c.key(F(.85), "linear", FL=c.planted["FL"], FR=c.planted["FR"], BL=c.planted["BL"], BR=c.planted["BR"], rf=(0, 0, 0), rb=(0, 0, 0))
    # off the hinds, the forelegs folded
    c.key(F(.95), "out", **stand(at=(0, -.3, -.4), Root=(27, 0, 0), Neck=(2, 0, 0), Head=(-8, 0, 0), Jaw=(-24, 0, 0), Tail=(10, 0, 0)),
          FL=(-.2, .5, 2.6, 75, 0), FR=(.2, .2, 3.0, 70, 0))
    c.key(F(.88), "linear", FL=(c.planted["FL"][0], c.planted["FL"][1], .8, 30, 0), FR=(c.planted["FR"][0], c.planted["FR"][1], .8, 30, 0), rf=(0, 0, 0))
    c.key(F(.95), "linear", rf=(1, 0, 0))
    hold(c, "BL", F(.85), F(.91), c.planted["BL"], 0)
    hold(c, "BR", F(.85), F(.91), c.planted["BR"], 0)
    c.key(F(.98), "linear", rb=(0, 0, 0), BL=(-.3, 1.2, 1.0, 55, 0), BR=(.3, 1.4, 1.0, 55, 0))
    c.key(F(1.06), "linear", rb=(1, 0, 0))
    c.key(F(1.20), "out", **stand(at=(0, 4.2, 0), Root=(7, 0, 0), Neck=(-4, 0, 0), Head=(-10, 0, 0), Jaw=(-30, 0, 0), Tail=(16, 0, 0)),
          FL=(-.2, -.6, 1.8, 40, 0), FR=(.2, -.3, 2.2, 45, 0), BL=(-.3, 1.0, 2.0, 55, 0), BR=(.3, 1.2, 2.2, 55, 0))
    c.key(F(1.42), "in", **stand(at=(0, 2.0, -.6), Root=(-15, 0, 0), Neck=(-18, 0, 0), Head=(-2, 0, 0), Jaw=(-26, 0, 0), Tail=(20, 0, 0)),
          FL=(-.4, -2.0, .4, 8, 0), FR=(.4, -1.8, .7, 10, 0), BL=(-.4, -.4, 2.6, 60, 0), BR=(.4, -.3, 2.8, 60, 0))
    c.key(F(1.42), "linear", rf=(1, 0, 0))
    fl, fr = (-.55, -1.7, 0, 0, 0), (.55, -1.5, 0, 0, 0)
    c.key(F(1.49), "linear", rf=(0, 0, 0), FL=(fl[0], fl[1], .8, 8, 0), FR=(fr[0], fr[1], .8, 8, 0))
    hold(c, "FL", F(1.53), F(1.56), fl, 46)
    hold(c, "FR", F(1.53), F(1.56), fr, 46)
    impact = stand(at=(0, -1.9, -.9), Root=(-9, 0, 0), Spine=(-8, 0, 0), Neck=(-30, 0, 8), Head=(-8, 0, 18), Jaw=(-34, 0, 0), Tail=(30, 0, 0))
    c.key(F(1.55), "linear", **impact)
    c.key(F(1.60), "linear", rb=(1, 0, 0))
    bl, br = (-.5, -.3, 0, 0, 0), (.5, -.2, 0, 0, 0)
    c.key(F(1.64), "linear", rb=(0, 0, 0), BL=(bl[0], bl[1], 1.0, 30, 0), BR=(br[0], br[1], 1.0, 30, 0))
    c.key(F(1.70), "in", BL=bl, BR=br)
    c.planted.update(FL=fl, FR=fr, BL=bl, BR=br)
    c.key(F(1.76), "out", **dict(impact, at=(0, -2.2, -.9), Neck=(-33, 0, 9)))
    c.key(F(2.35), "inout", **dict(impact, at=(0, -1.5, -.7), Neck=(-20, 6, 3), Head=(-6, 6, 8), Jaw=(-18, 0, 0)))
    c.key(F(2.80), "inout", **stand(at=(0, -.6, -.2), Neck=(0, 0, 0)))
    c.key(n, "inout", **stand())
    c.home(F(2.40), 20, order=("FR", "BL", "FL", "BR"), gap=8)
    c.mark("lift", F(.95))

    # phase two, one antler: short and ugly, right to left and back again
    c, n, F = start("thrash")
    c.key(F(.45), "inout", **cocked(1, .9))
    c.key(F(.62), "linear", **cocked(1, 1.05))
    c.key(F(.72), "linear", **across(1, .08))
    c.key(F(.84), "out", **across(1, 1.2))
    c.key(F(1.20), "inout", **across(1, 1.05))
    c.key(F(1.45), "inout", **across(1, 1.25))
    c.key(F(1.55), "in", **across(1, -.1))
    c.key(F(1.68), "out", **across(-1, 1.15))
    c.key(F(2.05), "inout", **across(-1, 1.0))
    c.key(F(2.60), "inout", **stand(at=(0, -.45, 0), Neck=(-10, -4, 0), Head=(-2, -3, 3)))
    c.key(n, "inout", **stand())
    c.put("FR", F(.08), F(.34), .7, -.4, .9).put("FL", F(.48), F(.70), -1.0, -1.2, 1.0, 40).put("FR", F(1.22), F(1.50), 1.0, -1.3, 1.0, 40).home(F(2.20), 18, gap=6)


def make(joints):
    m = King("antler_king", joints, SPRINGS, 9.0, 12.0)
    gaits(m)
    waking(m)
    hurts(m)
    attacks(m)
    for c in m.clips:
        for name in c.keys:
            c.keys[name].sort(key=lambda k: k[0])
    return m, m.clips


def build():
    """For clip_strip.py: the rig card, the skeleton and the clips as the game stores them."""
    import json

    import king
    with open(king.RIG) as f:
        card = json.load(f)
    skeleton, _, out = king.build()
    return card, skeleton, out
