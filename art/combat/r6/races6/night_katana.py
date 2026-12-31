"""Umbral's one handed katana: ready, idle, walk, the five hit combo and the two air blows (night 2026-12-31).

    cd art/combat/r6
    /mnt/e/tools/fae-py/bin/python3 -B flow_gate.py check --module races6/night_katana.py --clips m1_1,m1_2,m1_3,m1_4,m1_5
    /mnt/e/tools/fae-py/bin/python3 -B races6/night_katana_look.py film|air|idle
    /mnt/e/tools/fae-py/bin/python3 -B races6/night_katana_export.py

One idea a hit: the draw cut off the hip, the rising backhand, the turn that falls onto one knee, the rip and the long
thrust, the vanishing cross with the blade put away after it. Reference: docs/combat/motion/katana.md.
STANCE is also where night_katana_finish.py starts and ends.
"""
import os
import sys
from math import sin, cos, tan, pi, tau, radians, degrees, sqrt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import moves6 as M
import draw6 as D
import body6 as B
import rigmath as R
from clip6 import Six, fist
from flow6 import Flow
from heavy6 import smooth, way, least_roll
from rigmath import add, sub, mul, move, unit, clamp

# from the fist to the point (Data/HeldWeapons.edges.katana)
TIP = 5.1
FLOOR_TIP = -2.85
M.TIPS["katana"] = TIP
STEEL, EDGE_WHITE, BRASS, BLACK, SAYA_RED = (178, 184, 200), (236, 240, 250), (206, 160, 76), (40, 36, 48), (52, 30, 74)
D.WEAPONS["katana"] = [
    ((.12, .36, 1.6), (0, 0, -1.5), STEEL), ((.12, .34, 1.5), (0, .07, -3.0), STEEL), ((.1, .3, 1.4), (0, .2, -4.4), EDGE_WHITE),
    ((.55, .6, .14), (0, 0, -.68), BRASS), ((.24, .28, 1.3), (0, 0, .02), BLACK)]
# where Body6 wears the scabbard, as seen by the torso (Data/WeaponTypes.katana.sheath)
SCABBARD = R.grasp((-1.15, -0.65, -0.55), unit((0, -0.3, 0.95)), (0, 1, 0))
if not getattr(D.Shot, "_saya", False):
    _body = D.Shot.body

    def _with_scabbard(self, parts, weapon, black=False):
        _body(self, parts, weapon, black)
        if weapon == "katana":
            self.box(parts["Torso"] * SCABBARD * move(0, 0, -2.6), (.22, .44, 3.9), SAYA_RED)

    D.Shot.body, D.Shot._saya = _with_scabbard, True

# the left fist on the mouth of the scabbard (from its shoulder)
MOUTH_WAY, MOUTH_SLIDE = (0.3, -1.12, -0.78), 0.1
# right side ahead, weight low, the point low ahead of the front knee, the left thumb on the guard of the scabbard
STANCE = {
    "hips": (0.05, -0.58, 0.05, -11, 26, 0), "head": (0, 0, 0),
    "right": fist("right", way(6, -48), way(-40, -19), (0, -1, 0), 0.15),
    "left": fist("left", MOUTH_WAY, (0, -0.3, 0.95), (0, -1, 0), MOUTH_SLIDE),
    "right_foot": (0.8, -1.05, 0, -6), "left_foot": (-0.9, 0.85, 0, 42)}
# the left arm in a sweep row: on the scabbard
SAYA = dict(larm=-21, llift=-53, lslide=0.1)


