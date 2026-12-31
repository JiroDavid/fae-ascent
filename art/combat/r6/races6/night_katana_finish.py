"""Umbral's one handed katana against a boss that is down: "Still Water" (docs/combat/NIGHT_FINISHERS.md).

    break: shadow step in, blade put away, iai coil; the draw cut bites, both hands drive it deeper, the edge is rolled, the
    whole body rips it out; flick, resheathe, and the CLICK of the guard is the second blow. One slow rise, still sheathed.
    kill: the draw cut passes across him, the turn goes on until his back is to the boss and the blade is driven backwards
    under its ribs; he tears away, flicks it, resheathes with his back to it, and on the click it falls on its back.

    cd art/combat/r6/races6
    /mnt/e/tools/fae-py/bin/python3 -B night_katana_finish.py                 export (Clips6FinishKatana*, FinisherKits/katana)
    /mnt/e/tools/fae-py/bin/python3 -B night_katana_finish.py --check
    /mnt/e/tools/fae-py/bin/python3 -B night_katana_finish.py --film DIR      as finish6.py --kit, same options

The kit module of finish6.py is this file (it answers to the name "katana"), there is no finish_kits/katana.py."""
import os
import sys
from math import sin, cos, radians

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import body6 as B
import night_katana as K
import rigmath as R
import gate6
from heavy6 import smooth
from pair6 import Cut
from rigmath import add, sub, mul, move, unit

# the guard it starts and ends in, the length of the blade, the drawing of it and of the scabbard: the animator's
STANCE, TIP, SCABBARD = K.STANCE, K.TIP, K.SCABBARD
UPEDGE = (0, 1, 0)
# one square arm does not reach the far hip: this is where the right fist takes the blade that is in the scabbard
DRAWN = R.grasp((-0.35, -0.45, -0.95), unit((-0.42, -0.3, 0.86)), UPEDGE)
# the left fist at the mouth of the scabbard, as in the guard
MOUTHFIST = R.grasp(*K.STANCE["left"][:3])

def weight(rows, f):
    return max(0.0, min(1.0, smooth(rows, f))) if rows else 0.0


class Iai(Cut):
    """A Cut with a scabbard. saya: how far the right fist is at the hip with the blade put away; noto: how far the blade
    is really in the scabbard (it belongs to nobody then); mouth: the left fist at the mouth; palm: the left fist drives
    on the back of the blade. All rows of (frame, 0 to 1)."""

    def __init__(self, *args, **more):
        super().__init__(*args, **more)
        self.saya, self.noto, self.mouth, self.palm = [], [], [], []

    def sample(self, frame, resolved=True):
        pose = super().sample(frame, resolved)
        if not resolved:
            return pose
        torso = R.motion(pose["hips"])
        w = weight(self.saya, frame)
        if w > 0:
            pose["right"] = R.blend(pose["right"], torso * DRAWN, w)
        w = weight(self.mouth, frame)
        if w > 0:
            pose["left"] = R.blend(pose["left"], torso * MOUTHFIST, w)
        w = weight(self.palm, frame)
        if w > 0:
            blade = pose["right"]
            at = add(blade.point((0, 0, -0.55)), blade.turn((0, 0.35, 0)))
            goal = R.grasp(at, mul(blade.z, -1), blade.y)
            pose["left"] = R.blend(pose["left"], goal, w)
        blade = pose["right"]
        if blade.point((0, 0, -self.tip))[1] < -2.9:
            aim = mul(blade.z, -1)
            high = max(-0.95, (-2.9 - blade.p[1]) / self.tip)
            flat = unit((aim[0], 0, aim[2]))
            long = (1 - high * high) ** 0.5
            pose["right"] = R.grasp(blade.p, (flat[0] * long, high, flat[2] * long), blade.y)
        return pose

    def frames(self):
        if getattr(self, "made", None):
            return self.made
        out = super().frames()
        for f, parts in enumerate(out):
            w = weight(self.noto, f)
            if w > 0:
                parts["RW"] = R.blend(parts["RW"], parts["Torso"] * SCABBARD, w)
                parts["hold"]["RW"] = "N"
            if w < 0.95:
                parts["RW"] = self.clear(parts)
        return out

    def worst(self, blade, parts):
        """How deep the blade is in him or under the floor."""
        along = [1 + (self.tip - 1) * i / 11 for i in range(12)]
        deep = max(gate6.in_body(blade.point((0, 0, -a)), parts) for a in along)
        return deep + max(0.0, -3.0 - blade.point((0, 0, -self.tip))[1])

    def clear(self, parts):
        """Turned round the fist by as little as takes the blade out of his own blocks and out of the floor."""
        blade, frame = parts["RW"], parts["Torso"].rot()
        if self.worst(blade, parts) <= 0.01:
            return blade
        best = (self.worst(blade, parts), blade)
        for degrees in range(4, 65, 4):
            a = radians(degrees)
            for turn in (R.ry(a), R.ry(-a), R.rx(a), R.rx(-a), R.rz(a), R.rz(-a)):
                made = (frame * turn * frame.inv() * blade.rot()).at(blade.p)
                bad = self.worst(made, parts)
                if bad <= 0.01:
                    return made
                if bad < best[0]:
                    best = (bad, made)
        return best[1]


