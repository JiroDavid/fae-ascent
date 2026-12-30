"""Ridge Wolf, drawn as an animal that never stands: the sniffing idle, the trot, a rotary gallop that gathers and
stretches, circling steps, steps for turning on the spot, a lunging bite, the pounce that lands in a skid, hops square
and shakes itself off, the double snap, its blows and its death. Kneeling, being thrown and its life at home are the old
wolf's (clips_wolf.py, home.py), solved again on these legs. No new joint: the rig is the uploaded one.

    python3 art/mobs/clips_ridge_wolf.py            src/shared/Data/MobClips/ridge_wolf*.luau and the numbers
    python3 art/mobs/clips_ridge_wolf.py --check    only the numbers"""
import json
import os
import sys
from math import cos, pi, sin

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clips_wolf  # noqa: E402
import fourleg  # noqa: E402
import skeleton as S  # noqa: E402
from clips_boar_family import reach  # noqa: E402
from fourleg import ZERO, step  # noqa: E402

KIND = "ridge_wolf"
CLIPS = os.path.normpath(os.path.join(HERE, "..", "..", "src", "shared", "Data", "MobClips"))
WAYS = {"front": (0, 1), "back": (0, -1), "left": (1, 0), "right": (-1, 0)}
OWN = ("idle", "walk", "run", "attack_bite", "attack_feint", "attack_lunge", "attack_double", "up", "death") + tuple(f"hit_{size}_{way}" for size in ("light", "heavy") for way in WAYS)


def death(c, lying, limp):
    """It rears at the blow, stumbles on, its forelegs give, it rolls over on its side, kicks twice and lies still."""
    base = dict(ZERO)
    c.lies = True
    c.key(0, **base)
    c.key(4, "out", at=(0, .55, .45), Root=(20, 0, -5), Spine=(14, 0, 0), Neck=(34, 0, 6), Head=(26, 0, 10), Jaw=(-44, 0, 0), Tail=(-24, 0, 0))
    c.key(0, FL=(0, 0, 0, 0), FR=(0, 0, 0, 0))
    c.key(4, "out", FL=(-.10, -.30, 1.90, 50), FR=(.20, -.10, 1.75, 40))
    c.key(6, BL=(0, 0, 0, 0), BR=(0, 0, 0, 0), ride=(0, 0, 0), spin=(0, 0, 0))
    c.key(9, "linear", FL=(-.10, -.20, 1.00, 50), FR=(.20, .10, .80, 40))
    c.key(14, "in", at=(.10, -.45, -.10), Root=(-12, 0, -8), Spine=(-6, -8, -5), Neck=(-4, 12, 8), Head=(-4, 8, 12), Jaw=(-20, 0, 0), Tail=(30, 10, 0),
          FL=(-.30, -.50, 0, 0), FR=(.20, .55, 0, 55))
    c.key(20, "inout", at=(.34, -1.00, -.30), Root=(-20, 8, -18), Spine=(-8, -10, -8), Neck=(16, 6, -6), Head=(14, 0, -8), FL=(-.30, -.10, 0, 40), FR=(.20, .75, .05, 70), BL=(-.20, .15, 0, 0), BR=(.05, -.10, 0, 0))
    c.key(21, ride=(0, 0, 0), spin=(0, 0, 0))
    c.key(33, "in", ride=(1, 0, 0), spin=(1, 0, 0), **limp)
    c.key(34, "in", at=(.35, -2.4, 0), Root=(0, 0, -101), Spine=(-3, 0, 6), Neck=(8, 0, 20), Head=(6, 0, 16), Jaw=(-30, 0, 0), Tail=(-16, 0, 0))
    c.key(39, "out", **{n: lying[n] for n in ("at", "Root", "Spine", "Neck", "Head", "Tail")})
    for f, w in ((42, 1), (45, 0), (48, .5), (51, 0)):
        c.key(f, "inout", **{paw: (v[0], v[1] - .45 * w, v[2] + .2 * w, v[3]) for paw, v in limp.items()})
    c.key(54, "inout", Jaw=(-7, 0, 0), Neck=(-16, 0, -12), Head=(-4, 0, -10))


