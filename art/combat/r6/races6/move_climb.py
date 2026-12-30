"""Parkour of the six block body: every clip that src/client/Traversal.luau plays.

Lengths, contacts and the way of the root are those of the old clips (../../movement.py), because the game moves the root
by them. Places on a wall are written where they are in the world and put into the space of the root frame by frame, so a
hand or a sole that holds on does not slide.

    python3 move_climb.py mantle [--frames 0,4,8] [--views side,game] [--px 230] [--out FILE]     a sheet with the wall in it
"""
import os
import sys
from math import cos, pi, radians, sin, sqrt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import body6 as B
import clip as C
import clip6
import movement as OLD
import rigmath as R
from clip6 import Six, fist
from rigmath import CF, add, mul, sub, unit

ACROSS, DOWN = (1, 0, 0), (0, -1, 0)
LIP, WALL = OLD.LIP, -OLD.WALL
LEGS = {"right": "rl", "left": "ll"}
HOME = {
    "hips": (0, -0.35, 0, -6, -8, 0), "head": (0, 0, 0), "right": fist("right", (0.28, -1, -0.1), DOWN), "left": fist("left", (-0.28, -1, -0.15), DOWN),
    "right_foot": (0.7, 0.55, 0, -14), "left_foot": (-0.6, -0.65, 0, 6)}


# the shared exporter always writes what is in the right fist. Here that is nothing, except in a roll
def _bare(clip, pack=clip6.pack):
    raw = pack(clip)
    if getattr(clip, "bare", False):
        for name in ("RW", "LW"):
            raw["tracks"].pop(name, None)
            raw["hold"].pop(name, None)
    return raw


for _name in ("__main__", "moves6"):
    if hasattr(sys.modules.get(_name), "pack"):
        sys.modules[_name].pack = _bare


class Climb(Six):
    def __init__(self, name, old, weapon=None):
        super().__init__("move_" + name, weapon, old.length, HOME, loop=old.loop)
        self.bare, self.blocks = weapon is None, []
        self.go = [C._sample(old.travel, f) if old.travel else (0, 0, 0, 0) for f in range(old.length + 1)]
        for mark, f in old.marks.items():
            self.mark(mark, f)

    def seen(self, f, p):
        """A point of the world as the root sees it at frame f."""
        x, y, z, yaw = self.go[f]
        return (CF((x, y, z)) * R.ry(radians(yaw))).inv().point(p)

    def body(self, f, hips, rl=None, ll=None, ease=None, head=None, **more):
        """hips and both legs at once. A leg is the way it points as the root sees it (three numbers, a fourth is how long)."""
        out = dict(more, hips=hips)
        if head:
            out["head"] = head
        for side, way in (("right", rl), ("left", ll)):
            if way:
                out[side + "_foot"] = kick(side, hips, way[:3], way[3] if len(way) > 3 else 2.0)
        return self.key(f, ease, **out)

    def grab(self, side, first, last, at):
        """The fist stays on a place of the world, at(frame) or one point."""
        for f in range(first, last + 1):
            p = self.seen(f, at(f) if callable(at) else at)
            self.key(f, "inout" if f == first else "linear", path="root", **{side: (p, ACROSS, DOWN, "root")})
        return self

    def step(self, side, first, last, p, turn=0, ease="in"):
        """The sole stays on a place of the world."""
        for f in range(first, last + 1):
            x, y, z = self.seen(f, p)
            self.key(f, ease if f == first else "linear", **{side + "_foot": (x, z, y + 3, turn)})
        return self


def kick(side, hips, way, long=2.0):
    s = 0.5 if side == "right" else -0.5
    joint = R.motion(hips).point((s, B.HIP, 0))
    way = unit(way)
    # the solver lifts a tilted sole so that its edge does not go into the floor, here that would bend the way
    up = max(0, 0.5 * sqrt(max(0, 1 - way[1] ** 2)) - B.SINK)
    x, y, z = sub(add(joint, mul(way, long)), (0, up, 0))
    return (x, z, y + 3, 0)


