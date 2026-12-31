"""Cindren's heavy greatsword: the five abilities, in the stance and standard of night_greatsword.py (night 2026-12-31).

    cd art/combat/r6
    /mnt/e/tools/fae-py/bin/python3 -B flow_gate.py check --module races6/night_greatsword_skills.py
    /mnt/e/tools/fae-py/bin/python3 -B races6/night_greatsword_export.py

One picture each, none of them in the combo: a one arm reap from a split lunge (Q), a run with the tip ploughing the floor
and a flick to the sky (E), curled round the upright blade and then thrown wide open (R), a leap and the sword driven
in point first (C), a corkscrew into the air, the sun held up and dragged down (X).

Lengths and hit frames are fixed: the kit has to agree with the old clips of Data/Clips/cindren.
"""
import night_greatsword as G
from flow6 import Flow

HOME = G.STANCE


def begin(name, length, feel="heavy"):
    c = Flow(name, "greatsword", length, HOME, feel=feel)
    c.guard(0)
    c.key(0, grip=1, grip_at=0.65)
    return c


def feet(c, rows):
    for f, right, left, *ride in rows:
        more = {"ride": ride[0]} if ride else {}
        c.key(f, right_foot=right, left_foot=left, **more)


def q():
    """Ember Cleave: the blade dragged out behind him, a long low lunge, one arm flings it flat across everything."""
    c = begin("q", 61)
    c.hands(3, False, over=3)
    c.sweep({
        0: {},
        8: dict(yaw=-76, lean=14, side=-6, x=0.2, y=-1.15, z=0.35, arm=-4, lift=-30, blade=-158, tilt=4, slide=0.4, inn=0,
                larm=-30, llift=4, lslide=0.4),
        12: dict(yaw=-88, lean=16, y=-1.3, z=0.45, arm=-8, blade=-176, tilt=-6, larm=-40),
        18: dict(yaw=10, lean=32, side=2, x=0, y=-1.55, z=-1.2, arm=-30, lift=-10, blade=-40, tilt=-8, slide=0.7,
                 larm=118, llift=-8),
        24: dict(yaw=78, lean=28, side=10, y=-1.5, z=-1.15, arm=34, lift=-4, blade=100, tilt=0, larm=150, llift=-16),
        36: dict(yaw=88, lean=26, side=10, y=-1.5, z=-1.1, arm=42, lift=-2, blade=118, tilt=6, slide=0.65, larm=156,
                 llift=-22),
        48: dict(yaw=20, lean=10, side=2, y=-0.9, z=-0.4, arm=24, lift=10, blade=150, tilt=56, slide=0.4, larm=60,
                 llift=-30, lslide=0.2)}, blows=(18,))
    c.key(48, grip=0)
    c.key(59, "inout", grip=1)
    c.key(56, grip=0)
    c.key(12, head=(4, 0, 0))
    c.key(22, "out", head=(8, 0, 0))
    for name, f in dict(windup=9, trail_on=12, step=13, trail_off=26, recover=36).items():
        c.mark(name, f)
    c.guard(61, "inout")
    c.step("left_foot", 3, 9, (-0.8, -0.7, 0, 10), 0.25)
    c.step("right_foot", 10, 17, (0.85, -2.5, 0, 12), 0.6)
    c.step("left_foot", 17, 23, (-1.05, 1.1, 0, 55), 0.1)
    c.travel(10, 20, 4.0)
    return c


