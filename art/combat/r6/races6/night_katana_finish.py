"""Umbral's one handed katana against a boss that is down: "Still Water" (docs/combat/NIGHT_FINISHERS.md).

    break: shadow step in, blade put away, iai crouch; the draw cut bites, the left hand drives it deeper, the edge is
    rolled, the whole length is dragged out past him; flick, slow resheathe, and the CLICK of the guard is the second blow.
    kill: the draw cut passes across him, the turn goes on until his back is to the boss and the blade is driven backwards
    under its ribs; he walks off the blade without looking, flicks it, resheathes, and on the click it falls.

    cd art/combat/r6/races6
    /mnt/e/tools/fae-py/bin/python3 -B night_katana_finish.py                 export (Clips6FinishKatana*, FinisherKits/katana)
    /mnt/e/tools/fae-py/bin/python3 -B night_katana_finish.py --check
    /mnt/e/tools/fae-py/bin/python3 -B night_katana_finish.py --film DIR      as finish6.py --kit, same options

The kit module of finish6.py is this file (it answers to the name "katana"), there is no finish_kits/katana.py."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import body6 as B
import night_katana as K
import rigmath as R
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
        return out


# up: how far the blade climbs into the boss (degrees). rise: studs the fist is higher for it. heave: how much this size
# is thrown about
SIZES = {
    "person": dict(up=6, rise=0.05, heave=1.0),
    "big": dict(up=22, rise=0.25, heave=0.7),
    "giant": dict(up=38, rise=0.4, heave=0.35),
}


def feet(c, frame, right, left, ease=None):
    c.key(frame, ease, right_foot=right, left_foot=left)


def track(c, name, *rows):
    getattr(c, name).extend(rows)


def home_feet(c, frame, ease=None):
    feet(c, frame, STANCE["right_foot"], STANCE["left_foot"], ease)


def start(c):
    """Stance, then a step of shadow to the mark."""
    c.guard(0)
    home_feet(c, 0)
    feet(c, 6, (0.8, -0.2, 0.6, 0), (-0.8, 0.9, 0.9, 30), "out")
    c.event(2, "dash")


def breaking(size):
    s = SIZES[size]
    up, rise, h = s["up"], s["rise"], s["heave"]
    c = Iai("katana", "break", size, "katana", STANCE, TIP,
            dict(meet=12, contact=36, hold=74, cut=108, free=118, length=144))
    b = c.beats
    k, out, cut = b["contact"], b["hold"], b["cut"]
    start(c)
    low = dict(yaw=50, lean=27, side=0, x=0.1, y=-1.25, z=0.1, arm=58, lift=-30, blade=150, tilt=-18, slide=0.2, inn=0)
    rows = {
        0: {},
        8: dict(low, yaw=34, lean=18, y=-0.85),
        20: low,
        # it keeps sinking while it waits
        k - 5: dict(low, yaw=62, lean=33, y=-1.45, z=0.35),
        k - 2: dict(yaw=30, lean=31, y=-1.35, z=-0.7, arm=62, lift=-12, blade=96, tilt=up * 0.4, slide=0.45),
        # the draw: everything unwinds, the point stops inside it
        k: dict(yaw=-48, lean=27, x=0.0, y=-1.15 + rise, z=-1.6, arm=38, lift=-24 + up * 0.7, blade=8, tilt=up + 2, slide=0.65),
        k + 6: dict(yaw=-56, lean=27, y=-1.18 + rise, z=-1.68, arm=44, blade=10),
        # the left hand is on it: the whole body leans the blade deeper
        k + 18: dict(yaw=-64, lean=35, side=-4, x=-0.1, y=-1.4 + rise, z=-2.0, arm=52, lift=-26 + up * 0.7, blade=2, tilt=up - 3, slide=0.55),
        # edge rolled, hips the other way
        k + 27: dict(yaw=-44, lean=30, side=3, y=-1.3 + rise, z=-1.85, arm=36, lift=-18 + up * 0.7, blade=7, tilt=up + 1),
        out - 6: dict(yaw=-30, lean=32, side=0, x=0, y=-1.42 + rise, z=-1.8, arm=20, lift=-28 + up * 0.7, blade=14, tilt=up, slide=0.45),
        out: dict(yaw=-24, lean=33, y=-1.46 + rise, z=-1.7, arm=16, blade=18, slide=0.4),
        # dragged through: hips first, the whole length runs out past him, he ends beside it and low
        out + 3: dict(yaw=-76, lean=28, x=0.45, y=-1.4, z=-2.0, arm=-6, lift=-8 + up * 0.3, blade=-55, tilt=up * 0.6, slide=0.65),
        out + 7: dict(yaw=-112, lean=22, x=0.75, y=-1.35, z=-1.9, arm=-42, lift=-10, blade=-148, tilt=-2),
        out + 13: dict(yaw=-118, lean=20, y=-1.4, arm=-50, lift=-14, blade=-160, tilt=-9, slide=0.6),
        # chiburi: up beside the head and snapped down
        out + 18: dict(yaw=-78, lean=6, x=0.55, y=-0.85, z=-1.5, arm=-24, lift=34, blade=-70, tilt=52, slide=0.4),
        out + 22: dict(yaw=-72, lean=12, y=-1.0, arm=-58, lift=-30, blade=-126, tilt=-38, slide=0.65),
        out + 25: dict(yaw=-72, lean=12, y=-1.0, arm=-56, lift=-28, blade=-122, tilt=-36),
        # turns it home to the hip, the head still down
        cut - 12: dict(yaw=-112, lean=8, x=0.45, y=-0.85, z=-1.4, arm=10, lift=-8, blade=-20, tilt=14, slide=0.3),
        cut - 5: dict(yaw=-142, lean=-6, y=-0.7, z=-1.3, arm=40, lift=-18, blade=20, tilt=-6, slide=0.2),
        cut: dict(yaw=-148, lean=-11, y=-0.82, arm=42, lift=-24, blade=32, tilt=-14),
        b["free"]: dict(yaw=-148, lean=-11, y=-0.84, z=-1.25, arm=44, blade=34),
        b["length"] - 14: dict(yaw=-30, lean=12, x=0.1, y=-0.75, z=-0.4, arm=20, lift=-24, blade=20, tilt=-18),
    }
    edges = {k: (1, 0, 0), k + 18: (1, 0, 0), k + 27: (0, 1, 0), out: (0, 1, 0), out + 3: (1, 0, 0), out + 7: (1, 0, 0)}
    c.sweep(rows, edges=edges, blows=(k,))
    track(c, "saya", (0, 0), (3, 0), (10, 1), (k - 5, 1), (k - 1, 0), (cut - 11, 0), (cut - 2, 1), (b["length"] - 18, 1), (b["length"] - 5, 0))
    track(c, "noto", (0, 0), (8, 0), (13, 1), (k - 6, 1), (k - 3, 0), (cut - 6, 0), (cut - 1, 1), (b["length"] - 18, 1), (b["length"] - 12, 0))
    # the left hand holds the scabbard through the draw (and pulls it back), then drives the blade, then takes it again
    track(c, "mouth", (0, 1), (9, 1), (k + 1, 1), (k + 7, 0), (cut - 16, 0), (cut - 8, 1), (b["length"] - 16, 1), (b["length"] - 4, 0))
    track(c, "palm", (0, 0), (k + 2, 0), (k + 10, 1), (out - 2, 1), (out + 3, 0))
    feet(c, b["meet"] - 1, (0.6, -0.9, 0.35, 20), (-0.9, 0.6, 0.45, 55))
    feet(c, 18, (0.55, -1.45, 0, 28), (-0.95, 0.85, 0, 62), "in")
    feet(c, k - 4, (0.55, -1.45, 0, 28), (-0.95, 0.85, 0, 62))
    # the front boot stamps through with the draw
    feet(c, k - 1, (0.75, -2.3, 0.45, -5), (-0.95, 0.7, 0, 55), "out")
    feet(c, k + 1, (0.85, -2.75, 0, -18), (-0.95, 0.5, 0, 40), "in")
    feet(c, k + 12, (0.85, -2.75, 0, -18), (-0.9, -0.1, 0, 30), "inout")
    feet(c, out - 1, (0.85, -2.75, 0, -18), (-0.9, -0.1, 0, 30))
    feet(c, out + 3, (1.3, -2.6, 0.2, -60), (-0.6, -0.8, 0.35, -20), "out")
    feet(c, out + 8, (1.55, -2.2, 0, -85), (-0.55, -1.2, 0, -50), "in")
    feet(c, out + 16, (1.4, -2.1, 0, -75), (-0.55, -1.2, 0, -45))
    feet(c, cut - 14, (1.4, -2.1, 0, -75), (-0.55, -1.2, 0, -45))
    feet(c, cut - 6, (1.0, -0.6, 0, -150), (-0.55, -1.9, 0.3, -120), "inout")
    feet(c, b["free"] + 2, (1.0, -0.6, 0, -150), (-0.55, -1.9, 0, -130))
    home_feet(c, b["length"] - 4, "inout")
    c.mark("recover", b["free"])
    c.guard(b["length"], "inout")

    c.depth = [(k, 1.9), (k + 6, 2.1), (k + 18, 2.9), (k + 27, 2.9), (out - 6, 2.6), (out, 2.3)]
    c.held(k, lean=0)
    c.held(k + 3, lean=7 * h, yaw=-4 * h, head=-16, chest=8)
    c.held(k + 9, lean=5 * h, head=-6, chest=5)
    c.held(k + 18, lean=-7 * h, head=22, chest=13)
    c.held(k + 27, lean=4 * h, roll=8 * h, yaw=6 * h, head=-22, chest=-8)
    c.held(out - 6, lean=10 * h, roll=3 * h, head=-10, chest=-4)
    c.held(out, lean=12 * h, head=6, chest=4)
    # the drag turns it after him; then nothing of it moves until the click
    c.freed(out + 6, at=(0, 0, 0), lean=14 * h, yaw=-16 * h, roll=-6 * h, head=14, chest=10)
    c.freed(out + 14, at=(0, 0, 0), lean=8 * h, yaw=-12 * h, head=-6)
    c.freed(cut - 1, at=(0, 0, 0), lean=9 * h, yaw=-12 * h, head=-12)
    # the click: it opens. Snapped back, three heavy steps, down on itself
    c.freed(cut + 3, at=(0, 0.5 * h, 0.9 * h), lean=-26 * h, yaw=10 * h, roll=10 * h, head=34, chest=22)
    c.freed(cut + 12, at=(0.35, 0, 2.0 * h), lean=-14 * h, roll=-9 * h, head=-22, chest=-10, home=0.8)
    c.freed(cut + 22, at=(-0.3, 0.2 * h, 2.6 * h), lean=-18 * h, roll=8 * h, head=12, home=1)
    c.freed(b["length"], at=(0, -0.3, 2.9 * h), lean=16 * h, head=-28, chest=-14, home=1)

    wide = (0.4, -0.5, -3.6)
    c.lens(0, (10.5, -1.0, 3.0), wide)
    c.lens(k - 1, (8.6, -1.2, 1.4), (0, -0.6, -3.6))
    c.lens(k, (9.0, -0.6, -3.0), (0, -0.6, -3.9), cut=True)
    c.lens(out - 4, (8.0, -0.8, -3.8), (0, -0.6, -4.0))
    c.lens(out + 9, (10.4, -0.8, -1.6), (0, -0.4, -3.4))
    c.lens(cut - 2, (10.5, -1.2, 0.2), (0, -0.5, -3.4))
    c.lens(cut + 12, (11.0, -0.8, 1.8), (0, -0.3, -4.0))
    c.lens(b["length"], (11.0, -0.5, 2.0), (0, -0.5, -4.0))
    for f, what in ((18, "plant"), (k - 2, "draw"), (k, "step"), (k, "contact"), (k + 16, "sink"), (k + 27, "twist"),
                    (out + 2, "drag"), (out + 22, "flick"), (cut, "noto"), (cut + 22, "stagger")):
        c.event(f, what)
    c.events.sort()
    return c


def killing(size):
    s = SIZES[size]
    up, rise, h = s["up"], s["rise"], s["heave"]
    c = Iai("katana", "kill", size, "katana", STANCE, TIP,
            dict(meet=12, contact=42, hold=112, cut=154, free=164, length=194))
    b = c.beats
    k, out, cut = b["contact"], b["hold"], b["cut"]
    start(c)
    low = dict(yaw=54, lean=29, side=0, x=0.1, y=-1.3, z=0.1, arm=58, lift=-30, blade=150, tilt=-18, slide=0.2, inn=0)
    rows = {
        0: {},
        8: dict(low, yaw=36, lean=18, y=-0.85),
        17: low,
        21: dict(low, yaw=64, lean=34, y=-1.45, z=0.3),
        # the passing cut, flat across the whole of it
        24: dict(yaw=20, lean=28, y=-1.3, z=-0.9, arm=56, lift=-8, blade=72, tilt=up * 0.6, slide=0.6),
        27: dict(yaw=-52, lean=22, y=-1.1, z=-1.2, arm=-4, lift=0 + up * 0.5, blade=-58, tilt=up * 0.7, slide=0.65),
        # and he goes on round with it, the point climbing over his shoulder
        31: dict(yaw=-120, lean=8, y=-0.75, z=-0.9, arm=-50, lift=24, blade=-190, tilt=44, slide=0.4),
        # drawn in under his own arm, the point at it
        k - 6: dict(yaw=-176, lean=-4, x=-0.1, y=-0.8, z=-0.45, arm=-118, lift=-6, blade=-350, tilt=up + 8, slide=-0.3),
        k - 3: dict(yaw=-188, lean=2, y=-0.95 + rise, z=-0.7, arm=-132, blade=-360, tilt=up, slide=-0.3),
        # driven back, his whole back behind it
        k: dict(yaw=-204, lean=17, x=-0.15, y=-1.2 + rise, z=-1.55, arm=-148, lift=-14 + up * 0.7, blade=-360, tilt=up, slide=0.65),
        k + 8: dict(yaw=-206, lean=18, y=-1.23 + rise, z=-1.62, arm=-148),
        k + 24: dict(yaw=-222, lean=32, side=7, x=-0.3, y=-1.6 + rise, z=-2.05, arm=-146, lift=-16 + up * 0.7, blade=-362, tilt=up - 3, slide=0.6),
        # the wrist rolls and the hips wind against it
        k + 36: dict(yaw=-170, lean=12, side=-7, x=0.1, y=-1.1 + rise, z=-1.8, arm=-154, blade=-356, tilt=up + 2),
        k + 50: dict(yaw=-164, lean=5, side=-2, y=-0.9 + rise, z=-1.7, arm=-158, blade=-355, tilt=up),
        out - 6: dict(yaw=-196, lean=20, y=-1.42 + rise, z=-1.75, arm=-148, lift=-14 + up * 0.7, blade=-359, tilt=up, slide=0.55),
        out: dict(yaw=-194, lean=18, y=-1.36 + rise, z=-1.8, arm=-146, blade=-360),
        # he walks off the blade and does not look
        out + 4: dict(yaw=-186, lean=-2, x=0.0, y=-0.95, z=-0.4, arm=-150, lift=-16 + up * 0.3, blade=-362, tilt=up * 0.5, slide=0.55),
        out + 9: dict(yaw=-182, lean=-8, y=-0.75, z=0.55, arm=-140, lift=-22, blade=-368, tilt=-6),
        # chiburi
        out + 15: dict(yaw=-196, lean=-6, y=-0.65, z=0.6, arm=-40, lift=40, blade=-270, tilt=58, slide=0.45),
        out + 19: dict(yaw=-204, lean=8, y=-0.9, z=0.6, arm=-72, lift=-34, blade=-318, tilt=-42, slide=0.65),
        out + 23: dict(yaw=-204, lean=8, y=-0.9, arm=-70, lift=-32, blade=-314, tilt=-40),
        # to the hip, slowly, straightening as it goes in, then the last inch and his head goes down
        cut - 9: dict(yaw=-186, lean=-2, y=-0.6, z=0.6, arm=30, lift=-20, blade=-270, tilt=-10, slide=0.2),
        cut: dict(yaw=-170, lean=-11, y=-0.8, arm=40, lift=-24, blade=-228, tilt=-14),
        b["free"]: dict(yaw=-170, lean=-11, y=-0.82, z=0.6, arm=42, blade=-226),
        b["length"] - 14: dict(yaw=-315, lean=12, x=0.1, y=-0.75, z=0.2, arm=20, lift=-24, blade=-305, tilt=-18),
    }
    edges = {27: (1, 0, 0), k: (0, -1, 0), k + 24: (0, -1, 0), k + 36: (-1, 0.2, 0), out: (-1, 0.2, 0)}
    c.sweep(rows, edges=edges, blows=(k,))
    track(c, "saya", (0, 0), (3, 0), (10, 1), (20, 1), (24, 0), (cut - 17, 0), (cut - 4, 1), (b["length"] - 18, 1), (b["length"] - 5, 0))
    # the blade stops a hand short of home and goes the last of it at once: that is the click
    track(c, "noto", (0, 0), (8, 0), (13, 1), (19, 1), (22, 0), (cut - 12, 0), (cut - 6, 0.7), (cut - 2, 0.75), (cut, 1),
          (b["length"] - 18, 1), (b["length"] - 12, 0))
    track(c, "mouth", (0, 1), (9, 1), (b["length"] - 16, 1), (b["length"] - 4, 0))
    feet(c, b["meet"] - 1, (0.6, -0.9, 0.35, 20), (-0.9, 0.6, 0.45, 55))
    feet(c, 16, (0.55, -1.45, 0, 28), (-0.95, 0.85, 0, 62), "in")
    feet(c, 22, (0.55, -1.45, 0, 28), (-0.95, 0.85, 0, 62))
    feet(c, 25, (0.8, -2.0, 0.3, -30), (-0.95, 0.7, 0, 40), "out")
    feet(c, 28, (0.95, -2.1, 0, -55), (-0.95, 0.5, 0.2, 0), "in")
    feet(c, 33, (0.95, -1.8, 0.3, -130), (-0.6, -0.6, 0.5, -90))
    # he lands with his back to it, the far foot by its own
    feet(c, k - 4, (-0.9, -0.7, 0, -178), (0.85, -0.9, 0.3, -170), "in")
    feet(c, k - 1, (-0.9, -0.7, 0, -188), (0.9, -2.0, 0.35, -200), "out")
    feet(c, k + 1, (-0.95, -0.55, 0, -200), (0.9, -2.45, 0, -210), "in")
    feet(c, out - 1, (-0.95, -0.55, 0, -200), (0.9, -2.45, 0, -210))
    feet(c, out + 3, (-0.95, 0.5, 0.45, -180), (0.9, -2.0, 0, -200), "out")
    feet(c, out + 7, (-0.95, 1.6, 0, -170), (0.9, -1.4, 0.3, -185), "in")
    feet(c, out + 12, (-0.95, 1.6, 0, -170), (0.85, -0.2, 0, -200), "in")
    feet(c, b["free"], (-0.95, 1.6, 0, -170), (0.85, -0.2, 0, -200))
    feet(c, b["length"] - 17, (-0.3, 1.2, 0.6, -260), (0.6, -0.2, 0, -200))
    feet(c, b["length"] - 11, (0.5, -0.4, 0.7, -340), (-0.5, 0.4, 0.7, -290))
    feet(c, b["length"] - 5, (STANCE["right_foot"][0], STANCE["right_foot"][1], 0, STANCE["right_foot"][3] - 360),
         (STANCE["left_foot"][0], STANCE["left_foot"][1], 0, STANCE["left_foot"][3] - 360), "inout")
    c.mark("recover", b["free"])
    c.guard(b["length"], "inout", turns=-1)

    c.depth = [(k, 2.4), (k + 8, 2.6), (k + 24, 3.4), (k + 36, 3.4), (k + 50, 2.9), (out, 3.1)]
    c.held(k, lean=0)
    c.held(k + 3, lean=9 * h, head=-20, chest=10)
    c.held(k + 10, lean=6 * h, head=-8, chest=6)
    c.held(k + 24, lean=-12 * h, head=30, chest=16)
    c.held(k + 36, lean=6 * h, roll=11 * h, yaw=8 * h, head=-24, chest=-10)
    c.held(k + 50, lean=14 * h, roll=4 * h, head=8, chest=6)
    c.held(out - 6, lean=8 * h, roll=-6 * h, head=-14, chest=-4)
    c.held(out, lean=9 * h, head=-10)
    # the blade leaves: it lurches after him, catches itself and stands there while he puts it away
    c.freed(out + 6, at=(0, 0, -0.6 * h), lean=20 * h, roll=6 * h, head=-24, chest=-12)
    c.freed(out + 20, at=(0, 0.3 * h, -0.3 * h), lean=-6 * h, roll=-4 * h, head=24, chest=12)
    c.freed(cut - 1, at=(0, 0.35 * h, -0.3 * h), lean=-8 * h, roll=-3 * h, head=28, chest=14)
    # the click: one jolt, then the knees, one bounce, down
    c.freed(cut + 3, at=(0, 0.7 * h, 0.4 * h), lean=-24 * h, roll=10 * h, head=40, chest=22)
    c.freed(cut + 11, at=(0, 0.6 * h, 0.4 * h), lean=-20 * h, roll=8 * h, head=-10, chest=-6)
    c.freed(cut + 24, at=(0, -0.6 - 1.4 * (1 - h), 0), lean=22, head=-30, chest=-16, home=1)
    c.freed(cut + 29, at=(0, -0.3 - 1.4 * (1 - h), 0), lean=15, head=-16, chest=-8, home=1)
    c.freed(b["length"], at=(0, -0.5 - 1.4 * (1 - h), 0), lean=24, head=-34, chest=-18, home=1)

    wide = (0.4, -0.5, -3.6)
    c.lens(0, (10.5, -1.0, 3.0), wide)
    c.lens(22, (9.6, -1.4, 1.6), (0, -0.5, -3.6))
    c.lens(k - 1, (9.0, -1.5, 0.2), (0, -0.4, -3.8))
    # his back is to it now, so the sword arm is on the other side: the one cut goes there
    c.lens(k, (-9.4, -1.1, 0.4), (0, -0.5, -3.8), cut=True)
    c.lens(out - 8, (-8.6, -1.2, -0.8), (0, -0.4, -3.8))
    # round to the side he now faces: him in front, it behind him
    c.lens(out + 16, (-8.4, -1.0, 2.6), (0, -0.5, -2.2))
    c.lens(cut - 2, (-5.6, -1.1, 6.0), (-0.4, -0.5, -1.8))
    c.lens(cut + 14, (-7.0, -0.9, 7.0), (-0.6, -0.6, -2.8))
    c.lens(b["length"], (-10.5, -0.3, 4.0), (0, -0.7, -3.4))
    for f, what in ((16, "plant"), (24, "draw"), (k, "step"), (k, "contact"), (k + 20, "sink"), (k + 36, "twist"),
                    (out, "drag"), (out + 19, "flick"), (cut, "noto"), (cut + 24, "fall")):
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
