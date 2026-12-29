"""Bramble Witch: she stands as straight as a stake and lets the whip do the moving. Every attack has its own sign:
lash a cobra behind her, fan three of them in front, coil a lasso overhead, thorns a closed bud, vault a taut line ahead,
roots one claw held high over a bent knee, thicket both arms up in a rising spring.
Swords and mask belong to roar, sleep, wake and the deaths (mark own). phase2 is the opened body: from the second half on
its joints take the place of the same joints in every other clip."""
from math import cos, pi, sin

from biped import Biped
from gown import N, ahead, cobra, coil, dress, ring, trail
from hurt import shifted
from loose import swing

STANCE = {
    "hips": (.04, -.05, 0, -3, -10, 0), "chest": (4, -6, 3), "head": (-4, 6, -5), "gaze": (1,),
    "right": ((1.02, -1.02, -.72), (.55, -.25, -.85)), "left": ((-.98, -.62, -.86), (-.35, .55, -.8)),
    "grip": (0,), "grip_at": (.4,), "ride": (0,),
    "right_foot": (.30, .20, 0, -14, 0), "left_foot": (-.28, -.16, 0, 10, 0),
    "right_elbow": (1, -.5, .6), "left_elbow": (-1, -.4, .6), "right_knee": (.25, 0, -1), "left_knee": (-.25, 0, -1),
}
# how far each sword turns from hanging to standing behind her: hers to the left are odd
OPEN = (-150, 150, -103, 103, -58, 58)
FACE_OPEN = 112