# up: how far the blade climbs into the boss (degrees). rise: studs the fist is higher for it. heave: how much this size
# is thrown about. eye: from where the blow is watched, off the blade line. look: what the lens is aimed at, height and depth
SIZES = {
    "person": dict(up=9, rise=0.1, heave=1.0, far=10.0, high=0.8, look=(-0.6, -5.0)),
    "big": dict(up=22, rise=0.25, heave=0.7, far=11.5, high=0.6, look=(0.3, -5.3)),
    "giant": dict(up=38, rise=0.4, heave=0.35, far=15.0, high=0.4, look=(1.8, -5.6)),
}


# the beaten boss on the floor, by size: lean, roll and the height that rests it there (over on its side, the giant back)
FALL = {"person": (40, 90, 1.4), "big": (40, 75, 2.0), "giant": (-60, 15, 1.9)}


def feet(c, frame, right, left, ease=None):
    c.key(frame, ease, right_foot=right, left_foot=left)


def track(c, name, *rows):
    getattr(c, name).extend(rows)


def heads(c, *rows):
    for f, pitch, yaw in rows:
        c.key(f, "inout", head=(pitch, yaw, 0))


def home_feet(c, frame, ease=None):
    feet(c, frame, STANCE["right_foot"], STANCE["left_foot"], ease)


def over_shoulder(s, angle, side=1):
    """A place for the lens behind the attacker, angle degrees off the blade line, and what it looks at."""
    y, z = s["look"]
    a = radians(angle)
    return (0.4 + side * s["far"] * sin(a), s["high"], z + s["far"] * cos(a)), (0.4, y, z)


def start(c):
    """Stance, then a step of shadow to the mark."""
    c.guard(0)
    home_feet(c, 0)
    feet(c, 6, (0.8, -0.2, 0.6, 0), (-0.8, 0.9, 0.9, 30), "out")
    c.event(2, "dash")


# the blade goes home round the left side, never through him
def away(rows):
    rows[4] = dict(yaw=20, lean=12, y=-0.7, arm=20, lift=-34, blade=35, tilt=-24, slide=0.1)
    rows[8] = dict(yaw=48, lean=17, y=-0.8, z=0.1, arm=30, lift=-36, blade=130, tilt=-20, slide=0.0)