def e():
    """Furnace Road: he runs with the point carving the floor behind him, plants, and flicks the whole road into the sky."""
    c = begin("e", 114)
    c.hands(3, False, over=3)
    run = dict(arm=-62, lift=-38, slide=0.45, inn=0, larm=20, llift=-20, lslide=0.3)
    c.sweep({
        0: {},
        10: dict(run, yaw=-34, lean=30, side=-4, x=0.1, y=-1.05, z=-0.3, blade=-168, tilt=-20),
        18: dict(run, yaw=-18, lean=34, y=-0.85, z=-0.4, blade=-174, tilt=-17, larm=-10, llift=-8),
        27: dict(run, yaw=-44, lean=32, y=-1.1, blade=-164, tilt=-20, larm=40, llift=-28),
        36: dict(run, yaw=-60, lean=30, y=-1.3, z=-0.45, arm=-66, blade=-150, tilt=-20, larm=-20, llift=-4),
        40: dict(yaw=-42, lean=26, y=-1.4, z=-0.7, arm=-60, lift=-44, blade=-118, tilt=-22, slide=0.6),
        44: dict(yaw=2, lean=18, side=0, x=0, y=-1.15, z=-1.75, arm=-16, lift=-20, blade=-4, tilt=-8, slide=0.7, inn=4,
                 larm=50, llift=-20),
        50: dict(yaw=16, lean=-8, y=-0.35, z=-1.35, arm=-4, lift=52, blade=8, tilt=70, larm=108, llift=-14),
        56: dict(yaw=22, lean=-18, y=0.05, z=-0.8, arm=-2, lift=88, blade=12, tilt=100, slide=0.65, larm=124, llift=-24),
        70: dict(yaw=22, lean=-15, y=-0.15, z=-0.8, arm=-2, lift=86, blade=10, tilt=104, slide=0.6, larm=126, llift=-30),
        82: dict(yaw=2, lean=-4, y=-0.55, z=-0.55, arm=6, lift=48, blade=-24, tilt=132, slide=0.45, larm=84, llift=-34),
        96: dict(yaw=-16, lean=8, y=-0.75, z=-0.2, arm=20, lift=14, blade=-78, tilt=112, slide=0.3, larm=36, llift=-30)},
        blows=(44,))
    c.key(105, grip=0)
    c.key(112, "inout", grip=1)
    c.key(18, head=(-14, 0, 0))
    c.key(38, head=(-8, 0, 0))
    c.key(56, "out", head=(-16, 0, 0))
    for name, f in dict(windup=17, scrape=35, trail_on=36, step=37, trail_off=54, recover=66).items():
        c.mark(name, f)
    c.guard(114, "inout")
    c.step("left_foot", 3, 11, (-0.75, -1.5, 0, 6), 0.7)
    c.step("right_foot", 11, 20, (0.8, -1.5, 0, -8), 0.8)
    c.step("left_foot", 20, 29, (-0.75, -1.5, 0, 6), 0.8)
    c.step("right_foot", 29, 37, (1.05, 0.9, 0, -40), 0.6)
    c.step("left_foot", 37, 43, (-0.85, -1.8, 0, 0), 0.5)
    c.travel(5, 47, 8.0)
    return c


def r():
    """Phoenix Breath: curled small round the upright blade, then thrown wide open and lifted off the floor."""
    c = begin("r", 113)
    c.sweep({
        0: {},
        14: dict(yaw=-4, lean=24, side=0, x=0, y=-1.3, z=0.0, arm=2, lift=-22, blade=-6, tilt=88, slide=0.1, inn=34,
                 larm=-34, llift=-20, lslide=0.2),
        28: dict(yaw=-6, lean=36, y=-1.6, z=0.1, lift=-28, tilt=94, inn=36, larm=-36, llift=-24),
        36: dict(yaw=-6, lean=38, y=-1.7, z=0.1, lift=-30, blade=-10, tilt=96, larm=-38, llift=-26),
        39: dict(yaw=-2, lean=16, y=-0.8, arm=-40, lift=-6, blade=-48, tilt=62, slide=0.4, inn=6, larm=50, llift=-6),
        42: dict(yaw=0, lean=-18, y=0.7, z=0.0, arm=-86, lift=6, blade=-90, tilt=8, slide=0.7, inn=0, larm=86, llift=10,
                 lslide=0.6),
        54: dict(yaw=0, lean=-28, y=1.9, z=0.15, arm=-96, lift=34, blade=-100, tilt=38, larm=96, llift=38),
        68: dict(yaw=0, lean=-20, y=1.2, z=0.1, arm=-92, lift=24, blade=-98, tilt=30, slide=0.6, larm=92, llift=26),
        77: dict(yaw=-4, lean=12, y=-1.35, z=0.0, arm=-62, lift=-24, blade=-112, tilt=-8, slide=0.4, larm=62, llift=-24,
                 lslide=0.3),
        90: dict(yaw=-14, lean=10, y=-1.15, arm=-40, lift=-10, blade=-120, tilt=20, larm=30, llift=-35, lslide=0.2)},
        blows=(42,))
    c.hands(4, False, over=4)
    c.key(104, grip=0)
    c.key(111, "inout", grip=1)
    feet(c, [(3, HOME["right_foot"], HOME["left_foot"], 0),
             (13, (0.7, 0.35, 0, -12), (-0.7, -0.5, 0, 8), 0),
             (37, (0.7, 0.35, 0, -12), (-0.7, -0.5, 0, 8), 0),
             (42, (0.65, 0.3, 0.45, -10), (-0.65, -0.3, 0.6, 5), 0),
             (54, (0.55, 0.9, 1.6, 0), (-0.55, 0.2, 2.3, 0), 0),
             (68, (0.8, 0.6, 0.9, -15), (-0.8, -0.5, 1.3, 0), 0),
             (76, (1.2, 0.7, 0, -30), (-1.05, -0.85, 0, 6), 0),
             (96, (1.2, 0.7, 0, -30), (-1.05, -0.85, 0, 6), 0)])
    c.key(14, head=(12, 0, 0))
    c.key(34, head=(24, 0, 0))
    c.key(45, "out", head=(-26, 0, 0))
    c.key(66, head=(-18, 0, 0))
    c.key(82, head=(8, 0, 0))
    for name, f in dict(windup=20, trail_on=36, trail_off=54, recover=66, land=77).items():
        c.mark(name, f)
    c.guard(113, "inout")
    return c


