"""Thorn Golem: everything he does starts in the feet and arrives late in the fists. Asleep he is a gate with nobody in it.
Every attack has its own sign: sweep one arm far out behind him, pound both fists over the arch, stomp one knee high,
boulder a hand deep in the ground, call his back turned to the sky, spines both arms spread like a cross, heart the open
gate. The clock on his back stands at a quarter to; it moves on with every phase and strikes twelve in the heart attack.
phase2 and phase3 take the place of the same joints in every clip without the mark own; phase3 holds all of phase2."""
from math import cos, pi, sin

from biped import Biped
from hurt import shifted
from loose import swing

STANCE = {
    "hips": (0, -.22, .06, -10, -8, 0), "chest": (-16, -4, 0), "head": (12, 4, 0), "gaze": (1,),
    "right": ((1.95, -1.72, -.55), (.12, .05, -1)), "left": ((-1.90, -1.62, -.95), (-.12, .05, -1)),
    "grip": (0,), "grip_at": (.4,), "ride": (0,),
    "right_foot": (.80, .30, 0, -16, 0), "left_foot": (-.76, -.32, 0, 10, 0),
    "right_elbow": (1, .1, .7), "left_elbow": (-1, .1, .7), "right_knee": (.4, 0, -1), "left_knee": (-.4, 0, -1),
}
GROUND = -2.66      # a fist that rests on the floor
# briars standing up, 1 and 3 on his left
BRIAR = {1: (-150, 0, -34), 2: (-143, 0, 38), 3: (-112, 0, -66), 4: (-118, 0, 60)}
DOOR, AJAR, SPLIT, DROP = 112, 24, 15, -84
QUARTER, TEN, FIVE, TWELVE = 90, 60, 30, 0


