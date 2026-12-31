"""Melodin's war fan against a boss that is down (docs/combat/FINISH_GUIDE.md, "Last Verse" of NIGHT_FINISHERS.md).

The fan is in the RIGHT fist, the left hand is free. Shut it is a point, open it is a sweep (docs/combat/motion/fan.md).

    break ("Last Verse"): skip in, a pirouette, a deep held coil, a four stud lunge with the shut fan, push, twist, snap
    it open inside, recoil, lift the boss on it, sweep it out, turn her back and snap it shut with the arm thrown out
    level: the click is the second blow.
    kill ("Curtain Call"): the same thrust and bloom, the open fan is torn out low, thrown so that it crosses the boss
    three times while she waits low under it, caught, and snapped shut with her back to it: it falls away from her.

    cd art/combat/r6
    /mnt/e/tools/fae-py/bin/python3 -B finish6.py --kit fan [--check | --film DIR]

Marks spreadN and shutN say when the fan is open (Rules/Clip.shape)."""
import os
import sys
from math import pi, sin, cos

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import rigmath as R
from pair6 import Cut

# from the fist to the end of the shut fan (art/weapons/night_soft.json: 4.9 long, its middle 0.8 ahead of the grip)
TIP = 3.2

# her stance, right handed, and the pictures of the fan (night_fan.py sets them on draw6)
from night_fan import STANCE

# up: how far the fan climbs into the boss (degrees). rise: how high the fist is then. heave: how much of the lift this
# size gets. ring: how far out to the sides the thrown fan goes. high: the height it crosses the boss at. eye, gaze: the
# lens goes up and looks higher by this much
SIZES = {
    "person": dict(up=12, rise=0.0, heave=1.0, ring=3.0, high=0.1, eye=0.0, gaze=0.0, back=1.0, round=(1.0, 0.0)),
    "big": dict(up=28, rise=0.12, heave=0.7, ring=4.0, high=1.2, eye=1.0, gaze=0.6, back=1.08, round=(0.72, 3.0)),
    "giant": dict(up=44, rise=0.22, heave=0.4, ring=4.6, high=2.2, eye=3.2, gaze=1.6, back=1.15, round=(0.5, 6.0)),
}


class Fan(Cut):
    """A Cut whose fan can leave her hand and cross the boss three times."""
    orbit = None

    def shape(self, frame, spread):
        """Open or shut from here on, for the pictures and (spreadN, shutN) for the game."""
        if not spread:
            return self.shut(frame)
        self.open(frame)
        return self.mark(f"spread{1 + sum(1 for m in self.marks if m.startswith('spread'))}", frame)

    def frames(self):
        if getattr(self, "flown", None) is not None and self.flown is self.made:
            return self.made
        out = super().frames()
        if self.orbit:
            a, first, b, ring, high, eye = self.orbit
            start, end = out[a]["RW"], out[b]["RW"]
            # crosses in front of the boss at first, first + 8 and first + 16, out to a side between them
            last = first + 16
            chest = (0.8, -7.6)
            near = (eye[0] - chest[0], eye[2] - chest[1])
            long = (near[0] ** 2 + near[1] ** 2) ** 0.5
            near = (near[0] / long, near[1] / long)
            across = (near[1], -near[0])

            def path(f):
                swing = sin(pi * (f - first) / 8)
                bow = 2.4 - 0.8 * abs(swing)
                return (chest[0] + near[0] * bow + across[0] * ring * swing, high + 0.35 * abs(swing),
                        chest[1] + near[1] * bow + across[1] * ring * swing)
            for f in range(a + 1, b):
                if f < first:
                    x = (f - a) / (first - a)
                    at, w = path(first), x * x * (3 - 2 * x)
                    held = start
                elif f <= last:
                    at, w, held = path(f), 1.0, start
                else:
                    x = (b - f) / (b - last)
                    at, w = path(last), x * x * (3 - 2 * x)
                    held = end
                hand = start.p if f < first else end.p
                middle = tuple(p + (q - p) * w for p, q in zip(hand, at))
                # the disc is turned 55 degrees up out of the floor towards the lens, and spins in that plane
                to = (eye[0] - at[0], eye[2] - at[2])
                far = (to[0] ** 2 + to[1] ** 2) ** 0.5
                lie, stand = sin(0.96), cos(0.96)
                n = (to[0] / far * lie, stand, to[1] / far * lie)
                u = R.unit(R.cross((0, 1, 0), n))
                v = R.cross(n, u)
                turn = 2 * pi * (f - a) / 7
                z = tuple(p * cos(turn) + q * sin(turn) for p, q in zip(u, v))
                flat = R.CF((0, 0, 0), n, R.cross(z, n), z)
                cf = R.from_quat(R.slerp(held.quat(), flat.quat(), w), (0, 0, 0))
                # it turns round its own middle, not round the grip
                grip = tuple(p - q * w for p, q in zip(middle, cf.turn((0, 0, -1.6))))
                out[f]["RW"] = cf.at(grip)
                out[f]["hold"]["RW"] = "N"
        self.flown = self.made = out
        return out