def cinder():
    """Cinderfall: up with the sword turned point down over his head, and the whole of him drives it into the ground."""
    c = begin("c", 116)
    c.hands(3, False, over=3)
    c.key(12, grip=0)
    c.key(20, "inout", grip=1, grip_at=0.25)
    c.key(43, "linear", grip=1, grip_at=0.25)
    c.key(48, "inout", grip=0)
    c.key(90, grip=0)
    c.key(102, "inout", grip=1, grip_at=0.65)
    c.sweep({
        0: {},
        12: dict(yaw=-36, lean=30, side=-6, x=0.1, y=-1.55, z=0.2, arm=-2, lift=-20, blade=-74, tilt=6, slide=0.3, inn=8),
        18: dict(yaw=-22, lean=6, side=0, x=0, y=0.2, z=-0.1, arm=0, lift=20, blade=-58, tilt=-6, inn=24),
        26: dict(yaw=-10, lean=-6, y=3.9, z=0.1, arm=4, lift=76, blade=-14, tilt=-34, slide=0.35, inn=41),
        36: dict(yaw=2, lean=-20, y=5.6, z=0.2, arm=4, lift=106, blade=0, tilt=-42, slide=0.35, inn=47),
        42: dict(yaw=4, lean=-24, y=5.5, z=0.2, lift=112, tilt=-42, larm=10, llift=80),
        45: dict(yaw=2, lean=6, y=3.0, z=-0.4, lift=76, tilt=-66, inn=42),
        48: dict(yaw=12, lean=16, y=-0.9, z=-0.6, arm=-30, lift=36, blade=-46, tilt=-56, slide=0.55, inn=22, larm=112, llift=20, lslide=0.4),
        54: dict(yaw=18, lean=24, y=-1.35, z=-0.7, arm=-38, lift=22, blade=-52, tilt=-50, inn=24, larm=128, llift=-4),
        74: dict(yaw=16, lean=23, y=-1.3, z=-0.7, arm=-38, lift=24, blade=-52, tilt=-51, inn=25, larm=134, llift=-16),
        90: dict(yaw=-16, lean=10, y=-0.75, z=-0.4, arm=14, lift=16, blade=-20, tilt=8, slide=0.3, inn=12, larm=50, llift=-30, lslide=0.2),
        102: dict(yaw=-24, lean=2, y=-0.55, z=-0.1, arm=24, lift=10, blade=-100, tilt=46, slide=0.1, inn=4)}, blows=(48,))
    feet(c, [(3, HOME["right_foot"], HOME["left_foot"], 0),
             (10, (1.05, 0.7, 0, -30), (-0.85, -0.85, 0, 6), 0),
             (16, (1.05, 0.7, 0, -30), (-0.85, -0.85, 0, 6), 0),
             (20, (0.75, 0.5, 0, -10), (-0.7, -0.5, 0, 0), 1),
             (32, (0.7, 1.3, 1.1, 0), (-0.7, 0.9, 1.4, 0), 1),
             (42, (0.7, 1.4, 1.2, 0), (-0.7, 1.0, 1.5, 0), 1),
             (45, (0.85, 0.7, 0.4, 0), (-0.8, -0.7, 0.5, 0), 1),
             (47, (1.0, 1.6, 0, -15), (-0.95, -1.3, 0, 5), 0),
             (78, (1.0, 1.6, 0, -15), (-0.95, -1.3, 0, 5), 0)])
    c.key(14, head=(6, 0, 0))
    c.key(34, head=(20, 0, 0))
    c.key(50, "out", head=(16, 0, 0))
    c.key(76, head=(12, 0, 0))
    for name, f in dict(windup=9, leap=16, apex=39, trail_on=42, trail_off=52, recover=72).items():
        c.mark(name, f)
    c.guard(116, "inout")
    return c


