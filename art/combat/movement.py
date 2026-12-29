"""The movement clips every race shares, and how the light, long and heavy weapons change some of them.

movelib.py explains the space and the channels, moves.py draws, checks and exports. Beat tables stand above every clip:
frame at 60 fps, what the body does. The base set holds the blade; `kind` is base, light, long or heavy.
A clip that is driven by a warp is over when the player has control again; what the body still does then is `crouch_up`.
"""
import json
import os
from math import sin, cos, pi

import clip as C
import rigmath as R
from rigmath import CF
from movelib import Move, BALL

HERE = os.path.dirname(os.path.abspath(__file__))
GAITS = json.load(open(os.path.join(HERE, "gaits.json")))
WEAPON = {"base": "blade", "light": "daggers", "long": "staff", "heavy": "greatsword"}
AHEAD, DOWN = (0, 0, -1), (0, -1, 0)

# where the lip of a ledge is while the body hangs: this far above the root and this far ahead of it, and how far left
# and right of the middle the palms lie on it
LIP, WALL, WIDE = 1.9, 1.1, 0.85
SPRINT = 36 / 60


def placed(pose, x=0, y=0, z=0, yaw=0, along=True):
    """A pose of clip.py put somewhere else in the space of the clip. along: the hips stay as the root sees them."""
    at = CF((x, y, z)) * R.ry(yaw * pi / 180)
    out = dict(pose)
    if not along:
        h = pose["hips"]
        out["hips"] = (*at.point(h[:3]), h[3], h[4] + yaw, h[5])
    for side in C.HANDS:
        if side in pose and not isinstance(pose[side][-1], str):
            hand = pose[side]
            out[side] = (at.point(hand[0]), *(at.turn(v) for v in hand[1:]))
    for name in C.FEET:
        if name in pose:
            f = [*pose[name], 0, 0, 0][:5]
            p = at.point((f[0], 0, f[1]))
            out[name] = (p[0], p[2], f[2], f[3] + yaw, f[4], y)
    return out


def guard(kind, **where):
    return placed(C.guard(WEAPON[kind]), **where)


def run(phase, **where):
    poses = GAITS["blade:run"]["poses"]
    return placed({**poses[round(phase * len(poses)) % len(poses)]}, **where)


def free(x, y, z, aim=AHEAD, push=None):
    """A hand that rides along with the chest."""
    return ((x, y, z), aim, push, "chest") if push else ((x, y, z), aim, "chest")


def grip(side, curl, y=0, z=0):
    """A hand with its palm on the lip. curl 90: flat against the edge, hanging; 150: pressing down on it."""
    s, a = 1 if side == "right" else -1, curl * pi / 180
    push = (0, cos(a), -sin(a))
    palm = (s * WIDE, LIP + y, -WALL + z)
    return (R.sub(palm, R.mul(push, 0.15)), (s, 0, 0), push)


def front_wall(z):
    """Feet on a wall straight ahead: a spec of (x, -height, off the wall, turn, heel)."""
    return CF((0, 0, z + 3), (1, 0, 0), (0, 0, 1), (0, -1, 0))


def legs(right=None, left=None, held=1):
    """Feet that ride along with the hips: (x, up, z, turn, toes)."""
    out = {}
    for side, spec in (("right", right), ("left", left)):
        if spec:
            out.update({side + "_tuck": spec, side + "_tucked": held})
    return out


def ledge(depth=8, y=0, z=0):
    return ((0, y + LIP - 4, z - WALL - depth / 2), (10, 8, depth))


def crouch(kind, spin=(0, 0), **where):
    """Low and coiled, where every roll and mantle hands over. spin: whole turns of pitch and roll made on the way."""
    g = C.guard(WEAPON[kind])
    low = {"base": -0.85, "light": -1.0, "long": -0.8, "heavy": -0.68}[kind]
    hands = {"base": (free(1.95, -0.6, 0.4, (0.68, 0.1, 0.72)), free(-1.5, -0.95, -0.95)),
             "light": (free(1.9, -0.55, 0.35, (0.6, 0.3, 0.75)), free(-1.35, -1.15, -1.0, (-0.8, 0.12, 0.5))),
             "long": (free(1.85, -0.5, -0.25, (0.72, 0.45, 0.5), AHEAD), free(-1.5, -0.9, -0.95)),
             "heavy": (free(1.95, -0.75, 0.4, (0.72, 0.08, 0.7)), free(-1.45, -1.0, -1.0))}[kind]
    rf, lf = g["right_foot"], g["left_foot"]
    pose = dict(hips=(0, low, 0.12, -24 + spin[0], g["hips"][4] - 2, spin[1]), chest=(-12, 12, 0), head=(4, 0, 0), gaze=1,
                right_foot=(*rf[:4], 0), left_foot=(*lf[:4], 32))
    return {**placed(pose, **where), "right": hands[0], "left": hands[1]}


# ---------------------------------------------------------------- air

RISE = dict(hips=(0, 0.05, 0, -9, 12, -3), chest=(5, -20, 2), head=(6, 4, 0),
            right=free(1.85, -0.75, 0.75, (0.45, -0.35, 0.82)), left=free(-1.8, 1.45, -0.65, (-0.1, 0.75, -0.65)),
            **legs((0.5, 1.15, -0.85, 0, 22), (-0.5, 0.18, 0.75, 0, 58)))
FALL = dict(hips=(0, 0.05, 0, -13, -8, 2), chest=(9, 12, -2), head=(-16, 0, 0),
            right=free(1.95, 1.2, 0.35, (0.4, 0.55, 0.74)), left=free(-2.05, 0.95, -0.1, (-0.4, 0.4, -0.8)),
            **legs((0.6, 0.62, -0.45, -8, 18), (-0.6, 0.28, 0.5, 8, 40)))


# f0 the push foot is still on the ground and the leg behind it straight, hips already turned into the jump
# f2 full stretch from the push toe to the high hand, other knee snaps up
# f8 the longest line of the clip, chest opens
# f18 the rise pose, exactly
def jump(kind, side):
    right = side == "r"
    c = Move("jump_" + side, WEAPON[kind], 18)
    c.info = {"ground": "none", "next": "rise"}
    low, high = ("right", "left") if right else ("left", "right")
    s = 1 if right else -1
    c.key(0, hips=(0, -0.25, 0, -20, -14 * s, 2 * s), chest=(-6, 18 * s, 0), head=(12, 0, 0), gaze=1)
    c.key(3, "out", hips=(0, 0.12, -0.05, -14, -20 * s, 3 * s), chest=(4, 26 * s, 0), head=(14, 0, 0))
    c.key(9, hips=(0, 0.2, 0, -5, -12 * s, 1 * s), chest=(12, 14 * s, 0), head=(10, 0, 0))
    c.key(18, "inout", **{k: RISE[k] for k in ("hips", "chest", "head")})
    c.key(0, **{low + "_tuck": (0.45 * s, 0.12, 0.55, 0, 38), low + "_tucked": 1, high + "_tuck": (-0.45 * s, 0.7, -0.2, 0, 25), high + "_tucked": 1})
    c.key(4, "out", **{low + "_tuck": (0.42 * s, 0.05, 0.85, 0, 62), high + "_tuck": (-0.45 * s, 1.35, -1.0, 0, 15)})
    c.key(9, **{low + "_tuck": (0.42 * s, 0.2, 0.95, 0, 65), high + "_tuck": (-0.45 * s, 1.3, -0.95, 0, 20)})
    c.key(18, right_tuck=RISE["right_tuck"], left_tuck=RISE["left_tuck"])
    if right:
        # the sword arm punches up with the left knee, the blade hangs behind it
        c.key(0, right=free(1.6, -0.75, -0.2, (0.25, 0.2, 0.95)), left=free(-1.6, -0.6, -0.3))
        c.key(4, "out", right=free(1.7, 1.7, -0.75, (0.35, 0.5, 0.79)), left=free(-1.95, -0.35, 0.55, (-0.3, -0.5, -0.8)))
        c.key(10, right=free(1.85, 1.75, -0.4, (0.4, 0.4, 0.82)), left=free(-2.0, 0.0, 0.35, (-0.3, -0.2, -0.9)))
    else:
        # the free hand reaches for the sky, the blade is dragged along low
        c.key(0, right=free(1.55, -0.65, 0.35, (0.2, -0.05, 0.97)), left=free(-1.5, -0.5, -0.7))
        c.key(4, "out", right=free(1.85, -0.85, 0.7, (0.4, -0.45, 0.8)), left=free(-1.5, 2.0, -0.7, (0, 0.9, -0.4)))
        c.key(10, right=free(1.95, -0.6, 0.8, (0.5, -0.42, 0.75)), left=free(-1.6, 2.1, -0.45, (0, 0.95, -0.3)))
    c.key(18, "inout", right=RISE["right"], left=RISE["left"])
    c.mark("leave", 1)
    return c


def drift(name, base, length, moves, **info):
    """A pose that never freezes: every channel swings a little, each a beat after the one before it."""
    c = Move(name, "blade", length, loop=True)
    c.info = {"ground": "none", **info}
    for f in range(0, length + 1, 2):
        pose = {}
        for channel, value in base.items():
            if channel not in moves:
                if f == 0:
                    pose[channel] = value
                continue
            size, late, cycles = moves[channel]
            wave = sin(2 * pi * (f / length * cycles - late))
            if channel in C.HANDS:
                pose[channel] = (tuple(v + d * wave for v, d in zip(value[0], size)), *value[1:])
            else:
                pose[channel] = tuple(v + d * wave for v, d in zip(value, size))
        c.key(f, **pose)
    return c


def rise(kind):
    return drift("rise", RISE, 48, {
        "hips": ((0, 0.04, 0, 2, 1.5, 1), 0, 1), "chest": ((2, 2, 1), 0.08, 1), "right": ((0.03, 0.1, 0.05), 0.2, 1),
        "left": ((0.05, 0.08, 0.05), 0.16, 1), "right_tuck": ((0, 0.05, 0.08, 0, 3), 0.1, 1), "left_tuck": ((0, 0.05, 0.1, 0, 4), 0.3, 1)})


