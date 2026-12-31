"""Cindren's heavy greatsword, two hands: idle, walk, the five hit combo and the two air blows (night 2026-12-31).

    cd art/combat/r6
    /mnt/e/tools/fae-py/bin/python3 -B flow_gate.py check --module races6/night_greatsword.py
    /mnt/e/tools/fae-py/bin/python3 -B races6/night_greatsword_export.py

One idea a hit: overhead wheel, rising rip, level spear thrust, two turns of the millstone, the leap and anvil.
The blade is seen 1.3 times bigger in the game (Data/WeaponTypes), so it is drawn and measured that long here.
"""
import os
import sys
from math import sin, cos, tan, pi, tau, radians, degrees

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import moves6 as M
import draw6 as D
import body6 as B
import rigmath as R
from clip6 import Six, fist
from flow6 import Flow
from heavy6 import smooth, way, least_roll
from rigmath import add, mul, unit

SCALE = 1.3
M.TIPS["greatsword"] = 5.9 * SCALE
if not getattr(D, "_gs_big", False):
    D.WEAPONS["greatsword"] = [(tuple(v * SCALE for v in s), tuple(v * SCALE for v in at), c)
                               for s, at, c in D.WEAPONS["greatsword"]]
    D._gs_big = True

EDGE = (0.7, -0.5, 0.2)
# the fists before the right hip, the blade laid back over the right shoulder, left foot ahead, weight low
STANCE = {
    "hips": (0.05, -0.5, 0.05, -7, -28, 2), "head": (0, 0, 0),
    "right": fist("right", (-0.55, -0.5, -0.7), way(-128, 44), (0, -0.6, -0.8), 0.45),
    "left": fist("left", (0.3, -0.45, -0.85), way(-128, 44)),
    "right_foot": (1.0, 0.8, 0, -38), "left_foot": (-0.75, -1.0, 0, 6),
    "grip": 1, "grip_at": 0.65}


def idle():
    """He breathes under the weight: it sinks him, he shrugs it back onto the shoulder."""
    n = 180
    c = Six("idle", "greatsword", n, STANCE, loop=True)
    for f in range(0, n + 1, 3):
        a = tau * f / n
        breath, late, shift = sin(2 * a), sin(2 * a - 0.9), sin(a)
        c.key(f, "linear", hips=(0.05 + 0.1 * shift, -0.5 + 0.07 * breath, 0.05, -7 + 2 * breath, -28 + 3 * sin(a - 0.5), 2 + 2 * shift),
              head=(3 - 2.5 * breath, 7 * sin(a + 0.6), 0), grip=1, grip_at=0.65,
              right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"],
              right=fist("right", (-0.55 + 0.04 * shift, -0.5 + 0.06 * late, -0.7), way(-128 + 4 * shift, 44 + 5 * late),
                         (0, -0.6, -0.8), 0.45))
    return c


def walk():
    """A heavy march: long planted steps, the blade riding the shoulder and dropping onto it after every footfall."""
    c = M.stride("walk", 36, dict(
        home=STANCE, duty=0.4, front=-1.35, back=1.45, heel=0.75, lift=0.6, wide=0.48, high=-0.34, bounce=0.16, sway=0.12,
        lean=10, nod=2.5, twist=9, turn=-12, roll=4, drag=1.1, dip=0.09, aim=-128, rock=6, tip=42, swing=8, grip=0.65,
        look=5, across=-0.95, height=-0.62))
    return c


def flip_over(c):
    """The hit before may hold the blade as 'behind, gone over the top'. The same direction, counted from the front."""
    s = c.seam
    if s and s["tilt"] > 90:
        s["blade"], s["tilt"] = s["blade"] + 180, 180 - s["tilt"]
    if s:
        s["blade"] -= 360 * round(s["blade"] / 360)


def feet(c, rows):
    for f, right, left in rows:
        c.key(f, right_foot=right, left_foot=left)


