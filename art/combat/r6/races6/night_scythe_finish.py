"""The scythe (noxling, two hands) against a boss that is down: docs/combat/FINISH_GUIDE.md, "Harvest Moon".

    break: the hook bites over the top from the far side, he throws his weight back and reaps the boss towards him in two
    yanks, tears the blade out, goes once round and takes its legs with the flat crescent.
    kill: the same bite and drag, the boss is levered up like a sheaf and brought down, he sets a boot on it and leans
    out flat, leaps round with the rip and reaps once more, the haft, arm and body in one line.

The point of a scythe is off the haft (-y of the fist) and hooks back towards the wielder, so the wound is on the blade
and not on the axis (Reap.point). Heights per size in SIZES.

    python3 night_scythe_finish.py [export | check | film DIR [--only v:size] [--step n] [--px n]]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import flow6
import noxling_home
from clip6 import fist
from heavy6 import Heavy, smooth, way
from pair6 import Cut

# night_great.py: the point of the new scythes, its haft end and the socket of the blade, seen from the fist
GRIP = 1.1
HEAD = 5.3
# the blade from its point back towards the socket: studs along it, (y, z) of the fist
BLADE = [(0.0, (-4.2, -3.55)), (1.25, (-3.65, -4.6)), (2.15, (-3.1, -5.1)), (3.0, (-2.3, -5.45)), (5.4, (0.0, -5.3))]
EDGE_DOWN = (0, -1, 0)


def stance():
    """The stance of this night's scythe clips, or the one docs/combat/motion/scythe.md describes: right hand on the haft,
    the butt up beside the shoulder, the blade resting on the floor by the right foot."""
    try:
        from night_scythe import STANCE
        return STANCE, "night_scythe.py"
    except ImportError:
        pass
    edge = (1, 0.05, 0.35)
    pose = dict(yaw=-18, lean=7, side=0, x=0.05, y=-0.35, z=0.05, arm=4, lift=-50, blade=-14, tilt=-23, slide=0.1, inn=0)
    c = Heavy("rest", "scythe", 2)
    c.edge = edge
    noxling_home.one_edge(c.sweep, {0: pose, 1: pose}, {0: edge, 1: edge})
    made = c.sample(0, resolved=False)
    return {"hips": made["hips"], "right": made["right"], "head": (0, 0, 0), "grip": 0, "grip_at": GRIP,
            "left": fist("left", (-0.25, -0.95, -0.15), (0.05, 0.2, -1)),
            "right_foot": (0.9, 0.55, 0, -28), "left_foot": (-0.75, -0.75, 0, 8)}, "docs/combat/motion/scythe.md"


STANCE, STANCE_FROM = stance()
# at: degrees the haft points up at the bite. reach: how high the fist is then. heave: how much of the drag, the lift and
# the throw this size gets (a giant is bowed, hardly moved)
SIZES = {
    "person": dict(up=50, rise=0.1, heave=1.0, drag=0.8),
    "big": dict(up=60, rise=0.25, heave=0.7, drag=0.4),
    "giant": dict(up=72, rise=0.4, heave=0.35, drag=0.1),
}


def along(d):
    """(y, z) of the blade d studs back from its point."""
    for (a, p), (b, q) in zip(BLADE, BLADE[1:]):
        if d <= b:
            x = max(0.0, (d - a) / (b - a))
            return p[0] + (q[0] - p[0]) * x, p[1] + (q[1] - p[1]) * x
    return BLADE[-1][1]


class Reap(Cut):
    def __init__(self, version, size, beats):
        super().__init__("scythe", version, size, "scythe", STANCE, HEAD, beats)

    def point(self, f):
        y, z = along(smooth(self.depth, f))
        return self.frames()[f]["RW"].point((0, y, z))

    def guard(self, frame, ease=None, turns=0, **changes):
        self.edge = None
        return super().guard(frame, ease, turns, **changes)

    def reap(self, rows, edges, blows):
        """Flow.sweep for a blade with one edge."""
        first = min(rows)
        self.edge = tuple(-v for v in self.sample(first)["right"].y)
        edges = {first: self.edge, **edges}
        plain, flow6.least_roll = flow6.least_roll, noxling_home.least_roll
        try:
            return self.sweep(rows, edges=edges, blows=blows)
        finally:
            flow6.least_roll = plain


def feet(c, frame, right, left, ease=None):
    c.key(frame, ease, right_foot=right, left_foot=left)


def bite(c, s, k):
    """The first k frames of both versions: the skip in with the scythe thrown back, the long coil, the hook over the top."""
    up, rise = s["up"], s["rise"]
    plant, coil = k - 22, k - 9
    rows = {
        0: dict(larm=-12, llift=-62, lblade=10, ltilt=10, lslide=0.0),
        7: dict(yaw=-42, lean=14, side=0, x=0.05, y=-0.5, z=-0.1, arm=-35, lift=-8, blade=-105, tilt=8, slide=0.3, inn=0,
                larm=40, llift=-30),
        # the boot lands: scythe as far back as the arm goes, chest turned right away
        plant: dict(yaw=-70, lean=16, side=4, x=0.2, y=-1.15, z=0.35, arm=-42, lift=-6, blade=-152, tilt=12, slide=0.65),
        coil: dict(yaw=-84, lean=2, side=10, x=0.25, y=-1.2, z=0.8, arm=-38, lift=14, blade=-170, tilt=26, slide=0.62),
        # up and over on the right: a high wheel, not a flat swing
        k - 5: dict(yaw=-56, lean=-4, side=6, y=-0.75, z=0.2, arm=-28, lift=52, blade=-140, tilt=74, slide=0.65, inn=8),
        k - 2: dict(yaw=-14, lean=12, side=0, y=-0.6, z=-0.8, arm=-10, lift=56, blade=-22, tilt=up + 30, slide=0.7, inn=12),
        k: dict(yaw=16, lean=30, side=-4, x=-0.1, y=-1.05 + rise, z=-1.55, arm=-2, lift=up - 26, blade=2, tilt=up,
                slide=0.7, inn=8, larm=20, llift=-30),
    }
    feet(c, 0, STANCE["right_foot"], STANCE["left_foot"])
    feet(c, 7, (0.95, 0.4, 0.55, -25), (-0.8, -0.7, 0.75, 0), "out")
    feet(c, c.beats["meet"] - 1, (1.0, 0.9, 0.3, -40), (-0.8, -1.2, 0.5, 0))
    feet(c, plant, (1.1, 1.15, 0, -55), (-0.85, -1.15, 0, 0), "in")
    feet(c, k - 6, (1.1, 1.15, 0, -55), (-0.85, -1.15, 0, 0))
    feet(c, k - 2, (1.1, 1.05, 0, -50), (-0.75, -2.2, 0.7, 0), "out")
    feet(c, k + 1, (1.15, 1.0, 0, -48), (-0.7, -2.6, 0, 6), "in")
    c.hands(coil - 10, True, at=GRIP, over=6)
    c.event(2, "dash")
    c.event(plant, "plant")
    c.event(k, "contact")
    return rows


def camera(c, *more):
    """Low and from his scythe side: the whole haft and the hook are seen, the boss behind them."""
    b = c.beats
    c.lens(0, (15.5, -0.2, 3.4), (0, 0.5, -2.6))
    c.lens(b["contact"] - 1, (14.0, -0.8, 0.8), (0, 0.6, -3.8))
    c.lens(b["contact"], (10.0, -1.6, -1.6), (0, 0.2, -5.4), cut=True)
    for f, at, look in more:
        c.lens(f, at, look)
    c.lens(b["cut"] - 2, (12.0, -0.7, 0.0), (0, -0.1, -4.6))
    c.lens(b["length"], (12.5, -0.3, 2.0), (0, -0.3, -4.0))


def settle(c, rows, last, turns):
    """The blade comes down to the floor beside the right foot again."""
    n = c.beats["length"]
    c.mark("recover", last)
    c.guard(n, "inout", turns=turns)
    feet(c, n - 4, STANCE["right_foot"], STANCE["left_foot"], "inout")


def spin(c, out, cut, land):
    """The boots leave the floor with the rip and come down, wide, just before the reap."""
    c.key(out + 1, ride=0, gaze=1)
    c.key(out + 5, "inout", ride=1, gaze=0, right_foot=(0.9, 0.35, 0.75, -15), left_foot=(-0.9, -0.35, 0.45, 10))
    c.key(cut - 7, ride=1, gaze=0, right_foot=(0.9, 0.35, 0.55, -15), left_foot=(-0.9, -0.35, 0.8, 10))
    c.key(cut - 2, "in", ride=0, gaze=1, right_foot=land[0], left_foot=land[1])


def level(rows, k, out, cut):
    """Edge pins: down all the while it is in the boss (rolled over, the point swings studs away); from the reap on the
    crescent lies flat, leading the way it swings."""
    pins = {f: way(r["blade"] + 90, 8) for f, r in rows.items() if f >= cut and "blade" in r}
    return {**{f: EDGE_DOWN for f in rows if k <= f <= out}, **pins}


def breaking(size):
    s = SIZES[size]
    up, h, rise = s["up"], s["heave"], s["rise"]
    # how much of the drag: a bigger boss is all round the hook and would swallow him, it is bowed rather than moved
    q = s["drag"]
    m = lambda bit, far: bit + (far - bit) * q
    c = Reap("break", size, dict(meet=12, contact=38, hold=86, cut=104, free=126, length=150))
    b = c.beats
    k, out, cut = b["contact"], b["hold"], b["cut"]
    c.guard(0)
    rows = bite(c, s, k)
    rows.update({
        # the hook is in: the weight drops behind it
        k + 7: dict(yaw=20, lean=35, side=-5, y=-1.2 + rise, z=-1.6, lift=up - 30, tilt=up - 4),
        k + 12: dict(yaw=14, lean=33, y=-1.25 + rise, z=-1.55, lift=up - 31, tilt=up - 4),
        # first yank: one hand at the full length of arm and haft, the free one thrown at the boss, hips gone away from it
        k + 17: dict(yaw=m(14, -44), lean=-16, side=6, x=0.15, y=-1.4 + rise, z=-1.55 + 0.3 * q, arm=m(-2, 14), lift=up - 40,
                     blade=-6, tilt=up - 11, slide=0.7, inn=0, larm=55, llift=2, lslide=0.5),
        k + 29: dict(yaw=m(14, -50), lean=-19, y=-1.45 + rise, z=-1.55 + 0.35 * q, arm=m(-2, 17), lift=up - 42, blade=-7,
                     tilt=up - 12, larm=62, llift=6),
        # it digs its heels in: a breath forward, the left hand back on the haft
        k + 31: dict(yaw=-18, lean=10, side=0, y=-1.3 + rise, z=-1.5, arm=0, lift=up - 34, blade=-2, tilt=up - 7, inn=12,
                     larm=10, llift=-20),
        # second yank: laid out flat behind the haft
        k + 40: dict(yaw=m(10, -66), lean=-34, side=14, x=0.25, y=-1.65 + rise, z=-1.55 + 0.75 * q, arm=m(-2, 26), lift=up - 40,
                     blade=-8, tilt=up - 17, slide=0.7, inn=0, larm=80, llift=10),
        out: dict(yaw=m(8, -72), lean=-37, side=15, y=-1.7 + rise, z=-1.55 + 0.85 * q, arm=m(-2, 30), lift=up - 41, blade=-8,
                  tilt=up - 18, larm=88, llift=14),
        # torn out through it and the whole body goes with the pull, once round
        out + 4: dict(yaw=10, lean=4, side=0, x=0.05, y=-0.45, z=-0.6, arm=-10, lift=6, blade=70, tilt=12, slide=0.6,
                      larm=95, llift=-5),
        out + 9: dict(yaw=150, lean=8, y=0.1, z=-0.7, arm=-30, lift=-4, blade=185, tilt=2),
        out + 13: dict(yaw=262, lean=12, y=-0.3, z=-0.9, arm=-55, lift=-6, blade=238, tilt=up * 0.3, slide=0.7,
                       larm=100),
        # the harvest: one hand, everything long, flat across it
        cut: dict(yaw=384, lean=24, side=-10, x=-0.15, y=-1.4, z=-1.4, arm=-10, lift=up * 0.4 - 14, blade=362,
                  tilt=up * 0.45 - 2, slide=0.7, inn=4, larm=115, llift=4, lslide=0.4),
        cut + 6: dict(yaw=428, lean=26, side=-12, y=-1.5, z=-1.45, arm=26, lift=2, blade=470, tilt=26, larm=140,
                      llift=14),
        cut + 16: dict(yaw=440, lean=25, y=-1.55, z=-1.45, arm=30, lift=6, blade=492, tilt=36),
        b["free"]: dict(yaw=434, lean=20, side=-8, y=-1.45, z=-1.35, arm=26, lift=4, blade=484, tilt=34, larm=130,
                        llift=0),
        # it is brought round the outside, clear of the floor
        b["length"] - 10: dict(yaw=366, lean=8, side=0, x=0.05, y=-0.55, z=-0.2, arm=10, lift=-28, blade=384, tilt=6,
                               slide=0.2, inn=0, larm=10, llift=-55, lslide=0.0),
    })
    c.reap(rows, level(rows, k, out, cut), (k,))
    spin(c, out, cut, ((1.25, 0.7, 0, -60), (-0.9, -2.5, 0, 25)))
    feet(c, k + 14, (1.15, 1.0, 0, -48), (-0.7, -2.6, 0, 6))
    # one long step back with each yank
    feet(c, k + 19, (1.2, 1.65, 0.45, -60), (-0.7, -2.6, 0, 6), "out")
    feet(c, k + 23, (1.25, 1.8, 0, -62), (-0.7, -2.6, 0, 6), "in")
    feet(c, k + 36, (1.25, 1.8, 0, -62), (-0.7, -2.6, 0, 6))
    feet(c, k + 41, (1.25, 1.8, 0, -62), (-0.8, -1.8, 0.5, 0), "out")
    feet(c, out, (1.25, 1.8, 0, -62), (-0.85, -1.5, 0, 0), "in")
    feet(c, b["free"], (1.25, 0.7, 0, -60), (-0.9, -2.5, 0, 25))
    c.hands(k + 17, False, over=4)
    c.hands(k + 35, True, at=GRIP, over=3)
    c.hands(k + 40, False, over=4)
    settle(c, rows, b["free"], 1)

    c.depth = [(k, 0.6), (k + 8, 1.3), (k + 42, 1.3), (out, 0.9)]
    c.held(k, lean=0)
    # hooked: the head snaps back, then it is bent towards him yank by yank
    c.held(k + 3, lean=-6, head=26, chest=8)
    c.held(k + 9, lean=4, head=-18, chest=-10)
    c.held(k + 20, lean=15 * h, yaw=6 * h, head=24, chest=12)
    c.held(k + 29, lean=13 * h, yaw=6 * h, head=-6, chest=4)
    c.held(k + 34, lean=4 * h, roll=-6 * h, head=20, chest=12)
    c.held(k + 42, lean=24 * h, roll=8 * h, yaw=10 * h, head=30, chest=16)
    c.held(out, lean=26 * h, roll=8 * h, yaw=10 * h, head=18, chest=12)
    # torn loose it pitches after the blade, then the reap turns it round and drops it
    c.freed(out + 5, at=(0, 0.2, -0.3), lean=30 * h, yaw=-8 * h, head=-28, chest=-16)
    c.freed(cut - 3, at=(-0.2, 0.3, 0), lean=14 * h, head=-10, chest=-6)
    c.freed(cut + 7, at=(1.5 * h, 0.9 * h, 0.5 * h), lean=-14 * h, roll=24 * h, yaw=55 * h, head=30, chest=16, home=0.6)
    c.freed(cut + 18, at=(2.6 * h, 0, 1.0 * h), lean=10 * h, roll=-6 * h, yaw=80 * h, head=-30, chest=-14, home=1)
    c.freed(cut + 30, at=(2.2 * h, 0.5 * h, 1.3 * h), lean=-12 * h, roll=8 * h, yaw=40 * h, head=14, chest=8, home=1)
    c.freed(b["length"], at=(0.8 * h, 0, 1.4 * h), lean=-24 * h, yaw=10 * h, head=-12, home=1)
    camera(c, (k + 20, (10.5, -1.4, -1.0), (0, 0.0, -4.6)), (out - 4, (9.0, -1.9, -1.2), (0, 0.1, -4.6)))
    for f, what in ((k + 8, "sink"), (k + 19, "reapHook"), (k + 41, "reapHook"), (out, "rip"), (cut - 6, "reapMoon"),
                    (cut + 18, "stagger")):
        c.event(f, what)
    c.events.sort()
    return c


def killing(size):
    s = SIZES[size]
    up, h, rise = s["up"], s["heave"], s["rise"]
    q = s["drag"]
    m = lambda bit, far: bit + (far - bit) * q
    c = Reap("kill", size, dict(meet=12, contact=40, hold=128, cut=150, free=172, length=190))
    b = c.beats
    k, out, cut = b["contact"], b["hold"], b["cut"]
    c.guard(0)
    rows = bite(c, s, k)
    rows.update({
        k + 7: dict(yaw=20, lean=35, side=-5, y=-1.2 + rise, z=-1.6, lift=up - 30, tilt=up - 4),
        k + 13: dict(yaw=14, lean=33, y=-1.25 + rise, z=-1.55, lift=up - 31, tilt=up - 4),
        k + 22: dict(yaw=m(14, -56), lean=-27, side=10, x=0.2, y=-1.55 + rise, z=-1.55 + 0.6 * q, arm=m(-2, 20), lift=up - 40,
                     blade=-7, tilt=up - 14, slide=0.7, inn=0, larm=70, llift=8, lslide=0.5),
        # he sinks under the haft to get beneath the weight
        k + 33: dict(yaw=-30, lean=18, side=0, x=0.1, y=-1.75 + rise, z=-0.7, arm=6, lift=up - 46, blade=-3,
                     tilt=up - 14, slide=0.5, inn=18, larm=0, llift=-30),
        # and levers it up, both arms over the head, up on his toes
        k + 47: dict(yaw=-4, lean=-10, side=-4, x=0.0, y=-0.3, z=-0.9, arm=-4, lift=m(up - 30, 42 + up * 0.2), blade=0,
                     tilt=up + 8 * h, slide=0.7, inn=20),
        k + 55: dict(yaw=2, lean=-14, y=-0.2, z=-0.8, lift=m(up - 28, 46 + up * 0.2), tilt=up + 11 * h, inn=22),
        # down like a flail
        k + 62: dict(yaw=10, lean=34, side=-6, y=-1.55, z=-1.6, arm=0, lift=up * 0.5 - 24, blade=2,
                     tilt=up - 14, slide=0.7, inn=8),
        k + 70: dict(yaw=12, lean=38, y=-1.65, z=-1.65, lift=up * 0.5 - 26, tilt=up - 15),
        # a boot on it, and he leans out flat against the hook
        k + 80: dict(yaw=m(10, -52), lean=-28, side=12, x=0.2, y=-1.1, z=-1.55 + 0.65 * q, arm=m(-2, 20), lift=-6 + up * 0.2,
                     blade=-7, tilt=max(10, up - 30), slide=0.7, inn=0, larm=75, llift=6),
        out: dict(yaw=m(8, -76), lean=-40, side=17, x=0.3, y=-1.3, z=-1.55 + 0.85 * q, arm=m(-2, 28), lift=-8 + up * 0.2,
                  blade=-8, tilt=max(10, up - 31), slide=0.7, larm=90, llift=14),
        # the rip throws him up and round
        out + 4: dict(yaw=10, lean=-4, side=0, x=0.05, y=-0.1, z=-0.6, arm=-10, lift=26, blade=72, tilt=38, slide=0.6,
                      larm=95, llift=5),
        out + 11: dict(yaw=170, lean=6, y=0.55, z=-0.5, arm=-30, lift=24, blade=196, tilt=50, larm=100),
        out + 17: dict(yaw=282, lean=10, y=0.0, z=-0.8, arm=-55, lift=12, blade=252, tilt=up * 0.3 + 18, slide=0.7),
        # landed: the reap, laid almost flat behind it
        cut: dict(yaw=388, lean=34, side=-14, x=-0.2, y=-1.6, z=-1.55, arm=-10, lift=up * 0.4 - 16, blade=362,
                  tilt=up * 0.45 - 4, slide=0.7, inn=4, larm=120, llift=6, lslide=0.4),
        cut + 6: dict(yaw=434, lean=34, side=-14, y=-1.5, z=-1.6, arm=28, lift=4, blade=474, tilt=28, larm=145,
                      llift=20),
        cut + 16: dict(yaw=448, lean=32, y=-1.55, z=-1.6, arm=32, lift=8, blade=497, tilt=38),
        # and he stands up into it, the back to the boss half turned, while it falls
        b["free"]: dict(yaw=436, lean=8, side=-6, y=-0.9, z=-1.0, arm=30, lift=6, blade=488, tilt=36, larm=110,
                        llift=-20),
        b["length"] - 10: dict(yaw=366, lean=8, side=0, x=0.05, y=-0.55, z=-0.2, arm=10, lift=-28, blade=384, tilt=6,
                               slide=0.2, inn=0, larm=10, llift=-55, lslide=0.0),
    })
    c.reap(rows, level(rows, k, out, cut), (k,))
    spin(c, out, cut, ((1.3, 0.8, 0, -60), (-0.9, -2.7, 0, 25)))
    feet(c, k + 15, (1.15, 1.0, 0, -48), (-0.7, -2.6, 0, 6))
    feet(c, k + 20, (1.25, 1.85, 0.45, -60), (-0.7, -2.6, 0, 6), "out")
    feet(c, k + 24, (1.3, 2.0, 0, -62), (-0.7, -2.6, 0, 6), "in")
    feet(c, k + 38, (1.3, 2.0, 0, -62), (-0.7, -2.6, 0, 6))
    feet(c, k + 47, (1.15, 0.9, 0, -45), (-0.75, -2.0, 0, 6), "inout")
    feet(c, k + 56, (1.15, 0.9, 0, -45), (-0.75, -2.0, 0, 6))
    feet(c, k + 62, (1.3, 1.2, 0, -55), (-0.75, -2.8, 0, 6), "in")
    feet(c, k + 72, (1.3, 1.2, 0, -55), (-0.75, -2.8, 0, 6))
    # the front boot goes up on it
    feet(c, k + 80, (1.3, 1.5, 0, -60), (-0.45, -3.0, 1.25, 0), "out")
    feet(c, out, (1.3, 1.5, 0, -60), (-0.45, -3.25, 1.35, 0))
    feet(c, b["free"], (1.3, 0.8, 0, -60), (-0.9, -2.7, 0, 25))
    c.hands(k + 18, False, over=4)
    c.hands(k + 36, True, at=GRIP, over=6)
    c.hands(k + 76, False, over=5)
    settle(c, rows, b["free"], 1)

    c.depth = [(k, 0.6), (k + 8, 1.3), (k + 70, 1.4), (out, 0.9)]
    c.held(k, lean=0)
    c.held(k + 3, lean=-6, head=26, chest=8)
    c.held(k + 10, lean=4, head=-18, chest=-10)
    c.held(k + 22, lean=20 * h, yaw=8 * h, head=28, chest=14)
    c.held(k + 33, lean=16 * h, head=-10, chest=2)
    # levered off its knees, arching over, then face first into the floor and a bounce
    c.held(k + 47, lean=-6 * h, roll=-6 * h, head=32, chest=16)
    c.held(k + 55, lean=-10 * h, roll=-8 * h, head=38, chest=18)
    c.held(k + 62, lean=36 * h, head=24, chest=10)
    c.held(k + 66, lean=30 * h, head=-30, chest=-12)
    c.held(k + 71, lean=34 * h, head=-8)
    c.held(k + 80, lean=26 * h, yaw=6 * h, head=22, chest=14)
    c.held(out, lean=22 * h, yaw=8 * h, roll=6 * h, head=34, chest=18)
    # dragged up after the point, the last reap stops it, it hangs, the knees take it
    c.freed(out + 6, at=(0, 0.5 * h, -0.4), lean=18 * h, head=-30, chest=-16)
    c.freed(cut - 3, at=(0, 0.6 * h, 0), lean=2 * h, head=20, chest=12)
    c.freed(cut + 4, at=(0.5 * h, 0.7 * h, 0.2), lean=-8 * h, roll=10 * h, yaw=20 * h, head=36, chest=18)
    c.freed(cut + 16, at=(0.5 * h, 0.7 * h, 0.2), lean=-8 * h, roll=11 * h, yaw=21 * h, head=28, chest=14)
    c.freed(cut + 27, at=(0.5 * h, -0.5 - 1.6 * (1 - h), 0.3), lean=20, roll=6, yaw=22 * h, head=-26, chest=-14, home=1)
    c.freed(cut + 32, at=(0.5 * h, -0.2 - 1.6 * (1 - h), 0.3), lean=14, roll=5, yaw=22 * h, head=-12, chest=-8, home=1)
    c.freed(b["length"], at=(0.3 * h, -0.3 - 1.4 * (1 - h), 0), lean=16, roll=5, yaw=18 * h, head=-28, chest=-14, home=1)
    camera(c, (k + 22, (10.5, -1.4, -1.0), (0, 0.0, -4.6)), (k + 52, (11.0, -2.1, -0.6), (0, 1.0, -4.6)),
           (k + 68, (9.5, -1.0, -2.2), (0, -0.7, -5.2)), (out - 4, (9.0, -1.7, -1.4), (0, -0.2, -4.6)))
    for f, what in ((k + 8, "sink"), (k + 20, "reapHook"), (k + 44, "haul"), (k + 62, "slam"), (k + 80, "reapHook"),
                    (out, "rip"), (cut - 6, "reapMoon"), (cut + 27, "fall")):
        c.event(f, what)
    c.events.sort()
    return c


VERSIONS = {"break": breaking, "kill": killing}


def drawn():
    """The scythe of the pictures, shaped like night_great.py makes it (draw6 still has the old short one)."""
    wood, steel, gold = (60, 44, 36), (190, 196, 212), (210, 170, 80)
    out = [((.3, .3, 7.8), (0, 0, -1.4), wood), ((.45, .5, .6), (0, 0, -HEAD), gold)]
    for i in range(1, 19):
        d = i * 0.29
        y, z = along(d)
        wide = 0.22 + 0.55 * min(1, d / 4)
        out.append(((.16, wide, wide), (0, y, z), steel))
    out.append(((.14, .22, .22), (0, *along(0)), steel))
    return out


def main(args):
    import finish6
    sys.modules["scythe"] = sys.modules[__name__]
    if not args or args[0] == "export":
        print("stance from", STANCE_FROM)
        finish6.main(["--kit", "scythe"])
        here = "from finish_kits/scythe.py"
        for name in ("Clips6FinishScytheBreak", "Clips6FinishScytheKill", os.path.join("FinisherKits", "scythe")):
            path = os.path.join(finish6.OUT, name + ".luau")
            with open(path, newline="") as f:
                text = f.read().replace(here, "from races6/night_scythe_finish.py").replace(
                    "finish6.py --kit scythe", "races6/night_scythe_finish.py export")
            with open(path, "w", newline="\n") as f:
                f.write(text)
    else:
        import draw6
        draw6.WEAPONS["scythe"] = drawn()
        only = args[args.index("--only") + 1] if "--only" in args else ""
        rest = ["--only", only] if only else []
        if args[0] == "check":
            finish6.main(["--kit", "scythe", "--check", *rest])
        else:
            for name in ("--step", "--px"):
                if name in args:
                    rest += [name, args[args.index(name) + 1]]
            finish6.main(["--kit", "scythe", "--film", args[1], *rest])


if __name__ == "__main__":
    main(sys.argv[1:])
