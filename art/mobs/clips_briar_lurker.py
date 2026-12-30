"""The walking thicket (briar_lurker.py): a bulb on three root legs, one stalk, a bud that opens in four leaves. The body
and the stalk are keyed, the tips of the roots are told where they stand and the legs follow.

Legs L, R, K (left, right, back): (x right, z back, lift) from where the tip rests. open: how far the four leaves of the
bud stand apart, degrees. ride 1: the tips go with the body, for the air and for the spin.

    python3 art/mobs/clips_briar_lurker.py            src/shared/Data/MobClips/briar_lurker*.luau and the numbers
    python3 art/mobs/clips_briar_lurker.py --check    only the numbers"""
import json
import os
import sys
from math import cos, pi, radians, sin

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import skeleton as S  # noqa: E402
from fourleg import axes, step  # noqa: E402
from loose import Clip as Loose  # noqa: E402
from loose import flat  # noqa: E402
from skeleton import R  # noqa: E402

KIND = "briar_lurker"
CLIPS = os.path.normpath(os.path.join(HERE, "..", "..", "src", "shared", "Data", "MobClips"))
LEGS = {"L": ("LegLeft", (-1.90, .06, -1.30)), "R": ("LegRight", (1.90, .06, -1.30)), "K": ("LegBack", (0, .06, 2.34))}
# the way each leaf of the bud goes when it opens, in clip space, and the way the bud points
WAY = (0, -.10, 1.0)
LEAVES = {"LeafTop": (0, 1, .1), "LeafLeft": (-1, 0, 0), "LeafBottom": (0, -1, -.1), "LeafRight": (1, 0, 0)}
POINTS = R.unit((0, -.10, -1.0))

ZERO = dict(at=(0, 0, 0), ride=(0, 0, 0), size=(1, 1, 1), Root=(0, 0, 0), Neck1=(0, 0, 0), Neck2=(0, 0, 0), Neck3=(0, 0, 0), Head=(0, 0, 0),
            open=(0, 0, 0), L=(0, 0, 0), R=(0, 0, 0), K=(0, 0, 0))


def neck(a, b, c, head, yaw=0, roll=0):
    """The stalk from the foot up: x of each joint, a turn and a lean shared among them."""
    return dict(Neck1=(a, yaw * .4, roll * .4), Neck2=(b, yaw * .3, roll * .35), Neck3=(c, yaw * .2, roll * .25), Head=(head, yaw * .1, 0))


def legs(spread=0.0, back=0.0, lift=0.0):
    """All three at once: out from the middle by spread."""
    return dict(L=(-spread * .82, -spread * .57 + back, lift), R=(spread * .82, -spread * .57 + back, lift), K=(0, spread + back, lift))