def arms(right, left, slide=0.15):
    """Free arms, the way each points on a body that stands straight."""
    return dict(right=fist("right", right, ACROSS if abs(unit(right)[0]) < 0.8 else DOWN, slide=slide),
                left=fist("left", left, ACROSS if abs(unit(left)[0]) < 0.8 else DOWN, slide=slide))


# ---------------------------------------------------------------- a ledge
# a fist on the lip: half of the block is over the edge. Both a little wider apart than the old palms, the shoulders are wide
def on_lip(side, lip=(0, LIP, WALL), over=0.05, up=0.12, wide=0.95):
    return (wide if side == "right" else -wide, lip[1] + up, lip[2] - over)


HANG = (0, 0.12, 0.3, -7, 3, 0)
SOLE = (0.5, -2.2, WALL + 0.35)             # the right sole against the wall, the left leg is free
LOOSE = (-0.1, -1, 0.12)


def crouched():
    return dict(hips=(0, -0.82, 0.1, -20, -12, 0), head=(6, 6, 0), **arms((0.55, -0.75, 0.4), (-0.5, -0.8, -0.45)))


CROUCH_FEET = ((0.7, 0.62, 0, -16), (-0.62, -0.72, 0, 6))


def hang_in():
    """f0 stretched out for it   f6 the hands have it and the legs fly on under him   f9 a sole smacks against the wall   f13 hangs"""
    c = Climb("hang_in", OLD.hang_in("base"))
    lip = (0, LIP + 1.1, WALL - 0.8)
    c.blocks = [((0, lip[1] - 2.5, lip[2] - 1.5), (5, 5, 3))]
    c.body(0, (0, 0.05, 0, -14, 8, 0), (0.1, -1, 0.75), (-0.1, -1, 0.25), head=(18, 0, 0), **arms((0.05, 0.9, -0.5), (-0.05, 1, -0.35), 0.3))
    c.body(4, (0, 0.15, 0.05, -6, 6, 0), (0.05, -1, 0.5), (-0.1, -1, 0.35), head=(22, 0, 0))
    c.body(6, (0, 0.2, 0.15, 2, 5, 2), (0.05, -1, -0.4), (-0.1, -1, -0.15), head=(20, 0, 0))
    c.body(9, (0, 0.14, 0.28, 2, 3, 2), None, (-0.15, -1, -0.55), head=(14, 0, 0))
    c.step("right", 9, 13, (0.5, lip[1] - LIP + SOLE[1], lip[2] + 0.3), ease="in")
    c.body(13, HANG, None, LOOSE, "inout", head=(20, 0, 0))
    for side in C.HANDS:
        c.grab(side, 6, 13, on_lip(side, lip))
    return c


def hang_idle():
    """His weight goes from arm to arm, the free leg swings after it, he looks along the edge."""
    c = Climb("hang_idle", OLD.hang_idle("base"))
    c.blocks = [((0, LIP - 2.5, WALL - 1.5), (5, 5, 3))]
    n = c.length
    for f in range(0, n + 1, 4):
        a = 2 * pi * f / n
        x, y, z, pitch, yaw, roll = HANG
        hips = (x + 0.16 * sin(a), y - 0.05 + 0.05 * cos(2 * a), z, pitch + 1.5 * sin(2 * a), yaw + 4 * sin(a - 0.3), roll - 4.5 * sin(a))
        lag = sin(a - 0.9)
        c.body(f, hips, None, (-0.1 + 0.16 * lag, -1, 0.12 + 0.2 * sin(a - 1.4)), "linear" if f else None,
               head=(20 + 3 * sin(2 * a - 1), 14 * sin(a - 0.8), 0))
    for f in range(0, n + 1, 4):
        for side in C.HANDS:
            c.grab(side, f, f, on_lip(side))
        c.step("right", f, f, SOLE, ease="linear")
    return c


