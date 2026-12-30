"""Cindren, greatsword, against somebody who cannot defend himself any more: whatever hangs on that blade goes where the fire
goes, up. The enemies and the beats: ../finishers/cindren.py. Written with the helpers of pair6.py."""
from clip6 import fist
from moves6 import SWORD as HOME
from skills6 import HOME as SHOULDER, EDGE

RIGHT, LEFT = HOME["right_foot"], HOME["left_foot"]


def start(d):
    d.guard(0)
    d.key(0, grip=0, grip_at=0.7)
    d.key(7, "inout", grip=1)
    return d.pair.beats


def small(d):
    """over his head and down through it into the ground, leans on it and stirs, heaves it up and away over the point"""
    b = start(d)
    c, h, k, free, n = (b[x] for x in ("contact", "hold", "cut", "free", "length"))
    s = d.nearer(c + 8, -3.6)
    # the plant hangs its head and shows a thin neck: from above, or the flat of the blade only lies on it
    up = 48 if d.kind == "spitter" else 0
    d.sweep({
        0: {**SHOULDER, "on": 0},
        11: dict(yaw=-14, lean=-10, x=0, y=-0.25, z=0.4 + s, arm=8, lift=100, blade=0, tilt=190, slide=0.6, inn=50),
        c - 4: dict(yaw=-14, lean=-20, y=-0.1, z=0.6 + s, arm=8, lift=114, tilt=218, inn=52, on=0),
        c - 3: dict(lean=-12, lift=112, tilt=206),
        c - 2: dict(yaw=-6, lean=6, y=-0.35, lift=98, tilt=140, slide=0.6, on=0),
        c - 1: dict(lean=20, y=-0.6, z=0.6 + s, lift=50, tilt=40, slide=0.4, on=0.3),
        c: dict(yaw=2, lean=28, side=0, y=-0.75, z=0.6 + s, arm=26, lift=0 + up, tilt=-36, slide=0.45, inn=30, on=1),
        c + 3: dict(yaw=2, lean=36, y=-0.95, z=0.45 + s, arm=26, lift=-12 + up, slide=0.4),
        c + 11: dict(yaw=-8, lean=31, side=5, x=0.08, y=-0.8, z=0.55 + s, arm=30, lift=-4 + up),
        c + 19: dict(yaw=10, lean=37, side=-5, x=-0.08, y=-0.95, z=0.45 + s, arm=20, lift=-12 + up),
        h - 3: dict(yaw=-4, lean=40, side=0, x=0, y=-1.05, z=0.55 + s, arm=27, lift=-20 + up, blade=0, tilt=-36, slide=0.35),
        h: dict(yaw=-6, lean=41, y=-1.1, z=0.6 + s, arm=27, lift=-24 + up, tilt=-32, slide=0.35, inn=30, on=1),
        h + 2: dict(lean=30, y=-0.9, lift=6, tilt=-10, on=1),
        k: dict(yaw=2, lean=2, y=-0.3, z=0.3 + s, lift=50, tilt=42, slide=0.7, on=0.5),
        k + 2: dict(lift=80, tilt=88, on=0),
        k + 4: dict(yaw=4, lean=-14, y=-0.1, z=0.15 + s, lift=94, tilt=116, inn=50),
        k + 8: dict(yaw=2, lean=-19, y=-0.2, z=0.2 + s, lift=104, tilt=136),
        free + 3: dict(yaw=-2, lean=-15, y=-0.3, z=0.2 + s, arm=6, lift=98, tilt=130, slide=0.6, inn=48),
        n - 8: SHOULDER}, {0: EDGE, n - 8: EDGE})
    back, front = (0.9, 1.75 + s, 0, -38), (-0.8, -0.35 + s, 0, 8)
    d.key(0, right_foot=RIGHT, left_foot=LEFT, head=(0, 0, 0))
    d.key(4, right_foot=RIGHT, left_foot=LEFT)
    d.key(11, "inout", right_foot=back)
    d.key(c - 3, "inout", left_foot=(-0.7, -0.2 + s, 0.5, 0))
    d.key(c, "in", left_foot=front, right_foot=back, head=(6, 0, 0))
    d.key(h, left_foot=front, right_foot=back, head=(10, 0, 0))
    d.key(k + 3, head=(8, 0, 0))
    d.key(free + 4, left_foot=front, right_foot=back, head=(4, 0, 0), grip=1)
    d.key(free + 13, "inout", left_foot=LEFT)
    d.key(n - 6, "inout", right_foot=RIGHT, grip=0)
    d.guard(n, "inout")