class Plant:
    def __init__(self, joints):
        self.skeleton = S.Skeleton(joints)
        self.pivot = self.skeleton.pivot
        with open(os.path.join(HERE, "work", KIND + ".points.json")) as f:
            self.points = json.load(f)
        self.clips = []

    def clip(self, name, length, fn=None):
        c = Loose(name, length, (), (0, self.pivot["Root"][1], 0))
        c.fn, c.other, c.floor = fn, ("L", "R", "K", "ride", "open"), False
        self.clips.append(c)
        return c

    def lowest(self, frame, parts):
        pose = self.skeleton.pose(frame)
        return min(pose[p].point(q)[1] for p in parts for q in self.points[p])

    def frames(self, c):
        out = c.frames()
        # parts are squeezed along their own axes, a bent stalk would come apart under a strong squash
        c.sizes = [tuple(1 + (v - 1) * .5 for v in size) for size in c.sizes]
        miss = 0.0
        for f, frame in enumerate(out):
            ride = c.value("ride", f)[0]
            if c.floor:
                under = -self.lowest(frame, ["Body"])
                if under > .25:
                    frame["Root"] = frame["Root"].at(R.add(frame["Root"].p, (0, under - .25, 0)))
            body = self.skeleton.pose(frame)["Body"]
            for leg, (name, tip) in LEGS.items():
                x, z, lift = c.value(leg, f)[:3]
                top, knee = self.pivot[name + "Upper"], self.pivot[name + "Lower"]
                stand = (tip[0] + x, tip[1] + lift, tip[2] + z)
                if ride > 0:
                    stand = R.add(R.mul(stand, 1 - ride), R.mul(body.point(stand), ride))
                start = body.point(top)
                l1, l2 = R.size(R.sub(knee, top)), R.size(R.sub(tip, knee))
                line = R.sub(stand, start)
                far = R.size(line)
                most = (l1 + l2) * .995
                if far > most:
                    miss = max(miss, far - most)
                    line, far = R.mul(line, most / far), most
                far = max(far, abs(l1 - l2) * 1.02 + .02)
                rest = R.sub(tip, top)
                bend = R.sub(R.sub(knee, top), R.mul(rest, R.dot(R.sub(knee, top), rest) / R.dot(rest, rest)))
                along = R.unit(line)
                hint = body.turn(bend)
                side = R.unit(R.sub(hint, R.mul(along, R.dot(hint, along))))
                d = (l1 * l1 - l2 * l2 + far * far) / (2 * far)
                mid = R.add(start, R.add(R.mul(along, d), R.mul(side, max(l1 * l1 - d * d, 0) ** .5)))
                end = R.add(start, R.mul(along, far))
                w1 = axes(R.sub(mid, start), side) * axes(R.sub(knee, top), bend).inv()
                w2 = axes(R.sub(end, mid), side) * axes(R.sub(tip, knee), bend).inv()
                frame[name + "Upper"] = body.rot().inv() * w1
                frame[name + "Lower"] = w1.inv() * w2
            opened = radians(c.value("open", f)[0])
            for leaf, out_ in LEAVES.items():
                frame[leaf] = S.about(R.unit(R.cross(POINTS, out_)), opened)
        loop = S.loops(c.name)
        if c.floor:
            S.prop(self.skeleton, self.points, out, "Neck1", ["Head", "Neck3", *LEAVES], floor=0, most=1.6, loop=loop)
        if loop:
            out[-1] = dict(out[0])
        return out, miss