def make(joints):
    m = Biped(joints, stance=STANCE, extras=("Jaw", "Flap"), kind="thorn_golem", ball=.62, sizes={
        "UpperTorso": (2.0, 1.9, 1.5), "LowerTorso": (1.6, .7, 1.2), "Head": (.9, .9, .9), "RightHand": (.8, .6, .9), "LeftHand": (.8, .6, .9)})
    m.skip = ("Briar", "Pods", "Bolt", "Arch", "HandLong", "HandShort", "Heart", "Chest", "Flap")
    clips, s = [], STANCE
    h, c0, d0, rf, lf = s["hips"], s["chest"], s["head"], s["right_foot"], s["left_foot"]

    def add(c):
        clips.append(c)
        return c

    def new(name, length, start=True):
        c = add(m.clip(name, length))
        if start:
            c.guard(0)
        return c

    # ---- what the gate does by itself
    def doors(c, f, left, right=None, ease="inout"):
        c.extra("ChestLeft", f, (0, left, 0), ease)
        c.extra("ChestRight", f, (0, -(left if right is None else right), 0), ease)

    def arch(c, f, left, right=None, ease="inout", fall=0):
        c.extra("ArchLeft", f, (fall, 0, left), ease)
        c.extra("ArchRight", f, (-fall * .6, 0, -(left if right is None else right)), ease)

    def briars(c, f, w, ease="inout", late=0, only=(1, 2, 3, 4)):
        for i in only:
            p, y, r = BRIAR[i]
            c.extra(f"Briar{i}", f + late * (0, 1, 2, 3)[i - 1], (p * w, y * w, r * w), ease)

    def clock(c, f, at, ease="linear", short=8):
        c.extra("HandLong", f, (0, 0, at), ease)
        c.extra("HandShort", f, (0, 0, short + at / 12), ease)

    def tick(c, f, at, by=6):
        """It tries to go on and falls back: his time stands still."""
        clock(c, f, at)
        clock(c, f + 3, at - by, "out")
        clock(c, f + 12, at - by * .8)
        clock(c, f + 16, at + 1.5, "in")
        clock(c, f + 20, at)

    def beat(c, f, strong=1.0, turn=0):
        c.extra("Heart", f, (0, turn, 0), "linear")
        c.extra("Heart", f + 4, (7 * strong, turn + 24 * strong, 9 * strong), "out")
        c.extra("Heart", f + 16, (0, turn, 0), "inout")

    def jaw(c, *keys):
        for f, a in keys:
            c.extra("Jaw", f, (-a, 0, 0))

    def pods(c, *keys):
        for f, a, b in keys:
            c.extra("Pods", f, (a, 0, b))

    def state(c, f, phase):
        """The body of a phase, for the clips that move the gate themselves."""
        briars(c, f, 1 if phase > 1 else 0)
        doors(c, f, AJAR if phase > 2 else 0, AJAR * .7 if phase > 2 else 0)
        arch(c, f, SPLIT if phase > 2 else 0, SPLIT * .8 if phase > 2 else 0)
        c.extra("Bolt", f, (0, 0, DROP if phase > 2 else 0))
        clock(c, f, (QUARTER, TEN, FIVE)[phase - 1])

    # ------------------------------------------------ loops
    def idle(f):
        t = 2 * pi * f / 240
        b, slow = sin(2 * t), sin(t)
        look = max(0, sin(t - .8)) ** 2 - max(0, sin(t - .8 + pi)) ** 2
        return {"hips": (.05 * slow, -.22 - .035 * b, .06, -10 - b, -8 + 2 * slow, -1.2 * slow), "chest": (-16 + 3.5 * sin(2 * t - .5), -4 - 3 * slow, 1.5 * slow),
                "head": (12 - 3 * sin(2 * t - .9), 4 + 13 * look, 4 * look),
                "right": ((1.95 + .04 * b, -1.72 + .05 * sin(2 * t - .7), -.55), (.12, .05 + .08 * sin(2 * t - 1.2), -1)),
                "left": ((-1.90 - .04 * b, -1.62 + .06 * sin(2 * t - .8), -.95 - .05 * slow), (-.12, .05 + .08 * sin(2 * t - 1.3), -1))}
    c = add(m.made("idle", 240, idle))
    jaw(c, (0, 2), (60, 9), (120, 2), (180, 10), (240, 2))
    pods(c, (0, 2, 2), (60, 5, -3), (120, 2, 2), (180, 5, -2), (240, 2, 2))
    for f in (20, 80, 140, 200):
        tick(c, f, QUARTER)
        beat(c, f)
    clock(c, 0, QUARTER)
    clock(c, 240, QUARTER)

    def leg(p, stride, duty, lift, side, wide, turn):
        p %= 1
        reach = stride * duty
        if p < duty:
            x = p / duty
            return (side * wide, -reach / 2 + reach * x, 0, turn, max(0, (x - .70) / .30) ** 1.5 * 30)
        x = (p - duty) / (1 - duty)
        return (side * wide, swing(stride, duty, x), lift * max(0, sin(pi * x)) ** .8, turn * (1 - .3 * sin(pi * x)), 30 * max(0, 1 - x * 2.4))

    # the whole house leans over the foot it stands on before the other one may go
    def walk(f):
        p = f / 78
        t = 2 * pi * p
        thud = cos(2 * t - 2.2)
        return {"hips": (.20 * sin(t), -.30 + .09 * thud, 0, -12 - 1.5 * thud, 12 * cos(t), 6 * sin(t)), "chest": (-16 + 3 * cos(2 * t - 1.6), -20 * cos(t - .4), -8 * sin(t - .35)),
                "head": (12 - 3 * cos(2 * t - 1.0), 0, 3 * sin(t - .5)),
                "right": ((1.95 + .08 * sin(t), -1.70 + .14 * abs(cos(t - .4)), -.40 - .75 * cos(t - .45)), (.12, .05 - .35 * cos(t - .6), -1)),
                "left": ((-1.95 + .08 * sin(t), -1.70 + .14 * abs(cos(t - .4)), -.40 + .75 * cos(t - .45)), (-.12, .05 + .35 * cos(t - .6), -1)),
                "left_foot": leg(p, 2.9, .62, .50, -1, .70, 8), "right_foot": leg(p + .5, 2.9, .62, .50, 1, .70, -8)}
    c = add(m.made("walk", 78, walk))
    c.stride = 2.9
    c.mark("step1", 4).mark("step2", 43)
    jaw(c, (0, 3), (39, 8), (78, 3))
    pods(c, (0, 4, 9), (20, 10, 0), (39, 4, -9), (59, 10, 0), (78, 4, 9))
    clock(c, 0, QUARTER)
    # the tower and the point of the arch give a little at every step
    for f, a in ((0, 0), (6, 1.6), (14, -.4), (24, 0), (45, 1.6), (53, -.4), (63, 0), (78, 0)):
        arch(c, f, a * .5, a)

    def run(f):
        p = f / 44
        t = 2 * pi * p
        thud = cos(2 * t - 2.7)
        return {"hips": (.12 * sin(t), -.34 + .17 * thud, 0, -26 - 2 * thud, 15 * cos(t), 5 * sin(t)), "chest": (-20 + 5 * cos(2 * t - 2.0), -26 * cos(t - .4), -7 * sin(t - .35)),
                "head": (26 - 4 * cos(2 * t - 1.4), 0, 3 * sin(t)),
                "right": ((1.95, -1.45 + .35 * abs(cos(t - .4)), -.70 - 1.15 * cos(t - .45)), (.12, .1 - .45 * cos(t - .6), -1)),
                "left": ((-1.95, -1.45 + .35 * abs(cos(t - .4)), -.70 + 1.15 * cos(t - .45)), (-.12, .1 + .45 * cos(t - .6), -1)),
                "left_foot": leg(p, 3.7, .44, .72, -1, .66, 6), "right_foot": leg(p + .5, 3.7, .44, .72, 1, .66, -6)}
    c = add(m.made("run", 44, run))
    c.stride = 3.7
    c.mark("step1", 2).mark("step2", 24)
    jaw(c, (0, 14), (22, 6), (44, 14))
    pods(c, (0, 14, 10), (11, 26, 0), (22, 14, -10), (33, 26, 0), (44, 14, 10))
    clock(c, 0, QUARTER)
    for f, a in ((0, 0), (5, 2.4), (13, 0), (27, 2.4), (35, 0), (44, 0)):
        arch(c, f, a * .5, a)

    # ------------------------------------------------ attacks
    # sweep: the right arm goes back behind the tower, the left fist takes the weight, then the hips pull it through
    c = new("attack_sweep", 132)
    c.key(8, "out", hips=(.10, -.34, .10, -12, 8, 0), chest=(-18, 10, 0))
    c.key(14, right_foot=(.95, .62, 0, -30, 0), left_foot=lf)
    c.key(28, "inout", hips=(.24, -.42, .26, -4, -30, 5), chest=(-8, -46, 10), head=(6, 34, -4), right=((3.05, .20, 1.75), (.8, .1, .5)), left=((-1.35, -1.30, -1.75), (-.1, .1, -1)))
    c.key(48, "linear", hips=(.28, -.46, .30, -2, -36, 6), chest=(-6, -52, 12), head=(4, 40, -5), right=((2.90, .42, 2.00), (.8, .1, .6)))
    c.key(51, left_foot=lf)
    c.hit(60, hips=(-.06, -.62, -.36, -22, 14, -3), chest=(-24, 16, -6), head=(18, -14, 2), right=((2.05, -1.45, -4.15), (-.6, -.1, -.9)), left=((-2.30, -1.20, .10), (-.4, .1, -1)))
    c.key(58, left_foot=(-.86, -.80, 0, 16, 0))
    c.key(66, "linear", hips=(-.18, -.60, -.38, -20, 34, -5), chest=(-22, 38, -10), right=((-1.10, -1.45, -4.10), (-.9, -.05, -.1)))
    c.key(74, "out", hips=(-.24, -.56, -.34, -16, 44, -6), chest=(-16, 50, -12), head=(12, -34, 4), right=((-2.95, -1.05, -2.45), (-.9, .1, .5)), left=((-2.50, -.90, .55), (-.6, .1, -.8)))
    c.key(92, "linear", hips=(-.24, -.54, -.32, -16, 45, -6), chest=(-18, 51, -12), right=((-2.80, -1.15, -2.35), (-.9, .1, .5)), right_foot=(.95, .62, 0, -30, 14))
    c.mark("release", 51).mark("trail_on", 53).mark("trail_off", 72).mark("recover", 92)
    c.key(112, "inout", hips=(-.05, -.36, -.05, -14, 10, 0), chest=(-20, 12, 0), head=(12, -4, 0), right=((1.35, -1.75, -1.60), (-.1, 0, -1)), left=((-1.95, -1.60, -.50), (-.1, .05, -1)))
    c.key(100, left_foot=(-.86, -.80, 0, 16, 0), right_foot=(.95, .62, 0, -30, 14))
    c.key(114, right_foot=rf)
    c.key(126, left_foot=lf)
    c.guard(132, "inout")
    jaw(c, (0, 2), (28, 12), (50, 16), (60, 34), (80, 14), (132, 2))
    pods(c, (0, 2, 2), (28, 6, -16), (48, 4, -8), (62, 10, 30), (76, 4, -16), (92, 4, 6), (132, 2, 2))
    for f, a, b in ((0, 0, 0), (52, 0, 0), (62, 4, -2), (72, -2, 4), (84, 0, 0)):
        arch(c, f, a, b)

    # pound: both fists over the arch at 0.6, the whole house hangs there, then it comes down
    c = new("attack_pound", 192)
    c.key(12, "out", hips=(0, -.66, .10, -26, 0, 0), chest=(-30, 0, 0), head=(18, 0, 0), right=((1.55, -2.10, -.75), (.1, 0, -1)), left=((-1.55, -2.10, -.75), (-.1, 0, -1)))
    c.key(20, left_foot=(-.84, -.10, 0, 14, 0), right_foot=(.84, .10, 0, -14, 0))
    up = dict(right=((1.62, 3.72, -.60), (-.1, .3, 1)), left=((-1.62, 3.72, -.60), (.1, .3, 1)))
    c.key(36, "out", hips=(0, -.02, .16, 9, 0, 0), chest=(14, 0, 0), head=(-26, 0, 0), **up)
    c.key(62, "linear", hips=(0, .0, .22, 11, 0, 1), chest=(18, 0, 1), head=(-30, 0, 0), right=((1.58, 3.72, -.30), (-.1, .2, 1)), left=((-1.58, 3.72, -.30), (.1, .2, 1)))
    c.key(87, "linear", hips=(0, .02, .28, 13, 0, -1), chest=(21, 0, -1), head=(-34, 0, 0), right=((1.55, 3.68, -.10), (-.1, .1, 1)), left=((-1.55, 3.68, -.10), (.1, .1, 1)))
    c.key(87, right_foot=(.84, .10, 0, -14, 16), left_foot=(-.84, -.10, 0, 14, 12))
    c.key(93, "in", hips=(0, -.18, -.20, -12, 0, 0), chest=(0, 0, 0), head=(-10, 0, 0), right=((1.35, 2.7, -2.0), (-.1, .8, -.6)), left=((-1.35, 2.7, -2.0), (.1, .8, -.6)))
    c.key(97, left_foot=(-.90, -1.05, 0, 14, 0))
    c.hit(99, hips=(0, -.80, -1.00, -46, 0, 0), chest=(-34, 0, 0), head=(40, 0, 0), right=((.62, GROUND, -3.85), (0, 0, -1), (0, -1, -.25)), left=((-.62, GROUND, -3.85), (0, 0, -1), (0, -1, -.25)), path="root")
    c.key(99, right_foot=(.84, .10, 0, -14, 34))
    c.key(103, "out", hips=(0, -.86, -1.02, -49, 0, 0), chest=(-37, 0, 0), right=((.66, GROUND, -3.85), (0, 0, -1), (0, -1, -.25)), left=((-.66, GROUND, -3.85), (0, 0, -1), (0, -1, -.25)), path="root")
    c.key(132, "linear", hips=(0, -.88, -.98, -45, 0, 0), chest=(-34, 0, 0), head=(30, 0, 0), right=((.66, GROUND, -3.80), (0, 0, -1), (0, -1, -.25)), left=((-.66, GROUND, -3.80), (0, 0, -1), (0, -1, -.25)), path="root")
    c.mark("release", 90).mark("trail_on", 91).mark("trail_off", 101).mark("recover", 132)
    # one fist after the other lets go of the ground
    c.key(150, "inout", hips=(0, -.58, -.45, -30, 8, 0), chest=(-32, 10, 0), head=(26, -8, 0), right=((1.45, -2.0, -2.2), (0, 0, -1)), left=((-1.05, GROUND, -3.05), (0, 0, -1), (0, -1, -.2)), path="root")
    c.key(146, right_foot=(.84, .10, 0, -14, 34), left_foot=(-.90, -1.05, 0, 14, 0))
    c.key(164, right_foot=rf)
    c.key(170, "inout", hips=(0, -.36, -.05, -14, -2, 0), chest=(-22, -2, 0), head=(14, 2, 0), left=((-1.75, -1.85, -1.4), (-.1, 0, -1)))
    c.key(166, left_foot=(-.90, -1.05, 0, 14, 0))
    c.key(184, left_foot=lf)
    c.guard(192, "inout")
    jaw(c, (0, 2), (12, 4), (34, 26), (88, 32), (99, 4), (112, 20), (150, 10), (192, 2))
    pods(c, (0, 2, 2), (12, 24, 0), (36, -14, 0), (60, 0, 3), (88, 0, -3), (101, 46, 0), (116, 10, 0), (140, 20, 0), (192, 2, 2))
    for f, a in ((0, 0), (30, 0), (40, -2), (88, 0), (99, 0), (102, 6), (110, -1), (120, 1), (130, 0)):
        arch(c, f, a, a * 1.2)

    # hammer: begins as the pound does. Where the pound falls he lets one fist sink to the gate, looks down at you and
    # waits with the other high, then brings both down: whoever rolled on the pound's beat is caught
    c = new("attack_hammer", 240)
    c.key(12, "out", hips=(0, -.66, .10, -26, 0, 0), chest=(-30, 0, 0), head=(18, 0, 0), right=((1.55, -2.10, -.75), (.1, 0, -1)), left=((-1.55, -2.10, -.75), (-.1, 0, -1)))
    c.key(20, left_foot=(-.84, -.10, 0, 14, 0), right_foot=(.84, .10, 0, -14, 0))
    up = dict(right=((1.62, 3.72, -.60), (-.1, .3, 1)), left=((-1.62, 3.72, -.60), (.1, .3, 1)))
    c.key(36, "out", hips=(0, -.02, .16, 9, 0, 0), chest=(14, 0, 0), head=(-26, 0, 0), **up)
    c.key(62, "linear", hips=(0, .0, .22, 11, 0, 1), chest=(18, 0, 1), head=(-30, 0, 0), right=((1.58, 3.72, -.30), (-.1, .2, 1)), left=((-1.58, 3.72, -.30), (.1, .2, 1)))
    c.key(84, "inout", hips=(-.22, -.30, .10, -2, -14, 6), chest=(2, -20, 8), head=(10, 14, -4), right=((2.05, 3.55, .25), (-.1, -.1, 1)), left=((-1.05, -.55, -2.05), (.4, .1, -1)))
    c.key(108, "linear", hips=(-.24, -.36, .14, -2, -17, 7), chest=(0, -24, 9), head=(16, 16, -5), right=((2.20, 3.62, .45), (-.1, -.2, 1)), left=((-.95, -.45, -2.10), (.4, .1, -1)))
    c.key(126, "linear", hips=(-.26, -.40, .18, -1, -19, 8), chest=(-1, -26, 10), head=(18, 17, -6), right=((2.25, 3.68, .60), (-.1, -.3, 1)), left=((-.90, -.40, -2.10), (.4, .1, -1)))
    c.key(135, "linear", hips=(0, .02, .28, 13, 0, -1), chest=(21, 0, -1), head=(-34, 0, 0), right=((1.55, 3.68, -.10), (-.1, .1, 1)), left=((-1.55, 3.68, -.10), (.1, .1, 1)))
    c.key(135, right_foot=(.84, .10, 0, -14, 16), left_foot=(-.84, -.10, 0, 14, 12))
    c.key(141, "in", hips=(0, -.18, -.20, -12, 0, 0), chest=(0, 0, 0), head=(-10, 0, 0), right=((1.35, 2.7, -2.0), (-.1, .8, -.6)), left=((-1.35, 2.7, -2.0), (.1, .8, -.6)))
    c.key(145, left_foot=(-.90, -1.05, 0, 14, 0))
    c.hit(147, hips=(0, -.80, -1.00, -46, 0, 0), chest=(-34, 0, 0), head=(40, 0, 0), right=((.62, GROUND, -3.85), (0, 0, -1), (0, -1, -.25)), left=((-.62, GROUND, -3.85), (0, 0, -1), (0, -1, -.25)), path="root")
    c.key(147, right_foot=(.84, .10, 0, -14, 34))
    c.key(151, "out", hips=(0, -.86, -1.02, -49, 0, 0), chest=(-37, 0, 0), right=((.66, GROUND, -3.85), (0, 0, -1), (0, -1, -.25)), left=((-.66, GROUND, -3.85), (0, 0, -1), (0, -1, -.25)), path="root")
    c.key(180, "linear", hips=(0, -.88, -.98, -45, 0, 0), chest=(-34, 0, 0), head=(30, 0, 0), right=((.66, GROUND, -3.80), (0, 0, -1), (0, -1, -.25)), left=((-.66, GROUND, -3.80), (0, 0, -1), (0, -1, -.25)), path="root")
    c.mark("release", 138).mark("trail_on", 139).mark("trail_off", 149).mark("recover", 180)
    # one fist after the other lets go of the ground
    c.key(198, "inout", hips=(0, -.58, -.45, -30, 8, 0), chest=(-32, 10, 0), head=(26, -8, 0), right=((1.45, -2.0, -2.2), (0, 0, -1)), left=((-1.05, GROUND, -3.05), (0, 0, -1), (0, -1, -.2)), path="root")
    c.key(194, right_foot=(.84, .10, 0, -14, 34), left_foot=(-.90, -1.05, 0, 14, 0))
    c.key(212, right_foot=rf)
    c.key(218, "inout", hips=(0, -.36, -.05, -14, -2, 0), chest=(-22, -2, 0), head=(14, 2, 0), left=((-1.75, -1.85, -1.4), (-.1, 0, -1)))
    c.key(214, left_foot=(-.90, -1.05, 0, 14, 0))
    c.key(232, left_foot=lf)
    c.guard(240, "inout")
    jaw(c, (0, 2), (12, 4), (34, 26), (136, 32), (147, 4), (160, 20), (198, 10), (240, 2))
    pods(c, (0, 2, 2), (12, 24, 0), (36, -14, 0), (60, 0, 3), (136, 0, -3), (149, 46, 0), (164, 10, 0), (188, 20, 0), (240, 2, 2))
    for f, a in ((0, 0), (30, 0), (40, -2), (136, 0), (147, 0), (150, 6), (158, -1), (168, 1), (178, 0)):
        arch(c, f, a, a * 1.2)

    # stomp: over on the left leg, right knee up to the gate, a long breath, and the sole comes down flat
    c = new("attack_stomp", 168)
    c.key(10, "out", hips=(.20, -.40, .06, -12, -8, -4), chest=(-18, -4, -3), right=((2.1, -1.5, -.2), (.2, .05, -1)))
    c.key(12, right_foot=rf, left_foot=lf)
    high = (.98, -.72, 1.42, -14, -26)
    c.key(30, "inout", hips=(-.52, -.08, .22, 10, -10, 13), chest=(6, -6, 9), head=(-4, 8, -8), right=((2.75, .35, -.10), (.4, .3, -.8)), left=((-2.70, -.55, .30), (-.4, .2, -.8)), right_foot=high)
    c.key(64, "linear", hips=(-.56, -.02, .28, 13, -12, 15), chest=(10, -8, 11), head=(-6, 10, -10), right=((2.80, .75, .0), (.4, .4, -.7)), left=((-2.75, -.35, .35), (-.4, .2, -.8)), right_foot=(.98, -.76, 1.60, -14, -30))
    c.key(70, "in", right_foot=(.98, -.86, 1.0, -12, -8))
    c.hit(75, hips=(.16, -.74, -.26, -26, 4, -5), chest=(-28, 6, -4), head=(24, -4, 2), right=((3.05, -1.35, -1.05), (.4, -.1, -1)), left=((-2.95, -1.25, -1.15), (-.4, -.1, -1)), right_foot=(.95, -.92, 0, -12, 0))
    c.key(80, "out", hips=(.18, -.84, -.28, -30, 5, -6), chest=(-32, 7, -5), head=(26, -4, 2))
    c.key(108, "linear", hips=(.16, -.74, -.24, -26, 4, -5), chest=(-27, 6, -4), head=(20, -4, 2), right=((2.85, -1.55, -1.10), (.3, 0, -1)), left=((-2.75, -1.45, -1.15), (-.3, 0, -1)))
    c.key(108, right_foot=(.95, -.92, 0, -12, 0), left_foot=lf)
    c.mark("release", 66).mark("recover", 108)
    c.key(132, "inout", hips=(-.12, -.34, -.02, -14, -4, 2), chest=(-18, -2, 1), head=(14, 2, 0))
    c.key(140, right_foot=rf)
    c.guard(168, "inout")
    jaw(c, (0, 2), (30, 10), (64, 20), (75, 34), (100, 12), (168, 2))
    pods(c, (0, 2, 2), (30, -8, -14), (64, -6, -10), (78, 40, 4), (92, 8, 0), (110, 14, 0), (168, 2, 2))
    for f, a in ((0, 0), (66, 0), (75, 0), (78, 7), (86, -1), (96, 1.5), (106, 0)):
        arch(c, f, a, a * 1.3)

    # boulder: the arm goes into the ground to the elbow, the legs tear it out, the back throws it
    c = new("attack_boulder", 144)
    c.key(8, "out", hips=(.05, -.10, .12, 0, -10, 0), chest=(-4, -14, 4), right=((2.05, .10, -1.35), (.1, .6, -.8), (.2, -.4, -1)))
    c.key(10, right_foot=(.98, .55, 0, -26, 0), left_foot=(-.90, -.40, 0, 14, 0))
    c.key(18, "in", hips=(.22, -.72, -.12, -42, 10, -6), chest=(-32, 14, -8), head=(16, -10, 0), right=((1.80, -2.88, -1.85), (0, 0, -1), (0, -1, -.1)), left=((-1.95, -1.70, -1.55), (-.2, .1, -1)))
    c.mark("grab", 22)
    c.key(30, "linear", hips=(.26, -.76, -.10, -44, 12, -7), chest=(-33, 16, -9), right=((1.80, -2.95, -1.80), (0, 0, -1), (0, -1, -.1)))
    c.key(42, "out", hips=(.24, -.50, .20, -10, -14, 4), chest=(-12, -24, 6), head=(8, 16, 0), right=((2.75, -.60, -1.30), (.2, .7, -.7), (.4, .6, -1)), left=((-2.20, -.80, -1.55), (-.3, .1, -1)))
    c.key(52, "out", hips=(.30, -.24, .42, 8, -30, 8), chest=(12, -36, 12), head=(-2, 34, -6), right=((2.45, 2.60, .95), (.1, .2, 1), (.3, .9, .5)), left=((-1.75, .60, -2.05), (-.2, .4, -1)))
    c.key(66, "linear", hips=(.32, -.26, .48, 10, -34, 9), chest=(16, -40, 13), head=(-4, 38, -7), right=((2.40, 2.55, 1.25), (.1, .1, 1), (.3, .9, .7)), left=((-1.65, .75, -2.05), (-.2, .4, -1)))
    c.key(66, right_foot=(.98, .55, 0, -26, 10), left_foot=(-.90, -.40, 0, 14, 0))
    c.key(72, left_foot=(-.90, -1.00, 0, 12, 0))
    c.hit(75, hips=(-.06, -.46, -.58, -20, 18, -4), chest=(-18, 26, -8), head=(14, -20, 2), right=((1.20, .75, -4.05), (0, .5, -1), (-.1, .1, -1)), left=((-2.35, -.60, .30), (-.4, .1, -1)))
    c.key(75, right_foot=(.98, .55, 0, -26, 36))
    c.key(86, "out", hips=(-.12, -.62, -.70, -30, 36, -6), chest=(-28, 38, -10), head=(22, -32, 4), right=((-.55, -1.75, -3.65), (-.4, -.2, -1)), left=((-2.40, -.70, .75), (-.5, .1, -.8)))
    c.key(102, "linear", hips=(-.12, -.60, -.68, -29, 36, -6), chest=(-28, 37, -10), right=((-.45, -1.85, -3.50), (-.4, -.2, -1)))
    c.mark("release", 66).mark("trail_on", 68).mark("trail_off", 82).mark("recover", 100)
    c.key(104, right_foot=(.98, .55, 0, -26, 36), left_foot=(-.90, -1.00, 0, 12, 0))
    c.key(118, "inout", hips=(0, -.38, -.10, -16, 6, 0), chest=(-20, 8, 0), head=(14, -2, 0), right=((1.45, -1.80, -1.70), (0, 0, -1)), left=((-1.95, -1.60, -.55), (-.1, 0, -1)))
    c.key(120, right_foot=rf)
    c.key(134, left_foot=lf)
    c.guard(144, "inout")
    jaw(c, (0, 2), (18, 10), (34, 4), (50, 22), (66, 26), (76, 36), (100, 14), (144, 2))
    pods(c, (0, 2, 2), (20, 34, 8), (34, 24, 6), (50, -10, -14), (66, -4, -8), (80, 40, 16), (96, 18, 4), (144, 2, 2))
    for f, a in ((0, 0), (18, 0), (22, 4), (30, 0), (38, -2), (46, 0), (75, 0), (80, 4), (90, 0)):
        arch(c, f, a, a)

    # call: he bows until his back is a garden wall under the sky, shivers it from side to side, and heaves
    c = new("attack_call", 168)
    c.key(12, "out", hips=(0, -.10, .12, 0, 0, 0), chest=(-2, 0, 0), head=(-6, 0, 0), right=((2.25, -1.2, -.35), (.2, .1, -1)), left=((-2.25, -1.2, -.65), (-.2, .1, -1)))
    c.key(14, right_foot=(.90, .30, 0, -18, 0), left_foot=(-.90, -.20, 0, 16, 0))
    bow = dict(hips=(0, -.84, -.02, -44, 0, 0), chest=(-40, 0, 0), head=(-6, 0, 0))
    c.key(30, "inout", **bow, right=((1.75, GROUND, -2.25), (0, 0, -1), (0, -1, -.1)), left=((-1.75, GROUND, -2.35), (0, 0, -1), (0, -1, -.1)))
    for i, f in enumerate(range(36, 78, 6)):
        w = (1 if i % 2 else -1) * (.5 + .5 * i / 6)
        c.key(f, "inout", path="root", hips=(.13 * w, -.84 - .01 * i, -.02, -44, 5 * w, 7 * w), chest=(-40 - i, 9 * w, 11 * w), head=(-6, -10 * w, -14 * w),
              right=((1.75, GROUND, -2.25), (0, 0, -1), (0, -1, -.1)), left=((-1.75, GROUND, -2.35), (0, 0, -1), (0, -1, -.1)))
    c.key(80, "in", hips=(0, -.86, -.02, -48, 0, 0), chest=(-48, 0, 0), head=(-10, 0, 0), right=((1.75, GROUND, -2.25), (0, 0, -1), (0, -1, -.1)), left=((-1.75, GROUND, -2.35), (0, 0, -1), (0, -1, -.1)), path="root")
    c.hit(90, hips=(0, -.02, .26, 12, 0, 0), chest=(22, 0, 0), head=(8, 0, 0), right=((3.00, 1.35, .15), (.7, .5, .2)), left=((-3.00, 1.35, .05), (-.7, .5, .2)))
    c.key(96, "out", hips=(0, .02, .30, 14, 0, 0), chest=(25, 0, 0), head=(12, 0, 0), right=((2.95, 1.70, .40), (.7, .5, .3)), left=((-2.95, 1.70, .30), (-.7, .5, .3)))
    c.key(120, "linear", hips=(0, -.06, .24, 10, 0, 0), chest=(18, 0, 0), head=(4, 0, 0), right=((2.95, 1.20, .25), (.7, .4, .1)), left=((-2.95, 1.20, .15), (-.7, .4, .1)))
    c.mark("release", 78).mark("recover", 120)
    c.key(140, right_foot=(.90, .30, 0, -18, 0), left_foot=(-.90, -.20, 0, 16, 0))
    c.guard(168, "inout")
    jaw(c, (0, 2), (30, 4), (80, 6), (90, 38), (118, 30), (168, 2))
    pods(c, (0, 2, 2), (30, 30, 0), *((f, 34, (26 if i % 2 else -26) * (.6 + .06 * i)) for i, f in enumerate(range(38, 80, 6))), (82, 40, 0), (92, -30, 0), (102, 24, 10), (114, -8, -6), (130, 8, 3), (168, 2, 2))
    for i, f in enumerate(range(38, 80, 6)):
        arch(c, f, (2.5 if i % 2 else -1), (-1 if i % 2 else 2.5))
    arch(c, 0, 0)
    arch(c, 30, 0)
    arch(c, 90, -1)
    arch(c, 96, 5, 6)
    arch(c, 108, 0)

    # spines: a cross against the sky, both arms into the ground, and then he turns his wrists like a key
    c = new("attack_spines", 228)
    c.key(10, "out", hips=(0, -.48, .06, -18, 0, 0), chest=(-24, 0, 0), right=((1.7, -1.9, -.9), (.1, 0, -1)), left=((-1.7, -1.9, -.9), (-.1, 0, -1)))
    c.key(16, right_foot=(.98, .20, 0, -22, 0), left_foot=(-.98, -.10, 0, 22, 0))
    c.key(32, "out", hips=(0, .0, .14, 5, 0, 0), chest=(8, 0, 0), head=(-10, 0, 0), right=((4.35, 1.65, .0), (.2, .3, -1)), left=((-4.35, 1.65, .0), (-.2, .3, -1)))
    c.key(70, "linear", hips=(0, .03, .20, 8, 0, 0), chest=(12, 0, 0), head=(-14, 0, 0), right=((4.20, 2.15, .15), (.2, .4, -1)), left=((-4.20, 2.15, .15), (-.2, .4, -1)))
    c.key(78, "in", hips=(0, -.40, -.05, -18, 0, 0), chest=(-10, 0, 0), right=((3.1, .60, -1.6), (.1, .2, -1)), left=((-3.1, .60, -1.6), (-.1, .2, -1)))
    deep = lambda y, a: dict(right=((1.55, y, -1.95), (sin(a), 0, -cos(a)), (0, -1, -.05)), left=((-1.55, y, -1.95), (-sin(a), 0, -cos(a)), (0, -1, -.05)), path="root")
    c.hit(84, hips=(0, -.92, -.10, -38, 0, 0), chest=(-34, 0, 0), head=(30, 0, 0), **deep(-3.10, 0))
    c.key(90, "out", hips=(0, -.90, -.10, -42, 0, 0), chest=(-37, 0, 0), head=(26, 0, 0), **deep(-3.16, 0))
    c.key(112, "inout", hips=(0, -.90, -.04, -36, 0, 0), chest=(-32, 0, 0), head=(20, 0, 0), **deep(-3.12, .15))
    # he leans back on it before he turns
    c.key(136, "inout", hips=(0, -.72, .10, -28, 0, 0), chest=(-22, 0, 0), head=(8, 0, 0), **deep(-3.02, .55))
    c.hit(150, hips=(0, -.90, -.12, -43, 0, 0), chest=(-39, 0, 0), head=(32, 0, 0), **deep(-3.18, -.95))
    c.key(156, "out", hips=(0, -.92, -.12, -44, 0, 0), chest=(-41, 0, 0), head=(30, 0, 0), **deep(-3.20, -1.0))
    c.key(182, "linear", hips=(0, -.96, -.08, -38, 0, 0), chest=(-36, 0, 0), head=(20, 0, 0), **deep(-3.16, -.9))
    c.mark("release", 75).mark("recover", 182)
    c.key(196, "out", hips=(0, -.62, .10, -20, 0, 0), chest=(-22, 0, 0), head=(12, 0, 0), right=((1.9, -1.55, -1.35), (.1, .1, -1)), left=((-1.9, -1.45, -1.55), (-.1, .1, -1)))
    c.key(198, right_foot=(.98, .20, 0, -22, 0), left_foot=(-.98, -.10, 0, 22, 0))
    c.key(210, right_foot=rf)
    c.key(222, left_foot=lf)
    c.guard(228, "inout")
    jaw(c, (0, 2), (32, 18), (70, 26), (84, 8), (100, 14), (136, 24), (150, 38), (180, 14), (228, 2))
    pods(c, (0, 2, 2), (32, -10, 0), (70, 0, 0), (86, 44, 0), (104, 22, 0), (136, 14, 0), (152, 40, 0), (170, 24, 0), (228, 2, 2))
    for f, a in ((0, 0), (82, 0), (87, 6), (96, 0), (148, 0), (153, 8), (164, 0)):
        arch(c, f, a, a)

    # heart: he opens the gate himself. The clock goes on for the first time, five strokes to twelve
    c = new("attack_heart", 420)
    c.mark("own", 0)
    state(c, 0, 3)
    c.key(10, "out", hips=(0, -.40, .06, -16, 0, 0), chest=(-24, 0, 0), head=(-6, 0, 0), right=((.62, -.30, -1.75), (-.5, .3, -.7), (-.4, -.3, -.8)), left=((-.62, -.30, -1.75), (.5, .3, -.7), (.4, -.3, -.8)))
    c.key(14, right_foot=(.95, .30, 0, -22, 0), left_foot=(-.95, -.10, 0, 22, 0))
    c.key(20, "linear", hips=(0, -.46, .08, -17, 0, 0), chest=(-26, 0, 0), head=(-8, 0, 0))
    c.key(34, "back", hips=(0, -.10, .10, 4, 0, 0), chest=(14, 0, 0), head=(4, 0, 0), right=((3.10, -.30, -1.10), (.6, .4, -.7)), left=((-3.10, -.30, -1.10), (-.6, .4, -.7)))
    doors(c, 20, AJAR, AJAR)
    doors(c, 28, DOOR + 10, DOOR + 10, "in")
    doors(c, 38, DOOR, DOOR)
    # each stroke of the clock lifts him a little more, and the last ones come faster
    strokes = (70, 126, 176, 220, 256, 282)
    c.key(60, "inout", hips=(0, -.30, .12, 0, 0, 0), chest=(4, 0, 0), head=(2, 0, 0), right=((2.95, -.95, -1.10), (.5, .2, -.8)), left=((-2.95, -.95, -1.10), (-.5, .2, -.8)))
    for i, f in enumerate(strokes):
        w = i / 5
        a = 1 if i % 2 else -1
        low = dict(hips=(0, -.26 + .16 * w, .14 + .08 * w, 2 + 5 * w, 0, 0), chest=(5 + 9 * w, 0, 0), head=(2 - 4 * w, 5 * a, 3 * a),
                   right=((2.95 + .1 * w, -.85 + 1.5 * w, -1.05 + .5 * w), (.5, .2 + .3 * w, -.8)), left=((-2.95 - .1 * w, -.85 + 1.5 * w, -1.05 + .5 * w), (-.5, .2 + .3 * w, -.8)))
        c.key(f - 3, "linear", **low)
        c.key(f + 5, "expo", hips=shifted(low["hips"], 0, .09, .05, 5, 0, 1.5 * a), chest=shifted(low["chest"], 8, 0, 2 * a), head=shifted(low["head"], 12, 0, 0),
              right=((3.10 + .1 * w, -.55 + 1.5 * w, -.85 + .5 * w), (.5, .3 + .3 * w, -.7)), left=((-3.10 - .1 * w, -.55 + 1.5 * w, -.85 + .5 * w), (-.5, .3 + .3 * w, -.7)))
        clock(c, f, FIVE - 5 * i)
        clock(c, f + 3, FIVE - 5 * i - 7, "out")
        clock(c, f + 8, FIVE - 5 * i - 5)
        beat(c, f, .8 + .8 * w, 40 * i)
        arch(c, f, SPLIT + i, SPLIT * .8 + i)
        arch(c, f + 4, SPLIT + i + 5, SPLIT * .8 + i + 5, "out")
        briars(c, f, 1 + .03 * i, "inout")
        briars(c, f + 5, 1.06 + .035 * i, "out")
        pods(c, (f, 2, 0), (f + 6, -14, 6 * a))
        jaw(c, (f, 6 + 14 * w), (f + 5, 18 + 18 * w))
        c.mark(f"stroke{i + 1}", f)
    c.key(300, "in", hips=(0, -.70, .10, -24, 0, 0), chest=(-36, 0, 0), head=(-14, 0, 0), right=((1.45, -.85, -2.20), (-.6, .1, -.8), (-.5, -.3, -1)), left=((-1.45, -.85, -2.20), (.6, .1, -.8), (.5, -.3, -1)))
    c.key(305, "linear", hips=(0, -.76, .10, -25, 0, 0), chest=(-39, 0, 0))
    c.hit(312, hips=(0, .02, .20, 13, 0, 0), chest=(28, 0, 0), head=(26, 0, 0), right=((3.55, 1.95, .55), (.7, .5, .3)), left=((-3.55, 1.95, .55), (-.7, .5, .3)))
    c.key(322, "out", hips=(0, .04, .26, 15, 0, 0), chest=(32, 0, 0), head=(30, 0, 0), right=((3.45, 2.20, .80), (.7, .5, .4)), left=((-3.45, 2.20, .80), (-.7, .5, .4)))
    c.key(336, "linear", hips=(0, .0, .22, 12, 0, 0), chest=(26, 0, 0), head=(22, 0, 0))
    c.key(358, "inout", hips=(0, -.72, .02, -24, 4, 2), chest=(-36, 4, 3), head=(-12, 6, 4), right=((2.05, -2.05, -1.30), (.1, 0, -1)), left=((-2.05, -2.05, -1.40), (-.1, 0, -1)))
    c.key(386, "linear", hips=(0, -.66, .02, -23, 2, 1), chest=(-32, 2, 2), head=(-8, 4, 3))
    c.mark("release", 300).mark("recover", 344)
    c.key(388, right_foot=(.95, .30, 0, -22, 0), left_foot=(-.95, -.10, 0, 22, 0))
    c.key(400, right_foot=rf)
    c.key(413, left_foot=lf)
    c.guard(420, "inout")
    doors(c, 296, DOOR)
    doors(c, 306, 62, 62)
    doors(c, 312, DOOR + 38, DOOR + 38, "in")
    doors(c, 330, DOOR + 4, DOOR + 4)
    doors(c, 358, DOOR - 8, DOOR - 2)
    doors(c, 392, 40, 60)
    arch(c, 306, SPLIT - 4)
    arch(c, 314, SPLIT + 22, SPLIT + 20, "out")
    arch(c, 340, SPLIT + 3)
    arch(c, 358, SPLIT + 6)
    briars(c, 306, .92)
    briars(c, 314, 1.28, "out")
    briars(c, 350, .82)
    clock(c, 312, TWELVE)
    clock(c, 316, -10, "out")
    clock(c, 320, TWELVE)
    clock(c, 380, TWELVE)
    beat(c, 312, 2.4, 200)
    pods(c, (0, 2, 2), (306, 30, 0), (316, -34, 0), (336, 0, 0), (360, 28, 0), (420, 2, 2))
    jaw(c, (0, 2), (20, 4), (34, 22), (60, 6), (300, 6), (312, 42), (336, 34), (360, 12), (420, 2))
    c.extra("Bolt", 6, (0, 0, DROP))
    c.extra("Bolt", 30, (0, 0, DROP + 26), "out")
    c.extra("Bolt", 44, (0, 0, DROP - 8))
    c.extra("Bolt", 58, (0, 0, DROP))
    c.extra("Bolt", 306, (0, 0, DROP))
    c.extra("Bolt", 316, (0, 0, DROP + 48), "out")
    c.extra("Bolt", 334, (0, 0, DROP - 12))
    c.extra("Bolt", 350, (0, 0, DROP))
    state(c, 420, 3)

    # ------------------------------------------------ asleep he is a gate, with nobody in it
    shut = dict(hips=(0, -1.02, .12, 0, 0, 0), chest=(-3, 0, 0), head=(-58, 0, 0), gaze=0, right=((1.72, GROUND, -.55), (0, 0, -1), (0, -1, 0)), left=((-1.72, GROUND, -.55), (0, 0, -1), (0, -1, 0)),
                right_foot=(.78, -.62, 0, -8, 0), left_foot=(-.78, -.62, 0, 8, 0))

    def sleep(f):
        b = sin(2 * pi * f / 240)
        return {**s, **shut, "chest": (-3 + .5 * b, 0, 0)}
    c = add(m.made("sleep", 240, sleep))
    c.mark("own", 0)
    clock(c, 0, QUARTER)

    c = new("wake", 180, False)
    c.mark("own", 0)
    c.key(0, **{**s, **shut})
    # the clock first: one tick, and another. Then dust from the arch, a fist, the head, and last the whole gate gets up
    clock(c, 0, QUARTER)
    tick(c, 8, QUARTER, 8)
    tick(c, 32, QUARTER, 12)
    c.key(36, "linear", **shut)
    c.key(42, "expo", hips=(0, -1.00, .12, -2, 0, 2), chest=(-6, 0, 3), head=(-54, 0, -4))
    c.key(56, "inout", hips=(-.10, -.98, .10, -6, -4, 3), chest=(-10, -8, 4), head=(-48, 0, 6), right=((2.15, -1.55, -1.60), (.1, .1, -1)))
    c.key(64, "strike", right=((1.95, GROUND, -1.90), (0, 0, -1), (0, -1, -.1)), hips=(.05, -1.00, .04, -16, 2, -2), chest=(-20, 4, -3), head=(-40, 0, 0))
    c.key(76, "inout", left=((-2.15, -1.60, -1.55), (-.1, .1, -1)), head=(-30, 0, 8))
    c.key(84, "strike", left=((-1.95, GROUND, -1.90), (0, 0, -1), (0, -1, -.1)), hips=(0, -.94, -.02, -26, 0, 0), chest=(-26, 0, 0), head=(-20, 0, 0))
    # the eyes come up first and look for the one who knocked
    c.key(100, "inout", head=(34, 0, 0), gaze=.6)
    c.key(104, "linear", hips=(0, -.90, -.04, -30, 0, 0), chest=(-28, 0, 0), right=((1.95, GROUND, -1.90), (0, 0, -1), (0, -1, -.1)), left=((-1.95, GROUND, -1.90), (0, 0, -1), (0, -1, -.1)), path="root")
    c.key(84, right_foot=shut["right_foot"], left_foot=shut["left_foot"])
    c.key(100, right_foot=(.88, .28, 0, -16, 0))
    c.key(130, "inout", hips=(0, .02, .16, 6, 0, 0), chest=(16, 0, 0), head=(8, 0, 0), right=((2.75, -.55, -.10), (.4, .3, -.8)), left=((-2.75, -.55, -.10), (-.4, .3, -.8)))
    c.key(118, left_foot=(-.88, -.20, 0, 14, 0))
    c.key(138, "expo", hips=(0, .05, .24, 12, 0, 0), chest=(27, 0, 0), head=(20, 0, 0), right=((3.20, .85, .40), (.7, .5, .2)), left=((-3.20, .85, .40), (-.7, .5, .2)), gaze=1)
    c.key(158, "linear", hips=(0, .02, .22, 10, 0, 0), chest=(23, 0, 0), head=(15, 0, 0), right=((3.15, .70, .35), (.7, .5, .2)), left=((-3.15, .70, .35), (-.7, .5, .2)))
    c.key(160, right_foot=(.88, .28, 0, -16, 0), left_foot=(-.88, -.20, 0, 14, 0))
    c.guard(180, "inout")
    for f, a, b in ((0, 0, 0), (40, 0, 0), (43, 3, -1), (48, -1, 2), (54, 0, 0), (64, 0, 0), (67, -1, 5), (76, 0, 0), (84, 0, 0), (87, 5, -1), (98, 0, 0), (136, -2, -2), (142, 6, 7), (152, 1, 1), (166, 0, 0)):
        arch(c, f, a, b)
    doors(c, 0, 0)
    doors(c, 136, 0)
    doors(c, 141, 9, 7, "out")
    doors(c, 148, 0, 0, "in")
    pods(c, (0, 0, 0), (62, 6, 0), (70, 16, 8), (86, 26, -8), (104, 20, 0), (132, -16, 0), (146, 10, 0), (180, 2, 2))
    briars(c, 0, 0)
    briars(c, 134, 0)
    briars(c, 142, .22, "out")
    briars(c, 164, 0)
    jaw(c, (0, 0), (96, 0), (110, 8), (130, 14), (138, 42), (158, 36), (180, 2))

    # ------------------------------------------------ phase two: what grew into him stands up
    c = new("roar", 156)
    c.mark("own", 0)
    state(c, 0, 1)
    c.key(8, "expo", hips=shifted(h, 0, -.10, .22, 18, -4, 3), chest=(12, -8, 4), head=(6, -8, 6), right=((2.45, -.75, .05), (.5, .3, -.7)), left=((-2.45, -.60, -.15), (-.5, .3, -.7)))
    c.key(12, right_foot=rf)
    c.key(22, right_foot=(.90, .50, 0, -20, 0))
    c.key(26, "inout", hips=(0, -.76, .02, -40, 0, 0), chest=(-44, 0, 0), head=(-18, 0, 0), right=((1.80, GROUND, -1.75), (0, 0, -1), (0, -1, -.1)), left=((-1.80, GROUND, -1.90), (0, 0, -1), (0, -1, -.1)))
    for i, f in enumerate(range(32, 74, 6)):
        w = (1 if i % 2 else -1) * (.4 + .1 * i)
        c.key(f, "inout", path="root", hips=(0, -.76 - .008 * i, .02, -40 - i * .5, 0, 3 * w), chest=(-44 - i, 0, 5 * w), head=(-18, 5 * w, 0),
              right=((1.80, GROUND, -1.75), (0, 0, -1), (0, -1, -.1)), left=((-1.80, GROUND, -1.90), (0, 0, -1), (0, -1, -.1)))
    c.key(84, "back", hips=(0, .02, .20, 10, 0, 0), chest=(24, 0, 0), head=(18, 0, 0), right=((3.35, .55, .25), (.7, .5, 0)), left=((-3.35, .55, .15), (-.7, .5, 0)))
    c.key(126, "linear", hips=(0, -.04, .18, 8, 0, 0), chest=(20, 0, 0), head=(14, 0, 0), right=((3.30, .35, .15), (.7, .5, 0)), left=((-3.30, .35, .05), (-.7, .5, 0)))
    c.key(132, right_foot=(.90, .50, 0, -20, 0), left_foot=lf)
    c.key(146, right_foot=rf)
    c.guard(156, "inout")
    # they strain against the roots that hold them, then tear free one after the other
    for i, w in ((1, .0), (2, .06), (3, .03), (4, .08)):
        briars(c, 32, 0, only=(i,))
        for k, f in enumerate(range(40, 72, 8)):
            briars(c, f, .05 + w * .5 + .035 * k * (1 if k % 2 else .3), "out", only=(i,))
        g = 74 + 5 * (i - 1)
        briars(c, g, .10, "linear", only=(i,))
        briars(c, g + 8, 1.18, "out", only=(i,))
        briars(c, g + 18, .94, only=(i,))
        briars(c, g + 28, 1, only=(i,))
    briars(c, 156, 1)
    for f, a in ((26, 0), (74, 0), (80, 8), (90, 0), (96, 5), (106, 0)):
        arch(c, f, a, a * .8)
    clock(c, 76, QUARTER)
    clock(c, 92, TEN - 8, "in")
    clock(c, 98, TEN)
    jaw(c, (0, 2), (8, 24), (28, 2), (74, 4), (84, 42), (122, 36), (156, 2))
    pods(c, (0, 2, 2), (28, 30, 0), (74, 30, 0), (86, -30, 0), (100, 10, 4), (156, 2, 2))
    state(c, 156, 2)

    # phase three: the bolt goes, the arch breaks in the middle, the gate no longer shuts
    c = new("roar3", 156)
    c.mark("own", 0)
    state(c, 0, 2)
    c.key(8, "expo", hips=shifted(h, .12, -.06, .26, 20, -10, 6), chest=(16, -14, 8), head=(10, -10, 10), right=((2.55, -.45, .15), (.5, .4, -.7)), left=((-2.40, -.35, -.05), (-.5, .4, -.7)))
    c.key(12, left_foot=lf, right_foot=rf)
    c.key(24, right_foot=(.95, .55, 0, -22, 0))
    # a hand on the bolt: three pulls
    c.key(30, "inout", hips=(0, -.52, .16, -14, 6, 0), chest=(-26, 4, 0), head=(-24, 0, 0), left=((-1.05, -.55, -1.75), (.5, .3, -.8), (.3, -.4, -1)), right=((2.30, -1.75, -.80), (.2, .1, -1)))
    for i, f in enumerate((40, 50, 60)):
        c.key(f - 4, "linear", hips=(0, -.52, .16, -14, 6, 0), chest=(-26, 4, 0), head=(-24, 0, 0), left=((-1.05, -.55, -1.75), (.5, .3, -.8), (.3, -.4, -1)))
        c.key(f, "expo", hips=(0, -.48 + .04 * i, .20, -10 + i * 2, 12 + 3 * i, 0), chest=(-18 + 3 * i, 12 + 4 * i, 0), head=(-20, -8, 0), left=((-1.20 - .05 * i, -.45, -1.75), (.5, .4, -.8), (.2, -.4, -1)))
        c.extra("Bolt", f - 4, (0, 0, 4 * i))
        c.extra("Bolt", f, (0, 0, 12 + 7 * i), "out")
        doors(c, f - 4, 1.5 * i, 1.5 * i)
        doors(c, f, 5 + 2 * i, 4 + 2 * i, "out")
        arch(c, f - 4, 1.5 * i, i)
        arch(c, f, 4 + 2 * i, 3 + 2 * i, "out")
    c.key(66, "linear", hips=(0, -.70, .14, -22, 0, 0), chest=(-38, 0, 0), head=(-24, 0, 0), right=((1.40, -1.2, -1.70), (-.3, .1, -.9)), left=((-1.30, -1.1, -1.75), (.3, .1, -.9)))
    c.key(78, "back", hips=(0, .04, .22, 13, 0, 0), chest=(29, 0, 0), head=(24, 0, 0), right=((3.45, 1.50, .45), (.7, .6, .2)), left=((-3.45, 1.50, .35), (-.7, .6, .2)))
    c.key(122, "linear", hips=(0, .0, .20, 10, 0, 0), chest=(24, 0, 0), head=(18, 0, 0), right=((3.40, 1.25, .35), (.7, .6, .2)), left=((-3.40, 1.25, .25), (-.7, .6, .2)))
    c.key(130, right_foot=(.95, .55, 0, -22, 0), left_foot=lf)
    c.key(144, right_foot=rf)
    c.guard(156, "inout")
    c.extra("Bolt", 68, (0, 0, 24))
    c.extra("Bolt", 80, (0, 0, DROP - 24), "in")
    c.extra("Bolt", 90, (0, 0, DROP + 12))
    c.extra("Bolt", 100, (0, 0, DROP))
    doors(c, 68, 6)
    doors(c, 80, 104, 96, "out")
    doors(c, 118, 92, 86)
    arch(c, 68, 4)
    arch(c, 78, 25, 20, "out")
    arch(c, 90, 12, 9)
    arch(c, 104, SPLIT, SPLIT * .8)
    briars(c, 68, .86)
    briars(c, 80, 1.22, "out")
    briars(c, 96, 1)
    clock(c, 70, TEN)
    clock(c, 84, FIVE - 8, "in")
    clock(c, 90, FIVE)
    for f in (36, 46, 56, 80, 98, 116):
        beat(c, f, 1.4)
    jaw(c, (0, 2), (8, 28), (30, 4), (64, 6), (78, 44), (120, 38), (156, 2))
    pods(c, (0, 2, 2), (30, 18, 0), (66, 26, 0), (80, -34, 0), (96, 10, 0), (156, 2, 2))
    state(c, 156, 3)

    # laid over every other clip from then on
    later = ("Briar1", "Briar2", "Briar3", "Briar4", "HandLong", "HandShort")
    c = add(m.clip("phase2", 120))
    c.fn, c.only = (lambda f: dict(s)), later
    for i, off in ((1, 0), (2, 14), (3, 28), (4, 8)):
        for f, w in ((0, 1), (30 + off, 1.05), (90, .98), (120, 1)):
            briars(c, f, w, only=(i,))
    tick(c, 20, TEN)
    tick(c, 80, TEN)
    clock(c, 0, TEN)
    clock(c, 120, TEN)

    c = add(m.clip("phase3", 90))
    c.fn, c.only = (lambda f: dict(s)), later + ("ChestLeft", "ChestRight", "ArchLeft", "ArchRight", "Bolt", "Heart")
    state(c, 0, 3)
    state(c, 90, 3)
    for f in (6, 36, 66):
        tick(c, f, FIVE, 8)
        beat(c, f, 1.3)
        doors(c, f, AJAR, AJAR * .7)
        doors(c, f + 5, AJAR + 9, AJAR * .7 + 8, "out")
        doors(c, f + 20, AJAR, AJAR * .7)
        arch(c, f, SPLIT, SPLIT * .8)
        arch(c, f + 5, SPLIT + 1.5, SPLIT * .8 + 1.5, "out")
        arch(c, f + 20, SPLIT, SPLIT * .8)
        briars(c, f, 1)
        briars(c, f + 7, 1.05, "out")
        briars(c, f + 22, 1)
    c.extra("Bolt", 45, (0, 0, DROP + 5))

    # ------------------------------------------------ his stance breaks
    knee = dict(hips=(.05, -1.06, .28, -22, -8, 3), chest=(-34, -4, 5), head=(-24, 6, 8), right=((1.75, GROUND, -1.75), (0, 0, -1), (0, -1, -.1)), left=((-1.75, -2.15, -.95), (-.2, -.1, -1)),
                right_foot=(.82, 1.12, .10, -8, 58), left_foot=(-.84, -.62, 0, 12, 0))
    c = new("kneel", 18)
    c.key(4, "expo", hips=shifted(h, .05, .02, .24, 20, -6, 4), chest=(16, -8, 6), head=(16, -8, 8), right=((2.60, -.25, .05), (.6, .4, -.6)), left=((-2.60, .05, -.05), (-.6, .4, -.6)))
    c.key(9, right_foot=(.85, 1.02, .08, -10, 46))
    c.key(14, "in", **knee)
    c.key(18, "out", hips=(.05, -1.06, .28, -24, -8, 3), chest=(-36, -4, 5), head=(-28, 6, 8))
    jaw(c, (0, 2), (4, 34), (18, 16))
    for f, a in ((0, 0), (12, 0), (16, 5), (18, 3)):
        arch(c, f, a, a)
    pods(c, (0, 2, 2), (5, -20, 0), (18, 30, 0))

    c = new("rise", 36, False)
    c.key(0, **{**s, **knee, "hips": (.05, -1.06, .28, -24, -8, 3), "chest": (-36, -4, 5), "head": (-28, 6, 8)})
    c.key(12, "inout", hips=(.02, -1.0, .10, -30, -4, 0), chest=(-36, 0, 0), head=(10, 0, 0), left=((-1.75, GROUND, -1.80), (0, 0, -1), (0, -1, -.1)), right=knee["right"])
    c.key(12, right_foot=knee["right_foot"], left_foot=knee["left_foot"])
    c.key(24, "inout", hips=(0, -.40, .06, -12, -4, 0), chest=(-18, 0, 0), head=(12, 2, 0), right_foot=rf)
    c.key(25, left_foot=knee["left_foot"])
    c.guard(36, "inout")
    jaw(c, (0, 16), (18, 20), (36, 2))
    pods(c, (0, 30, 0), (24, 6, 0), (36, 2, 2))
    arch(c, 0, 3)
    arch(c, 14, 0)

    def pinned(f):
        t = 2 * pi * f / 60
        q = .02 * sin(9 * t)
        return dict(hips=(q, -.42 + .03 * sin(t), .20, 10 + 1.5 * sin(t), -6, 2), chest=(16 + 3 * sin(t + .4), -6, 2 + .8 * sin(9 * t)), head=(18 + 4 * sin(2 * t), 0, 8), gaze=.2,
                    right=((2.70, -.70 + q, .30), (.5, .3, -.8)), left=((-2.70, -.45 + .1 * sin(3 * t), -.35), (-.5, .6, -.8)),
                    right_foot=(.86, .55, 0, -20, 24), left_foot=(-.84, -.30, 0, 14, 0))
    c = add(m.made("pinned", 60, pinned))
    jaw(c, (0, 30), (30, 22), (60, 30))

    # ------------------------------------------------ the end
    heap = dict(hips=(0, -1.22, .30, -26, 6, 4), chest=(-46, 4, 6), head=(-46, 8, 10), gaze=0, right=((2.20, GROUND - .02, -1.75), (.2, 0, -1), (.1, -1, -.1)), left=((-2.25, GROUND - .02, -1.35), (-.3, 0, -1), (-.1, -1, -.1)),
                right_foot=(.92, .70, .12, -12, 56), left_foot=(-.95, .55, .12, 16, 56))

    def ruin(c, f, late=0):
        """The arch falls to both sides, the gate stands open, the briars hang."""
        arch(c, f, SPLIT + 2)
        arch(c, f + 7 + late, 92, SPLIT + 6, "in")
        arch(c, f + 11 + late, 84, 40, "out")
        arch(c, f + 15 + 2 * late, 90, 98, "in")
        arch(c, f + 19 + 2 * late, 90, 90, "out")

    c = new("death", 54)
    c.mark("own", 0)
    c.lies = True
    state(c, 0, 3)
    c.key(3, "expo", hips=shifted(h, 0, .06, .26, 24, -4, 3), chest=(30, -6, 4), head=(24, 0, 8), right=((3.1, .5, .2), (.7, .5, 0)), left=((-3.1, .7, .1), (-.7, .5, 0)))
    c.key(18, "in", hips=(0, -1.10, .28, -8, 0, 0), chest=(-14, 0, 0), head=(-20, 0, 4), right=((2.3, -1.9, -.7), (.2, 0, -1)), left=((-2.3, -1.9, -.7), (-.2, 0, -1)), right_foot=(.88, .95, .12, -10, 56), left_foot=(-.88, .85, .12, 10, 56))
    c.key(34, "in", **heap)
    c.key(40, "out", hips=(0, -1.26, .30, -28, 6, 4), chest=(-50, 4, 6))
    c.key(54, "linear", hips=(0, -1.27, .30, -28, 6, 4), chest=(-51, 4, 6), head=(-50, 8, 10))
    doors(c, 5, 118, 110, "out")
    doors(c, 24, 100, 94)
    doors(c, 35, 26, 18, "in")
    doors(c, 54, 20, 14)
    ruin(c, 14)
    briars(c, 4, 1.15, "out")
    briars(c, 40, .22, "in")
    briars(c, 54, .16)
    clock(c, 14, TWELVE, "out")
    jaw(c, (0, 2), (4, 42), (30, 24), (54, 14))
    pods(c, (0, 2, 2), (5, -30, 0), (36, 40, 0), (54, 30, 0))

    # long: hit, one step, a second; the clock strikes twelve and stops; he looks at his own heart, holds the gate shut
    # with one hand, cannot, and comes down as what he was before anybody woke him: a gate, in ruins
    c = new("death_full", 270)
    c.mark("own", 0)
    c.lies = True
    state(c, 0, 3)
    c.key(4, "expo", hips=shifted(h, 0, .08, .28, 24, -4, 4), chest=(32, -8, 6), head=(28, 0, 8), right=((3.2, .8, .2), (.7, .5, 0)), left=((-3.2, 1.0, .1), (-.7, .5, 0)))
    c.key(14, right_foot=rf, left_foot=lf)
    c.key(26, "inout", hips=(.16, -.34, .55, 0, -12, 6), chest=(-6, -10, 8), head=(-4, -6, 10), right=((2.7, -1.0, -.1), (.4, .2, -.8)), left=((-2.5, -.6, -.5), (-.4, .3, -.8)), right_foot=(.95, 1.05, 0, -24, 0))
    c.key(34, left_foot=lf)
    c.key(48, "inout", hips=(-.18, -.42, .78, -8, 12, -7), chest=(-16, 10, -8), head=(-8, 10, -10), right=((2.4, -1.3, -.5), (.3, .1, -.9)), left=((-2.4, -1.4, -.2), (-.3, .1, -.9)), left_foot=(-.95, .60, 0, 22, 0))
    c.key(70, "inout", hips=(0, -.38, .82, -4, 0, 0), chest=(-12, 0, 0), head=(-10, 0, 0), right=((2.2, -1.6, .1), (.2, 0, -1)), left=((-2.2, -1.6, .2), (-.2, 0, -1)))
    # the last stroke goes through all of him
    c.key(76, "linear", hips=(0, -.38, .82, -4, 0, 0), chest=(-12, 0, 0), head=(-10, 0, 0))
    c.key(82, "expo", hips=(0, -.22, .90, 8, 0, 2), chest=(14, 0, 3), head=(12, 0, 4), right=((2.6, -1.1, .3), (.4, .2, -.8)), left=((-2.6, -1.0, .3), (-.4, .2, -.8)))
    c.key(100, "inout", hips=(0, -.44, .86, -10, 0, 0), chest=(-24, 0, 0), head=(-44, 0, 0), right=((1.9, -1.7, .0), (.2, 0, -1)), left=((-2.0, -1.6, .1), (-.2, 0, -1)))
    c.key(100, right_foot=(.95, 1.05, 0, -24, 0), left_foot=(-.95, .60, 0, 22, 0))
    # the right hand comes up and pushes the leaves together
    c.key(126, "inout", hips=(.04, -.50, .84, -12, 6, 0), chest=(-26, 10, 0), head=(-46, 0, 4), right=((.35, -.55, -.95), (-.6, .3, -.6), (-.5, -.2, -.9)))
    c.key(150, "linear", hips=(.04, -.56, .84, -13, 6, 0), chest=(-28, 10, 0), head=(-40, 0, 6), right=((.30, -.62, -.95), (-.6, .3, -.6), (-.5, -.2, -.9)))
    c.key(150, right_foot=(.95, 1.05, 0, -24, 0), left_foot=(-.95, .60, 0, 22, 0))
    c.key(176, "in", hips=(0, -1.12, .72, -8, 0, 0), chest=(-20, 4, 0), head=(-26, 0, 4), right=((2.1, -1.9, -.2), (.2, 0, -1)), left=((-2.1, -1.9, -.2), (-.2, 0, -1)), right_foot=(.92, 1.35, .12, -14, 56), left_foot=(-.95, 1.20, .12, 16, 56))
    c.key(182, "out", hips=(0, -1.16, .72, -10, 0, 0), chest=(-24, 4, 0), head=(-30, 0, 4))
    c.key(196, "inout", head=(-6, 0, 0), chest=(-18, 2, 0))
    c.key(206, "linear", head=(-4, 0, 0), hips=(0, -1.16, .72, -10, 0, 0), chest=(-19, 2, 0))
    end = {**heap, "hips": (0, -1.22, .72, -26, 6, 4), "right": ((2.20, GROUND - .02, -1.30), (.2, 0, -1), (.1, -1, -.1)), "left": ((-2.25, GROUND - .02, -.95), (-.3, 0, -1), (-.1, -1, -.1)),
           "right_foot": (.92, 1.35, .12, -14, 56), "left_foot": (-.95, 1.20, .12, 16, 56)}
    c.key(228, "in", **end)
    c.key(236, "out", hips=(0, -1.26, .72, -28, 6, 4), chest=(-50, 4, 6), head=(-52, 8, 10))
    c.key(270, "linear", hips=(0, -1.27, .72, -28, 6, 4), chest=(-51, 4, 6), head=(-54, 8, 10))
    doors(c, 6, 126, 118, "out")
    doors(c, 40, 100, 108)
    doors(c, 104, 100, 108)
    doors(c, 128, 12, 8)
    doors(c, 152, 16, 14)
    doors(c, 172, 112, 104, "out")
    doors(c, 212, 100, 94)
    doors(c, 229, 26, 18, "in")
    doors(c, 236, 34, 24, "out")
    doors(c, 250, 20, 14)
    for f in (8, 26, 44, 58):
        tick(c, f, FIVE - 6 * (8, 26, 44, 58).index(f), 6)
    clock(c, 79, 8)
    clock(c, 82, -6, "out")
    clock(c, 87, TWELVE)
    clock(c, 270, TWELVE)
    c.mark("stroke1", 80)
    for i, f in enumerate((10, 32, 56, 80, 112, 146, 188)):
        beat(c, f, 1.6 - .2 * i)
    arch(c, 80, SPLIT)
    arch(c, 84, SPLIT + 9, SPLIT + 8, "out")
    arch(c, 96, SPLIT)
    ruin(c, 188, 9)
    briars(c, 5, 1.2, "out")
    briars(c, 40, 1)
    briars(c, 84, 1.12, "out")
    for i, f in ((3, 100), (1, 124), (4, 146), (2, 168)):
        briars(c, f, .98, only=(i,))
        briars(c, f + 26, .10, "in", only=(i,))
        briars(c, f + 34, .20, "out", only=(i,))
        briars(c, f + 44, .14, only=(i,))
    jaw(c, (0, 2), (4, 42), (40, 14), (82, 34), (110, 8), (176, 16), (200, 22), (230, 10), (270, 16))
    pods(c, (0, 2, 2), (5, -34, 0), (30, 10, 14), (52, 14, -12), (70, 6, 0), (83, -20, 0), (100, 16, 0), (180, 30, 0), (200, 14, 0), (232, 44, 0), (270, 34, 0))
    return m, clips
