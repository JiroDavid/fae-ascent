"""The dual blades against a boss that is down (docs/combat/FINISH_GUIDE.md, "Starfall Sixteen" of NIGHT_FINISHERS.md).

    break ("Scissor Gate"): skim in, crouch with both blades spread like wings, lunge with both arms into an X, push them
    deeper, roll both wrists, lever the boss up on them, tear them apart into one diagonal line, tuck into one turn and
    cross them through it again: it goes down on a knee.
    kill ("Sixteen Stars"): the X goes in, the right blade stays as the anchor while the left one makes three big cuts
    (high diagonal, low rising, wide cross), then goes in beside it; both are ripped into one line, he turns his back,
    drops to a knee, the cuts burst behind him and the boss slams on to its back.
A big boss is met with one corkscrew leap, a giant with a higher one: he lands on its chest and drives both in to half.

Seen from the attacker's root (-z ahead, x his right, floor at y -3)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), HERE]
from clip6 import fist
from heavy6 import way
from pair6 import Cut

try:
    from night_dual_blades import STANCE
except ImportError:
    # docs/combat/motion/dual_blades.md: right side leads, the knees deep, one blade leads and the other counter-poses
    STANCE = {
        "hips": (0.05, -0.6, 0.05, -14, 22, 0), "head": (0, 0, 0),
        "right": fist("right", (0.55, -0.45, -0.7), way(12, 38), (0, -0.7, -0.7), 0.15),
        "left": fist("left", (-0.75, -0.55, -0.3), way(108, -8), (-0.3, -0.7, -0.6), 0.15),
        "right_foot": (0.85, -1.0, 0, -8), "left_foot": (-0.95, 0.85, 0, 40)}

# fist to point, HeldWeapons.edges.dual_blades
TIP = 4.1
# up: tilt of the whole X (under 0: driven down into it). air: how high he is at the blow. zin: how much further in his
# hips are. turns: of the leap in. heave: how much of the lever this size gets. deep: blade in the boss on top of the usual
SIZES = {
    "person": dict(up=10, air=0.0, zin=0.0, turns=0, leap=0.0, heave=1.0, deep=0.0),
    "big": dict(up=18, air=0.35, zin=0.0, turns=1, leap=1.6, heave=0.7, deep=0.0),
    # on its chest at the heart: boots on the hide, both blades in to half
    "giant": dict(up=-24, air=5.6, zin=-2.7, turns=1, leap=1.2, heave=0.35, deep=0.85),
}


def both(arm=None, lift=None, blade=None, tilt=None, slide=None, **body):
    """A row where the two arms mirror each other. arm, blade: how far out to its own side."""
    out = dict(body)
    for name, value, mirror in (("arm", arm, True), ("lift", lift, False), ("blade", blade, True), ("tilt", tilt, False),
                                ("slide", slide, False)):
        if value is not None:
            out[name] = -value if mirror else value
            out["l" + name] = value
    return out


def mixed(body, right, left):
    """right, left: (arm, lift, blade, tilt, slide)."""
    out = dict(body)
    out.update(zip(("arm", "lift", "blade", "tilt", "slide"), right))
    out.update(zip(("larm", "llift", "lblade", "ltilt", "lslide"), left))
    return out


def cross(up, gape=1.0, **body):
    """The X: the right fist low and its blade climbing across, the left fist high and its blade coming down across it.
    up: the tilt of the whole figure. gape under 0: the other way up, 0 flat."""
    return mixed(body, (-6, -40 * gape + up * 0.5, 27, 28 * gape + up, 0.7),
                 (6, 38 * gape + up * 0.5, -27, -28 * gape + up, 0.7))


def feet(c, frame, right, left, ease=None):
    c.key(frame, ease, right_foot=right, left_foot=left)


def braced(c, s, frame, ease=None):
    """The lunge at the blow: right knee deep in front, left leg straight behind. On a giant: both boots on its hide."""
    air = s["air"]
    if air > 1:
        feet(c, frame, (0.9, -5.1, air, -10), (-0.9, -4.3, air - 0.9, 15), ease)
    else:
        lift = air * 0.9
        feet(c, frame, (0.85, -2.2, lift, -10), (-0.85, 1.0, lift, 35), ease)


def approach(c, s, contact, rows):
    """The skim in (or the tucked corkscrew), up to the low crouch with both wings spread behind the shoulders."""
    coil = contact - 8
    air, zin = s["air"], s["zin"]
    rows[0] = {}
    rows[6] = both(96, -6, 96, 4, 0.3, yaw=0, lean=24, side=0, x=0, y=-0.5, z=-0.1, inn=0)
    feet(c, 0, STANCE["right_foot"], STANCE["left_foot"])
    if s["turns"]:
        # one high, one low, the knees split, round in 8 frames
        c.spin(10, 18, turns=s["turns"], arm=-70, lift=34, air=s["leap"], feet=((0.9, -1.0, 1.0, -10), (-0.9, 0.9, 0.35, 15)),
               land=((0.9, -0.9 + zin * 0.6, air * 0.75, -20), (-0.9, 0.5 + zin * 0.6, air * 0.6, 20)))
        rows[9] = mixed(dict(lean=35, y=-1.6), (-70, 34, -70, 34, 0.5), (65, -16, 70, -14, 0.5))
        rows[19] = mixed(dict(lean=35, y=-1.6 + air * 0.75, z=zin * 0.5), (-80, 30, -90, 20, 0.5), (80, -14, 100, -10, 0.5))
        rows[24] = both(104, 2, 108, 4, 0.45, yaw=0, lean=20, y=-1.3 + air, z=0.1 + zin * 0.8)
        braced(c, s, coil - 1, "in")
    else:
        feet(c, 7, (0.9, 0.7, 0.55, -20), (-0.8, -0.9, 0.8, 0), "out")
        feet(c, c.beats["meet"] - 1, (1.0, 0.9, 0.3, -30), (-0.85, -1.3, 0.5, 0))
        rows[18] = both(100, -4, 108, 6, 0.4, lean=22, y=-1.1, z=0.2)
        # the low crouch, wide
        feet(c, 19, (1.35, -0.5, 0, -30), (-1.35, 0.6, 0, 35), "in")
        feet(c, coil + 1, (1.35, -0.5, 0, -30), (-1.35, 0.6, 0, 35))


def camera(c, s, *more):
    """Behind his right shoulder for the wings, out to his side for the blow, so that the X is read."""
    b, air, z = c.beats, s["air"], s["zin"]
    c.lens(0, (9.0, 1.0, 5.0), (0, -0.2, -3.6))
    c.lens(b["contact"] - 9, (4.6, 2.6 + air * 0.7, 7.4), (0, -0.4 + air * 0.8, -3.0 + z * 0.6))
    c.lens(b["contact"] - 1, (5.4, 2.8 + air * 0.9, 5.8), (0, -0.4 + air * 0.9, -3.4 + z * 0.8))
    c.lens(b["contact"], *side(s), cut=True)
    for f, at, look in more:
        c.lens(f, at, look)


def side(s):
    """About 80 degrees off the line of the blades, on his right."""
    if s["air"] > 1:
        return (9.6, s["air"] + 1.2, -2.6), (0, s["air"] - 0.5, -4.4)
    return (8.8, 4.6 + s["air"], -2.6), (0, -0.4 + s["air"], -3.9)


def behind(s):
    """Back behind him, where the one line across the boss is a diagonal."""
    return (0.8, 2.2 + s["air"] * 0.5, 8.6), (0, -0.4 + s["air"] * 0.4, -3.0)


def settle(c, rows_end):
    n = c.beats["length"]
    c.mark("recover", rows_end)
    c.guard(n, "inout")
    feet(c, n - 3, STANCE["right_foot"], STANCE["left_foot"], "inout")


def line(up, **body):
    """Both blades torn into one diagonal across the boss: the right one high and out, the left one low and out."""
    return mixed(body, (-74, 32 + up * 0.3, -80, 30, 0.65), (74, -22 + up * 0.3, 80, -22, 0.65))


def breaking(size):
    s = SIZES[size]
    up, air, h, zin = s["up"], s["air"], s["heave"], s["zin"]
    c = Cut("dual_blades", "break", size, "dual_blades", STANCE, TIP,
            dict(meet=12, contact=38, hold=92, cut=98, free=134, length=146))
    b = c.beats
    k, out, cut = b["contact"], b["hold"], b["cut"]
    c.guard(0)
    rows = {}
    approach(c, s, k, rows)
    low = -1.15 + air
    z = -1.0 + zin
    slash = cut + 27
    rows.update({
        # low, both blades level and wide behind the shoulders, points out
        k - 8: both(115, 8, 122, 3, 0.45, yaw=0, lean=20, side=0, x=0, y=-1.55 + air, z=0.2 + zin * 0.9),
        k - 4: both(100, 14, 105, 8, 0.6, lean=18, y=-1.3 + air, z=-0.2 + zin),
        # both arms full length into the X, and held
        k: cross(up, yaw=0, lean=24, y=low, z=z),
        k + 8: cross(up, lean=25, y=low - 0.04, z=z - 0.04),
        # shoulders in behind them, down over the front knee
        k + 20: cross(up - 2, lean=32, y=low - 0.2, z=z - 0.35),
        k + 27: cross(up - 3, lean=33, y=low - 0.22, z=z - 0.38),
        # the wrists roll and the fists change places
        k + 34: cross(up - 2, 0.1, yaw=-14, lean=28, y=low - 0.18, z=z - 0.2),
        k + 40: cross(up - 3, -0.8, yaw=12, lean=28, y=low - 0.22, z=z - 0.2),
        # down into the knees, then both levered up
        k + 45: cross(up - 14, -0.5, yaw=0, lean=30, y=low - 0.35, z=z),
        out - 4: cross(up + 14 * h, 0.7, lean=4, y=low + 0.45, z=z - 0.1),
        out: cross(up + 18 * h, 0.9, lean=-4, y=low + 0.5, z=z + 0.15),
        # torn apart and a step back: one line across it, and held
        cut - 2: line(up * 0.3, yaw=-6, lean=6, y=-0.95 + air * 0.6, z=0.6 + zin * 0.6),
        cut: line(0, yaw=-8, lean=6, y=-0.95 + air * 0.4, z=0.7 + zin * 0.4),
        cut + 8: line(0, yaw=-9, lean=7, y=-0.98, z=0.75),
        # tucked round once, one blade high and one low
        cut + 10: mixed(dict(yaw=0, lean=35, y=-1.35, z=0.6), (-70, 34, -70, 34, 0.5), (60, -16, 70, -14, 0.5)),
        cut + 19: mixed(dict(yaw=0, lean=35, y=-1.35, z=0.3), (-70, 34, -70, 34, 0.5), (60, -16, 70, -14, 0.5)),
        # both up and wide, then down through each other across it
        slash - 4: mixed(dict(yaw=0, lean=-6, y=-0.6, z=0.3), (-70, 46, -62, 56, 0.6), (70, 46, 62, 56, 0.6)),
        slash: mixed(dict(yaw=0, lean=28, y=-1.25, z=0.3), (10, -6, 56, -16, 0.7), (-10, 12, -56, -4, 0.7)),
        slash + 4: mixed(dict(yaw=0, lean=29, y=-1.28, z=0.26), (18, 2, 64, -4, 0.7), (-18, 20, -64, 8, 0.7)),
        b["free"]: mixed(dict(yaw=0, lean=24, y=-1.2, z=0.3), (16, -2, 60, -2, 0.6), (-16, 16, -60, 6, 0.6)),
        # the points come apart level, not through the floor
        b["free"] + 6: mixed(dict(yaw=6, lean=12, y=-0.9, z=0.3), (-40, -24, -20, -6, 0.3), (50, -20, 50, 0, 0.3)),
    })
    c.spin(cut + 11, cut + 18, turns=-1, arm=-70, lift=34, air=1.3, feet=((0.9, -1.0, 1.4, -10), (-0.9, 0.9, 0.9, 15)),
           land=((0.9, -0.8, 0.3, -20), (-0.9, 1.0, 0.3, 30)))
    c.mark("trail_on", k - 5)
    c.mark("trail_off", slash + 4)
    wrists = {k: (0, -1, 0), k + 27: (0, -1, 0), k + 34: (1, 0, 0), out: (1, 0, 0)}
    c.sweep(rows, edges=wrists, ledges={f: (-v[0], v[1], v[2]) for f, v in wrists.items()}, blows=(k,))
    braced(c, s, k - 3, "out")
    braced(c, s, k, "in")
    braced(c, s, k + 44)
    braced(c, s, out)
    # off it and back: the wide landing of the tear
    feet(c, out + 3, (1.3, -0.4 + zin * 0.6, air * 0.65, -35), (-1.3, 0.6 + zin * 0.6, air * 0.65, 30), "out")
    feet(c, cut + 4, (1.6, -0.2, 0, -35), (-1.6, 1.0, 0, 30), "in")
    feet(c, cut + 7, (1.6, -0.2, 0, -35), (-1.6, 1.0, 0, 30))
    feet(c, slash - 1, (0.9, -0.9, 0.4, -10), (-0.9, 0.9, 0.3, 30))
    feet(c, slash + 1, (0.9, -1.0, 0, -10), (-0.9, 1.7, 0, 35), "in")
    feet(c, b["free"], (0.9, -1.0, 0, -10), (-0.9, 1.7, 0, 35))
    settle(c, b["free"] + 6)
    d = s["deep"]
    c.depth = [(k, 1.1 + d), (k + 8, 1.25 + d), (k + 22, 1.85 + d * 0.3), (k + 40, 1.85 + d * 0.3), (out - 4, 1.4 + d * 0.5),
               (out, 1.3 + d * 0.5)]
    # a giant leans its chest away, so there is a slope for the boots
    tip = -16 if air > 1 else 0
    c.held(k, lean=tip)
    c.held(k + 3, lean=tip + 12 * max(h, 0.6), head=-18, chest=10)
    c.held(k + 9, lean=tip + 9 * h, head=-10, chest=8)
    c.held(k + 22, lean=tip - 3, head=22, chest=12)
    c.held(k + 34, lean=tip + 4, yaw=-9 * h, roll=-5 * h, head=-18, chest=-8)
    c.held(k + 40, lean=tip + 4, yaw=9 * h, roll=5 * h, head=16, chest=10)
    c.held(k + 45, lean=tip + 8, head=-8, chest=8)
    c.held(out - 3, lean=tip - 15 * h, head=30, chest=14)
    c.held(out, lean=tip - 18 * h, head=32, chest=14)
    # both sides opened at once: it arches and stumbles off, is crossed again and crashes to a knee
    c.freed(out + 5, at=(0, 0.3 * h, 1.0), lean=-20 * h, head=34, chest=20)
    c.freed(cut + 12, at=(0, 0, 1.6), lean=8 * h, head=-20, chest=-12, home=0.3)
    c.freed(slash, at=(0, 0, 1.4), lean=4, head=-10, chest=-6, home=0.4)
    c.freed(slash + 6, at=(0, 0.5 * h, 2.8), lean=-28 * h, roll=10 * h, head=36, chest=20, home=0.6)
    c.freed(cut + 42, at=(0, -0.7 - 0.5 * (1 - h), 2.4), lean=27, roll=-6 * h, head=-30, chest=-18, home=0.6)
    c.freed(cut + 45, at=(0, -0.5 - 0.5 * (1 - h), 2.4), lean=21, head=-22, chest=-12, home=0.6)
    c.freed(b["length"], at=(0, -0.65 - 0.5 * (1 - h), 2.4), lean=25, head=-28, chest=-14, home=0.6)
    at, look = side(s)
    camera(c, s, (k + 28, at, look), (out - 4, (at[0], at[1] - 2.6, at[2] + 1.0), (look[0], look[1] + 0.4, look[2])),
           (cut, *behind(s)), (cut + 9, *behind(s)), (slash - 3, (3.2, 9.0, 1.8), (0, -1.2, -4.0)), (slash + 5, (3.4, 8.8, 1.8), (0, -1.2, -4.0)),
           (b["free"], (9.0, 3.0, 1.0), (0, -0.7, -3.8)), (b["length"], (9.6, 2.0, 2.4), (0, -0.7, -3.8)))
    for f, what in ((k, "contact"), (k + 1, "twin_cross"), (k + 20, "sink"), (k + 34, "twist"), (k + 46, "haul"),
                    (out + 1, "twin_tear"), (cut + 11, "twin_ring"), (slash, "twin_cross"), (cut + 42, "fall")):
        c.event(f, what)
    c.events.sort()
    return c


# the frames at which the left blade lands while the right one holds the boss, and what the pictures show there
CUTS = ((54, "twin_high"), (70, "twin_rise"), (90, "twin_wide"))


def killing(size):
    s = SIZES[size]
    up, air, h, zin = s["up"], s["air"], s["heave"], s["zin"]
    c = Cut("dual_blades", "kill", size, "dual_blades", STANCE, TIP,
            dict(meet=12, contact=40, hold=132, cut=139, free=166, length=198))
    b = c.beats
    k, out, cut, free = b["contact"], b["hold"], b["cut"], b["free"]
    c.guard(0)
    rows = {}
    approach(c, s, k, rows)
    low = -1.15 + air
    z = -1.0 + zin

    def anchored(yaw, lean, y, dz, left):
        """The right blade stays where it is in the boss whatever the chest does; left: the other one."""
        return mixed(dict(yaw=yaw, lean=lean, y=low + y, z=z + dz), (-6 - yaw, -40 + up * 0.5, 27, 28 + up, 0.7), left)

    def cutting(yaw, lean, y, dz, arm, lift, blade, tilt):
        return anchored(yaw, lean, y, dz, (arm, lift + up * 0.5, blade, tilt + up * 0.6, 0.7))

    rows.update({
        k - 8: both(115, 8, 122, 3, 0.45, yaw=0, lean=20, side=0, x=0, y=-1.55 + air, z=0.2 + zin * 0.9, inn=0),
        k - 4: both(100, 14, 105, 8, 0.6, lean=18, y=-1.3 + air, z=-0.2 + zin),
        k: cross(up, yaw=0, lean=24, y=low, z=z),
        k + 6: cross(up, lean=25, y=low - 0.04, z=z - 0.04),
        # high diagonal: from over his right shoulder down past the far hip
        49: cutting(-30, 16, 0.15, 0.0, -42, 56, -58, 56),
        54: cutting(-12, 30, -0.15, -0.5, -4, 8, -6, 4),
        58: cutting(20, 34, -0.3, -0.5, 58, -36, 66, -36),
        # low rising: back up from the far hip to the high side
        65: cutting(26, 30, -0.35, -0.2, 62, -42, 74, -42),
        70: cutting(-6, 26, -0.15, -0.5, 2, -8, 0, 0),
        74: cutting(-30, 14, 0.15, -0.2, -40, 44, -54, 46),
        # the wide cross, wound right out and then everything after it
        83: cutting(-38, 12, 0.1, 0.1, -56, 36, -92, 28),
        90: cutting(-8, 30, -0.2, -0.7, 4, 2, 2, -6),
        95: cutting(30, 34, -0.35, -0.6, 72, -28, 96, -30),
        # drawn back to the hip with the point on the wound
        104: anchored(28, 24, -0.1, 0.1, (100, -4 + up * 0.5, -22, up - 6, -0.3)),
        # and in beside the first: the X again
        110: cross(up, yaw=0, lean=28, y=low - 0.18, z=z - 0.4),
        119: cross(up - 6, lean=36, y=low - 0.35, z=z - 0.55),
        out - 5: cross(up + 14 * h, 0.8, lean=0, y=low + 0.45, z=z - 0.1),
        out: cross(up + 20 * h, 0.9, lean=-8, y=low + 0.55, z=z + 0.2),
        # ripped into one line, a step back, held
        cut - 2: line(up * 0.3, yaw=-6, lean=8, y=-1.0 + air * 0.6, z=0.6 + zin * 0.6),
        cut: line(0, yaw=-8, lean=8, y=-1.0 + air * 0.4, z=0.7 + zin * 0.4),
        cut + 8: line(0, yaw=-9, lean=9, y=-1.05, z=0.75),
        # he turns his back on it and goes down on a knee, the right blade left stretched out behind him
        cut + 18: mixed(dict(yaw=172, lean=14, y=-1.3, z=0.9), (-164, 4, 4, 2, 0.6), (34, -40, 204, -26, 0.4)),
        free - 4: mixed(dict(yaw=180, lean=14, y=-1.35, z=0.95), (-168, 8, 2, 6, 0.65), (30, -42, 196, -36, 0.4)),
        # the flick of the other wrist, it all goes off, and he does not move until it is down
        free: mixed(dict(yaw=182, lean=10, y=-1.3, z=0.95), (-168, 10, 0, 8, 0.65), (70, -10, 262, 10, 0.6)),
        183: mixed(dict(yaw=184, lean=9, y=-1.27, z=0.95), (-168, 10, 0, 8, 0.65), (76, -8, 268, 12, 0.6)),
    })
    c.mark("trail_on", k - 5)
    c.mark("trail_off", cut + 8)
    c.sweep(rows, edges={k: (0, -1, 0), 104: (0, -1, 0), out: (1, 0, 0)}, ledges={110: (0, -1, 0), out: (-1, 0, 0)},
            blows=(k,))
    braced(c, s, k - 3, "out")
    braced(c, s, k, "in")
    braced(c, s, 104)
    braced(c, s, out)
    feet(c, out + 3, (1.3, -0.4 + zin * 0.6, air * 0.65, -35), (-1.3, 0.6 + zin * 0.6, air * 0.65, 30), "out")
    feet(c, cut + 4, (1.6, -0.2, 0, -35), (-1.6, 1.2, 0, 30), "in")
    feet(c, cut + 8, (1.6, -0.2, 0, -35), (-1.6, 1.2, 0, 30))
    # the turn: one boot and then the other
    feet(c, cut + 12, (0.4, 0.2, 0.7, 80), (-1.0, 0.8, 0, 100))
    feet(c, cut + 18, (-0.8, -0.2, 0, 180), (0.9, 2.0, 0, 160), "in")
    feet(c, 184, (-0.8, -0.2, 0, 180), (0.9, 2.0, 0, 160))
    feet(c, b["length"] - 8, (0.3, -0.8, 0.6, 70), (-0.3, 0.6, 0, 110))
    settle(c, 183)
    d = s["deep"]
    c.depth = [(k, 1.1 + d), (k + 6, 1.25 + d), (104, 1.6 + d * 0.5), (110, 1.4 + d), (119, 1.9 + d * 0.3),
               (out - 5, 1.45 + d * 0.5), (out, 1.3 + d * 0.5)]
    tip = -16 if air > 1 else 0
    c.held(k, lean=tip)
    c.held(k + 3, lean=tip + 10 * max(h, 0.6), head=-16, chest=10)
    c.held(k + 8, lean=tip + 5 * h, head=-6, chest=6)
    # every cut snaps it round the way the blade went
    snap = max(h, 0.75)
    for n, (hit, _) in enumerate(CUTS):
        way_ = -1 if n == 1 else 1
        c.held(hit - 1, lean=tip + 3, head=4, chest=2)
        c.held(hit + 2, lean=tip - 8 * snap, yaw=19 * way_ * snap, roll=9 * way_ * snap, head=-24 * way_, chest=-14 * way_)
        c.held(hit + 9, lean=tip, yaw=8 * way_ * snap, roll=3 * way_ * snap, head=-8 * way_, chest=-5 * way_)
    c.held(104, lean=tip + 4, head=-18, chest=-4)
    c.held(112, lean=tip + 12 * h, head=20, chest=14)
    c.held(119, lean=tip + 2, head=-12, chest=8)
    c.held(out - 4, lean=tip - 18 * h, head=34, chest=16)
    c.held(out, lean=tip - 22 * h, head=36, chest=18)
    # opened down both sides it staggers off and hangs there. The burst: it arches, then slams flat on its back
    c.freed(out + 4, at=(0, 0.3 * h, 1.2), lean=-10 * h, head=30, chest=18)
    c.freed(cut + 6, at=(0, 0, 2.2), lean=-6, head=-28, chest=-12, home=0.3)
    c.freed(free - 1, at=(0, 0, 2.2), lean=-7, head=-20, chest=-10, home=0.3)
    c.freed(free + 6, at=(0, 0.9, 2.6), lean=-24, head=40, chest=26, home=0.3)
    c.freed(free + 10, at=(0, 1.0, 2.9), lean=-34, head=44, chest=28, home=0.3)
    c.freed(free + 16, at=(0, 1.2, 3.2), lean=-92, head=10, chest=0, home=0.3)
    c.freed(free + 20, at=(0, 1.7, 3.4), lean=-84, head=26, chest=8, home=0.3)
    c.freed(free + 24, at=(0, 1.2, 3.4), lean=-90, head=6, chest=0, home=0.3)
    c.freed(b["length"], at=(0, 1.2, 3.4), lean=-90, head=6, chest=0, home=0.3)
    at, look = side(s)
    camera(c, s, (k + 10, at, look), (100, at, look),
           (out - 5, (at[0], at[1] - 2.6, at[2] + 1.0), (look[0], look[1] + 0.4, look[2])),
           (cut, *behind(s)), (cut + 9, *behind(s)), (free - 8, (9.0, 1.4, 1.0), (0, -0.8, -2.4)),
           (free + 16, (10.0, 2.4, -0.5), (0, -1.0, -3.6)), (b["length"], (10.0, 1.8, 2.0), (0, -0.8, -3.4)))
    for f, what in ((k, "contact"), (k + 1, "twin_cross"), *CUTS, (110, "twin_cross"), (119, "sink"), (out - 6, "haul"),
                    (out + 1, "twin_tear"), (free, "twin_star"), (free + 16, "slam"), (free + 24, "fall")):
        c.event(f, what)
    c.events.sort()
    return c


VERSIONS = {"break": breaking, "kill": killing}