def make(joints):
    m = Biped(joints, stance=STANCE, kind="bramble_witch", ball=.30, sizes={
        "UpperTorso": (.9, 1.7, .7), "LowerTorso": (.7, .5, .6), "Head": (.7, .9, .7), "RightHand": (.3, .5, .3), "LeftHand": (.3, .7, .4)})
    m.skip = ("Whip", "Skirt", "Hat", "Sword", "Handle", "Mask")
    Clip = dress(m, m.Clip)
    clips = []
    s = STANCE
    h, c0, d0 = s["hips"], s["chest"], s["head"]

    def add(c):
        clips.append(c)
        return c

    def new(name, length):
        return add(Clip(name, length))

    def made(name, length, fn, whip):
        c = add(Clip(name, length))
        c.fn, c.whip_fn = fn, whip
        return c

    def swords(c, frame, share, ease="inout", one=None):
        """share 0 hangs, 1 stands. one: a function i -> later by this many frames"""
        for i, a in enumerate(OPEN):
            c.extra(f"Sword{i + 1}", frame + (one(i) if one else 0), (0, 0, a * share), ease)

    def face(c, frame, share, ease="inout"):
        c.extra("MaskLeft", frame, (0, FACE_OPEN * share, 0), ease)
        c.extra("MaskRight", frame, (0, -FACE_OPEN * share, 0), ease)

    def opened(c):
        """She dies as what she has become. These clips move swords and face themselves, phase2 is not laid over them."""
        swords(c, 0, 1)
        face(c, 0, 1)
        c.mark("own", 0)

    # ------------------------------------------------ loops
    def idle(f):
        t = 2 * pi * f / 216
        b = sin(2 * t)
        tip = max(0, sin(t - .5)) ** 2
        return {"hips": (.04 + .05 * sin(t), -.05 - .02 * b, 0, -3, -10 + 4 * sin(t), 1.5 * sin(t)), "chest": (4 + 2.5 * sin(2 * t - .5), -6 - 4 * sin(t), 3 - 2 * sin(t)),
                "head": (-4 - 2 * b, 6 + 10 * sin(t - .6), -5 - 15 * tip),
                "right": ((1.02, -1.02 + .05 * sin(2 * t - .6), -.72), (.55, -.25 + .1 * sin(t), -.85)),
                "left": ((-.98 - .06 * sin(t), -.62 + .07 * sin(2 * t - .8), -.86), (-.35, .55 + .25 * sin(2 * t - 1.3), -.8))}

    def creep(f):
        t = 2 * pi * f / 216
        return [(y + 5 * sin(t - .5 * i), p + (max(0, sin(t * 2 - .7 * i)) * 13 if i > 1 else 0)) for i, (y, p) in enumerate(ring())]
    made("idle", 216, idle, creep)

    def leg(p, stride, duty, lift, side, wide, turn):
        p %= 1
        reach = stride * duty
        if p < duty:
            x = p / duty
            return (side * wide, -reach / 2 + reach * x, 0, turn, max(0, (x - .66) / .34) ** 1.5 * 34)
        x = (p - duty) / (1 - duty)
        return (side * wide, swing(stride, duty, x), lift * max(0, sin(pi * x)) ** .85, turn, 34 * max(0, 1 - x * 2.4))

    def walk(f):
        p = f / 60
        t = 2 * pi * p
        return {"hips": (.07 * sin(t), -.16 + .035 * cos(2 * t - 2.4), 0, -5, 12 * cos(t), 3 * sin(t)), "chest": (3 + 1.5 * cos(2 * t - 1.8), -15 * cos(t - .3), -5 * sin(t - .2)), "head": (0, 0, -4 + 3 * sin(t)),
                "right": ((1.10, -.98 + .06 * sin(2 * t), .10 - .25 * cos(t - .4)), (.35, -.35, .6)), "left": ((-1.0, -.60 + .07 * sin(2 * t - 1), -.75 + .25 * cos(t - .4)), (-.35, .5 + .2 * sin(t), -.8)),
                "left_foot": leg(p, 2.0, .62, .22, -1, .16, 4), "right_foot": leg(p + .5, 2.0, .62, .22, 1, .16, -4)}
    c = made("walk", 60, walk, lambda f: trail(2 * pi * f / 60, 20))
    c.stride = 2.0

    def run(f):
        p = f / 36
        t = 2 * pi * p
        # leans into it like a figurehead, the arms and everything loose behind her
        return {"hips": (.04 * sin(t), -.22 + .09 * cos(2 * t - 2.9), .05, -24, 12 * cos(t), 3 * sin(t)), "chest": (-6 + 3 * cos(2 * t - 2.4), -16 * cos(t - .4), -4 * sin(t - .3)), "head": (12, 0, 2 * sin(t)),
                "right": ((1.35, -.55 + .06 * sin(2 * t), .95), (.25, -.10, 1)), "left": ((-1.42, -.40 + .06 * sin(2 * t), .75 + .10 * sin(t)), (-.5, .2, 1), (-.7, -.1, .6)),
                "left_foot": leg(p, 4.2, .34, .50, -1, .16, 3), "right_foot": leg(p + .5, 4.2, .34, .50, 1, .16, -3)}
    c = made("run", 36, run, lambda f: [(180 + 13 * sin(2 * pi * f / 36 - .8 * i), (-16 if i == 0 else -8 + 7 * sin(2 * pi * f / 36 - .9 * i))) for i in range(N)])
    c.stride = 4.2

    def tail(c, frame, end):
        """Back to the ring and the stance."""
        c.whip(end, ring(), "inout", .8)
        c.guard(end, "inout")

    # ------------------------------------------------ lash: over the head, a lane straight ahead
    c = new("attack_lash", 102)
    c.guard(0)
    c.whip(0, ring())
    c.key(9, "out", hips=(-.05, -.16, -.06, -10, 16, -2), chest=(-8, 14, -4), head=(2, -14, 4), right=((.30, -.95, -1.15), (-.5, -.2, -.8)))
    c.key(24, "out", hips=(.12, .02, .20, 12, -30, 5), chest=(20, -26, 10), head=(-6, 14, -8), right=((1.05, 2.45, .62), (.1, .75, .7), (.2, 1, .3)), left=((-.62, .10, -1.62), (0, .5, -1), (0, .25, -1)), right_foot=(.44, .46, 0, -34, 0))
    c.whip(27, cobra(0, 96, 9), "out", .7)
    c.key(43, "linear", hips=(.14, .02, .28, 15, -34, 6), chest=(24, -30, 12), head=(-6, 18, -10), right=((1.05, 2.42, .82), (.1, .7, .8), (.2, 1, .3)), left=((-.60, .16, -1.66), (0, .5, -1), (0, .25, -1)))
    c.whip(44, cobra(0, 116, 13), "linear")
    c.key(41, left_foot=s["left_foot"])
    c.key(48, "in", hips=(0, -.12, -.24, -18, 14, -2), chest=(-12, 14, -4), head=(8, -8, 2), left_foot=(-.32, -.86, 0, 6, 0))
    c.hit(51, right=((.34, .10, -2.20), (0, -.08, -1), (0, -.2, -1)), left=((-1.35, -.35, .55), (-.4, -.1, 1), (-.7, -.2, .6)), hips=(-.03, -.34, -.42, -26, 26, -3), chest=(-20, 24, -6), head=(14, -18, 4))
    c.whip(51, ahead(0, -7), "in", .55)
    c.key(56, "out", hips=(-.04, -.40, -.44, -28, 29, -3), chest=(-23, 26, -6), right=((.28, -.30, -2.12), (0, -.12, -1), (0, -.4, -1)))
    c.whip(66, ahead(0, -10))
    c.key(66, "linear", hips=(-.04, -.38, -.42, -26, 28, -3), chest=(-21, 25, -6), left_foot=(-.32, -.86, 0, 6, 0))
    c.key(80, "inout", hips=(.02, -.14, -.10, -8, 4, 0), chest=(-2, 4, 0), head=(0, 0, 0), right=((1.0, -.75, -1.0), (.3, -.2, -1)), left=((-1.0, -.55, -.75), (-.35, .4, -.8)))
    c.key(90, left_foot=s["left_foot"], right_foot=s["right_foot"])
    c.mark("release", 45).mark("trail_on", 45).mark("trail_off", 56).mark("recover", 66)
    tail(c, 90, 102)

    # ------------------------------------------------ fan: the plait comes undone and stands in front of her
    c = new("attack_fan", 138)
    c.guard(0)
    c.whip(0, ring())
    c.key(12, "out", hips=(0, -.30, .05, -16, 0, 0), chest=(-18, 0, 0), head=(-4, 0, 0), right=((.40, -.80, -1.15), (0, -.1, -1)), left=((-.40, -.80, -1.10), (0, -.1, -1)))
    c.key(32, "out", hips=(0, .02, .22, 8, 0, 0), chest=(16, 0, 0), head=(-10, 0, 0), right=((1.25, 1.55, -1.10), (.1, 1, -.25), (.5, .8, -.4)), left=((-1.75, 1.35, -.50), (-.5, .9, 0), (-.8, .7, 0)))
    c.whip(34, cobra(0, 80, 8), "out", .7).splay(16, 0).splay(38, 34, "out", .4).splay(62, 40).splay(72, 0, "in", .4).split(62, 0).split(72, 36, "in", .4)
    c.key(61, "linear", hips=(0, .04, .30, 12, 0, 0), chest=(20, 0, 0), head=(-14, 0, 0), right=((1.25, 1.75, -.80), (.1, 1, -.1), (.5, .8, -.3)), left=((-1.75, 1.60, -.30), (-.5, .9, .1), (-.8, .7, .1)))
    c.whip(63, cobra(0, 90, 9.5), "linear")
    c.key(58, left_foot=s["left_foot"])
    c.key(68, "in", hips=(0, -.12, -.12, -14, 0, 0), chest=(-10, 0, 0), left_foot=(-.36, -.80, 0, 6, 0))
    c.hit(72, right=((.35, -.10, -2.10), (0, -.08, -1), (0, -.3, -1)), left=((-1.95, -.10, -.90), (-1, 0, -.3), (-1, -.1, -.4)), hips=(0, -.48, -.40, -32, 0, 0), chest=(-26, 0, 0), head=(20, 0, 0))
    c.whip(72, ahead(0, -7), "in", .4)
    c.key(78, "out", hips=(0, -.55, -.42, -35, 0, 0), chest=(-30, 0, 0))
    c.key(92, "linear", hips=(0, -.52, -.40, -34, 0, 0), chest=(-28, 0, 0), left_foot=(-.36, -.80, 0, 6, 0))
    c.whip(94, ahead(0, -10)).split(96, 36).split(120, 0, "inout", .8)
    c.key(112, "inout", hips=(.02, -.16, -.10, -8, 0, 0), chest=(-4, 0, 0), head=(0, 0, 0), right=((1.0, -.80, -1.0), (.3, -.2, -1)), left=((-1.0, -.55, -.75), (-.35, .4, -.8)))
    c.key(122, left_foot=s["left_foot"])
    c.mark("release", 63).mark("trail_on", 64).mark("trail_off", 78).mark("recover", 92)
    tail(c, 122, 138)

    # ------------------------------------------------ coil: a lasso, then all the way round
    c = new("attack_coil", 150)
    c.guard(0)
    c.whip(0, ring(1))
    c.key(16, "out", hips=(0, .02, .05, 6, -14, 0), chest=(10, -8, 4), head=(-14, 6, 0), right=((.62, 2.60, -.05), (-.7, .2, -.7), (0, 1, 0)), left=((-1.35, -.95, -.15), (-.5, -.4, -.5)))
    lasso = lambda b, p, lag=11, first=30: [(b - lag * i, first if i == 0 else p) for i in range(N)]
    c.whip(24, lasso(330, 10), "in", .3)
    for k, f in enumerate((38, 51, 64)):
        a = 2 * pi * k / 3
        c.key(f, "linear", hips=(.06 * cos(a), .02, .06 * sin(a), 6 + 2 * cos(a), -14, 2 * sin(a)), chest=(12, -10, 4), right=((.62 + .22 * cos(a), 2.62, -.05 + .22 * sin(a)), (-.7 + .4 * k, .2, -.7), (0, 1, 0)))
    c.whip(66, lasso(330 + 720, 12), "linear")
    c.key(69, "in", hips=(0, .06, .05, 2, -40, 0), chest=(6, -30, 0), head=(-6, 30, 0), right=((1.30, 1.55, .85), (.6, .2, .7), (.6, .6, .5)))
    c.hit(78, "linear", hips=(0, -.42, 0, -8, 40, 0), chest=(-10, 34, 0), head=(4, -30, 0), right=((.55, -.35, -1.95), (-.6, 0, -.8), (.2, -.1, -1)), left=((-1.70, -.10, .55), (-.8, .1, .6), (-1, 0, .3)))
    c.key(88, "out", hips=(0, -.52, 0, -10, 78, 0), chest=(-12, 46, 0), head=(4, -50, 0), right=((-.95, -.45, -1.55), (-1, 0, 0), (-.6, -.2, -.8)))
    c.whip(78, lasso(330 + 720 + 330, -2, 9, -8), "linear")
    c.whip(94, lasso(330 + 720 + 330 + 300, -8, 6, -12), "out")
    c.key(69, left_foot=(-.42, -.30, 0, 14, 0), right_foot=(.42, .34, 0, -18, 0))
    c.key(106, "inout", hips=(0, -.24, 0, -6, 24, 0), chest=(-6, 14, 0), head=(0, -14, 0), right=((.70, -.80, -1.15), (0, -.1, -1)), left=((-1.1, -.55, -.60), (-.35, .4, -.8)))
    c.key(126, left_foot=s["left_foot"], right_foot=s["right_foot"])
    c.flare(0, 0).flare(60, 6).flare(78, 26, "in").flare(92, 18).flare(120, 0)
    c.mark("release", 69).mark("trail_on", 69).mark("trail_off", 92).mark("recover", 98)
    c.whip(138, ring(5), "inout", .8)
    c.guard(150, "inout")

    # ------------------------------------------------ thorns: shuts like a bud, bursts
    c = new("attack_thorns", 108)
    c.guard(0)
    c.whip(0, ring())
    bud = dict(hips=(0, -.12, .06, -10, 0, 0), chest=(-34, 0, 0), head=(-30, 0, 0), right=((-.34, .12, -.80), (-.7, .5, -.2), (-.6, .4, -.4)), left=((.34, -.02, -.98), (.6, .7, -.2), (.6, .4, -.5)))
    c.key(14, "out", **bud)
    c.whip(18, coil(0, 62, 5, -58), "out", .4)
    c.key(12, right_foot=(.24, .14, 0, -10, 0), left_foot=(-.24, -.10, 0, 8, 0))
    c.key(40, "linear", **{**bud, "hips": (0, -.16, .08, -12, 8, 0), "chest": (-40, 8, 0), "head": (-36, 0, 0)})
    c.whip(41, coil(24, 66, 7, -58), "linear")
    c.key(45, "in", hips=(0, -.30, .04, -4, 0, 0), chest=(-6, 0, 0))
    c.hit(49, hips=(0, .10, 0, 8, 0, 0), chest=(20, 0, 0), head=(14, 0, 0), right=((1.80, -.55, -.10), (1, -.2, .1), (1, -.5, 0)), left=((-1.80, -.55, -.10), (-1, -.2, .1), (-1, -.5, 0)))
    c.whip(51, [(a, -10) if i else (-90, -30) for i, (a, _) in enumerate(ring(0, 30, -70))], "in")
    c.flare(0, 0).flare(14, -17, "out").flare(41, -22, "linear").flare(49, 46, "in").flare(62, 34, "out").flare(88, 0)
    c.key(56, "out", hips=(0, .04, 0, 6, 0, 0), chest=(22, 0, 0), right=((1.85, -.70, .05), (1, -.2, .1), (1, -.5, 0)), left=((-1.85, -.70, .05), (-1, -.2, .1), (-1, -.5, 0)))
    c.key(74, "inout", hips=(0, -.10, 0, 0, -4, 0), chest=(8, 0, 0), head=(4, 0, 0), right=((1.40, -.95, -.35), (.8, -.2, -.5)), left=((-1.35, -.85, -.40), (-.8, .2, -.5)))
    c.key(88, right_foot=s["right_foot"], left_foot=s["left_foot"])
    c.mark("release", 42).mark("recover", 66)
    tail(c, 90, 108)

    # ------------------------------------------------ vault: hooks the far side of the garden and pulls
    c = new("attack_vault", 156)
    c.guard(0)
    c.whip(0, ring())
    c.key(9, "out", hips=(0, -.10, .10, 4, -34, 0), chest=(4, -26, 0), head=(0, 30, 0), right=((1.45, -.20, .95), (.5, .1, .9), (.7, 0, .6)))
    c.whip(12, trail(0, 6, -180), "out")
    c.key(20, "strike", hips=(0, -.10, -.20, -10, 14, 0), chest=(-6, 14, 0), head=(4, -12, 0), right=((.42, .35, -2.05), (0, .1, -1), (0, .1, -1)))
    c.whip(24, ahead(0, 4, 1.5), "in", .7)
    # leans back against it with both hands
    pull = dict(hips=(0, -.72, .74, 26, -10, 0), chest=(8, -8, 0), head=(-26, 8, 0), right=((.30, -.30, -.42), (0, .12, -1), (0, -.1, -1)), left=((-.05, -.42, -.10), (0, .1, -1), (.2, -.2, -1)))
    c.key(33, "out", **pull)
    c.key(22, right_foot=s["right_foot"], left_foot=s["left_foot"])
    c.key(33, right_foot=(.34, -.10, 0, -12, 0), left_foot=(-.34, -.72, .10, 8, -18))
    c.whip(36, ahead(0, 1, .7))
    c.key(54, "linear", **{**pull, "hips": (0, -.86, .86, 30, -12, 0)})
    c.key(54, right_foot=(.34, -.10, 0, -12, 0), left_foot=(-.34, -.72, .10, 8, -18))
    c.whip(57, ahead(0, 0, .4), "linear")
    c.key(60, "in", hips=(0, .30, .20, -30, 0, 0), chest=(10, 0, 0), head=(16, 0, 0), right=((.40, .95, -1.95), (0, .2, -1), (0, .4, -1)), left=((-1.1, -.80, .95), (-.4, 0, 1), (-.5, -.6, .7)))
    c.key(62, right_foot=(.20, .95, .45, -6, 40), left_foot=(-.20, 1.05, .35, 6, 40))
    c.key(70, "out", hips=(0, 1.55, 0, -52, 10, 0), chest=(20, 0, 0), head=(26, 0, 0), right=((.45, 2.30, -1.60), (0, .1, -1), (0, .7, -.8)), left=((-1.35, .70, 1.0), (-.5, 0, 1), (-.7, -.4, .7)), right_foot=(.16, 1.60, 1.35, -6, 40), left_foot=(-.16, 1.75, 1.15, 6, 40))
    c.whip(68, ahead(0, -18, -1), "in")
    c.whip(76, [(-20 * i, -30 + 14 * i) for i in range(N)], "linear")
    c.key(79, "inout", hips=(0, 1.55, 0, 6, 0, 0), chest=(16, 0, 0), head=(-10, 0, 0), right=((.95, 2.35, .25), (.2, .4, .8), (.3, 1, .1)), left=((-1.0, 2.20, .15), (-.2, 1, .4), (-.3, 1, .1)), right_foot=(.30, .10, 1.50, -8, 20), left_foot=(-.30, -.30, 1.40, 8, 20))
    c.whip(82, cobra(0, 118, 6), "linear")
    c.hit(87, "in", hips=(0, -1.00, -.05, -34, 6, 0), chest=(-30, 0, 0), head=(20, 0, 0), right=((.62, -1.55, -1.95), (.1, -.05, -1), (.1, -.7, -1)), left=((-.72, -2.28, -1.05), (-.2, .2, -1), (-.2, -1, -.4)), right_foot=(.50, .55, 0, -20, 20), left_foot=(-.42, -.40, 0, 14, 0))
    c.whip(88, ahead(0, -14), "in", .15)
    c.flare(0, 0).flare(56, 0).flare(80, 26).flare(87, 48, "in").flare(104, 26).flare(140, 0)
    c.key(94, "out", hips=(0, -1.12, -.05, -38, 6, 0), chest=(-34, 0, 0))
    c.key(108, "linear", hips=(0, -1.08, -.03, -36, 6, 0), chest=(-32, 0, 0), head=(10, 0, 0), right_foot=(.50, .55, 0, -20, 20), left_foot=(-.42, -.40, 0, 14, 0))
    c.whip(108, ahead(0, -14))
    c.key(130, "inout", hips=(0, -.24, 0, -8, -4, 0), chest=(-6, 0, 0), head=(0, 0, 0), right=((1.0, -.90, -.95), (.4, -.2, -.9)), left=((-1.0, -.75, -.80), (-.35, .3, -.8)))
    c.key(140, right_foot=s["right_foot"], left_foot=s["left_foot"])
    c.mark("release", 57).mark("trail_on", 80).mark("trail_off", 92).mark("recover", 106)
    tail(c, 144, 156)

    # ------------------------------------------------ roots: one claw into the bed, three pushes
    c = new("attack_roots", 204)
    c.guard(0)
    c.whip(0, ring())
    c.key(14, "out", hips=(0, -.05, .12, 8, 20, 0), chest=(14, 22, -6), head=(-12, -16, 4), left=((-.95, 2.45, .20), (-.2, .4, .9), (-.1, 1, .1)), right=((1.45, -.85, .10), (.6, -.3, -.4)))
    c.key(20, left_foot=(-.36, -.62, 0, 8, 0), right_foot=(.34, .66, 0, -14, 30))
    c.key(38, "inout", hips=(0, -.62, .10, 6, 24, 0), chest=(16, 26, -8), head=(-8, -20, 6), left=((-1.0, 2.05, .40), (-.2, .4, .9), (-.1, 1, .1)))
    c.key(62, "linear", hips=(0, -.70, .14, 8, 26, 0), chest=(19, 28, -9), head=(-6, -22, 7), left=((-1.02, 2.05, .52), (-.2, .4, .9), (-.1, 1, .1)))
    down = dict(hips=(0, -1.05, -.22, -34, -18, 0), chest=(-34, -14, 4), head=(10, 16, 0), left=((-.40, -2.42, -1.62), (0, .3, -1), (0, -1, -.15)), right=((1.30, -1.55, .10), (.7, -.2, -.3)))
    c.key(68, "strike", **down)
    c.key(66, left_foot=(-.36, -.62, 0, 8, 0), right_foot=(.40, .95, 0, -14, 48))
    push = lambda k: dict(hips=(0, -1.22, -.26, -38, -20 - 3 * k, 0), chest=(-42, -16, 5), head=(-2, 16, 0), right=((1.55, -1.75, .25), (.8, -.1, -.1)))
    lift = lambda k: dict(hips=(0, -.92, -.16, -28, -14, 0), chest=(-24, -12, 3), head=(16, 10, 0), right=((1.45, -1.05, .35), (.7, .1, .2)))
    for k, f in enumerate((72, 114, 156)):
        if k:
            c.key(f - 11, "inout", **lift(k))
        c.hit(f, "in", **push(k))
        c.key(f + 6, "out", hips=(0, -1.16, -.24, -36, -19, 0), chest=(-38, -15, 5))
        c.flare(f - 6, 0).flare(f, 24, "in").flare(f + 22, 0)
        c.key(f + 5, left=down["left"])
    c.key(168, left_foot=(-.36, -.62, 0, 8, 0), right_foot=(.40, .95, 0, -14, 48))
    c.key(166, left=down["left"])
    c.key(184, "inout", hips=(0, -.30, .04, -10, -6, 0), chest=(-8, -4, 0), head=(0, 4, 0), left=((-1.0, -.85, -1.10), (-.3, .4, -.8)), right=((1.15, -.95, -.50), (.5, -.2, -.8)), right_foot=(.32, .40, 0, -14, 10))
    c.key(194, left_foot=s["left_foot"])
    creepy = lambda k: [(y + 14 * (1 if (i + k) % 2 else -1), p + (30 if i > 1 and (i + k) % 3 == 0 else 0)) for i, (y, p) in enumerate(ring())]
    c.whip(40, creepy(0)).whip(66, creepy(1))
    for k, f in enumerate((74, 92, 116, 134, 158, 176)):
        c.whip(f, creepy(k) if k % 2 else ring(), "out")
    c.mark("release", 66).mark("recover", 168)
    tail(c, 192, 204)

    # ------------------------------------------------ thicket: the whole garden gets up
    c = new("attack_thicket", 168)
    c.guard(0)
    c.whip(0, ring())
    c.key(12, "inout", hips=(0, -.40, 0, -14, 0, 0), chest=(-26, 0, 0), head=(-22, 0, 0), right=((.70, -1.45, -.85), (.2, -.2, -1)), left=((-.70, -1.45, -.85), (-.2, 0, -1), (-.1, -1, -.3)))
    c.key(48, "out", hips=(0, .06, .04, 6, 0, 0), chest=(14, 0, 0), head=(14, 0, 0), right=((1.20, 2.25, -.15), (.2, .9, .2), (.4, 1, 0)), left=((-1.20, 2.25, -.15), (-.2, .3, .9), (-.4, 1, 0)))
    c.whip(24, coil(0, 58, 6), "inout", .8)
    c.whip(58, [(-90, 40)] + [(-120 - 74 * i, 24) for i in range(N - 1)], "inout", .5)
    c.key(88, "linear", hips=(0, .16, .08, 10, 0, 0), chest=(20, 0, 0), head=(22, 0, 0), right=((1.30, 2.35, .10), (.2, .9, .3), (.4, 1, .1)), left=((-1.30, 2.35, .10), (-.2, .3, .9), (-.4, 1, .1)), right_foot=(.24, .10, .0, -10, 34), left_foot=(-.24, -.06, 0, 10, 34))
    c.whip(90, [(-270, 44)] + [(-480 - 80 * i, 27) for i in range(N - 1)], "linear")
    c.hit(102, "strike", hips=(0, -.78, -.10, -26, 0, 0), chest=(-30, 0, 0), head=(26, 0, 0), right=((1.65, -1.30, -.85), (.6, -.4, -.7), (.6, -.8, -.3)), left=((-1.65, -1.30, -.85), (-.6, .1, -.7), (-.6, -1, -.3)), right_foot=(.48, .30, 0, -18, 0), left_foot=(-.44, -.28, 0, 14, 0))
    c.whip(104, [(-360 - 60, -30)] + [(-360 - 40 + 12 * i, -10) for i in range(N - 1)], "in").split(84, 0).split(104, 120, "in").split(128, 120).split(152, 0)
    c.flare(0, 0).flare(12, -8).flare(88, 14).flare(102, 50, "in").flare(120, 38).flare(152, 0)
    c.key(108, "out", hips=(0, -.90, -.12, -30, 0, 0), chest=(-34, 0, 0))
    c.key(126, "linear", hips=(0, -.84, -.10, -28, 0, 0), chest=(-32, 0, 0), head=(20, 0, 0))
    c.key(150, "inout", hips=(.02, -.20, 0, -8, -6, 0), chest=(-4, -3, 0), head=(0, 3, 0))
    c.key(126, right_foot=(.48, .30, 0, -18, 0), left_foot=(-.44, -.28, 0, 14, 0))
    c.key(148, right_foot=s["right_foot"], left_foot=s["left_foot"])
    c.whip(156, ring(-1), "inout", .6)
    c.mark("release", 90).mark("recover", 124)
    c.guard(168, "inout")

    # ------------------------------------------------ asleep: a rose somebody left on the ground
    curled = dict(hips=(0, -1.46, .10, -12, 0, 0), chest=(-46, 0, 0), head=(-38, 0, 0), gaze=0.0, right=((.62, -2.0, -.95), (.2, 0, -1), (.1, -.5, -1)), left=((-.42, -1.85, -1.05), (.7, .2, -.7), (.4, -.4, -1)),
                  right_foot=(.26, .85, .10, -6, 60), left_foot=(-.26, .80, .10, 6, 60))

    def sleep(f):
        b = sin(2 * pi * f / 240)
        return {**s, **curled, "hips": (0, -1.46 + .02 * b, .10, -12 - b, 0, 0), "chest": (-46 + 2.5 * b, 0, 0), "head": (-38 - 2 * b, 0, 0)}
    bed = coil(0, 58, -8, -30)
    made("sleep", 240, sleep, lambda f: bed).mark("own", 0)

    c = new("wake", 144)
    c.key(0, **{**s, **curled})
    c.whip(0, bed)
    # first the whip, then a hand, then all of her, the face last
    c.whip(30, [(y + 22 * (1 if i % 2 else -1), p + (28 if i in (4, 7) else 0)) for i, (y, p) in enumerate(bed)], "inout", 1.0)
    c.key(22, "linear", hips=(0, -1.46, .10, -12, 0, 0), chest=(-44, 0, 0), head=(-38, 0, 0))
    c.key(26, "inout", left=curled["left"])
    c.key(44, "out", left=((-1.10, .70, -1.55), (-.3, .6, -.6), (-.2, .8, -.8)), head=(-34, 0, 14))
    c.key(40, right_foot=curled["right_foot"], left_foot=curled["left_foot"])
    c.key(60, right_foot=(.26, .50, .06, -6, 40), left_foot=s["left_foot"])
    c.key(84, "inout", hips=(0, .02, .06, 2, 0, 0), chest=(-14, 0, 0), head=(-40, 0, 16), left=((-1.25, 1.55, -.95), (-.3, .6, .3), (-.3, 1, -.2)), right=((1.35, -.70, -.40), (.6, -.1, -.6)))
    c.key(74, right_foot=s["right_foot"])
    c.key(98, "out", chest=(8, 0, 0), head=(-26, 0, 24), left=((-1.45, .70, -1.0), (-.6, .7, -.2), (-.6, .4, -.4)))
    c.key(102, "linear", head=(-26, 0, 24), gaze=.6)
    c.key(108, "expo", head=(6, 0, -10), gaze=1)
    c.whip(84, coil(0, 50, 18), "inout", 1.2)
    c.whip(110, cobra(0, 72, 10), "out", .8)
    c.whip(140, ring(), "inout", .8)
    c.key(122, "linear", hips=(0, .03, .04, 3, 0, 0), chest=(10, 0, 0), head=(4, 0, -13))
    c.flare(0, 0).flare(44, 0).flare(84, 14).flare(120, 0)
    for f, w in ((0, 0), (70, 0), (96, .16), (126, 0)):
        swords(c, f, w)
    c.mark("own", 0)
    c.guard(144, "inout")

    # ------------------------------------------------ the second half: the face opens and the swords stand up
    c = new("roar", 120)
    c.guard(0)
    c.whip(0, ring())
    c.key(8, "expo", hips=(.05, -.30, .16, 10, -12, 4), chest=(14, -14, 6), head=(10, -10, 12))
    clutch = dict(hips=(0, -.62, .02, -22, 8, 0), chest=(-36, 6, 0), head=(-34, 0, 8), right=((.36, .34, -1.02), (-.5, .6, -.3), (-.4, .6, -.4)), left=((-.34, .42, -1.05), (.5, .8, -.2), (.35, .8, -.3)))
    c.key(20, "inout", **clutch)
    for f in range(24, 56, 4):
        w = (f - 20) / 36
        c.key(f, "linear", head=(-34 - 3 * w, (5 if f % 8 else -5) * w, 8 + (3 if f % 8 else -3) * w))
    c.key(54, "linear", **{**clutch, "hips": (0, -.76, .04, -26, 8, 0), "chest": (-42, 6, 0), "head": (-38, 0, 8)})
    c.whip(30, coil(0, 40, -35, -50), "inout", .6).whip(56, coil(20, 46, -30, -50), "linear")
    c.key(66, "back", hips=(0, .16, .16, 14, 0, 0), chest=(30, 0, 0), head=(26, 0, 0), right=((1.75, .95, .30), (.7, .6, .1), (.9, .4, .2)), left=((-1.75, .95, .30), (-.7, .6, .1), (-.9, .4, .2)))
    c.key(54, right_foot=s["right_foot"], left_foot=s["left_foot"])
    c.key(66, right_foot=(.44, .28, 0, -20, 0), left_foot=(-.44, -.26, 0, 16, 0))
    c.whip(72, cobra(0, 70, 6), "out", .5).split(56, 0).split(76, 60, "out").split(94, 52).split(114, 0)
    c.key(94, "linear", hips=(0, .12, .14, 12, 0, 0), chest=(27, 0, 0), head=(20, 0, 0), right=((1.80, .85, .25), (.7, .6, .1), (.9, .4, .2)), left=((-1.80, .85, .25), (-.7, .6, .1), (-.9, .4, .2)))
    c.whip(92, cobra(0, 76, 8), "linear")
    face(c, 0, 0)
    for f, w in ((24, 0), (32, .05), (36, .02), (44, .09), (48, .04), (55, .11)):
        face(c, f, w, "linear")
    face(c, 64, 1.12, "out")
    face(c, 72, 1)
    swords(c, 0, 0)
    for f, w in ((30, 0), (42, .03), (54, .06)):
        swords(c, f, w)
    # one pair after the other, outermost last to arrive
    late = lambda i: (0, 0, 5, 5, 10, 10)[i]
    swords(c, 60, .04, "linear", late)
    swords(c, 74, 1.10, "out", late)
    swords(c, 86, 1, "inout", late)
    c.flare(0, 0).flare(54, -8).flare(66, 46, "in").flare(92, 26).flare(116, 0)
    c.key(108, right_foot=s["right_foot"], left_foot=s["left_foot"])
    c.whip(117, ring(), "inout", .5)
    c.guard(120, "inout")
    swords(c, 120, 1)
    face(c, 120, 1)
    c.mark("own", 0)

    c = add(Clip("phase2", 120))
    c.fn = lambda f: dict(s)
    c.whip(0, ring())
    c.only = tuple(f"Sword{i + 1}" for i in range(6)) + ("MaskLeft", "MaskRight")
    for f, w in ((0, 1), (60, 1.035), (120, 1)):
        swords(c, f, w)
        face(c, f, 1 + (w - 1) * 2)

    # ------------------------------------------------ on one knee, up again, held, dead
    knee = dict(hips=(.05, -1.12, .22, -18, -12, 3), chest=(-30, -8, 6), head=(-24, -6, 10), right=((.98, -2.20, -.62), (.5, .05, -.9), (.2, -1, -.3)), left=((-.42, -.62, -.92), (.7, .2, -.6), (.5, -.2, -.8)),
                right_foot=(.34, 1.00, .10, -6, 60), left_foot=(-.36, -.56, 0, 10, 0))
    limp = [(y, -12) for y, _ in ring(0, 26, -50)]
    c = new("kneel", 18)
    c.guard(0)
    c.whip(0, ring())
    c.key(3, "expo", hips=shifted(h, 0, -.05, .22, 16, -6, 3), chest=(26, -10, 6), head=(20, -10, 8), right=((1.45, -.35, -.2), (.5, .3, -.6)), left=((-1.40, -.20, -.3), (-.5, .7, -.4)))
    c.key(9, right_foot=(.32, .85, .10, -8, 46))
    c.key(14, "in", **knee)
    c.whip(16, limp, "out", .4)
    c.key(18, "out", hips=(.05, -1.18, .22, -20, -12, 3), chest=(-35, -8, 6), head=(-30, -6, 12))

    c = new("rise", 36)
    c.guard(0)
    c.key(0, **{**knee, "hips": (.05, -1.18, .22, -20, -12, 3), "chest": (-35, -8, 6), "head": (-30, -6, 12)})
    c.whip(0, limp)
    c.key(16, "inout", hips=(0, -.45, .10, -14, -6, 0), chest=(-16, 0, 0), head=(-20, 0, 6), right=((1.20, -1.40, -.60), (.5, -.1, -.8)), left=((-.90, -.75, -.95), (-.1, .3, -.9)))
    c.key(16, right_foot=(.32, .60, .12, -10, 20))
    c.key(26, "out", hips=(0, .02, .04, 2, -8, 0), chest=(10, -4, 2), head=(6, 4, -4), right_foot=s["right_foot"])
    c.whip(33, ring(), "inout", .8)
    c.guard(36, "inout")

    def pinned(f):
        t = 2 * pi * f / 60
        q = .015 * sin(9 * t)
        return {"hips": (q, -.10 + .03 * sin(t), .12, 12 + 1.5 * sin(t), -6, 2), "chest": (20 + 3 * sin(t + .4), -6, 2 + .8 * sin(9 * t)), "head": (24 + 4 * sin(2 * t), 0, 10), "gaze": .2,
                "right": ((1.30, -.80 + q, .20), (.4, -.5, -.4)), "left": ((-1.05, .10 + .06 * sin(3 * t), -1.10), (-.2, .8, -.6)), "right_foot": (.30, .30, 0, -14, 24), "left_foot": (-.28, -.10, 0, 10, 16)}
    slack = [(-70, -78)] + limp[1:]
    made("pinned", 60, pinned, lambda f: [(y + 4 * sin(2 * pi * f / 60 - i), p) for i, (y, p) in enumerate(slack)])

    # falls in on herself, short: what is there without a long death
    c = new("death", 54)
    c.guard(0)
    c.whip(0, ring())
    c.key(3, "expo", hips=shifted(h, 0, .04, .22, 20, -8, 3), chest=(32, -6, 4), head=(26, 0, 8), right=((1.65, .35, .1), (.7, .5, 0)), left=((-1.60, .55, 0), (-.6, .8, .1)))
    c.key(20, "in", hips=(0, -1.15, .14, -4, 0, 0), chest=(-14, 0, 0), head=(-20, 0, 6), right=((1.10, -1.55, -.55), (.6, -.3, -.6)), left=((-1.0, -1.30, -.70), (-.4, -.2, -.7)), right_foot=(.26, .85, .10, -6, 60), left_foot=(-.26, .75, .10, 6, 60))
    c.whip(24, limp, "out", .5)
    c.key(40, "inout", **{**curled, "hips": (0, -1.52, .10, -14, 0, 0), "chest": (-52, 0, 0)})
    c.key(54, "out", hips=(0, -1.56, .10, -15, 0, 0), chest=(-55, 0, 0), head=(-42, 0, 6))

    opened(c)
    swords(c, 8, .96, "out")
    swords(c, 38, 0, "in", lambda i: (6, 6, 3, 3, 0, 0)[i])
    face(c, 54, .9)

    # the long one: the swords let go of her one after the other, she reaches for the last, and lies down as a flower
    c = new("death_full", 168)
    c.guard(0)
    c.whip(0, ring())
    c.key(4, "expo", hips=shifted(h, 0, .06, .26, 22, -8, 3), chest=(34, -6, 4), head=(28, 0, 8), right=((1.70, .55, .1), (.7, .5, 0)), left=((-1.65, .75, 0), (-.6, .8, .1)))
    c.key(16, "inout", hips=(.05, -.18, .20, 8, -10, 4), chest=(10, -6, 6), head=(-6, -6, 12))
    c.whip(20, cobra(0, 60, 14), "out", .6)
    c.key(18, right_foot=s["right_foot"])
    c.key(30, right_foot=(.38, .72, 0, -20, 0))
    c.key(38, "inout", hips=(-.12, -.34, .32, -10, 16, -6), chest=(-18, 10, -8), head=(-18, 10, -10), right=((1.0, -1.25, -.70), (.6, -.4, -.6)), left=((-.55, -.35, -1.05), (.3, .6, -.7)))
    c.whip(48, limp, "in", .4)
    c.key(62, "in", hips=(0, -1.20, .20, -6, 0, 0), chest=(-10, 0, 0), head=(-20, 0, 4), right=((1.05, -1.75, -.60), (.6, -.2, -.7)), left=((-1.0, -1.45, -.75), (-.4, -.1, -.7)), right_foot=(.28, .95, .10, -6, 60), left_foot=(-.28, .85, .10, 6, 60))
    c.key(70, "out", hips=(0, -1.26, .20, -8, 0, 0), chest=(-20, 0, 0))
    # one hand goes up to what is still standing behind her
    c.key(98, "inout", hips=(0, -1.16, .16, 4, 0, 0), chest=(12, 10, -4), head=(24, 16, -8), left=((-.95, 1.85, -.55), (-.1, .8, .3), (-.1, 1, -.1)))
    c.key(112, "linear", chest=(14, 12, -5), head=(28, 18, -9), left=((-.90, 2.05, -.45), (-.1, .8, .3), (-.1, 1, -.1)))
    c.key(140, "in", **{**curled, "hips": (0, -1.50, .10, -14, 0, 0), "chest": (-50, 0, 0), "head": (-36, 0, 8)})
    c.key(152, "out", hips=(0, -1.56, .10, -16, 0, 0), chest=(-56, 0, 0), head=(-44, 0, 8))
    c.key(168, "linear", hips=(0, -1.57, .10, -16, 0, 0), chest=(-57, 0, 0))
    opened(c)
    for i, a in enumerate(OPEN):
        f = (112, 84, 66, 50, 36, 22)[i]
        n = f"Sword{i + 1}"
        for g, w, how in ((f, 1, "linear"), (f + 16, -.06, "in"), (f + 23, .07, "out"), (f + 30, 0, "in")):
            c.extra(n, g, (0, 0, a * w), how)
    for f, w in ((124, 1), (142, .02), (150, .10), (168, .07)):
        face(c, f, w, "in")
    c.flare(0, 0).flare(62, 14, "in").flare(140, 0)
    return m, clips