def person(v, b):
    """Somebody on one knee: nailed to the ground through the chest, then heaved off it onto his back."""
    from bandit6 import FLAT, KNEE, l, r
    c, h, k, n = (b[x] for x in ("contact", "hold", "cut", "length"))
    v.guard(0)
    # looks up at what comes
    v.key(c - 5, "inout", hips=(0.05, -1.35, 0.12, -14, -12, 4), head=(34, 0, 4))
    v.key(c - 1, "linear", hips=(0.05, -1.36, 0.14, -12, -12, 4))
    v.key(c, right=KNEE["right"], left=KNEE["left"], right_foot=KNEE["right_foot"], left_foot=KNEE["left_foot"])
    v.key(c + 3, "out", hips=(0, -1.75, 0.3, -46, -6, 0), head=(-20, 0, 8), left=l((-0.9, 0.2, -0.4), 0.2), right=r((0.95, 0.1, -0.3), (0.8, -0.2, -0.5)))
    for f, y, roll in ((c + 11, -1.6, 8), (c + 19, -1.78, -8), (h, -1.7, 0)):
        v.key(f, "inout", hips=(0, y, 0.3, -42 + roll, -6, roll), head=(-16 + roll, roll, 6))
    v.key(h, "inout", left=l((-0.7, -0.6, -0.5), 0.1), right=r((0.8, -0.5, -0.4), (0.5, -0.5, -0.7)), right_foot=KNEE["right_foot"], left_foot=KNEE["left_foot"])
    # everything that hangs comes after the chest
    v.key(k - 1, ride=0)
    v.key(k, "in", hips=(0, -0.3, 0.2, 4, -4, 0), head=(-26, 0, 0), ride=0.6, right_foot=(0.6, 0.7, 0.2, 0), left_foot=(-0.6, -0.2, 0.2, 0))
    v.key(k + 5, "out", left=l((-0.6, -0.75, -0.7), 0.2), right=r((0.7, -0.6, -0.7), (0.5, -0.6, -0.6)))
    v.key(k + 9, "out", hips=(-0.4, 2.4, 2.4, 66, 10, 14), head=(18, 0, 0), ride=1, right_foot=(0.6, -0.9, 0.7, 0), left_foot=(-0.6, -1.2, 0.3, 0))
    v.key(k + 14, "inout", left=l((-0.85, 0.5, -0.4), 0.2), right=r((0.9, 0.5, -0.4), (0.7, 0.6, -0.2)))
    down = k + 23
    v.key(down, "in", **{**FLAT, "hips": (-0.8, -1.44, 5.2, 92, 14, 0), "ride": 1})
    v.key(down + 4, "out", hips=(-0.8, -1.15, 5.6, 84, 16, 3), head=(20, 14, 0))
    v.key(down + 8, "in", **{**FLAT, "hips": (-0.8, -1.44, 5.8, 88, 16, 0), "ride": 1})
    v.key(n, "inout", **{**FLAT, "hips": (-0.8, -1.44, 5.8, 86, 16, 0), "ride": 1})