class Kata(Flow):
    """A Flow with a scabbard: from one frame to another the blade is in it, not in the hand."""

    def __init__(self, name, length, loop=False, feel="light"):
        super().__init__(name, "katana", length, STANCE, loop=loop, feel=feel)
        self.sheathed = []
        # the frames in which the point may not go into the floor (in the air it may be anywhere)
        self.floor = (0, 10000)

    def sheathe(self, start, end):
        self.sheathed.append((start, end))
        self.mark("click", start)
        self.made = None
        return self

    def sample(self, frame, resolved=True):
        """The point never goes into the floor: it rides along it instead."""
        pose = super().sample(frame, resolved)
        if not resolved:
            return pose
        r = pose["right"]
        if self.floor[0] <= frame <= self.floor[1] and r.point((0, 0, -TIP))[1] < FLOOR_TIP:
            d = mul(r.z, -1)
            y = clamp((FLOOR_TIP - r.p[1]) / TIP, -0.99, 0.99)
            flat = unit((d[0], 0, d[2]))
            k = sqrt(1 - y * y)
            pose["right"] = (B.carried(d, (flat[0] * k, y, flat[2] * k)) * r.rot()).at(r.p)
        return pose

    def frames(self):
        fresh = not getattr(self, "made", None)
        out = super().frames()
        if fresh:
            for start, end in self.sheathed:
                for f in range(start, end + 1):
                    # the guard snaps in over two frames, and leaves the mouth the same way
                    w = min(1.0, (f - start + 1) / 2, (end - f + 1) / 3)
                    saya = out[f]["Torso"] * SCABBARD
                    held = out[f]["RW"]
                    out[f]["RW"] = R.from_quat(R.slerp(held.quat(), saya.quat(), w), add(mul(held.p, 1 - w), mul(saya.p, w)))
                    out[f]["hold"]["RW"] = "N"
        return out


def feet(c, rows):
    """(frame, right foot, left foot[, ride])"""
    for f, right, left, *ride in rows:
        more = dict(ride=ride[0]) if ride else {}
        c.key(f, "inout", right_foot=right, left_foot=left, **more)


def idle():
    """Waiting to draw: he breathes down into the front knee, and once lifts the blade to look along it."""
    n = 180
    c = Kata("umbral_idle", n, loop=True)
    look = [(0, 0), (86, 0), (108, 1), (132, 1.06), (152, 0), (n, 0)]
    for f in range(0, n + 1, 3):
        a = tau * f / n
        breath, late, w = sin(2 * a), sin(2 * a - 0.9), max(0, smooth(look, f))
        c.key(f, "linear", grip=0, ride=0, gaze=1,
              hips=(0.05 + 0.09 * sin(a), -0.58 + 0.07 * breath, 0.05 - 0.05 * w, -11 + 1.8 * breath + 4 * w,
                    26 + 3 * sin(a - 0.5) - 14 * w, 1.5 * sin(a)),
              head=(2 - 2 * breath + 6 * w, 5 * sin(a + 0.6) - 14 * w, 0),
              right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"],
              right=fist("right", way(6 + 24 * w, -48 + 34 * w + 3 * late), way(-40 + 102 * w, -19 + 47 * w + 4 * late),
                         (0, -1, 0), 0.15),
              left=fist("left", MOUTH_WAY, (0, -0.3, 0.95), (0, -1, 0), MOUTH_SLIDE + 0.03 * breath))
    return c


def walk():
    """A prowl: low and level, the blade trailing behind the right leg, the left hand riding the scabbard."""
    n = 32
    c = M.stride("umbral_walk", n, dict(
        weapon="katana", home=STANCE, duty=0.36, front=-1.3, back=1.4, heel=0.6, lift=0.45, wide=0.42, high=-0.46,
        bounce=0.09, sway=0.08, lean=17, nod=1.5, twist=10, turn=8, roll=2, drag=0.9, dip=0, aim=0, rock=0, tip=0, swing=0,
        grip=0, look=8))
    for f in range(n + 1):
        a = tau * f / n
        swing, sink = cos(a - 0.5), cos(2 * a - 2.9)
        c.key(f, "linear", grip=0,
              right=fist("right", way(-38 + 7 * swing, -50 - 3 * sink), way(-163 + 8 * swing, -5 - 5 * sink), (0, -1, 0), 0.2),
              left=fist("left", MOUTH_WAY, (0, -0.3, 0.95), (0, -1, 0), MOUTH_SLIDE))
    return c


