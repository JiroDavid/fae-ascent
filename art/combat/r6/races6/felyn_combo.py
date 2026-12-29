"""Felyn's combo: a big cat that fights with its shoulders. Short coil, two or three fast frames, the paw as far out as the
body gets it, then he stands in it."""
from math import cos, degrees, pi, radians, tau

import rigmath as R
from clip6 import fist
from felyn_home import EDGE, EDGE_LEFT, HOME, REST, WEAPON, Claws, stand
from heavy6 import smooth


def idle():
    """A crouched hunter: the chest breathes, the raised paw kneads the air, the low one feels from side to side."""
    c = Claws("felyn_idle", WEAPON, 156, HOME, loop=True)
    c.guard(0)
    c.key(40, "inout", **stand(y=-0.9, lean=20, side=3, x=0.12, rl=13, ru=32, ll=-29, la=16, lu=26), head=(3, 4, 0))
    c.key(78, "inout", **stand(y=-0.76, lean=15, side=0, x=-0.02, yaw=-22, rl=21, ru=46, la=24, ll=-24), head=(-2, -5, 0))
    c.key(118, "inout", **stand(y=-0.88, lean=20, side=1, x=-0.04, yaw=-29, rl=15, ru=36, ra=-6, la=28, ll=-28, lu=26), head=(3, -2, 0))
    c.guard(156, "inout")
    return c


def walk():
    """He stalks: low, the shoulders roll against the hips, both paws ready in front of him."""
    from moves6 import stride
    n = 32
    c = stride("felyn_walk", n, dict(
        weapon=WEAPON, home=HOME, duty=0.36, front=-1.25, back=1.45, heel=0.75, lift=0.6, wide=0.5, high=-0.42, bounce=0.1, sway=0.1,
        lean=17, nod=1.5, twist=11, turn=-6, roll=4, drag=0.9, dip=0, aim=0, rock=0, tip=0, swing=0, grip=0, look=8))
    c.__class__ = Claws
    for f in range(n + 1):
        a = tau * f / n
        ahead, sink = cos(a - 0.35), cos(2 * (a - pi * 0.36) - 0.9)
        hips = c.sample(f, resolved=False)["hips"]
        # the shoulders go against the legs: the left paw is ahead while the right foot is
        pose = stand(yaw=-6 - 11 * cos(a), ra=4, rl=-8 - 13 * ahead - 3 * sink, rb=4, ru=38, rs=0.1,
                     la=-4, ll=-8 + 13 * ahead - 3 * sink, lb=-4, lu=36, ls=0.1)
        c.key(f, "linear", hips=hips, grip=0, right=pose["right"], left=pose["left"])
    return c


def m1_1():
    """Rake: the raised paw goes back over the shoulder and comes down across him from high right to low left."""
    c = Claws("felyn_m1_1", WEAPON, 34, HOME)
    c.guard(0)
    c.rake({
        0: REST,
        5: dict(yaw=-62, lean=2, side=-6, x=0.15, y=-0.7, z=0.35, ra=-28, rl=56, rs=0.2, rb=-8, ru=20, la=52, ll=-6, ls=0.35, lb=0, lu=4),
        7: dict(yaw=-20, lean=14, z=-0.4, ra=-22, rl=42, rs=0.45, rb=-6, ru=8, la=60),
        9: dict(yaw=36, lean=25, side=4, x=0.1, y=-0.95, z=-1.05, ra=-28, rl=2, rs=0.7, rb=0, ru=0, la=80, ll=6, lu=0),
        10: dict(yaw=52, ra=-6, rl=-16),
        12: dict(yaw=68, lean=27, side=8, y=-1.08, z=-1.2, ra=26, rl=-26, rs=0.7, la=100, ll=12, ls=0.4),
        21: dict(yaw=72, lean=30, side=9, x=0, y=-1.2, z=-1.2, ra=31, rl=-31, rs=0.6, la=104, ll=4, ls=0.3)},
        {0: EDGE}, {0: EDGE_LEFT})
    c.key(1, right_foot=HOME["right_foot"], left_foot=HOME["left_foot"])
    c.key(9, "inout", right_foot=(0.8, -2.45, 0, 20), left_foot=(-0.8, 0.45, 0, 30))
    c.key(13, "out", left_foot=(-0.85, 0.75, 0, 58))
    c.key(22, right_foot=(0.8, -2.45, 0, 20), left_foot=(-0.85, 0.75, 0, 58), head=(4, 0, 0))
    for name, f in dict(trail_on=6, hit1=9, trail_off=14, recover=20).items():
        c.mark(name, f)
    c.guard(34, "inout")
    return c


