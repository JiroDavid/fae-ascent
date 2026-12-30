"""The clips of the road band on the six blocks: road_cutter, road_bowman, band_captain (models: art/mobs/bandits.py).

    python3 bandits6.py [--kinds road_cutter] [--only idle,walk]     check: times, floor, slide, speeds
    python3 bandits6.py --frames                                     art/out/bandits/frames_<kind>.json for bandits_stage.py
    python3 bandits6.py --export                                     src/shared/Data/MobClips/<kind>.luau
    python3 bandits6.py --bandit                                     also writes the Cutter's clips over bandit.luau

The poses and the walk, hurt and fall of the old bandit (bandit6.py) are the base; each man has his own stances."""
import json
import os
import sys
from math import sin, cos, pi, tau, radians, sqrt

import bandit6 as O
from clip6 import Six, fist, HERE
import clip as C
import body6 as B
import rigmath as R
from rigmath import CF, add, sub, mul, move, unit, size, dot, cross, clamp

ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "art", "out", "bandits")
DATA = os.path.join(ROOT, "src", "shared", "Data", "MobClips")
DOWN, UP = (0, -1, 0), (0, 1, 0)
FPS = 60


def r(way, aim, push=None, slide=0.0):
    return fist("right", way, aim, push, slide)


def l(way, aim=(0, .3, -1), push=None, slide=0.0):
    return fist("left", way, aim, push, slide)


# ---------------------------------------------------------------- stances
BASE = {k: dict(getattr(O, k)) for k in ("EASE", "READY", "KNEE", "FLAT", "WALL")}
CUTTER = {
    # the falchion on the shoulder; on guard it is held out to the side, low, so it shows from anywhere
    "EASE": {},
    "READY": {"right": r((.92, -.34, -.2), (.82, -.12, -.56), DOWN, .2), "left": l((-.28, -.5, -.82), slide=.05)},
}
# the bow stands in the left fist
BOW_DOWN = l((-.64, -.56, -.52), (-.2, 1, -.12), (-.8, 0, -.6), -.1)
CUTTER["KNEE"] = {"right": r((.5, -.2, -.85), (.55, -.22, -.8), (0, -.8, .5), .1)}
BOWMAN = {
    "EASE": {"hips": (-.1, -.12, 0, 2, 12, -3), "head": (0, -6, 3), "right": r((.2, -.98, -.05), (0, .3, -1)), "left": BOW_DOWN,
             "right_foot": (.6, .1, 0, -14), "left_foot": (-.6, -.1, 0, 14)},
    "READY": {"hips": (0, -.4, .1, -6, -34, 0), "head": (0, 0, 0), "right": r((.55, -.8, -.2), (0, .3, -1)),
              "left": l((-.55, -.42, -.72), (-.18, 1, -.2), (-.75, -.1, -.65), .15),
              "right_foot": (.85, .8, 0, -40), "left_foot": (-.65, -.95, 0, 6)},
    "KNEE": {"left": l((-.7, -.6, -.35), (.3, .8, -.5), (0, -.5, -.85))},
    "FLAT": {"left": l((-.92, .1, .15), (0, 0, -1), (-1, 0, 0))},
    "WALL": {"hips": (0, -.62, .2, -4, -28, 0), "head": (3, 0, 0), "left": l((.18, -.1, -.97), (.82, .57, 0), (0, 0, -1), .25),
             "right": r((-.5, -.1, -.85), (0, .3, -1), slide=.2)},
}
HEFT = (.62, .7, -.35)
CAPTAIN = {
    "EASE": {"hips": (.1, -.14, 0, 3, -10, 3), "head": (0, 2, -2), "grip": 0,
             "right": r((.12, -.5, -.86), (.3, .6, .74), (.7, -.5, .2)), "left": l((-.5, -.86, -.1)),
             "right_foot": (.8, .15, 0, -20), "left_foot": (-.75, -.15, 0, 18)},
    "READY": {"hips": (0, -.5, .1, -10, -30, 0), "head": (0, 0, 0), "grip": 1, "grip_at": .7,
              "right": r((-.66, -.5, -.56), (.78, .3, -.55), DOWN, .1), "left": l((.5, -.5, -.7)),
              "right_foot": (1.1, .9, 0, -40), "left_foot": (-.85, -1.0, 0, 8)},
    "KNEE": {"grip": 0, "right": r((.35, -.3, -.9), (.2, -.28, -.94), (0, -.6, .8), .2), "left": l((-.55, -.8, -.25))},
    "FLAT": {"grip": 0},
    "WALL": {"hips": (0, -.66, .2, -4, -16, 0), "head": (4, 0, 0), "grip": 1, "grip_at": .65,
             "right": r((-.62, -.2, -.76), (-.55, .83, -.05), (0, 0, -1), .2), "right_foot": (1.15, .9, 0, -34),
             "left_foot": (-.95, -.8, 0, 8)},
}
LOOKS = {"road_cutter": CUTTER, "road_bowman": BOWMAN, "band_captain": CAPTAIN}
WEAPON = {"road_cutter": "sword", "road_bowman": "sword", "band_captain": "greatsword"}
# how heavy he is: his walk, its stride in studs and his run
GAIT = {"road_cutter": (44, 2.1, 28, 3.6), "road_bowman": (40, 1.9, 26, 3.7), "band_captain": (56, 2.3, 36, 3.5)}


def dress(kind):
    """Puts the stances of one man into bandit6, in place: its functions read them."""
    for name, base in BASE.items():
        pose = getattr(O, name)
        pose.clear()
        pose.update(base)
        pose.update(LOOKS[kind].get(name, {}))


def clip(name, length, home=None, loop=False):
    c = Six(name, WEAPON[KIND], length, home or O.READY, loop=loop)
    c.guard(0)
    return c


KIND = "road_cutter"
O.clip = clip


def keys(c, *rows):
    for frame, ease, pose in rows:
        c.key(frame, ease, **pose)
    return c


def plant(c, frames, **feet):
    for f in frames:
        c.key(f, **feet)


# ---------------------------------------------------------------- what all three share
def walk_of(name, way, home, n, studs, lean=-3.0):
    c = O.steps(name, way, home, n, studs, lean=lean)
    c.weapon = WEAPON[KIND]
    c.marks["step1"], c.marks["step2"] = c.marks.pop("foot1"), c.marks.pop("foot2")
    return c


def gaits():
    w, ws, rn, rs = GAIT[KIND]
    ready, ease = O.READY, O.EASE

    def feet(a, b, ay=-25, by=4, az=.5, bz=-.5):
        return {**ready, "right_foot": (a, az, 0, ay), "left_foot": (b, bz, 0, by)}

    def stroll():
        return walk_of("stroll", (0, -1), {**ease, "right_foot": (.55, 0, 0, -10), "left_foot": (-.55, 0, 0, 10)}, w + 16, ws)

    def walk():
        return walk_of("walk", (0, -1), feet(.72, -.62), w, ws)

    def walk_back():
        return walk_of("walk_back", (0, 1), feet(.76, -.66, -30, 4, .6, -.6), w, ws * .8, 4)

    def walk_left():
        # circling: crossing steps, the eyes stay on you
        return walk_of("walk_left", (-1, 0), ready, w, ws * .72, 0)

    def walk_right():
        return walk_of("walk_right", (1, 0), ready, w, ws * .72, 0)

    def run():
        home = {**ready, "hips": (0, -.4, 0, -28 if KIND == "band_captain" else -30, -18, 0), "head": (4, 0, 0),
                "right_foot": (.45, .2, 0, 0), "left_foot": (-.45, .2, 0, 0)}
        if KIND == "road_cutter":
            home.update(right=r((.7, -.5, .52), (.62, -.18, .76), DOWN, .1), left=l((-.3, -.5, -.8)))
        elif KIND == "road_bowman":
            home.update(left=l((-.5, -.75, .42), (-.1, .25, -1), UP, .1), right=r((.35, -.55, -.75), (0, .3, -1)))
        else:
            # the cleaver drags behind him in one hand, the other arm pumps
            home.update(grip=0, right=r((.45, -.72, .52), (.22, -.28, .94), DOWN, .25), left=l((-.35, -.5, -.8)))
        c = walk_of("run", (0, -1), home, rn, rs, 1.0)
        if KIND != "road_bowman":
            for f in range(rn + 1):
                k = cos(tau * f / rn)
                c.key(f, "linear", left=l((-.35 - .1 * k, -.5 + .1 * abs(k), -.8 * k - .1), slide=.05))
        return c

    return [stroll, walk, walk_back, walk_left, walk_right, run]


