"""What a body does outside a fight: drinking, eating, gathering, sitting, swimming, falling down and getting up.

    python3 art/combat/life.py                 numbers and faults of every clip
    python3 art/combat/life.py --check drink   of one
    python3 art/combat/life.py --export        write src/shared/Data/Clips/life.luau

The clips are shared by all races and weapons. src/shared/Rules/Act.luau says which of them plays when, whether it takes the
whole body or only the free arm, chest and head, and which hand puts its weapon away; src/client/Acts.luau plays them.
An "arm" clip is drawn on a body that stands straight: the game lays its left arm over whatever the legs and the weapon do.
Everything is keyed like in movement.py, see movelib.py for the space and the channels.
"""
import os
import sys
from math import cos, pi, sin

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
import movelib as M
from movelib import Move

AHEAD, DOWN, UP = (0, 0, -1), (0, -1, 0), (0, 1, 0)
LIMIT = 180000


def free(x, y, z, aim=AHEAD, push=None):
    """A hand that rides along with the chest."""
    return ((x, y, z), aim, push, "chest") if push else ((x, y, z), aim, "chest")


def leg(side, spec, held=1):
    """A foot that rides along with the hips: (x, up, z, turn, toes)."""
    return {side + "_tuck": spec, side + "_tucked": held}


HANG_R, HANG_L = free(1.5, -1.05, -0.2, (0.1, -0.35, -0.9)), free(-1.5, -1.05, -0.2, (-0.1, -0.35, -0.9))
STAND = dict(hips=(0, -0.06, 0, 0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), right=HANG_R, left=HANG_L,
             right_foot=(0.55, 0.12, 0, -14), left_foot=(-0.55, -0.1, 0, 10))


def standing(name, length, loop=False, gaze=0):
    c = Move(name, "blade", length, loop=loop)
    c.key(0, gaze=gaze, **STAND)
    if not loop:
        c.key(length, "inout", gaze=gaze, **STAND)
    c.plant("right", 0, length).plant("left", 0, length)
    return c


# ---------------------------------------------------------------- the free arm

# f16 the cup is up and he looks into it   f34 at the lips, head goes back   f34-f70 three swallows, the cup tips further
# f82 down, and the breath after it lifts the chest   f108 the hand hangs again
def drink():
    c = standing("drink", 108)
    c.key(16, "out", left=free(-0.7, 0.05, -1.4, (0.05, 1, -0.1), (0.5, 0, -0.9)), head=(-12, 6, 0), chest=(-4, 4, 0))
    c.key(20, "linear", left=free(-0.68, 0.08, -1.4, (0.05, 1, -0.05), (0.5, 0, -0.9)), head=(-13, 6, 0))
    c.key(34, "inout", left=free(-0.42, 0.98, -1.42, (0.12, 0.72, 0.68), (0.45, 0.45, -0.7)), head=(10, 3, 0), chest=(6, 0, 0))
    for i, f in enumerate((42, 50, 58)):
        c.key(f, "inout", head=(17 + 5 * i, 2, 0), chest=(8 + 1.5 * i, 0, 0))
        c.key(f + 4, "inout", head=(15 + 5 * i, 2, 0))
    c.key(66, "linear", left=free(-0.4, 1.2, -1.36, (0.12, 0.2, 0.97), (0.3, 0.85, -0.2)), head=(27, 2, 0), chest=(11, 0, 0))
    c.key(72, "out", left=free(-0.5, 0.95, -1.5, (0.1, 0.6, 0.75), (0.4, 0.55, -0.7)), head=(12, 0, 0))
    c.key(84, "inout", left=free(-0.85, -0.1, -1.4, (0.0, 1, 0.0), (0.5, 0, -0.9)), head=(-8, -6, 2), chest=(5, -5, 0))
    c.key(93, "inout", left=free(-0.95, -0.2, -1.35, (0.0, 1, 0.0), (0.5, 0, -0.9)), head=(-3, -4, 0), chest=(-3, -2, 0))
    c.mark("show", 3).mark("sip", 34).mark("done", 72).mark("hide", 98).mark("open", 84)
    return c


# f14 looks at it   f26 and f50 a bite: the head comes to meet it and pulls away   f56-f88 chews   f104 the hand hangs again
def eat():
    c = standing("eat", 104)
    c.key(13, "out", left=free(-0.65, 0.05, -1.4, (0.1, 0.7, 0.6), (0.6, 0.35, -0.7)), head=(-12, 8, 0), chest=(-3, 4, 0))
    for f in (26, 50):
        c.key(f - 5, "inout", left=free(-0.35, 0.72, -1.38, (0.1, 0.55, 0.8), (0.6, 0.5, -0.6)), head=(4, 4, 0), chest=(2, 2, 0))
        c.key(f, "in", left=free(-0.32, 0.86, -1.22, (0.1, 0.5, 0.85), (0.6, 0.5, -0.6)), head=(-6, 2, 0), chest=(-4, 2, 0))
        c.key(f + 5, "out", left=free(-0.5, 0.5, -1.45, (0.1, 0.65, 0.7), (0.6, 0.4, -0.7)), head=(7, 4, -4), chest=(1, 2, 0))
    for i, f in enumerate((62, 69, 76, 83, 90)):
        c.key(f, "inout", head=(1 if i % 2 else -5, 6 - 3 * i, 2))
    c.key(68, "inout", left=free(-0.8, -0.15, -1.4, (0.1, 0.7, 0.6), (0.6, 0.35, -0.7)), chest=(0, 0, 0))
    c.key(84, "inout", left=free(-1.0, -0.4, -1.2, (0.1, 0.4, -0.2), (0.6, 0, -0.7)), chest=(2, -3, 0))
    c.mark("show", 3).mark("bite1", 26).mark("bite2", 50).mark("hide", 78).mark("open", 60)
    return c


