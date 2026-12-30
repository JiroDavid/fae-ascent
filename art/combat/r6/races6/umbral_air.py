"""The two blows of a jump of the umbral race. The code moves the root, the clips only pose the body round it.

- air1, Nightwing: one tight turn to the left. The right dagger comes down across as it begins, the left one is swept
  round behind his back and opens the same line again upwards.
- air2, Guillotine: he hangs bent back with both daggers over his head, folds, and drives them down crossed, on one knee.
"""
from umbral_home import HOME, WEAPON, Fangs


def air1():
    c = Fangs("umbral_air1", WEAPON, 37, HOME)
    c.guard(0)
    c.sweep({
        0: {},
        4: dict(yaw=-36, lean=-4, side=-6, x=0.05, y=0.1, z=0.15, arm=-14, lift=44, blade=-110, tilt=60, slide=0.2,
                larm=50, llift=-14, lblade=60, ltilt=6, lslide=0.2),
        7: dict(yaw=-50, lean=-6, side=-8, y=0.2, z=0.2, arm=-20, lift=52, blade=-130, tilt=52, slide=0.3,
                larm=66, llift=-18, lblade=66, ltilt=0, lslide=0.3),
        9: dict(yaw=4, lean=12, side=0, z=-0.2, arm=-14, lift=26, blade=-50, tilt=30, slide=0.6),
        10: dict(yaw=38, lean=18, y=0.15, z=-0.4, arm=-32, lift=4, blade=2, tilt=2, slide=0.7,
                 larm=86, llift=-20, lblade=140, ltilt=-10, lslide=0.4),
        11: dict(yaw=72, arm=-34, lift=-12, blade=50, tilt=-14),
        13: dict(yaw=138, lean=12, side=4, arm=-40, lift=-28, blade=110, tilt=-30, slide=0.6,
                 larm=80, llift=-34, lblade=220, ltilt=-34, lslide=0.4),
        16: dict(yaw=250, lean=8, side=2, z=-0.35, larm=74, llift=-12, lblade=316, ltilt=-14, lslide=0.65),
        17: dict(yaw=286, arm=-70, lift=-30, blade=206, tilt=-30, slide=0.5, larm=74, llift=2, lblade=360, ltilt=4, lslide=0.7),
        18: dict(yaw=318, larm=76, llift=16, lblade=398, ltilt=20),
        20: dict(yaw=358, lean=4, side=-6, y=0.15, z=-0.3, arm=-78, lift=-32, blade=272, tilt=-32, slide=0.5,
                 larm=80, llift=36, lblade=440, ltilt=42, lslide=0.7),
        28: dict(yaw=366, lean=6, side=-7, x=0, y=0.05, z=-0.25, arm=-80, lift=-36, blade=278, tilt=-38, slide=0.4,
                 larm=82, llift=32, lblade=448, ltilt=38, lslide=0.6)})
    c.key(0, ride=0)
    c.key(4, "inout", ride=1, right_foot=(0.55, 0.9, 0.5, 0), left_foot=(-0.55, -0.5, 1.0, 0))
    c.key(10, "inout", right_foot=(0.6, 1.8, 0.8, 0), left_foot=(-0.55, -1.3, 1.4, 0))
    c.key(17, "inout", right_foot=(0.7, -1.4, 1.4, 0), left_foot=(-0.7, 1.7, 0.7, 0))
    c.key(29, right_foot=(0.7, -1.1, 1.2, 0), left_foot=(-0.7, 1.6, 0.6, 0), ride=1)
    c.mark("trail_on", 7)
    c.mark("hit1", 10)
    c.mark("hit2", 17)
    c.mark("trail_off", 21)
    c.mark("recover", 26)
    c.guard(37, "inout", turns=1)
    return c


def air2():
    c = Fangs("umbral_air2", WEAPON, 57, HOME)
    c.start_from(air1(), 24)
    c.sweep({
        0: {},
        6: dict(yaw=2, lean=-14, side=0, x=0, y=0.25, z=0, arm=-24, lift=70, blade=-24, tilt=100, slide=0.4,
                larm=24, llift=70, lblade=24, ltilt=100, lslide=0.4),
        10: dict(yaw=0, lean=-24, y=0.4, z=0.1, arm=-26, lift=96, blade=-24, tilt=128, slide=0.5,
                 larm=26, llift=96, lblade=24, ltilt=128, lslide=0.5),
        15: dict(yaw=0, lean=-30, y=0.45, z=0.15, arm=-28, lift=108, blade=-26, tilt=142, slide=0.55,
                 larm=28, llift=108, lblade=26, ltilt=142, lslide=0.55),
        18: dict(lean=-12, y=0.35, z=0, arm=-24, lift=94, blade=-20, tilt=116, larm=24, llift=94, lblade=20, ltilt=116),
        20: dict(lean=8, y=0.1, z=-0.2, arm=-8, lift=62, blade=-4, tilt=66, slide=0.65, larm=8, llift=68, lblade=4, ltilt=72, lslide=0.65),
        22: dict(lean=34, y=-0.8, z=-0.55, arm=22, lift=8, blade=26, tilt=2, larm=-22, llift=18, lblade=-26, ltilt=10),
        23: dict(yaw=0, lean=42, y=-1.2, z=-0.7, arm=42, lift=-27, blade=56, tilt=-26, slide=0.65,
                 larm=-42, llift=-10, lblade=-56, ltilt=-34, lslide=0.7),
        26: dict(lean=48, y=-1.4, z=-0.75, arm=48, lift=-28, blade=68, tilt=-22, slide=0.6,
                 larm=-48, llift=-10, lblade=-68, ltilt=-30, lslide=0.7),
        40: dict(yaw=0, lean=46, side=0, x=0, y=-1.36, z=-0.75, arm=47, lift=-29, blade=67, tilt=-23, slide=0.6,
                 larm=-47, llift=-11, lblade=-67, ltilt=-31, lslide=0.7)})
    c.key(9, "inout", right_foot=(0.6, 0.6, 0.9, 0), left_foot=(-0.6, 1.7, 1.0, 0), ride=1)
    c.key(15, right_foot=(0.6, 0.9, 1.0, 0), left_foot=(-0.6, 1.9, 1.2, 0), ride=1)
    c.key(20, "inout", right_foot=(0.7, -0.8, 1.0, 0), left_foot=(-0.7, 1.4, 0.8, 0), ride=1)
    c.key(23, "linear", right_foot=(1.0, -2.1, 0, -8), left_foot=(-0.85, 1.55, 0, 10), ride=0)
    c.key(41, right_foot=(1.0, -2.1, 0, -8), left_foot=(-0.85, 1.55, 0, 10), ride=0)
    c.key(15, head=(12, 0, 0))
    c.key(24, head=(-8, 0, 0))
    c.key(40, head=(-12, 0, 0))
    c.mark("windup", 8)
    c.mark("trail_on", 15)
    c.mark("hit1", 23)
    c.mark("land", 23)
    c.mark("trail_off", 27)
    c.mark("recover", 38)
    c.guard(57, "inout")
    return c


CLIPS = {"air1": air1, "air2": air2}
