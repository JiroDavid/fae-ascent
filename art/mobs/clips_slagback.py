"""Slagback: a hillside that decided to get up. Slow, low and enormous; the lizard's walk (the spine bends side to side and
the tail answers it), every foot put down flat and late, the club held back until it is terrible. Timing: docs/combat/SLAGBACK.md.

    python3 art/mobs/clips_slagback.py                  src/shared/Data/MobClips/slagback*.luau and the measurements
    python3 art/mobs/clips_slagback.py --check          only the measurements
    python3 art/mobs/clips_slagback.py --film [clip ..] strips of 12 frames, side and front: art/out/review/anim/slagback

Clip space: +x its right, +y up, -z forward. Angles: x+ rears up (on the tail: drops), y+ turns left (on the tail: the tip goes
right), z+ leans left. Jaw x- opens. Paws: (x right, z back, lift, heel)."""
import json
import os
import shutil
import subprocess
import sys
from math import cos, pi, radians, sin

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clips_boar_family as family  # noqa: E402
import fourleg  # noqa: E402
import skeleton as S  # noqa: E402
from skeleton import C, CF, R  # noqa: E402

KIND = "slagback"
MODEL = os.path.join(HERE, "..", "out", "creatures", KIND)
CLIPS = os.path.normpath(os.path.join(HERE, "..", "..", "src", "shared", "Data", "MobClips"))
FILM = os.path.join(HERE, "..", "out", "review", "anim", KIND)
S.LOOPS = (*S.LOOPS, "sleep", "phase2", "turn_left", "turn_right")

with open(os.path.join(MODEL, KIND + ".rig.json")) as _f:
    CARD = json.load(_f)
JOINTS = [(j["name"], j["parent"], j["child"], j["pivot"]) for j in CARD["joints"]]

TAILS = ("Tail1", "Tail2", "Tail3", "Tail4")
PLATES = ("Plate1", "Plate2", "Plate3", "Plate4", "Plate5")
SHED = ("Plate2", "Plate3")
EXTRA = ("Spine", "Neck", "Head", "Jaw", "Root", "Lantern", "Throat", *TAILS, *PLATES)
MOVES = ("Throat", "Plate2", "Plate3")        # joints that also travel, keyed as Plate2_at
STAND = dict({j: (0, 0, 0) for j in EXTRA}, at=(0, 0, 0), ride=(0, 0, 0), spin=(0, 0, 0), **{p: (0, 0, 0, 0) for p in fourleg.PAWS},
             **{m + "_at": (0, 0, 0) for m in MOVES})


def tail(x=(0, 0, 0, 0), y=(0, 0, 0, 0), z=(0, 0, 0, 0)):
    return {n: (x[i], y[i], z[i]) for i, n in enumerate(TAILS)}


def plates(back=0, spread=0):
    return {n: (back, 0, spread if i % 2 else -spread) for i, n in enumerate(PLATES)}


def paws(fl=(0, 0, 0, 0), fr=(0, 0, 0, 0), bl=(0, 0, 0, 0), br=(0, 0, 0, 0)):
    return dict(FL=fl, FR=fr, BL=bl, BR=br)


def wave(u, turns=1, lag=0.0):
    return sin(2 * pi * (u * turns - lag))


# the belly on the ground, the legs thrown out to the sides
BELLY = dict(at=(0, -1.05, 0), **paws((-.9, -.5, 0, 0), (.9, -.5, 0, 0), (-.8, .5, 0, 0), (.8, .5, 0, 0)))