# something handed over: out with an open palm, it closes on it, a look, and away into the belt   f12 out  f22 has it  f36 belt
def take():
    c = standing("take", 50)
    c.key(12, "out", left=free(-0.55, 0.25, -1.85, (0.35, 0.05, -0.95), (0.1, 1, 0.1)), chest=(-9, -12, 0), head=(-6, 10, 0))
    c.key(16, "linear", left=free(-0.55, 0.3, -1.85, (0.35, 0.15, -0.95), (0.1, 1, 0.1)))
    c.key(24, "inout", left=free(-0.45, 0.35, -1.25, (0.5, 0.5, -0.7), (0.3, 0.7, -0.4)), chest=(-3, 2, 0), head=(-18, 4, 0))
    c.key(37, "inout", left=free(-1.15, -0.75, -0.75, (0.5, -0.75, -0.45), (0.8, 0.4, 0.2)), chest=(-3, 8, -3), head=(-14, 12, 0))
    c.key(41, "linear", left=free(-1.15, -0.82, -0.72, (0.5, -0.75, -0.45), (0.8, 0.4, 0.2)))
    c.mark("have", 20).mark("open", 24)
    return c


# a hand that explains: palm turned up, out to the side, a small count, and back. It never repeats the same half twice
def talk():
    c = standing("talk", 260, loop=True)
    c.key(0, left=free(-1.25, -0.45, -0.95, (0.35, 0.25, -0.9), (0.2, -0.95, -0.2)), chest=(0, -2, 0), head=(0, 0, 0))
    c.key(22, "out", left=free(-1.05, 0.15, -1.6, (-0.15, 0.3, -0.95), (0.35, 0.9, 0.2)), chest=(-3, -5, 0), head=(-3, 0, 4))
    c.key(48, left=free(-1.55, 0.05, -1.45, (-0.55, 0.25, -0.8), (0.1, 0.95, 0.2)), chest=(-1, 4, 0), head=(-1, -3, 5))
    c.key(64, "out", left=free(-1.45, -0.05, -1.5, (-0.45, 0.2, -0.85), (0.15, 0.95, 0.2)), head=(-9, -2, 3))
    c.key(76, "inout", head=(1, -1, 2))
    c.key(104, "inout", left=free(-1.25, -0.42, -1.0, (0.3, 0.2, -0.9), (0.2, -0.95, -0.2)), chest=(1, -2, 0), head=(0, 2, -2))
    c.key(140, "linear", left=free(-1.25, -0.45, -0.98, (0.32, 0.22, -0.9), (0.2, -0.95, -0.2)), chest=(0, -3, 0), head=(-2, 3, -4))
    c.key(158, "out", left=free(-0.65, 0.35, -1.45, (0.55, 0.6, -0.55), (0.75, -0.3, -0.5)), chest=(-3, -7, 0), head=(-2, 1, -2))
    c.key(168, "inout", left=free(-0.65, 0.2, -1.55, (0.55, 0.45, -0.7), (0.75, -0.3, -0.5)), head=(-8, 0, -2))
    c.key(178, "inout", left=free(-0.65, 0.35, -1.45, (0.55, 0.6, -0.55), (0.75, -0.3, -0.5)), head=(0, 0, -1))
    c.key(188, "inout", left=free(-0.65, 0.2, -1.55, (0.55, 0.45, -0.7), (0.75, -0.3, -0.5)), head=(-7, 0, 0))
    c.key(222, "inout", left=free(-1.25, -0.42, -0.95, (0.35, 0.25, -0.9), (0.2, -0.95, -0.2)), chest=(1, -1, 0), head=(0, 0, 1))
    c.key(260, "inout", left=free(-1.25, -0.45, -0.95, (0.35, 0.25, -0.9), (0.2, -0.95, -0.2)), chest=(0, -2, 0), head=(0, 0, 0))
    c.mark("open", 0)
    return c


# the bag at the belt is held open and looked into, the thumb goes through it
def look():
    c = standing("look", 200, loop=True)
    a = free(-0.72, -0.35, -1.25, (0.75, 0.25, -0.6), (0.2, 0.95, 0.2))
    b = free(-0.62, -0.22, -1.32, (0.8, 0.35, -0.5), (0.2, 0.95, 0.25))
    c.key(0, left=a, chest=(-5, 5, 0), head=(-24, 8, 0))
    c.key(46, "inout", left=b, head=(-22, 2, 2))
    c.key(70, "inout", left=a, head=(-26, 12, -2), chest=(-6, 7, 0))
    c.key(118, "inout", left=b, head=(-23, 6, 0), chest=(-4, 4, 0))
    c.key(150, "inout", head=(-27, 13, -3))
    c.key(200, "inout", left=a, chest=(-5, 5, 0), head=(-24, 8, 0))
    c.mark("open", 0)
    return c


# ---------------------------------------------------------------- gathering: the prompt is held for two seconds, "done" is that moment