def breaking(size):
    s = SIZES[size]
    up, rise, h = s["up"], s["rise"], s["heave"]
    c = Iai("katana", "break", size, "katana", STANCE, TIP,
            dict(meet=12, contact=36, hold=74, cut=108, free=116, length=144))
    b = c.beats
    k, out, cut, n = b["contact"], b["hold"], b["cut"], b["length"]
    start(c)
    coil = dict(yaw=68, lean=18, side=0, x=0.0, y=-0.8, z=0.2, arm=20, lift=-34, blade=150, tilt=-16, slide=0.0, inn=0)
    rows = {
        0: {},
        18: coil,
        # still winding while it waits
        k - 6: dict(coil, yaw=78, lean=22, y=-0.95, z=0.4),
        # half way round: the blade flat across the picture
        k - 2: dict(yaw=52, lean=24, y=-0.95, z=-0.6, arm=-30, lift=-12, blade=84, tilt=2, slide=0.0),
        # sword arm, shoulder and blade in one line
        k: dict(yaw=44, lean=24, x=0.0, y=-0.8 + rise, z=-1.6, arm=-50, lift=-8 + up * 0.8, blade=2, tilt=up, slide=0.1),
        k + 6: dict(yaw=42, lean=25, y=-0.82 + rise, z=-1.64, arm=-50, blade=0),
        # the left hand is on the pommel: he squares up over it and drives, front knee under him
        k + 12: dict(yaw=-8, lean=33, x=0.0, y=-1.1 + rise, z=-1.95, arm=14, lift=-6 + up * 0.8, blade=3, tilt=up, slide=0.05),
        k + 20: dict(yaw=-12, lean=36, y=-1.2 + rise, z=-2.05, arm=18, lift=-4 + up * 0.8),
        # the twist: edge up, hips wind the other way
        k + 26: dict(yaw=-14, lean=30, side=8, y=-1.12 + rise, z=-1.9, arm=14, lift=-6 + up * 0.8, blade=6, tilt=up + 2),
        out - 4: dict(yaw=2, lean=34, side=-3, y=-1.25 + rise, z=-1.95, arm=4, blade=5, tilt=up),
        # loaded: wound over the blade
        out + 2: dict(yaw=28, lean=40, side=0, x=-0.15, y=-1.3 + rise, z=-1.95, arm=-22, lift=-14 + up * 0.6, blade=4, tilt=up, slide=0.05),
        # the whole body rips back and round, the blade trails low and wide
        out + 8: dict(yaw=-72, lean=4, side=-10, x=0.5, y=-1.0, z=-1.15, arm=-48, lift=-34, blade=-118, tilt=-18, slide=-0.05),
        out + 13: dict(yaw=-86, lean=6, side=-8, x=0.6, y=-1.05, z=-1.05, arm=-58, lift=-30, blade=-150, tilt=-14),
        # chiburi
        out + 18: dict(yaw=-50, lean=4, side=0, x=0.4, y=-0.8, z=-1.1, arm=-46, lift=8, blade=-56, tilt=28, slide=0.0),
        out + 22: dict(yaw=-42, lean=10, y=-0.9, arm=-50, lift=-34, blade=-84, tilt=-38, slide=0.05),
        out + 25: dict(yaw=-42, lean=10, y=-0.9, arm=-50, lift=-33, blade=-82, tilt=-36),
        # round to the mouth of the scabbard, unhurried
        cut - 6: dict(yaw=24, lean=4, x=0.1, y=-0.75, z=-1.0, arm=26, lift=-24, blade=92, tilt=-8, slide=0.0),
        cut: dict(yaw=34, lean=8, x=0.0, y=-0.85, z=-0.95, arm=40, lift=-30, blade=140, tilt=-16),
        cut + 6: dict(yaw=36, lean=14, y=-0.95),
        cut + 16: dict(yaw=36, lean=12, y=-0.93),
        # one slow rise, the hand never leaves the hilt
        n - 2: dict(yaw=14, lean=-3, x=0.05, y=-0.35, z=-0.8),
        n: {},
    }
    away(rows)
    rows[n] = dict(rows[n - 2])
    edges = {k: (1, 0, 0), k + 20: (1, 0, 0), k + 26: (0, 1, 0), out - 4: (0, 1, 0), out + 8: (1, 0, 0), out + 13: (1, 0, 0)}
    c.sweep(rows, edges=edges, blows=(k,))
    track(c, "saya", (0, 0), (5, 0), (12, 1), (k - 6, 1), (k - 2, 0), (cut - 8, 0), (cut - 1, 1), (n, 1))
    track(c, "noto", (0, 0), (10, 0), (15, 1), (k - 6, 1), (k - 4, 0), (cut - 4, 0), (cut, 1), (n, 1))
    track(c, "mouth", (0, 1), (k + 1, 1), (k + 6, 0), (out + 10, 0), (cut - 10, 1), (n, 1))
    # both hands on it for the drive
    c.hands(k + 11, True, at=0.62, over=7)
    c.hands(out + 6, False, over=4)
    heads(c, (12, 4, 0), (k - 6, -10, 0), (k + 20, -16, 0), (out + 8, 4, 0), (cut - 2, -8, 0), (cut + 5, -30, 0),
          (cut + 16, -26, 0), (n, 6, 0))
    feet(c, b["meet"] - 1, (0.6, -0.9, 0.35, 20), (-0.9, 0.6, 0.45, 55))
    feet(c, 18, (0.6, -1.2, 0, 30), (-0.9, 0.7, 0, 62), "in")
    feet(c, k - 5, (0.6, -1.2, 0, 30), (-0.9, 0.7, 0, 62))
    # the front boot stamps through with the draw, the rear leg stays braced
    feet(c, k - 4, (0.6, -1.3, 0.35, 25), (-0.9, 0.7, 0, 62))
    feet(c, k - 2, (0.7, -2.2, 0.45, 5), (-0.9, 0.65, 0, 55), "out")
    feet(c, k, (0.7, -2.75, 0, -8), (-0.9, 0.6, 0, 40), "in")
    feet(c, k + 8, (0.7, -2.75, 0, -8), (-0.9, 0.6, 0, 40))
    feet(c, k + 13, (0.7, -2.9, 0, -8), (-0.9, 0.1, 0, 32), "inout")
    feet(c, out + 2, (0.7, -2.9, 0, -8), (-0.9, 0.1, 0, 32))
    # the rear foot steps out as he rips it
    feet(c, out + 5, (0.8, -2.6, 0, -30), (-1.3, 0.6, 0.5, -10), "out")
    feet(c, out + 9, (0.9, -2.3, 0, -55), (-1.45, 0.7, 0, -40), "in")
    feet(c, cut - 14, (0.9, -2.3, 0, -55), (-1.45, 0.7, 0, -40))
    feet(c, cut - 8, (0.7, -1.9, 0.3, 0), (-1.0, 0.4, 0, 30), "inout")
    feet(c, cut - 2, (0.7, -1.8, 0, 6), (-1.0, 0.4, 0, 40))
    feet(c, cut + 16, (0.7, -1.8, 0, 6), (-1.0, 0.4, 0, 40))
    feet(c, n, (0.7, -1.6, 0, 0), (-0.85, 0.2, 0, 30), "inout")
    c.mark("recover", b["free"])

    c.depth = [(k, 1.9), (k + 6, 2.1), (k + 12, 2.7), (k + 20, 2.95), (k + 26, 2.9), (out - 4, 2.8), (out, 2.3)]
    c.held(k, lean=0)
    # snapped back at once, then it sags over the blade
    c.held(k + 2, lean=-9 * h, head=30, chest=26)
    c.held(k + 6, lean=-7 * h, head=22, chest=18)
    c.held(k + 12, lean=-2 * h, head=6, chest=4)
    c.held(k + 20, lean=3 * h, head=-14, chest=-8)
    c.held(k + 26, lean=-3 * h, roll=9 * h, yaw=6 * h, head=26, chest=16)
    c.held(out - 4, lean=3 * h, roll=3 * h, head=-18, chest=-10)
    c.held(out, lean=4 * h, head=-24, chest=-14)
    # it is pulled after the blade
    c.freed(out + 2, at=(0, 0, -0.1 * h), lean=13 * h, head=-30, chest=-18)
    c.freed(out + 8, at=(0, 0, -0.45 * h), lean=15 * h, yaw=-22 * h, roll=-8 * h, head=-12, chest=-10)
    c.freed(out + 18, at=(0, 0, -0.3 * h), lean=7 * h, yaw=-12 * h, head=-8)
    c.freed(cut - 1, at=(0, 0, -0.2 * h), lean=6 * h, yaw=-10 * h, head=-14, chest=-6)
    # the click: chest jolts, head drops, then it is thrown back and goes down on itself
    c.freed(cut + 2, at=(0, 0.35 * h, 0.5 * h), lean=-17 * h, yaw=8 * h, roll=9 * h, head=34, chest=28)
    c.freed(cut + 8, at=(0, -0.1 * h, 0.9 * h), lean=-6 * h, roll=4 * h, head=-38, chest=-20, home=0.5)
    c.freed(cut + 18, at=(0.2, -0.2 * h, 1.4 * h), lean=8 * h, roll=-6 * h, head=-32, chest=-18, home=1)
    c.freed(n, at=(0, -0.3 * h, 1.5 * h), lean=12 * h, head=-28, chest=-14, home=1)

    c.lens(0, (9.5, -0.2, 4.0), (0.4, -0.5, -3.6))
    c.lens(k - 7, (9.2, 0.2, 1.6), (0.1, -0.7, -2.4))
    c.lens(k, *over_shoulder(s, 56), cut=True)
    c.lens(out - 2, *over_shoulder(s, 50))
    y, z = s["look"]
    c.lens(out + 8, (-3.0, 1.6, z + s["far"] * 1.15), (0.5, y, z + 1.0))
    c.lens(cut - 2, (9.0, 0.0, 1.6), (0.3, -0.4, -3.0))
    c.lens(n, (9.6, 0.4, 2.2), (0.3, -0.4, -3.2))
    for f, what in ((18, "plant"), (k - 2, "draw"), (k, "step"), (k, "contact"), (k + 12, "sink"), (k + 26, "twist"),
                    (out + 3, "drag"), (out + 22, "flick"), (cut, "noto"), (cut + 8, "stagger")):
        c.event(f, what)
    c.events.sort()
    return c