def m1_1():
    """Wheel: the tip drops past his right heel, goes up behind him and over, and comes down on the centre line."""
    c = Flow("m1_1", "greatsword", 90, STANCE, feel="heavy")
    c.guard(0)
    c.sweep({
        0: {},
        10: dict(yaw=-66, lean=4, side=-8, x=0.2, y=-0.9, z=0.35, arm=26, lift=-20, blade=-166, tilt=2, slide=0.5, inn=0, larm=20, llift=-25, lslide=0.2),
        18: dict(yaw=-78, lean=-8, side=-6, y=-0.65, z=0.5, arm=28, lift=36, blade=-180, tilt=34, slide=0.35, inn=20),
        26: dict(yaw=-34, lean=-20, side=0, y=-0.42, z=0.35, arm=8, lift=108, blade=-180, tilt=72, slide=0.45, inn=42),
        29: dict(yaw=-6, lean=4, z=-0.45, lift=92, tilt=122, blade=-190, slide=0.6, inn=42),
        32: dict(yaw=14, lean=34, x=0, y=-1.2, z=-1.0, arm=38, lift=4, blade=-218, tilt=173, slide=0.7, inn=12),
        36: dict(yaw=20, lean=38, y=-1.36, z=-1.05, arm=40, lift=-8, blade=-224, tilt=177, slide=0.65, inn=10),
        41: dict(lean=30, y=-1.1, lift=4, blade=-222, tilt=164),
        48: dict(lean=28, y=-1.05, lift=10, tilt=154),
        56: dict(yaw=24, lean=30, side=0, y=-1.15, z=-1.05, arm=42, lift=4, blade=-220, tilt=158, slide=0.6, inn=10),
        70: dict(yaw=-8, lean=10, y=-0.75, z=-0.4, arm=34, lift=0, blade=-154, tilt=140, slide=0.4, inn=0)}, blows=(32,))
    c.key(0, grip=1, grip_at=0.65)
    c.key(3, "linear", grip=1)
    c.key(8, "inout", grip=0)
    c.key(17, grip=0)
    c.key(23, "inout", grip=1)
    c.key(60, "linear", grip=1)
    c.key(65, "inout", grip=0)
    c.key(84, grip=0)
    c.key(30, head=(-6, 0, 0))
    c.key(36, "out", head=(10, 0, 0))
    c.mark("windup", 18)
    c.mark("step", 26)
    c.mark("trail_on", 26)
    c.mark("trail_off", 37)
    c.mark("recover", 54)
    c.guard(90, "inout")
    c.step("right_foot", 21, 31, (0.9, -1.9, 0, -5), 0.7)
    c.travel(23, 33, 2.4)
    c.mark("cancel", 46)
    return c


def m1_2():
    """Rip: dragged out of the ground past his left side and torn up to the sky on the right; he rises with it."""
    c = Flow("m1_2", "greatsword", 88, STANCE, feel="heavy")
    c.start_from(m1_1(), 46)
    flip_over(c)
    c.sweep({
        0: {},
        11: dict(yaw=70, lean=30, side=10, x=-0.25, y=-1.35, z=-0.7, arm=30, lift=-14, blade=112, tilt=6, slide=0.55, inn=10),
        20: dict(yaw=94, lean=26, side=12, y=-1.45, z=-0.55, arm=34, lift=-12, blade=158, tilt=8, slide=0.5, inn=0,
                 larm=40, llift=-30, lslide=0.2),
        25: dict(yaw=52, lean=18, side=4, y=-1.15, z=-0.8, arm=24, lift=-16, blade=92, tilt=4, slide=0.65),
        29: dict(yaw=-18, lean=6, side=-4, x=0, y=-0.75, z=-1.5, arm=-4, lift=2, blade=-6, tilt=16, slide=0.7, larm=50, llift=-20),
        34: dict(yaw=-76, lean=-8, side=-10, x=0.2, y=-0.35, z=-1.3, arm=-30, lift=42, blade=-106, tilt=48, slide=0.7,
                 larm=95, llift=-8, lslide=0.35),
        52: dict(yaw=-88, lean=-12, side=-12, y=-0.5, z=-1.2, arm=-34, lift=48, blade=-128, tilt=54, slide=0.6,
                 larm=104, llift=-16)}, blows=(29,))
    c.key(0, grip=0, grip_at=0.65)
    c.key(4, "inout", grip=0)
    c.key(84, grip=0)
    c.key(20, head=(14, 0, 0))
    c.key(34, "out", head=(-12, 0, 0))
    c.mark("windup", 14)
    c.mark("step", 23)
    c.mark("trail_on", 23)
    c.mark("trail_off", 36)
    c.mark("recover", 54)
    c.guard(88, "inout")
    c.step("left_foot", 20, 29, (-0.9, -2.1, 0, -14), 0.6)
    c.step("right_foot", 31, 40, (1.0, 0.5, 0, -62), 0.15)
    c.travel(21, 30, 2.4)
    c.mark("cancel", 44)
    return c


