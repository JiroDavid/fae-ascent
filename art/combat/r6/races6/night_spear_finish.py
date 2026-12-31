"""The spear against a boss that is down (docs/combat/FINISH_GUIDE.md, "Moon Pole" of NIGHT_FINISHERS.md).

    break: skip in while the pole wheels once over his head, coil with the hand on the neck of the shaft, lunge with the
    front hand off (the longest reach there is), take it again, butt down and lever the boss up on the end of the pole,
    carry him aside, draw the point out and turn once with the shaft flat into his flank.
    kill ("Heron Vault"): the same lunge, then he runs the boss backwards, sets the butt on the floor, goes up the pole
    and kicks the point home with both feet, lands, hauls it out and reaps across with a whole turn.

    cd art/combat/r6
    /mnt/e/tools/fae-py/bin/python3 -B finish6.py --kit spear [--check | --film DIR]

The point is TIP studs ahead of the right fist and the butt BUTT behind it, the left fist leads at negative grip_at."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import draw6 as D
import rigmath as R
from clip6 import fist
from heavy6 import way, smooth
from pair6 import Cut

TIP, BUTT = 5.5, 3.0

D.WEAPONS["spear"] = [((.24, .24, TIP - 1.4 + BUTT), (0, 0, (BUTT - (TIP - 1.4)) / 2), D.DARK),
                      ((.14, .6, 1.4), (0, 0, -(TIP - .7)), D.STEEL), ((.42, .42, .35), (0, 0, -(TIP - 1.5)), D.GOLD),
                      ((.36, .36, .4), (0, 0, BUTT - .2), D.GOLD)]

# side on, left foot leading, the shaft diagonal and the point low ahead (docs/combat/motion/spear.md). Used until
# night_spear.py says otherwise
FALLBACK = {
    "hips": (0.05, -0.45, 0.05, -6, -48, 0), "head": (0, 0, 0),
    "right": fist("right", (-0.2, -0.75, -0.35), way(6, -24), (0, -0.9, -0.4), 0.1),
    "left": fist("left", (0.6, -0.4, -0.7), way(6, -24)),
    "right_foot": (1.0, 0.8, 0, -55), "left_foot": (-0.7, -1.1, 0, -8),
    "grip": 1, "grip_at": -2.0}
try:
    from night_spear import STANCE
except ImportError:
    STANCE = FALLBACK
HOLD_AT = STANCE.get("grip_at", -2.0)

# up: how far the point climbs into the boss (degrees). rise: how high the fist is then. heave: how much of the lift this
# size gets (a giant is not lifted, it is pried)
SIZES = {
    "person": dict(up=10, rise=0.1, heave=1.0),
    "big": dict(up=22, rise=0.3, heave=0.7),
    "giant": dict(up=34, rise=0.45, heave=0.35),
}


class Pole(Cut):
    """The front hand slides along the shaft to where it can reach, as a spearman's does."""

    def pin(self, keys):
        """While the point is in, the boss goes where the point goes. keys: (frame, x, z) of the wound beside where the
        blow left it: the body is carried so that only these move it sideways and along. Call it after sweep and depth."""
        a, z = self.beats["contact"], self.beats["hold"]
        base = self.point(a)
        ks = lambda i, f: smooth([(k[0], k[i]) for k in keys], f)
        moved = {}
        for f in range(a, z + 1):
            p = self.point(f)
            moved[f] = (base[0] + ks(1, f) - p[0], base[2] + ks(2, f) - p[2])
        if os.environ.get("PIN"):
            print(self.name, [(f - a, round(v[0], 1), round(v[1], 1)) for f, v in moved.items() if f % 6 == 0])
        hips = {f: self.sample(f)["hips"] for f in range(a, z + 7)}
        for f, h in hips.items():
            w = 1 if f <= z else 1 - (f - z) / 6
            dx, dz = moved[min(f, z)]
            self.key(f, "linear", hips=(h[0] + dx * w, h[1], h[2] + dz * w, *h[3:]))
        self.made = self.baked = None
        return self

    def sample(self, frame, resolved=True):
        pose = super().sample(frame, resolved)
        if resolved and pose["grip"] > 0:
            hand = pose["right"]
            joint = R.motion(pose["hips"]).point((-1.5, 0.5, 0))

            def cost(g):
                far = R.size(R.sub(hand.point((0, 0, g)), joint))
                return 8 * (max(0, far - 1.9) + max(0, 1.05 - far)) + 0.12 * abs(g - HOLD_AT)
            pose["grip_at"] = min((-3.4 + 0.05 * i for i in range(89)), key=cost)
        return pose


