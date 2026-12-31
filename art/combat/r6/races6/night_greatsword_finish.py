"""Cindren's greatsword against a boss that is down (the kit "greatsword" of finish6.py, docs/combat/FINISH_GUIDE.md).

    break ("Anvil and Lever"): skip in, hilt behind the rear hip, one drive into it, lean the weight on until it folds,
    walk up the blade, a boot on its chest, rip the sword round in one arc to low behind while it staggers away.
    kill ("Sunder"): the same drive, heaved up overhead, held, slammed flat on its back with one bounce, crouched over the
    hilt, torn out; it rises to its knees and goes down for good while he stands with the sword on his shoulder.

Numbers per size in SIZES. Everything is seen from the attacker's root (-z ahead, x his right, floor at y -3)."""
import os
import sys
from math import asin, atan2, cos, degrees, radians, sin

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), HERE]
import body6 as B
import rigmath as R
from night_greatsword import STANCE, SCALE, ball, SR, SL
from pair6 import Cut
from rigmath import add, mul, sub, size as length

TIP = 5.9 * SCALE
# up: how far the point climbs into the boss at contact (degrees). rise: how high the fist is then. heave: how much of
# the lift this size gets (a giant is not lifted, it is dragged). depth: studs of blade in the body at the blow (half a
# stud more once he has leaned on it). flat: how far over backwards the slam lays it
SIZES = {
    "person": dict(up=26, rise=0.15, heave=1.0, depth=2.7, flat=30, topple=78, sink=0.4),
    "big": dict(up=36, rise=0.3, heave=0.6, depth=2.4, flat=26, topple=78, sink=0.4),
    "giant": dict(up=50, rise=0.45, heave=0.2, depth=2.8, flat=0, topple=44, sink=-0.6),
}
# the lens: (from, look) over the sword shoulder, at the blow, and drawn back for the end
LENS = {
    "person": dict(open=((13.0, 1.8, 3.0), (-0.3, 0.3, -2.4)), hit=((10.0, -0.7, -0.2), (0, -0.6, -4.8)),
                   high=((12.0, -1.3, 0.2), (0, 0.6, -4.8)), end=((14.5, 0.8, -1.8), (0, -0.1, -4.2))),
    "big": dict(open=((14.0, 1.6, 3.0), (-0.3, -0.1, -2.8)), hit=((10.8, -0.8, -0.2), (0, -0.2, -5.4)),
                high=((14.0, -1.3, 0.5), (0, 1.0, -5.4)), end=((15.0, 0.9, -1.8), (0, 0.1, -4.8))),
    "giant": dict(open=((17.0, -0.6, 3.5), (-0.3, 1.8, -3.8)), hit=((17.0, -1.4, 1.5), (0, 2.6, -6.2)),
                  high=((18.0, -1.6, 1.5), (0, 3.0, -6.2)), end=((20.0, -0.6, -0.5), (0, 2.4, -5.8))),
}
DASH = dict(right_foot=(0.95, 0.4, 0.55, -20), left_foot=(-0.8, -0.7, 0.75, 0))


class Grip(Cut):
    """A Cut whose right fist is drawn in until the left one reaches the handle wherever both are meant to be on it."""

    def sample(self, frame, resolved=True):
        pose = super().sample(frame, resolved)
        g = pose["grip"] if resolved else 0
        if g > 0:
            torso = R.motion(pose["hips"])
            loc = torso.inv() * pose["right"]
            other = sub(SL, mul(loc.z, pose["grip_at"]))
            p = loc.p
            for _ in range(16):
                p = ball(ball(p, SR, 2.02), other, 2.2)
            if abs(p[0]) < 1.1 and -1.1 < p[1] < 1.1 and p[2] > -0.75:
                p = (p[0], p[1], -0.75)
            pose["right"] = torso * loc.at(add(mul(loc.p, 1 - g), mul(p, g)))
        return pose


def feet(c, frame, right, left, ease=None):
    c.key(frame, ease, right_foot=right, left_foot=left)


def toward(row, fist):
    """The arm fields that put the right fist at `fist` (root space) with the body of this row."""
    turn = R.rx(-radians(row["lean"])) * R.rz(radians(row.get("side", 0))) * R.ry(radians(row["yaw"]))
    hips = (row["x"], row["y"], row["z"], *(degrees(a) for a in R.to_euler(turn)))
    v = sub(fist, R.motion(hips).point((1.5, B.SHOULDER, 0)))
    far = length(v)
    az = degrees(atan2(-v[0], -v[2]))
    return dict(row, arm=(az - row["yaw"] + 180) % 360 - 180, lift=degrees(asin(max(-1, min(1, v[1] / far)))),
                slide=far - B.REACH, inn=0)


