"""Undra's umbrella against a boss that is down (docs/combat/FINISH_GUIDE.md), loaded through finish_kits/umbrella.py.

    break ("Closing Rain"): the parasol opens in its face and spins, she coils unseen behind it, it snaps shut and the
    ferrule is already through. She turns it in the wound, levers, draws it and opens it again: the burst throws the boss
    off and carries her back under the canopy.
    kill ("Falling Rain"): the same deception with her back fully turned, the lunge, the boss levered up, then she opens
    the umbrella overhead and floats up with it, shuts it over the boss's head, falls point first like a drop, opens it
    while it is in, and drifts down with it on her shoulder while everything comes apart behind.

Events "um_open", "um_burst" and "um_shut" open and shut the canopy in the game (client/FinisherFx).
Seen from the attacker's root (-z ahead, x his right, floor at y -3). yaw and blade: 0 ahead, 90 left."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import rigmath as R
from clip6 import fist
from heavy6 import Heavy
from pair6 import Cut
from rigmath import sub

# fist to ferrule, as night_umbrella.py
TIP = 4.9
# up: how far the point climbs at contact (degrees). lift: how high she floats. heave: how much of a boss can be levered
SIZES = {
    "person": dict(up=10, lift=4.8, heave=1.0, back=0.0),
    "big": dict(up=24, lift=5.6, heave=0.7, back=1.5),
    "giant": dict(up=38, lift=6.4, heave=0.35, back=8.0),
}
EDGE = (0.0, -1.0, 0.0)


def _stance():
    """The stance of night_umbrella*.py. Without one: the reference's rest (motion/umbrella.md, 4:50.1), the umbrella on the
    right shoulder, side on, right foot leading."""
    try:
        from night_umbrella import STANCE
        return STANCE, "night_umbrella"
    except ImportError:
        pass
    row = dict(yaw=34, lean=3, side=0, x=0.0, y=-0.22, z=0.05, arm=-52, lift=-34, blade=-158, tilt=42, slide=0.0, inn=0)
    c = Heavy("rest", "umbrella", 2)
    c.sweep({0: row, 1: row}, {0: EDGE, 1: EDGE})
    pose = c.sample(0, resolved=False)
    return {"hips": pose["hips"], "right": pose["right"], "head": (0, 0, 0),
            "left": fist("left", (-0.35, -0.9, -0.25), (0.0, -0.3, -1.0)),
            "right_foot": (0.6, -0.55, 0, -8), "left_foot": (-0.65, 0.6, 0, 52), "grip": 0, "grip_at": 0.9}, "own"


STANCE, STANCE_FROM = _stance()


def feet(c, frame, right, left, ease=None):
    c.key(frame, ease, right_foot=right, left_foot=left)


def line(yaw, lift=0, slide=0.55):
    """The free arm straight back, one line with the umbrella: the measured picture of her lunges."""
    return dict(larm=180 - yaw, llift=lift, lslide=slide, lblade=180, ltilt=lift)


def wide(yaw, world, lift, slide=0.3):
    return dict(larm=world - yaw, llift=lift, lslide=slide, lblade=world, ltilt=lift)


def aim(yaw, lift, blade, tilt, slide=0.5, world=0.0, **more):
    """A row whose right arm points to `world`, wherever the chest looks."""
    return dict(yaw=yaw, arm=world - yaw, lift=lift, blade=blade, tilt=tilt, slide=slide, inn=0, **more)


def whirl(c, start, end, turns, settle=4):
    """The canopy goes round on its own shaft while the arm holds it: the weapon rolls in the fist."""
    frames = [(f, c.sample(f, resolved=False)["right"]) for f in range(start, end + settle + 1)]
    total = 360.0 * turns
    for f, cf in frames:
        x = min(1.0, (f - start) / max(1, end - start))
        angle = total * (x * (2 - x) * 0.35 + x * 0.65)
        c.key(f, "linear", right=cf * R.rz(angle * 3.141592653589793 / 180))


def camera(c, *mid):
    b = c.beats
    c.lens(0, (11.5, -0.7, 2.8), (0, 0.0, -4.2))
    c.lens(b["contact"] - 9, (10.6, -1.0, 2.0), (0, 0.0, -4.6))
    c.lens(b["contact"] - 1, (10.0, -1.3, 0.6), (0, -0.3, -5.0))
    c.lens(b["contact"], (8.4, -1.6, -1.6), (0, -0.2, -5.6), cut=True)
    for f, at, look in mid:
        c.lens(f, at, look)


def opening(c, s, contact, turned):
    """0 to contact, the same idea in both versions. turned: how far the chest winds away behind the open canopy."""
    up = s["up"]
    bloom, coil, furl = 10, contact - 12, contact - 8
    rows = {
        0: {},
        5: aim(-6, -20, -40, 30, 0.2, lean=12, y=-0.5, z=-0.05, x=0.0, side=0, **wide(-6, 120, -30)),
        # the parasol opens in its face, held out at full reach
        bloom: aim(12, 2, 0, up * 0.5 + 4, 0.65, lean=10, y=-0.5, z=-0.5, **line(12, -12)),
        bloom + 5: aim(2, 4, 0, up * 0.5 + 6, 0.7, lean=14, y=-0.85, z=-0.55, **wide(2, 140, -20)),
        # behind it she sinks and winds up unseen
        coil: aim(turned, -6, 0, up * 0.5 + 6, 0.55, lean=20, y=-1.3, z=0.05, **wide(turned, 60, -26)),
        furl: aim(turned - 6, -10, 0, up * 0.7, 0.3, lean=18, y=-1.38, z=0.3, **wide(turned - 6, 40, -20)),
        # shut: the hilt snaps back to the hip
        contact - 4: aim(turned - 10, -22, -2, up, -0.2, -30, lean=10, y=-1.3, z=0.75, **wide(turned, 25, -5)),
        contact - 2: aim(10, -10, 0, up, 0.35, lean=16, y=-1.2, z=-0.4, **wide(10, 110, -12)),
        # the longest lunge: one flat line from the free hand to the ferrule
        contact: aim(64, up * 0.7, 0, up, 0.7, lean=16, y=-1.22, z=-1.75, **line(64, -up * 0.5)),
    }
    feet(c, 0, STANCE["right_foot"], STANCE["left_foot"])
    feet(c, 6, (0.75, -0.6, 0.7, -10), (-0.8, 0.5, 0.55, 40), "out")
    feet(c, c.beats["meet"] - 1, (0.7, -1.2, 0.35, -8), (-0.85, 0.6, 0.25, 50))
    feet(c, c.beats["meet"] + 3, (0.8, -1.25, 0, -10), (-0.9, 0.7, 0, 55), "in")
    feet(c, contact - 5, (0.8, -1.2, 0, -10), (-0.9, 0.8, 0, 55))
    feet(c, contact - 2, (0.7, -2.0, 0.6, 0), (-0.85, 1.0, 0, 70), "out")
    feet(c, contact, (0.65, -2.85, 0, 0), (-0.85, 1.15, 0, 78), "in")
    c.shut(0)
    c.open(bloom)
    c.shut(furl)
    c.event(2, "dash")
    c.event(bloom, "um_open")
    c.event(furl, "um_shut")
    c.event(contact, "step")
    c.event(contact, "contact")
    return rows, bloom, furl


def lunge_feet(c, frame):
    feet(c, frame, (0.65, -2.85, 0, 0), (-0.85, 1.15, 0, 78))


def settle(c, last):
    n = c.beats["length"]
    c.mark("recover", last)
    c.guard(n, "inout")
    feet(c, n - 3, STANCE["right_foot"], STANCE["left_foot"], "inout")


def stuck(c, s, k):
    """Contact to the first twist, the same in both: the weight goes in behind it, never still."""
    up = s["up"]
    return {
        k + 7: aim(70, up * 0.7 - 2, 0, up, 0.7, lean=21, y=-1.3, z=-1.95, **line(70, -up * 0.5 - 4)),
        k + 18: aim(76, up * 0.7 - 7, 1, up - 3, 0.7, lean=28, y=-1.36, z=-2.2, **line(76, 14)),
        # the wind before the twist: the free hand comes over
        k + 23: aim(78, up * 0.7 - 8, 1, up - 3, 0.66, lean=29, y=-1.38, z=-2.2, **wide(78, 120, 40)),
        k + 30: aim(34, up * 0.7 - 6, -2, up - 2, 0.55, lean=26, y=-1.44, z=-1.9, **wide(34, 70, -30)),
    }


def breaking(size):
    s = SIZES[size]
    up, h = s["up"], s["heave"]
    c = Cut("umbrella", "break", size, "umbrella", STANCE, TIP,
            dict(meet=12, contact=38, hold=92, cut=99, free=130, length=150))
    b = c.beats
    k, out, cut = b["contact"], b["hold"], b["cut"]
    c.guard(0)
    rows, bloom, furl = opening(c, s, k, -52)
    rows.update(stuck(c, s, k))
    rows.update({
        # lever: up out of the lunge, the shoulder under the shaft
        out - 10: aim(10, up * 0.5 - 14, 0, up - 6, 0.4, lean=22, y=-1.4, z=-1.5, **wide(10, 100, -20)),
        out - 3: aim(-6, up * 0.5 + 8, 0, up + 12 * h, 0.55, lean=-4, y=-0.55, z=-1.55, **wide(-6, 120, -34)),
        out: aim(-14, up * 0.5 + 10, 0, up + 13 * h, 0.45, lean=-8, y=-0.5, z=-1.2, **wide(-14, 120, -34)),
        # drawn out along itself, coiled at the hip
        out + 3: aim(-58, -12, 0, up * 0.6, -0.15, -20, lean=8, y=-1.0, z=-0.2, **wide(-58, 30, -5)),
        cut - 2: aim(-40, -6, 0, up * 0.6, 0.1, lean=10, y=-1.05, z=-0.25, **wide(-40, 100, -10)),
        # and opened against the wound: both arms thrown into it
        cut: aim(30, up * 0.6, 0, up * 0.8, 0.35, lean=8, y=-1.0, z=0.3, **line(30, -6)),
        cut + 3: aim(36, up * 0.6 + 8, 0, up + 4, 0.45, lean=-6, y=-0.55, z=0.55, **line(36, -10)),
        # the burst carries her: she rides back under the canopy, weightless
        cut + 9: aim(12, 48, 0, 68, 0.55, lean=-12, y=0.7, z=1.0, **wide(12, 100, -5, 0.5)),
        cut + 16: aim(-4, 66, -160, 86, 0.55, lean=-4, y=0.55, z=1.15, **wide(-4, 95, -12, 0.5)),
        cut + 22: aim(-20, -16, -168, 62, 0.1, -55, lean=12, y=-1.05, z=0.6, **wide(-20, 80, -30)),
        # lands and holds, the open parasol on her shoulder, looking back over the free one
        b["free"]: aim(48, -34, -158, 40, 0.0, -20, lean=0, y=-0.3, z=0.35, **wide(48, 110, -48)),
    })
    c.sweep(rows, edges={0: EDGE, k: EDGE})
    lunge_feet(c, k + 22)
    feet(c, k + 30, (0.7, -2.5, 0, 0), (-0.9, 1.0, 0, 60), "inout")
    feet(c, out - 8, (0.75, -2.3, 0, -5), (-0.9, 0.9, 0, 55), "inout")
    feet(c, out, (0.75, -2.3, 0, -5), (-0.9, 0.9, 0, 55))
    feet(c, cut - 2, (0.85, -1.6, 0, -15), (-1.0, 1.0, 0, 55), "inout")
    feet(c, cut + 2, (0.85, -1.6, 0, -15), (-1.0, 1.0, 0, 55))
    # off the floor: one knee raised, the other leg trailing
    feet(c, cut + 9, (0.6, -0.5, 1.7, 0), (-0.7, 1.0, 1.0, 35), "out")
    feet(c, cut + 16, (0.6, -0.3, 1.5, 0), (-0.7, 1.1, 0.9, 35))
    feet(c, cut + 22, (0.75, -0.55, 0, -8), (-0.85, 1.3, 0, 60), "in")
    feet(c, b["free"], (0.7, -0.6, 0, -8), (-0.75, 0.9, 0, 55), "inout")
    c.hands(k, False)
    c.open(cut)
    c.shut(b["free"] + 8)
    whirl(c, bloom, furl - 2, 3)
    whirl(c, k + 23, k + 31, 1)
    whirl(c, cut, b["free"], 4)
    settle(c, b["free"])

    c.depth = [(k, 1.2), (k + 7, 1.4), (k + 20, 1.9), (k + 34, 1.9), (out - 3, 1.5), (out, 1.4)]
    c.held(k, lean=0)
    c.held(k + 3, lean=9, head=-18, chest=10)
    c.held(k + 9, lean=7, head=-8, chest=7)
    c.held(k + 20, lean=-2, head=18, chest=10)
    c.held(k + 27, lean=2, roll=-3, head=20, chest=8)
    # the twist wrings it
    c.held(k + 33, lean=6, roll=11 * h, yaw=13 * h, head=-22, chest=-10)
    c.held(k + 39, lean=8, roll=5 * h, yaw=5 * h, head=-6, chest=6)
    c.held(out - 3, lean=-14 * h, head=26, chest=14)
    c.held(out, lean=-15 * h, head=28, chest=14)
    # sags after the draw, then the opening canopy throws it back off its knees
    c.freed(cut - 1, at=(0, 0.3 * h, 0.2), lean=12 * h, head=-18, chest=-8)
    c.freed(cut + 6, at=(0, 1.1 * h, 2.6 * h), lean=-34 * h, roll=6 * h, head=32, chest=20, home=0.6)
    c.freed(cut + 15, at=(0, 0, 3.6 * h), lean=-12 * h, roll=-8 * h, head=-26, chest=-14, home=1)
    c.freed(cut + 27, at=(0, 0.2, 3.9 * h), lean=10 * h, roll=6 * h, head=14, chest=8, home=1)
    c.freed(b["length"], at=(0, 0, 2.2 * h), lean=-10 * h, head=-10, home=1)
    camera(c, (k + 32, (7.4, -1.6, -2.6), (0, -0.1, -5.6)), (out - 3, (7.8, -2.0, -2.0), (0, 0.6, -5.4)),
           (cut - 3, (10.0, -0.2, 3.6), (0, 0.3, -4.2)), (cut + 6, (10.6, -0.4, 3.8), (0, 1.2, -3.8)),
           (cut + 16, (12.0, -0.4, 2.6), (0, 1.5, -3.2)),
           (b["length"], (11.0, -0.4, 3.0), (0, -0.2, -3.6)))
    for f, what in ((k + 18, "sink"), (k + 28, "twist"), (out - 8, "haul"), (out, "rip"), (cut, "um_burst"),
                    (cut + 20, "stagger"), (b["free"] + 8, "um_shut")):
        c.event(f, what)
    c.events.sort()
    return c


def _killing(size, shift):
    s = SIZES[size]
    up, h, lift = s["up"], s["heave"], s["lift"]
    c = Cut("umbrella", "kill", size, "umbrella", STANCE, TIP,
            dict(meet=12, contact=40, hold=92, cut=142, free=172, length=190))
    b = c.beats
    k, out, cut = b["contact"], b["hold"], b["cut"]
    c.guard(0)
    # her back is turned to it behind the canopy
    rows, bloom, furl = opening(c, s, k, -118)
    rows.update(stuck(c, s, k))
    sy, sz = shift
    rows.update({
        # down under it, both on the hilt, and up
        k + 37: aim(-4, up * 0.5 - 24, 0, up - 9, 0.4, lean=28, y=-1.5, z=-1.55, **wide(-4, 10, -30)),
        out - 6: aim(8, up * 0.5 + 14, 0, up + 20 * h, 0.6, lean=-8, y=-0.45, z=-1.5, **wide(8, 20, 20)),
        out: aim(4, up * 0.5 + 18, 0, up + 22 * h, 0.55, lean=-12, y=-0.35, z=-1.2, **wide(4, 30, 20)),
        # flicked out and straight up over her head
        out + 3: aim(-18, 58, 0, 66, 0.6, lean=-8, y=-0.45, z=-0.7, **wide(-18, 100, -20)),
        out + 6: aim(-12, 82, -90, 89, 0.65, lean=2, y=-0.6, z=-0.7, **wide(-12, 90, -34)),
        # it opens and takes her up
        out + 14: aim(0, 84, -130, 88, 0.7, lean=4, y=lift * 0.55, z=-0.9, **wide(0, 92, -12, 0.5)),
        out + 26: aim(18, 85, -160, 87, 0.7, lean=2, y=lift, z=-1.7, **wide(18, 90, -4, 0.6)),
        cut - 17: aim(34, 85, -178, 87, 0.7, lean=4, y=lift + 0.25, z=-2.6, **wide(34, 92, -8, 0.6)),
        # shut: the point turns over, both hands on it, knees to the chest
        cut - 11: aim(6, 56, -10, 30, 0.5, lean=6, y=lift + 0.35 + sy * 0.15, z=-2.7 + sz * 0.3, **wide(6, 20, 40)),
        cut - 6: aim(-22, 62, 0, -46, 0.45, lean=-12, y=lift + 0.5 + sy * 0.5, z=-2.4 + sz * 0.65, **wide(-22, 0, 50)),
        # and she falls like a drop
        cut: aim(10, -8, 0, -48, 0.55, lean=30, y=lift - 1.6 + sy, z=-3.1 + sz, **line(10, 40)),
        cut + 5: aim(14, -18, 0, -50, 0.5, lean=40, y=lift - 2.15 + sy, z=-3.2 + sz, **line(14, 52)),
        # it opens in the wound
        cut + 9: aim(10, -10, 0, -48, 0.55, lean=30, y=lift - 1.8 + sy, z=-3.0 + sz, **line(10, 46)),
        # pushes off and drifts down under it
        cut + 16: aim(-6, 72, 0, 84, 0.65, lean=-12, y=lift - 0.4, z=-1.1, **wide(-6, 100, 0, 0.6)),
        cut + 23: aim(-8, 62, -160, 82, 0.55, lean=-4, y=lift * 0.3, z=0.2, **wide(-8, 95, -15, 0.5)),
        # lands with her back half to it, the parasol on her shoulder, and does not look
        b["free"]: aim(-64, -30, 168, 40, 0.1, -10, lean=2, y=-0.55, z=0.5, **wide(-64, -20, -55)),
    })
    c.sweep(rows, edges={0: EDGE, k: EDGE})
    lunge_feet(c, k + 22)
    feet(c, k + 30, (0.7, -2.5, 0, 0), (-0.9, 1.0, 0, 60), "inout")
    feet(c, out - 10, (0.75, -2.3, 0, -5), (-0.9, 0.9, 0, 55), "inout")
    feet(c, out + 4, (0.75, -2.3, 0, -5), (-0.9, 0.9, 0, 55))
    tuck = 0.85
    feet(c, out + 14, (0.6, -1.5, lift * 0.55 + 0.6, 0), (-0.6, -0.2, lift * 0.55, 20), "out")
    feet(c, out + 26, (0.6, -2.7, lift + tuck, 0), (-0.6, -1.1, lift - 0.05, 20))
    feet(c, cut - 17, (0.6, -3.6, lift + tuck + 0.3, 0), (-0.6, -2.0, lift + 0.15, 20))
    # the legs follow the body wherever the fall was moved to
    ty, tz = lift - 1.6 + sy, -3.1 + sz
    feet(c, cut - 9, (0.65, -3.0 + sz * 0.45, lift + 1.5 + sy * 0.3, 0), (-0.65, -1.8 + sz * 0.45, lift + 1.2 + sy * 0.3, 15), "inout")
    feet(c, cut, (0.75, tz + 0.2, max(0.0, ty + 0.3), -10), (-0.75, tz + 1.1, max(0.0, ty + 0.9), 30), "in")
    feet(c, cut + 9, (0.75, tz + 0.2, max(0.0, ty), -10), (-0.75, tz + 1.1, max(0.0, ty + 0.6), 30))
    feet(c, cut + 16, (0.6, -1.2, lift - 0.2, 0), (-0.7, 0.3, lift - 0.8, 30), "out")
    feet(c, cut + 23, (0.6, -0.2, lift * 0.3 + 0.5, 0), (-0.7, 1.0, lift * 0.3, 40))
    feet(c, b["free"], (0.8, -0.3, 0, -40), (-0.85, 1.1, 0, 20), "in")
    c.hands(k, False)
    c.hands(cut - 7, True, at=0.7, over=3)
    c.hands(cut + 12, False, over=3)
    whirl(c, bloom, furl - 2, 3)
    whirl(c, k + 23, k + 31, 1)
    c.open(out + 6)
    c.shut(cut - 14)
    c.open(cut + 9)
    c.shut(b["free"] + 12)
    whirl(c, out + 6, cut - 17, 5)
    whirl(c, cut + 9, b["free"], 4)
    settle(c, b["free"])

    c.depth = [(k, 1.2), (k + 7, 1.4), (k + 20, 1.9), (k + 34, 1.9), (out - 6, 1.6), (out, 1.4)]
    c.held(k, lean=0)
    c.held(k + 3, lean=10, head=-18, chest=10)
    c.held(k + 9, lean=8, head=-8, chest=7)
    c.held(k + 20, lean=-2, head=18, chest=10)
    c.held(k + 27, lean=2, roll=-3, head=20, chest=8)
    c.held(k + 33, lean=6, roll=12 * h, yaw=14 * h, head=-22, chest=-10)
    c.held(k + 40, lean=12, head=14, chest=12)
    c.held(out - 6, lean=-22 * h, head=32, chest=16)
    c.held(out, lean=-25 * h, head=34, chest=16)
    # let go of, it topples forward to its knees and lifts its head after her
    c.freed(out + 6, at=(0, 0.5 * h, 0), lean=-8 * h, head=-20, chest=-10)
    c.freed(out + 16, at=(0, -0.2, 0.2), lean=18 * h, head=-28, chest=-16)
    c.freed(out + 34, at=(0, -0.3, 0.2), lean=10 * h, head=20, chest=8)
    c.freed(cut - 2, at=(0, -0.3, 0.2), lean=8 * h, head=34, chest=12)
    # the drop drives it down
    c.freed(cut + 2, at=(0, -0.9, 0.5), lean=-10 * h, head=-34, chest=-18)
    c.freed(cut + 7, at=(0, -0.75, 0.5), lean=-8 * h, head=-18, chest=-10)
    # the canopy opens in it: thrown up and back, and there it hangs
    c.freed(cut + 14, at=(0, 0.5 * h, 1.5 * h), lean=-30 * h, roll=8 * h, head=36, chest=20, home=0.4)
    c.freed(b["free"] - 2, at=(0, 0.3 * h, 1.6 * h), lean=-27 * h, roll=7 * h, head=30, chest=16, home=0.6)
    c.freed(b["free"] + 9, at=(0, -0.7 - 1.0 * (1 - h), 1.2 * h), lean=26, head=-28, chest=-16, home=1)
    c.freed(b["free"] + 13, at=(0, -0.45 - 1.0 * (1 - h), 1.2 * h), lean=20, head=-14, chest=-8, home=1)
    c.freed(b["length"], at=(0, -0.6 - 1.0 * (1 - h), 1.0 * h), lean=22, head=-30, chest=-16, home=1)
    high = lift * 0.55
    # a giant's shoulder stands in the way from the side: the lens goes round behind her for the float and the drop
    back = s["back"]
    camera(c, (k + 34, (7.6, -1.6, -2.6), (0, -0.1, -5.6)), (out, (8.6, -2.1, -1.2 + back * 0.3), (0, 0.6, -5.2)),
           (out + 9, (13.4, -1.5, 1.0 + back), (0, high + 1.2, -4.0)),
           (out + 24, (15.0, -1.2, 0.2 + back), (0, high + 0.5, -4.0)),
           (cut - 10, (15.0, 0.2, -1.0 + back), (0, high + 0.6, -4.6)),
           (cut + 2, (11.0, -1.0, -2.4 + back), (0, 1.4, -5.4)),
           (cut + 9, (12.4, -1.2, -0.6 + back), (0, 2.6, -4.8)),
           (cut + 17, (14.0, -0.8, 1.0 + back * 0.6), (0, high + 1.4, -3.4)),
           (b["free"], (10.4, -1.5, 3.4 + back * 0.3), (0, -0.2, -3.2)), (b["length"], (10.6, -1.3, 4.0), (0, -0.4, -3.2)))
    for f, what in ((k + 18, "sink"), (k + 28, "twist"), (out - 10, "haul"), (out, "rip"), (out + 6, "um_open"),
                    (cut - 14, "um_shut"), (cut, "slam"), (cut + 9, "um_burst"), (b["free"] + 9, "fall"),
                    (b["free"] + 12, "um_shut")):
        c.event(f, what)
    c.events.sort()
    return c


# where the point has to come down: beside the wound as the boss is let go of (y up, z towards her is positive)
DROP = {"person": (0.0, -0.2), "big": (0.4, -0.2), "giant": (0.8, -0.2)}


def killing(size):
    """Built twice: the second time her fall is moved so that the ferrule comes down where the boss was let go of."""
    first = _killing(size, (0.0, 0.0))
    b = first.beats
    base = first.point(b["contact"])
    # the haul has dragged it towards her and there it stays
    dragged = first.lock()[1][-1][1]
    want = (base[0], base[1] + DROP[size][0], base[2] + dragged[2] + DROP[size][1])
    tip = first.frames()[b["cut"]]["RW"].point((0, 0, -TIP))
    off = sub(want, tip)
    return _killing(size, (off[1], off[2]))


VERSIONS = {"break": breaking, "kill": killing}