def idle():
    """Small life: the weapon is shifted, he looks over his shoulder, the weight goes to the other leg."""
    e = O.EASE
    c = clip("idle", 300, e, True)
    h = e["hips"]

    def lean(f, dx, dy, yaw, head, **more):
        c.key(f, "inout", hips=(h[0] + dx, h[1] + dy, h[2], h[3], h[4] + yaw, h[5] - dx * 14), head=head, **more)

    lean(40, 0, -.05, 1, (0, 6, -3))
    lean(80, -.3, -.02, 6, (2, -14, 4))
    lean(118, -.3, -.06, 6, (2, -18, 4))
    lean(140, -.3, -.04, -14, (-2, 62, 0))
    lean(176, -.28, -.05, -16, (-2, 70, 0))
    lean(206, -.1, -.03, 0, (6, 4, 0))
    lean(250, .02, -.07, 2, (8, -4, 0))
    if KIND == "road_cutter":
        for f, up in ((24, .14), (32, 0), (40, .1), (48, 0)):
            c.key(f, "inout", right=r((.05, -.45 + up, -.88), (.34, .66 + up * 1.6, .66 - up), (.7, -.5, .2)))
    elif KIND == "road_bowman":
        # tries the string with two fingers
        c.key(196, "inout", right=r((.2, -.98, -.05), (0, .3, -1)))
        c.key(216, "inout", right=r((-.55, -.35, -.76), (0, .3, -1), slide=.15), head=(10, 10, 0))
        c.key(228, "out", right=r((-.45, -.4, -.8), (0, .3, -1), slide=.1))
        c.key(236, "out", right=r((-.55, -.36, -.75), (0, .3, -1), slide=.15))
        c.key(258, "inout", right=r((.2, -.98, -.05), (0, .3, -1)), head=(2, 0, 0))
    else:
        for f, up in ((214, .12), (226, -.02), (236, .03)):
            c.key(f, "inout", right=r((.12, -.5 + up, -.86), (.3, .6 + up, .74), (.7, -.5, .2)))
    c.guard(300, "inout")
    return c


def ready():
    c = clip("ready", 110, loop=True)
    h = O.READY["hips"]
    c.key(55, "inout", hips=(h[0] - .05, h[1] - .11, h[2] + .03, h[3] - 2, h[4] - 2, 1))
    c.guard(110, "inout")
    return c


def alert(name="alert"):
    """Sees you: the head snaps round first, then the weapon comes up."""
    e, rd = O.EASE, O.READY
    heavy = KIND == "band_captain"
    n = 72 if heavy else 56
    c = clip(name, n, e)
    c.key(7, "out", head=(-4, 0, 0), hips=(.1, -.1, .05, 6, -10, 2))
    c.key(20 if heavy else 16, "linear", hips=(.12, -.16, .12, 9, -24, 3), head=(-6, 0, 0))
    c.key(14, right_foot=e["right_foot"], left_foot=e["left_foot"])
    h = rd["hips"]
    drop = 34 if heavy else 26
    c.key(drop, "in", hips=(h[0], h[1] - .22, h[2] - .1, h[3] - 6, h[4] + 10, 0),
          **{k: rd[k] for k in ("right", "left", "right_foot", "left_foot")}, **({"grip": 1, "grip_at": .75} if heavy else {}))
    c.mark("step1", drop)
    c.key(drop + 10, "out", hips=(h[0], h[1] - .1, h[2], h[3], h[4] + 4, 0))
    c.guard(n, "inout", **rd)
    return c


def up():
    return alert("up")


def guard():
    c = Six("guard", WEAPON[KIND], 60, O.WALL, loop=True)
    c.guard(0)
    h = O.WALL["hips"]
    c.key(30, "inout", hips=(h[0], h[1] - .08, h[2] + .02, h[3] - 1, h[4] - 1, 0))
    c.guard(60, "inout")
    return c


def parry():
    """Takes the blow on the flat and throws it off to his right."""
    c = Six("parry", WEAPON[KIND], 30, O.WALL)
    c.guard(0)
    h = O.WALL["hips"]
    c.key(2, "linear", hips=(0, h[1] - .08, h[2] + .15, 2, h[4] - 6, 2))
    c.key(5, "linear", hips=(.1, h[1] + .1, -.1, 2, h[4] - 30, 4))
    if KIND == "road_bowman":
        c.key(5, "linear", left=l((.5, .1, -.86), (.6, .75, -.3), (.7, 0, -.7), .3))
        c.key(20, "linear", left=l((.7, 0, -.7), (.8, .55, -.2), (.7, 0, -.7), .25))
    else:
        # two fists on a long handle cannot go as far out
        x = -1.0 if KIND == "band_captain" else 0.0
        c.key(5, "linear", right=r((.45 + x, .35, -.85), (.55, .8, -.2), (.7, 0, -.7), .35 + x * .15))
        c.key(9, "out", right=r((.75 + x, .3, -.45 + x * .2), (.75, .62, .15), (.7, 0, -.7), .3 + x * .15),
              hips=(.15, h[1] + .12, -.1, 4, h[4] - 44, 5))
        c.key(20, "linear", right=r((.78 + x, .26, -.4 + x * .2), (.74, .58, .25), (.7, 0, -.7), .28 + x * .15))
    c.guard(30, "inout", **O.READY)
    c.mark("trail_on", 2)
    c.mark("trail_off", 9)
    return c


def parried():
    """His own blow is turned aside: the weapon arm is thrown high and back, the chest is open. The punish window."""
    heavy = KIND == "band_captain"
    n = 84 if heavy else 66
    c = clip("stagger", n)
    h = O.READY["hips"]
    bow = KIND == "road_bowman"
    wide = {"grip": 0} if heavy else {}
    arm = {"left": l((-.85, .45, .28), (-.3, .9, .3), (0, 0, -1), .2), "right": r((.8, -.2, .5), (0, .3, -1))} if bow else \
        {"right": r((.75, .62, .45), (.35, .55, .76), (0, 1, 0), .3), "left": l((-.8, -.3, -.2), slide=.1)}
    c.key(5, "out", hips=(.15, h[1] + .12, .45, 20, h[4] - 26, 7), head=(-14, 14, -5), **arm, **wide)
    c.key(8, "out", right_foot=(1.1, 1.75, 0, -40))
    c.key(14, "linear", hips=(.2, h[1] + .02, .62, 15, h[4] - 32, 8), head=(-4, 12, -4))
    c.key(int(n * .6), "inout", hips=(.18, h[1] - .2, .5, -4, h[4] - 18, 4), head=(14, 6, 0))
    c.key(n - 20, right_foot=(1.1, 1.75, 0, -40), **arm, **wide)
    c.guard(n, "inout")
    return c


def hurts():
    def one(name, length, way, far):
        def make():
            c = O.hurt(name, length, way, far)
            if KIND == "road_bowman":
                # the bow hand stays low, the empty one flails
                a = max(3, round(length * .16))
                c.tracks["left"] = [k for k in c.tracks["left"] if k[0] in (0, length)]
                c.key(a, "out", left=l((-.85, -.45, -.25), (-.2, .9, -.35), (0, -.3, -1), .1))
                c.key(round(length * .5), "linear", left=l((-.8, -.55, -.25), (-.1, .9, -.4), (0, -.3, -1), .1))
            if KIND == "band_captain":
                a = max(3, round(length * .16))
                c.tracks["right"] = [k for k in c.tracks["right"] if k[0] in (0, length)]
                c.key(a, "out", grip=0, right=r((-.3, -.55, -.78), (.8, .5, -.3), DOWN, .1))
                c.key(round(length * .55), "linear", grip=0, right=r((-.4, -.6, -.7), (.8, .4, -.45), DOWN, .1))
                c.key(length, grip=1)
            return c
        make.__name__ = name
        return make

    out = []
    for name, length, way, far in (("hit_light_front", 21, (-16, 14, 5), 1), ("hit_light_back", 21, (12, -34, 0), 1),
                                   ("hit_light_left", 21, (-26, 2, -14), 1), ("hit_light_right", 21, (26, 2, 14), 1),
                                   ("hit_heavy_front", 48, (-30, 26, 8), 1.9), ("hit_heavy_back", 48, (18, -48, 0), 1.9),
                                   ("hit_heavy_left", 48, (-46, 10, -22), 1.8), ("hit_heavy_right", 48, (46, 10, 22), 1.8)):
        # the big one is moved less
        if KIND == "band_captain":
            way, far = tuple(v * .65 for v in way), far * .8 if far > 1 else .8
        out.append(one(name, length, way, far))
    return out


