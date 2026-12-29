"""The rapier combo (zephyrin): touch, cut across, under the guard, two for one, and the arabesque.

A thrust goes along the blade: the point is on its target while the arm is still drawn back, the arm is straight before the
front foot lands, and the free arm is thrown back against it.
"""
from math import sin, cos, tau

from clip6 import fist
from heavy6 import way
from zephyrin_home import Fencer, HOME, REST, FEET, EDGE, stand


def marks(c, **at):
    for name, f in at.items():
        c.mark(name, f)


def idle():
    """She breathes on springing knees and the point feels for an opening."""
    c = Fencer("zephyrin_idle", 150, loop=True)
    c.guard(0)
    c.key(38, "inout", **stand(y=-0.64, z=0.05, lean=3, lift=-23, tilt=15, blade=6, lu=38, la=170), head=(2, 2, 0))
    c.key(76, "inout", **stand(y=-0.46, z=0.2, lean=0, yaw=49, lift=-18, tilt=10, blade=1, lu=45, la=165), head=(-1, -2, 0))
    c.key(112, "inout", **stand(y=-0.62, z=0.22, lean=2, yaw=54, lift=-22, tilt=16, blade=-1, lu=39, la=169), head=(2, 0, 0))
    c.guard(150, "inout")
    return c


def walk():
    """Light on her feet, half side on, the point carried up in front and the free arm out behind for balance."""
    from moves6 import stride
    n = 32
    c = stride("zephyrin_walk", n, dict(
        weapon="rapier", home=HOME, duty=0.36, front=-1.2, back=1.3, heel=0.6, lift=0.5, wide=0.34, high=-0.2, bounce=0.1, sway=0.05,
        lean=6, nod=1, twist=8, turn=26, roll=1.5, drag=0.9, dip=0, aim=0, rock=0, tip=0, swing=0, grip=0.6, look=3))
    for f in range(n + 1):
        a = tau * f / n
        sink, rock = cos(2 * (a - 0.36 * tau / 2) - 0.9), sin(a - 0.5)
        c.key(f, "linear", grip=0,
              right=fist("right", way(-24 + 3 * rock, -34 - 2.5 * sink), way(4 + 3 * rock, 34 - 3 * sink), EDGE, -0.15),
              left=fist("left", way(122 + 9 * cos(a), -28 - 3 * sink), way(122, -28), None, -0.05))
    return c


def m1_1():
    """First Touch: the arm shoots out, the body flies after it into the lunge."""
    c = Fencer("zephyrin_m1_1", 34)
    c.guard(0)
    c.sweep({
        0: REST,
        4: dict(yaw=36, lean=-5, y=-0.66, z=0.42, arm=-46, lift=-34, blade=1, tilt=7, slide=-0.35, la=150, lu=48),
        6: dict(yaw=34, lean=-6, y=-0.7, z=0.46, arm=-44, lift=-36, blade=0, tilt=6, slide=-0.35, la=148, lu=50, ls=-0.1),
        7: dict(yaw=40, lean=-2, z=0.25, lift=-26, slide=0.0),
        9: dict(yaw=76, lean=17, side=0, y=-0.7, z=-1.4, arm=-76, lift=5, blade=0, tilt=-1, slide=0.45, la=178, lu=22, ls=0),
        12: dict(yaw=80, lean=21, y=-0.8, z=-1.62, arm=-80, lift=4, tilt=-1, slide=0.42, la=182, lu=8, ls=0.1),
        19: dict(yaw=81, lean=23, y=-0.88, z=-1.64, arm=-81, lift=1, tilt=-3, slide=0.34, la=183, lu=2, ls=0.05),
        27: dict(yaw=64, lean=6, y=-0.72, z=-0.35, arm=-66, lift=-12, tilt=8, slide=0),
        34: REST}, {0: EDGE, 34: EDGE})
    c.key(4, right_foot=FEET["right_foot"], left_foot=FEET["left_foot"])
    c.key(10, "inout", right_foot=(0.3, -3.5, 0, 0))
    c.key(6, left_foot=FEET["left_foot"])
    c.key(12, "out", left_foot=(-0.36, 0.6, 0, 78))
    c.key(20, right_foot=(0.3, -3.5, 0, 0), left_foot=(-0.36, 0.6, 0, 78))
    c.guard(34, "inout")
    marks(c, trail_on=6, hit1=9, trail_off=12, recover=18)
    return c