def kneeling(c, down, up):
    """One knee on the ground between the two frames, the right foot stands in front."""
    c.key(4, right_foot=(0.55, 0.12, 0, -14)).key(down - 3, right_foot=(0.75, -0.75, 0, -12))
    c.key(up + 3, right_foot=(0.75, -0.75, 0, -12)).key(up + 20, right_foot=STAND["right_foot"])
    c.key(2, left_foot=(-0.55, -0.1, 0, 10, 0)).key(down, left_foot=(-0.6, 0.95, 0.12, 6, 66))
    c.key(up, left_foot=(-0.6, 0.95, 0.12, 6, 66)).key(up + 14, left_foot=STAND["left_foot"])
    c.contacts.clear()
    c.plant("right", down - 3, up + 3).plant("left", down, up)
    return c


# f20 on one knee   f30-f96 loosens the ground with both hands, left, right, left   f108 pulls with the back   f116 out
# f120 holds it up and looks at it   f156 stands
def pick():
    c = kneeling(standing("pick", 156), 20, 126)
    low = (0.05, -0.42, -0.15, -33, 4, 0)
    c.key(20, "inout", hips=low, chest=(-20, 0, 0), head=(4, 0, 0), right=free(0.75, -1.2, -1.6, (0, -0.75, -0.65)),
          left=free(-0.75, -1.2, -1.6, (0, -0.75, -0.65)))
    for i, f in enumerate((34, 48, 62, 76, 90)):
        near, far = ("right", "left") if i % 2 else ("left", "right")
        s = 1 if near == "right" else -1
        c.key(f, "inout", **{near: free(0.5 * s, -1.42, -1.55, (0.1 * s, -0.9, -0.4)), far: free(-0.62 * s, -1.12, -1.72, (0, -0.7, -0.7))},
              hips=(0.05 + 0.05 * s, -0.74, -0.18, -31, 4 - 4 * s, 2 * s), chest=(-22, -7 * s, 3 * s), head=(2, 5 * s, 0))
    c.key(100, "inout", hips=(0.05, -0.48, -0.12, -35, 4, 0), chest=(-26, 0, 0), right=free(0.32, -1.38, -1.55, (0, -0.95, -0.3)),
          left=free(-0.32, -1.38, -1.55, (0, -0.95, -0.3)), head=(0, 0, 0))
    c.key(110, "in", hips=(0.05, -0.4, 0.0, -29, 4, 0), chest=(-16, 0, 0), right=free(0.32, -1.18, -1.6, (0, -0.9, -0.4)),
          left=free(-0.32, -1.18, -1.6, (0, -0.9, -0.4)))
    c.key(116, "out", hips=(0.05, -0.3, 0.1, -11, 4, 0), chest=(4, 4, 0), right=free(0.42, 0.1, -1.6, (-0.2, 0.5, -0.85)),
          left=free(-0.3, 0.05, -1.55, (0.2, 0.2, -0.95), (0.3, 0.9, 0.1)), head=(2, 0, 0))
    c.key(124, "linear", hips=(0.05, -0.32, 0.08, -12, 4, 0), chest=(2, 5, 0), head=(-6, 4, 5))
    c.key(144, "inout", hips=(0, -0.2, 0, -5, 0, 0), chest=(-4, 6, 0), head=(-8, 8, 0), right=free(1.35, -0.75, -0.6, (0, -0.2, -0.95)),
          left=free(-1.1, -0.7, -0.75, (0.5, -0.7, -0.5)))
    c.mark("done", 120).mark("open", 124)
    return c


def net(x, y, z, aim):
    """Both hands on the haft of the net, the left one further out; given as seen from where he stands."""
    n = sum(v * v for v in aim) ** 0.5
    out = tuple(p + 1.15 * v / n for p, v in zip((x, y, z), aim))
    return dict(right=((x, y, z), aim, (0.2, 1, 0)), left=(out, aim, (-0.2, 1, 0)))


def haft(x, y, z, aim, flat, back=0.85):
    """Both hands on the handle of the pickaxe, the left one at its end; they ride along with the chest. flat keeps the
    points of the iron in the plane of the swing."""
    n = sum(v * v for v in aim) ** 0.5
    end = tuple(p - back * v / n for p, v in zip((x, y, z), aim))
    return dict(right=free(x, y, z, aim, flat), left=free(*end, aim, flat))