def fist_of(row):
    """Where the right fist of a row is."""
    turn = R.rx(-radians(row["lean"])) * R.rz(radians(row.get("side", 0))) * R.ry(radians(row["yaw"]))
    hips = (row["x"], row["y"], row["z"], *(degrees(a) for a in R.to_euler(turn)))
    a, e = radians(row["yaw"] + row["arm"]), radians(row["lift"])
    way = (-sin(a) * cos(e), sin(e), -cos(a) * cos(e))
    return add(R.motion(hips).point((1.5, B.SHOULDER, 0)), mul(way, B.REACH + row["slide"]))


def drive(c, s, contact):
    """The first 'contact' frames of both versions: the skip in, the hilt laid back behind the hip, the drive."""
    up, rise = s["up"], s["rise"]
    plant = contact - 20
    rows = {
        0: {},
        7: dict(yaw=-44, lean=14, side=0, x=0.05, y=-0.45, z=-0.1, arm=-40, lift=-10, blade=-146, tilt=20, slide=0.2, inn=0),
        plant: dict(yaw=-66, lean=12, x=0.15, y=-1.05, z=0.3, arm=-80, lift=-24, blade=-160, tilt=-2, slide=0.3),
        # coiled: the hilt behind the rear hip, the point low and behind, still creeping back
        contact - 10: dict(yaw=-78, lean=9, x=0.22, y=-1.16, z=0.6, arm=-94, lift=-27, blade=-170, tilt=-6, slide=0.25),
        contact - 4: dict(yaw=-83, lean=8, x=0.26, y=-1.22, z=0.75, arm=-99, lift=-27, blade=-176, tilt=-7, slide=0.25),
        contact - 2: dict(yaw=-30, lean=20, x=0.08, y=-1.2, z=-0.7, arm=-40, lift=-14, blade=-62, tilt=up * 0.5, slide=0.45),
        # one line from the shoulder through the fist to the point
        contact: dict(yaw=26, lean=31, x=-0.05, y=-1.14 + rise, z=-1.6, arm=-16, lift=up * 0.8 - 4, blade=8, tilt=up, slide=0.62, inn=6),
    }
    # the skip: both boots off the floor while the game carries him to the mark, the stamp at the end of it
    feet(c, 0, STANCE["right_foot"], STANCE["left_foot"])
    feet(c, 7, DASH["right_foot"], DASH["left_foot"], "out")
    feet(c, c.beats["meet"] - 1, (1.0, 0.8, 0.3, -35), (-0.8, -1.3, 0.5, 0))
    feet(c, plant, (1.05, 1.1, 0, -55), (-0.85, -1.15, 0, -10), "in")
    feet(c, contact - 4, (1.05, 1.1, 0, -55), (-0.85, -1.15, 0, -10))
    # the front boot steps through with the drive, the rear leg straight behind it
    feet(c, contact - 2, (1.05, 1.0, 0, -50), (-0.8, -2.2, 0.6, 0), "out")
    feet(c, contact, (1.1, 0.75, 0, -48), (-0.75, -2.75, 0, 6), "in")
    c.hands(plant - 6, False)
    c.hands(contact, True, at=0.8, over=4)
    c.event(2, "dash")
    c.event(plant, "plant")
    c.event(contact, "step")
    c.event(contact, "contact")
    return rows


def held_front(c, frame):
    feet(c, frame, (1.1, 0.75, 0, -48), (-0.75, -2.75, 0, 6))


def pressed(s, contact):
    """The weight put on the blade: half a stud further in, the hips down."""
    up, rise = s["up"], s["rise"]
    base = dict(side=0, arm=-16, lift=up * 0.8 - 4, blade=8, tilt=up, slide=0.62, inn=6)
    return {
        contact + 4: dict(base, yaw=28, lean=30, x=-0.05, y=-1.12 + rise, z=-1.55),
        contact + 10: dict(base, yaw=34, lean=39, x=-0.12, y=-1.42 + rise, z=-2.05, arm=-22, lift=up * 0.8 - 10, tilt=up - 3),
        contact + 17: dict(base, yaw=36, lean=42, x=-0.14, y=-1.5 + rise, z=-2.1, arm=-24, lift=up * 0.8 - 12, tilt=up - 4),
    }


