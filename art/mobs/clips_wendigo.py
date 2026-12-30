"""Wild Wendigo: slow and too quiet, head tilted, the lamp swinging behind every move. claw: stands up to its whole height
with one arm thrown back, rakes, turns through and rakes with the other. lunge: drops on all fours, still, then leaps."""
from math import cos, pi, sin

import home
from biped import Biped
from hurt import reactions
from loose import swing

STANCE = {
    "hips": (0, -.30, .16, -20, -8, 0), "chest": (-26, -4, 2), "head": (-4, 4, 9), "gaze": (1,),
    "right": ((1.05, -1.42, -1.00), (.10, .10, -1)), "left": ((-1.12, -1.30, -1.25), (-.10, .15, -1)),
    "grip": (0,), "grip_at": (.4,), "ride": (0,),
    "right_foot": (.50, .42, 0, -18, 0), "left_foot": (-.46, -.36, 0, 10, 0),
    "right_elbow": (1, .2, 1), "left_elbow": (-1, .2, 1), "right_knee": (.35, 0, -1), "left_knee": (-.35, 0, -1),
}


def make(joints):
    m = Biped(joints, stance=STANCE, extras=("Jaw", "Flap"), kind="wendigo", ball=.36, plumb=("Lamp",), sizes={
        "UpperTorso": (1.5, 1.9, 1.2), "LowerTorso": (1.0, .6, .8), "Head": (.8, .8, 1.4), "RightHand": (.4, .6, .5), "LeftHand": (.4, .6, .5)})
    m.sink, m.props = {"Head": .75, "UpperTorso": .08}, ("Head", "Jaw")
    clips = []

    def add(c):
        clips.append(c)
        return c

    def jaw(c, *keys):
        for f, a in keys:
            c.extra("Jaw", f, (-a, 0, 0))

    def idle(f):
        t = 2 * pi * f / 216
        s = STANCE
        b = sin(2 * t)
        # the head tips over to one side, waits, and rights itself
        tip = max(0, min(1, 1.8 * sin(t - .6)))
        return {"hips": (.05 * sin(t), -.30 - .03 * b, .16, -20 - b, -8 + 3 * sin(t), sin(t)), "chest": (-26 + 4 * sin(2 * t - .5), -4 - 4 * sin(t), 2), "head": (-4 - 3 * sin(2 * t - .9), 4 + 12 * sin(t - .5), 9 - 32 * tip),
                "right": ((1.05, -1.42 + .05 * sin(2 * t - .6), -1.00 + .05 * sin(t)), (.10, .10 + .15 * sin(2 * t - 1), -1)), "left": ((-1.12, -1.30 + .06 * sin(2 * t - .8), -1.25 - .05 * sin(t)), (-.10, .15 + .2 * sin(2 * t - 1.3), -1))}
    c = add(m.made("idle", 216, idle))
    jaw(c, (0, 3), (60, 11), (108, 3), (165, 13), (216, 3))

    def leg(p, stride, duty, lift, side, wide, turn):
        p %= 1
        reach = stride * duty
        if p < duty:
            x = p / duty
            return (side * wide, -reach / 2 + reach * x, 0, turn, max(0, (x - .66) / .34) ** 1.5 * 38)
        x = (p - duty) / (1 - duty)
        return (side * wide, swing(stride, duty, x), lift * max(0, sin(pi * x)) ** .85, turn * (1 - .3 * sin(pi * x)), 38 * max(0, 1 - x * 2.4))

    def walk(f):
        p = f / 66
        t = 2 * pi * p
        return {"hips": (.10 * sin(t), -.40 + .07 * cos(2 * t - 2.4), .10, -24, 11 * cos(t), 3 * sin(t)), "chest": (-28 + 3 * cos(2 * t - 1.8), -17 * cos(t - .4), -5 * sin(t - .3)),
                "head": (-2 - 2 * cos(2 * t - 1.2), 0, 8 + 5 * sin(t)),
                "right": ((1.0, -1.45 + .12 * abs(cos(t)), -1.05 - .60 * cos(t - .35)), (.05, .15 - .3 * cos(t), -1)), "left": ((-1.0, -1.45 + .12 * abs(cos(t)), -1.05 + .60 * cos(t - .35)), (-.05, .15 + .3 * cos(t), -1)),
                "left_foot": leg(p, 2.9, .60, .46, -1, .30, 6), "right_foot": leg(p + .5, 2.9, .60, .46, 1, .30, -6)}
    c = add(m.made("walk", 66, walk))
    c.stride = 2.9
    jaw(c, (0, 5), (66, 5))

    def run(f):
        p = f / 36
        t = 2 * pi * p
        # bent double, the claws rake the ground in turn
        return {"hips": (.06 * sin(t), -.44 + .15 * cos(2 * t - 2.9), .25, -44, 15 * cos(t), 4 * sin(t)), "chest": (-20 + 5 * cos(2 * t - 2.4), -26 * cos(t - .4), -5 * sin(t - .3)), "head": (4 + 3 * cos(2 * t - 2), 0, 3 * sin(t)),
                "right": ((1.02, -1.55 + .45 * max(0, cos(t - .3)), -1.35 - 1.0 * cos(t - .3)), (0, .35, -1)), "left": ((-1.02, -1.55 + .45 * max(0, -cos(t - .3)), -1.35 + 1.0 * cos(t - .3)), (0, .35, -1)),
                "left_foot": leg(p, 5.0, .34, .74, -1, .30, 4), "right_foot": leg(p + .5, 5.0, .34, .74, 1, .30, -4)}
    c = add(m.made("run", 36, run))
    c.stride = 5.0
    jaw(c, (0, 16), (18, 9), (36, 16))

    # ------------------------------------------------ claw: right at 39, left at 63
    c = add(m.clip("attack_claw", 114))
    c.guard(0)
    c.key(6, "out", hips=(-.05, -.42, .20, -20, -6, 0), chest=(-32, 0, 0), head=(-6, 0, 4))
    c.key(15, "out", hips=(.10, -.12, .34, 6, -34, 4), chest=(12, -36, 8), head=(-4, 6, -16), left=((-1.0, .10, -1.70), (0, .6, -1)), right_foot=(.62, .62, 0, -34, 0))
    c.key(17, "out", right=((1.95, 1.95, .95), (.4, .8, .5), (.35, .75, .55)))
    c.key(30, "linear", hips=(.12, -.10, .40, 8, -38, 5), chest=(15, -40, 9), head=(-4, 8, -20), right=((1.95, 2.05, 1.10), (.4, .8, .5), (.30, .80, .5)), left=((-.95, .05, -1.75), (0, .6, -1)))
    c.key(30, left_foot=(-.46, -.36, 0, 10, 0), right_foot=(.62, .62, 0, -34, 0))
    c.key(33, "in", hips=(.06, -.20, .15, -4, -20, 2), chest=(2, -24, 4))
    c.key(36, "linear", right=((1.75, 1.35, -1.75), (-.3, .5, -1), (.1, .3, -1)), left_foot=(-.50, -.95, .26, 8, 0))
    c.key(39, "linear", hips=(-.05, -.50, -.30, -24, 18, -3), chest=(-24, 26, -6), head=(2, -8, 6), right=((.10, -.75, -3.30), (-1, 0, -.4), (0, -.45, -1)), left_foot=(-.52, -1.20, 0, 8, 0), right_foot=(.62, .62, 0, -34, 24))
    c.key(43, "out", right=((-1.35, -1.55, -1.95), (-1, 0, .2), (-.3, -1, -.4)), left=((-1.55, -.60, .50), (-.4, .4, 1)))
    c.key(46, "out", hips=(-.12, -.52, -.30, -22, 34, -4), chest=(-18, 34, -8), head=(4, -22, 8))
    # the turn carries the other arm up behind it
    c.key(54, "inout", hips=(-.12, -.30, -.10, -4, 40, -4), chest=(4, 42, -8), head=(-2, -26, 14), left=((-1.95, 1.85, .60), (-.4, .8, .5), (-.35, .8, .4)))
    c.key(56, right=((.95, -.60, -1.0), (0, .3, -1)))
    c.key(48, left_foot=(-.52, -1.20, 0, 8, 0), right_foot=(.62, .62, 0, -34, 24))
    c.key(60, "linear", left=((-1.75, 1.30, -1.90), (.3, .5, -1), (-.1, .3, -1)), right_foot=(.52, -.95, .30, -10, 0))
    c.key(63, "linear", hips=(.08, -.58, -.55, -28, -20, 3), chest=(-28, -28, 6), head=(2, 10, -4), left=((-.05, -.85, -3.60), (1, 0, -.4), (0, -.45, -1)), right_foot=(.52, -1.45, 0, -8, 0), left_foot=(-.52, -1.20, 0, 8, 12))
    c.key(67, "out", left=((1.35, -1.65, -2.05), (1, 0, .2), (.3, -1, -.4)), right=((1.60, -.75, .40), (.4, .3, 1)))
    c.key(70, "out", hips=(.12, -.62, -.50, -26, -36, 4), chest=(-24, -36, 8), head=(4, 24, -8))
    c.key(82, "inout", hips=(.06, -.52, -.30, -24, -20, 2), chest=(-32, -18, 4), head=(-4, 10, 6), left=((-.50, -1.50, -1.75), (.4, .1, -1)), right=((1.35, -1.30, -.60), (.2, .1, -1)))
    c.key(80, right_foot=(.52, -1.45, 0, -8, 0), left_foot=(-.52, -1.20, 0, 8, 12))
    c.key(91, right_foot=(.50, .10, 0, -16, 0), left_foot=(-.52, -1.20, 0, 8, 0))
    c.key(102, left_foot=(-.46, -.36, 0, 10, 0), right_foot=(.50, .10, 0, -16, 0))
    c.key(109, right_foot=STANCE["right_foot"])
    c.guard(114, "inout")
    c.mark("release", 33).mark("hit1", 39).mark("hit2", 63).mark("trail_on", 35).mark("trail_off", 68).mark("recover", 76)
    jaw(c, (0, 3), (15, 26), (30, 34), (39, 6), (46, 14), (55, 32), (63, 6), (82, 18), (114, 3))

    # ------------------------------------------------ lunge
    c = add(m.clip("attack_lunge", 138))
    c.guard(0)
    c.key(6, "out", hips=(0, -.06, .20, 0, 0, 0), chest=(6, 0, 0), head=(4, 0, 0), right=((1.45, -.10, -1.1), (.2, .5, -1)), left=((-1.45, -.10, -1.1), (-.2, .5, -1)))
    down = dict(hips=(0, -.92, .62, -66, 0, 0), chest=(-8, 0, 0), head=(-6, 0, 0), right=((1.10, -2.45, -1.72), (.1, .1, -1), (.1, -.55, -1)), left=((-1.10, -2.45, -1.95), (-.1, .1, -1), (-.1, -.55, -1)))
    c.key(17, "in", **down)
    c.key(10, right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"])
    c.key(17, right_foot=(.66, .55, 0, -26, 10), left_foot=(-.66, .30, 0, 22, 10))
    # completely still but for the head, which turns over
    c.key(28, "out", hips=(0, -1.02, .82, -62, 0, 0), chest=(-4, 0, 0), head=(-8, 0, 24))
    c.key(42, "linear", hips=(0, -1.10, 1.02, -60, 0, 0), chest=(0, 0, 0), head=(-10, 0, 34), right=((1.15, -2.45, -1.95), (.1, .1, -1), (.1, -.55, -1)), left=((-1.15, -2.45, -2.15), (-.1, .1, -1), (-.1, -.55, -1)))
    c.key(42, right_foot=(.66, .55, 0, -26, 16), left_foot=(-.66, .30, 0, 22, 16))
    c.key(48, "in", hips=(0, -.45, .10, -48, 0, 0), chest=(4, 0, 0), head=(8, 0, 4), right_foot=(.60, .60, 0, -20, 44), left_foot=(-.60, .40, 0, 16, 44))
    c.key(53, "linear", right=((1.25, .45, -1.95), (.2, .7, -1), (.2, .2, -1)), left=((-1.25, .45, -1.95), (-.2, .7, -1), (-.2, .2, -1)), right_foot=(.46, 1.10, .85, -10, 40), left_foot=(-.46, .95, .75, 8, 40))
    c.key(60, "out", hips=(0, 1.15, -.10, -36, 0, 0), chest=(16, 0, 0), head=(-4, 0, 0), right=((1.95, 2.75, -1.0), (.2, .9, -.2), (.2, 1, -.4)), left=((-1.95, 2.75, -1.0), (-.2, .9, -.2), (-.2, 1, -.4)))
    c.key(68, "in", hips=(0, .80, -.05, -28, 0, 0), chest=(14, 0, 0), right=((2.0, 2.65, -1.15), (.2, .9, -.2), (.2, 1, -.4)), left=((-2.0, 2.65, -1.15), (-.2, .9, -.2), (-.2, 1, -.4)), right_foot=(.48, .20, .95, -10, 10), left_foot=(-.48, .05, .90, 8, 10))
    c.key(75, "linear", hips=(0, -.92, -.10, -52, 0, 0), chest=(-26, 0, 0), head=(6, 0, 0), right=((.80, -2.32, -3.15), (0, .1, -1), (0, -.35, -1)), left=((-.80, -2.32, -3.15), (0, .1, -1), (0, -.35, -1)), right_foot=(.62, -.10, 0, -22, 0), left_foot=(-.62, -.30, 0, 18, 0))
    c.key(79, "out", hips=(0, -1.12, -.05, -56, 0, 0), chest=(-28, 0, 0), head=(-2, 0, 0))
    # tears the claws back towards itself
    c.key(92, "inout", hips=(0, -.90, .25, -44, 0, 0), chest=(-26, 0, 0), head=(0, 0, 10), right=((.95, -2.45, -1.30), (.1, .1, -1), (0, -.8, -1)), left=((-.95, -2.45, -1.30), (-.1, .1, -1), (0, -.8, -1)))
    c.key(100, right_foot=(.62, -.10, 0, -22, 0), left_foot=(-.62, -.30, 0, 18, 0))
    c.key(112, "inout", hips=(0, -.46, .20, -28, -4, 0), chest=(-30, 0, 0), head=(-4, 0, 14), right_foot=(.50, .42, 0, -18, 0), left_foot=(-.62, -.30, 0, 18, 0))
    c.key(122, left_foot=STANCE["left_foot"])
    c.guard(138, "inout")
    c.mark("release", 48).mark("hit1", 75).mark("trail_on", 69).mark("trail_off", 79).mark("recover", 90)
    jaw(c, (0, 3), (17, 8), (40, 22), (52, 38), (70, 40), (76, 6), (94, 20), (138, 3))

    # ------------------------------------------------ quake: up to its whole height, both arms over the antlers, then down
    c = add(m.clip("attack_quake", 150))
    c.guard(0)
    c.key(8, "out", hips=(0, -.62, .20, -28, 0, 0), chest=(-30, 0, 0), head=(-8, 0, 0))
    c.key(10, right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"])
    c.key(20, right_foot=(.80, .20, 0, -26, 0), left_foot=(-.80, -.10, 0, 22, 0))
    c.key(34, "out", hips=(0, -.06, .25, 8, 0, 0), chest=(20, 0, 0), head=(16, 0, 0), right=((1.70, 2.70, -.30), (.2, .9, .2), (.2, .4, -1)), left=((-1.70, 2.70, -.30), (-.2, .9, .2), (-.2, .4, -1)))
    c.key(74, "linear", hips=(0, -.02, .34, 14, 0, 0), chest=(28, 0, 0), head=(24, 0, 12), right=((1.55, 3.05, .35), (.2, .9, .4), (.2, .3, -1)), left=((-1.55, 3.05, .35), (-.2, .9, .4), (-.2, .3, -1)))
    c.key(84, "in", hips=(0, -.02, .05, 6, 0, 0), chest=(16, 0, 0), head=(6, 0, 0), right=((1.20, 3.10, -1.00), (.1, .9, -.4), (0, .2, -1)), left=((-1.20, 3.10, -1.00), (-.1, .9, -.4), (0, .2, -1)))
    slam = dict(hips=(0, -1.02, -.20, -46, 0, 0), chest=(-22, 0, 0), head=(30, 0, 0), right=((.95, -2.40, -2.70), (.1, .1, -1), (0, -.5, -1)), left=((-.95, -2.40, -2.70), (-.1, .1, -1), (0, -.5, -1)))
    c.key(90, "linear", **slam)
    c.key(95, "out", hips=(0, -1.10, -.20, -48, 0, 0), head=(20, 0, 0))
    c.key(114, "inout", hips=(0, -.96, -.10, -42, 0, 0), chest=(-22, 0, 0), head=(14, 0, 12))
    c.key(114, right=((.95, -2.40, -2.60), (.1, .1, -1), (0, -.5, -1)), left=((-.95, -2.40, -2.60), (-.1, .1, -1), (0, -.5, -1)))
    c.key(132, right_foot=(.80, .20, 0, -26, 0), left_foot=(-.80, -.10, 0, 22, 0))
    c.key(144, right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"])
    c.guard(150, "inout")
    c.mark("release", 84).mark("hit1", 90).mark("trail_on", 85).mark("trail_off", 93).mark("recover", 114)
    jaw(c, (0, 3), (30, 34), (50, 44), (74, 40), (90, 6), (100, 26), (150, 3))

    reactions(m, add, STANCE, wide=.90, arm=2.3, foot=.45, lie_hips=-1.45, low=-1.0)
    # struck from behind he bows, and his antlers would plough the ground
    back = next(c for c in clips if c.name == "hit_heavy_back")
    back.key(2, "expo", head=(14, -16, 9))
    home.wendigo(m, add, jaw, STANCE)
    return m, clips
