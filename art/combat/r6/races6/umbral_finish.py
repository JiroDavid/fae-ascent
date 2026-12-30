"""Umbral, twin daggers: it is over before it is felt. He is never where the thing is looking, both blades go in from a side
it cannot turn to, and he leaves with his back to it. The enemies, the beats and the travel: ../../finishers/umbral.py."""
import clip6
from twinpair import follow, standing, step, turned, twin
from umbral_home import HOME

# nine scenes have to fit in one script of 200000 characters, so these keys may sit a little further off than finish6 asks.
# Only this race's export is touched, one race is exported in a process
for name in clip6.TRACKS:
    clip6.ROOM[name] = tuple(v * 1.35 for v in clip6.ROOM.get(name, (0.4, 0.008)))

RIGHT, LEFT = HOME["right_foot"], HOME["left_foot"]


def start(d):
    d.guard(0)
    d.edge = None
    return (d.pair.beats[x] for x in ("contact", "hold", "cut", "free", "length"))


def end(d, n, turns=0, **over):
    d.edge = None
    pose = dict(over)
    if turns:
        h = HOME["hips"]
        pose["hips"] = (h[0], h[1], h[2], h[3], h[4] + 360 * turns, h[5])
        for name in ("right_foot", "left_foot"):
            x, z, up, turn = HOME[name]
            pose[name] = (x, z, up, turn + 360 * turns)
    d.guard(n, "inout", **pose)


def stab(yaw, arm=0, lift=0, **more):
    """A row for both blades in: the arms reach, the daggers point at the chest."""
    both = dict(arm=arm, lift=lift, on=1, reach=1, depth=1.8, slide=0.6)
    left = dict(larm=-arm, llift=lift, lon=1, lreach=1, ldepth=1.84, lslide=0.65)
    return {"yaw": yaw, **both, **left, **more}


def out(yaw, arm, lift, slide=0.2, **more):
    """Both arms thrown wide, each blade goes on along its arm."""
    return {"yaw": yaw, "arm": -arm, "lift": lift, "blade": yaw - arm, "tilt": lift, "slide": slide, "on": 0, "reach": 0, "depth": 0,
            "larm": arm, "llift": lift, "lblade": yaw + arm, "ltilt": lift, "lslide": slide, "lon": 0, "lreach": 0, "ldepth": 0, **more}


