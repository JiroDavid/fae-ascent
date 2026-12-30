"""Felyn, claws: a cat with something in its paws. She does not stand in front of what she kills: she pounces, gets on it,
and uses all four. The enemies, the beats and the travel: ../../finishers/felyn.py."""
import clip6
from felyn_home import HOME
from twinpair import follow, standing, step, turned, twin

# nine scenes have to fit in one script of 200000 characters, so these keys may sit a little further off than finish6 asks.
# Only this race's export is touched, one race is exported in a process
for name in clip6.TRACKS:
    clip6.ROOM[name] = tuple(v * 1.8 for v in clip6.ROOM.get(name, (0.4, 0.008)))

RIGHT, LEFT = HOME["right_foot"], HOME["left_foot"]
# the hind legs, in the space of the torso once she rides
CROUCH = dict(right_foot=(0.9, -0.55, 1.15, -30), left_foot=(-0.9, -0.55, 1.15, 30))
LEAP = dict(right_foot=(0.55, 0.9, 0.35, -8), left_foot=(-0.55, 0.6, 0.5, 8))
KICK = dict(right_foot=(0.55, -1.5, 0.9, 0), left_foot=(-0.55, -1.5, 0.9, 0))


def start(d):
    d.guard(0)
    d.edge = None
    return (d.pair.beats[x] for x in ("contact", "hold", "cut", "free", "length"))


def end(d, n):
    d.edge = None
    d.guard(n, "inout")


def paws(yaw=0, arm=8, lift=-30, slide=0.3, **more):
    """Both paws the same, mirrored. No claws in anything."""
    one = dict(arm=arm, lift=lift, slide=slide, blade=0, tilt=0, on=0, reach=0, depth=0, ox=0, oy=0)
    two = {"l" + n: -v if n in ("arm", "blade", "ox") else v for n, v in one.items()}
    return {"yaw": yaw, **one, **two, **more}


def sunk(yaw=0, wide=0.2, oy=0.0, **more):
    """Both claws in, wide studs to each side of the middle of the chest."""
    one = dict(arm=-6, lift=0, slide=0.5, blade=0, tilt=0, on=1, reach=1, depth=1.7, ox=wide, oy=oy)
    two = {"l" + n: -v if n in ("arm", "blade", "ox") else v for n, v in one.items()}
    return {"yaw": yaw, **one, **two, **more}


def hind(d, frame, pose, ease="inout", **more):
    d.key(frame, ease, ride=1, **{**pose, **more})


def pounce_low(d, s, c):
    """Flat to the ground, the tail end up, wriggling: the wind up of every pounce."""
    return {
        c - 14: paws(-4, 34, -34, 0.5, lean=46, side=4, x=0.1, y=-1.4, z=0.35),
        c - 10: paws(6, 30, -34, 0.55, lean=50, side=-4, x=-0.1, y=-1.45, z=0.5),
        c - 6: paws(-4, 80, -6, 0.4, lean=44, side=0, x=0, y=-1.4, z=0.55),
    }


def crouched(d, c, until):
    d.key(0, right_foot=RIGHT, left_foot=LEFT, head=(0, 0, 0), ride=0, grip=0)
    d.foot("right", 0, 3, RIGHT[0], RIGHT[1], RIGHT[3])
    d.foot("left", 0, 3, LEFT[0], LEFT[1], LEFT[3])
    d.key(5, right_foot=(1.05, 1.3, 0.4, -38))
    d.foot("right", 8, until - 1, 1.1, 1.7, -34)
    d.key(5, left_foot=(-0.85, -0.9, 0.3, 10))
    d.foot("left", 8, until - 1, -0.95, -1.0, 14)


def landed(d, first, n):
    """All four on the ground where the root is at the end, and up from there."""
    r = d.root(n).p
    d.foot("right", first, n - 12, r[0] + 1.1, r[2] + 1.6, -34)
    d.foot("left", first, n - 12, r[0] - 0.95, r[2] - 1.0, 14)
    d.foot("right", n - 4, n, r[0] + RIGHT[0], r[2] + RIGHT[1], RIGHT[3])
    d.foot("left", n - 6, n, r[0] + LEFT[0], r[2] + LEFT[1], LEFT[3])
    d.key(n - 8, right_foot=(1.05, 1.35, 0.35, -36), left_foot=(-0.85, -1.0, 0.3, 10))