def m1_3():
    """Piercing Ember: down out of the sky to a level blade beside his cheek, a long still aim, then all of him is a spear."""
    c = Flow("m1_3", "greatsword", 94, STANCE, feel="heavy")
    c.start_from(m1_2(), 44)
    flip_over(c)
    c.sweep({
        0: {},
        11: dict(yaw=-86, lean=-6, side=-4, x=0.2, y=-0.8, z=0.1, arm=-88, lift=30, blade=-34, tilt=22, slide=0.0, inn=0,
                 larm=10, llift=6, lslide=0.3),
        18: dict(arm=-60, lift=30, blade=-30, tilt=18),
        28: dict(yaw=-104, lean=-12, side=2, x=0.25, y=-1.15, z=0.75, arm=-52, lift=22, blade=-12, tilt=2, slide=-0.3,
                 larm=96, llift=8, lslide=0.45),
        32: dict(yaw=-62, lean=4, y=-1.0, z=0.0, arm=-58, lift=14, blade=-10, tilt=1, slide=-0.2, larm=60),
        36: dict(yaw=58, lean=30, side=0, x=0, y=-1.3, z=-1.5, arm=-80, lift=6, blade=-30, tilt=1, slide=0.7,
                 larm=124, llift=-10),
        40: dict(yaw=70, lean=34, y=-1.3, z=-1.7, arm=-84, lift=4, blade=-34, tilt=-2, larm=128, llift=-18),
        58: dict(yaw=72, lean=32, y=-1.34, z=-1.6, arm=-86, lift=2, blade=-36, tilt=0, slide=0.6, larm=130, llift=-22)},
        blows=(36,))
    c.key(0, grip=0, grip_at=0.65)
    c.mark("windup", 16)
    c.mark("step", 29)
    c.mark("trail_on", 31)
    c.mark("trail_off", 41)
    c.mark("recover", 56)
    c.guard(94, "inout")
    c.step("right_foot", 5, 16, (1.0, 1.5, 0, -72), 0.5)
    c.step("right_foot", 29, 37, (0.8, -2.5, 0, 4), 0.45)
    c.travel(29, 38, 3.4)
    c.mark("cancel", 50)
    return c


def m1_4():
    """Millstone: two whole turns. The first is a leaping reap at the chest, the second skims the floor."""
    c = Flow("m1_4", "greatsword", 106, STANCE, feel="heavy")
    c.start_from(m1_3(), 50)
    flip_over(c)
    c.sweep({
        0: {},
        15: dict(yaw=-62, lean=6, side=-10, x=0.2, y=-1.15, z=-0.2, arm=-18, lift=-8, blade=-146, tilt=12, slide=0.7, inn=0,
                 larm=10, llift=-20, lslide=0.2),
        21: dict(yaw=-70, lean=4, y=-1.2, arm=-14, blade=-156, tilt=-2),
        27: dict(yaw=62, lean=10, side=6, x=0, y=-0.45, z=-0.6, arm=-30, lift=4, blade=-34, tilt=4, slide=0.7),
        30: dict(blade=38),
        34: dict(yaw=228, lean=14, side=8, y=0.2, z=-0.7, arm=-34, lift=8, blade=130, tilt=10, slide=0.7),
        42: dict(yaw=418, lean=30, side=-4, y=-1.4, z=-1.0, arm=-30, lift=-6, blade=322, tilt=2, slide=0.7,
                 larm=80, llift=-24, lslide=0.35),
        48: dict(yaw=456, lean=28, side=-12, y=-1.4, z=-1.0, arm=-6, lift=-8, blade=462, tilt=0, slide=0.65,
                 larm=96, llift=-30),
        64: dict(yaw=458, lean=26, side=-10, y=-1.5, z=-1.0, arm=0, lift=-8, blade=490, tilt=1, slide=0.6,
                 larm=100, llift=-34)}, blows=(27, 42))
    c.key(0, grip=0, grip_at=0.65)
    c.key(100, grip=0)
    c.mark("windup", 15)
    c.mark("trail_on", 22)
    c.mark("trail_off", 48)
    c.mark("recover", 62)
    c.guard(106, "inout", turns=1)
    c.step("left_foot", 5, 15, (-0.9, -1.0, 0, -10), 0.4)
    c.step("right_foot", 12, 19, (1.0, 0.6, 0, -50), 0.3)
    c.step("right_foot", 23, 34, (0.9, -0.3, 0, 0), 1.0)
    c.step("left_foot", 25, 39, (-0.95, 0.2, 0, 0), 1.2)
    c.step("left_foot", 41, 47, (-0.9, -1.9, 0, 0), 0.3)
    c.step("right_foot", 44, 50, (1.1, 0.9, 0, -50), 0.2)
    c.key(21, ride=0, gaze=1)
    c.key(26, "inout", ride=1, gaze=0)
    c.key(33, ride=1, gaze=0)
    c.key(39, "inout", ride=0, gaze=1)
    c.travel(20, 29, 2.0)
    c.travel(33, 44, 1.6)
    c.mark("cancel", 54)
    return c


