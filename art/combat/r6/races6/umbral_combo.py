"""The combo of the umbral race: twin daggers, low and side-on.

- one hand cuts, the other is thrown the opposite way, so the shoulders turn a hundred degrees and more behind every blow;
- three or four frames from the coil to the end pose, then it stands;
- the levels change: down across, up, round the ankles, down from above and straight through, both blades at once.

The frames of the blows are those of the kit (src/shared/Data/Kits/umbral.luau), the effects hang on them.
"""
from math import cos, sin, tau

from clip6 import fist
from heavy6 import way
from umbral_home import HOME, WEAPON, Fangs


def idle():
    """Coiled: the weight creeps from the front knee to the back one, the blades feel their way after it."""
    c = Fangs("umbral_idle", WEAPON, 150, HOME, loop=True)
    c.guard(0)
    c.key(38, "inout", hips=(0.1, -0.76, -0.02, -24, 28, 1.5), head=(3, 2, 0),
          right=fist("right", (0.56, -0.44, -0.74), (0.34, 0.76, -0.55), None, 0.12),
          left=fist("left", (-0.6, -0.58, -0.5), (-0.86, 0.04, 0.5), (-0.2, -0.6, -0.6), 0.12))
    c.key(76, "inout", hips=(0.0, -0.64, 0.12, -19, 22, -1), head=(0, -5, 0),
          right=fist("right", (0.6, -0.33, -0.75), (0.44, 0.82, -0.36), None, 0.14),
          left=fist("left", (-0.64, -0.46, -0.58), (-0.88, 0.16, 0.38), (-0.2, -0.6, -0.6), 0.14))
    c.key(114, "inout", hips=(-0.03, -0.75, 0.1, -22, 26, -1), head=(3, 3, 0),
          right=fist("right", (0.58, -0.42, -0.74), (0.38, 0.77, -0.5), None, 0.12),
          left=fist("left", (-0.62, -0.56, -0.52), (-0.87, 0.06, 0.46), (-0.2, -0.6, -0.6), 0.12))
    c.guard(150, "inout")
    return c


def walk():
    """A prowl: the shoulders stay low and level, the blades are carried in front of him and barely move."""
    from moves6 import stride
    n = 32
    c = stride("umbral_walk", n, dict(
        weapon=WEAPON, home=HOME, duty=0.36, front=-1.25, back=1.35, heel=0.6, lift=0.45, wide=0.45, high=-0.4, bounce=0.07,
        sway=0.06, lean=15, nod=1, twist=9, turn=12, roll=1.5, drag=0.9, dip=0, aim=0, rock=0, tip=0, swing=0, grip=0, look=4))
    for f in range(n + 1):
        a = tau * f / n
        swing, sink = cos(a - 0.4), cos(2 * a - 2.9)
        c.key(f, "linear", grip=0,
              right=fist("right", (0.42 - 0.06 * swing, -0.5 - 0.03 * sink + 0.05 * swing, -0.8), way(-24 + 4 * swing, 52 - 3 * sink), None, 0.12),
              left=fist("left", (-0.5 - 0.06 * swing, -0.62 - 0.03 * sink - 0.05 * swing, -0.66), way(48 + 5 * swing, 14 - 3 * sink), (0, -0.7, -0.6), 0.12))
    return c


def m1_1():
    """Slit: from beside the ear down across the throat, the front foot stamps and the left hand is torn back."""
    c = Fangs("umbral_m1_1", WEAPON, 34, HOME)
    c.guard(0)
    c.sweep({
        0: {},
        4: dict(yaw=-34, lean=6, side=-4, y=-0.8, z=0.25, arm=-12, lift=30, blade=-120, tilt=52, slide=0.0,
                larm=32, llift=-6, lblade=20, ltilt=18, lslide=0.2),
        7: dict(yaw=-48, lean=4, y=-0.88, z=0.3, arm=-18, lift=36, blade=-150, tilt=36, slide=0.0,
                larm=44, llift=-4, lblade=10, ltilt=12, lslide=0.3),
        9: dict(yaw=4, lean=18, z=-0.4, arm=-8, lift=20, blade=-62, tilt=28, slide=0.4, larm=66, llift=-20, lblade=60),
        10: dict(yaw=40, lean=24, side=0, y=-1.0, z=-0.8, arm=-30, lift=4, blade=0, tilt=6, slide=0.7),
        11: dict(yaw=62, arm=-30, lift=-10, blade=52, tilt=-14, larm=76, llift=-26, lblade=130, ltilt=0),
        13: dict(yaw=80, lean=26, side=6, y=-1.08, z=-0.95, arm=-8, lift=-24, blade=104, tilt=-24, slide=0.6,
                 larm=84, llift=-12, lblade=170, ltilt=8, lslide=0.4),
        22: dict(yaw=83, lean=28, side=7, x=0, y=-1.16, z=-0.95, arm=-6, lift=-28, blade=110, tilt=-27, slide=0.55,
                 larm=86, llift=-16, lblade=173, ltilt=4, lslide=0.35)})
    c.key(4, right_foot=(0.8, -1.05, 0, -6), left_foot=(-0.95, 0.85, 0, 42))
    c.key(10, "inout", right_foot=(0.7, -2.2, 0, 10))
    c.key(13, "out", left_foot=(-0.8, 0.9, 0, 60))
    c.key(23, right_foot=(0.7, -2.2, 0, 10), left_foot=(-0.8, 0.9, 0, 60))
    c.mark("trail_on", 7)
    c.mark("hit1", 10)
    c.mark("trail_off", 14)
    c.mark("recover", 20)
    c.guard(34, "inout")
    return c


