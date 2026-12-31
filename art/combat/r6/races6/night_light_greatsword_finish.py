"""Cindren's light greatsword (one hand, free left arm) against a boss that is down: docs/combat/FINISH_GUIDE.md.

    break ("Courtesy Cut"): skip in, the point drawn back past the hip while the free hand sights him, a one armed lunge
    with the whole body side on, the free hand seizes the collar and hauls him face to face, palms him away, then the blade
    leaves in a full level wheel that cuts across him.
    kill ("Last Courtesy"): the same lunge and grab, then he turns his back on the boss with the blade still in it, waits
    without looking, finishes the turn so the blade comes out in a wheel, and rests it on his shoulder while it falls.

Seen from the attacker's root (-z ahead, x his right, floor at y -3)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), HERE]
from clip6 import fist
from heavy6 import way
from pair6 import Cut
import draw6 as D

WEAPON = "light_greatsword"
# fist to point of the mesh HW_light_greatsword (art/weapons/night_great.json)
TIP = 6.1
D.WEAPONS[WEAPON] = [((.34, 1.25, 5.2), (0, 0, -3.5), D.STEEL), ((.42, 1.8, .34), (0, 0, -.75), D.GOLD),
                     ((.28, .28, 1.4), (0, 0, .15), D.DARK), ((.42, .42, .34), (0, 0, .98), D.GOLD)]

# the ready stance of docs/combat/motion/greatsword.md (light): tip trailing low, out to the right and ahead, left arm
# free. Taken over by night_light_greatsword.py as soon as that has one
STANCE = {
    "hips": (0.05, -0.4, 0.05, -6, -22, 0), "head": (0, 0, 0),
    "right": fist("right", (0.35, -0.85, -0.35), way(-52, -15), (0, -1, 0), 0.2),
    "left": fist("left", (-0.55, -0.8, -0.2), way(0, -80)),
    "right_foot": (0.9, 0.55, 0, -28), "left_foot": (-0.75, -0.8, 0, 6),
    "grip": 0, "grip_at": 0.65}
try:
    from night_light_greatsword import STANCE
except ImportError:
    pass

# up: how far the point climbs into the boss. rise: how high the fist is then. drag: how far this size is hauled about.
# high: how far above level the free hand reaches for its hold
SIZES = {
    "person": dict(up=10, rise=0.1, drag=1.0, high=14),
    "big": dict(up=26, rise=0.3, drag=0.65, high=34),
    "giant": dict(up=42, rise=0.45, drag=0.3, high=52),
}


def feet(c, frame, right, left, ease=None):
    c.key(frame, ease, right_foot=right, left_foot=left)


# the long one armed lunge: right foot far ahead, the left one turned out behind
LUNGE = ((0.45, -2.3, 0, 4), (-0.7, 0.95, 0, 68))
# the root stays where the game put it: he walks up his own blade to it, less far the more of it comes to him
def near(s):
    return -2.6 - 3.2 * (1 - s["drag"])


# upright in front of it, chest to chest: feet about the hips at near()
def close(s):
    z = near(s)
    return (0.95, z - 0.75, 0, -8), (-0.8, z + 0.9, 0, 34)


def opening(c, s, k):
    """Up to the blow, both versions: the skip, the stamp, the sight along the free arm, the lunge."""
    up, rise = s["up"], s["rise"]
    plant, coil, go = k - 20, k - 7, k - 3
    rows = {
        0: {},
        6: dict(yaw=-36, lean=12, x=0.05, y=-0.5, z=-0.1, arm=-60, lift=-32, blade=-96, tilt=-6, slide=0.1,
                larm=56, llift=-24, lslide=0.2),
        plant: dict(yaw=-52, lean=10, side=0, x=0.15, y=-0.95, z=0.2, arm=-70, lift=-30, blade=-38, tilt=up - 4,
                    slide=0.0, inn=0, larm=56, llift=s["high"] - 10, lslide=0.5),
        # the hilt goes back past the hip, the point stays on him, the free hand marks the place
        coil - 6: dict(yaw=-72, lean=4, x=0.25, y=-1.0, z=0.7, arm=-78, lift=-24, blade=-4, tilt=up, slide=-0.15,
                       larm=74, llift=s["high"], lslide=0.65),
        coil: dict(yaw=-80, lean=1, x=0.28, y=-1.08, z=0.9, arm=-80, lift=-20, blade=1, tilt=up + 1, slide=-0.3,
                   larm=80, llift=s["high"] + 2, lslide=0.7),
        go: dict(yaw=2, lean=12, x=0.1, y=-1.15, z=-0.6, arm=-30, lift=-16, blade=0, tilt=up, slide=0.3,
                 larm=80, llift=-6, lslide=0.4),
        # one line from the left hand behind him to the point inside the boss
        k: dict(yaw=68, lean=12, side=-4, x=0.2, y=-1.05 + rise, z=-1.55, arm=-68, lift=-4 + up * 0.8, blade=0, tilt=up,
                slide=0.7, larm=104, llift=4, lslide=0.55),
    }
    feet(c, 0, STANCE["right_foot"], STANCE["left_foot"])
    feet(c, 7, (0.95, -0.2, 0.7, -20), (-0.8, 0.5, 0.6, 20), "out")
    feet(c, c.beats["meet"] - 1, (1.0, -0.7, 0.45, -30), (-0.8, 0.6, 0.3, 30))
    feet(c, plant, (0.95, -0.95, 0, -12), (-0.8, 0.95, 0, 58), "in")
    feet(c, go - 3, (0.95, -0.95, 0, -12), (-0.8, 0.95, 0, 58))
    feet(c, go, (0.6, -1.7, 0.6, 0), (-0.75, 0.95, 0, 64), "out")
    feet(c, k, *LUNGE, "in")
    c.event(2, "dash")
    c.event(plant, "plant")
    c.event(k, "contact")
    return rows


def seize(c, s, k, rows):
    """The blade has him; the free hand takes the collar and hauls him down it, face to face."""
    up, rise, d, z = s["up"], s["rise"], s["drag"], near(s)
    rows.update({
        k + 7: dict(yaw=72, lean=15, side=-4, x=0.2, y=-1.15 + rise, z=-1.7, arm=-72, lift=-6 + up * 0.8, blade=0,
                    tilt=up, slide=0.7, larm=108, llift=8, lslide=0.6),
        # the free hand comes from behind him, over, and onto the collar
        k + 13: dict(yaw=24, lean=14, x=0.05, y=-1.0 + rise, z=(z - 1.7) / 2, arm=-60, lift=-24 + up * 0.6, blade=-1,
                     tilt=up, slide=0.4, larm=34, llift=s["high"] + 14, lslide=0.7),
        # and hauls: the hilt comes back to his own ribs, the boss with it
        k + 22: dict(yaw=-18, lean=-3, side=2, x=-0.55, y=-0.62 + rise, z=z, arm=-58,
                     lift=-42 + up * 0.7, blade=-2, tilt=up - 2, slide=0.15, larm=30, llift=s["high"], lslide=0.45),
        k + 30: dict(yaw=-22, lean=-5, y=-0.6 + rise, z=z + 0.05, arm=-62, lift=-43 + up * 0.7,
                     tilt=up - 3, larm=34, llift=s["high"] - 2, lslide=0.35),
    })


def camera(c, *more):
    """Low and from the side of the free hand, unlike a two handed kit: side on to the lunge, so hand, shoulders, blade
    and wound are one line and nothing hides the grab. One cut at the blow. It closes in for the face to face."""
    b = c.beats
    c.lens(0, (-10.0, -0.9, 1.4), (0, 0.0, -4.0))
    c.lens(b["contact"] - 1, (-9.4, -1.3, -1.0), (0, -0.2, -4.4))
    c.lens(b["contact"], (-9.0, -1.5, -3.0), (0, -0.1, -4.8), cut=True)
    for f, at, look in more:
        c.lens(f, at, look)
    c.lens(b["length"], (-9.6, -0.6, 2.2), (0, -0.4, -3.8))


def breaking(size):
    s = SIZES[size]
    up, rise, d = s["up"], s["rise"], s["drag"]
    c = Cut("light_greatsword", "break", size, WEAPON, STANCE, TIP,
            dict(meet=12, contact=38, hold=88, cut=102, free=122, length=150))
    b = c.beats
    k, out, cut, n = b["contact"], b["hold"], b["cut"], b["length"]
    c.guard(0)
    rows = opening(c, s, k)
    seize(c, s, k, rows)
    rows.update({
        # the palm on his chest, the elbow drawn in
        k + 40: dict(yaw=-34, lean=2, x=-0.5, y=-0.85 + rise, z=near(s) + 0.2, arm=-64, lift=-36 + up * 0.7, blade=-1,
                     tilt=up, slide=0.0, larm=46, llift=s["high"] - 8, lslide=0.0),
        # and shoves: he slides off along the blade
        out - 4: dict(yaw=-52, lean=9, x=-0.2, y=-1.0 + rise, z=near(s) + 0.9, arm=-30, lift=-22 + up * 0.8, blade=0,
                      tilt=up + 2, slide=0.45, larm=54, llift=s["high"] - 4, lslide=0.7),
        out: dict(yaw=-58, lean=9, y=-1.05 + rise, z=near(s) + 1.1, arm=-40, lift=-22 + up * 0.8, blade=0, tilt=up + 2,
                  slide=0.3, larm=52, llift=s["high"] - 14, lslide=0.7),
        # the wheel: out to the right, round behind him and level through the front
        out + 4: dict(yaw=-16, lean=6, side=0, x=0, y=-1.05, z=(near(s) - 0.8) / 2, arm=-92, lift=-6, blade=74, tilt=4,
                      slide=0.6, larm=80, llift=-10, lslide=0.4),
        out + 8: dict(yaw=108, lean=4, y=-0.85, z=-0.7, arm=-88, lift=0, blade=188, tilt=4, slide=0.65,
                      larm=60, llift=-4, lslide=0.2),
        cut - 3: dict(yaw=250, lean=7, y=-0.8, z=-1.0, arm=-80, lift=2 + up * 0.3, blade=292, tilt=6 + up * 0.5,
                      slide=0.7, larm=80, llift=-10, lslide=0.3),
        cut: dict(yaw=348, lean=14, side=-3, y=-1.0, z=-1.35, arm=-18, lift=4 + up * 0.6, blade=366,
                  tilt=6 + up * 0.7, slide=0.7, larm=106, llift=-8, lslide=0.5),
        # it runs on to the ground on his left and pulls the shoulder after it
        cut + 8: dict(yaw=396, lean=24, side=4, x=-0.15, y=-1.4, z=-1.3, arm=-4, lift=-26, blade=430, tilt=-9,
                      slide=0.6, larm=122, llift=10, lslide=0.6),
        b["free"]: dict(yaw=392, lean=20, side=3, x=-0.12, y=-1.34, z=-1.25, arm=-8, lift=-25, blade=434, tilt=-10,
                        slide=0.55, larm=114, llift=0, lslide=0.5),
        # he draws it up and round, back to the low guard
        n - 16: dict(yaw=346, lean=8, side=0, x=0, y=-0.7, z=-0.4, arm=-24, lift=-42, blade=346, tilt=-16,
                     slide=0.3, larm=70, llift=-58, lslide=0.2),
    })
    c.sweep(rows, edges={k: (0, -1, 0), k + 30: (0, -1, 0)}, blows=(k,))
    feet(c, k + 9, *LUNGE)
    # he steps up into it as he takes hold
    feet(c, k + 12, (0.9, (near(s) - 3.0) / 2, 0.6, -6), (-0.7, (near(s) + 3.5) / 2, 0.5, 64), "out")
    feet(c, k + 16, (0.95, near(s) - 0.75, 0, -8), (-0.75, (near(s) + 1.2) / 2, 0.7, 45))
    feet(c, k + 22, *close(s), "in")
    feet(c, out - 6, *close(s))
    # off the floor for the turn, down wide at the cut
    feet(c, out + 2, (1.0, near(s) - 0.5, 0.5, -8), (-0.9, -1.0, 0.7, 40))
    feet(c, out + 8, (0.3, -1.0, 0.6, 100), (-0.5, -1.4, 0.7, 100), "out")
    feet(c, cut - 4, (-0.2, -0.5, 0.6, 200), (0.3, -1.5, 0, 150))
    feet(c, cut, (0.95, 0.35, 0, -40), (-0.7, -2.0, 0, 6), "in")
    feet(c, b["free"], (0.95, 0.35, 0, -40), (-0.7, -2.0, 0, 6))
    feet(c, n - 14, (0.9, 0.7, 0.35, -30), (-0.75, -1.3, 0, 6))
    feet(c, n - 4, STANCE["right_foot"], STANCE["left_foot"], "inout")
    c.guard(n, "inout", turns=1)

    c.depth = [(k, 3.0), (k + 7, 3.5), (k + 13, 3.7), (k + 22, 3.8), (k + 30, 3.9), (k + 40, 3.8), (out - 4, 3.0),
               (out, 2.8)]
    c.held(k, lean=0)
    c.held(k + 3, lean=8, head=-18, chest=10)
    c.held(k + 9, lean=6, head=-6, chest=6)
    c.held(k + 13, lean=8, head=10, chest=8)
    # hauled in: it comes over the hand, nose to nose
    c.held(k + 22, lean=16 * d, head=-12, chest=12)
    c.held(k + 30, lean=18 * d, roll=3 * d, head=8, chest=10)
    c.held(k + 40, lean=15 * d, head=22, chest=14)
    c.held(out - 4, lean=-14 * d, head=30, chest=16)
    c.held(out, lean=-16 * d, head=28, chest=14)
    # shoved off, it sways upright, the wheel takes it across the chest and turns it, and it goes over backwards
    c.freed(out + 6, at=(0, 0.2 * d, 0.9 * d), lean=-8 * d, head=18, chest=10)
    c.freed(cut - 2, at=(0, 0.25 * d, 1.1 * d), lean=4 * d, head=-10, chest=2)
    c.freed(cut + 4, at=(-0.6 * d, 0.8 * d, 2.4 * d), lean=-30 * d, roll=14 * d, yaw=-30 * d, head=36, chest=20,
            home=0.5)
    c.freed(cut + 14, at=(-0.8 * d, 0, 3.2 * d), lean=10 * d, roll=9 * d, yaw=-16 * d, head=-26, chest=-16, home=1)
    c.freed(cut + 28, at=(0, 0.3 * d, 3.2 * d), lean=-12 * d, roll=-5 * d, head=14, chest=8, home=1)
    c.freed(n, at=(0, 0, 1.8 * d), lean=-30 * d, head=-10, home=1)
    camera(c, (k + 24, (-9.0, 0.3, near(s) - 1.2), (0, -0.2, near(s) - 1.6)), (out - 2, (-9.2, -0.3, near(s) - 0.8), (0, 0.0, near(s) - 1.6)),
           (cut, (-10.2, -0.3, -0.6), (0, -0.1, -4.2)))
    for f, what in ((k + 13, "seize"), (k + 24, "sear"), (out - 4, "shove"), (out, "rip"), (out + 4, "wheel"),
                    (cut + 14, "stagger")):
        c.event(f, what)
    c.events.sort()
    return c


def killing(size):
    s = SIZES[size]
    up, rise, d = s["up"], s["rise"], s["drag"]
    c = Cut("light_greatsword", "kill", size, WEAPON, STANCE, TIP,
            dict(meet=12, contact=40, hold=128, cut=144, free=164, length=192))
    b = c.beats
    k, out, cut, n = b["contact"], b["hold"], b["cut"], b["length"]
    c.guard(0)
    rows = opening(c, s, k)
    seize(c, s, k, rows)
    rows.update({
        k + 38: dict(yaw=-34, lean=2, x=-0.5, y=-0.85 + rise, z=near(s) + 0.2, arm=-62, lift=-36 + up * 0.7, blade=-1,
                     tilt=up, slide=0.0, larm=46, llift=s["high"] - 8, lslide=0.0),
        # palmed away to the length of the arm
        k + 44: dict(yaw=-40, lean=7, x=-0.2, y=-1.0 + rise, z=near(s) + 1.0, arm=-26, lift=-22 + up * 0.8, blade=0,
                     tilt=up, slide=0.45, larm=44, llift=s["high"] - 6, lslide=0.7),
        # and he turns his back on it, the blade staying where it is: side on first,
        k + 52: dict(yaw=60, lean=0, x=0.0, y=-0.75 + rise, z=near(s) + 1.0, arm=-78, lift=-14 + up * 0.8, blade=0, tilt=up,
                     slide=0.55, larm=62, llift=-46, lslide=0.2),
        # then away from it, the arm reaching back
        k + 62: dict(yaw=148, lean=4, side=0, x=1.9, y=-0.7 + rise, z=near(s) + 0.9, arm=-174, lift=-20 + up * 0.8, blade=0,
                     tilt=up - 1, slide=0.6, larm=30, llift=-72, lslide=0.1),
        # he stands, and does not look
        k + 70: dict(yaw=160, lean=5, x=2.05, y=-0.62 + rise, z=near(s) + 0.95, arm=-188, lift=-22 + up * 0.8, tilt=up - 2,
                     larm=26, llift=-78),
        out - 8: dict(yaw=164, lean=2, y=-0.55 + rise, z=near(s) + 1.0, arm=-192, lift=-23 + up * 0.8, tilt=up - 2),
        # the weight drops, and the turn goes on
        out: dict(yaw=152, lean=12, x=1.8, y=-1.05 + rise, z=near(s) + 1.0, arm=-176, lift=-22 + up * 0.8, blade=0,
                  tilt=up, slide=0.55, larm=40, llift=-40, lslide=0.3),
        out + 4: dict(yaw=190, lean=8, x=1.0, y=-1.05, z=(near(s) - 0.4) / 2, arm=-118, lift=-6, blade=70, tilt=6, slide=0.65,
                      larm=72, llift=-10, lslide=0.4),
        out + 9: dict(yaw=262, lean=4, x=0.2, y=-0.6, z=-0.7, arm=-90, lift=4, blade=186, tilt=8, slide=0.7,
                      larm=66, llift=4, lslide=0.3),
        cut - 3: dict(yaw=318, lean=6, x=0, y=-0.75, z=-1.0, arm=-74, lift=6 + up * 0.3, blade=292, tilt=8 + up * 0.5,
                      slide=0.7, larm=80, llift=-6, lslide=0.3),
        cut: dict(yaw=364, lean=14, side=-4, y=-1.05, z=-1.35, arm=-20, lift=6 + up * 0.6, blade=368,
                  tilt=8 + up * 0.7, slide=0.7, larm=110, llift=-4, lslide=0.6),
        cut + 7: dict(yaw=404, lean=2, side=2, y=-0.8, z=-1.1, arm=6, lift=34, blade=452, tilt=46, slide=0.55,
                      larm=118, llift=8, lslide=0.6),
        # his back to it again, the blade laid on his shoulder
        b["free"]: dict(yaw=520, lean=-4, side=0, x=0.1, y=-0.4, z=-0.5, arm=-34, lift=-30, blade=682, tilt=44,
                        slide=0.0, inn=0, larm=26, llift=-74, lslide=0.1),
        n - 16: dict(yaw=522, lean=-3, y=-0.42, z=-0.45, arm=-36, lift=-31, blade=685, tilt=42, slide=0.0,
                     larm=28, llift=-74, lslide=0.1),
    })
    c.sweep(rows, edges={k: (0, -1, 0), k + 30: (0, -1, 0)}, blows=(k,))
    feet(c, k + 9, *LUNGE)
    feet(c, k + 12, (0.9, (near(s) - 3.0) / 2, 0.6, -6), (-0.7, (near(s) + 3.5) / 2, 0.5, 64), "out")
    feet(c, k + 16, (0.95, near(s) - 0.75, 0, -8), (-0.75, (near(s) + 1.2) / 2, 0.7, 45))
    feet(c, k + 22, *close(s), "in")
    feet(c, k + 44, *close(s))
    # two steps round
    z = near(s) + 0.95
    feet(c, k + 51, (0.95, z - 1.0, 0, 40), (0.2, z + 0.5, 0.6, 90))
    feet(c, k + 57, (1.2, z - 0.6, 0.6, 110), (1.4, z + 0.8, 0, 150))
    feet(c, k + 64, (0.95, z - 0.2, 0, 160), (2.6, z + 0.6, 0, 172), "in")
    feet(c, out, (0.95, z - 0.2, 0, 160), (2.6, z + 0.6, 0, 172))
    feet(c, out + 9, (0.3, -0.5, 0.6, 250), (-0.4, -1.3, 0, 250))
    feet(c, cut - 4, (-0.3, 0.1, 0.5, 320), (0.0, -1.8, 0, 340))
    feet(c, cut, (0.95, 0.35, 0, 320), (-0.7, -2.0, 0, 366), "in")
    feet(c, cut + 8, (0.95, 0.35, 0, 320), (-0.7, -2.0, 0, 366))
    feet(c, cut + 15, (0.2, -1.5, 0.45, 450), (-0.6, -1.0, 0, 500))
    feet(c, b["free"], (-0.55, -0.9, 0, 520), (0.9, -0.2, 0, 545), "in")
    feet(c, n - 16, (-0.55, -0.9, 0, 520), (0.9, -0.2, 0, 545))
    feet(c, n - 9, (0.7, 0.2, 0.55, 420), (0.1, -0.9, 0, 455))
    feet(c, n - 3, (0.9, 0.55, 0, 332), (-0.75, -0.8, 0, 366), "inout")
    c.guard(n, "inout", turns=1)
    c.key(n, right_foot=(0.9, 0.55, 0, STANCE["right_foot"][3] + 360),
          left_foot=(-0.75, -0.8, 0, STANCE["left_foot"][3] + 360))
    # without looking: the head stays with the shoulders while his back is turned
    for f, gaze in ((k + 46, 1), (k + 60, 0), (out - 2, 0), (cut - 2, 1), (cut + 10, 1), (b["free"], 0),
                    (n - 14, 0), (n, 1)):
        c.key(f, "inout", gaze=gaze)

    c.depth = [(k, 3.0), (k + 7, 3.5), (k + 13, 3.7), (k + 22, 3.8), (k + 30, 3.9), (k + 38, 3.8), (k + 44, 3.1),
               (k + 62, 3.3), (k + 70, 3.6), (out - 8, 3.8), (out, 3.2)]
    c.held(k, lean=0)
    c.held(k + 3, lean=8, head=-18, chest=10)
    c.held(k + 9, lean=6, head=-6, chest=6)
    c.held(k + 13, lean=8, head=10, chest=8)
    c.held(k + 22, lean=16 * d, head=-12, chest=12)
    c.held(k + 30, lean=18 * d, roll=3 * d, head=8, chest=10)
    c.held(k + 38, lean=15 * d, head=22, chest=14)
    c.held(k + 44, lean=-12 * d, head=30, chest=16)
    # left on the blade: it sags over it, lifts its head once to the back of him, and drops it
    c.held(k + 56, lean=4 * d, head=8, chest=6)
    c.held(k + 70, lean=13 * d, roll=5 * d, head=-26, chest=-10)
    c.held(out - 14, lean=8 * d, roll=3 * d, head=18, chest=6)
    c.held(out - 4, lean=15 * d, roll=4 * d, head=-30, chest=-14)
    c.held(out, lean=12 * d, head=-24, chest=-10)
    c.freed(out + 6, at=(0, 0.1, 0.3 * d), lean=4 * d, head=-6, chest=4)
    c.freed(cut - 2, at=(0, 0.2, 0.5 * d), lean=-4 * d, head=16, chest=10)
    c.freed(cut + 3, at=(-0.3 * d, 0.6 * d, 1.1 * d), lean=-20 * d, roll=10 * d, yaw=-22 * d, head=36, chest=18)
    # nothing of it moves but the head
    c.freed(cut + 14, at=(-0.3 * d, 0.45 * d, 1.1 * d), lean=-8 * d, yaw=-12 * d, head=-8, chest=-2)
    # the knees take it, one bounce, and it stays slumped: from there its own death carries on
    c.freed(cut + 30, at=(0, -0.5 - 1.6 * (1 - d), 0.6), lean=24, head=-28, chest=-16, home=1)
    c.freed(cut + 35, at=(0, -0.2 - 1.6 * (1 - d), 0.6), lean=17, head=-14, chest=-10, home=1)
    c.freed(n, at=(0, -0.3 - 1.4 * (1 - d), 0.4), lean=12, head=-28, chest=-14, home=1)
    camera(c, (k + 24, (-9.0, 0.3, near(s) - 1.2), (0, -0.2, near(s) - 1.6)), (k + 66, (-7.4, -0.2, 1.2), (0, -0.1, -3.8)),
           (out - 4, (-6.2, -1.3, 2.0), (0, 0.0, -3.6)), (cut, (-10.4, -0.3, -0.4), (0, -0.1, -4.0)),
           (cut + 26, (-8.6, -1.5, 2.0), (0, -0.3, -3.6)))
    for f, what in ((k + 13, "seize"), (k + 24, "sear"), (k + 40, "shove"), (k + 66, "hush"), (out, "rip"),
                    (out + 4, "wheel"), (cut + 30, "fall")):
        c.event(f, what)
    c.events.sort()
    return c


VERSIONS = {"break": breaking, "kill": killing}
