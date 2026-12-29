"""What the ordinary enemies do at home while nobody is near (src/shared/Data/HomeLife.luau has the places). home_<act>
loops, up_<act> or up is the start-up when somebody is noticed. Where a prop stands is measured from the place of the slot
in the units of each creature: the bone of the wolf, the skin of the drum, the blade in the block."""
from math import cos, exp, pi, sin

from fourleg import ZERO
from loose import flat, swing


def wave(f, length, n=1, late=0.0):
    return sin(2 * pi * n * f / length - late)


def bump(f, a, b, c, d):
    """0, up from a to b, 1, down from c to d."""
    s = lambda t: t * t * (3 - 2 * t)
    if f <= a or f >= d:
        return 0
    return s((f - a) / (b - a)) if f < b else 1 if f <= c else s((d - f) / (d - c))


def between(p, q, x):
    return tuple(between(a, b, x) for a, b in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * x


def both(a, b, x):
    return {k: between(a[k], b[k], x) for k in a}


# ---------------------------------------------------------------- wolf

SPHINX = dict(at=(0, -1.42, .15), Root=(0, 0, 0), Spine=(-1, 0, 0), Tail=(20, 0, 0), FL=(-.08, -.75, 0, 0), FR=(.08, -.62, 0, 0), BL=(-.30, -.55, 0, 0), BR=(.30, -.55, 0, 0), Ridge=(4, 0, 0))
CURLED = dict(at=(.35, -2.1, .1), Root=(0, 0, -78), Spine=(-20, 0, 6), Neck=(-40, 0, 6), Head=(-34, 0, 8), Jaw=(-2, 0, 0), Tail=(46, 0, 0), ride=(1, 0, 0), spin=(1, 0, 0), FL=(-.05, -.15, .75, 40), FR=(.05, -.40, .55, 30), BL=(-.05, -.80, .70, 20), BR=(.05, -.95, .50, 15), Ridge=(6, 0, 0))


def wolf(m):
    base = dict(ZERO, Ridge=(0, 0, 0))

    def sleep(f):
        b = wave(f, 300, 2)
        # it runs a little in its dream
        dream = bump(f, 170, 180, 205, 222)
        twitch = dream * sin(2 * pi * f / 9)
        x, y, z = CURLED["at"]
        run = lambda k: dream * .16 * sin(2 * pi * f / 13 + k)
        return dict(CURLED, at=(x, y + .03 * b, z), Spine=(-20 + 2.4 * b, 0, 6), Neck=(-40 + 1.8 * wave(f, 300, 2, .7), 0, 6), Head=(-34 + 2 * twitch, 3 * twitch, 8), Jaw=(-2 - 5 * dream, 0, 0), Tail=(46 + 5 * dream * wave(f, 60), 0, 0),
                    FL=(-.05, -.15 + run(0), .75, 40), FR=(.05, -.40 + run(2), .55, 30), BL=(-.05, -.80 + run(3), .70, 20), BR=(.05, -.95 + run(5), .50, 15), Ridge=(6 + 4 * b, 0, 0))
    c = m.clip("home_sleep", 300, sleep)
    c.lies = True

    def gnaw(f):
        # held between the paws, cracked first on one side of the jaw and then on the other
        side = -1 if f < 120 else 1
        on = bump(f % 120, 4, 20, 96, 114)
        bite = max(0, sin(2 * pi * f / 20)) * on
        tug = bump(f, 84, 90, 94, 106) + bump(f, 204, 210, 214, 226)
        look = bump(f, 222, 229, 232, 240)
        return dict(SPHINX, at=(.05 * side * on, -1.42 + .03 * wave(f, 240, 4), .15 + .10 * tug), Spine=(-4 + 3 * tug, 0, 3 * side * on), Neck=(-40 + 3 * bite + 14 * tug + 10 * look, 7 * side * on, 8 * side * on),
                    Head=(-8 - 4 * bite + 10 * tug + 10 * look, 10 * side * on, 34 * side * on), Jaw=(-26 * bite - 5, 0, 0), Tail=(20, 12 * wave(f, 240, 2), 0), FL=(-.05, -.95, 0, 0), FR=(.05, -.88, 0, 0), Ridge=(4 + 5 * tug, 0, 0))
    m.clip("home_gnaw", 240, gnaw).lies = True

    sit = dict(at=(0, -1.22, .55), Root=(36, 0, 0), Spine=(-6, 0, 0), Neck=(-10, 0, 0), Head=(-19, 0, 0), Jaw=(-3, 0, 0), Tail=(-31, 0, 0), FL=(.04, .18, 0, 0), FR=(-.04, .26, 0, 0), BL=(-.24, -.86, 0, 0), BR=(.24, -.80, 0, 0), Ridge=(0, 0, 0))
    c = m.clip("home_howl", 480)
    c.key(0, **sit)
    c.key(46, "inout", Neck=(-6, 22, 0), Head=(-16, 18, 7))
    c.key(84, "inout", Neck=(-8, 22, 0), Head=(-18, 20, 9))
    # breathes in with the head low, throws it up, holds it and lets it sink with the last of the breath
    c.key(118, "inout", at=(0, -1.27, .62), Root=(33, 0, 0), Spine=(-9, 0, 0), Neck=(-34, 0, 0), Head=(-12, 0, 0), Jaw=(-4, 0, 0), Ridge=(-10, 0, 0))
    c.key(146, "out", at=(0, -1.32, .40), Root=(37, 0, 0), Spine=(6, 0, 0), Neck=(34, 0, 0), Head=(30, 0, 0), Jaw=(-15, 0, 0), Ridge=(14, 0, 0))
    for f in range(154, 300, 6):
        c.key(f, "linear", Jaw=(-17 - 3 * sin(f * .9), 0, 0), Head=(31 + 1.2 * sin(f * .9), 4 * sin(f / 40), 3 * sin(f / 30)))
    c.key(300, "linear", at=(0, -1.33, .41), Neck=(37, 0, 0), Root=(38, 0, 0), Jaw=(-17, 0, 0), Head=(31, 0, 0))
    c.key(336, "inout", at=(0, -1.24, .56), Root=(35, 0, 0), Spine=(-5, 0, 0), Neck=(-14, 0, 0), Head=(-14, 0, 0), Jaw=(-4, 0, 0), Ridge=(0, 0, 0))
    # nobody answers
    c.key(372, "inout", Neck=(-6, -24, 0), Head=(-14, -20, -9))
    c.key(430, "inout", Neck=(-6, -24, 0), Head=(-16, -22, -12))
    c.key(480, "inout", **sit)
    c.mark("howl1", 142)

    c = m.clip("up_sleep", 66)
    c.lies = True
    c.key(0, **CURLED)
    # one ear, then the head, then all of it at once
    c.key(5, "linear", Spine=(-20, 0, 6), Neck=(-40, 0, 6), Head=(-34, 0, 8))
    c.key(14, "out", Spine=(-10, 0, 14), Neck=(-6, 0, 34), Head=(-6, 0, 30), Jaw=(-6, 0, 0), Ridge=(-14, 0, 0), Tail=(20, 0, 0))
    c.key(22, "linear", at=(.35, -2.0, .1), Root=(0, 0, -72), Neck=(-4, 0, 38), Head=(-4, 0, 30))
    c.key(20, **{n: CURLED[n] for n in ("FL", "FR", "BL", "BR")})
    c.key(34, "inout", at=(.15, -1.30, .15), Root=(3, 0, -14), Spine=(4, 0, 6), Neck=(8, 0, 6), Head=(2, 0, 4), Tail=(-10, 0, 0), Ridge=(-26, 0, 0), ride=(0, 0, 0), spin=(0, 0, 0), FL=(-.2, -.35, 0, 0), FR=(.2, -.2, 0, 0), BL=(-.2, -.2, 0, 0), BR=(.25, 0, 0, 0))
    c.key(22, ride=(1, 0, 0), spin=(1, 0, 0))
    c.key(46, "out", at=(0, -.55, .35), Root=(8, 0, 0), Spine=(3, 0, 0), Neck=(-6, 0, 0), Head=(8, 0, 0), Jaw=(-20, 0, 0), Tail=(-24, 0, 0), Ridge=(-32, 0, 0), FL=(0, 0, 0, 0), FR=(0, 0, 0, 0), BL=(0, 0, 0, 0), BR=(0, 0, 0, 0))
    c.key(66, "inout", **base)

    c = m.clip("up_gnaw", 42)
    c.lies = True
    c.key(0, **SPHINX, Neck=(-38, 0, 0), Head=(-8, 0, 0), Jaw=(-4, 0, 0))
    c.key(7, "out", Neck=(6, 0, 0), Head=(4, 0, 0), Jaw=(-18, 0, 0), Ridge=(-26, 0, 0))
    c.key(24, "out", at=(0, -.55, .30), Root=(7, 0, 0), Spine=(2, 0, 0), Neck=(-12, 0, 0), Head=(10, 0, 0), Jaw=(-20, 0, 0), Tail=(-24, 0, 0), Ridge=(-30, 0, 0), FL=(0, 0, 0, 0), FR=(0, 0, 0, 0), BL=(0, 0, 0, 0), BR=(0, 0, 0, 0))
    c.key(42, "inout", **base)

    c = m.clip("up", 30)
    c.key(0, **dict(sit, Neck=(-8, 0, 0)))
    c.key(7, "out", at=(0, -.75, .40), Root=(22, 0, 0), Neck=(2, 0, 0), Head=(4, 0, 0), Jaw=(-18, 0, 0), Ridge=(-26, 0, 0), BL=(-.2, -.3, .2, 10), BR=(.2, -.3, 0, 0))
    c.key(17, "out", at=(0, -.45, .15), Root=(2, 0, 0), Spine=(-3, 0, 0), Neck=(-18, 0, 0), Head=(14, 0, 0), Jaw=(-24, 0, 0), Tail=(-24, 0, 0), Ridge=(-30, 0, 0), FL=(0, 0, 0, 0), FR=(0, 0, 0, 0), BL=(0, 0, 0, 0), BR=(0, 0, 0, 0))
    c.key(30, "inout", **base)


# ---------------------------------------------------------------- boar

def boar(m):
    base = dict(ZERO)
    paws = dict(FL=(-.05, .25, .45, 25), FR=(.05, .25, .45, 25), BL=(-.05, -.2, .45, 15), BR=(.05, -.2, .45, 15))

    def back(f, wide=1.0):
        # from one shoulder to the other through the mud, all four feet in the air
        a, late = wave(f, 108), wave(f, 108, 1, .7)
        kick = lambda k: .22 * sin(2 * pi * f / 27 + k)
        return dict(at=(-.55 * a * wide, -1.0, .12 * wave(f, 216)), ride=(1, 0, 0), spin=(1, 0, 0), Root=(4 * wave(f, 216), 9 * late, 180 + 46 * a * wide), Spine=(2, -9 * late, 14 * late), Neck=(12, -8 * late, 12 * late), Head=(10, -8 * late, 10 * late),
                    Jaw=(-12 - 6 * late, 0, 0), Tail=(10, 30 * wave(f, 216, 6), 0), FL=(-.05, .25 + kick(0), .45, 25), FR=(.05, .25 + kick(2), .45, 25), BL=(-.05, -.2 + kick(3.5), .45, 15), BR=(.05, -.2 + kick(5), .45, 15))
    c = m.clip("home_roll", 216, back)
    c.lies = True
    c.mark("mud1", 27).mark("mud2", 81).mark("mud3", 135).mark("mud4", 189)

    def rub(f):
        # shoulder and flank along the bark, up on its toes at the end of every stroke
        s, late = wave(f, 150, 2), wave(f, 150, 2, .6)
        dig = .5 - .5 * cos(2 * pi * f / 75)
        eye = .5 - .5 * cos(2 * pi * f / 150)
        return dict(at=(.42, -.16 - .10 * s, .52 * s), Root=(5 * late, 4, -9 - 2 * dig), Spine=(-4 * late, 5 * late, -7), Neck=(6 + 8 * dig, -10 - 6 * late, -6), Head=(9 + 6 * eye, -8, -12 - 6 * late), Jaw=(-7 * eye, 0, 0), Tail=(-10, 24 * wave(f, 150, 6), 0),
                    FL=(-.12, -.10, 0, 0), FR=(.02, .10, 0, 0), BL=(-.12, .12, 0, 0), BR=(.02, -.12, 0, 0))
    c = m.clip("home_rub", 150, rub)
    c.mark("bark1", 18).mark("bark2", 93)

    c = m.clip("home_dig", 264)
    low = dict(at=(0, -.42, .10), Root=(-7, 0, 0), Spine=(-7, 0, 0), Neck=(-24, 0, 0), Head=(-20, 0, 0), Jaw=(-4, 0, 0), Tail=(-12, 0, 0), FL=(-.10, .05, 0, 0), FR=(.10, -.12, 0, 0), BL=(-.08, .10, 0, 0), BR=(.08, .25, 0, 0))
    c.key(0, **low)
    # three shoves with the snout, each further, then it throws the clod aside
    for i, (a, side) in enumerate(((14, -1), (50, 1), (86, -1))):
        c.key(a, "inout", at=(0, -.30, .42 - .10 * i), Root=(-4, 0, 0), Neck=(-14, 10 * side, 0), Head=(-26, 10 * side, 10 * side), Tail=(-12, 16 * side, 0))
        c.key(a + 12, "in", at=(.08 * side, -.55, -.45 - .12 * i), Root=(-9, 0, 2 * side), Neck=(-27, -4 * side, 0), Head=(-12, -8 * side, -8 * side))
        c.key(a + 24, "out", at=(.05 * side, -.48, -.25 - .10 * i), Root=(-7, 0, 0), Neck=(-25, 0, 0), Head=(-18, 0, 0))
        c.mark(f"dirt{i + 1}", a + 10)
    c.key(124, "in", at=(0, -.50, -.45), Neck=(-28, -10, -8), Head=(-24, -12, -16))
    c.key(133, "out", at=(0, -.28, -.30), Root=(-2, 0, 3), Spine=(2, 6, 4), Neck=(4, 20, 14), Head=(12, 22, 22), Jaw=(-14, 0, 0))
    c.mark("dirt4", 128)
    # chews what it found
    c.key(156, "inout", at=(0, -.30, -.05), Root=(-3, 0, 0), Spine=(-2, 0, 0), Neck=(-10, 6, 2), Head=(-8, 4, 4))
    for f in range(162, 222, 10):
        c.key(f, "inout", Jaw=(-12, 0, 0), Head=(-8, 4, 6)).key(f + 5, "inout", Jaw=(-1, 0, 0), Head=(-6, 4, 0))
    c.key(224, "inout", Neck=(-12, -10, 0), Head=(-6, -8, 0), at=(0, -.28, 0))
    c.key(264, "inout", **low)

    c = m.clip("up_roll", 54)
    c.lies = True
    c.key(0, **dict(back(0), Spine=(2, 0, 0), Neck=(12, 0, 0), Head=(10, 0, 0), Root=(0, 0, 180)))
    c.key(12, "inout", at=(-.3, -1.35, 0), Root=(2, 0, 104), Spine=(0, 0, -8), Neck=(8, 0, -18), Head=(8, 0, -14), Jaw=(-16, 0, 0))
    c.key(14, **paws, ride=(1, 0, 0), spin=(1, 0, 0))
    c.key(26, "inout", at=(-.1, -.95, .1), Root=(3, 0, 12), Spine=(3, 0, 2), Neck=(6, 0, 0), Head=(0, 0, 0))
    c.key(26, "inout", ride=(0, 0, 0), spin=(0, 0, 0), FL=(-.1, .1, 0, 0), FR=(.1, .1, 0, 0), BL=(-.1, .1, 0, 0), BR=(.1, .2, 0, 0))
    c.key(35, "out", at=(0, -.18, .05), Root=(0, 0, 0), Spine=(0, 0, 0), Neck=(-4, 0, 0))
    # shakes the mud off
    c.key(39, "linear", Spine=(0, 0, 9), Neck=(-4, 0, 14), Head=(-2, 0, 18))
    c.key(43, "linear", Spine=(0, 0, -7), Neck=(-4, 0, -11), Head=(-2, 0, -14))
    c.key(54, "inout", **base)
    c.mark("mud1", 38)

    c = m.clip("up", 30)
    c.key(0, **low)
    c.key(8, "out", at=(0, -.02, .30), Root=(4, 0, 0), Spine=(4, 0, 0), Neck=(14, 0, 0), Head=(12, 0, 0), Jaw=(-16, 0, 0), Tail=(-40, 0, 0), FL=(-.05, .02, .15, 10))
    c.key(17, "in", at=(0, -.30, .15), Root=(-3, 0, 0), Spine=(-3, 0, 0), Neck=(-10, 0, 0), Head=(-10, 0, 0), Jaw=(-6, 0, 0), FL=(0, 0, 0, 0))
    c.key(30, "inout", **base)


# ---------------------------------------------------------------- slime

SHUT, SQUINT = (-130, 0, 0), (-34, 0, 0)


def slime(new, eyes):
    rest = dict(size=(1, 1, 1), at=(0, 0, 0), Root=(0, 0, 0), Top=(0, 0, 0))

    def bathe(f):
        # it turns once round itself, and twice it goes down until only its eyes look out
        dive = bump(f, 60, 100, 128, 168) + .75 * bump(f, 214, 250, 270, 306)
        b = wave(f, 360, 4)
        return {"at": (.10 * wave(f, 360), .10 * b - .95 * dive, .10 * wave(f, 360, 1, pi / 2)), "size": flat(.93 + .05 * wave(f, 360, 4, .8) + .05 * dive), "Root": (3 * wave(f, 360, 2), 360 * f / 360, 3 * wave(f, 360, 3)), "Top": (5 * wave(f, 360, 4, 1.2), 0, 4 * wave(f, 360, 3, .9))}
    c = new("home_bathe", 360, bathe)
    c.lowest = None
    eyes(c, (0, (0, 0, 0), "linear"), (54, (0, 0, 0), "linear"), (62, SQUINT, "in"), (92, SQUINT, "linear"), (100, (8, 0, 0), "out"), (160, (8, 0, 0), "linear"), (172, SHUT, "in"), (196, SHUT, "linear"), (206, (0, 0, 0), "out"),
         (330, (0, 0, 0), "linear"), (335, SHUT, "in"), (343, (0, 0, 0), "out"), (360, (0, 0, 0), "linear"))

    # two of them, half a clip apart: one jumps and turns in the air while the other sits flat and looks up
    small = lambda tall, deep=1.0: tuple(.76 * v for v in flat(tall, deep))
    c = new("home_play", 144)
    c.key(0, size=small(1), at=(0, 0, 0), Root=(0, 0, 0), Top=(0, 0, 0), spin=(0, 0, 0))
    c.key(12, "inout", size=small(.62), at=(0, 0, .10), Top=(8, 0, 0))
    c.key(17, "in", size=small(1.34), at=(0, .5, 0), Top=(-8, 0, 0), Root=(-6, 0, 0))
    c.key(30, "out", size=small(1.05), at=(0, 2.5, -.15), Root=(0, 180, 0), Top=(4, 0, 0))
    c.key(43, "in", size=small(1.2), at=(0, .3, 0), Root=(0, 360, 0), Top=(8, 0, 0))
    c.key(47, "linear", size=small(.56), at=(0, 0, 0), Top=(-14, 0, 0))
    c.key(56, "out", size=small(1.12), at=(0, 0, 0), Top=(4, 0, 0))
    c.key(66, "inout", size=small(.95), Top=(0, 0, 0))
    # the other one is up now
    c.key(84, "inout", size=small(.72), Root=(8, 360, 0), Top=(14, 0, 0))
    c.key(104, "inout", size=small(.70), Root=(10, 360, 0), Top=(18, 0, 0))
    c.key(118, "out", size=small(.92), Root=(0, 360, 5), Top=(-4, 0, 8))
    c.key(125, "inout", size=small(1.02), Root=(0, 360, -6), Top=(0, 0, -9))
    c.key(133, "inout", size=small(.94), Root=(0, 360, 4), Top=(0, 0, 6))
    c.key(144, "inout", size=small(1), Root=(0, 360, 0), Top=(0, 0, 0))
    eyes(c, (0, (0, 0, 0), "linear"), (10, SQUINT, "out"), (18, (14, 0, 0), "out"), (42, (14, 0, 0), "linear"), (47, SHUT, "in"), (54, (0, 0, 0), "out"), (84, (18, 0, 0), "inout"), (110, (18, 0, 0), "linear"), (118, SQUINT, "in"), (134, SQUINT, "linear"), (144, (0, 0, 0), "out"))

    puddle = lambda x: {"size": flat(x), "Root": (0, 0, 0), "Top": (4, 0, 3)}

    def doze(f):
        b = wave(f, 280, 2)
        # a bubble comes up and it jerks
        pop = bump(f, 196, 202, 203, 216)
        return dict(puddle(.60 + .045 * b + .06 * pop), Top=(4 + 2 * wave(f, 280, 2, .9) - 6 * pop, 0, 3 + 2 * wave(f, 280)))
    c = new("home_doze", 280, doze)
    eyes(c, (0, SHUT, "linear"), (280, SHUT, "linear"))

    c = new("up_play", 33)
    c.key(0, size=small(1), at=(0, 0, 0), Root=(0, 0, 0), Top=(0, 0, 0))
    c.key(6, "out", size=small(.70), Top=(10, 0, 0))
    # it blows itself up to its full size
    c.key(16, "out", size=(1.10, 1.22, 1.10), at=(0, .2, 0), Top=(-6, 0, 0))
    c.key(23, "in", size=flat(.86), at=(0, 0, 0), Top=(3, 0, 0))
    c.key(33, "inout", **rest)
    eyes(c, (0, (0, 0, 0), "linear"), (6, (18, 0, 0), "out"), (18, (18, 0, 0), "linear"), (33, (0, 0, 0), "inout"))

    c = new("up_doze", 42)
    c.key(0, **puddle(.60), at=(0, 0, 0))
    c.key(8, "inout", size=flat(.50), Top=(8, 0, 0))
    c.key(17, "out", size=flat(1.24), at=(0, .3, 0), Top=(-6, 0, 0))
    c.key(26, "in", size=flat(.82), at=(0, 0, 0), Top=(2, 0, 0))
    c.key(42, "inout", **rest)
    eyes(c, (0, SHUT, "linear"), (7, (18, 0, 0), "out"), (24, (18, 0, 0), "linear"), (42, (0, 0, 0), "inout"))

    # into the spring over its edge, and out again. The server moves it from 18 to 47
    c = new("leap", 54)
    c.key(0, **rest)
    c.key(12, "inout", size=flat(.58), at=(0, 0, .08), Top=(8, 0, 0))
    c.key(18, "in", size=flat(1.22), at=(0, .1, 0), Root=(-14, 0, 0), Top=(-8, 0, 0))
    c.key(32, "out", size=flat(1.06), at=(0, 2.7, 0), Root=(-2, 0, 0), Top=(8, 0, 0))
    c.key(46, "in", size=flat(1.18), at=(0, .15, 0), Root=(6, 0, 0), Top=(10, 0, 0))
    c.key(49, "linear", size=flat(.62), at=(0, 0, 0), Root=(0, 0, 0), Top=(-10, 0, 0))
    c.key(54, "out", size=flat(.92), Top=(-2, 0, 0))
    eyes(c, (0, (0, 0, 0), "linear"), (10, SQUINT, "out"), (19, (14, 0, 0), "out"), (45, (14, 0, 0), "linear"), (49, SHUT, "in"), (54, (0, 0, 0), "out"))
    c.mark("splash1", 47)


# ---------------------------------------------------------------- spitter

def spitter(new, base, mouth, vines):
    # drawn in on its roots, the bud shut and upright, the vines hanging like leaves: one more pitcher
    in_ = dict(F1=(-.10, .10, 0), F2=(.10, .10, 0), F3=(-.10, -.10, 0), F4=(.10, -.10, 0))

    def plant(f):
        a, b = wave(f, 420), wave(f, 420, 2, .8)
        # once it cannot help itself: a petal opens and it tastes the air
        peep = bump(f, 236, 262, 300, 316)
        return dict(base, at=(0, -.12, 0), Root=(0, 0, 1.0 * a), Stem1=(9 + .8 * b, 0, 2.2 * a), Stem2=(-26 + 1.2 * b, 8 * peep, 2.8 * wave(f, 420, 1, .5)), Head=(44 + 1.5 * b, 26 * peep, 3.5 * wave(f, 420, 1, .9)), **mouth(-3 + 15 * peep),
                    **vines((34 + 1.5 * b, 4, 0), (-46, 0, 0), (-38 + 3 * b, 0, 0), left=((30 + 1.5 * a, -8, 0), (-42, 0, 0), (-40 + 3 * a, 0, 0))), **in_)
    new("home_plant", 420, plant)

    c = new("home_drink", 270)
    down = dict(at=(0, -.10, -.22), Root=(-9, 0, 0), Stem1=(-44, 0, 0), Stem2=(-44, 0, 0), Head=(-26, 0, 0))
    c.key(0, **base)
    c.key(34, "inout", **down, **mouth(26), **vines((-6, -26, 0), (-12, -20, 0), (0, -14, 0)))
    # sucks the rain out of the helm in four long draughts
    for i in range(4):
        c.key(44 + 22 * i, "inout", Stem2=(-40, 0, 0), Head=(-28, 0, 2), size=flat(1.03), **mouth(12))
        c.key(55 + 22 * i, "inout", Stem2=(-46, 0, 0), Head=(-24, 0, -2), size=(1, 1, 1), **mouth(26))
    c.key(130, "inout", **down)
    # and lets it run down its throat
    c.key(168, "inout", at=(0, 0, .12), Root=(5, 0, 0), Stem1=(20, 0, 0), Stem2=(16, 0, 0), Head=(46, 0, 0), size=flat(1.02), **mouth(2), **vines((14, 14, 0), (8, 8, 0), (10, 0, 0)))
    c.key(180, "inout", Stem1=(16, 0, 0), Head=(52, 0, 0), size=flat(.96), **mouth(9))
    c.key(192, "inout", Stem1=(21, 0, 0), Head=(46, 0, 0), size=flat(1.03), **mouth(1))
    c.key(204, "inout", Stem1=(16, 0, 0), Stem2=(16, 0, 0), Head=(50, 0, 0), size=flat(.97), **mouth(10))
    c.key(222, "inout", Stem1=(6, 0, 0), Stem2=(0, 0, 10), Head=(6, 14, 12), size=(1, 1, 1))
    c.key(232, "linear", Stem2=(0, 0, -12), Head=(4, -14, -16), **mouth(24)).key(241, "linear", Stem2=(0, 0, 8), Head=(4, 8, 12))
    c.key(270, "inout", **base)

    c = new("up_plant", 48)
    c.key(0, **plant(0))
    # the plant looks at you
    c.key(10, "out", Stem2=(-8, 0, 0), Head=(10, 0, 0), **mouth(6), Stem1=(4, 0, 0), Root=(0, 0, 0))
    c.key(24, "inout", at=(0, .06, .10), Stem1=(14, 0, 0), Stem2=(12, 0, 0), Head=(-22, 0, 0), **mouth(48), **vines((26, -10, 0), (16, -14, 0), (10, 0, 0)))
    c.key(31, "linear", Head=(-16, 0, 6), **mouth(54), F1=(-.05, .05, .15), F2=(0, 0, 0), F3=(0, 0, 0), F4=(.05, -.05, .15))
    c.key(48, "inout", **base)

    c = new("up", 30)
    c.key(0, **base)
    c.key(8, "out", at=(0, .05, .14), Stem1=(14, 0, 0), Stem2=(14, 0, 0), Head=(-20, 0, 0), **mouth(44), **vines((20, -8, 0), (12, -12, 0), (10, 0, 0)))
    c.key(17, "inout", Stem1=(8, 0, 0), Head=(-12, 0, 0), **mouth(36))
    c.key(30, "inout", **base)


# ---------------------------------------------------------------- wendigo

def wendigo(m, add, jaw, stance):
    # as tall as it gets, arms straight down, nothing moves but the lamp
    tall = dict(stance, hips=(0, -.10, .10, -6, 0, 0), chest=(-12, 0, 0), head=(2, 0, 0), right=((1.05, -1.75, -.32), (.04, -.75, -.6)), left=((-1.05, -1.75, -.32), (-.04, -.75, -.6)), right_foot=(.36, .10, 0, -6, 0), left_foot=(-.36, .02, 0, 6, 0))

    def stare(f):
        # the head tips over so slowly that one doubts it, and is upright again in a blink
        tip = 0 if f < 150 else min((f - 150) / 270, 1) if f < 480 else max(0, 1 - (f - 480) / 9)
        b = wave(f, 600, 3)
        return dict(hips=(0, -.10 - .012 * b, .10, -6, 0, 0), chest=(-12 + .8 * b, 0, 0), head=(2 + 3 * tip, 0, 34 * tip), right=tall["right"], left=tall["left"], right_foot=tall["right_foot"], left_foot=tall["left_foot"])
    c = add(m.made("home_stare", 600, stare))
    jaw(c, (0, 2), (440, 2), (478, 14), (492, 2), (600, 2))

    # the blade hangs over it. It takes it down, looks along it, breathes on it and hangs it back to where it was
    up_ = (.80, 3.05, -1.00)
    reach = dict(hips=(0, .02, -.10, 6, 0, 0), chest=(8, -6, 0), head=(34, 0, 0), right=(up_, (0, 1, -.12)), left=((-1.05, -1.5, -.45), (-.04, -.6, -.7)), right_foot=(.40, .25, 0, -10, 0), left_foot=(-.38, -.15, 0, 8, 0))
    hold = dict(hips=(0, -.30, .26, -10, 6, 0), chest=(-22, 13, 0), head=(-16, 6, 14), right=((.36, .10, -1.70), (-.55, .25, -.8)), left=((-.72, -.55, -1.70), (.35, .2, -.9)))
    c = add(m.clip("home_hang", 720))
    c.key(0, **reach)
    c.key(30, "inout", right=((.86, 2.9, -.95), (0, 1, -.12)), head=(36, 0, 6))
    c.key(48, "inout", **reach)
    # off the cord and down to its face
    c.key(120, "inout", **hold)
    c.key(190, "inout", left=((-.25, .02, -1.95), (.35, .2, -.9)), head=(-18, -4, -10), chest=(-28, 12, 0))
    c.key(270, "inout", left=((.10, .12, -1.75), (.35, .2, -.9)), head=(-14, -10, -16))
    c.key(330, "inout", left=((-.72, -.45, -1.80), (.35, .2, -.9)), head=(-24, 2, 4), chest=(-27, 10, 0))
    c.key(390, "inout", **hold)
    # back up
    c.key(470, "inout", **reach)
    c.key(500, "inout", right=((.76, 3.10, -1.00), (0, 1, -.12)))
    c.key(530, "inout", right=(up_, (0, 1, -.12)))
    # lets go, one finger after the other, and stays to watch it swing
    c.key(580, "inout", hips=(0, -.16, .20, -4, 0, 0), chest=(-4, 0, 0), head=(26, 0, -10), right=((1.00, -.9, -.95), (.05, -.2, -1)))
    c.key(660, "inout", head=(28, 0, 14))
    c.key(720, "inout", **reach)
    c.mark("take", 48).mark("give", 530)
    jaw(c, (0, 3), (120, 4), (318, 6), (336, 26), (366, 24), (384, 4), (580, 3), (640, 12), (720, 3))

    c = add(m.clip("up_stare", 42))
    c.key(0, **tall)
    # only the head comes round at first
    c.key(5, "out", head=(6, 10, -26))
    c.key(18, "linear", head=(6, 12, -30), hips=(0, -.10, .10, -6, 0, 0), chest=(-12, 0, 0))
    c.key(30, "inout", hips=(0, -.44, .22, -26, -8, 0), chest=(-30, -4, 0), head=(4, 4, 12), right=((1.35, -.9, -1.2), (.1, .5, -.9)), left=((-1.4, -.8, -1.3), (-.1, .5, -.9)))
    c.guard(42, "inout")
    jaw(c, (0, 2), (18, 4), (28, 34), (36, 28), (42, 3))

    c = add(m.clip("up", 36))
    c.key(0, **tall)
    c.key(10, "out", hips=(0, -.40, .22, -22, -8, 0), chest=(-26, -4, 0), head=(6, 0, -20), right=((1.35, -.9, -1.0), (.1, .5, -.9)), left=((-1.4, -.8, -1.1), (-.1, .5, -.9)))
    c.key(20, "inout", hips=(0, -.46, .22, -26, -8, 0), head=(2, 4, 12))
    c.guard(36, "inout")
    jaw(c, (0, 3), (9, 34), (22, 28), (36, 3))


# ---------------------------------------------------------------- oni

def oni(m, add, stance):
    def mouth(c, *keys):
        for f, a in keys:
            c.extra("Jaw", f, (a, 0, 0))

    # on the drum of a column, 1.7 behind the place of the slot, the fire on his left
    seat = dict(hips=(0, -.98, 1.62, -6, 0, 0), chest=(-16, 12, 0), head=(-2, 20, 0), right=((1.60, -.62, .30), (-.02, -.14, -.98)), left=((-1.75, -.55, .30), (-.55, .25, -.6)), right_foot=(.95, .30, 0, -24, 0), left_foot=(-.90, .15, .2, 20, 0),
                right_knee=(.55, .5, -1), left_knee=(-.55, .5, -1))

    def sit(f):
        b, slow = wave(f, 540, 3), wave(f, 540)
        # turns the hand over in the warmth; once he nods off and catches himself
        over = .5 - .5 * cos(2 * pi * f / 270)
        nod = bump(f, 300, 400, 412, 420)
        return dict(seat, hips=(0, -.98 - .015 * b, 1.62, -6 - 3 * nod, 0, slow), chest=(-16 + 2.5 * b - 9 * nod, 12 + 4 * slow, 0), head=(-2 - 26 * nod + 1.5 * wave(f, 540, 3, .8), 22 + 6 * slow - 16 * nod, 9 * nod),
                    left=((-1.75 + .06 * slow, -.55 + .10 * over - .45 * nod, .30), (-.55, .25 + .55 * over - .5 * nod, -.6)))
    c = add(m.made("home_sit", 540, sit))
    mouth(c, (0, -3), (45, -8), (90, -3), (135, -8), (180, -3), (300, -4), (400, -16), (412, -14), (418, -3), (480, -9), (540, -3))

    # the skin is 4.8 ahead at the height of his chest: the club comes down from over the shoulder and touches it level
    wide = dict(hips=(.10, -.36, .10, -10, -10, 0), chest=(-12, -14, 0), head=(6, 10, 0), left=((-1.55, -.55, -.75), (.1, .4, -.9)), right_foot=(.90, .62, .5, -30, 0), left_foot=(-.80, -.60, 0, 12, 0))
    high = dict(hips=(.14, -.28, .24, 2, -22, 2), chest=(4, -26, 4), head=(4, 18, 0), right=((1.55, 1.35, .10), (.05, .92, .40)), left=((-1.35, .10, -1.25), (.1, .5, -.85)))
    hit = dict(hips=(0, -.52, -.16, -16, 6, -2), chest=(-20, 12, -3), head=(8, -8, 0), right=((.62, -.28, -.98), (-.10, .02, -1)), left=((-1.75, -.55, .15), (-.1, .1, -1)))
    c = add(m.clip("home_drum", 240))
    c.key(0, **wide, right=((1.45, .10, -.60), (-.02, .72, -.70)))
    n = 0
    # two slow ones, then three that hurry
    for at, big in ((40, 1), (100, 1), (150, .55), (172, .55), (194, 1)):
        n += 1
        ready = both(dict(wide, right=((1.45, .10, -.60), (-.02, .72, -.70))), {**wide, **high}, big)
        if at - 22 > 0:
            c.key(at - (16 if big == 1 else 9), "inout", **{k: ready[k] for k in high})
        c.key(at, "in", **hit)
        c.key(at + 5, "out", right=((.78, -.05, -.90), (-.08, .30, -.95)), hips=(0, -.46, -.10, -14, 4, -2))
        c.mark(f"drum{n}", at)
    c.key(222, "inout", hips=(.06, -.40, .08, -9, -4, 0), chest=(-8, -4, 0), head=(16, 4, 0), right=((1.45, -.30, -.70), (.05, .30, -.95)), left=wide["left"])
    c.key(240, "inout", **wide, right=((1.45, .10, -.60), (-.02, .72, -.70)))
    mouth(c, (0, -3), (22, -14), (40, -34), (50, -6), (84, -14), (100, -34), (112, -8), (194, -36), (216, -30), (240, -3))

    # the stone head of the club along a blade that stands in the block, 3.5 ahead
    grind = dict(hips=(0, -.42, .10, -18, -12, 0), chest=(-20, -10, 0), head=(-2, 6, 6), right_foot=(.88, .70, .24, -30, 0), left_foot=(-.78, -.70, 0, 10, 0))
    c = add(m.clip("home_sharpen", 264))
    far, near = ((.55, .10, -1.10), (-.06, .10, -1)), ((.95, .22, .02), (-.10, .10, -1))
    c.key(0, **grind, right=near, left=((-.40, .35, -1.45), (.4, .1, -.9)))
    for i in range(4):
        a = 12 + 44 * i
        c.key(a, "inout", right=near, hips=(0, -.40, .24, -13, -18, 0), chest=(-16, -16, 0), left=((-.35, .38, -1.30), (.4, .1, -.9)))
        c.key(a + 20, "in", right=far, hips=(0, -.48, -.12, -21, -4, 0), chest=(-23, 0, 0), left=((-.62, .15, -1.75), (.4, .1, -.9)))
        c.key(a + 26, "out", right=((.60, .22, -1.05), (-.06, .16, -1)))
        c.mark(f"grind{i + 1}", a + 8)
    # bends down to look along the edge
    c.key(200, "inout", hips=(-.10, -.66, -.25, -26, 6, 4), chest=(-24, 8, 0), head=(6, 6, 22), right=((1.45, .15, -.35), (.30, .80, -.45)), left=((-1.05, -.60, -1.55), (.2, .3, -.9)))
    c.key(236, "linear", hips=(-.10, -.68, -.27, -27, 6, 4), chest=(-24, 8, 0), head=(6, 10, 26), right=((1.45, .15, -.35), (.30, .80, -.45)), left=((-1.05, -.60, -1.55), (.2, .3, -.9)))
    c.key(264, "inout", **grind, right=near, left=((-.40, .35, -1.45), (.4, .1, -.9)))
    mouth(c, (0, -3), (190, -3), (210, -12), (240, -8), (264, -3))

    c = add(m.clip("up_sit", 48))
    c.key(0, **{k: v for k, v in seat.items() if "knee" not in k})
    c.key(8, "out", chest=(-6, 4, 0), head=(8, -6, 0))
    c.key(26, "inout", hips=(.05, -.66, .62, -24, -8, 0), chest=(-22, -4, 0), head=(12, 0, 0), right=((1.60, -.35, .05), (.10, .25, -.95)), left=((-1.75, -.80, -.30), (.1, -.2, -1)))
    c.key(48, "inout", **{k: stance[k] for k in ("hips", "chest", "head", "right", "left", "right_foot", "left_foot")})
    mouth(c, (0, -3), (9, -26), (24, -30), (48, -2))

    c = add(m.clip("up", 30))
    c.guard(0)
    c.key(8, "out", hips=(.05, -.18, .20, -2, -20, 0), chest=(-4, -14, 2), head=(8, 6, 0), right=((1.60, .10, -.10), (.20, .62, -.75)), left=((-1.75, -.35, -.80), (.2, .3, -1)))
    c.key(17, "inout", hips=(.05, -.42, .05, -14, -14, 0), chest=(-20, -8, 2), head=(-4, 0, 0), right=((1.65, -.05, -.20), (.24, .50, -.80)))
    c.guard(30, "inout")
    mouth(c, (0, -2), (7, -30), (18, -24), (30, -2))