def m1_2():
    """Backfang: the left blade is ripped up out of the low coil, all of him rises with it and the back foot passes."""
    c = Fangs("umbral_m1_2", WEAPON, 38, HOME)
    c.start_from(m1_1(), 18)
    c.sweep({
        0: {},
        7: dict(yaw=90, lean=30, side=4, y=-1.28, z=-0.6, arm=-20, lift=-14, blade=70, tilt=20, slide=0.3,
                larm=70, llift=-50, lblade=172, ltilt=-26, lslide=0.2),
        9: dict(yaw=44, lean=22, y=-1.1, z=-0.8, larm=30, llift=-52, lblade=140, ltilt=-40, lslide=0.3),
        10: dict(yaw=6, larm=14, llift=-32, lblade=60, ltilt=-38),
        11: dict(yaw=-34, lean=16, side=0, y=-0.95, z=-1.35, arm=-50, lift=-26, blade=-60, tilt=0, slide=0.4,
                 larm=30, llift=2, lblade=0, ltilt=4, lslide=0.7),
        12: dict(yaw=-52, larm=46, llift=30, lblade=-4, ltilt=40),
        14: dict(yaw=-78, lean=-4, side=-4, y=-0.72, z=-1.35, arm=-74, lift=-30, blade=-150, tilt=-10, slide=0.5,
                 larm=62, llift=58, lblade=-10, ltilt=78, lslide=0.7),
        24: dict(yaw=-82, lean=-3, side=-5, y=-0.84, z=-1.32, arm=-76, lift=-34, blade=-154, tilt=-14, slide=0.45,
                 larm=64, llift=55, lblade=-10, ltilt=74, lslide=0.62)})
    c.key(5, right_foot=(0.7, -2.2, 0, 10), left_foot=(-0.8, 0.9, 0, 60))
    c.key(11, "inout", left_foot=(-0.7, -2.9, 0, -12), right_foot=(0.75, -0.2, 0, -30))
    c.key(14, "out", right_foot=(0.8, 0.7, 0, -60))
    c.key(25, left_foot=(-0.7, -2.9, 0, -12), right_foot=(0.8, 0.7, 0, -60))
    c.mark("trail_on", 8)
    c.mark("hit1", 11)
    c.mark("trail_off", 15)
    c.mark("recover", 22)
    c.guard(38, "inout")
    return c