def fall(kind):
    return drift("fall", FALL, 40, {
        "hips": ((0, 0.03, 0, 2, 2, 1.5), 0, 1), "chest": ((2.5, 2, 2), 0.1, 1), "right": ((0.05, 0.16, 0.08), 0.2, 2),
        "left": ((0.05, 0.18, 0.08), 0.42, 2), "right_tuck": ((0, 0.08, 0.14, 0, 5), 0.0, 1), "left_tuck": ((0, 0.08, 0.14, 0, 5), 0.5, 1)})


# f0 the knees are snatched up, arms thrown down past them: the second kick   f4 balled up, a quarter over
# f8 upside down and tightest   f20 opens, legs shoot down first, arms last   f27 the rise pose
def double_jump(kind):
    c = Move("double_jump", "blade", 27)
    c.info = {"ground": "none", "next": "rise"}
    c.key(0, hips=(0, 0, 0, -6, 0, 0), chest=(8, 0, 0), head=(0, 0, 0), gaze=0.4,
          right=free(1.75, 0.6, -0.2, (0.5, 0.3, 0.8)), left=free(-1.75, 0.6, -0.3), **legs((0.5, 0.35, 0.1, 0, 40), (-0.5, 0.15, 0.3, 0, 45)))
    for f, pitch, yaw, roll in ((3, -52, -4, 3), (8, -160, -8, 8), (13, -262, -6, 8), (18, -330, 4, 3)):
        c.key(f, hips=(0, 0, 0, pitch, yaw, roll))
    c.key(27, hips=(*RISE["hips"][:3], RISE["hips"][3] - 360, *RISE["hips"][4:]))
    c.key(4, chest=(-34, 0, 0), head=(-26, 0, 0), gaze=0)
    c.key(14, chest=(-38, -4, 0), head=(-28, 0, 0), gaze=0)
    c.key(20, chest=(6, -16, 0), head=(4, 0, 0), gaze=0)
    c.key(27, "inout", chest=RISE["chest"], head=RISE["head"], gaze=1)
    c.key(4, right=free(1.7, -0.55, -0.9, (0.98, 0.1, 0.1)), left=free(-1.3, -0.75, -1.15, (-0.2, -0.4, -0.9)))
    c.key(14, right=free(1.75, -0.5, -0.85, (0.98, 0.05, 0.15)), left=free(-1.25, -0.8, -1.15, (-0.2, -0.4, -0.9)))
    c.key(27, "out", right=RISE["right"], left=RISE["left"])
    c.key(5, "out", right_tuck=(0.45, 1.5, -0.85, 0, 30), left_tuck=(-0.45, 1.4, -0.75, 0, 30))
    c.key(14, right_tuck=(0.45, 1.5, -0.85, 0, 35), left_tuck=(-0.45, 1.4, -0.75, 0, 35))
    c.key(21, right_tuck=(0.5, 0.75, -0.55, 0, 30), left_tuck=(-0.5, 0.1, 0.35, 0, 50))
    c.key(27, right_tuck=RISE["right_tuck"], left_tuck=RISE["left_tuck"])
    c.mark("kick", 1)
    c.fly(0, 27)
    return c


# ---------------------------------------------------------------- landings

# f0 toes touch, arms still up   f4 deepest, chest and head follow a little late   f7 input is free again
# f11 comes up a touch too far   f24 guard
def land(kind):
    long = {"base": 24, "light": 20, "long": 26, "heavy": 34}[kind]
    c = Move("land", WEAPON[kind], long, kind=kind)
    g = guard(kind)
    rf, lf = g["right_foot"], g["left_foot"]
    yaw = g["hips"][4]
    deep = {"base": -0.85, "light": -1.05, "long": -0.75, "heavy": -0.88}[kind]
    down = {"base": 4, "light": 4, "long": 4, "heavy": 6}[kind]
    c.key(0, hips=(0, -0.2, 0, -4, yaw + 4, 0), chest=(8, 6, 0), head=(-6, 0, 0),
          right_foot=(*rf[:4], 32), left_foot=(*lf[:4], 40))
    c.key(2, "out", right_foot=(*rf[:4], 0))
    c.key(3, "out", left_foot=(*lf[:4], 14 if kind != "light" else 25))
    c.key(down, "out", hips=(0, deep, 0.2, -20, yaw - 6, 0))
    c.key(down + 2, "out", chest=(-16, 10, 0))
    c.key(down + 3, "out", head=(16, 0, 0))
    c.key(down + 7, hips=(0, g["hips"][1] - 0.22, 0.08, g["hips"][3] - 8, yaw, 0))
    c.key(down + 9, chest=(g["chest"][0] - 2, g["chest"][1] + 2, 0), head=(3, 0, 0))
    if kind == "base":
        c.key(0, right=free(1.95, 0.75, 0.2, (0.4, 0.5, 0.77)), left=free(-2.0, 0.65, -0.2, (-0.3, 0.2, -0.9)))
        c.key(6, "out", right=free(1.85, -1.0, 0.35, (0.55, -0.02, 0.83)), left=free(-1.75, -0.95, -0.55, (-0.2, -0.4, -0.9)))
        c.key(12, right=free(1.6, -0.6, -0.3, (0.6, 0.35, 0.3)), left=free(-1.55, -0.6, -0.6))
    elif kind == "light":
        # a cat: lower, one hand almost on the ground, points back
        c.key(0, right=free(1.9, 0.7, 0.1, (0.4, 0.3, 0.8)), left=free(-1.9, 0.7, 0.0, (-0.4, 0.3, 0.8)))
        c.key(5, "out", right=free(1.95, -0.5, 0.55, (0.5, 0.35, 0.8)), left=free(-1.15, -1.45, -1.0, (-0.75, 0.15, 0.6)))
        c.key(11, right=free(1.6, -0.4, -0.5, (0.8, 0.35, -0.2)), left=free(-1.25, -0.9, -0.9, (-0.6, 0.0, 0.6)))
    elif kind == "long":
        # the staff comes down with the body, its foot strikes the ground and takes some of the weight
        c.key(0, right=free(1.75, 0.75, -0.6, (0.1, 1, 0.12)), left=free(-1.9, 0.6, -0.1))
        c.key(3, "in", path="root", right=((1.6, -0.62, -1.0), (0.05, 1, 0.1), AHEAD))
        c.key(9, "linear", path="root", right=((1.6, -0.62, -1.0), (0.05, 1, 0.1), AHEAD))
        c.key(6, "out", left=free(-1.8, -0.75, -0.3, (-0.2, -0.3, -0.9)))
        c.hold("right", 3, 9)
    else:
        # the weight arrives after the body: the blade drops behind and pulls the shoulders down once more
        c.key(0, right=free(1.6, 0.95, -0.1, (0.15, 0.75, 0.62)), left=free(-1.9, 0.7, -0.2))
        c.key(5, right=free(1.75, -0.1, 0.1, (0.3, 0.35, 0.88)))
        c.key(9, "in", right=free(1.75, -0.95, 0.35, (0.35, -0.02, 0.93)))
        c.key(8, "out", left=free(-1.75, -0.95, -0.8, (-0.1, -0.4, -0.9)))
        c.key(10, "out", hips=(0, deep - 0.05, 0.2, -23, yaw - 10, 2))
        c.key(13, chest=(-18, 0, -4))
        c.key(21, hips=(0, -0.4, 0.05, -8, yaw, 0), chest=(-6, 4, 0), head=(6, 0, 0))
        c.key(20, right=free(1.55, -0.45, -0.2, (0.25, 0.5, 0.8)), left=free(-1.6, -0.75, -0.5))
    c.key(long, "inout", **g)
    c.plant("right", 0, long).plant("left", 0, long)
    c.mark("contact", 0).mark("open", down + 3)
    return c


# lands on the right foot at a sprint and runs on: f0 heel meets the ground far ahead, f2 the leg gives, f4 it pushes off
# f13 the left foot lands as step 0.5 of the run
def land_run(kind):
    c = Move("land_run", "blade", 13)
    c.along = True
    c.info = {"next": "run", "phase": 0.5, "speed": 36}
    z = -SPRINT
    c.way(lambda f: (0, 0, f * z, 0))
    c.key(0, hips=(0, -0.5, -0.2, -8, 8, 2), chest=(6, -8, 0), head=(-4, 0, 0),
          right_foot=(0.35, -1.1, 0, 0, 0), right=free(1.95, 0.7, 0.3, (0.4, 0.45, 0.8)), left=free(-1.9, 0.6, -0.4, (0, 0.2, -1)),
          **legs(None, (-0.45, 0.6, 0.65, 0, 45)))
    c.key(2, "out", hips=(0, -0.72, -0.25, -26, 6, -2))
    c.key(3, "out", chest=(-14, -2, 0))
    c.key(3, "linear", right_foot=(0.35, -1.1, 0, 0, 35))
    c.key(5, hips=(0, -0.5, -0.2, -28, 0, -2), head=(10, 0, 0))
    c.key(5, "out", right=free(1.75, -0.75, 0.75, (0.35, -0.1, 0.93)), left=free(-1.6, -0.75, -0.6, (0, 0.1, -1)))
    c.key(9, hips=(0, -0.15, -0.05, -24, -7, 0), chest=(-5, 10, 0), right_foot=(0.32, 9 * z + 1.55, 0.85, 0, 0))
    c.key(4, left_tuck=(-0.4, 0.95, -0.1, 0, 35), left_tucked=1)
    c.key(8, left_tuck=(-0.35, 1.0, -0.85, 0, 10), left_tucked=1)
    c.key(8, left_foot=(-0.3, 8 * z - 1.0, 0.75, 0, 0))
    c.key(12, left_tucked=0)
    c.key(13, "inout", **run(0.5, z=13 * z))
    c.plant("right", 0, 3)
    c.mark("contact", 0).mark("open", 4)
    return c