def small(d):
    """a coil to the ground, one long lunge as he passes, and the right dagger stays in it: he runs on and drags it behind
    him, then flicks it off the point without looking"""
    follow(d)
    c, h, k, free, n = start(d)
    s = standing(d)
    drag = dict(on=1, reach=1, depth=1.82, slide=0.65)
    # he keeps an arm and a blade away, or the fist comes out on the far side of the chest
    wide = {"bandit": -0.9, "slime": -0.7}.get(d.kind, 0)
    twin(d, {
        0: s,
        8: dict(yaw=-40, lean=20, side=0, x=-0.1, y=-0.8, z=0.2, arm=-90, lift=0, blade=-150, tilt=5, slide=0.2, on=0, reach=0, depth=0,
                larm=40, llift=5, lblade=20, ltilt=20, lslide=0.2),
        c - 5: dict(yaw=-56, lean=26, x=-0.1 + wide * 0.6, y=-0.85, z=0.35, arm=-105, lift=26, blade=-168, tilt=30, slide=0.35, larm=50, llift=12),
        c - 2: dict(yaw=-20, lean=28, x=-0.8 + wide, y=-0.85, z=-0.4, arm=-40, lift=-6, blade=-60, tilt=-10, reach=0.4, on=0.3, depth=1.8),
        c: dict(yaw=30, lean=28, y=-0.45, x=-1.1 + wide, z=0.3, arm=-30, lift=-22, larm=130, llift=12, lblade=160, ltilt=14, lslide=0.5, **drag),
        c + 3: dict(yaw=36, lean=30, y=-0.45, x=-1.5 + wide * 0.5, z=0.3, larm=140, llift=22),
        c + 9: dict(yaw=-34, lean=30, y=-0.45, x=-1.9, z=0, larm=20, llift=-6, lblade=10, ltilt=10),
        c + 17: dict(yaw=-52, lean=26, y=-0.55, x=-2.0, z=0, side=-4),
        h - 8: dict(yaw=-44, lean=20, y=-0.65, x=-2.0, side=3),
        h: dict(yaw=-56, lean=18, y=-0.7, x=-2.0, side=0, **drag),
        k: dict(yaw=-30, lean=10, y=-0.6, x=-1.7, arm=-55, lift=26, blade=-100, tilt=40, reach=0.8, on=0.7),
        k + 4: out(26, 95, 30, 0.6, lean=2, y=-0.4, x=-1.4, z=0),
        k + 9: out(52, 100, 6, 0.5, lean=10, y=-0.85, x=-1.0),
        free + 3: out(46, 82, -34, 0.3, lean=16, y=-1.05, x=-0.5),
        n - 12: out(36, 76, -36, 0.2, lean=12, y=-1.0),
        n: s,
    })
    d.key(0, right_foot=RIGHT, left_foot=LEFT, head=(0, 0, 0), ride=0, grip=0)
    d.foot("right", 0, 5, RIGHT[0], RIGHT[1], RIGHT[3])
    d.foot("left", 0, 10, LEFT[0], LEFT[1], LEFT[3])
    step(d, "right", 10, c + 3, 0.2, -1.7, -10)
    step(d, "left", c - 2, c + 2, -1.5, 0.7, 40)
    step(d, "left", c + 6, c + 10, -2.2, -1.5, 10)
    step(d, "right", c + 12, c + 15, -0.9, -1.5, -10)
    step(d, "left", c + 18, c + 27, -2.6, -1.3, 14)
    step(d, "right", c + 24, k + 2, -1.0, -1.2, -6)
    r = d.root(n).p
    d.foot("left", c + 33, n, r[0] + LEFT[0], r[2] + LEFT[1], LEFT[3])
    d.foot("right", k + 9, n, r[0] + RIGHT[0], r[2] + RIGHT[1], RIGHT[3])
    d.key(c + 4, left_foot=(-1.6, 0.2, 0.7, 20))
    d.key(c + 8, right_foot=(-0.2, 0.3, 0.8, -10))
    d.key(c + 14, left_foot=(-1.9, 0.3, 0.7, 14))
    d.key(c + 20, right_foot=(-0.4, 0.3, 0.7, -8))
    d.key(c, head=(4, 0, 0))
    d.key(c + 12, head=(0, 24, 0))
    d.key(k + 4, head=(8, -14, 0))
    d.key(n - 12, head=(10, -10, 0))
    d.key(n - 2, head=(0, 0, 0))
    end(d, n)


