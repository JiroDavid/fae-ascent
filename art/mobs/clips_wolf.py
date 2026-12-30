"""Ridge Wolf. The stones on its back rise like hackles before anything it does. bite: tall, the head drawn back and to the
side with the jaws open, one paw up. lunge: flat on its belly, tail high, then a long leap."""
from math import cos, pi, sin

import home
from fourleg import ZERO, Animal, reactions, step

SPRINGS = (("Tail", ("Root",), 2.4, 0.28, 0.30, 24), ("Tail2", ("Root", "Tail"), 2.9, 0.22, 0.45, 30))


def make(joints):
    m = Animal("wolf", joints, SPRINGS, 3.4, 5.5)
    base = dict(ZERO, Ridge=(0, 0, 0))

    def idle(f):
        t = 2 * pi * f / 168
        look = 16 * max(-1, min(1, 1.6 * sin(t)))
        return dict(at=(.05 * sin(t), -.05 + .035 * sin(2 * t), 0), Root=(.6 * sin(2 * t), 0, .8 * sin(t)), Spine=(1.4 * sin(2 * t - .5), 0, 0), Neck=(-6 + 2 * sin(2 * t - .9), look * .5, 0), Head=(2 - 2 * sin(2 * t - 1.2), look * .7, 3 * sin(t)),
                    Jaw=(-5 - 4 * sin(4 * t), 0, 0), Tail=(8 + 2 * sin(2 * t), 9 * sin(t), 0), Ridge=(2.5 * sin(2 * t - .6), 0, 0))
    m.clip("idle", 168, idle)

    def walk(f):
        p = f / 46
        t = 2 * pi * p
        feet = {paw: step(p + o, 3.6, .62, .42, 40, front=.02) for paw, o in (("BL", 0), ("FL", .75), ("BR", .5), ("FR", .25))}
        # the head hangs low and stays level while the shoulders roll
        return dict(at=(.07 * sin(t), -.24 + .05 * sin(2 * t), 0), Root=(1.5 * sin(2 * t), 4 * sin(t), 3 * sin(t)), Spine=(-3 + 2 * sin(2 * t + 1), -6 * sin(t), -5 * sin(t)), Neck=(-20 + 3 * sin(2 * t + 1.6), 2 * sin(t), 1 * sin(t)),
                    Head=(16 - 3 * sin(2 * t + 1.6), 0, 1 * sin(t)), Jaw=(-3, 0, 0), Tail=(10, 10 * sin(t + .8), 0), Ridge=(3 * sin(2 * t + 2), 0, 3 * sin(t)), **feet)
    m.clip("walk", 46, walk).stride = 3.6

    def run(f):
        p = f / 32
        g = cos(2 * pi * (p - .88))
        feet = {paw: step(p - o, 9.2, .25, .85, 52, front=z) for paw, o, z in (("BL", 0, -.18), ("BR", .11, -.18), ("FL", .44, .05), ("FR", .55, .05))}
        return dict(at=(0, -.30 + .16 * cos(4 * pi * (p - .39)) + .10 * g, 0), Root=(10 * g + 3, 0, 2 * sin(2 * pi * p)), Spine=(-19 * g + 1, 0, -2 * sin(2 * pi * p)), Neck=(-9 + 8 * g, 0, 0), Head=(11 + 3 * g, 0, 0), Jaw=(-11 - 5 * g, 0, 0),
                    Tail=(-12 + 14 * g, 4 * sin(2 * pi * p), 0), Ridge=(12 + 6 * g, 0, 0), **feet)
    m.clip("run", 32, run).stride = 9.2

    c = m.clip("attack_bite", 78)
    c.key(0, **base)
    c.key(5, "out", at=(0, -.22, .15), Root=(-2, 0, 0), Spine=(-3, 0, 0), Neck=(-8, 6, 0), Head=(-4, 4, 0), Jaw=(-4, 0, 0))
    c.key(13, "out", at=(.10, -.30, .78), Root=(6, 6, 0), Spine=(7, 13, 5), Neck=(34, 24, 6), Head=(-24, 10, 16), Jaw=(-30, 0, 0), Tail=(-26, 0, 0), Ridge=(-24, 0, 0), FR=(0, 0, 0, 0), FL=(0, 0, 0, 0))
    c.key(9, FR=(0, 0, 0, 0))
    c.key(15, "out", FR=(.12, .25, .85, 48))
    c.key(33, "linear", at=(.12, -.38, .92), Root=(6, 7, 0), Spine=(8, 15, 6), Neck=(40, 28, 8), Head=(-28, 12, 20), Jaw=(-38, 0, 0), Tail=(-32, 0, 0), Ridge=(-28, 0, 0), FR=(.12, .18, .95, 52))
    for f in range(17, 34, 2):
        c.key(f, "linear", Ridge=(-26 + 2.2 * (-1) ** (f // 2), 0, 0))
    c.key(35, "in", at=(.06, -.20, .62), Neck=(26, 20, 6), Head=(-20, 8, 12), Ridge=(-20, 0, 0))
    c.key(35, "linear", Root=(4, 4, 0), Spine=(6, 8, 3))
    c.key(39, "linear", at=(0, -.30, -.55), Root=(-3, -2, 0), Spine=(-2, -3, 0), Neck=(-8, -4, 0), Head=(16, -2, 0), Jaw=(-46, 0, 0), FR=(.10, -.95, .25, 0), Tail=(14, 0, 0))
    c.key(41, "linear", at=(0, -.42, -.92), Root=(-6, -4, 0), Spine=(-6, -8, -3), Neck=(-14, -14, -6), Head=(6, -10, -12), Jaw=(2, 0, 0), FR=(.10, -1.05, 0, 0), Ridge=(8, 0, 0))
    # and tears sideways
    c.key(46, "out", at=(-.04, -.48, -.92), Root=(-6, -6, -2), Spine=(-7, -14, -5), Neck=(-14, -26, -12), Head=(2, -16, -24))
    c.key(56, "inout", at=(0, -.34, -.70), Root=(-4, -1, 0), Spine=(-4, 2, 0), Neck=(-10, 6, 2), Head=(2, 4, 4), Jaw=(-8, 0, 0), Tail=(8, 0, 0), Ridge=(4, 0, 0))
    c.key(54, FR=(.10, -1.05, 0, 0), FL=(0, 0, 0, 0))
    c.key(60, "linear", FR=(.05, -.5, .25, 20))
    c.key(65, "out", FR=(0, 0, 0, 0))
    c.key(78, "inout", **base)
    c.mark("release", 35).mark("hit1", 41).mark("trail_on", 37).mark("trail_off", 45).mark("recover", 54)

    # a bite at nothing, short of its mark, then the true one from the other side while you answer the first
    c = m.clip("attack_feint", 126)
    c.key(0, **base)
    c.key(8, "out", at=(0, -.30, .30), Neck=(-12, 8, 0), Head=(10, 6, 0))
    c.key(8, FL=(0, 0, 0, 0), FR=(0, 0, 0, 0))
    c.key(20, "out", at=(0, -.60, .60), Root=(4, 0, 0), Neck=(-24, 0, 0), Head=(26, 0, 0), Jaw=(-14, 0, 0), Ridge=(-24, 0, 0), Tail=(-30, 0, 0))
    c.key(28, "in", at=(0, -.10, -1.00), Root=(-6, 0, 0), Neck=(-4, 0, 0), Head=(4, 0, 0), Jaw=(-48, 0, 0), FR=(.08, -1.10, .60, 20), Tail=(12, 0, 0))
    c.key(31, "linear", at=(0, -.22, -1.15), Jaw=(2, 0, 0), Head=(12, 0, 0), FR=(.08, -1.10, .10, 0))
    c.key(45, "out", at=(-.10, -.45, .50), Root=(3, -6, 0), Spine=(4, -12, -4), Neck=(30, -22, -6), Head=(-18, -10, -14), Jaw=(-6, 0, 0), Ridge=(-20, 0, 0), Tail=(-20, 0, 0), FR=(0, 0, 0, 0))
    c.key(70, "linear", at=(-.14, -.58, .80), Root=(6, -8, 0), Spine=(8, -16, -6), Neck=(40, -28, -8), Head=(-28, -12, -20), Jaw=(-40, 0, 0), Ridge=(-32, 0, 0), Tail=(-36, 0, 0), FL=(-.12, .25, .90, 50))
    for f in range(48, 70, 2):
        c.key(f, "linear", Ridge=(-29 + 2.6 * (-1) ** (f // 2), 0, 0))
    c.key(76, "in", at=(-.06, -.20, .50), Neck=(26, -20, -6), Head=(-20, -8, -12))
    c.key(81, "linear", at=(0, -.44, -1.15), Root=(-7, 4, 0), Spine=(-6, 8, 3), Neck=(-14, 12, 6), Head=(6, 10, 12), Jaw=(2, 0, 0), Ridge=(10, 0, 0), Tail=(14, 0, 0), FL=(-.10, -1.05, 0, 0))
    c.key(79, "linear", Jaw=(-50, 0, 0))
    c.key(88, "out", at=(.04, -.50, -1.10), Neck=(-14, 26, 12), Head=(2, 16, 24))
    c.key(100, "inout", at=(0, -.34, -.75), Root=(-4, 1, 0), Spine=(-4, -2, 0), Neck=(-10, -6, -2), Head=(2, -4, -4), Jaw=(-8, 0, 0), Ridge=(4, 0, 0), Tail=(8, 0, 0))
    c.key(96, FL=(-.10, -1.05, 0, 0))
    c.key(104, "linear", FL=(-.05, -.5, .25, 20))
    c.key(110, "out", FL=(0, 0, 0, 0))
    c.key(126, "inout", **base)
    c.mark("release", 75).mark("hit1", 81).mark("trail_on", 77).mark("trail_off", 86).mark("recover", 96)

    c = m.clip("attack_lunge", 102)
    c.key(0, **base)
    c.key(6, "out", at=(0, .06, .10), Root=(2, 0, 0), Spine=(4, 0, 0), Neck=(8, 0, 0), Head=(4, 0, 0), Ridge=(-10, 0, 0))
    c.key(17, "inout", at=(0, -1.12, .55), Root=(-1, 0, 0), Spine=(-6, 0, 0), Neck=(-32, 0, 0), Head=(30, 0, 0), Jaw=(-12, 0, 0), Tail=(-78, 0, 0), Ridge=(-30, 0, 0))
    c.key(8, FL=(0, 0, 0, 0), FR=(0, 0, 0, 0), BL=(0, 0, 0, 0), BR=(0, 0, 0, 0), ride=(0, 0, 0))
    c.key(16, "out", FL=(-.22, -.45, 0, 0), FR=(.22, -.30, 0, 0), BL=(-.16, .10, 0, 0), BR=(.16, .30, 0, 0))
    c.key(33, "linear", at=(0, -1.24, .85), Root=(-2, 0, 0), Spine=(-7, 0, 0), Neck=(-34, 0, 0), Head=(32, 0, 0), Jaw=(-18, 0, 0), Tail=(-88, 0, 0), Ridge=(-34, 0, 0))
    for f in range(18, 34, 2):
        c.key(f, "linear", Ridge=(-31 + 2.4 * (-1) ** (f // 2), 0, 0))
    c.key(33, ride=(0, 0, 0), FL=(-.22, -.45, 0, 0), FR=(.22, -.30, 0, 0), BL=(-.16, .10, 0, 0), BR=(.16, .30, 0, 0))
    c.key(36, "in", at=(0, -.55, .20), Root=(14, 0, 0), Spine=(10, 0, 0), Neck=(-6, 0, 0), Head=(2, 0, 0), Jaw=(-24, 0, 0), Tail=(10, 0, 0), Ridge=(-10, 0, 0))
    c.key(37, "linear", FL=(-.05, -.6, .6, 20), FR=(.05, -.5, .5, 20))
    c.key(36, BL=(-.16, .10, 0, 30), BR=(.16, .30, 0, 30))
    c.key(39, "linear", ride=(1, 0, 0), BL=(-.05, 1.0, .25, 60), BR=(.05, 1.15, .30, 60))
    c.key(45, "out", at=(0, 1.75, -.25), Root=(12, 0, 0), Spine=(4, 0, 0), Neck=(2, 0, 0), Head=(-4, 0, 0), Jaw=(-40, 0, 0), Tail=(12, 0, 0), Ridge=(14, 0, 0), FL=(-.02, -1.25, .75, 0), FR=(.02, -1.15, .65, 0))
    c.key(53, "in", at=(0, .75, -.20), Root=(-9, 0, 0), Spine=(-5, 0, 0), Neck=(6, 0, 0), Head=(4, 0, 0), Jaw=(-46, 0, 0), Tail=(-14, 0, 0))
    c.key(52, ride=(1, 0, 0), BL=(-.05, .8, .5, 50), BR=(.05, .95, .5, 50))
    c.key(57, "linear", at=(0, -.62, -.20), Root=(-13, 0, 0), Spine=(-7, 0, 0), Neck=(-20, 0, 0), Head=(4, 0, 0), Jaw=(2, 0, 0), ride=(0, 0, 0), FL=(-.18, -.62, 0, 0), FR=(.18, -.50, 0, 0), BL=(-.05, .30, .75, 40), BR=(.05, .45, .85, 40), Ridge=(16, 0, 0))
    c.key(61, "out", at=(0, -1.02, -.18), Root=(-9, 0, 0), Spine=(-4, 0, 0), Neck=(-22, 8, 6), Head=(4, 8, 12), BL=(-.1, -.35, 0, 0), BR=(.1, -.15, 0, 0), Tail=(20, 0, 0))
    c.key(68, "inout", at=(0, -.90, -.12), Root=(-3, 0, 0), Neck=(-20, -10, -6), Head=(6, -8, -14), Ridge=(4, 0, 0))
    c.key(80, "inout", at=(0, -.38, 0), Root=(0, 0, 0), Spine=(0, 0, 0), Neck=(-10, 0, 0), Head=(4, 0, 0), Jaw=(-10, 0, 0), Tail=(8, 0, 0))
    for paw, a, was in (("FL", 72, (-.18, -.62)), ("BR", 77, (.1, -.15)), ("FR", 82, (.18, -.50)), ("BL", 87, (-.1, -.35))):
        c.key(a, **{paw: (*was, 0, 0)})
        c.key(a + 4, "linear", **{paw: (was[0] / 2, was[1] / 2, .25, 16)})
        c.key(a + 8, "out", **{paw: (0, 0, 0, 0)})
    c.key(102, "inout", **base)
    c.mark("release", 36).mark("hit1", 57).mark("trail_on", 50).mark("trail_off", 61).mark("recover", 68)

    home.wolf(m)
    reactions(m, {"Ridge": (12, 0, 0)}, dict(FL=(-.05, .35, .35, 25), FR=(.05, .05, .25, 15), BL=(-.05, -.30, .30, 15), BR=(.05, .05, .15, 10)))
    # the stones are three: the front one rises first
    def three(got, f=None):
        if "Ridge" in got:
            r = got.pop("Ridge")
            got.update(Ridge1=tuple(v * .8 for v in r), Ridge2=r, Ridge3=tuple(v * 1.25 for v in r))
        return got
    for c in m.clips:
        for i, w in enumerate((.8, 1, 1.25)):
            if "Ridge" in c.keys:
                c.keys[f"Ridge{i + 1}"] = [(a + (i if 0 < a < c.length - 2 else 0), e, tuple(x * w for x in v)) for a, e, v in c.keys["Ridge"]]
        c.keys.pop("Ridge", None)
        if c.fn:
            c.fn = lambda f, was=c.fn: three(was(f))
        for n in list(c.keys):
            c.keys[n].sort(key=lambda k: k[0])
    return m, m.clips
