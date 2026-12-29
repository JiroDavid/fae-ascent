"""The combo of the terran on the six block body: he moves like masonry. A foot is planted, the hips turn on it, and sword
or shield arrives last; the arm that does not strike is thrown the other way as a counterweight."""
from math import cos, radians, sin, tau

import clip as C
import rigmath as R
from clip6 import Six, fist
from heavy6 import FIELDS, Heavy, smooth, way
from rigmath import cross, mul
from terran_home import EDGE, HOME, REST, WEAPON, pose, shield

# the shield, next to the fields of a sweep. gate, rise: the left arm, counted from where the chest looks, and how high.
# out: how far it comes out of the shoulder. face, tip: where the front looks, seen from the root. bank: its top leans over
# to his right
GUARD = dict(gate=0, rise=0, out=0, face=0, tip=0, bank=0)


class Stone(Heavy):
    def __init__(self, name, length):
        super().__init__(name, WEAPON, length, HOME)
        self.rows, self.first = {}, EDGE
        self.guard(0)

    def begin(self, other, frame):
        """Goes on from a frame of the blow before."""
        self.start_from(other, frame)
        self.rows[0] = other.row(frame)
        turns = round(self.rows[0]["yaw"] / 360) * 360
        for name in ("yaw", "blade", "face"):
            self.rows[0][name] -= turns
        h = other.sample(frame, resolved=False)["hips"]
        self.key(0, pin=True, hips=(*h[:4], h[4] - turns, h[5]))
        self.first = mul(other.sample(frame)["right"].y, -1)
        return self

    def row(self, f):
        return {n: smooth(sorted((k, r[n]) for k, r in self.rows.items() if n in r), f) for n in (*FIELDS, *GUARD)}

    def swing(self, rows, edges=None):
        self.rows.update({f: {**self.rows.get(f, {}), **r} for f, r in rows.items()})
        self.sweep({f: {n: v for n, v in r.items() if n in FIELDS} for f, r in self.rows.items()},
                   {0: self.first, **(edges or {})})
        for f in range(min(self.rows), max(self.rows) + 1):
            v = self.row(f)
            torso = R.motion(next(k[1] for k in self.tracks["hips"] if k[0] == f))
            front = way(v["face"], v["tip"])
            top = R.unit(R.sub((0, 1, 0), mul(front, front[1])))
            lean = radians(v["bank"])
            top = R.add(mul(top, cos(lean)), mul(cross(front, top), sin(lean)))
            self.key(f, "linear", left=shield(torso.back(way(v["yaw"] + v["gate"], v["rise"])), front, top, v["out"]))
        return self

    def when(self, **marks):
        for name, f in marks.items():
            self.mark(name, f)
        return self


# the shield of HOME as a row
READY = dict(gate=6, rise=-20, out=0, face=8, tip=0, bank=0)


def idle():
    """Slow and deep: the knees take the weight of the shield, the point of the sword hangs a moment behind every breath."""
    c = Six("terran_idle", WEAPON, 168, HOME, loop=True)
    c.guard(0)
    c.key(44, "inout", **pose(dict(y=-0.6, lean=6, side=2, yaw=-31, lift=-28, tilt=48), EDGE), head=(3, 3, 0),
          left=shield((-0.08, -0.38, -0.93), (-0.13, 0.03, -1)))
    c.key(86, "inout", **pose(dict(y=-0.47, lean=2, side=0, yaw=-28, lift=-22, tilt=55), EDGE), head=(-1, -5, 0),
          left=shield((-0.1, -0.27, -0.95), (-0.2, 0, -1)))
    c.key(128, "inout", **pose(dict(y=-0.58, lean=5, side=0, x=0.0, yaw=-32, lift=-27, tilt=50, blade=-33), EDGE), head=(2, -2, 0),
          left=shield((-0.1, -0.37, -0.93), (-0.1, 0.03, -1)))
    c.guard(168, "inout")
    return c