def killing(size):
    s = SIZES[size]
    up, rise, h = s["up"], s["rise"], s["heave"]
    c = Iai("katana", "kill", size, "katana", STANCE, TIP,
            dict(meet=12, contact=42, hold=112, cut=154, free=164, length=194))
    b = c.beats
    k, out, cut, n = b["contact"], b["hold"], b["cut"], b["length"]
    start(c)
    coil = dict(yaw=68, lean=20, side=0, x=0.0, y=-0.82, z=0.2, arm=20, lift=-34, blade=150, tilt=-16, slide=0.0, inn=0)
    rows = {
        0: {},
        16: coil,
        20: dict(coil, yaw=78, lean=22, y=-0.92, z=0.35),
        # the passing cut, flat, straight across the body of it
        24: dict(yaw=48, lean=26, y=-0.95, z=-1.1, arm=-22, lift=-6, blade=76, tilt=up * 0.5, slide=0.05),
        27: dict(yaw=20, lean=28, y=-0.95, z=-1.6, arm=-20, lift=-4 + up * 0.5, blade=2, tilt=up * 0.7),
        30: dict(yaw=-48, lean=24, y=-0.95, z=-1.5, arm=-24, lift=-8, blade=-76, tilt=up * 0.5),
        # he goes on round with it, low, and draws it in by his hip
        k - 8: dict(yaw=-118, lean=8, x=-0.1, y=-0.85, z=-0.9, arm=-58, lift=-28, blade=-200, tilt=-4, slide=0.0),
        k - 3: dict(yaw=-176, lean=4, y=-0.95, z=-0.7, arm=-104, lift=-34, blade=-340, tilt=up * 0.6, slide=-0.2),
        # driven back under the ribs, his back to it
        k: dict(yaw=-196, lean=22, x=-0.15, y=-0.85 + rise, z=-1.6, arm=-150, lift=-18 + up * 0.8, blade=-360, tilt=up + 3, slide=0.1),
        k + 8: dict(yaw=-197, lean=23, y=-0.9 + rise, z=-1.66, arm=-150),
        # pushed deeper, then the wrist rolls and the hips wind against it
        k + 22: dict(yaw=-204, lean=31, side=6, x=-0.25, y=-1.1 + rise, z=-2.05, arm=-148, lift=-14 + up * 0.8, tilt=up + 4),
        k + 36: dict(yaw=-176, lean=18, side=-8, x=0.05, y=-0.9 + rise, z=-1.85, arm=-160, lift=-18 + up * 0.8, blade=-356, tilt=up + 4),
        k + 50: dict(yaw=-182, lean=22, side=-3, y=-0.95 + rise, z=-1.9, arm=-156, blade=-358, tilt=up + 3),
        out - 6: dict(yaw=-198, lean=30, y=-1.0 + rise, z=-2.0, arm=-148, blade=-360, tilt=up + 4),
        # loaded
        out + 4: dict(yaw=-204, lean=36, side=0, x=-0.3, y=-1.3 + rise, z=-2.0, arm=-146, lift=-20 + up * 0.6, blade=-362, slide=0.05),
        # he tears away from it: the whole body swings round, the blade low and wide behind him
        out + 10: dict(yaw=-292, lean=8, side=-10, x=0.4, y=-1.0, z=-0.5, arm=-62, lift=-34, blade=-376, tilt=-18, slide=-0.05),
        out + 16: dict(yaw=-306, lean=8, side=-8, x=0.45, y=-1.05, z=0.0, arm=-66, lift=-32, blade=-398, tilt=-15),
        # chiburi
        out + 21: dict(yaw=-270, lean=2, side=0, x=0.2, y=-0.8, z=0.3, arm=-44, lift=22, blade=-290, tilt=46, slide=0.0),
        out + 25: dict(yaw=-258, lean=10, y=-0.9, z=0.4, arm=-54, lift=-34, blade=-320, tilt=-38, slide=0.05),
        out + 28: dict(yaw=-258, lean=10, y=-0.9, z=0.4, arm=-54, lift=-33, blade=-318, tilt=-36),
        # to the hip, his back still to it
        cut - 6: dict(yaw=-190, lean=-6, x=0.0, y=-0.75, z=0.5, arm=26, lift=-24, blade=-128, tilt=-8, slide=0.0),
        cut: dict(yaw=-176, lean=-14, y=-0.55, arm=40, lift=-30, blade=-80, tilt=-16),
        cut + 6: dict(yaw=-174, lean=-19, y=-0.65),
        cut + 16: dict(yaw=-174, lean=-16, y=-0.62),
        # one slow rise
        n - 4: dict(yaw=-200, lean=1, x=0.0, y=-0.3, z=0.55),
        n: {},
    }
    away(rows)
    rows[n] = dict(rows[n - 4])
    edges = {27: (1, 0, 0), k: (0, -1, 0), k + 22: (0, -1, 0), k + 36: (-1, 0.2, 0), out: (-1, 0.2, 0), out + 16: (1, 0, 0)}
    c.sweep(rows, edges=edges, blows=(k,))
    track(c, "saya", (0, 0), (5, 0), (12, 1), (19, 1), (23, 0), (cut - 12, 0), (cut - 3, 1), (n, 1))
    # the blade stops a hand short of home and goes the last of it at once: that is the click
    track(c, "noto", (0, 0), (10, 0), (15, 1), (19, 1), (21, 0), (cut - 8, 0), (cut - 4, 0.7), (cut - 2, 0.75), (cut, 1), (n, 1))
    track(c, "mouth", (0, 1), (n, 1))
    heads(c, (12, 4, 0), (20, -10, 0), (k - 4, -4, 0), (k + 2, -30, 0), (out - 4, -32, 0), (out + 10, -6, 0),
          (cut - 2, -14, 0), (cut + 5, -34, 0), (cut + 16, -30, 0), (n, 6, 0))
    feet(c, b["meet"] - 1, (0.6, -0.9, 0.35, 20), (-0.9, 0.6, 0.45, 55))
    feet(c, 16, (0.6, -1.2, 0, 30), (-0.9, 0.7, 0, 62), "in")
    feet(c, 20, (0.6, -1.2, 0, 30), (-0.9, 0.7, 0, 62))
    feet(c, 22, (0.6, -1.3, 0.35, 25), (-0.9, 0.7, 0, 62))
    feet(c, 25, (0.7, -2.2, 0.4, -10), (-0.9, 0.65, 0, 45), "out")
    feet(c, 29, (0.8, -2.4, 0, -35), (-0.9, 0.5, 0, 20), "in")
    feet(c, 33, (0.95, -1.8, 0.3, -110), (-0.8, -0.3, 0.4, -70))
    # he lands with his back to it, the far foot by its own
    feet(c, k - 4, (-0.9, -0.7, 0, -176), (0.85, -1.2, 0.3, -170), "in")
    feet(c, k - 1, (-0.9, -0.7, 0, -186), (0.9, -2.2, 0.35, -196), "out")
    feet(c, k + 1, (-0.95, -0.75, 0, -198), (0.9, -2.6, 0, -206), "in")
    feet(c, out + 4, (-0.95, -0.75, 0, -198), (0.9, -2.6, 0, -206))
    feet(c, out + 8, (-1.0, 0.3, 0.45, -262), (0.9, -2.0, 0, -240), "out")
    feet(c, out + 12, (-0.75, 0.9, 0, -300), (0.85, -0.9, 0, -268), "in")
    feet(c, out + 19, (-0.75, 0.9, 0, -300), (0.85, -0.9, 0, -268))
    feet(c, cut - 8, (-1.0, 0.9, 0.3, -200), (0.9, -0.3, 0, -215), "inout")
    feet(c, cut - 2, (-1.0, 1.0, 0, -186), (0.9, -0.3, 0, -210))
    feet(c, cut + 16, (-1.0, 1.0, 0, -186), (0.9, -0.3, 0, -210))
    feet(c, n, (-0.85, 1.0, 0, -190), (0.8, 0.0, 0, -215), "inout")
    c.mark("recover", b["free"])

    c.depth = [(k, 2.4), (k + 8, 2.55), (k + 22, 3.4), (k + 36, 3.3), (k + 50, 3.0), (out, 3.1)]
    c.held(k, lean=0)
    c.held(k + 2, lean=-10 * h, head=32, chest=28)
    c.held(k + 7, lean=-7 * h, head=20, chest=16)
    c.held(k + 22, lean=0, head=-4, chest=-4)
    c.held(k + 36, lean=-3 * h, roll=11 * h, yaw=8 * h, head=28, chest=18)
    c.held(k + 50, lean=3 * h, roll=4 * h, head=-10, chest=-6)
    c.held(out - 6, lean=4 * h, roll=-5 * h, head=-22, chest=-12)
    c.held(out, lean=5 * h, head=-28, chest=-16)
    # it lurches after him, catches itself and stands there while he puts it away
    c.freed(out + 6, at=(0, 0, 0.1 * h), lean=14 * h, roll=6 * h, head=-28, chest=-18)
    c.freed(out + 20, at=(0, 0, 0.2 * h), lean=-4 * h, roll=-4 * h, head=20, chest=10)
    c.freed(cut - 1, at=(0, 0, 0.2 * h), lean=-5 * h, roll=-3 * h, head=22, chest=12)
    # the click: chest jolts, head drops, the knees give, and it goes over on its back and stays there
    c.freed(cut + 2, at=(0, 0.3 * h, 0.5 * h), lean=-16 * h, roll=8 * h, head=38, chest=28)
    c.freed(cut + 9, at=(0, -0.5 * h, 0.6 * h), lean=4, roll=4 * h, head=-40, chest=-22, home=0.5)
    lean, roll, lift = FALL[size]
    # the fall, the knock on the floor, one small bounce
    for f, share, up_, head, chest in ((22, 1.0, 0.0, 30, 10), (27, 0.93, 0.3, -10, -4), (32, 1.0, 0.0, 24, 6)):
        c.freed(cut + f, at=(0, lift + up_, 1.2), lean=lean * share, roll=roll * share, head=head, chest=chest, home=1)
    c.freed(n, at=(0, lift, 1.2), lean=lean, roll=roll, head=20, chest=4, home=1)

    c.lens(0, (9.5, -0.2, 4.0), (0.4, -0.5, -3.6))
    c.lens(24, (8.0, 0.4, 3.6), (0.3, -0.5, -3.6))
    c.lens(k - 6, (8.0, 0.4, 2.6), (0.3, -0.5, -3.8))
    # his back is to it now, so the sword arm is on the other side: the one cut goes there
    c.lens(k, *over_shoulder(dict(s, high=s["high"] + 1.8), 44, -1), cut=True)
    c.lens(out + 2, *over_shoulder(dict(s, high=s["high"] + 1.8), 40, -1))
    y, z = s["look"]
    c.lens(out + 16, (-s["far"], s["high"], z + s["far"] * 0.8), (0.0, y, z + 1.6))
    c.lens(cut - 2, (-7.6, 0.2, 4.6), (-0.2, -0.6, -2.4))
    c.lens(cut + 16, (-9.0, 0.6, 4.6), (-0.3, -1.0, -3.4))
    c.lens(n, (-9.6, 1.2, 4.6), (-0.3, -1.2, -3.6))
    for f, what in ((16, "plant"), (24, "draw"), (k, "step"), (k, "contact"), (k + 20, "sink"), (k + 36, "twist"),
                    (out + 6, "drag"), (out + 25, "flick"), (cut, "noto"), (cut + 20, "fall")):
        c.event(f, what)
    c.events.sort()
    return c


VERSIONS = {"break": breaking, "kill": killing}


if __name__ == "__main__":
    sys.modules["katana"] = sys.modules[__name__]
    import finish6
    args = sys.argv[1:]
    finish6.main(["--kit", "katana", *args])
    if "--check" not in args and "--film" not in args:
        # finish6 names a file of finish_kits in the heading; the source of this kit is here
        names = ["FinisherKits/katana.luau", "Clips6FinishKatanaBreak.luau", "Clips6FinishKatanaKill.luau"]
        for name in names:
            path = os.path.join(finish6.OUT, name)
            text = open(path).read().replace("finish6.py --kit katana from finish_kits/katana.py",
                                             "races6/night_katana_finish.py")
            with open(path, "w", newline="\n") as f:
                f.write(text)
