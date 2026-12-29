"""Melodin's songs. The lute lies across her body, neck up to the left, bowl at the right hip, and stays there: what moves is
the right arm, which goes over the strings on every hit, and the whole body under it.

`Song.play` takes rows like Heavy.sweep, every field runs on to its next key:
yaw, lean, side, x, y, z: the body, as in the sweep.
turn, out, slide: the right arm as a wheel at her side. turn 0 hangs down, 90 points ahead, 180 up, 270 behind; a strum down
makes it smaller. out is how far it leans away from her (minus: across the body). The strings are at STRINGS.
neck: where the left fist is and where the bowl points, seen from the chest, and which way the upper rim looks.
"""
from math import sin, cos, radians, degrees, atan2, sqrt

import body6 as B
import rigmath as R
from rigmath import CF, add, sub, mul, unit
from heavy6 import smooth
from melodin_home import HOME, WEAPON, REST, Lute

BODY = ("yaw", "lean", "side", "x", "y", "z")
SHOULDER = (1.5, B.SHOULDER, 0)


def wheel(turn, out):
    a = radians(turn)
    return unit((out, -cos(a), -sin(a)))


def neck(x, y, z, ax, ay, az, rim=(0, 1, 0.3)):
    return (x, y, z, *unit((ax, ay, az)), *rim)


def _held():
    """HOME in the numbers of a row."""
    held = HOME["left"] if isinstance(HOME["left"], CF) else R.grasp(*HOME["left"][:3])
    pick = HOME["right"] if isinstance(HOME["right"], CF) else R.grasp(*HOME["right"][:3])
    arm = sub(pick.p, SHOULDER)
    flat = sqrt(arm[1] ** 2 + arm[2] ** 2)
    return dict(neck=(*held.p, *mul(held.z, -1), *mul(held.y, -1)), turn=degrees(atan2(-arm[2], -arm[1])), out=arm[0] / flat,
                slide=R.size(arm) - B.REACH, own=1), mul(pick.z, -1)


HELD, PICK = _held()
START = {**{n: REST[n] for n in BODY}, **HELD}

# strings ahead and a little up, so the arm comes down on them from over the rim
PLAY = neck(-1.62, 0.62, -1.0, 0.78, -0.6, -0.06)
# the neck higher and the bowl lower, for a chord that is dug out of the floor; and thrown up after it
DIG = neck(-1.6, 0.95, -1.0, 0.68, -0.72, -0.08)
LIFT = neck(-1.75, 0.5, -0.95, 0.93, -0.25, -0.12)
STRINGS = dict(turn=52, out=-0.55, slide=0.55)


class Song(Lute):
    def __init__(self, name, length):
        super().__init__("melodin_" + name, WEAPON, length, HOME)
        self.guard(0)
        self.key(length, head=HOME["head"])

    def play(self, rows):
        fields = {n for r in rows.values() for n in r}
        tracks = {n: [(f, r[n]) for f, r in sorted(rows.items()) if n in r] for n in fields}
        for f in range(min(rows), max(rows) + 1):
            v = {n: smooth(t, f) for n, t in tracks.items() if n != "neck"}
            held = [smooth([(g, k[i]) for g, k in tracks["neck"]], f) for i in range(9)]
            turn = R.rx(-radians(v["lean"])) * R.rz(radians(v["side"])) * R.ry(radians(v["yaw"]))
            x, y, z = (degrees(a) for a in R.to_euler(turn))
            y += 360 * round((v["yaw"] - y) / 360)
            arm = wheel(v["turn"], v["out"])
            # the hand looks where the wheel goes, so the block keeps its sides over her head too; in HOME it lies as HOME has it
            rim = (0, sin(radians(v["turn"])), -cos(radians(v["turn"])))
            hand = unit(add(mul(PICK, v["own"]), mul(rim, 1 - v["own"])))
            self.key(f, "linear", hips=(v["x"], v["y"], v["z"], x, y, z),
                     right=R.grasp(add(SHOULDER, mul(arm, B.REACH + v["slide"])), hand, (0.4, -0.8, -0.4)),
                     left=R.grasp(held[:3], held[3:6], held[6:]))
        return self

    def feet(self, frame, ease=None, right=None, left=None, **more):
        spots = {n: v for n, v in (("right_foot", right), ("left_foot", left)) if v}
        return self.key(frame, ease, **spots, **more)

    def times(self, **marks):
        for name, f in marks.items():
            self.mark(name, f)
        return self