def big(d):
    """gone low past its side, up onto its back with both blades over his head, down into it; rips them out wide and lands
    facing away"""
    c, h, k, free, n = start(d)
    s = standing(d)
    twin(d, {
        0: s,
        8: out(16, 120, -10, 0.2, lean=34, side=0, x=0.1, y=-1.0, z=0),
        c - 11: out(70, 100, 30, 0.3, lean=8, side=10, y=-0.7, x=-0.3, z=-0.8),
        c - 6: dict(yaw=96, lean=6, side=-6, x=2.2, y=1.2, z=-0.2, arm=24, lift=78, blade=206, tilt=58, slide=0.6, on=0, reach=0, depth=0,
                    larm=-24, llift=78, lblade=286, ltilt=58, lslide=0.6, lon=0, lreach=0, ldepth=0),
        c - 2: dict(yaw=100, lean=0, side=6, y=1.8, arm=12, lift=58, blade=136, tilt=40, on=0.35, depth=1.84, lon=0.35, ldepth=1.84, x=2.0, z=-0.2),
        c: stab(100, 10, 26, lean=-5, side=24, x=1.6, y=1.3, z=-0.2),
        c + 3: stab(102, 10, 20, lean=-6, side=30, y=1.0, x=1.6, z=-0.2),
        c + 10: stab(94, 10, 34, lean=-3, side=16, y=1.6, z=-0.4, x=1.8),
        c + 18: stab(108, 10, 18, lean=-8, side=32, y=0.9, z=0.0, x=1.5),
        h - 5: stab(96, 10, 36, lean=-3, side=14, y=1.65, z=-0.4, x=1.8),
        h: stab(104, 10, 20, lean=-6, side=30, y=0.9, z=-0.2, x=1.6),
        k: stab(110, 20, 30, lean=-4, side=16, y=1.2, z=-0.2, on=0.8, lon=0.8, x=1.8),
        k + 4: out(200, 88, 26, 0.65, lean=6, side=0, x=1.6, y=1.4, z=-1.0),
        k + 7: out(300, 82, 4, 0.6, lean=-8, x=0.8, y=0.3, z=-0.6),
        free: out(360, 72, -26, 0.5, lean=22, x=0, y=-1.2, z=0),
        free + 10: out(360, 76, -34, 0.45, lean=18, y=-1.25),
        n - 14: out(360, 72, -36, 0.2, lean=12, y=-1.0),
        n: turned(s, 1),
    })
    d.key(0, right_foot=RIGHT, left_foot=LEFT, head=(0, 0, 0), ride=0, grip=0)
    d.foot("right", 0, 3, RIGHT[0], RIGHT[1], RIGHT[3])
    d.foot("left", 0, 6, LEFT[0], LEFT[1], LEFT[3])
    step(d, "right", 6, 9, 0.7, -1.6, -20)
    step(d, "left", 11, 14, -0.9, -1.4, 40)
    d.key(c - 9, ride=0, right_foot=(0.4, -0.5, 0.5, -20), left_foot=(-0.8, -0.2, 0.6, 40))
    d.key(c - 6, "out", ride=1, right_foot=(0.7, 0.7, 1.0, 0), left_foot=(-0.6, 0.5, 0.8, 0), head=(-8, 0, 0))
    d.key(c, "in", ride=1, right_foot=(1.6, -1.5, 1.9, 100), left_foot=(2.0, 0.6, 1.6, 100), head=(14, 0, 0))
    for f, up in ((c + 10, 0.7), (c + 18, 1.0), (h - 5, 0.7), (h, 1.0)):
        d.key(f, "inout", ride=1, right_foot=(1.5, -1.5, up + 1.0, 100), left_foot=(2.2, 0.6, up + 0.7, 100), head=(14, 0, 0))
    d.key(k + 6, "out", ride=1, right_foot=(0.6, -0.4, 1.1, 0), left_foot=(-0.6, 0.6, 1.0, 0), head=(0, 0, 0))
    d.key(free - 6, "inout", ride=1, right_foot=(0.9, -0.8, 0.3, 360), left_foot=(-1.0, 0.8, 0.4, 360))
    r = d.root(n).p
    d.foot("right", free - 1, n - 12, r[0] - 1.0, r[2] + 1.2, 360 - 12)
    d.foot("left", free - 1, n - 12, r[0] + 1.1, r[2] - 0.9, 360 + 30)
    d.key(free - 2, ride=0)
    d.key(free + 6, head=(12, 0, 0))
    d.key(n - 8, "inout", right_foot=(-RIGHT[0], -RIGHT[1] + 0.2, 0.35, 354), head=(0, 0, 0))
    end(d, n, 1)