def add(m):
    base = dict(ZERO)

    def smooth(x):
        x = min(max(x, 0), 1)
        return x * x * (3 - 2 * x)

    def idle(f):
        t = 2 * pi * f / 288
        # nose along the ground for the first half, then up and round
        down = smooth((f - 16) / 26) * (1 - smooth((f - 128) / 24))
        high = smooth((f - 156) / 22) * (1 - smooth((f - 244) / 30))
        sniff = sin(2 * pi * f / 11) * down * (sin(2 * pi * f / 74) > -.3)
        scan = sin(2 * pi * (f - 170) / 92) * high
        return dict(at=(.05 * sin(t), -.04 - .22 * down + .03 * sin(3 * t), -.10 * down), Root=(-3 * down + 2 * high, 0, sin(t)), Spine=(1.2 * sin(3 * t) - 7 * down + 3 * high, 9 * down * sin(2 * t), 0),
                    Neck=(-4 - 30 * down + 30 * high + 1.5 * sniff, 16 * down * sin(2 * t + .6) + 22 * scan, 0), Head=(3 - 8 * down + 2 * sniff + 14 * high, 9 * down * sin(2 * t + 1) + 20 * scan, 5 * scan),
                    Jaw=(-3 - 2.5 * abs(sniff), 0, 0), Tail=(6 + 5 * high, 8 * sin(2 * t), 0), FL=(0, -.28 * down, 0, 0), FR=(0, 0, 0, 0))
    m.clip("idle", 288, idle)

    def walk(f):
        p = f / 40
        t = 2 * pi * p
        feet = {paw: step(p + o, 3.7, .48, .62, 50, front=.02) for paw, o in (("BL", 0), ("FR", .02), ("BR", .5), ("FL", .52))}
        return dict(at=(.03 * sin(t), -.20 + .10 * cos(2 * t + .6), 0), Root=(1.6 * sin(2 * t), 3.5 * sin(t), 2 * sin(t)), Spine=(-2 + 2.5 * sin(2 * t + 1.2), -6 * sin(t), -3 * sin(t)),
                    Neck=(-10 - 3 * sin(2 * t + 1.6), 2 * sin(t), 0), Head=(10 + 3 * sin(2 * t + 1.9), 0, 0), Jaw=(-6, 0, 0), Tail=(8 + 4 * sin(2 * t + 2.4), 8 * sin(t + .8), 0), **feet)
    m.clip("walk", 40, walk).stride = 3.7

    # a rotary gallop as dogs run it (back left, back right, front right, front left), two flights: gathered under the
    # belly with the back arched, and stretched flat with the hind paws trailing
    def run(f):
        p = f / 30
        g = cos(2 * pi * (p - .90))      # 1: gathered, the hind paws reach past the front ones; -1: stretched flat
        feet = {paw: step(p - o, 10.0, .21, lift, 64, front=z) for paw, o, lift, z in (("BL", 0, 1.15, -.38), ("BR", .11, 1.15, -.38), ("FR", .48, 1.25, .12), ("FL", .59, 1.25, .12))}
        return dict(at=(0, -.30 + .24 * cos(4 * pi * (p - .40)) + .06 * g, .24 * g), Root=(17 * g + 1, 0, 2.5 * sin(2 * pi * p)), Spine=(-35 * g - 2, 0, -2.5 * sin(2 * pi * p)),
                    Neck=(-12 + 16 * g, 0, 0), Head=(13 + 1 * g, 0, 0), Jaw=(-12 - 8 * g, 0, 0), Tail=(-8 + 30 * sin(2 * pi * (p - .72)), 6 * sin(2 * pi * p), 0), **feet)
    m.clip("run", 30, run).stride = 10.0

    def sideways(way):
        def fn(f):
            p = f / 36
            t = 2 * pi * p

            def paw(o):
                _, along, lift, heel = step(p + o, 2.6, .6, .58, 26)
                return (-way * along, 0, lift, heel)
            # low, the chest turned in on the one it circles, the eyes never leave him
            return dict(at=(.12 * way * sin(t * 2), -.38 + .07 * cos(2 * t), .06), Root=(-3, 0, -4 * way + 2 * sin(2 * t)), Spine=(-6, 6 * way, 2.5 * sin(t)), Neck=(-16 + 3 * sin(2 * t), 5 * way, 0),
                        Head=(16 - 3 * sin(2 * t), 7 * way, -6 * way), Jaw=(-9 - 3 * sin(t), 0, 0), Tail=(2, -20 * way + 7 * sin(2 * t - 1), 0), FL=paw(0), BR=paw(.04), FR=paw(.5), BL=paw(.54))
        return fn
    for name, way in (("walk_left", -1), ("walk_right", 1)):
        m.clip(name, 36, sideways(way)).stride = 2.6

    # turning on the spot: the front paws walk round one way, the hind paws the other, the head leads
    def turning(way):
        def fn(f):
            p = f / 36
            t = 2 * pi * p

            def paw(o, end):
                _, along, lift, heel = step(p + o, 1.7, .6, .5, 22)
                return (end * way * along, 0, lift, heel)
            return dict(at=(0, -.24 + .05 * cos(2 * t), 0), Root=(-1, 0, 2 * way), Spine=(-3, 9 * way, 1.5 * sin(t)), Neck=(-10, 17 * way, 0), Head=(10, 11 * way, -5 * way),
                        Jaw=(-6, 0, 0), Tail=(8, -18 * way + 6 * sin(2 * t), 0), FL=paw(0, 1), BR=paw(.04, -1), FR=paw(.5, 1), BL=paw(.54, -1))
        return fn
    for name, way in (("turn_left", 1), ("turn_right", -1)):
        m.clip(name, 36, turning(way))

    def shake(c, start, hard=1.0):
        """Shakes itself like a wet dog: the roll runs from the head to the tail."""
        for i, w in enumerate((1, -1, .8, -.6, .35)):
            a = start + i * 3
            c.key(a, "inout", Head=(4, 0, 24 * w * hard))
            c.key(a + 1, "inout", Neck=(-10, 0, 15 * w * hard))
            c.key(a + 2, "inout", Spine=(-2, 0, 11 * w * hard), Root=(0, 0, -5 * w * hard), Jaw=(-9, 0, 0))
            c.key(a + 3, "inout", Tail=(12, 26 * w * hard, 0))

    # a lunging snap: drawn back low, thrown at him with all four paws off the ground, landed and torn sideways
    c = m.clip("attack_bite", 78)
    c.key(0, **base)
    c.key(5, "out", at=(0, -.22, .15), Root=(-2, 0, 0), Spine=(-3, 0, 0), Neck=(-8, 6, 0), Head=(-4, 4, 0), Jaw=(-4, 0, 0))
    c.key(20, "out", at=(.12, -.55, .80), Root=(5, 8, 0), Spine=(4, 16, 5), Neck=(26, 26, 8), Head=(-22, 12, 18), Jaw=(-30, 0, 0), Tail=(-30, -14, 0))
    c.key(31, "linear", at=(.14, -.66, .92), Root=(6, 9, 0), Spine=(6, 18, 6), Neck=(32, 30, 10), Head=(-26, 14, 22), Jaw=(-40, 0, 0), Tail=(-38, -20, 0))
    c.key(8, FL=(0, 0, 0, 0), FR=(0, 0, 0, 0), BL=(0, 0, 0, 0), BR=(0, 0, 0, 0), ride=(0, 0, 0))
    c.key(31, "linear", FL=(0, 0, 0, 0), FR=(0, 0, 0, 0), BL=(0, 0, 0, 0), BR=(0, 0, 0, 0), ride=(0, 0, 0))
    c.key(36, "out", at=(0, .10, .10), Root=(9, 2, 0), Spine=(9, 0, 0), Neck=(4, 4, 0), Head=(-6, 0, 0), Jaw=(-48, 0, 0), Tail=(8, 0, 0), ride=(1, 0, 0),
          FL=(-.05, -.75, .65, 30), FR=(.05, -.95, .80, 20), BL=(-.04, .65, .35, 55), BR=(.04, .80, .40, 55))
    c.key(41, "in", at=(0, -.40, -.95), Root=(-8, -4, 0), Spine=(-8, -8, -3), Neck=(-16, -14, -6), Head=(6, -10, -12), Jaw=(2, 0, 0), Tail=(22, 8, 0), ride=(.4, 0, 0),
          FL=(-.08, -.95, 0, 0), FR=(.10, -1.15, 0, 0), BL=(-.04, .30, .25, 30), BR=(.04, .45, .30, 30))
    c.key(47, "out", at=(-.06, -.50, -1.00), Root=(-6, -8, -3), Spine=(-7, -18, -6), Neck=(-14, -30, -14), Head=(2, -18, -26), ride=(0, 0, 0), BL=(-.04, -.35, 0, 0), BR=(.04, -.20, 0, 0), FL=(-.08, -.95, 0, 0), FR=(.10, -1.15, 0, 0))
    c.key(56, "inout", at=(0, -.34, -.60), Root=(-3, 0, 0), Spine=(-3, 4, 2), Neck=(-9, 10, 4), Head=(2, 6, 6), Jaw=(-8, 0, 0), Tail=(8, -10, 0))
    for paw, a, was in (("BL", 54, (-.04, -.35)), ("FR", 58, (.10, -1.15)), ("BR", 62, (.04, -.20)), ("FL", 66, (-.08, -.95))):
        c.key(a, **{paw: (*was, 0, 0)})
        c.key(a + 4, "linear", **{paw: (was[0] / 2, was[1] / 2, .34, 18)})
        c.key(a + 8, "out", **{paw: (0, 0, 0, 0)})
    c.key(78, "inout", **base)
    c.mark("release", 35).mark("hit1", 41).mark("trail_on", 37).mark("trail_off", 45).mark("recover", 54)

    # the pounce: flat on its belly, then thrown. The server carries it from frame 36 to 57, so no paw is down while it
    # travels. It lands braced, the hind end skids out, it hops square again and shakes the grit off
    c = m.clip("attack_lunge", 102)
    c.key(0, **base)
    c.key(6, "out", at=(0, .06, .10), Root=(2, 0, 0), Spine=(4, 0, 0), Neck=(8, 0, 0), Head=(4, 0, 0))
    c.key(17, "inout", at=(0, -1.10, .60), Root=(-2, 0, 0), Spine=(-8, 0, 0), Neck=(-32, 0, 0), Head=(30, 0, 0), Jaw=(-12, 0, 0), Tail=(-70, 0, 0))
    for f, w in ((21, 1), (25, -1), (29, 1), (32, -1)):     # the hind end wags as it takes aim
        c.key(f, "inout", Root=(-3, 6 * w, 3 * w), Tail=(-78, -16 * w, 0))
    c.key(33, "linear", at=(0, -1.22, .95), Root=(-4, 0, 0), Spine=(-10, 0, 0), Neck=(-34, 0, 0), Head=(32, 0, 0), Jaw=(-18, 0, 0), Tail=(-88, 0, 0))
    c.key(8, FL=(0, 0, 0, 0), FR=(0, 0, 0, 0), BL=(0, 0, 0, 0), BR=(0, 0, 0, 0), ride=(0, 0, 0))
    c.key(16, "out", FL=(-.22, -.45, 0, 0), FR=(.22, -.30, 0, 0), BL=(-.16, .10, 0, 0), BR=(.16, .30, 0, 0))
    c.key(33, ride=(0, 0, 0), FL=(-.22, -.45, 0, 0), FR=(.22, -.30, 0, 0), BL=(-.16, .10, 0, 0), BR=(.16, .30, 0, 0))
    c.key(37, "out", at=(0, .10, .10), Root=(20, 0, 0), Spine=(13, 0, 0), Neck=(-6, 0, 0), Head=(-6, 0, 0), Jaw=(-28, 0, 0), Tail=(0, 0, 0), ride=(1, 0, 0),
          FL=(-.05, -.60, .90, 35), FR=(.05, -.50, .80, 35), BL=(-.12, .80, .15, 70), BR=(.12, .95, .20, 70))
    c.key(46, "out", at=(0, 2.10, -.20), Root=(6, 0, 0), Spine=(10, 0, 0), Neck=(2, 0, 0), Head=(-6, 0, 0), Jaw=(-44, 0, 0), Tail=(14, 0, 0), FL=(-.02, -1.35, .95, 0), FR=(.02, -1.20, .85, 0),
          BL=(-.05, 1.10, .80, 60), BR=(.05, 1.25, .85, 60))
    c.key(52, "in", at=(0, 1.05, .30), Root=(-14, 0, 0), Spine=(-4, 0, 0), Neck=(8, 0, 0), Head=(6, 0, 0), Jaw=(-50, 0, 0), Tail=(-10, 0, 0), FL=(-.10, -1.05, .20, 0), FR=(.10, -.90, .25, 0),
          BL=(-.10, .30, 1.00, 40), BR=(.10, .45, 1.05, 40))
    c.key(57, "linear", at=(0, -.62, 1.10), Root=(-12, 12, 4), Spine=(-9, -6, 0), Neck=(-18, -6, 0), Head=(6, -4, 0), Jaw=(2, 0, 0), Tail=(24, -18, 0),
          FL=(-.20, -.80, 0, 0), FR=(.20, -.62, 0, 0), BL=(-.12, .10, .35, 20), BR=(.12, .20, .30, 20))
    # the skid: front paws braced out ahead, the hindquarters slide round
    c.key(65, "out", at=(.10, -.98, -.10), Root=(4, 46, 9), Spine=(-4, -22, -5), Neck=(-10, -18, -4), Head=(12, -12, 6), Jaw=(-14, 0, 0), Tail=(20, -34, 0),
          FL=(-.20, -.55, 0, 0), FR=(.20, -.40, 0, 0), BL=(-.16, -.15, 0, 0), BR=(.16, .10, 0, 0))
    c.key(72, "inout", at=(.12, -1.05, -.38), Root=(3, 52, 7), Spine=(-6, -24, -4), Neck=(-14, -22, -3), Head=(14, -14, 4), Tail=(18, -20, 0))
    # hops square again
    c.key(75, "out", FL=(-.20, -.55, 0, 0), FR=(.20, -.40, 0, 0), BL=(-.16, -.15, 0, 0), BR=(.16, .10, 0, 0))
    c.key(80, "out", at=(0, .55, -.20), Root=(8, 12, -3), Spine=(6, -4, 0), Neck=(-6, 0, 0), Head=(4, 0, 0), Tail=(-14, 16, 0),
          FL=(-.05, -.20, .65, 20), FR=(.05, -.15, .60, 20), BL=(-.05, .10, .75, 35), BR=(.05, .15, .70, 35))
    c.key(85, "in", at=(0, -.62, -.08), Root=(-4, -4, 0), Spine=(-6, 2, 0), Neck=(-14, 0, 0), Head=(10, 0, 0), Jaw=(-8, 0, 0), Tail=(20, 0, 0), ride=(0, 0, 0),
          FL=(0, 0, 0, 0), FR=(0, 0, 0, 0), BL=(0, 0, 0, 0), BR=(0, 0, 0, 0))
    shake(c, 86, .8)
    c.key(102, "inout", **base)
    c.mark("release", 36).mark("hit1", 57).mark("trail_on", 50).mark("trail_off", 61).mark("recover", 68)

    # one snap, and while you answer it the second, from the other side and upward
    c = m.clip("attack_double", 150)
    c.key(0, **base)
    c.key(6, "out", at=(0, -.10, .12), Neck=(-10, 0, 0), Head=(8, 0, 0))
    c.key(8, FL=(0, 0, 0, 0), FR=(0, 0, 0, 0))
    c.key(14, "out", FL=(-.20, -.40, 0, 0), FR=(.20, -.25, 0, 0))
    c.key(22, "out", at=(0, -.68, .52), Root=(-9, 0, 0), Spine=(-9, 10, 0), Neck=(-6, 24, 8), Head=(8, 14, 18), Jaw=(-34, 0, 0), Tail=(-52, 0, 0))
    for f in range(26, 56, 4):
        c.key(f, "linear", Head=(8 + 2.5 * (-1) ** (f // 4), 15, 19))
    c.key(59, "linear", at=(0, -.74, .66), Root=(-10, 0, 0), Spine=(-10, 12, 0), Neck=(-4, 27, 9), Head=(8, 16, 20), Jaw=(-40, 0, 0), Tail=(-60, 0, 0))
    c.key(63, "linear", at=(0, -.20, -.45), Root=(5, 0, 0), Spine=(4, 0, 0), Neck=(6, 0, 0), Head=(0, 0, 0), Jaw=(-50, 0, 0), FR=(.14, -1.05, .55, 16), Tail=(4, 0, 0))
    c.key(67, "in", at=(0, -.40, -.98), Root=(-6, 0, 0), Spine=(-6, -10, -3), Neck=(-12, -12, -6), Head=(6, -10, -14), Jaw=(2, 0, 0), FR=(.14, -1.15, 0, 0), Tail=(14, 0, 0))
    c.key(76, "out", at=(.06, -.50, -.86), Spine=(-7, -20, -6), Neck=(-12, -34, -12), Head=(0, -16, -24), Jaw=(-4, 0, 0))
    c.key(94, "inout", at=(.16, -.80, -.36), Root=(-8, -8, 3), Spine=(-10, -22, -7), Neck=(-22, -26, -10), Head=(20, -10, -20), Jaw=(-24, 0, 0), Tail=(-44, -14, 0))
    c.key(103, "linear", at=(.18, -.90, -.26), Neck=(-28, -24, -10), Head=(24, -8, -18), Jaw=(-46, 0, 0))
    c.key(107, "linear", Jaw=(-52, 0, 0))
    c.key(111, "in", at=(-.04, -.06, -1.12), Root=(11, 6, -2), Spine=(8, 14, 5), Neck=(0, 20, 8), Head=(-2, 14, 16), Jaw=(2, 0, 0), Tail=(10, 8, 0), FL=(-.14, -1.10, 0, 0))
    c.key(104, FL=(-.20, -.40, 0, 0), FR=(.14, -1.15, 0, 0))
    c.key(108, "linear", FL=(-.18, -.95, .70, 20))
    c.key(119, "out", at=(-.06, -.16, -1.04), Neck=(2, 32, 12), Head=(-8, 18, 24), Jaw=(-12, 0, 0))
    c.key(132, "inout", at=(0, -.30, -.50), Root=(0, 0, 0), Spine=(-2, 0, 0), Neck=(-8, 0, 0), Head=(4, 0, 0), Jaw=(-8, 0, 0), Tail=(6, 0, 0))
    for paw, a, was in (("FR", 123, (.14, -1.15)), ("FL", 135, (-.14, -1.10))):
        c.key(a, **{paw: (*was, 0, 0)})
        c.key(a + 5, "linear", **{paw: (was[0] / 2, was[1] / 2, .28, 18)})
        c.key(a + 10, "out", **{paw: (0, 0, 0, 0)})
    c.key(150, "inout", **base)
    # the first snap is thrown with all four off the ground, as the server carries it forward
    c.key(58, "inout", BL=(0, 0, 0, 0), BR=(0, 0, 0, 0), FL=(-.20, -.40, 0, 0), ride=(0, 0, 0))
    c.key(63, "linear", BL=(-.05, .50, .60, 45), BR=(.05, .60, .65, 45), FL=(-.10, -.90, .70, 25), ride=(.8, 0, 0))
    c.key(67, "in", BL=(0, 0, 0, 0), BR=(0, 0, 0, 0), FL=(-.20, -.40, 0, 0), ride=(0, 0, 0))
    c.mark("release", 60).mark("hit1", 67).mark("hit2", 111).mark("trail_on", 62).mark("trail_off", 114).mark("recover", 120)

    # a blow twists the whole animal away from it, the paws scrabble to catch it, the head comes back at you first
    for name, (x, z) in WAYS.items():
        def tip(back, roll, yaw=0, x=x, z=z):
            return (back * z, yaw * x, -roll * x)
        order = {"front": ("BL", "BR", "FL", "FR"), "back": ("FR", "FL", "BR", "BL"), "left": ("FR", "BR", "FL", "BL"), "right": ("FL", "BL", "FR", "BR")}[name]
        c = m.clip("hit_light_" + name, 21)
        c.key(0, **base)
        c.key(2, "linear", at=(.34 * x, -.14, .42 * z), Root=tip(7, 13, -10), Spine=tip(15, 11, -20), Neck=tip(24, 15, -28), Head=tip(24, 24, -18), Jaw=(-28, 0, 0), Tail=(-26 * z - 12, 30 * x, 0))
        c.key(5, "out", at=(.40 * x, -.26, .50 * z), Root=tip(6, 11, -8), Spine=tip(10, 8, -14), Neck=tip(12, 8, -14), Head=tip(6, 8, -4), Jaw=(-16, 0, 0), Tail=(16, -10 * x, 0))
        c.key(11, "inout", at=(.14 * x, -.34, .16 * z), Root=tip(-2, -3, 3), Spine=(-7, -6 * x, -3 * x), Neck=(-18, -12 * x, 0), Head=(14, -10 * x, 0), Jaw=(-20, 0, 0), Tail=(14, 14 * x, 0))
        c.key(21, "inout", **base)
        for i, paw in enumerate(order[:2]):
            c.key(1 + i * 2, **{paw: (0, 0, 0, 0)})
            c.key(4 + i * 2, "linear", **{paw: (.25 * x, .25 * z, .35, 14)})
            c.key(7 + i * 2, "out", **{paw: (.5 * x, .5 * z, 0, 0)})
            c.key(13 + i * 2, "linear", **{paw: (.5 * x, .5 * z, 0, 0)})
            c.key(18 + i * 2, "out", **{paw: (0, 0, 0, 0)})

        c = m.clip("hit_heavy_" + name, 48)
        c.key(0, **base)
        c.key(3, "out", at=(.60 * x, .35, .65 * z), Root=tip(14, 24, -20), Spine=tip(22, 16, -28), Neck=tip(32, 20, -36), Head=tip(30, 30, -20), Jaw=(-44, 0, 0), Tail=(-24 * z - 10, 44 * x, 0))
        c.key(10, "in", at=(1.05 * x, -.70, 1.10 * z), Root=tip(8, 26, -14), Spine=tip(8, 12, -16), Neck=tip(-6, 4, -10), Head=tip(-8, 0, 0), Jaw=(-18, 0, 0), Tail=(28, -20 * x, 0))
        c.key(19, "inout", at=(1.10 * x, -.66, 1.10 * z), Root=tip(-4, -5, 5), Spine=(-9, 8 * x, 5 * x), Neck=(-26, 14 * x, 8 * x), Head=(22, 10 * x, 8 * x), Jaw=(-28, 0, 0), Tail=(-6, 0, 0))
        shake(c, 23, .55)
        c.key(48, "inout", **base)
        for i, paw in enumerate(order):
            a = 1 + i * 2
            c.key(a, **{paw: (0, 0, 0, 0)})
            c.key(a + 3, "linear", **{paw: (.6 * x, .6 * z, .50, 24)})
            c.key(a + 7, "out", **{paw: (1.15 * x, 1.15 * z, 0, 0)})
            b = 26 + i * 4
            c.key(b, "linear", **{paw: (1.15 * x, 1.15 * z, 0, 0)})
            c.key(b + 4, "linear", **{paw: (.5 * x, .5 * z, .30, 16)})
            c.key(b + 8, "out", **{paw: (0, 0, 0, 0)})

    # it has seen you: a short high howl for the others, then it comes
    c = m.clip("up", 30)
    c.key(0, **base)
    c.key(5, "out", at=(0, -.30, .10), Root=(-4, 0, 0), Spine=(-6, 0, 0), Neck=(-22, 0, 0), Head=(4, 0, 0), Jaw=(-4, 0, 0))
    c.key(12, "out", at=(0, -.16, .38), Root=(14, 0, 0), Spine=(9, 0, 0), Neck=(52, 0, 0), Head=(30, 0, 0), Jaw=(-30, 0, 0), Tail=(-22, 0, 0))
    c.key(22, "linear", at=(0, -.14, .42), Root=(15, 0, 0), Spine=(10, 0, 0), Neck=(56, 0, 0), Head=(32, 0, 0), Jaw=(-34, 0, 0), Tail=(-28, 0, 0))
    c.key(30, "inout", **base)


# the rig's scale in Data/MobRigs/ridge_wolf.luau
BIG = 1.25


def build():
    """The rig card, the skeleton and the clips as the game stores them."""
    with open(os.path.join(HERE, "..", "out", "creatures", KIND, KIND + ".rig.json")) as f:
        card = json.load(f)
    joints = [(j["name"], j["parent"], j["child"], j["pivot"]) for j in card["joints"]]
    clips_wolf.Animal = lambda _, *a: fourleg.Animal(KIND, *a)
    animal, clips = clips_wolf.make(joints)
    last = next(c for c in clips if c.name == "death")
    lying = {n: last.value(n, last.length) for n in ("at", "Root", "Spine", "Neck", "Head", "Tail")}
    limp = {n: tuple(last.value(n, last.length)) for n in fourleg.PAWS}
    clips[:] = [c for c in clips if c.name not in OWN]
    add(animal)
    death(animal.clip("death", 54), lying, limp)
    for c in clips:
        for keys in c.keys.values():
            keys.sort(key=lambda k: k[0])
    out, worst_paw, low = {}, {}, {}
    for c in clips:
        marks = dict((n, f) for n, f in c.marks.items() if n != "stride")
        if hasattr(c, "stride"):
            marks["stride"] = round(c.stride * card["scale"] * BIG, 3)
        frames = reach(c)
        for miss in c.miss:
            for v in miss.values():
                if v > worst_paw.get(c.name, .2):
                    worst_paw[c.name] = v
        depth = min(animal.lowest(frame) for frame in frames)
        if depth < -.25:
            low[c.name] = depth
        frames = [{k: v for k, v in frame.items() if k in animal.skeleton.names} for frame in frames]
        out[c.name] = S.store(c.name, frames, marks)
        out[c.name]["miss"] = c.miss
    print(f"{KIND}: {len(out)} clips: {' '.join(out)}")
    print("  paws short by more than 0.2: " + (", ".join(f"{n} {v:.2f}" for n, v in worst_paw.items()) or "none"))
    print("  under the floor by more than 0.25: " + (", ".join(f"{n} {v:.2f}" for n, v in low.items()) or "none"))
    return card, animal.skeleton, out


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