def make(m):
    base = dict(ZERO)

    def new(name, length, fn=None, floor=False):
        c = m.clip(name, length, fn)
        c.floor = floor
        return c

    def idle(f):
        t = 2 * pi * f / 240
        # a shrub in a light wind, and every so often the bud turns to look
        look = max(-1, min(1, 1.8 * sin(t)))
        quiver = max(0, sin(2 * t + 2)) ** 8
        return dict(at=(.05 * sin(t), .04 * sin(2 * t), 0), Root=(1.2 * sin(2 * t), 3 * sin(t), 1.5 * sin(t + 1)), size=flat(1 + .018 * sin(2 * t)),
                    **neck(3 * sin(2 * t - .5), 4 * sin(2 * t - 1.1), 3 * sin(2 * t - 1.7), -4 * sin(2 * t - 2.2), yaw=26 * look, roll=5 * sin(t + .6)), open=(2 + 9 * quiver + 1.5 * sin(4 * t), 0, 0))
    new("idle", 240, idle)

    def gait(length, stride, duty, lift, lean, sway):
        def fn(f):
            p = f / length
            t = 2 * pi * p
            feet = {}
            for leg, o in (("L", 0), ("K", 1 / 3), ("R", 2 / 3)):
                _, z, up, _ = step(p + o, stride, duty, lift)
                feet[leg] = (0, z, up)
            # too heavy for three legs: it rolls towards the one that is down and the bud nods after it
            return dict(at=(.14 * sin(t), -.14 + .09 * cos(3 * t), 0), Root=(-lean + 2 * sin(3 * t), 5 * sin(t), sway * sin(t + .4)), size=flat(1 + .025 * sin(3 * t + 1)),
                        **neck(-lean + 4 * sin(3 * t - .8), 5 * sin(3 * t - 1.5), 4 * sin(3 * t - 2.2), lean * 1.4 - 6 * sin(3 * t - 2.6), yaw=-8 * sin(t), roll=-sway * sin(t - .3)), open=(3, 0, 0), **feet)
        return fn
    new("walk", 48, gait(48, 2.0, .70, .55, 3, 6)).stride = 2.0
    new("run", 34, gait(34, 2.8, .66, .75, 9, 8)).stride = 2.8

    # sidestepping: the same three legs, their tips going across
    def aside(way):
        def fn(f):
            p = f / 34
            t = 2 * pi * p
            feet = {}
            for leg, o in (("L", 0), ("K", 1 / 3), ("R", 2 / 3)):
                _, z, up, _ = step(p + o, 2.4, .66, .7)
                feet[leg] = (-way * z, 0, up)
            return dict(at=(.08 * sin(t), -.12 + .09 * cos(3 * t), 0), Root=(2 * sin(3 * t), 0, way * 7 + 3 * sin(t)), size=flat(1 + .025 * sin(3 * t + 1)),
                        **neck(3 * sin(3 * t - .8), 4 * sin(3 * t - 1.5), 3 * sin(3 * t - 2.2), -5 * sin(3 * t - 2.6), roll=-way * 9), open=(6, 0, 0), **feet)
        return fn
    new("walk_left", 34, aside(-1)).stride = 2.4
    new("walk_right", 34, aside(1)).stride = 2.4

    # ------------------------------------------------ spit: the stalk coils back, the bud swells, then it is all thrown forward
    c = new("attack_spit", 84)
    c.key(0, **base)
    c.key(7, "out", at=(0, -.06, -.08), Root=(-3, 0, 0), **neck(-9, -6, -4, 8))
    c.key(26, "inout", at=(0, -.28, .40), Root=(10, 0, 0), size=flat(.95), **neck(26, 34, -30, -40), open=(14, 0, 0), L=(-.10, .10, 0), R=(.10, .10, 0))
    c.key(33, "inout", size=flat(1.07), open=(27, 0, 0))
    c.key(38, "inout", size=flat(.98), open=(20, 0, 0))
    c.key(45, "linear", at=(0, -.34, .70), Root=(20, 0, 0), size=flat(1.13), **neck(46, 56, -50, -58), open=(32, 0, 0))
    for f in range(30, 45, 3):
        c.key(f, "linear", Head=(-42 + 5 * (-1) ** (f // 3), 0, 0))
    c.key(49, "in", at=(0, -.06, -.20), Root=(-4, 0, 0), **neck(-6, -8, -10, 12))
    c.key(51, "linear", at=(0, -.20, -.52), Root=(-13, 0, 0), size=flat(.88), **neck(-30, -28, 16, 36), open=(68, 0, 0))
    c.key(54, "out", at=(0, -.24, -.56), Root=(-14, 0, 0), **neck(-34, -32, 20, 42), open=(60, 0, 0))
    # the recoil: all of it goes back, off its front roots
    c.key(64, "out", at=(0, .30, .80), Root=(24, 0, 0), size=flat(1.05), **neck(24, 26, -14, -30), open=(40, 0, 0), L=(-.3, .5, .7), R=(.3, .5, .7))
    c.key(73, "in", at=(0, -.30, .25), Root=(-6, 0, 0), size=flat(.94), **neck(-8, -10, 4, 10), open=(20, 0, 0), L=(0, 0, 0), R=(0, 0, 0))
    c.key(84, "inout", **base)
    c.mark("release", 45).mark("hit1", 51).mark("recover", 62)

    # ------------------------------------------------ the fan: three jerks of the neck while the roots scuttle it sideways
    def fan(f):
        # a longer draw than the single pod: everything after it is a fifth of a second later
        t = max(0.0, f / 60 - .2 * min(1.0, f / 60 / .9))
        keys = ((0, 0), (.25, -.4), (.72, 1), (.84, 1), (.95, -1), (1.02, .35), (1.10, -1), (1.17, .35), (1.25, -1), (1.45, -.7), (1.65, .5), (2.0, 0))
        for (a, u), (b, v) in zip(keys, keys[1:]):
            if a <= t <= b:
                k = u + (v - u) * (t - a) / (b - a)
        back, fore = max(0.0, k), max(0.0, -k)
        side = -1 if t < 1.02 else (1 if t > 1.17 else 0)
        go = max(0.0, min(1.0, (t - .15) / .2, (1.85 - t) / .2))
        feet = {}
        for leg, o in (("L", 0), ("K", 1 / 3), ("R", 2 / 3)):
            _, z, up, _ = step(t * 2.6 + o, 2.0, .6, .8)
            feet[leg] = (-z * go, 0, up * go)
        return dict(at=(0, -.16 * go - .2 * fore, .5 * back - .5 * fore), Root=(18 * back - 12 * fore, 10 * side * fore, 6 * go), size=flat(1 + .12 * back - .1 * fore),
                    **neck(40 * back - 28 * fore, 48 * back - 26 * fore, -44 * back + 14 * fore, -50 * back + 34 * fore, yaw=16 * side * fore),
                    open=(26 * back + 62 * fore, 0, 0), **feet)
    c = new("attack_volley", 132, fan)
    c.mark("release", 62).mark("hit1", 69).mark("hit2", 78).mark("hit3", 87).mark("recover", 102)

    # ------------------------------------------------ lash: the stalk goes down to one side and the whole bulb swings it round
    c = new("attack_lash", 102)
    c.key(0, **base)
    c.key(16, "out", at=(0, .06, .10), Root=(4, 62, 0), **neck(-24, -30, -18, 46, yaw=54, roll=-8), open=(8, 0, 0))
    c.key(34, "linear", at=(0, .12, .12), Root=(5, 74, -4), size=flat(1.05), **neck(-30, -36, -22, 56, yaw=62, roll=-10), open=(20, 0, 0))
    c.key(43, "in", at=(0, .06, -.20), Root=(-7, -96, 3), size=flat(.92), **neck(-44, -40, -14, 66, yaw=-34, roll=6), open=(0, 0, 0))
    c.key(52, "linear", at=(0, .02, -.10), Root=(-6, -268, 3), **neck(-42, -36, -12, 62, yaw=-44, roll=6))
    c.key(62, "out", at=(0, -.14, 0), Root=(2, -372, 0), size=flat(.97), **neck(-20, -16, -4, 30, yaw=-28, roll=-6), open=(10, 0, 0))
    c.key(76, "inout", at=(0, -.04, 0), Root=(0, -355, 0), size=(1, 1, 1), **neck(6, 8, 2, -6, yaw=8, roll=4))
    c.key(102, "inout", **dict(base, Root=(0, -360, 0)))
    # the roots let go for the turn and grab the ground again
    c.key(4, ride=(0, 0, 0), **legs())
    c.key(10, "linear", **legs(lift=.55))
    c.key(16, "out", ride=(1, 0, 0), **legs(spread=.12))
    c.key(70, "linear", ride=(1, 0, 0), **legs(spread=.12))
    c.key(77, "linear", **legs(lift=.35))
    c.key(86, "out", ride=(0, 0, 0), **legs())
    c.mark("release", 36).mark("hit1", 43).mark("trail_on", 38).mark("trail_off", 56).mark("recover", 62)

    # ------------------------------------------------ at home: dug in and looking like any shrub, or a root in the water
    dug = dict(at=(0, -.95, 0), Root=(0, 0, 0), **neck(20, -16, -42, -26), open=(0, 0, 0), **legs(spread=.55))

    def plant(f):
        t = 2 * pi * f / 300
        return dict(dug, at=(0, -.95 + .025 * sin(2 * t), 0), size=flat(1 + .02 * sin(2 * t)), **neck(20 + 2 * sin(t), -16 + 2.5 * sin(t - .7), -42, -26 + 3 * sin(t - 1.4), roll=4 * sin(t)))
    new("home_plant", 300, plant, floor=True)

    def drink(f):
        t = 2 * pi * f / 180
        sip = max(0, sin(2 * t)) ** 3
        return dict(at=(0, -.55 - .08 * sip, -.10), Root=(-9 - 3 * sip, 4 * sin(t), 0), size=flat(1 + .04 * sip), **neck(-30 - 8 * sip, -34, -22, 24), open=(16 + 8 * sip, 0, 0), **legs(spread=.30))
    new("home_drink", 180, drink, floor=True)

    c = new("up_plant", 48, floor=True)
    c.key(0, **dug, size=(1, 1, 1))
    c.key(8, "out", at=(0, -1.02, 0), size=flat(.90), **neck(26, -22, -48, -30))
    # it bursts out of the ground, roots first, and the bud snaps open at whoever woke it
    c.key(18, "out", at=(0, .55, 0), size=flat(1.12), Root=(6, 0, 0), **neck(-6, 8, 4, -10), open=(48, 0, 0), **legs(spread=.2, lift=.55))
    c.key(28, "in", at=(0, -.34, -.10), size=flat(.90), Root=(-5, 0, 0), **neck(-14, -8, 2, 20), open=(56, 0, 0), **legs(spread=.12))
    c.key(48, "inout", **base)
    c.key(6, L=dug["L"], R=dug["R"], K=dug["K"])

    c = new("up_drink", 30)
    c.key(0, at=(0, -.55, -.10), Root=(-9, 0, 0), **neck(-30, -34, -22, 24), **legs(spread=.3), open=(16, 0, 0))
    c.key(10, "out", at=(0, .22, .10), Root=(7, 0, 0), **neck(12, 18, -10, -24), open=(50, 0, 0), **legs(spread=.1))
    c.key(30, "inout", **base)

    c = new("up", 30)
    c.key(0, **base)
    c.key(6, "out", at=(0, -.30, 0), size=flat(.93), **neck(-8, -10, -6, 10))
    c.key(14, "out", at=(0, .24, .12), size=flat(1.08), Root=(7, 0, 0), **neck(12, 20, -14, -28), open=(52, 0, 0))
    c.key(30, "inout", **base)

    # ------------------------------------------------ blows
    ways = {"front": (0, 1), "back": (0, -1), "left": (1, 0), "right": (-1, 0)}
    for side, (x, z) in ways.items():
        def tip(a, k=1.0):
            return neck(a * z * k, a * z * k, a * z * k * .7, a * z * k * -.4, roll=-a * x * 1.6 * k)
        c = new("hit_light_" + side, 21)
        c.key(0, **base)
        c.key(2, "linear", at=(.14 * x, -.04, .16 * z), Root=(7 * z, 0, -7 * x), size=flat(.95), **tip(16), open=(30, 0, 0))
        c.key(6, "out", at=(.18 * x, -.08, .20 * z), Root=(6 * z, 0, -6 * x), **tip(20), open=(22, 0, 0))
        c.key(13, "inout", at=(.04 * x, -.02, .04 * z), Root=(-3 * z, 0, 3 * x), size=flat(1.02), **tip(-7), open=(5, 0, 0))
        c.key(21, "inout", **base)

        c = new("hit_heavy_" + side, 48)
        c.key(0, **base)
        c.key(2, "linear", at=(.30 * x, .08, .34 * z), Root=(15 * z, 0, -15 * x), size=flat(.90), **tip(28), open=(55, 0, 0))
        c.key(9, "out", at=(.60 * x, -.10, .66 * z), Root=(19 * z, 0, -19 * x), size=flat(1.03), **tip(20), open=(38, 0, 0))
        c.key(18, "inout", at=(.76 * x, -.32, .76 * z), Root=(-8 * z, 0, 8 * x), size=flat(.94), **tip(-24), open=(10, 0, 0))
        c.key(30, "inout", at=(.45 * x, -.10, .45 * z), Root=(4 * z, 0, -4 * x), size=(1, 1, 1), **tip(10), open=(14, 0, 0))
        c.key(48, "inout", **base)
        # one root after the other is put down where the blow has thrown it
        order = {"front": "KLR", "back": "LRK", "left": "RKL", "right": "LKR"}[side]
        for i, leg in enumerate(order):
            a, b = 2 + i * 4, 24 + i * 5
            for f, k, up in ((a, 0, 0), (a + 3, .5, .35), (a + 7, 1, 0), (b, 1, 0), (b + 4, .5, .28), (b + 9, 0, 0)):
                c.key(f, "linear", **{leg: (.7 * x * k, .7 * z * k, up)})

    c = new("stagger", 48, floor=True)
    c.key(0, **base)
    c.key(3, "out", at=(0, -.05, .24), Root=(11, 0, 0), size=flat(.93), **neck(20, 24, 12, -16), open=(48, 0, 0))
    c.key(13, "inout", at=(.22, -.34, .28), Root=(2, 0, -11), size=(1, 1, 1), **neck(-6, -14, -12, 6, roll=-34), open=(20, 0, 0), R=(.40, .10, 0))
    c.key(25, "inout", at=(-.22, -.42, .22), Root=(0, 0, 11), **neck(-10, -22, -16, 8, roll=34), L=(-.40, .10, 0))
    c.key(37, "inout", at=(.10, -.44, .16), Root=(-3, 0, -5), **neck(-14, -28, -20, 10, roll=-16), K=(0, .40, 0))
    c.key(48, "inout", at=(0, -.46, .12), Root=(-4, 0, 3), **neck(-16, -32, -24, 12, roll=8), open=(12, 0, 0), L=(-.40, .10, 0), R=(.40, .10, 0), K=(0, .40, 0))

    # it sits down on its bulb with the legs thrown out, the stalk bent to the ground
    slumped = dict(at=(0, -.90, .1), Root=(-10, 0, 4), size=flat(.94), **neck(-30, -46, -38, 14, roll=10), open=(34, 0, 0), **legs(spread=.62))
    c = new("kneel", 18, floor=True)
    c.key(0, **base)
    c.key(3, "out", at=(0, .05, .2), Root=(8, 0, 0), **neck(20, 22, 10, -14), open=(52, 0, 0))
    c.key(13, "in", **dict(slumped, at=(0, -.98, .1)))
    c.key(18, "out", **slumped)

    def pinned(f):
        t = 2 * pi * f / 60
        return dict(slumped, at=(.04 * sin(5 * t), -.84 + .05 * sin(t), .1), Root=(-8 + 3 * sin(t), 4 * sin(2 * t), 4 + 3 * sin(3 * t)), **neck(4 * sin(t) - 6, 6 * sin(t - .8) - 14, -16, 8, roll=30 * sin(t)),
                    open=(40 + 18 * sin(2 * t), 0, 0), L=(-.7, -.4, max(0, sin(2 * t)) * .5), R=(.7, -.4, max(0, sin(2 * t + 2)) * .5), K=(0, .6, max(0, sin(2 * t + 4)) * .5))
    new("pinned", 60, pinned, floor=True)

    over = dict(at=(.3, -.45, 0), Root=(6, 0, -74), size=(1, 1, 1), ride=(1, 0, 0), **neck(-4, -10, -14, -6, roll=-20), open=(40, 0, 0), L=(-.2, -.2, .6), R=(.3, -.3, .9), K=(0, .3, .7))
    c = new("launched", 37, floor=True)
    c.key(0, **base)
    c.key(3, "linear", at=(0, .5, .1), Root=(14, 0, -6), size=flat(.90), **neck(24, 26, 14, -18), ride=(1, 0, 0), open=(56, 0, 0))
    c.key(16, "out", at=(.1, 3.6, .05), Root=(28, -16, -62), size=(1, 1, 1), **neck(-12, -18, -16, 4), L=(-.3, -.3, .5), R=(.3, -.2, .9), K=(0, .5, .8))
    c.key(32, "in", at=(.3, -.3, 0), Root=(4, -6, -92), **neck(14, 16, 10, -6, roll=10))
    c.key(37, "out", **over)

    def downed(f):
        t = 2 * pi * f / 90
        return dict(over, at=(.3, -.45 + .03 * sin(t), 0), **neck(-4 + 3 * sin(t), -10 + 4 * sin(t - .6), -14, -6, roll=-20), L=(-.2, -.2, .6 + .12 * sin(t)), R=(.3, -.3, .9 + .15 * sin(t + 2)), K=(0, .3, .7 + .12 * sin(t + 4)))
    new("downed", 90, downed, floor=True)

    c = new("rise", 36, floor=True)
    c.key(0, **over)
    c.key(10, "inout", at=(.2, -.35, 0), Root=(2, 0, -44), **neck(10, 14, 8, -6, roll=34), open=(22, 0, 0))
    c.key(20, "in", at=(0, -.40, 0), Root=(-4, 0, 8), size=flat(.92), ride=(0, 0, 0), L=(0, 0, 0), R=(0, 0, 0), K=(0, 0, 0), **neck(-10, -12, -6, 8, roll=-14))
    c.key(27, "out", at=(0, .12, 0), Root=(2, 14, -4), size=flat(1.04), **neck(6, 8, 4, -8))
    c.key(31, "inout", Root=(0, -10, 3))
    c.key(36, "inout", **base)

    c = new("slammed", 8, floor=True)
    c.key(0, **base)
    c.key(4, "in", at=(0, -1.05, 0), Root=(-6, 0, 0), size=flat(.80), **neck(-30, -40, -30, 14), open=(60, 0, 0), **legs(spread=.66))
    c.key(8, "out", at=(0, -.75, 0), size=flat(.92), **neck(-20, -30, -26, 10), open=(40, 0, 0), **legs(spread=.66))

    # it wilts: the stalk loses its water from the bud down, the legs give one after the other, the bulb folds onto them
    c = new("death", 96, floor=True)
    c.key(0, **base)
    c.key(4, "out", at=(0, .10, .22), Root=(10, 0, -3), size=flat(1.08), **neck(18, 24, 16, -20), open=(68, 0, 0))
    c.key(18, "inout", at=(0, -.12, .12), size=flat(.99), Root=(2, 0, -6), **neck(6, -6, -38, -30, roll=10), open=(44, 0, 0))
    c.key(34, "inout", at=(-.10, -.55, .05), Root=(-4, 0, 9), size=flat(.94), **neck(-4, -44, -52, -22, roll=18), open=(30, 0, 0))
    c.key(56, "in", at=(.05, -1.10, 0), Root=(-13, 0, -7), size=flat(.84), **neck(-26, -44, -30, 0, roll=26), open=(14, 0, 0), L=(-.75, -.50, 0), R=(.45, -.20, 0), K=(0, .45, 0))
    c.key(64, "out", at=(.05, -1.02, 0), size=flat(.88))
    c.key(96, "inout", at=(.05, -1.20, 0), Root=(-15, 0, -8), size=flat(.76), **neck(-30, -44, -24, 2, roll=34), open=(4, 0, 0), L=(-.85, -.58, 0), R=(.80, -.50, 0), K=(0, .90, 0))


def build():
    """The rig card, the skeleton and the clips as the game stores them."""
    with open(os.path.join(HERE, "..", "out", "creatures", KIND, KIND + ".rig.json")) as f:
        card = json.load(f)
    plant = Plant([(j["name"], j["parent"], j["child"], j["pivot"]) for j in card["joints"]])
    make(plant)
    for c in plant.clips:
        for keys in c.keys.values():
            keys.sort(key=lambda k: k[0])
    out, short, low = {}, {}, {}
    for c in plant.clips:
        marks = {n: f for n, f in c.marks.items()}
        if hasattr(c, "stride"):
            marks["stride"] = round(c.stride * card["scale"], 3)
        frames, miss = plant.frames(c)
        if miss > .2:
            short[c.name] = miss
        depth = min(plant.lowest(frame, [p for p in plant.points if p == "Head" or p == "Body" or p.startswith("Leaf")]) for frame in frames)
        if depth < -.3 and not c.name.startswith("home_plant") and c.name != "up_plant":
            low[c.name] = depth
        out[c.name] = S.store(c.name, frames, marks, c.squash())
        out[c.name]["miss"] = []
    print(f"{KIND}: {len(out)} clips: {' '.join(out)}")
    print("  legs short by more than 0.2: " + (", ".join(f"{n} {v:.2f}" for n, v in short.items()) or "none"))
    print("  bud or bulb under the floor by more than 0.3: " + (", ".join(f"{n} {v:.2f}" for n, v in low.items()) or "none"))
    return card, plant.skeleton, out


def main(write):
    out = build()[2]
    if not write:
        return
    for name, text in S.files(KIND, out).items():
        with open(os.path.join(CLIPS, name + ".luau"), "w", newline="\n") as f:
            f.write(text.replace(f"art/mobs/animate.py from art/mobs/clips_{KIND}.py", f"art/mobs/clips_{KIND}.py"))
        print(f"  {name}.luau {len(text)} characters")


if __name__ == "__main__":
    main("--check" not in sys.argv)
