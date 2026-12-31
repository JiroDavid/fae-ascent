"""Melodin's five songs with the war fan (night 2026-12-31). Stance, fan shapes and the Fan class are night_fan.py's.

    cd art/combat/r6
    /mnt/e/tools/fae-py/bin/python3 -B flow_gate.py check --module races6/night_fan_skills.py
    /mnt/e/tools/fae-py/bin/python3 -B races6/night_fan_export.py

Q snaps open out of a windmill into a wide banner pose, E two low and high jig cuts and a cartwheel, R two slow floor
sweeps with a turn between, C the fan thrown down a line and caught, X stamps, rising spin, three verses in the air, the
fan tossed up and the dive. Lengths and hit frames are those of the old 15 joint clips, which the kit tests compare with.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import night_fan as F
from night_fan import Fan, K, foot, face, HOME_R, HOME_L
import rigmath as R
from heavy6 import way, smooth
from flow6 import _angles, near


def feet(c, right, left):
    """(frame, spec) per foot, None: stays where it was."""
    c.track("right_foot", [(0, HOME_R), *right, (c.length, None)])
    c.track("left_foot", [(0, HOME_L), *left, (c.length, None)])


def wheel(keys, frames):
    """The rows of a cartwheel, one a frame so no arm takes a short cut over the top. keys: (frame, yaw, lean, side, y,
    arm, free arm), both arms (azimuth, height) as the CHEST sees them; the fan stays in line with the arm."""
    out, was = {}, {}
    for f in frames:
        yaw, lean, side, y, *arms = [smooth([(k[0], k[i]) for k in keys], f) for i in range(1, 5)] + [
            (smooth([(k[0], k[i][0]) for k in keys], f), smooth([(k[0], k[i][1]) for k in keys], f)) for i in (5, 6)]
        torso = R.rx(-lean * F.pi / 180) * R.rz(side * F.pi / 180)
        seen = []
        for n, at in enumerate(arms):
            az, el = _angles(torso.turn(way(yaw + at[0], at[1])))
            old = was.get(n, (at[0], at[1]))
            # the same direction, counted over the top where that is nearer to the frame before
            az, el = min(((near(az - yaw, old[0]), near(el, old[1])), (near(az - yaw + 180, old[0]), near(180 - el, old[1]))),
                         key=lambda v: abs(v[0] - old[0]) + abs(v[1] - old[1]))
            was[n] = (az, el)
            seen.append((az, el))
        out[f] = K(yaw, lean, side=side, y=y, a=seen[0], l=seen[1], s=0.7, ls=0.5)
    return out


def over(row, last):
    """A row after the cartwheel, its angles counted the way the last row of the wheel has them, so nothing unwinds."""
    for arm, el in (("arm", "lift"), ("blade", "tilt"), ("larm", "llift"), ("lblade", "ltilt")):
        same = (row[arm], row[el]), (row[arm] + 180, 180 - row[el]), (row[arm] - 180, 180 - row[el])
        fits = [(near(a, last[arm]), near(e, last[el])) for a, e in same]
        row[arm], row[el] = min(fits, key=lambda v: abs(v[0] - last[arm]) + abs(v[1] - last[el]))
    return row


def marks(c, **at):
    for name, f in at.items():
        c.mark(name, f)
    return c


def q():
    """Battle Hymn: shut fan hauled to the far hip, one whole windmill, and it snaps open as both arms fly wide."""
    c = Fan("q", 86)
    c.guard(0)
    c.shut(2)
    c.spread(16)
    c.sweep({
        0: {},
        7: K(40, 20, -1.1, 0.15, a=(36, -54), b=(46, -48), l=(30, -35), s=0.35),
        13: K(6, 4, -0.8, 0.1, side=-6, a=(-30, -66), b=(-20, -66), l=(55, -10), s=0.4),
        18: K(-40, -10, -0.45, 0.25, side=8, a=(-140, -12), b=(-160, -8), l=(40, 20), s=0.55),
        23: K(-24, -16, 0.1, 0.2, side=6, a=(-96, 70), b=(-110, 92), l=(30, 45), s=0.6),
        26: K(-6, -14, 0.25, 0.05, a=(-8, 96), b=(-5, 112), l=(20, 55), s=0.65),
        30: K(0, -8, -1.3, -0.1, a=(-84, 14), b=(-80, 30), l=(88, 12), s=0.7, ls=0.45),
        37: K(2, -15, -1.42, -0.05, a=(-92, 4), b=(-92, 14), l=(98, 2), s=0.7, ls=0.45),
        46: K(-14, -12, -0.6, -0.05, side=-6, a=(-34, 80), b=(-24, 96), l=(62, -48), s=0.6),
        52: K(-2, -14, -0.82, -0.05, side=9, a=(-50, 70), b=(-84, 66), l=(64, -50), s=0.6),
        60: K(-30, -8, -0.55, 0.0, side=-9, a=(-18, 82), b=(30, 80), l=(60, -46), s=0.6),
        68: K(-18, -10, -0.8, 0.0, side=4, a=(-52, 62), b=(-70, 56), l=(64, -52), s=0.55),
    }, edges={30: face(-80, 30), 37: face(-90, 14), 46: face(-38, 96)}, blows=(30,))
    feet(c, [(8, foot(1.25, 0.35, 0, -30)), (20, None), (25, foot(1.3, 0.1, 1.0, -30)), (30, foot(1.55, 0.1, 0, -40)),
             (64, None), (76, HOME_R)],
         [(8, foot(-1.2, -0.45, 0, 15)), (23, None), (30, foot(-1.45, -0.55, 0, 30)), (66, None), (80, HOME_L)])
    c.standing = True
    marks(c, windup=12, trail_on=12, trail_off=40, rally=42, recover=58)
    c.guard(86, "inout")
    return c


def e():
    """Allegro: a low cut with the right foot thrown out, a high backhand off one leg, a cartwheel and a snap shut."""
    c = Fan("e", 103)
    c.lead = (1.8, 0.9)
    c.floor = (999, 999)
    c.guard(0)
    spin = wheel([(39, -20, 8, -24, -1.2, (-90, 20), (90, 20)), (44, 0, 0, 40, 0.3, (-90, 40), (90, 40)),
                 (48, 0, 0, 135, 1.6, (-55, -40), (90, 50)), (52, 0, 0, 235, 1.9, (-10, -5), (90, 50)),
                 (56, -8, 8, 325, 0.7, (-50, 20), (90, 30)), (59, -18, 22, 366, -1.55, (-62, -8), (100, 38))],
                range(39, 60))
    end = spin[59]
    c.sweep({
        0: {},
        8: K(-70, 12, -0.95, 0.2, a=(-100, -10), b=(-135, 0), l=(10, 0), s=0.4),
        14: K(40, 24, -1.6, -0.45, side=-8, a=(-72, -14), b=(-80, 4), l=(140, 15), s=0.7, ls=0.3),
        20: K(78, 16, -1.35, -0.4, side=-10, a=(-6, -16), b=(16, 2), l=(150, 20), s=0.6, ls=0.3),
        24: K(70, -4, -0.5, -0.2, a=(52, 26), b=(80, 36), l=(100, -30), s=0.3),
        29: K(-36, -10, -0.1, -0.2, side=18, a=(-64, 30), b=(-70, 36), l=(55, -5), s=0.7, ls=0.4),
        35: K(-58, -6, -0.25, -0.1, side=20, a=(-96, 46), b=(-112, 52), l=(40, 10), s=0.6, ls=0.4),
        **spin,
        65: over(K(-24, 25, -1.65, -0.2, side=369, a=(-68, -12), b=(-80, 6), l=(108, 46), s=0.7, ls=0.45), end),
        73: over(K(24, -8, -0.15, 0.0, side=360 - 14, a=(-6, 52), b=(30, 82), l=(112, -10), s=0.0, ls=0.3), end),
        81: over(K(14, 4, -0.55, 0.0, side=360 - 4, a=(12, 22), b=(70, 62), l=(100, -28), s=0.0, ls=0.3), end),
        88: over(K(30, -12, -0.2, 0.0, side=360 - 14, a=(14, 30), b=(34, 66), l=(120, 6), s=0.2, ls=0.4), end),
        94: over(K(-4, 6, -0.7, 0.0, side=360 + 4, a=(-48, -4), b=(-64, 24), l=(66, -44), s=0.4), end),
    }, edges={14: way(50, 24), 29: face(-106, 36), 59: way(6, 30), 65: way(0, 30)}, blows=(14, 29, 59))
    c.track("ride", [(0, 0), (40, 0), (44, 1), (54, 1), (58, 0), (103, 0)])
    feet(c, [(8, foot(0.9, 0.2, 0.3, -30)), (14, foot(1.05, -1.9, 0, -5)), (20, None), (27, foot(0.6, -0.1, 0, -20)),
             (38, None), (44, foot(1.75, 0.0, 0.55, 0)), (54, foot(1.75, 0.0, 0.55, 0)), (59, foot(1.6, 0.2, 0, -35)),
             (68, None), (74, foot(0.45, 0.1, 0, -25)), (92, None), (100, HOME_R)],
         [(8, foot(-0.7, -0.5, 0, 10)), (16, foot(-0.75, 0.55, 0, 35, 25)), (22, None), (29, foot(-0.95, -0.75, 1.6, 20)),
          (36, foot(-0.9, -0.5, 1.2, 20)), (44, foot(-1.75, 0.0, 0.55, 0)), (54, foot(-1.75, 0.0, 0.55, 0)),
          (59, foot(-1.5, -0.35, 0, 25)), (68, None), (74, foot(-0.4, -0.55, 1.55, 0)), (88, foot(-0.4, -0.55, 1.55, 0)),
          (97, HOME_L)])
    c.shut(70)
    c.spread(85)
    c.travel(8, 16, 1.4)
    marks(c, windup=8, trail_on=9, trail_off=62, land=71, recover=76)
    c.guard(103, "inout", turns=0)
    return c


def r():
    """Lullaby: all slow. A sweep along the floor from far behind, a floating turn with the fan over her like a moon, the
    sweep back the other way, and it shuts before her lips."""
    c = Fan("r", 125)
    c.lead = (5, 2.5)
    c.guard(0)
    c.sweep({
        0: {},
        12: K(-62, 14, -1.1, 0.15, a=(-100, -22), b=(-124, -6), l=(40, -10), s=0.5),
        23: K(-88, 20, -1.5, 0.25, side=6, a=(-108, -22), b=(-132, 4), l=(48, 8), s=0.6, ls=0.4),
        34: K(16, 26, -1.75, -0.35, side=-4, a=(-48, -26), b=(-44, 0), l=(125, 10), s=0.75, ls=0.4),
        43: K(72, 17, -1.55, -0.3, side=-8, a=(14, -22), b=(40, -2), l=(140, 0), s=0.65, ls=0.3),
        55: K(180, -6, -0.35, -0.1, side=6, a=(-26, 72), b=(-6, 58), l=(95, 30), s=0.6, ls=0.4),
        65: K(312, -12, -0.15, 0.0, side=10, a=(-62, 66), b=(-62, 52), l=(80, 24), s=0.6, ls=0.4),
        71: K(420, 8, -1.0, 0.1, side=-6, a=(26, 2), b=(46, 14), l=(100, -20), s=0.45),
        75: K(382, 22, -1.55, -0.15, side=0, a=(2, -18), b=(30, 2), l=(100, -4), s=0.6),
        79: K(348, 28, -1.75, -0.4, side=6, a=(-42, -26), b=(-38, 0), l=(95, 16), s=0.75, ls=0.45),
        87: K(304, 18, -1.55, -0.3, side=10, a=(-84, -14), b=(-104, 4), l=(75, 30), s=0.7, ls=0.45),
        94: K(336, 8, -1.55, -0.1, side=4, a=(30, 2), b=(84, 78), l=(62, -42), s=-0.1),
        101: K(322, 6, -1.5, -0.1, side=-7, a=(38, 4), b=(98, 68), l=(70, -40), s=-0.05),
        108: K(334, 12, -1.7, -0.1, side=11, a=(30, -4), b=(82, 80), l=(62, -52), s=-0.1),
    }, edges={23: way(-136 + 90, 0), 34: way(-28 + 90, 24), 43: way(130, 0), 55: face(174, 58), 79: way(310 + 90, 24),
                87: way(200 + 90, 0), 101: face(62, 76)}, blows=(34, 79))
    c.track("ride", [(0, 0), (44, 0), (50, 1), (61, 1), (68, 0), (125, 0)])
    feet(c, [(10, foot(1.25, 0.25, 0, -45)), (44, None), (52, foot(0.45, -0.05, 0.4, 0)), (61, foot(0.45, -0.05, 0.4, 0)),
             (69, foot(1.2, 0.1, 0, -25)), (106, None), (118, HOME_R)],
         [(14, foot(-0.85, -1.55, 0, 0)), (44, None), (52, foot(-0.4, 0.25, 1.3, 0)), (61, foot(-0.4, 0.25, 1.3, 0)),
          (69, foot(-1.15, -1.0, 0, 25)), (108, None), (121, HOME_L)])
    c.shut(91)
    c.spread(112)
    c.standing = True
    marks(c, windup=18, trail_on=28, turn=46, trail_off=83, hush=93, recover=105)
    c.guard(125, "inout", turns=1)
    return c


def c():
    """Flying Note: she sights down her free arm, holds a breath with the shut fan far behind, snaps it open in the whip and
    throws it down the line. It comes home over her head."""
    c = Fan("c", 108)
    c.lead = (4, 2)
    c.guard(0)
    c.shut(3)
    c.spread(31)
    c.sweep({
        0: {},
        11: K(-68, 2, -0.7, 0.2, a=(-70, -8), b=(-100, 6), l=(70, 4), s=0.4, ls=0.45),
        19: K(-86, -9, -1.1, 0.45, side=-4, a=(-98, 14), b=(-122, 26), l=(86, 6), s=0.55, ls=0.5),
        31: K(-102, -14, -1.3, 0.62, side=-6, a=(-108, 22), b=(-136, 34), l=(100, 8), s=0.6, ls=0.5),
        38: K(30, 20, -1.45, -0.75, side=-6, a=(-30, 6), b=(-30, 6), l=(150, -18), s=0.75, ls=0.3),
        47: K(48, 23, -1.55, -0.8, side=-8, a=(-22, 0), b=(-10, -6), l=(155, -8), s=0.7, ls=0.3),
        60: K(8, -2, -0.6, -0.35, a=(-42, 50), b=(-30, 62), l=(80, -30), s=0.5),
        70: K(-14, -12, -0.35, -0.2, side=8, a=(-30, 80), b=(-20, 100), l=(70, -40), s=0.65),
        76: K(-24, 6, -0.9, -0.15, side=-4, a=(-60, 26), b=(-48, 52), l=(96, -10), s=0.5),
        83: K(-20, 8, -0.95, -0.15, side=2, a=(-30, 6), b=(30, 30), l=(84, -34), s=0.35),
        91: K(-40, -6, -0.6, -0.1, side=-9, a=(-66, 24), b=(-60, 72), l=(112, -6), s=0.55),
    }, edges={31: (0, 1, 0), 38: (0, 1, 0), 70: face(-34, 100)}, blows=(38,))
    feet(c, [(11, foot(0.55, 1.35, 0, -65)), (66, None), (80, foot(0.65, 0.4, 0, -40)), (92, None), (102, HOME_R)],
         [(11, foot(-0.3, -1.3, 0, -10)), (31, None), (38, foot(-0.35, -2.55, 0, -5)), (62, None), (72, foot(-0.5, -0.9, 0, 10, 20)),
          (94, None), (105, HOME_L)])
    c.toss(37, 70, "R", "R", 2.2, 4, (1, 0, 0), (2.4, 0, -20))
    c.standing = True
    c.shut(76)
    c.spread(85)
    marks(c, windup=10, draw=13, trail_on=33, trail_off=68, recover=66)
    c.guard(108, "inout")
    return c


def x():
    """Grand Finale: two stamps that each snap the fan open, a deep coil, a spin that carries her up, the great chord with
    the fan crowning her, three verses cut in the air, the fan thrown up while she turns under it, and the dive."""
    c = Fan("x", 242)
    c.guard(0)
    c.sweep({
        0: {},
        8: K(32, -10, -0.1, 0.0, side=10, a=(-24, 74), b=(-10, 96), l=(70, -20), s=0.4),
        15: K(-38, 8, -1.2, -0.1, side=-10, a=(-84, 46), b=(-80, 62), l=(62, -48), s=0.7),
        22: K(-52, 4, -0.5, 0.05, side=4, a=(34, 24), b=(70, 50), l=(20, -10), s=0.1),
        30: K(40, 20, -1.35, -0.2, side=10, a=(-58, -30), b=(-84, -18), l=(116, 32), s=0.7, ls=0.45),
        38: K(22, 14, -1.0, -0.1, side=-6, a=(-30, 8), b=(-40, 40), l=(90, 0), s=0.5),
        43: K(-30, 24, -1.6, 0.0, side=-10, a=(-86, -34), b=(-110, -16), l=(84, 20), s=0.6, ls=0.5),
        49: K(-74, 28, -1.85, 0.15, side=-6, a=(-122, -30), b=(-148, -8), l=(68, 6), s=0.6, ls=0.5),
        56: K(-40, 12, -1.3, 0.05, a=(-100, -34), b=(-128, -16), l=(60, 10), s=0.55),
        66: K(160, 6, 0.9, 0.0, side=6, a=(-70, 0), b=(-80, 0), l=(90, 10), s=0.7, ls=0.45),
        78: K(400, -4, 1.9, 0.0, side=-4, a=(-60, 45), b=(-74, 54), l=(85, 20), s=0.7, ls=0.45),
        90: K(360, -20, 2.3, 0.1, side=8, a=(-28, 82), b=(-22, 102), l=(96, 14), s=0.7, ls=0.5),
        97: K(374, -10, 2.0, 0.1, side=-8, a=(-52, 62), b=(-78, 66), l=(92, -10), s=0.7, ls=0.45),
        104: K(346, -18, 2.3, 0.1, side=12, a=(-20, 84), b=(20, 92), l=(104, 18), s=0.65, ls=0.45),
        111: K(292, -6, 2.0, 0.15, side=-6, a=(-112, 18), b=(-140, 22), l=(20, 0), s=0.6),
        120: K(424, 14, 2.0, -0.3, side=-16, a=(-100, 2), b=(-104, -2), l=(142, 8), s=0.75, ls=0.4),
        127: K(446, 16, 1.9, -0.2, side=-18, a=(-78, -18), b=(-86, -6), l=(120, 20), s=0.45),
        135: K(338, -10, 2.1, 0.0, side=18, a=(-72, 36), b=(-86, 46), l=(50, -36), s=0.75, ls=0.4),
        143: K(348, -20, 2.3, 0.2, side=6, a=(-30, 100), b=(-40, 140), l=(60, 30), s=0.65),
        146: K(372, 6, 2.9, -0.1, a=(-44, 60), b=(-52, 80), l=(100, 30), s=0.7),
        150: K(382, 34, 2.3, -0.45, side=-6, a=(-60, -34), b=(-58, -50), l=(132, 40), s=0.75, ls=0.45),
        154: K(400, 12, 2.4, -0.2, a=(-40, 40), b=(-40, 70), l=(100, 10), s=0.6),
        160: K(540, -8, 2.3, 0.0, side=10, a=(-86, -8), b=(-90, -10), l=(86, -8), s=0.6, ls=0.4),
        166: K(670, -10, 2.5, 0.0, side=6, a=(-70, 45), b=(-70, 55), l=(80, 10), s=0.6),
        171: K(720, -16, 2.7, 0.1, a=(-28, 84), b=(-22, 100), l=(70, 25), s=0.7),
        174: K(734, -22, 2.4, 0.2, side=6, a=(-46, 112), b=(-30, 152), l=(46, 46), s=0.6),
        177: K(712, 4, 0.6, -0.2, a=(-40, 80), b=(-30, 120), l=(90, 40), s=0.7),
        180: K(684, 36, -1.7, -0.6, side=-6, a=(-12, -20), b=(-18, -12), l=(150, 28), s=0.75, ls=0.45),
        188: K(678, 42, -1.9, -0.65, side=-10, a=(-16, -30), b=(-28, -14), l=(166, 46), s=0.7, ls=0.45),
        194: K(686, 33, -1.55, -0.55, side=-4, a=(-6, -2), b=(30, 34), l=(140, 20), s=0.3),
        202: K(694, 22, -1.5, -0.45, side=4, a=(-70, -30), b=(-96, -14), l=(96, -6), s=0.5),
        214: K(704, -15, -0.7, -0.1, side=10, a=(-34, 74), b=(-28, 92), l=(76, -30), s=0.65, ls=0.4),
        221: K(694, -9, -0.9, -0.1, side=-4, a=(-20, 78), b=(12, 84), l=(72, -40), s=0.6, ls=0.4),
        230: K(704, -13, -0.7, -0.1, side=13, a=(-54, 60), b=(-66, 68), l=(84, -34), s=0.6, ls=0.4),
    }, edges={15: face(-118, 62), 30: face(-44, -18), 90: face(338, 102), 120: face(322, -2), 135: face(252, 46),
              150: face(322, -46), 180: face(666, -12), 214: face(676, 92)}, blows=(90, 120, 135, 150, 180))
    c.track("ride", [(0, 0), (54, 0), (60, 1), (174, 1), (179, 0), (242, 0)])
    feet(c, [(9, foot(0.9, -0.3, 1.3, -20)), (15, foot(1.25, -0.45, 0, -40)), (26, None), (33, foot(1.2, 0.3, 0, -35)),
             (50, foot(1.2, 0.3, 0, -35)), (58, foot(0.55, 0.3, 0.15, 0)), (76, foot(0.5, 0.2, 0.1, 0)),
             (90, foot(0.55, 1.15, 0.55, 0)), (106, foot(0.6, 1.1, 0.65, 0)), (120, foot(1.45, -0.6, 0.9, 0)),
             (135, foot(0.5, 0.3, 0.05, 0)), (148, foot(1.15, 0.85, 0.8, 0)), (160, foot(0.6, -0.6, 1.3, 0)),
             (172, foot(0.65, 1.2, 0.9, 0)), (180, foot(1.6, 0.9, 0, -55, 25)), (212, None), (222, foot(0.9, 0.4, 0, -30)),
             (232, None), (240, HOME_R)],
         [(9, foot(-0.7, -0.6, 0, 15)), (21, None), (25, foot(-0.95, -0.95, 1.3, 15)), (30, foot(-1.15, -0.95, 0, 20)),
          (50, foot(-1.15, -0.95, 0, 20)), (58, foot(-0.55, 0.0, 0.15, 0)), (76, foot(-0.45, 0.4, 0.8, 0)),
          (90, foot(-0.5, -0.75, 1.75, 0)), (106, foot(-0.5, -0.75, 1.7, 0)), (120, foot(-1.25, 0.8, 0.6, 0)),
          (135, foot(-1.5, -0.3, 0.9, 0)), (148, foot(-0.7, -1.3, 0.6, 0)), (160, foot(-0.55, -0.5, 1.4, 0)),
          (172, foot(-0.65, 0.9, 1.2, 0)), (180, foot(-1.0, -2.45, 0, 5)), (214, None), (228, HOME_L)])
    c.shut(3)
    c.spread(14)
    c.shut(21)
    c.spread(29)
    c.shut(192)
    c.spread(208)
    c.toss(153, 170, "R", "R", 4.2, 3, (1, 0, 0), (-1.5, 0, -2))
    c.standing = True
    marks(c, stamp1=15, stamp2=30, windup=30, rise=54, trail_on=55, fall=173, trail_off=184, recover=208)
    c.guard(242, "inout", turns=2)
    return c


CLIPS = {"q": q, "e": e, "r": r, "c": c, "x": x}