def pose(yaw, lean, y, z, arm, lift, blade, tilt, larm=None, llift=None, x=0.0, slide=0.15, side=0, inn=0):
    row = dict(yaw=yaw, lean=lean, side=side, x=x, y=y, z=z, arm=arm, lift=lift, blade=blade, tilt=tilt, slide=slide, inn=inn)
    if larm is not None:
        row.update(larm=larm, llift=llift, lblade=yaw + larm, ltilt=llift, lslide=0.1)
    return row


def feet(c, frame, right, left, ease=None):
    c.key(frame, ease, right_foot=right, left_foot=left)


def drive(c, s):
    """To the blow and into the bloom: the skip, the pirouette, the coil, the lunge, push, twist, snap."""
    up, rise, k = s["up"], s["rise"], c.beats["contact"]
    open_at = k + 20
    deep = pose(-66, 18, -1.0 + rise, 1.5, -88, -14, -170, -6, 66, 6, slide=0.2)
    rows = {
        0: {},
        6: pose(-40, 12, -0.5, 0.3, -40, -25, -135, 4, 80, -15),
        # coil, held: her back half turned, the fan far behind the hip, the free hand at the boss
        k - 15: pose(-60, 16, -0.95 + rise, 1.3, -85, -18, -165, -8, 62, 4, slide=0.2),
        k - 9: deep,
        k - 4: deep,
        k - 2: pose(-16, 22, -0.9 + rise, -0.7, -55, -14, -40, up * 0.6, 90, 4),
        # one line from the back foot through hip and shoulder to the end of the fan, the chest turned to the lens
        k: pose(32, 22, -0.55 + rise, -2.4, -32, -5 + up * 0.8, 0, up, 132, 6, x=-0.1, inn=4),
        k + 2: pose(32, 24, -0.57 + rise, -2.5, -32, -5 + up * 0.8, 0, up, 130, 10, x=-0.1, inn=4),
        # the shoulder goes into it, the hips sink
        k + 10: pose(46, 28, -0.7 + rise, -3.05, -46, -9 + up * 0.8, 0, up, 122, 20, x=-0.1, slide=0.25, inn=6),
        k + 14: pose(40, 28, -0.72 + rise, -3.1, -40, -9 + up * 0.8, 2, up - 6, 118, 24, x=-0.1, slide=0.25, inn=6),
        open_at - 1: pose(38, 26, -0.72 + rise, -3.1, -38, -9 + up * 0.8, 1, up - 4, 116, 26, x=-0.1, slide=0.25, inn=6),
        # the fan bursts open and she is thrown back off it
        open_at + 3: pose(6, -4, -0.55 + rise, -2.0, -8, up * 0.8, -3, up + 8, 100, 40, slide=0.25),
    }
    feet(c, 0, STANCE["right_foot"], STANCE["left_foot"])
    c.key(0, gaze=1, head=STANCE["head"])
    feet(c, 3, (0.7, 0.4, 0, -40), (-0.5, -0.75, 0, 10))
    # the pirouette: a whole turn to the right, one knee up, the fan held out
    c.spin(k - 29, k - 19, turns=-1, arm=-75, lift=4, air=0.6, feet=((0.7, 0.9, 1.05, 0), (-0.55, 0.1, 2.1, 0)),
           land=((0.95, 1.6, 0.45, -60), (-0.6, -0.1, 0.45, -10)))
    feet(c, k - 11, (0.95, 1.6, 0, -60), (-0.6, -0.1, 0, -10))
    feet(c, k - 4, (0.95, 1.6, 0, -60), (-0.6, -0.1, 0, -10))
    # four studs in four frames, both boots off the floor on the way
    feet(c, k - 3, (0.95, 1.9, 0.6, -40), (-0.55, -1.0, 0.8, 0), "out")
    feet(c, k - 1, (0.9, 0.3, 0.6, -30), (-0.45, -3.3, 0.6, 8))
    feet(c, k, (0.9, -1.35, 0, -30), (-0.45, -3.6, 0, 10), "in")
    feet(c, k + 2, (0.9, -1.35, 0, -30), (-0.45, -3.6, 0, 10))
    feet(c, k + 6, (0.9, -1.8, 0.45, -30), (-0.45, -3.95, 0.45, 10))
    feet(c, k + 10, (0.9, -2.1, 0, -30), (-0.45, -4.2, 0, 10))
    feet(c, open_at - 1, (0.9, -2.1, 0, -30), (-0.45, -4.2, 0, 10))
    feet(c, open_at + 2, (0.9, -1.2, 0.6, -30), (-0.45, -3.4, 0.6, 10), "out")
    feet(c, open_at + 5, (0.9, -0.9, 0, -30), (-0.45, -3.2, 0, 10))
    c.shape(0, True)
    c.shape(c.beats["meet"], False)
    c.shape(open_at, True)
    c.event(2, "dash")
    c.event(k - 14, "plant")
    c.event(k, "step")
    c.event(k, "contact")
    c.event(k + 4, "sink")
    c.event(k + 14, "twist")
    c.event(open_at, "bloom")
    return rows