def rest(turns=0, body=0):
    """The last row: HOME, after so many turns of the right arm and of the whole body (to her left and up the front)."""
    return {**START, "turn": HELD["turn"] + 360 * turns, "yaw": REST["yaw"] + 360 * body}


HOME_FEET = dict(right=HOME["right_foot"], left=HOME["left_foot"])


def battle_hymn():
    """Q. A wide stand, side on like on a stage. The arm goes round once, down behind her and over the top, and falls through
    the strings with the whole body under it; then the fist goes up for everybody to see."""
    c = Song("q", 86)
    wide = dict(right=(1.25, 0.95, 0, -58), left=(-1.0, -1.25, 0, -8))
    c.play({
        0: START,
        6: dict(yaw=-28, lean=8, side=-8, x=0.1, y=-0.55, z=0.05, neck=PLAY, turn=48, out=-0.4, slide=0.4, own=0),
        11: dict(yaw=-50, lean=4, side=-8, y=-0.6, turn=-8, out=0.12, slide=0.2),
        17: dict(yaw=-66, lean=-8, side=4, y=-0.25, z=0.2, turn=-98, out=0.3, slide=0.35),
        23: dict(yaw=-74, lean=-15, side=13, x=-0.1, y=-0.02, z=0.35, neck=LIFT, turn=-172, out=0.12, slide=0.6),
        26: dict(yaw=-72, lean=-14, side=12, y=0.0, z=0.3, turn=-204, out=0.05),
        28: dict(yaw=-60, lean=0, side=0, y=-0.45, z=0.0, turn=-256, out=-0.2, slide=0.7),
        30: dict(yaw=-50, lean=14, side=-13, x=0.15, y=-0.85, z=-0.3, neck=PLAY, turn=-310, out=-0.5, slide=0.55),
        32: dict(lean=17, side=-16, y=-0.96, turn=-352, out=0.1, slide=0.6),
        34: dict(yaw=-52, lean=18, side=-17, y=-1.0, z=-0.32, turn=-384, out=0.75),
        37: dict(yaw=-52, lean=16, side=-14, y=-0.95, neck=PLAY, turn=-378, out=0.9, slide=0.5),
        40: dict(lean=2, side=2, y=-0.6, turn=-268, out=0.35),
        42: dict(yaw=-42, lean=-6, side=4, x=0.0, y=-0.32, z=0.0, neck=LIFT, turn=-192, out=0.3, slide=0.7),
        46: dict(lean=-9, side=5, y=-0.3, turn=-184, out=0.25),
        60: dict(yaw=-38, lean=-7, side=4, y=-0.42, neck=LIFT, turn=-187, out=0.27, slide=0.6),
        73: dict(yaw=-28, lean=5, side=-3, y=-0.5, turn=-262, out=0.1, slide=0.2, own=0),
        86: rest(-1)})
    c.feet(3, **HOME_FEET).feet(11, **wide).feet(66, **wide).feet(74, right=HOME["right_foot"], left=wide["left"])
    c.feet(76, right=HOME["right_foot"], left=wide["left"]).feet(84, **HOME_FEET)
    c.key(24, head=(-10, 0, 0)).key(31, "linear", head=(12, 0, 0)).key(37, head=(12, 0, 0)).key(44, "out", head=(-16, 0, 0))
    c.key(60, head=(-14, 0, 0)).key(80, head=HOME["head"])
    return c.times(windup=12, trail_on=25, hit1=30, trail_off=33, rally=42, recover=58)