# the pickaxe: f18 over the shoulder, f30, f66 and f102 it bites, sticks for a moment and is torn out   f120 the ore comes loose
def mine():
    c = standing("mine", 150)
    c.contacts.clear()
    c.key(12, right_foot=(0.8, 0.55, 0, -34, 36), left_foot=(-0.6, -0.8, 0, 6))
    c.key(126, right_foot=(0.8, 0.55, 0, -34, 36), left_foot=(-0.6, -0.8, 0, 6))
    c.key(144, right_foot=STAND["right_foot"], left_foot=STAND["left_foot"])
    c.plant("right", 12, 126).plant("left", 12, 126)
    c.key(8, grip=0).key(16, "inout", grip=1).key(124, grip=1).key(132, "inout", grip=0)
    up = dict(hips=(0.08, -0.12, 0.22, 7, -26, 3), chest=(15, -20, 4), head=(-6, 6, 0), **haft(0.3, 1.25, -0.9, (0.45, 0.8, 0.4), (0, 0.5, -0.87)))
    bite = dict(hips=(0, -0.08, -0.25, -19, 6, -2), chest=(-24, 10, -3), head=(6, 0, 0), **haft(0.2, 0.1, -1.6, (0.3, -0.2, -0.93), (0, -0.98, 0.2)))
    for f in (30, 66, 102):
        c.key(f - 12, "inout", **up)
        c.key(f - 8, "linear", **{**up, "hips": (0.08, -0.08, 0.26, 9, -29, 3), "chest": (18, -23, 4)})
        c.key(f - 3, "linear", **haft(0.35, 1.2, -1.3, (0.15, 0.8, -0.6), (0, -0.6, -0.8)))
        c.key(f, "strike", **bite)
        c.key(f + 3, "out", hips=(0, -0.14, -0.28, -22, 8, -2), chest=(-27, 12, -3))
        c.key(f + 9, "linear", **haft(0.2, 0.12, -1.58, (0.3, -0.16, -0.93), (0, -0.98, 0.2)), hips=(0, -0.08, -0.12, -16, 4, 0), chest=(-20, 6, 0))
    c.key(118, "inout", hips=(0.02, -0.1, 0.05, -10, 0, 0), chest=(-8, 0, 0), head=(-10, 0, 0), right=free(0.75, -0.35, -1.45, (-0.2, 0.35, -0.9)),
          left=free(-1.1, -0.7, -0.75, (0.5, -0.7, -0.5)))
    c.key(126, "linear", right=free(0.8, -0.35, -1.4, (-0.2, 0.4, -0.9)))
    c.mark("blow1", 30).mark("blow2", 66).mark("blow3", 102).mark("done", 120).mark("open", 126)
    return c


# at the bench: the left hand holds the piece, the hammer comes down three times, the last one hardest, and he lifts it to look
def forge():
    c = standing("forge", 120)
    hold = ((-0.5, -0.62, -1.36), (0.5, -0.1, -0.85), (0.1, 0.95, 0.1))
    up, down = free(0.95, 1.0, -0.95, (0.0, 0.8, 0.6)), ((0.7, -0.52, -1.24), (-0.42, -0.3, -0.85), None)
    c.key(14, "inout", left=hold, right=up, hips=(0, -0.12, 0.05, 1, -8, 0), chest=(1, -8, 0), head=(-14, 6, 0))
    for f, deep in ((22, 0), (44, 0), (68, 2)):
        c.key(f - 4, "inout", right=up, left=hold, chest=(1 + deep, -8 - deep, 0), hips=(0, -0.1, 0.05, 1, -8, 0))
        c.key(f, "strike", right=down, chest=(-12 - deep, 6, 0), hips=(0, -0.2 - deep * 0.02, -0.06, -6 - deep, 2, 0), left=hold)
        c.key(f + 5, "out", right=((0.78, -0.2, -1.25), (-0.38, 0.05, -0.9), None), chest=(-10 - deep, 5, 0), left=hold)
    c.key(76, "linear", left=hold)
    c.key(90, "inout", left=free(-0.45, 0.3, -1.4, (0.55, 0.4, -0.7), (0.1, 0.95, 0.1)), right=free(1.35, -0.7, -0.75, (0, -0.2, -0.95)),
          chest=(2, 3, 0), hips=(0, -0.08, 0, 0, 0, 0), head=(-8, 12, 4))
    c.key(102, "linear", left=free(-0.48, 0.28, -1.4, (0.55, 0.4, -0.7), (0.1, 0.95, 0.1)), head=(-8, 6, -4))
    c.mark("blow1", 22).mark("blow2", 44).mark("blow3", 68).mark("open", 76)
    return c


# at the water: crouches with the net in both hands, follows it with the head, f98 dips, f114 has it over the water, f120 holds it in both hands, it still kicks
def fish():
    c = standing("fish", 182)
    c.contacts.clear()
    c.key(14, right_foot=(0.9, 0.1, 0, -32, 24), left_foot=(-0.9, -0.2, 0, 28, 10))
    c.key(158, right_foot=(0.9, 0.1, 0, -32, 24), left_foot=(-0.9, -0.2, 0, 28, 10))
    c.key(174, right_foot=STAND["right_foot"], left_foot=STAND["left_foot"])
    c.plant("right", 14, 158).plant("left", 14, 158)
    c.key(22, "inout", hips=(0, -0.13, 0.35, -34, 0, 0), chest=(-16, 0, 0), head=(6, 0, 0), **net(0.62, -1.0, -1.39, (-0.32, -0.3, -0.9)))
    for i, f in enumerate((40, 62, 80)):
        s = (1, -1, 0.4)[i]
        c.key(f, "inout", hips=(0.12 * s, -0.52, 0.35, -35, -8 * s, 0), chest=(-17, -8 * s, 0), head=(4, -9 * s, 0), **net(0.62 + 0.12 * s, -1.0, -1.39, (-0.32 + 0.12 * s, -0.32, -0.9)))
    c.key(90, "inout", hips=(0, -0.15, 0.45, -30, 0, 0), chest=(-10, 0, 0), **net(0.62, -0.45, -1.29, (-0.32, 0.12, -0.9)), head=(8, 0, 0))
    c.key(98, "strike", hips=(0, -0.39, 0.3, -46, 0, 0), chest=(-30, 0, 0), head=(10, 0, 0), **net(0.55, -1.25, -1.69, (-0.3, -0.45, -0.85)))
    c.key(104, "linear", hips=(0, -0.42, 0.31, -47, 0, 0), chest=(-31, 0, 0), **net(0.55, -1.32, -1.72, (-0.3, -0.42, -0.85)))
    c.key(114, "out", hips=(0, -0.35, 0.25, -6, 0, 0), chest=(8, 0, 0), head=(-4, 0, 0), **net(0.6, -0.35, -1.29, (-0.32, 0.3, -0.9)))
    # out of the net and into both hands, where it still kicks
    for i, f in enumerate((120, 126, 132, 138, 145, 153)):
        s = (1, -1, 0.8, -0.8, 0.5, 0)[i]
        c.key(f, "inout", right=free(0.5, 0.02 + 0.09 * s, -1.5, (-0.62, 0.1, -0.78), (0.2, 1, 0.1)), left=free(-0.5, 0.02 - 0.09 * s, -1.5, (0.62, 0.1, -0.78), (-0.2, 1, 0.1)),
              chest=(4, 4 * s, 2 * s), head=(-14, 3 * s, 0))
    c.key(170, "inout", hips=(0, -0.2, 0, -3, 0, 0), chest=(-2, 4, 0), head=(-8, 6, 0), right=free(1.3, -0.7, -0.7, (0, -0.2, -0.95)),
          left=free(-1.1, -0.7, -0.75, (0.5, -0.7, -0.5)))
    c.mark("strike", 98).mark("done", 120).mark("open", 128)
    return c