def lift_of(s):
    """Both arms up and on her toes, the boss off the floor on the open fan."""
    up, h = s["up"], s["heave"]
    return pose(0, -10, -0.1, -2.4, -4, 36 * h + up * 0.6, 0, up * 0.6 + 30 * h, 24, 68, slide=0.25, inn=6)


def lens(c, s, f, at, look, cut=False):
    """A shot written for a person sized boss, raised and drawn back for the larger ones."""
    if c.beats["contact"] <= f <= c.beats["hold"] + 4:
        at = (at[0] * s["round"][0], at[1], at[2] + s["round"][1])
    far = tuple(look[i] + (at[i] - look[i]) * s["back"] for i in range(3))
    c.lens(f, (far[0], far[1] + s["eye"], far[2]), (look[0], look[1] + s["gaze"], look[2]), cut=cut)


def camera(c, s, *more):
    """Low, behind her fan shoulder. One cut, at the blow, to her side and ahead of her. more: (frame, from, look)."""
    k = c.beats["contact"]
    lens(c, s, 0, (9.4, -0.7, 5.8), (0, -0.5, -2.8))
    lens(c, s, k - 16, (10.4, -1.3, 1.4), (0, -0.6, -0.8))
    lens(c, s, k - 1, (9.8, -1.3, 0.0), (0, -0.6, -2.4))
    lens(c, s, k, (9.0, -1.4, -4.2), (0, -0.4, -5.4), cut=True)
    for f, at, look in more:
        lens(c, s, f, at, look)


def settle(c, last, turns):
    """Back into the stance."""
    n = c.beats["length"]
    c.mark("recover", last)
    c.guard(n, "inout", turns=turns)
    r, l = STANCE["right_foot"], STANCE["left_foot"]
    feet(c, last + 2, (-1.0, -0.7, 0.6, -200), (1.0, -1.1, 0.6, -165), "out")
    feet(c, last + 5, (-0.6, -0.4, 1.1, -200), (0.2, -1.0, 1.1, -170))
    feet(c, last + 9, (0.3, 0.2, 0.9, -200), (-0.9, -1.0, 0.7, -170), "inout")
    feet(c, n - 4, r, l, "inout")
    c.key(n, gaze=1, head=STANCE["head"])


def stuck(c, s):
    """The boss from the blow to the bloom, the same in both."""
    h, k = s["heave"], c.beats["contact"]
    c.depth = [(k, 1.1), (k + 2, 1.15), (k + 10, 1.75), (k + 14, 1.8), (k + 20, 1.7), (k + 23, 1.0), (k + 30, 1.0),
               (k + 44, 0.9)]
    c.held(k, lean=0)
    # it jerks, head thrown back, then folds over the push
    c.held(k + 3, lean=-8, head=36, chest=16)
    c.held(k + 8, lean=-2, head=24, chest=12)
    c.held(k + 13, lean=9, head=-18, chest=-8)
    c.held(k + 16, lean=6, head=14, chest=6, roll=8, yaw=6)
    c.held(k + 20, lean=9, head=-8, chest=-4)
    c.held(k + 23, lean=-12 * h, head=36, chest=18, roll=5 * h)
    c.held(k + 30, lean=8, head=-16, chest=-8)
    # lifted: the arch is in the chest and head, the body stays nearly upright so its legs do not swing over her
    c.held(k + 44, lean=-9 * h, head=38, chest=22, yaw=-6 * h)