# the fall was long. f0 both feet wide   f4 deep squat, the free fist in the ground, blade flung up behind
# f5-f16 holds, sinks a little more, head comes up   f20 input free   f46 guard
def land_heavy(kind):
    c = Move("land_heavy", "blade", 46)
    g = guard(kind)
    rf, lf = (0.85, -0.75, 0, -12), (-0.75, 0.32, 0, 14)
    fist = ((-0.95, -2.7, -1.35), (0.25, 0, -1), DOWN)
    c.key(0, hips=(0, -0.35, 0.05, -10, 4, 0), chest=(0, 0, 0), head=(-12, 0, 0), right_foot=(*rf, 10), left_foot=(*lf, 42),
          right=free(1.95, 0.9, 0.2, (0.4, 0.6, 0.7)), left=free(-1.75, 0.75, -0.5))
    c.key(4, "out", hips=(0.05, -1.22, 0.3, -38, -8, 4))
    c.key(2, right_foot=(*rf, 0))
    c.key(5, "out", chest=(-24, -14, 0))
    c.key(6, "out", head=(-8, 0, 0))
    c.key(4, "in", path="root", left=fist)
    c.key(17, "linear", path="root", left=fist)
    c.key(7, "back", right=free(2.0, 0.85, 0.75, (0.5, 0.72, 0.48)))
    c.key(16, hips=(0.05, -1.28, 0.28, -35, -10, 4), chest=(-22, -16, 0), right=free(1.95, 0.7, 0.8, (0.52, 0.62, 0.58)))
    c.key(15, head=(30, 0, 0))
    c.key(27, hips=(0, -0.75, 0.1, -22, -12, 0), chest=(-10, 4, 0), head=(12, 0, 0))
    c.key(27, right=free(1.7, -0.55, 0.3, (0.55, 0.2, 0.6)), left=free(-1.6, -0.9, -0.7))
    c.key(20, right_foot=(*rf, 0))
    c.key(28, right_foot=(0.6, -0.45, 0, 0))
    c.key(30, left_foot=(*lf, 40))
    c.key(39, left_foot=(-0.6, 0.55, 0, 25))
    c.key(46, "inout", **g)
    c.plant("right", 0, 20).plant("left", 0, 30).hold("left", 4, 17)
    c.mark("contact", 0).mark("slam", 4).mark("open", 20)
    return c


# from the crouch a roll or a mantle ends in back to the guard, when nobody presses anything. f0-f3 stays down a beat
# f9 hips up first, chest after them, hands last
def crouch_up(kind):
    n = {"base": 20, "light": 18, "long": 20, "heavy": 26}[kind]
    c = Move("crouch_up", WEAPON[kind], n, kind=kind)
    g, low = guard(kind), crouch(kind)
    c.key(0, **low)
    h = low["hips"]
    c.key(3, hips=(h[0], h[1] - 0.05, h[2], h[3] - 1, *h[4:]))
    c.key(n - 7, "inout", hips=(0, g["hips"][1] - 0.04, 0.02, g["hips"][3] - 3, g["hips"][4], 0))
    c.key(4, chest=(-13, 12, 0), head=(6, 0, 0), right=low["right"], left=low["left"])
    c.key(n, "inout", **g)
    c.plant("right", 0, n).plant("left", 0, n)
    c.mark("open", 0)
    return c


# ---------------------------------------------------------------- starting, stopping, turning

# f0 guard   f3 whole body falls forward over the back foot, blade swept behind   back foot lets go   f12 step 0.0 of the run
def sprint_start(kind):
    c = Move("sprint_start", "blade", 12)
    c.along = True
    c.info = {"next": "run", "phase": 0, "speed": 36}
    speed, z = 0.0, [0.0]
    for f in range(12):
        speed = min(SPRINT, speed + 0.13)
        z.append(z[-1] - speed)
    c.way(lambda f: (0, 0, z[f], 0))
    c.key(0, **guard(kind))
    c.key(4, "out", hips=(0, -0.42, -0.15, -36, -4, 2), chest=(-8, 14, 0), head=(18, 0, 0))
    c.key(8, hips=(0, -0.3, -0.05, -30, 6, 0), chest=(-6, -6, 0), head=(6, 0, 0))
    c.key(3, "linear", left_foot=(-0.6, 0.55, 0, 25, 45))
    c.key(9, left_foot=(-0.35, z[9] + 1.45, 0.8, 0, 0))
    c.key(3, right_foot=(0.52, -0.75, 0.45, 0, 0))
    c.key(7, right_foot=(0.4, z[7] - 0.8, 0.95, 0, 0))
    c.key(3, "out", right=free(1.95, -0.3, -0.25, (0.9, 0.3, -0.3)), left=free(-1.5, -0.35, 0.3, (0, 0, -1)))
    c.key(6, right=free(1.9, -0.45, 0.45, (0.75, 0.25, 0.6)))
    c.key(9, right=free(1.6, -0.6, 0.65, (0.3, 0.05, 0.95)), left=free(-1.35, 0.1, -0.8, (0.1, 0.4, -0.9)))
    c.key(12, "inout", **run(0, z=z[12]))
    c.plant("left", 0, 3).plant("right", 0, 0)
    c.mark("open", 4)
    return c


# f0 the run, right leg swinging out   f4 it bites far ahead, chest thrown back   f7 left foot catches up
# f11 the weight still arriving tips the chest over   f12 free   f26 guard
def sprint_stop(kind):
    c = Move("sprint_stop", "blade", 26)
    c.along = True
    z = [0.0]
    for s in [0.6, 0.55, 0.45, 0.32, 0.24, 0.18, 0.13, 0.09, 0.06, 0.04, 0.02, 0.01]:
        z.append(z[-1] - s)
    end = z[-1]
    z += [end] * (27 - len(z))
    c.way(lambda f: (0, 0, z[f], 0))
    c.key(0, **run(0.9))
    rf, lf = (0.6, end - 0.45), (-0.6, end + 0.55)
    c.key(4, "in", hips=(0, -0.6, 0.05, 11, -16, 0), chest=(10, -4, 0), head=(-16, 0, 0), right_foot=(*rf, 0, 0))
    c.key(7, hips=(0, -0.62, 0.15, 4, -24, 0), chest=(2, 6, 0), head=(-4, 0, 0))
    c.key(11, hips=(0, -0.6, 0, -14, -20, 0))
    c.key(13, chest=(-12, 10, 0), head=(12, 0, 0))
    c.key(18, hips=(0, -0.22, 0, -3, -14, 0))
    c.key(3, left_foot=(-0.45, z[3] + 0.9, 0.7, 5, 0))
    c.key(5, left_foot=(-0.55, (z[5] + 0.7 + lf[1]) / 2, 0.45, 5, 0))
    c.key(7, "in", left_foot=(*lf, 0, 25))
    c.key(5, right=free(1.8, -0.35, 0.1, (0.6, 0.1, 0.75)), left=free(-1.8, 0.1, -0.45, (-0.2, 0.3, -0.9)))
    c.key(12, right=free(1.6, -0.55, -0.75, (0.85, 0.2, -0.1)), left=free(-1.5, -0.45, -1.0, (0, 0.1, -1)))
    c.key(26, "inout", **guard(kind, z=end))
    c.plant("right", 4, 26).plant("left", 7, 26)
    c.mark("brake", 4).mark("open", 12)
    return c


# f0 the run   f3 the right foot stamps down across the way, hips already swinging round to the left, very low
# f7 side on, over the planted foot, blade arcs round the outside   f11 facing back   f13 the right foot drives
# f17 the left foot lands as step 0.5 of the run
def turn_180(kind):
    c = Move("turn_180", "blade", 17)
    c.along = True
    c.info = {"next": "run", "phase": 0.5, "speed": 36}
    z = [0, -0.55, -1.0, -1.35, -1.58, -1.72, -1.78, -1.78, -1.7, -1.54, -1.28, -0.92, -0.45, 0.08, 0.66, 1.26, 1.86, 2.46]
    yaw = [180 * (lambda x: x * x * (3 - 2 * x))(min(1, max(0, (f - 0.5) / 11.5))) for f in range(18)]
    c.way(lambda f: (0, 0, z[f], yaw[f]))
    c.key(0, **run(0.9))
    c.key(3, "out", hips=(0, -0.62, 0.2, 4, 14, -14))
    c.key(7, hips=(0, -0.55, 0.1, -14, 14, -12))
    c.key(11, hips=(0, -0.55, -0.2, -32, 2, -3))
    c.key(3, chest=(2, 14, 0), head=(0, 18, 0))
    c.key(8, chest=(-8, 22, 0), head=(4, 10, 0))
    c.key(13, chest=(-8, 2, 0), head=(8, 0, 0))
    # it turns on its ball while the body goes round over it
    c.key(3, right_foot=(0.25, -2.5, 0, 84))
    c.key(6, "linear", right_foot=(0.223, -2.692, 0, 112, 8))
    c.key(9, "linear", right_foot=(0.109, -2.848, 0, 140, 18))
    c.key(12, right_foot=(0.0, -1.7, 0.7, 150, 0))
    c.key(4, left_foot=(-0.75, -0.6, 0.5, 60, 0))
    c.key(7, left_foot=(-0.55, -0.15, 0, 150, 10))
    c.key(11, "linear", left_foot=(-0.55, -0.15, 0, 150, 35))
    c.key(14, left_foot=(0.2, z[14] + 0.3, 0.9, 180, 0))
    c.key(5, right=free(2.05, -0.35, 0.2, (0.75, -0.1, 0.65)), left=free(-1.5, -0.3, -0.7))
    c.key(10, right=free(1.95, -0.6, 0.55, (0.7, -0.12, 0.7)), left=free(-1.55, -0.1, 0.2))
    c.key(17, "inout", **run(0.5, z=z[17], yaw=180))
    c.plant("right", 3, 9).plant("left", 7, 11)
    c.mark("brake", 3).mark("open", 11)
    return c


