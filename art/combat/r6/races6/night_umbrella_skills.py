"""Undra's umbrella: the five abilities, in the stance and standard of night_umbrella.py (night 2026-12-31).

    cd art/combat/r6
    /mnt/e/tools/fae-py/bin/python3 -B flow_gate.py check --module races6/night_umbrella_skills.py
    /mnt/e/tools/fae-py/bin/python3 -B races6/night_umbrella_export.py

One picture each, none of them in the combo: the umbrella flung up to hang over her while she opens her arms (Q), a low
turn, a ball under the canopy and both arms thrown wide (E), cast out to spin on its point like a top and hauled home (R),
a two handed bucket heave and a shove with the shaft lying across (C), thrown to the moon, chased, and slammed down open (X).

Lengths, hit frames and the marks the effects listen to are the kit's.
"""
import night_umbrella as G
from night_umbrella import U, P, L, STANCE, marks, way, smooth, R, B, add, sub, mul, unit
from math import sin, cos, tau, radians

HEAD = 3.6  # fist to the middle of the canopy


class Sent(U):
    """A U whose umbrella can leave her hand and go where it is told."""

    def __init__(self, name, length, feel="heavy"):
        super().__init__(f"undra_{name}", length, feel=feel)
        self.path = None
        self.guard(0)
        self.shut(0)

    def send(self, release, catch, keys, turns):
        """keys: (frame, middle of the canopy, way the ferrule points), in the root's space. The ends are the fist."""
        self.toss(release, catch, "R", "R", 0, 0)
        self.path = (release, catch, keys, turns)
        self.made = None

    def frames(self):
        made = getattr(self, "made", None)
        out = super().frames()
        if self.path and not made:
            a, b, keys, turns = self.path
            ends = [(f, out[f]["RW"].point((0, 0, -HEAD)), mul(out[f]["RW"].z, -1)) for f in (a, b)]
            keys = [ends[0], *keys, ends[1]]
            tracks = [[(f, p[i]) for f, p, _ in keys] for i in range(3)] + [[(f, d[i]) for f, _, d in keys] for i in range(3)]
            turn = out[a]["RW"].rot()
            was = ends[0][2]
            for f in range(a + 1, b):
                v = [smooth(t, f) for t in tracks]
                aim = unit(tuple(v[3:]))
                turn = B.carried(was, aim) * turn
                was = aim
                x = (f - a) / (b - a)
                cf = turn.at(sub(tuple(v[:3]), mul(aim, HEAD))) * R.rz(tau * turns * x)
                # home again the right way round in her fist
                w = max(0, (x - 0.85) / 0.15)
                if w:
                    last = out[b]["RW"]
                    cf = R.from_quat(R.slerp(cf.quat(), last.quat(), w), cf.p)
                out[f]["RW"] = cf
        return out


def steps(c, *rows):
    for foot, a, b, to, *lift in rows:
        c.step(foot + "_foot", a, b, to, *(lift or [0.35]))


def left(c, *rows):
    for f, way_, aim in rows:
        c.key(f, "inout", left=(*G.fist("left", way_, aim, None, 0.3)[:3], "chest"), grip=0)


def looks(c, *rows):
    for f, up in rows:
        c.key(f, "inout", head=(up, 0, 0))


