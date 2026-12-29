"""Briar Spitter. spit: the stem draws back into a deep S and the bud swells open round the seed, then it cracks like a
whip. lash: it winds itself up low, both vines wrapped round the helm, and spins once with them stretched out."""
import json
import os
from math import cos, pi, sin

import home
import skeleton as S
from loose import Clip as Loose, flat, swing
from fourleg import axes
from skeleton import CF, R

SPRINGS = (("Stem1", ("Root",), 3.6, 0.22, 0.10, 7), ("Head", ("Root", "Stem1", "Stem2"), 3.0, 0.20, 0.25, 14),
           ("RightVine2", ("Root", "RightVine1"), 2.6, 0.20, 0.5, 20), ("LeftVine2", ("Root", "LeftVine1"), 2.6, 0.20, 0.5, 20),
           ("RightVine3", ("Root", "RightVine1", "RightVine2"), 3.2, 0.18, 0.7, 28), ("LeftVine3", ("Root", "LeftVine1", "LeftVine2"), 3.2, 0.18, 0.7, 28))
FEET = ("F1", "F2", "F3", "F4")


def mouth(o, top=1.0):
    """How far the petals stand open, in degrees."""
    return dict(Petal1=(o * top, 0, 0), Petal2=(0, o, 0), Petal3=(-o, 0, 0), Petal4=(0, -o, 0))


def vines(one, two=(0, 0, 0), three=(0, 0, 0), left=None):
    """(up, forward, twist) of the three pieces, both sides alike unless left is given."""
    r, l = (one, two, three), left or (one, two, three)
    out = {}
    for i in range(3):
        u, f, a = r[i]
        out[f"RightVine{i + 1}"] = (a, f, u)
        u, f, a = l[i]
        out[f"LeftVine{i + 1}"] = (a, -f, -u)
    return out