def walk():
    """The shield stays in front like a wall that travels, the sword is carried upright beside the shoulder."""
    from moves6 import stride
    n = 34
    c = stride("terran_walk", n, dict(
        weapon=WEAPON, home=HOME, duty=0.36, front=-1.15, back=1.3, heel=0.65, lift=0.5, wide=0.5, high=-0.28, bounce=0.12,
        sway=0.1, lean=7, nod=1.5, twist=7, turn=-16, roll=3, drag=1.0, dip=0, aim=0, rock=0, tip=0, swing=0, grip=0, look=3))
    c.tracks["right"], c.tracks["left"] = [], []
    for f in range(n + 1):
        a = tau * f / n
        sink, rock = cos(2 * (a - 0.36 * tau / 2) - 1.0), sin(a - 0.5)
        c.key(f, "linear", grip=0,
              right=fist("right", (0.16, -0.5 - 0.05 * sink, -0.8 + 0.08 * rock), way(-20 + 3 * rock, 62 - 5 * sink), EDGE),
              left=shield((-0.05, -0.36 - 0.04 * sink, -0.93), way(10 + 2 * rock, 2 * sink)))
    return c


def m1_1():
    """Hew: up behind the shoulder while the shield covers him, the front foot stamps, and all of it falls over the rim."""
    c = Stone("terran_m1_1", 48)
    c.rows[0] = {**REST, **READY}
    c.swing({
        7: dict(yaw=-70, lean=-8, side=-3, x=0.12, y=-0.5, z=0.4, arm=18, lift=46, blade=8, tilt=134, slide=0.1,
                gate=58, rise=-8, face=4, out=0.2),
        10: dict(yaw=-72, lean=-9, y=-0.55, z=0.42, arm=20, lift=54, blade=18, tilt=150),
        12: dict(yaw=-34, lean=4, y=-0.75, z=-0.1, arm=16, lift=52, blade=16, tilt=132, gate=56, face=20),
        14: dict(yaw=22, lean=20, side=0, z=-0.8, arm=2, lift=18, blade=6, tilt=44, slide=0.5),
        15: dict(yaw=44, lean=27, y=-0.85, z=-1.05, arm=-22, lift=-2, blade=4, tilt=-6, slide=0.7, gate=80, rise=-10, face=88),
        16: dict(yaw=54, arm=-18, lift=-14, blade=16, tilt=-24),
        19: dict(yaw=68, lean=31, side=4, y=-0.98, z=-1.25, arm=4, lift=-28, blade=62, tilt=-15, slide=0.6,
                 gate=92, rise=-2, face=128, out=0.35),
        28: dict(yaw=70, lean=32, side=4, y=-1.07, z=-1.25, arm=6, lift=-31, blade=66, tilt=-10, slide=0.55,
                 gate=94, rise=-8, face=132, out=0.3),
        44: {**REST, **READY}}, {44: EDGE})
    c.key(6, right_foot=(1.0, 0.85, 0, -50), left_foot=(-0.85, -0.85, 0, 6))
    c.key(8, left_foot=(-0.85, -1.5, 0.45, 4))
    c.key(11, "in", left_foot=(-0.85, -2.5, 0, 0))
    c.key(11, right_foot=(1.0, 0.85, 0, -50))
    c.key(18, "out", right_foot=(0.95, 0.5, 0, -10))
    c.key(30, right_foot=(0.95, 0.5, 0, -10), left_foot=(-0.85, -2.5, 0, 0), head=(6, 0, 0))
    c.key(9, head=(-4, 0, 0))
    c.key(17, "linear", head=(8, 0, 0))
    c.guard(48, "inout")
    return c.when(windup=8, step=11, trail_on=11, hit1=15, trail_off=20, recover=28)