def allegro():
    """E. A jig: down on the right heel, over on the left with the right leg thrown out, a deep knee and a leap with both
    heels clicked at her side. The hand goes down, up, and up out of the last strum over her head."""
    c = Song("e", 103)
    c.play({
        0: START,
        7: dict(yaw=2, lean=-6, side=9, x=-0.15, y=0.08, z=0.0, neck=LIFT, turn=128, out=0.0, slide=0.4, own=0),
        10: dict(yaw=0, lean=-6, side=9, y=0.1, turn=136, out=-0.05),
        14: dict(yaw=-44, lean=10, side=-13, x=0.45, y=-0.8, z=-0.1, neck=PLAY, turn=50, out=-0.5, slide=0.55),
        16: dict(turn=8, out=0.1),
        18: dict(yaw=-48, lean=12, side=-15, x=0.48, y=-0.88, neck=PLAY, turn=-22, out=0.35, slide=0.4),
        23: dict(yaw=-20, lean=0, side=0, x=0.1, y=0.0, turn=-26, out=0.3, slide=0.3),
        26: dict(yaw=4, turn=-6, out=0.0, slide=0.4),
        29: dict(yaw=20, lean=-4, side=14, x=-0.45, y=-0.55, z=-0.15, neck=PLAY, turn=54, out=-0.5, slide=0.6),
        31: dict(turn=112, out=-0.1),
        34: dict(yaw=24, lean=-7, side=16, x=-0.48, y=-0.62, neck=LIFT, turn=158, out=0.25, slide=0.6),
        37: dict(turn=150, out=0.4),
        46: dict(yaw=-30, lean=15, side=-4, x=0.05, y=-0.95, z=0.05, neck=PLAY, turn=-38, out=0.45, slide=0.3),
        49: dict(yaw=-32, lean=17, y=-1.0, turn=-52, out=0.35),
        53: dict(yaw=-24, lean=8, side=2, y=0.1, neck=PLAY, turn=-22, out=0.0),
        56: dict(yaw=-20, lean=0, side=12, y=1.6),
        59: dict(yaw=-14, lean=-3, side=25, x=-0.15, y=2.4, z=0.0, neck=PLAY, turn=55, out=-0.45, slide=0.6),
        61: dict(turn=118, out=0.0, side=29),
        64: dict(yaw=-14, lean=-6, side=30, x=-0.15, y=2.5, neck=LIFT, turn=166, out=0.4, slide=0.7),
        67: dict(side=20, y=1.7, turn=160, out=0.5),
        71: dict(yaw=-24, lean=6, side=0, x=0.05, y=-0.35, turn=120, out=0.6, slide=0.4),
        76: dict(yaw=-30, lean=15, side=-6, y=-0.98, neck=PLAY, turn=66, out=0.5, slide=0.2, own=0),
        88: dict(yaw=-20, lean=0, side=2, y=-0.15),
        103: rest()})
    c.feet(1, **HOME_FEET)
    c.feet(8, right=(1.0, -0.2, 0.75, -24), left=(-0.7, -0.4, 0, 10))
    c.feet(14, "in", right=(1.1, -0.45, 0, -36), left=(-1.15, -0.55, 0.95, 24))
    c.feet(18, right=(1.1, -0.45, 0, -36), left=(-1.35, -0.6, 1.15, 26))
    c.feet(23, right=(1.0, -0.4, 0.3, -24), left=(-0.9, -0.4, 0.5, 14))
    c.feet(29, "in", right=(1.75, -1.0, 0.95, -20), left=(-0.75, 0.1, 0, 30))
    c.feet(35, right=(1.85, -1.1, 1.1, -20), left=(-0.75, 0.1, 0, 30))
    c.feet(43, right=(0.95, 0.35, 0, -34), left=(-0.75, 0.1, 0, 26))
    c.feet(51, right=(0.95, 0.35, 0, -34), left=(-0.75, 0.1, 0, 26), ride=0)
    c.feet(54, "linear", right=(0.6, 0.3, 0.1, -20), left=(-0.6, 0.0, 0.1, 10), ride=1)
    c.feet(56, right=(1.7, 0.1, 0.5, -10), left=(-0.3, 0.1, 0.1, 10))
    c.feet(59, "in", right=(2.15, 0.1, 0.8, -10), left=(1.15, 0.1, 0.45, 10))
    c.feet(64, right=(2.3, 0.1, 1.1, -10), left=(0.75, 0.1, 0.2, 10), ride=1)
    c.feet(71, "inout", right=(0.95, 0.4, 0, -34), left=(-0.8, -0.5, 0, 14), ride=0)
    c.feet(84, right=(0.95, 0.4, 0, -34), left=(-0.8, -0.5, 0, 14)).feet(94, **HOME_FEET)
    c.key(10, head=(-6, 0, 6)).key(16, head=(6, 0, -8)).key(31, head=(-4, 0, 8)).key(47, head=(8, 0, 0)).key(61, "out", head=(-10, 0, -10))
    c.key(76, head=(6, 0, 0))
    return c.times(windup=8, trail_on=9, hit1=14, hit2=29, hit3=59, trail_off=62, land=71, recover=76)


