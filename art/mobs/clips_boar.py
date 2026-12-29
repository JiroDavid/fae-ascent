"""Bristle Boar. gore: head dropped low to one side, shoulder in, then the tusk hooks up and across. charge: it backs off
and paws the ground with the shield down, then runs; it cannot turn and ploughs to a stop."""
from math import cos, pi, sin

import home
from fourleg import ZERO, Animal, reactions, step
from loose import EASE

SPRINGS = (("Tail", ("Root",), 3.2, 0.18, 0.5, 40), ("Shield", ("Root", "Spine", "Neck", "Head"), 6.5, 0.16, 0.10, 4))


def make(joints):
    m = Animal("boar", joints, SPRINGS, 3.6, 5.5)
    m.sinks = ("Head",)     # the neck holds tusk and sword out of the ground, not the whole boar
    m.gives = {"Chest": .40}        # the bark of the yoke breaks into the ground
    base = dict(ZERO)

    def idle(f):
        t = 2 * pi * f / 180
        sniff = max(0, sin(t)) ** 2
        return dict(at=(.05 * sin(t), -.06 + .03 * sin(2 * t), 0), Root=(.5 * sin(2 * t), 0, 1.0 * sin(t)), Spine=(1.0 * sin(2 * t - .5), 0, 0), Neck=(-3 - 13 * sniff, 7 * sin(t - 1), 0),
                    Head=(-2 - 6 * sniff + 2.5 * sniff * sin(12 * t), 9 * sin(t - 1), 3 * sin(t)), Jaw=(-3 - 5 * sniff * abs(sin(6 * t)), 0, 0), Tail=(6, 14 * sin(3 * t), 0))
    m.clip("idle", 180, idle)

    def walk(f):
        p = f / 50
        t = 2 * pi * p
        feet = {paw: step(p + o, 3.0, .60, .34, 34) for paw, o in (("BL", 0), ("FL", .72), ("BR", .5), ("FR", .22))}
        return dict(at=(.10 * sin(t), -.16 + .06 * sin(2 * t), 0), Root=(1.2 * sin(2 * t), 3 * sin(t), 4 * sin(t)), Spine=(1.5 * sin(2 * t + 1), -4 * sin(t), -6 * sin(t)), Neck=(-5 + 3.5 * sin(2 * t + 1.4), 0, 2 * sin(t)),
                    Head=(-2 + 3 * sin(2 * t + .4), 2 * sin(t), 0), Tail=(8, 12 * sin(t), 0), **feet)
    m.clip("walk", 50, walk).stride = 3.0

    def gallop(p, stride=6.4, down=1.0, share=.27):
        g = cos(2 * pi * (p - .88))
        feet = {paw: step(p - o, stride, share, .62, 48, front=z) for paw, o, z in (("BL", 0, -.10), ("BR", .10, -.10), ("FL", .46, .05), ("FR", .56, .05))}
        return dict(at=(0, -.22 + .20 * cos(4 * pi * (p - .40)) + .05 * g, 0), Root=(9 * g - 2, 0, 3 * sin(2 * pi * p)), Spine=(-12 * g, 0, -3 * sin(2 * pi * p)), Neck=(-9 * down + 6 * g, 0, 0), Head=(-9 * down + 3 * g, 0, 0), Jaw=(-4, 0, 0),
                    Tail=(-30 + 16 * g, 8 * sin(2 * pi * p), 0), **feet)
    m.clip("run", 30, lambda f: gallop(f / 30, down=.5)).stride = 6.4

    c = m.clip("attack_gore", 84)
    c.key(0, **base)
    c.key(5, "out", at=(0, .02, -.10), Root=(1, 0, 0), Spine=(3, 0, 0), Neck=(8, -4, 0), Head=(6, 0, 0))
    c.key(14, "out", at=(.18, -.36, .62), Root=(-3, -9, -4), Spine=(-7, -12, -7), Neck=(-18, -20, -16), Head=(-16, -14, -32), Jaw=(-12, 0, 0), Tail=(-34, 0, 0))
    c.key(30, "linear", at=(.22, -.46, .80), Root=(-4, -11, -5), Spine=(-9, -14, -8), Neck=(-20, -23, -19), Head=(-18, -16, -38), Jaw=(-16, 0, 0), Tail=(-40, 0, 0))
    c.key(33, "in", at=(.14, -.40, .50), Root=(-3, -6, -3), Spine=(-7, -9, -5), Neck=(-20, -16, -14), Head=(-20, -12, -34))
    c.key(37, "linear", at=(0, -.24, -.50), Root=(1, 1, 0), Spine=(0, 3, 2), Neck=(-6, 8, 4), Head=(-4, 8, 2), Jaw=(-20, 0, 0))
    c.key(39, "linear", at=(-.05, -.18, -.85), Root=(3, 6, 3), Spine=(8, 11, 6), Neck=(16, 18, 12), Head=(18, 14, 20), Jaw=(-6, 0, 0), Tail=(20, 0, 0))
    c.key(44, "out", at=(-.08, -.16, -.88), Root=(5, 8, 4), Spine=(12, 14, 8), Neck=(26, 24, 16), Head=(24, 18, 28))
    c.key(55, "inout", at=(-.04, -.20, -.70), Root=(1, 4, 2), Spine=(0, 6, 3), Neck=(-4, 8, 6), Head=(-6, 4, 8), Jaw=(-8, 0, 0))
    c.key(68, "inout", at=(0, -.12, -.30), Root=(0, 0, 0), Spine=(0, 0, 0), Neck=(-8, -4, -2), Head=(-4, -4, -4), Tail=(6, 0, 0))
    c.key(33, FL=(0, 0, 0, 0), FR=(0, 0, 0, 0))
    c.key(8, FR=(0, 0, 0, 0)).key(11, "linear", FR=(.12, .12, .28, 20)).key(15, "out", FR=(.22, .28, 0, 0)).key(33, "linear", FR=(.22, .28, 0, 0))
    c.key(36, "linear", FR=(.12, -.45, .30, 10)).key(39, "linear", FR=(.05, -1.0, 0, 0)).key(56, FR=(.05, -1.0, 0, 0)).key(60, "linear", FR=(0, -.5, .25, 16)).key(65, "out", FR=(0, 0, 0, 0))
    c.key(84, "inout", **base)
    c.mark("release", 33).mark("hit1", 39).mark("trail_on", 36).mark("trail_off", 44).mark("recover", 52)

    # charge: 0-60 the warning, 60-114 the run (46 studs), then the skid
    def charge(f):
        def mix(a, b, w):
            return {k: tuple(p + (q - p) * w for p, q in zip((*a.get(k, ZERO.get(k, (0,) * len(v))),), v)) for k, v in b.items()}
        ready = dict(ZERO, at=(0, -.52, .95), Root=(-3, 0, 0), Spine=(-9, 0, 0), Neck=(-20, 0, 0), Head=(-26, 0, 0), Jaw=(-8, 0, 0), Tail=(-64, 0, 0), BL=(-.12, .35, 0, 0), BR=(.12, .15, 0, 0), FL=(-.14, -.10, 0, 0), FR=(.05, 0, 0, 0))
        if f <= 60:
            if f < 6:
                return mix(ZERO, dict(ZERO, at=(0, .05, -.08), Neck=(10, 0, 0), Head=(8, 0, 0), Root=(2, 0, 0)), EASE["out"](f / 6))
            w = EASE["inout"](min(1, (f - 6) / 11))
            now = mix(dict(ZERO, at=(0, .05, -.08), Neck=(10, 0, 0), Head=(8, 0, 0), Root=(2, 0, 0)), ready, w)
            # two scrapes with the right hoof, the head nods with them
            for start in (18, 36):
                q = (f - start) / 18
                if 0 <= q <= 1:
                    if q < .35:
                        r = q / .35
                        now["FR"] = (.05, -.75 * r, .95 * sin(pi * r * .55), 24 * r)
                    elif q < .72:
                        r = (q - .35) / .37
                        now["FR"] = (.05, -.75 + 1.65 * r ** 1.3, .95 * max(0, 1 - r * 5), 24 + 20 * r)
                    else:
                        r = (q - .72) / .28
                        now["FR"] = (.05, .90 * (1 - r), .22 * sin(pi * r), 44 * (1 - r))
                    n = sin(pi * q)
                    now["Neck"] = (now["Neck"][0] - 7 * n, 0, 5 * n)
                    now["at"] = (now["at"][0] - .10 * n, now["at"][1] - .08 * n, now["at"][2])
            if f > 54:
                w = EASE["in"]((f - 54) / 6)
                now = mix(now, dict(gallop(0.0, 9.5, 1, .18), at=(0, -.60, .55)), w)
            return now
        # the run: 46 studs in 0.9 s, five and a half bounds of 9.5
        p = (f - 60) / 11.2
        if f <= 114:
            g = gallop(p, 9.5, 1.5, .18)
            w = min(1, (f - 60) / 5)
            g["at"] = (0, g["at"][1] - .38 * (1 - w), .55 * (1 - w) - .25 * w)
            g["Shield"] = (0, 0, 0)
            return g
        brake = dict(ZERO, at=(0, -.62, .55), Root=(9, 0, 5), Spine=(-4, 14, 5), Neck=(6, 16, 4), Head=(4, 14, 4), Jaw=(-18, 0, 0), Tail=(30, 0, 0), FL=(-.30, -.95, 0, 0), FR=(.36, -.75, 0, 0), BL=(-.20, -.40, 0, 0), BR=(.24, -.65, 0, 0))
        stop = dict(ZERO, at=(0, -.30, .12), Root=(-1, 0, 0), Spine=(-5, 4, 0), Neck=(-16, 6, 4), Head=(-6, 4, 6), Jaw=(-14 - 5 * sin(f * .5), 0, 0), Tail=(20, 0, 0), FL=(-.30, -.55, 0, 0), FR=(.36, -.35, 0, 0), BL=(-.20, -.10, 0, 0), BR=(.24, -.30, 0, 0))
        if f <= 121:
            return mix(gallop(54 / 11.2, 9.5, 1.5, .18), brake, EASE["out"]((f - 114) / 7))
        if f <= 142:
            got = mix(brake, stop, EASE["inout"]((f - 121) / 21))
            return got
        # winded: two heavy breaths, a shake, then the hooves back under it one by one
        w = EASE["inout"](max(0, min(1, (f - 150) / 28)))
        got = mix(stop, ZERO, w)
        b = sin((f - 142) / 38 * 4 * pi) * (1 - w)
        got["Spine"] = (got["Spine"][0] + 3 * b, got["Spine"][1], got["Spine"][2])
        s = sin((f - 146) * 1.05) * max(0, 1 - abs(f - 154) / 9)
        got["Head"] = (got["Head"][0], got["Head"][1], got["Head"][2] + 17 * s)
        got["Neck"] = (got["Neck"][0], got["Neck"][1], got["Neck"][2] + 9 * s)
        for i, paw in enumerate(("FL", "BR", "FR", "BL")):
            r = max(0, min(1, (f - 148 - 7 * i) / 8))
            a = stop[paw]
            got[paw] = (a[0] * (1 - r), a[1] * (1 - r), .22 * sin(pi * r), 12 * sin(pi * r))
        return got
    c = m.clip("attack_charge", 180, charge)
    c.mark("release", 60).mark("trail_on", 60).mark("trail_off", 114).mark("recover", 114)

    home.boar(m)
    reactions(m, {}, dict(FL=(-.05, .30, .30, 25), FR=(.05, .05, .20, 15), BL=(-.05, -.25, .25, 15), BR=(.05, .05, .10, 10)), stiff=.6, side=-1, lie=100, drop=-2.0, fly=4.2, call=16, bow=.46)
    for c in m.clips:
        for n in list(c.keys):
            c.keys[n].sort(key=lambda k: k[0])
    return m, m.clips