def small(d):
    """pounces, both paws into it, rolls onto her back with it on top of her, rakes it with both hind legs and throws it off
    over her feet, then is up on all fours"""
    follow(d)
    c, h, k, free, n = start(d)
    s = standing(d, True)
    twin(d, {
        0: s,
        **pounce_low(d, s, c),
        c - 3: paws(0, 100, 20, 0.6, lean=20, y=0.0, z=0.1),
        c: sunk(0, lean=40, y=-0.2, z=-0.2, side=0, x=0),
        c + 3: sunk(0, lean=20, y=-0.6, z=0.1),
        c + 9: sunk(6, lean=-58, y=-1.15, z=0.3, side=4),
        c + 15: sunk(-10, lean=-74, y=-1.2, z=0.4, side=-9),
        c + 19: sunk(10, lean=-68, y=-1.05, z=0.4, side=9),
        c + 23: sunk(-10, lean=-76, y=-1.2, z=0.4, side=-9),
        c + 26: sunk(8, lean=-70, y=-1.05, z=0.4, side=7),
        h: sunk(0, lean=-84, y=-1.25, z=0.45, side=0),
        k: sunk(0, lean=-60, y=-1.0, z=0.2, on=0.8, lon=0.8),
        k + 4: paws(0, 30, 70, 0.7, lean=-40, y=-1.1, z=0.1),
        k + 9: paws(0, 70, 30, 0.5, lean=4, y=-1.0, z=0),
        free: paws(-6, 30, -34, 0.55, lean=48, y=-1.45, z=0.2),
        free + 10: paws(-14, 30, -34, 0.45, lean=42, y=-1.35, z=0.2, side=3),
        n - 6: s,
        n: s,
    }, claws=True)
    crouched(d, c, c - 5)
    d.key(c - 5, ride=0)
    hind(d, c - 1, LEAP, "out")
    hind(d, c + 2, LEAP)
    hind(d, c + 7, CROUCH)
    up, down = (0.45, -1.7, 1.7, 0), (0.65, -0.6, 0.9, 0)
    for f, a in ((c + 13, 1), (c + 17, 0), (c + 21, 1), (c + 25, 0), (h - 3, 1)):
        r, l = (up, down) if a else (down, up)
        hind(d, f, dict(right_foot=r, left_foot=(-l[0], *l[1:])), "out")
    hind(d, h, CROUCH)
    hind(d, k + 1, KICK, "out")
    hind(d, k + 7, CROUCH)
    d.key(free - 2, ride=0)
    landed(d, free - 1, n)
    d.key(c - 8, head=(26, 0, 0))
    d.key(c, head=(14, 0, 0))
    d.key(c + 12, head=(-22, 0, 0))
    d.key(h, head=(-18, 0, 0))
    d.key(free, head=(20, 0, 0))
    d.key(n - 2, head=(0, 0, 0))
    end(d, n)