def big(d):
    """a lunge from the hip through its belly, up over his head on the blade, hurled off it at the ground ahead"""
    b = start(d)
    c, h, k, free, n = (b[x] for x in ("contact", "hold", "cut", "free", "length"))
    s = d.nearer(c, -4.3)
    d.sweep({
        0: {**SHOULDER, "on": 0},
        10: dict(yaw=-52, lean=2, side=-4, x=0.1, y=-0.8, z=0.5 + s, arm=48, lift=-34, blade=4, tilt=40, slide=0.3, inn=14),
        c - 4: dict(yaw=-66, lean=4, side=-6, x=0.15, y=-0.95, z=0.7 + s, arm=50, lift=-38, blade=0, tilt=14, slide=0.3, on=0),
        c - 2: dict(yaw=-34, lean=16, side=0, z=0.0 + s, arm=44, lift=-28, tilt=18, slide=0.4, inn=20, on=0.4),
        c: dict(yaw=16, lean=26, x=0, y=-0.9, z=-0.9 + s, arm=26, lift=-14, blade=0, tilt=25, slide=0.6, inn=28, on=1),
        c + 3: dict(yaw=22, lean=24, y=-1.0, z=-1.0 + s),
        c + 7: dict(yaw=18, lean=20, y=-1.1, z=-1.05 + s, lift=-20, slide=0.5),
        c + 15: dict(yaw=2, lean=-4, y=-0.4, z=-1.2 + s, blade=0, tilt=48, arm=26, lift=26, slide=0.6, inn=40),
        c + 22: dict(yaw=-6, lean=-9, side=4, y=-0.55, z=-1.2 + s, lift=22),
        h - 4: dict(yaw=5, lean=-6, side=-3, y=-0.42, z=-1.2 + s, lift=28),
        h: dict(yaw=-4, lean=-13, side=0, y=-0.85, z=-1.1 + s, arm=26, lift=36, blade=0, tilt=54, inn=42, on=1),
        k - 2: dict(lean=8, y=-0.5, z=-1.5 + s, lift=52, tilt=56, slide=0.7, on=0.8),
        k: dict(yaw=4, lean=26, y=-0.75, z=-1.9 + s, lift=30, tilt=30, on=0),
        k + 2: dict(lean=38, y=-1.05, z=-1.95 + s, lift=0, tilt=-12),
        k + 4: dict(yaw=6, lean=43, y=-1.15, z=-1.95 + s, arm=26, lift=-16, tilt=-31, slide=0.6, inn=30),
        free + 3: dict(yaw=6, lean=45, y=-1.15, z=-1.9 + s, lift=-17, tilt=-31, slide=0.5),
        free + 17: dict(yaw=-8, lean=10, y=-0.6, z=-0.8, arm=16, lift=10, blade=6, tilt=60, slide=0.4, inn=20),
        n - 4: SHOULDER}, {0: EDGE, n - 4: EDGE})
    back, front, near = (0.95, 1.5 + s, 0, -50), (-0.8, -2.2 + s, 0, 6), (0.95, -0.3 + s, 0, -30)
    d.key(0, right_foot=RIGHT, left_foot=LEFT, head=(0, 0, 0))
    d.key(4, right_foot=RIGHT)
    d.key(13, "inout", right_foot=back)
    d.key(c - 5, left_foot=LEFT, right_foot=back)
    d.key(c - 3, right_foot=back)
    d.key(c, "inout", left_foot=front)
    d.key(c + 1, right_foot=(0.95, 0.75 + s, 0, -40))
    d.key(c + 8, right_foot=(0.95, 0.75 + s, 0, -40))
    d.key(c + 14, "inout", right_foot=near, head=(14, 0, 0))
    d.key(h, right_foot=near, left_foot=front, head=(10, 0, 0))
    # the stamp that goes with the throw
    far = (-0.8, -3.0 + s, 0, 6)
    d.key(k - 3, left_foot=front)
    d.key(k + 2, "in", left_foot=far)
    d.key(k + 4, head=(14, 0, 0))
    d.key(free + 6, left_foot=far, right_foot=near, head=(12, 0, 0), grip=1)
    d.key(free + 16, "inout", left_foot=LEFT)
    d.key(free + 15, right_foot=near)
    d.key(free + 25, "inout", right_foot=RIGHT, grip=0)
    d.guard(n, "inout")


