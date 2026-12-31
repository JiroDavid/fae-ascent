"""Zephyrin's rapier against a boss that is down: "Needle Constellation" (docs/combat/NIGHT_FINISHERS.md).

    break: skip in with the salute, coil, a lunge longer than a body, lean on it, flick the wrist, draw back, lunge
    through the same point again, flick the blade clear.
    kill: the salute, then five needle thrusts in 0.4 s that draw a star, and the burst:
          person, big: she turns her back, waits, snaps the blade down and the five points burst;
          giant: she springs back, coils and goes through the middle of the star with one long flying lunge.

A person is met on the ground, a big one in a spring from below, a giant in a high leap."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), HERE]
from heavy6 import smooth
from pair6 import Cut
from rigmath import add, sub

# the stance of the rapier moves of tonight when it is drawn, the fencing guard of docs/combat/motion/rapier.md till then
try:
    from night_rapier import STANCE
except ImportError:
    from zephyrin_home import HOME as STANCE

TIP = 5.0
FRONT, BACK = STANCE["right_foot"], STANCE["left_foot"]
# deep: studs of blade in the boss at the first blow. tilt: how steeply the point goes up into the boss. leap: studs off the floor at the blow. star: studs from the middle of
# the star to a point of it
SIZES = {
    "person": dict(tilt=5, leap=0.0, star=0.9, deep=1.6),
    "big": dict(tilt=22, leap=1.35, star=1.15, deep=1.4),
    "giant": dict(tilt=22, leap=2.7, star=1.5, deep=0.9),
}
# the five points (right, up) in the order they are pricked, so that the lines between them draw a star
STAR = ((0.0, 1.0), (0.59, -0.81), (-0.95, 0.31), (0.95, 0.31), (-0.59, -0.81))


def row(yaw, to=None, lift=-20, blade=3, tilt=13, slide=-0.28, lean=1, y=-0.5, z=0.15, x=0.0, la=168, lu=42, ls=-0.15,
        inn=0, side=0):
    """A row of the sweep: the arms as the root sees them (0 ahead, 90 to her left), like the blade."""
    to = yaw - 58 if to is None else to
    return dict(yaw=yaw, arm=to - yaw, lift=lift, blade=blade, tilt=tilt, slide=slide, inn=inn, lean=lean, side=side,
                x=x, y=y, z=z, larm=la - yaw, llift=lu, lslide=ls, lblade=la, ltilt=lu)


class Needle(Cut):
    """The boss does not ride the blade: it hangs where the star is and only gives way as written in give."""

    def __init__(self, *args, **more):
        super().__init__(*args, **more)
        self.give, self.centre = [], (0, 0, 0)

    def lock(self, step=2):
        a, z = self.beats["contact"], self.beats["hold"]
        base = sub(self.point(a), self.centre)
        tracks = [[(f, p[i]) for f, p in self.give] for i in range(3)]
        frames = sorted({*range(a, z + 1, step), z})
        return base, [(f, tuple(smooth(t, f) for t in tracks)) for f in frames]


def make(version, size, beats):
    c = Needle("rapier", version, size, "rapier", STANCE, TIP, beats)
    c.guard(0)
    return c


def foot(c, frame, right=None, left=None, ease=None):
    keys = {}
    if right:
        keys["right_foot"] = right
    if left:
        keys["left_foot"] = left
    c.key(frame, ease, **keys)


def salute(leap):
    """The hilt before her face, the blade straight up, heels together; then the point drops and she sinks and waits."""
    return {
        0: {},
        9: row(30, -4, 4, -2, 88, -0.3, lean=-4, y=-0.15, z=0.05, la=150, lu=-48, ls=0),
        15: row(28, -4, 8, 0, 92, -0.3, lean=-6, y=-0.1, z=0.05, la=148, lu=-52, ls=0),
        # down and back: a ball of a crouch, hilt at the ribs, the point already on the place
        22: row(58, -40, -26, 0, 4 + leap * 4, -0.33, lean=14, y=-1.12, z=0.45, la=165, lu=30),
    }


def thrust(tilt, y, z, deep=0.0, yaw=80, aside=0.0, up=0.0):
    """Arm, blade and the free arm behind in one line. aside, up: degrees off the middle, for the points of the star."""
    return row(yaw, -aside, tilt + up, -aside, tilt + up, 0.36 + deep, lean=19 - tilt * 0.45, y=y, z=z, la=182,
               lu=4 - tilt * 0.6, ls=0.15, inn=5)


def lunge_feet(c, start, contact, leap, z=0.0):
    """The front boot flies out, the back leg drags straight. In a leap both leave the floor."""
    foot(c, start, (FRONT[0], -1.0 + z, 0, -2), (BACK[0], 1.15 + z, 0, 72))
    if leap:
        foot(c, contact - 3, (0.45, -2.0 + z, leap * 0.9, -4), (-0.45, 0.5 + z, leap * 0.45, 60), "out")
        foot(c, contact, (0.4, -2.9 + z, leap * 0.95, -4), (-0.55, 1.1 + z, leap * 0.55, 65), "out")
    else:
        foot(c, contact - 2, (0.3, -3.1 + z, 0.5, 0), (BACK[0], 1.0 + z, 0, 76), "out")
        foot(c, contact, (0.3, -3.65 + z, 0, 0), (-0.36, 0.7 + z, 0, 78), "in")


def camera(c, size, keys):
    """keys: (frame, from, look, cut) for a person, a giant is looked at from further out and higher up."""
    far, high = {"person": (1.0, 0.0), "big": (1.08, 0.5), "giant": (1.22, 1.1)}[size]
    for f, at, look, *cut in keys:
        c.lens(f, (at[0] * far, at[1], at[2]), (look[0], look[1] + high, look[2]), cut=bool(cut and cut[0]))


def breaking(size):
    s = SIZES[size]
    tilt, leap = s["tilt"], s["leap"]
    c = make("break", size, dict(meet=12, contact=36, hold=93, cut=95, free=118, length=146))
    b = c.beats
    k, out, cut, n = b["contact"], b["hold"], b["cut"], b["length"]
    up = -0.85 + leap
    second = k + 56
    rows = salute(leap)
    rows.update({
        k - 6: row(46, -44, -30, 0, 6 + tilt * 0.7, -0.35, lean=8, y=-1.15, z=0.6, la=150, lu=48),
        k: thrust(tilt, up, -1.75),
        k + 5: thrust(tilt, up, -1.8, 0.05),
        # the weight comes after it, the blade bows deeper in
        k + 14: thrust(tilt, up - 0.18, -2.15, 0.08, yaw=84),
        # the wrist: a small circle of the point inside him
        k + 18: thrust(tilt, up - 0.18, -2.1, 0.02, yaw=72, aside=7, up=6),
        k + 22: thrust(tilt, up - 0.22, -2.1, 0.02, yaw=68, aside=-7, up=3),
        k + 26: thrust(tilt, up - 0.2, -2.1, 0.05, yaw=88, aside=0, up=-5),
        k + 30: thrust(tilt, up - 0.2, -2.1, 0.05, yaw=84),
        # out and back: the hilt comes to her cheek, the point stays on the place
        k + 37: row(40, -46, 20 + tilt * 0.6, 2, tilt - 2, -0.2, lean=-6, y=-0.55, z=0.5, la=130, lu=60),
        k + 42: row(34, -50, 22 + tilt * 0.6, 3, tilt - 3, -0.3, lean=-9, y=-0.5, z=0.8, la=128, lu=66),
        second - 6: row(42, -46, -12, 0, tilt - 2, -0.35, lean=4, y=-1.15, z=0.75, la=150, lu=44),
        second: thrust(tilt + 3, up - 0.1, -2.3, 0.08, yaw=86),
        second + 8: thrust(tilt + 3, up - 0.2, -2.4, 0.1, yaw=88),
        # flicked clear: a whip across and up, and the arm ends high on her right
        cut + 10: row(20, -70, 34, -105, 34, 0.35, lean=-7, y=-0.55, z=-0.9, la=120, lu=-20, ls=0.1),
        cut + 15: row(14, -76, 40, -125, 40, 0.3, lean=-9, y=-0.5, z=-0.8, la=115, lu=-24, ls=0.1),
        b["free"] + 4: row(52, -20, -30, -40, -30, 0.3, lean=8, y=-0.7, z=-0.2, la=165, lu=18),
        b["free"] + 14: row(52, -16, -30, -34, -28, 0.3, lean=7, y=-0.66, z=-0.1, la=166, lu=22),
    })
    c.sweep(rows, blows=(k,))
    # the skip: both boots off the floor while the game carries her to the mark, heels together for the salute
    foot(c, 0, FRONT, BACK)
    foot(c, 5, (0.35, -0.4, 0.7, -2), (-0.35, 0.5, 0.9, 60), "out")
    foot(c, 11, (0.25, -0.35, 0, -10), (-0.3, 0.45, 0, 65), "in")
    foot(c, 15, (0.25, -0.35, 0, -10), (-0.3, 0.45, 0, 65))
    foot(c, 22, FRONT, BACK, "out")
    lunge_feet(c, k - 8, k, leap)
    if leap:
        # she hangs on the blade, then drops under it, and springs a second time from the floor
        foot(c, k + 14, (0.4, -2.8, leap * 0.7, -4), (-0.55, 1.0, leap * 0.3, 65))
        foot(c, k + 30, (0.3, -3.2, leap * 0.3, 0), (-0.45, 0.9, leap * 0.1, 76))
    else:
        foot(c, k + 30, (0.3, -3.65, 0, 0), (-0.36, 0.7, 0, 78))
    foot(c, k + 36, (0.32, -2.4, 0.5, -2), (-0.36, 0.9, 0, 74), "out")
    foot(c, k + 41, (0.32, -0.9, 0, -2), (-0.4, 1.7, 0, 72), "in")
    foot(c, second - 7, (0.32, -1.0, 0, -2), (-0.4, 1.7, 0, 72))
    lunge_feet(c, second - 7, second, leap)
    foot(c, cut + 6, (0.4, -2.9, leap * 0.8, -4), (-0.55, 1.1, leap * 0.4, 65))
    foot(c, cut + 14, (0.32, -2.2, 0, 0), (-0.36, 0.9, 0, 72), "in")
    foot(c, n - 24, (0.32, -2.2, 0, 0), (-0.36, 0.9, 0, 72))
    foot(c, n - 14, (0.32, -1.0, 0.35, -2), (-0.36, 1.15, 0, 72), "out")
    c.mark("recover", b["free"] + 14)
    c.guard(n, "inout")
    foot(c, n - 8, FRONT, BACK, "inout")

    c.depth = [(k, s["deep"])]
    # pushed back a little by the point, jolted by the wrist, knocked by the second lunge
    c.give = [(k, (0, 0, 0)), (k + 5, (0, 0, -0.15)), (k + 14, (0, -0.1, -0.55)), (k + 18, (0.25, -0.05, -0.55)),
              (k + 22, (-0.25, -0.1, -0.55)), (k + 30, (0, -0.15, -0.5)), (k + 40, (0, -0.25, -0.2)),
              (second - 1, (0, -0.2, -0.1)), (second + 3, (0, -0.1, -0.7)), (out, (0, -0.1, -0.75))]
    c.held(k, lean=0)
    c.held(k + 3, lean=-7, head=24, chest=10)
    c.held(k + 14, lean=8, head=-14, chest=-8)
    c.held(k + 19, lean=2, roll=8, yaw=10, head=22, chest=10)
    c.held(k + 23, lean=2, roll=-7, yaw=-9, head=-18, chest=-8)
    c.held(k + 32, lean=10, head=-24, chest=-12)
    # empty of the blade it sags, and lifts its head to see the second one come
    c.held(k + 42, lean=14, head=-28, chest=-14)
    c.held(second - 3, lean=8, head=6, chest=2)
    c.held(second + 3, lean=-12, yaw=-6, head=32, chest=16)
    c.held(out, lean=-13, yaw=-6, head=30, chest=16)
    c.freed(cut + 8, at=(0, 0.3, 0.9), lean=-24, roll=8, head=26, chest=16)
    c.freed(cut + 18, at=(0.2, 0, 2.0), lean=10, roll=-8, head=-28, chest=-16, home=0.8)
    c.freed(cut + 30, at=(-0.2, 0, 2.4), lean=-10, roll=6, head=-14, chest=-6, home=1)
    c.freed(n, at=(0, 0, 1.6), lean=12, head=-18, chest=-8, home=1)
    camera(c, size, (
        (0, (10.5, -0.6, 2.4), (0, -0.2, -3.6)), (k - 1, (9.0, -1.2, 0.8), (0, -0.2, -4.0)),
        (k, (9.6, -1.4, -2.6), (0, 0.1, -5.0), True), (k + 32, (8.4, -1.2, -3.0), (0, 0.1, -5.2)),
        (second - 4, (10.4, -0.9, -0.8), (0, -0.1, -4.4)), (second + 4, (8.8, -1.3, -2.8), (0, 0.2, -5.4)),
        (cut + 16, (11.5, -0.6, 0.6), (0, -0.1, -4.6)), (n, (11.0, -0.4, 2.6), (0, -0.4, -3.8))))
    for f, what in ((2, "dash"), (13, "glint"), (k - 7, "plant"), (k, "contact"), (k + 14, "sink"), (k + 20, "twist"),
                    (second, "pierce"), (cut + 9, "flick"), (cut + 30, "stagger")):
        c.event(f, what)
    return c


def star_rows(rows, c, size, s):
    """Five thrusts six frames apart, each all the way out and a short way back."""
    k, tilt, leap = c.beats["contact"], s["tilt"], s["leap"]
    up = -0.85 + leap
    # degrees that move the point by the width of the star, from a shoulder about 5 studs behind it
    deg = 57.3 * s["star"] / 5.2
    for i, (right, high) in enumerate(STAR):
        f = k + 6 * i
        rows[f] = thrust(tilt, up + high * 0.12, -1.8, 0.05, yaw=80 - right * 6, aside=right * deg, up=high * deg)
        if i:
            rows[f - 3] = row(56, -40, tilt * 0.6 + high * 14, -right * deg, tilt + high * deg, -0.33, lean=4,
                              y=up + high * 0.2, z=-0.55, la=150, lu=34)
    r = s["star"]
    c.centre = (STAR[0][0] * r, STAR[0][1] * r, 0)
    for i, (right, high) in enumerate(STAR):
        f = k + 6 * i
        c.held(f, lean=-3 - i, roll=-right * 4, yaw=right * 5, head=-10 if i % 2 else 12, chest=-4 if i % 2 else 6)
        c.held(f + 2, lean=-8 - i, roll=right * 7, yaw=-right * 10, head=20 + high * 8, chest=10)


def star_give(c):
    k = c.beats["contact"]
    give = [(k - 0, (0, 0, 0))]
    for i, (right, high) in enumerate(STAR):
        f = k + 6 * i
        if i:
            give.append((f, (0, 0, -0.12 * i)))
        give.append((f + 2, (-right * 0.2, -high * 0.12, -0.12 * i - 0.3)))
    return give


def lunge_start(rows, c, s):
    k, tilt, leap = c.beats["contact"], s["tilt"], s["leap"]
    rows.update(salute(leap))
    rows.update({
        k - 12: row(58, -40, -26, 0, 4 + tilt * 0.6, -0.33, lean=15, y=-1.14, z=0.55, la=165, lu=30),
        k - 6: row(46, -44, -30, 0, 6 + tilt * 0.7, -0.35, lean=8, y=-1.14, z=0.65, la=150, lu=48),
    })
    foot(c, 0, FRONT, BACK)
    foot(c, 5, (0.35, -0.4, 0.7, -2), (-0.35, 0.5, 0.9, 60), "out")
    foot(c, 11, (0.25, -0.35, 0, -10), (-0.3, 0.45, 0, 65), "in")
    foot(c, 16, (0.25, -0.35, 0, -10), (-0.3, 0.45, 0, 65))
    foot(c, 22, FRONT, BACK, "out")
    lunge_feet(c, k - 8, k, leap)
    for f, what in ((2, "dash"), (13, "glint"), (k - 7, "plant"), (k, "contact")):
        c.event(f, what)
    for i in range(5):
        c.event(k + 6 * i, f"star{i + 1}")


def killing(size):
    s = SIZES[size]
    tilt, leap, giant = s["tilt"], s["leap"], size == "giant"
    hold, cut = (133, 135) if giant else (126, 128)
    c = make("kill", size, dict(meet=12, contact=40, hold=hold, cut=cut, free=160, length=188))
    b = c.beats
    k, out, n = b["contact"], b["hold"], b["length"]
    up = -0.85 + leap
    rows = {}
    lunge_start(rows, c, s)
    star_rows(rows, c, size, s)
    last = k + 24
    foot(c, last, (0.4, -2.9, leap * 0.95, -4) if leap else (0.3, -3.65, 0, 0),
         (-0.55, 1.1, leap * 0.55, 65) if leap else (-0.36, 0.7, 0, 78))
    rows[last + 4] = thrust(tilt, up, -1.85, 0.08, aside=-6, up=-7)
    if giant:
        # she kicks off backwards out of the air, sinks to the floor far back, and goes through the middle of it all
        rows.update({
            last + 14: row(20, -80, 40, -100, 40, 0.35, lean=-18, y=1.6, z=0.6, la=120, lu=-20),
            last + 24: row(60, -36, -20, -10, 20, -0.2, lean=16, y=-1.25, z=1.9, la=160, lu=36),
            out - 24: row(62, -40, -28, 0, tilt - 4, -0.35, lean=18, y=-1.18, z=2.15, la=165, lu=30),
            out - 8: row(52, -42, -30, 0, tilt - 2, -0.35, lean=12, y=-1.2, z=2.3, la=152, lu=46),
            out - 1: thrust(tilt + 2, up + 0.3, -2.6, 0.1, yaw=86),
            out + 10: thrust(tilt + 2, up + 0.15, -2.75, 0.1, yaw=88),
            # drawn out with a whole turn of the wrist and held high while he comes apart
            out + 20: row(30, -60, 50, -30, 60, 0.3, lean=-8, y=-0.6, z=-1.0, la=130, lu=-30),
            b["free"]: row(42, -40, -30, -52, -30, 0.3, lean=6, y=-0.75, z=-0.6, la=165, lu=20),
            n - 14: row(48, -30, -28, -40, -26, 0.2, lean=5, y=-0.68, z=-0.2, la=167, lu=28),
        })
        foot(c, last + 8, (0.4, -2.4, leap, -4), (-0.5, 1.2, leap * 0.8, 65))
        foot(c, last + 16, (0.4, 0.5, 1.6, -2), (-0.45, 2.8, 1.2, 70), "inout")
        foot(c, last + 24, (0.4, 0.7, 0, -2), (-0.4, 3.0, 0, 74), "in")
        foot(c, out - 9, (0.4, 0.7, 0, -2), (-0.4, 3.0, 0, 74))
        foot(c, out - 4, (0.4, -1.9, leap * 0.55, -4), (-0.5, 1.6, leap * 0.2, 65), "out")
        foot(c, out - 1, (0.4, -3.6, leap * 0.95, -4), (-0.55, 0.3, leap * 0.55, 65), "out")
        foot(c, out + 12, (0.4, -3.6, leap * 0.7, -4), (-0.55, 0.3, leap * 0.35, 65))
        foot(c, out + 22, (0.32, -2.2, 0, 0), (-0.36, 0.5, 0, 72), "in")
        foot(c, n - 24, (0.32, -2.2, 0, 0), (-0.36, 0.5, 0, 72))
    else:
        # she springs off, turns her back on him, lifts the hilt to her lips, and snaps the blade down
        rows.update({
            last + 12: row(150, 60, 30, 100, 55, 0.2, lean=-6, y=-0.2 + leap * 0.5, z=0.1, la=320, lu=-30),
            last + 22: row(236, 196, 6, 184, 78, -0.1, lean=2, y=-0.6, z=0.7, la=400, lu=-44),
            out - 26: row(244, 206, 4, 190, 92, -0.3, lean=-4, y=-0.35, z=0.75, la=410, lu=-50),
            out - 6: row(246, 208, 12, 192, 96, -0.3, lean=-7, y=-0.25, z=0.75, la=412, lu=-52),
            out + 2: row(228, 150, -34, 150, -22, 0.4, lean=16, y=-1.2, z=0.7, la=335, lu=10, ls=0.1),
            out + 12: row(226, 146, -38, 145, -26, 0.4, lean=18, y=-1.15, z=0.7, la=330, lu=14, ls=0.1),
            b["free"] - 6: row(225, 146, -36, 146, -24, 0.35, lean=15, y=-1.2, z=0.7, la=332, lu=12),
            n - 14: row(70, -10, -32, -10, -24, 0.0, lean=4, y=-0.6, z=0.3, la=170, lu=38),
        })
        if leap:
            foot(c, last + 6, (0.4, -2.6, leap, -4), (-0.5, 1.0, leap * 0.7, 65))
        foot(c, last + 14, (0.55, -0.5, leap * 0.4 + 0.5, 150), (-0.5, 0.9, leap * 0.4 + 0.3, 200), "inout")
        foot(c, last + 22, (-0.35, 1.3, 0, 190), (0.45, -0.1, 0, 240), "in")
        foot(c, n - 30, (-0.35, 1.3, 0, 190), (0.45, -0.1, 0, 240))
        foot(c, n - 20, (0.6, 0.2, 0.5, 60), (-0.45, 0.5, 0, 120), "out")
        foot(c, n - 12, (FRONT[0], FRONT[1], 0.25, -2), (-0.36, 1.15, 0, 72), "out")
    c.sweep(rows, blows=(k,))
    c.mark("recover", n - 14)
    c.guard(n, "inout")
    foot(c, n - 6, FRONT, BACK, "inout")

    c.depth = [(k, s["deep"])]
    c.give = star_give(c)
    end = c.give[-1][1]
    c.held(last + 8, lean=8, head=-30, chest=-14)
    # hung: nothing of it moves but the head, which finds her and goes slack
    c.held(out - 20, lean=10, head=-34, chest=-16)
    c.held(out - 3, lean=5, head=-6, chest=-4)
    if giant:
        c.give += [(out - 4, end), (out - 1, (end[0], end[1], end[2] - 0.2)), (out, (0, -0.1, end[2] - 0.9))]
        c.held(out, lean=-16, head=36, chest=18)
        c.freed(out + 6, at=(0, 0.3, 0.4), lean=-20, head=34, chest=18)
        c.freed(out + 16, at=(0, 0.3, 0.6), lean=-14, head=-24, chest=-12)
        c.freed(out + 34, at=(0, -1.8, 0.4), lean=20, roll=5, head=-28, chest=-16, home=0.8)
        c.freed(out + 40, at=(0, -1.5, 0.4), lean=14, roll=3, head=-16, chest=-10, home=1)
        c.freed(n, at=(0, -1.7, 0), lean=18, head=-30, chest=-16, home=1)
        c.events += [(out - 9, "plant"), (out - 1, "pierce"), (out + 2, "burst"), (out + 18, "flick"), (out + 34, "fall")]
        camera(c, size, (
            (0, (10.5, -0.6, 2.4), (0, -0.2, -3.6)), (k - 1, (9.0, -1.2, 0.8), (0, -0.2, -4.0)),
            (k, (8.0, -0.6, 3.2), (0, 0.3, -4.8), True), (last + 4, (7.2, -0.5, 2.8), (0, 0.3, -5.0)),
            (last + 24, (12.0, -0.4, 3.4), (0, 0.0, -2.6)), (out - 8, (10.5, -1.6, 3.6), (0, 0.0, -3.0)),
            (out + 2, (9.4, -1.6, -1.6), (0, 0.3, -5.2)), (n, (12.0, -0.6, 2.6), (0, -0.2, -4.2))))
    else:
        c.give += [(out, end)]
        c.held(out, lean=4, head=-4, chest=-2)
        # it goes off: thrown upright, hangs, the knees take it, one bounce
        c.freed(out + 5, at=(0, 0.5, 0.5), lean=-22, head=36, chest=18)
        c.freed(out + 12, at=(0, 0.6, 0.8), lean=-16, head=26, chest=12)
        c.freed(out + 22, at=(0, 0.55, 0.8), lean=-12, head=-20, chest=-12)
        c.freed(out + 38, at=(0, -0.9, 0.5), lean=20, roll=5, head=-26, chest=-16, home=1)
        c.freed(out + 43, at=(0, -0.6, 0.5), lean=14, roll=3, head=-14, chest=-8, home=1)
        c.freed(n, at=(0, -0.8, 0), lean=18, head=-30, chest=-16, home=1)
        c.events += [(last + 8, "flick"), (out + 2, "burst"), (out + 38, "fall")]
        camera(c, size, (
            (0, (10.5, -0.6, 2.4), (0, -0.2, -3.6)), (k - 1, (9.0, -1.2, 0.8), (0, -0.2, -4.0)),
            (k, (8.4, 0.3, 2.2), (0, 0.0, -4.8), True), (last + 2, (7.6, 0.4, 1.8), (0, 0.0, -5.0)),
            (last + 24, (10.0, -1.0, 2.6), (0, -0.2, -3.0)), (out - 4, (9.2, -1.3, 3.4), (0, -0.2, -2.8)),
            (out + 8, (11.0, -0.8, 2.6), (0, 0.0, -3.4)), (n, (11.0, -0.4, 2.8), (0, -0.4, -3.8))))
    c.events.sort()
    return c


VERSIONS = {"break": breaking, "kill": killing}