def m1_2():
    """Gate: the shield, left behind on his left, is swung shut like a door with the hips and the front foot behind it."""
    c = Stone("terran_m1_2", 50).begin(m1_1(), 26)
    c.swing({
        8: dict(yaw=84, lean=14, side=5, y=-1.1, z=-0.7, arm=0, lift=-24, blade=58, tilt=-9, slide=0.4,
                gate=100, rise=-4, face=60, out=0.3),
        11: dict(yaw=58, lean=16, y=-1.05, z=-0.9, arm=-20, lift=-24, blade=20, tilt=-10, gate=88, rise=0, face=30),
        13: dict(yaw=4, lean=18, z=-1.3, arm=-24, lift=-22, blade=-45, tilt=-11, gate=60, face=10),
        15: dict(yaw=-52, lean=20, side=0, y=-0.8, z=-1.75, arm=-36, lift=-16, blade=-118, tilt=-10, slide=0.4,
                 gate=60, rise=10, face=-4, out=0.7),
        17: dict(yaw=-72, arm=-42, blade=-146, gate=56, face=-20, rise=9),
        20: dict(yaw=-80, lean=19, side=-4, y=-0.9, z=-1.8, arm=-46, lift=-6, blade=-160, tilt=-2, slide=0.5,
                 gate=56, rise=6, face=-28, out=0.65),
        30: dict(yaw=-82, lean=20, side=-4, y=-1.0, z=-1.8, arm=-46, lift=-10, blade=-162, tilt=-6, slide=0.45,
                 gate=56, rise=2, face=-30, out=0.55),
        46: {**REST, **READY}})
    c.key(2, left_foot=(-0.85, -2.5, 0, 0), right_foot=(0.95, 0.5, 0, -10))
    c.key(7, "inout", left_foot=(-0.85, -1.7, 0.15, 10))
    c.key(11, right_foot=(0.95, 0.5, 0, -10))
    c.key(12, "in", left_foot=(-0.7, -3.1, 0, 0))
    c.key(18, "out", right_foot=(0.95, 0.0, 0, -50))
    c.key(32, right_foot=(0.95, 0.0, 0, -50), left_foot=(-0.7, -3.1, 0, 0), head=(3, 0, 0))
    c.guard(50, "inout")
    return c.when(windup=7, step=10, trail_on=10, hit1=15, trail_off=19, recover=29)


def m1_3():
    """Delve: folds up behind the shield with the sword level at his cheek, then the door flies open and the point goes through."""
    c = Stone("terran_m1_3", 56).begin(m1_2(), 28)
    c.swing({
        8: dict(yaw=-88, lean=0, side=0, y=-0.85, z=-0.6, arm=-56, lift=2, blade=-30, tilt=4, slide=0.2,
                gate=78, rise=-4, face=-4, out=0.0),
        13: dict(yaw=-92, lean=-4, y=-0.95, z=-0.35, arm=-60, lift=6, blade=-3, tilt=2, slide=0.2, gate=80, face=2),
        15: dict(yaw=-52, lean=8, z=-0.9, arm=-72, lift=2, blade=0, slide=-0.1, gate=76, rise=0, face=30),
        17: dict(yaw=38, lean=22, z=-1.8, arm=-52, lift=2, slide=0.3, gate=84, face=120),
        18: dict(yaw=62, lean=25, y=-0.92, z=-2.1, arm=-66, lift=6, blade=-3, tilt=2, slide=0.7, gate=92, rise=2, face=150, out=0.4),
        20: dict(yaw=76, lean=26, y=-0.97, z=-2.3, arm=-79, lift=6, slide=0.7, gate=94, face=164),
        24: dict(yaw=76, lean=25, y=-0.98, z=-2.2, arm=-79, lift=5, tilt=0, slide=0.62),
        33: dict(yaw=76, lean=26, y=-1.05, z=-2.2, arm=-79, lift=2, blade=-3, tilt=-3, slide=0.58, gate=94, rise=-6, face=164, out=0.3),
        44: dict(yaw=8, lean=8, y=-0.7, z=-0.6, arm=-20, lift=-14, blade=-14, tilt=36, slide=0.1, gate=36, rise=-22, face=30),
        53: {**REST, **READY}}, {53: EDGE})
    c.key(2, left_foot=(-0.7, -3.1, 0, 0), right_foot=(0.95, 0.0, 0, -50))
    c.key(8, left_foot=(-0.75, -2.0, 0, 0), right_foot=(0.95, 0.9, 0, -60))
    c.key(10, left_foot=(-0.75, -2.0, 0, 0), right_foot=(0.95, 0.9, 0, -60))
    c.key(12, "out", left_foot=(-0.75, -2.7, 0.35, 0))
    c.key(14, "in", left_foot=(-0.7, -3.5, 0, 0), right_foot=(0.95, 0.9, 0, -60))
    c.key(20, "out", right_foot=(0.9, -0.4, 0, 10))
    c.key(34, right_foot=(0.9, -0.4, 0, 10), left_foot=(-0.7, -3.5, 0, 0), head=(3, 0, 0))
    c.guard(56, "inout")
    return c.when(windup=9, step=14, trail_on=14, hit1=18, trail_off=21, recover=32)