def x():
    """Falling Sun: two turns screw him up into the air, the sword holds the sun up there, then he hauls it down."""
    c = begin("x", 218)
    c.hands(8, False)
    c.spin(18, 56, turns=2, arm=-72, lift=2)
    c.sweep({
        0: {},
        12: dict(yaw=-70, lean=22, side=-8, x=0.15, y=-1.45, z=0.3, arm=-14, lift=-30, blade=-158, tilt=-4, slide=0.4, inn=0,
                 larm=-40, llift=0, lslide=0.4),
        18: dict(yaw=-78, lean=20, y=-1.5, z=0.3, arm=-72, lift=-4, blade=-154, tilt=-4, larm=60, llift=-10),
        34: dict(yaw=-50, lean=4, side=0, x=0, y=0.3, z=0.0, blade=-122, tilt=2, larm=95, llift=4),
        56: dict(yaw=-24, lean=0, y=2.4, arm=-70, lift=8, blade=-94, tilt=10, larm=80, llift=10),
        62: dict(yaw=-16, lean=-6, y=3.0, arm=-30, lift=52, blade=-60, tilt=52, slide=0.6, larm=50, llift=-20),
        67: dict(yaw=-8, lean=-14, y=3.6, arm=-4, lift=92, blade=-10, tilt=92, slide=0.7, larm=34, llift=-46, lslide=0.3),
        88: dict(yaw=-4, lean=-17, y=4.1, z=0.1, lift=94, blade=0, tilt=94, larm=82, llift=-4),
        108: dict(yaw=-12, lean=-20, y=4.4, lift=98, tilt=98, larm=104, llift=24),
        122: dict(yaw=-62, lean=-26, side=-8, y=4.5, z=0.3, arm=16, lift=112, blade=-44, tilt=150, slide=0.3, inn=36),
        130: dict(yaw=-72, lean=-22, y=4.2, z=0.3, arm=22, lift=108, blade=-62, tilt=150, inn=40),
        134: dict(yaw=-30, lean=6, side=-4, y=2.4, z=-0.4, arm=10, lift=84, blade=-24, tilt=110, slide=0.45, inn=42),
        138: dict(yaw=34, lean=38, side=4, y=-1.35, z=-1.3, arm=14, lift=2, blade=80, tilt=-7, slide=0.6, inn=26),
        145: dict(yaw=62, lean=46, side=8, y=-1.6, z=-1.35, arm=18, lift=-10, blade=114, tilt=-16, inn=28),
        172: dict(yaw=68, lean=43, side=8, y=-1.55, z=-1.3, arm=22, lift=-10, blade=122, tilt=-15, slide=0.5, inn=30),
        192: dict(yaw=10, lean=16, side=0, y=-0.95, z=-0.6, arm=30, lift=4, blade=70, tilt=50, slide=0.3, inn=0),
        206: dict(yaw=-24, lean=-2, y=-0.55, z=-0.1, arm=20, lift=8, blade=-80, tilt=62, slide=0.1)}, blows=(67, 138))
    c.key(60, grip=0)
    c.key(108, "linear", grip=0)
    c.key(118, "inout", grip=1, grip_at=0.35)
    c.key(178, grip_at=0.35)
    c.key(176, "linear", grip=1)
    c.key(182, "inout", grip=0)
    c.key(200, grip=0)
    c.key(210, "inout", grip=1)
    feet(c, [(3, HOME["right_foot"], HOME["left_foot"]),
             (11, (1.15, 0.9, 0, -45), (-0.9, -0.9, 0, 0)),
             (67, (0.55, 0.2, 2.6, 0), (-0.55, -0.4, 3.7, 0), 1),
             (90, (0.6, 0.5, 3.2, 0), (-0.6, -0.4, 4.4, 0), 1),
             (108, (0.6, 0.6, 3.4, 0), (-0.6, -0.4, 4.6, 0), 1),
             (124, (0.7, 1.5, 4.6, 0), (-0.7, 0.9, 5.0, 0), 1),
             (131, (0.7, 1.4, 4.2, 0), (-0.7, 0.8, 4.6, 0), 1),
             (137, (1.2, 1.3, 0, -20), (-1.0, -2.3, 0, 5), 0),
             (178, (1.2, 1.3, 0, -20), (-1.0, -2.3, 0, 5), 0)])
    c.key(14, head=(8, 0, 0))
    c.key(67, head=(-28, 0, 0))
    c.key(108, head=(-24, 0, 0))
    c.key(140, "out", head=(14, 0, 0))
    c.key(172, head=(10, 0, 0))
    for name, f in dict(windup=16, trail_on=28, fall=112, trail_off=146, recover=172).items():
        c.mark(name, f)
    c.guard(218, "inout")
    return c


CLIPS = {"q": q, "e": e, "r": r, "c": cinder, "x": x}