def big(d):
    """leaps at its chest with both paws thrown wide, rides it to the ground with the claws in, takes her time with the left
    one, and kicks off backwards over and onto all fours"""
    c, h, k, free, n = start(d)
    s = standing(d, True)
    twin(d, {
        0: s,
        **pounce_low(d, s, c - 1),
        c - 3: paws(0, 66, 68, 0.7, lean=-14, y=0.4, z=-0.5, side=0, x=0),
        c: sunk(0, lean=26, y=0.2, z=-1.2),
        c + 3: sunk(0, lean=30, y=-0.3, z=-1.2),
        c + 10: sunk(-8, lean=16, y=-0.2, z=-1.1, side=6),
        c + 18: sunk(8, lean=28, y=-0.5, z=-1.1, side=-6),
        # she has it: up comes the left one
        c + 24: sunk(26, lean=4, y=0.0, z=-1.0, larm=-60, llift=64, lslide=0.7, lon=0, lreach=0, ldepth=0),
        c + 27: sunk(32, lean=0, y=0.1, z=-1.0, larm=-70, llift=72, lslide=0.7, lon=0, lreach=0, ldepth=0),
        c + 30: sunk(-22, lean=34, y=-0.5, z=-1.1),
        h: sunk(-6, lean=36, y=-0.6, z=-1.1, side=0),
        k: sunk(0, lean=36, y=-0.3, z=-1.0, on=0.8, lon=0.8),
        k + 4: paws(0, 76, 52, 0.7, lean=-30, y=0.1, z=-0.2),
        k + 6: paws(0, 90, 20, 0.6, lean=-140, y=0.0, z=0),
        k + 8: paws(0, 70, 0, 0.5, lean=-260, y=0.0, z=0),
        free - 1: paws(-6, 26, -34, 0.55, lean=-312, y=-1.45, z=0.1),
        free + 14: paws(-12, 30, -34, 0.45, lean=-318, y=-1.3, z=0.2),
        n - 6: dict(s, lean=s["lean"] - 360),
        n: dict(s, lean=s["lean"] - 360),
    }, claws=True)
    crouched(d, c, c - 9)
    d.key(c - 7, ride=0)
    hind(d, c - 3, LEAP, "out")
    hind(d, c, KICK, "in")
    hind(d, c + 5, CROUCH, "out")
    for f, x in ((c + 18, 0.1), (c + 27, -0.1), (h, 0.0)):
        hind(d, f, dict(right_foot=(0.95 + x, -0.5, 1.0, -30), left_foot=(-0.95 + x, -0.5, 1.0, 30)))
    hind(d, k + 2, KICK, "out")
    hind(d, k + 6, CROUCH)
    hind(d, free - 3, KICK)
    d.key(free - 1, ride=0)
    landed(d, free, n)
    d.key(c - 9, head=(28, 0, 0))
    d.key(c, head=(18, 0, 0))
    d.key(c + 27, head=(10, -24, 0))
    d.key(h, head=(26, 0, 0))
    d.key(k + 6, head=(-10, 0, 0))
    d.key(free, head=(24, 0, 0))
    d.key(n - 2, head=(0, 0, 0))
    end(d, n)


def boss(d):
    """a cat on a curtain: both claws in high, her whole weight under them while it throws itself about, and she tears her
    way down to the floor of it and kicks off"""
    c, h, k, free, n = start(d)
    s = standing(d, True)
    twin(d, {
        0: s,
        **pounce_low(d, s, c - 6),
        c - 6: paws(0, 80, 40, 0.6, lean=-12, y=0.0, z=-0.3, side=0, x=0),
        c - 3: paws(0, 40, 80, 0.7, lean=-20, y=0.2, z=-0.4),
        c: sunk(0, 0.2, 0.7, lean=30, y=0.1, z=-1.1),
        c + 4: sunk(0, 0.2, 0.6, lean=4, y=-0.5, z=-0.9),
        c + 11: sunk(12, 0.2, 0.4, lean=10, y=-0.8, z=-1.0, side=12, x=-0.3),
        c + 19: sunk(-14, 0.2, 0.4, lean=10, y=-0.8, z=-1.0, side=-12, x=0.3),
        c + 27: sunk(16, 0.3, 0.3, lean=-2, y=-1.1, z=-0.7, side=12, x=-0.4),
        # down, a claw at a time
        h - 6: sunk(-10, 0.4, 0.0, lean=14, y=-0.6, z=-0.8, side=-8, x=0.2),
        h: sunk(0, 0.5, -0.5, lean=30, y=-0.8, z=-1.1, side=0, x=0),
        k: sunk(0, 0.7, -0.8, lean=20, y=-0.7, z=-1.0, on=0.8, lon=0.8),
        k + 5: paws(0, 80, 46, 0.7, lean=-40, y=0.1, z=0),
        k + 11: paws(0, 90, 20, 0.6, lean=-150, y=0.0),
        k + 17: paws(0, 70, 0, 0.5, lean=-270, y=0.0),
        free - 2: paws(-6, 26, -34, 0.55, lean=-312, y=-1.45, z=0.1),
        free + 16: paws(-12, 30, -34, 0.45, lean=-318, y=-1.3, z=0.2),
        n - 6: dict(s, lean=s["lean"] - 360),
        n: dict(s, lean=s["lean"] - 360),
    }, claws=True)
    crouched(d, c, c - 15)
    d.key(c - 13, ride=0)
    d.key(c - 11, right_foot=(1.0, 0.9, 0.5, -34), left_foot=(-0.85, -0.4, 0.5, 14))
    hind(d, c - 6, LEAP, "out")
    hind(d, c, KICK, "in")
    # the legs swing out behind every throw
    for f, a in ((c + 4, 0), (c + 11, 1), (c + 19, -1), (c + 27, 1), (h - 6, -1)):
        hind(d, f, dict(right_foot=(0.55 + 0.35 * a, -1.0 + 0.9 * a, 0.9 - 0.3 * a, -8), left_foot=(-0.55 + 0.35 * a, -1.0 - 0.9 * a, 0.9 + 0.3 * a, 8)))
    hind(d, h, dict(right_foot=(0.6, -1.2, 1.35, -10), left_foot=(-0.6, -1.2, 1.35, 10)))
    hind(d, k + 2, KICK, "out")
    hind(d, k + 11, CROUCH)
    hind(d, free - 7, KICK)
    d.key(free - 4, ride=0)
    landed(d, free - 3, n)
    d.key(c - 14, head=(30, 0, 0))
    d.key(c, head=(-6, 0, 0))
    d.key(h, head=(22, 0, 0))
    d.key(k + 12, head=(-10, 0, 0))
    d.key(free, head=(24, 0, 0))
    d.key(n - 2, head=(0, 0, 0))
    end(d, n)