# ---------------------------------------------------------------- ledges

HANG = dict(hips=(0, 0.02, 0.27, -23, 3, 0), chest=(4, -4, 0), head=(26, 0, 0),
            right=grip("right", 98), left=grip("left", 98),
            right_wall=(0.5, 2.3, 0, 8, 25), right_on=1, left_tuck=(-0.48, 0.3, 0.0, 0, 40), left_tucked=1,
            right_elbow=(0.9, -0.6, 0.9), left_elbow=(-0.9, -0.6, 0.9), right_bend=1, left_bend=1)


def hanging(y, z):
    """The hang with the whole ledge somewhere else in the space of the clip; hips stay as the root sees them."""
    return {**HANG, "right": grip("right", 98, y, z), "left": grip("left", 98, y, z),
            "right_wall": (HANG["right_wall"][0], HANG["right_wall"][1] - y, *HANG["right_wall"][2:])}


# f0 stretched in the air, both hands reaching   f6 the palms meet the lip, body still flying in
# f9 legs swing through, the right sole slaps the wall   lowest, the arms take the weight   f13 hangs, hang_idle goes on
def hang_in(kind):
    c = Move("hang_in", "blade", 13, drive="warp")
    c.along = True
    c.info = {"next": "hang_idle", "ground": "none"}
    up, on = 1.1, -0.8
    c.way(lambda f: (0, up * C.EASES["out"](min(1, f / 6)), on * C.EASES["out"](min(1, f / 6)), 0))
    c.blocks = [ledge(y=up, z=on)]
    c.surface = front_wall(on - WALL)
    end = hanging(up, on)
    c.key(0, hips=(0, 0.05, 0, -8, 8, 0), chest=(8, -8, 0), head=(20, 0, 0),
          right=free(1.45, 1.6, -0.75, (1, 0, 0), (0, 0.5, -1)), left=free(-1.45, 1.7, -0.85, (-1, 0, 0), (0, 0.5, -1)),
          right_elbow=HANG["right_elbow"], left_elbow=HANG["left_elbow"], right_bend=1, left_bend=1,
          **legs((0.5, 0.5, 0.3, 0, 45), (-0.5, 0.15, 0.7, 0, 55)))
    c.key(6, hips=(0, 0.22, 0.12, -8, 4, 0), chest=(8, -4, 0), head=(24, 0, 0))
    c.key(6, "inout", path="root", right=end["right"], left=end["left"])
    c.key(13, "linear", path="root", right=end["right"], left=end["left"])
    c.key(9, hips=(0, -0.08, 0.2, -15, 2, 0))
    c.key(10, chest=(0, -2, 0), head=(18, 0, 0))
    c.key(6, right_tuck=(0.5, 0.75, 0.2, 0, 35), right_tucked=1, left_tuck=(-0.5, 0.45, 0.55, 0, 50))
    c.key(5, right_wall=(0.5, 1.75 - up, 0.6, 5, 0), right_on=1)
    c.key(9, "in", right_wall=end["right_wall"], right_tucked=0)
    c.key(10, left_tuck=(-0.48, 0.45, -0.1, 0, 32))
    c.key(13, "inout", **{k: end[k] for k in ("hips", "chest", "head", "right_wall", "left_tuck")})
    c.hold("right", 6, 13).hold("left", 6, 13).plant("right", 9, 13)
    c.window(0, 6, "hand", (0, LIP + up, on - WALL), "face")
    c.mark("contact", 6).mark("open", 9)
    return c


# breathes in the shoulders, weight goes from one arm to the other, the free leg swings a beat late
def hang_idle(kind):
    n = 120
    c = Move("hang_idle", "blade", n, loop=True)
    c.info = {"ground": "none"}
    c.blocks = [ledge()]
    c.surface = front_wall(-WALL)
    c.key(0, **{k: v for k, v in HANG.items() if k not in ("hips", "chest", "head", "left_tuck")})
    c.key(n, "linear", path="root", **{k: HANG[k] for k in ("right", "left", "right_wall")})
    h, ch, hd, l = HANG["hips"], HANG["chest"], HANG["head"], HANG["left_tuck"]
    for f in range(0, n + 1, 6):
        a = 2 * pi * f / n
        c.key(f, hips=(h[0] + 0.07 * sin(a), h[1] + 0.035 * sin(2 * a), h[2], h[3] + 0.8 * sin(2 * a), h[4] + 2 * sin(a), h[5] - 2.2 * sin(a)),
              chest=(ch[0] - 1.6 * sin(2 * a - 0.5), ch[1], ch[2] + 1.8 * sin(a - 0.4)), head=(hd[0] + 2 * sin(2 * a - 1), 7 * sin(a - 0.9), 0),
              left_tuck=(l[0], l[1] + 0.05 * sin(a - 1), l[2] + 0.16 * sin(a - 1.2), 0, l[4] + 5 * sin(a - 1.6)))
    c.hold("right", 0, n).hold("left", 0, n).plant("right", 0, n)
    return c


# f0 hang   f2 a short dip, then everything pulls   f6 chest at the lip, elbows high   f11 arms straight, hands push off,
# the left leg swings over the edge outside the arm   f15 it lands   f18 right foot steps through   f21 crouched on top, free
def mantle(kind):
    n = {"base": 21, "light": 20, "long": 21, "heavy": 24}[kind]
    late = n - 21
    c = Move("mantle", WEAPON[kind], n, kind=kind, drive="warp")
    c.info = {"next": "crouch_up"}
    top, back = LIP + 3, -WALL - 1.0
    c.blocks = [ledge()]
    c.surface = front_wall(-WALL)
    c.key(0, **HANG)
    for f, y, z in ((0, 0, 0), (4, 0.75, 0.02), (8, 2.35, -0.1), (12, 3.9, -0.65), (16, 4.65, -1.5)):
        c.go(f, 0, y, z)
    c.go(n, 0, top, back)
    c.key(2, hips=(0, -0.05, 0.32, -20, 3, 0), chest=(6, -4, 0), head=(28, 0, 0))
    c.key(5, hips=(0, 0.64, 0.49, -9, 0, 0), chest=(0, 0, 0), head=(18, 0, 0))
    c.key(8, hips=(0.03, 1.8, 0.62, -20, -1, -2), chest=(-4, 0, 0), head=(18, 0, 0))
    c.key(11, hips=(0.1, 2.62, 0.18, -26, -4, -8), chest=(-10, 2, 0), head=(28, 0, 0))
    c.key(14, hips=(0.05, 4.15, -1.0, -36, -10, -5))
    c.key(18 if kind == "heavy" else n - 3, hips=(0, 3.95, -1.8, -28, -14, 0), chest=(-16, 8, 0), head=(20, 0, 0))
    for side in C.HANDS:
        s = 1 if side == "right" else -1
        c.key(5, "inout", path="root", **{side: grip(side, 105)})
        c.key(11, "inout", path="root", **{side: grip(side, 150)})
        c.key(7, **{side + "_elbow": (1.55 * s, -0.22, 0.9), side + "_bend": 1})
        c.key(11, **{side + "_elbow": (1.55 * s, -0.63, 0.8), side + "_bend": 1})
        c.key(17, **{side + "_bend": 0})
    end = crouch(kind, y=top, z=back, along=False)
    rf, lf = end["right_foot"], end["left_foot"]
    down = 18 + min(late, 0)
    # right foot: pushes off the wall, trails, swings past the left one
    c.key(3, "linear", right_wall=HANG["right_wall"], right_on=1, right_tucked=0)
    c.key(7, right_tucked=1, right_tuck=(0.5, 0.45, 0.35, 0, 45))
    c.key(8, "linear", right_on=0)
    c.key(12, right_tuck=(0.55, 0.95, 0.55, 0, 50), right_tucked=1)
    c.key(down - 2, right_tucked=0)
    c.key(12, right_foot=(0.65, -0.9, 0.9, 0, 0, top))
    c.key(down - 3, right_foot=(0.65, -1.5, 0.7, 0, 0, top))
    c.key(down, "inout", right_foot=(*rf[:4], 0, top))
    # left foot: hangs along, then swings over the edge outside the arm, like getting out of a pool, and lands first
    c.key(4, left_tuck=(-0.55, 0.4, 0.05, 5, 35))
    c.key(8, left_tuck=(-0.75, 0.75, -0.05, 12, 30), left_tucked=1)
    c.key(8, left_foot=(-1.0, -0.2, 0, 20, 25, top - 1.8))
    c.key(11, left_foot=(-1.55, -0.35, 0, 35, 10, top + 0.45), left_tucked=0)
    c.key(13, left_foot=(-1.3, -1.05, 0, 35, 10, top + 0.65))
    c.key(15, "in", left_foot=(*lf[:4], 20, top))
    if kind == "heavy":
        # the blade stays behind and is hauled over last, the back gives under it
        c.key(19, right=free(1.95, -0.35, 0.7, (0.75, -0.15, 0.65)))
        c.key(19, hips=(0, top - 0.75, back + 0.1, -38, -12, 4))
    c.key(n, "out", **end)
    c.hold("right", 0, 11).hold("left", 0, 11).plant("left", 15, n).plant("right", down, n)
    c.window(0, 4, "hand", (0, LIP, -WALL), "face")
    c.window(4, n, "foot", (0, LIP, back))
    c.mark("over", 11).mark("stand", n)
    return c


