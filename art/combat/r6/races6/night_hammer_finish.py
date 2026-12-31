"""Forgekin's war hammer against a boss that is down: the hammer's kit of docs/combat/FINISH_GUIDE.md. The smith works the
boss like a piece on the anvil, with the two strikes every smith knows.

    break ("Ting, Tang"): skip in with the head scraping behind, stamp, scoop it up under the breastplate (ting), ride the
    head over, the thruster lights, and it comes down on the same spot with all of him behind it (tang).
    kill ("Bell Toll"): the same first strike tosses the boss up, he fires himself after it, turns a full somersault with the
    hammer as the rim, hangs, and drives it into the floor. He stands with a boot forward while it rings, then shoulders it.

A blunt head does not go in: the point the game holds the boss by is the face of the head that strikes, and between the two
blows its way is written by hand (lock), so the boss answers while the hammer is away.
"""
import os
import sys
from math import degrees, radians, sin, pi

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), HERE]
import rigmath as R
from rigmath import add, sub, mul, dot, unit
from heavy6 import smooth
from pair6 import Cut
from night_hammer import STANCE, HEAD_AT, BUTT

# from the fist to the middle of the head, and from there to the face that strikes (Data/WeaponMeshes)
HEAD, FACE = HEAD_AT, 1.45
TIP = HEAD
# lift, tilt: how high the first strike goes. air: how high he fires himself for the second. high: the same strike, how much
# the arms stay up when it lands. back: how far the boss is thrown over
SIZES = {
    "person": dict(lift=-4, tilt=6, air=0.9, high=0, back=1.0, fore=0.3),
    "big": dict(lift=12, tilt=24, air=1.9, high=12, back=0.75, fore=0.9),
    "giant": dict(lift=26, tilt=42, air=3.0, high=24, back=0.45, fore=2.8),
}
RIGHT, LEFT = STANCE["right_foot"], STANCE["left_foot"]


class Smith(Cut):
    """A Cut whose point is the striking face, and whose wound goes its own way while the head is off the boss."""
    path = ()
    # the boss's skin is held this far past the head along the haft: more for a giant, or its overhang swallows the head
    fore = 0.0

    def head(self, f):
        return self.frames()[f]["RW"].point((0, 0, -HEAD))

    def face(self, f, blow):
        """The face of the head at a frame, on the side that led at the blow."""
        hand = self.frames()[blow]["RW"]
        side = 1 if dot(hand.y, sub(self.head(blow), self.head(blow - 1))) >= 0 else -1
        now = self.frames()[f]["RW"]
        return add(self.head(f), add(mul(now.y, side * FACE), mul(now.z, -self.fore)))

    def point(self, f):
        return self.face(f, self.beats["contact"])

    def lock(self, step=2):
        a, z = self.beats["contact"], self.beats["hold"]
        base = self.point(a)
        frames = sorted({*range(a, z + 1, step), z, *(f for f, _ in self.path if a <= f <= z)})
        out = []
        for f in frames:
            out.append((f, tuple(smooth([(g, p[i]) for g, p in self.path], f) for i in range(3))))
        return base, out


def feet(c, frame, right, left, ease=None):
    c.key(frame, ease, right_foot=right, left_foot=left)