def m1_1():
    """Slit, the draw cut: the hilt goes to the left hip, the whole body winds on it, and one flat line opens to the
    right while the left hand drags the scabbard back."""
    c = Kata("umbral_m1_1", 46)
    c.guard(0)
    c.sweep({
        0: dict(SAYA),
        5: dict(yaw=52, lean=18, side=-4, x=0, y=-1.0, z=0.15, arm=40, lift=-24, blade=188, tilt=-20, slide=0.65, inn=0, **SAYA),
        9: dict(yaw=66, lean=22, side=-5, y=-1.15, z=0.25, arm=70, lift=-18, blade=196, tilt=-9, slide=0.7, **SAYA),
        11: dict(yaw=22, lean=17, y=-1.15, z=-0.5, arm=35, lift=-12, blade=80, tilt=8, slide=0.7, larm=10, llift=-48),
        12: dict(yaw=-26, lean=16, side=0, y=-1.12, z=-0.8, arm=-2, lift=-3, blade=-36, tilt=0, slide=0.7,
                 larm=52, llift=-38, lslide=0.3),
        15: dict(yaw=-58, lean=12, side=5, y=-1.05, z=-0.95, arm=-48, lift=4, blade=-108, tilt=5, larm=82, llift=-28, lslide=0.4),
        24: dict(yaw=-66, lean=14, side=6, x=0.05, y=-1.12, z=-0.95, arm=-56, lift=2, blade=-122, tilt=2, slide=0.65,
                 larm=88, llift=-30, lslide=0.4)}, blows=(12,))
    c.key(12, head=(6, 0, 0))
    c.step("right_foot", 6, 12, (0.75, -2.35, 0, 2), 0.35)
    c.step("left_foot", 12, 17, (-0.95, 0.75, 0, 55), 0.2)
    c.travel(6, 13, 2.2)
    c.mark("trail_on", 9)
    c.mark("trail_off", 17)
    c.mark("recover", 27)
    c.guard(46, "inout")
    return c


def m1_2():
    """Backfang, the rising backhand: he folds over the point behind him, then all of him stands up through the cut and
    ends on one long line from the back toe to the tip."""
    c = Kata("umbral_m1_2", 46)
    c.start_from(m1_1(), 19)
    c.sweep({
        0: {},
        4: dict(yaw=-70, lean=26, side=8, y=-1.28, z=-0.85, arm=-52, lift=-34, blade=-142, tilt=-20, slide=0.45,
                larm=44, llift=-16, lslide=0.3),
        7: dict(yaw=-62, lean=25, side=8, y=-1.36, z=-0.95, arm=-44, lift=-44, blade=-128, tilt=-24, slide=0.3),
        9: dict(yaw=-22, lean=17, side=2, y=-1.0, z=-1.1, arm=-22, lift=-20, blade=-48, tilt=-6, slide=0.5),
        10: dict(yaw=6, lean=7, side=0, y=-0.65, z=-1.2, arm=-14, lift=14, blade=30, tilt=26, slide=0.7, larm=60, llift=-36),
        13: dict(yaw=42, lean=-8, side=-6, y=-0.2, z=-1.25, arm=-4, lift=60, blade=88, tilt=58, slide=0.7,
                 larm=96, llift=-44, lslide=0.5),
        22: dict(yaw=52, lean=-11, side=-8, x=-0.05, y=-0.14, z=-1.25, arm=2, lift=68, blade=106, tilt=66, slide=0.65,
                 larm=104, llift=-48, lslide=0.5)}, blows=(10,))
    c.key(7, head=(10, 0, 0))
    c.key(14, head=(-12, 0, 0))
    c.step("left_foot", 3, 10, (-0.45, -2.3, 0, -18), 0.3)
    c.step("right_foot", 11, 17, (1.0, 0.35, 0.35, -42), 0.2)
    c.travel(3, 11, 1.9)
    c.mark("trail_on", 8)
    c.mark("trail_off", 15)
    c.mark("recover", 27)
    c.guard(46, "inout")
    return c