def m1_5():
    """Anvil: hauled up behind him, a leap with his whole body bent backwards, and all of it falls on one spot."""
    c = Flow("m1_5", "greatsword", 111, STANCE, feel="heavy")
    c.start_from(m1_4(), 54)
    flip_over(c)
    c.sweep({
        0: {},
        12: dict(yaw=40, lean=30, side=-4, x=0.1, y=-1.55, z=-0.7, arm=66, lift=0, blade=132, tilt=28, slide=0.7, inn=6, larm=-20, llift=-20, lslide=0.2),
        17: dict(arm=40, blade=140, tilt=55),
        23: dict(yaw=2, lean=6, side=0, x=0, y=-0.3, z=-0.4, arm=22, lift=68, blade=172, tilt=62, slide=0.4, inn=30),
        34: dict(yaw=-8, lean=-22, y=1.9, z=-0.3, arm=8, lift=112, tilt=55, slide=0.4, inn=42),
        39: dict(yaw=-10, lean=-34, y=2.35, z=-0.4, arm=8, lift=124, tilt=24, slide=0.4, inn=45),
        43: dict(yaw=-2, lean=4, y=0.9, z=-0.9, arm=14, lift=104, blade=166, tilt=108, inn=46, slide=0.6),
        46: dict(yaw=4, lean=46, y=-1.35, z=-1.4, arm=38, lift=6, blade=146, tilt=173, slide=0.7, inn=12),
        50: dict(yaw=6, lean=48, y=-1.55, z=-1.5, lift=-8, blade=140, tilt=177, slide=0.6, inn=10),
        56: dict(lean=41, y=-1.36, lift=-2, blade=142, tilt=173),
        78: dict(yaw=6, lean=46, side=0, x=0, y=-1.48, z=-1.5, arm=40, lift=-8, blade=138, tilt=176, slide=0.6, inn=10),
        94: dict(yaw=-8, lean=12, y=-0.8, z=-0.5, arm=34, lift=0, blade=154, tilt=140, slide=0.4, inn=0)}, blows=(46,))
    c.key(0, grip=0, grip_at=0.65)
    c.key(18, grip=0)
    c.key(27, "inout", grip=1)
    c.key(84, "linear", grip=1)
    c.key(89, "inout", grip=0)
    c.key(105, grip=0)
    c.key(34, head=(-14, 0, 0))
    c.key(50, "out", head=(14, 0, 0))
    c.mark("windup", 24)
    c.mark("trail_on", 40)
    c.mark("trail_off", 50)
    c.mark("recover", 74)
    c.guard(111, "inout")
    c.step("left_foot", 4, 13, (-0.95, -0.9, 0, 0), 0.3)
    c.step("right_foot", 27, 45, (1.15, 1.0, 0, -35), 1.6)
    c.step("left_foot", 29, 46, (-1.0, -1.6, 0, 0), 1.9)
    c.travel(31, 47, 3.8)
    c.mark("cancel", 65)
    return c


# ---------------------------------------------------------------- the air: drawn frame by frame round the middle of him
AIR = ("pitch", "yaw", "roll", "cx", "cy", "cz", "arm", "lift", "slide", "baz", "bel", "inn")
TUCK = ((0.55, -0.55, 1.15, 0), (-0.55, -0.15, 0.85, 0))


