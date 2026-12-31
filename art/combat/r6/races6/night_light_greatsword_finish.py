"""Cindren's light greatsword (one hand, free left arm) against a boss that is down: docs/combat/FINISH_GUIDE.md.

    break ("Courtesy Cut") and kill ("Last Courtesy"): the point is wound high behind the right ear and held there, a deep one
    armed lunge in one line from shoulder to point, a lean and a wrench of the wrist while it is in, torn out with a step
    back that drags the boss onto its hands, then the blade goes overhead and cleaves down through its head and shoulder.
    A beaten boss stops, loses its knees and falls flat away from the blow while he stays low and rises slowly.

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

# up: how far the point climbs into the boss. rise: how high the fist is then. d: how far this size is hauled about.
# deep: studs of blade in it while it is held. bow: degrees it drops forward onto its hands. sink, pull: studs down and
# towards him then. eye: how high the lens looks
SIZES = {
    "person": dict(up=8, rise=0.1, d=1.0, deep=3.6, bow=34, sink=0.6, pull=-0.9, eye=0.0, far=1.0, side=1.0),
    "big": dict(up=24, rise=0.25, d=0.65, deep=3.4, bow=30, sink=1.6, pull=-1.6, eye=0.5, far=1.04, side=1.0),
    "giant": dict(up=40, rise=0.4, d=0.35, deep=3.2, bow=8, sink=3.6, pull=-4.0, eye=2.0, far=1.18, side=0.0),
}


def K(yaw, lean, y, z, arm, lift, blade, tilt, larm=135, llift=-62, side=0, x=0.0, slide=0.0, lslide=-0.2):
    """One row. yaw, lean: the chest. arm, lift: the sword arm seen by the chest (-90 his right). blade, tilt: where the
    point goes in the world (0 ahead, +90 left, tilt 90 up). larm, llift: the free arm. Both slides stay near 0 so that
    neither arm ever leaves its shoulder."""
    return dict(yaw=yaw, lean=lean, side=side, x=x, y=y, z=z, arm=arm, lift=lift, slide=slide, inn=0, blade=blade,
                tilt=tilt, larm=larm, llift=llift, lslide=lslide)


def feet(c, frame, right, left, ease=None):
    c.key(frame, ease, right_foot=right, left_foot=left)


def scene(version, size, beats):
    s = SIZES[size]
    up, rise, d, deep = s["up"], s["rise"], s["d"], s["deep"]
    kill = version == "kill"
    c = Cut("light_greatsword", version, size, WEAPON, STANCE, TIP, beats)
    b = c.beats
    k, out, cut, n = b["contact"], b["hold"], b["cut"], b["length"]
    high = cut - 6
    c.guard(0)
    line = -4 + up * 0.8
    rows = {
        0: {},
        # the coil: hand high behind the right ear, blade over the head, the chest turned away, still creeping back
        12: K(-58, 4, -0.95, 0.15, -78, 34, -4, 16, 48, -52),
        k - 14: K(-68, 2, -0.86, 0.4, -86, 44, -6, 20, 44, -54),
        k - 6: K(-72, 1, -0.93, 0.5, -88, 47, -6, 21, 42, -55),
        # and out in four frames: one line from the shoulder to the point, the free arm swept back along the body
        k: K(46, 30, -1.03, -1.5, -46, line, 0, up, 132, -60),
        k + 5: K(52, 32, -1.08, -1.9, -52, line, 0, up, 140, -62),
        # held: the weight goes in
        k + 16: K(50, 29, -1.0, -1.75, -50, line, 0, up, 160, -66),
        k + 30: K(56, 38, -1.08, -2.15, -56, line - 2, 0, up - 2, 166, -66),
        # the wrist wrenches over and the hips drop
        k + 37: K(34, 32, -1.08, -1.85, -34, line - 4, 0, up - 3, 150, -64),
        out - 4: K(30, 34, -1.08, -1.9, -30, line - 5, 0, up - 3, 146, -64),
        out: K(34, 33, -1.08, -1.9, -34, line - 4, 0, up - 3, 146, -64),
        # torn out: the chest whips round, a low step back
        out + 4: K(-12, 20, -1.13, -1.0, -50, -4, 8, up, 96, -58),
        out + 8: K(-48, 14, -1.03, -0.4, -66, -6, 14, 8, 60, -54),
    }
    if kill:
        rows[out + 16] = K(-52, 12, -0.93, -0.35, -72, 2, 12, 18, 54, -52)
    rows.update({
        # up where it is seen, then down through head and shoulder to the floor on the far side
        high: K(-40, -4, -0.7, -0.35, -52, 68, 4, 126, 70, -40),
        cut - 3: K(-24, 0, -0.75, -0.7, -40, 62, -4, 84, 84, -44),
        cut: K(24, 26, -0.93, -1.9, -36, 4, 10, 4, 128, -56),
        cut + 3: K(52, 38, -1.23, -2.0, -50, -36, 6, -8, 150, -62),
        cut + 11: K(55, 40, -1.28, -2.0, -54, -38, 3, -9, 154, -63),
    })
    if kill:
        rows.update({
            # he stays down with it while the boss falls, then draws himself up
            b["free"]: K(52, 36, -1.2, -1.95, -54, -38, 4, -9, 148, -63),
            n - 6: K(-8, 2, -0.55, -0.4, -40, -52, -40, -20, 70, -68),
        })
    else:
        rows.update({
            b["free"]: K(48, 32, -1.08, -1.8, -50, -36, 6, -8, 140, -62),
            n - 8: K(-8, 4, -0.6, -0.4, -40, -50, -40, -18, 74, -66),
        })
    # it fights him: he shoves, loses a little, shoves again
    for f, yaw, lean, y, z in ((k + 45, 42, 37, -0.98, -2.05), (k + 52, 28, 33, -1.14, -1.8)):
        if f < out - 6:
            rows[f] = K(yaw, lean, y, z, -yaw, line - 4, 0, up - 3, 150, -64)
    c.sweep(rows, edges={k: (0, -1, 0), k + 30: (0, -1, 0), k + 38: (1, 0, 0), out: (1, 0, 0),
                         cut: (-0.5, -1, 0)}, blows=(k,))

    lunge = ((0.6, -3.35, 0, 2), (-0.85, 0.1, 0, 66))
    coil = ((0.95, -0.55, 0, -44), (-0.8, 0.75, 0, 40))
    feet(c, 0, STANCE["right_foot"], STANCE["left_foot"])
    feet(c, 7, (0.95, -0.2, 0.6, -30), (-0.8, 0.6, 0.5, 30), "out")
    feet(c, b["meet"] + 2, *coil, "in")
    feet(c, k - 5, *coil)
    feet(c, k - 2, (0.7, -2.6, 0.55, -6), (-0.85, 0.3, 0, 62), "out")
    feet(c, k, *lunge, "in")
    feet(c, out, *lunge)
    back = ((0.85, -2.1, 0, -10), (-0.9, 0.7, 0, 52))
    feet(c, out + 4, (0.8, -2.6, 0.45, -8), (-0.9, 0.5, 0, 56))
    feet(c, out + 8, *back, "in")
    deepstep = ((0.7, -3.5, 0, 6), (-0.9, 0.1, 0, 64))
    feet(c, cut - 5, *back)
    feet(c, cut - 2, (0.8, -3.0, 0.55, 0), (-0.9, 0.3, 0, 58), "out")
    feet(c, cut, *deepstep, "in")
    feet(c, b["free"], *deepstep)
    feet(c, b["free"] + 5, (0.9, -2.3, 0.6, -4), (-0.85, 0.2, 0, 56))
    feet(c, n - 14, (0.8, -1.2, 0.4, -16), (-0.8, -0.1, 0.25, 30))
    feet(c, n - 4, STANCE["right_foot"], STANCE["left_foot"], "inout")
    c.guard(n, "inout")

    c.event(2, "dash")
    c.event(b["meet"] + 2, "plant")
    c.event(k, "contact")
    c.event(k + 18, "lg_lean")
    c.event(k + 37, "lg_wrench")
    c.event(out, "rip")
    c.event(cut, "lg_cleave")

    c.depth = [(k, deep - 0.3), (k + 5, deep), (k + 16, deep - 0.1), (k + 30, deep + 0.35), (k + 37, deep + 0.1),
               (out, deep)]
    # head and chest snap back at the blow, and it answers every push and the wrench
    c.held(k, lean=0)
    c.held(k + 2, lean=-10 * d, head=30, chest=20)
    c.held(k + 8, lean=-7 * d, head=24, chest=14)
    c.held(k + 18, lean=2 * d, head=4, chest=2)
    c.held(k + 30, lean=-9 * d, head=26, chest=14)
    c.held(k + 34, lean=-4 * d, head=8, chest=4)
    c.held(k + 39, lean=6 * d, roll=9 * d, head=-30, chest=-16)
    if k + 52 < out - 6:
        c.held(k + 45, lean=-3 * d, roll=2 * d, head=14, chest=10)
        c.held(k + 52, lean=7 * d, roll=8 * d, head=-24, chest=-12)
    c.held(out - 4, lean=2 * d, roll=5 * d, head=-10, chest=-6)
    c.held(out, lean=3 * d, roll=6 * d, head=-14, chest=-8)
    # dragged after the blade, down onto its hands
    bow, sink, pull = s["bow"], s["sink"], s["pull"]
    down = dict(at=(0, -sink, -pull), lean=bow, head=-10, chest=-8)
    c.freed(out + 7, at=(0, 0, -pull), lean=bow * 0.4, head=26, chest=8)
    c.freed(out + (16 if kill else 11), **down)
    c.freed(cut - 2, **down)
    # the cleave drives head and shoulder down
    c.freed(cut + 3, at=(0.4 * d, -sink - 0.5, -pull + 0.5), lean=bow + 6, roll=-12 * d, head=-40, chest=-26)
    if kill:
        # nothing moves, then the knees go and it falls flat away from the blow, and stays
        c.freed(cut + 11, at=(0.4 * d, -sink - 0.5, -pull + 0.5), lean=bow + 6, roll=-12 * d, head=-40, chest=-26)
        c.freed(cut + 19, at=(0.4, -sink - 1.0, 0.2), lean=8, roll=-12 * d, head=20, chest=6)
        # a person's fall reads best over its side, a tall one's over its back, in profile to the lens
        lean, roll = (-30, -82) if s["side"] else (-86, -8)
        c.freed(cut + 31, at=(1.2, 1.3, 2.2), lean=lean, roll=roll, head=14, chest=4)
        c.freed(cut + 35, at=(1.2, 1.7, 2.3), lean=lean + 4, roll=roll, head=-8, chest=0)
        c.freed(cut + 40, at=(1.2, 1.3, 2.4), lean=lean, roll=roll, head=4, chest=0)
        c.freed(n, at=(1.2, 1.3, 2.4), lean=lean, roll=roll, head=4, chest=0)
    else:
        c.freed(cut + 12, at=(0.6 * d, 0, 1.6 * d), lean=-24 * d, roll=-10 * d, head=34, chest=18, home=0.5)
        c.freed(cut + 26, at=(0, 0, 2.0 * d), lean=8 * d, head=-20, chest=-10, home=1)
        c.freed(n, at=(0, 0, 1.8 * d), lean=-6 * d, head=-10, home=1)
    camera(c, s, kill)
    for f in (cut + 31,) if kill else ():
        c.event(f, "fall")
    if not kill:
        c.event(cut + 12, "stagger")
    c.events.sort()
    return c


def camera(c, s, kill):
    """Low on the sword side, so the arm, the hilt and the wound are in front of both bodies. Behind the right shoulder
    for the coil, one cut at the blow to a three quarter from the side."""
    b = c.beats
    k, out, cut, n, e = b["contact"], b["hold"], b["cut"], b["length"], s["eye"]
    def lens(f, at, look, cut=False):
        c.lens(f, tuple(q + (p - q) * s["far"] for p, q in zip(at, look)), look, cut=cut)

    lens(0, (6.6, -0.2, 5.0), (0, e * 0.5, -3.2))
    lens(b["meet"] + 3, (8.8, -0.3, 1.6), (0, e * 0.6, -3.2))
    lens(k - 1, (8.6, -0.7, 0.4), (0, e * 0.6, -3.6))
    lens(k, (8.8, -0.8, -2.2), (0, e, -4.3), cut=True)
    lens(k + 16, (8.8, -0.7, -2.4), (0, e, -4.5))
    lens(out - 4, (8.2, -1.0, -2.6), (0, e, -4.6))
    lens(out + 10, (9.4, 0.2, 0.6), (0, e * 0.8, -3.6))
    lens(cut - 9, (12.4, 1.8, 2.6), (0, e * 0.6 + 1.9, -3.2))
    lens(cut - 4, (12.0, 2.0, 2.4), (0, e * 0.6 + 1.6, -3.4))
    lens(cut + 8, (10.0, 2.4, -0.2), (-0.4, e * 0.5 - 0.9, -4.8))
    if kill:
        lens(cut + 32, (11.0, 2.8, -0.6), (-0.6, -0.9, -6.4))
    lens(n, (10.0, 1.6, 0.8), (-0.4, -0.8, -5.2))


def breaking(size):
    return scene("break", size, dict(meet=12, contact=38, hold=84, cut=106, free=122, length=150))


def killing(size):
    return scene("kill", size, dict(meet=12, contact=40, hold=102, cut=139, free=166, length=190))


VERSIONS = {"break": breaking, "kill": killing}
