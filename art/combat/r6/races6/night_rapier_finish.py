"""Zephyrin's rapier against a boss that is down: "Needle Constellation" (docs/combat/NIGHT_FINISHERS.md).

    break: skip in with the salute, coil with the hilt by her ear, a flat lunge that buries the blade to a stud from the
    hilt, a twist, a second lunge through the same point, kick off, flick, low guard with her back to him.
    kill: the same lunge, five thrusts that draw a star, and:
          person, big: she walks away with her back to him, drops to one knee snapping the blade down, the points burst;
          giant: she springs back, coils and goes into the middle of the star with one long flying lunge.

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
# deep: studs of blade in the boss at the first blow, the hilt is TIP - deep from his skin. tilt: how steeply the point
# goes up into him. leap: studs off the floor at the blow, she drops with him straight after. star: studs from the middle
# of the star to a point of it
SIZES = {
    "person": dict(tilt=5, leap=0.0, star=0.9, deep=3.9),
    "big": dict(tilt=18, leap=1.1, star=1.1, deep=3.7),
    "giant": dict(tilt=22, leap=2.4, star=1.4, deep=3.3),
}
# the five points (right, up) in the order they are pricked, so that the lines between them draw a star
STAR = ((0.0, 1.0), (0.59, -0.81), (-0.95, 0.31), (0.95, 0.31), (-0.59, -0.81))
# the height of the torso once she stands on the floor under the wound
LOW = -0.95
# her feet when her back is to him: (x, z beside where she is, lift, yaw)
TURNED = ((-0.35, 0.65, 0, 190), (0.45, -0.75, 0, 240))


def row(yaw, to=None, lift=-20, blade=3, tilt=13, slide=-0.28, lean=1, y=-0.5, z=0.15, x=0.0, la=168, lu=42, ls=-0.15,
        inn=0, side=0):
    """A row of the sweep: the arms as the root sees them (0 ahead, 90 to her left), like the blade."""
    to = yaw - 58 if to is None else to
    return dict(yaw=yaw, arm=to - yaw, lift=lift, blade=blade, tilt=tilt, slide=slide, inn=inn, lean=lean, side=side,
                x=x, y=y, z=z, larm=la - yaw, llift=lu, lslide=ls, lblade=la, ltilt=lu)


class Needle(Cut):
    """The boss does not ride the blade: it hangs where the wound was and only gives way as written in give."""

    def __init__(self, *args, **more):
        super().__init__(*args, **more)
        self.give = []

    def lock(self, step=2):
        a, z = self.beats["contact"], self.beats["hold"]
        tracks = [[(f, p[i]) for f, p in self.give] for i in range(3)]
        frames = sorted({*range(a, z + 1, step), z})
        return self.point(a), [(f, tuple(smooth(t, f) for t in tracks)) for f in frames]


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


def turned(c, frame, z, ease=None):
    a, b = TURNED
    foot(c, frame, (a[0], a[1] + z, a[2], a[3]), (b[0], b[1] + z, b[2], b[3]), ease)


def thrust(tilt, y, z, deep=0.0, yaw=80, aside=0.0, up=0.0, x=0.0, lean=44):
    """Arm, blade and the free arm behind in one line, the trunk thrown forward. aside, up: degrees off the middle."""
    return row(yaw, -aside, tilt + up, -aside, tilt + up, 0.36 + deep, lean=lean - tilt * 0.4, y=y, z=z, x=x, la=182,
               lu=-6 - tilt * 0.6, ls=0.15, inn=5)


def lunge(rows, c, s):
    """Salute, the coil low with the hips back and the hilt by her ear, then six frames of everything going forward."""
    k, tilt, leap = c.beats["contact"], s["tilt"], s["leap"]
    up = LOW + leap
    coil = dict(yaw=58, to=-118, lift=38, blade=2, tilt=tilt * 0.6 - 4, slide=-0.33, la=20, lu=2, ls=0)
    rows.update({
        0: {},
        9: row(30, -4, 4, -2, 88, -0.3, lean=-4, y=-0.15, z=0.05, la=150, lu=-48, ls=0),
        14: row(28, -4, 8, 0, 92, -0.3, lean=-6, y=-0.1, z=0.05, la=148, lu=-52, ls=0),
        k - 15: row(**coil, lean=6, y=-1.05, z=0.9),
        k - 6: row(**{**coil, "lift": 42, "to": -126}, lean=2, y=-1.25, z=1.45),
        k - 3: row(70, -30, 14, 0, tilt, -0.05, lean=30, y=up - 0.15, z=-0.2, la=150, lu=10),
        k: thrust(tilt, up, -1.9),
    })
    foot(c, 0, FRONT, BACK)
    foot(c, 5, (0.35, -0.4, 0.7, -2), (-0.35, 0.5, 0.9, 60), "out")
    foot(c, 11, (0.25, -0.35, 0, -10), (-0.3, 0.45, 0, 65), "in")
    foot(c, 14, (0.25, -0.35, 0, -10), (-0.3, 0.45, 0, 65))
    foot(c, k - 14, (0.35, -0.3, 0, -2), (-0.4, 1.9, 0, 72), "out")
    foot(c, k - 6, (0.35, -0.3, 0, -2), (-0.4, 1.9, 0, 72))
    foot(c, k - 3, (0.3, -2.6, 0.55 + leap * 0.7, 0), (-0.4, 1.5, leap * 0.4, 76), "out")
    foot(c, k, (0.3, -3.8, leap * 0.95, 0), (-0.4, 0.9 if not leap else 0.6, leap * 0.55, 80), "in")
    for f, what in ((2, "dash"), (13, "glint"), (k - 5, "plant"), (k, "contact")):
        c.event(f, what)


def drive(rows, c, s):
    """The point is stopped by him for two frames, then she goes on through: half a stud more, and lands under him."""
    k, tilt, leap = c.beats["contact"], s["tilt"], s["leap"]
    rows[k + 4] = thrust(tilt, LOW + leap * 0.55, -2.95, 0.08, yaw=82, lean=47)
    if leap:
        foot(c, k + 9, (0.3, -4.3, 0, 0), (-0.4, 0.4, 0, 80), "in")
    else:
        foot(c, k + 4, (0.3, -4.5, 0, 0), (-0.4, 0.5, 0, 80), "out")


def jolt(c, size, s):
    """The head snaps back, the chest opens, he is shoved a stud. A leap: he comes down with her."""
    k, leap = c.beats["contact"], s["leap"]
    w = 0.6 if size == "giant" else 1
    c.held(k, lean=0)
    c.held(k + 2, lean=-17 * w, head=40, chest=24)
    c.held(k + 6, lean=-11 * w, head=30, chest=18)
    c.give = [(k, (0, 0, 0)), (k + 2, (0, -leap * 0.1, -0.8)), (k + 4, (0, -leap * 0.45, -0.9)),
              (k + 9, (0, -leap, -0.95))]


def camera(c, size, keys):
    """keys: (frame, from, look, cut) for a person, a giant is looked at from higher up (the game adds the distance)."""
    far, high = {"person": (1.0, 0.0), "big": (1.0, 0.5), "giant": (0.95, 1.0)}[size]
    for f, at, look, *cut in keys:
        aim = (look[0], look[1] + high, look[2])
        c.lens(f, tuple(a + (b - a) * far for a, b in zip(aim, at)), aim, cut=bool(cut and cut[0]))


def breaking(size):
    s = SIZES[size]
    tilt, leap = s["tilt"], s["leap"]
    c = make("break", size, dict(meet=12, contact=36, hold=93, cut=95, free=118, length=146))
    b = c.beats
    k, out, cut, n = b["contact"], b["hold"], b["cut"], b["length"]
    second = k + 56
    rows = {}
    lunge(rows, c, s)
    drive(rows, c, s)
    rows.update({
        # the weight comes after it
        k + 14: thrust(tilt, LOW - 0.15, -3.05, 0.1, yaw=84, lean=48),
        # the wrist: a circle of the point inside him
        k + 18: thrust(tilt, LOW - 0.15, -3.0, 0.02, yaw=72, aside=8, up=7, lean=42),
        k + 22: thrust(tilt, LOW - 0.2, -3.0, 0.02, yaw=68, aside=-8, up=3, lean=40),
        k + 27: thrust(tilt, LOW - 0.2, -3.0, 0.05, yaw=88, up=-6, lean=46),
        k + 31: thrust(tilt, LOW - 0.2, -3.0, 0.05, yaw=84),
        # torn out low and hard to the ribs, the trunk stays down
        k + 37: row(52, -112, -8, 0, tilt - 2, -0.33, lean=16, y=-1.1, z=-0.4, la=60, lu=4),
        second - 6: row(50, -124, 4, 0, tilt - 2, -0.35, lean=8, y=-1.25, z=0.35, la=30, lu=0),
        second: thrust(tilt + 3, LOW - 0.05, -3.2, 0.08, yaw=86),
        second + 4: thrust(tilt + 3, LOW - 0.15, -3.35, 0.1, yaw=88, lean=47),
        # the boot on him, off backwards, the blade whipped across as she turns away
        cut + 8: row(60, -62, 22, -70, 30, 0.35, lean=-8, y=-0.5, z=-1.9, la=130, lu=-10, ls=0.1),
        cut + 14: row(150, 60, 24, 110, 30, 0.35, lean=2, y=0.2, z=-0.7, la=300, lu=0),
        cut + 21: row(232, 152, -36, 150, -24, 0.35, lean=20, y=-1.3, z=0.35, la=335, lu=10, ls=0.1),
        cut + 27: row(226, 146, -40, 145, -28, 0.35, lean=16, y=-1.2, z=0.4, la=330, lu=14, ls=0.1),
        n - 12: row(224, 144, -38, 146, -26, 0.35, lean=14, y=-1.18, z=0.4, la=332, lu=14, ls=0.1),
    })
    c.sweep(rows, blows=(k,))
    foot(c, k + 31, (0.3, -4.5, 0, 0), (-0.4, 0.5, 0, 80))
    foot(c, k + 37, (0.35, -2.2, 0.4, -2), (-0.4, 1.4, 0, 74), "out")
    foot(c, second - 6, (0.35, -1.4, 0, -2), (-0.4, 1.7, 0, 72), "in")
    foot(c, second - 2, (0.3, -3.4, 0.55, 0), (-0.4, 1.0, 0, 78), "out")
    foot(c, second, (0.3, -4.6, 0, 0), (-0.4, 0.55, 0, 80), "in")
    foot(c, cut + 4, (0.3, -4.6, 0, 0), (-0.4, 0.55, 0, 80))
    foot(c, cut + 8, (0.45, -4.0, 1.6, -2), (-0.45, -0.6, 0, 74), "out")
    foot(c, cut + 14, (0.55, -1.2, 1.3, 150), (-0.5, -0.2, 1.0, 200), "inout")
    turned(c, cut + 21, 0.35, "in")
    turned(c, n - 12, 0.35)
    c.mark("recover", n - 12)
    c.guard(n, "inout")
    foot(c, n - 6, (FRONT[0], FRONT[1], 0.3, -2), BACK, "inout")
    foot(c, n, FRONT, BACK)

    c.depth = [(k, s["deep"])]
    jolt(c, size, s)
    low = -leap
    c.give += [(k + 18, (0.3, low, -0.95)), (k + 22, (-0.3, low - 0.05, -0.95)), (k + 30, (0, low - 0.1, -0.9)),
               (k + 37, (0, low - 0.2, -0.4)), (second - 1, (0, low - 0.15, -0.3)), (second + 3, (0, low, -1.1)),
               (out, (0, low, -1.15))]
    c.held(k + 14, lean=6, head=-14, chest=-8)
    c.held(k + 19, lean=2, roll=9, yaw=11, head=24, chest=12)
    c.held(k + 23, lean=2, roll=-8, yaw=-10, head=-20, chest=-10)
    c.held(k + 32, lean=10, head=-24, chest=-12)
    # empty of the blade it sags, and lifts its head to see the second one come
    c.held(k + 42, lean=16, head=-30, chest=-14)
    c.held(second - 3, lean=8, head=8, chest=2)
    c.held(second + 2, lean=-16, yaw=-6, head=38, chest=20)
    c.held(out, lean=-13, yaw=-6, head=30, chest=16)
    # folds after her as the blade leaves him
    c.freed(cut + 4, at=(0, 0, 0.3), lean=-6, head=14, chest=8, home=0.5)
    c.freed(cut + 11, at=(0, -0.4, 0), lean=30, roll=5, head=-34, chest=-24, home=1)
    c.freed(cut + 22, at=(0, -0.7, 0), lean=36, roll=7, head=-40, chest=-26, home=1)
    c.freed(cut + 34, at=(0, -0.5, 0), lean=28, roll=4, head=-30, chest=-18, home=1)
    c.freed(n, at=(0, 0, 0), lean=14, head=-18, chest=-8, home=1)
    camera(c, size, (
        (0, (10.5, -0.6, 2.4), (0, -0.2, -3.6)), (k - 12, (7.6, -1.2, 3.4), (0, -0.4, -2.8)),
        (k, (6.2, -1.3, 2.4), (0, -0.2, -4.0), True), (k + 32, (5.4, -1.1, 1.6), (0, -0.2, -4.4)),
        (second + 4, (6.0, -1.3, 2.0), (0, -0.1, -4.6)), (cut + 18, (8.6, -0.9, 3.2), (0, -0.3, -3.0)),
        (n, (9.2, -0.5, 3.6), (0, -0.4, -3.0))))
    for f, what in ((k + 14, "sink"), (k + 20, "twist"), (second, "pierce"), (cut + 12, "whip"), (cut + 24, "stagger")):
        c.event(f, what)
    return c


# frames between two thrusts of the star: two out, three held all the way, two back
BEAT = 7


def star(rows, c, size, s, first):
    """Five thrusts, each at its own height and side, the hilt back at her ribs behind her between two."""
    tilt = s["tilt"]
    # degrees that move the point by the width of the star, from a shoulder about 4 studs behind it
    deg = 57.3 * s["star"] / 4.4
    for i, (right, high) in enumerate(STAR):
        f = first + BEAT * i
        rows[f] = row(46, -128, -6 + high * 18, -right * deg * 0.6, tilt + high * deg * 0.6, -0.35, lean=8 - high * 6,
                      y=LOW + high * 0.25, z=-0.5, x=right * 0.3, la=60, lu=10)
        for g, more in ((f + 2, 0.0), (f + 4, 0.08)):
            rows[g] = thrust(tilt, LOW + high * 0.3, -2.95 - more, 0.05 + more, yaw=80 - right * 8, aside=right * deg,
                             up=high * deg, x=right * 0.4, lean=42 - high * 8)
        c.event(f + 2, f"star{i + 1}")
    foot(c, first, (0.3, -4.3, 0, 0), (-0.4, 0.4, 0, 80))
    for i in range(5):
        f = first + BEAT * i
        foot(c, f, (0.3, -3.7, 0.25, 0), (-0.4, 0.6, 0, 80), "out")
        foot(c, f + 2, (0.3, -4.4, 0, 0), (-0.4, 0.5, 0, 80), "in")
        foot(c, f + 4, (0.3, -4.4, 0, 0), (-0.4, 0.5, 0, 80))
    # a giant is jolted, not spun: a few degrees of it are studs at the blade
    w = 0.3 if size == "giant" else 1
    low = -s["leap"]
    for i, (right, high) in enumerate(STAR):
        f = first + BEAT * i
        c.held(f + 1, lean=(2 - i) * w, head=-8, chest=-4)
        c.held(f + 3, lean=(-10 - i) * w, roll=right * 12 * w, yaw=-right * 14 * w, head=30 + high * 14, chest=16)
        back = -0.95 - 0.12 * i
        c.give += [(f + 1, (0, low, back)), (f + 3, (-right * 0.35, low - high * 0.2, back - 0.45))]


def killing(size):
    s = SIZES[size]
    tilt, giant = s["tilt"], size == "giant"
    hold, cut = (102, 104) if giant else (94, 96)
    c = make("kill", size, dict(meet=12, contact=40, hold=hold, cut=cut, free=160, length=188))
    b = c.beats
    k, out, n = b["contact"], b["hold"], b["length"]
    rows = {}
    lunge(rows, c, s)
    drive(rows, c, s)
    jolt(c, size, s)
    low = -s["leap"]
    first = k + 9
    star(rows, c, size, s, first)
    last = first + BEAT * 4 + 4
    end = c.give[-1][1]
    if giant:
        # off him backwards, down, and at once the long one: into the middle of it all
        rows.update({
            last + 7: row(30, -80, 36, -60, 40, 0.3, lean=-16, y=0.2, z=-0.4, la=120, lu=-20),
            last + 12: row(58, -118, 30, 0, tilt - 4, -0.3, lean=14, y=-1.25, z=1.6, la=20, lu=0),
            out - 5: row(58, -126, 42, 0, tilt - 4, -0.35, lean=4, y=-1.3, z=2.2, la=20, lu=2),
            out - 2: row(72, -26, 14, 0, tilt, 0.0, lean=32, y=0.1, z=-1.6, la=165, lu=4),
            cut: thrust(tilt + 2, LOW + 0.5, -4.3, 0.1, yaw=86, lean=56),
            cut + 4: thrust(tilt, LOW + 0.2, -4.6, 0.1, yaw=88, lean=56),
            cut + 12: row(60, -70, 20, -90, 10, 0.35, lean=-10, y=0.0, z=-2.6, la=130, lu=-10, ls=0.1),
            cut + 19: row(160, 80, 20, 120, 30, 0.3, lean=4, y=0.1, z=-0.4, la=310, lu=0),
            cut + 26: row(232, 152, -36, 150, -24, 0.35, lean=20, y=-1.35, z=0.7, la=335, lu=10, ls=0.1),
            cut + 34: row(226, 146, -40, 145, -28, 0.35, lean=15, y=-1.2, z=0.8, la=330, lu=14, ls=0.1),
            n - 20: row(224, 140, -36, 142, -24, 0.3, lean=10, y=-1.0, z=0.8, la=330, lu=16, ls=0.1),
            n: row(222, 138, -34, 140, -22, 0.3, lean=8, y=-0.95, z=0.8, la=330, lu=18, ls=0.1),
        })
        foot(c, last + 7, (0.4, -2.0, 1.2, -4), (-0.5, 0.6, 0.8, 65), "out")
        foot(c, last + 12, (0.35, -0.1, 0, -2), (-0.4, 2.9, 0, 74), "in")
        foot(c, out - 5, (0.35, -0.1, 0, -2), (-0.4, 2.9, 0, 74))
        foot(c, out - 2, (0.4, -3.4, 1.6, -4), (-0.5, 0.6, 0.8, 70), "out")
        foot(c, cut, (0.35, -5.6, 1.0, -2), (-0.45, -1.4, 0.9, 80), "out")
        foot(c, cut + 5, (0.3, -6.0, 0, 0), (-0.4, -1.9, 0, 80), "in")
        foot(c, cut + 12, (0.45, -4.0, 1.4, -2), (-0.45, -1.2, 0.6, 74), "out")
        foot(c, cut + 19, (0.55, -0.6, 1.3, 150), (-0.5, 0.4, 1.0, 200), "inout")
        turned(c, cut + 26, 0.7, "in")
        turned(c, n, 0.7)
    else:
        walk = last + 3
        rows.update({
            # out of him as she turns, the hilt to her lips on the way, three steps with her back to him
            walk: row(130, 40, 14, 40, 40, 0.1, lean=4, y=-0.6, z=-1.6, la=300, lu=-20),
            walk + 4: row(214, 182, 14, 188, 80, -0.25, lean=8, y=-0.35, z=-0.3, la=380, lu=-36),
            walk + 8: row(238, 200, 12, 192, 94, -0.3, lean=4, y=-0.6, z=0.9, la=405, lu=-46),
            out - 2: row(246, 208, 20, 192, 98, -0.3, lean=-4, y=-0.25, z=1.9, la=412, lu=-52),
            # three frames: down on one knee and the blade with it
            cut + 1: row(228, 150, -34, 150, -24, 0.4, lean=26, y=-1.4, z=2.0, la=335, lu=16, ls=0.15),
            cut + 8: row(224, 144, -40, 144, -30, 0.4, lean=22, y=-1.35, z=2.05, la=330, lu=20, ls=0.15),
            cut + 34: row(226, 146, -38, 146, -27, 0.38, lean=17, y=-1.35, z=2.05, la=332, lu=16, ls=0.12),
            n - 24: row(225, 142, -34, 142, -20, 0.3, lean=8, y=-0.9, z=2.0, la=330, lu=18, ls=0.1),
            n: row(224, 140, -34, 140, -22, 0.3, lean=9, y=-0.95, z=2.0, la=330, lu=18, ls=0.1),
        })
        foot(c, walk, (0.5, -2.6, 0.6, 120), (-0.45, 0.3, 0, 100), "out")
        foot(c, walk + 4, (0.4, -1.2, 0, 190), (-0.5, 0.0, 0.6, 180), "inout")
        foot(c, walk + 8, (0.4, -0.2, 0.6, 200), (-0.4, 1.4, 0, 180), "inout")
        foot(c, out - 2, (0.45, 1.5, 0, 210), (-0.4, 2.3, 0.3, 190), "inout")
        turned(c, cut + 1, 2.0, "in")
        turned(c, n, 2.0)
    c.sweep(rows, blows=(k,))
    c.mark("recover", n - 14)

    c.depth = [(k, s["deep"])]
    c.held(last + 6, lean=8, head=-30, chest=-14)
    if giant:
        c.held(out - 12, lean=10, head=-36, chest=-16)
        c.held(out, lean=5, head=8, chest=2)
        c.give += [(out, end)]
        c.freed(cut + 2, at=(0, -0.6, -0.8), lean=-24, head=40, chest=20, home=0.2)
        c.freed(cut + 10, at=(0, 0, -0.4), lean=-16, head=26, chest=12, home=0.6)
        c.events += [(out - 4, "plant"), (cut, "pierce"), (cut + 2, "burst"), (cut + 14, "whip")]
    else:
        # hung: nothing of it moves but the head, which finds her back and sags
        c.held(walk + 8, lean=10, head=-4, chest=-6)
        c.held(out, lean=12, head=-30, chest=-14)
        c.give += [(out, end)]
        # it goes off: thrown upright and wide open
        c.freed(cut + 3, at=(0, 0.4, 0), lean=-24, head=40, chest=22, home=0.5)
        c.freed(cut + 10, at=(0, 0.3, 0), lean=-17, head=28, chest=14, home=1)
        c.events += [(walk, "whip"), (cut, "burst")]
    # sways, the knees take it, and over he goes onto his chest and stays there
    fall = {"person": (86, 1.0), "big": (84, 1.6), "giant": (80, 2.2)}[size]
    c.freed(116, at=(0, -0.4, 0), lean=6, roll=4, head=-24, chest=-14, home=1)
    c.freed(128, at=(0, -0.7, 0), lean=14, roll=3, head=-30, chest=-18, home=1)
    c.freed(140, at=(0, -0.2, 0), lean=46, roll=5, yaw=6, head=-10, chest=-10, home=1)
    c.freed(148, at=(0, fall[1], 0), lean=fall[0], roll=8, yaw=10, head=22, chest=6, home=1)
    c.freed(153, at=(0, fall[1] + 0.3, 0), lean=fall[0] - 5, roll=8, yaw=10, head=10, chest=2, home=1)
    c.freed(158, at=(0, fall[1], 0), lean=fall[0], roll=8, yaw=10, head=-12, chest=-4, home=1)
    c.freed(n, at=(0, fall[1], 0), lean=fall[0], roll=8, yaw=10, head=-14, chest=-4, home=1)
    c.events += [(148, "fall")]
    camera(c, size, (
        (0, (10.5, -0.6, 2.4), (0, -0.2, -3.6)), (k - 12, (7.6, -1.2, 3.4), (0, -0.4, -2.8)),
        (k, (6.2, -1.3, 2.4), (0, -0.2, -4.0), True), (first + 4, (5.2, -0.8, 1.4), (0, -0.1, -4.4)),
        (last, (5.0, -0.7, 1.2), (0, -0.1, -4.6)),
        (out - 6, (9.0, -1.2, 5.0), (0, -0.4, -2.0)), (cut + 6, (8.6, -1.3, 5.4), (0, -0.4, -1.8)),
        (150, (11.0, -0.8, 4.2), (0, -1.0, -2.6)), (n, (10.4, -0.9, 4.6), (0, -1.0, -2.4))))
    c.events.sort()
    return c


VERSIONS = {"break": breaking, "kill": killing}