def boss(d):
    """a somersault without a sound, both daggers down into its collar from above, and off into the dark"""
    c, h, k, free, n = start(d)
    s = standing(d)
    twin(d, {
        0: s,
        10: out(10, 115, -26, 0.2, lean=38, side=0, x=0, y=-1.15, z=0.1),
        17: out(30, 40, 30, 0.4, lean=30, y=-0.4),
        24: out(90, 60, 56, 0.5, lean=130, y=0.0),
        31: out(150, 34, 76, 0.6, lean=250, y=0.2),
        c - 4: dict(yaw=0, lean=378, side=0, x=0, y=2.4, z=3, arm=14, lift=82, blade=350, tilt=62, slide=0.6, on=0, reach=0, depth=0,
                    larm=-14, llift=82, lblade=370, ltilt=62, lslide=0.6, lon=0, lreach=0, ldepth=0),
        c - 1: dict(lean=326, arm=14, lift=36, on=0.5, reach=0.4, depth=1.8, lon=0.5, lreach=0.4, ldepth=1.8),
        c: stab(0, 8, -30, lean=382, x=0, y=1.8, z=3),
        c + 3: stab(2, 8, -40, lean=376, y=1.6, z=3),
        c + 12: stab(-8, 8, -30, lean=392, y=1.95, z=3, side=8),
        c + 22: stab(10, 8, -40, lean=376, y=1.6, z=3, side=-8),
        h: stab(-2, 8, -36, lean=374, y=1.55, z=3, side=0),
        k: stab(0, 20, -10, lean=395, y=2, z=3, on=0.8, lon=0.8),
        k + 4: out(186, 90, 50, 0.65, lean=368, x=-0.8, y=2.1, z=-1.6),
        k + 11: out(230, 100, 30, 0.6, lean=392, x=-0.4, y=0.2, z=-0.6),
        k + 19: out(310, 90, 8, 0.5, lean=372, x=0, y=-0.3, z=0),
        free - 1: out(360, 70, -24, 0.4, lean=384, y=-1.45),
        free + 10: out(360, 76, -34, 0.45, lean=380, y=-1.3),
        n - 14: out(360, 72, -36, 0.2, lean=374, y=-1.0),
        n: dict(turned(s, 1), lean=s["lean"] + 360),
    })
    d.key(0, right_foot=RIGHT, left_foot=LEFT, head=(0, 0, 0), ride=0, grip=0)
    d.foot("right", 0, 13, RIGHT[0], RIGHT[1], RIGHT[3])
    d.foot("left", 0, 13, LEFT[0], LEFT[1], LEFT[3])
    d.key(13, ride=0)
    d.key(15, right_foot=(0.8, -0.9, 0.4, -6), left_foot=(-0.9, 0.8, 0.5, 42))
    d.key(19, "out", ride=1, right_foot=(0.6, -0.4, 0.9, 0), left_foot=(-0.6, 0.4, 0.7, 0))
    d.key(31, "inout", ride=1, right_foot=(0.6, -0.9, 1.1, 0), left_foot=(-0.6, -0.5, 1.1, 0))
    d.key(c, "in", ride=1, right_foot=(-1.5, -1.5, 2.7, 180), left_foot=(0.2, -2.4, 2.5, 180), head=(12, 0, 0))
    for f, up in ((c + 12, 0.6), (c + 22, 1.0), (h, 0.9)):
        d.key(f, "inout", ride=1, right_foot=(-1.5, -1.5, up + 1.9, 180), left_foot=(0.2, -2.4, up + 1.7, 180), head=(12, 0, 0))
    d.key(k + 11, "out", ride=1, right_foot=(0.6, -0.8, 1.1, 0), left_foot=(-0.6, -0.2, 1.1, 0), head=(-10, 0, 0))
    d.key(free - 6, "inout", ride=1, right_foot=(0.9, -0.8, 0.3, 360), left_foot=(-1.0, 0.8, 0.4, 360))
    r = d.root(n).p
    d.foot("right", free - 1, n - 12, r[0] - 1.0, r[2] + 1.2, 360 - 12)
    d.foot("left", free - 1, n - 12, r[0] + 1.1, r[2] - 0.9, 360 + 30)
    d.key(free - 2, ride=0)
    d.key(free + 6, head=(12, 0, 0))
    d.key(n - 8, "inout", right_foot=(-RIGHT[0], -RIGHT[1] + 0.2, 0.35, 354), head=(0, 0, 0))
    end(d, n, 1)


def giant(d):
    """up past its hand into its own arch, he falls head first with both knives into what burns in the gate, tears them
    apart and turns over once on the way down"""
    c, h, k, free, n = start(d)
    s = standing(d)
    twin(d, {
        0: s,
        12: out(0, 118, -26, 0.2, lean=40, side=0, x=0, y=-1.45, z=0.1),
        20: out(0, 50, 40, 0.5, lean=20, y=-0.3, z=0.8),
        28: out(0, 30, 74, 0.6, lean=70, y=0.0, z=1.6),
        c - 5: dict(yaw=0, lean=142, side=0, x=0, y=0.2, z=0, arm=12, lift=30, blade=0, tilt=60, slide=-0.2, on=0, reach=0, depth=0,
                    larm=-12, llift=30, lblade=0, ltilt=60, lslide=-0.2, lon=0, lreach=0, ldepth=0),
        c - 2: dict(lean=156, lift=-4, llift=-4, on=0.4, depth=1.8, lon=0.4, ldepth=1.8),
        c: stab(0, 4, -52, lean=160),
        c + 3: stab(0, 4, -60, lean=166, y=-0.2),
        c + 12: stab(10, 4, -48, lean=150, side=8),
        c + 21: stab(-10, 4, -60, lean=168, side=-8),
        h: stab(0, 4, -54, lean=162, side=0, y=0),
        k: stab(0, 20, -44, lean=168, on=0.8, lon=0.8),
        k + 4: out(0, 100, -16, 0.65, lean=178),
        k + 12: out(0, 90, 30, 0.6, lean=250, y=0.1),
        k + 20: out(0, 80, 40, 0.5, lean=322, y=-0.1),
        free - 3: out(0, 70, -22, 0.4, lean=390, y=-1.5),
        free + 8: out(0, 76, -34, 0.45, lean=384, y=-1.3),
        n - 12: out(8, 72, -36, 0.2, lean=374, y=-1.0),
        n: dict(s, lean=s["lean"] + 360),
    })
    d.key(0, right_foot=RIGHT, left_foot=LEFT, head=(0, 0, 0), ride=0, grip=0)
    d.foot("right", 0, 13, RIGHT[0], RIGHT[1], RIGHT[3])
    d.foot("left", 0, 13, LEFT[0], LEFT[1], LEFT[3])
    d.key(13, ride=0)
    d.key(15, right_foot=(0.8, -0.9, 0.4, -6), left_foot=(-0.9, 0.8, 0.5, 42))
    d.key(20, "out", ride=1, right_foot=(0.6, 0.6, 0.6, 0), left_foot=(-0.6, -0.6, 1.0, 0))
    d.key(30, "inout", ride=1, right_foot=(0.6, -0.6, 1.1, 0), left_foot=(-0.6, -0.2, 1.1, 0))
    d.key(c, "in", ride=1, right_foot=(0.5, -0.1, 0.1, 0), left_foot=(-0.55, 0.8, 0.8, 0), head=(-18, 0, 0))
    for f, back in ((c + 12, 1.2), (c + 21, 0.4), (h, 0.8)):
        d.key(f, "inout", ride=1, right_foot=(0.5, -0.1, 0.1, 0), left_foot=(-0.55, back, 0.8, 0), head=(-18, 0, 0))
    d.key(k + 12, "out", ride=1, right_foot=(0.6, -0.8, 1.1, 0), left_foot=(-0.6, -0.4, 1.1, 0), head=(0, 0, 0))
    d.key(free - 8, "inout", ride=1, right_foot=(0.9, -0.8, 0.3, 0), left_foot=(-1.0, 0.8, 0.4, 0))
    r = d.root(n).p
    d.foot("right", free - 3, n - 10, r[0] + 1.0, r[2] - 1.2, -12)
    d.foot("left", free - 3, n - 10, r[0] - 1.1, r[2] + 0.9, 30)
    d.key(free - 4, ride=0)
    d.key(free + 6, head=(10, 0, 0))
    d.key(n - 6, "inout", right_foot=(RIGHT[0], RIGHT[1] - 0.1, 0.3, -6), head=(0, 0, 0))
    end(d, n)


