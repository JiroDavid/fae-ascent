"""Slime. It has no arms to warn with, so its whole shape does: flat and wide is loaded, tall and thin is let go.
bump: the crown tips back and the mouth gapes, then all of it snaps shut forward. pounce: flat as a plate, trembling, then
the jump. The sword it swallowed is late to everything."""
from math import cos, pi, sin

import json
import os

import home
import skeleton as S
from loose import Clip as Loose, flat, swing

SPRINGS = (("Top", ("Root",), 3.4, 0.24, 0.50, 11), ("Core", ("Root", "Top"), 4.6, 0.13, 1.1, 34))
SHUT, SQUINT = (-130, 0, 0), (-34, 0, 0)


def make(joints):
    clips = []
    skeleton = S.Skeleton(joints)
    with open(os.path.join(S.HERE, "work", "slime.points.json")) as f:
        foot = json.load(f)["Body"]

    def lowest(frame):
        body = skeleton.pose(frame)["Body"]
        return min(body.point(q)[1] for q in foot)

    def new(name, length, fn=None):
        c = Loose(name, length, SPRINGS, 1.15)
        c.fn, c.stiff, c.lowest = fn, ("Top", "Core"), lowest if name != "death" else None
        clips.append(c)
        return c

    def eyes(c, *keys):
        for f, v, ease in keys:
            c.key(f, ease, RightEye=v, LeftEye=v)

    # ------------------------------------------------ rest and ways to go
    def idle(f):
        t = 2 * pi * f / 156
        breath = 1 + .045 * sin(2 * t)
        return {"size": flat(breath), "Top": (1.5 * sin(2 * t - .9), 5 * sin(t), 3.0 * sin(t + .6)), "Root": (0, 0, 1.2 * sin(t))}
    c = new("idle", 156, idle)
    eyes(c, (0, (0, 0, 0), "linear"), (96, (0, 0, 0), "linear"), (100, SHUT, "in"), (103, SHUT, "linear"), (110, (0, 0, 0), "out"),
         (116, (0, 0, 0), "linear"), (119, SHUT, "in"), (125, (0, 0, 0), "out"), (156, (0, 0, 0), "linear"))

    def hops(length, stride, ground, high, squat, reach, lean):
        """On the ground it stays where it landed; in the air it catches up and more."""
        def at(f):
            p = (f / length) % 1
            half = stride * ground / 2
            if p < ground:
                q = p / ground
                load = sin(pi * q) ** 1.3
                tall = 1 - squat * load + reach * .55 * max(0, q - .75) * 4 * (1 - load)
                return {"at": (0, 0, -half + 2 * half * q), "size": flat(tall, 1 + .10 * load), "Root": (lean * (q - .5) * -2.0, 0, 0),
                        "Top": (10 * load + 5 - 13 * q, 0, 0)}
            q = (p - ground) / (1 - ground)
            return {"at": (0, high * 4 * q * (1 - q), swing(stride, ground, q)), "size": flat(1 + reach * .55 * (1 - q) + reach * .5 * sin(pi * q) * (1 - q), 1),
                    "Root": (-lean + 2 * lean * q, 0, 0), "Top": (-8 + 13 * q, 0, 0)}
        return at
    c = new("walk", 54, hops(54, 2.9, .56, .42, .20, .22, 2))
    c.stride = 2.9
    eyes(c, (0, (0, 0, 0), "linear"), (54, (0, 0, 0), "linear"))
    c = new("run", 38, hops(38, 5.0, .34, 1.35, .32, .40, 4))
    c.stride = 5.0
    eyes(c, (0, SQUINT, "linear"), (38, SQUINT, "linear"))

    # ------------------------------------------------ attacks
    c = new("attack_bump", 90)
    c.key(0, size=(1, 1, 1), at=(0, 0, 0), Root=(0, 0, 0), Top=(0, 0, 0))
    c.key(6, "out", size=flat(.86), Root=(-6, 0, 0), Top=(-8, 0, 0))
    c.key(17, "out", at=(0, 0, .55), size=flat(1.12, .92), Root=(9, 0, 0), Top=(30, 0, 0))
    c.key(32, "linear", at=(0, 0, .68), size=flat(1.17, .90), Root=(11, 0, 0), Top=(37, 0, 0))
    c.key(35, "in", at=(0, 0, .60), size=flat(.92, 1.0), Root=(6, 0, 0), Top=(34, 0, 0))
    c.key(39, "linear", at=(0, .25, -.35), size=flat(.98, 1.34), Root=(-9, 0, 0), Top=(30, 0, 0))
    c.key(42, "out", at=(0, .10, -.95), size=flat(.90, 1.46), Root=(-11, 0, 0), Top=(-9, 0, 0))
    c.key(47, "out", at=(0, 0, -.92), size=flat(.74, 1.30), Root=(-8, 0, 0), Top=(-15, 0, 0))
    c.key(58, "inout", at=(0, 0, -.55), size=flat(.86, 1.12), Root=(-7, 0, 0), Top=(-10, 0, 0))
    c.key(74, "inout", at=(0, 0, -.10), size=(1, 1, 1), Root=(2, 0, 0), Top=(2, 0, 0))
    c.key(90, "inout", at=(0, 0, 0), size=(1, 1, 1), Root=(0, 0, 0), Top=(0, 0, 0))
    c.shake(47, .12, 3.6, 4.5)
    eyes(c, (0, (0, 0, 0), "linear"), (8, SQUINT, "out"), (32, (18, 0, 0), "inout"), (38, (18, 0, 0), "linear"), (41, (-46, 0, 0), "linear"), (52, (-46, 0, 0), "linear"), (62, (0, 0, 0), "out"))
    c.mark("release", 35).mark("hit1", 42).mark("trail_on", 37).mark("trail_off", 46).mark("recover", 56)

    c = new("attack_pounce", 126)
    c.key(0, size=(1, 1, 1), at=(0, 0, 0), Root=(0, 0, 0), Top=(0, 0, 0))
    c.key(8, "out", size=flat(1.14), at=(0, 0, 0), Top=(-6, 0, 0))
    c.key(24, "inout", size=flat(.56), at=(0, 0, .12), Root=(0, 0, 0), Top=(10, 0, 0))
    c.key(44, "linear", size=flat(.47), at=(0, 0, .22), Root=(3, 0, 0), Top=(13, 0, 0))
    c.key(48, "in", size=flat(.60), at=(0, 0, .15), Root=(-8, 0, 0), Top=(0, 0, 0))
    c.key(52, "linear", size=flat(1.42), at=(0, 1.35, -.10), Root=(-20, 0, 0), Top=(-6, 0, 0))
    c.key(61, "out", size=flat(1.12), at=(0, 4.1, 0), Root=(-6, 0, 0), Top=(6, 0, 0))
    c.key(65, "linear", size=flat(1.0), at=(0, 4.0, 0), Root=(4, 0, 0), Top=(18, 0, 0))
    c.key(73, "in", size=flat(1.26), at=(0, .75, 0), Root=(0, 0, 0), Top=(12, 0, 0))
    c.key(75, "linear", size=flat(.74), at=(0, 0, 0), Root=(0, 0, 0), Top=(-8, 0, 0))
    c.key(79, "out", size=flat(.46), at=(0, 0, 0), Top=(-14, 0, 0))
    c.key(86, "inout", size=flat(.60), Top=(-8, 0, 0))
    c.key(98, "inout", size=flat(1.05), at=(0, 0, 0), Top=(3, 0, 0))
    c.key(112, "inout", size=(1, 1, 1), Top=(0, 0, 0), Root=(0, 0, 0))
    c.shake(98, .09, 3.2, 4.0)
    for f in range(26, 46, 2):
        c.key(f, "linear", tremble=(0, 0, 0 if f in (26, 44) else 1.6 * (-1) ** (f // 2)))
    eyes(c, (0, (0, 0, 0), "linear"), (20, SQUINT, "inout"), (47, SQUINT, "linear"), (52, (16, 0, 0), "out"), (72, (16, 0, 0), "linear"), (76, SHUT, "in"), (90, SHUT, "linear"),
         (99, (0, 0, 0), "out"))
    c.mark("release", 48).mark("hit1", 75).mark("recover", 86)

    # it draws itself up, flattens, leaps high enough to be seen over whoever stands there, and comes down as a plate
    c = new("attack_quake", 138)
    c.key(0, size=(1, 1, 1), at=(0, 0, 0), Root=(0, 0, 0), Top=(0, 0, 0))
    c.key(11, "out", size=flat(1.30), Top=(-10, 0, 0))
    c.key(28, "inout", size=flat(.52), Root=(2, 0, 0), Top=(12, 0, 0))
    c.key(50, "linear", size=flat(.42), at=(0, 0, .15), Root=(4, 0, 0), Top=(16, 0, 0))
    for f in range(30, 50, 2):
        c.key(f, "linear", tremble=(0, 0, 0 if f in (30, 48) else 2.2 * (-1) ** (f // 2)))
    c.key(56, "in", size=flat(.62), Root=(-6, 0, 0), Top=(0, 0, 0))
    c.key(61, "linear", size=flat(1.55), at=(0, 2.2, 0), Root=(-12, 0, 0))
    c.key(72, "out", size=flat(1.20), at=(0, 6.2, 0), Root=(0, 0, 0), Top=(10, 0, 0))
    c.key(79, "linear", size=flat(.90), at=(0, 6.8, 0), Root=(10, 0, 0), Top=(20, 0, 0))
    c.key(83, "in", size=flat(1.35), at=(0, 4.6, 0), Root=(0, 0, 0), Top=(-6, 0, 0))
    c.key(87, "linear", size=flat(.30), at=(0, 0, 0), Top=(-16, 0, 0))
    c.key(92, "out", size=flat(.26), Top=(-12, 0, 0))
    c.key(103, "inout", size=flat(1.22), Top=(6, 0, 0))
    c.key(114, "inout", size=flat(.84), Top=(-3, 0, 0))
    c.key(126, "inout", size=flat(1.05), Top=(1, 0, 0))
    c.key(138, "inout", size=(1, 1, 1), at=(0, 0, 0), Root=(0, 0, 0), Top=(0, 0, 0))
    c.shake(87, .16, 4.0, 4.0)
    eyes(c, (0, (0, 0, 0), "linear"), (24, SQUINT, "inout"), (55, SQUINT, "linear"), (60, (16, 0, 0), "out"), (83, (16, 0, 0), "linear"), (87, SHUT, "in"), (108, SHUT, "linear"),
         (118, (0, 0, 0), "out"))
    c.mark("release", 81).mark("hit1", 87).mark("recover", 108)

    # ------------------------------------------------ blows. way: where its body goes, x right and z back
    ways = {"front": (0, 1), "back": (0, -1), "left": (1, 0), "right": (-1, 0)}
    for side, (x, z) in ways.items():
        c = new("hit_light_" + side, 21)
        dent = lambda k: (1 - .24 * k * abs(x) + .10 * k * abs(z), 1 + .10 * k, 1 - .24 * k * abs(z) + .10 * k * abs(x))
        tip = lambda a: (a * z, 0, -a * x)
        c.key(0, size=(1, 1, 1), at=(0, 0, 0), Root=(0, 0, 0), Top=(0, 0, 0))
        c.key(2, "linear", size=dent(1), at=(.34 * x, 0, .34 * z), Root=tip(7), Top=tip(26))
        c.key(5, "out", size=dent(.7), at=(.42 * x, 0, .42 * z), Root=tip(7), Top=tip(21))
        c.key(12, "inout", size=flat(.93), at=(.12 * x, 0, .12 * z), Root=tip(-3), Top=tip(-9))
        c.key(21, "inout", size=(1, 1, 1), at=(0, 0, 0), Root=(0, 0, 0), Top=(0, 0, 0))
        eyes(c, (0, (0, 0, 0), "linear"), (2, SHUT, "linear"), (11, SHUT, "linear"), (17, (0, 0, 0), "out"))

        c = new("hit_heavy_" + side, 48)
        c.key(0, size=(1, 1, 1), at=(0, 0, 0), Root=(0, 0, 0), Top=(0, 0, 0))
        c.key(2, "linear", size=dent(1.35), at=(.55 * x, .10, .55 * z), Root=tip(12), Top=tip(36))
        c.key(7, "out", size=dent(1.1), at=(1.0 * x, .34, 1.0 * z), Root=tip(18), Top=tip(32))
        c.key(13, "in", size=flat(.66), at=(1.15 * x, 0, 1.15 * z), Root=tip(8), Top=tip(12))
        c.key(21, "inout", size=flat(1.10), at=(1.0 * x, 0, 1.0 * z), Root=tip(-7), Top=tip(-17))
        c.key(32, "inout", size=flat(.95), at=(.5 * x, 0, .5 * z), Root=tip(2), Top=tip(7))
        c.key(48, "inout", size=(1, 1, 1), at=(0, 0, 0), Root=(0, 0, 0), Top=(0, 0, 0))
        eyes(c, (0, (0, 0, 0), "linear"), (2, SHUT, "linear"), (24, SHUT, "linear"), (31, (0, 0, 0), "out"))

    c = new("stagger", 48)
    c.key(0, size=(1, 1, 1), at=(0, 0, 0), Root=(0, 0, 0), Top=(0, 0, 0))
    c.key(3, "out", size=flat(1.14), at=(0, 0, .35), Root=(12, 0, 0), Top=(20, 0, 0))
    c.key(12, "inout", size=flat(.84), at=(.12, 0, .45), Root=(0, 0, -8), Top=(2, 8, -20))
    c.key(23, "inout", size=flat(.90), at=(-.14, 0, .36), Root=(0, 0, 8), Top=(-12, -8, 20))
    c.key(34, "inout", size=flat(.86), at=(.08, 0, .22), Root=(0, 0, -5), Top=(4, 5, -14))
    c.key(48, "inout", size=flat(.90), at=(0, 0, .10), Root=(0, 0, 2), Top=(-9, 0, 5))
    eyes(c, (0, (0, 0, 0), "linear"), (3, (14, 0, 0), "out"), (12, (14, 40, 0), "inout"), (23, (14, -40, 0), "inout"), (34, (0, 30, 0), "inout"), (48, SQUINT, "inout"))

    # the last of its strength: it runs down into itself, the crown hangs forward and shows the hilt
    c = new("kneel", 18)
    c.key(0, size=(1, 1, 1), Root=(0, 0, 0), Top=(0, 0, 0))
    c.key(3, "out", size=flat(1.12), Root=(5, 0, 0), Top=(12, 0, 0))
    c.key(12, "in", size=flat(.54), Root=(-4, 0, 3), Top=(-20, 0, 7))
    c.key(18, "out", size=flat(.62), Root=(-3, 0, 3), Top=(-17, 0, 8))
    eyes(c, (0, (0, 0, 0), "linear"), (4, SHUT, "in"), (9, SHUT, "linear"), (18, (-62, 0, 0), "out"))

    # ------------------------------------------------ off the ground
    puddle = {"size": flat(.55), "Root": (6, 0, 0), "Top": (24, 0, -6)}
    c = new("launched", 37)
    c.key(0, size=(1, 1, 1), at=(0, 0, 0), Root=(0, 0, 0), Top=(0, 0, 0), spin=(1, 0, 0))
    c.key(2, "linear", size=flat(.72), at=(0, .3, 0), Root=(8, 0, 0), Top=(12, 0, 0))
    c.key(6, "out", size=flat(1.14), at=(0, 2.4, 0), Root=(48, 0, 0), Top=(16, 0, 0))
    c.key(16, "out", size=(1, 1, 1), at=(0, 5.0, 0), Root=(178, 0, 10), Top=(16, 0, 0))
    c.key(20, "linear", size=(1, 1, 1), at=(0, 4.8, 0), Root=(236, 0, 8), Top=(12, 0, 0))
    c.key(30, "in", size=flat(1.05), at=(0, .30, 0), Root=(356, 0, 0), Top=(18, 0, 0))
    c.key(33, "out", size=flat(.42), at=(0, 0, 0), Root=(366, 0, 0), Top=(28, 0, -6))
    c.key(37, "inout", size=puddle["size"], at=(0, 0, 0), Root=(366, 0, 0), Top=puddle["Top"])
    eyes(c, (0, (0, 0, 0), "linear"), (2, SHUT, "linear"), (8, (16, 0, 0), "out"), (29, (16, 0, 0), "linear"), (32, SHUT, "in"))

    def downed(f):
        t = 2 * pi * f / 90
        return {"size": flat(.55 + .025 * sin(t)), "Root": (6, 0, 0), "Top": (24 + 2 * sin(t - .8), 0, -6)}
    c = new("downed", 90, downed)
    eyes(c, (0, SHUT, "linear"), (90, SHUT, "linear"))

    c = new("rise", 36)
    c.key(0, size=puddle["size"], at=(0, 0, 0), Root=puddle["Root"], Top=puddle["Top"])
    c.key(7, "inout", size=flat(.46), at=(0, 0, 0), Root=(2, 0, 0), Top=(10, 0, 0))
    c.key(15, "out", size=flat(1.26), at=(0, .35, 0), Root=(-3, 0, 0), Top=(-6, 0, 0))
    c.key(22, "in", size=flat(.80), at=(0, 0, 0), Root=(0, 0, 0), Top=(0, 0, 0))
    c.key(29, "inout", size=flat(1.06), Top=(2, 0, 0))
    c.key(36, "inout", size=(1, 1, 1), at=(0, 0, 0), Root=(0, 0, 0), Top=(0, 0, 0))
    eyes(c, (0, SHUT, "linear"), (10, SHUT, "linear"), (15, (10, 0, 0), "out"), (36, (0, 0, 0), "inout"))

    c = new("slammed", 8)
    c.key(0, size=(1, 1, 1), at=(0, 0, 0), Root=(0, 0, 0), Top=(0, 0, 0))
    c.key(2, "linear", size=flat(1.12, 1.1), Root=(-14, 0, 0), Top=(-16, 0, 0))
    c.key(4, "linear", size=flat(.42), Root=(-5, 0, 0), Top=(-14, 0, 0))
    c.key(8, "out", size=flat(.54), Root=(-4, 0, 0), Top=(-10, 0, 0))
    eyes(c, (0, (0, 0, 0), "linear"), (2, SHUT, "linear"))

    def pinned(f):
        t = 2 * pi * f / 60
        return {"size": flat(1.10 + .03 * sin(4 * t)), "at": (0, 0, .15), "Root": (9, 0, 2.5 * sin(3 * t)), "Top": (15 + 2 * sin(2 * t), 5 * sin(3 * t), 5 * sin(3 * t - .9))}
    c = new("pinned", 60, pinned)
    eyes(c, (0, (14, 0, 0), "linear"), (60, (14, 0, 0), "linear"))

    # it swells once, gives way, and the sword it carried falls over in what is left
    c = new("death", 54)
    c.key(0, size=(1, 1, 1), at=(0, 0, 0), Root=(0, 0, 0), Top=(0, 0, 0), Core=(0, 0, 0))
    c.key(3, "out", size=flat(.80), at=(0, 0, .25), Root=(10, 0, 0), Top=(16, 0, 0))
    c.key(16, "inout", size=(1.10, 1.20, 1.10), at=(0, 0, .3), Root=(3, 0, 0), Top=(6, 0, 0), Core=(0, 0, 0))
    c.key(21, "linear", size=(1.13, 1.24, 1.13), at=(0, 0, .3), Core=(0, 0, 0))
    c.key(31, "in", size=(1.36, .50, 1.36), at=(0, -.12, .3), Root=(0, 0, 0), Top=(0, 0, 0), Core=(8, 0, -14))
    c.key(42, "in", size=(1.52, .36, 1.52), at=(0, -.22, .3), Core=(0, 0, -30))
    c.key(46, "out", size=(1.55, .34, 1.55), at=(0, -.25, .3), Core=(0, 0, -22))
    c.key(54, "inout", size=(1.58, .32, 1.58), at=(0, -.28, .3), Core=(0, 0, -26))
    eyes(c, (0, (0, 0, 0), "linear"), (3, SHUT, "linear"), (12, (18, 0, 0), "out"), (21, (18, 0, 0), "linear"), (28, SHUT, "in"))
    home.slime(new, eyes)
    return None, clips