def make(joints):
    skeleton = S.Skeleton(joints)
    with open(os.path.join(S.HERE, "work", "spitter.points.json")) as f:
        points = json.load(f)
    tips = {}
    for i in range(1, 5):
        low = [q for q in points[f"Shin{i}"] if q[1] < .12]
        tips[i] = tuple(sum(q[k] for q in low) / len(low) for k in range(3))
    clips = []

    class Clip(Loose):
        def frames(self):
            out = super().frames()
            for f, frame in enumerate(out):
                body = skeleton.pose(frame)["Body"]
                ride = self.value("ride", f)[0]
                for i in range(1, 5):
                    x, z, lift = self.value(f"F{i}", f)
                    pivot, knee, tip = skeleton.pivot[f"Leg{i}"], skeleton.pivot[f"Shin{i}"], tips[i]
                    goal = (tip[0] + x, tip[1] + lift, tip[2] + z)
                    if ride > 0:
                        goal = R.add(R.mul(goal, 1 - ride), R.mul(body.point(goal), ride))
                        goal = (goal[0], max(goal[1], tip[1]), goal[2])
                    start = body.point(pivot)
                    l1, l2 = R.size(R.sub(knee, pivot)), R.size(R.sub(tip, knee))
                    line = R.sub(goal, start)
                    far = max(min(R.size(line), (l1 + l2) * .995), abs(l1 - l2) + .03)
                    rest = R.sub(tip, pivot)
                    bend = R.sub(R.sub(knee, pivot), R.mul(rest, R.dot(R.sub(knee, pivot), rest) / R.dot(rest, rest)))
                    hint, along = body.turn(bend), R.unit(line)
                    side = R.unit(R.sub(hint, R.mul(along, R.dot(hint, along))))
                    d = (l1 * l1 - l2 * l2 + far * far) / (2 * far)
                    h = max(l1 * l1 - d * d, 0) ** .5
                    mid = R.add(start, R.add(R.mul(along, d), R.mul(side, h)))
                    end = R.add(start, R.mul(along, far))
                    w1 = axes(R.sub(mid, start), side) * axes(R.sub(knee, pivot), bend).inv()
                    w2 = axes(R.sub(end, mid), side) * axes(R.sub(tip, knee), bend).inv()
                    frame[f"Leg{i}"] = body.rot().inv() * w1
                    frame[f"Shin{i}"] = w1.inv() * w2
            loop = S.loops(self.name)
            for joint, parts in (*((f"Leg{i}", (f"Leg{i}", f"Shin{i}")) for i in range(1, 5)), ("Stem1", ("Stem1", "Stem2")), ("Stem2", ("Stem2", "Head")), *((p, (p,)) for p in ("Head", "Petal1", "Petal2", "Petal3", "Petal4")),
                                  *((f"{s}Vine{i}", tuple(f"{s}Vine{n}" for n in range(i, min(i + 2, 4)))) for i in (1, 2, 3) for s in ("Left", "Right"))):
                S.prop(skeleton, points, out, joint, parts, most=2.4 if "Vine" in joint else 1.2, loop=loop)
            if loop:
                out[-1] = dict(out[0])
            return out

    def lowest(frame):
        pose = skeleton.pose(frame)
        # the helm lies on the ground, stem, bud and vines are bent up from it afterwards
        return min(pose["Body"].point(q)[1] for q in points["Body"]) - .05

    def new(name, length, fn=None):
        c = Clip(name, length, SPRINGS, (0, 1.6, 0))
        c.fn, c.lowest, c.other = fn, lowest, FEET + ("ride",)
        clips.append(c)
        return c

    base = dict(at=(0, 0, 0), size=(1, 1, 1), spin=(0, 0, 0), ride=(0, 0, 0), Root=(0, 0, 0), Stem1=(0, 0, 0), Stem2=(0, 0, 0), Head=(0, 0, 0), **mouth(9), **vines((0, 0, 0)), F1=(0, 0, 0), F2=(0, 0, 0), F3=(0, 0, 0), F4=(0, 0, 0))

    def idle(f):
        t = 2 * pi * f / 192
        b = sin(2 * t)
        return dict(at=(0, -.03 + .03 * b, 0), Root=(0, 3 * sin(t), 1.5 * sin(t)), Stem1=(2 * b, 0, 4 * sin(t)), Stem2=(-3 * sin(2 * t - .6), 8 * sin(t - .5), 3 * sin(t - .4)), Head=(3 * sin(2 * t - 1.1), 10 * sin(t - .9), 5 * sin(t)), **mouth(10 + 5 * sin(2 * t - .5)),
                    **vines((5 * sin(2 * t), 6 * sin(t), 0), (6 * sin(2 * t - .8), 0, 0), (8 * sin(2 * t - 1.5), 0, 0), left=((5 * sin(2 * t + .7), -6 * sin(t), 0), (6 * sin(2 * t - .1), 0, 0), (8 * sin(2 * t - .8), 0, 0))))
    new("idle", 192, idle)

    def feet(p, stride, duty, lift, offs):
        out = {}
        for i, o in offs.items():
            q = (p + o) % 1
            reach = stride * duty
            if q < duty:
                out[f"F{i}"] = (0, -reach / 2 + reach * q / duty, 0)
            else:
                x = (q - duty) / (1 - duty)
                out[f"F{i}"] = (0, swing(stride, duty, x), lift * sin(pi * x))
        return out

    def walk(f):
        p = f / 37
        t = 2 * pi * p
        # the pot is too heavy: it rocks from one pair of roots to the other and the bud nods after it
        return dict(at=(.10 * sin(t), .02 + .05 * sin(2 * t), 0), Root=(-3 + 2 * sin(2 * t + .5), 6 * sin(t), 6 * sin(t)), Stem1=(-5, 0, -8 * sin(t - .4)), Stem2=(3 * sin(2 * t), 0, -5 * sin(t - .8)), Head=(5 * sin(2 * t - .8), 0, -3 * sin(t - 1)), **mouth(9),
                    **vines((6 * sin(2 * t), 12 * sin(t), 0), (4, 0, 0), left=((6 * sin(2 * t), -12 * sin(t), 0), (4, 0, 0), (0, 0, 0))), **feet(p, 1.8, .50, .34, {1: 0, 4: .08, 2: .5, 3: .58}))
    new("walk", 37, walk).stride = 1.8

    def run(f):
        p = f / 31
        g = 2 * pi * p
        air = max(0, sin(g))
        return dict(at=(0, .10 + .48 * air ** 1.2, 0), size=flat(1 + .05 * sin(g)), Root=(-7 + 9 * cos(g), 0, 0), Stem1=(-10 - 6 * cos(g), 0, 0), Stem2=(6 * cos(g - .5), 0, 0), Head=(8 + 7 * cos(g - .9), 0, 0), **mouth(6),
                    **vines((14 * sin(g - .5), -34, 0), (6, -16, 0), (10, -10, 0)), **feet(p + .06, 3.6, .25, .55, {1: .46, 2: .40, 3: .02, 4: -.04}))
    new("run", 31, run).stride = 3.6

    # ------------------------------------------------ spit
    c = new("attack_spit", 102)
    c.key(0, **base)
    c.key(6, "out", at=(0, .02, -.05), Root=(-2, 0, 0), Stem1=(-6, 0, 0), Stem2=(-6, 0, 0), Head=(4, 0, 0), **mouth(4))
    back = dict(at=(0, -.20, .34), Root=(9, 0, 0), Stem1=(32, 0, 0), Stem2=(30, 0, 0), Head=(-52, 0, 0), **mouth(26, 1.2), **vines((-22, 30, 0), (-16, 18, 0), (10, 10, 0)))
    c.key(20, "out", **back)
    c.key(12, F3=(0, 0, 0), F4=(0, 0, 0)).key(15, "linear", F3=(-.10, .14, .22), F4=(.10, .14, .22)).key(18, "out", F3=(-.16, .26, 0), F4=(.16, .26, 0))
    # gulps twice, and every gulp opens it further
    c.key(27, "inout", **mouth(20), Head=(-48, 0, 0), size=(1, 1, 1))
    c.key(33, "out", **mouth(38, 1.2), Head=(-58, 0, 0), size=flat(1.03))
    c.key(39, "inout", **mouth(30), Head=(-54, 0, 0), size=(1, 1, 1))
    c.key(45, "linear", at=(0, -.24, .42), Root=(11, 0, 0), Stem1=(36, 0, 0), Stem2=(35, 0, 0), Head=(-60, 0, 0), **mouth(48, 1.2), size=flat(1.04), **vines((-26, 36, 0), (-18, 22, 0), (12, 12, 0)))
    c.key(48, "in", at=(0, -.10, 0), Root=(0, 0, 0), Stem1=(4, 0, 0), Stem2=(22, 0, 0), Head=(-30, 0, 0), **mouth(30))
    c.key(51, "linear", at=(0, -.10, -.34), Root=(-10, 0, 0), Stem1=(-32, 0, 0), Stem2=(-22, 0, 0), Head=(44, 0, 0), **mouth(66), size=(1, 1, 1), **vines((10, -40, 0), (8, -26, 0), (0, -30, 0)))
    c.key(56, "out", at=(0, -.14, -.40), Root=(-12, 0, 0), Stem1=(-37, 0, 0), Stem2=(-28, 0, 0), Head=(54, 0, 0), **mouth(58))
    c.key(68, "inout", at=(0, -.06, -.12), Root=(-4, 0, 0), Stem1=(-14, 0, 0), Stem2=(-20, 0, 0), Head=(10, 0, 0), **mouth(20), **vines((-4, -6, 0), (0, 0, 0)))
    c.key(80, "inout", at=(0, 0, 0), Root=(1, 0, 0), Stem1=(5, 0, 0), Stem2=(2, 0, 0), Head=(-6, 0, 0), **mouth(3))
    c.key(70, F3=(-.16, .26, 0), F4=(.16, .26, 0)).key(75, "linear", F3=(-.08, .10, .18), F4=(.08, .10, .18)).key(80, "out", F3=(0, 0, 0), F4=(0, 0, 0))
    c.key(102, "inout", **base)
    c.mark("release", 45).mark("hit1", 51).mark("recover", 62)

    # ------------------------------------------------ lash
    c = new("attack_lash", 102)
    c.key(0, **base)
    c.key(5, "out", Root=(0, -8, 0), at=(0, .05, 0), **vines((26, -10, 0), (16, 0, 0), (0, 0, 0)))
    c.key(17, "out", at=(0, -.12, 0), Root=(0, 56, 0), Stem1=(-14, 0, 0), Stem2=(-34, 12, 0), Head=(-26, 16, 0), F1=(0, 0, .14), F2=(0, 0, .14), F3=(0, 0, .14), F4=(0, 0, .14), **mouth(0),
          **vines((-16, 58, 0), (-6, 74, 0), (0, 60, 0), left=((-16, 30, 0), (-6, -96, 0), (0, -70, 0))))
    c.key(36, "linear", at=(0, -.16, 0), Root=(0, 66, 0), Stem1=(-17, 0, 0), Stem2=(-40, 15, 0), Head=(-30, 20, 0), F1=(0, 0, .16), F2=(0, 0, .16), F3=(0, 0, .16), F4=(0, 0, .16), **vines((-18, 64, 0), (-8, 82, 0), (0, 68, 0), left=((-18, 34, 0), (-8, -104, 0), (0, -80, 0))))
    c.key(43, "in", F1=(0, 0, 0), F2=(0, 0, 0), F3=(0, 0, 0), F4=(0, 0, 0), at=(0, .12, 0), Root=(-4, -96, 0), Stem1=(6, 0, 0), Stem2=(0, 0, 0), Head=(4, -10, 0), **mouth(34),
          **vines((-14, -8, 0), (34, 6, 0), (40, 34, 0), left=((-14, 8, 0), (34, -34, 0), (40, -44, 0))))
    c.key(50, "linear", at=(0, .10, 0), Root=(0, -262, 0), **vines((-10, -14, 0), (32, -8, 0), (38, 20, 0), left=((-10, 14, 0), (32, -28, 0), (38, -38, 0))))
    c.key(60, "out", at=(0, -.14, 0), Root=(0, -374, 0), Stem1=(-4, 0, 8), Stem2=(-6, -12, 6), Head=(-4, -18, 8), **mouth(14), **vines((-14, -30, 0), (8, -34, 0), (10, -20, 0), left=((-14, 40, 0), (8, 24, 0), (10, 10, 0))))
    c.key(74, "inout", at=(0, -.06, 0), Root=(0, -356, 0), Stem1=(0, 0, -6), Stem2=(2, 6, -4), Head=(2, 8, -6), **vines((-6, 8, 0), (-4, 6, 0)))
    c.key(102, "inout", **dict(base, Root=(0, -360, 0)))
    # the roots let go for the turn and grab the ground again
    c.key(35, ride=(0, 0, 0), **{n: (0, 0, 0) for n in FEET})
    c.key(39, "linear", ride=(1, 0, 0), **{n: (0, 0, .10) for n in FEET})
    c.key(54, "linear", ride=(1, 0, 0), **{n: (0, 0, .10) for n in FEET})
    c.key(60, "out", ride=(0, 0, 0), **{n: (0, 0, 0) for n in FEET})
    c.mark("release", 36).mark("hit1", 43).mark("trail_on", 38).mark("trail_off", 54).mark("recover", 60)

    # ------------------------------------------------ blows
    ways = {"front": (0, 1), "back": (0, -1), "left": (1, 0), "right": (-1, 0)}
    for side, (x, z) in ways.items():
        tip = lambda a, yaw=0: (a * z, yaw * x, -a * x)
        c = new("hit_light_" + side, 21)
        c.key(0, **base)
        c.key(2, "linear", at=(.16 * x, 0, .18 * z), Root=tip(8), Stem1=tip(18), Stem2=tip(20, -8), Head=tip(26, -14), **mouth(34), **vines((16, -20 * z, 0), (14, -10, 0), (16, 0, 0)))
        c.key(5, "out", Root=tip(7), Stem1=tip(15), Stem2=tip(13), Head=tip(8), **mouth(26))
        c.key(12, "inout", at=(.04 * x, 0, .04 * z), Root=tip(-3), Stem1=tip(-7), Stem2=tip(-6), Head=tip(-9), **mouth(4))
        c.key(21, "inout", **base)

        c = new("hit_heavy_" + side, 48)
        c.key(0, **base)
        c.key(2, "linear", at=(.32 * x, .10, .36 * z), Root=tip(17), Stem1=tip(28), Stem2=tip(26, -14), Head=tip(34, -22), **mouth(52), **vines((30, -34 * z, 0), (20, -16, 0), (24, 0, 0)))
        c.key(8, "out", at=(.62 * x, .04, .66 * z), Root=tip(21), Stem1=tip(20), Stem2=tip(12), Head=tip(6), **mouth(36))
        c.key(17, "inout", at=(.78 * x, -.16, .78 * z), Root=tip(-8), Stem1=tip(-22), Stem2=tip(-20), Head=tip(-24), **mouth(8), **vines((-20, 16 * z, 0), (-14, 0, 0), (0, 0, 0)))
        c.key(29, "inout", at=(.45 * x, -.06, .45 * z), Root=tip(4), Stem1=tip(8), Stem2=tip(8), Head=tip(8), **mouth(14))
        c.key(48, "inout", **base)
        far = {"front": (3, 4, 1, 2), "back": (1, 2, 3, 4), "left": (2, 4, 1, 3), "right": (1, 3, 2, 4)}[side]
        for n, i in enumerate(far):
            a, b = 2 + n * 3, 24 + n * 4
            for f, k, up in ((a, 0, 0), (a + 3, .5, .26), (a + 6, 1, 0), (b, 1, 0), (b + 4, .5, .22), (b + 8, 0, 0)):
                c.key(f, "linear", **{f"F{i}": (.78 * x * k, .78 * z * k, up)})

    c = new("stagger", 48)
    c.key(0, **base)
    c.key(3, "out", at=(0, 0, .16), Root=(10, 0, 0), Stem1=(18, 0, 0), Stem2=(16, 0, 0), Head=(24, 0, 0), **mouth(46), **vines((24, -20, 0), (10, 0, 0)))
    c.key(13, "inout", at=(.14, -.12, .20), Root=(2, 0, -9), Stem1=(-4, 0, -20), Stem2=(-12, 0, -18), Head=(-14, 0, -22), **mouth(24), **vines((-24, 0, 0), (-20, 0, 0), (0, 0, 0)))
    c.key(25, "inout", at=(-.14, -.16, .16), Root=(0, 0, 9), Stem1=(-10, 0, 20), Stem2=(-18, 0, 17), Head=(-18, 0, 22))
    c.key(36, "inout", at=(.08, -.18, .10), Root=(-2, 0, -5), Stem1=(-14, 0, -12), Stem2=(-24, 0, -10), Head=(-22, 0, -12))
    c.key(48, "inout", at=(0, -.20, .06), Root=(-3, 0, 2), Stem1=(-16, 0, 4), Stem2=(-28, 0, 4), Head=(-26, 0, 6), **mouth(20), **vines((-30, 6, 0), (-24, 0, 0), (0, 0, 0)))

    # the stem gives way: the bud hangs open to the ground in front of the pot
    c = new("kneel", 18)
    c.key(0, **base)
    c.key(3, "out", at=(0, .05, .10), Root=(8, 0, 0), Stem1=(14, 0, 0), Stem2=(12, 0, 0), Head=(16, 0, 0), **mouth(40), **vines((22, -14, 0), (8, 0, 0)))
    c.key(12, "in", at=(0, -.29, -.05), Root=(-10, 0, 4), Stem1=(-44, 0, 4), Stem2=(-50, 0, 6), Head=(-18, 0, 8), **mouth(22), **vines((-46, 12, 0), (-22, 6, 0), (20, 0, 0)))
    c.key(18, "out", at=(0, -.26, -.05), Root=(-8, 0, 4), Stem1=(-40, 0, 4), Stem2=(-46, 0, 6), Head=(-12, 0, 9), **mouth(28))

    # ------------------------------------------------ off its roots
    curl = dict(F1=(.10, .10, .30), F2=(-.10, .10, .30), F3=(.10, -.10, .30), F4=(-.10, -.10, .30))
    lying = dict(at=(0, -1.60, .10), spin=(1, 0, 0), ride=(1, 0, 0), Root=(84, 8, 0), Stem1=(10, 0, 6), Stem2=(16, 0, 10), Head=(-14, 10, 14), **mouth(34), **vines((10, 34, 0), (-24, 20, 0), (-10, 30, 0)), **curl)
    c = new("launched", 37)
    c.key(0, **dict(base, spin=(1, 0, 0)))
    c.key(2, "linear", at=(0, .5, .06), Root=(10, 0, 0), Stem1=(-14, 0, 0), Stem2=(-14, 0, 0), Head=(-16, 0, 0), ride=(.6, 0, 0), **mouth(40), **vines((-34, 0, 0), (-20, 0, 0)))
    c.key(5, ride=(1, 0, 0), **curl)
    c.key(15, "out", at=(0, 4.3, .06), Root=(48, 3, 0), Stem1=(8, 0, 0), Stem2=(10, 0, 0), Head=(12, 0, 0), **vines((34, 10, 0), (20, 0, 0), (10, 0, 0)))
    c.key(32, "in", at=(0, .10, .10), Root=(92, 8, 0), Stem1=(-20, 0, 0), Stem2=(-18, 0, 0), Head=(-20, 0, 0))
    c.key(37, "out", **lying)
    new("downed", 90, lambda f: dict(lying, Stem2=(16 + 3 * sin(2 * pi * f / 90), 0, 10), Head=(-14 + 4 * sin(2 * pi * f / 90 - .7), 10, 14), **mouth(32 + 6 * sin(2 * pi * f / 90 - .3))))

    c = new("rise", 36)
    c.key(0, **lying)
    # throws the bud forward and the pot has to follow
    c.key(7, "inout", at=(0, -1.40, .10), Root=(80, 6, 0), Stem1=(24, 0, 0), Stem2=(20, 0, 0), Head=(16, 0, 0), **mouth(10))
    c.key(17, "inout", at=(0, .10, .10), Root=(18, 0, 0), Stem1=(-40, 0, 0), Stem2=(-30, 0, 0), Head=(-14, 0, 0), **vines((20, 30, 0), (10, 10, 0), (0, 0, 0)))
    c.key(12, ride=(1, 0, 0), **curl)
    c.key(20, "inout", ride=(0, 0, 0), spin=(0, 0, 0), **{n: (0, 0, 0) for n in FEET})
    c.key(23, "inout", at=(0, -.16, 0), Root=(-9, 0, 0), Stem1=(-22, 0, 0), Stem2=(-16, 0, 0), Head=(4, 0, 0))
    c.key(29, "inout", at=(0, .02, 0), Root=(4, 0, 0), Stem1=(9, 0, 0), Stem2=(7, 0, 0), Head=(4, 0, 0))
    c.key(36, "inout", **base)

    c = new("slammed", 8)
    c.key(0, **base)
    c.key(3, "in", at=(0, -.35, 0), Root=(-16, 0, 0), Stem1=(-34, 0, 0), Stem2=(-40, 0, 0), Head=(-20, 0, 0), **mouth(44), **vines((40, -10, 0), (20, 0, 0)))
    c.key(5, "linear", at=(0, -.62, 0), size=flat(.90), Root=(-20, 0, 3), Stem1=(-56, 0, 4), Stem2=(-46, 0, 6), Head=(34, 0, 8), **mouth(60), F1=(-.25, -.2, 0), F2=(.25, -.2, 0), F3=(-.25, .2, 0), F4=(.25, .2, 0))
    c.key(8, "out", at=(0, -.55, 0), size=(1, 1, 1), Root=(-18, 0, 3), Stem1=(-52, 0, 4), Stem2=(-44, 0, 6), Head=(30, 0, 10), **mouth(48), **vines((-26, 10, 0), (-20, 0, 0)))

    def pinned(f):
        t = 2 * pi * f / 60
        return dict(at=(.02 * sin(5 * t), -.10 + .04 * sin(t), .12), Root=(8 + 2 * sin(t), 0, 2 * sin(5 * t)), Stem1=(24 + 3 * sin(t + .4), 0, 3), Stem2=(20 + 3 * sin(t + .8), 0, 6 * sin(2 * t)), Head=(22 + 5 * sin(2 * t), 8 * sin(t), 8), **mouth(38 + 8 * sin(4 * t)),
                    **vines((18 + 6 * sin(3 * t), -24, 0), (14 * sin(3 * t - .6), 0, 0), (16 * sin(3 * t - 1.2), 0, 0)))
    new("pinned", 60, pinned)

    # death: wilts. The bud sinks, the petals fall open, the pot tips over on its side
    c = new("death", 54)
    c.key(0, **base)
    c.key(3, "out", at=(0, .05, .14), Root=(12, 0, 0), Stem1=(24, 0, 0), Stem2=(24, 0, 0), Head=(32, 0, 0), **mouth(60), **vines((36, -26, 0), (24, 0, 0), (20, 0, 0)))
    c.key(15, "inout", at=(0, -.12, .06), Root=(-4, 0, -4), Stem1=(-20, 0, -10), Stem2=(-36, 0, -12), Head=(-30, 0, -12), **mouth(40), **vines((-34, 10, 0), (-26, 0, 0), (0, 0, 0)))
    c.key(20, ride=(0, 0, 0), spin=(0, 0, 0), **{n: (0, 0, 0) for n in FEET})
    c.key(34, "in", at=(.30, -1.60, 0), spin=(1, 0, 0), ride=(1, 0, 0), Root=(-6, 0, -86), Stem1=(-10, 0, 4), Stem2=(-26, 0, 8), Head=(-20, 0, 6), **mouth(50), **curl)
    c.key(39, "out", Root=(-6, 0, -76), Stem1=(-14, 0, 6), Head=(-26, 0, 10))
    c.key(44, "in", Root=(-6, 0, -84), Stem1=(-12, 0, 2), Stem2=(-30, 0, 4))
    c.key(54, "out", Head=(-34, 0, 6), **mouth(72), **vines((-10, 10, 0), (-30, 10, 0), (-10, 0, 0)))
    home.spitter(new, base, mouth, vines)
    return None, clips