class Model:
    def __init__(self):
        self.m = fourleg.Animal(KIND, JOINTS, (), 9, 26)
        self.m.sinks = ("Tail2", "Neck", "Head")
        self.m.gives = {"Body": .25, "Chest": .25, "Neck": .1, "Head": .1}
        self.clips, self.heat, self.ground = {}, {}, {}

    def clip(self, name, seconds, fn=None, lies=False, heat=((0, 1.0),), ground="still"):
        """ground: how the floor goes by under it, for the measure of the feet: still, walk (stride), turn (degrees), moves."""
        c = self.m.clip(name, round(seconds * 60), (lambda f, fn=fn, n=round(seconds * 60): fn(f, f / n)) if fn else None)
        c.other = fourleg.PAWS + ("ride",) + tuple(m + "_at" for m in MOVES)
        c.lies = lies
        self.clips[name], self.heat[name], self.ground[name] = c, heat, ground
        return c

    def keys(self, c, rows, steps=True):
        """rows: (seconds, ease, pose). A pose says only what is not standing: everything else goes back to it.
        steps: a paw that changes its place is picked up and put down, diagonal pairs one after the other, never dragged."""
        was = None
        for t, ease, pose in rows:
            full = {**STAND, **pose}
            end = round(t * 60)
            rest = {n: v for n, v in full.items() if n not in fourleg.PAWS}
            c.key(end, ease, **rest)
            for paw in fourleg.PAWS:
                new = full[paw]
                if was and steps:
                    start, old = was[0], was[1][paw]
                    far = ((new[0] - old[0]) ** 2 + (new[1] - old[1]) ** 2) ** .5
                    riding = full["ride"][0] or was[1]["ride"][0]
                    if far > .22 and old[2] < .05 and new[2] < .05 and not riding and end - start >= 6:
                        a, b = (0, .72) if paw in ("FL", "BR") else (.28, 1)
                        first, last = start + round((end - start) * a), start + round((end - start) * b)
                        c.key(first, "linear", **{paw: old})
                        high = min(.9, .25 + far * .35)
                        c.key((first + last) // 2, "out", **{paw: ((old[0] + new[0]) / 2, (old[1] + new[1]) / 2, high, 12)})
                        c.key(last, "in", **{paw: new})
                        c.key(end, "linear", **{paw: new})
                        continue
                c.key(end, ease, **{paw: new})
            was = (end, full)


def mark(c, **times):
    for n, t in times.items():
        c.mark(n, round(t * 60))


# ---------------------------------------------------------------- the clips

def bound(c, first, last, high=1.3):
    """The server carries it here (Data/BossFights): every paw is off the ground from first to last seconds."""
    was = c.value

    def value(name, f):
        got = was(name, f)
        u = (f / 60 - first) / (last - first)
        if not 0 < u < 1:
            return got
        up = sin(pi * u)
        if name == "at":
            return (got[0], got[1] + .6 * up, got[2])
        if name in fourleg.PAWS:
            x, z, lift, heel = (tuple(got) + (0, 0, 0, 0))[:4]
            return (x, z, lift + high * up, heel + 25 * up)
        return got
    c.value = value


def walking(model, name, seconds, stride, duty=.74, order=(("BL", 0, .85), ("FL", .77, 1.0), ("BR", .5, .85), ("FR", .27, 1.0))):
    """Lateral sequence, one foot in the air at a time, the whole length of it swinging from side to side. The run is the
    same swing on diagonal pairs."""
    def fn(f, u):
        feet = {paw: fourleg.step(u + o, stride, duty, lift, 26, .35 if paw[0] == "F" else 0) for paw, o, lift in order}
        s, late = wave(u, 1, .06), wave(u, 1, .2)
        # the weight falls onto each foot as it lands
        drop = sum(max(0, cos(2 * pi * (u - t))) ** 14 for t in (.01, .24, .51, .74))
        # the head hunts from side to side against the body; the tail is dragged and arrives late
        seek, breath = wave(u, 1, .3), wave(u, 2, .15)
        return dict(STAND, at=(.34 * s, -.2 - .22 * drop + .1 * breath, 0), Root=(1.6 * wave(u, 4), 7 * s, 4.5 * late), Spine=(2 * breath, -14 * s, -3 * late),
                    Neck=(-3 + 3.5 * drop, 6 * late + 11 * seek, 0), Head=(1 + 5 * drop - 3 * breath, 14 * wave(u, 1, .4), -5 * late), Jaw=(-7 - 5 * drop - 6 * max(0, breath), 0, 0),
                    Throat_at=(0, -.45 * max(0, wave(u, 2, .25)), 0),
                    **tail((1, 0, -1, -2), (11 * wave(u, 1, .38), 17 * wave(u, 1, .52), 22 * wave(u, 1, .66), 26 * wave(u, 1, .8))),
                    **{n: (3.5 * wave(u, 4, i * .06), 0, 4.5 * wave(u, 1, .2 + i * .07)) for i, n in enumerate(PLATES)}, **feet)
    c = model.clip(name, seconds, fn, ground=("walk", stride))
    c.stride = stride
    mark(c, step1=seconds * .23, step2=seconds * .73, step3=seconds * .0 + .02, step4=seconds * .50)


def turning(model, name, way, degrees=36, seconds=2.2):
    """way 1: to its left. The paws walk round a circle while the server turns the body."""
    balls = {p: model.m.legs[p][5] for p in fourleg.PAWS}

    def fn(f, u):
        out = {}
        for paw, o in (("BL", 0), ("FL", .75), ("BR", .5), ("FR", .25)):
            p, d = (u + o) % 1, .74
            half = way * degrees * d / 2
            if p < d:
                a, lift = half - way * degrees * p, 0
            else:
                x = (p - d) / (1 - d)
                a = -half + way * degrees * d * (x * x * (3 - 2 * x)) + way * degrees * (1 - d) * (x * (1 - x) * (1 - x) - x * x * (1 - x)) * -1
                lift = .9 * sin(pi * x) ** .85
            to = R.ry(radians(a)).turn(balls[paw])
            out[paw] = (to[0] - balls[paw][0], to[2] - balls[paw][2], lift, 14 * lift)
        s = wave(u, 1, .1)
        return dict(STAND, at=(0, -.2 - .06 * abs(wave(u, 2)), 0), Root=(0, way * 2, 3 * s), Spine=(0, way * 8, -2 * s), Neck=(-3, way * 12, 0), Head=(0, way * 10, -3 * way),
                    **tail((0, -1, -2, -3), tuple(way * v + 3 * wave(u, 1, .2 + i * .1) for i, v in enumerate((7, 9, 11, 12)))), **out)
    c = model.clip(name, seconds, fn, ground=("turn", way * degrees))
    mark(c, step1=seconds * .99, step2=seconds * .49)


def standing_clips(model):
    def look(u):
        """Where the head is, -1 to 1: it swings to one side, stays to make sure, sniffs, swings right across and back."""
        rows = ((0, 0), (.08, 0), (.22, 1), (.36, 1), (.40, .8), (.44, 1), (.60, -1), (.76, -1), (.90, 0), (1, 0))
        for (a, va), (b, vb) in zip(rows, rows[1:]):
            if u <= b:
                t = (u - a) / (b - a)
                return va + (vb - va) * t * t * (3 - 2 * t)
        return 0

    def idle(f, u):
        b = wave(u, 2)                               # two deep breaths a loop: the flank, the plates and the throat
        seek, late = look(u), look((u - .04) % 1)
        sniff = max(0, wave(u, 6)) ** 3 * (1 if abs(seek) > .9 else 0)
        pant = max(0, -wave(u, 2, .08))
        return dict(STAND, at=(.18 * late, -.16 + .26 * b, 0), Root=(1.6 * b, 3 * late, 1.2 * late), Spine=(3.2 * wave(u, 2, .06), 7 * late, 0),
                    Neck=(-3 - 3 * b - 5 * sniff, 20 * seek, -3 * seek), Head=(2 - 7 * sniff + 3 * abs(seek), 17 * seek, -7 * late), Jaw=(-4 - 15 * pant - 6 * sniff, 0, 0),
                    Throat_at=(0, -.55 * max(0, wave(u, 2, .12)), -.12 * max(0, b)),
                    **tail((1, 0, -1, -2), tuple(v * look((u - .12 - .08 * i) % 1) * -1 + 3 * wave(u, 2, .2 * i) for i, v in enumerate((9, 14, 18, 22)))),
                    **{n: (4.5 * wave(u, 2, .05 + i * .05), 0, (5.5 if i % 2 else -5.5) * wave(u, 2, .1 + i * .05)) for i, n in enumerate(PLATES)})
    model.clip("idle", 7.2, idle, heat=((0, .7), (1.8, 1.4), (3.6, .7), (5.4, 1.4), (7.2, .7)))
    walking(model, "walk", 2.6, 6.4)
    walking(model, "run", 1.0, 7.0, .54, (("BL", 0, 1.3), ("FR", .02, 1.5), ("BR", .5, 1.3), ("FL", .52, 1.5)))
    turning(model, "turn_left", 1)
    turning(model, "turn_right", -1)


def sleeping(model):
    # a heap: flat on the ground, the head drawn in beside the shoulder, the tail round the other way
    heap = dict(at=(0, -1.15, .2), Root=(0, 0, 3), Spine=(-2, 8, -2), Neck=(-10, 30, -6), Head=(-4, 34, -10), Jaw=(0, 0, 0),
                **tail((2, 1, 0, -2), (26, 34, 36, 34)), **plates(-2, -3), **paws((.3, .9, 0, 0), (-.2, .4, 0, 0), (.2, -.7, 0, 0), (-.3, -.6, 0, 0)))

    def sleep(f, u):
        b = (1 - cos(2 * pi * u)) / 2
        return dict(STAND, **{**heap, "at": (0, -1.15 + .10 * b, .2), "Spine": (-2 + 2.2 * b, 8, -2), "Neck": (-10 + 1.5 * b, 30, -6), "Throat_at": (0, -.12 * b, 0),
                             **{n: (-2 + 2.0 * b * (1 if i % 2 else .6), 0, 0) for i, n in enumerate(PLATES)}})
    model.clip("sleep", 6.4, sleep, lies=True, heat=((0, .06), (3.2, .22), (6.4, .06)))

    c = model.clip("wake", 3.4, lies=True, heat=((0, .1), (.5, .2), (1.3, .9), (2.0, 1.8), (2.6, 2.4), (3.4, 1.0)))
    up = dict(at=(0, -.55, .5), Root=(9, 0, 0), Spine=(4, 0, 0))
    model.keys(c, (
        (0, "linear", heap),
        (.55, "inout", heap),                                                        # one eye: nothing moves
        (.75, "out", dict(heap, Neck=(-4, 26, -6), Head=(6, 30, -8), Jaw=(-6, 0, 0))),
        (1.15, "inout", dict(heap, Neck=(8, 8, 0), Head=(10, 4, 0), Jaw=(-10, 0, 0))),
        (1.75, "inout", dict(up, Neck=(20, 0, 0), Head=(16, 0, 0), Jaw=(-46, 0, 0), **tail((-4, -4, -3, -2), (14, 16, 16, 14)), **plates(4, 6),
                             **paws((-.2, -.3, 0, 0), (.2, -.3, 0, 0), (0, -.3, 0, 0), (0, -.3, 0, 0)))),      # the yawn that gave it away
        (2.15, "linear", dict(up, at=(0, -.3, .4), Neck=(18, 0, 0), Head=(12, 0, 0), Jaw=(-38, 0, 0), **plates(5, 8))),
        (2.45, "in", dict(at=(0, .15, 0), Spine=(0, 0, 9), Neck=(4, 0, 14), Head=(0, 0, 18), Jaw=(-6, 0, 0), **plates(-3, 12), **tail(y=(-14, -18, -18, -14)))),
        (2.72, "inout", dict(at=(0, -.25, 0), Spine=(0, 0, -7), Neck=(-4, 0, -12), Head=(0, 0, -15), **plates(2, -10), **tail(y=(10, 14, 16, 14)))),
        (3.0, "inout", dict(at=(0, -.1, 0), Spine=(0, 0, 3), Neck=(-2, 0, 5), Head=(0, 0, 6), **plates(-1, 4))),
        (3.4, "inout", {}),
    ))
    mark(c, yawn1=1.75, shake1=2.45, shake2=2.72, step1=2.0)


def attacks(model):
    # chomp: the head goes up and back and hangs there with the jaw down; then the whole front of it falls forward
    c = model.clip("attack_chomp", 2.4, heat=((0, 1), (.7, 1.7), (.9, 1.4), (2.4, 1)))
    cocked = dict(at=(0, -.05, 1.0), Root=(5, 0, 0), Spine=(3, 4, 0), Neck=(19, -4, 0), Head=(13, -4, 4), Jaw=(-44, 0, 0), **tail((5, 4, 2, 0), (5, 7, 8, 8)), **plates(3, 3),
                  **paws((-.2, .1, 0, 0), (.2, .1, 0, 0)))
    bite = dict(at=(0, -.55, -1.85), Root=(-5, 0, 0), Spine=(-5, -3, 0), Neck=(-9, 3, 0), Head=(5, -6, 10), Jaw=(-1, 0, 0), **tail((-5, -5, -3, -2), (-4, -6, -6, -6)), **plates(-4, 0))
    model.keys(c, (
        (0, "linear", {}),
        (.46, "out", dict(cocked, Jaw=(-38, 0, 0))),
        (.70, "inout", dict(cocked, at=(0, -.02, 1.12), Neck=(21, -5, 0), Jaw=(-47, 0, 0))),     # the glint
        (.80, "in", bite),
        (1.08, "out", dict(bite, at=(0, -.62, -1.9), Head=(2, 4, -12), Jaw=(-4, 0, 0))),          # worries what it has
        (1.32, "inout", dict(bite, at=(0, -.55, -1.5), Head=(2, -7, 12), Neck=(-6, -6, 0))),
        (1.75, "inout", dict(at=(0, -.25, -.4), Neck=(-10, 0, 0), Head=(-6, 0, 0), Jaw=(-12, 0, 0))),
        (2.4, "inout", {}),
    ))
    mark(c, glint1=.52, release=.70, hit1=.80, recover=1.08)
    bound(c, .62, .82)

    # the club, delayed: it coils, and waits, gives a twitch that is not the swing, waits, and only then lets go
    def coil(k=1.0, twitch=0.0):
        return dict(at=(.45 * k, -.3 * k, .1), Root=(0, -8 * k + twitch * .5, -3 * k), Spine=(0, -14 * k - twitch * .5, 2), Neck=(2, 18 * k, 0), Head=(0, 22 * k, 0), Jaw=(-12, 0, 0),
                    **tail((-30, -24, -14, -8), tuple(v * k + twitch * (i + 1) * .5 for i, v in enumerate((20, 27, 30, 28)))), **plates(1, 4),
                    **paws((1.5, -.2, 0, 0), (1.4, -.2, 0, 0), (-.4, -.2, 0, 0), (-.2, .4, 0, 0)))
    swung = dict(at=(-.5, -.35, -.2), Root=(0, 11, -6), Spine=(0, 20, 4), Neck=(0, -6, 0), Head=(0, -12, 0), Jaw=(-18, 0, 0),
                 **tail((-6, -4, -2, 0), (-30, -36, -36, -28)), **plates(0, -5),
                 **paws((-1.2, -.1, 0, 0), (-1.4, -.3, 0, 0), (.6, -.3, 0, 0), (.4, .6, 0, 0)))
    c = model.clip("attack_club", 3.4, heat=((0, 1), (.5, 1.3), (1.33, 2.2), (1.46, 2.0), (3.4, 1)))
    model.keys(c, (
        (0, "linear", {}),
        (.52, "out", coil()),
        (.86, "inout", coil(1.06)),
        (.96, "out", coil(.86, 5)),                                                    # the twitch
        (1.12, "inout", coil(1.10)),
        (1.24, "linear", coil(1.14)),
        (1.34, "in", dict(swung, at=(-.3, -.35, -.2))),
        (1.50, "out", dict(swung, Root=(0, 14, -8), Spine=(0, 25, 5), **tail((-2, -2, -1, 0), (-36, -44, -44, -36)))),
        (1.95, "inout", dict(swung, Root=(0, 12, -4), Spine=(0, 22, 3), Head=(0, -4, 0), **tail((4, 3, 2, 1), (-24, -30, -34, -32)))),       # stuck out there: the window
        (2.5, "inout", dict(at=(-.2, -.2, 0), Root=(0, 6, 0), Spine=(0, 10, 0), Neck=(0, -4, 0), **tail(y=(-12, -16, -18, -16)), **paws((0, 0, 0, 0), (-.3, -.5, .7, 12), (.3, -.2, 0, 0), (.3, .3, 0, 0)))),
        (3.0, "inout", dict(at=(0, -.1, 0), **paws(bl=(0, 0, .5, 10)))),
        (3.4, "inout", {}),
    ))
    mark(c, release=1.24, hit1=1.34, recover=1.60)
    bound(c, .75, 1.15, 1.1)

    # roll over: it gathers itself down on the side away from you, then goes right round over the plates on its back and
    # comes down on its feet again further on. finish() keeps whatever is lowest on the floor the whole way.
    def moved(x, pose):
        """The whole stance somewhere to one side: paws that stand have to go there too."""
        at = pose.get("at", (0, 0, 0))
        out = dict(pose, at=(at[0] + x, at[1], at[2]))
        for paw in fourleg.PAWS:
            v = pose.get(paw, (0, 0, 0, 0))
            out[paw] = (v[0] + x, *v[1:])
        return out
    gather = moved(-1.8, dict(at=(-.5, -.8, 0), Root=(0, 9, 30), Spine=(-2, 8, 8), Neck=(-8, 22, -10), Head=(-4, 18, -12), Jaw=(-18, 0, 0),
                              **tail((-6, -8, -6, -4), (-20, -28, -30, -28), (10, 8, 6, 4)), **plates(3, 9),
                              **paws((-.9, .2, 0, 0), (.9, -.3, 1.9, 34), (-.9, .3, 0, 0), (.9, .3, 1.7, 34))))
    tuck = dict(ride=(1, 0, 0), spin=(1, 0, 0), Neck=(-6, 0, 0), Head=(-10, 0, 0), Jaw=(-26, 0, 0), **tail((-3, -3, -2, 0), (6, 8, 8, 6)), **{n: (-55, 0, 6 if i % 2 else -6) for i, n in enumerate(PLATES)},
                **paws((.5, -.3, 1.3, 30), (-.5, -.3, 1.3, 30), (.5, .5, 1.3, 30), (-.5, .5, 1.3, 30)))

    def turned(angle, x, paws_x=None):
        return dict(tuck, at=(x, 0, 0), Root=(0, 0, angle))
    upright = dict(Root=(0, 0, -360))
    land = moved(6.0, dict(upright, at=(0, -1.15, 0), Neck=(-12, -4, 0), Head=(-8, 0, 6), Jaw=(-30, 0, 0), **tail((2, 0, -1, -2), (-16, -22, -26, -26)), **plates(-9, 8),
                           **paws((-1.0, -.3, 0, 0), (1.0, -.3, 0, 0), (-.9, .4, 0, 0), (.9, .4, 0, 0))))

    def there(x, at=(0, 0, 0), roll=0, **more):
        return moved(x, dict(more, at=at, Root=(0, 0, -360 + roll)))
    c = model.clip("attack_roll", 4.0, lies=True, heat=((0, 1), (.9, 1.9), (1.2, 2.4), (2.4, 1.3), (4.0, 1)), ground="moves")
    model.keys(c, (
        (0, "linear", {}),
        (.55, "out", gather),
        (.72, "inout", moved(-.25, gather)),
        (.82, "inout", gather),
        (.97, "out", moved(-.3, dict(gather, Root=(0, 9, 35)))),
    ))
    # linear between close keys: the turn gathers speed and does not stop until the ground stops it
    model.keys(c, (
        (1.02, "linear", turned(-30, -1.2)),
        (1.08, "linear", turned(-90, .2)),
        (1.17, "linear", turned(-180, 2.2)),
        (1.27, "linear", turned(-275, 4.2)),
        (1.35, "linear", turned(-345, 5.7)),
    ), steps=False)
    model.keys(c, (
        (1.38, "in", land),
        (1.50, "out", there(6.0, (0, -.35, 0), 5, Neck=(6, 0, 0), Head=(8, 0, -4), Jaw=(-20, 0, 0), **plates(7, 6), **tail(y=(10, 14, 16, 16)))),
        (1.66, "in", there(6.0, (0, -.85, 0), -3, Neck=(-10, 0, 0), Head=(-6, 0, 3), **plates(-4, 4), **tail(y=(14, 20, 24, 24)))),
        (1.86, "inout", there(6.0, (0, -.55, 0), 1, Spine=(0, 0, 7), Neck=(-6, 0, 10), Head=(0, 0, 14), Jaw=(-14, 0, 0), **tail(y=(4, 8, 12, 14)))),
        (2.06, "inout", there(6.0, (0, -.6, 0), 0, Spine=(0, 0, -6), Neck=(-6, 0, -9), Head=(0, 0, -12), Jaw=(-14, 0, 0))),
        (2.45, "inout", there(6.0, (0, -.55, 0), 0, Neck=(-8, 8, 0), Head=(-4, 10, 0), Jaw=(-10, 0, 0))),
    ), steps=False)
    model.keys(c, ((2.45, "linear", there(6.0, (0, -.55, 0), 0, Neck=(-8, 8, 0), Head=(-4, 10, 0), Jaw=(-10, 0, 0))),))
    model.keys(c, (
        (2.45, "linear", there(6.0, (0, -.55, 0), 0, Neck=(-8, 8, 0), Head=(-4, 10, 0), Jaw=(-10, 0, 0))),
        (3.0, "inout", there(4.0, (0, -.25, 0), 4, Spine=(0, -8, 0), Neck=(0, 8, 0), **tail(y=(-8, -12, -14, -16)))),
        (3.5, "inout", there(2.0, (0, -.25, 0), 4, Spine=(0, 6, 0), Neck=(0, 4, 0), **tail(y=(8, 12, 14, 16)))),
        (4.0, "inout", there(0.0)),
    ))
    mark(c, release=.97, hit1=1.08, hit2=1.38, thud1=1.38, recover=1.86)

    # slide: the fore paws drum the ground, one, one, one-two, faster; then it drops on its belly and comes
    def drum(fl=0.0, fr=0.0, k=1.0):
        up = max(fl, fr)
        slam = 0 if up else k
        # one claw goes high and the whole front goes with it; it comes down hard enough to drop the chest
        return dict(at=(.45 * (fl - fr), -.3 * k + .15 * up - .4 * slam, 1.1 * k), Root=(7 * k + 6 * up - 3 * slam, 0, 9 * (fr - fl)), Spine=(2 + 5 * up, 6 * (fr - fl), 4 * (fr - fl)),
                    Neck=(-6 + 8 * up - 6 * slam, 9 * (fl - fr), 0), Head=(2 + 6 * up - 5 * slam, 7 * (fl - fr), 5 * (fr - fl)), Jaw=(-14 * k - 18 * up, 0, 0),
                    **tail((-12 * k, -9 * k, -6 * k, -2), (3 + 12 * (fr - fl), 5 + 16 * (fr - fl), 5 + 18 * (fr - fl), 4 + 18 * (fr - fl))), **plates(6 * k + 3 * up - 6 * slam, 3 + 4 * up),
                    **paws((-.4 - .1 * fl, -.9 * fl, 3.0 * fl, 55 * fl), (.4 + .1 * fr, -.9 * fr, 3.0 * fr, 55 * fr), (-.3, -.2, 0, 0), (.3, -.2, 0, 0)))
    flat = dict(at=(0, -1.0, -2.0), ride=(1, 0, 0), Root=(-2, 0, 0), Neck=(-3, 0, 0), Head=(7, 0, 0), Jaw=(-16, 0, 0), **tail((-6, -3, -1, 0)), **plates(9, -2),
                **paws((-1.0, 2.1, .3, 65), (1.0, 2.1, .3, 65), (-.7, 2.0, .4, 72), (.7, 2.0, .4, 72)))
    c = model.clip("attack_slide", 4.0, heat=((0, 1), (.4, 1.3), (.75, 1.7), (1.15, 2.4), (2.1, 2.6), (2.8, 1.2), (4.0, 1)), ground="moves")
    model.keys(c, (
        (0, "linear", {}),
        (.24, "out", drum(1, 0, .6)), (.38, "in", drum(0, 0, .7)),
        (.58, "out", drum(0, 1, .8)), (.72, "in", drum(0, 0, .85)),
        (.84, "out", drum(1, 0, .95)), (.93, "in", drum(0, 0, .95)),
        (1.02, "out", drum(0, 1, 1.0)), (1.10, "in", drum(0, 0, 1.1)),
        (1.17, "linear", drum(0, 0, 1.2)),
        (1.28, "in", flat),
        (1.55, "linear", dict(flat, Root=(-2, 3, 2), **tail((-6, -3, -1, 0), (8, 10, 8, 6)))),
        (1.82, "linear", dict(flat, Root=(-2, -3, -2), **tail((-6, -3, -1, 0), (-8, -10, -8, -6)))),
        (2.08, "linear", dict(flat, Root=(-2, 2, 2), **tail((-6, -3, -1, 0), (7, 9, 7, 5)))),
        (2.34, "linear", dict(flat, Root=(-2, -2, -2), **tail((-6, -3, -1, 0), (-7, -9, -7, -5)))),
        (2.56, "out", dict(at=(0, -.85, -.4), Root=(3, 9, 6), Spine=(0, 20, 3), Neck=(0, -14, 0), Head=(0, -12, 0), Jaw=(-22, 0, 0), **tail((-4, -4, -3, -2), (-22, -28, -26, -20)),
                           **paws((-.6, -1.2, 0, 0), (-.5, -.6, 0, 0), (-.8, -.3, 0, 0), (.6, -.8, 0, 0)))),     # slews to a stop
        (2.95, "inout", dict(at=(0, -.55, 0), Root=(-2, 8, 0), Neck=(-10, -4, 0), Head=(-6, 0, 0), Jaw=(-14, 0, 0), **tail(y=(-10, -12, -10, -8)),
                             **paws((-.4, -.6, 0, 0), (.5, -.4, 0, 0), (-.4, -.1, 0, 0), (.3, -.4, 0, 0)))),
        (3.45, "inout", dict(at=(0, -.3, 0), Neck=(-6, 0, 0), **paws((0, 0, .6, 10), (.3, -.2, 0, 0)))),
        (4.0, "inout", {}),
    ))
    mark(c, drum1=.38, drum2=.72, drum3=.93, drum4=1.10, release=1.17, trail_on=1.20, trail_off=2.40, recover=2.40)

    # slag spit: the throat fills from below, the head goes up; three lobs, each thrown with the whole neck
    swell = (0, -.75, -.3)
    gather = dict(at=(0, -.1, .55), Root=(5, 0, 0), Spine=(3, 0, 0), Neck=(22, 0, 0), Head=(8, 0, 0), Jaw=(-12, 0, 0), Throat_at=swell, **tail((3, 2, 1, 0)), **plates(2, 2))
    back = lambda side, fill: dict(gather, at=(0, -.05, .6), Neck=(24, 6 * side, 0), Head=(14, 4 * side, 0), Jaw=(-18, 0, 0), Throat_at=tuple(v * fill for v in swell))
    fling = lambda side, fill: dict(at=(0, -.3, -.55), Root=(-3, 0, 0), Spine=(-3, 0, 0), Neck=(3, 9 * side, 0), Head=(2, 8 * side, 0), Jaw=(-44, 0, 0),
                                    Throat_at=tuple(v * fill for v in swell), **tail((-3, -3, -2, -1), (-5 * side, -6 * side, -6 * side, -5 * side)), **plates(-3, 0))
    c = model.clip("attack_spit", 3.2, heat=((0, 1), (.5, 1.5), (.9, 2.6), (1.9, 2.0), (3.2, 1)))
    model.keys(c, (
        (0, "linear", {}),
        (.55, "inout", dict(gather, Throat_at=(0, -.45, -.15))),
        (.92, "inout", back(1, 1.15)),
        (1.02, "in", fling(1, .75)),
        (1.28, "out", back(-1, .95)),
        (1.38, "in", fling(-1, .5)),
        (1.66, "out", back(.3, .65)),
        (1.76, "in", fling(.2, .15)),
        (2.15, "out", dict(at=(0, -.4, 0), Neck=(-9, 0, 0), Head=(-4, 0, 0), Jaw=(-20, 0, 0))),
        (2.6, "inout", dict(at=(0, -.3, 0), Neck=(-7, 3, 0), Head=(-2, -3, 5), Jaw=(-6, 0, 0))),
        (3.2, "inout", {}),
    ))
    mark(c, release=.92, hit1=1.02, hit2=1.38, hit3=1.76, recover=1.95)
    bound(c, 2.05, 2.55, 1.6)

    # plate flare: it braces and goes still while the heat climbs the plates, shaking; then all of it goes out at once
    wide = paws((-.55, -.1, 0, 0), (.55, -.1, 0, 0), (-.5, .2, 0, 0), (.5, .2, 0, 0))

    def brace(k, shake=0.0):
        return dict(at=(.06 * shake, -.65 * k, 0), Root=(0, 0, shake), Spine=(0, shake, 0), Neck=(-9 * k, 0, 0), Head=(-4 * k, shake, 0), Jaw=(-8 * k, 0, 0),
                    **tail((-7 * k, -7 * k, -6 * k, -4 * k), (shake * 2, shake * 3, shake * 3, shake * 3)), **plates(shake, 7 * k + shake), **wide)
    burst = dict(at=(0, .2, .3), Root=(7, 0, 0), Spine=(6, 0, 0), Neck=(24, 0, 0), Head=(18, 0, 0), Jaw=(-46, 0, 0), **tail((-16, -12, -9, -6)), **plates(11, 17), **wide)
    cooling = dict(at=(0, -.85, .1), Root=(-2, 0, 0), Neck=(-13, 4, -3), Head=(-8, 4, -5), Jaw=(-26, 0, 0), **tail((3, 2, 0, -2), (6, 8, 8, 6)), **plates(-5, 6), **wide)

    def flare(name, seconds, rows, heat, **times):
        c = model.clip(name, seconds, heat=heat)
        model.keys(c, rows)
        mark(c, **times)
    flare("attack_flare", 4.2, (
        (0, "linear", {}), (.45, "out", brace(.8)), (.68, "inout", brace(.95, 1.5)), (.82, "inout", brace(1.0, -2)), (.94, "inout", brace(1.0, 2.5)), (1.04, "inout", brace(1.05, -3)),
        (1.15, "linear", brace(1.15)),
        (1.26, "in", burst), (1.55, "out", dict(burst, at=(0, .1, .3), Jaw=(-38, 0, 0), **plates(9, 14))),
        (2.1, "in", cooling), (2.55, "inout", dict(cooling, at=(0, -.75, .1), Neck=(-11, -2, 0))), (3.0, "inout", dict(cooling, at=(0, -.88, .1))),
        (3.6, "inout", dict(at=(0, -.3, 0), Neck=(-4, 0, 0), **paws((-.3, 0, .6, 10), (.55, -.1, 0, 0), (-.5, .2, 0, 0), (.5, .2, 0, 0)))),
        (4.2, "inout", {}),
    ), ((0, 1), (.45, 1.8), (.8, 3.2), (1.15, 5.0), (1.26, 8.0), (1.6, 4.0), (2.3, 1.2), (3.0, .5), (4.2, 1)), heat1=.2, heat2=.6, heat3=.95, release=1.15, hit1=1.26, cool1=1.7, recover=1.7)

    # phase 2: the club swings there and, when you think it is over, back again
    c = model.clip("attack_club_double", 3.9, heat=((0, 1.2), (.8, 2.4), (1.6, 2.0), (2.0, 2.6), (3.9, 1.2)))
    other = dict(at=(.5, -.35, -.1), Root=(0, -11, 6), Spine=(0, -20, -4), Neck=(0, 8, 0), Head=(0, 14, 0), Jaw=(-20, 0, 0), **tail((-4, -4, -3, -2), (24, 30, 32, 26)), **plates(0, 5),
                 **paws((1.4, -.3, 0, 0), (1.2, -.1, 0, 0), (-.4, .6, 0, 0), (-.6, -.3, 0, 0)))
    model.keys(c, (
        (0, "linear", {}), (.45, "out", coil()), (.80, "inout", coil(1.12)),
        (.93, "in", swung), (1.18, "out", dict(swung, Root=(0, 14, -8), Spine=(0, 25, 4), **tail((-4, -4, -3, -2), (-36, -44, -46, -38)))),
        (1.62, "inout", dict(swung, Root=(0, 15, -8), Spine=(0, 26, 4), **tail((-5, -5, -4, -2), (-34, -42, -44, -38)))),
        (1.75, "in", other), (2.02, "out", dict(other, Root=(0, -14, 8), Spine=(0, -25, -4), **tail((-2, -2, -1, 0), (30, 38, 40, 34)))),
        (2.55, "inout", dict(other, Root=(0, -12, 4), Spine=(0, -22, -3), **tail((5, 4, 2, 1), (26, 32, 36, 34)))),
        (3.1, "inout", dict(at=(.2, -.2, 0), Root=(0, -5, 0), Spine=(0, -9, 0), **tail(y=(12, 16, 18, 16)), **paws((.3, -.5, .7, 12), (0, 0, 0, 0), (-.3, .3, 0, 0), (-.3, -.2, 0, 0)))),
        (3.9, "inout", {}),
    ))
    mark(c, release=.82, hit1=.93, release2=1.62, hit2=1.75, recover=2.02)
    bound(c, .40, .75, 1.1)

    # phase 2: two bursts, the second when the first has you running back in
    flare("attack_flare_double", 4.8, (
        (0, "linear", {}), (.45, "out", brace(.85)), (.70, "inout", brace(1.0, 2)), (.84, "inout", brace(1.05, -2.5)), (.98, "linear", brace(1.15)),
        (1.08, "in", burst), (1.40, "out", dict(burst, **plates(9, 14))),
        (1.85, "inout", cooling), (2.10, "out", brace(.9)), (2.22, "inout", brace(1.0, 3)), (2.34, "linear", brace(1.2)),
        (2.44, "in", dict(burst, at=(0, .35, .3), Root=(10, 0, 0), Neck=(28, 0, 0), **paws((-.5, -.3, .9, 18), (.5, -.3, .9, 18), (-.5, .2, 0, 0), (.5, .2, 0, 0)))), (2.75, "out", burst),
        (3.3, "in", cooling), (3.8, "inout", dict(cooling, at=(0, -.95, .1), Neck=(-15, -4, 2))), (4.8, "inout", {}),
    ), ((0, 1.2), (.5, 2.5), (.98, 5), (1.08, 8), (1.9, 2), (2.34, 6), (2.44, 9), (3.4, 1), (4.8, 1.2)), release=.98, hit1=1.08, release2=2.34, hit2=2.44, cool1=2.9, recover=2.9)


def reactions(model):
    for side, (x, z) in (("front", (0, 1)), ("left", (1, 0)), ("right", (-1, 0))):
        c = model.clip("hit_light_" + side, .45, heat=((0, 1), (.06, 1.6), (.45, 1)))
        model.keys(c, (
            (0, "linear", {}),
            (.07, "out", dict(at=(.18 * x, -.1, .22 * z), Root=(1.5 * z, 0, -2.5 * x), Spine=(2 * z, 3 * x, -3 * x), Neck=(7 * z, 8 * x, -6 * x), Head=(8 * z, 10 * x, -7 * x),
                              Jaw=(-14, 0, 0), **tail((3, 2, 1, 0), (-4 * x, -6 * x, -7 * x, -8 * x)), **plates(4 * z, 5 * x))),
            (.20, "inout", dict(at=(.06 * x, -.14, .07 * z), Neck=(-2 * z, -2 * x, 0), Head=(-3 * z, 0, 2 * x), Jaw=(-5, 0, 0), **plates(-2 * z, -2 * x))),
            (.45, "inout", {}),
        ))

    # posture broken: a fore leg gives, then the other, and the belly meets the ground
    broken = dict(at=(0, -1.12, .1), Root=(-4, 0, 7), Spine=(-3, 4, 3), Neck=(-13, 12, 10), Head=(-7, 10, 16), Jaw=(-24, 0, 0), **tail((4, 3, 0, -3), (-10, -14, -14, -12)), **plates(-6, 3),
                  **paws((-1.2, -.3, 0, 0), (.7, -1.0, 0, 0), (-.9, .4, 0, 0), (.8, .6, 0, 0)))

    def breathe(t, k=1.0):
        b = sin(2 * pi * t / 1.3)
        return dict(broken, at=(0, -1.12 + .10 * b * k, .1), Spine=(-3 + 2.5 * b * k, 4, 3), Head=(-7 + 2 * b, 10, 16), Jaw=(-24 - 8 * max(0, -b) * k, 0, 0), Throat_at=(0, -.2 * max(0, b), 0))
    c = model.clip("kneel", 4.0, lies=True, heat=((0, 1.4), (.6, .7), (4, .45)))
    model.keys(c, (
        (0, "linear", {}),
        (.10, "out", dict(at=(0, .1, .35), Root=(7, 0, 0), Neck=(18, 0, 0), Head=(14, 0, 0), Jaw=(-40, 0, 0), **plates(6, 8))),
        (.32, "in", dict(at=(-.4, -.5, .1), Root=(-6, 0, 12), Neck=(4, 0, 6), Jaw=(-20, 0, 0), **paws((-.9, -.4, 0, 0)))),
        (.56, "in", dict(broken, at=(0, -1.2, .1), Neck=(2, 8, 6), Head=(10, 6, 10))),
        (.68, "out", dict(broken, at=(0, -.92, .1), **plates(-10, 6))),
        (.86, "in", broken),
        (1.5, "inout", breathe(1.5)), (2.15, "inout", breathe(2.15)), (2.8, "inout", breathe(2.8)), (3.45, "inout", breathe(3.45)), (4.0, "inout", broken),
    ), steps=False)
    mark(c, thud1=.56, thud2=.86)
    c = model.clip("downed", 2.6, lambda f, u: dict(STAND, **breathe(u * 2.6)), lies=True, heat=((0, .45), (1.3, .7), (2.6, .45)))

    c = model.clip("rise", 1.9, lies=True, heat=((0, .5), (.8, 1.4), (1.4, 2.0), (1.9, 1)))
    model.keys(c, (
        (0, "linear", broken),
        (.42, "inout", dict(broken, at=(0, -1.0, .2), Neck=(6, 0, 0), Head=(4, 0, 0), Jaw=(-6, 0, 0), **paws((-.4, -.3, 0, 0), (.4, -.6, .5, 10), (-.6, .3, 0, 0), (.6, .4, 0, 0)))),
        (.86, "inout", dict(at=(0, -.55, .5), Root=(9, 0, -5), Neck=(10, 0, 0), **paws((-.3, -.3, 0, 0), (.3, -.4, 0, 0), (-.4, .2, .3, 6), (.4, .3, 0, 0)))),
        (1.22, "inout", dict(at=(0, 0, .1), Neck=(14, 0, 0), Head=(14, 0, 0), Jaw=(-42, 0, 0), **plates(3, 10))),
        (1.44, "inout", dict(Spine=(0, 0, 8), Neck=(2, 0, 10), Head=(0, 0, 14), Jaw=(-10, 0, 0), **plates(-3, -7))),
        (1.66, "inout", dict(Spine=(0, 0, -5), Neck=(0, 0, -7), Head=(0, 0, -9), **plates(1, 4))),
        (1.9, "inout", {}),
    ))
    mark(c, step1=.55, step2=1.0, shake1=1.44)

    def pinned(f, u):
        # the finisher: head driven sideways into the ground, throat open, one hind leg still working
        t = u * 1.6
        j = sin(2 * pi * t * 5) * max(0, sin(2 * pi * t / 1.6)) ** 3
        b = sin(2 * pi * t / 1.6)
        return dict(STAND, at=(.04 * j, -1.05 + .08 * b, .2), Root=(2, 0, -5 + .8 * j), Spine=(0, 10, -4), Neck=(-6 + 2 * b, 26 + 2 * j, -22), Head=(-2, 22 + 3 * j, -42 + 3 * j),
                    Jaw=(-38 - 6 * b, 0, 0), Throat_at=(0, -.35 - .15 * b, 0), **tail((2, 1, -1, -3), tuple(v + 6 * sin(2 * pi * t / 1.6 - i * .6) for i, v in enumerate((14, 16, 12, 8)))),
                    **plates(-4 + 2 * j, 4), **paws((-1.0, -.4, 0, 0), (.9, -.8, 0, 0), (-.8, .5 + .5 * max(0, b), .4 * max(0, b), 12 * max(0, b)), (.8, .5, 0, 0)))
    model.clip("pinned", 1.6, pinned, lies=True, heat=((0, .5), (.4, 1.0), (.8, .4), (1.6, .5)))


def phases(model):
    # the roar it opens the fight with: rears as far as it can, which is not far, and brings both fore feet down
    c = model.clip("roar", 2.8, heat=((0, 1), (.8, 2.6), (1.5, 3.4), (2.0, 2.0), (2.8, 1)))
    reared = dict(at=(0, .25, 1.0), Root=(11, 0, 0), Spine=(5, 0, 0), Neck=(20, 0, 0), Head=(14, 0, 0), Jaw=(-50, 0, 0), **tail((-12, -10, -7, -4)), **plates(5, 12),
                  **paws((-.3, -.4, 1.5, 24), (.3, -.4, 1.5, 24), (-.3, -.5, 0, 0), (.3, -.5, 0, 0)))
    down = dict(at=(0, -.7, -.3), Root=(-4, 0, 0), Neck=(2, 0, 0), Head=(6, 0, 0), Jaw=(-52, 0, 0), **tail((-4, -4, -3, -2)), **plates(-7, 10),
                **paws((-.6, -.7, 0, 0), (.6, -.7, 0, 0), (-.3, -.3, 0, 0), (.3, -.3, 0, 0)))
    shake = lambda s: dict(down, at=(.1 * s, -.6, -.3), Head=(8, 9 * s, 6 * s), Neck=(6, 6 * s, 0), Spine=(0, -3 * s, 0), **plates(-3, 10 + 3 * s))
    model.keys(c, (
        (0, "linear", {}), (.30, "inout", dict(at=(0, -.5, .4), Neck=(-10, 0, 0), Head=(-6, 0, 0))),
        (.82, "out", reared), (.98, "linear", dict(reared, at=(0, .32, 1.05))),
        (1.10, "in", down), (1.30, "out", shake(1)), (1.48, "inout", shake(-1)), (1.66, "inout", shake(.8)), (1.84, "inout", shake(-.5)), (2.1, "inout", down),
        (2.8, "inout", {}),
    ))
    mark(c, thud1=1.10, roar1=1.12)

    # plates shed: it shudders, two plates split at the root, slide off to either side and lie there; what was under them is soft
    c = model.clip("roar2", 3.2, heat=((0, 1), (.9, 3.5), (1.35, 6.0), (1.7, 2.0), (3.2, 1.2)))
    hunch = lambda s, k=1.0: dict(at=(.12 * s, -.6 * k, .2), Root=(0, 0, 3 * s), Spine=(-4, 3 * s, -3 * s), Neck=(-12, 4 * s, 0), Head=(-8, 6 * s, 0), Jaw=(-22, 0, 0),
                                 **tail((2, 0, -2, -4), (6 * s, 8 * s, 9 * s, 9 * s)), **plates(2 * s, 4 * s), **paws((-.5, 0, 0, 0), (.5, 0, 0, 0), (-.4, .2, 0, 0), (.4, .2, 0, 0)))
    thrown = dict(at=(0, .1, .4), Root=(9, 0, 0), Neck=(20, 0, 0), Head=(16, 0, 0), Jaw=(-50, 0, 0), **tail((-12, -9, -6, -3)), **paws((-.5, 0, 0, 0), (.5, 0, 0, 0), (-.4, .2, 0, 0), (.4, .2, 0, 0)))

    def gone(left, right, turn_l, turn_r):
        return dict(Plate2_at=left, Plate3_at=right, Plate2=turn_l, Plate3=turn_r)
    model.keys(c, (
        (0, "linear", {}),
        (.35, "out", hunch(1)), (.55, "inout", hunch(-1)), (.72, "inout", hunch(1.3)), (.88, "inout", hunch(-1.3)), (1.04, "inout", hunch(1.5)), (1.18, "inout", hunch(0, 1.3)),
        (1.34, "in", dict(thrown, **gone((-.5, 1.2, 0), (.5, 1.0, .2), (0, 0, 18), (0, 0, -16)))),                   # split
        (1.52, "out", dict(thrown, **gone((-2.6, 1.3, .3), (2.8, .9, .6), (12, 0, 62), (-10, 0, -58)))),
        (1.80, "in", dict(thrown, **gone((-4.6, -2.6, .5), (4.8, -2.8, 1.0), (16, 10, 96), (-14, -10, -92)))),       # on the ground
        (2.3, "inout", dict(at=(0, -.5, 0), Neck=(-8, 8, 0), Head=(-4, 10, 8), Jaw=(-16, 0, 0), **gone((-4.6, -2.9, .5), (4.8, -3.0, 1.0), (16, 10, 96), (-14, -10, -92)))),
        (2.75, "inout", dict(at=(0, -.3, 0), Neck=(-5, -6, 0), **gone((-4.6, -6, .5), (4.8, -6, 1.0), (16, 10, 96), (-14, -10, -92)))),       # sinks into the slag
        (3.2, "inout", gone((0, -14, 0), (0, -14, 0), (0, 0, 0), (0, 0, 0))),
    ))
    c.mark("own", 0)
    mark(c, shed1=1.34, thud1=1.80, roar1=1.36)

    # worn over every other clip once they are gone
    c = model.clip("phase2", 1.0, lambda f, u: dict(STAND, Plate2_at=(0, -14, 0), Plate3_at=(0, -14, 0)))
    c.only = SHED


def dying(model):
    # it tries to stand once more, the fore legs go, it falls on its side of the slag and the fire in it goes out
    heap = dict(at=(0, -2.9, .2), Root=(-2, 0, -13), Spine=(-4, -8, -7), Neck=(-12, -20, -16), Head=(-5, -26, -34), Jaw=(-30, 0, 0),
                **tail((4, 2, -1, -4), (-18, -24, -20, -12), (-6, -8, -8, -6)),
                Plate1=(-10, 0, -20), Plate2=(-6, 0, -30), Plate3=(4, 0, -36), Plate4=(8, 0, -26), Plate5=(-12, 0, -16),
                **paws((-1.5, -1.0, 0, 0), (.3, .9, 0, 0), (-1.2, 1.2, 0, 0), (.9, -.6, 0, 0)))
    c = model.clip("death_full", 4.6, lies=True, heat=((0, 1.5), (.5, 3.0), (1.3, 1.2), (1.9, 1.8), (2.6, .6), (3.2, .25), (4.0, .04), (4.6, 0)))
    model.keys(c, (
        (0, "linear", {}),
        (.22, "out", dict(at=(0, .15, .5), Root=(9, 0, 4), Neck=(22, 0, 0), Head=(18, 0, 0), Jaw=(-52, 0, 0), **plates(8, 14), **tail((-10, -8, -5, -2)))),
        (.75, "inout", dict(at=(.5, -.6, .3), Root=(-5, 0, 10), Neck=(-6, 14, 6), Head=(-2, 12, 10), Jaw=(-30, 0, 0), **paws((-.5, -.5, 0, 0), (.5, .2, 0, 0)))),
        (1.45, "inout", dict(at=(-.3, -.1, .6), Root=(8, 0, -6), Neck=(16, -8, 0), Head=(14, -10, -6), Jaw=(-46, 0, 0), **tail((-8, -6, -4, -2), (8, 10, 10, 8)))),       # one last heave
        (1.75, "linear", dict(at=(-.2, -.15, .55), Root=(6, 0, -8), Neck=(12, -10, 0), Head=(10, -12, -8), Jaw=(-30, 0, 0))),
        (2.45, "in", dict(heap, at=(0, -3.0, .2), Neck=(0, -18, -14), Head=(6, -24, -30))),
        (2.65, "out", dict(heap, at=(0, -2.6, .2), Plate3=(14, 0, -48))),
        (2.95, "in", heap),
        (3.5, "inout", dict(heap, Jaw=(-20, 0, 0), Neck=(-15, -20, -16))),
        (4.6, "inout", dict(heap, Jaw=(-26, 0, 0), Neck=(-15, -22, -17), at=(0, -2.9, .2))),
    ), steps=False)
    mark(c, thud1=2.45, thud2=2.95, out1=2.6, out2=3.2, out3=4.0)


def make():
    model = Model()
    standing_clips(model)
    sleeping(model)
    attacks(model)
    reactions(model)
    phases(model)
    dying(model)
    for c in model.clips.values():
        for n in c.keys:
            c.keys[n].sort(key=lambda k: k[0])
    return model


# ---------------------------------------------------------------- frames

def finish(model, name):
    """The frames of one clip, legs solved, with what the solver does not know: the moved joints, the lantern, the tail."""
    c = model.clips[name]
    a = model.m
    value = c.value
    # the solver turns every channel it does not know into a joint, the moves are taken out again here
    frames = family.reach(c, sink=.3, drift=.8, rounds=4, tol=.12, pull=False)
    sk = a.skeleton
    n = len(frames)
    for f, frame in enumerate(frames):
        for m in MOVES:
            frame[m] = frame.get(m, CF()).at(value(m + "_at", f))
        for j in ("Tail1", "Lantern", "Throat", *PLATES):
            frame.setdefault(j, CF())
    if name == "attack_roll":
        lows, bulks = [], []
        for f, frame in enumerate(frames):
            pose = sk.pose(frame)
            heights = [(pose[p].point(q)[1], q[1]) for p, pts in a.points.items() if p != "Lantern" for q in pts]
            lows.append(min(y for y, _ in heights))
            bulks.append(min(y for y, rest in heights if rest < 6.0))
        rise = [(-.15 - bulks[f]) if value("ride", f)[0] > .5 else 0 for f in range(n)]
        # nothing, pick handles and plate tips too, sinks more than 0.8. Frame by frame, so it never rides higher than
        # what touches the ground makes it; the mean only fills the dips between
        need = [rise[f] + max(0, -.75 - lows[f] - rise[f]) for f in range(n)]
        for f, frame in enumerate(frames):
            lift = max(need[f], sum(need[min(max(f + d, 0), n - 1)] for d in range(-2, 3)) / 5)
            frame["Root"] = frame["Root"].at(R.add(frame["Root"].p, (0, lift, 0)))
    if name != "phase2":
        tails = [t for t in TAILS if t in a.points]
        S.prop(sk, a.points, frames, "Tail1", tails, most=1.0, loop=S.loops(name))
        # the club itself may scrape but not sink
        S.prop(sk, a.points, frames, "Tail3", ["Tail3", "Tail4"], most=1.0, loop=S.loops(name))
    swing = [0.0, 0.0]
    for f, frame in enumerate(frames):
        frame["Lantern"] = CF()
        body = sk.pose(frame)["Body"]
        sway = .5 * sin(2 * pi * f / 70)
        frame["Lantern"] = body.rot().inv() * R.rx(sway * .09)
        low = min(sk.pose(frame)["Lantern"].point(q)[1] for q in a.points["Lantern"])
        if low < 0:
            # it comes to rest on the ground, on its side
            frame["Lantern"] = body.rot().inv() * R.rz(1.45)
            low = min(sk.pose(frame)["Lantern"].point(q)[1] for q in a.points["Lantern"])
            if low < 0:
                frame["Lantern"] = frame["Lantern"].at(body.rot().inv().turn((0, -low, 0)))
    if S.loops(name):
        frames[-1] = dict(frames[0])
    if getattr(c, "only", None):
        frames = [{"Root": CF(), **{j: CF().at(value(j + "_at", f)) for j in c.only}} for f in range(n)]
    return frames


def heat_at(model, name, t):
    keys = model.heat[name]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if t <= b:
            return va + (vb - va) * max(0, t - a) / (b - a)
    return keys[-1][1]


def measure(model, name, frames):
    a = model.m
    sk = a.skeleton
    c = model.clips[name]
    kind = model.ground[name]
    n = len(frames)
    poses = [sk.pose(f) for f in frames]
    out = {"name": name, "seconds": (n - 1) / 60}
    slide, start = 0.0, {}
    for f in range(n):
        for paw in fourleg.PAWS:
            foot, ball = a.legs[paw][0] + "Foot", a.legs[paw][5]
            x, z, lift, heel = c.value(paw, f)
            q = poses[f][foot].point(ball)
            planted = lift < .02 and heel < 8 and c.value("ride", f)[0] < .02 and q[1] < .15
            if isinstance(kind, tuple) and kind[0] == "walk":
                q = (q[0], q[1], q[2] - kind[1] * f / (n - 1))
            elif isinstance(kind, tuple):
                q = R.ry(radians(kind[1] * f / (n - 1))).turn(q)
            if not planted or kind == "moves":
                start.pop(paw, None)
                continue
            start.setdefault(paw, q)
            slide = max(slide, ((q[0] - start[paw][0]) ** 2 + (q[2] - start[paw][2]) ** 2) ** .5)
    out["slide"] = None if kind == "moves" else slide
    low = {}
    for f in range(n):
        for part, pts in a.points.items():
            if part in ("Throat",) or (name.startswith(("roar2", "phase2")) and part in SHED):
                continue
            v = min(poses[f][part].point(q)[1] for q in pts)
            if v < low.get(part, (-.3, 0))[0]:
                low[part] = (v, f)
    out["under"] = low
    out["short"] = max([v for miss in c.miss for v in miss.values()] or [0])
    tip = max(a.points["Tail4"], key=lambda q: q[2])
    path = [poses[f]["Tail4"].point(tip) for f in range(n)]
    speed = [R.size(R.sub(path[f + 1], path[f])) * 60 for f in range(n - 1)]
    out["club"] = (max(speed), speed.index(max(speed)) / 60)
    marks = {k: v / 60 for k, v in c.marks.items()}
    for k in [k for k in marks if k.startswith("hit")]:
        f = round(marks[k] * 60)
        out.setdefault("club_at", {})[k] = max(speed[max(0, f - 8):f + 2])
    return out


# ---------------------------------------------------------------- the file

def store(model, name, frames):
    c = model.clips[name]
    marks = {k: v for k, v in c.marks.items()}
    if hasattr(c, "stride"):
        marks["stride"] = c.stride
    moved = [j for j in frames[0] if j != "Root" and any(R.size(f[j].p) > .002 for f in frames)]
    raw = S.store(name, frames, marks)
    at = {}
    for j in moved:
        # a moved joint keeps a key for every second frame, turns and places at the same ones
        keep = sorted({*range(0, len(frames), 2), len(frames) - 1})
        quats = []
        for f in keep:
            q = frames[f][j].quat()
            if quats and sum(i * k for i, k in zip(quats[-1], q)) < 0:
                q = tuple(-v for v in q)
            quats.append(q)
        raw["joints"][j] = [v for f, q in zip(keep, quats) for v in [f] + [round(x * C.QUAT) for x in q]]
        at[j] = [v for f in keep for v in [f] + [round(x * 1000) for x in frames[f][j].p]]
    raw["at"] = at
    return raw


def export(clips):
    texts = S.files(KIND, clips)
    for name, text in texts.items():
        text = text.replace(f"art/mobs/animate.py from art/mobs/clips_{KIND}.py", "art/mobs/clips_slagback.py")
        for clip, raw in clips.items():
            head = f"\t{clip} = {{\n"
            if not raw["at"] or head not in text:
                continue
            i = text.index("\t\tjoints = {", text.index(head))
            block = "\t\t-- stylua: ignore\n\t\tat = {\n" + "".join(f"\t\t\t{j} = {{ {', '.join(map(str, v))} }},\n" for j, v in raw["at"].items()) + "\t\t},\n"
            text = text[:i] + block + text[i:]
        with open(os.path.join(CLIPS, name + ".luau"), "w", newline="\n") as f:
            f.write(text)
        print(f"  {name}.luau {len(text)} characters")
    if shutil.which("stylua"):
        subprocess.run(["stylua", *(os.path.join(CLIPS, n + ".luau") for n in texts)], check=True)
    old = len(texts) + 1
    while os.path.exists(os.path.join(CLIPS, f"{KIND}_{old}.luau")):
        os.remove(os.path.join(CLIPS, f"{KIND}_{old}.luau"))
        old += 1


def main(args):
    model = make()
    only = [a for a in args if not a.startswith("--")]
    clips = {}
    print(f"{'clip':20}{'s':>5}{'slide':>7}{'short':>7}{'club st/s':>10}{'at':>6}   marks")
    for name, c in model.clips.items():
        if only and name not in only:
            continue
        frames = finish(model, name)
        m = measure(model, name, frames)
        slide = "  -  " if m["slide"] is None else f"{m['slide']:.2f}"
        print(f"{name:20}{m['seconds']:5.2f}{slide:>7}{m['short']:7.2f}{m['club'][0]:10.0f}{m['club'][1]:6.2f}   " + " ".join(f"{k}={v / 60:.2f}" for k, v in c.marks.items()))
        if m["under"]:
            print("      under the floor: " + ", ".join(f"{p} {v:.2f} f{f}" for p, (v, f) in m["under"].items()))
        if "club_at" in m and "club" in name:
            print("      club tip at the blows: " + ", ".join(f"{k} {v:.0f} studs/s" for k, v in m["club_at"].items()))
        clips[name] = store(model, name, frames)
    if "death_full" in clips:
        # it only dies the one way, the game asks for both names
        clips["death"] = clips["death_full"]
    if "--check" not in args and not only:
        export(clips)


# ---------------------------------------------------------------- the strips

# where the evenly spaced pictures would miss the wind up's top or the blow
PICKS = {"attack_slide": (0, .24, .58, .84, 1.02, 1.17, 1.28, 1.8, 2.34, 2.95, 3.45, 4.0),
         "attack_roll": (0, .55, .97, 1.05, 1.11, 1.17, 1.24, 1.30, 1.38, 1.66, 2.45, 3.5),
         "attack_club": (0, .52, .86, .96, 1.12, 1.23, 1.28, 1.33, 1.5, 1.95, 2.5, 3.4)}


def inside(args):
    import bpy
    import numpy as np
    from mathutils import Matrix

    import look
    import stage

    bpy.ops.wm.open_mainfile(filepath=os.path.join(MODEL, KIND + ".blend"))
    body = {p: bpy.context.scene.objects[p] for p in CARD["parts"]}
    lit = {}
    for part, o in body.items():
        o.data.materials[0] = o.data.materials[0].copy()
        for node in o.data.materials[0].node_tree.nodes:
            if node.type == "BSDF_PRINCIPLED":
                lit[part] = (node.inputs["Emission Strength"], node.inputs["Emission Strength"].default_value)
    stage.studio(False)
    scene = bpy.context.scene
    scene.eevee.taa_render_samples = 6
    # the sky a little down, so that the heat can be seen rising
    for node in scene.world.node_tree.nodes:
        if node.type == "BACKGROUND":
            node.inputs[1].default_value *= .7
    man = stage.block_player()
    model = make()
    M = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    look.SHOTS = FILM
    names = [a for a in args if not a.startswith("--")] or list(model.clips)
    for name in names:
        frames = finish(model, name)
        c = model.clips[name]
        last = len(frames) - 1
        marks = {round(v): k for k, v in c.marks.items()}
        hits = sorted(round(v) for k, v in c.marks.items() if k.startswith("hit"))
        picks = {round(last * i / 11) for i in range(12)}
        for h in hits[:3]:
            # the frame before the blow and the blow itself must be among them
            for want in (h - 6, h):
                near = min(picks - {0, last} - set(hits) - {x - 6 for x in hits}, key=lambda p: abs(p - want))
                picks.remove(near)
                picks.add(want)
        if name in PICKS:
            picks = {round(t * 60) for t in PICKS[name]}
        picks = sorted(picks)
        rows = []
        for view, turn, down, reach, up, wide, tall in (("side", 90, 7, 34, 3.6, 460, 250), ("front", 16, 14, 33 if name == "attack_roll" else 23, 3.8, 460, 340)):
            row = []
            for f in picks:
                parts = model.m.skeleton.pose(frames[f])
                for part, o in body.items():
                    cf = parts.get(part)
                    if name == "phase2" or cf is None:
                        cf = CF()
                    o.matrix_world = M @ Matrix(((cf.x[0], cf.y[0], cf.z[0], cf.p[0]), (cf.x[1], cf.y[1], cf.z[1], cf.p[1]), (cf.x[2], cf.y[2], cf.z[2], cf.p[2]), (0, 0, 0, 1))) @ M.inverted()
                    socket, base = lit[part]
                    h = heat_at(model, name, f / 60)
                    socket.default_value = base * (1 if part == "Lantern" else h if part.startswith(("Plate", "Throat")) or h <= 1.5 else h * .55)
                    if name in ("attack_club_double", "attack_flare_double") and part in SHED:
                        o.matrix_world = Matrix.Translation((0, 0, -20))
                man.location = (0, 0, 0)
                look.camera((0, -1.0 if view == "front" else 0, up), turn, down, 80, ortho=reach)
                stand = (11.0, -8.0, 0) if view == "front" else (-9, -15.5, 0)
                stage.stand(man, stand, turn)
                label = f"{name} {view}  {f / 60:.2f}" + (f"  {marks[f]}" if f in marks else "")
                row.append(stage.titled(look.shoot(wide, tall), label))
            rows += [row[:6], row[6:]]
        look.sheet(rows, name + ".jpg")


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    elif "--film" in sys.argv:
        import build
        build.blender(os.path.abspath(__file__), [a for a in sys.argv[1:] if a != "--film"], keep=("mob ", "!!", "look "))
    else:
        main(sys.argv[1:])