# the lute hangs low while a finger is on her lips; the neck close to the cheek while she rocks it
HUSH = neck(-1.85, 0.35, -0.85, 0.72, -0.68, -0.1)
CRADLE = neck(-1.5, 1.0, -1.0, 0.72, -0.68, -0.1, (0, 1, 0.5))


def lullaby():
    """R. A waltz, all slow: she rocks to the left, lets the hand fall through the strings to the right, goes round once on
    her toes with the arm out, and sinks into a curtsy with the last chord. Then a finger on her lips."""
    c = Song("r", 125)
    c.play({
        0: START,
        18: dict(yaw=16, lean=-3, side=13, x=-0.6, y=-0.5, z=0.05, neck=CRADLE, turn=122, out=-0.15, slide=0.3, own=0),
        24: dict(yaw=20, lean=-4, side=15, x=-0.66, y=-0.55, turn=132, out=-0.1),
        29: dict(yaw=2, side=6, x=-0.2, y=-0.35, turn=100, out=-0.35),
        34: dict(yaw=-26, lean=6, side=-8, x=0.4, y=-0.6, z=-0.1, neck=PLAY, turn=52, out=-0.5, slide=0.5),
        38: dict(turn=22, out=0.25, slide=0.45),
        44: dict(yaw=-42, lean=5, side=-13, x=0.55, y=-0.72, neck=PLAY, turn=34, out=1.0, slide=0.5),
        48: dict(yaw=-62, lean=2, side=-8, x=0.5, y=-0.4, neck=LIFT, turn=52, out=1.5),
        56: dict(yaw=-190, lean=0, side=0, x=0.35, y=0.12, z=-0.1, neck=LIFT, turn=74, out=1.7, slide=0.6),
        66: dict(yaw=-336, x=0.2, y=0.14, turn=110, out=1.0),
        72: dict(yaw=-388, lean=-4, side=4, x=0.1, y=-0.05, neck=LIFT, turn=134, out=0.0, slide=0.5),
        75: dict(yaw=-398, lean=0, y=-0.3, turn=120, out=-0.1),
        79: dict(yaw=-408, lean=16, side=-8, x=0.1, y=-0.85, z=-0.1, neck=PLAY, turn=50, out=-0.5, slide=0.55),
        82: dict(turn=14, out=0.4),
        86: dict(yaw=-410, lean=19, side=-11, y=-1.08, turn=22, out=1.9, slide=0.65),
        89: dict(lean=18, y=-1.08, neck=PLAY, turn=40, out=1.8),
        93: dict(yaw=-392, lean=9, side=-2, y=-1.0, turn=100, out=-0.1, slide=0.6),
        96: dict(yaw=-388, lean=6, side=3, y=-0.98, neck=HUSH, turn=117, out=-1.0, slide=0.7),
        107: dict(yaw=-386, lean=5, side=5, y=-1.02, neck=HUSH, turn=117, out=-1.0, slide=0.7, own=0),
        113: dict(lean=3, y=-0.5, turn=96, out=-0.5, slide=0.4),
        125: rest(0, -1)})
    c.feet(3, right=HOME["right_foot"], left=HOME["left_foot"])
    c.feet(14, right=HOME["right_foot"], left=(-1.35, -0.35, 0, 20))
    c.feet(24, right=(0.6, 0.35, 0, -30, 26), left=(-1.35, -0.35, 0, 20)).feet(33, right=(1.15, -0.2, 0, -34), left=(-1.2, -0.3, 0, 22, 10))
    c.feet(45, right=(1.15, -0.2, 0, -34), left=(-1.2, -0.3, 0, 22, 34), ride=0)
    c.feet(52, "inout", right=(0.35, 0.0, 0.0, 0), left=(-0.55, 0.7, 0.45, 10), ride=1)
    c.feet(66, right=(0.35, 0.0, 0.0, 0), left=(-0.55, 0.6, 0.5, 10), ride=1)
    c.feet(77, "inout", right=(0.85, -0.75, 0, -34), left=(0.15, 1.15, 0, 20, 30), ride=0)
    c.feet(106, right=(0.85, -0.75, 0, -34), left=(0.15, 1.15, 0, 20, 30)).feet(113, right=(0.85, -0.75, 0, -34), left=(-0.7, 0.5, 0.25, 18)).feet(119, right=(0.85, -0.75, 0, -34), left=HOME["left_foot"])
    c.feet(125, **HOME_FEET)
    c.key(20, head=(6, 0, 12)).key(40, head=(6, 0, -10)).key(46, "linear", gaze=1).key(52, "linear", gaze=0).key(64, "linear", gaze=0)
    c.key(73, "linear", gaze=1, head=(0, 0, 0)).key(84, head=(12, 0, -4)).key(97, head=(2, 0, 9)).key(107, head=(4, 0, 11))
    return c.times(windup=18, trail_on=28, hit1=34, turn=46, hit2=79, trail_off=83, hush=93, recover=105)