def mantle(kind="base"):
    """f0 hangs   f2 sinks   f4 pulls, chest to the edge   f8 the shoulders are over it   f11 pushes himself up on straight arms
    while the left leg swings over   f15 it stands   f18 the right one comes through   f21 crouched on top"""
    c = Climb("mantle" + ("" if kind == "base" else "_" + kind), OLD.mantle(kind))
    n, late = c.length, max(0, c.length - 21)
    c.blocks = [((0, LIP - 2.5, WALL - 2), (5, 5, 4))]
    c.body(0, HANG, None, LOOSE, head=(20, 0, 0))
    c.body(2, (0, -0.05, 0.38, -2, 2, 0), None, (-0.1, -1, -0.15), head=(24, 0, 0))
    c.body(5, (0, 0.42, 0.42, -14, 0, 0), None, (-0.12, -1, 0.3), head=(18, 0, 0))
    c.step("right", 0, 5, SOLE)
    c.body(8, (0.05, 0.3, 0.3, -34, -4, -4), (0.1, -1, 0.35), (-0.45, -1, 0.25), head=(24, 0, 0))
    c.body(10, (0.18, 0.1, 0.3, -42, -10, -14), (0.12, -1, 0.75), (-1, -0.55, -0.25), head=(28, 4, 0))
    c.body(12, (0.2, 0.1, 0.25, -36, -16, -16), (0.15, -0.8, 1), (-0.75, -0.3, -1), head=(22, 8, 0))
    left, right = (-0.62, LIP, c.go[n][2] - 0.72), (0.7, LIP, c.go[n][2] + 0.62)
    c.step("left", 15, n, left, 6)
    c.key(15, hips=(0.05, -0.4, 0.0, -34, -18, -4), head=(16, 8, 0))
    c.key(16, right_foot=(0.72, 1.0, max(0.5, LIP - c.go[16][1] + 3.55), -10))
    c.step("right", 18, n, right, -16, "inout")
    end = crouched()
    if late:
        # the weight on his back arrives last
        c.key(20, "out", hips=(0, -0.98, 0.05, -32, -14, 0), head=(14, 6, 0))
    else:
        c.key(18, hips=(0, -0.85, 0.02, -30, -15, 0), head=(12, 6, 0))
    c.key(n, "inout", hips=end["hips"], head=end["head"])
    for side in C.HANDS:
        # from the fingers over the edge to the whole fist on top of it
        def place(f, side=side):
            k = min(1, max(0, (f - 4) / 5))
            k = k * k * (3 - 2 * k)
            return on_lip(side, over=0.05 + 0.4 * k, up=0.12 + 0.1 * k, wide=0.95 + 0.25 * k)
        c.grab(side, 0, 11, place)
    c.key(15, "out", **arms((0.75, -0.45, 0.6), (-0.95, -0.1, 0.5), 0.2))
    c.key(n, "inout", right=end["right"], left=end["left"])
    return c


def mantle_light():
    return mantle("light")


def mantle_heavy():
    return mantle("heavy")