def boss(d):
    """runs, jumps over its knee, the whole fall goes into the blade; kicks himself off it"""
    b = start(d)
    c, h, k, free, n = (b[x] for x in ("contact", "hold", "cut", "free", "length"))
    d.sweep({
        0: {**SHOULDER, "on": 0},
        9: dict(yaw=-34, lean=22, y=-0.7, z=0.1, arm=0, lift=-24, blade=12, tilt=142),
        18: dict(yaw=-24, lean=32, y=-0.8, z=0.05, arm=4, lift=-16, blade=0, tilt=158, inn=10),
        24: dict(yaw=-12, lean=8, y=-0.3, z=-0.1, arm=8, lift=60, tilt=172, slide=0.5, inn=44),
        34: dict(yaw=-10, lean=-22, y=0, z=0.1, arm=8, lift=112, tilt=212, slide=0.6, inn=52),
        c - 5: dict(yaw=-10, lean=-30, z=0.2, lift=118, tilt=228, on=0),
        c - 4: dict(lean=-24, lift=116, tilt=220),
        c - 3: dict(yaw=-6, lean=-2, lift=104, tilt=168, on=0),
        c - 2: dict(lean=14, lift=78, tilt=98, on=0.15, inn=44),
        c - 1: dict(lean=24, y=-0.5, z=0.2, lift=42, tilt=30, slide=0.6, on=0.5),
        c: dict(yaw=2, lean=30, y=-0.35, z=0.45, arm=26, lift=8, blade=0, tilt=-30, slide=0.5, inn=30, on=1),
        c + 4: dict(yaw=2, lean=40, y=-0.6, z=0.25, arm=26, lift=-8, slide=0.55),
        c + 14: dict(yaw=-8, lean=33, side=5, y=-0.42, z=0.3, arm=31, lift=0),
        c + 25: dict(yaw=10, lean=41, side=-5, y=-0.6, z=0.25, arm=20, lift=-8),
        h: dict(yaw=0, lean=45, side=0, y=-0.75, z=0.3, arm=26, lift=-16, blade=0, tilt=-20, slide=0.4, inn=30, on=1),
        h + 3: dict(lean=28, y=-0.45, z=0.4, lift=2, tilt=-8, slide=0.7, on=0.8),
        k: dict(yaw=0, lean=6, y=-0.3, z=0.3, lift=26, tilt=14, slide=0.7, on=0),
        k + 4: dict(yaw=-4, lean=-20, y=0.1, z=0, lift=74, tilt=76, inn=44),
        k + 13: dict(yaw=-22, lean=-18, arm=0, lift=66, blade=-24, tilt=100, slide=0.4, inn=16),
        k + 22: dict(yaw=-50, lean=8, y=-0.4, z=0.1, arm=6, lift=16, blade=-96, tilt=70, slide=0.4, inn=0),
        k + 27: dict(yaw=-66, lean=26, side=-6, y=-1.0, z=0.1, arm=12, lift=-20, blade=-138, tilt=2, slide=0.4),
        free + 4: dict(yaw=-70, lean=29, side=-6, y=-0.95, z=0.1, arm=12, lift=-26, blade=-146, tilt=-5, slide=0.4),
        n - 4: {**SHOULDER, "blade": -154, "tilt": 47}}, {0: EDGE, n - 4: EDGE})
    z = lambda f: d.root(f).p[2]
    d.key(0, grip=0)
    d.key(7, grip=0)
    d.key(16, grip=0, left=fist("left", (-0.7, -0.55, 0.45), (0, 0.4, -1), None, 0.1))
    d.key(25, "inout", grip=1)
    d.foot("right", 0, 20, RIGHT[0], RIGHT[1], RIGHT[3])
    d.foot("left", 0, 21, LEFT[0], LEFT[1], LEFT[3])
    d.key(21, ride=0)
    d.key(27, "out", ride=1, right_foot=(0.55, 0.7, 0.0, 0), left_foot=(-0.5, -0.3, 0.9, 0))
    d.key(38, "inout", ride=1, right_foot=(0.6, 1.0, 0.6, 0), left_foot=(-0.55, 0.4, 1.0, 0))
    d.key(c - 2, "inout", ride=1, right_foot=(0.7, 0.2, 0.1, 0), left_foot=(-0.6, -0.8, 0.4, 0))
    # stands in her lap, the skirt carries him
    p = d.pair
    d.key(c, "in", ride=0)
    d.tread("right", c, h + 3, p.on(c, "Skirt1", -0.7, -2.4), -20)
    d.tread("left", c, h + 3, p.on(c, "Skirt1", 0.7, -1.7), 10)
    d.key(h + 4, ride=0)
    d.key(k + 5, "out", ride=1, right_foot=(0.6, -0.9, 0.2, 0), left_foot=(-0.6, -1.2, 0.5, 0))
    d.key(k + 15, "inout", ride=1, right_foot=(0.6, 0.5, 0.4, 0), left_foot=(-0.6, -0.6, 0.5, 0))
    d.key(k + 25, "in", ride=0)
    d.foot("right", k + 27, n, RIGHT[0], z(n) + RIGHT[1] + 0.3, RIGHT[3])
    d.foot("left", k + 25, n, LEFT[0], z(n) + LEFT[1], LEFT[3])
    d.key(8, head=(6, 0, 0))
    d.key(18, head=(16, 0, 0))
    d.key(36, head=(-4, 0, 0))
    d.key(c + 2, head=(4, 0, 0))
    d.key(h, head=(8, 0, 0))
    d.key(k + 6, head=(2, 0, 0), grip=1)
    d.key(k + 15, "inout", grip=0, left=fist("left", (-0.9, 0.3, -0.2), (0, 0.4, -1), None, 0.2))
    d.key(free, "inout", left=fist("left", (-0.55, -0.35, -0.75), (0, 0.4, -1), None, 0.1))
    d.guard(n, "inout")