# a wall 2.6 high at full sprint. f0 last push   f5 the hand slaps the top   f6 hips swing over beside the arm, legs together
# f7 hand lets go behind   f13 the inside foot lands, the leg gives   f15 the clip hands over, the keys after it only say where to
def vault(kind, side):
    c = Move("vault_" + side, "blade", 19, drive="warp")
    c.along = True
    left = side == "l"
    s = 1 if left else -1                 # the legs go to this side
    hand = "left" if left else "right"
    inner, outer = ("left", "right") if left else ("right", "left")
    c.info = {"next": "run", "phase": 0.6 if left else 0.1, "speed": 36}
    z = -SPRINT
    c.way(lambda f: (0, 1.65 * sin(pi * min(1, f / 13)) ** 0.8 if 0 < f < 13 else 0, z * f, 0))
    high, front = 2.6, -3.3
    c.blocks = [((0, -3 + high / 2, front - 0.6), (10, high, 1.2))]
    c.key(0, hips=(0, -0.35, 0, -22, 10 * s, 0), chest=(-4, -14 * s, 0), head=(10, 0, 0))
    c.key(4, hips=(0.1 * s, 0.0, 0, -28, 6 * s, 36 * s), chest=(-4, 4 * s, 6 * s), head=(12, 0, -12 * s))
    c.key(7, hips=(0.3 * s, 0.05, 0, -8, -10 * s, 48 * s), chest=(0, 10 * s, 0), head=(6, 0, -18 * s))
    c.key(10, hips=(0.25 * s, 0.1, 0, -12, -10 * s, 18 * s), chest=(-6, 6 * s, 0), head=(6, 0, 0))
    c.key(13, hips=(0, -0.2, 0, -16, -4 * s, 0), chest=(-2, 4 * s, 0), head=(4, 0, 0))
    c.key(15, hips=(0, -0.5, -0.05, -26, 0, 0), chest=(-10, 4 * s, 0))
    # the foot that pushes off trails, the other one leads over
    c.key(0, **{outer + "_foot": (0.35 * s, 0.75, 0, 0, 40)})
    c.key(1, "linear", **{outer + "_foot": (0.35 * s, 0.75, 0, 0, 48), outer + "_tucked": 0})
    c.key(4, "out", **{outer + "_tucked": 1})
    c.key(0, **{outer + "_tuck": (0.5 * s, 0.9, 0.7, 0, 50), inner + "_tuck": (-0.45 * s, 0.95, -0.6, 0, 20), inner + "_tucked": 1})
    c.key(4, **{outer + "_tuck": (0.6 * s, 1.0, 0.45, 0, 45), inner + "_tuck": (-0.1 * s, 1.6, -0.65, 0, 25)})
    c.key(7, **{outer + "_tuck": (0.7 * s, 1.35, -0.3, 0, 40), inner + "_tuck": (-0.05 * s, 1.4, -0.85, 0, 25)})
    c.key(11, **{outer + "_tuck": (0.5 * s, 0.9, 0.3, 0, 45), inner + "_tuck": (-0.4 * s, 0.35, -0.8, 0, 5)})
    foot = 13 * z - 0.75
    c.key(10, **{inner + "_foot": (-0.32 * s, foot, 0.6, 0, 0), inner + "_tucked": 1})
    c.key(13, "in", **{inner + "_foot": (-0.32 * s, foot, 0, 0, 0), inner + "_tucked": 0})
    c.key(16, "linear", **{inner + "_foot": (-0.32 * s, foot, 0, 0, 32)})
    c.key(13, **{outer + "_foot": (0.3 * s, 13 * z + 0.9, 0.9, 0, 0), outer + "_tucked": 1})
    c.key(16, **{outer + "_tucked": 0, outer + "_foot": (0.3 * s, 16 * z + 0.2, 0.95, 0, 0)})
    # the palm on the middle of the top
    x, y, at = -1.45 * s, -3 + high + 0.15, front - 0.55
    c.key(0, **{hand: free(-1.5 * s, 0.1, -0.9, (-s, 0.1, 0), (0, -0.6, -1))})
    for f in (5, 7):
        c.key(f, "in" if f == 5 else "linear", path="root", **{hand: ((x, y, at), (-s, 0, 0), DOWN)})
    c.key(0, **{hand + "_elbow": (-1.0 * s, 0.6, 0.1)}).key(5, **{hand + "_bend": 1}).key(8, **{hand + "_bend": 1}).key(12, **{hand + "_bend": 0})
    c.key(12, **{hand: free(-1.9 * s, -0.1, 0.4, (0.6, 0, 0.7) if hand == "right" else (-0.3, 0, -1))})
    if left:
        c.key(0, right=free(1.55, -0.5, 0.5, (0.3, 0.0, 0.95)))
        c.key(5, right=free(1.9, 0.75, 0.2, (0.45, 0.6, 0.65)))
        c.key(10, right=free(2.0, 0.55, 0.3, (0.55, 0.35, 0.75)))
        c.key(15, right=free(1.7, -0.6, 0.6, (0.4, -0.02, 0.9)), left=free(-1.7, -0.3, -0.3))
    else:
        c.key(0, left=free(-1.5, -0.4, 0.3))
        c.key(5, left=free(-1.95, 0.75, -0.2, (-0.3, 0.3, -0.9)))
        c.key(10, left=free(-2.0, 0.4, 0.0, (-0.3, 0.2, -0.9)))
        c.key(15, right=free(1.75, -0.55, 0.6, (0.4, -0.02, 0.9)), left=free(-1.6, -0.4, -0.6))
    c.key(19, "inout", **run(0.75 if left else 0.25, z=19 * z))
    c.hold(hand, 5, 7).plant(inner, 13, 16)
    c.window(0, 5, "hand", (0, -3 + high, front - 0.55), "face")
    c.window(5, 13, "foot", (0, -3, 13 * z))
    c.mark("contact", 5).mark("release", 7).mark("step", 13).mark("open", 13)
    # keyed on into the run so the landing has somewhere to go, but the game has the body back after a quarter second
    c.length = 15
    c.contacts[-1]["last"] = 15
    return c


HOP_TIME, HOP_FAR = 27, 14
SPOT = dict(right_foot=(0.5, -0.4, 0, -8, 12), left_foot=(-0.5, 0.35, 0, 20, 24))
TOUCH = dict(hips=(0, -0.28, 0.1, -6, -12, 0), chest=(4, 6, 0), head=(-10, 0, 0),
             right=free(1.95, 0.8, 0.35, (0.45, 0.6, 0.66)), left=free(-1.95, 0.75, -0.2, (-0.3, 0.3, -0.9)), **SPOT)


# 0.45 s in the air however far it is. f0 leaves off the right foot   f5 long line, left knee leads   f13 gathered at the top,
# knees high, arms wide   f21 legs reach for the spot   f27 both feet on it
def hop(kind):
    c = Move("hop", "blade", HOP_TIME, drive="warp")
    c.along = True
    c.info = {"next": "hop_land", "ground": "none"}
    c.way(lambda f: (0, 44.145 * f / 60 - 98.1 * (f / 60) ** 2, -HOP_FAR * f / HOP_TIME, 0))
    c.key(0, hips=(0, -0.3, 0, -24, -12, 0), chest=(-6, 14, 0), head=(12, 0, 0),
          right=free(1.7, -0.7, 0.4, (0.35, -0.05, 0.93)), left=free(-1.6, -0.5, -0.4),
          **legs((0.45, 0.05, 0.7, 0, 45), (-0.45, 0.7, -0.35, 0, 20)))
    for f, y, z, *turn in ((3, 0.1, 0, -20, -16, 0), (7, 0.12, 0, -14, -10, 0), (13, 0.1, 0, -20, 0, 0), (20, 0.05, 0.05, -8, -10, 0)):
        c.key(f, hips=(0, y, z, *turn))
    c.key(4, chest=(8, 20, 0), head=(12, 0, 0))
    c.key(13, chest=(-12, 4, 0), head=(4, 0, 0))
    c.key(21, chest=(2, 6, 0), head=(-10, 0, 0))
    c.key(4, "out", right_tuck=(0.42, 0.1, 0.95, 0, 60), left_tuck=(-0.45, 1.3, -0.95, 0, 15))
    c.key(8, right_tuck=(0.42, 0.45, 0.9, 0, 60), left_tuck=(-0.45, 1.3, -0.95, 0, 20))
    c.key(14, right_tuck=(0.55, 1.35, -0.45, -6, 30), left_tuck=(-0.55, 1.4, -0.85, 6, 25))
    c.key(21, right_tuck=(0.55, 0.45, -0.75, 0, 0), left_tuck=(-0.55, 0.55, -0.35, 10, 5))
    c.key(4, "out", right=free(1.95, -0.5, 0.75, (0.5, -0.3, 0.8)), left=free(-1.4, 1.2, -0.85, (0, 0.7, -0.6)))
    c.key(13, right=free(2.1, 0.55, 0.3, (0.6, 0.35, 0.7)), left=free(-2.05, 0.75, -0.2, (-0.4, 0.3, -0.8)))
    c.key(21, right=free(1.95, 0.95, 0.3, (0.45, 0.6, 0.66)), left=free(-1.95, 0.9, -0.3, (-0.3, 0.3, -0.9)))
    end = placed(TOUCH, z=-HOP_FAR)
    c.key(21, right_foot=(*end["right_foot"][:2], 0.6, *end["right_foot"][3:5]), left_foot=(*end["left_foot"][:2], 0.7, *end["left_foot"][3:5]))
    c.key(21, right_tucked=1, left_tucked=1)
    c.key(27, "inout", right_tucked=0, left_tucked=0)
    c.key(27, **end)
    c.window(0, 27, "foot", (0, -3, -HOP_FAR), "face")
    c.plant("right", 27, 27).plant("left", 27, 27)
    c.mark("leave", 1).mark("contact", 27)
    return c