def push_off():
    """f0 hangs   f4 coiled, both soles against the wall   f7 the legs are straight and he is gone, arms thrown over his head
    f8 to f17 the root whips round, one knee high   f22 falls, looking away from the wall"""
    c = Climb("push_off", OLD.push_off("base"))
    c.blocks = [((0, LIP - 2.5, WALL - 1.5), (5, 5, 3))]
    c.body(0, HANG, None, LOOSE, head=(20, 0, 0))
    c.step("right", 0, 2, SOLE)
    for side, s in (("right", 1), ("left", -1)):
        c.step(side, 3, 6, (0.5 * s, -1.2, WALL + 0.12))
        c.grab(side, 0, 4, on_lip(side))
    c.key(4, hips=(0, 0.05, 0.1, -16, 2, 0), head=(20, 4, 0))
    c.key(6, "in", hips=(0, 0.1, 0.75, 14, 8, 2), head=(16, 14, 0))
    c.body(8, (0, 0.12, 0.35, 22, 18, 10), (0.15, -0.9, -0.75), (-0.1, -0.75, -0.9), "out", head=(14, 22, 0))
    c.key(8, "out", **arms((0.7, 0.8, 0.35), (-0.75, 0.75, 0.2), 0.35))
    c.body(13, (0, 0.15, 0.1, -6, 26, 18), (0.35, -0.45, -0.9), (-0.25, -0.9, 0.45), head=(4, 22, 0))
    c.key(13, **arms((0.95, 0.15, 0.4), (0.15, -0.2, -1), 0.2))
    c.body(17, (0, 0.1, 0, -12, 12, 6), (0.25, -0.8, -0.6), (-0.25, -0.9, 0.5), head=(-4, 6, 0))
    c.body(22, (0, 0, 0, -12, 0, 0), (0.18, -1, -0.32), (-0.2, -1, 0.42), "inout", head=(-6, 0, 0))
    c.key(22, "inout", **arms((0.9, 0.45, 0.15), (-0.9, 0.45, 0.05), 0.2))
    return c


def wall_up():
    """Three steps straight up. A knee drives, the sole hits the wall, the leg pushes long; the arm across from it reaches.
    f3 right   f10 left   f17 right   f24 out of strength, both hands go for an edge"""
    c = Climb("wall_up", OLD.wall_up("base"))
    z = -1.3
    c.blocks = [((0, 2, z - 1), (5, 14, 2))]
    c.body(0, (0, -0.15, 0.15, -10, -12, 0), (0.05, -0.35, -1, 1.5), (-0.1, -1, 0.65), head=(18, 6, 0),
           **arms((0.3, -0.8, 0.75), (-0.1, 0.8, -0.7), 0.25))
    for side, s, f in (("right", 1, 3), ("left", -1, 10), ("right", 1, 17)):
        c.step(side, f, f + 3, (0.48 * s, c.go[f][1] - 0.85, z + 0.05))
        # caught by the foot, then thrown up by it
        c.key(f, "inout", hips=(0.06 * s, -0.12, 0.2, 2, 13 * s, 3 * s), head=(20, -9 * s, 0))
        c.body(f + 4, (0.1 * s, 0.2, 0.05, -9, 5 * s, -5 * s), (0.1 * s, -1, 0.42) if s > 0 else None,
               (0.1 * s, -1, 0.42) if s < 0 else None, head=(24, -3 * s, 0))
        near, far = ("right", "left") if s > 0 else ("left", "right")
        up, low = (-0.12 * s, 1, -0.42), (0.45 * s, -0.85, 0.5)
        if f < 17:
            c.key(f + 1, "out", **{far: fist(far, up, ACROSS, slide=0.45), near: fist(near, low, ACROSS, slide=0.1)})
    c.body(7, (0.05, 0.12, 0.08, -8, -2, -2), None, (-0.05, -0.35, -1, 1.45), head=(24, 0, 0))
    c.body(14, (-0.05, 0.12, 0.08, -8, 2, 2), (0.05, -0.35, -1, 1.45), None, head=(24, 0, 0))
    c.body(24, (0, 0.15, 0.1, -5, 3, 0), (0.08, -1, 0.3), (-0.05, -0.9, -0.35, 1.8), "out", head=(22, 0, 0),
           **arms((-0.12, 1, -0.4), (0.12, 1, -0.42), 0.45))
    return c