def m1_2():
    """Rip: the left paw drags through the dirt behind him and tears straight up in front, the whole body goes up with it."""
    c = Claws("felyn_m1_2", WEAPON, 38, HOME)
    c.start_from(m1_1(), 19)
    # the left arm goes round under him: its angles are counted through the floor, 180 on from where m1_1 left it
    c.rake({
        0: dict(yaw=72, lean=30, side=9, x=0, y=-1.19, z=-1.2, ra=31, rl=-31, rs=0.61, rb=0, ru=0, la=-76, ll=-184, ls=0.31, lb=0, lu=0),
        5: dict(yaw=70, lean=30, side=7, y=-1.25, z=-0.9, ra=30, rl=-38, la=-72, ll=-142, ls=0.3),
        8: dict(yaw=30, lean=20, side=2, y=-1.1, z=-1.15, ra=-4, rl=-46, rs=0.4, la=-32, ll=-78, ls=0.4),
        10: dict(yaw=-22, lean=2, side=-3, y=-0.6, z=-1.3, ra=-50, rl=-44, la=22, ll=8, ls=0.7),
        11: dict(yaw=-38, la=34, ll=42),
        13: dict(yaw=-54, lean=-9, side=-6, x=0.05, y=-0.3, z=-1.3, ra=-76, rl=-38, rs=0.35, la=36, ll=70, ls=0.7),
        23: dict(yaw=-60, lean=-10, side=-7, y=-0.42, z=-1.28, ra=-80, rl=-32, la=38, ll=74, ls=0.6)})
    c.key(4, right_foot=(0.8, -2.45, 0, 20), left_foot=(-0.85, 0.75, 0, 58))
    c.key(10, "inout", left_foot=(-0.75, -2.5, 0, -18), right_foot=(0.8, -0.2, 0, -20))
    c.key(14, "out", right_foot=(0.85, 0.25, 0, -55))
    c.key(24, left_foot=(-0.75, -2.5, 0, -18), right_foot=(0.85, 0.25, 0, -55), head=(-4, 0, 0))
    for name, f in dict(trail_on=7, hit1=10, trail_off=15, recover=22).items():
        c.mark(name, f)
    c.guard(38, "inout")
    return c


def m1_3():
    """Corkscrew: he throws himself forward, flat in the air, and turns once round his own length behind both paws."""
    c = Claws("felyn_m1_3", WEAPON, 56, HOME)
    c.start_from(m1_2(), 21)
    # once round: from here on he is counted a full turn further, so his chest is up in the middle of the flight
    c.rake({
        0: dict(yaw=-60, lean=-10, side=-7, x=0.05, y=-0.42, z=-1.28, ra=-80, rl=-32, rs=0.35, rb=0, ru=0, la=38, ll=74, ls=0.6, lb=0, lu=0),
        6: dict(yaw=-64, lean=36, side=0, y=-1.2, z=-0.7, ra=-44, rl=-26, rs=0.2, la=36, ll=2, ls=0.3),
        7: dict(yaw=-60, lean=42, y=-1.08, z=-0.9, ra=-44, rl=-24, la=36, ll=2),
        9: dict(yaw=-34, lean=62, x=0, y=-0.55, z=-1.4, ra=-20, rl=0, la=10, ll=4)})
    flight = dict(lean=((9, 62), (12, 80), (22, 82), (25, 66), (28, 44)), yaw=((9, -34), (11, 6), (14, 82), (21, 258), (24, 322), (28, 358)),
                  y=((9, -0.55), (14, 0.35), (19, 0.4), (24, -0.3), (28, -1.12)), z=((9, -1.4), (14, -2.0), (21, -2.1), (28, -1.6)))
    for f in range(10, 29):
        v = {n: smooth(k, f) for n, k in flight.items()}
        x, y, z = R.to_euler(R.rx(-radians(v["lean"])) * R.ry(radians(v["yaw"])))
        y = degrees(y) + 360 * round((v["yaw"] - degrees(y)) / 360)
        c.key(f, "linear", hips=(0, v["y"], v["z"], degrees(x), y, degrees(z)))

    def paws(wide, slide, palm):
        r, l = (wide, 1, -0.1), (-wide, 1, -0.1)
        return dict(right=(*fist("right", r, r, (0, 0, -1), slide)[:3], "chest"), left=(*fist("left", l, l, palm, slide)[:3], "chest"))
    # the left palm comes home on the way, where the turn of the body hides it
    c.key(12, "out", **paws(0.32, 0.6, (0, 0, 1)))
    c.key(14, "linear", **paws(0.36, 0.7, (-0.4, 0, 1)))
    c.key(21, "linear", **paws(0.36, 0.7, (-1, 0, -0.35)))
    c.key(24, "linear", **paws(0.3, 0.6, (-0.5, 0, -1)))
    c.key(9, head=(4, 0, 0))
    c.key(14, head=(30, 0, 0))
    c.key(22, head=(30, 0, 0))
    down = dict(yaw=358, lean=44, side=0, x=0, y=-1.12, z=-1.6, ra=-14, rl=-38, rs=0.6, rb=4, ru=24, la=16, ll=-40, ls=0.6, lb=-4, lu=26)
    c.rake({28: down, 31: {**down, "lean": 49, "y": -1.26, "rl": -35, "ll": -37}, 39: {**down, "lean": 47, "y": -1.22, "rl": -36, "ll": -38}},
           {28: (0, -1, -0.3)}, {28: (0, -1, -0.3)})
    c.key(2, left_foot=(-0.75, -2.5, 0, -18), right_foot=(0.85, 0.25, 0, -55), ride=0)
    c.key(6, left_foot=(-0.75, -1.6, 0, -18), right_foot=(0.85, 0.5, 0, -40))
    c.key(8, ride=0)
    c.key(12, "inout", ride=1)
    c.key(13, "inout", right_foot=(0.8, 0.3, 0.1, 0), left_foot=(-0.8, -0.2, 0.1, 0))
    c.key(23, right_foot=(0.8, -0.2, 0.1, 0), left_foot=(-0.8, 0.3, 0.1, 0), ride=1)
    c.key(28, "inout", ride=0, right_foot=(1.0, 0.4, 0, -20), left_foot=(-0.95, -0.9, 0, 12), head=(14, 0, 0))
    c.key(39, right_foot=(1.0, 0.4, 0, -20), left_foot=(-0.95, -0.9, 0, 12), head=(14, 0, 0))
    for name, f in dict(trail_on=11, hit1=14, hit2=21, trail_off=24, land=27, recover=38).items():
        c.mark(name, f)
    c.guard(56, "inout", turns=1)
    return c