def q():
    """Healing Rain: a long low scoop from behind, the umbrella let go into the sky on one leg, then she stands under it
    with both arms open while it turns over her, and takes it back."""
    c = Sent("q", 88)
    c.standing = True
    c.sweep({
        0: {},
        8: dict(yaw=-70, lean=18, side=-4, x=0.1, y=-1.05, z=0.3, arm=20, lift=-34, slide=0.4, inn=0, blade=-140, tilt=-10,
                larm=40, llift=-10, lslide=0.3),
        14: dict(yaw=-92, lean=28, side=-6, y=-1.35, arm=26, lift=-40, blade=-172, tilt=-18, larm=20, llift=6),
        20: dict(yaw=-24, lean=30, side=0, x=0, y=-1.45, z=-0.3, arm=-48, lift=-34, slide=0.6, blade=-60, tilt=-20,
                 larm=80, llift=-20),
        25: dict(yaw=12, lean=18, y=-0.85, z=-0.6, arm=-10, lift=42, blade=0, tilt=58, larm=110, llift=-26),
        30: dict(yaw=16, lean=44, side=-4, y=-0.75, z=-0.7, arm=-6, lift=72, blade=4, tilt=86, larm=140, llift=-10, lslide=0.6),
        35: dict(yaw=14, lean=48, y=-0.85, arm=-8, lift=76, larm=146, llift=-4),
        43: dict(yaw=-4, lean=-8, side=0, y=-0.25, z=-0.1, arm=-82, lift=6, slide=0.6, blade=-90, tilt=20,
                 larm=82, llift=6),
        50: dict(yaw=-10, lean=-18, y=-0.1, arm=-86, lift=36, larm=86, llift=38),
        57: dict(yaw=-18, lean=-10, y=-0.45, arm=-64, lift=30, larm=72, llift=28),
        64: dict(yaw=-10, lean=-14, y=-0.2, arm=-8, lift=76, slide=0.7, blade=0, tilt=88, larm=70, llift=0),
        70: dict(yaw=-18, lean=6, y=-0.8, arm=-16, lift=36, slide=0.4, blade=-20, tilt=84, larm=52, llift=-30),
        78: dict(yaw=-30, lean=2, y=-0.55, z=0.05, arm=10, lift=-10, slide=0.2, blade=-140, tilt=50, larm=30, llift=-30,
                 lslide=0.2)})
    steps(c, ("right", 2, 10, (1.0, 1.0, 0, -55)), ("left", 4, 12, (-0.75, -1.1, 0, 0)),
          ("right", 17, 24, (0.45, -0.7, 0, -5)), ("left", 23, 30, (-0.6, 2.0, 2.1, 0), 0.2),
          ("left", 36, 44, (-0.95, -0.2, 0, -20), 0.4), ("right", 38, 46, (0.95, 0.2, 0, -30)),
          ("right", 74, 82, STANCE["right_foot"]), ("left", 76, 85, STANCE["left_foot"]))
    up = (0, 1, 0)
    c.send(24, 66, [(32, (-0.2, 5.6, -1.3), up), (44, (0.2, 6.1, -0.8), (0.14, 1, 0.08)),
                    (54, (-0.2, 6.0, -0.9), (-0.14, 1, -0.06)), (60, (0.1, 5.4, -0.7), up)], 5)
    c.open(26)
    c.shut(72)
    looks(c, (14, 10), (24, -6), (30, -18), (48, -28), (62, -24), (74, 0))
    marks(c, windup=11, scoop=14, trail_on=20, hit1=32, trail_off=38, recover=54)
    c.guard(88, "inout")
    return c