def m1_2():
    """Crosswind: out of the lunge the blade is torn from low on her left up to high on her right, the back foot passes."""
    c = Fencer("zephyrin_m1_2", 40)
    c.follow(m1_1(), 16)
    c.sweep({
        5: dict(yaw=96, lean=16, side=4, y=-0.8, z=-1.45, arm=-30, lift=-22, blade=78, tilt=-16, slide=0.35, la=196, lu=8, ls=0),
        8: dict(yaw=94, lean=14, y=-0.62, z=-1.45, arm=-18, lift=-24, blade=100, tilt=-18, slide=0.35),
        10: dict(yaw=50, lean=11, side=0, y=-0.58, z=-1.5, arm=-22, lift=-10, blade=46, tilt=-8, slide=0.5, la=170),
        11: dict(yaw=26, arm=-24, lift=2, blade=2, tilt=5, slide=0.6),
        12: dict(yaw=2, arm=-34, lift=14, blade=-46, tilt=20, la=140),
        15: dict(yaw=-26, lean=5, side=-7, y=-0.62, z=-1.4, arm=-62, lift=34, blade=-104, tilt=38, slide=0.45, la=112, lu=-8, ls=0.15),
        23: dict(yaw=-30, lean=5, side=-8, y=-0.74, z=-1.4, arm=-66, lift=30, blade=-112, tilt=33, slide=0.38, la=108, lu=-14, ls=0.1),
        32: dict(yaw=22, lean=2, side=0, y=-0.55, z=-0.4, arm=-50, lift=0, blade=-36, tilt=30, slide=0, la=146, lu=16),
        40: REST}, {40: EDGE})
    c.key(3, left_foot=(-0.36, 0.6, 0, 78))
    c.key(5, right_foot=(0.3, -3.5, 0, 0))
    c.key(12, "inout", left_foot=(-0.55, -2.7, 0, -8), right_foot=(0.5, -0.5, 0, -30))
    c.key(16, "out", right_foot=(0.55, 0.35, 0, -58))
    c.key(25, left_foot=(-0.55, -2.7, 0, -8), right_foot=(0.55, 0.35, 0, -58))
    c.guard(40, "inout")
    marks(c, trail_on=7, hit1=11, trail_off=15, recover=22)
    return c


def m1_3():
    """Passata: she drops under the guard onto her free hand, one leg shot out behind, and the point climbs."""
    c = Fencer("zephyrin_m1_3", 45)
    c.follow(m1_2(), 19)
    c.sweep({
        5: dict(yaw=2, lean=6, side=-3, y=-0.75, z=-0.9, arm=-52, lift=-20, blade=-42, tilt=20, slide=0, la=130, lu=0, ls=0),
        9: dict(yaw=22, lean=12, side=0, y=-0.95, z=-0.4, arm=-40, lift=-44, blade=-1, tilt=12, slide=-0.35, la=125, lu=-10),
        11: dict(yaw=22, lean=15, y=-1.0, z=-0.4, arm=-40, lift=-46, blade=0, tilt=12, slide=-0.35, la=125, lu=-18),
        12: dict(yaw=29, lean=18, z=-0.55, lift=-36, tilt=12, slide=-0.1, lu=-36),
        14: dict(yaw=66, lean=30, y=-1.05, z=-1.6, side=12, arm=-67, lift=15, blade=0, tilt=15, slide=0.5, la=125, lu=-74, ls=0.5),
        17: dict(yaw=70, lean=33, y=-1.18, z=-1.8, side=20, arm=-71, lift=16, tilt=16, slide=0.48, la=110, lu=-86, ls=0.65),
        27: dict(yaw=70, lean=35, y=-1.24, z=-1.8, side=23, arm=-71, lift=14, tilt=14, slide=0.38, la=110, lu=-86, ls=0.6),
        36: dict(yaw=60, lean=14, side=0, y=-0.9, z=-0.6, arm=-64, lift=-8, tilt=12, slide=0, la=150, lu=-10),
        45: REST}, {45: EDGE})
    c.key(3, left_foot=(-0.55, -2.7, 0, -8), right_foot=(0.55, 0.35, 0, -58))
    c.key(9, "inout", left_foot=(-0.5, -0.9, 0, 30))
    c.key(15, "inout", right_foot=(0.4, -3.5, 0, 0))
    c.key(10, left_foot=(-0.5, -0.9, 0, 30))
    c.key(16, "out", left_foot=(-0.4, 0.95, 0, 60))
    c.key(28, right_foot=(0.4, -3.5, 0, 0), left_foot=(-0.4, 0.95, 0, 60))
    c.key(14, head=(14, 0, 0))
    c.key(28, head=(14, 0, 0))
    c.guard(45, "inout")
    marks(c, trail_on=10, hit1=14, trail_off=17, recover=27)
    return c