# ---------------------------------------------------------------- down, up, and stronger

LIE = dict(hips=(0.1, -1.29, -0.5, -88, 12, 3), chest=(6, 14, 0), head=(-2, 34, 0))
LIE_R = ((1.55, -2.72, -2.4), (0.55, 0, -0.85), DOWN)
LIE_L = ((-1.45, -2.72, -1.2), (-0.25, 0, -0.95), DOWN)
FLAT = {**leg("right", (0.62, 0.04, 0.32, -10, 66)), **leg("left", (-0.85, 0.06, 0.32, 14, 66))}
KNEES = dict(right_foot=(0.6, 1.25, 0, -8, 64), left_foot=(-0.55, 1.25, 0, 8, 64))


# beaten: f7 the last blow folds him   f16 a step that does not hold   f30 the knees hit the ground
# f30-f54 stays up a moment, the weapon hand sinks   f74 falls forward onto the arm   f80 a small bounce   f96 still
def beaten():
    c = Move("beaten", "blade", 96)
    c.key(0, gaze=0, right_tucked=0, left_tucked=0, **STAND)
    c.key(7, "out", hips=(0, -0.35, 0.4, -14, 10, 4), chest=(-28, 12, 6), head=(-13, 0, 0), left=free(-0.55, -0.35, -0.95, (0.8, 0.1, -0.5)),
          right=free(1.7, -0.7, 0.1, (0.55, -0.5, -0.65)))
    c.key(5, right_foot=(0.55, 0.12, 0, -14)).key(14, right_foot=(0.7, 0.95, 0, -24, 24))
    c.key(16, "inout", hips=(0.1, -0.3, 0.55, 4, -8, -5), chest=(-6, -8, -6), head=(4, 0, 6))
    c.key(18, right_foot=(0.7, 0.95, 0, -24, 24), left_foot=(-0.55, -0.1, 0, 10, 0))
    c.key(29, "in", hips=(0.05, -0.32, 0.35, -4, -4, 3), chest=(-12, -4, 4), head=(-16, 0, -4), **KNEES)
    c.key(33, "out", hips=(0.05, -0.38, 0.4, -9, -2, 2), chest=(-27, 0, 3), head=(-13, 0, -4), right=free(1.45, -1.25, -0.4, (0.35, -0.55, -0.75)),
          left=free(-1.35, -1.25, -0.3, (-0.2, -0.7, -0.6)))
    c.key(52, "linear", hips=(0.0, -0.36, 0.38, -7, 4, -4), chest=(-12, 6, -5), head=(-12, 0, 6), right=free(1.5, -1.25, -0.25, (0.4, -0.5, -0.75)),
          left=free(-1.45, -1.2, -0.2, (-0.2, -0.7, -0.6)), right_tucked=0, left_tucked=0, **KNEES)
    c.key(54, "linear", right_tuck=FLAT["right_tuck"], left_tuck=FLAT["left_tuck"])
    c.key(64, "in", hips=(0.05, -0.56, 0.0, -46, 9, 0), chest=(-10, 6, 0), head=(-6, 20, 0))
    # the shins come off the ground as he tips over them
    c.key(68, right_foot=(0.6, 0.95, 0.5, -9, 70), left_foot=(-0.65, 0.95, 0.5, 10, 70))
    c.key(74, "in", left=LIE_L, right=LIE_R, **LIE, **FLAT)
    c.key(79, "out", hips=(0.1, -1.2, -0.5, -85, 12, 3), chest=(9, 14, 0), head=(2, 32, 0))
    c.key(85, "in", **LIE)
    c.key(96, "linear", left=LIE_L, right=LIE_R, **LIE, **FLAT)
    c.mark("drop", 7).mark("knees", 29).mark("ground", 74)
    return c