def m1_4():
    """Frenzy: right paw, left paw, both short and slapping, and then the right one again from the floor over his left shoulder."""
    c = Claws("felyn_m1_4", WEAPON, 52, HOME)
    c.start_from(m1_3(), 34)
    # the turn of the corkscrew is done, from here he is counted from nought again
    row = dict(yaw=-2, lean=48, side=0, x=0, y=-1.24, z=-1.6, ra=-14, rl=-36, rs=0.6, rb=4, ru=24, la=16, ll=-38, ls=0.6, lb=-4, lu=26)
    c.rake({
        0: row,
        4: dict(yaw=-44, lean=24, y=-1.0, z=-0.9, ra=-22, rl=34, rs=0.3, rb=0, ru=10, la=40, ll=-14, ls=0.3, lb=0, lu=8),
        7: dict(yaw=26, lean=24, side=3, z=-1.2, ra=-22, rl=2, rs=0.65, ru=0, la=34, ll=22, ls=0.3),
        8: dict(yaw=36, ra=-2, rl=-12),
        9: dict(yaw=40, side=4, ra=18, rl=-24, la=38, ll=34, rs=0.5),
        10: dict(yaw=22, la=34, ll=30, ra=10),
        12: dict(yaw=-32, lean=24, side=-3, y=-1.1, z=-1.3, la=26, ll=0, ls=0.7, lu=0, ra=-26, rl=-38),
        13: dict(yaw=-48, la=8, ll=-14),
        15: dict(yaw=-66, lean=28, side=-6, y=-1.35, z=-1.2, la=-20, ll=-32, ls=0.55, ra=-54, rl=-46, rs=0.2),
        17: dict(yaw=-62, lean=28, y=-1.3, la=-24, ll=-34, ra=-52, rl=-52, rs=0.2),
        19: dict(yaw=-14, lean=16, side=0, y=-1.0, z=-1.4, ra=-26, rl=-36, rs=0.45, la=20, ll=-34),
        21: dict(yaw=42, lean=2, side=3, y=-0.5, z=-1.55, ra=-34, rl=14, rs=0.7, la=62, ll=-32, ls=0.4),
        22: dict(yaw=56, ra=-20, rl=38),
        25: dict(yaw=74, lean=-8, side=7, x=-0.05, y=-0.25, z=-1.6, ra=2, rl=62, rs=0.7, la=84, ll=-30, ls=0.4),
        36: dict(yaw=78, lean=-8, side=8, y=-0.4, z=-1.55, ra=6, rl=62, rs=0.6, la=86, ll=-36, ls=0.3)})
    c.key(1, right_foot=(1.0, 0.4, 0, -20), left_foot=(-0.95, -0.9, 0, 12))
    c.key(7, "inout", right_foot=(0.85, -1.9, 0, 10), left_foot=(-0.85, -0.2, 0, 20))
    c.key(12, "inout", left_foot=(-0.8, -2.3, 0, -15), right_foot=(0.85, -0.5, 0, -10))
    c.key(16, right_foot=(0.9, 0.1, 0, -40), left_foot=(-0.8, -2.3, 0, -15))
    c.key(21, "inout", right_foot=(0.8, -2.9, 0, 22), left_foot=(-0.8, -0.7, 0, 20))
    c.key(26, "out", left_foot=(-0.85, -0.3, 0, 55))
    c.key(36, right_foot=(0.8, -2.9, 0, 22), left_foot=(-0.85, -0.3, 0, 55), head=(-4, 0, 0))
    for name, f in dict(trail_on=4, hit1=7, hit2=12, hit3=21, trail_off=26, recover=34).items():
        c.mark(name, f)
    c.guard(52, "inout")
    return c