def whirl(c, rows, first, last):
    """rows as in Heavy.sweep, but the middle of the torso is placed (cx, cy, cz), and arm, lift, baz, bel (the fist and
    the blade) are seen by the torso, so they go round with it however it turns. bel over 90 leans over backwards."""
    tracks = {n: [(f, r[n]) for f, r in sorted(rows.items()) if n in r] or [(first, 0)] for n in AIR}
    path = []
    for f in range(first, last + 1):
        v = {n: smooth(tracks[n], f) for n in AIR}
        turn = R.ry(radians(v["yaw"])) * R.rx(-radians(v["pitch"])) * R.rz(radians(v["roll"]))
        ang = tuple(degrees(a) for a in R.to_euler(turn))
        off = R.motion((0, 0, 0, *ang)).p
        hips = (v["cx"] - off[0], v["cy"] - off[1], v["cz"] - off[2], *ang)
        torso = R.motion(hips)
        aim = torso.turn(way(v["baz"], v["bel"]))
        joint = torso.point((1.5, B.SHOULDER, 0))
        reach = unit(add(way(v["arm"], v["lift"]), (-tan(radians(v["inn"])), 0, 0)))
        hand = add(joint, mul(torso.turn(reach), B.REACH + v["slide"]))
        path.append((f, hips, torso, hand, aim))
    go = []
    for i, p in enumerate(path):
        a, b = path[max(0, i - 1)][4], path[min(len(path) - 1, i + 1)][4]
        go.append((p[0], p[4], tuple((y - x) / 2 for x, y in zip(a, b))))
    edges = least_roll(go, None, getattr(c, "edge", None))
    for (f, hips, torso, hand, aim), e in zip(path, edges):
        c.key(f, "linear", hips=hips, right=torso.inv() * R.grasp(hand, aim, e))
    c.edge = edges[-1]


