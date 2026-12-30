"""The clips, hand tools and lab props of the six block people (docs/combat/BLOCK_NPC.md).

    pictures of them, dressed: npc_film.py
    /mnt/e/tools/fae-py/bin/python3 -B npc6.py --check         reach, floor and contact of every clip
    /mnt/e/tools/fae-py/bin/python3 -B npc6.py --export        src/shared/Data/Clips6Npc.luau and NpcTools.luau

Every clip is a function of x in 0..1 and loops by itself. Root space: the floor is y -3, forward is -z.
"""
import os
import sys
from math import sin, cos, pi, tau, asin, sqrt, radians

import clip6
from clip6 import HERE, pack, lua
import body6 as B
import rigmath as R
from rigmath import CF, move, add, sub, mul, unit

FLOOR = R.FLOOR
SHARED = os.path.join(HERE, "..", "..", "..", "src", "shared", "Data")


def smooth(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def path(x, keys):
    """keys: [(x, value)], value a number or a tuple; eased between neighbours, first key at 0 and last at 1."""
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if a <= x <= b:
            k = smooth((x - a) / (b - a)) if b > a else 1
            if isinstance(va, (int, float)):
                return va + (vb - va) * k
            return tuple(p + (q - p) * k for p, q in zip(va, vb))
    return keys[-1][1]


def hand(at, aim=(0, 0, -1), push=(0, -1, 0)):
    return R.grasp(at, aim, push)


def hang(torso, side, swing=0.0, out=0.1, bend=0.08):
    """An arm that hangs: swing is forward in radians."""
    s = 1 if side == "R" else -1
    way = unit((s * out, -cos(swing), -sin(swing) - bend))
    at = add(torso.point((1.5 * s, 0.5, 0)), mul(torso.turn(way), B.REACH))
    return hand(at, torso.turn((0, 0, -1)), torso.turn((0, -1, 0)))


def limb(torso, side, down, slide=0.0, height=2, joint=(0.5, -1.0)):
    """A leg block straight from its hip along the direction down."""
    s = 1 if side == "R" else -1
    top = torso.point((s * joint[0], joint[1], 0))
    way = unit(down)
    cf = B.carried((0, -1, 0), way)
    return cf.at(add(top, mul(way, height / 2 + slide)))


def pose(hips=(0, 0, 0, 0, 0, 0), head=(0, 0, 0), right=None, left=None, rf=None, lf=None, grip=0.0, grip_at=0.8,
         legs=None):
    torso = R.motion(hips)
    p = {"hips": hips, "head": head, "gaze": 0, "ride": 0, "grip": grip, "grip_at": grip_at,
         "right": right(torso) if callable(right) else right or hang(torso, "R"),
         "left": left(torso) if callable(left) else left or hang(torso, "L"),
         "right_foot": rf or (0.55, 0.0, 0, -4, 0), "left_foot": lf or (-0.55, 0.0, 0, 4, 0), "legs": legs}
    return p


class Loop:
    loop = True
    weapon = "daggers"  # both fists are kept

    def __init__(self, name, seconds, make):
        self.name, self.length, self.make = name, int(round(seconds * 60)), make
        self.marks = {}
        self.made = None
        self.misses = []

    def frames(self):
        if self.made:
            return self.made
        out, self.misses = [], []
        for f in range(self.length + 1):
            p = self.make((f % self.length) / self.length if self.loop else f / self.length)
            parts, miss = B.solve(p)
            if p["legs"]:
                parts["RL"], parts["LL"] = p["legs"](parts["Torso"])
                miss["RL"] = miss["LL"] = 0
            # a stiff leg that leans has a corner under the floor: it goes up into the torso by that much
            for leg in ("RL", "LL"):
                under = FLOOR - min(p[1] for p in clip6.corners(parts[leg], B.SIZES[leg]))
                if p["legs"] is None or self.name.startswith("npc_walk"):
                    if under > 0:
                        parts[leg] = move(0, under, 0) * parts[leg]
            parts["hold"] = {"RW": "R", "LW": "L"}
            parts["grip"], parts["grip_at"] = p["grip"], p["grip_at"]
            out.append(parts)
            self.misses.append(miss)
        self.made = out
        return out


# ---------------------------------------------------------------- standing about
def breathe(x, n):
    return sin(tau * n * x)


def stand(x):
    b, w = breathe(x, 2), sin(tau * x)
    return pose(hips=(0.09 * w, -0.05 + 0.025 * b, 0, 0.8 * b, 2 * w, 2.2 * w), head=(-1.0 * b, 3 * sin(tau * x + 1), -1.5 * w),
                right=lambda t: hang(t, "R", 0.03 * b, 0.11 + 0.015 * b), left=lambda t: hang(t, "L", -0.02 * b, 0.11 + 0.015 * b))


def look(x):
    b = breathe(x, 2)
    yaw = path(x, [(0, 0), (0.12, 0), (0.24, 52), (0.42, 46), (0.56, -55), (0.76, -48), (0.88, 0), (1, 0)])
    up = path(x, [(0, 0), (0.24, 2), (0.42, 9), (0.56, -3), (0.76, -6), (0.88, 0), (1, 0)])
    return pose(hips=(0.03 * yaw / 55, -0.05 + 0.02 * b, 0, 0.6 * b, yaw * 0.22, 0), head=(up, yaw * 0.78, 0),
                right=lambda t: hang(t, "R", 0.02 * b), left=lambda t: hang(t, "L", -0.02 * b))


def talk_a(x):
    """One hand makes the point, the other rests."""
    b = breathe(x, 2)
    up = path(x, [(0, 0), (0.1, 1), (0.42, 1), (0.52, 0.3), (0.62, 1), (0.82, 0.85), (0.94, 0), (1, 0)])
    beat = sin(tau * 5 * x) * up
    nod = path(x, [(0, 0), (0.18, -7), (0.26, 1), (0.6, 0), (0.68, -9), (0.76, 0), (1, 0)])

    def right(t):
        low = hang(t, "R")
        high = hand(t.point((1.45 + 0.12 * beat, -0.1 + 0.1 * beat, -1.15)), t.turn(unit((0, 0.35, -1))), t.turn((0, -1, 0)))
        return R.blend(low, high, up)

    return pose(hips=(0, -0.05 + 0.02 * b, -0.04 * up, -2 * up, 5 * up, 1.2 * sin(tau * x)), head=(nod, -4 * up, 2 * sin(tau * x)), right=right)


def talk_b(x):
    """Both hands open, a shrug and a tilt of the head."""
    b = breathe(x, 2)
    up = path(x, [(0, 0), (0.16, 1), (0.34, 0.75), (0.48, 1), (0.66, 0.9), (0.86, 0), (1, 0)])
    wide = path(x, [(0, 0), (0.16, 0.2), (0.48, 1), (0.66, 0.6), (0.86, 0), (1, 0)])

    def side(name, s):
        def make(t):
            low = hang(t, name)
            high = hand(t.point((s * (1.2 + 0.6 * wide), -0.35 + 0.15 * wide, -1.05)), t.turn(unit((s * 0.4, 0.1, -1))), t.turn((0, -1, 0)))
            return R.blend(low, high, up)
        return make

    shake = sin(tau * 3 * x) * path(x, [(0, 0), (0.5, 0), (0.6, 1), (0.8, 0), (1, 0)])
    return pose(hips=(0, -0.05 + 0.02 * b + 0.04 * wide, 0, 1.5 * wide, -4 * up, -1.5 * up), head=(4 * wide, 10 * shake, 9 * wide),
                right=side("R", 1), left=side("L", -1))


# ---------------------------------------------------------------- at work
ANVIL = (0.45, -0.9, -1.85)  # where the hammer lands, on top of the anvil
HEAD_FACE = (0, -0.72, -1.16)  # the striking face of the hammer, in the space of the fist that holds it


def struck(at=ANVIL, aim=(-0.05, -0.1, -1)):
    goal = hand((0, 0, 0), aim)
    return goal.at(sub(at, goal.turn(HEAD_FACE)))


def smith(x):
    """Two blows: a full one and a light one to settle the work, then a look at it."""
    down = struck()
    bounce = struck(add(ANVIL, (0, 0.16, 0.02)), (-0.05, 0.12, -1))
    high = hand((1.55, 1.15, -0.45), (0.1, 0.95, 0.3), (0, 0.3, -1))
    half = hand((1.2, 0.35, -0.85), (-0.05, 0.75, -0.65), (0, -0.6, -0.8))
    keys = [(0, down), (0.04, bounce), (0.09, down), (0.3, high), (0.36, high), (0.44, down), (0.48, bounce), (0.56, half),
            (0.66, down), (0.69, bounce), (0.74, down), (1, down)]
    for (a, ca), (b, cb) in zip(keys, keys[1:]):
        if a <= x <= b:
            k = (x - a) / (b - a)
            k = k ** 3 if cb is down and (ca is high or ca is half) else smooth(k)
            right = R.blend(ca, cb, k)
            break
    lift = path(x, [(0, 0), (0.09, 0), (0.33, 1), (0.44, 0), (0.56, 0.4), (0.66, 0), (1, 0)])
    look_at = path(x, [(0, 0), (0.7, 0), (0.8, 1), (0.9, 1), (1, 0)])
    return pose(hips=(0.05, -0.32 - 0.05 * (1 - lift), -0.05 + 0.1 * lift, -13 + 8 * lift, 6 - 12 * lift, 0),
                head=(-13 - 5 * look_at, 8 - 10 * look_at, 4 * look_at), right=right,
                left=hand((-0.55, -0.65, -1.15), (0.35, -0.2, -1)), rf=(0.75, 0.45, 0, -12, 0), lf=(-0.7, -0.55, 0, 8, 0))


# from the fist that holds it to where the bristles of the kit's broom meet the floor
BROOM = (0, 0.2, -2.33)


def broom(x):
    """From the fist to the bristles on the floor, both ways."""
    w = tau * x
    # the stroke goes left and drags on the floor; on the way back it is just as low, only quicker to the eye
    s = sin(w + 0.35 * sin(w))
    at = (0.15 - 0.34 * s, FLOOR, -1.75 - 0.2 * cos(w))
    hx, hz = 0.55 - 0.2 * s, -0.85 - 0.06 * cos(w)
    y = -1.0
    for _ in range(8):
        flat = sqrt((at[0] - hx) ** 2 + (at[2] - hz) ** 2)
        aim = unit(sub((at[0], FLOOR, at[2]), (hx, y, hz)))
        goal = hand((hx, y, hz), aim, (0, -1, -0.2))
        y += FLOOR - goal.point(BROOM)[1]
    return hand((hx, y, hz), aim, (0, -1, -0.2)), s


def sweep(x):
    right, s = broom(x)
    b = breathe(x, 2)
    return pose(hips=(-0.08 * s, -0.22 + 0.02 * b, 0, -12, -22 + 9 * s, -2 * s), head=(-14, 20 - 8 * s, 0),
                right=right, grip=1, grip_at=0.75, rf=(0.75, -0.25, 0, -18, 0), lf=(-0.6, 0.35, 0, 8, 0))


def lean_parts():
    return -0.85  # the counter top


def lean(x):
    """Forearms on the counter in front of him, the weight on one leg."""
    b, w = breathe(x, 2), sin(tau * x)
    top = lean_parts()
    tap = path(x, [(0, 0), (0.55, 0), (0.6, 1), (0.64, 0), (0.68, 1), (0.72, 0), (1, 0)])
    hips = (0.14 * w, -0.3 + 0.012 * b, 0.1, -17 + 0.5 * b, 3 * w, 3 * w)

    def rest(side, s, lift=0.0):
        def make(t):
            at = [s * 0.95, top + 0.55, -1.45]
            aim = unit((-s * 0.55, 0, -1))
            # the fist is lowered until the lowest corner of the arm lies on the counter
            for _ in range(6):
                block, _, _ = B.arm(t, side, hand(tuple(at), aim))
                low = min(p[1] for p in clip6.corners(block, B.SIZES[side + "A"]))
                at[1] += top - low
            at[1] += lift
            return hand(tuple(at), aim)
        return make

    glance = path(x, [(0, 0), (0.2, 0), (0.3, 1), (0.45, 1), (0.55, 0), (1, 0)])
    return pose(hips=hips, head=(12 + 2 * b, 28 * glance, 5 * w), right=rest("R", 1, 0.14 * tap), left=rest("L", -1),
                rf=(0.6, 0.15, 0, -10, 0), lf=(-0.55, 0.6, 0, 6, 0.35))


CARRY = ((1.25, -0.4, -1.15), (-1.25, -0.4, -1.15))


def carry(x):
    b, w = breathe(x, 2), sin(tau * x)
    hips = (0.05 * w, -0.08 + 0.02 * b, 0.02, 4 + 0.6 * b, 3 * w, 1.6 * w)
    at = (0, 0.02 * b, 0)
    return pose(hips=hips, head=(-4, 16 * sin(tau * x + 0.6), 0), right=hand(add(CARRY[0], at)), left=hand(add(CARRY[1], at)),
                rf=(0.6, 0.05, 0, -8, 0), lf=(-0.6, -0.1, 0, 8, 0))


SEAT = -1.8  # the top of a seat, and the underside of the legs that lie on it


def sit(x):
    b, w = breathe(x, 2), sin(tau * x)
    hips = (0, SEAT + 0.5 + 1, 0.05, 2 + 1.2 * b, 3 * w, 0)

    def legs(torso):
        # they lie on the seat whatever the body above does
        flat = R.motion((0, hips[1], hips[2], 0, 0, 0))
        out = []
        for side, s in (("R", 1), ("L", -1)):
            cf = limb(flat, side, (s * 0.06, 0, -1))
            out.append(cf)
        return out

    def rest(s):
        return lambda t: hand((s * 1.15, SEAT + 1.05, -1.1), (-s * 0.12, -0.1, -1))

    turn = path(x, [(0, 0), (0.25, 0), (0.35, 1), (0.6, 1), (0.72, 0), (1, 0)])
    return pose(hips=hips, head=(-2 + 2 * b, 34 * turn, 4 * turn), right=rest(1), left=rest(-1), legs=legs)


SPEAR = (2.25, 3.9)  # below the fist and above it
GUARD_FIST = (1.8, FLOOR + SPEAR[0], -0.15)


def guard(x):
    """At rest, the spear stands on its butt."""
    b = breathe(x, 2)
    w = path(x, [(0, -1), (0.3, -1), (0.45, 1), (0.8, 1), (0.95, -1), (1, -1)])
    yaw = path(x, [(0, 0), (0.15, -30), (0.34, -30), (0.5, 0), (0.62, 32), (0.82, 32), (0.95, 0), (1, 0)])
    return pose(hips=(0.1 * w, -0.04 + 0.018 * b, 0, 0.5 * b, yaw * 0.12, 2 * w), head=(0, yaw * 0.85, 0),
                right=hand(GUARD_FIST, (0, 1, 0), (0, 0, -1)), left=lambda t: hang(t, "L", -0.05, 0.13),
                rf=(0.8, 0.05, 0, -12, 0), lf=(-0.75, -0.05, 0, 12, 0))


def read(x):
    """The book in both hands; once in a while a page is turned."""
    b, w = breathe(x, 2), sin(tau * x)
    page = path(x, [(0, 0), (0.6, 0), (0.68, 1), (0.76, 1), (0.86, 0), (1, 0)])
    sway = (0, 0.018 * b, 0)
    right = hand(add((0.95, -0.15, -1.15), sway))
    left = hand(add(add((-0.95, -0.15, -1.15), sway), mul((0.8, 0.4, -0.1), page)))
    scan = sin(tau * 6 * x) * (1 - page)
    return pose(hips=(0.05 * w, -0.06 + 0.02 * b, 0, -3 + 0.5 * b, 2 * w, 1.4 * w),
                head=(-19 + 2 * page, 6 * scan + 12 * page, 0), right=right, left=left,
                rf=(0.6, 0.1, 0, -10, 0), lf=(-0.55, -0.15, 0, 6, 0))


MOUTH = (0, 1.22, -0.64)
LIP = (0, 0.32, -0.72)  # the far edge of the mug, in the space of the fist


def sip():
    aim, push = unit((-1, 0.42, -0.05)), (0.35, -1, -0.2)
    goal = hand((0, 0, 0), aim, push)
    return goal.at(sub(MOUTH, goal.turn(LIP)))


def drink(x):
    b, w = breathe(x, 2), sin(tau * x)
    up = path(x, [(0, 0), (0.16, 0), (0.3, 1), (0.46, 1), (0.6, 0), (1, 0)])
    tip = path(x, [(0, 0), (0.3, 0), (0.37, 1), (0.44, 1), (0.5, 0), (1, 0)])
    low = hand((1.25, -0.3, -1.05), (-0.1, 0, -1))
    mouth = sip()
    mid = hand((1.35, 0.45, -0.95), (-0.6, 0.2, -0.75))
    right = R.blend(low, mid, min(1, up * 2)) if up < 0.5 else R.blend(mid, mouth, up * 2 - 1)
    ah = path(x, [(0, 0), (0.6, 0), (0.68, 1), (0.82, 0), (1, 0)])
    return pose(hips=(0.06 * w, -0.06 + 0.02 * b, 0, 0.6 * b + 4 * tip, 3 * w * (1 - up), 1.8 * w * (1 - up)),
                head=(9 * tip + 4 * ah, -6 * ah, 0), right=right, rf=(0.6, 0.15, 0, -10, 0), lf=(-0.6, -0.15, 0, 8, 0))


# ---------------------------------------------------------------- the other trades
def fish(x):
    """The rod out over the water, now and then a pull and a long let down."""
    b, w = breathe(x, 3), sin(tau * x)
    pull = path(x, [(0, 0), (0.55, 0), (0.61, 1), (0.66, 0.85), (0.7, 1), (0.86, 0), (1, 0)])
    at = add((0.7, -0.45, -1.05), (0, 0.55 * pull + 0.02 * b, 0.25 * pull))
    return pose(hips=(0.06 * w, -0.12 + 0.015 * b, 0.08 * pull, -5 + 13 * pull, -10, 1.5 * w),
                head=(-6 + 9 * pull, 12 * sin(tau * 2 * x) * (1 - pull), 0),
                right=hand(at, unit((-0.12, 0.12 + 0.75 * pull, -1))),
                rf=(0.65, -0.45, 0, -14, 0), lf=(-0.6, 0.45, 0, 10, 0))


TROWEL = (0, 0, -1.0)
KNEEL = radians(68)


def kneeling(torso, side):
    s = 1 if side == "R" else -1
    cf = limb(torso, side, (s * 0.05, -cos(KNEEL), sin(KNEEL)))
    return move(0, FLOOR - min(p[1] for p in clip6.corners(cf, B.SIZES[side + "L"])), 0) * cf


def garden(x):
    """On his knees: three digs into the bed, a wipe of the brow."""
    b = breathe(x, 3)
    dig = path(x, [(0, 0), (0.08, 1), (0.14, 0.2), (0.22, 1), (0.28, 0.2), (0.36, 1), (0.44, 0), (1, 0)])
    wipe = path(x, [(0, 0), (0.6, 0), (0.7, 1), (0.82, 1), (0.92, 0), (1, 0)])
    hips = (0, -0.83 + 0.012 * b, 0, -30 + 20 * wipe, -6, 0)
    lifted = path(x, [(0, 1), (0.08, 0), (0.14, 0.7), (0.22, 0), (0.28, 0.7), (0.36, 0), (0.46, 1), (1, 1)])
    aim = unit((-0.1, -0.85, -0.55))
    at = sub((0.6, FLOOR, -1.75), mul(aim, -TROWEL[2]))
    down = hand(add(at, (0, 0.6 * lifted, 0.2 * lifted)), aim, (0, 0, -1))
    brow = hand((0.85, 0.35, -0.95), (-0.7, 0.5, -0.4))

    def legs(torso):
        return [kneeling(torso, "R"), kneeling(torso, "L")]

    return pose(hips=hips, head=(-16 + 20 * wipe - 4 * dig, 10 - 14 * wipe, 6 * wipe), right=R.blend(down, brow, wipe),
                left=hand((-0.75, -1.85, -0.95), (0.2, -0.6, -0.8)), legs=legs)


def weave(x):
    """The basket in the left hand, the right goes round its rim with the withy, then holds it up to see."""
    b, w = breathe(x, 2), sin(tau * x)
    see = path(x, [(0, 0), (0.66, 0), (0.76, 1), (0.88, 1), (0.96, 0), (1, 0)])
    a = tau * 6 * x
    left = (-0.6, -0.15 + 0.4 * see, -1.2)
    right = add((0.35, -0.05 + 0.4 * see, -1.3), mul((0.28 * cos(a), 0.2 * sin(a), 0.1 * sin(a)), 1 - see))
    return pose(hips=(0.05 * w, -0.08 + 0.015 * b, 0, -4, 4 * w * see, 1.4 * w), head=(-17 + 14 * see, -8 + 4 * sin(a) * (1 - see), 5 * see),
                left=hand(left), right=hand(right, unit((-0.5, 0, -1))), rf=(0.6, 0.1, 0, -8, 0), lf=(-0.55, -0.12, 0, 8, 0))


def lute(x):
    """Strums on the beat, the left hand walks the neck, the body goes with the tune."""
    beat = sin(tau * 8 * x)
    sway = sin(tau * 2 * x)
    neck = path(x, [(0, 0), (0.22, 0), (0.28, 1), (0.47, 1), (0.53, 0.4), (0.72, 0.4), (0.78, 0), (1, 0)])
    hips = (0.12 * sway, -0.08 - 0.03 * abs(beat), 0, -1, 8 * sway, 3 * sway)

    def right(t):
        return hand(t.point((0.55, -0.45 + 0.17 * beat, -1.0)), t.turn(unit((-0.8, 0.1, -0.6))), t.turn((0, -1, 0)))

    def left(t):
        return hand(t.point((-1.25 + 0.2 * neck, 0.15 - 0.22 * neck, -0.8)), t.turn(unit((-0.3, 0.6, -0.7))), t.turn((0, -1, 0)))

    tap = max(0, sin(tau * 4 * x))
    return pose(hips=hips, head=(-4 + 4 * beat, 10 * sway, 7 * sway), right=right, left=left,
                rf=(0.6, -0.25, 0.14 * tap, -12, 0), lf=(-0.6, 0.15, 0, 8, 0))


DRUM = -0.75  # the skin of the drum, in the space of the root


def on_top(top, at, aim, side):
    """An arm whose lowest corner is at that height, the fist over (x, z)."""
    def make(t):
        p = [at[0], top + 0.5, at[1]]
        for _ in range(8):
            block, _, _ = B.arm(t, side, hand(tuple(p), aim))
            p[1] += top - min(q[1] for q in clip6.corners(block, B.SIZES[side + "A"]))
        return hand(tuple(p), aim)
    return make


def drum(x):
    """A drum hung before him: the hands fall on the skin in turn, twice quickly at the end of the bar."""
    sway = sin(tau * 2 * x)

    def lifted(phase):
        k = (x * 8 + phase) % 1
        return 0.55 * sin(pi * k) ** 2 if k < 0.999 else 0

    roll = path(x, [(0, 0), (0.75, 0), (0.8, 1), (0.95, 1), (1, 0)])
    hr = lifted(0) * (1 - roll) + 0.4 * abs(sin(tau * 16 * x)) * roll
    hl = lifted(0.5) * (1 - roll) + 0.4 * abs(cos(tau * 16 * x)) * roll * abs(sin(tau * 16 * x))
    hips = (0.08 * sway, -0.08 - 0.025 * abs(sin(tau * 8 * x)), 0, -5, 6 * sway, 2 * sway)

    def side(s, name, up):
        def make(t):
            return move(0, up, 0) * on_top(DRUM, (s * 0.75, -1.35), unit((-s * 0.3, -0.2, -1)), name)(t)
        return make

    return pose(hips=hips, head=(-6, 14 * sway, 6 * sway), right=side(1, "R", hr), left=side(-1, "L", hl),
                rf=(0.6, 0.05, 0, -10, 0), lf=(-0.6, -0.05, 0, 10, 0))


def dance(x):
    """Two steps to each side with a turn of the shoulders, the arms up in turn and together."""
    a = tau * 2 * x
    side, bounce = sin(a), abs(sin(tau * 4 * x))
    up_r = max(0, sin(a))
    up_l = max(0, -sin(a))
    both = path(x, [(0, 0), (0.7, 0), (0.8, 1), (0.9, 1), (1, 0)])
    hips = (0.32 * side, -0.22 + 0.18 * bounce, 0, -1, 26 * sin(a - 0.6), 6 * side)

    def arm(name, s, up):
        def make(t):
            low = hand(t.point((s * 2.0, -0.2, -0.6)), t.turn(unit((s, -0.2, -0.6))), t.turn((0, -1, 0)))
            high = hand(t.point((s * 1.75, 1.6, -0.35)), t.turn(unit((s * 0.2, 1, -0.3))), t.turn((0, 0, -1)))
            return R.blend(low, high, min(1, up + both))
        return make

    return pose(hips=hips, head=(3 * bounce, -14 * sin(a - 0.6), -8 * side), right=arm("R", 1, up_r), left=arm("L", -1, up_l),
                rf=(0.6 + 0.25 * up_r, -0.1, 0.35 * up_l * bounce, -14, 0), lf=(-0.6 - 0.25 * up_l, 0.1, 0.35 * up_r * bounce, 14, 0))


def crier(x):
    """Rings the bell, then the other hand to the mouth and the news to both sides."""
    b = breathe(x, 2)
    ring = path(x, [(0, 0), (0.06, 1), (0.34, 1), (0.42, 0), (1, 0)])
    call = path(x, [(0, 0), (0.4, 0), (0.5, 1), (0.9, 1), (1, 0)])
    yaw = path(x, [(0, 0), (0.42, 0), (0.55, 32), (0.66, 30), (0.78, -34), (0.9, -30), (1, 0)])
    shake = sin(tau * 16 * x) * ring
    bell = R.blend(hand((1.45, -0.55, -0.55), (0, 0, -1)), hand((1.55, 1.05 + 0.1 * shake, -0.85), unit((0, 0.35 * shake, -1))), ring)

    def left(t):
        return R.blend(hang(t, "L"), hand(t.point((-0.75, 0.95, -1.0)), t.turn(unit((0.7, 0.4, -0.5))), t.turn((0, -1, 0))), call)

    return pose(hips=(0, -0.06 + 0.02 * b, 0, 2 * call, yaw * 0.5, 0), head=(8 * call, yaw * 0.45, 0), right=bell, left=left,
                rf=(0.7, 0.15, 0, -12, 0), lf=(-0.7, -0.2, 0, 10, 0))


def call(x):
    """A hand by the mouth, the other shows what there is to have."""
    b = breathe(x, 2)
    up = path(x, [(0, 0), (0.12, 1), (0.34, 1), (0.44, 0), (1, 0)])
    show = path(x, [(0, 0), (0.48, 0), (0.6, 1), (0.82, 1), (0.94, 0), (1, 0)])
    yaw = path(x, [(0, 0), (0.12, 26), (0.34, -28), (0.48, 0), (1, 0)])

    def left(t):
        return R.blend(hang(t, "L"), hand(t.point((-0.75, 0.95, -1.0)), t.turn(unit((0.7, 0.4, -0.5))), t.turn((0, -1, 0))), up)

    def right(t):
        return R.blend(hang(t, "R"), hand(t.point((1.7, -0.25 + 0.12 * sin(tau * 6 * x), -1.0)), t.turn(unit((0.4, 0.1, -1))), t.turn((0, -1, 0))), show)

    return pose(hips=(0, -0.05 + 0.02 * b, 0, -2 * show, yaw * 0.4 - 8 * show, 0), head=(7 * up - 5 * show, yaw * 0.5 + 6 * show, 0), right=right, left=left)


def lantern(x):
    """Holds his lantern up to the dark, looks at the flame, lets it down."""
    b, w = breathe(x, 3), sin(tau * x)
    up = path(x, [(0, 0), (0.25, 0), (0.42, 1), (0.66, 1), (0.84, 0), (1, 0)])
    low = hand((1.5, -0.35, -0.95))
    high = hand((1.35, 1.55, -0.9), unit((0, 0.15, -1)))
    swing = 0.06 * sin(tau * 3 * x)
    return pose(hips=(0.05 * w, -0.06 + 0.015 * b, 0, 1.5 * up, -6 * up, 1.4 * w), head=(-5 + 24 * up, -18 * up, 0),
                right=move(swing, 0, 0) * R.blend(low, high, up), rf=(0.6, 0.1, 0, -10, 0), lf=(-0.55, -0.1, 0, 6, 0))


ROCK = (0.25, -1.6, -2.0)  # where the pick goes in: the top of a rock 1.4 high
PICK = (0, -1.09, -1.66)  # its point, in the space of the fist


def mine(x):
    """Up over the shoulder with both hands and down into the rock, twice, and a breath."""
    goal = hand((0, 0, 0), unit((-0.08, -0.45, -0.9)))
    down = goal.at(sub(ROCK, goal.turn(PICK)))
    high = hand((0.95, 1.2, -0.35), unit((0.05, 0.8, 0.6)), (0, 0.4, -1))
    hit = path(x, [(0, 0), (0.22, 1), (0.28, 1), (0.34, 0), (0.56, 1), (0.62, 1), (0.68, 0), (1, 0)])
    k = hit
    for a, z in ((0.28, 0.34), (0.62, 0.68)):
        if a <= x <= z:
            k = 1 - ((x - a) / (z - a)) ** 3
    k = 1 - k
    rest = path(x, [(0, 0), (0.7, 0), (0.78, 1), (0.92, 1), (1, 0)])
    right = R.blend(high, down, k)
    return pose(hips=(0.04, -0.3 - 0.08 * k, -0.05 - 0.1 * k, -6 - 16 * k + 6 * rest, 6 - 10 * k, 0),
                head=(-8 - 14 * k + 8 * rest, 0, 0), right=right, grip=1, grip_at=0.55,
                rf=(0.75, 0.5, 0, -14, 0), lf=(-0.7, -0.55, 0, 8, 0))


def stir(x):
    """A bowl in the crook of the left arm, the ladle going round in it, a taste."""
    b, w = breathe(x, 2), sin(tau * x)
    taste = path(x, [(0, 0), (0.68, 0), (0.76, 1), (0.84, 1), (0.92, 0), (1, 0)])
    a = tau * 6 * x
    round_it = add((0.25, 0.05, -1.15), (0.2 * cos(a), 0, 0.2 * sin(a)))
    right = R.blend(hand(round_it, unit((-0.45, -0.7, -0.55))), hand((0.85, 0.65, -0.9), unit((-0.8, 0.3, -0.3))), taste)
    return pose(hips=(0.05 * w, -0.06 + 0.015 * b, 0, -4 + 3 * taste, 6 * w, 1.6 * w), head=(-18 + 22 * taste, -6 + 2 * sin(a), 4 * taste),
                left=hand((-0.45, -0.55, -1.15), (0.2, 0, -1)), right=right, rf=(0.6, 0.1, 0, -10, 0), lf=(-0.55, -0.1, 0, 6, 0))


# ---------------------------------------------------------------- the small life: once, out of standing and back into it
def once(x, hold=0.22):
    return path(x, [(0, 0), (hold, 1), (1 - hold, 1), (1, 0)])


def from_stand(x, k, hips=(0, 0, 0, 0, 0, 0), head=(0, 0, 0), right=None, left=None):
    base = stand(0)
    h = tuple(a + b * k for a, b in zip(base["hips"], hips))
    torso = R.motion(h)
    out = pose(hips=h, head=tuple(a + (b - a) * k for a, b in zip(base["head"], head)),
               right=lambda t: hang(t, "R", 0, 0.11), left=lambda t: hang(t, "L", 0, 0.11))
    for name, goal in (("right", right), ("left", left)):
        if goal:
            out[name] = R.blend(out[name], goal(torso), k)
    return out


def held(point, aim, push=(0, -1, 0)):
    return lambda t: hand(t.point(point), t.turn(unit(aim)), t.turn(push))


def wave(x, side=1):
    k = once(x, 0.2)
    swing = sin(tau * 3.5 * x) * k
    goal = held((side * (1.9 + 0.4 * swing), 1.5, -0.4), (side * (0.3 + 0.5 * swing), 1, -0.2), (0, 0, -1))
    return from_stand(x, k, hips=(0, 0, 0, 0, -6 * side, -2 * side), head=(5, 0, -5 * side), **{"right" if side > 0 else "left": goal})


def wave_l(x):
    return wave(x, -1)


def bow(x):
    k = once(x, 0.34)
    return from_stand(x, k, hips=(0, -0.05, 0.3, -30, 0, 0), head=(-16, 0, 0),
                      right=held((1.0, -0.9, -0.85), (-0.4, -0.3, -1)), left=held((-1.0, -0.9, -0.85), (0.4, -0.3, -1)))


def stretch(x):
    k = once(x, 0.3)
    more = sin(tau * 2 * x) * k
    return from_stand(x, k, hips=(0, 0.04, -0.05, 9 + 2 * more, 0, 0), head=(20, 0, 0),
                      right=held((1.7 + 0.1 * more, 2.0, 0.25), (0.25, 1, 0.3), (0, 0, -1)),
                      left=held((-1.7 - 0.1 * more, 2.0, 0.25), (-0.25, 1, 0.3), (0, 0, -1)))


def scratch(x):
    k = once(x, 0.2)
    rub = sin(tau * 8 * x) * k
    return from_stand(x, k, hips=(0, 0, 0, -2, 0, 2), head=(-9, -8, -12),
                      right=held((0.95 + 0.12 * rub, 1.75 + 0.06 * rub, -0.45), (-0.8, 0.6, -0.1)))


def sky(x):
    k = once(x, 0.25)
    turn = sin(tau * x) * k
    return from_stand(x, k, hips=(0, 0, 0, 6, 9 * turn, 0), head=(30, 24 * turn, 0),
                      left=held((-1.1, -0.7, 0.55), (0.3, -0.5, 1)))


# ---------------------------------------------------------------- on the way
REACH_Z = 2 * sin(radians(27))
STRIDE = 4 * REACH_Z  # studs the body goes in one cycle


def walking(x, arms=1.0, right=None, left=None, lean_by=-4):
    """The foot on the ground goes back as fast as the body goes on, so it does not slide."""
    def leg_at(p):
        p %= 1
        if p < 0.5:
            return -REACH_Z + 4 * REACH_Z * p, 0.0
        k = (p - 0.5) * 2
        return REACH_Z - 2 * REACH_Z * smooth(k), sin(pi * k)

    r, l = leg_at(x), leg_at(x + 0.5)
    stance = r if x % 1 < 0.5 else l
    a = asin(stance[0] / 2)
    drop = min(0, (FLOOR - 0.08 + 2 * cos(a) + 0.5 * abs(sin(a))) - (-1))
    twist = -5 * r[0] / REACH_Z
    hips = (0.03 * sin(tau * x), drop, 0, lean_by, twist * arms, 1.5 * sin(tau * x))

    def legs(torso):
        flat = R.motion((hips[0], hips[1], 0, 0, twist * 0.4, 0))
        out = []
        for side, (z, lift) in (("R", r), ("L", l)):
            a = asin(z / 2)
            out.append(limb(flat, side, (0, -cos(a), sin(a)), -0.32 * lift))
        return out

    swing = r[0] / REACH_Z * 0.42 * arms
    return pose(hips=hips, head=(-lean_by * 0.6, -twist * 0.7, 0), legs=legs,
                right=right or (lambda t: hang(t, "R", swing)), left=left or (lambda t: hang(t, "L", -swing)))


def walk(x):
    return walking(x)


def walk_carry(x):
    bob = (0, 0.05 * sin(2 * tau * x), 0)
    return walking(x, 0.4, hand(add(CARRY[0], bob)), hand(add(CARRY[1], bob)), 3)


def walk_hold(x):
    """With a lantern held out in front."""
    bob = (0, 0.05 * sin(2 * tau * x), 0)
    return walking(x, 0.7, hand(add((1.5, -0.3, -0.95), bob)))


def walk_pole(x):
    bob = (0, 0.06 * sin(2 * tau * x), 0)
    return walking(x, 0.8, hand(add((GUARD_FIST[0], -0.3, -0.35), bob), (0, 1, 0), (0, 0, -1)))


CLIPS = {"stand": (8.4, stand), "look": (7.6, look), "talk_a": (4.2, talk_a), "talk_b": (4.8, talk_b), "smith": (3.4, smith),
         "sweep": (2.4, sweep), "lean": (8.0, lean), "carry": (6.0, carry), "sit": (9.0, sit), "guard": (10.0, guard),
         "read": (8.0, read), "drink": (6.5, drink), "walk": (1.0, walk), "walk_carry": (1.0, walk_carry),
         "walk_pole": (1.0, walk_pole), "walk_hold": (1.0, walk_hold), "fish": (10.0, fish), "garden": (7.0, garden),
         "weave": (8.0, weave), "lute": (6.4, lute), "drum": (4.8, drum), "dance": (4.8, dance), "crier": (8.0, crier),
         "call": (6.0, call), "lantern": (9.0, lantern), "mine": (4.4, mine), "stir": (7.2, stir)}
ONCE = {"wave": (2.4, wave), "wave_l": (2.4, wave_l), "bow": (2.6, bow), "stretch": (3.2, stretch), "scratch": (2.6, scratch),
        "sky": (4.2, sky)}


def made(name):
    seconds, fn = CLIPS.get(name) or ONCE[name]
    c = Loop("npc_" + name, seconds, fn)
    c.loop = name in CLIPS
    return c


# ---------------------------------------------------------------- what they hold and what stands in the lab
WOOD, DARKWOOD, IRON, STEEL, BRASS, STRAW, PAPER, LEATHER, STONE, CLOTH = (
    (132, 96, 62), (88, 64, 44), (64, 62, 66), (180, 182, 190), (190, 146, 74), (196, 160, 96), (236, 228, 208),
    (96, 62, 46), (134, 128, 118), (122, 40, 36))


def part(size, at, colour, turn=(0, 0, 0), shape=None):
    return {"size": size, "at": at, "colour": colour, "turn": turn, "shape": shape}


# in the space of the fist that holds it: -z is where it points, y is up when it points forward. A dict is a piece of
# the outfit kit: anchor (in its rest space) goes to `at`, turned and scaled. A list is made of plain parts
RHAND, LHAND = (1.472, 2.327, 0), (-1.472, 2.327, 0)


def kit(piece, anchor=RHAND, turn=(0, 0, 0), at=(0, 0, 0), scale=1, on="RightGrip"):
    return {"kit": piece, "anchor": anchor, "turn": turn, "at": at, "scale": scale, "on": on}


TOOLS = {
    "hammer": kit("SmithHammer", turn=(-90, 0, 0), scale=1.1),
    "broom": kit("Broom", turn=(90, 0, 0), scale=1.2),
    "pickaxe": kit("Pickaxe", turn=(-90, 0, 0)),
    "rod": kit("Rod", turn=(-90, 0, 0)),
    "ladle": kit("Ladle", turn=(-90, 0, 0)),
    "handbell": kit("Handbell"),
    "lantern": kit("Lantern", anchor=LHAND),
    "basket": kit("Basket", anchor=LHAND, at=(0, 0.55, -0.1), scale=0.8, on="LeftGrip"),
    "crate": kit("Crate", anchor=(1.2, 4.692, 0.05), at=(-1.25, 0.2, -0.05), scale=1.13),
    "book": [part((1.5, 0.12, 0.95), (-0.95, 0.3, -0.12), LEATHER, (38, 0, 0)),
             part((1.34, 0.1, 0.82), (-0.95, 0.38, -0.16), PAPER, (38, 0, 0))],
    "mug": [part((0.62, 0.46, 0.46), (0, 0.02, -0.55), BRASS, (0, 0, 90), "Cylinder"), part((0.14, 0.3, 0.3), (0, 0.02, -0.25), LEATHER)],
    "trowel": [part((0.16, 0.16, 0.5), (0, 0, -0.1), DARKWOOD), part((0.42, 0.08, 0.66), (0, 0, -0.67), IRON)],
}
# these hang on the body and not on a hand: in the space of the UpperTorso
WORN = {
    "drum": [part((0.75, 1.7, 1.7), (0, DRUM - 0.2 - 0.375, -1.35), WOOD, (0, 0, 90), "Cylinder"),
             part((0.08, 1.56, 1.56), (0, DRUM - 0.2 - 0.04, -1.35), PAPER, (0, 0, 90), "Cylinder"),
             part((0.14, 1.78, 1.78), (0, DRUM - 0.2 - 0.14, -1.35), CLOTH, (0, 0, 90), "Cylinder")],
    "bowl": [],
}
TOOLS["bowl"] = [part((0.42, 0.95, 0.95), (0, 0.12, -0.3), DARKWOOD, (0, 0, 90), "Cylinder"),
                 part((0.06, 0.8, 0.8), (0, 0.34, -0.3), STRAW, (0, 0, 90), "Cylinder")]
del WORN["bowl"]
# in the space of the root of whoever uses it: the floor is -3
PROPS = {
    "anvil": [part((1.1, 1.2, 0.9), (ANVIL[0], -2.4, ANVIL[2]), DARKWOOD), part((0.6, 0.45, 0.6), (ANVIL[0], -1.57, ANVIL[2]), IRON),
              part((1.7, 0.45, 0.75), (ANVIL[0], ANVIL[1] - 0.225, ANVIL[2]), IRON)],
    "counter": [part((4.2, 0.2, 1.5), (0, lean_parts() - 0.1, -1.75), DARKWOOD),
                part((3.8, lean_parts() - 0.2 - FLOOR, 1.1), (0, (FLOOR + lean_parts() - 0.2) / 2, -1.85), WOOD)],
    "rock": [part((1.5, 1.0, 1.3), (ROCK[0], FLOOR + 0.5, ROCK[2]), STONE), part((0.8, 0.4, 0.8), (ROCK[0], ROCK[1] - 0.2, ROCK[2]), STONE)],
    "bench": [part((2.8, 0.25, 1.5), (0, SEAT - 0.125, -0.35), WOOD), part((0.25, SEAT - 0.25 - FLOOR, 1.3), (-1.2, (FLOOR + SEAT - 0.25) / 2, -0.35), DARKWOOD),
              part((0.25, SEAT - 0.25 - FLOOR, 1.3), (1.2, (FLOOR + SEAT - 0.25) / 2, -0.35), DARKWOOD),
              part((2.8, 1.5, 0.25), (0, SEAT + 0.75, 0.75), WOOD)],
}
HOLDS = {"smith": "hammer", "sweep": "broom", "carry": "crate", "walk_carry": "crate", "read": "book", "drink": "mug",
         "fish": "rod", "garden": "trowel", "weave": "basket", "crier": "handbell", "lantern": "lantern",
         "walk_hold": "lantern", "mine": "pickaxe", "stir": "ladle"}
ALSO = {"stir": "bowl"}  # in the other hand
BY = {"smith": "anvil", "lean": "counter", "sit": "bench", "mine": "rock"}


# ---------------------------------------------------------------- pictures, checks, export
def part_cf(p):
    return move(*p["at"]) * R.euler(p["turn"])


def check(names):
    for name in names:
        c = made(name)
        frames = c.frames()
        worst = {k: max((m[k], f) for f, m in enumerate(c.misses)) for k in c.misses[0]}
        low = min((clip6.low(p), f) for f, p in enumerate(frames))
        print(f"{name:11} low {low[0]:.2f} f{low[1]}  " + "  ".join(f"{k} {v:.2f} f{f}" for k, (v, f) in worst.items() if v > 0.04))


def num(v):
    return f"{round(v, 3):g}"


def parts_lua(parts):
    if isinstance(parts, dict):
        row = f"kit = \"{parts['kit']}\", on = \"{parts['on']}\", scale = {num(parts['scale'])}"
        for key in ("anchor", "at", "turn"):
            row += f", {key} = {{ {', '.join(map(num, parts[key]))} }}"
        return [f"\t\t\t{{ {row} }},"]
    out = []
    for p in parts:
        row = f"size = {{ {', '.join(map(num, p['size']))} }}, at = {{ {', '.join(map(num, p['at']))} }}"
        if any(p["turn"]):
            row += f", turn = {{ {', '.join(map(num, p['turn']))} }}"
        row += f", colour = {{ {', '.join(map(str, p['colour']))} }}"
        if p["shape"]:
            row += f", shape = \"{p['shape']}\""
        out.append(f"\t\t\t{{ {row} }},")
    return out


def export():
    head = ["--!strict", "-- generated by art/combat/r6/npc6.py, never edited by hand: the looped clips of the six block people",
            "return {"]
    # a script may not be longer than 200000 characters
    first = ["stand", "look", "talk_a", "talk_b", "smith", "sweep", "lean", "carry", "sit", "guard", "read", "drink", "walk",
             "walk_carry", "walk_pole", "walk_hold"]
    files = {"Clips6Npc": first, "Clips6NpcWork": [n for n in CLIPS if n not in first], "Clips6NpcLife": list(ONCE)}
    for file, names in files.items():
        text = "\n".join(head + [lua("npc_" + n, pack(made(n))) for n in names] + ["} :: { [string]: any }", ""])
        assert len(text) < 195000, (file, len(text))
        with open(os.path.join(SHARED, file + ".luau"), "w", newline="\n") as f:
            f.write(text)
        print(file, len(text), "characters")
    out = ["--!strict", "-- generated by art/combat/r6/npc6.py, never edited by hand. tools: boxes in the space of the fist that holds them.",
           "-- props: what a clip touches in the lab, in the space of the root of whoever uses it (the floor is y -3)",
           "-- a row is a plain part, or a piece of the outfit kit (kit, on, anchor, at, turn, scale)", "export type Piece = any", "",
           "return {"]
    for key, table in (("tools", TOOLS), ("worn", WORN), ("props", PROPS)):
        out.append(f"\t{key} = {{")
        for name, parts in table.items():
            out += [f"\t\t{name} = {{"] + parts_lua(parts) + ["\t\t},"]
        out.append("\t} :: { [string]: { Piece } },")
    out += [f"\t-- studs the body goes in one cycle of a walk", f"\tstride = {num(STRIDE)},",
            f"\t-- where the clips touch something, in the space of the root",
            f"\tanvil = {{ {', '.join(map(num, ANVIL))} }},", f"\thammerFace = {{ {', '.join(map(num, HEAD_FACE))} }},",
            f"\tcounter = {num(lean_parts())},", f"\tseat = {num(SEAT)},",
            f"\trock = {{ {', '.join(map(num, ROCK))} }},", f"\tpick = {{ {', '.join(map(num, PICK))} }},",
            f"\tdrum = {num(DRUM)},", f"\ttrowel = {{ {', '.join(map(num, TROWEL))} }},", f"\tmouth = {{ {', '.join(map(num, MOUTH))} }},",
            f"\tlip = {{ {', '.join(map(num, LIP))} }},", f"\tbroom = {{ {', '.join(map(num, BROOM))} }},", f"\tspearButt = {num(SPEAR[0])},", "}", ""]
    with open(os.path.join(SHARED, "NpcTools.luau"), "w", newline="\n") as f:
        f.write("\n".join(out))


def main(args):
    names = args[args.index("--only") + 1].split(",") if "--only" in args else [*CLIPS, *ONCE]
    if "--check" in args:
        check(names)
    if "--export" in args:
        export()


if __name__ == "__main__":
    main(sys.argv[1:])