# upright in the outstretched fist, strings to the foe: the lute gets there without turning in the fist.
# And thrown forward by the shot
BOW = neck(-3.0, 0.62, -0.12, 0.04, 1, 0.02, (0, 0, 1))
SHOT = neck(-3.35, 0.55, -0.05, -0.62, 0.78, 0.05, (0, 0, 1))


def arrow_of_song():
    """C. Side on, the lute upright in the outstretched fist like a bow. The hand draws the string back past the chin, all
    the weight goes to the back foot, she holds her breath, and lets go into a long lunge."""
    c = Song("c", 108)
    c.play({
        0: START,
        6: dict(yaw=-48, lean=2, side=0, x=0.1, y=-0.35, z=0.05, neck=neck(-2.1, 0.6, -1.25, 0.7, 0.7, -0.1, (-0.5, 0.5, 0.7)),
                turn=80, out=-0.6, slide=0.4, own=0),
        13: dict(yaw=-80, lean=0, y=-0.55, z=0.0, neck=BOW, turn=96, out=-1.55, slide=0.6),
        15: dict(turn=96, out=-1.5),
        26: dict(yaw=-88, lean=-9, y=-0.85, z=0.45, turn=96, out=0.35, slide=0.35),
        35: dict(yaw=-90, lean=-12, side=0, x=0.05, y=-0.92, z=0.6, neck=BOW, turn=96, out=0.75, slide=0.4),
        36: dict(turn=96, out=0.8),
        38: dict(yaw=-86, lean=8, y=-1.05, z=-0.35, neck=SHOT, turn=92, out=3.2, slide=0.6),
        41: dict(yaw=-84, lean=15, y=-1.2, z=-0.6, neck=neck(-3.4, 0.5, -0.05, -0.9, 0.42, 0.05, (0, 0, 1)), turn=80, out=5.0, slide=0.7),
        50: dict(lean=16, y=-1.28, z=-0.64, neck=SHOT, turn=76, out=5.0),
        66: dict(yaw=-82, lean=13, y=-1.22, z=-0.6, neck=SHOT, turn=70, out=3.5, slide=0.5),
        80: dict(yaw=-56, lean=5, y=-0.6, z=-0.15, neck=neck(-2.7, 0.6, -0.9, 0.0, 1, 0.0, (0, 0, 1)), turn=62, out=0.8, slide=0.1),
        91: dict(yaw=-32, lean=2, y=-0.35, z=0.05, neck=neck(-2.1, 0.5, -1.25, 0.74, 0.67, -0.1, (-0.5, 0.5, 0.7)), turn=60, out=0.2, own=0),
        108: rest()})
    stand = dict(right=(0.35, 1.25, 0, -72), left=(-0.2, -1.5, 0, -6))
    long = dict(right=(0.35, 1.45, 0, -72, 24), left=(-0.2, -2.35, 0, -6))
    c.feet(1, **HOME_FEET).feet(9, **stand).feet(34, **stand).feet(38, "in", **long).feet(68, **long)
    c.feet(80, right=HOME["right_foot"], left=long["left"]).feet(82, right=HOME["right_foot"], left=long["left"]).feet(94, **HOME_FEET)
    c.key(12, head=(0, 0, 0)).key(35, head=(-2, 0, -6)).key(40, "out", head=(4, 0, 0)).key(66, head=(4, 0, 0))
    return c.times(windup=10, draw=13, trail_on=36, hit1=38, trail_off=42, recover=66)