def m1_4():
    """Two for One: a dip over the guard from above, a beat back, and the real one, as deep as she can lunge."""
    c = Fencer("zephyrin_m1_4", 50)
    c.follow(m1_3(), 24)
    c.sweep({
        6: dict(yaw=38, lean=0, side=0, y=-0.6, z=-0.5, arm=-42, lift=24, blade=0, tilt=-10, slide=-0.3, la=150, lu=0, ls=0),
        9: dict(yaw=32, lean=-6, y=-0.45, z=-0.2, arm=-36, lift=34, blade=0, tilt=-15, slide=-0.35, la=146, lu=20),
        10: dict(yaw=37, lean=-4, z=-0.35, slide=-0.1),
        12: dict(yaw=72, lean=12, y=-0.55, z=-1.1, arm=-73, lift=26, tilt=-16, slide=0.5, la=175, lu=20, ls=0.1),
        13: dict(yaw=74, lean=13, z=-1.15, arm=-75, lift=25, tilt=-16, slide=0.48),
        17: dict(yaw=34, lean=-4, y=-0.8, z=0.1, arm=-42, lift=-26, tilt=4, slide=-0.35, la=148, lu=46, ls=-0.1),
        19: dict(yaw=32, lean=-6, y=-0.85, z=0.15, arm=-41, lift=-30, tilt=4, slide=-0.35, la=146, lu=50),
        20: dict(yaw=40, lean=-1, z=-0.1, lift=-22, slide=0.0),
        22: dict(yaw=80, lean=24, y=-0.7, z=-1.9, arm=-80, lift=5, blade=0, tilt=-1, slide=0.5, la=180, lu=14, ls=0.1),
        25: dict(yaw=84, lean=28, y=-0.78, z=-2.1, arm=-84, lift=4, tilt=-1, la=184, lu=2, ls=0.15),
        34: dict(yaw=85, lean=30, y=-0.86, z=-2.12, arm=-85, lift=1, tilt=-3, slide=0.38, la=184, lu=-4, ls=0.1),
        42: dict(yaw=66, lean=8, y=-0.8, z=-0.5, arm=-68, lift=-12, tilt=8, slide=0, la=172, lu=20),
        50: REST}, {50: EDGE})
    c.key(1, right_foot=(0.4, -3.5, 0, 0), left_foot=(-0.4, 0.95, 0, 60))
    c.key(8, "inout", right_foot=(0.35, -1.4, 0, 0), left_foot=(-0.36, 0.9, 0, 72))
    c.key(9, right_foot=(0.35, -1.4, 0, 0))
    c.key(13, "inout", right_foot=(0.35, -2.5, 0, 0))
    c.key(14, left_foot=(-0.36, 0.9, 0, 72), right_foot=(0.35, -2.5, 0, 0))
    c.key(18, "inout", right_foot=(0.35, -1.6, 0, 0))
    c.key(23, "inout", right_foot=(0.3, -4.0, 0, 0))
    c.key(19, left_foot=(-0.36, 0.9, 0, 72))
    c.key(25, "out", left_foot=(-0.36, 0.25, 0, 80))
    c.key(35, right_foot=(0.3, -4.0, 0, 0), left_foot=(-0.36, 0.25, 0, 80))
    c.guard(50, "inout")
    marks(c, trail_on=9, hit1=12, hit2=22, trail_off=25, recover=34)
    return c


