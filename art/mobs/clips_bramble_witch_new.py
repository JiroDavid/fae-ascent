"""The motion of the Bramble Witch's new body. She does not step: the robe and its briar carry her. The hook does the
cutting, her root hand calls, and the ground answers with an arch of briar (Runner) that tears out from under her.

    python3 art/mobs/clips_bramble_witch_new.py [--dry] [clip names]     after pbr.py bramble_witch_new"""
import math
import os
import re
import sys

import mob_motion as M
import pose_biped as P
import skeleton as S
from skeleton import CF, R

KIND = "bramble_witch_new"
RIG = M.Rig(KIND, legs={}, weapons={"hook": ("Staff", (.94, 8.03, -1.68))},
            lag={"Neck": 4, "Mantle": 7, "Skirt": 5, "Hem": 11, "CrownLeft": 5, "CrownRight": 8})

def outer(points):
    """Only the points that can be the lowest of a part however it is turned: the measuring is thirty times faster."""
    ways = [(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z]
    ways += [(x * 2 + y, y * 2 + z, z * 2 + x) for x, y, z in ways]
    return list({tuple(max(points, key=lambda q: R.dot(q, w))) for w in ways})


RIG.points = {part: outer(points) for part, points in RIG.points.items()}

GRIP, TOP, TIP = RIG.pivot["Grip"], (1.66, 7.6, -.82), (.94, 8.03, -1.68)
HIDDEN = (0, -9, 0)
# studs her body floats over the floor. She comes down for the coil, the vault's crouch and landing, a broken guard,
# sleep and death: there she can be reached
HOVER = 1.8
# far enough that a part hung high on her is under the floor even at the top of her leap
DEEP = (0, -30, 0)
LIT = ("LitMantle", "LitLeft", "LitRight")

# angles: chest and hips lean forward with +pitch, arms swing forward with -pitch, +roll takes the right arm out,
# -roll the left one, +yaw turns to her left. aim: where the head of the staff points, hook: where the point of the blade
# goes from there, both as she faces. run: where the arch of briar is (hidden far below), runrot its lean. lit: 0 or 1
UP = dict(aim=(0, 1, 0), hook=(-.7, .1, -.75))
STAND = dict(root=(0, HOVER, 0), turn=(2, 0, 0), Waist=(3, 0, 0), Neck=(2, 0, -4), RightShoulder=(-6, 0, 4), RightElbow=(-10, 0, 0),
             LeftShoulder=(-4, 0, -3), LeftElbow=(-10, 0, 0), run=HIDDEN, runrot=(0, 0, 0), lit=(0, 0, 0), **UP)


def up(x, y, z):
    """A root of a pose she holds while afloat."""
    return (x, y + HOVER, z)


def clip(name, seconds, loop=False, stance=STAND):
    return M.Clip(name, seconds, stance, {}, loop)


def add(base, **change):
    return {k: tuple(a + b for a, b in zip(base.get(k, (0, 0, 0)), change.get(k, (0, 0, 0)))) for k in set(base) | set(change)}


def lane(d, angle=0.0, y=0.0):
    """A place on the ground d studs out, angle degrees to her left."""
    a = math.radians(angle)
    return (-d * math.sin(a), y, -d * math.cos(a))


def answer(m, t0, d, angle=0.0, lean=0, up=.1, stay=.35, deep=-6.2):
    """The briar breaks out of the ground there, stands, and draws back."""
    m.key(t0 - .02, "linear", run=lane(d, angle, deep), runrot=(lean, angle, 0))
    m.key(t0 + up, "out", run=lane(d, angle, 0))
    m.key(t0 + up + stay, "linear", run=lane(d, angle, -.3))
    m.key(t0 + up + stay + .2, "in", run=lane(d, angle, deep))
    m.key(t0 + up + stay + .24, "linear", run=HIDDEN)


class Track:
    """The arch has its own time line beside the body's, so that a key of one does not stop the other."""
    def __init__(self):
        self.keys = [(0, HIDDEN, (0, 0, 0), "linear")]

    def key(self, t, ease="linear", run=None, runrot=None):
        last = self.keys[-1]
        self.keys.append((M.F(t), last[1] if run is None else run, last[2] if runrot is None else runrot, ease))
        return self

    def at(self, f):
        keys = self.keys
        for i in range(1, len(keys)):
            if keys[i][0] >= f:
                a, b = keys[i - 1], keys[i]
                u = M.EASES[b[3]]((f - a[0]) / max(b[0] - a[0], 1))
                return tuple(tuple(p + (q - p) * u for p, q in zip(a[j], b[j])) for j in (1, 2))
        return keys[-1][1], keys[-1][2]


def runner(m):
    m.run = Track()
    return m.run


# ------------------------------------------------ loops
def idle():
    """Still as a post in a hedge: she breathes, the crown stirs by itself, the masked head turns a moment late."""
    m = clip("idle", 3.6, True)
    m.pose(.9, add(STAND, root=(.12, .28, 0), Waist=(-2, 3, 0), Neck=(-2, 9, 2), LeftShoulder=(-5, 0, -5), LeftElbow=(-12, 0, 0),
                   CrownLeft=(0, -4, -4), CrownRight=(0, 3, 2), Mantle=(-3, 0, 0), Skirt=(0, 2, 1), Hem=(0, -3, 0)))
    m.pose(1.8, add(STAND, root=(0, -.1, 0), Neck=(3, 2, -3), CrownRight=(0, 6, 5), LeftElbow=(-4, 0, 0)))
    m.pose(2.7, add(STAND, root=(-.12, .28, 0), Waist=(-2, -3, 0), Neck=(0, -10, -7), LeftShoulder=(-7, 0, -2), LeftElbow=(-18, 0, 0),
                    CrownLeft=(0, 3, 3), Mantle=(-3, 0, 0), Skirt=(0, -2, -1), Hem=(0, 3, 0)))
    m.back(3.6)
    return m


def glide(name, seconds, speed, lean, bob, sway, arm, aim, hook):
    m = clip(name, seconds, True)
    base = add(STAND, turn=(lean * .6, 0, 0), Waist=(lean * .4, 0, 0), Neck=(-lean * .8, 0, 0), Mantle=(lean * 1.3, 0, 0),
               Skirt=(lean * .9, 0, 0), Hem=(lean * 1.8, 0, 0), RightShoulder=(arm, 0, 0), LeftShoulder=(arm * 1.3, 0, -arm * .5))
    base.update(aim=aim, hook=hook)
    a = add(base, root=(sway, -bob, 0), turn=(0, -5, -3), Skirt=(3, 5, 2), Hem=(-4, -8, 0), LeftShoulder=(-9, 0, 0))
    b = add(base, root=(-sway, -bob, 0), turn=(0, 5, 3), Skirt=(3, -5, -2), Hem=(-4, 8, 0), LeftShoulder=(9, 0, 0))
    m.keys = [(0, dict(m.stance, **a), "linear")]
    m.pose(seconds * .25, add(base, root=(0, bob, 0)))
    m.pose(seconds * .5, b)
    m.pose(seconds * .75, add(base, root=(0, bob, 0)))
    m.key(seconds, **dict(m.keys[0][1]))
    return m.gait(seconds, (0, -1), speed, .6, .1)


def walk():
    return glide("walk", .75, 8, 9, .12, .14, -4, (0, 1, -.12), (-.7, 0, -.75))


def run():
    """Bent low, the staff dragged behind her, the briar streaming."""
    return glide("run", .55, 17, 24, .2, .1, 22, (.25, .5, .84), (-.3, .84, -.45))


# ------------------------------------------------ attacks
def guard_back(m, t):
    m.back(t)
    return m


def lash():
    """The hook is drawn far back over her right shoulder and held, then cut down the lane; the briar races along it."""
    m = clip("attack_lash", 1.7)
    cocked = dict(root=up(0, .3, .25), turn=(-8, -38, 0), Waist=(-10, -14, 0), Neck=(8, 34, 0), RightShoulder=(-150, 0, 34),
                  RightElbow=(-34, 0, 0), LeftShoulder=(-78, 0, -8), LeftElbow=(-14, 0, 0), aim=(.25, .55, .8), hook=(0, .8, -.55),
                  Mantle=(-14, 8, 0), CrownLeft=(0, -12, -10), CrownRight=(0, 12, 10), Skirt=(-4, -14, 0), Hem=(0, -18, 0))
    m.pose(.36, cocked, "out")
    m.pose(.7, add(cocked, turn=(-3, -6, 0), RightShoulder=(-8, 0, 0), root=(0, .06, .05)), "inout")
    cut = dict(root=up(0, -.85, -.9), turn=(16, 20, 0), Waist=(28, 16, 0), Neck=(-30, -26, 0), RightShoulder=(-62, 0, 8),
               RightElbow=(-4, 0, 0), LeftShoulder=(34, 0, -36), LeftElbow=(-30, 0, 0), aim=(-.05, -.34, -1), hook=(0, -1, .2),
               Mantle=(26, 0, 0), CrownLeft=(14, 0, -6), CrownRight=(14, 0, 6), Skirt=(12, 16, 0), Hem=(18, 24, 0))
    m.pose(.85, cut, "heavy")
    m.pose(1.1, add(cut, root=(0, -.08, 0), Waist=(4, 2, 0)), "out")
    m.back(1.7)
    k = runner(m)
    k.key(.77, run=lane(4, 0, -6.0), runrot=(-35, 0, 0))
    k.key(.85, "out", run=lane(11, 0, -.4))
    k.key(1.0, "linear", run=lane(28, 0, -.2))
    k.key(1.12, "linear", run=lane(30, 0, -.8))
    k.key(1.32, "in", run=lane(30, 0, -6.4))
    k.key(1.36, "linear", run=HIDDEN, runrot=(0, 0, 0))
    return m.mark("release", .75).mark("trail_on", .75).mark("hit1", .85).mark("trail_off", .9333).mark("recover", 1.1)


def fan():
    """A wide mowing stroke from her right to her left, three lanes' worth: the whole body winds before it."""
    m = clip("attack_fan", 2.3)
    wound = dict(root=up(.3, -.55, .15), turn=(8, -72, 0), Waist=(14, -28, 0), Neck=(-10, 70, 0), RightShoulder=(-30, 0, 82),
                 RightElbow=(-16, 0, 0), LeftShoulder=(-84, 0, 14), LeftElbow=(-24, 0, 0), aim=(.75, -.05, .66), hook=(.6, 0, -.8),
                 Mantle=(6, 22, 0), CrownLeft=(0, -16, -12), CrownRight=(0, 16, 12), Skirt=(4, -22, 0), Hem=(4, -30, 0))
    m.pose(.55, wound, "inout")
    m.pose(1.0, add(wound, turn=(0, -9, 0), Waist=(2, -5, 0), root=(0, -.08, 0)), "inout")
    m.pose(1.07, add(wound, turn=(0, -4, 0)), "linear")
    m.pose(1.2, dict(root=up(0, -.7, -.55), turn=(14, 0, 0), Waist=(20, 0, 0), Neck=(-18, 0, 0), RightShoulder=(-82, 0, 18), RightElbow=(-4, 0, 0),
                     LeftShoulder=(-10, 0, -54), LeftElbow=(-10, 0, 0), aim=(0, -.14, -1), hook=(-1, 0, .1), Mantle=(16, -10, 0),
                     Skirt=(8, 6, 0), Hem=(10, 4, 0)), "linear")
    done = dict(root=up(-.3, -.55, -.35), turn=(10, 74, 0), Waist=(12, 30, 0), Neck=(-10, -68, 0), RightShoulder=(-72, 0, -26),
                RightElbow=(-18, 0, 0), LeftShoulder=(30, 0, -74), LeftElbow=(-22, 0, 0), aim=(-.95, 0, -.3), hook=(.2, 0, 1),
                Mantle=(8, -30, 0), CrownLeft=(0, 10, 8), CrownRight=(0, -10, -8), Skirt=(5, 26, 0), Hem=(6, 40, 0))
    m.pose(1.32, done, "out")
    m.pose(1.6, add(done, turn=(0, 10, 0), Waist=(0, 4, 0), Hem=(0, -14, 0)), "out")
    m.back(2.3)
    k = runner(m)
    k.key(1.05, run=lane(15, -40, -6.2), runrot=(0, -40, 0))
    k.key(1.14, "out", run=lane(15, -36, -.5), runrot=(0, -36, 0))
    for i, a in enumerate((-18, 0, 18, 36)):
        k.key(1.17 + .04 * i, run=lane(15 + (i % 2) * 5, a, -.4), runrot=(0, a, 0))
    k.key(1.55, "in", run=lane(15, 40, -6.4))
    k.key(1.59, run=HIDDEN)
    return m.mark("release", 1.05).mark("trail_on", 1.0667).mark("hit1", 1.2).mark("trail_off", 1.3).mark("recover", 1.5333)


def coil():
    """She sinks and winds the hook low behind her, then turns all the way round; the briar runs the circle with it.
    The middle, against her robe, is safe."""
    m = clip("attack_coil", 2.5)
    low = dict(root=(0, -1.25, 0), turn=(14, -80, 0), Waist=(20, -30, 0), Neck=(-18, 66, 0), RightShoulder=(14, 0, 58),
               RightElbow=(-18, 0, 0), LeftShoulder=(-92, 0, 24), LeftElbow=(-40, 0, 0), aim=(.55, -.28, .78), hook=(.5, -.2, -.6),
               Mantle=(-6, 24, 0), CrownLeft=(20, 14, 16), CrownRight=(20, -14, -16), Skirt=(-6, -24, 0), Hem=(-4, -34, 0))
    m.pose(.6, low, "inout")
    m.pose(1.12, add(low, root=(0, -.15, 0), turn=(2, -14, 0), Waist=(3, -6, 0)), "inout")
    spun = dict(root=(0, -.6, 0), Waist=(6, 6, 0), Neck=(-6, -10, 0), RightShoulder=(-76, 0, 44), RightElbow=(-4, 0, 0),
                LeftShoulder=(-20, 0, -84), LeftElbow=(-8, 0, 0), aim=(.9, -.18, -.4), hook=(-.4, -.1, -.9), Mantle=(44, 0, 0),
                CrownLeft=(0, -20, -22), CrownRight=(0, 20, 22), Skirt=(16, -10, 0), Hem=(36, -20, 0))
    m.pose(1.22, dict(spun, turn=(6, 10, 0)), "in")
    m.pose(1.32, dict(spun, turn=(6, 140, 0)), "linear")
    m.pose(1.42, dict(spun, turn=(6, 250, 0)), "linear")
    m.pose(1.53, dict(spun, turn=(6, 340, 0)), "linear")
    m.pose(1.8, dict(spun, turn=(8, 392, 0), root=(0, -.8, 0), Mantle=(14, -16, 0), Hem=(10, 26, 0), Skirt=(6, 12, 0),
                     RightShoulder=(-40, 0, -10), aim=(-.6, -.2, -.77)), "out")
    m.pose(2.5, {"turn": (2, 360, 0), "root": (0, HOVER, 0)}, "inout")
    k = runner(m)
    k.key(1.14, run=lane(14, -70, -6.2), runrot=(0, -70, 0))
    k.key(1.22, "out", run=lane(14, -20, -.5), runrot=(0, -20, 0))
    for i in range(1, 9):
        a = -20 + 45 * i
        k.key(1.22 + .039 * i, run=lane(14 + 3 * (i % 2), a, -.4), runrot=(0, a, 0))
    k.key(1.72, "in", run=lane(14, 340, -6.4))
    k.key(1.76, run=HIDDEN, runrot=(0, 0, 0))
    return m.mark("release", 1.15).mark("trail_on", 1.15).mark("hit1", 1.3).mark("trail_off", 1.5333).mark("recover", 1.6333)


def thorns():
    """Against whoever stands at her skirts: she shuts like a bud, crown folding over the mask, and bursts."""
    m = clip("attack_thorns", 1.98)
    bud = dict(root=up(0, -.95, .1), turn=(10, 0, 0), Waist=(30, 0, 0), Neck=(34, 0, 0), RightShoulder=(-46, 26, -8),
               RightElbow=(-78, 0, 0), LeftShoulder=(-58, -30, 14), LeftElbow=(-96, 0, 0), aim=(-.35, .94, -.05), hook=(-.6, -.2, -.75),
               Mantle=(-34, 0, 0), CrownLeft=(38, 26, 26), CrownRight=(38, -26, -26), Skirt=(-6, 0, 0))
    m.pose(.45, bud, "out")
    m.pose(.86, add(bud, root=(0, -.16, 0), Waist=(6, 0, 0), Neck=(4, 0, 0), lit=(1, 0, 0)), "inout")
    burst = dict(root=up(0, .45, 0), turn=(-6, 0, 0), Waist=(-18, 0, 0), Neck=(-22, 0, 0), RightShoulder=(-20, 0, 96),
                 RightElbow=(-4, 0, 0), LeftShoulder=(-20, 0, -100), LeftElbow=(-6, 0, 0), aim=(.62, .78, 0), hook=(.7, -.2, -.6),
                 Mantle=(26, 0, 0), CrownLeft=(-10, -26, -30), CrownRight=(-10, 26, 30), Skirt=(0, 0, 0), Hem=(14, 0, 0), lit=(1, 0, 0))
    m.pose(1.0, burst, "snap")
    m.pose(1.28, add(burst, root=(0, -.3, 0), RightShoulder=(0, 0, -10), LeftShoulder=(0, 0, 10)), "out")
    m.back(1.98)
    k = runner(m)
    k.key(.9, run=lane(5, 0, -6.2), runrot=(-28, 0, 0))
    k.key(1.0, "out", run=lane(7, 0, -.8))
    for i in range(1, 6):
        k.key(1.0 + .044 * i, run=lane(7, 72 * i, -.8), runrot=(-28, 72 * i, 0))
    k.key(1.38, "linear", run=lane(7, 360, -1.4))
    k.key(1.58, "in", run=lane(7, 360, -6.4))
    k.key(1.62, run=HIDDEN, runrot=(0, 0, 0))
    return m.mark("release", .87).mark("hit1", 1.0).mark("recover", 1.28)


def vault():
    """She sinks on the planted staff, is flung over the garden, and comes down behind the hook."""
    m = clip("attack_vault", 2.9)
    crouch = dict(root=(0, -1.6, .4), turn=(18, 0, 0), Waist=(26, 0, 0), Neck=(-30, 0, 0), RightShoulder=(-58, 0, 8), RightElbow=(-40, 0, 0),
                  LeftShoulder=(30, 0, -40), LeftElbow=(-20, 0, 0), aim=(0, .86, -.5), hook=(0, -.5, -.86), Mantle=(-10, 0, 0),
                  CrownLeft=(24, 10, 10), CrownRight=(24, -10, -10), Skirt=(-10, 0, 0), Hem=(-8, 0, 0))
    m.pose(.7, crouch, "inout")
    m.pose(1.17, add(crouch, root=(0, -.2, .1), Waist=(5, 0, 0)), "inout")
    over = dict(root=(0, 6.6, 0), turn=(14, 0, 0), Waist=(-16, 0, 0), Neck=(10, 0, 0), RightShoulder=(-168, 0, 16), RightElbow=(-26, 0, 0),
                     LeftShoulder=(-150, 0, -24), LeftElbow=(-30, 0, 0), aim=(0, .6, .8), hook=(0, .8, -.6), Mantle=(62, 0, 0),
                     CrownLeft=(-6, -18, -20), CrownRight=(-6, 18, 20), Skirt=(32, 0, 0), Hem=(46, 0, 0))
    m.pose(1.45, over, "out")
    m.pose(1.6, add(over, root=(0, .25, 0), Waist=(-6, 0, 0), Hem=(8, 0, 0)), "inout")
    land = dict(root=(0, -1.5, -.5), turn=(20, 0, 0), Waist=(36, 0, 0), Neck=(-42, 0, 0), RightShoulder=(-58, 0, 6), RightElbow=(-4, 0, 0),
                LeftShoulder=(-20, 0, -78), LeftElbow=(-18, 0, 0), aim=(0, -.46, -.9), hook=(0, -.9, .45), Mantle=(-46, 0, 0),
                CrownLeft=(20, -6, -8), CrownRight=(20, 6, 8), Skirt=(-6, 0, 0), Hem=(-14, 0, 0))
    m.pose(1.75, land, "heavy")
    m.pose(1.92, add(land, root=(0, -.15, 0), Mantle=(14, 0, 0), Hem=(14, 0, 0)), "out")
    m.pose(2.15, add(land, root=(0, .15, 0), Waist=(-6, 0, 0), Mantle=(14, 0, 0)), "inout")
    m.back(2.9)
    k = runner(m)
    k.key(1.73, run=lane(5, 0, -6.2), runrot=(-18, 0, 0))
    k.key(1.83, "out", run=lane(8, 0, -.5))
    k.key(2.08, run=lane(8, 0, -.9))
    k.key(2.3, "in", run=lane(8, 0, -6.4))
    k.key(2.34, run=HIDDEN, runrot=(0, 0, 0))
    return m.mark("release", 1.2).mark("trail_on", 1.6333).mark("hit1", 1.75).mark("trail_off", 1.8333).mark("recover", 2.0667)


def roots():
    """The staff stands, the root hand rises; three times she pulls it down and three times the ground answers."""
    m = clip("attack_roots", 3.4)
    high = dict(root=up(0, .3, .1), turn=(-4, -10, 0), Waist=(-10, -8, 0), Neck=(-6, 10, 8), RightShoulder=(-24, 0, 30), RightElbow=(-20, 0, 0),
                LeftShoulder=(-162, 0, -26), LeftElbow=(-24, 0, 0), aim=(.08, 1, -.05), Mantle=(-8, 0, 0), CrownLeft=(-4, -14, -18),
                CrownRight=(-4, 14, 18), lit=(1, 0, 0))
    down = dict(root=up(0, -1.0, -.3), turn=(14, 6, 0), Waist=(28, 8, 0), Neck=(-22, -6, 0), RightShoulder=(-20, 0, 34), RightElbow=(-24, 0, 0),
                LeftShoulder=(-46, 0, -8), LeftElbow=(-4, 0, 0), aim=(.14, .97, -.2), Mantle=(-16, 0, 0), CrownLeft=(12, 4, 4),
                CrownRight=(12, -4, -4), lit=(1, 0, 0))
    m.pose(.75, high, "inout")
    for hit in (1.2, 1.9, 2.6):
        if hit > 1.2:
            m.pose(hit - .2, high, "out")
        else:
            m.pose(1.08, add(high, LeftShoulder=(-8, 0, 0), root=(0, .08, 0)), "inout")
        m.pose(hit, down, "heavy")
        m.pose(hit + .2, add(down, root=(0, -.06, 0)), "out")
    m.back(3.4)
    m.shake(2.6, 2.95, 1.6, "CrownLeft", "CrownRight")
    k = runner(m)
    for i, (hit, angle) in enumerate(((1.2, 34), (1.9, 52), (2.6, 20))):
        answer(k, hit, 4.5, angle, -20, .08, .22)
    return m.mark("release", 1.1).mark("hit1", 1.2).mark("hit2", 1.9).mark("hit3", 2.6).mark("recover", 2.8)


def thicket():
    """Both hands lift the staff over the crown, everything she has opens, and the butt is driven into the earth."""
    m = clip("attack_thicket", 2.8)
    lift = dict(root=(0, .8, .2), turn=(-8, 0, 0), Waist=(-16, 0, 0), Neck=(-18, 0, 0), RightShoulder=(-164, 0, 14), RightElbow=(-18, 0, 0),
                LeftShoulder=(-160, 0, -22), LeftElbow=(-26, 0, 0), aim=(0, 1, .1), hook=(-.9, 0, -.4), Mantle=(16, 0, 0),
                CrownLeft=(-14, -30, -34), CrownRight=(-14, 30, 34), Skirt=(4, 0, 0), Hem=(8, 0, 0), lit=(1, 0, 0))
    m.pose(1.0, lift, "inout")
    m.pose(1.5, add(lift, root=(0, .3, .05), Waist=(-4, 0, 0)), "inout")
    drive = dict(root=(0, -1.35, -.45), turn=(14, 0, 0), Waist=(30, 0, 0), Neck=(-20, 0, 0), RightShoulder=(-54, 0, 2), RightElbow=(-24, 0, 0),
                 LeftShoulder=(-60, 0, 10), LeftElbow=(-30, 0, 0), aim=(0, 1, -.12), hook=(-.9, 0, -.4), Mantle=(-14, 0, 0),
                 CrownLeft=(8, -26, -26), CrownRight=(8, 26, 26), Skirt=(8, 0, 0), Hem=(20, 0, 0), lit=(1, 0, 0))
    m.pose(1.7, drive, "heavy")
    m.pose(2.05, add(drive, root=(0, .12, 0), Waist=(-4, 0, 0)), "out")
    m.back(2.8)
    m.shake(1.7, 2.1, 2.0, "CrownLeft", "CrownRight", "Mantle")
    k = runner(m)
    k.key(1.66, run=lane(3.5, 0, -6.2), runrot=(-14, 0, 0))
    k.key(1.8, "out", run=lane(4, 0, .4))
    k.key(2.2, run=lane(4, 0, 0))
    k.key(2.5, "in", run=lane(4, 0, -6.4))
    k.key(2.54, run=HIDDEN, runrot=(0, 0, 0))
    return m.mark("release", 1.5).mark("hit1", 1.7).mark("recover", 2.0667)


# ------------------------------------------------ the rest
ASLEEP = dict(STAND, root=(0, -2.3, .2), turn=(8, 0, 0), Waist=(36, 0, 0), Neck=(36, 0, 6), RightShoulder=(-52, 0, 8), RightElbow=(-70, 0, 0),
              LeftShoulder=(-30, 0, 6), LeftElbow=(-56, 0, 0), aim=(.1, .98, -.18), Mantle=(-26, 0, 0), CrownLeft=(34, 24, 30),
              CrownRight=(34, -24, -30), Skirt=(0, 0, 0), Hem=(0, 0, 0))


def sleep():
    """Kneeling, folded over her staff: at a distance, one more old bush."""
    m = clip("sleep", 4.0, True, ASLEEP)
    m.pose(2.0, add(ASLEEP, root=(0, .09, 0), Waist=(-2, 0, 0), CrownLeft=(-2, 0, 0), CrownRight=(-2, 0, 0)))
    m.back(4.0)
    return m.mark("own", 0)


def wake():
    """The head lifts first. She stands up by the staff, and last the crown opens."""
    m = clip("wake", 2.4, stance=ASLEEP)
    m.pose(.5, add(ASLEEP, Neck=(-40, 14, -6)), "out")
    m.pose(.9, add(ASLEEP, Neck=(-42, 16, -6)), "linear")
    m.pose(1.6, add(STAND, root=(0, -.3, 0), Waist=(10, 0, 0), CrownLeft=(30, 20, 24), CrownRight=(30, -20, -24)), "inout")
    m.pose(1.95, add(STAND, root=(0, .3, 0), Waist=(-10, 0, 0), Neck=(-12, 0, 0), LeftShoulder=(-24, 0, -52),
                     CrownLeft=(-8, -24, -28), CrownRight=(-8, 24, 28), Mantle=(18, 0, 0), lit=(1, 0, 0)), "snap")
    m.pose(2.4, STAND, "inout")
    return m.mark("own", 0)


def roar():
    """No scream, she has no mouth: the butt of the staff strikes, the crown flares and every bud wakes."""
    m = clip("roar", 2.0)
    m.pose(.4, dict(root=up(0, .5, .1), Waist=(-8, 0, 0), Neck=(14, 0, 0), RightShoulder=(-66, 0, 12), RightElbow=(-30, 0, 0),
                    LeftShoulder=(-34, 26, 0), LeftElbow=(-80, 0, 0), aim=(0, 1, 0), CrownLeft=(26, 18, 18), CrownRight=(26, -18, -18)), "out")
    flare = dict(root=up(0, -.45, 0), turn=(-4, 0, 0), Waist=(-14, 0, 0), Neck=(-20, 0, 8), RightShoulder=(-24, 0, 28), RightElbow=(-10, 0, 0),
                 LeftShoulder=(-36, 0, -82), LeftElbow=(-16, 0, 0), aim=(.1, 1, -.05), Mantle=(30, 0, 0), CrownLeft=(-14, -30, -34),
                 CrownRight=(-14, 30, 34), Hem=(12, 0, 0), lit=(1, 0, 0))
    m.pose(.56, flare, "heavy")
    m.pose(1.5, add(flare, root=(0, .08, 0), Neck=(2, -6, -6)), "linear")
    m.back(2.0)
    m.shake(.56, 1.5, 1.4, "CrownLeft", "CrownRight", "Mantle")
    answer(runner(m), .56, 4.0, 150, -20, .12, .7)
    return m.mark("own", 0)


def phase2():
    """What is worn from the second half on: the crown stands wider and the buds stay lit. Only these joints."""
    m = clip("phase2", 2.0, True)
    m.pose(1.0, add(STAND, CrownLeft=(0, -3, -3), CrownRight=(0, 3, 3)))
    m.back(2.0)
    m.only = ("CrownLeft", "CrownRight") + LIT
    m.base = dict(CrownLeft=(-8, -16, -20), CrownRight=(-8, 16, 20))
    for i, (f, state, ease) in enumerate(m.keys):
        m.keys[i] = (f, add(state, lit=(1, 0, 0), **m.base), ease)
    return m


KNEEL = dict(root=(0, -2.0, .2), turn=(10, 0, 8), Waist=(30, 0, 6), Neck=(24, 0, 14), RightShoulder=(-60, 0, 14), RightElbow=(-64, 0, 0),
             LeftShoulder=(-22, 0, -20), LeftElbow=(-20, 0, 0), aim=(.14, .97, -.22), Mantle=(-22, 0, 0), CrownLeft=(22, 12, 8),
             CrownRight=(34, -10, -22))


def kneel():
    m = clip("kneel", .3)
    m.pose(.3, KNEEL, "out")
    return m


def rise():
    m = clip("rise", .6, stance=dict(STAND, **KNEEL))
    m.pose(.6, STAND, "inout")
    answer(runner(m), .03, .1, 0, 0, .1, .2)
    return m


def pinned():
    m = clip("pinned", 1.0, True, dict(STAND, **add(KNEEL, root=(0, -.2, 0), Waist=(8, 0, 0), Neck=(8, 0, 0))))
    m.pose(.5, add(m.stance, root=(0, .07, 0), Neck=(-6, 8, 0), CrownLeft=(4, 0, 0), CrownRight=(-4, 0, 0)))
    m.back(1.0)
    return m


# she goes down into herself: the body folds, the mantle comes over it, the canes of the crown close like a cage
CLOSED = dict(root=(0, -3.15, .3), turn=(20, 0, 0), Waist=(72, 0, 0), Neck=(46, 0, 8), RightShoulder=(-86, 0, 30), RightElbow=(-40, 0, 0),
              LeftShoulder=(-78, 0, -16), LeftElbow=(-44, 0, 0), Mantle=(-30, 0, 0), CrownLeft=(58, 36, 34), CrownRight=(58, -36, -34),
              Skirt=(-6, 0, 0), Hem=(0, 0, 0))


def death_full():
    """The staff goes first. She looks at it, sinks to her knees and into her own mantle, and it closes over her."""
    m = clip("death_full", 2.8)
    m.pose(.35, add(STAND, root=(0, .25, .2), Waist=(-14, 0, 0), Neck=(-18, 0, 6), RightShoulder=(-20, 0, 30), LeftShoulder=(-60, 0, -30),
                    CrownLeft=(-10, -20, -20), CrownRight=(-10, 20, 20), aim=(.3, .95, 0), lit=(1, 0, 0)), "snap")
    m.pose(.95, add(STAND, root=(0, -1.6, .1), Waist=(22, -10, 0), Neck=(6, -34, -10), RightShoulder=(-26, 0, 40), LeftShoulder=(-34, 0, -18),
                    Mantle=(-8, 0, 0), aim=(.82, .5, -.28), hook=(.3, -.3, -.9), lit=(1, 0, 0)), "inout")
    m.pose(1.7, dict(CLOSED, root=(0, -2.6, .25), Waist=(52, 0, 0), Mantle=(-24, 0, 0), CrownLeft=(26, 12, 14), CrownRight=(26, -12, -14),
                     aim=(.98, .02, -.2), hook=(0, 0, -1)), "in")
    m.pose(2.25, dict(CLOSED, aim=(.99, -.03, -.14), hook=(0, 0, -1)), "heavy")
    m.pose(2.8, dict(CLOSED, root=(0, -3.25, .3), aim=(.99, -.04, -.14), hook=(0, 0, -1)), "out")
    return m.mark("own", 0)


def death():
    """After a finisher: already on her knees, she only closes."""
    m = clip("death", .9, stance=dict(STAND, **KNEEL))
    m.pose(.6, dict(CLOSED, aim=(.99, .02, -.14), hook=(0, 0, -1)), "in")
    m.pose(.9, dict(CLOSED, root=(0, -3.25, .3), aim=(.99, -.03, -.14), hook=(0, 0, -1)), "out")
    return m.mark("own", 0)


def stagger():
    """A blow that goes home: the mask is thrown back and the robe follows."""
    m = clip("stagger", .7)
    m.pose(.12, add(STAND, root=(0, -.3, .45), turn=(-8, 12, 4), Waist=(-18, 10, 0), Neck=(-24, -12, 10), RightShoulder=(16, 0, 18),
                    LeftShoulder=(-40, 0, -40), Mantle=(16, 0, 0), CrownLeft=(-8, -6, -8), CrownRight=(-8, 6, 8), Hem=(-10, 0, 0)), "snap")
    m.back(.7)
    return m


def moves():
    return [idle(), walk(), run(), lash(), fan(), coil(), thorns(), vault(), roots(), thicket(), sleep(), wake(), roar(), phase2(),
            kneel(), rise(), pinned(), stagger(), death(), death_full()]


# ------------------------------------------------ what mob_motion does not know: the staff, the arch, the lit buds
def unit(v):
    return R.unit(v)


def across(a, b):
    """b made square to a."""
    d = R.dot(a, b)
    return unit(R.sub(b, R.mul(a, d)))


REST_AIM = unit(R.sub(TOP, GRIP))
REST_HOOK = across(REST_AIM, R.sub(TIP, TOP))


def finish(solve):
    def solved(m):
        frames, slides = solve(m)
        n = len(frames)
        for f, (turns, ats) in enumerate(zip(frames, slides)):
            body = RIG.parts(turns)["RightHand"]
            facing = P.turn((0, m.value("turn", f)[1], 0))
            aim = unit(facing.turn(m.value("aim", f)))
            hook = facing.turn(m.value("hook", f))
            hook = across(aim, hook if R.size(R.sub(hook, R.mul(aim, R.dot(aim, hook)))) > .05 else facing.turn((-1, 0, 0)))
            turns["Grip"] = body.rot().inv() * P.aim(REST_AIM, REST_HOOK, aim, hook)
            where, lean = m.run.at(f) if getattr(m, "run", None) else (HIDDEN, (0, 0, 0))
            turns["Runner"] = CF(where) * P.turn(lean)
            ats["Runner"] = where
            lit = m.value("lit", f)[0] > .5
            for joint in LIT:
                # straight down in the world, however far the body it hangs on is bent
                parent = next(p for name, p, _, _ in RIG.joints if name == joint)
                ats[joint] = (0, 0, 0) if lit else RIG.parts(turns)[parent].rot().inv().turn(DEEP)
                turns[joint] = CF(ats[joint])
        only = getattr(m, "only", None)
        if only:
            frames = [{k: v for k, v in t.items() if k in only or k == "Root"} for t in frames]
            frames = [dict(t, Root=CF()) for t in frames]
            slides = [{k: v for k, v in s.items() if k in only} for s in slides]
        return frames, slides
    return solved


RIG.solve = finish(RIG.solve)


def raw_of(made):
    def build(m, frames, slides):
        raw = made(m, frames, slides)
        # the client only moves a part whose joint also has a turn
        for joint in raw["at"]:
            raw["joints"].setdefault(joint, [0, 0, 0, 0, C_QUAT])
        return raw
    return build


C_QUAT = S.C.QUAT
M.raw_of = raw_of(M.raw_of)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def split():
    """One script cannot hold it all: the later clips go into a second file that the first one brings with it."""
    folder = os.path.join(ROOT, "src", "shared", "Data", "MobClips")
    with open(os.path.join(folder, KIND + ".luau")) as f:
        text = f.read()
    entries = re.findall(r"\n(\t\w+ = \{\n.*?\n\t\},)(?=\n)", text, re.S)
    head = f"--!strict\n-- generated by art/mobs/clips_{KIND}.py, do not edit\n"
    first, second, size = [], [], 0
    for e in entries:
        size += len(e)
        (first if size < 120000 else second).append(e)
    for old in (2, 3):
        path = os.path.join(folder, f"{KIND}_{old}.luau")
        if os.path.exists(path):
            os.remove(path)
    if not second:
        return
    with open(os.path.join(folder, KIND + ".luau"), "w", newline="\n") as f:
        f.write(head + "local clips: { [string]: any } = {\n" + "\n".join(first) + "\n}\n"
                f'for name, clip in require("./{KIND}_2") :: any do\n\tclips[name] = clip\nend\nreturn clips\n')
    with open(os.path.join(folder, KIND + "_2.luau"), "w", newline="\n") as f:
        f.write(head + "return {\n" + "\n".join(second) + "\n}\n")
    print(f"mob {KIND}: split, {len(first)} + {len(second)} clips, {sum(map(len, first))} and {sum(map(len, second))} characters")


if __name__ == "__main__":
    M.run(RIG, moves(), sys.argv[1:])
    if "--dry" not in sys.argv and not [a for a in sys.argv[1:] if not a.startswith("-")]:
        split()