def breaking(size):
    s = SIZES[size]
    up, h, rise = s["up"], s["heave"], s["rise"]
    c = Fan("fan", "break", size, "fan", STANCE, TIP,
            dict(meet=12, contact=38, hold=92, cut=116, free=130, length=150))
    b = c.beats
    k, out, cut = b["contact"], b["hold"], b["cut"]
    c.guard(0)
    rows = drive(c, s)
    rows.update({
        k + 30: pose(14, 16, -0.95 + rise, -2.2, -14, -22 + up * 0.8, -4, up - 6, 75, -10, slide=0.25),
        k + 46: lift_of(s),
        out: lift_of(s),
        # swept out and up, and the turn carries her round
        out + 4: pose(-52, -4, -0.45, -1.7, -20, 40, -74, 40, 100, 10),
        out + 10: pose(-140, 6, -0.8, -1.1, -66, 14, -200, 10, 60, -30),
        # back to it, the fan arm thrown straight out level to the side, the other hand on her hip
        cut - 7: pose(-150, 2, -0.8, -0.9, -90, 6, -238, 8, 44, -55, slide=0.2),
        cut: pose(-152, 6, -0.92, -0.9, -90, 0, -242, 0, 44, -55, slide=0.25),
        b["free"]: pose(-153, 7, -0.98, -0.9, -90, 0, -243, 0, 44, -55, slide=0.25),
    })
    c.sweep(rows, edges={k: (1, 0, 0), k + 12: (1, 0, 0), k + 15: (0.3, 1, 0), k + 23: (0, 1, 0), out: (0, 1, 0),
                         cut: (0, 1, 0)}, blows=(k,))
    feet(c, k + 30, (0.9, -0.9, 0, -30), (-0.45, -3.2, 0, 10))
    feet(c, k + 34, (0.8, -1.2, 0.5, -30), (-0.45, -3.2, 0.4, 10))
    feet(c, k + 40, (0.7, -1.8, 0, -30), (-0.45, -3.1, 0, 10))
    feet(c, out, (0.7, -1.8, 0, -30), (-0.45, -3.1, 0, 10))
    feet(c, out + 4, (0.5, -1.0, 0.7, -100), (-0.6, -2.2, 0.6, -90))
    feet(c, out + 9, (-0.6, -0.7, 0.7, -170), (0.6, -1.6, 0.7, -150))
    feet(c, out + 14, (-1.1, -0.6, 0, -200), (1.0, -1.1, 0, -165))
    feet(c, b["free"], (-1.1, -0.6, 0, -200), (1.0, -1.1, 0, -165))
    # she does not look: chin down, the face a little away
    c.key(out, gaze=1, head=(0, 0, 0))
    c.key(cut - 6, "inout", gaze=0.3, head=(-4, -10, -6))
    c.key(cut, gaze=0.2, head=(-10, 0, 0))
    c.key(cut + 3, "out", gaze=0.3, head=(6, -6, 6))
    c.key(b["free"], gaze=0.3, head=(6, -6, 6))
    c.shape(cut, False)
    c.shape(b["length"] - 6, True)
    settle(c, b["free"], 0)

    stuck(c, s)
    c.held(out, lean=-10 * h, head=40, chest=22, yaw=-8 * h)
    # whipped round the way the fan leaves, still turning as it falls, and the click buckles it: down and away from her
    c.freed(out + 6, at=(-0.7 * h, 1.7 * h, 1.0 * h), lean=-12 * h, yaw=-48, roll=-8 * h, head=30, chest=16)
    c.freed(out + 14, at=(-0.9 * h, 1.5 * h, 1.5 * h), lean=-18 * h, yaw=-74, roll=-10 * h, head=34, chest=18)
    c.freed(cut - 2, at=(-1.0 * h, 0.5 * h, 1.8 * h), lean=-22 * h, yaw=-98, roll=-6 * h, head=20, chest=10)
    c.freed(cut + 2, at=(-1.0 * h, -0.4, 1.9 * h), lean=10, yaw=-108, head=-38, chest=-22, home=0.2)
    c.freed(cut + 14, at=(-0.6 * h, -0.5, 2.2 * h), lean=-58, yaw=-112, roll=8, head=20, chest=12, home=0.25)
    c.freed(cut + 18, at=(-0.6 * h, -0.2, 2.2 * h), lean=-50, yaw=-112, roll=8, head=-6, home=0.25)
    c.freed(cut + 22, at=(-0.6 * h, -0.5, 2.2 * h), lean=-58, yaw=-112, roll=8, head=14, chest=6, home=0.25)
    c.freed(b["length"], at=(-0.6 * h, -0.5, 2.2 * h), lean=-56, yaw=-112, roll=8, head=8, home=0.25)
    camera(c, s, (k + 20, (8.8, -1.6, -4.6), (0, -0.3, -5.6)), (out - 8, (9.8, -2.0, -1.2), (0, 0.5, -4.7)),
           (out + 12, (9.0, -1.0, 1.6), (0, 0.1, -4.2)), (cut - 6, (7.4, -0.9, 4.0), (-0.3, -0.5, -3.8)),
           (b["free"], (7.2, -1.1, 3.8), (-0.3, -0.6, -3.8)), (b["length"], (10.6, -0.3, 6.6), (0, -0.6, -3.0)))
    for f, what in ((out - 14, "haul"), (out, "rip"), (cut, "click"), (cut + 12, "stagger")):
        c.event(f, what)
    c.events.sort()
    return c