def m1_5():
    """Arabesque: up on one foot and once round, then she tips into one long line from the back toe to the point."""
    c = Fencer("zephyrin_m1_5", 75)
    c.follow(m1_4(), 31)
    t = 360
    end = {**REST, "yaw": REST["yaw"] + t, "blade": REST["blade"] + t, "la": REST["la"] + t}
    c.sweep({
        4: dict(yaw=104, lean=8, y=-0.7, z=-1.2, arm=-60, lift=20, blade=70, tilt=40, slide=0.2, la=220, lu=0, ls=0),
        9: dict(yaw=220, lean=0, y=-0.1, z=-0.7, arm=-20, lift=52, blade=214, tilt=66, slide=0.2, la=330, lu=-16, ls=0),
        16: dict(yaw=372, lean=-4, y=-0.1, z=-0.3, arm=-24, lift=34, blade=350, tilt=40, slide=-0.1, la=486, lu=10),
        20: dict(yaw=388, lean=-8, y=-0.45, z=0.2, arm=-36, lift=-26, blade=t, tilt=6, slide=-0.35, la=506, lu=44),
        25: dict(yaw=385, lean=-11, y=-0.6, z=0.35, arm=-33, lift=-32, blade=t, tilt=5, slide=-0.35, la=504, lu=52, ls=-0.1),
        26: dict(yaw=390, lean=-8, z=0.15, lift=-28, slide=-0.15),
        27: dict(yaw=402, lean=2, z=-0.45, lift=-18, slide=0.1),
        29: dict(yaw=80 + t, lean=30, y=-0.3, z=-1.95, arm=-81, lift=5, blade=t, tilt=1, slide=0.5, la=176 + t, lu=20, ls=0.1),
        33: dict(yaw=84 + t, lean=38, y=-0.24, z=-2.3, arm=-85, lift=6, tilt=1, la=180 + t, lu=18, ls=0.15),
        51: dict(yaw=84 + t, lean=41, y=-0.34, z=-2.3, arm=-85, lift=3, tilt=-2, slide=0.4, la=180 + t, lu=12, ls=0.1),
        63: dict(yaw=66 + t, lean=10, y=-0.7, z=-0.8, arm=-68, lift=-10, tilt=8, slide=0, la=172 + t, lu=26, ls=0),
        75: end}, {75: EDGE})
    c.key(1, right_foot=(0.3, -4.0, 0, 0), left_foot=(-0.36, 0.25, 0, 80))
    c.key(7, "inout", right_foot=(0.1, -1.0, 0, 0), left_foot=(-0.3, -0.3, 0.5, 30))
    c.key(15, right_foot=(0.1, -0.9, 0, 0), left_foot=(-0.3, -0.2, 0.7, 0))
    c.key(20, "inout", left_foot=(-0.36, 1.3, 0, 72))
    c.key(24, right_foot=(0.3, -0.9, 0, 0), left_foot=(-0.36, 1.3, 0, 72))
    c.key(28, "inout", right_foot=(0.2, -2.7, 0, 0))
    c.key(33, "out", left_foot=(-0.3, 0.35, 2.7, 30))
    c.key(52, right_foot=(0.2, -2.7, 0, 0), left_foot=(-0.3, 0.35, 2.5, 30))
    c.guard(75, "inout", turns=1)
    marks(c, windup=19, trail_on=25, hit1=29, trail_off=33, recover=51)
    return c


CLIPS = {"idle": idle, "walk": walk, "m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