def m1_3():
    """Reap: he drops under the guard and goes once round on the front foot, leg out, both blades at the ankles."""
    c = Fangs("umbral_m1_3", WEAPON, 50, HOME)
    c.start_from(m1_2(), 20)
    c.sweep({
        0: {},
        6: dict(yaw=-34, lean=20, side=0, y=-1.1, z=-0.8, arm=0, lift=-16, blade=-46, tilt=0, slide=0.2,
                larm=76, llift=0, lblade=36, ltilt=30, lslide=0.4),
        9: dict(yaw=-28, lean=18, y=-1.08, z=-0.7, arm=14, lift=-22, blade=-14, tilt=-4, slide=0.2,
                larm=88, llift=-14, lblade=70, ltilt=2, lslide=0.4),
        12: dict(yaw=-112, lean=8, y=-0.98, arm=-30, lift=-24, blade=-120, tilt=-8, slide=0.5,
                 larm=80, llift=-24, lblade=0, ltilt=-10, lslide=0.6),
        15: dict(yaw=-256, lean=8, y=-1.15, z=-0.9, arm=-86, lift=-24, blade=-360, tilt=-10, slide=0.7,
                 larm=88, llift=-26, lblade=-160, ltilt=-10),
        18: dict(yaw=-376, lean=10, y=-1.08, arm=-90, blade=-470, larm=70, lblade=-300, llift=-26),
        21: dict(yaw=-412, lean=20, side=0, y=-1.02, z=-0.95, arm=-86, lift=-10, blade=-508, tilt=2, slide=0.6,
                 larm=62, llift=-30, lblade=-350, ltilt=-10, lslide=0.6),
        25: dict(lean=25, side=-6, y=-1.4),
        32: dict(yaw=-416, lean=26, side=-7, x=0, y=-1.56, z=-0.95, arm=-86, lift=-13, blade=-512, tilt=-2, slide=0.55,
                 larm=62, llift=-33, lblade=-354, ltilt=-13, lslide=0.55)})
    c.key(2, left_foot=(-0.7, -2.9, 0, -12), right_foot=(0.8, 0.7, 0, -60))
    c.key(9, left_foot=(-0.7, -1.4, 0, 0), right_foot=(1.0, 0.9, 0, -40), ride=0)
    c.key(12, "inout", ride=1, left_foot=(-0.45, 1.0, 1.2, 0), right_foot=(2.4, -0.5, 1.75, 0))
    c.key(18, ride=1, left_foot=(-0.45, 1.0, 1.2, 0), right_foot=(2.4, -0.5, 1.75, 0))
    c.key(21, "inout", ride=0, left_foot=(-0.8, -2.2, 0, -14), right_foot=(1.0, 1.1, 0, -60))
    c.key(33, left_foot=(-0.8, -2.2, 0, -14), right_foot=(1.0, 1.1, 0, -60))
    c.mark("trail_on", 10)
    c.mark("hit1", 15)
    c.mark("trail_off", 20)
    c.mark("recover", 28)
    c.guard(50, "inout", turns=-1)
    # up before the feet pass, or the legs have no room under him
    c.key(41, "in", hips=(0.03, -0.72, -0.4, -22, -374, -1))
    c.key(50, "out", hips=(*HOME["hips"][:4], HOME["hips"][4] - 360, 0))
    return c


def m1_4():
    """Double fang: springs out of the crouch and drives the left blade down, then the right one goes straight through."""
    c = Fangs("umbral_m1_4", WEAPON, 56, HOME)
    c.start_from(m1_3(), 26)
    c.sweep({
        0: {},
        5: dict(yaw=-18, lean=-10, side=0, y=-0.35, z=-0.8, arm=-60, lift=-20, blade=-60, tilt=10, slide=0.3,
                larm=20, llift=88, lblade=0, ltilt=108, lslide=0.5),
        7: dict(yaw=-20, lean=-12, y=-0.1, larm=20, llift=98, ltilt=112, lslide=0.6),
        9: dict(yaw=-44, lean=20, y=-0.6, z=-1.1, larm=40, llift=50, ltilt=20, lslide=0.7),
        10: dict(yaw=-58, lean=36, y=-1.05, z=-1.4, arm=-80, lift=6, blade=-150, tilt=20, slide=0.4,
                 larm=54, llift=4, lblade=2, ltilt=-30, lslide=0.7),
        12: dict(yaw=-66, lean=42, y=-1.3, larm=62, llift=-9, ltilt=-29, lslide=0.65),
        15: dict(yaw=-72, lean=34, y=-1.3, z=-1.2, arm=-80, lift=10, blade=-60, tilt=16, slide=0.2, larm=66, llift=-9, ltilt=-25),
        18: dict(yaw=-84, lean=10, y=-1.05, z=-0.7, arm=-88, lift=6, blade=-6, tilt=2, slide=0.3,
                 larm=72, llift=-8, lblade=0, ltilt=0, lslide=0.4),
        20: dict(yaw=-88, lean=8, y=-1.05, z=-0.65, arm=-88, lift=6, blade=0, tilt=0, slide=0.35),
        21: dict(yaw=-50, lean=14, z=-1.1, arm=-80, slide=-0.1, larm=90, lblade=60),
        22: dict(yaw=20, arm=-62, slide=0.2, larm=84, lblade=120),
        23: dict(yaw=62, lean=24, side=4, x=0.35, y=-1.15, z=-2.0, arm=-66, lift=7, blade=0, tilt=0, slide=0.7,
                 larm=80, llift=-6, lblade=160, ltilt=6, lslide=0.5),
        25: dict(yaw=78, lean=27, side=8, x=0.4, y=-1.2, z=-2.15, arm=-83, larm=88, lblade=174),
        38: dict(yaw=78, lean=29, side=9, x=0.4, y=-1.3, z=-2.1, arm=-83, lift=4, blade=0, tilt=-3, slide=0.62,
                 larm=88, llift=-11, lblade=176, ltilt=1, lslide=0.45)})
    c.key(2, left_foot=(-0.8, -2.2, 0, -14), right_foot=(1.0, 1.1, 0, -60))
    c.key(10, "inout", left_foot=(-0.75, -2.5, 0, -10), right_foot=(0.85, 0.5, 0, -45))
    c.key(18, left_foot=(-0.75, -2.0, 0, -10), right_foot=(0.9, 0.9, 0, -60))
    c.key(23, "inout", right_foot=(0.65, -3.5, 0, 6), left_foot=(-0.7, 0.0, 0, 50))
    c.key(27, "out", left_foot=(-0.7, 0.3, 0, 60))
    c.key(39, right_foot=(0.65, -3.5, 0, 6), left_foot=(-0.7, 0.3, 0, 60))
    c.mark("trail_on", 7)
    c.mark("hit1", 10)
    c.mark("hit2", 23)
    c.mark("trail_off", 27)
    c.mark("recover", 36)
    c.guard(56, "inout")
    return c


