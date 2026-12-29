"""Melodin's combo on the six block body: a heavy lute swung by a dancer. The bowl is late behind the hips like the head of
the hammer, every blow lands on the beat, and the pose after it is the end of a dance figure: the free arm is thrown out.
"""
from math import pi

from clip6 import fist
from heavy6 import way
from melodin_home import EDGE, HOME, NECK, PICK, REST, WEAPON, Lute, stand


def free(yaw, up, slide=0.2):
    """The right arm stretched this way, seen from the body."""
    w = way(yaw, up)
    return fist("right", w, w, (0, -1, 0.01), slide)


def pick(low=0.0, out=0.0):
    """The pick hand on the bowl; low: further down over the strings."""
    return fist("right", (-0.12 + out, -0.42 - low, -0.9), (-0.75, -0.1, -0.4), (-0.5, -0.8, -0.2), 0.1, "chest")


def idle():
    """Two bars of a slow song: the hips go over and back, the left heel taps, the pick hand strums on the beat."""
    c = Lute("melodin_idle", WEAPON, 120, HOME, loop=True)
    c.guard(0)
    c.key(30, "inout", **stand(x=0.02, y=-0.4, side=0, lean=6, yaw=-16, tilt=-17, lift=-36), head=(4, 2, 0))
    c.key(60, "inout", **stand(x=-0.2, y=-0.31, side=7, lean=2, yaw=-9, tilt=-7, lift=-30), head=(0, -5, -7))
    c.key(90, "inout", **stand(x=0.02, y=-0.4, side=0, lean=6, yaw=-16, tilt=-17, lift=-36), head=(4, 2, 0))
    x, z, _, turn, up = HOME["left_foot"]
    for f in (30, 60, 90):
        c.key(f - 9, "inout", left_foot=(x, z, 0, turn, up))
        c.key(f - 1, "in", left_foot=(x, z, 0, turn, 2))
        c.key(f + 5, "linear", left_foot=(x, z, 0, turn, 2))
    for f in (30, 90):
        c.key(f - 8, "inout", right=pick(-0.16, 0.1))
        c.key(f + 3, "in", right=pick(0.26, -0.05))
        c.key(f + 20, "inout", right=pick())
    c.key(60, right=pick())
    c.guard(120, "inout")
    return c