def giant(d):
    """a cat at a cupboard: claws behind both doors of the gate, she throws them open with her back and dives in with all
    of them"""
    c, h, k, free, n = start(d)
    s = standing(d, True)
    twin(d, {
        0: s,
        **pounce_low(d, s, 20),
        19: paws(0, 40, 66, 0.7, lean=-16, y=0.1, z=-0.4, side=0, x=0),
        24: sunk(0, 1.5, 0.6, lean=20, y=-0.2, z=-0.6),
        28: sunk(0, 1.5, 0.4, lean=34, y=-0.4, z=-0.9),
        34: sunk(0, 2.6, 0.2, lean=-30, y=-0.1, z=0.2),
        c - 4: paws(0, 70, 70, 0.7, lean=-34, y=0.3, z=0.3),
        c: sunk(0, lean=28, y=-0.1, z=-1.1),
        c + 4: sunk(0, lean=30, y=-0.3, z=-1.2),
        c + 11: sunk(20, lean=24, y=-0.4, z=-1.0, side=14, x=-0.5),
        c + 19: sunk(-20, lean=32, y=-0.3, z=-1.1, side=-14, x=0.5),
        c + 27: sunk(14, lean=26, y=-0.4, z=-1.0, side=10, x=-0.3),
        h: sunk(0, lean=34, y=-0.5, z=-1.2, side=0, x=0),
        k: sunk(0, 1.6, lean=16, y=-0.2, z=-0.6, on=0.8, lon=0.8),
        k + 5: paws(0, 84, 40, 0.7, lean=-40, y=0.1, z=0),
        k + 12: paws(0, 90, 20, 0.6, lean=-160, y=0.0),
        k + 19: paws(0, 70, 0, 0.5, lean=-280, y=0.0),
        free - 3: paws(-6, 26, -34, 0.55, lean=-312, y=-1.5, z=0.1),
        free + 14: paws(-12, 30, -34, 0.45, lean=-318, y=-1.3, z=0.2),
        n - 6: dict(s, lean=s["lean"] - 360),
        n: dict(s, lean=s["lean"] - 360),
    }, claws=True)
    crouched(d, c, 14)
    d.key(14, ride=0)
    d.key(16, right_foot=(1.0, 0.9, 0.5, -34), left_foot=(-0.85, -0.4, 0.5, 14))
    hind(d, 20, LEAP, "out")
    hind(d, 25, KICK)
    hind(d, 30, dict(right_foot=(0.6, -1.3, 1.3, -10), left_foot=(-0.6, -1.3, 1.3, 10)))
    hind(d, 34, KICK)
    hind(d, c, LEAP, "in")
    for f, a in ((c + 11, 1), (c + 19, -1), (c + 27, 1)):
        hind(d, f, dict(right_foot=(0.6 + 0.2 * a, -0.4 + 0.7 * a, 0.7, -8), left_foot=(-0.6 + 0.2 * a, -0.4 - 0.7 * a, 0.7, 8)))
    hind(d, h, dict(right_foot=(0.6, -1.1, 1.3, -10), left_foot=(-0.6, -1.1, 1.3, 10)))
    hind(d, k + 2, KICK, "out")
    hind(d, k + 12, CROUCH)
    hind(d, free - 8, KICK)
    d.key(free - 5, ride=0)
    landed(d, free - 4, n)
    d.key(12, head=(30, 0, 0))
    d.key(34, head=(-12, 0, 0))
    d.key(c, head=(16, 0, 0))
    d.key(h, head=(24, 0, 0))
    d.key(free, head=(24, 0, 0))
    d.key(n - 2, head=(0, 0, 0))
    end(d, n)