# ---------------------------------------------------------------- a low wall
def vault(side):
    """f0 the last push   f5 one fist on the wall, the body lies over that arm   f7 both legs whip past beside it, the fist lets go
    f13 the inside foot is down, the leg gives   f15 runs. Written for the left hand, the other one is its mirror"""
    old = OLD.vault("base", side)
    c = Climb("vault_" + side, old)
    lip = add(c.go[5][:3], (0, LIP - 3.864, -0.85))
    c.blocks = [((0, lip[1] - 1.3, lip[2] - 0.6), (6, 2.6, 1.2))]
    s = 1 if side == "l" else -1
    hand, free = ("left", "right") if s > 0 else ("right", "left")
    near, far = hand, free

    def w(x, y, z, *long):
        return (x * s, y, z, *long)

    def pose(f, hips, a, b, ease=None, head=None):
        x, y, z, pitch, yaw, roll = hips
        c.body(f, (x * s, y, z, pitch, yaw * s, roll * s), ease=ease, head=head and (head[0], head[1] * s, head[2] * s),
               **{LEGS[near]: w(*a), LEGS[far]: w(*b)})

    def arm(f, name, way, ease=None, slide=0.2):
        c.key(f, ease, **{name: fist(name, w(*way), ACROSS if abs(way[0]) < 0.8 else DOWN, slide=slide)})
    pose(0, (0, -0.3, 0, -26, 10, 0), (-0.1, -0.85, -0.75), (0.1, -0.8, 0.8), head=(14, 0, 0))
    pose(3, (0.1, 0.1, 0.05, -28, 6, 20), (0.55, -0.85, 0.5), (0.8, -0.6, 0.7), head=(14, 0, -8))
    pose(5, (0.3, 0.3, 0.05, -18, -2, 40), (1, -0.35, 0.3), (1, 0.05, 0.25), head=(10, 0, -18))
    pose(7, (0.45, 0.42, 0.0, 0, -12, 46), (0.9, -0.25, -0.65), (0.95, 0.12, -0.5), head=(4, 6, -24))
    pose(9, (0.35, 0.3, 0, 2, -14, 30), (0.45, -0.45, -1), (0.6, -0.2, -0.9), head=(2, 8, -14))
    pose(11, (0.15, 0.05, 0, -8, -10, 12), (-0.02, -0.85, -0.7), (0.3, -0.7, -0.6), head=(4, 4, -4))
    # the foot that carries him stands, the other one runs on
    foot = (-0.36 * s, -3, c.go[13][2] - 0.8)
    c.step(near, 13, 15, foot, ease="in")
    c.key(13, hips=(0, -0.38, 0, -20, -6 * s, 0), head=(8, 0, 0))
    c.key(15, "inout", hips=(0, -0.5, 0, -26, 4 * s, 0), head=(14, 0, 0))
    c.key(13, **{far + "_foot": (0.36 * s, 0.3, 0.5, 0)})
    c.key(15, **{far + "_foot": (0.36 * s, 0.9, 0.7, 0)})
    # reaches ahead, stays, is left behind
    arm(0, hand, (-0.2, -0.35, -0.95), slide=0.1)
    c.grab(hand, 5, 7, (-1.35 * s, lip[1] + 0.2, lip[2] - 0.35))
    arm(10, hand, (-0.8, -0.45, 0.65), "out", 0.3)
    arm(15, hand, (-0.3, -0.75, 0.6), "inout")
    arm(0, free, (0.3, -0.7, 0.65))
    arm(5, free, (0.95, 0.35, 0.25), slide=0.4)
    arm(8, free, (0.9, 0.5, -0.1), slide=0.4)
    arm(12, free, (0.9, 0.1, -0.2), slide=0.2)
    arm(15, free, (0.15, -0.6, -0.8), "inout")
    return c


def vault_l():
    return vault("l")


def vault_r():
    return vault("r")


# ---------------------------------------------------------------- flights between markers
TOUCH = dict(hips=(0, -0.25, 0.1, -4, -10, 0), head=(-8, 0, 0), right_foot=(0.55, -0.45, 0, -8), left_foot=(-0.55, 0.4, 0, 10))