# thrown down: the ground takes his feet away. f4 they leave it   f13 highest, the legs behind him, the arms reach for the
# ground   f30 it has him   f33 a small bounce   f36 still, as rise_up begins
def knocked():
    c = Move("knocked", "blade", 36)
    c.key(0, gaze=0, right_tucked=0, left_tucked=0, **STAND)
    c.key(4, "out", hips=(0, 0.15, 0.2, -20, 4, 0), chest=(16, 6, 0), head=(14, 0, 0), right=free(1.75, 0.5, -0.6, (0.4, 0.5, -0.75)),
          left=free(-1.7, 0.55, -0.7, (-0.3, 0.3, -0.9)), right_foot=(0.55, 0.5, 0.2, -10, 40), left_foot=(-0.55, 0.45, 0.25, 8, 40))
    c.key(13, "out", hips=(0.05, 0.55, 0.0, -56, 8, 2), chest=(14, 4, 0), head=(20, 10, 0), right=free(1.45, 0.4, -1.45, (0.2, 0.2, -0.95)),
          left=free(-1.4, 0.45, -1.45, (-0.2, 0.2, -0.95)), right_foot=(0.65, 2.2, 1.7, -8, 66), left_foot=(-0.7, 2.0, 1.4, 10, 66))
    c.key(12, right_tuck=FLAT["right_tuck"], left_tuck=FLAT["left_tuck"])
    c.key(30, "in", left=LIE_L, right=LIE_R, **LIE, **FLAT)
    c.key(33, "out", hips=(0.1, -1.18, -0.5, -85, 12, 3), chest=(9, 14, 0), head=(2, 32, 0))
    c.key(36, "in", left=LIE_L, right=LIE_R, **LIE, **FLAT)
    c.mark("ground", 30)
    return c


# back to life, or up from the ground. f0 lies as he fell   f12 the head comes up   f22-f38 pushes himself up on both hands
# f54 one foot under him   f64 a breath on the knee   f88 stands, looks at his hand   f112 himself again
def rise_up():
    c = Move("rise_up", "blade", 112)
    kneel = dict(right_foot=(0.6, 1.95, 0.22, -6, 66), left_foot=(-0.6, 1.95, 0.22, 6, 66))
    c.key(0, gaze=0, right=LIE_R, left=LIE_L, **LIE, **FLAT, **kneel)
    c.key(12, "inout", head=(12, 20, 0), chest=(12, 2, 0), hips=(0.08, -1.26, -0.5, -86, 8, 2))
    palm_r, palm_l = ((1.25, -2.72, -1.9), (0.2, 0, -0.95), DOWN), ((-1.25, -2.72, -1.8), (-0.2, 0, -0.95), DOWN)
    c.key(18, "inout", path="root", right=palm_r, left=palm_l)
    c.key(20, "linear", right_tucked=1, left_tucked=1)
    c.key(38, "inout", hips=(0.02, -0.7, 0.0, -58, 0, 0), chest=(-6, 0, 0), head=(20, 0, 0), right_tucked=0, left_tucked=0)
    c.key(30, "linear", path="root", right=palm_r, left=palm_l)
    c.hold("right", 18, 30).hold("left", 18, 30)
    c.key(42, **kneel)
    c.key(46, "inout", hips=(0.04, -0.46, -0.1, -48, -2, 0))
    c.key(46, right_foot=(0.8, 1.45, 0.8, -10, 70)).key(51, right_foot=(0.85, 0.3, 0.5, -10, 20)).key(57, right_foot=(0.7, -0.7, 0, -12)).key(52, left_foot=kneel["left_foot"]).key(60, left_foot=(-0.6, 0.95, 0.12, 8, 66))
    c.key(66, "inout", hips=(0.05, -0.6, -0.05, -20, -4, 2), chest=(-14, 0, 0), head=(-10, 0, 0), right=free(0.85, -0.75, -1.45, (-0.3, -0.3, -0.9), DOWN),
          left=free(-1.45, -1.1, -0.35, (-0.1, -0.6, -0.75)))
    c.key(74, "inout", hips=(0.05, -0.64, -0.08, -22, -4, 2), chest=(-15, 0, 0), head=(6, 0, 0))
    c.key(70, left_foot=(-0.6, 0.95, 0.12, 8, 66))
    c.key(88, left_foot=STAND["left_foot"]).key(76, right_foot=(0.7, -0.7, 0, -12)).key(102, right_foot=STAND["right_foot"])
    c.key(90, "inout", hips=(0, -0.12, -0.05, -5, 0, 0), chest=(5, 0, 0), head=(-14, 8, 0), right=HANG_R,
          left=free(-0.75, 0.0, -1.35, (0.5, 0.35, -0.75), (0.2, 0.95, 0.1)))
    c.key(98, "linear", left=free(-0.78, -0.02, -1.33, (0.5, 0.35, -0.75), (0.2, 0.95, 0.1)), chest=(6, 0, 0), head=(-15, 8, 0))
    c.key(112, "inout", **STAND)
    c.plant("right", 57, 76).plant("left", 60, 70)
    c.mark("open", 88)
    return c