# f0 feet on the spot, arms up   f4 folded, chest over the knees, never a step   f7 next hop or blow may start
# f11 crouched, blade out behind   f26 guard
def hop_land(kind):
    c = Move("hop_land", "blade", 26)
    g = guard(kind)
    rf, lf = SPOT["right_foot"], SPOT["left_foot"]
    c.key(0, **TOUCH)
    c.key(3, "out", right_foot=(*rf[:4], 6), left_foot=(*lf[:4], 40))
    c.key(4, "out", hips=(0, -1.1, 0.25, -26, -16, 0))
    c.key(6, "out", chest=(-20, 8, 0), head=(18, 0, 0))
    c.key(6, "out", right=free(2.05, -0.65, 0.5, (0.6, 0.12, 0.78)), left=free(-1.45, -1.2, -0.95, (0, -0.3, -0.9)))
    c.key(11, hips=(0, -0.95, 0.2, -22, -16, 0), chest=(-14, 10, 0), head=(16, 0, 0),
          right=free(2.0, -0.55, 0.55, (0.6, 0.15, 0.78)), left=free(-1.55, -0.9, -0.8))
    c.key(19, hips=(0, -0.35, 0.08, -8, -14, 0), chest=(-6, 9, 0), head=(5, 0, 0))
    c.key(26, "inout", **{**g, "right_foot": (*rf[:4], 0), "left_foot": (*lf[:4], 10)})
    c.plant("right", 0, 26).plant("left", 0, 26)
    c.mark("contact", 0).mark("open", 7)
    return c


# f0 hang   f3 coils up, both soles on the wall   f7 legs shoot straight, hands gone   f8-f17 whips round to the left, tucked
# f22 the fall pose, facing away from the wall
def push_off(kind):
    c = Move("push_off", "blade", 22, drive="warp")
    c.along = True
    c.info = {"next": "fall", "ground": "none"}
    c.blocks = [ledge()]
    c.surface = front_wall(-WALL)

    def way(f):
        t = max(0, f - 5) / 60
        x = min(1, max(0, (f - 6) / 13))
        return (0, 38 * t - 98.1 * t * t, 30 * t, 180 * x * x * (3 - 2 * x))
    c.way(way)
    c.key(0, **HANG)
    c.key(4, hips=(0, 0.08, 0.5, -14, 2, 0), chest=(-4, 0, 0), head=(20, 4, 0))
    c.key(8, "out", hips=(0, 0.1, 0.1, 24, 16, 8), chest=(20, 14, 4), head=(14, 16, 0))
    c.key(13, hips=(0, 0.1, 0, -4, 26, 16), chest=(-16, 20, 4), head=(6, 20, 0))
    c.key(17, hips=(0, 0.05, 0, -8, 8, 5), chest=(4, 8, 0), head=(-6, 4, 0))
    for side in C.HANDS:
        c.key(4, "linear", path="root", **{side: HANG[side]})
    for side, s in (("right", 1), ("left", -1)):
        c.key(6, path="root", **{side: ((1.2 * s, LIP + 0.95, -WALL + 1.25), (s, 0, 0), (0, -0.5, -0.87))})
    c.key(9, "out", right=free(1.9, 1.55, 0.35, (0.65, 0.75, 0.1)), left=free(-1.95, 1.3, 0.25, (-0.8, 0.5, 0.2)))
    c.key(15, right=free(2.0, 0.2, 0.55, (0.8, 0.05, 0.6)), left=free(-0.75, 0.15, -1.3, (0.6, 0.2, -0.8)))
    for side, s in (("right", 1), ("left", -1)):
        c.key(3, "in", **{side + "_wall": (0.5 * s, 1.75, 0, 5 * s, 10)})
        c.key(6, "linear", **{side + "_wall": (0.5 * s, 1.75, 0, 5 * s, 30)})
    c.key(0, left_wall=(-0.5, 2.6, 0.5, 0, 0), left_on=1, left_tucked=1, right_tucked=0)
    c.key(3, "out", left_tucked=0)
    c.key(6, "linear", left_tucked=0, right_tucked=0)
    c.key(11, "inout", left_tucked=1, right_tucked=1)
    c.key(8, "out", right_tuck=(0.4, 0.05, -0.55, 0, 45), left_tuck=(-0.4, 0.0, -0.35, 0, 45))
    c.key(14, right_tuck=(0.55, 1.45, -0.75, 0, 20), left_tuck=(-0.55, 0.45, 0.75, 0, 50))
    c.key(22, "inout", **{k: v for k, v in FALL.items() if not k.endswith("_tucked")})
    c.key(4, right_bend=1, left_bend=1).key(9, right_bend=0, left_bend=0)
    c.hold("right", 0, 4).hold("left", 0, 4).plant("right", 3, 6).plant("left", 3, 6)
    c.mark("leave", 6).mark("open", 14)
    return c


# straight up a wall at the end of a sprint, 5.6 studs, slower and slower. f0 the knee drives up   f3 right sole on the wall
# f10 left sole, free hand reaches   f17 right sole once more, both arms go up for an edge   f24 out of strength
def wall_up(kind):
    c = Move("wall_up", "blade", 24, drive="warp")
    c.along = True
    c.info = {"next": "fall", "ground": "none", "wall": 1.3}
    c.way(lambda f: (0, 26 * f / 60 - 30 * (f / 60) ** 2, 0, 0))
    c.blocks = [((0, 4, -2.8), (10, 20, 3))]
    c.surface = front_wall(-1.3)
    c.key(0, hips=(0, -0.2, 0.1, -12, -12, 0), chest=(4, 16, 0), head=(16, 0, 0),
          right=free(1.5, -0.6, 0.7, (0.2, -0.2, 0.96)), left=free(-1.3, 0.4, -0.7, (-0.2, 0.7, -0.6)),
          **legs((0.45, 1.3, -0.3, 0, 10), (-0.45, 0.1, 0.6, 0, 50)))
    c.key(6, hips=(0, 0, 0.15, -8, 10, 2), chest=(8, -14, 0), head=(24, 0, 0))
    c.key(6, right=free(1.7, -0.5, 0.35, (0.4, -0.1, 0.9)), left=free(-1.45, -0.3, 0.3, (-0.4, 0.2, -0.9)))
    c.key(13, hips=(0, 0, 0.15, -6, -10, -2), chest=(8, 14, 0), head=(26, 0, 0))
    c.key(13, right=free(1.75, -0.2, 0.5, (0.45, 0, 0.9)), left=free(-1.35, 1.35, -0.6, (-0.2, 0.9, -0.3)))
    c.key(20, hips=(0, 0.1, 0.15, -6, 4, 0), chest=(8, -4, 0), head=(26, 0, 0))
    c.key(20, right=free(1.5, 1.4, -0.5, (0.9, 0.2, 0.2)), left=free(-1.4, 1.6, -0.7, (-0.5, 0.8, -0.2)))
    c.key(24, hips=(0, 0.05, 0.15, -6, 4, 0), chest=(8, -6, 0), head=(20, 0, 0),
          right=free(1.45, 1.6, -0.6, (1, 0, 0)), left=free(-1.45, 1.7, -0.7, (-1, 0, 0)))
    for side, s, first, z in (("right", 1, 3, 0.0), ("left", -1, 10, -2.2), ("right", 1, 17, -3.45)):
        foot, sole = side + "_wall", (0.42 * s, z, 0, 0, 0)
        c.key(first, "in", **{foot: sole, side + "_on": 1, side + "_tucked": 0})
        c.key(first + 3, "linear", **{foot: (*sole[:4], 25), side + "_on": 1, side + "_tucked": 0})
        c.key(min(first + 6, 24), "inout", **{side + "_tucked": 1, side + "_tuck": (0.45 * s, 0.35, 0.45, 0, 45)})
        if first == 3:
            c.key(13, **{side + "_tuck": (0.45 * s, 1.35, -0.1, 0, 15), side + "_tucked": 1})
            c.key(14, "linear", **{foot: (0.42 * s, -3.0, 0.6, 0, 0), side + "_tucked": 1})
        c.plant(side, first, first + 3)
    c.key(6, left_tuck=(-0.45, 1.3, -0.1, 0, 15), left_tucked=1)
    c.key(7, "linear", left_wall=(-0.42, -1.5, 0.6, 0, 0))
    c.mark("step_right", 3).mark("step_left", 10).mark("open", 24)
    return c


# ---------------------------------------------------------------- rolls

ROLL, FAR = 22, 12.0


def roll_way(f, far=FAR):
    """12 studs, most of them early: 69 studs a second at the start, a run at the end."""
    return far * (1 - (1 - min(1, f / ROLL)) ** 2.1)


def roll_hands(kind, along):
    """Where the weapon goes while the body is a ball: it lies along the axis of the roll, so it never meets the ground."""
    if along == "side":
        return {"base": dict(right=free(1.35, -0.6, -1.15, (0.99, 0.02, 0.12)), left=free(-1.2, -0.85, -1.15, (-0.3, -0.3, -0.9))),
                "light": dict(right=free(1.15, -0.45, -1.2, (0.96, 0.1, 0.25)), left=free(-1.15, -0.45, -1.2, (-0.96, 0.1, 0.25))),
                "long": dict(right=free(0.95, -0.55, -1.3, (0.995, 0, 0.1)), left=free(-1.1, -0.5, -1.2)),
                "heavy": dict(right=free(1.6, -0.7, -0.85, (0.98, 0.0, 0.2)), left=free(-1.0, -0.8, -1.2, (0.3, -0.2, -0.9)))}[kind]
    aim = (0.1, 0.12, -0.99)
    return {"base": dict(right=free(1.2, -0.6, -1.25, aim), left=free(-1.2, -0.75, -1.15)),
            "light": dict(right=free(1.15, -0.5, -1.25, aim), left=free(-1.15, -0.5, -1.25, (-0.1, 0.1, -0.99))),
            "long": dict(right=free(1.2, -0.6, -1.25, aim), left=free(-1.2, -0.75, -1.15)),
            "heavy": dict(right=free(1.25, -0.6, -1.15, aim), left=free(-1.2, -0.75, -1.15))}[kind]


def both_hands(c, on, off):
    """A staff is held across the shins with both hands while the body goes over it."""
    c.key(0, grip=0, grip_at=2.0).key(on, "inout", grip=1).key(off - 5, "inout", grip=1).key(off, "inout", grip=0)