def air1():
    """Wheel of Cinders: he balls up with the blade out over his head and goes head over heels twice; it lands on the second."""
    c = Six("air1", "greatsword", 69, STANCE)
    c.guard(0)
    c.key(0, grip=1, grip_at=0.65)
    c.key(3, "inout", grip=0)
    c.key(8, grip=0)
    c.key(11, "inout", grip=1)
    c.key(38, "linear", grip=1)
    c.key(42, "inout", grip=0)
    c.key(66, grip=0)
    whirl(c, {
        2: dict(pitch=-4, yaw=-30, roll=2, cx=0, cy=-0.4, cz=0, arm=30, lift=-15, slide=0.4, baz=-140, bel=40, inn=0),
        9: dict(pitch=-30, yaw=0, roll=0, cy=0.35, cz=0.3, arm=8, lift=122, slide=0.5, baz=180, bel=50, inn=42),
        13: dict(pitch=45, cy=0.7, cz=0, lift=115, bel=80),
        18: dict(pitch=215, cy=1.0, cz=-0.2, lift=104, slide=0.65, bel=100),
        24: dict(pitch=380, cy=0.95, lift=100, bel=102),
        30: dict(pitch=490, cy=0.45, cz=-0.4, lift=92, slide=0.7, bel=100),
        36: dict(pitch=625, cy=-0.1, lift=96, bel=102),
        42: dict(pitch=728, cy=-0.75, cz=-0.6, arm=30, lift=40, bel=75, inn=20),
        48: dict(pitch=750, cy=-0.75, lift=4, bel=38, inn=8),
        56: dict(pitch=744, yaw=-8, cy=-0.7, arm=38, lift=-6, bel=42, inn=0),
        62: dict(pitch=728, yaw=-22, roll=1, cy=-0.6, cz=-0.2, arm=36, lift=-20, slide=0.4, baz=215, bel=120),
    }, 2, 62)
    c.key(2, ride=0, gaze=1, right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"])
    c.key(9, "out", ride=0, right_foot=(0.9, 0.8, 0.3, -20), left_foot=(-0.7, -0.7, 0.7, 0))
    c.key(15, "inout", ride=1, gaze=0, right_foot=TUCK[0], left_foot=TUCK[1])
    c.key(37, ride=1, gaze=0, right_foot=TUCK[0], left_foot=TUCK[1])
    c.key(44, "out", ride=1, gaze=1, right_foot=(1.1, 0.9, 0.5, -30), left_foot=(-1.0, -1.3, 0.2, 0))
    c.key(56, ride=0, right_foot=(1.1, 0.9, 0, -35), left_foot=(-0.95, -1.3, 0, 0))
    c.key(9, head=(-20, 0, 0))
    c.key(20, head=(25, 0, 0))
    c.key(36, head=(10, 0, 0))
    c.key(42, "out", head=(0, 0, 0))
    c.mark("spin", 11)
    c.mark("trail_on", 12)
    c.mark("hit1", 30)
    c.mark("trail_off", 37)
    c.mark("recover", 49)
    c.guard(69, "inout")
    return c


def air2():
    """Earthsplitter: one flat turn carries the blade up, he hangs bent like a bow, then drops on one knee with all of it."""
    c = Six("air2", "greatsword", 105, STANCE)
    c.guard(0)
    c.key(0, grip=1, grip_at=0.65)
    c.key(3, "inout", grip=0)
    c.key(21, grip=0)
    c.key(26, "inout", grip=1)
    c.key(78, "linear", grip=1)
    c.key(82, "inout", grip=0)
    c.key(101, grip=0)
    whirl(c, {
        2: dict(pitch=6, yaw=-34, roll=2, cx=0, cy=-0.45, cz=0, arm=20, lift=-20, slide=0.4, baz=-140, bel=30, inn=0),
        6: dict(pitch=14, yaw=-62, roll=-8, cy=-0.55, arm=-45, lift=-6, slide=0.6, baz=-112, bel=4),
        13: dict(pitch=4, yaw=110, roll=4, cy=0.3, arm=-55, lift=0, slide=0.7, baz=-86, bel=8),
        19: dict(pitch=-6, yaw=290, roll=8, cy=0.8, arm=-30, lift=40, baz=-60, bel=34),
        25: dict(pitch=-22, yaw=360, roll=0, cy=1.05, cz=0.1, arm=8, lift=112, slide=0.45, baz=0, bel=112, inn=42),
        31: dict(pitch=-32, yaw=360, cy=1.1, lift=122, baz=0, bel=150),
        36: dict(pitch=-24, cy=1.0, cz=-0.1, lift=120, bel=140),
        40: dict(pitch=14, cy=0.35, cz=-0.6, lift=105, slide=0.65, bel=88),
        43: dict(pitch=46, yaw=364, cy=-1.0, cz=-1.0, arm=36, lift=38, slide=0.7, bel=40, inn=14),
        47: dict(pitch=56, yaw=366, cy=-1.45, cz=-1.1, lift=34, slide=0.6, bel=44),
        53: dict(pitch=50, cy=-1.32, bel=40),
        62: dict(pitch=58, yaw=370, cy=-1.5, lift=30, bel=47),
        76: dict(pitch=46, yaw=360, cy=-1.22, lift=30, bel=40),
        92: dict(pitch=14, yaw=346, roll=1, cy=-0.6, cz=-0.3, arm=36, lift=0, slide=0.4, baz=-20, bel=60, inn=0),
    }, 2, 92)
    c.key(2, ride=0, gaze=1, right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"])
    c.key(7, ride=0, right_foot=(1.0, 0.7, 0, -40), left_foot=(-0.8, -0.8, 0, 0))
    c.key(13, "out", ride=1, gaze=0, right_foot=(0.9, 0.2, 0.7, 0), left_foot=(-0.8, -0.2, 1.0, 0))
    c.key(21, ride=1, gaze=0, right_foot=(0.8, 0.4, 0.9, 0), left_foot=(-0.8, -0.2, 1.2, 0))
    c.key(31, "inout", ride=1, gaze=1, right_foot=(0.75, 1.3, 1.0, 0), left_foot=(-0.75, 0.7, 1.4, 0))
    c.key(39, ride=1, right_foot=(0.9, 0.9, 0.6, 0), left_foot=(-0.9, -0.9, 0.8, 0))
    c.key(43, "in", ride=0, right_foot=(1.1, 1.3, 0, -30), left_foot=(-1.0, -1.5, 0, 0))
    c.key(80, right_foot=(1.1, 1.3, 0, -30), left_foot=(-1.0, -1.5, 0, 0))
    c.key(10, head=(0, 0, 0))
    c.key(31, head=(-10, 0, 0))
    c.key(47, "out", head=(12, 0, 0))
    c.mark("trail_on", 6)
    c.mark("hit1", 43)
    c.mark("trail_off", 49)
    c.mark("recover", 76)
    c.guard(105, "inout", turns=1)
    return c


COMBO = {"m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
OTHERS = {"idle": idle, "walk": walk, "air1": air1, "air2": air2}
CLIPS = COMBO