def e():
    """Bubble Shell: once round with the canopy skimming the floor, down into a ball under it, then up with both arms flung
    out sideways."""
    c = Sent("e", 90)
    c.standing = True
    c.lead = (3, 1.5)
    c.floor = (0, 90)
    c.open(5)
    c.spin(10, 24, turns=1, arm=-78, lift=-24, feet=((0.7, -0.1, 0.5, 0), (-0.6, 0.3, 1.3, 0)),
           land=((0.8, 0.5, 0, -30), (-0.8, -0.6, 0, 10)))

    def wide(lean, y, lift):
        return dict(yaw=0, lean=lean, side=0, x=0, y=y, z=0.0, arm=-90, lift=lift, slide=0.7, inn=0, blade=-90,
                    tilt=lift + 4, larm=90, llift=lift, lslide=0.6)

    c.sweep({
        0: {},
        6: dict(yaw=-46, lean=18, side=-4, y=-1.1, z=0.1, arm=-50, lift=-22, slide=0.5, inn=0, blade=-100, tilt=-18,
                larm=50, llift=-10, lslide=0.3),
        17: dict(yaw=-10, lean=12, y=-1.25, larm=90, llift=0),
        27: dict(yaw=10, lean=34, side=0, x=0, y=-1.65, z=0.0, arm=4, lift=34, slide=0.0, blade=-90, tilt=118,
                 larm=-44, llift=-22, lslide=0.0),
        30: dict(yaw=16, lean=40, y=-1.75, arm=0, lift=34, tilt=124, larm=-50, llift=-28),
        32: dict(yaw=4, lean=14, y=-1.1, arm=-78, lift=34, blade=-90, tilt=72),
        34: wide(-16, -0.35, 14),
        40: wide(-22, -0.2, 26),
        48: dict(wide(-4, -0.8, 2), yaw=8),
        56: dict(wide(-18, -0.3, 20), yaw=-6),
        66: dict(yaw=-8, lean=-6, y=-0.75, arm=-70, lift=-6, slide=0.4, blade=-100, tilt=30, larm=66, llift=-28, lslide=0.3),
        76: dict(yaw=-28, lean=4, y=-0.6, arm=-6, lift=-10, slide=0.2, blade=-150, tilt=56, larm=30, llift=-30)})
    c.key(29, ride=0, right_foot=(0.8, 0.5, 0, -30), left_foot=(-0.8, -0.6, 0, 10))
    c.key(32, "linear", right_foot=(1.1, 0.4, 0.35, -30), left_foot=(-1.1, -0.5, 0.35, 15))
    for f in (35, 72):
        c.key(f, "linear", right_foot=(1.35, 0.35, 0, -40), left_foot=(-1.3, -0.45, 0, 30))
    c.key(77, right_foot=(1.05, 0.55, 0.3, -40), left_foot=(-0.95, -0.65, 0.3, 10))
    c.key(83, right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"])
    # open all the way: a lid over the ball, then it goes out with her arm
    c.shut(74)
    looks(c, (10, 0), (28, 26), (36, -22), (50, -10), (70, 0))
    marks(c, windup=5, swirl=10, spin=10, trail_on=27, hit1=34, trail_off=37, recover=56)
    c.guard(90, "inout")
    return c


def r():
    """Undertow: cast over her shoulder, it lands far ahead on its point and spins there like a top; she stirs it with her
    arm, then throws her whole weight back and it comes home."""
    c = Sent("r", 96)
    c.standing = True
    c.lead = (6, 3)

    def stir(arm, lift, lean, y):
        return dict(yaw=42, lean=lean, side=0, x=0, y=y, z=-1.0, arm=arm, lift=lift, slide=0.6, inn=0, blade=-6, tilt=lift,
                    larm=128, llift=-16, lslide=0.5)

    c.sweep({
        0: {},
        8: dict(yaw=-62, lean=-8, side=-4, y=-0.7, z=0.6, arm=14, lift=62, slide=0.2, inn=0, blade=-6, tilt=134,
                larm=18, llift=14, lslide=0.4),
        11: dict(yaw=-72, lean=-20, z=0.8, lift=84, tilt=156, larm=8, llift=24),
        14: dict(yaw=14, lean=14, y=-0.9, z=-0.3, arm=-30, lift=66, slide=0.6, blade=0, tilt=92, larm=90, llift=-10),
        18: stir(-42, -4, 34, -1.45),
        23: stir(-16, 14, 26, -1.2),
        28: stir(-48, 28, 18, -1.0),
        33: stir(-74, 6, 28, -1.3),
        38: stir(-36, -12, 42, -1.65),
        43: dict(yaw=-64, lean=-30, side=-6, x=0.1, y=-1.1, z=1.0, arm=36, lift=14, slide=0.1, blade=0, tilt=30,
                 larm=-48, llift=-6, lslide=0.2),
        48: dict(yaw=-72, lean=-34, y=-1.2, z=1.2, arm=40, lift=8, larm=-50, llift=-12),
        56: dict(yaw=-20, lean=-8, side=0, x=0, y=-0.8, z=0.4, arm=-44, lift=16, slide=0.6, blade=-60, tilt=58,
                 larm=60, llift=-20, lslide=0.4),
        62: dict(yaw=38, lean=6, y=-1.0, z=0.3, arm=-62, lift=4, blade=30, tilt=50, larm=96, llift=-30),
        72: dict(yaw=-14, lean=8, y=-0.75, z=0.1, arm=-20, lift=-10, slide=0.3, blade=-90, tilt=60, larm=44, llift=-34),
        82: dict(yaw=-32, lean=2, y=-0.5, arm=4, lift=-20, slide=0.2, blade=-152, tilt=44, larm=30, llift=-28, lslide=0.2)},
        blows=(18, 43))
    steps(c, ("right", 2, 9, (0.95, 1.2, 0, -55)), ("left", 12, 18, (-0.7, -2.5, 0, 0), 0.6),
          ("right", 17, 23, (0.95, 0.5, 0, -60), 0.2), ("left", 39, 45, (-0.7, -0.9, 0, 5), 0.5),
          ("right", 41, 46, (0.95, 2.0, 0, -60), 0.3), ("right", 58, 68, STANCE["right_foot"], 0.5),
          ("left", 66, 76, STANCE["left_foot"]))

    def top(f):
        """Where the canopy of a top standing on its ferrule is, leaning a different way every moment."""
        a = tau * (f - 20) / 14
        aim = unit((0.3 * sin(a), -1, 0.3 * cos(a)))
        tip = (1.1 * sin(a * 0.75), -2.8, -11 + 1.1 * cos(a * 0.75))
        return (f, sub(tip, mul(aim, 4.9 - HEAD)), aim)

    c.send(14, 56, [(16, (0, 1.2, -7.5), unit((0, -0.4, -1))), *(top(f) for f in (19, 23, 27, 31, 35, 39)),
                    (43, (0, -0.8, -10.5), unit((0, -0.6, -1))), (49, (0.6, 1.6, -6.0), unit((0.2, 0.5, -1)))], 8)
    c.open(9)
    c.shut(68)
    looks(c, (10, -10), (18, 8), (30, 4), (44, -14), (58, 0))
    marks(c, windup=9, trail_on=12, hit1=18, whirl=22, hit2=43, trail_off=47, recover=60)
    c.guard(96, "inout")
    return c


def cwave():
    """Tidal Wave: both hands, the open canopy dug in behind her like a bucket and heaved up over her head; then the shaft
    is laid across her and the whole of her shoves it down the street."""
    c = Sent("c", 116)
    c.open(10)

    def across(lean, y, z, hand, tilt=0, yaw=0):
        return P(yaw, lean, hand=hand, x=0, y=y, z=z, blade=72, tilt=tilt)

    c.sweep({
        0: {},
        8: dict(yaw=-66, lean=16, side=-4, x=0.05, y=-1.05, z=0.3, arm=4, lift=-30, slide=0.5, inn=0, blade=-130, tilt=-6,
                larm=40, llift=-10, lslide=0.3),
        18: dict(yaw=-96, lean=26, side=-8, y=-1.4, z=0.6, arm=16, lift=-32, blade=-164, tilt=-14, larm=20, llift=4),
        28: dict(yaw=-104, lean=32, side=-8, y=-1.6, z=0.7, arm=18, lift=-34, blade=-172, tilt=-16, larm=14, llift=10),
        35: dict(yaw=-4, lean=14, side=0, x=0, y=-1.0, z=-0.9, arm=-22, lift=-6, slide=0.65, blade=-34, tilt=6,
                 larm=70, llift=-18),
        40: dict(yaw=30, lean=-12, y=-0.35, z=-0.9, arm=-20, lift=48, blade=10, tilt=62, larm=108, llift=-22),
        45: dict(yaw=40, lean=-18, y=-0.25, arm=-14, lift=72, blade=30, tilt=96, slide=0.4, larm=124, llift=-18),
        54: across(-10, -0.9, 0.3, (0.7, -0.1, -1.3), 10),
        61: across(-16, -1.25, 0.8, (0.65, -0.15, -1.4), -4),
        64: across(14, -1.3, -0.5, (0.65, 0.45, -1.45), 2),
        66: across(30, -1.35, -1.3, (0.65, 0.85, -1.55), 8),
        70: across(38, -1.55, -1.5, (0.65, 0.7, -1.55), 5),
        76: across(16, -0.95, -1.4, (0.65, 1.0, -1.55), 20, -10),
        84: across(34, -1.5, -1.5, (0.65, 0.75, -1.55), 6, 2),
        94: dict(yaw=-8, lean=8, side=0, x=0, y=-0.85, z=-0.5, arm=-14, lift=-4, slide=0.4, inn=0, blade=40, tilt=34),
        104: dict(yaw=-28, lean=0, y=-0.6, z=0.0, arm=10, lift=-6, slide=0.2, blade=-130, tilt=58)}, blows=(35, 66))
    c.key(2, "linear", grip=0, grip_at=-1.15)
    c.key(46, "inout", grip=0, grip_at=-1.15)
    c.key(54, "inout", grip=1, grip_at=-1.15)
    c.key(86, "inout", grip=1, grip_at=-1.15)
    c.key(96, "inout", grip=0)
    steps(c, ("right", 4, 14, (1.0, 1.25, 0, -70)), ("left", 12, 22, (-0.85, -1.0, 0, -10)),
          ("right", 30, 36, (0.85, -1.6, 0, 0), 0.5), ("right", 48, 56, (1.0, 1.0, 0, -35), 0.4),
          ("left", 59, 66, (-0.85, -2.9, 0, 0), 0.8), ("right", 70, 82, (0.95, 0.9, 0, -35), 0.25),
          ("right", 90, 100, STANCE["right_foot"]), ("left", 98, 108, STANCE["left_foot"]))
    c.travel(29, 37, 2.6)
    c.travel(60, 72, 3.4)
    c.lead = (8, 4)
    c.shut(96)
    looks(c, (24, 8), (42, -20), (58, 6), (68, 14), (88, 4))
    marks(c, windup=13, trail_on=28, hit1=35, gather=47, hit2=66, trail_off=69, recover=82)
    c.guard(116, "inout")
    return c


def x():
    """Moonlit Deluge: two wide rakes, the umbrella thrown to the moon, she corkscrews up after it and takes it at the top,
    hangs under it, wheels round twice and throws it down open onto the street."""
    c = Sent("x", 210)
    c.standing = True
    c.floor = (0, 210)
    c.open(6)
    c.spin(62, 78, turns=2, arm=-30, lift=64, feet=((0.6, 0.6, 0.8, 0), (-0.55, -0.5, 1.5, 0)),
           land=((0.7, 0.8, 0.5, 0), (-0.55, -0.6, 1.5, 0)))
    c.spin(114, 140, turns=2, arm=-72, lift=34, feet=((0.6, 1.0, 0.9, 0), (-0.55, -0.4, 1.6, 0)),
           land=((0.8, 0.7, 1.2, 0), (-0.7, 0.3, 1.0, 0)))

    def moon(lean, y, yaw, arm=-6, lift=86):
        return dict(yaw=yaw, lean=lean, side=0, x=0, y=y, z=0.0, arm=arm, lift=lift, slide=0.7, inn=4, blade=0, tilt=90,
                    larm=88, llift=-8, lslide=0.6)

    def down(lean, y, el, yaw=-12):
        return L(yaw, lean, -60, el, bend=5, far=1.95, x=-0.05, y=y, z=-0.7, blade=-60, tilt=el,
                 larm=150, llift=30 - lean * 0.4, lslide=0.6)

    c.sweep({
        0: {},
        14: dict(yaw=-84, lean=16, side=-5, x=0.05, y=-1.3, z=0.2, arm=0, lift=-26, slide=0.5, inn=0, blade=-112, tilt=-12,
                 larm=50, llift=-14, lslide=0.4),
        20: dict(yaw=-92, lean=20, y=-1.4, blade=-124, tilt=-14),
        30: dict(yaw=56, lean=14, side=5, y=-1.0, z=-0.2, arm=-6, lift=-12, blade=80, tilt=0, larm=110, llift=-20),
        36: dict(yaw=66, lean=8, y=-0.7, lift=14, blade=110, tilt=26, larm=124),
        44: dict(yaw=-30, lean=34, side=0, x=0, y=-1.65, z=0.0, arm=10, lift=-24, blade=-30, tilt=-12, larm=40, llift=-30),
        50: dict(yaw=-6, lean=-18, y=-0.35, arm=-4, lift=84, blade=0, tilt=88, slide=0.7, larm=80, llift=-30),
        58: dict(yaw=-20, lean=20, y=-1.55, arm=-60, lift=-20, blade=-60, tilt=20, larm=60, llift=-30),
        68: dict(yaw=-10, lean=-4, y=0.8, arm=-30, lift=60, larm=80, llift=-10),
        79: dict(yaw=-6, lean=-10, y=2.3, arm=-10, lift=84, blade=0, tilt=88, larm=86, llift=-10),
        85: moon(-20, 2.7, -12),
        95: moon(-30, 3.2, -30, -2, 90),
        105: moon(-14, 2.9, -46, -18, 76),
        112: dict(yaw=-52, lean=-6, side=0, y=2.8, arm=-60, lift=40, blade=-100, tilt=36, inn=0, larm=70, llift=0),
        126: dict(yaw=0, lean=-10, y=3.1, arm=-72, lift=34, larm=90, llift=10),
        142: dict(yaw=-20, lean=-18, y=3.3, arm=0, lift=88, blade=0, tilt=104, larm=80, llift=20),
        149: dict(yaw=-24, lean=-34, y=3.2, z=0.2, arm=10, lift=116, blade=0, tilt=178, slide=0.3, inn=14, larm=60, llift=40),
        156: down(46, -1.5, -15),
        162: down(54, -1.75, -17, -16),
        170: down(30, -1.05, -2, 0),
        178: down(50, -1.6, -15, -12),
        188: dict(yaw=-8, lean=18, side=0, x=0, y=-1.1, z=-0.7, arm=-16, lift=6, slide=0.4, inn=0, blade=-30, tilt=40,
                  larm=64, llift=-30, lslide=0.3),
        199: dict(yaw=-30, lean=-4, y=-0.55, z=0.0, arm=6, lift=2, slide=0.2, blade=-158, tilt=48, larm=34, llift=-30)},
        blows=(156,))
    # feet: planted for the rakes and the throw, tucked in the air, wide for the landing
    for f, rf, lf, ride in (
            (2, STANCE["right_foot"], STANCE["left_foot"], 0),
            (7, (1.05, 0.75, 0.3, -45), (-0.85, -0.85, 0, 0), 0),
            (12, (1.2, 0.7, 0, -55), (-0.95, -0.85, 0, 0), 0),
            (54, (1.2, 0.7, 0, -55), (-0.95, -0.85, 0, 0), 0),
            (82, (0.55, -0.4, 1.1, 0), (-0.55, 0.8, 0.5, 0), 1),
            (95, (0.55, -0.55, 1.25, 0), (-0.6, 1.0, 0.6, 0), 1),
            (106, (0.6, -0.2, 0.9, 0), (-0.6, 0.7, 0.4, 0), 1),
            (149, (0.7, 1.4, 1.1, 0), (-0.65, 0.9, 1.6, 0), 1),
            (153, (0.9, 0.9, 0.5, 0), (-0.8, -1.2, 0.9, 0), 1),
            (156, (1.15, 1.1, 0, -30), (-0.9, -2.2, 0, 0), 0),
            (182, (1.15, 1.1, 0, -30), (-0.9, -2.2, 0, 0), 0),
            (189, (1.0, 0.9, 0.35, -40), (-0.8, -1.5, 0, 0), 0),
            (195, STANCE["right_foot"], (-0.75, -1.3, 0.35, -4), 0),
            (201, STANCE["right_foot"], STANCE["left_foot"], 0)):
        c.key(f, "linear", right_foot=rf, left_foot=lf, ride=ride)
    c.send(52, 80, [(58, (0, 6.2, -1.4), unit((0, 1, -0.1))), (68, (0.3, 8.2, -1.0), unit((0.15, 1, 0))),
                    (75, (0, 7.6, -0.6), (0, 1, 0))], 5)
    c.shut(196)
    looks(c, (14, 6), (44, 14), (52, -28), (70, -26), (85, -30), (106, -26), (146, -34), (156, 20), (180, 8), (192, 0))
    marks(c, windup=12, trail_on=16, rise=62, hit1=85, wheel=108, fall=150, hit2=156, trail_off=160, recover=178)
    c.guard(210, "inout")
    return c


CLIPS = {"undra_q": q, "undra_e": e, "undra_r": r, "undra_c": cwave, "undra_x": x}