def m1_5():
    """Maul: he sinks, springs up with both paws hanging down behind his head, and comes down through them into the ground."""
    c = Claws("felyn_m1_5", WEAPON, 78, HOME)
    c.start_from(m1_4(), 32)
    c.rake({
        0: dict(yaw=77, lean=-8, side=8, x=-0.05, y=-0.36, z=-1.56, ra=5, rl=62, rs=0.63, rb=0, ru=0, la=86, ll=-34, ls=0.33, lb=0, lu=0),
        9: dict(yaw=8, lean=28, side=0, x=0, y=-1.02, z=-0.8, ra=-32, rl=-20, rs=0.2, la=60, ll=-44, ls=0.3),
        12: dict(yaw=0, lean=26, y=-1.08, ra=-24, rl=0, la=30, ll=-8, ls=0.2),
        17: dict(yaw=0, lean=-12, y=0.7, z=-0.9, ra=-12, rl=92, rs=0.4, la=12, ll=92, ls=0.4),
        21: dict(yaw=0, lean=-24, y=1.5, z=-1.1, ra=-10, rl=128, rs=0.4, ru=14, la=10, ll=128, ls=0.4, lu=14),
        23: dict(lean=-16, y=1.4, rl=126, ll=128, ru=12, lu=12),
        25: dict(lean=16, y=0.5, z=-1.5, rl=84, ll=92, rs=0.6, ls=0.6, ru=0, lu=0),
        26: dict(lean=32, y=-0.3, rl=48, ll=60),
        27: dict(yaw=2, lean=40, y=-0.85, z=-1.8, ra=-6, rl=-2, rs=0.7, la=6, ll=10, ls=0.7),
        28: dict(lean=46, y=-1.12, rl=-28, ll=-22),
        30: dict(yaw=2, lean=50, y=-1.32, z=-1.95, ra=-22, rl=-36, rs=0.68, ru=16, la=26, ll=-36, ls=0.68, lu=16),
        35: dict(lean=46, y=-1.2, rl=-37, ll=-37),
        48: dict(yaw=2, lean=50, side=0, x=0, y=-1.32, z=-1.95, ra=-22, rl=-36, rs=0.66, rb=0, ru=16, la=26, ll=-36, ls=0.66, lb=0, lu=16)})
    c.key(1, right_foot=(0.8, -2.9, 0, 22), left_foot=(-0.85, -0.3, 0, 55))
    c.key(9, right_foot=(0.95, -1.0, 0, -12), left_foot=(-0.95, -0.3, 0, 12))
    c.key(13, right_foot=(0.95, -1.0, 0, -12), left_foot=(-0.95, -0.3, 0, 12))
    c.key(20, "out", right_foot=(0.8, 0.5, 2.3, 0), left_foot=(-0.8, 1.0, 2.0, 0))
    c.key(24, "in", right_foot=(0.85, -0.7, 1.9, 0), left_foot=(-0.8, 0.5, 1.7, 0))
    c.key(28, "in", right_foot=(1.05, -2.3, 0, -10), left_foot=(-0.95, -0.4, 0, 15))
    c.key(50, right_foot=(1.05, -2.3, 0, -10), left_foot=(-0.95, -0.4, 0, 15), head=(16, 0, 0))
    c.key(21, head=(-6, 0, 0))
    c.key(29, "linear", head=(16, 0, 0))
    for name, f in dict(windup=9, trail_on=22, hit1=27, land=28, trail_off=33, recover=48).items():
        c.mark(name, f)
    c.guard(78, "inout")
    return c


CLIPS = {"idle": idle, "walk": walk, "m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