def feet(c, frame, right, left, ease=None):
    c.key(frame, ease, right_foot=right, left_foot=left)


def drive(c, s):
    """To the blow: the skip with the pole wheeling overhead, the coil, the lunge."""
    up, rise, k = s["up"], s["rise"], c.beats["contact"]
    rows = {
        0: {},
        6: dict(yaw=-30, lean=10, side=0, x=0.0, y=-0.5, z=-0.1, arm=-12, lift=40, blade=-330, tilt=4, slide=0.3, inn=4),
        # one wheel over his head in one hand while he is carried in
        10: dict(yaw=-18, lean=6, y=-0.35, arm=0, lift=82, blade=-262, tilt=8, slide=0.65, inn=20),
        17: dict(yaw=4, lean=2, y=-0.3, lift=84, blade=-122, tilt=8, inn=22),
        k - 15: dict(yaw=-24, lean=6, y=-0.6, arm=-20, lift=55, blade=-14, tilt=10, inn=8),
        # coil: down and back, the shaft level at the shoulder line, everything behind the point
        k - 9: dict(yaw=-70, lean=4, x=0.2, y=-1.05, z=0.5, arm=-80, lift=-8, blade=0, tilt=up - 3, slide=0.2, inn=0),
        k - 4: dict(yaw=-76, lean=0, x=0.25, y=-1.1, z=0.65, arm=-84, lift=-6, blade=0, tilt=up - 1, slide=0.15),
        k: dict(yaw=42, lean=36, x=-0.1, y=-1.2 + rise, z=-1.8, arm=-2, lift=up + 4, blade=0, tilt=up, slide=0.7, inn=10),
    }
    feet(c, 0, STANCE["right_foot"], STANCE["left_foot"])
    feet(c, 8, (0.95, 0.5, 0.7, -30), (-0.8, -0.8, 0.9, -5), "out")
    feet(c, c.beats["meet"] + 4, (1.0, 0.8, 0.5, -45), (-0.8, -1.2, 0.6, -5))
    feet(c, k - 13, (1.05, 0.7, 0, -55), (-0.8, -1.2, 0, 0), "in")
    feet(c, k - 4, (1.05, 0.7, 0, -55), (-0.8, -1.2, 0, 0))
    # the front boot shoots out, the rear leg stays long behind him
    feet(c, k - 2, (1.05, 1.0, 0, -55), (-0.75, -2.3, 0.6, 0), "out")
    feet(c, k, (1.1, 0.2, 0, -60), (-0.7, -2.8, 0, 0), "in")
    c.key(1, grip=1, grip_at=HOLD_AT)
    c.hands(8, False, over=5)
    c.hands(k - 10, True, at=-1.9, over=6)
    # the front hand lets go and the rear arm goes out to its end
    c.hands(k - 1, False, at=-1.9, over=2)
    c.event(2, "dash")
    c.event(9, "wheel")
    c.event(k - 13, "plant")
    c.event(k, "pierce")
    c.event(k, "contact")
    return rows


def camera(c, *more):
    """From his spear side and low, far enough for the whole length of the pole. One cut at the blow."""
    b = c.beats
    c.lens(0, (13.0, -0.6, 2.2), (0, 0.2, -3.8))
    c.lens(b["contact"] - 1, (12.0, -1.2, 0.4), (0, -0.2, -4.4))
    c.lens(b["contact"], (10.4, -1.7, -1.0), (0, -0.2, -4.8), cut=True)
    for f, at, look in more:
        c.lens(f, at, look)
    c.lens(b["cut"] + 4, (12.6, -0.6, 1.4), (0, -0.2, -3.8))
    c.lens(b["length"], (13.0, -0.3, 2.6), (0, -0.4, -3.4))