# f11 gathers it, low and closed   f19 it breaks out: chest open, the weapon arm to the sky, the other fist down beside him
# f19-f56 grows a little further, the heels off the ground   f66 lets go   f92 stands, a head taller
def level_up():
    c = standing("level_up", 92)
    c.key(11, "out", hips=(0, -0.42, 0.1, -28, -14, 0), chest=(-24, -12, 0), head=(-16, 0, 0), right=free(0.75, -0.55, -1.3, (0.35, 0.8, -0.4)),
          left=free(-0.6, -0.75, -1.2, (0.4, -0.1, -0.9)))
    c.key(15, "linear", hips=(0, -0.46, 0.1, -29, -15, 0), chest=(-26, -13, 0))
    c.key(20, "in", hips=(0, 0.12, -0.12, 7, 8, 0), chest=(14, 10, 0), head=(14, 0, 0), right=free(1.35, 2.35, -0.25, (0.08, 0.99, 0.05)),
          left=free(-1.85, -0.5, 0.35, (-0.45, -0.6, -0.55)))
    c.key(26, "out", hips=(0, 0.16, -0.14, 9, 10, 0), chest=(19, 12, 0), head=(18, 0, 0))
    c.key(56, "linear", hips=(0, 0.19, -0.14, 10, 11, 0), chest=(22, 13, 0), head=(20, 0, 0), right=free(1.32, 2.42, -0.2, (0.06, 0.99, 0.08)),
          left=free(-1.95, -0.42, 0.45, (-0.45, -0.6, -0.55)))
    c.key(66, "inout", hips=(0, -0.24, 0, -4, 4, 0), chest=(-4, 4, 0), head=(-4, 0, 0), right=free(1.6, 0.6, -0.9, (0.2, 0.85, -0.45)),
          left=free(-1.55, -0.85, -0.2, (-0.1, -0.35, -0.9)))
    c.contacts.clear()
    c.key(14, right_foot=(0.55, 0.12, 0, -14, 0), left_foot=(-0.55, -0.1, 0, 10, 0))
    c.key(21, right_foot=(0.55, 0.12, 0, -14, 26), left_foot=(-0.55, -0.1, 0, 10, 26))
    c.key(57, right_foot=(0.55, 0.12, 0, -14, 28), left_foot=(-0.55, -0.1, 0, 10, 28))
    c.key(65, right_foot=(0.55, 0.12, 0, -14, 0), left_foot=(-0.55, -0.1, 0, 10, 0))
    c.plant("right", 0, 92).plant("left", 0, 92)
    c.mark("burst", 20).mark("open", 60)
    return c


# ---------------------------------------------------------------- carried by something else than his feet

# on a seat the middle of the body stays where standing puts it, so the legs fold up in front. Hands on the thighs, and
# every few seconds the weight goes from one side to the other
def sit():
    c = Move("sit", "blade", 300, loop=True)
    c.info = {"ground": "none"}
    legs = {**leg("right", (0.62, 0.86, -0.95, -8, 0)), **leg("left", (-0.6, 0.84, -0.85, 10, 0))}
    r, l = free(0.72, -0.62, -1.15, (-0.2, -0.15, -0.95), DOWN), free(-0.75, -0.62, -1.1, (0.2, -0.15, -0.95), DOWN)
    c.key(0, gaze=0, hips=(0, 0, 0.05, 5, 0, 0), chest=(-7, 0, 0), head=(0, 0, 0), right=r, left=l, **legs)
    c.key(75, "inout", chest=(-4, -5, 0), head=(-2, -16, 3))
    c.key(125, "inout", chest=(-6, -4, 1), head=(-3, -18, 4))
    c.key(190, "inout", hips=(0, 0, 0.05, 7, 0, 1.5), chest=(-10, 6, -2), head=(-8, 12, -3))
    c.key(240, "inout", chest=(-7, 6, -2), head=(-1, 14, -4))
    c.key(300, "inout", hips=(0, 0, 0.05, 5, 0, 0), chest=(-7, 0, 0), head=(0, 0, 0), right=r, left=l, **legs)
    c.mark("open", 0)
    return c


# a passenger: feet wide, the knees take the swell, one hand on the hip, a look over the bow and one back
def aboard():
    n = 360
    c = Move("aboard", "blade", n, loop=True)
    c.key(0, gaze=0, right_foot=(0.8, 0.25, 0, -28), left_foot=(-0.75, -0.15, 0, 14))
    for i in range(13):
        a = 2 * pi * i / 12
        c.key(n * i // 12, "flow", hips=(0.12 * sin(a), -0.2 - 0.06 * cos(2 * a), 0.05 * cos(a), -2 + 2 * cos(a), -8, -4 * sin(a)),
              chest=(3 - 2 * cos(a), 4, 3 * sin(a)))
    hip, hang = free(-1.62, -0.72, -0.1, (0.6, -0.6, -0.5), (0.85, 0.3, 0.2)), free(1.65, -0.95, -0.15, (0.15, -0.35, -0.9))
    c.key(0, right=hang, left=hip, head=(4, 8, 0))
    c.key(90, "inout", head=(6, 10, 0), right=free(1.72, -0.92, -0.2, (0.2, -0.3, -0.9)))
    c.key(140, "inout", head=(0, -34, 0))
    c.key(210, "inout", head=(-2, -36, 2))
    c.key(262, "inout", head=(4, 6, 0))
    c.key(n, "inout", right=hang, left=hip, head=(4, 8, 0))
    c.plant("right", 0, n).plant("left", 0, n)
    c.mark("open", 0)
    return c