def first_strike(c, s, k):
    """The first k frames of both versions: the skip in with the head dragging, the stamp, the scoop up into the chest."""
    plant, coil, go = k - 22, k - 8, k - 3
    lift, tilt = s["lift"], s["tilt"]
    rows = {
        0: {},
        8: dict(yaw=-46, lean=18, side=0, x=0.1, y=-0.75, z=0.05, arm=20, lift=-34, blade=-128, tilt=-14, slide=0.25, inn=0),
        plant: dict(yaw=-56, lean=16, x=0.2, y=-1.05, z=0.2, arm=20, lift=-40, blade=-146, tilt=-13, slide=0.3),
        # the smith's tap: up off the floor once, and dropped
        plant + 5: dict(yaw=-56, lean=8, y=-0.85, arm=16, lift=-16, blade=-146, tilt=16),
        plant + 9: dict(yaw=-64, lean=18, y=-1.15, arm=18, lift=-42, blade=-150, tilt=-14),
        # it lies on the floor behind him and he is wound away from it: the whole tell
        coil: dict(yaw=-68, lean=8, side=-6, x=0.3, y=-1.12, z=0.45, arm=10, lift=-38, blade=-160, tilt=-10, slide=0.3),
        coil + 3: dict(yaw=-62, lean=16, side=-4, y=-1.18, z=0.15, arm=18, lift=-40, blade=-142, tilt=-13),
        go: dict(yaw=-18, lean=20, side=0, x=0.1, y=-1.2, z=-0.6, arm=30, lift=-34, blade=-60, tilt=-16, slide=0.55),
        k: dict(yaw=30, lean=2, x=-0.05, y=-0.8, z=-1.35, arm=2, lift=lift, blade=6, tilt=tilt, slide=0.62, inn=6),
    }
    feet(c, 0, RIGHT, LEFT)
    feet(c, 7, (1.0, 0.5, 0.55, -30), (-0.8, -0.8, 0.8, 0), "out")
    feet(c, c.beats["meet"] - 1, (1.1, 0.9, 0.25, -45), (-0.85, -1.4, 0.45, 4))
    feet(c, plant, (1.15, 1.05, 0, -50), (-0.9, -1.3, 0, 6), "in")
    feet(c, go - 2, (1.15, 1.05, 0, -50), (-0.9, -1.3, 0, 6))
    feet(c, go + 1, (1.15, 1.0, 0, -50), (-0.85, -1.9, 0.45, 0), "out")
    feet(c, k, (1.15, 0.9, 0, -55), (-0.8, -2.2, 0, 12), "in")
    c.hands(plant, True, at=BUTT, over=8)
    c.event(2, "dash")
    c.event(plant, "plant")
    c.event(plant + 9, "tap")
    c.event(k, "contact")
    return rows


def camera(c, rows):
    """rows: (frame, from, look, cut). Low on his hammer side, so the head is seen all the way round."""
    for f, at, look, cut in rows:
        c.lens(f, at, look, cut=cut)


def wheel(c, first, last):
    """One forward somersault of the whole body with the hammer in it: the hips are turned, the hand is told from the chest
    and the boots ride along, so all of it goes round together."""
    poses = {f: c.sample(f, resolved=False)["hips"] for f in range(first, last + 1)}
    for f, hips in poses.items():
        x = (f - first) / (last - first)
        turned = R.rx(-radians(360 * (x - 0.6 * sin(2 * pi * x) / (2 * pi)))) * R.motion(hips).rot()
        c.key(f, "linear", hips=(*hips[:3], *(degrees(a) for a in R.to_euler(turned))))
    c.baked = c.made = None


def held_keys(c, rows):
    for f, kw in rows:
        c.held(f, **kw)