def grand_finale():
    """X. Two stamps, a deep knee, and one turn that carries her up. The great chord at the top, three more swaying in the
    air (down, up, down), a last wheel of the arm while everything waits; then she falls with it onto wide knees, and
    leans back with the fist at the sky."""
    c = Song("x", 242)
    sky = neck(-1.7, 1.15, -0.75, 0.74, -0.62, -0.12)
    c.play({
        0: START,
        9: dict(yaw=-6, lean=-8, side=10, x=-0.2, y=0.05, z=0.05, neck=LIFT, turn=150, out=0.1, slide=0.5, own=0),
        15: dict(yaw=-42, lean=12, side=-12, x=0.4, y=-0.85, z=-0.1, neck=PLAY, turn=52, out=-0.5, slide=0.55),
        18: dict(yaw=-44, lean=13, side=-13, x=0.42, y=-0.92, turn=-6, out=0.3),
        25: dict(yaw=-18, lean=-8, side=-8, x=0.2, y=0.05, neck=LIFT, turn=146, out=0.6),
        30: dict(yaw=12, lean=12, side=12, x=-0.4, y=-0.85, neck=PLAY, turn=52, out=-0.5, slide=0.55),
        33: dict(yaw=14, lean=13, side=13, x=-0.42, y=-0.92, turn=-10, out=0.3),
        46: dict(yaw=34, lean=17, side=3, x=-0.05, y=-1.15, z=0.0, neck=PLAY, turn=-52, out=0.5, slide=0.3),
        53: dict(yaw=38, lean=18, side=3, y=-1.18, neck=PLAY, turn=-58, out=0.5),
        58: dict(yaw=10, lean=4, side=0, x=0, y=0.1, neck=LIFT, turn=-10, out=0.8),
        66: dict(yaw=-140, lean=0, y=2.2, turn=60, out=1.4, slide=0.5),
        76: dict(yaw=-320, y=3.5, neck=LIFT, turn=120, out=0.8, slide=0.6),
        83: dict(yaw=-398, lean=-18, side=12, y=4.0, z=0.15, neck=LIFT, turn=176, out=0.1, slide=0.7),
        86: dict(yaw=-402, lean=-20, side=13, y=4.05, turn=186, out=0.05),
        88: dict(lean=-6, side=2, turn=112, out=-0.2),
        90: dict(yaw=-396, lean=12, side=-10, y=3.8, z=-0.1, neck=sky, turn=52, out=-0.5, slide=0.55),
        93: dict(lean=6, side=-6, y=3.75, turn=-10, out=0.4),
        97: dict(yaw=-396, lean=-4, side=0, y=3.8, turn=30, out=1.9, slide=0.7),
        102: dict(yaw=-392, lean=-12, side=5, y=3.88, neck=sky, turn=128, out=1.1),
        109: dict(yaw=-390, lean=-14, side=6, y=3.9, turn=140, out=0.85),
        116: dict(yaw=-376, lean=-8, side=12, x=-0.3, y=3.8, neck=LIFT, turn=142, out=0.0, slide=0.5),
        120: dict(yaw=-404, lean=9, side=-16, x=0.35, y=3.5, neck=PLAY, turn=52, out=-0.5, slide=0.55),
        122: dict(turn=6, out=0.1),
        125: dict(yaw=-408, lean=11, side=-18, x=0.4, y=3.45, turn=-24, out=0.4),
        129: dict(turn=-26, out=0.3),
        135: dict(yaw=-350, lean=-6, side=17, x=-0.35, y=3.7, neck=LIFT, turn=56, out=-0.5, slide=0.55),
        137: dict(turn=116, out=-0.1),
        140: dict(yaw=-346, lean=-9, side=19, x=-0.4, y=3.8, turn=166, out=0.2, slide=0.7),
        145: dict(yaw=-360, lean=-10, side=12, y=3.9, turn=172, out=0.1),
        150: dict(yaw=-408, lean=17, side=-10, x=0.1, y=3.55, z=-0.1, neck=DIG, turn=52, out=-0.5, slide=0.55),
        152: dict(turn=6, out=0.1),
        155: dict(lean=19, side=-12, y=3.5, turn=-36, out=0.35, slide=0.5),
        162: dict(yaw=-424, lean=-4, side=6, x=0, y=4.4, z=0.15, turn=-120, out=0.3),
        168: dict(yaw=-430, lean=-19, side=14, y=4.8, z=0.25, neck=sky, turn=-176, out=0.08, slide=0.7),
        174: dict(yaw=-431, lean=-22, side=15, y=4.85, turn=-188, out=0.05),
        177: dict(lean=-8, side=5, y=2.7, turn=-206),
        179: dict(yaw=-414, lean=12, side=-6, y=0.0, turn=-268, out=-0.25),
        180: dict(yaw=-408, lean=20, side=-12, x=0.1, y=-0.95, z=-0.3, neck=PLAY, turn=-310, out=-0.5, slide=0.55),
        182: dict(lean=20, side=-16, y=-1.1, turn=-354, out=0.2, slide=0.65),
        184: dict(yaw=-409, lean=21, side=-17, y=-1.16, turn=-384, out=0.9, slide=0.7),
        190: dict(lean=20, side=-15, y=-1.2, neck=PLAY, turn=-376, out=1.1),
        193: dict(yaw=-400, lean=4, side=-2, y=-1.2, turn=-320, out=1.9),
        197: dict(yaw=-388, lean=-15, side=7, x=0, y=-1.12, z=0.05, neck=sky, turn=-216, out=0.75, slide=0.7),
        201: dict(lean=-18, side=8, turn=-208, out=0.65),
        212: dict(yaw=-386, lean=-17, side=8, y=-1.17, neck=sky, turn=-210, out=0.65, slide=0.65),
        226: dict(yaw=-388, lean=6, side=-2, x=0.1, y=-0.65, neck=LIFT, turn=-250, out=0.2, slide=0.2, own=0),
        242: rest(-1, -1)})
    # the stamps
    c.feet(2, **HOME_FEET)
    c.feet(9, right=(0.95, -0.5, 1.15, -20), left=HOME["left_foot"]).feet(15, "in", right=(1.15, -0.4, 0, -36), left=(-0.75, -0.7, 0, 14))
    c.feet(18, right=(1.15, -0.4, 0, -36), left=(-0.75, -0.7, 0, 14)).feet(25, right=(1.1, -0.35, 0, -36), left=(-0.95, -0.95, 1.15, 14))
    c.feet(30, "in", right=(1.1, -0.35, 0, -36), left=(-1.2, -0.75, 0, 26)).feet(38, right=(1.1, -0.35, 0, -36), left=(-1.2, -0.75, 0, 26))
    c.feet(45, right=(0.9, 0.3, 0, -20), left=(-1.0, -0.45, 0, 26)).feet(56, right=(0.9, 0.3, 0, -20), left=(-1.0, -0.45, 0, 26), ride=0)
    # in the air: one leg long, one drawn up, and they change with every chord
    c.feet(60, "linear", right=(0.55, 0.2, 0.05, 0), left=(-0.5, 0.1, 0.05, 0), ride=1)
    c.feet(70, right=(0.45, 0.2, 0.0, 0), left=(-0.4, 0.5, 0.7, 0)).feet(84, right=(0.6, 1.1, 0.6, 0), left=(-0.6, 0.8, 0.9, 0))
    c.feet(90, "in", right=(1.5, 0.3, 0.4, 0), left=(-1.25, -0.5, 0.45, 0)).feet(106, right=(1.6, 0.3, 0.45, 0), left=(-1.4, -0.3, 0.5, 0))
    c.feet(120, "in", right=(0.65, 0.2, 0.0, 0), left=(-1.45, 0.2, 0.7, 0)).feet(127, right=(0.65, 0.2, 0.0, 0), left=(-1.5, 0.2, 0.75, 0))
    c.feet(135, "in", right=(1.5, 0.1, 0.7, 0), left=(-0.55, 0.3, 0.05, 0)).feet(141, right=(1.55, 0.1, 0.75, 0), left=(-0.55, 0.3, 0.05, 0))
    c.feet(150, "in", right=(1.3, 0.7, 0.35, 0), left=(-1.3, -0.5, 0.35, 0)).feet(156, right=(1.3, 0.7, 0.35, 0), left=(-1.3, -0.5, 0.35, 0))
    c.feet(168, right=(0.6, 1.25, 0.8, 0), left=(-0.6, 0.9, 1.1, 0)).feet(176, right=(0.65, 1.2, 0.8, 0), left=(-0.65, 0.9, 1.0, 0), ride=1)
    down = dict(right=(1.65, 0.95, 0, -58), left=(-1.15, -1.75, 0, -4))
    c.feet(180, "linear", **down, ride=0).feet(214, **down).feet(223, right=down["right"], left=HOME["left_foot"])
    c.feet(225, right=down["right"], left=HOME["left_foot"]).feet(236, **HOME_FEET)
    c.key(9, head=(-6, 0, 4)).key(16, head=(8, 0, 0)).key(25, head=(-6, 0, -4)).key(31, head=(8, 0, 0)).key(50, head=(8, 0, 0))
    c.key(57, "linear", gaze=1).key(62, "linear", gaze=0).key(76, "linear", gaze=0).key(83, "linear", gaze=1)
    c.key(85, head=(-14, 0, 0)).key(91, "linear", head=(10, 0, 0)).key(104, head=(-14, 0, 6)).key(121, head=(8, 0, -8)).key(136, head=(-4, 0, 8))
    c.key(151, head=(12, 0, 0)).key(170, head=(-16, 0, 0)).key(181, "linear", head=(14, 0, 0)).key(189, head=(14, 0, 0))
    c.key(197, "out", head=(-20, 0, 4)).key(212, head=(-18, 0, 4)).key(234, head=HOME["head"])
    return c.times(stamp1=15, stamp2=30, windup=30, rise=54, hit1=90, hit2=120, hit3=135, hit4=150, fall=173, trail_on=174, hit5=180,
                   trail_off=183, recover=208)


CLIPS = {"q": battle_hymn, "e": allegro, "r": lullaby, "c": arrow_of_song, "x": grand_finale}