def hop(name="hop", s=1):
    """f0 leaves   f5 long line, one knee leads   f13 gathered at the top, both legs up under him   f21 the legs reach for the spot"""
    c = Climb(name, OLD.hop("base"))
    lead, back = ("left", "right") if s > 0 else ("right", "left")

    def pose(f, hips, a, b, right, left, ease=None, head=None, slide=0.2):
        x, y, z, pitch, yaw, roll = hips
        c.body(f, (x * s, y, z, pitch, yaw * s, roll * s), ease=ease, head=head,
               **{LEGS[lead]: (a[0] * s, *a[1:]), LEGS[back]: (b[0] * s, *b[1:])})
        right, left = (right[0] * s, *right[1:]), (left[0] * s, *left[1:])
        c.key(f, ease, **{back: fist(back, right, ACROSS if abs(right[0]) < 0.8 else DOWN, slide=slide),
                          lead: fist(lead, left, ACROSS if abs(left[0]) < 0.8 else DOWN, slide=slide)})
    pose(0, (0, -0.35, 0, -24, -10, 0), (-0.05, -0.8, -0.7), (0.1, -0.85, 0.6), (0.3, -0.7, -0.7), (-0.35, -0.7, 0.75), head=(14, 0, 0))
    pose(5, (0, 0.12, 0, -16, -14, 2), (-0.1, -0.5, -1), (0.1, -0.8, 0.95), (0.35, 0.85, -0.5), (-0.6, -0.4, 0.75), "out", (12, 6, 0), 0.4)
    pose(13, (0, 0.2, 0.1, -26, 4, -4), (-0.3, -0.35, -1, 1.45), (0.3, -0.5, -0.9, 1.4), (0.95, 0.5, 0.1), (-0.95, 0.45, 0.1), head=(12, 0, 0))
    pose(21, (0, 0.05, 0.1, 6, -6, 0), (-0.18, -1, -0.25), (0.15, -0.85, -0.6), (0.65, 1, 0.1), (-0.65, 1, 0.0), head=(-14, 0, 0), slide=0.35)
    end = land_pose(s)
    c.key(27, "in", right_foot=end["right_foot"], left_foot=end["left_foot"])
    c.key(27, "inout", hips=end["hips"], head=end["head"], right=end["right"], left=end["left"])
    return c


def land_pose(s=1):
    out = {**TOUCH, **arms((0.9, 0.6, 0.2), (-0.9, 0.6, 0.0), 0.3)}
    return out if s > 0 else {**out, "hips": (*TOUCH["hips"][:4], -4, 0)}


def hop_l():
    return hop("hop_l", -1)


def hop_far():
    """The long one: he lies in the air with the arms swept back, then the legs shoot through under him."""
    c = Climb("hop_far", OLD.hop("base"))
    c.body(0, (0, -0.4, 0, -32, -6, 0), (0.08, -0.8, 0.65), (-0.05, -0.8, -0.7), head=(20, 0, 0), **arms((0.35, -0.7, 0.75), (-0.35, -0.7, 0.75)))
    c.body(4, (0, 0.15, -0.1, -48, 0, 0), (0.1, -0.75, 0.95), (-0.12, -0.7, 0.75), "out", head=(34, 0, 0), **arms((0.1, 0.75, -0.8), (-0.1, 0.75, -0.8), 0.45))
    c.body(10, (0, 0.3, -0.1, -62, 0, 2), (0.22, -0.4, 1), (-0.2, -0.5, 0.95), head=(44, 0, 0), **arms((0.75, -0.55, 0.55), (-0.75, -0.55, 0.55), 0.35))
    c.body(17, (0, 0.2, 0.15, -30, 4, 0), (0.2, -0.75, -0.75, 1.5), (-0.2, -0.65, -0.85, 1.45), head=(20, 0, 0), **arms((0.95, 0.1, 0.45), (-0.95, 0.1, 0.45), 0.25))
    c.body(22, (0, 0.05, 0.2, 10, -6, 0), (0.15, -0.8, -0.75), (-0.18, -0.95, -0.5), head=(-14, 0, 0), **arms((0.6, 1, -0.25), (-0.6, 1, -0.25), 0.35))
    end = land_pose()
    c.key(27, "in", right_foot=end["right_foot"], left_foot=end["left_foot"])
    c.key(27, "inout", hips=end["hips"], head=end["head"], right=end["right"], left=end["left"])
    return c