def m1_4():
    """Breach: a backhand cut knocks the guard aside, and the boot goes through the gap."""
    c = Stone("terran_m1_4", 70).begin(m1_3(), 31)
    c.swing({
        8: dict(yaw=96, lean=16, side=5, y=-1.15, z=-1.4, arm=18, lift=-14, blade=128, tilt=-8, slide=0.3,
                gate=80, rise=-8, face=140, out=0.2),
        10: dict(yaw=92, y=-1.1, arm=22, blade=136, tilt=-10, gate=78, face=134),
        12: dict(yaw=52, lean=14, arm=22, lift=-10, blade=104, tilt=-6, slide=0.5),
        14: dict(yaw=-6, arm=12, lift=4, blade=30, tilt=4),
        15: dict(yaw=-28, lean=8, side=0, y=-0.8, z=-1.5, arm=2, lift=9, blade=-14, tilt=10, slide=0.7,
                 gate=66, rise=-8, face=30, out=0.1),
        16: dict(yaw=-44, arm=-12, blade=-52, tilt=15),
        19: dict(yaw=-66, lean=2, side=-3, y=-0.45, z=-1.4, arm=-40, lift=20, blade=-116, tilt=20, slide=0.6, gate=62, face=6),
        22: dict(yaw=-58, lean=-4, side=-4, x=-0.25, y=-0.3, z=-1.3, arm=-48, lift=20, blade=-126, tilt=18, gate=64, rise=-14, face=10),
        24: dict(yaw=-16, lean=-14, y=-0.2, z=-1.6, arm=-62, gate=70, face=40),
        26: dict(yaw=24, lean=-29, side=0, x=-0.3, y=-0.1, z=-2.1, arm=-104, lift=10, blade=-140, tilt=8, slide=0.5,
                 gate=62, rise=-6, face=70, out=0.0),
        32: dict(yaw=27, lean=-28, y=-0.14, z=-2.1, arm=-108, lift=8, blade=-142, tilt=6, face=74),
        39: dict(yaw=12, lean=14, side=-3, x=0.0, y=-1.0, z=-1.9, arm=-98, lift=-6, blade=-140, tilt=-2, slide=0.4, gate=40, rise=-14, face=30),
        45: dict(yaw=6, lean=18, side=-4, y=-1.2, z=-1.9, arm=-96, lift=-10, blade=-140, tilt=-4, gate=36, rise=-18, face=20),
        62: {**REST, **READY}}, {62: EDGE})
    left = (-0.7, -3.5, 0, 0)
    c.key(2, left_foot=left, right_foot=(0.9, -0.4, 0, 10))
    c.key(12, left_foot=(-0.6, -1.9, 0, 5), right_foot=(0.9, -0.1, 0, 10))
    c.key(16, right_foot=(0.9, 0.0, 0, -30))
    c.key(22, "inout", right_foot=(0.7, -1.9, 1.6, 0))
    c.key(26, "strike", right_foot=(0.75, -4.6, 2.6, 0))
    c.key(32, "linear", right_foot=(0.75, -4.55, 2.5, 0), left_foot=(-0.6, -1.9, 0, 5))
    c.key(39, "in", right_foot=(0.9, -3.4, 0, 0))
    c.key(33, left_foot=(-0.6, -1.9, 0, 5))
    c.key(42, "out", left_foot=(-0.8, -0.4, 0, 20))
    c.key(47, right_foot=(0.9, -3.4, 0, 0), left_foot=(-0.8, -0.4, 0, 20), head=(0, 0, 0))
    c.key(26, "out", head=(10, 0, 0))
    c.key(58, right_foot=(0.95, -1.3, 0.4, -20))
    c.guard(70, "inout")
    return c.when(windup=7, trail_on=10, hit1=15, trail_off=20, hit2=26, step=39, recover=44)