def killing(size):
    s = SIZES[size]
    up, h, rise = s["up"], s["heave"], s["rise"]
    c = Fan("fan", "kill", size, "fan", STANCE, TIP,
            dict(meet=12, contact=40, hold=84, cut=150, free=172, length=192))
    b = c.beats
    k, out, cut = b["contact"], b["hold"], b["cut"]
    throw, first, catch = 103, 111, 136
    c.guard(0)
    rows = drive(c, s)
    low = pose(-68, 6, -0.9, -1.9, -92, 6, -160, 12, 92, 6, slide=0.2)
    rows.update({
        k + 30: pose(16, 16, -0.95 + rise, -2.2, -16, -20 + up * 0.8, -3, up - 4, 80, -6, slide=0.25),
        out: lift_of(s),
        # torn out low and behind her: the wind up of the throw
        out + 7: pose(-60, 14, -1.0, -1.7, -68, -18, -160, -6, 50, 0),
        throw - 4: pose(-80, 12, -1.0, -1.5, -82, -12, -190, 2, 34, 6),
        # the throw: the whole arm along the line it leaves on
        throw: pose(30, 18, -0.9, -2.0, -32, 8, -2, 12, 126, 0, slide=0.25),
        # low under it, arms wide
        first: low,
        catch - 8: low,
        # the arm goes up for it
        catch - 3: pose(-6, -6, -0.7, -1.7, -18, 46, -12, 60, 118, -20, slide=0.25, inn=8),
        catch: pose(-8, -4, -0.85, -1.6, -14, 40, -16, 52, 112, -26, slide=0.25, inn=8),
        # turns her back on it
        cut - 5: pose(-150, 2, -0.85, -1.0, -90, 6, -238, 8, 44, -55, slide=0.2),
        cut: pose(-152, 8, -1.02, -1.0, -90, -2, -242, -2, 44, -55, slide=0.25),
        b["free"]: pose(-154, 10, -1.08, -1.0, -90, -2, -244, -2, 44, -55, slide=0.25),
    })
    c.sweep(rows, edges={k: (1, 0, 0), k + 12: (1, 0, 0), k + 15: (0.3, 1, 0), k + 23: (0, 1, 0), out: (0, 1, 0),
                         catch: (0, -1, 0)}, blows=(k,))
    feet(c, k + 30, (0.9, -0.9, 0, -30), (-0.45, -3.2, 0, 10))
    feet(c, out, (0.9, -0.9, 0, -30), (-0.45, -3.1, 0, 10))
    feet(c, out + 4, (1.0, -0.4, 0.5, -40), (-0.7, -2.8, 0.6, 0))
    feet(c, out + 8, (1.0, -0.2, 0, -50), (-0.8, -2.6, 0, 6))
    feet(c, throw - 4, (1.0, -0.2, 0, -50), (-0.8, -2.6, 0, 6))
    feet(c, throw - 2, (1.0, -0.6, 0.6, -30), (-0.7, -3.0, 0.5, 8))
    feet(c, throw, (1.0, -0.8, 0, -20), (-0.6, -3.3, 0, 12), "in")
    feet(c, throw + 2, (1.0, -0.8, 0, -20), (-0.6, -3.3, 0, 12))
    feet(c, first - 3, (1.3, -1.2, 0.6, -40), (-1.2, -2.5, 0.6, 20))
    feet(c, first, (1.4, -1.4, 0, -40), (-1.3, -2.4, 0, 20))
    feet(c, catch, (1.4, -1.4, 0, -40), (-1.3, -2.4, 0, 20))
    feet(c, catch + 4, (0.2, -1.6, 0.8, -110), (-1.0, -1.4, 0.5, -100))
    feet(c, cut - 7, (-1.15, -0.75, 0.5, -200), (1.1, -1.3, 0.4, -165))
    feet(c, cut - 5, (-1.2, -0.7, 0, -200), (1.1, -1.3, 0, -165))
    feet(c, b["free"], (-1.2, -0.7, 0, -200), (1.1, -1.3, 0, -165))
    c.key(catch, gaze=1, head=(-10, 0, 0))
    c.key(cut - 6, "inout", gaze=0.3, head=(-6, -10, -6))
    c.key(cut, gaze=0.2, head=(-10, 0, 0))
    c.key(cut + 3, "out", gaze=0.25, head=(4, -6, 6))
    c.key(b["free"], gaze=0.25, head=(4, -6, 6))
    c.shape(cut, False)
    c.shape(b["length"] - 6, True)
    # the lens of the passes, which the disc is turned to
    c.orbit = (throw, first, catch, s["ring"], s["high"], (9.6, -0.8 + s["eye"], -0.6))
    settle(c, b["free"], 0)

    stuck(c, s)
    c.held(out, lean=-10 * h, head=40, chest=22, yaw=-6 * h)
    # torn open: it sags, every pass of the fan throws it, and it cannot close its guard
    c.freed(out + 6, at=(0, 0.4 * h, 1.2 * h), lean=-12 * h, roll=8 * h, head=24, chest=14)
    c.freed(throw, at=(0, 0, 1.3 * h), lean=12 * h, head=-20, chest=-10)
    for f, way in ((first, 1), (first + 8, -1), (first + 16, 1)):
        c.freed(f - 1, at=(0, 0, 1.3 * h), lean=6, head=-8, chest=-4)
        c.freed(f + 3, at=(-0.35 * way, 0.45 * h, 1.6 * h), lean=-16 * h, yaw=26 * way, roll=-10 * way, head=34, chest=18)
    c.freed(catch + 6, at=(0, 0, 1.4 * h), lean=10, head=-18, chest=-8, home=0.2)
    c.freed(cut, at=(0, 0, 1.4 * h), lean=4, head=-6, home=0.2)
    # the click: everything it was cut with opens at once, and it goes over backwards, away from her
    c.freed(cut + 4, at=(0, 0.5 * h, 1.7 * h), lean=-18, head=38, chest=20, home=0.25)
    c.freed(cut + 9, at=(0, -0.3, 2.0 * h), lean=-36, head=26, chest=12, home=0.25)
    c.freed(cut + 16, at=(0, -0.6, 2.3 * h), lean=-70, roll=8, head=22, chest=12, home=0.3)
    c.freed(cut + 20, at=(0, -0.3, 2.3 * h), lean=-62, roll=8, head=-6, home=0.3)
    c.freed(cut + 25, at=(0, -0.6, 2.3 * h), lean=-70, roll=8, head=14, chest=6, home=0.3)
    c.freed(b["length"], at=(0, -0.6, 2.3 * h), lean=-68, roll=8, head=8, home=0.3)
    camera(c, s, (k + 20, (8.8, -1.6, -4.6), (0, -0.3, -5.6)), (out - 4, (10.0, -2.0, -1.2), (0, 0.4, -4.6)),
           (throw - 4, (11.0, -1.0, 0.0), (0, 0.0, -2.8)), (first - 3, (9.6, -0.8, -0.6), (0, 0.0, -4.6)),
           (catch - 4, (9.6, -0.8, -0.6), (0, 0.0, -4.4)), (cut - 4, (7.4, -0.9, 4.0), (-0.3, -0.5, -3.8)),
           (b["free"], (7.2, -1.1, 3.8), (-0.3, -0.6, -3.8)), (b["length"], (10.6, -0.2, 7.0), (0, -0.6, -3.4)))
    for f, what in ((k + 34, "haul"), (out, "rip"), (first, "saw"), (first + 8, "saw"), (first + 16, "saw"),
                    (cut, "click"), (cut + 16, "fall")):
        c.event(f, what)
    c.events.sort()
    return c


VERSIONS = {"break": breaking, "kill": killing}