def hop_land():
    """f0 the feet are there   f4 everything folds over them, the arms come down with it   f7 free   f13 up again, a little too far"""
    c = Climb("hop_land", OLD.hop_land("base"))
    c.key(0, **land_pose())
    c.key(4, "out", hips=(0, -1.0, 0.2, -38, -14, 0), head=(18, 6, 0), **arms((0.6, -0.75, 0.55), (-0.45, -0.85, -0.5), 0.25))
    c.key(7, "linear", hips=(0, -0.97, 0.2, -35, -14, 0), head=(16, 6, 0), **arms((0.62, -0.75, 0.6), (-0.47, -0.85, -0.45), 0.2))
    c.key(15, "inout", hips=(0, -0.3, 0.02, -4, -10, 0), head=(-2, 2, 0), **arms((0.5, -0.9, -0.1), (-0.45, -0.9, 0.05)))
    c.key(26, "inout", hips=HOME["hips"], head=(0, 0, 0), right=HOME["right"], left=HOME["left"])
    c.key(7, right_foot=TOUCH["right_foot"], left_foot=TOUCH["left_foot"])
    return c


def crouch_up(kind="base"):
    """Out of the crouch a roll and a mantle end in: the legs push, the back follows, the arms come last."""
    c = Climb("crouch_up" + ("" if kind == "base" else "_" + kind), OLD.crouch_up(kind))
    n = c.length
    c.key(0, **crouched(), right_foot=CROUCH_FEET[0], left_foot=CROUCH_FEET[1])
    c.key(3, "out", hips=(0, -0.92, 0.1, -24, -12, 0))
    c.key(round(n * 0.65), "inout", hips=(0, -0.3, 0.0, -9, -9, 0), head=(-3, 2, 0), **arms((0.42, -0.9, 0.12), (-0.4, -0.95, -0.2)))
    c.key(n, "inout", **HOME)
    return c


def crouch_up_light():
    return crouch_up("light")


def crouch_up_heavy():
    return crouch_up("heavy")


# ---------------------------------------------------------------- rolls
def roll_b():
    """Backwards over a shoulder. The game gives it 38 frames, these 22 are stretched over them. f0 sits back   f5 on his back, legs
    fold over   f10 the fists push off the floor beside his head   f16 the toes catch him   f22 crouched, eyes ahead again"""
    c = Climb("roll_b", OLD.roll_b("base"), "greatsword")
    trail = (0.86, 0.02, 0.5)

    def side(way, slide=0.1):
        return fist("right", way, trail, DOWN, slide)
    c.key(0, hips=(0, -0.6, 0.1, 8, -8, 0), head=(-10, 4, 0), right_foot=(0.55, -0.5, 0, 0), left_foot=(-0.55, -0.85, 0, 0),
          right=side((0.8, -0.4, -0.4)), left=fist("left", (-0.4, -0.5, -0.85), ACROSS))
    c.key(1, ride=0)
    c.key(4, "inout", ride=1)
    for f, pitch in ((3, 58), (6, 128), (9, 192), (12, 248), (15, 300)):
        c.key(f, "in" if f == 3 else "linear", hips=(0, -1.0, 0.2, pitch, -4 if f < 14 else -8, 0))
    c.key(4, "out", head=(-36, 0, 0), right_foot=(0.45, -1.6, 2.0, 0), left_foot=(-0.45, -1.45, 2.4, 0), right=side((0.95, 0.1, -0.25)),
          left=fist("left", (-0.45, -0.3, -0.85), ACROSS))
    c.key(9, right_foot=(0.45, -1.7, 2.1, 0), left_foot=(-0.45, -1.7, 1.8, 0), left=fist("left", (-0.25, 0.95, -0.2), ACROSS, slide=0.1), right=side((0.95, 0.3, 0)))
    c.key(13, head=(-30, 0, 0), right_foot=(0.5, -1.0, 0.7, 0), left_foot=(-0.5, -0.75, 0.4, 0), left=fist("left", (-0.3, 0.9, -0.35), ACROSS, slide=0.3))
    c.key(12, ride=1)
    c.key(17, "inout", ride=0)
    c.tumble(2, 17, 3)
    end = crouched()
    c.key(17, "out", right_foot=(0.75, 0.7, 0, -14), left_foot=(-0.62, -0.5, 0, 4))
    c.key(18, hips=(0, -0.95, -0.05, 330, -12, 0), head=(6, 4, 0), right=side((0.9, -0.4, 0.25)), left=fist("left", (-0.55, -0.6, -0.7), ACROSS))
    x, y, z, pitch, yaw, roll = end["hips"]
    c.key(22, "out", hips=(x, y, z, pitch + 360, yaw, roll), head=end["head"], right=fist("right", (0.7, -0.6, 0.1), (0.7, 0.2, 0.68), DOWN, 0.1),
          left=end["left"], right_foot=CROUCH_FEET[0], left_foot=CROUCH_FEET[1])
    return c