# f0 already falling   f2 low and nearly flat, free hand down   f8 over the shoulders, tightest   f13 on the seat
# f17 right foot down   f20 left foot down, blade swings out   f22 crouched, free
def roll_f(kind):
    low = crouch(kind)["hips"][1] - 0.02
    c = Move("roll_f", WEAPON[kind], ROLL, kind=kind)
    c.along = True
    c.info = {"next": "crouch_up"}
    c.way(lambda f: (0, 0, -roll_way(f), 0))
    end = crouch(kind, spin=(-360, 0), z=-FAR)
    rf, lf = end["right_foot"][:4], end["left_foot"][:4]
    c.key(0, hips=(0, -0.5, 0.1, -30, 0, 0), chest=(-14, 0, 0), head=(-6, 0, 0), gaze=0.5)
    for f, y, dz, pitch, yaw, roll in ((2, -1.0, -0.2, -68, 4, 4), (5, -0.9, -0.3, -128, 8, 10), (8, -0.9, -0.1, -194, 8, 10),
                                      (13, -1.4, 0.3, -292, 4, 5), (16, -1.35, 0.35, -340, 0, 2), (19, low, 0.2, -372, -6, 0)):
        c.key(f, hips=(0, y, dz, pitch, yaw, roll))
    c.key(3, "out", chest=(-34, 0, 0), head=(-34, 0, 0), gaze=0)
    c.key(12, chest=(-38, 0, 0), head=(-34, 0, 0), gaze=0)
    c.key(17, chest=(-26, 0, 0), head=(-6, 0, 0), gaze=0)
    c.key(0, **legs((0.5, 0.1, 0.35, 0, 40), (-0.5, 0.25, 0.6, 0, 50)))
    c.key(5, "out", right_tuck=(0.55, 1.05, -0.1, 0, 45), left_tuck=(-0.55, 0.8, 0.35, 0, 50))
    c.key(9, right_tuck=(0.5, 1.3, -0.95, 0, 20), left_tuck=(-0.5, 1.2, -0.75, 0, 25))
    c.key(13, right_tuck=(0.5, 1.0, -1.05, 0, 5), left_tuck=(-0.5, 1.25, -0.95, 0, 15))
    c.key(12, right_foot=(*rf[:2], 0.5, rf[3]), right_tucked=1)
    c.key(17, "inout", right_foot=rf, right_tucked=0)
    c.key(16, left_foot=(*lf[:2], 0.6, lf[3]), left_tucked=1, left_tuck=(-0.5, 1.2, -0.5, 0, 15))
    c.key(20, "inout", left_foot=(*lf, 40), left_tucked=0)
    c.key(0, right=free(1.6, -0.5, -0.4, (0.6, -0.05, 0.8)), left=free(-1.45, -0.6, -0.9, (0, -0.4, -0.9) if kind != "light" else (-0.7, 0.3, 0.3)))
    ball = roll_hands(kind, "side")
    c.key(4, "out", right=ball["right"], left=free(-1.2, 0.35, -1.35, (0, 0.5, -0.9) if kind != "light" else (-0.96, 0.1, 0.25)))
    c.key(9, **ball)
    c.key(14, **ball)
    if kind == "long":
        both_hands(c, 4, 20)
    c.key(ROLL, "out", **end)
    c.rest_on_floor(1, 17)
    c.plant("right", 17, ROLL).plant("left", 20, ROLL)
    c.mark("safe", 2).mark("over", 8).mark("unsafe", 16).mark("open", 18)
    return c


# f0 sits down backwards   f4 on the back, knees to the chest   f9 over the shoulder, blade flat out to the side
# f15 toes reach the ground behind   f18 both feet   f22 crouched, still facing the same way
def roll_b(kind):
    low = crouch(kind)["hips"][1] + 0.06
    c = Move("roll_b", WEAPON[kind], ROLL, kind=kind)
    c.along = True
    c.info = {"next": "crouch_up"}
    far = 11.0
    c.way(lambda f: (0, 0, roll_way(f, far), 0))
    end = crouch(kind, spin=(360, 0), z=far)
    rf, lf = end["right_foot"][:4], end["left_foot"][:4]
    c.key(0, hips=(0, -0.65, 0.1, 6, 0, 0), chest=(-18, 0, 0), head=(-4, 0, 0), gaze=0.5)
    for f, y, dz, pitch, yaw, roll in ((2, -1.3, 0.3, 40, -4, -3), (5, -1.4, 0.2, 102, -6, -8), (9, -0.9, 0.0, 190, -6, -8),
                                      (13, -0.8, -0.2, 270, -4, -4), (16, -0.8, -0.3, 312, -2, 0), (19, low, -0.05, 332, -8, 0)):
        c.key(f, hips=(0, y, dz, pitch, yaw, roll))
    c.key(3, "out", chest=(-38, 0, 0), head=(-34, 0, 0), gaze=0)
    c.key(12, chest=(-34, 0, 0), head=(-34, 0, 0), gaze=0)
    c.key(17, chest=(-20, 0, 0), head=(6, 0, 0), gaze=0)
    c.key(0, **legs((0.5, 0.45, -0.75, 0, 0), (-0.5, 0.35, -0.45, 0, 0)))
    c.key(4, "out", right_tuck=(0.45, 1.3, -0.85, 0, 10), left_tuck=(-0.45, 1.1, -1.0, 0, 10))
    c.key(9, right_tuck=(0.45, 1.35, -0.75, 0, 15), left_tuck=(-0.45, 1.25, -0.85, 0, 15))
    c.key(13, right_tuck=(0.5, 0.7, -0.55, 0, -10), left_tuck=(-0.5, 0.5, -0.5, 0, -15))
    c.key(11, left_foot=(*lf[:2], 0.6, lf[3]), left_tucked=1)
    c.key(15, "inout", left_foot=(*lf, 45), left_tucked=0)
    c.key(14, right_foot=(*rf[:2], 0.6, rf[3]), right_tucked=1)
    c.key(18, "inout", right_foot=(*rf, 20), right_tucked=0)
    ball = roll_hands(kind, "side")
    c.key(0, right=free(1.6, -0.3, -0.8, (0.8, 0.2, -0.3)), left=free(-1.5, -0.2, -1.1))
    c.key(4, "out", **ball)
    c.key(9, right=ball["right"], left=free(-1.35, 1.0, -0.6, (0, 0.9, 0.3) if kind != "light" else (-0.96, 0.1, 0.25)))
    c.key(14, right=ball["right"], left=free(-1.3, 0.9, -0.95, (0, 0.9, -0.3) if kind != "light" else (-0.96, 0.1, 0.25)))
    if kind == "long":
        both_hands(c, 4, 20)
    c.key(ROLL, "out", **end)
    c.rest_on_floor(2, 15, sink=0.06)
    c.plant("left", 15, ROLL).plant("right", 18, ROLL)
    c.mark("safe", 2).mark("over", 9).mark("unsafe", 16).mark("open", 18)
    return c


# rolling to the left: where the weapon points, and how far the hand is in front of the chest
COME_UP = {8: (0, 0, -1, 0.4), 10: (0.09, 0.52, -1.04, 0.85), 12: (0.5, 0.02, -1.08, 0.4), 14: (0.57, 0.41, -0.68, 0.32), 16: (0.61, 0.85, -0.75, -0.1)}


# facing ahead, going sideways. f0 the near knee gives way   f3 on the shoulder   f8 on the back of it, a ball, blade points
# where the eyes look   f15 the leading foot is under again   f20 the other one   f22 crouched
def roll_side(kind, side):
    low = crouch(kind)["hips"][1] + 0.1
    c = Move("roll_" + side, WEAPON[kind], ROLL, kind=kind)
    c.arms = (34, 20)
    c.along = True
    c.info = {"next": "crouch_up"}
    s = 1 if side == "r" else -1
    c.way(lambda f: (s * roll_way(f), 0, 0, 0))
    end = crouch(kind, spin=(0, -360 * s), x=s * FAR)
    feet = {"right": end["right_foot"][:4], "left": end["left_foot"][:4]}
    lead, late = ("right", "left") if s > 0 else ("left", "right")
    c.key(0, hips=(0.1 * s, -0.55, 0, -16, 0, -31 * s), chest=(-14, 0, -8 * s), head=(0, 0, 0), gaze=0.6)
    for f, y, dx, pitch, yaw, roll in ((2, -1.05, 0.2, -28, -5, -66), (5, -1.0, 0.2, -34, -10, -126), (8, -0.9, 0, -30, -8, -192),
                                      (13, -1.05, -0.2, -26, -4, -290), (16, -0.66, -0.12, -24, 0, -330), (19, low, -0.05, -24, 0, -354)):
        c.key(f, hips=(dx * s, y, 0, pitch, yaw * s, roll * s))
    c.key(3, "out", chest=(-34, 0, 0), head=(-30, 0, 0), gaze=0)
    c.key(12, chest=(-34, 0, 0), head=(-28, 0, 0), gaze=0)
    c.key(17, chest=(-22, 0, 8 * s), head=(4, 0, 0), gaze=0)
    a, b = lead + "_tuck", late + "_tuck"
    c.key(0, **{a: (0.45 * s, 0.6, -0.3, 0, 20), b: (-0.55 * s, 0.0, 0.15, 0, 30), lead + "_tucked": 1, late + "_tucked": 1})
    c.key(4, "out", **{a: (0.45 * s, 1.35, -0.75, 0, 20), b: (-0.6 * s, 0.9, -0.4, 0, 25)})
    c.key(9, **{a: (0.45 * s, 1.35, -0.8, 0, 20), b: (-0.45 * s, 1.3, -0.75, 0, 20)})
    c.key(12, **{a: (0.55 * s, 0.95, -0.6, 0, 10), b: (-0.45 * s, 1.3, -0.75, 0, 20)})
    c.key(11, **{lead + "_foot": (*feet[lead][:2], 0.6, feet[lead][3]), lead + "_tucked": 1})
    c.key(15, "inout", **{lead + "_foot": (*feet[lead], 20), lead + "_tucked": 0})
    c.key(15, **{late + "_foot": (*feet[late][:2], 1.0, feet[late][3]), late + "_tucked": 1})
    c.key(20, "inout", **{late + "_foot": (*feet[late], 20), late + "_tucked": 0})
    ball = roll_hands(kind, "ahead")
    start = {"right": (1.65, -0.45, -0.75), "left": (-1.5, -0.55, -0.85)}
    c.key(0, left=free(*start["left"], (0, 0.4, -0.9)))
    for f in (0, 2, 4, 6, 8, 10, 12, 14, 16):
        if f == 16 and s > 0:
            break
        upper = R.torso(*(C._sample(c.tracks[n], f) for n in ("hips", "chest")))[1]
        for hand in C.HANDS:
            if hand == "right" or kind == "light":
                x = min(1, f / 5)
                at = [a + (b - a) * x for a, b in zip(start[hand], ball[hand][0])]
                if s < 0 and hand == "right" and f >= 8:
                    at[0] -= 0.75 * COME_UP[f][3]       # that side is down now: the hand comes up in front of the chest
                aim = (0.05 * s, {0: 0.3, 2: 0.4, 4: 0.35, 6: 0.15}.get(f, 0.08), -1)
                if s < 0 and hand == "right":
                    # coming up on the left it goes out to the side at once, over the ground and not through it
                    aim = COME_UP[f][:3] if f > 8 else aim
                c.key(f, "linear", **{hand: free(*at, upper.back(R.unit(aim)))})
    c.key(4, "out", left=ball["left"]) if kind != "light" else None
    c.key(ROLL, "out", **end)
    c.rest_on_floor(2, 16)
    c.plant(lead, 15, ROLL).plant(late, 20, ROLL)
    c.mark("safe", 2).mark("over", 8).mark("unsafe", 16).mark("open", 18)
    return c


