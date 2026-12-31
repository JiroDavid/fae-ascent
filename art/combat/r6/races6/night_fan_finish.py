"""Melodin's war fan against a boss that is down (docs/combat/FINISH_GUIDE.md, "Last Verse" of NIGHT_FINISHERS.md).

The fan is in the RIGHT fist, the left hand is free. Shut it is a point, open it is a sweep (docs/combat/motion/fan.md).

    break ("Last Verse"): skip in, a whole pirouette, coil with two fingers by the chin, one dead straight thrust with the
    shut fan, snap it open inside, lift the boss on it, sweep it out upward, turn her back and snap it shut: the click
    is the second blow.
    kill ("Curtain Call"): the same thrust and bloom, the open fan is torn out low, thrown round the boss like a saw while
    she turns below it, caught overhead, shown, and snapped shut: it drops on the click.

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
# size gets. ring, high: the way of the thrown fan round the boss
SIZES = {
    "person": dict(up=12, rise=0.1, heave=1.0, ring=3.0, deep=1.0, high=1.9),
    "big": dict(up=28, rise=0.3, heave=0.7, ring=3.9, deep=0.8, high=3.6),
    "giant": dict(up=44, rise=0.45, heave=0.35, ring=5.2, deep=0.32, high=5.0),
}


class Fan(Cut):
    """A Cut whose fan can leave her hand and fly a ring round the boss."""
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
            a, b, ring, deep, high = self.orbit
            start, end = out[a]["RW"], out[b]["RW"]
            middle = (0.2, high, -3.4 - ring * deep)
            for f in range(a + 1, b):
                x = (f - a) / (b - a)
                turn = 2 * pi * x
                # out to her right, round behind it, home from its left
                at = (middle[0] + ring * sin(turn), middle[1] + 0.8 * sin(2 * turn), middle[2] + ring * deep * cos(turn))
                hand = tuple(p + (q - p) * x for p, q in zip(start.p, end.p))
                w = min(1.0, min(x, 1 - x) / 0.24)
                w = w * w * (3 - 2 * w)
                flat = R.ry(-2 * pi * 9 * x) * R.rz(pi / 2)
                held = start if x < 0.5 else end
                middle_of_fan = tuple(p + (q - p) * w for p, q in zip(hand, at))
                cf = R.from_quat(R.slerp(held.quat(), flat.quat(), w), (0, 0, 0))
                # it turns round its own middle, not round the grip
                grip = tuple(p - q * w for p, q in zip(middle_of_fan, cf.turn((0, 0, -1.6))))
                out[f]["RW"] = cf.at(grip)
                out[f]["hold"]["RW"] = "N"
        self.flown = self.made = out
        return out


def pose(yaw, lean, y, z, arm, lift, blade, tilt, larm=None, llift=None, x=0.0, slide=0.2, side=0, inn=0):
    row = dict(yaw=yaw, lean=lean, side=side, x=x, y=y, z=z, arm=arm, lift=lift, blade=blade, tilt=tilt, slide=slide, inn=inn)
    if larm is not None:
        row.update(larm=larm, llift=llift, lblade=yaw + larm, ltilt=llift, lslide=0.15)
    return row


def feet(c, frame, right, left, ease=None):
    c.key(frame, ease, right_foot=right, left_foot=left)


def drive(c, s, spin=True):
    """To the blow and into the bloom: the skip, the pirouette, the coil, the thrust, snap."""
    up, rise, k = s["up"], s["rise"], c.beats["contact"]
    open_at = k + 20
    rows = {
        0: {},
        6: pose(-44, 16, -0.55, -0.1, -40, -25, -135, 4, 80, -15, slide=0.3),
        11: pose(-30, 8, -0.3, -0.1, -20, -5, -60, 8, 85, 0, slide=0.4),
        k - 10: pose(-34, 6, -0.85, 0.2, -38, -20, -20, up * 0.5, 45, -20),
        # coil: the fan drawn back past the hip, two fingers of the other hand by the chin
        k - 5: pose(-64, 0, -1.1, 0.7, -52, -32, -4, up, 30, 8, x=0.22, slide=-0.2),
        k - 2: pose(-22, 10, -1.12, -0.4, -30, -22, 0, up, 70, 8, slide=0.2),
        # one line from the back hand through the shoulders to the end of the fan
        k: pose(58, 24, -1.12 + rise, -1.6, -58, -4 + up * 0.8, 0, up, 124, 16, x=-0.08, slide=0.7, inn=6),
        k + 8: pose(63, 29, -1.2 + rise, -1.8, -62, -6 + up * 0.8, 0, up, 122, 22, x=-0.1, slide=0.7, inn=6),
        open_at - 4: pose(66, 31, -1.28 + rise, -1.85, -65, -8 + up * 0.8, 1, up - 2, 118, 26, x=-0.12, slide=0.7, inn=6),
        # the wrist rolls, the fan bursts open inside and she is pushed half a step off it
        open_at + 3: pose(44, 17, -1.15 + rise, -1.5, -40, -4 + up * 0.8, -3, up + 4, 100, 30, slide=0.45),
    }
    feet(c, 0, STANCE["right_foot"], STANCE["left_foot"])
    feet(c, 7, (0.65, 0.2, 0.7, -20), (-0.55, -0.5, 1.5, 0), "out")
    c.key(0, gaze=1, head=STANCE["head"])
    if spin:
        # the pirouette: a whole turn to the right, one knee up, the fan held out
        c.spin(13, 27, turns=-1, arm=-75, lift=4, air=0.6, feet=((0.4, 0.1, 1.05, 0), (-0.55, 0.1, 2.1, 0)),
               land=((0.95, 0.65, 0, -50), (-0.6, -1.0, 0, 0)))
    feet(c, k - 3, (0.95, 0.8, 0, -50), (-0.6, -1.2, 0, 0))
    feet(c, k - 1, (0.95, 0.85, 0, -45), (-0.5, -2.3, 0.6, 0), "out")
    feet(c, k + 1, (1.0, 0.9, 0, -20), (-0.4, -2.9, 0, 18), "in")
    feet(c, open_at, (1.0, 0.9, 0, -20), (-0.4, -2.9, 0, 18))
    # she lands with it open and snaps it shut into the pirouette
    c.shape(0, True)
    c.shape(c.beats["meet"], False)
    c.shape(open_at, True)
    c.event(2, "dash")
    c.event(k - 8, "plant")
    c.event(k, "step")
    c.event(k, "contact")
    c.event(k + 10, "sink")
    c.event(open_at, "bloom")
    c.event(open_at, "twist")
    return rows


def camera(c, *more):
    """Low and from her fan side. One cut, at the blow. more: (frame, from, look)."""
    b = c.beats
    c.lens(0, (11.0, -0.9, 2.4), (0, 0.0, -3.6))
    c.lens(b["contact"] - 1, (9.4, -1.3, 0.8), (0, -0.3, -3.8))
    c.lens(b["contact"], (8.0, -1.6, -0.8), (0, -0.3, -4.2), cut=True)
    for f, at, look in more:
        c.lens(f, at, look)
    c.lens(b["length"], (11.0, -0.4, 2.8), (0, -0.4, -3.4))


def settle(c, last):
    """Back into the stance, the turns given up the way she was going."""
    n = c.beats["length"]
    c.mark("recover", last)
    c.guard(n, "inout", turns=-1)
    r, l = STANCE["right_foot"], STANCE["left_foot"]
    feet(c, n - 4, (*r[:3], r[3] - 360, *r[4:]), (*l[:3], l[3] - 360, *l[4:]), "inout")
    c.key(n, gaze=1, head=STANCE["head"])


def breaking(size):
    s = SIZES[size]
    up, h, rise = s["up"], s["heave"], s["rise"]
    c = Fan("fan", "break", size, "fan", STANCE, TIP,
            dict(meet=12, contact=38, hold=92, cut=116, free=126, length=150))
    b = c.beats
    k, out, cut = b["contact"], b["hold"], b["cut"]
    c.guard(0)
    rows = drive(c, s)
    rows.update({
        # down into the knees under it
        k + 32: pose(20, 16, -1.5 + rise, -1.75, -16, -30 + up * 0.8, -4, up - 6, 75, -10, slide=0.4),
        # and up: on one leg, both arms climbing, the boss riding the open fan
        out - 8: pose(12, -6, -0.3, -2.1, -8, 16 * h + up * 0.7, 0, up + 9 * h, 140, 42, slide=0.7, inn=8),
        out - 2: pose(8, -8, -0.22, -2.1, -6, 19 * h + up * 0.7, 0, up + 11 * h, 146, 48, slide=0.7, inn=8),
        out: pose(4, -8, -0.25, -2.0, -6, 19 * h + up * 0.7, 0, up + 11 * h, 146, 46, slide=0.7, inn=8),
        # swept out and up, and the turn carries her round
        out + 4: pose(-48, -6, -0.5, -1.0, -8, 62, -14, 84, 110, 10, slide=0.65),
        out + 10: pose(-150, 6, -0.75, -0.85, -40, 28, -176, 34, 60, -30, slide=0.6),
        # her back to it, the open fan up beside her face, the other hand on her hip
        cut - 8: pose(-196, -5, -0.42, -0.75, -46, 34, -214, 74, 112, -52, slide=0.35, side=5),
        cut - 3: pose(-200, -7, -0.34, -0.75, -50, 40, -222, 80, 112, -52, slide=0.35, side=6),
        # click
        cut: pose(-192, 6, -0.66, -0.75, -28, 16, -196, 58, 108, -56, slide=0.3, side=-3),
        b["free"]: pose(-196, 5, -0.62, -0.75, -30, 18, -200, 60, 108, -56, slide=0.3, side=-3),
    })
    c.sweep(rows, edges={k: (1, 0, 0), k + 16: (1, 0, 0), k + 23: (0, 1, 0), out: (0, 1, 0), cut: (0, -1, 0)},
            blows=(k,))
    feet(c, k + 30, (1.05, 0.8, 0, -30), (-0.45, -2.6, 0, 14))
    feet(c, out - 8, (0.85, -0.9, 0, -30), (-0.5, -3.0, 1.7, 0), "out")
    feet(c, out, (0.85, -0.9, 0, -30), (-0.5, -3.0, 1.7, 0))
    feet(c, out + 5, (0.7, -0.6, 0.6, -100), (-0.5, -1.8, 0.8, -110))
    feet(c, out + 12, (0.55, -1.3, 0, -200), (-0.75, -0.6, 0.8, -190))
    feet(c, cut - 8, (0.55, -1.3, 0, -200), (-0.4, -0.55, 0.45, -215))
    feet(c, b["free"], (0.55, -1.3, 0, -200), (-0.4, -0.55, 0.45, -215))
    # she does not look: chin down, the face a little away
    c.key(out, gaze=1, head=(0, 0, 0))
    c.key(cut - 6, "inout", gaze=0.55, head=(6, 0, -8))
    c.key(cut - 2, gaze=0.3, head=(-4, 16, -10))
    c.key(cut + 2, "out", gaze=0.7, head=(14, -22, 6))
    c.key(b["free"], gaze=0.7, head=(12, -20, 6))
    c.shape(cut, False)
    c.shape(b["length"] - 8, True)
    settle(c, b["free"])

    c.depth = [(k, 1.1), (k + 8, 1.4), (k + 16, 1.9), (k + 24, 0.9), (k + 32, 0.9), (out - 8, 1.0), (out, 1.0)]
    c.held(k, lean=0)
    c.held(k + 3, lean=11, head=-16, chest=9)
    c.held(k + 10, lean=7, head=-6, chest=7)
    c.held(k + 18, lean=3, head=10, chest=8)
    # the bloom goes off inside it
    c.held(k + 23, lean=-12 * h, head=30, chest=16, roll=5 * h)
    c.held(k + 32, lean=8, head=-20, chest=-8)
    c.held(out - 8, lean=-10 * h, head=30, chest=14, yaw=-6 * h)
    c.held(out, lean=-11 * h, head=34, chest=16, yaw=-8 * h)
    # thrown up off the sweep, hangs while she turns away, and the click drops it
    c.freed(out + 6, at=(0, 1.5 * h, 0.9 * h), lean=-24 * h, yaw=14 * h, roll=8 * h, head=28, chest=16)
    c.freed(cut - 4, at=(0, 1.9 * h, 1.5 * h), lean=-30 * h, yaw=22 * h, roll=10 * h, head=36, chest=18)
    c.freed(cut, at=(0, 1.9 * h, 1.5 * h), lean=-30 * h, yaw=22 * h, roll=10 * h, head=36, chest=18)
    c.freed(cut + 4, at=(0, 0.6 * h, 1.6 * h), lean=18, yaw=10 * h, head=-38, chest=-22, home=0.4)
    c.freed(cut + 9, at=(0, -0.6, 1.6 * h), lean=26, head=-30, chest=-18, home=0.8)
    c.freed(cut + 14, at=(0, -0.1, 1.6 * h), lean=16, head=-14, chest=-8, home=1)
    c.freed(cut + 24, at=(0, -0.3, 1.5 * h), lean=20, head=-24, chest=-12, home=1)
    c.freed(b["length"], at=(0, 0, 1.0 * h), lean=8, head=-10, home=1)
    camera(c, (k + 22, (7.4, -1.6, -1.4), (0, -0.1, -4.4)), (out - 8, (8.8, -2.1, -1.0), (0, 0.9, -4.2)),
           (out + 12, (10.2, -1.4, -0.4), (0, 0.6, -3.6)), (cut - 1, (9.0, -1.2, 1.8), (0, 0.4, -3.0)))
    for f, what in ((out - 14, "haul"), (out, "rip"), (cut, "click"), (cut + 9, "stagger")):
        c.event(f, what)
    c.events.sort()
    return c


def killing(size):
    s = SIZES[size]
    up, h, rise = s["up"], s["heave"], s["rise"]
    c = Fan("fan", "kill", size, "fan", STANCE, TIP,
            dict(meet=12, contact=40, hold=84, cut=150, free=168, length=192))
    b = c.beats
    k, out, cut = b["contact"], b["hold"], b["cut"]
    throw, catch = 100, 136
    c.guard(0)
    rows = drive(c, s)
    rows.update({
        k + 32: pose(30, 18, -1.45 + rise, -1.5, -26, -24 + up * 0.8, -2, up - 3, 90, 4, slide=0.5),
        out - 4: pose(16, 4, -0.8, -1.5, -14, up * 0.8 + 6 * h, 0, up + 10 * h, 120, 30, slide=0.6),
        out: pose(10, 2, -0.7, -1.5, -10, up * 0.8 + 6 * h, 0, up + 11 * h, 124, 32, slide=0.6),
        # torn out low and behind her: the wind up of the throw
        out + 5: pose(-52, 14, -1.15, -0.8, -48, -30, -150, -8, 45, 0, slide=0.5),
        throw - 6: pose(-84, 10, -1.3, -0.4, -72, -20, -196, 0, 25, 6, slide=0.5),
        # the throw: the whole arm along the line it leaves on
        throw: pose(34, 18, -0.95, -1.2, -52, 6, -14, 8, 128, 0, slide=0.7),
        throw + 8: pose(52, 14, -0.9, -1.2, -44, 10, 6, 12, 110, 8, slide=0.55),
        # she turns under it, arms wide
        throw + 24: pose(-20, -4, -0.6, -1.0, -76, 10, -96, 12, 96, 14, slide=0.5),
        # the arm goes up for it and waits
        catch - 4: pose(-4, -10, -0.34, -0.9, -12, 62, -6, 70, 134, -24, slide=0.65, inn=8),
        catch: pose(-8, -6, -0.55, -0.85, -12, 52, -10, 62, 130, -30, slide=0.55, inn=8),
        # shows it open to the boss, then turns the face away
        catch + 7: pose(-30, 4, -0.5, -0.9, 8, 14, -24, 46, 112, -44, slide=0.55),
        cut - 3: pose(-52, -4, -0.4, -0.85, 22, 24, -40, 70, 118, -48, slide=0.45, side=5),
        cut: pose(-42, 10, -0.95, -0.85, 2, -2, -30, 46, 136, 6, slide=0.6, side=-4),
        b["free"]: pose(-54, 13, -1.08, -0.85, 8, -6, -40, 52, 138, 14, slide=0.6, side=-4),
    })
    # the second turn, while the fan is away
    c.spin(throw + 12, catch - 14, turns=1, arm=-80, lift=8, air=0.7, feet=((0.4, 0.1, 1.05, 0), (-0.55, 0.1, 2.1, 0)),
           land=((0.95, -0.2, 0, -35), (-0.7, -2.2, 0, 6)))
    c.sweep(rows, edges={k: (1, 0, 0), k + 16: (1, 0, 0), k + 23: (0, 1, 0), out: (0, 1, 0), catch: (0, -1, 0)},
            blows=(k,))
    feet(c, k + 32, (1.05, 0.8, 0, -35), (-0.45, -2.8, 0, 16))
    feet(c, out, (1.0, 0.6, 0, -35), (-0.5, -2.6, 0, 16))
    feet(c, out + 4, (1.0, 0.6, 0, -40), (-0.7, -1.9, 0.6, 0), "out")
    feet(c, out + 8, (1.0, 0.6, 0, -45), (-0.8, -1.3, 0, 6), "in")
    feet(c, throw - 6, (1.0, 0.6, 0, -45), (-0.8, -1.3, 0, 6))
    feet(c, throw - 3, (0.95, 0.3, 0, -30), (-0.6, -2.0, 0.7, 0), "out")
    feet(c, throw, (0.95, 0.3, 0, -20), (-0.55, -2.4, 0, 14), "in")
    feet(c, throw + 8, (0.95, 0.3, 0, -20), (-0.55, -2.4, 0, 14))
    feet(c, catch - 4, (0.95, -0.2, 0, -35), (-0.7, -2.2, 0, 6))
    feet(c, cut - 6, (0.95, -0.2, 0, -35), (-0.7, -2.2, 0, 6))
    feet(c, cut - 3, (0.95, -0.2, 0, -35), (-0.5, -1.4, 0.9, -10), "out")
    feet(c, cut, (0.95, -0.2, 0, -35), (-0.7, -2.4, 0, 0), "in")
    feet(c, b["free"], (0.95, -0.2, 0, -35), (-0.7, -2.4, 0, 0))
    c.key(catch, gaze=1, head=(-10, 0, 0))
    c.key(catch + 7, "inout", gaze=1, head=(0, 0, 0))
    c.key(cut - 3, "inout", gaze=0.3, head=(-6, -26, -10))
    c.key(cut + 3, "out", gaze=0.5, head=(12, -30, 6))
    c.key(b["free"], gaze=0.5, head=(10, -28, 6))
    c.shape(cut, False)
    c.shape(b["length"] - 8, True)
    c.orbit = (throw, catch, s["ring"], s["deep"], s["high"])
    settle(c, b["free"])

    c.depth = [(k, 1.1), (k + 8, 1.4), (k + 16, 1.9), (k + 24, 0.9), (k + 32, 1.2), (out - 4, 1.0), (out, 1.0)]
    c.held(k, lean=0)
    c.held(k + 3, lean=11, head=-16, chest=9)
    c.held(k + 10, lean=7, head=-6, chest=7)
    c.held(k + 18, lean=3, head=10, chest=8)
    c.held(k + 23, lean=-14 * h, head=32, chest=16, roll=6 * h)
    c.held(k + 32, lean=8, head=-22, chest=-10)
    c.held(out, lean=-14 * h, head=26, chest=14)
    # torn open: it sags back, the fan goes round it and its head goes after the sound, and it cannot close its guard
    c.freed(out + 6, at=(0, 0.3 * h, 0.9 * h), lean=-16 * h, roll=8 * h, head=24, chest=14)
    c.freed(throw, at=(0, 0, 1.0 * h), lean=12 * h, head=-20, chest=-10)
    c.freed(throw + 9, at=(-0.3, 0.1, 1.0 * h), lean=4, yaw=24 * h, roll=-9 * h, head=10, chest=12)
    c.freed(throw + 19, at=(0, 0.5 * h, 1.1 * h), lean=-18 * h, roll=4 * h, head=36, chest=16)
    c.freed(throw + 29, at=(0.3, 0.1, 1.1 * h), lean=2, yaw=-24 * h, roll=10 * h, head=6, chest=-8)
    c.freed(catch + 6, at=(0, 0, 1.1 * h), lean=10, head=-18, chest=-8, home=0.3)
    c.freed(cut, at=(0, 0.25, 1.1 * h), lean=-6 * h, head=16, chest=10, home=0.3)
    # the click: everything it was cut with opens at once, and the knees give
    c.freed(cut + 3, at=(0, 0.7 * h, 1.3 * h), lean=-22 * h, head=34, chest=18, home=0.4)
    c.freed(cut + 9, at=(0, 0.6 * h, 1.3 * h), lean=-20 * h, head=-10, chest=-6, home=0.5)
    c.freed(cut + 20, at=(0, -1.5 - 1.0 * (1 - h), 0.9 * h), lean=36, roll=8 * h, head=-38, chest=-18, home=1)
    c.freed(cut + 25, at=(0, -1.1 - 1.0 * (1 - h), 0.9 * h), lean=28, roll=6 * h, head=-14, chest=-10, home=1)
    c.freed(b["length"], at=(0, -1.3 - 1.0 * (1 - h), 0.8 * h), lean=32, roll=7 * h, head=-28, chest=-14, home=1)
    far = 9.4 + s["ring"] * 0.8
    camera(c, (k + 22, (7.4, -1.6, -1.4), (0, -0.1, -4.4)), (out, (10.6, -1.5, -0.2), (0, 0.2, -4.0)),
           (throw + 8, (far, -0.6, 0.6), (0, 0.8, -5.2)), (catch - 6, (far, -0.8, 0.8), (0, 0.8, -4.8)),
           (cut - 2, (8.4, -1.6, -0.4), (0, 0.3, -3.6)), (cut + 6, (10.4, -0.8, 1.6), (0, 0.0, -4.0)))
    for f, what in ((k + 36, "haul"), (out, "rip"), (throw + 11, "saw"), (throw + 19, "saw"), (throw + 27, "saw"),
                    (cut, "click"), (cut + 20, "fall")):
        c.event(f, what)
    c.events.sort()
    return c


VERSIONS = {"break": breaking, "kill": killing}