class Seen:
    """The roll his own machine plays (moves6.roll, 38 frames), in the 22 frames that others see him roll in, turned to where
    the roll goes."""

    def __init__(self, name, old, yaw):
        import moves6
        made = moves6.roll().frames()
        self.name, self.weapon, self.loop, self.length = "move_" + name, "greatsword", False, old.length
        self.marks, self.bare, self.blocks, self.go = dict(old.marks), False, [], [(0, 0, 0, 0)] * (old.length + 1)
        self.misses, self.made = [], []
        turn = R.ry(radians(yaw))
        for f in range(old.length + 1):
            p = made[round(f * (len(made) - 1) / old.length)]
            self.made.append({k: turn * v if isinstance(v, CF) else v for k, v in p.items()})
            self.misses.append({k: 0 for k in ("RA", "LA", "RL", "LL")})

    def frames(self):
        return self.made


def roll_f():
    return Seen("roll_f", OLD.roll_f("base"), 0)


def roll_l():
    return Seen("roll_l", OLD.roll_side("base", "l"), 90)


def roll_r():
    return Seen("roll_r", OLD.roll_side("base", "r"), -90)


CLIPS = {f.__name__: f for f in (hang_in, hang_idle, mantle, mantle_light, mantle_heavy, push_off, wall_up, vault_l, vault_r, hop, hop_l, hop_far,
                                 hop_land, crouch_up, crouch_up_light, crouch_up_heavy, roll_b, roll_f, roll_l, roll_r)}


def look(args):
    import draw6 as D

    def value(name, other):
        return args[args.index(name) + 1] if name in args else other
    c = CLIPS[args[0]]()
    frames = c.frames()
    which = [int(f) for f in value("--frames", "").split(",") if f] or [round(i * c.length / 11) for i in range(12)]
    cells = []
    for view in value("--views", "side,game").split(","):
        for f in which:
            s = D.Shot(int(value("--px", 230)), view, fov=float(value("--fov", 40)))
            x, y, z, yaw = c.go[f]
            root = (CF((x, y, z)) * R.ry(radians(yaw))).inv()
            for at, size in c.blocks:
                s.box(root * CF(at), size, (176, 170, 150))
            if y < 0.01 or c.blocks and "vault" in c.name:
                for i in range(-3, 4):
                    s.box(root * CF((0, -3.1, z + i * 2 - (z % 2))), (6, 0.2, 1.9), (124, 124, 130))
            s.body(frames[f], c.weapon)
            bad = " ".join(f"{k}{m:.1f}" for k, m in c.misses[f].items() if m > 0.15)
            cells.append(s.done(f"{args[0]} f{f} {bad}"))
    D.sheet(cells, int(value("--cols", len(which))), value("--out", args[0] + ".jpg"))


if __name__ == "__main__":
    look(sys.argv[1:])