def person(v, b):
    """Somebody on one knee: caught in passing, dragged off his knee along the ground on his back, flicked over."""
    from bandit6 import FLAT, KNEE, l, r
    c, h, k, n = (b[x] for x in ("contact", "hold", "cut", "length"))
    knees, feet = ("right", "left"), ("right_foot", "left_foot")
    v.guard(0)
    v.key(8, "inout", hips=(-0.25, -1.0, 0.1, -20, -12, 4), head=(30, -12, 4))
    v.key(c, "linear", hips=(-0.6, -0.7, 0.3, -22, -12, 14), **{x: KNEE[x] for x in knees + feet})
    v.key(c + 3, "out", hips=(0.1, -1.5, 0.75, 34, -14, 6), head=(-28, 0, 8), left=l((-0.8, 0.3, -0.5), 0.2), right=r((0.9, 0.2, -0.3), (0.6, 0.3, -0.7)))
    trail = dict(left=l((-0.6, 0.1, -0.8), 0.2), right=r((0.7, 0.0, -0.7), (0.4, 0.2, -0.9)), ride=0.9,
                 right_foot=(0.6, -0.5, 0.1, 0), left_foot=(-0.6, -1.0, 0.3, 0))
    for f, z, x, roll, how in ((c + 7, 1.8, 0.15, 8, "linear"), (c + 15, 3.7, 0.2, -8, "linear"), (c + 25, 5.1, 0.2, 6, "out"), (h, 5.25, 0.2, -4, "inout")):
        v.key(f, how, hips=(x, -1.5, z, 66, -8, roll), head=(-20 + roll, roll, 0), **trail)
    v.key(k, "in", hips=(0.3, -0.9, 5.35, 50, 20, 0), head=(-8, 0, 0), ride=1)
    v.key(k + 6, "out", hips=(0.5, 1.0, 5.7, 70, 260, 14), left=l((-0.85, 0.4, -0.4), 0.2), right=r((0.9, 0.4, -0.4), (0.7, 0.6, -0.2)))
    down = k + 15
    v.key(down, "in", **{**FLAT, "hips": (0.55, -1.44, 6.0, 86, 354, 0), "ride": 1})
    v.key(down + 4, "out", hips=(0.55, -1.15, 6.2, 80, 358, 3), head=(20, 14, 0))
    v.key(down + 9, "in", **{**FLAT, "hips": (0.55, -1.44, 6.3, 86, 354, 0), "ride": 1})
    v.key(n, "inout", **{**FLAT, "hips": (0.55, -1.44, 6.3, 86, 354, 0), "ride": 1})