# a crawl, two strokes a cycle: an arm goes in ahead, pulls down past the hip and comes over the water with a high elbow,
# the body rolls to it, the head turns out of the water on the right. Legs flutter three times a stroke
def swim():
    n = 60
    c = Move("swim", "blade", n, loop=True)
    c.info = {"ground": "none", "speed": 16}
    arm = ((0, 1.05, 1.95, -0.55), (0.16, 1.2, 1.2, -1.45), (0.36, 1.1, -0.35, -1.25), (0.5, 1.4, -1.05, 0.0), (0.68, 1.95, 0.1, 0.95),
           (0.85, 1.55, 1.7, 0.45))
    for i in range(n + 1):
        a = 2 * pi * i / n
        c.key(i, "linear", gaze=0, hips=(0, 0.35 + 0.05 * cos(2 * a), 0, -79, 0, 0), chest=(5, 0, 0))
        c.key(i, "linear", hips=(0, 0.35 + 0.05 * cos(2 * a), 0, -79, 10 * sin(a), 0), head=(40, 26 * max(0.0, -sin(a)) ** 2 * -1, 0))
        for side, s, off in (("right", 1, 0), ("left", -1, pi)):
            k = sin(3 * a + off)
            c.key(i, "linear", **leg(side, (0.45 * s, 0.1 + 0.16 * (1 + k) / 2, 0.36 * k + 0.12, 0, 62)))
    for side, s, off in (("right", 1, 0.0), ("left", -1, 0.5)):
        for share, x, y, z in arm:
            f = round((share + off) % 1 * n)
            pull = 0.1 < share < 0.6
            spec = free(x * s, y, z, (0.0, -0.3, -0.95) if pull else (0.1 * s, 0.95, -0.3), (0, -0.9, 0.3) if pull else (0, -0.2, -0.98))
            c.key(f, "flow", **{side: spec})
            if f == 0:
                c.key(n, "flow", **{side: spec})
    c.mark("open", 0)
    return c


# stands in the water: hands scull in flat eights, the legs tread
def tread():
    n = 100
    c = Move("tread", "blade", n, loop=True)
    c.info = {"ground": "none"}
    for i in range(0, n + 1, 5):
        a = 2 * pi * i / n
        c.key(i, "flow", gaze=0, hips=(0.03 * sin(a), 0.08 * cos(2 * a - 0.6), 0, -8 + 2 * cos(2 * a), 3 * sin(a), 0), chest=(-4 + 2 * cos(2 * a), -3 * sin(a), 0),
              head=(8, 0, 0))
        for side, s in (("right", 1), ("left", -1)):
            c.key(i, "flow", **{side: free((1.75 + 0.32 * cos(2 * a)) * s, 0.0 + 0.1 * sin(4 * a), -0.95 - 0.12 * cos(2 * a), (0.35 * s, -0.1, -0.93), (0.12 * s * sin(2 * a), -1, 0))})
            b = a * 2 + (0 if s > 0 else pi)
            c.key(i, "flow", **leg(side, ((0.6 + 0.12 * cos(b)) * s, 0.42 + 0.3 * sin(b), -0.35 + 0.42 * cos(b), -8 * s, 34)))
    c.mark("open", 0)
    return c


# up a ladder: the hand and the foot across from it reach together. A cycle is two rungs of every limb, 7 studs
def climb():
    n = 24
    c = Move("climb", "blade", n, loop=True)
    c.info = {"ground": "none", "climb": 7}
    for i in range(n + 1):
        a = 2 * pi * i / n
        c.key(i, "linear", gaze=0, hips=(0.1 * sin(a), 0.03 * cos(2 * a), 0.05, -7, 6 * sin(a), -4 * sin(a)), chest=(-3, 7 * sin(a), 3 * sin(a)), head=(24, 0, 0))
        for side, s, off in (("right", 1, 0), ("left", -1, pi)):
            u = cos(a + off)
            back = max(0.0, -sin(a + off))
            c.key(i, "linear", **{side: ((0.62 * s, 1.3 + 0.85 * u, -1.15 + 0.22 * back), (0.15 * -s, 0.3, -0.95), (0, 0.35, -0.94))})
            c.key(i, "linear", **leg(side, (0.42 * s, 0.75 - 0.5 * u, -0.8 + 0.25 * back, -8 * s, 8)))
    c.mark("open", 0)
    return c


CLIPS = [drink, eat, take, talk, look, pick, mine, forge, fish, beaten, knocked, rise_up, level_up, sit, aboard, swim, tread, climb]


def load(names=()):
    made = {}
    for make in CLIPS:
        if not names or make.__name__ in names:
            made[make.__name__] = make().within_reach()
    return made


def export():
    out = ["--!strict", "-- generated by art/combat/life.py --export, do not edit. What plays when: src/shared/Rules/Act.luau", "return {"]
    for c in load().values():
        out += M.lua(c, M.export(c), "\t")
    text = "\n".join(out + ["}"]) + "\n"
    assert len(text) < LIMIT, f"{len(text)} characters"
    path = os.path.normpath(os.path.join(HERE, "..", "..", "src", "shared", "Data", "Clips", "life.luau"))
    with open(path, "w", newline="\n") as f:
        f.write(text)
    print(f"{path}: {len(CLIPS)} clips, {len(text)} characters")


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--export" in args:
        export()
    else:
        for c in load([a for a in args if a != "--check"]).values():
            print("\n".join(M.report(c)) + "\n")