def falls():
    def named(f):
        def make():
            c = f()
            c.weapon = WEAPON[KIND]
            return c
        make.__name__ = f.__name__
        return make

    def kneel():
        """Posture broken: down on one knee, propped on the weapon, the back heaving. Held for the whole opening."""
        c = clip("kneel", 300)
        knee = O.KNEE
        h = knee["hips"]
        more = {k: knee[k] for k in ("grip",) if k in knee}
        c.key(5, "out", hips=(.1, -.4, .5, 24, -44, 8), head=(-18, 0, -6), left=l((-.9, .3, .1), slide=.2) if KIND != "road_bowman" else knee["left"],
              right=r((.95, .5, .1), (.7, .7, .2), DOWN, .2), **more)
        c.key(12, "linear", hips=(.1, -.55, .6, 16, -40, 8))
        c.key(8, "out", right_foot=(1.0, 1.7, 0, -30))
        c.key(20, "in", **knee)
        c.mark("slam1", 20)
        c.key(26, "out", hips=(h[0], h[1] - .12, h[2], h[3] - 8, h[4], h[5]), head=(34, 0, 8))
        for f in range(56, 296, 40):
            up_ = .1 if (f // 40) % 2 else 0
            c.key(f, "inout", hips=(h[0], h[1] - .08 + up_, h[2], h[3] - 4 + up_ * 40, h[4], h[5]), head=(30 - up_ * 100, 0, 7))
        c.key(300, "inout", **knee)
        return c

    def rise():
        """Up from the knee again, pushing off the weapon."""
        c = Six("rise", WEAPON[KIND], 54, O.KNEE)
        c.guard(0)
        h = O.KNEE["hips"]
        c.key(14, "inout", hips=(h[0], h[1] - .15, h[2], h[3] - 12, h[4], h[5]), head=(10, 0, 0))
        c.key(34, "inout", hips=(.05, -.7, -.05, -20, O.READY["hips"][4], 2), head=(-4, 0, 0),
              right=O.READY["right"], left=O.READY["left"], right_foot=(1.0, 1.1, 0, -36), left_foot=O.READY["left_foot"])
        c.mark("step1", 36)
        c.guard(54, "inout", **O.READY)
        return c

    def death_full():
        c = O.death_full()
        c.weapon = WEAPON[KIND]
        if KIND == "band_captain":
            c.tracks["grip"] = []
            c.key(0, grip=0)
        return c

    return [kneel, rise, death_full] + [named(f) for f in (O.launched, O.slammed, O.downed, O.pinned)]


def falter():
    """The captain is down: a step back, a look left and right for the others, the weapon sinks."""
    c = clip("falter", 150)
    h = O.READY["hips"]
    c.key(9, "out", hips=(.1, h[1] + .2, .5, 10, h[4] - 6, 3), head=(-10, 0, 0))
    c.key(16, right_foot=(1.05, 1.8, 0, -40))
    c.key(40, "inout", head=(0, 52, 0), hips=(.1, h[1] + .05, .55, 2, h[4] + 14, 2))
    c.key(56, "linear", head=(0, 58, 0))
    c.key(84, "inout", head=(2, -55, 0), hips=(-.1, h[1], .5, -2, h[4] - 20, -2))
    c.key(100, "linear", head=(2, -58, 0))
    drop = {"road_bowman": {"left": BOW_DOWN}, "road_cutter": {"right": r((.45, -.88, -.15), (.3, -.3, -.9), DOWN, .1)},
            "band_captain": {"grip": 0, "right": r((.3, -.92, -.2), (.1, -.2, -.97), DOWN, .2), "left": l((-.6, -.8, 0))}}[KIND]
    c.key(120, "inout", head=(12, 0, 0), hips=(0, h[1] - .08, .55, -10, h[4], 0), right_foot=(1.05, 1.8, 0, -40), **drop)
    c.key(150, "inout", head=(10, 0, 0), hips=(0, h[1] - .1, .55, -10, h[4], 0), **drop)
    return c


# ---------------------------------------------------------------- at the camp fire
SEAT = {"hips": (0, -.9, .3, -18, -6, 0), "head": (2, 0, 0), "right": r((-.12, -.35, -.93), (0, .3, -1), slide=.15),
        "left": l((.12, -.35, -.93), slide=.15), "right_foot": (.75, -.75, 0, -20), "left_foot": (-.75, .9, 0, 10)}


def seat_of():
    if KIND == "road_bowman":
        return {**SEAT, "left": l((-.6, -.7, -.3), (0, 1, -.1), (0, 0, -1), .2), "grip": 0}
    # the weapon stands in the ground beside him
    return {**SEAT, "right": r((.75, -.6, -.28), (.2, -.2, -.96), DOWN, .1), "grip": 0}


def home_fire():
    """Crouched at the fire: palms to the flames, rubbed together, one look over the shoulder."""
    seat = seat_of()
    c = Six("home_fire", WEAPON[KIND], 360, seat, loop=True)
    c.guard(0)
    h = seat["hips"]
    free = "right" if KIND == "road_bowman" else "left"
    f_ = r if free == "right" else l
    s = -1 if free == "right" else 1

    def hand(f, x, y, z, ease="inout"):
        c.key(f, ease, **{free: f_((x * s, y, z), (0, .3, -1), slide=.2)})

    for f, y in ((40, -.3), (80, -.38), (110, -.3)):
        hand(f, .12, y, -.93)
    for i in range(7):
        hand(130 + i * 9, .5 if i % 2 else .42, -.42 + .09 * (i % 2), -.78, "linear")
    hand(210, .12, -.34, -.93)
    c.key(90, "inout", hips=(h[0], h[1] - .07, h[2], h[3] - 3, h[4], h[5]))
    c.key(215, "inout", hips=(h[0], h[1], h[2], h[3], h[4] + 4, h[5]), head=(4, 0, 0))
    c.key(250, "inout", head=(-4, 68, 0), hips=(h[0], h[1] + .06, h[2], h[3] + 4, h[4] + 18, h[5]))
    c.key(290, "linear", head=(-4, 72, 0))
    c.key(322, "inout", head=(4, 0, 0))
    c.guard(360, "inout")
    return c


def home_talk():
    """Stands and talks: the free hand argues, the head nods, a shrug."""
    e = O.EASE
    c = clip("home_talk", 330, e, True)
    free = "right" if KIND == "road_bowman" else "left"
    f_ = r if free == "right" else l
    s = -1 if free == "right" else 1
    h = e["hips"]

    def say(f, way, head=None, yaw=0, ease="inout"):
        c.key(f, ease, **{free: f_((way[0] * s, way[1], way[2]), (0, .3, -1), slide=.1)},
              hips=(h[0], h[1] - .03, h[2], h[3] + (2 if f % 2 else -2), h[4] + yaw, h[5]), **({"head": head} if head else {}))

    say(30, (.3, -.35, -.89), (-4, 0, 0), 6)
    say(46, (.45, -.6, -.66), (6, 0, 0), 4)
    say(62, (.3, -.3, -.9), (-3, 4, 0), 8)
    say(96, (.8, -.4, -.45), (0, 10, 5), 12)
    say(130, (.5, -.86, -.1), (0, 0, 0), 2)
    say(168, (.45, -.84, -.3), (10, -6, 0), -4)
    say(182, (.45, -.84, -.3), (-2, -6, 0), -4)
    say(196, (.45, -.84, -.3), (9, -6, 0), -4)
    say(236, (-.1, -.2, -.97), (-8, -22, 0), -10)
    say(262, (.7, .05, -.7), (-6, -26, 0), -14)
    say(290, (.4, -.7, -.6), (4, -8, 0), -4)
    c.guard(330, "inout")
    return c


def home_watch():
    """Looks about: a hand over the eyes, one side, then the other."""
    e = O.EASE
    c = clip("home_watch", 390, e, True)
    free = "right" if KIND == "road_bowman" else "left"
    f_ = r if free == "right" else l
    s = -1 if free == "right" else 1
    h = e["hips"]
    brow = f_((-.62 * s, .72, -.32), (0, .3, -1), slide=.2)
    c.key(36, "inout", **{free: brow}, hips=(h[0], h[1] - .02, h[2], -6, h[4], h[5]), head=(-6, 0, 0))
    c.key(110, "inout", head=(-6, 46, 0), hips=(h[0] - .1, h[1], h[2], -5, h[4] + 34, h[5]))
    c.key(150, "linear", head=(-6, 52, 0), **{free: brow})
    c.key(230, "inout", head=(-4, -48, 0), hips=(h[0] + .1, h[1], h[2], -5, h[4] - 36, h[5]))
    c.key(272, "linear", head=(-4, -52, 0), **{free: brow})
    c.key(318, "inout", **{free: e[free]}, head=(6, -10, 0), hips=(h[0], h[1], h[2], h[3], h[4], h[5]))
    c.guard(390, "inout")
    return c


# ---------------------------------------------------------------- Road Cutter
def attack_shove():
    """Steps in and drives the pommel into the chest."""
    c = clip("attack_shove", 90)
    c.key(15, "out", hips=(.15, -.62, .35, 2, -58, 4), head=(0, 4, 0), right=r((.55, -.2, .5), (.15, .1, 1), DOWN, -.2),
          left=l((-.2, -.2, -.96), slide=.3))
    c.key(31, "linear", hips=(.18, -.7, .45, 4, -66, 5), right=r((.55, -.18, .58), (.12, .12, 1), DOWN, -.25))
    c.mark("windup", 15)
    c.mark("glint1", 22)
    c.key(30, left_foot=(-.75, -1.05, 0, 4), right_foot=(.95, .95, 0, -42))
    c.mark("release", 33)
    c.key(38, "in", left_foot=(-.7, -2.0, 0, 8))
    c.hit(39, "linear", hips=(-.1, -.82, -.85, -18, 22, -4), head=(8, 0, 0), right=r((-.25, .02, -.97), (.1, .1, 1), DOWN, .55),
          left=l((-.85, -.2, .45), slide=.1))
    c.mark("step1", 38)
    c.key(43, "out", hips=(-.12, -.9, -.98, -23, 30, -5), right=r((-.3, -.02, -.95), (.1, .06, 1), DOWN, .5))
    c.mark("recover", 47)
    c.key(62, "linear", hips=(-.12, -.94, -.94, -23, 30, -5), left_foot=(-.7, -2.0, 0, 8), right_foot=(.95, .95, 0, -42))
    c.guard(90, "inout")
    return c


def attack_late():
    """The one that lies: it rises like the first cut and stays up, the weight sinks, the blade comes when you have guarded."""
    c = clip("attack_late", 144)
    c.key(14, "out", hips=(.15, -.45, .28, 6, -66, 4), head=(-4, 4, -4), right=r((.72, .66, .3), (.4, .72, .56), (.6, .1, -.7), .2),
          left=l((-.5, .1, -.85), slide=.1))
    c.key(34, "linear", hips=(.2, -.6, .44, 11, -82, 7), right=r((.66, .76, .34), (.3, .78, .55), (.6, .1, -.7), .25),
          left=l((-.55, .14, -.82), slide=.2))
    c.mark("windup", 14)
    c.mark("glint1", 27)
    # the false start: the hips dip and nothing comes
    c.key(40, "out", hips=(.18, -.82, .34, 4, -72, 6))
    c.key(52, "linear", hips=(.22, -.7, .46, 12, -88, 8), head=(-8, 6, -4), right=r((.64, .8, .36), (.2, .7, .68), (.6, .1, -.7), .3))
    c.mark("glint2", 47)
    c.key(50, left_foot=(-.75, -1.05, 0, 4), right_foot=(.95, .95, 0, -55))
    c.key(58, "in", left_foot=(-.75, -2.1, 0, 12))
    c.mark("release", 54)
    c.mark("trail_on", 54)
    c.key(56, "linear", hips=(0, -.82, -.2, -8, -30, 0), right=r((.65, .82, -.35), (.55, .82, -.1), (.3, .1, -.9), .3))
    c.hit(60, "linear", hips=(-.15, -1.1, -.75, -30, 40, -8), head=(8, 0, 6), left=l((-.8, 0, .6), slide=.15),
          right=r((.02, -.12, -1), (-.05, -.42, -.9), (-.6, -.6, 0), .5))
    c.key(63, "out", hips=(-.24, -1.18, -.85, -36, 60, -9), right=r((-.6, -.5, -.62), (-.8, -.56, .1), (-.2, -.6, .8), .4))
    c.mark("slam1", 60)
    c.mark("step1", 58)
    c.mark("trail_off", 65)
    c.mark("recover", 68)
    c.key(96, "linear", hips=(-.24, -1.24, -.82, -37, 58, -9), head=(14, 0, 6), right=r((-.6, -.52, -.6), (-.78, -.6, .12), (-.2, -.6, .8), .38),
          left_foot=(-.75, -2.1, 0, 12), right_foot=(.95, .95, 0, -45))
    c.key(122, "inout", hips=(0, -.7, -.3, -14, -10, 0), head=(6, 0, 0))
    c.guard(144, "inout")
    return c


# ---------------------------------------------------------------- Road Bowman
def aim_pose(pitch, yaw, draw, hips_y=-.55, hips_z=.1, lean=0.0, bow_slide=.3):
    """The bow arm out along the shot, the string fist draw studs behind the bow. pitch: of the shot; yaw: how far side on."""
    hips = (0, hips_y, hips_z, lean, yaw, 0)
    torso = R.motion(hips)
    way = (0, sin(radians(pitch)), -cos(radians(pitch)))
    # canted, as a tall bow is shot from the knee
    up_ = (.36, .93 * cos(radians(pitch)), .93 * sin(radians(pitch)))
    joint_l, joint_r = torso.point((-1.5, .5, 0)), torso.point((1.5, .5, 0))
    # the bow arm a little across the chest, so the line of the shot passes under his eye
    toward = unit(add(way, mul(torso.turn((1, 0, 0)), .22)))
    grip = add(joint_l, mul(toward, B.REACH + bow_slide))
    nock = sub(grip, mul(way, draw))
    d = sub(nock, joint_r)
    left = fist("left", torso.back(toward), up_, way, bow_slide)
    right = fist("right", torso.back(unit(d)), way, DOWN, clamp(size(d) - B.REACH, -.35, .7))
    return {"hips": hips, "left": left, "right": right, "head": (-pitch * .6, -yaw * .92, 0)}


KNEEL_FEET = {"right_foot": (.8, 1.45, 0, -55), "left_foot": (-.62, -.85, 0, 4)}
QUIVER = {"right": r((.45, .9, .1), (0, 1, .2), (0, 0, -1), .2)}


def shot(name, length, pitch, release, second=None, kneel=True):
    """Down on one knee, an arrow out of the quiver, onto the string, a long draw, the string held, loose."""
    low = -1.05 if kneel else -.62
    c = clip(name, length)
    nocked = aim_pose(pitch, -62, .72, low, .12)
    drawn = aim_pose(pitch, -66, 2.55, low, .14)
    set_ = aim_pose(pitch, -68, 2.66, low - .05, .18, 3)
    c.key(10, "out", hips=(.05, -.8, .2, -4, -44, 0), **QUIVER)
    plant(c, (12,), right_foot=O.READY["right_foot"], left_foot=O.READY["left_foot"])
    c.key(18, "out", **KNEEL_FEET)
    c.mark("step1", 18)
    c.key(24, "inout", **nocked)
    c.mark("nock1", 24)
    c.key(release - 14, "out", **drawn)
    c.mark("windup", 24)
    c.mark("glint1", release - 18)
    c.key(release - 4, "linear", **set_)
    c.mark("release", release - 4)
    c.key(release - 1, "linear", **set_)
    c.mark("hit1", release)
    c.mark("loose1", release)
    loosed = aim_pose(pitch, -72, 3.1, low - .02, .24, 5)
    c.key(release + 4, "out", pin=True, right=loosed["right"], left=aim_pose(pitch - 7, -72, 1.0, low, .2, 4)["left"],
          hips=loosed["hips"], head=loosed["head"])
    c.key(release + 18, "linear", **{**loosed, "hips": (0, low + .02, .2, 3, -70, 0)})
    feet_at = release + 18
    if second:
        c.key(release + 26, "inout", **QUIVER, hips=(0, low + .06, .14, -2, -52, 0))
        c.key(second - 30, "inout", **aim_pose(pitch + 6, -62, .72, low, .12))
        c.mark("nock2", second - 30)
        c.key(second - 8, "out", **aim_pose(pitch + 6, -66, 2.55, low, .14))
        c.key(second - 1, "linear", **aim_pose(pitch + 6, -68, 2.66, low - .05, .18, 3))
        c.mark("glint2", second - 14)
        c.mark("hit2", second)
        c.mark("loose2", second)
        after = aim_pose(pitch + 6, -72, 3.1, low - .02, .24, 5)
        c.key(second + 4, "out", pin=True, **after)
        c.key(second + 16, "linear", **after)
        feet_at = second + 16
    c.mark("recover", feet_at - 8)
    plant(c, (feet_at,), **KNEEL_FEET)
    c.key(feet_at + 18, "inout", hips=(0, -.6, .12, -8, -40, 0), head=(0, 0, 0))
    c.key(length - 4, **{k: O.READY[k] for k in ("right_foot", "left_foot")})
    c.guard(length, "inout")
    return c


def attack_aimed():
    return shot("attack_aimed", 144, 0, 60)


def attack_volley():
    return shot("attack_volley", 180, 42, 57, second=108, kneel=False)


def attack_swipe():
    """You came too close: the bow cuts across at your face and he springs back off the front foot."""
    c = clip("attack_swipe", 102)
    c.key(13, "out", hips=(.15, -.6, .15, 0, -78, 5), head=(0, 30, -4), left=l((-.8, .12, .45), (-.2, .75, .65), (.6, 0, -.8), .2),
          right=r((-.2, -.3, -.92), (0, .3, -1)))
    c.key(23, "linear", hips=(.18, -.68, .24, 2, -86, 6), left=l((-.74, .18, .6), (-.1, .7, .72), (.7, 0, -.7), .25))
    c.mark("windup", 13)
    c.mark("glint1", 17)
    c.key(22, left_foot=(-.65, -.95, 0, 6), right_foot=(.85, .8, 0, -40))
    c.mark("release", 25)
    c.mark("trail_on", 25)
    c.key(27, "linear", hips=(0, -.66, -.2, -8, -36, 0), left=l((-.4, .1, -.92), (-.75, .66, -.05), (0, 0, -1), .45))
    c.hit(30, "linear", hips=(-.1, -.72, -.4, -12, 20, -4), head=(0, -8, 0), left=l((.45, .02, -.9), (-.3, .5, -.8), (.9, 0, -.3), .6),
          right=r((.8, -.4, .45), (0, .3, -1)))
    c.key(33, "out", hips=(-.14, -.7, -.3, -10, 42, -5), left=l((.78, -.05, -.62), (.2, .45, -.87), (.95, 0, .2), .4))
    c.mark("trail_off", 34)
    c.mark("recover", 36)
    # the hop: both feet off the ground, the server carries him back
    c.key(36, "out", hips=(0, -.5, -.1, 4, 6, 0), right_foot=(.85, .8, 0, -40), left_foot=(-.65, -.95, 0, 6))
    c.key(46, "out", hips=(0, .25, .2, 12, -20, 0), right_foot=(.75, .95, .8, -30), left_foot=(-.65, -.45, .9, 10),
          left=l((-.6, -.2, -.77), (.1, 1, -.2), (0, -.2, -1), .2))
    c.key(58, "in", hips=(0, -.8, .1, -14, -32, 0), right_foot=(.95, 1.0, 0, -40), left_foot=(-.7, -.8, 0, 6))
    c.mark("step1", 58)
    c.key(66, "out", hips=(0, -.9, .12, -18, -34, 0))
    plant(c, (86,), right_foot=(.95, 1.0, 0, -40), left_foot=(-.7, -.8, 0, 6))
    c.guard(102, "inout")
    return c


# ---------------------------------------------------------------- Band Captain
def two(way, aim, push=None, slide=0.0):
    return r(way, aim, push, slide)


def attack_cleave():
    """Both hands, up and behind his head, a long look at you, then all of it comes down."""
    c = clip("attack_cleave", 174)
    c.key(16, "out", hips=(.1, -.72, .3, -4, -44, 3), right=two((-.55, -.6, -.58), (.75, .05, .66), DOWN, .1))
    c.key(44, "inout", hips=(.15, -.36, .5, 20, -54, 5), head=(-16, 10, 0), right=two((-.5, .82, .25), (.25, .35, .9), (0, .6, -.8), .2))
    c.key(58, "linear", hips=(.18, -.3, .58, 26, -60, 6), head=(-20, 12, 0), right=two((-.48, .86, .18), (.2, .05, .98), (0, .9, -.4), .25))
    c.mark("windup", 16)
    c.mark("glint1", 46)
    c.key(54, left_foot=(-.85, -1.0, 0, 8), right_foot=(1.1, .9, 0, -45))
    c.key(61, "in", left_foot=(-.85, -2.15, 0, 10))
    c.mark("release", 55)
    c.mark("trail_on", 55)
    c.key(59, "linear", hips=(0, -.7, -.2, -4, -20, 0), right=two((-.55, .7, -.45), (.05, .95, .3), (0, .3, -1), .35))
    c.hit(62, "linear", hips=(-.05, -1.28, -.95, -44, 8, -3), head=(20, 0, 0), right=two((-.55, -.5, -.66), (-.02, -.32, -.95), (0, -1, .5), .4),
          left_foot=(-.85, -2.15, 0, 10))
    c.key(65, "out", hips=(-.05, -1.38, -1.0, -49, 10, -3), right=two((-.55, -.58, -.6), (-.02, -.36, -.93), (0, -1, .5), .35))
    c.mark("slam1", 62)
    c.mark("step1", 61)
    c.mark("trail_off", 66)
    # it is stuck: the window
    c.mark("recover", 68)
    c.key(104, "linear", hips=(-.05, -1.42, -.98, -50, 10, -3), head=(26, 0, 0), right=two((-.55, -.6, -.58), (-.02, -.37, -.93), (0, -1, .5), .32))
    c.key(118, "out", hips=(-.05, -1.25, -.9, -36, 4, -3), head=(12, 0, 0))
    plant(c, (112,), left_foot=(-.85, -2.15, 0, 10), right_foot=(1.1, .9, 0, -45))
    c.key(146, "inout", hips=(.05, -.7, -.3, -14, -16, 0), right=two((-.55, -.62, -.56), (.7, .25, -.67), DOWN, .1), head=(4, 0, 0))
    c.guard(174, "inout")
    return c


def attack_sweep():
    """Turns his back half to you, the blade trailing, and unwinds the whole body flat at chest height."""
    c = clip("attack_sweep", 150)
    c.key(20, "out", hips=(.2, -.74, .32, -4, -96, 5), head=(0, 72, -4), right=two((-.1, -.6, -.8), (.75, -.05, .66), (0, -1, 0), .2))
    c.key(42, "linear", hips=(.26, -.82, .42, -2, -114, 7), head=(0, 88, -5), right=two((0, -.55, -.83), (.6, .02, .8), (0, -1, 0), .25))
    c.mark("windup", 20)
    c.mark("glint1", 33)
    c.key(36, left_foot=(-.85, -1.0, 0, 8), right_foot=(1.1, .9, 0, -60))
    c.key(46, "in", left_foot=(-.9, -1.95, 0, 30))
    c.mark("release", 45)
    c.mark("trail_on", 45)
    c.key(48, "linear", hips=(0, -.95, -.25, -14, -56, 0), head=(0, 40, 0), right=two((-.15, -.3, -.94), (.99, 0, .1), (0, 0, -1), .35))
    c.hit(53, "linear", hips=(-.12, -1.02, -.6, -18, 20, -6), head=(2, -10, 4), right=two((-.55, -.1, -.83), (-.05, .02, -1), (-1, 0, 0), .45),
          left_foot=(-.9, -1.95, 0, 30))
    c.key(57, "out", hips=(-.24, -1.02, -.66, -18, 78, -9), head=(2, -48, 4), right=two((-.9, -.2, -.38), (-.97, -.05, .22), (-.2, 0, 1), .3))
    c.mark("step1", 46)
    c.mark("trail_off", 58)
    c.mark("recover", 60)
    c.key(92, "linear", hips=(-.26, -1.1, -.64, -20, 86, -10), head=(8, -52, 4), right=two((-.9, -.32, -.3), (-.9, -.2, .38), (-.2, 0, 1), .26))
    plant(c, (96,), left_foot=(-.9, -1.95, 0, 30), right_foot=(1.1, .9, 0, -45))
    c.key(122, "inout", hips=(0, -.66, -.2, -10, -10, 0), head=(2, 0, 0), right=two((-.6, -.62, -.5), (.5, .2, -.84), DOWN, .1))
    c.guard(150, "inout")
    return c


def attack_kick():
    """A boot in the middle of your guard."""
    c = clip("attack_kick", 90)
    c.key(14, "out", hips=(.25, -.55, .45, 12, -36, 6), head=(-6, 0, 0), right=two((-.6, -.4, -.69), (.6, .66, -.45), DOWN, .1))
    c.key(14, left_foot=(-.5, -.4, .55, 0))
    c.key(28, "linear", hips=(.3, -.5, .55, 20, -30, 8), left_foot=(-.45, .15, .95, 0))
    c.mark("windup", 14)
    c.mark("glint1", 18)
    c.mark("release", 29)
    c.hit(34, "linear", hips=(.2, -.56, -.45, 24, -4, 6), head=(-14, 0, 0), left_foot=(-.35, -2.25, 1.25, 0))
    c.key(37, "out", hips=(.18, -.6, -.55, 26, 0, 6), left_foot=(-.35, -2.3, 1.2, 0))
    c.mark("recover", 42)
    c.key(52, "in", hips=(0, -1.0, -.75, -18, -20, 0), left_foot=(-.75, -2.0, 0, 8))
    c.mark("step1", 52)
    c.key(64, "out", hips=(0, -1.06, -.72, -20, -24, 0))
    plant(c, (68,), left_foot=(-.75, -2.0, 0, 8), right_foot=(1.1, .9, 0, -40))
    c.guard(90, "inout")
    return c


def attack_rush():
    """Drops the shoulder with the great plate on it and runs you down."""
    c = clip("attack_rush", 156)
    c.key(18, "out", hips=(.1, -.9, .35, -12, -58, 4), head=(10, 34, 0), right=two((.7, -.55, .45), (.6, -.1, .8), DOWN, .1),
          left=l((-.3, -.45, -.84)), grip=0)
    c.key(30, "inout", left_foot=(-.8, -.9, .5, 8))
    c.key(38, "in", left_foot=(-.8, -.9, 0, 8))
    c.mark("step1", 38)
    c.key(46, "linear", hips=(.12, -1.06, .5, -20, -66, 5), head=(18, 46, 0), right=two((.66, -.55, .5), (.55, -.1, .83), DOWN, .15), grip=0)
    c.mark("windup", 18)
    c.mark("glint1", 33)
    c.mark("release", 48)
    drive = {"hips": (.05, -.92, -.55, -36, 52, -6), "head": (20, -32, 6), "right": two((.6, -.4, .7), (.5, .05, .86), DOWN, .2),
             "left": l((-.6, -.6, .5)), "grip": 0}
    c.key(54, "in", **drive)
    # three running strides while the server moves him
    for i, f in enumerate((56, 62, 68)):
        side = i % 2 == 0
        c.key(f, "linear", right_foot=(.55, -1.0 if side else 1.3, .5 if side else 0, -10),
              left_foot=(-.55, 1.3 if side else -1.0, 0 if side else .5, 10))
    c.hit(66, "linear", **{**drive, "hips": (-.05, -.98, -.85, -40, 66, -8)})
    c.key(74, "linear", right_foot=(.9, .9, 0, -30), left_foot=(-.7, -1.6, 0, 20))
    c.mark("step2", 74)
    c.key(78, "out", hips=(-.12, -1.2, -.7, -34, 56, -8), head=(18, -28, 6))
    c.mark("slam1", 74)
    c.mark("recover", 80)
    c.key(108, "linear", hips=(-.14, -1.3, -.5, -30, 44, -8), head=(22, -20, 6), right=two((.55, -.65, .5), (.4, -.2, .9), DOWN, .2), grip=0)
    plant(c, (108,), right_foot=(.9, .9, 0, -30), left_foot=(-.7, -1.6, 0, 20))
    c.key(132, "inout", hips=(0, -.7, -.2, -12, -16, 0), head=(0, 0, 0), grip=0, right=two((-.66, -.5, -.56), (.78, .3, -.55), DOWN, .1))
    c.key(146, grip=1)
    c.guard(156, "inout")
    return c


def attack_whistle():
    """Two fingers to the mouth: the others come in together. Stops him for a moment; a good time to hit."""
    c = clip("attack_whistle", 108)
    c.key(14, "out", hips=(.1, -.34, .25, 8, -22, 3), head=(-8, 0, 0), grip=0,
          right=two((.3, -.9, -.25), (.4, -.45, -.8), DOWN, .15), left=l((.62, .36, -.7), slide=.05))
    c.key(30, "linear", hips=(.1, -.28, .3, 13, -20, 3), head=(-14, 0, 0), left=l((.66, .42, -.62), slide=.05), grip=0)
    c.mark("windup", 14)
    c.mark("release", 33)
    c.mark("whistle1", 36)
    c.mark("hit1", 36)
    c.key(38, "out", hips=(.05, -.5, -.1, -12, -24, 0), head=(8, 0, 0))
    c.key(56, "linear", hips=(.06, -.52, -.08, -12, -26, 0), head=(6, -24, 0), left=l((.62, .38, -.68), slide=.05), grip=0)
    # points you out
    c.key(68, "out", left=l((-.05, .08, -1), slide=.45), head=(2, 4, 0), hips=(.05, -.62, -.3, -14, 10, -3), grip=0)
    c.mark("recover", 74)
    c.key(86, "linear", left=l((-.06, .05, -1), slide=.45), grip=0)
    c.guard(108, "inout")
    return c


def clips(kind):
    global KIND
    KIND = kind
    dress(kind)
    common = [idle, ready, alert, up, *gaits(), guard, parry, parried, *hurts(), *falls(), falter, home_fire, home_talk, home_watch]
    own = {"road_cutter": [O.attack_string, O.attack_lunge, O.attack_riposte, attack_shove, attack_late],
           "road_bowman": [attack_aimed, attack_volley, attack_swipe],
           "band_captain": [attack_cleave, attack_sweep, attack_kick, attack_rush, attack_whistle]}[kind]
    out = {}
    for make in common + own:
        c = make()
        c.weapon = WEAPON[kind]
        out[c.name] = c
    return out


# ---------------------------------------------------------------- the parts that the blocks do not have
def bl(x, y, z):
    """A point of the model (Blender) in the space of the root."""
    return (-x, z - 3, y)


MID = {"Torso": (0, 0, 0), "Head": bl(0, 0, 4.5)}
MANTLE, BANNER, TAIL = bl(.95, 0, 3.95), bl(0, .68, 3.3), bl(0, .66, 4.95)
TIP_TOP, TIP_LOW = (0, .62, -2.88), (0, .62, 2.88)
QUIVER_AT, QUIVER_UP = bl(.28, .86, 2.2), unit((.45, 1, .06))


def looking(at, forward, upish=(0, 1, 0)):
    """A frame at a point whose -z runs along forward."""
    z = mul(unit(forward), -1)
    x = cross(upish, z)
    x = unit(x) if size(x) > 1e-4 else unit(cross((1, 0, 0), z))
    return CF(at, x, cross(z, x), z)


def hang(frames, parent, pivot, rest, pull, stiff, damp, cap, back=False, loop=False):
    """What swings behind: the way it wants to lie in the world, seen from its block, followed by a spring. Returns a turn
    for every frame."""
    spots = [f[parent].point(pivot) for f in frames]
    state, speed = list(rest), [0, 0, 0]
    out = []
    n = len(frames)
    order = list(range(n)) * (3 if loop else 1)
    for i, f in enumerate(order):
        v = sub(spots[f], spots[f - 1]) if f > 0 else (0, 0, 0)
        world = (0, rest[1], 0)
        want = unit(sub(world, mul(v, pull)))
        want = parent_back(frames[f][parent], want)
        if back and want[2] < 0:
            want = unit((want[0], want[1], 0))
        angle = R.angle_between(rest, want) if hasattr(R, "angle_between") else __import__("math").acos(clamp(dot(rest, want), -1, 1))
        if angle > radians(cap):
            k = radians(cap) / angle
            want = unit(add(mul(rest, 1 - k), mul(want, k)))
        for j in range(3):
            speed[j] = (speed[j] + (want[j] - state[j]) * stiff) * damp
            state[j] += speed[j]
        if i >= len(order) - n:
            out.append(B.carried(rest, unit(tuple(state))))
    return out


def parent_back(cf, v):
    return cf.back(v)


def stopped(cf, reach, floor=-3.12):
    """The weapon turned up about the fist until its point rests on the ground."""
    tip = cf.point((0, 0, -reach))
    if tip[1] >= floor:
        return cf
    way = unit(sub(tip, cf.p))
    high = clamp((floor - cf.p[1]) / reach, -1, 1)
    flat = (way[0], 0, way[2])
    flat = unit(flat) if size(flat) > 1e-3 else (0, 0, -1)
    want = add(mul(flat, sqrt(1 - high * high)), (0, high, 0))
    return (B.carried(way, want) * cf.at((0, 0, 0))).at(cf.p)


def extras(kind, c):
    """For every frame: name -> frame in the space of the root."""
    frames = c.frames()
    out = [{p: f[p] for p in B.PARTS} for f in frames]
    n = len(frames)
    loop = c.loop or c.name in ("walk", "run", "stroll", "walk_back", "walk_left", "walk_right")
    down = (0, -1, 0)
    if kind == "road_cutter":
        turns = hang(frames, "Torso", MANTLE, down, 3.0, .10, .80, 34, loop=loop)
        for i, f in enumerate(frames):
            out[i]["Sword"] = stopped(f["RW"], -TIP[kind][1][2])
            out[i]["Mantle"] = f["Torso"] * move(*MANTLE) * turns[i]
    elif kind == "band_captain":
        turns = hang(frames, "Torso", BANNER, (0, 1, 0), 2.6, .09, .82, 26, loop=loop)
        for i, f in enumerate(frames):
            out[i]["Sword"] = stopped(f["RW"], -TIP[kind][1][2])
            tilt = CF()
            up_ = f["Torso"].turn((0, 1, 0))
            back_ = f["Torso"].turn((0, 0, 1))
            # on his back the pole would go into the ground: it swings out to the side
            if back_[1] < -.5:
                tilt = R.rz(radians(78) * clamp((-back_[1] - .5) / .4, 0, 1))
            out[i]["Banner"] = f["Torso"] * move(*BANNER) * turns[i] * tilt
    else:
        tail = hang(frames, "Head", sub(TAIL, MID["Head"]), down, 3.4, .11, .80, 62, back=True, loop=loop)
        marks = c.marks
        twang, since, offset = [], 0, (0, 0, 0)
        for i, f in enumerate(frames):
            bow = f["LW"]
            out[i]["Bow"] = bow
            drawing = None
            for k in (1, 2):
                if f"nock{k}" in marks and marks[f"nock{k}"] <= i < marks[f"loose{k}"]:
                    drawing = k
            rest_nock = bow.point((0, .62, 0))
            if drawing:
                since = marks[f"nock{drawing}"]
                share = clamp((i - since) / 5, 0, 1)
                fist_ = f["RW"].p
                nock = add(mul(rest_nock, 1 - share), mul(fist_, share))
                out[i]["Arrow"] = looking(nock, sub(add(bow.p, mul(bow.turn((0, 1, 0)), -.12)), nock))
            else:
                nock = rest_nock
                for k in (1, 2):
                    after = i - marks.get(f"loose{k}", 10 ** 6)
                    if 0 <= after < 24:
                        nock = bow.point((0, .62 - .32 * cos(after * 1.9) * (1 - after / 24), 0))
                reaching = any(marks.get(f"nock{k}", -10 ** 6) - 14 <= i < marks.get(f"nock{k}", -10 ** 6) for k in (1, 2))
                if reaching:
                    out[i]["Arrow"] = looking(f["RW"].p, f["Torso"].turn((0, -1, .2)))
                else:
                    # back among the others in the quiver
                    top = add(QUIVER_AT, mul(QUIVER_UP, 3.0))
                    out[i]["Arrow"] = f["Torso"] * looking(top, mul(QUIVER_UP, -1), (1, 0, 0))
            local = bow.inv().point(nock)
            for name, tip, from_ in (("StringTop", TIP_TOP, (0, 0, 1)), ("StringBottom", TIP_LOW, (0, 0, -1))):
                out[i][name] = bow * move(*tip) * B.carried(from_, unit(sub(local, tip)))
            out[i]["HoodTip"] = f["Head"] * move(*sub(TAIL, MID["Head"])) * tail[i]
    return out


# parent and, in the space of the parent, the point the joint turns round (None: the parent's middle)
def joints(kind):
    base = {"Torso": (None, None), "Head": ("Torso", None), "RA": ("Torso", None), "LA": ("Torso", None), "RL": ("Torso", None), "LL": ("Torso", None)}
    own = {"road_cutter": {"Sword": ("RA", None), "Mantle": ("Torso", MANTLE)},
           "band_captain": {"Sword": ("RA", None), "Banner": ("Torso", BANNER)},
           "road_bowman": {"Bow": ("LA", None), "StringTop": ("Bow", TIP_TOP), "StringBottom": ("Bow", TIP_LOW), "Arrow": ("RA", None),
                           "HoodTip": ("Head", sub(TAIL, MID["Head"]))}}[kind]
    return {**base, **own}


GROW = {"road_cutter": 1.0, "road_bowman": 1.0, "band_captain": 1.12}


def transforms(kind, placed):
    """The joint transforms the game wants: the child seen from its parent, about the pivot."""
    k = GROW[kind]
    out = {}
    for name, (parent, pivot) in joints(kind).items():
        track = []
        for f in placed:
            if parent is None:
                t = f[name]
            else:
                base = f[parent] * move(*pivot) if pivot else f[parent]
                t = base.inv() * f[name]
            track.append(CF(mul(t.p, k), t.x, t.y, t.z))
        out[name] = track
    return out


def marks_of(c):
    m = {n: round(f / FPS, 4) for n, f in c.marks.items() if not n.startswith(("nock", "loose"))}
    if hasattr(c, "stride"):
        m["stride"] = round(c.stride, 4)
    return m


def block(kind, c, placed):
    marks = marks_of(c)
    text = [f"\t{c.name} = {{", f"\t\tlength = {round(c.length / FPS, 4)},", "\t\tfps = 60,",
            "\t\tmarks = { " + ", ".join(f"{k} = {v}" for k, v in sorted(marks.items(), key=lambda m: (m[1], m[0]))) + " }," if marks else "\t\tmarks = {},"]
    turns, moves = [], []
    for name, track in transforms(kind, placed).items():
        values = [(cf.quat(), cf.p) for cf in track]
        room, studs = (.12, .006) if name == "Torso" else (.2, .01) if name in ("RL", "LL") else (.4, .008) if name in ("RA", "LA", "Head", "Sword", "Bow") else (1.2, .02)

        def mixed(p, q, x):
            return R.slerp(p[0], q[0], x), add(mul(p[1], 1 - x), mul(q[1], x))

        def off(p, q):
            return max(R.quat_angle(p[0], q[0]) / room, size(sub(p[1], q[1])) / studs)

        keep = sorted(set(C._thin(values, mixed, off, lambda p, q: R.quat_angle(p[0], q[0]) > 80)))
        q_, p_ = [], []
        for f in keep:
            q_ += [f] + [round(v * 10000) for v in values[f][0]]
            p_ += [f] + [round(v * 1000) for v in values[f][1]]
        turns.append(f"\t\t\t{name} = {{ {', '.join(map(str, q_))} }},")
        moves.append(f"\t\t\t{name} = {{ {', '.join(map(str, p_))} }},")
    return "\n".join(text + ["\t\tjoints = {", *turns, "\t\t},", "\t\tat = {", *moves, "\t\t},", "\t},"])


def write(kind, blocks):
    """As many files as it takes, a module may not be longer than 200,000 characters."""
    files = [[]]
    for b in blocks:
        if sum(map(len, files[-1])) + len(b) > 180000:
            files.append([])
        files[-1].append(b)
    note = ("--!strict\n-- generated by art/combat/r6/bandits6.py, never edited by hand: joints turn (quaternions x 10000), "
            "at moves them (studs x 1000)\n")
    total = 0
    for i, mine in enumerate(files):
        name = kind if i == 0 else f"{kind}_{i + 1}"
        if i == 0 and len(files) > 1:
            body = "".join(f'for name, clip in require("./{kind}_{j + 1}") :: {{ [string]: any }} do\n\tclips[name] = clip\nend\n'
                           for j in range(1, len(files)))
            text = note + "local clips: { [string]: any } = {\n" + "\n".join(mine) + "\n}\n" + body + "return clips\n"
        else:
            text = note + "return {\n" + "\n".join(mine) + "\n} :: { [string]: any }\n"
        with open(os.path.join(DATA, name + ".luau"), "w", newline="\n") as f:
            f.write(text)
        total += len(text)
    print(f"{kind}: {len(blocks)} clips in {len(files)} files, {total} characters")


# ---------------------------------------------------------------- measures
TIP = {"road_cutter": ("Sword", (0, 0, -3.9)), "road_bowman": ("Bow", (0, 0, -2.88)), "band_captain": ("Sword", (0, 0, -5.0))}
# mm: how the server carries him during an attack, (from s, to s, studs, forward)
TRAVEL = {("road_cutter", "attack_string"): [(.6, .7, 2.45), (1.03, 1.15, 2.1), (1.98, 2.1, 2.45)], ("road_cutter", "attack_lunge"): [(.7167, .9167, 14)],
          ("road_cutter", "attack_riposte"): [(.45, .5333, 3)], ("road_cutter", "attack_shove"): [(.55, .65, 2)], ("road_cutter", "attack_late"): [(.9, 1.0, 3)],
          ("road_bowman", "attack_swipe"): [(.6, .97, -9)], ("band_captain", "attack_cleave"): [(.92, 1.033, 2.5)],
          ("band_captain", "attack_sweep"): [(.75, .883, 2.5)], ("band_captain", "attack_rush"): [(.8, 1.2, 15)]}


def measure(kind, c, placed, report):
    frames = c.frames()
    part, at_ = TIP[kind]
    tips = [f[part].point(at_) for f in placed]
    speeds = [size(sub(tips[i], tips[i - 1])) * FPS * GROW[kind] for i in range(1, len(tips))] or [0]
    peak = max(speeds)
    poses = [c.sample(f) for f in range(c.length + 1)]
    carried = 0.0
    stride = getattr(c, "stride", None)
    slide = (0.0, 0)
    for side in ("right_foot", "left_foot"):
        for f in range(1, c.length + 1):
            a, b = poses[f - 1][side], poses[f][side]
            t = f / FPS
            if any(from_ - .02 <= t <= to + .05 for from_, to, _ in TRAVEL.get((kind, c.name), [])):
                continue
            if a[2] > .03 or b[2] > .03 or poses[f]["ride"] > .1 or c.name in ("launched", "slammed", "downed"):
                continue
            dx, dz = b[0] - a[0], b[1] - a[1]
            if stride:
                way = {"walk_back": (0, 1), "walk_left": (-1, 0), "walk_right": (1, 0)}.get(c.name, (0, -1))
                dx += way[0] * stride / c.length
                dz += way[1] * stride / c.length
            d = sqrt(dx * dx + dz * dz)
            if d > slide[0]:
                slide = (d, f)
    low = min((min(p[1] for p in corners(q[n], B.SIZES[n])), f, n) for f, q in enumerate(frames) for n in B.PARTS)
    weapon = min((placed[f][part].point((0, 0, at_[2] * k))[1], f) for f in range(len(placed)) for k in (0.0, .5, 1.0))
    miss = max((max(m.values()), f) for f, m in enumerate(c.misses))
    line = f"{c.name:18} {c.length / FPS:4.2f} s  tip peak {peak:5.1f} st/s  "
    line += " ".join(f"{n}={v / FPS:.2f}" for n, v in sorted(c.marks.items(), key=lambda m: m[1]) if n.startswith(("release", "hit", "recover", "slam")))
    bad = []
    if slide[0] * FPS > 3 and c.name not in ("launched", "slammed", "downed"):
        bad.append(f"slide {slide[0] * FPS:.1f} st/s at {slide[1] / FPS:.2f}")
    if low[0] < -3.3:
        bad.append(f"{low[2]} {low[0] + 3:.2f} under at {low[1] / FPS:.2f}")
    if weapon[0] < -3.35:
        bad.append(f"weapon {weapon[0] + 3:.2f} under at {weapon[1] / FPS:.2f}")
    if miss[0] > .9:
        bad.append(f"arm or leg misses by {miss[0]:.2f} at {miss[1] / FPS:.2f}")
    report.append(line + ("   !! " + "; ".join(bad) if bad else ""))


def corners(cf, s):
    return [cf.point((x * s[0] / 2, y * s[1] / 2, z * s[2] / 2)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]


# ---------------------------------------------------------------- out
def main(args):
    def value(name):
        return args[args.index(name) + 1].split(",") if name in args else None

    kinds = value("--kinds") or list(LOOKS)
    only = value("--only")
    for kind in kinds:
        made = clips(kind)
        report, blocks, film = [], [], {}
        for name, c in made.items():
            if only and name not in only:
                continue
            placed = extras(kind, c)
            measure(kind, c, placed, report)
            if "--export" in args:
                blocks.append(block(kind, c, placed))
            if "--frames" in args:
                step = max(1, round(c.length / 11))
                which = sorted(set([min(c.length, round(i * c.length / 11)) for i in range(12)]
                                   + [f for n, f in c.marks.items() if n.startswith("hit")]))
                film[name] = {"length": c.length / FPS, "frames": [
                    {"t": f / FPS, "parts": {p: [list(cf.p), list(cf.x), list(cf.y), list(cf.z)] for p, cf in placed[f].items()}} for f in which]}
        print(f"== {kind}: {len(report)} clips")
        print("\n".join(report))
        if "--export" in args and not only:
            write(kind, blocks)
            if kind == "road_cutter" and "--bandit" in args:
                # the worn bandit's rig has no mantle
                write("bandit", ["\n".join(x for x in bl.split("\n") if not x.startswith("\t\t\tMantle = ")) for bl in blocks])
        if "--frames" in args:
            os.makedirs(OUT, exist_ok=True)
            path = os.path.join(OUT, f"frames_{kind}.json")
            if only and os.path.exists(path):
                with open(path) as f:
                    film = {**json.load(f), **film}
            with open(path, "w") as f:
                json.dump(film, f)


if __name__ == "__main__":
    main(sys.argv[1:])