def lens(c, size, rows):
    """rows: (frame, name in LENS, cut)."""
    for f, name, cut in rows:
        at, look = LENS[size][name]
        c.lens(f, at, look, cut)


def settle(c, rows, last, back):
    """Back to the shoulder."""
    n = c.beats["length"]
    c.mark("recover", last)
    c.key(n - back, grip=c.sample(n - back)["grip"])
    c.key(n - 4, "inout", grip=1, grip_at=0.65)
    c.guard(n, "inout")
    feet(c, n - 3, STANCE["right_foot"], STANCE["left_foot"], "inout")


def breaking(size):
    s = SIZES[size]
    up, h, d = s["up"], s["heave"], s["depth"]
    c = Grip("greatsword", "break", size, "greatsword", STANCE, TIP,
             dict(meet=12, contact=38, hold=92, cut=98, free=112, length=132))
    b = c.beats
    k, out, cut = b["contact"], b["hold"], b["cut"]
    c.guard(0)
    rows = drive(c, s, k)
    rows.update(pressed(s, k))
    rows[k + 26] = dict(yaw=10, lean=32, side=0, x=0.04, y=-1.32 + s["rise"], z=-1.85, arm=0, lift=up * 0.8 - 12,
                        blade=6, tilt=up - 2, slide=0.45, inn=8)
    # he walks up the blade, the hilt stays where it is and ends beside his hip, and the boot goes on to its chest
    fist = fist_of(rows[k + 26])
    rows[k + 40] = toward(dict(yaw=-14, lean=6, side=0, x=0.1, y=-0.9, z=-3.3, blade=6, tilt=up), fist)
    rows[out - 2] = toward(dict(yaw=-22, lean=-12, side=0, x=0.15, y=-0.55, z=-4.3, blade=6, tilt=up + 3), add(fist, (0, 0.1, 0.1)))
    rows[out] = toward(dict(yaw=-24, lean=-14, side=0, x=0.15, y=-0.55, z=-4.25, blade=6, tilt=up + 3), add(fist, (0, 0.1, 0.3)))
    rows.update({
        # rip: kicked off it, the whole body unwinds and the blade sweeps all the way round to low behind
        out + 3: dict(yaw=-30, lean=8, side=0, x=0.2, y=-0.95, z=-2.6, arm=-55, lift=2, blade=-50, tilt=up * 0.4, slide=0.55, inn=0),
        cut: dict(yaw=-88, lean=18, x=0.22, y=-1.2, z=-1.3, arm=-58, lift=-18, blade=-124, tilt=4, slide=0.7),
        cut + 5: dict(yaw=-100, lean=20, x=0.24, y=-1.3, z=-1.0, arm=-72, lift=-24, blade=-168, tilt=-7, slide=0.7),
        b["free"]: dict(yaw=-90, lean=12, x=0.2, y=-1.05, z=-0.7, arm=-70, lift=-22, blade=-164, tilt=-5, slide=0.6),
    })
    c.sweep(rows, edges={k: (0, -1, 0), k + 17: (0, -1, 0), k + 26: (1, 0.1, 0), out: (1, 0.1, 0)}, blows=(k,))
    held_front(c, k + 26)
    feet(c, k + 34, (1.0, 0.7, 0, -48), (-0.8, -2.9, 0.7, 0), "out")
    feet(c, k + 40, (0.9, -0.8, 0.7, -20), (-0.85, -3.5, 0, 25), "in")
    feet(c, out - 4, (0.75, -6.0, 2.0, 0), (-0.95, -3.6, 0, 30), "out")
    feet(c, out, (0.65, -6.75, 2.1, 0), (-0.95, -3.6, 0, 30), "out")
    feet(c, out + 3, (1.0, -4.2, 1.0, -20), (-0.9, -2.0, 0.6, 20), "out")
    feet(c, cut + 2, (1.15, 0.4, 0, -60), (-0.95, -2.5, 0, 10), "in")
    feet(c, b["free"], (1.15, 0.4, 0, -60), (-0.95, -2.5, 0, 10))
    c.hands(k + 34, False, over=6)
    settle(c, rows, b["free"], 12)

    c.depth = [(k, d), (k + 10, d + 0.55), (k + 26, d + 0.7), (k + 40, d + 0.6), (out, d + 0.3)]
    c.held(k, lean=0)
    c.held(k + 3, lean=-8 * h, head=-22, chest=-8)
    # it folds over the blade: the head goes down, then is thrown up
    c.held(k + 11, lean=13 * h, head=-34, chest=-18)
    c.held(k + 17, lean=15 * h, head=-30, chest=-16)
    c.held(k + 23, lean=8 * h, head=34, chest=16)
    c.held(k + 30, lean=4 * h, roll=8 * h, yaw=7 * h, head=18, chest=8)
    c.held(k + 40, lean=8 * h, roll=3 * h, head=-20, chest=-10)
    c.held(out - 4, lean=-12 * h, head=26, chest=14)
    c.held(out, lean=-15 * h, head=30, chest=14)
    # the boot throws it upright, two heavy steps back, and it drops to where it stays
    c.freed(out + 5, at=(0.2, 1.3 * h, 1.4), lean=-20 * h, roll=8 * h, head=34, chest=18)
    c.freed(cut + 6, at=(0.5, 0.1, 2.4), lean=-4 * h, roll=-10 * h, yaw=10 * h, head=-30, chest=-18, home=1)
    c.freed(cut + 11, at=(0.3, 1.0 * h, 3.2), lean=-18 * h, roll=2 * h, head=18, chest=10, home=1)
    c.freed(cut + 17, at=(-0.5, 0.1, 4.1), lean=-6 * h, roll=11 * h, yaw=-9 * h, head=-28, chest=-14, home=1)
    c.freed(cut + 25, at=(-0.2, 0.4 * h, 4.3), lean=-12 * h, roll=-5 * h, head=12, chest=4, home=1)
    c.freed(b["length"], at=(0, 0, 4.0), lean=8, head=-24, chest=-12, home=1)
    lens(c, size, ((0, "open", False), (k - 8, "open", False), (k, "hit", True), (out - 8, "hit", False),
                   (cut + 4, "end", False), (b["length"], "end", False)))
    for f, what in ((k + 9, "sink"), (k + 24, "twist"), (out, "rip"), (cut + 6, "stagger"), (cut + 17, "stagger")):
        c.event(f, what)
    return c