def walk():
    """A skip in it: she goes on playing, the hips swing and the lute rocks a moment after every step."""
    from math import cos, sin, tau
    from moves6 import stride
    n = 32
    base = stride("walk", n, dict(
        weapon=WEAPON, home=HOME, duty=0.36, front=-1.1, back=1.25, heel=0.7, lift=0.6, wide=0.4, high=-0.24, bounce=0.13,
        sway=0.13, lean=4, nod=1, twist=9, turn=-8, roll=4, drag=0.9, dip=0, aim=0, rock=0, tip=0, swing=0, grip=NECK, look=2))
    c = Lute("melodin_walk", WEAPON, n, HOME, loop=True)
    for f in range(n + 1):
        pose, a = base.sample(f, resolved=False), tau * f / n
        sink, rock = cos(2 * (a - pi * 0.36) - 0.9), sin(a - 0.5)
        c.key(f, "linear", hips=pose["hips"], head=pose["head"], right_foot=pose["right_foot"], left_foot=pose["left_foot"],
              left=fist("left", (0.16, -0.5 - 0.05 * sink, -0.85), way(-80 + 4 * rock, -10 - 4 * sink), EDGE, 0.2),
              right=pick(0.05 * sink + 0.08 * rock))
    c.mark("right", 0)
    c.mark("left", n // 2)
    return c


def m1_1():
    """Downbeat: flung up over the left shoulder, then chopped across, high left to low right, as she steps into it."""
    c = Lute("melodin_m1_1", WEAPON, 46, HOME)
    c.guard(0)
    c.edge = EDGE
    rows = {
        0: REST,
        5: dict(yaw=14, lean=-2, side=2, y=-0.4, z=0.2, arm=14, lift=22, blade=-40, tilt=62, slide=0.1),
        9: dict(yaw=42, lean=-8, side=6, x=0.05, y=-0.45, z=0.35, arm=32, lift=48, blade=120, tilt=68, slide=0.2),
        11: dict(yaw=28, lean=0, z=0.0, arm=30, lift=50, blade=112, tilt=52, slide=0.35),
        13: dict(yaw=-22, lean=12, y=-0.8, arm=28, lift=22, blade=36, tilt=24, slide=0.6),
        14: dict(yaw=-40, lean=16, side=0, z=-0.85, arm=36, lift=2, blade=-2, tilt=2, slide=0.7),
        15: dict(yaw=-54, arm=26, lift=-12, blade=-40, tilt=-12),
        17: dict(yaw=-70, lean=18, y=-1.0, arm=4, lift=-26, blade=-86, tilt=-20),
        20: dict(yaw=-76, lean=18, side=-6, x=0, y=-1.05, z=-1.0, arm=-6, lift=-28, blade=-106, tilt=-18, slide=0.6),
        30: dict(yaw=-78, lean=19, side=-7, y=-1.12, z=-1.0, arm=-8, lift=-32, blade=-112, tilt=-21, slide=0.55)}
    c.sweep(rows, c.settle(rows, 0.42))
    c.key(4, "linear", right=free(-60, -30))
    c.key(9, "inout", right=free(20, 5))
    c.key(17, "out", right=free(-95, 42, 0.35))
    c.key(30, "linear", right=free(-98, 36, 0.3))
    c.key(9, "inout", right_foot=(0.8, 0.5, 0, -30), left_foot=(-0.75, -0.35, 0, 20))
    c.key(14, "inout", left_foot=(-0.7, -2.4, 0, -20), right_foot=(0.8, 0.5, 0, -40))
    c.key(20, "out", right_foot=(0.8, 0.8, 0, -60))
    c.key(31, left_foot=(-0.7, -2.4, 0, -20), right_foot=(0.8, 0.8, 0, -60), head=(-4, 0, 4))
    for name, f in dict(windup=9, trail_on=10, hit1=14, trail_off=17, recover=28).items():
        c.mark(name, f)
    c.guard(46, "inout")
    return c


def m1_2():
    """Backbeat: dragged on behind the right hip, then slung up over the left shoulder; she is left standing tall under it."""
    c = Lute("melodin_m1_2", WEAPON, 50, HOME)
    c.start_from(m1_1(), 26)
    c.edge = c.sample(0)["left"].turn((0, -1, 0))
    rows = {
        0: dict(yaw=-77.5, lean=18.6, side=-6.6, x=0, y=-1.09, z=-1.0, arm=-7.2, lift=-30.5, blade=-109.6, tilt=-19.8, slide=0.57, inn=0),
        6: dict(yaw=-92, lean=20, y=-1.2, z=-0.7, arm=-4, lift=-36, blade=-140, tilt=-16, slide=0.4),
        11: dict(yaw=-90, lean=20, side=-4, y=-1.22, z=-0.6, arm=0, lift=-36, blade=-152, tilt=-14, slide=0.4),
        13: dict(yaw=-50, lean=16, y=-1.0, arm=-4, lift=-28, blade=-120, tilt=-14, slide=0.5),
        15: dict(yaw=2, lean=6, y=-0.6, arm=-4, lift=-8, blade=-42, tilt=-4, slide=0.65),
        16: dict(yaw=22, lean=0, side=0, z=-0.9, arm=-14, lift=10, blade=4, tilt=14, slide=0.7),
        17: dict(yaw=38, arm=0, lift=26, blade=48, tilt=32),
        19: dict(yaw=58, lean=-8, y=-0.35, arm=14, lift=46, blade=96, tilt=52),
        23: dict(yaw=68, lean=-10, side=7, x=0.1, y=-0.3, z=-0.9, arm=22, lift=56, blade=116, tilt=58, slide=0.65),
        32: dict(yaw=70, lean=-8, side=8, y=-0.42, z=-0.9, arm=24, lift=50, blade=122, tilt=50, slide=0.55)}
    c.sweep(rows, c.settle(rows, 0.2))
    c.key(10, "inout", right=free(-60, -15))
    c.key(15, "inout", right=free(-40, -20))
    c.key(21, "out", right=free(-90, -28, 0.35))
    c.key(33, "linear", right=free(-88, -34, 0.3))
    c.key(3, left_foot=(-0.7, -2.4, 0, -20), right_foot=(0.8, 0.8, 0, -60))
    c.key(9, "inout", left_foot=(-0.75, -1.5, 0, -30))
    c.key(8, right_foot=(0.8, 0.8, 0, -60))
    c.key(16, "inout", right_foot=(0.7, -2.2, 0, 20), left_foot=(-0.75, -0.3, 0, 20))
    c.key(21, "out", left_foot=(-0.75, 0.1, 0, 45, 20))
    c.key(33, right_foot=(0.7, -2.2, 0, 20), left_foot=(-0.75, 0.1, 0, 45, 20), head=(-6, 0, -6))
    for name, f in dict(windup=9, trail_on=12, hit1=16, trail_off=19, recover=30).items():
        c.mark(name, f)
    c.guard(50, "inout")
    return c


def m1_3():
    """Cue: drawn back level beside her cheek, then shoulder, arm and lute shot ahead in one line, the free arm out behind."""
    c = Lute("melodin_m1_3", WEAPON, 52, HOME)
    c.start_from(m1_2(), 28)
    c.edge = c.sample(0)["left"].turn((0, -1, 0))
    rows = {
        0: dict(yaw=69.5, lean=-8.5, side=7.8, x=0.1, y=-0.38, z=-0.9, arm=23.5, lift=52, blade=120, tilt=53, slide=0.58, inn=0),
        6: dict(yaw=80, lean=-6, side=2, y=-0.7, z=-0.2, arm=30, lift=20, blade=42, tilt=28, slide=0.4),
        10: dict(yaw=86, lean=-8, side=0, y=-0.85, z=0.1, arm=42, lift=2, blade=4, tilt=2, slide=0.4),
        12: dict(yaw=88, lean=-7, y=-0.88, z=0.12, arm=44, lift=0, blade=0, tilt=0, slide=0.4),
        14: dict(yaw=34, lean=10, z=-0.7, arm=56, lift=0, slide=0.0),
        15: dict(yaw=-14, lean=20, z=-1.3, arm=58, slide=0.2),
        16: dict(yaw=-52, lean=24, y=-1.05, z=-1.7, arm=58, lift=4, tilt=-1, slide=0.7),
        18: dict(yaw=-72, lean=26, y=-1.12, z=-1.95, arm=71, lift=5, slide=0.7),
        22: dict(yaw=-73, lean=24, z=-1.84, arm=72, tilt=-2, slide=0.63),
        32: dict(yaw=-73, lean=25, side=0, y=-1.2, z=-1.82, arm=72, lift=2, blade=0, tilt=-5, slide=0.58)}
    c.sweep(rows, c.settle(rows, 0.35))
    # aims along the free arm, as over a billiard cue
    c.key(10, "inout", right=free(-82, 4, 0.3))
    c.key(13, "linear", right=free(-84, 2, 0.3))
    c.key(17, "out", right=free(-100, 24, 0.35))
    c.key(33, "linear", right=free(-100, 14, 0.25))
    c.key(1, right_foot=(0.7, -2.2, 0, 20), left_foot=(-0.75, 0.1, 0, 45, 20))
    c.key(9, "inout", right_foot=(0.7, -1.2, 0, 10), left_foot=(-0.8, 1.1, 0, 60))
    c.key(11, right_foot=(0.7, -1.2, 0, 10), left_foot=(-0.8, 1.1, 0, 60))
    c.key(16, "inout", left_foot=(-0.65, -3.4, 0, -5), right_foot=(0.65, 0.2, 0, -40))
    c.key(21, "out", right_foot=(0.65, 0.5, 0, -55, 15))
    c.key(33, left_foot=(-0.65, -3.4, 0, -5), right_foot=(0.65, 0.5, 0, -55, 15))
    for name, f in dict(windup=9, trail_on=12, hit1=16, trail_off=19, recover=30).items():
        c.mark(name, f)
    c.guard(52, "inout")
    return c


def m1_4():
    """Twirl: the lute takes her once round to the right, level, comes up behind her and is stamped down out of the turn."""
    c = Lute("melodin_m1_4", WEAPON, 66, HOME)
    c.start_from(m1_3(), 28)
    c.edge = c.sample(0)["left"].turn((0, -1, 0))
    rows = {
        0: dict(yaw=-73, lean=24.7, side=0, x=0.1, y=-1.18, z=-1.825, arm=72, lift=2.7, blade=0, tilt=-4, slide=0.6, inn=0),
        7: dict(yaw=-14, lean=8, y=-0.9, z=-1.0, arm=62, lift=-6, blade=76, tilt=2, slide=0.35),
        11: dict(yaw=8, lean=4, y=-0.95, z=-0.8, arm=70, lift=-6, blade=112, tilt=0, slide=0.4),
        13: dict(yaw=-10, lean=2, y=-0.7, arm=56, lift=-4, blade=92, tilt=0, slide=0.5),
        16: dict(yaw=-66, lean=-4, y=-0.3, z=-0.7, arm=56, lift=2, blade=0, tilt=4, slide=0.7),
        20: dict(yaw=-176, lean=-6, y=-0.15, arm=46, lift=12, blade=-122, tilt=14),
        24: dict(yaw=-272, y=-0.15, arm=40, lift=28, blade=-218, tilt=34),
        28: dict(yaw=-350, lean=0, y=-0.3, z=-0.8, arm=40, lift=42, blade=-288, tilt=46, slide=0.6),
        30: dict(yaw=-388, lean=12, y=-0.8, arm=38, lift=18, blade=-332, tilt=20, slide=0.7),
        31: dict(yaw=-404, lean=16, z=-1.1, arm=40, lift=2, blade=-362, tilt=2),
        32: dict(yaw=-418, arm=28, lift=-12, blade=-400, tilt=-10),
        34: dict(yaw=-434, lean=22, y=-1.3, arm=2, lift=-24, blade=-452, tilt=-17),
        38: dict(yaw=-440, lean=24, side=-7, x=0, y=-1.4, z=-1.2, arm=-8, lift=-27, blade=-472, tilt=-15, slide=0.65),
        50: dict(yaw=-441, lean=25, side=-8, y=-1.46, z=-1.2, arm=-10, lift=-30, blade=-476, tilt=-18, slide=0.58)}
    c.sweep(rows, c.settle(rows, 0.4))
    c.key(10, "inout", right=free(-10, -20, 0.1))
    c.key(17, "out", right=free(-90, 8, 0.3))
    c.key(28, "linear", right=free(-80, 14, 0.3))
    c.key(35, "out", right=free(-96, 48, 0.35))
    c.key(51, "linear", right=free(-98, 42, 0.3))
    c.key(1, left_foot=(-0.65, -3.4, 0, -5), right_foot=(0.65, 0.5, 0, -55, 15))
    c.key(9, "inout", left_foot=(-0.8, -1.6, 0, 10), right_foot=(0.75, 0.4, 0, -40))
    c.key(12, left_foot=(-0.8, -1.6, 0, 10), right_foot=(0.75, 0.4, 0, -40), ride=0)
    # round on the ball of one foot, the other one drawn up beside the knee
    c.key(17, "inout", ride=1, right_foot=(0.7, 0.0, 0, 0), left_foot=(-1.2, 0.2, 0.7, 0))
    c.key(26, ride=1, right_foot=(0.7, 0.0, 0, 0), left_foot=(-1.4, 0.3, 0.9, 0))
    c.key(31, "in", ride=0, left_foot=(-0.75, -2.7, 0, -20), right_foot=(0.8, 0.4, 0, -50))
    c.key(36, "out", right_foot=(0.85, 0.7, 0, -60))
    c.key(51, left_foot=(-0.75, -2.7, 0, -20), right_foot=(0.85, 0.7, 0, -60), head=(-4, 0, 4))
    for name, f in dict(windup=7, trail_on=11, hit1=16, hit2=31, trail_off=34, recover=48).items():
        c.mark(name, f)
    c.guard(66, "inout", turns=-1)
    return c


def m1_5():
    """Encore: both fists on the neck, up until the bowl hangs down her back, one held breath, and the stage breaks;
    then the pick hand flies up off the strings and stays there while the chord runs on."""
    c = Lute("melodin_m1_5", WEAPON, 84, HOME)
    c.start_from(m1_4(), 46)
    c.edge = c.sample(0)["left"].turn((0, -1, 0))
    c.join(0, 0, 0.75).join(4, 0, 0.75).join(13, 1, 0.75).join(34, 1, 0.75).join(42, 0, 0.75)
    rows = {
        0: dict(yaw=-81, lean=24.7, side=-7.8, x=0, y=-1.44, z=-1.2, arm=-9.5, lift=-29, blade=-115, tilt=-17, slide=0.6, inn=0),
        7: dict(yaw=-34, lean=6, side=-2, y=-0.9, z=-0.6, arm=-4, lift=20, blade=-60, tilt=50, slide=0.35, inn=14),
        14: dict(yaw=10, lean=-12, side=0, y=-0.3, z=0.1, arm=-8, lift=92, blade=-4, tilt=152, slide=0.6, inn=28),
        19: dict(yaw=12, lean=-22, y=-0.05, z=0.3, lift=104, blade=0, tilt=196, slide=0.7, inn=30),
        22: dict(yaw=11, lean=-25, y=0.0, z=0.3, arm=-8, lift=107, tilt=208, slide=0.7, inn=30),
        24: dict(yaw=8, lean=-8, y=-0.1, z=-0.2, lift=106, tilt=196),
        26: dict(yaw=2, lean=22, y=-0.8, z=-0.9, lift=88, tilt=122, slide=0.7),
        27: dict(lean=36, lift=48, tilt=62),
        28: dict(yaw=5, lean=44, y=-1.3, z=-1.45, arm=-12, lift=-16, blade=-14, tilt=-9, slide=0.7, inn=20),
        29: dict(lift=-22, tilt=-11),
        31: dict(yaw=6, lean=47, y=-1.42, z=-1.6, arm=-12, lift=-24, blade=-16, tilt=-12, slide=0.7, inn=20),
        35: dict(yaw=4, lean=42, y=-1.3, z=-1.55, lift=-17, tilt=-3),
        46: dict(yaw=-34, lean=34, side=-5, y=-1.3, z=-1.4, arm=20, lift=-26, blade=-12, tilt=-11, slide=0.6, inn=0),
        57: dict(yaw=-37, lean=35, side=-6, y=-1.38, z=-1.4, arm=22, lift=-28, blade=-12, tilt=-11.5, slide=0.55, inn=0)}
    c.sweep(rows, c.settle(rows, 0.35))
    c.key(14, head=(-8, 0, 0))
    c.key(31, "linear", head=(14, 0, 0))
    c.key(46, "inout", head=(10, 8, 0))
    c.key(57, head=(8, 8, 0))
    c.key(33, right=free(-30, -30))
    c.key(45, "out", right=free(-78, 58, 0.35))
    c.key(57, "linear", right=free(-80, 52, 0.3))
    c.key(2, left_foot=(-0.75, -2.7, 0, -20), right_foot=(0.85, 0.7, 0, -60))
    c.key(12, "inout", left_foot=(-0.8, -0.6, 0, 0), right_foot=(0.85, 0.5, 0, -20))
    c.key(21, "inout", left_foot=(-0.6, -0.9, 0.9, 0), right_foot=(0.6, 0.5, 0, -10, 15))
    c.key(28, "in", left_foot=(-0.9, -2.9, 0, 5), right_foot=(0.8, 0.1, 0, -15))
    c.key(33, "out", right_foot=(0.8, 0.4, 0, -20))
    c.key(58, left_foot=(-0.9, -2.9, 0, 5), right_foot=(0.8, 0.4, 0, -20))
    for name, f in dict(windup=18, trail_on=24, hit1=28, trail_off=31, recover=50).items():
        c.mark(name, f)
    c.guard(84, "inout")
    return c


CLIPS = {"idle": idle, "walk": walk, "m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