def breaking(size):
    s = SIZES[size]
    lift, tilt, air, high, back = (s[n] for n in ("lift", "tilt", "air", "high", "back"))
    c = Smith("hammer", "break", size, "hammer", STANCE, TIP,
              dict(meet=12, contact=38, hold=90, cut=92, free=118, length=146))
    c.fore = s["fore"]
    b = c.beats
    k, out, cut = b["contact"], b["hold"], b["cut"]
    c.guard(0)
    rows = first_strike(c, s, k)
    rows.update({
        # ting: the head stops in the chest and shakes there
        k + 3: dict(yaw=35, lean=-3, y=-0.75, z=-1.4, arm=2, lift=lift + 5, blade=8, tilt=tilt + 6, slide=0.62, inn=8),
        k + 8: dict(yaw=36, lean=-4, y=-0.82, z=-1.4, lift=lift + 6, blade=8, tilt=tilt + 8),
        # and goes on over him
        k + 16: dict(yaw=22, lean=-14, x=0, y=-0.55, z=-0.9, arm=0, lift=62 + high * 0.5, blade=2, tilt=96, slide=0.3, inn=28),
        k + 24: dict(yaw=4, lean=-22, y=-1.25, z=-0.5, lift=104, blade=0, tilt=176, slide=0.2, inn=36),
        # he sits under it, the thruster lit
        k + 32: dict(yaw=-10, lean=-26, side=0, y=-1.4, z=-0.35, lift=114, tilt=208, inn=38),
        # off the floor after the head, bent back like a bow
        k + 42: dict(yaw=-8, lean=-30, y=-0.6 + air, z=-0.8, lift=118, tilt=220, slide=0.3),
        k + 47: dict(yaw=-4, lean=-22, y=-0.45 + air, z=-1.0, lift=116, tilt=196),
        cut - 3: dict(yaw=0, lean=8, y=-0.5 + air * 0.7, z=-1.25, lift=98, tilt=138, slide=0.55, inn=30),
        # tang
        cut: dict(yaw=8, lean=40, y=-1.3 + air * 0.25, z=-1.6, arm=4, lift=26 + high, blade=0, tilt=19 + high, slide=0.62, inn=10),
        cut + 3: dict(yaw=8, lean=46, y=-1.45 + air * 0.2, z=-1.65, lift=21 + high, tilt=15 + high),
        cut + 10: dict(yaw=8, lean=43, y=-1.38 + air * 0.2, z=-1.6, lift=23 + high, tilt=17 + high),
        # it rings off, he rides the bounce back on to his heels
        cut + 18: dict(yaw=-4, lean=14, y=-0.95, z=-0.95, arm=6, lift=18 + high * 0.5, blade=-6, tilt=46, slide=0.45, inn=18),
        b["free"]: dict(yaw=-24, lean=-4, y=-0.6, z=-0.3, arm=14, lift=38, blade=-24, tilt=108, slide=0.2, inn=14),
        b["length"] - 14: dict(yaw=-30, lean=4, side=2, x=0.05, y=-0.6, z=0.05, arm=52, lift=-40, blade=-96, tilt=18, slide=0.1, inn=0),
    })
    c.sweep(rows, edges={k + 24: (0, 0, 1), cut: (0, -1, -0.2)}, blows=(k, cut))
    feet(c, k + 10, (1.15, 0.9, 0, -55), (-0.8, -2.2, 0, 12))
    feet(c, k + 24, (1.15, 0.8, 0, -45), (-0.9, -1.5, 0, 8), "inout")
    feet(c, k + 32, (1.15, 0.8, 0, -45), (-0.9, -1.5, 0, 8))
    feet(c, k + 42, (1.0, 0.7, air + 0.9, -30), (-0.8, -0.6, air + 1.2, 0), "out")
    feet(c, k + 48, (1.0, 0.4, air + 0.8, -30), (-0.8, -1.2, air + 0.9, 0))
    feet(c, cut, (1.2, 0.95, air * 0.2, -45), (-0.85, -2.5, air * 0.2, 6), "in")
    feet(c, cut + 3, (1.2, 0.95, 0, -45), (-0.85, -2.5, 0, 6))
    feet(c, cut + 16, (1.2, 0.95, 0, -45), (-0.85, -2.5, 0, 6))
    feet(c, b["free"], (1.15, 0.9, 0, -45), (-0.9, -1.0, 0, 10), "inout")
    feet(c, b["length"] - 4, RIGHT, LEFT, "inout")
    c.mark("recover", b["free"])
    c.guard(b["length"], "inout")

    base = c.point(k)
    at = lambda f: sub(c.point(f), base)
    land = sub(c.face(cut, cut), base)
    c.path = [
        (k, (0, 0, 0)), (k + 3, at(k + 3)), (k + 8, at(k + 8)),
        # the head is gone: it is thrown up off its guard, and sags back down to where the hammer will find it
        (k + 18, add(at(k + 8), (0, 0.9 * back, -0.9 * back))),
        (k + 34, add(at(k + 8), (0, 0.5 * back, -1.0 * back))),
        (cut - 8, add(land, (0, 1.0, 0.1))),
        (cut - 3, add(land, (0, 0.5, 0))),
        (out, add(land, (0, 0.2, 0))),
    ]
    held_keys(c, [
        (k, dict(lean=0)),
        (k + 3, dict(lean=-12 * back, head=34, chest=18)),
        (k + 9, dict(lean=-10 * back, head=26, chest=12)),
        (k + 18, dict(lean=-22 * back, roll=7 * back, yaw=-6 * back, head=36, chest=16)),
        (k + 30, dict(lean=-8 * back, roll=-6 * back, head=-18, chest=-8)),
        (k + 42, dict(lean=-4, head=12, chest=8)),
        (out, dict(lean=-16 * back, head=30, chest=14)),
    ])
    down = land[1]
    # tang: driven down and over backwards, one bounce, then the long way up
    c.freed(cut + 3, at=(0, -0.2, 1.0 * back), lean=-34 * back, head=-30, chest=-16, home=0)
    c.freed(cut + 8, at=(0, 0.35 * back, 1.6 * back), lean=-30 * back, head=22, chest=10, home=0.2)
    c.freed(cut + 16, at=(0.2, -0.3 * back, 1.9 * back), lean=-36 * back, roll=6 * back, head=-6, home=0.5)
    c.freed(cut + 30, at=(0.3, 0, 2.2 * back), lean=8, roll=-8 * back, head=-24, chest=-12, home=0.9)
    c.freed(cut + 42, at=(-0.2, 0, 2.0 * back), lean=-6, roll=4 * back, head=8, home=1)
    c.freed(b["length"], at=(0, 0, 1.4 * back), lean=6, head=-18, chest=-8, home=1)
    camera(c, [
        (0, (13.5, -0.9, 2.4), (0, -0.4, -2.8), False),
        (k - 12, (14.0, -1.4, 1.4), (0, -0.8, -2.6), False),
        (k - 1, (11.0, -1.6, 0.4), (0, -0.7, -4.0), False),
        (k, (8.6, -1.9, -0.6), (0, 0.1, -4.8), True),
        (k + 16, (9.6, -2.0, -0.4), (0, 0.6, -4.4), False),
        (k + 42, (12.6, -1.6, 0.0), (0, 1.0 + air * 0.6, -3.6), False),
        (cut - 1, (11.0, -1.6, -1.0), (0, 0.6 + air * 0.4, -4.4), False),
        (cut, (8.6, -1.7, -1.8), (0, -0.4, -5.2), True),
        (cut + 16, (9.8, -1.5, -0.8), (0, -0.5, -5.0), False),
        (b["length"], (11.4, -0.4, 2.4), (0, -0.4, -4.0), False),
    ])
    for f, what in ((k + 26, "ignite"), (cut, "slam"), (cut, "toll"), (cut + 30, "stagger")):
        c.event(f, what)
    c.events.sort()
    return c