def m1_5():
    """Millstone: coils to the right, then he goes round once with sword and shield out like a wheel, and the shield comes
    down in front of him with all of him behind it."""
    c = Stone("terran_m1_5", 80).begin(m1_4(), 43)
    c.swing({
        9: dict(yaw=-82, lean=6, side=-4, y=-1.1, z=-1.0, arm=-6, lift=-8, blade=-128, tilt=-4, slide=0.3,
                gate=20, rise=-10, face=-10, out=0),
        14: dict(yaw=-92, lean=4, y=-1.2, z=-0.9, arm=-10, lift=-8, blade=-136, gate=14, face=-14),
        18: dict(yaw=-20, lean=0, side=0, y=-0.4, arm=-30, lift=0, blade=-66, tilt=0, slide=0.6, gate=50, rise=4, face=80, out=0.4),
        25: dict(yaw=214, lean=0, y=-0.3, z=-1.1, arm=-60, lift=4, blade=140, tilt=4, slide=0.6, gate=60, rise=24, face=318, out=0.5),
        28: dict(yaw=334, lean=30, side=0, y=-0.85, z=-1.6, arm=-80, lift=14, blade=244, tilt=14, gate=30, rise=-26, face=386, out=0.65),
        31: dict(yaw=362, lean=36, y=-1.0, z=-1.7, arm=-90, lift=18, blade=262, tilt=20, gate=6, rise=-22, face=392, out=0.55),
        48: dict(yaw=364, lean=37, y=-1.06, z=-1.7, arm=-92, lift=12, blade=264, tilt=14, gate=6, rise=-22, face=392, out=0.5),
        74: {**REST, **READY, "yaw": 330, "blade": 330, "face": 368}})
    c.key(2, right_foot=(0.9, -3.4, 0, 0), left_foot=(-0.8, -0.4, 0, 20))
    c.key(12, right_foot=(1.0, -0.2, 0, -50), left_foot=(-0.85, -1.9, 0, 0))
    c.key(15, right_foot=(1.0, -0.2, 0, -50), left_foot=(-0.85, -1.9, 0, 0), ride=0)
    c.key(18, "inout", ride=1, right_foot=(1.0, -0.2, 0.2, 0), left_foot=(-1.0, 0.2, 0.2, 0))
    c.key(25, ride=1, right_foot=(0.9, -0.2, 0, 0), left_foot=(-0.9, 0.2, 0, 0))
    c.key(28, "in", ride=0, left_foot=(-0.9, -2.7, 0, 0), right_foot=(0.95, 0.5, 0, -20))
    c.key(50, left_foot=(-0.9, -2.7, 0, 0), right_foot=(0.95, 0.5, 0, -20), head=(12, 0, 0))
    c.guard(80, "inout", turns=1)
    return c.when(windup=11, trail_on=20, hit1=28, step=28, trail_off=32, recover=46)


CLIPS = {"idle": idle, "walk": walk, "m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