def killing(size):
    s = SIZES[size]
    up, h, d, flat = s["up"], s["heave"], s["depth"], s["flat"]
    giant = size == "giant"
    c = Grip("greatsword", "kill", size, "greatsword", STANCE, TIP,
             dict(meet=12, contact=40, hold=132, cut=139, free=150, length=178))
    b = c.beats
    k, out, cut = b["contact"], b["hold"], b["cut"]
    c.guard(0)
    rows = drive(c, s, k)
    rows.update(pressed(s, k))
    high = dict(yaw=10, lean=-18, side=0, x=0, y=-0.2, z=-1.0, arm=0, lift=22 + 46 * h + up * 0.3, blade=2,
                tilt=up + 8 + 24 * h, slide=0.65, inn=24)
    # the slam: flat on the floor under a crouch (a giant is only dragged down to its knees)
    low = dict(yaw=2, lean=34, side=0, x=0.05, y=-1.3 if not giant else -1.1, z=-1.8, arm=-4,
               lift=40 if not giant else 22, blade=4, tilt=-15 if not giant else up - 10, slide=0.45, inn=12)
    rows.update({
        k + 26: dict(yaw=12, lean=34, side=0, x=0.05, y=-1.4 + s["rise"], z=-1.75, arm=0, lift=up * 0.8 - 14, blade=4,
                     tilt=up - 3, slide=0.45, inn=8),
        # he sinks under it, the hilt at his hip
        k + 40: dict(yaw=-12, lean=36, side=0, x=0.1, y=-1.7 + s["rise"], z=-1.3, arm=8, lift=-34 + up * 0.4, blade=-4,
                     tilt=up - 8, slide=0.45, inn=8),
        # and heaves: arms over the head by f112, held there, the boss hanging off the blade
        112: high,
        118: dict(high, lean=-22, y=-0.15, tilt=high["tilt"] + 4),
        # down in five frames
        123: low,
        126: dict(low, lean=29, y=low["y"] + 0.18),
        out: dict(low, lean=39, y=low["y"] - 0.1, z=-1.9),
        # torn out: one arc straight up and back over the shoulder, the point passing high behind him
        out + 3: dict(yaw=-18, lean=6, side=0, x=0.05, y=-0.8, z=-1.0, arm=-20, lift=24, blade=-4, tilt=30, slide=0.6, inn=14),
        cut: dict(yaw=-36, lean=-16, side=0, x=0.1, y=-0.4, z=-0.3, arm=-16, lift=72, blade=-24, tilt=110, slide=0.55, inn=26),
        # and stands tall over it with the sword on the shoulder
        b["free"]: dict(yaw=-20, lean=-3, side=0, x=0.05, y=-0.1, z=0.0, arm=-46, lift=-8, blade=-170, tilt=38, slide=0.3, inn=0),
        b["length"] - 14: dict(yaw=-24, lean=-4, side=0, x=0.05, y=-0.16, z=0.0, arm=-48, lift=-10, blade=-172, tilt=34, slide=0.3, inn=0),
    })
    c.sweep(rows, edges={k: (0, -1, 0), k + 17: (0, -1, 0), k + 26: (1, 0.1, 0), out: (1, 0.1, 0)}, blows=(k,))
    held_front(c, k + 40)
    feet(c, 104, (1.15, 0.6, 0, -45), (-0.8, -2.0, 0, 6), "inout")
    feet(c, 118, (1.15, 0.6, 0, -45), (-0.8, -2.0, 0, 6))
    feet(c, 120, (1.2, 0.8, 0.3, -50), (-0.9, -2.5, 0.9, 0), "out")
    feet(c, 123, (1.25, 0.8, 0, -55), (-0.95, -2.9, 0, 10), "in")
    feet(c, out, (1.25, 0.8, 0, -55), (-0.95, -2.9, 0, 10))
    feet(c, out + 3, (1.15, 0.7, 0, -45), (-0.8, -2.4, 0.7, 0), "out")
    feet(c, cut + 3, (1.0, 0.7, 0, -35), (-0.8, -1.0, 0, 6), "in")
    feet(c, b["length"] - 14, (1.0, 0.7, 0, -35), (-0.8, -1.0, 0, 6))
    c.hands(cut - 4, False, over=5)
    settle(c, rows, b["length"] - 14, 14)

    c.depth = [(k, d), (k + 10, d + 0.55), (k + 40, d + 0.7), (118, d + 0.4), (123, d + 1.0), (out, d + 1.0)]
    c.held(k, lean=0)
    c.held(k + 3, lean=-8 * h, head=-22, chest=-8)
    c.held(k + 11, lean=13 * h, head=-34, chest=-18)
    c.held(k + 17, lean=15 * h, head=-30, chest=-16)
    c.held(k + 23, lean=6 * h, head=34, chest=16)
    c.held(k + 40, lean=14 * h, roll=6 * h, head=-22, chest=-8)
    # hauled off its knees it arches back over the blade, then comes down flat and bounces once
    c.held(104, lean=-22 * h, head=34, chest=16)
    c.held(112, lean=-28 * h, head=38, chest=18)
    c.held(118, lean=-30 * h, roll=-5 * h, head=40, chest=18)
    c.held(123, lean=-flat, head=24, chest=12)
    c.held(125, lean=-flat + 10, head=-26, chest=-12)
    c.held(127, lean=-flat - 2, head=10, chest=4)
    c.held(out, lean=-flat, head=-6)
    # dragged up after the blade, gets as far as its knees, and goes over on to its back for good
    topple, sink = s["topple"], s["sink"]
    c.freed(out + 5, at=(0, 1.0, 0), lean=-flat * 0.4, head=26, chest=16, home=0.3)
    c.freed(150, at=(0, 0, 0.4), lean=8, head=-30, chest=-18, home=1)
    c.freed(156, at=(0, 0, 0.6), lean=-6, roll=6 * h, head=14, chest=6, home=1)
    # and goes over on to its back and stays there
    c.freed(169, at=(0, sink + 1.2, 1.4), lean=-topple, roll=8, head=-30, chest=-12, home=1)
    c.freed(172, at=(0, sink + 1.65, 1.4), lean=8 - topple, roll=8, head=14, home=1)
    c.freed(b["length"], at=(0, sink + 1.2, 1.4), lean=-topple, roll=8, head=-20, chest=-8, home=1)
    lens(c, size, ((0, "open", False), (k - 8, "open", False), (k, "hit", True), (k + 36, "hit", False),
                   (108, "high", False), (118, "high", False), (124, "hit", False), (out - 2, "hit", False),
                   (cut + 8, "end", False), (b["length"], "end", False)))
    for f, what in ((k + 9, "sink"), (k + 24, "twist"), (96, "haul"), (123, "slam"), (out, "rip"), (168, "fall")):
        c.event(f, what)
    c.events.sort()
    return c


VERSIONS = {"break": breaking, "kill": killing}