def killing(size):
    s = SIZES[size]
    lift, tilt, air, high, back = (s[n] for n in ("lift", "tilt", "air", "high", "back"))
    c = Smith("hammer", "kill", size, "hammer", STANCE, TIP,
              dict(meet=12, contact=40, hold=137, cut=139, free=164, length=190))
    c.fore = s["fore"]
    b = c.beats
    k, out, cut = b["contact"], b["hold"], b["cut"]
    c.guard(0)
    rows = first_strike(c, s, k)
    top = 3.6 + air
    rows.update({
        k + 3: dict(yaw=35, lean=-3, y=-0.75, z=-1.4, arm=2, lift=lift + 5, blade=8, tilt=tilt + 6, slide=0.62, inn=8),
        k + 9: dict(yaw=36, lean=-4, y=-0.85, z=-1.4, lift=lift + 7, blade=8, tilt=tilt + 9),
        # he heaves it on through: the boss leaves the ground
        k + 17: dict(yaw=24, lean=-18, x=0, y=-0.25, z=-1.0, arm=0, lift=76 + high * 0.3, blade=2, tilt=112, slide=0.4, inn=24),
        # round to his side and down into the knees, level across him: the take off
        k + 30: dict(yaw=-20, lean=14, y=-1.5, z=-0.5, arm=8, lift=-20, blade=-86, tilt=4, slide=0.3, inn=0),
        k + 36: dict(yaw=-16, lean=24, y=-1.6, z=-0.45, lift=-26, blade=-60, tilt=-4),
        # up, the hammer swung in front of him
        k + 44: dict(yaw=0, lean=0, y=top * 0.7 - 0.5, z=-0.8, arm=2, lift=40, blade=0, tilt=50, slide=0.45, inn=26),
        # tucked round the haft: the turn itself is put on after the sweep
        k + 54: dict(yaw=0, lean=12, y=top, z=-1.1, arm=2, lift=66, blade=0, tilt=86, slide=0.3, inn=28),
        k + 68: dict(yaw=0, lean=14, y=top, z=-1.2, lift=66, tilt=86),
        # open at the top, arched, hanging: the thruster burns
        k + 76: dict(yaw=-6, lean=-30, y=top + 0.3, z=-1.1, lift=116, tilt=214, slide=0.3, inn=38),
        cut - 9: dict(yaw=-6, lean=-34, y=top + 0.35, z=-1.1, lift=118, tilt=224, inn=38),
        cut - 4: dict(yaw=0, lean=4, y=top * 0.75, z=-1.3, lift=102, tilt=142, slide=0.55, inn=30),
        cut: dict(yaw=8, lean=46, y=-1.45 + high * 0.02, z=-1.6, arm=4, lift=26 + high, blade=0, tilt=19 + high, slide=0.62, inn=10),
        cut + 4: dict(yaw=8, lean=52, y=-1.55 + high * 0.02, z=-1.65, lift=21 + high, tilt=15 + high),
        cut + 13: dict(yaw=8, lean=48, y=-1.45 + high * 0.02, z=-1.6, lift=23 + high, tilt=17 + high),
        # he stands up off it, one boot forward, the head still down where it rang
        cut + 24: dict(yaw=4, lean=24, y=-1.0, z=-1.4, arm=6, lift=10 + high, tilt=10 + high, slide=0.6),
        b["free"] + 6: dict(yaw=2, lean=20, y=-0.95, z=-1.35, lift=12 + high, tilt=11 + high),
        # and up on to the shoulder
        b["length"] - 13: dict(yaw=-18, lean=-2, y=-0.5, z=-0.3, arm=14, lift=30, blade=-18, tilt=118, slide=0.2, inn=12),
    })
    c.sweep(rows, edges={cut: (0, -1, -0.2)}, blows=(k, cut))
    wheel(c, k + 46, k + 73)
    feet(c, k + 12, (1.15, 0.9, 0, -55), (-0.8, -2.2, 0, 12))
    feet(c, k + 30, (1.1, 0.7, 0, -35), (-0.95, -1.3, 0, 8), "inout")
    feet(c, k + 36, (1.1, 0.7, 0, -35), (-0.95, -1.3, 0, 8))
    c.key(k + 38, ride=0, gaze=1)
    c.key(k + 46, "inout", ride=1, gaze=0, right_foot=(0.9, -0.4, 0.6, 0), left_foot=(-0.9, 0.2, 0.3, 0))
    c.key(k + 68, ride=1, gaze=0, right_foot=(0.9, -0.4, 0.6, 0), left_foot=(-0.9, 0.2, 0.3, 0))
    c.key(k + 76, "inout", ride=1, gaze=0, right_foot=(0.9, 0.3, 0.1, 0), left_foot=(-0.9, 0.7, 0.2, 0))
    c.key(cut - 8, ride=1, gaze=0, right_foot=(0.9, 0.3, 0.1, 0), left_foot=(-0.9, 0.7, 0.2, 0))
    c.key(cut - 3, "inout", ride=0, gaze=1, right_foot=(1.15, 0.6, 0.9, -45), left_foot=(-0.85, -1.9, 0.9, 6))
    feet(c, cut, (1.25, 1.1, 0, -45), (-0.85, -2.6, 0, 6), "in")
    feet(c, cut + 16, (1.25, 1.1, 0, -45), (-0.85, -2.6, 0, 6))
    feet(c, b["free"], (1.2, 1.0, 0, -45), (-0.85, -2.6, 0, 6))
    feet(c, b["free"] + 8, (1.2, 1.0, 0, -45), (-0.85, -2.6, 0, 6))
    feet(c, b["length"] - 4, RIGHT, LEFT, "inout")
    c.mark("recover", b["free"])
    c.guard(b["length"], "inout")

    base = c.point(k)
    at = lambda f: sub(c.point(f), base)
    land = sub(c.face(cut, cut), base)
    toss = 1.0 + air * 0.8
    c.path = [
        (k, (0, 0, 0)), (k + 3, at(k + 3)), (k + 9, at(k + 9)),
        # tossed up and hanging there, turning slowly, while he goes up after it
        (k + 20, add(at(k + 9), (0, toss * back, -1.8))),
        (k + 40, add(at(k + 9), (0, (toss + 0.6) * back, -2.6))),
        (k + 70, add(at(k + 9), (0, toss * 0.6 * back, -2.4))),
        (cut - 9, add(land, (0, 2.0, 0.2))),
        (cut - 3, add(land, (0, 0.8, 0))),
        (out, add(land, (0, 0.25, 0))),
    ]
    held_keys(c, [
        (k, dict(lean=0)),
        (k + 3, dict(lean=-12 * back, head=36, chest=18)),
        (k + 10, dict(lean=-12 * back, head=28, chest=12)),
        (k + 22, dict(lean=-26 * back, roll=10 * back, yaw=-10 * back, head=38, chest=18)),
        (k + 44, dict(lean=-18 * back, roll=-4 * back, yaw=6 * back, head=10, chest=4)),
        (k + 70, dict(lean=-12 * back, roll=6 * back, head=-20, chest=-10)),
        (cut - 6, dict(lean=-22 * back, head=24, chest=12)),
        (out, dict(lean=-30 * back, head=34, chest=16)),
    ])
    # driven into the floor: it bounces once off the anvil and lies where it was put
    c.freed(cut + 3, at=(0, -0.3, 0.6 * back), lean=-48 * back, head=-34, chest=-18)
    c.freed(cut + 9, at=(0, 0.2 * back, 1.0 * back), lean=-40 * back, roll=7 * back, head=28, chest=14, home=0.15)
    c.freed(cut + 16, at=(0, -0.3, 1.2 * back), lean=-50 * back, roll=3 * back, head=-12, chest=-8, home=0.35)
    c.freed(cut + 30, at=(0, -0.25, 1.2 * back), lean=-46 * back, roll=3 * back, head=-2, home=0.45)
    c.freed(b["length"], at=(0, -0.3, 1.2 * back), lean=-50 * back, roll=4 * back, head=-20, chest=-10, home=0.55)
    camera(c, [
        (0, (13.5, -0.9, 2.4), (0, -0.4, -2.8), False),
        (k - 12, (14.0, -1.4, 1.4), (0, -0.8, -2.6), False),
        (k - 1, (11.0, -1.6, 0.4), (0, -0.7, -4.0), False),
        (k, (8.6, -1.9, -0.6), (0, 0.1, -4.8), True),
        (k + 20, (11.0, -2.2, 0.2), (0, 1.2, -4.4), False),
        (k + 56, (14.0, -1.2, 0.6), (0, 1.2 + air * 0.6, -3.6), False),
        (cut - 9, (13.0, -0.8, -0.4), (0, 1.4 + air * 0.5, -3.8), False),
        (cut - 1, (11.4, -1.6, -1.2), (0, 0.2, -4.8), False),
        (cut, (8.4, -1.7, -2.0), (0, -0.6, -5.2), True),
        (cut + 18, (9.2, -1.6, -1.2), (0, -0.7, -5.0), False),
        (b["free"] + 8, (8.2, -2.2, -2.6), (0, -0.2, -4.4), False),
        (b["length"], (10.6, -1.0, 1.6), (0, -0.2, -4.0), False),
    ])
    for f, what in ((k + 34, "plant"), (k + 40, "ignite"), (k + 76, "ignite"), (cut, "slam"), (cut, "toll"), (cut + 16, "fall")):
        c.event(f, what)
    c.events.sort()
    return c


VERSIONS = {"break": breaking, "kill": killing}