def m1_3():
    """Reap: the blade goes flat over his head, he leaves the floor in a whole turn to the right and the turn falls out
    of the air as a slanting cut that puts him on one knee."""
    c = Kata("umbral_m1_3", 60, feel="medium")
    c.start_from(m1_2(), 19)
    c.sweep({
        0: {},
        5: dict(yaw=68, lean=2, side=-4, y=-0.95, z=-0.7, arm=-30, lift=62, blade=188, tilt=26, slide=0.4,
                larm=66, llift=-20, lslide=0.3),
        8: dict(yaw=12, lean=2, y=-0.45, z=-0.8, arm=-58, lift=58, blade=132, tilt=12, slide=0.55, larm=80, llift=-6),
        11: dict(yaw=-128, lean=6, side=0, y=0.25, z=-0.9, arm=-70, lift=42, blade=-18, tilt=14, slide=0.7, larm=84, llift=6),
        14: dict(yaw=-286, lean=12, y=0.1, z=-1.0, arm=-58, lift=38, blade=-205, tilt=30, slide=0.65, larm=70, llift=0),
        17: dict(yaw=-388, lean=30, side=6, y=-1.2, z=-1.1, arm=22, lift=-24, blade=-397, tilt=-21, slide=0.7,
                 larm=80, llift=-20, lslide=0.5),
        20: dict(yaw=-404, lean=32, side=9, y=-1.42, z=-1.1, arm=-34, lift=-38, blade=-448, tilt=-14, slide=0.6,
                 larm=96, llift=-6),
        32: dict(yaw=-410, lean=30, side=8, x=0.05, y=-1.38, z=-1.05, arm=-44, lift=-34, blade=-470, tilt=-9, slide=0.55,
                 larm=102, llift=-2, lslide=0.5)}, blows=(17,))
    c.key(5, ride=0, gaze=1, right_foot=(1.0, -1.25, 0.0, -20), left_foot=(-0.5, -0.4, 0, -10))
    feet(c, ((8, (0.85, -0.2, 0.5, 0), (-0.6, -0.1, 0.2, 0), 1),
             (11, (0.8, 0.5, 1.3, 0), (-0.7, -0.4, 0.9, 0), 1),
             (14, (0.9, -0.4, 0.6, 0), (-0.8, 0.8, 0.5, 0), 1),
             (17, (0.85, -1.55, 0, -4), (-0.85, 1.55, 0.3, 30), 0),
             (36, (0.85, -1.55, 0, -4), (-0.85, 1.55, 0.3, 30), 0)))
    c.key(20, head=(10, 0, 0))
    c.travel(6, 17, 2.6)
    c.mark("trail_on", 9)
    c.mark("trail_off", 22)
    c.mark("recover", 36)
    c.key(46, "inout", gaze=1, right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"])
    c.guard(52, "inout", turns=-1)
    c.guard(60, "inout", turns=-1)
    return c


def m1_4():
    """Double fang: off the knee the point is dragged up the floor into a cut that lifts him, the hilt is pulled to the
    ribs and the whole right side goes through in one level thrust with the free hand thrown back."""
    c = Kata("umbral_m1_4", 58)
    c.lead = (5, 2.5)
    c.start_from(m1_3(), 25)
    c.sweep({
        0: {},
        4: dict(yaw=-52, lean=29, side=8, y=-1.45, z=-1.0, arm=26, lift=-42, blade=-132, tilt=-24, slide=0.5),
        7: dict(yaw=-22, lean=26, y=-1.35, arm=-24, lift=-46, blade=-84, tilt=-31, slide=0.35, larm=66, llift=-20),
        10: dict(yaw=-8, lean=8, side=0, y=-0.85, z=-1.15, arm=-34, lift=14, blade=-30, tilt=20, slide=0.7,
                 larm=58, llift=-34),
        13: dict(yaw=16, lean=-14, y=0.12, z=-1.05, arm=-28, lift=72, blade=-44, tilt=72, slide=0.65, larm=64, llift=-40),
        18: dict(yaw=-38, lean=4, side=-3, y=-0.7, z=-0.6, arm=-38, lift=-12, blade=-55, tilt=4, slide=-0.3,
                 larm=10, llift=-6, lslide=0.6),
        22: dict(yaw=-52, lean=6, y=-1.0, z=-0.55, arm=-34, lift=-12, blade=-56, tilt=2, slide=-0.35,
                 larm=-4, llift=0, lslide=0.65),
        25: dict(yaw=56, lean=24, side=4, x=0.2, y=-1.3, z=-1.35, arm=-104, lift=3, blade=-55, tilt=0, slide=0.7,
                 larm=98, llift=-2, lslide=0.6),
        29: dict(yaw=70, lean=28, side=6, x=0.3, y=-1.38, z=-1.45, arm=-116, lift=4, blade=-56, tilt=-1, slide=0.7,
                 larm=106, llift=4, lslide=0.6),
        40: dict(yaw=72, lean=26, side=6, x=0.3, y=-1.34, z=-1.4, arm=-118, lift=2, blade=-58, tilt=-3, slide=0.65,
                 larm=108, llift=0, lslide=0.55)}, blows=(10, 25))
    c.key(0, ride=0, gaze=1, right_foot=(0.85, -1.55, 0, -4), left_foot=(-0.85, 1.55, 0.3, 30))
    feet(c, ((7, (0.85, -1.55, 0, -4), (-0.85, 0.9, 0, 40), 0),
             (10, (0.8, -1.5, 0.1, -10), (-0.8, 0.3, 0, 35), 0),
             (13, (0.8, -1.0, 0.55, -10), (-0.75, 0.1, 0.15, 30), 0),
             (20, (0.9, -0.5, 0.1, -40), (-0.8, 0.5, 0, 50), 0),
             (25, (0.55, -2.45, 0, 2), (-0.9, 1.35, 0, 65), 0),
             (42, (0.55, -2.45, 0, 2), (-0.9, 1.35, 0, 65), 0)))
    c.key(13, head=(-14, 0, 0))
    c.key(27, head=(8, 0, 0))
    c.travel(2, 11, 2.8)
    c.travel(21, 27, 2.6)
    c.mark("trail_on", 7)
    c.mark("trail_off", 29)
    c.mark("recover", 42)
    c.guard(58, "inout")
    return c


def m1_5():
    """Vanishing cross: the blade laid flat behind his head, gone, and there again in the widest cut he has, high on the
    right to the floor on the left. Then it goes over his head in a slow circle and into the scabbard."""
    c = Kata("umbral_m1_5", 90, feel="medium")
    c.start_from(m1_4(), 32)
    c.sweep({
        0: {},
        6: dict(yaw=78, lean=6, side=4, x=0, y=-0.8, z=-0.6, arm=-20, lift=40, blade=60, tilt=30, slide=0.3,
                larm=60, llift=10, lslide=0.5),
        11: dict(yaw=100, lean=0, side=8, y=-0.95, z=0.1, arm=16, lift=44, blade=150, tilt=16, slide=0.3,
                 larm=20, llift=-10, lslide=0.6),
        19: dict(yaw=112, lean=-4, side=10, y=-1.3, z=0.4, arm=28, lift=48, blade=172, tilt=12, slide=0.7,
                 larm=12, llift=-16, lslide=0.6),
        22: dict(yaw=60, lean=16, side=2, y=-1.2, z=-0.8, arm=40, lift=28, blade=80, tilt=32, slide=0.55),
        24: dict(yaw=-18, lean=28, side=-4, y=-1.3, z=-1.35, arm=6, lift=-2, blade=-36, tilt=-2, slide=0.7,
                 larm=60, llift=-20, lslide=0.4),
        27: dict(yaw=-60, lean=30, side=-8, x=0.15, y=-1.38, z=-1.45, arm=-52, lift=-14, blade=-108, tilt=-15,
                 slide=0.7, larm=104, llift=8, lslide=0.6),
        40: dict(yaw=-72, lean=28, side=-9, x=0.2, y=-1.4, z=-1.45, arm=-62, lift=-16, blade=-134, tilt=-12,
                 slide=0.65, larm=112, llift=14, lslide=0.6),
        47: dict(yaw=-30, lean=8, side=-2, x=0, y=-0.85, z=-0.7, arm=-40, lift=44, blade=-240, tilt=52, slide=0.5,
                 larm=70, llift=-30, lslide=0.3),
        53: dict(yaw=14, lean=-2, side=0, y=-0.6, z=-0.3, arm=-8, lift=74, blade=-370, tilt=62, slide=0.45, **SAYA),
        59: dict(yaw=18, lean=6, y=-0.75, z=0, arm=0, lift=-20, blade=-468, tilt=10, slide=0.5, **SAYA),
        66: dict(yaw=30, lean=20, side=-4, y=-1.05, arm=62, lift=-38, blade=-561, tilt=-16, slide=0.65, **SAYA),
        76: dict(yaw=28, lean=18, side=-3, y=-1.0, arm=62, lift=-30, blade=-565, tilt=-17, slide=0.65, **SAYA)}, blows=(24,))
    c.key(0, ride=0, gaze=1, right_foot=(0.55, -2.45, 0, 2), left_foot=(-0.9, 1.35, 0, 65))
    feet(c, ((10, (0.9, -0.9, 0, -30), (-0.9, 0.9, 0, 30), 0),
             (19, (0.9, -0.9, 0, -30), (-0.9, 0.9, 0, 30), 0),
             (22, (0.7, -0.9, 0.5, 0), (-0.7, 0.8, 0.5, 0), 1),
             (24, (1.1, -0.9, 0, -50), (-0.85, -2.1, 0, 10), 0),
             (42, (1.1, -0.9, 0, -50), (-0.85, -2.1, 0, 10), 0),
             (56, (0.8, -0.8, 0, -6), (-0.8, 0.7, 0, 30), 0),
             (72, (0.8, -0.8, 0, -6), (-0.8, 0.7, 0, 30), 0)))
    c.key(19, head=(10, 0, 0))
    c.key(27, head=(14, 0, 0))
    c.key(54, head=(-6, 0, 0))
    c.key(68, head=(14, 0, 0))
    c.sheathe(67, 76)
    c.mark("windup", 10)
    c.mark("trail_on", 20)
    c.mark("trail_off", 30)
    c.mark("recover", 70)
    c.guard(90, "inout")
    return c


# ---------------------------------------------------------------- the air
def air1():
    """Nightwing: knees up, the blade locked out to the side, a whole turn and more: falling across on the way in,
    rising across on the way out."""
    c = Kata("umbral_air1", 37)
    c.standing, c.floor, c.lead = True, (99, 99), (6, 3)
    c.guard(0)

    def turn(yaw, lift, **more):
        row = dict(yaw=yaw, arm=-66, lift=lift, blade=yaw - 70, tilt=lift, slide=0.7, inn=0, larm=80, llift=-lift * 0.6,
                   lslide=0.4, x=0, z=0)
        row.update(more)
        return row

    c.sweep({
        0: dict(SAYA),
        4: dict(yaw=54, lean=16, side=-6, y=-0.2, z=0, arm=20, lift=20, blade=200, tilt=26, slide=0.4, **SAYA),
        7: turn(36, 36, lean=10, side=-12, y=0.1, blade=112, arm=-55),
        10: turn(-30, -4, lean=16, side=0, y=0.35, arm=-55, blade=-39),
        13: turn(-170, -12, lean=14, side=10, y=0.45, arm=-66),
        17: turn(-386, 8, lean=6, side=-4, y=0.4, arm=-50, blade=-436),
        22: turn(-448, 40, lean=-4, side=-10, y=0.25, arm=-40, blade=-500),
        28: turn(-418, 14, lean=4, side=-4, y=0.0, arm=-40, blade=-480)}, blows=(10, 17))
    c.key(0, ride=0, gaze=1, right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"])
    feet(c, ((5, (0.7, -0.4, 0.9, 0), (-0.7, 0.4, 0.7, 0), 1),
             (12, (0.6, -0.6, 1.6, 0), (-0.6, 0.2, 1.2, 0), 1),
             (19, (0.7, -0.3, 1.4, 0), (-0.7, 0.9, 0.9, 0), 1),
             (29, (0.8, -1.0, 0.7, 0), (-0.8, 1.1, 0.5, 0), 1)))
    c.mark("spin", 7)
    c.mark("trail_on", 7)
    c.mark("trail_off", 21)
    c.mark("recover", 27)
    c.guard(37, "inout", turns=-1)
    return c


# pitch, yaw, roll: the turn of the torso. cx, cy, cz: its middle. arm, lift, baz, bel: fist and blade as it sees them
AIR = ("pitch", "yaw", "roll", "cx", "cy", "cz", "arm", "lift", "slide", "baz", "bel", "inn")


def whirl(c, rows, first, last):
    tracks = {n: [(f, r[n]) for f, r in sorted(rows.items()) if n in r] or [(first, 0)] for n in AIR}
    path = []
    for f in range(first, last + 1):
        v = {n: smooth(tracks[n], f) for n in AIR}
        turn = R.ry(radians(v["yaw"])) * R.rx(-radians(v["pitch"])) * R.rz(radians(v["roll"]))
        ang = tuple(degrees(a) for a in R.to_euler(turn))
        off = R.motion((0, 0, 0, *ang)).p
        hips = (v["cx"] - off[0], v["cy"] - off[1], v["cz"] - off[2], *ang)
        torso = R.motion(hips)
        joint = torso.point((1.5, B.SHOULDER, 0))
        reach = unit(add(way(v["arm"], v["lift"]), (-tan(radians(v["inn"])), 0, 0)))
        path.append((f, hips, torso, add(joint, mul(torso.turn(reach), B.REACH + v["slide"])), torso.turn(way(v["baz"], v["bel"]))))
    go = []
    for i, p in enumerate(path):
        a, b = path[max(0, i - 1)][4], path[min(len(path) - 1, i + 1)][4]
        go.append((p[0], p[4], tuple((y - x) / 2 for x, y in zip(a, b))))
    edges = least_roll(go, None, getattr(c, "edge", None))
    for (f, hips, torso, hand, aim), e in zip(path, edges):
        c.key(f, "linear", hips=hips, right=torso.inv() * R.grasp(hand, aim, e))
    c.edge = edges[-1]


def air2():
    """Guillotine: a forward somersault with the blade stretched over his head, and it comes down with all of him onto
    one knee."""
    c = Kata("umbral_air2", 57)
    c.standing, c.floor = True, (21, 57)
    c.guard(0)
    whirl(c, {
        2: dict(pitch=-6, yaw=20, roll=0, cx=0, cy=-0.5, cz=0, arm=-10, lift=-30, slide=0.3, baz=10, bel=-20, inn=0),
        6: dict(pitch=-30, yaw=-8, cy=0.5, cz=0.2, arm=-4, lift=104, slide=0.5, baz=0, bel=118, inn=18),
        10: dict(pitch=52, yaw=-12, cy=1.15, cz=0, lift=108, bel=100),
        14: dict(pitch=200, cy=1.35, cz=-0.2, bel=96),
        18: dict(pitch=322, yaw=-6, cy=1.2, cz=-0.4, lift=112, bel=128),
        20: dict(pitch=358, yaw=0, cy=0.75, cz=-0.6, lift=104, bel=122),
        23: dict(pitch=394, yaw=14, cy=-1.3, cz=-0.95, arm=-24, lift=4, slide=0.7, baz=-44, bel=-4, inn=0),
        26: dict(pitch=412, yaw=24, cy=-1.66, cz=-1.05, arm=-34, lift=-12, baz=-60, bel=-12),
        31: dict(pitch=390, yaw=30, cy=-1.3, cz=-0.95, arm=-52, lift=-2, baz=-82, bel=2),
        37: dict(pitch=399, yaw=32, cy=-1.45, cz=-0.95, arm=-56, lift=-6, baz=-92, bel=-4),
        44: dict(pitch=378, yaw=26, cy=-1.05, cz=-0.75, arm=-42, lift=-14, baz=-70, bel=-12),
    }, 2, 44)
    c.key(0, ride=0, gaze=1, right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"],
          left=STANCE["left"])
    c.key(6, "out", ride=0.4, right_foot=(0.7, 0.6, 0.5, 0), left_foot=(-0.7, 1.4, 0.8, 0))
    feet(c, ((10, (0.6, -0.5, 1.5, 0), (-0.6, 0.0, 1.5, 0), 1),
             (17, (0.6, -0.5, 1.5, 0), (-0.6, 0.0, 1.5, 0), 1),
             (20, (0.7, -0.9, 0.9, 0), (-0.8, 0.9, 1.0, 0), 1),
             (23, (0.9, -1.9, 0, -8), (-0.9, 1.5, 0.2, 30), 0),
             (42, (0.9, -1.9, 0, -8), (-0.9, 1.5, 0.2, 30), 0)))
    c.key(2, left=STANCE["left"])
    c.key(20, "inout", left=fist("left", (-0.7, 0.2, 0.5), (0, -0.3, 0.95), (0, -1, 0), 0.4))
    c.key(23, "out", left=fist("left", (-0.95, -0.1, 0.55), (0, -0.3, 0.95), (0, -1, 0), 0.5))
    c.key(44, left=fist("left", (-0.95, -0.1, 0.55), (0, -0.3, 0.95), (0, -1, 0), 0.5))
    c.key(8, head=(-8, 0, 0))
    c.key(23, "out", head=(14, 0, 0))
    c.mark("trail_on", 7)
    c.mark("hit1", 23)
    c.mark("land", 23)
    c.mark("trail_off", 28)
    c.mark("recover", 34)
    c.guard(57, "inout")
    return c


# ---------------------------------------------------------------- the kit's times
# The clips above are drawn at their own pace and then laid onto the hit times and lengths of Data/Kits/umbral, which the
# old clips of the game fix (tests/kits.spec). (frame on screen, frame as drawn): the contacts and the takeovers are knots
TIMES = {
    "m1_1": ((0, 0), (10, 12), (17, 19), (34, 46)),
    "m1_2": ((0, 0), (11, 10), (19, 19), (38, 46)),
    "m1_3": ((0, 0), (15, 17), (24, 25), (50, 60)),
    "m1_4": ((0, 0), (10, 10), (23, 25), (30, 32), (56, 58)),
    "m1_5": ((0, 0), (24, 24), (42, 42), (74, 90))}


def along(knots, x, back=False):
    pairs = [(b, a) for a, b in knots] if back else knots
    for (a, p), (b, q) in zip(pairs, pairs[1:]):
        if x <= b:
            return p + (q - p) * (x - a) / (b - a)
    return pairs[-1][1]


class Timed:
    """A drawn clip on the screen's clock, with all that the gate, the film and the export ask of a clip."""

    def __init__(self, clip, knots):
        self.clip, self.knots, self.length = clip, knots, knots[-1][0]
        self.name, self.weapon, self.loop, self.feel = clip.name, clip.weapon, clip.loop, clip.feel
        self.seam = clip.seam
        self.marks = {n: int(round(along(knots, f, True))) for n, f in clip.marks.items()}
        self.travels = [(along(knots, a, True), along(knots, b, True), d) for a, b, d in clip.travels]
        self.made = None

    def moved(self, f):
        return self.clip.moved(along(self.knots, f))

    def sample(self, f, resolved=True):
        return self.clip.sample(along(self.knots, f), resolved)

    def frames(self):
        if self.made:
            return self.made
        drawn, out = self.clip.frames(), []
        for f in range(self.length + 1):
            at = along(self.knots, f)
            i = int(at)
            a, b, x = drawn[i], drawn[min(i + 1, len(drawn) - 1)], at - i
            near = b if x > 0.5 else a
            parts = dict(near)
            if a["hold"] == b["hold"]:
                for k in B.PARTS + ("RW", "LW"):
                    parts[k] = R.from_quat(R.slerp(a[k].quat(), b[k].quat(), x), add(mul(a[k].p, 1 - x), mul(b[k].p, x)))
            out.append(parts)
        self.misses = [{k: 0.0 for k in ("RA", "LA", "RL", "LL")} for _ in out]
        self.made = out
        return out


def timed(name, make):
    return lambda: Timed(make(), TIMES[name])


DRAWN = {"m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
COMBO = {n: timed(n, make) for n, make in DRAWN.items()}
OTHERS = {"idle": idle, "walk": walk, "air1": air1, "air2": air2}
CLIPS = COMBO
# the frame the next hit takes over at, the same as cancel in the kit
CANCELS = (17, 19, 24, 30, 42)