def person(v, b):
    """Somebody on one knee: bowled over backwards by nothing, he is carried onto her as she rolls, kicked four times and
    thrown off behind where he knelt."""
    from bandit6 import FLAT, KNEE, l, r
    c, h, k, n = (b[x] for x in ("contact", "hold", "cut", "length"))
    knees, feet = ("right", "left"), ("right_foot", "left_foot")
    hang = dict(right_foot=(0.6, 0.6, 0.3, 0), left_foot=(-0.6, -0.2, 0.6, 0))
    spread = dict(left=l((-0.85, 0.1, -0.5), 0.2), right=r((0.9, 0.1, -0.4), (0.8, -0.2, -0.5)))
    v.guard(0)
    v.key(c - 5, "inout", hips=(0.05, -1.35, 0.1, -14, -12, 4), head=(30, 0, 4))
    v.key(c, "linear", hips=(0.05, -1.35, 0.12, -10, -12, 4), **{x: KNEE[x] for x in knees + feet})
    v.key(c + 3, "out", hips=(0, -0.4, -0.2, -30, -6, 0), head=(-24, 0, 6), ride=0.7, **spread, **hang)
    v.key(c + 9, "inout", hips=(0, 1.0, -0.9, -62, 0, 4), head=(20, 0, 0), ride=1)
    for f, a in ((c + 13, 1), (c + 17, -1), (c + 21, 1), (c + 25, -1)):
        v.key(f, "out", hips=(0.15 * a, 1.5, -0.8, -66, 6 * a, 14 * a), head=(24, 8 * a, 8 * a), left=l((-0.8, -0.3 * a, -0.6), 0.2), right=r((0.8, 0.3 * a, -0.6), (0.6, 0.3 * a, -0.7)))
        v.key(f + 2, "inout", hips=(0.05 * a, 1.1, -0.85, -60, 3 * a, 5 * a))
    v.key(h, "inout", hips=(0, 1.0, -0.95, -58, 0, 0), head=(-18, 0, 0), right_foot=(0.6, 0.7, 0.2, 0), left_foot=(-0.6, -0.1, 0.5, 0))
    v.key(k, "linear", hips=(0, 1.5, -0.4, -30, 0, 0), ride=1)
    v.key(k + 6, "out", hips=(0.3, 3.0, 1.6, 110, 16, 8), head=(20, 0, 0), right_foot=(0.6, -0.9, 0.7, 0), left_foot=(-0.6, -1.2, 0.3, 0), **spread)
    down = k + 15
    v.key(down, "in", **{**FLAT, "hips": (0.45, -1.44, 3.6, 86, 8, 0), "ride": 1})
    v.key(down + 4, "out", hips=(0.45, -1.15, 3.9, 80, 10, 3), head=(20, 14, 0))
    v.key(down + 9, "in", **{**FLAT, "hips": (0.45, -1.44, 4.1, 86, 10, 0), "ride": 1})
    v.key(n, "inout", **{**FLAT, "hips": (0.45, -1.44, 4.1, 86, 10, 0), "ride": 1})