# ---------------------------------------------------------------- dash, glide, walls

# 23 studs in 0.22 s. f0 shot from the back foot   f3 one long line, blade behind   f11 still stretching
# f13 the front foot catches the ground, knee gives   f18 pushes off   f24 step 0.5 of the run
def dash(kind):
    c = Move("dash", "blade", 24)
    c.along = True
    c.info = {"next": "run", "phase": 0.5, "speed": 24}
    z = [0.0]
    for f in range(24):
        z.append(z[-1] - (105 if f < 13 else 24) / 60)
    c.way(lambda f: (0, 0, z[f], 0))
    c.key(0, hips=(0, -0.45, 0, -30, -10, 0), chest=(-6, 10, 0), head=(12, 0, 0), right=free(1.65, -0.6, 0.4, (0.3, -0.05, 0.95)),
          left=free(-1.5, -0.5, -0.4), **legs((0.45, 0.8, -0.5, 0, 20), (-0.45, 0.1, 0.6, 0, 45)))
    c.key(3, "out", hips=(0, -0.85, -0.25, -64, -18, 0), chest=(-4, 14, 0))
    c.key(5, "out", head=(42, 0, 0))
    c.key(11, "linear", hips=(0, -0.78, -0.2, -69, -22, 0))
    c.key(11, chest=(4, 20, 0), head=(46, 0, 0))
    c.key(4, "out", right=free(1.75, -0.95, 0.95, (0.25, -0.35, 0.9)), left=free(-1.75, -0.85, 0.85, (-0.3, -0.4, 0.8)))
    c.key(11, right=free(1.85, -0.75, 1.1, (0.3, -0.3, 0.9)), left=free(-1.9, -0.6, 1.0, (-0.3, -0.3, 0.85)))
    c.key(4, "out", right_tuck=(0.45, 1.3, -0.95, 0, 5), left_tuck=(-0.4, 0.05, 1.0, 0, 70))
    c.key(11, right_tuck=(0.45, 1.05, -1.1, 0, 0), left_tuck=(-0.4, 0.15, 1.15, 0, 72))
    foot = z[13] - 1.0
    c.key(9, right_foot=(0.4, foot, 0.7, 0, 0), right_tucked=1)
    c.key(13, "in", right_foot=(0.4, foot, 0, 0, 0), right_tucked=0)
    c.key(17, "linear", right_foot=(0.4, foot, 0, 0, 30))
    c.key(14, hips=(0, -0.75, 0.05, -32, -10, 0), chest=(-4, 6, 0), head=(14, 0, 0))
    c.key(19, hips=(0, -0.55, 0, -26, 0, 0), chest=(-6, 0, 0), head=(6, 0, 0))
    c.key(15, left_tuck=(-0.4, 1.0, 0.5, 0, 45), left_tucked=1)
    c.key(15, left_foot=(-0.34, z[15] + 0.6, 0.9, 0, 0))
    c.key(19, left_foot=(-0.32, z[19] - 0.3, 1.0, 0, 0), left_tucked=0)
    c.key(17, right=free(1.75, -0.6, 0.7, (0.35, -0.08, 0.93)), left=free(-1.6, -0.5, -0.4))
    c.key(24, "inout", **run(0.5, z=z[24]))
    c.plant("right", 13, 17)
    c.mark("line", 3).mark("brake", 13).mark("open", 13)
    return c


GLIDE = dict(hips=(0, 0.1, 0, -74, 0, 0), chest=(13, 0, 0), head=(40, 0, 0), gaze=0,
             right=free(2.35, 0.62, 0.2, (0.35, -0.75, 0.55)), left=free(-2.35, 0.62, 0.2, (-0.6, -0.3, -0.5)),
             **legs((0.42, 0.02, 0.15, 0, 72), (-0.5, 0.75, 0.85, 0, 60)))


# arms are wings, one leg long and one bent. Slow bank from side to side, hands and toes flutter behind it
def glide(kind):
    return drift("glide", GLIDE, 90, {
        "hips": ((0.05, 0.08, 0, 2.5, 2, 6), 0, 1), "chest": ((3, 2, 4), 0.1, 1), "head": ((2, 3, -3), 0.12, 1),
        "right": ((0.02, 0.09, 0.14), 0.2, 3), "left": ((0.02, 0.09, 0.14), 0.45, 3),
        "right_tuck": ((0.02, 0.05, 0.1, 0, 4), 0.25, 3), "left_tuck": ((0.02, 0.08, 0.1, 0, 5), 0.6, 2)})


# leaning away from the wall, soles flat against it. A cycle is two steps in 22 frames at a sprint, the wall is 1.3 studs from
# the root. The outer arm is thrown out for balance, the one near the wall skims it
def wall_run(kind, side):
    n, stance = 22, 3
    c = Move("wall_run_" + side, "blade", n, loop=True)
    s = 1 if side == "r" else -1
    c.info = {"speed": 36, "wall": 1.3, "ground": "none"}
    c.flow = (0, 0, -SPRINT)
    c.surface = CF((s * (1.3 - 3), 0, 0), (0, s, 0), (-s, 0, 0), (0, 0, 1))
    near = "right" if s > 0 else "left"
    for f in range(0, n + 1):
        a = 2 * pi * f / n
        c.key(f, hips=(0.55 * s + 0.04 * s * cos(2 * a), 0.05 * sin(2 * a - 0.6), 0, -20, 7 * cos(a) + 4 * s, (40 + 2 * cos(2 * a)) * s),
              chest=(-4, -13 * cos(a - 0.25) - 8 * s, -8 * s), head=(8, 6 * s, -10 * s))
        swing = cos(a - 0.2)
        if s > 0:
            c.key(f, right=free(1.45, -0.55, 0.45 + 0.3 * swing, (0.0, 0.1, 1.0)), left=free(-1.95, 0.35 + 0.12 * sin(2 * a), -0.35 - 0.5 * swing, (-0.3, 0.3, -0.9)))
        else:
            c.key(f, right=free(2.0, 0.3 + 0.1 * sin(2 * a), 0.4 + 0.35 * swing, (0.55, 0.12, 0.82)), left=free(-1.4, -0.35, -0.35 - 0.55 * swing, (0, 0.2, -1)))
    for k, foot in enumerate(("right", "left")):
        first = 3 + k * n // 2
        x = s * (-1.6 if foot == near else -1.4)     # local x of the wall is world height, turned over on the left wall
        front = -0.95
        for f, z, lift, heel, ease in ((first, front, 0, 0, "inout"), (first + stance, front + SPRINT * stance, 0, 30, "linear"),
                                       (first + stance + 6, 1.1, 0.7, 0, "inout"), (first + stance + 13, -1.0, 0.75, 0, "inout")):
            c.key(f % n, ease, **{foot + "_wall": (x, z, lift, 0, heel), foot + "_on": 1})
        c.plant(foot, first, first + stance)
    c.mark("step_right", 3).mark("step_left", 3 + n // 2)
    return c


def finished(make):
    """The last pass over every clip: the hips follow the feet and hands that hold on."""
    return lambda kind: make(kind).within_reach()


def both(fn, *sides):
    return [lambda kind, side=side: fn(kind, side) for side in sides]


BASE = [*both(jump, "l", "r"), rise, fall, double_jump, land, land_run, land_heavy, crouch_up, sprint_start, sprint_stop, turn_180, hang_in,
        hang_idle, mantle, *both(vault, "l", "r"), hop, hop_land, push_off, wall_up, roll_f, roll_b, *both(roll_side, "l", "r"), dash, glide,
        *both(wall_run, "l", "r")]
CLIPS = [(finished(make), "base") for make in BASE]
CLIPS += [(finished(make), kind) for kind in ("light", "long", "heavy") for make in (land, mantle, roll_f, roll_b, *both(roll_side, "l", "r"), crouch_up)]

# what src/shared/Data/MoveSet.luau has a name for goes into Clips/movement, the rest into Clips/movement_more
ASKED = {"wall_up", "jump_l", "jump_r", "rise", "fall", "land", "land_run", "land_heavy", "hang_in", "hang_idle", "mantle", "vault_l", "vault_r",
         "hop", "hop_land", "push_off", "roll_f", "roll_b"}