def giant(d):
    """gets out from under its fist, runs up the arm, off the elbow, and the blade goes through the open gate into the heart"""
    b = start(d)
    c, h, k, free, n = (b[x] for x in ("contact", "hold", "cut", "free", "length"))
    p = d.pair
    d.sweep({
        0: {**SHOULDER, "on": 0},
        9: dict(yaw=-30, lean=20, side=10, y=-0.8, z=0.1, arm=0, lift=-24, blade=14, tilt=142),
        17: dict(yaw=-22, lean=22, side=4, y=-0.7, z=-0.1, arm=4, lift=-14, blade=0, tilt=156, inn=10),
        27: dict(yaw=-14, lean=8, side=0, y=-0.4, arm=8, lift=40, tilt=168, slide=0.4, inn=36),
        34: dict(yaw=-10, lean=-20, y=0, z=0.1, lift=108, tilt=210, slide=0.6, inn=52),
        c - 5: dict(yaw=-10, lean=-30, lift=118, tilt=228, on=0),
        c - 4: dict(lean=-24, lift=116, tilt=220),
        c - 3: dict(yaw=-6, lean=-4, lift=104, tilt=168, on=0),
        c - 2: dict(lean=10, lift=78, tilt=98, on=0.15, inn=44),
        c - 1: dict(lean=20, z=-0.2, lift=42, tilt=36, slide=0.6, on=0.5),
        c: dict(yaw=2, lean=28, y=-0.2, z=-0.35, arm=26, lift=14, blade=0, tilt=0, slide=0.6, inn=30, on=1),
        c + 4: dict(yaw=4, lean=34, y=-0.3, z=-1.0, arm=26, lift=2, slide=0.7),
        c + 14: dict(yaw=-8, lean=28, side=6, y=-0.15, z=-0.85, arm=31, lift=8),
        c + 25: dict(yaw=10, lean=36, side=-6, y=-0.3, z=-1.0, arm=20, lift=2),
        h: dict(yaw=0, lean=40, side=0, y=-0.4, z=-0.85, arm=26, lift=-6, blade=0, tilt=0, slide=0.45, inn=30, on=1),
        h + 3: dict(lean=18, y=-0.2, z=-0.5, lift=14, tilt=10, slide=0.7, on=0.8),
        k: dict(yaw=0, lean=-4, y=0, z=-0.2, lift=36, tilt=26, slide=0.7, on=0),
        k + 4: dict(yaw=-4, lean=-26, y=0.1, z=0, lift=80, tilt=84, inn=44),
        k + 13: dict(yaw=-22, lean=-18, arm=0, lift=66, blade=-24, tilt=100, slide=0.4, inn=16),
        k + 24: dict(yaw=-50, lean=8, y=-0.4, z=0.1, arm=6, lift=16, blade=-96, tilt=70, slide=0.4, inn=0),
        k + 29: dict(yaw=-66, lean=26, side=-6, y=-1.0, z=0.1, arm=12, lift=-20, blade=-138, tilt=2, slide=0.4),
        free + 5: dict(yaw=-70, lean=29, side=-6, y=-0.95, z=0.1, arm=12, lift=-26, blade=-146, tilt=-5, slide=0.4),
        n - 4: {**SHOULDER, "blade": -154, "tilt": 47}}, {0: EDGE, n - 4: EDGE})
    d.key(7, grip=0)
    d.key(16, grip=0, left=fist("left", (-0.8, -0.1, -0.6), (0, 0.4, -1), None, 0.1))
    d.key(22, left=fist("left", (-0.7, -0.5, 0.5), (0, 0.4, -1), None, 0.1))
    d.key(30, "inout", grip=1)
    fist_, elbow = p.on(20, "LeftHand", -3.7, -5.4), p.on(24, "LeftLowerArm", -4.4, -3.6)
    d.foot("right", 0, 5, RIGHT[0], RIGHT[1], RIGHT[3])
    d.foot("left", 0, 8, LEFT[0], LEFT[1], LEFT[3])
    d.foot("right", 10, 14, 2.0, 0.2, -20)
    d.key(12, left_foot=(-0.5, 0.7, 0.1, 0))
    d.tread("left", 17, 22, fist_)
    d.tread("right", 23, 28, elbow)
    d.key(19, "inout", right_foot=(0.6, 1.0, 0.15, -10))
    d.key(27, left_foot=(-0.5, 0.9, 0.3, 0))
    d.key(28, ride=0)
    d.key(34, "inout", ride=1, right_foot=(0.6, 0.7, 0.4, 0), left_foot=(-0.5, -0.4, 1.0, 0))
    d.key(c - 5, "inout", ride=1, right_foot=(0.6, 0.9, 0.5, 0), left_foot=(-0.55, 0.3, 0.9, 0))
    d.key(c, "in", ride=1, right_foot=(0.65, -0.5, 0.1, 0), left_foot=(-0.65, -1.0, 0.6, 0))
    d.key(h, "inout", ride=1, right_foot=(0.65, -0.4, 0.1, 0), left_foot=(-0.65, -1.1, 0.6, 0))
    d.key(k, "in", ride=1, right_foot=(0.6, -1.2, 0.5, 0), left_foot=(-0.6, -1.3, 0.7, 0))
    d.key(k + 14, "inout", ride=1, right_foot=(0.6, 0.4, 0.4, 0), left_foot=(-0.6, -0.5, 0.5, 0))
    d.key(k + 27, "in", ride=0)
    d.foot("right", k + 28, n, RIGHT[0], RIGHT[1], RIGHT[3])
    d.foot("left", k + 26, n, LEFT[0], LEFT[1], LEFT[3])
    d.key(20, head=(14, 0, 0))
    d.key(36, head=(-4, 0, 0))
    d.key(c + 2, head=(4, 0, 0))
    d.key(h, head=(8, 0, 0))
    d.key(k + 6, head=(2, 0, 0), grip=1)
    d.key(k + 15, "inout", grip=0, left=fist("left", (-0.9, 0.3, -0.2), (0, 0.4, -1), None, 0.2))
    d.key(free, "inout", left=fist("left", (-0.55, -0.35, -0.75), (0, 0.4, -1), None, 0.1))
    d.guard(n, "inout")