def settle(c, rows, last):
    n = c.beats["length"]
    c.mark("recover", last)
    c.key(n - 26, grip=c.sample(n - 26)["grip"], grip_at=HOLD_AT)
    c.key(n - 8, "inout", grip=1, grip_at=HOLD_AT)
    c.guard(n, "inout")
    feet(c, n - 4, STANCE["right_foot"], STANCE["left_foot"], "inout")


def breaking(size):
    s = SIZES[size]
    up, h, rise = s["up"], s["heave"], s["rise"]
    c = Pole("spear", "break", size, "spear", STANCE, TIP,
            dict(meet=12, contact=38, hold=92, cut=105, free=124, length=150))
    b = c.beats
    k, out, cut = b["contact"], b["hold"], b["cut"]
    c.guard(0)
    rows = drive(c, s)
    rows.update({
        # sink: a second shove behind the rear shoulder
        k + 6: dict(yaw=46, lean=41, x=-0.14, y=-1.38 + rise, z=-2.3, arm=-2, lift=up + 3, blade=0, tilt=up, slide=0.7, inn=10),
        k + 12: dict(yaw=46, lean=41, y=-1.4 + rise, z=-2.35, lift=up + 2, tilt=up - 1),
        # both hands: he comes up to the shaft, hips under it, the rear fist down by his thigh
        k + 22: dict(yaw=-10, lean=16, side=0, x=-1.1, y=-1.55, z=-4.8, arm=36, lift=-40, blade=0, tilt=up - 2, slide=0.3, inn=16),
        k + 28: dict(yaw=-14, lean=12, y=-1.6, z=-4.7, arm=38, lift=-44, tilt=up - 3, x=-1.1),
        # lever: straight up out of the legs, leaning away, the boss goes up on the end of the pole
        k + 38: dict(yaw=-20, lean=-12, x=-1.05, y=-0.4, z=-4.5, arm=44, lift=-20 + up * 0.5, tilt=up + 22 * h, slide=0.45, inn=14),
        k + 44: dict(yaw=-22, lean=-18, y=-0.3, z=-4.4, lift=-18 + up * 0.5, blade=0, tilt=up + 25 * h, arm=46, x=-1.1),
        # and carries him across to his left
        out: dict(yaw=14, lean=-6, side=8, x=-1.4, y=-0.7, z=-4.5, arm=30, lift=-14 + up * 0.4, blade=34, tilt=up + 12 * h, slide=0.4, inn=8),
        # drawn out along its own length, hand to hand
        out + 4: dict(yaw=-44, lean=8, side=0, x=0.1, y=-0.9, z=-0.4, arm=-60, lift=-10, blade=24, tilt=up * 0.5, slide=0.2),
        out + 8: dict(yaw=-50, lean=6, y=-0.15, z=-0.6, arm=-60, lift=-4, blade=-60, tilt=6, slide=0.6),
        cut + 9: dict(yaw=10, lean=8, y=-0.15, z=-1.5, arm=30, lift=-12, blade=46, tilt=-6, slide=0.6),
        cut + 16: dict(yaw=-34, lean=18, y=-1.3, z=-1.55, arm=-62, lift=-10, blade=176, tilt=18, slide=0.6),
        b["free"]: dict(yaw=-38, lean=14, y=-1.2, z=-1.45, arm=-66, lift=-14, blade=184, tilt=14, slide=0.55),
    })
    c.spin(out + 7, cut + 8, turns=1, arm=-34, lift=-6, air=0.9, land=((1.1, 0.5, 0, -40), (-0.9, -1.8, 0, 6)))
    c.sweep(rows, edges={k: (1, 0, 0), k + 44: (1, 0, 0)}, blows=(k,))
    feet(c, k + 8, (1.1, 0.2, 0, -60), (-0.7, -2.8, 0, 0))
    feet(c, k + 14, (1.1, -1.3, 0.5, -60), (-0.9, -3.6, 0.3, 0), "inout")
    # the rear boot comes up under him, a wide horse stance to lever from
    feet(c, k + 18, (0, -3, 0.7, -60), (-1.9, -5.6, 0, 0), "out")
    feet(c, k + 23, (0.15, -3.2, 0, -65), (-2, -5.9, 0, 5), "in")
    feet(c, out - 8, (0.15, -3.2, 0, -65), (-2, -5.9, 0, 5))
    feet(c, out, (0.1, -3.2, 0, -40), (-2.2, -5.4, 0, 20))
    feet(c, out + 3, (1.2, 0.4, 0, -40), (-0.9, -1.8, 0, 6), "inout")
    c.hands(k + 20, True, at=-2.2, over=6)
    c.hands(out, True, at=-2.2)
    c.hands(out + 7, False, over=3)
    settle(c, rows, b["free"])

    c.depth = [(k, 2.4), (k + 6, 3.1), (k + 12, 3.2), (k + 22, 2.8), (k + 44, 2.6), (out - 6, 2.4), (out, 2.2)]
    c.pin([(k, 0, 0), (k + 6, 0, -0.5), (k + 12, 0, -0.6), (k + 26, 0, -0.4), (k + 44, 0, 0.9), (out, -1.4, 0.8)])
    c.held(k, lean=0)
    c.held(k + 3, lean=12, head=-18, chest=10)
    c.held(k + 8, lean=8, head=-6, chest=8)
    c.held(k + 20, lean=0, head=20, chest=10)
    c.held(k + 38, lean=-14 * h, head=30, chest=16)
    c.held(k + 44, lean=-18 * h, roll=4 * h, head=34, chest=16)
    c.held(out, lean=-10 * h, yaw=-12 * h, roll=14 * h, head=10, chest=6)
    # slides off the point, comes down on its feet folded over the hole, then the flat of the pole takes it across
    c.freed(out + 6, at=(0.3, 0.3 * h, 0.5), lean=16 * h, roll=8 * h, head=-28, chest=-16)
    c.freed(cut, at=(0.3, 0.2 * h, 0.7), lean=20 * h, roll=8 * h, head=-30, chest=-18)
    c.freed(cut + 5, at=(1.9 * h, 0.7 * h, 1.3 * h), lean=-10 * h, yaw=-40 * h, roll=-26 * h, head=24, chest=14, home=0.6)
    c.freed(cut + 16, at=(3.0 * h, 0, 2.0 * h), lean=14 * h, yaw=-55 * h, roll=-8 * h, head=-22, chest=-10, home=1)
    c.freed(cut + 30, at=(3.4 * h, 0, 2.3 * h), lean=-12 * h, yaw=-40 * h, head=14, chest=8, home=1)
    c.freed(b["length"], at=(1.6 * h, 0, 1.4 * h), lean=-30 * h, head=-10, home=1)
    camera(c, (k + 26, (10.0, -2.0, -1.4), (0, -0.1, -5.0)), (k + 44, (10.4, -2.1, -0.8), (0, 0.8, -4.8)),
           (out, (11.2, -1.2, 0.0), (0, 0.2, -4.4)))
    for f, what in ((k + 6, "sink"), (k + 32, "lever"), (out, "rip"), (cut, "wheel"), (cut, "reap"), (cut + 30, "stagger")):
        c.event(f, what)
    c.events.sort()
    return c


