"""Cindren's greatsword against a boss that is down: the worked example of docs/combat/FINISH_GUIDE.md.

    break ("Anvil and Lever"): skip in, stamp, drag the hilt back, drive it through, lean on it, roll the wrists, haul the
    boss up, plant a boot and tear it out.
    kill ("Sunder"): the same drive, then the boss is heaved up and slammed back down on the blade, and the sword is torn
    out in one arc over the shoulder.

Numbers per size in SIZES. Everything is seen from the attacker's root (-z ahead, x his right, floor at y -3)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), os.path.join(os.path.dirname(HERE), "races6")]
from night_greatsword import STANCE, SCALE
from pair6 import Cut

TIP = 5.9 * SCALE
# up: how far the point climbs into the boss at contact (degrees). rise: how high the fist is then. heave: how much of
# the lift this size gets (a giant is not lifted, it is dragged)
SIZES = {
    "person": dict(up=14, rise=0.0, heave=1.0),
    "big": dict(up=22, rise=0.12, heave=0.7),
    "giant": dict(up=36, rise=0.25, heave=0.3),
}
DASH = dict(right_foot=(0.95, 0.4, 0.55, -20), left_foot=(-0.8, -0.7, 0.75, 0))


def feet(c, frame, right, left, ease=None):
    c.key(frame, ease, right_foot=right, left_foot=left)


def drive(c, s, contact):
    """The first 'contact' frames of both versions: the skip in, the stamp, the hilt drawn back, the drive."""
    up, rise = s["up"], s["rise"]
    plant, coil, go = contact - 22, contact - 7, contact - 2
    rows = {
        0: {},
        6: dict(yaw=-44, lean=14, side=0, x=0.05, y=-0.45, z=-0.1, arm=-40, lift=-14, blade=-146, tilt=14, slide=0.2, inn=0),
        plant: dict(yaw=-52, lean=13, x=0.15, y=-1.05, z=0.15, arm=-62, lift=-24, blade=-120, tilt=-6, slide=0.2),
        # the point comes round to the front while the hilt goes back past the hip: all of the weight is behind it
        coil - 7: dict(yaw=-70, lean=4, x=0.2, y=-1.0, z=0.7, arm=-92, lift=-22, blade=-24, tilt=up - 2, slide=0.0),
        coil: dict(yaw=-80, lean=1, x=0.24, y=-1.1, z=0.95, arm=-98, lift=-18, blade=-8, tilt=up + 1, slide=-0.15),
        go: dict(yaw=-34, lean=14, x=0.1, y=-1.12, z=-0.35, arm=-20, lift=-20, blade=-3, tilt=up - 1, slide=0.3),
        contact: dict(yaw=24, lean=29, x=-0.05, y=-1.12 + rise, z=-1.5, arm=-4, lift=-4 + up * 0.5, blade=0, tilt=up, slide=0.6, inn=8),
    }
    # the skip: both boots off the floor while the game carries him to the mark, the stamp at the end of it
    feet(c, 0, STANCE["right_foot"], STANCE["left_foot"])
    feet(c, 7, DASH["right_foot"], DASH["left_foot"], "out")
    feet(c, c.beats["meet"] - 1, (1.0, 0.8, 0.3, -35), (-0.8, -1.3, 0.5, 0))
    feet(c, plant, (1.05, 1.0, 0, -45), (-0.85, -1.25, 0, 4), "in")
    feet(c, go - 2, (1.05, 1.0, 0, -45), (-0.85, -1.25, 0, 4))
    # the front boot steps through with the drive
    feet(c, go + 1, (1.05, 0.9, 0, -45), (-0.8, -2.0, 0.55, 0), "out")
    feet(c, contact, (1.1, 0.85, 0, -48), (-0.75, -2.35, 0, 6), "in")
    c.hands(coil - 8, False)
    c.hands(contact - 1, True, at=0.8, over=4)
    c.event(2, "dash")
    c.event(plant, "plant")
    c.event(contact, "step")
    return rows


def held_front(c, frame):
    feet(c, frame, (1.1, 0.85, 0, -48), (-0.75, -2.35, 0, 6))


def camera(c, s, far=1.0):
    """Low and from his sword side, so the blade is seen whole from the hilt to the wound. One cut, at the blow, to a
    closer and lower place; it creeps in while the blade is held and draws back for the rip."""
    b = c.beats
    wide = (0, -0.4, -4.4)
    c.lens(0, (10.5 * far, -0.9, 2.6), wide)
    c.lens(b["contact"] - 1, (10.0 * far, -1.3, 0.6), (0, -0.5, -4.8))
    c.lens(b["contact"], (8.0 * far, -1.7, -1.4), (0, -0.2, -5.4), cut=True)
    c.lens(b["hold"] - 6, (7.2 * far, -1.6, -2.4), (0, -0.1, -5.4))
    c.lens(b["cut"] + 4, (10.6 * far, -0.8, 1.4), (0, -0.2, -4.2))
    c.lens(b["length"], (11.0 * far, -0.4, 2.8), (0, -0.4, -4.0))


def settle(c, rows, last):
    """Back to the shoulder."""
    n = c.beats["length"]
    c.mark("recover", last)
    c.key(n - 26, grip=c.sample(n - 26)["grip"])
    c.key(n - 8, "inout", grip=1, grip_at=0.65)
    c.guard(n, "inout")
    feet(c, n - 4, STANCE["right_foot"], STANCE["left_foot"], "inout")


def breaking(size):
    s = SIZES[size]
    up, h = s["up"], s["heave"]
    c = Cut("greatsword", "break", size, "greatsword", STANCE, TIP,
            dict(meet=12, contact=38, hold=92, cut=98, free=118, length=146))
    b = c.beats
    k, out, cut = b["contact"], b["hold"], b["cut"]
    c.guard(0)
    rows = drive(c, s, k)
    rows.update({
        # sink: the shoulder goes in behind it
        k + 8: dict(yaw=26, lean=30, side=0, x=-0.05, y=-1.14 + s["rise"], z=-1.55, arm=-4, lift=-4 + up * 0.5, blade=0, tilt=up, slide=0.6, inn=8),
        k + 20: dict(yaw=34, lean=37, x=-0.12, y=-1.3 + s["rise"], z=-1.9, arm=-12, lift=-9 + up * 0.5, blade=2, tilt=up - 3, slide=0.62),
        # twist: the hips wind the other way while the wrists roll the flat over
        k + 26: dict(yaw=36, lean=38, y=-1.34 + s["rise"], z=-1.92, blade=2, tilt=up - 4),
        k + 33: dict(yaw=2, lean=26, x=0.06, y=-1.2 + s["rise"], z=-1.55, arm=6, lift=-14 + up * 0.5, blade=-4, tilt=up - 2, slide=0.4),
        # haul: down into the knees, then straight up with everything, the boss on the end of it
        k + 39: dict(yaw=-6, lean=30, y=-1.5 + s["rise"], z=-1.45, arm=8, lift=-30 + up * 0.5, blade=-3, tilt=up - 7),
        out - 6: dict(yaw=8, lean=-6, x=0, y=-0.4, z=-1.8, arm=-2, lift=22 + up * 0.4, blade=1, tilt=up + 19 * h, slide=0.6),
        out - 2: dict(yaw=6, lean=-11, y=-0.3, z=-1.75, lift=28 + up * 0.4, tilt=up + 23 * h),
        out: dict(yaw=2, lean=-13, y=-0.34, z=-0.95, lift=28 + up * 0.4, tilt=up + 23 * h),
        # rip: straight back out along itself and then away low to the right, as fast as anything in the clip
        out + 3: dict(yaw=-44, lean=6, y=-0.9, z=0.1, arm=-55, lift=4 + up * 0.2, blade=-6, tilt=up + 8 * h, slide=0.2, inn=0),
        cut: dict(yaw=-62, lean=12, x=0.18, y=-0.95, z=0.1, arm=-42, lift=-14, blade=-92, tilt=2, slide=0.7),
        cut + 8: dict(yaw=-70, lean=14, y=-1.02, z=0.15, arm=-48, lift=-20, blade=-122, tilt=-10),
        b["free"]: dict(yaw=-66, lean=10, y=-0.95, z=0.15, arm=-44, lift=-19, blade=-118, tilt=-8, slide=0.6),
    })
    c.sweep(rows, edges={k: (0, -1, 0), k + 26: (0, -1, 0), k + 33: (1, 0.1, 0), out: (1, 0.1, 0)}, blows=(k,))
    held_front(c, k + 40)
    # the boot goes into it and takes the body off the blade
    feet(c, k + 48, (1.1, 0.7, 0, -48), (-0.6, -2.2, 0.9, 0), "out")
    feet(c, out, (1.15, 0.55, 0, -48), (-0.45, -3.2, 1.45, 0), "out")
    feet(c, out + 3, (1.15, 0.55, 0, -48), (-0.45, -3.55, 1.25, 0), "in")
    feet(c, cut + 3, (1.15, 0.9, 0, -50), (-0.95, -1.3, 0, 10), "in")
    feet(c, b["free"], (1.15, 0.9, 0, -50), (-0.95, -1.3, 0, 10))
    c.hands(out + 2, True)
    c.hands(cut, False, over=3)
    settle(c, rows, b["free"])

    c.depth = [(k, 1.9), (k + 8, 2.0), (k + 22, 3.0), (k + 33, 3.0), (out - 6, 2.0), (out, 1.8)]
    c.held(k, lean=0)
    c.held(k + 3, lean=10, head=-14, chest=8)
    c.held(k + 9, lean=8, head=-8, chest=6)
    c.held(k + 22, lean=-2, head=18, chest=10)
    c.held(k + 34, lean=4, roll=9 * h, yaw=8 * h, head=-22, chest=-6)
    c.held(k + 40, lean=8, roll=4 * h, head=-6, chest=8)
    c.held(out - 4, lean=-16 * h, head=-28, chest=-16)
    c.held(out, lean=-18 * h, head=-30, chest=-16)
    # torn loose: it is pulled after the blade, snaps upright, reels two heavy steps and goes over on to its back, where
    # the game's own "downed" takes it
    c.freed(out + 4, at=(0.1, -0.2, -0.9), lean=16 * h, roll=8 * h, head=24, chest=14)
    c.freed(cut + 8, at=(0.2, 0.3, 0.8 * h), lean=-16 * h, roll=-6 * h, head=-30, chest=-18, home=0.8)
    c.freed(cut + 18, at=(-0.2, 0, 1.4 * h), lean=-8 * h, roll=7 * h, head=8, chest=4, home=1)
    c.freed(cut + 28, at=(0.2, 0.15, 2.0 * h), lean=-20 * h, roll=-5 * h, head=-18, chest=-8, home=1)
    c.freed(b["length"], at=(0, 0, 1.4 * h), lean=-30 * h, head=-10, home=1)
    camera(c, s)
    for f, what in ((k + 20, "sink"), (k + 30, "twist"), (k + 46, "haul"), (out, "rip"), (cut + 26, "stagger")):
        c.event(f, what)
    return c


def killing(size):
    s = SIZES[size]
    up, h = s["up"], s["heave"]
    c = Cut("greatsword", "kill", size, "greatsword", STANCE, TIP,
            dict(meet=12, contact=40, hold=132, cut=139, free=164, length=190))
    b = c.beats
    k, out, cut = b["contact"], b["hold"], b["cut"]
    c.guard(0)
    rows = drive(c, s, k)
    rows.update({
        k + 8: dict(yaw=26, lean=30, side=0, x=-0.05, y=-1.14 + s["rise"], z=-1.55, arm=-4, lift=-4 + up * 0.5, blade=0, tilt=up, slide=0.6, inn=8),
        k + 22: dict(yaw=36, lean=38, x=-0.12, y=-1.32 + s["rise"], z=-1.9, arm=-12, lift=-10 + up * 0.5, blade=2, tilt=up - 4, slide=0.62),
        k + 34: dict(yaw=0, lean=28, x=0.08, y=-1.3 + s["rise"], z=-1.5, arm=6, lift=-16 + up * 0.5, blade=-4, tilt=up - 3, slide=0.4),
        # he sinks under it, the hilt at his hip
        k + 42: dict(yaw=-10, lean=34, y=-1.6 + s["rise"], z=-1.3, arm=8, lift=-34 + up * 0.4, blade=-5, tilt=up - 8),
        # and heaves: up on his toes, arms over the head, the boss hanging off the blade
        k + 54: dict(yaw=6, lean=-4, x=0, y=-0.35, z=-1.2, arm=0, lift=30 + up * 0.4, blade=0, tilt=up + 26 * h, slide=0.65, inn=18),
        k + 62: dict(yaw=10, lean=-16, y=-0.2, z=-1.0, lift=52 * h + 20 + up * 0.4, blade=1, tilt=up + 36 * h, inn=24),
        k + 68: dict(yaw=8, lean=-18, y=-0.25, z=-0.95, lift=54 * h + 20 + up * 0.4, tilt=up + 38 * h),
        # down: the whole body behind it, the boss hits the ground on the end of the sword
        k + 74: dict(yaw=2, lean=20, y=-0.9, z=-1.4, arm=0, lift=4, blade=0, tilt=2, inn=10),
        k + 77: dict(yaw=0, lean=42, y=-1.55, z=-1.75, arm=-2, lift=-24, blade=0, tilt=-12 + up * 0.25, slide=0.62, inn=8),
        k + 86: dict(lean=44, y=-1.6, z=-1.8, lift=-26, tilt=-13 + up * 0.25),
        # he stands up off the hilt and sets a boot on it
        out - 8: dict(yaw=-6, lean=20, y=-0.95, z=-1.35, arm=-4, lift=-18, blade=-1, tilt=-13 + up * 0.25, slide=0.55, inn=6),
        out: dict(yaw=-12, lean=24, y=-1.1, z=-1.3, lift=-20, tilt=-14 + up * 0.25),
        # torn out: one arc straight up and back over the shoulder, the point passing high behind him
        out + 3: dict(yaw=-20, lean=2, y=-0.75, z=-0.6, arm=-20, lift=30, blade=-4, tilt=36, slide=0.6, inn=14),
        cut: dict(yaw=-34, lean=-16, y=-0.4, z=-0.2, arm=-16, lift=74, blade=-24, tilt=112, slide=0.55, inn=26),
        cut + 7: dict(yaw=-46, lean=-20, y=-0.45, z=-0.1, arm=-28, lift=70, blade=-60, tilt=144, inn=20),
        # and settles on the shoulder, where he holds while it falls
        b["free"]: dict(yaw=-36, lean=-6, y=-0.55, z=0.0, arm=-44, lift=-2, blade=-134, tilt=42, slide=0.4, inn=0),
    })
    c.sweep(rows, edges={k: (0, -1, 0), k + 24: (0, -1, 0), k + 34: (1, 0.1, 0), out: (1, 0.1, 0)}, blows=(k,))
    held_front(c, k + 40)
    feet(c, k + 54, (1.1, 0.6, 0, -45), (-0.75, -2.1, 0, 6), "inout")
    feet(c, k + 68, (1.1, 0.6, 0, -45), (-0.75, -2.1, 0, 6))
    feet(c, k + 73, (1.15, 0.7, 0, -45), (-0.8, -2.6, 0.9, 0), "out")
    feet(c, k + 77, (1.15, 0.8, 0, -45), (-0.75, -2.7, 0, 6), "in")
    feet(c, out - 10, (1.15, 0.8, 0, -45), (-0.75, -2.7, 0, 6))
    feet(c, out - 2, (1.15, 0.6, 0, -45), (-0.5, -3.2, 1.0, 0), "out")
    feet(c, out + 3, (1.15, 0.6, 0, -45), (-0.5, -3.35, 0.8, 0), "in")
    feet(c, cut + 2, (1.1, 1.0, 0, -45), (-0.85, -1.2, 0, 8), "in")
    feet(c, b["free"], (1.1, 1.0, 0, -45), (-0.85, -1.2, 0, 8))
    c.hands(cut - 1, True)
    c.hands(cut + 8, False)
    settle(c, rows, b["free"])

    c.depth = [(k, 1.9), (k + 8, 2.0), (k + 22, 3.0), (k + 68, 3.1), (k + 77, 3.6), (out, 3.6)]
    c.held(k, lean=0)
    c.held(k + 3, lean=10, head=-14, chest=8)
    c.held(k + 10, lean=8, head=-8, chest=6)
    c.held(k + 22, lean=-2, head=18, chest=10)
    c.held(k + 34, lean=4, roll=10 * h, yaw=8 * h, head=-20, chest=-6)
    c.held(k + 44, lean=10, head=14, chest=12)
    # hauled off its knees: it arches back over the blade, then is brought down hard and bounces
    c.held(k + 60, lean=-24 * h, head=-34, chest=-18)
    c.held(k + 68, lean=-28 * h, roll=-5 * h, head=-38, chest=-20)
    c.held(k + 77, lean=-38 * h, head=22, chest=10)
    c.held(k + 81, lean=-32 * h, head=-26, chest=-10)
    c.held(k + 87, lean=-36 * h, head=-6)
    c.held(out, lean=-34 * h, head=-10)
    # torn open: dragged up after the blade, hangs, and goes back down for good
    c.freed(out + 4, at=(0, 0.4, -0.5), lean=-12 * h, head=20, chest=14)
    c.freed(cut + 4, at=(0, 0.6, 0), lean=-4 * h, head=-34, chest=-14)
    # nothing of it moves but the head
    c.freed(cut + 16, at=(0, 0.6, 0), lean=-5 * h, head=-22, chest=-10)
    c.freed(cut + 34, at=(0, 0.1, 0.8), lean=-46 * h - 10, head=-6)
    c.freed(cut + 39, at=(0, 0.25, 0.9), lean=-40 * h - 8, head=12)
    c.freed(b["length"], at=(0, 0, 1.0), lean=-48 * h - 10)
    camera(c, s)
    c.lens(k + 62, (9.4, -2.1, -0.6), (0, 0.8, -5.0))
    c.lens(k + 80, (8.4, -1.4, -2.0), (0, -0.7, -5.6))
    c.camera.sort(key=lambda x: x[0])
    for f, what in ((k + 20, "sink"), (k + 30, "twist"), (k + 56, "haul"), (k + 77, "slam"), (out, "rip"), (cut + 34, "fall")):
        c.event(f, what)
    c.events.sort()
    return c


VERSIONS = {"break": breaking, "kill": killing}
