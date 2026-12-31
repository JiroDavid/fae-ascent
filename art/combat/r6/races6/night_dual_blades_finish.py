"""The dual blades against a boss that is down (docs/combat/FINISH_GUIDE.md, "Starfall Sixteen" of NIGHT_FINISHERS.md).

    break ("Scissor Gate"): skim in with both blades spread like wings, swing them in together as an X under the guard,
    push them deeper, roll both wrists, lever the boss up on them, tear them apart to both sides, turn once round with the
    two edges out and heel it away.
    kill ("Sixteen Stars"): the right blade goes in and stays as the anchor while the left one hacks six times across the
    wound, then goes in beside it; both are ripped down and out, he turns his back, drops to a knee, and the cuts burst
    behind him.
A big boss is met with one corkscrew leap, a giant with two and both blades in from the air, hanging on them.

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
# up: how far the points climb into the boss. air: how high he hangs at the blow. turns: of the leap in. heave: how much
# of the lever this size gets
SIZES = {
    "person": dict(up=14, air=0.0, turns=0, leap=0.0, heave=1.0),
    "big": dict(up=30, air=0.35, turns=1, leap=1.6, heave=0.7),
    "giant": dict(up=44, air=1.6, turns=2, leap=2.6, heave=0.35),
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


def jaws(arm, lift, blade, tilt, slide, gape=1.0, **body):
    """The X seen from any side: the right blade comes down into the wound from above, the left one up from below. arm,
    blade: how far each is out to its own side (negative: across). gape 0 is level, under 0 the other way up."""
    return mixed(body, (-arm, lift + 17 * gape, -blade, tilt - 13 * gape, slide),
                 (arm, lift - 19 * gape, blade, tilt + 13 * gape, slide))


def feet(c, frame, right, left, ease=None):
    c.key(frame, ease, right_foot=right, left_foot=left)


def braced(c, s, frame, right=(0.9, 0.3), left=(-0.8, -1.5), ease=None):
    """The stance at the blow: on the floor, or in the air against the body of the boss."""
    air = s["air"]
    lift = 0 if air == 0 else air * 0.9
    feet(c, frame, (right[0], right[1], lift, -30), (left[0], left[1], lift * 1.25, 4), ease)


def approach(c, s, contact, rows):
    """The skim in (or the corkscrew leap), up to the moment the arms are widest."""
    coil = contact - 8
    rows[0] = {}
    rows[6] = both(96, -12, 128, 4, 0.3, yaw=0, lean=24, side=0, x=0, y=-0.45, z=-0.1, inn=0)
    feet(c, 0, STANCE["right_foot"], STANCE["left_foot"])
    if s["turns"]:
        c.spin(6, 24, turns=s["turns"], arm=-92, lift=-4, air=s["leap"])
        rows[24] = both(94, -2, 100, 8, 0.55, yaw=0, lean=14, y=-0.6 + s["air"] * 0.6, z=0.1)
        braced(c, s, coil - 1, (1.0, 0.7), (-0.9, -1.1), "in")
    else:
        feet(c, 7, (0.9, 0.7, 0.55, -20), (-0.8, -0.9, 0.8, 0), "out")
        feet(c, c.beats["meet"] - 1, (1.0, 0.9, 0.3, -30), (-0.85, -1.3, 0.5, 0))
        rows[18] = both(100, -6, 124, 8, 0.4, lean=20, y=-0.95, z=0.2)
        feet(c, 17, (1.1, 1.0, 0, -40), (-0.95, -1.2, 0, 8), "in")
        feet(c, coil, (1.1, 1.0, 0, -40), (-0.95, -1.2, 0, 8))
    c.event(2, "dash")
    if not s["turns"]:
        c.event(17, "plant")
    else:
        c.event(12, "twin_ring")
        c.event(20, "twin_ring")


def camera(c, s, *more):
    """From behind his right shoulder, so that both blades and the V between them are seen. One cut, at the blow."""
    b, air = c.beats, s["air"]
    c.lens(0, (9.0, 1.0, 5.0), (0, -0.2, -3.6))
    c.lens(b["contact"] - 1, (7.0, 2.2 + air, 4.6), (0, -0.2 + air * 0.6, -4.0))
    c.lens(b["contact"], (4.8, 3.6 + air * 0.4, 2.6), (0, -0.7 + air * 0.8, -4.4), cut=True)
    for f, at, look in more:
        c.lens(f, at, look)
    c.lens(b["cut"] + 2, (8.4, 2.2, 4.4), (0, -0.4, -3.4))
    c.lens(b["length"], (9.0, 0.8, 4.6), (0, -0.4, -3.6))


def settle(c, rows_end):
    n = c.beats["length"]
    c.mark("recover", rows_end)
    c.guard(n, "inout")
    feet(c, n - 3, STANCE["right_foot"], STANCE["left_foot"], "inout")


def breaking(size):
    s = SIZES[size]
    up, air, h = s["up"], s["air"], s["heave"]
    c = Cut("dual_blades", "break", size, "dual_blades", STANCE, TIP,
            dict(meet=12, contact=38, hold=92, cut=98, free=130, length=146))
    b = c.beats
    k, out, cut = b["contact"], b["hold"], b["cut"]
    c.guard(0)
    rows = {}
    approach(c, s, k, rows)
    low = -0.9 + air
    rows.update({
        # the wings at their widest, the right one high and the left one low: the chest is open, everything is loaded
        k - 8: mixed(dict(yaw=-18, lean=-6, side=0, x=0, y=low, z=0.75), (-96, 28, -100, 22, 0.5), (112, 6, 124, 4, 0.5)),
        k - 3: jaws(56, 0, 56, up * 0.7, 0.55, gape=1.6, lean=12, y=low, z=-0.2),
        # the two points go in together
        k: jaws(16, -4 + up * 0.7, -22, up, 0.55, yaw=0, lean=22, y=low, z=-1.3),
        k + 7: jaws(17, -5 + up * 0.7, -23, up, 0.55, lean=24, y=low - 0.04, z=-1.36),
        # shoulders in behind them, down over the knees
        k + 20: jaws(14, -10 + up * 0.7, -24, up - 3, 0.62, lean=32, y=low - 0.25, z=-1.75),
        k + 27: jaws(14, -11 + up * 0.7, -24, up - 4, 0.62, lean=33, y=low - 0.28, z=-1.78),
        # the wrists roll and the fists change places: the upper blade goes under
        k + 34: jaws(12, -7 + up * 0.7, -16, up - 3, 0.55, gape=0.0, yaw=-16, lean=28, y=low - 0.2, z=-1.6),
        k + 40: jaws(12, -9 + up * 0.7, -15, up - 4, 0.55, gape=-0.9, yaw=14, lean=28, y=low - 0.28, z=-1.6),
        # down into the knees, then both levered up
        k + 45: jaws(8, -24 + up * 0.6, -15, up - 9, 0.55, gape=-0.5, yaw=0, lean=30, y=low - 0.4, z=-1.4),
        out - 4: jaws(12, 16 + up * 0.4, -13, up + 14 * h, 0.6, gape=0.6, lean=2, y=low + 0.55, z=-1.55),
        out: jaws(14, 19 + up * 0.4, -12, up + 17 * h, 0.6, gape=0.8, lean=-5, y=low + 0.6, z=-1.3),
        # torn apart: the upper one rips up and to the right, the lower one down and to the left, one line across him
        out + 3: mixed(dict(yaw=-10, lean=10, y=-0.75 + air * 0.5, z=-0.8), (-72, 36, -66, 34, 0.65), (78, -18, 74, -20, 0.65)),
        cut: mixed(dict(yaw=-16, lean=10, y=-0.6 + air * 0.3, z=-0.6), (-96, 34, -102, 34, 0.7), (100, -24, 112, -24, 0.7)),
        cut + 6: mixed(dict(yaw=-18, lean=8, y=-0.5, z=-0.45), (-96, 40, -114, 42, 0.65), (94, -26, 116, -24, 0.65)),
        # round once with both edges out, then he sits back on one leg and sends the other into it
        cut + 19: both(84, -4, 96, 0, 0.45, yaw=0, lean=4, y=-0.5, z=-0.3),
        cut + 23: mixed(dict(yaw=-24, lean=-10, y=-0.75, z=-0.2), (-92, 8, -100, 16, 0.4), (112, 4, 120, 10, 0.4)),
        cut + 27: mixed(dict(yaw=-34, lean=-22, y=-0.55, z=-0.55), (-108, 16, -126, 26, 0.5), (76, -18, 50, -10, 0.4)),
        b["free"]: mixed(dict(yaw=-30, lean=-18, y=-0.65, z=-0.45), (-106, 12, -122, 22, 0.45), (80, -20, 56, -12, 0.35)),
    })
    c.spin(cut + 8, cut + 18, turns=-1, arm=-84, lift=-6, air=1.8)
    c.mark("trail_on", k - 5)
    c.mark("trail_off", cut + 20)
    wrists = {k: (0, -1, 0), k + 27: (0, -1, 0), k + 34: (1, 0, 0), out: (1, 0, 0)}
    c.sweep(rows, edges=wrists, ledges={f: (-v[0], v[1], v[2]) for f, v in wrists.items()}, blows=(k,))
    braced(c, s, k - 3, (1.0, 0.8), (-0.85, -1.7), "out")
    braced(c, s, k, ease="in")
    braced(c, s, k + 44)
    braced(c, s, out)
    # the wide side landing of the tear
    feet(c, out + 3, (1.7, -0.5, 0, -40), (-1.7, -0.6, 0, 30), "out")
    feet(c, cut + 2, (1.7, -0.5, 0, -40), (-1.7, -0.6, 0, 30))
    feet(c, cut + 24, (0.9, 0.35, 0, -20), (-0.6, -1.0, 0.8, 0), "out")
    feet(c, cut + 27, (0.9, 0.5, 0, -30), (-0.45, -3.1, 1.75, 0), "out")
    feet(c, b["free"], (0.9, 0.5, 0, -30), (-0.55, -2.7, 1.3, 0))
    c.depth = [(k, 1.1), (k + 7, 1.3), (k + 22, 2.0), (k + 40, 2.0), (out - 4, 1.5), (out, 1.4)]
    c.held(k, lean=0)
    c.held(k + 3, lean=12, head=-18, chest=10)
    c.held(k + 9, lean=9, head=-10, chest=8)
    c.held(k + 22, lean=-3, head=22, chest=12)
    c.held(k + 34, lean=4, yaw=-9 * h, roll=-5 * h, head=-18, chest=-8)
    c.held(k + 40, lean=4, yaw=9 * h, roll=5 * h, head=16, chest=10)
    c.held(k + 45, lean=8, head=-8, chest=8)
    c.held(out - 3, lean=-15 * h, head=30, chest=14)
    c.held(out, lean=-18 * h, head=32, chest=14)
    # both sides opened at once: it arches, stumbles, is heeled and reels back
    c.freed(out + 5, at=(0, 0.5 * h, 0.5), lean=-24 * h, head=34, chest=20)
    c.freed(cut + 14, at=(0, 0.2 * h, 1.2 * h), lean=10 * h, head=-22, chest=-14, home=0.4)
    c.freed(cut + 27, at=(0, 0, 1.4 * h), lean=4, head=-18, chest=-10, home=0.6)
    c.freed(cut + 33, at=(0, 0.5 * h, 3.2 * h), lean=-30 * h, roll=8 * h, head=34, chest=18, home=1)
    c.freed(cut + 41, at=(0, 0, 3.6 * h), lean=8 * h, roll=-6 * h, head=-20, chest=-10, home=1)
    c.freed(b["length"], at=(0, 0, 2.2 * h), lean=-30 * h, head=-10, home=1)
    camera(c, s, (k + 30, (5.8, 2.6, 1.0), (0, -0.3 + air * 0.6, -4.4)),
           (out - 4, (7.0, -1.0, 1.4), (0, 0.4 + air * 0.4, -4.2)))
    for f, what in ((k, "contact"), (k + 1, "twin_cross"), (k + 20, "sink"), (k + 34, "twist"), (k + 46, "haul"),
                    (out + 1, "twin_tear"), (cut + 9, "twin_ring"), (cut + 27, "twin_kick"), (cut + 40, "stagger")):
        c.event(f, what)
    c.events.sort()
    return c


# the frames at which the left blade lands while the right one holds the boss
HACKS = (52, 61, 69, 77, 85, 93)


def killing(size):
    s = SIZES[size]
    up, air, h = s["up"], s["air"], s["heave"]
    c = Cut("dual_blades", "kill", size, "dual_blades", STANCE, TIP,
            dict(meet=12, contact=40, hold=132, cut=139, free=166, length=190))
    b = c.beats
    k, out, cut = b["contact"], b["hold"], b["cut"]
    c.guard(0)
    rows = {}
    approach(c, s, k, rows)
    low = -0.9 + air
    tall = up * 0.7

    def anchored(yaw, lean, y, z, left, deep=0.0):
        """The right blade stays where it is in the boss whatever the chest does; left: the other one."""
        return mixed(dict(yaw=yaw, lean=lean, y=low + y, z=z), (-18 - yaw, 8 + tall - deep, 22, up - 11 - deep * 0.3, 0.55), left)

    rows.update({
        k - 8: mixed(dict(yaw=-52, lean=2, side=0, x=0, y=low, z=0.6, inn=0), (-96, -12, -34, up, 0.0), (118, 44, 160, 44, 0.5)),
        k - 3: mixed(dict(yaw=-14, lean=16, y=low, z=-0.4), (-30, 14 + tall, 2, up, 0.45), (100, 50, 130, 50, 0.5)),
        # the right one goes in alone, the left one is already up behind him
        k: anchored(26, 20, 0, -1.25, (72, 46, 120, 52, 0.5)),
        k + 5: anchored(30, 22, -0.05, -1.32, (80, 52, 136, 56, 0.55)),
    })
    # (turn of the chest, lean, up, the left arm) before and after a hack
    high = (34, (78, 54, 138, 58, 0.6))
    across = (-24, (-34, -16, -62, -28, 0.7))
    under = (-26, (-44, -34, -100, -30, 0.6))
    over = (32, (70, 40, 92, 40, 0.7))
    for n, hit in enumerate(HACKS):
        (yaw_a, a), (yaw_z, z) = ((high, across) if n % 2 == 0 else (under, over))
        rows[hit - 3] = anchored(yaw_a, 18, -0.02, -1.28, a, deep=n * 0.6)
        rows[hit] = anchored(yaw_z, 28, -0.22, -1.45, z, deep=n * 0.6)
    rows.update({
        # wound far back for the second point
        104: anchored(34, 24, 0.0, -1.15, (96, 20, 152, 24, 0.0), deep=3),
        # and in beside the first: the X
        110: jaws(16, -7 + tall, -22, up, 0.58, yaw=0, lean=28, y=low - 0.2, z=-1.65),
        119: jaws(14, -16 + tall, -23, up - 5, 0.62, lean=36, y=low - 0.4, z=-1.8),
        out - 5: jaws(14, 24 + up * 0.4, -12, up + 14 * h, 0.62, gape=0.7, lean=0, y=low + 0.5, z=-1.4),
        out: jaws(16, 34 + up * 0.4, -11, up + 20 * h, 0.62, gape=0.8, lean=-10, y=low + 0.65, z=-1.1),
        # ripped down and out, the whole weight falling between them
        out + 3: both(52, -2, 40, -2, 0.65, lean=22, y=-1.05, z=-0.9),
        cut: both(100, -14, 116, -6, 0.7, lean=28, y=-1.3, z=-0.7),
        cut + 6: both(106, -14, 122, -7, 0.65, lean=26, y=-1.3, z=-0.65),
        # he turns his back on it and goes down on a knee, the right blade left stretched out behind him
        cut + 18: mixed(dict(yaw=172, lean=14, y=-1.3, z=-0.2), (-164, 4, 4, 2, 0.6), (34, -40, 204, -26, 0.4)),
        b["free"] - 4: mixed(dict(yaw=180, lean=14, y=-1.35, z=-0.15), (-168, 8, 2, 6, 0.65), (30, -42, 208, -28, 0.4)),
        # the flick of the other wrist, and it all goes off
        b["free"]: mixed(dict(yaw=182, lean=10, y=-1.3, z=-0.15), (-168, 10, 0, 8, 0.65), (70, -10, 262, 10, 0.6)),
        b["free"] + 8: mixed(dict(yaw=184, lean=9, y=-1.25, z=-0.15), (-168, 10, 0, 8, 0.65), (78, -8, 270, 12, 0.6)),
    })
    c.mark("trail_on", k - 5)
    c.mark("trail_off", cut + 8)
    c.sweep(rows, edges={k: (0, -1, 0), 104: (0, -1, 0), out: (1, 0, 0)}, ledges={110: (0, -1, 0), out: (-1, 0, 0)},
            blows=(k,))
    braced(c, s, k - 3, (1.0, 0.8), (-0.85, -1.7), "out")
    braced(c, s, k, ease="in")
    braced(c, s, 104)
    braced(c, s, 110, (1.1, 0.5), (-0.95, -1.7), "out")
    braced(c, s, out)
    feet(c, out + 3, (1.6, -0.2, 0, -40), (-1.5, -1.0, 0, 30), "out")
    feet(c, cut + 6, (1.6, -0.2, 0, -40), (-1.5, -1.0, 0, 30))
    # the turn: one boot and then the other
    feet(c, cut + 11, (0.4, -1.0, 0.7, 80), (-1.0, -0.4, 0, 100))
    feet(c, cut + 18, (-0.8, -1.3, 0, 180), (0.9, 0.9, 0, 160), "in")
    feet(c, b["free"] + 8, (-0.8, -1.3, 0, 180), (0.9, 0.9, 0, 160))
    feet(c, b["length"] - 11, (0.3, -1.2, 0.6, 70), (-0.3, 0.6, 0, 110))

    c.depth = [(k, 1.1), (k + 8, 1.5), (104, 1.9), (110, 1.5), (119, 2.1), (out - 5, 1.6), (out, 1.4)]
    c.held(k, lean=0)
    c.held(k + 3, lean=10, head=-16, chest=10)
    c.held(k + 8, lean=6, head=-6, chest=6)
    for n, hit in enumerate(HACKS):
        way_ = 1 if n % 2 == 0 else -1
        c.held(hit - 1, lean=2, head=4, chest=2)
        c.held(hit + 2, lean=-6 * h, yaw=10 * way_ * h, roll=6 * way_ * h, head=-20 if way_ > 0 else 22, chest=-12 * way_)
    c.held(104, lean=4, head=-18, chest=-4)
    c.held(112, lean=12, head=20, chest=14)
    c.held(119, lean=2, head=-12, chest=8)
    c.held(out - 4, lean=-18 * h, head=34, chest=16)
    c.held(out, lean=-22 * h, head=36, chest=18)
    # opened down both sides: it is flung up, then hangs where it is while he walks into his turn
    c.freed(out + 4, at=(0, 0.5 * h, -0.3), lean=-10 * h, head=30, chest=18)
    c.freed(cut + 6, at=(0, 0.7 * h, 0.4), lean=-14 * h, head=-28, chest=-12)
    c.freed(b["free"] - 2, at=(0, 0.7 * h, 0.4), lean=-15 * h, head=-20, chest=-10)
    # the burst: thrown, down on to its knees with one bounce
    c.freed(b["free"] + 3, at=(0, 1.0 * h, 1.0), lean=-30 * h, head=38, chest=22, home=0.3)
    c.freed(b["free"] + 14, at=(0, -0.5 - 1.6 * (1 - h), 0.8), lean=22, head=-26, chest=-14, home=1)
    c.freed(b["free"] + 18, at=(0, -0.2 - 1.6 * (1 - h), 0.8), lean=15, head=-14, chest=-8, home=1)
    c.freed(b["length"], at=(0, -0.3 - 1.4 * (1 - h), 0.5), lean=11, head=-30, chest=-14, home=1)
    camera(c, s, (k + 10, (4.8, 3.4, 2.4), (0, -0.4 + air * 0.7, -4.2)),
           (100, (5.8, 2.4, 1.4), (0, -0.4 + air * 0.7, -4.2)),
           (out - 5, (7.0, -1.0, 1.6), (0, 0.4 + air * 0.4, -4.2)),
           (b["free"], (6.4, 0.4, 4.6), (0, -0.4, -3.0)))
    for f, what in ((k, "contact"), *((hit, "twin_cut") for hit in HACKS), (110, "twin_cross"), (119, "sink"), (out - 6, "haul"),
                    (out + 1, "twin_tear"), (cut + 1, "slam"), (b["free"], "twin_star"), (b["free"] + 14, "fall")):
        c.event(f, what)
    c.events.sort()
    return c


VERSIONS = {"break": breaking, "kill": killing}