def killing(size):
    s = SIZES[size]
    up, h, rise = s["up"], s["heave"], s["rise"]
    c = Pole("spear", "kill", size, "spear", STANCE, TIP,
            dict(meet=12, contact=40, hold=128, cut=145, free=166, length=192))
    b = c.beats
    k, out, cut = b["contact"], b["hold"], b["cut"]
    kick = k + 56
    c.guard(0)
    rows = drive(c, s)
    rows.update({
        k + 6: dict(yaw=46, lean=41, x=-0.14, y=-1.38 + rise, z=-2.3, arm=-2, lift=up + 3, blade=0, tilt=up, slide=0.7, inn=10),
        # both hands and he runs it backwards, low behind the pole
        k + 12: dict(yaw=-10, lean=26, x=-1, y=-1.25, z=-4.8, arm=36, lift=-22, tilt=up - 2, slide=0.3, inn=16),
        k + 20: dict(yaw=-14, lean=30, y=-1.05, z=-5.9, arm=38, lift=-20, tilt=up - 2, x=-1.3),
        k + 28: dict(yaw=-10, lean=28, y=-1.35, z=-7.1, arm=36, lift=-24, tilt=up - 2, x=-1.5),
        # the butt goes down to the floor behind him and takes the weight
        k + 36: dict(yaw=-6, lean=14, x=-1.65, y=-1.45, z=-7.6, arm=32, lift=-32, tilt=up + 14 * h, slide=0.5),
        k + 40: dict(yaw=-4, lean=8, y=-1.5, z=-7.65, lift=-30, tilt=up + 16 * h, arm=30, x=-1.8),
        # up the pole: the hips swing through under the hands and out ahead, feet first
        k + 48: dict(yaw=-2, lean=-20, x=-1.9, y=0.6, z=-8.5, arm=20, lift=-26, tilt=up + 20 * h, slide=0.7),
        kick - 2: dict(yaw=0, lean=-40, y=1.6, z=-10.2, arm=10, lift=-24, tilt=up + 24 * h, slide=0.7, x=-1.6, inn=22),
        kick: dict(yaw=0, lean=-48, y=1.55, z=-11, arm=8, lift=-20, tilt=up + 18 * h, x=-1.6, slide=0.7, inn=22),
        kick + 6: dict(yaw=-2, lean=-46, y=1.45, z=-11.25, lift=-20, tilt=up + 16 * h, x=-1.9, arm=8),
        # off again and down into a low stance, still holding the end of it
        kick + 16: dict(yaw=-14, lean=10, x=-2.45, y=-0.3, z=-9.7, arm=38, lift=-30, tilt=up + 6 * h, slide=0.4, inn=14),
        kick + 22: dict(yaw=-18, lean=26, y=-1.65, z=-9.1, arm=40, lift=-34, tilt=up + 4 * h, x=-2.7),
        out - 4: dict(yaw=-12, lean=34, y=-1.5, z=-8.7, arm=36, lift=-26, tilt=up, slide=0.55, x=-2.9),
        out: dict(yaw=-10, lean=36, y=-1.55, z=-8.8, arm=34, lift=-26, tilt=up, x=-2.9),
        # hauled out: the whole body back off it
        out + 3: dict(yaw=-56, lean=-10, x=0.15, y=-0.75, z=-2.0, arm=-80, lift=-6, tilt=up * 0.6, slide=0.3),
        cut - 9: dict(yaw=-56, lean=6, y=-0.35, z=-1.7, arm=-64, lift=-30, blade=-70, tilt=-10, slide=0.6),
        cut + 8: dict(yaw=14, lean=4, y=-0.35, z=-1.9, arm=20, lift=30, blade=40, tilt=30, slide=0.6),
        cut + 14: dict(yaw=22, lean=0, y=-0.6, z=-1.9, arm=26, lift=46, blade=60, tilt=44),
        # the pose that stays: the spear stood upright at his side, the butt on the floor
        b["free"]: dict(yaw=-24, lean=2, side=0, x=0.05, y=-0.5, z=-1.6, arm=-8, lift=-6, blade=10, tilt=80, slide=0.3, inn=0),
    })
    c.spin(cut - 7, cut + 7, turns=1, arm=-30, lift=4, air=1.3, land=((1.1, 0.0, 0, -40), (-0.9, -2.2, 0, 6)))
    c.sweep(rows, edges={k: (1, 0, 0), k + 40: (1, 0, 0), kick + 22: (1, 0, 0)}, blows=(k,))
    feet(c, k + 8, (1.1, 0.2, 0, -60), (-0.7, -2.8, 0, 0))
    # three short driving steps
    feet(c, k + 12, (0.15, -2.6, 0.8, -40), (-1.75, -5.6, 0, 0), "out")
    feet(c, k + 16, (-0.05, -3.6, 0, -40), (-1.95, -5.6, 0, 0), "in")
    feet(c, k + 20, (-0.25, -3.9, 0, -40), (-2.15, -6.6, 0.8, 0), "out")
    feet(c, k + 24, (-0.35, -4.2, 0, -40), (-2.25, -7.6, 0, 0), "in")
    feet(c, k + 29, (-0.4, -5.6, 0, -50), (-2.35, -7.9, 0, 0), "in")
    feet(c, k + 42, (-0.7, -6.2, 0, -50), (-2.65, -8.5, 0, 0))
    # both boots leave the floor together and hit as one
    feet(c, k + 48, (-1.2, -9.2, 1.6, -10), (-2.6, -9.6, 1.9, 0), "out")
    feet(c, kick - 3, (-1.05, -10.5, 2.9, 0), (-2.25, -10.8, 3.3, 0), "out")
    feet(c, kick, (-1.1, -11.9, 3.2, 0), (-2.25, -12, 3.7, 0), "in")
    feet(c, kick + 6, (-1.35, -12, 3.1, 0), (-2.55, -12.1, 3.6, 0))
    feet(c, kick + 14, (-1.4, -10, 2.0, -20), (-3.3, -10.8, 2.3, 0), "out")
    feet(c, kick + 22, (-1.5, -7.7, 0, -55), (-3.65, -10.5, 0, 5), "in")
    feet(c, out - 2, (-1.7, -7.2, 0, -55), (-3.85, -10, 0, 5))
    feet(c, out + 3, (1.2, 0.0, 0, -45), (-0.9, -2.2, 0, 6), "inout")
    c.hands(k + 12, True, at=-2.2, over=5)
    c.hands(out, True, at=-2.2)
    c.hands(cut - 8, False, over=3)
    settle(c, rows, b["free"])

    c.depth = [(k, 2.4), (k + 6, 3.0), (k + 28, 3.2), (k + 40, 3.0), (kick - 2, 2.9), (kick + 2, 4.3), (kick + 10, 4.0),
               (out - 4, 3.6), (out, 3.4)]
    c.pin([(k, 0, 0), (k + 8, 0, -0.5), (k + 12, 0, -0.7), (k + 20, 0, -1.8), (k + 29, 0, -3.0), (kick - 2, 0, -3.0),
           (kick + 3, 0, -4.0), (kick + 10, 0, -3.8), (out, 0, -3.4)])
    c.held(k, lean=0)
    c.held(k + 3, lean=12, head=-18, chest=10)
    c.held(k + 10, lean=6, head=-4, chest=8)
    # driven back on its heels, head thrown forward by every step
    c.held(k + 18, lean=10, head=-20, chest=-6)
    c.held(k + 26, lean=4, roll=5 * h, head=-6, chest=6)
    c.held(k + 40, lean=-14 * h, head=26, chest=14)
    c.held(kick - 1, lean=-12 * h, head=24, chest=14)
    c.held(kick + 3, lean=-30 * h, head=-30, chest=-12)
    c.held(kick + 10, lean=-24 * h, head=30, chest=14)
    c.held(kick + 22, lean=-6 * h, head=-20, chest=-8)
    c.held(out, lean=4, head=-30, chest=-14)
    c.freed(out + 6, at=(0, 0.3, -0.7), lean=20, head=-30, chest=-18)
    c.freed(cut, at=(0, 0.1, -0.7), lean=22, head=-34, chest=-18)
    c.freed(cut + 5, at=(0.8 * h, 0.9 * h, 0.4), lean=-24 * h, yaw=-30 * h, roll=-14 * h, head=34, chest=18)
    c.freed(cut + 17, at=(0.9 * h, 0.5 * h, 0.8), lean=-28 * h, yaw=-34 * h, roll=-12 * h, head=30, chest=14)
    c.freed(cut + 31, at=(1.0, -0.5 - 1.6 * (1 - h), 0.8), lean=18, yaw=-30 * h, head=-24, chest=-14, home=1)
    c.freed(cut + 36, at=(1.0, -0.2 - 1.6 * (1 - h), 0.8), lean=12, yaw=-30 * h, head=-12, chest=-8, home=1)
    c.freed(b["length"], at=(0.6, -0.3 - 1.4 * (1 - h), 0.3), lean=10, yaw=-20 * h, head=-28, chest=-14, home=1)
    camera(c, (k + 30, (11.4, -1.6, -5.0), (0, -0.2, -8.6)), (kick - 4, (12.6, 0.0, -6.0), (0, 0.6, -9.2)),
           (kick + 22, (11.8, -1.6, -4.4), (0, -0.3, -8.2)), (out, (12.0, -1.2, -2.4), (0, -0.2, -6.0)))
    for f, what in ((k + 6, "sink"), (k + 16, "drive"), (k + 24, "drive"), (k + 36, "butt"), (k + 46, "vault"),
                    (kick, "kick"), (kick + 22, "stagger"), (out, "rip"), (cut, "wheel"), (cut, "reap"), (cut + 31, "fall")):
        c.event(f, what)
    c.events.sort()
    return c


VERSIONS = {"break": breaking, "kill": killing}