def m1_5():
    """Vanishing cross: hops out of reach, waits behind crossed blades, then is through the enemy with both arms open."""
    c = Fangs("umbral_m1_5", WEAPON, 74, HOME)
    c.start_from(m1_4(), 32)
    c.sweep({
        0: {},
        4: dict(larm=30, llift=-16, lblade=30, ltilt=-6, lslide=0.4),
        8: dict(yaw=8, lean=0, side=0, x=0, y=-0.62, z=0.4, arm=40, lift=-12, blade=66, tilt=32, slide=0.55,
                larm=-56, llift=14, lblade=-58, ltilt=34, lslide=0.25),
        18: dict(yaw=2, lean=8, y=-1.2, z=0.85, arm=44, lift=-16, blade=74, tilt=28, slide=0.55,
                 larm=-58, llift=12, lblade=-66, ltilt=30, lslide=0.25),
        21: dict(yaw=0, lean=26, y=-1.25, z=-0.6, arm=46, lift=-14, blade=70, tilt=16, larm=-62, llift=4, lblade=-66, ltilt=16, lslide=0.3),
        23: dict(z=-1.7, arm=26, lift=-8, blade=34, tilt=8, slide=0.6, larm=-26, llift=8, lblade=-34, ltilt=10),
        24: dict(yaw=0, lean=38, y=-1.2, z=-2.1, arm=-4, lift=0, blade=0, tilt=0, slide=0.7,
                 larm=4, llift=5, lblade=0, ltilt=2, lslide=0.7),
        25: dict(arm=-40, blade=-50, larm=40, lblade=50),
        28: dict(yaw=0, lean=54, y=-1.45, z=-2.35, arm=-114, lift=24, blade=-146, tilt=22, slide=0.6,
                 larm=114, llift=24, lblade=146, ltilt=22, lslide=0.6),
        48: dict(yaw=0, lean=57, side=0, x=0, y=-1.55, z=-2.35, arm=-118, lift=18, blade=-151, tilt=16, slide=0.5,
                 larm=118, llift=18, lblade=151, ltilt=16, lslide=0.5)})
    c.key(1, right_foot=(0.65, -3.5, 0, 6), left_foot=(-0.7, 0.3, 0, 60))
    c.key(8, "inout", right_foot=(0.8, -0.6, 0, -6), left_foot=(-0.9, 1.2, 0, 30))
    c.key(18, right_foot=(0.8, -0.6, 0, -6), left_foot=(-0.9, 1.2, 0, 30))
    c.key(24, "inout", right_foot=(0.8, -3.6, 0, 0), left_foot=(-0.8, 0.0, 0, 20))
    c.key(28, "out", left_foot=(-0.8, 0.2, 0, 25))
    c.key(50, right_foot=(0.8, -3.6, 0, 0), left_foot=(-0.8, 0.2, 0, 25))
    c.mark("windup", 10)
    c.mark("trail_on", 20)
    c.mark("hit1", 24)
    c.mark("trail_off", 29)
    c.mark("recover", 46)
    c.key(18, head=(6, 0, 0))
    c.key(28, head=(14, 0, 0))
    c.key(48, head=(12, 0, 0))
    c.guard(74, "inout")
    return c


CLIPS = {"idle": idle, "walk": walk, "m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
