"""The tide staff's abilities on the six block body. Every one has a silhouette of its own: Q lifts the staff straight up,
E plants it, R casts and hauls it like a rod, C shoves it lying across, X floats with it under the moon and brings it down.
Times and marks are those of the kit (src/shared/Data/Kits/undra.luau)."""
from undra_home import HOME, REST, EDGE, WEAPON, LEAD
from heavy6 import Heavy, smooth, way
from clip6 import fist
from body6 import carried
import rigmath as R
from math import pi

RIGHT, LEFT = HOME["right_foot"], HOME["left_foot"]
BUTT = 1.4


class Cast(Heavy):
    def __init__(self, name, length):
        super().__init__(f"undra_{name}", WEAPON, length, HOME)
        self.guard(0)

    def flow(self, rows, calm=None, home=0):
        """calm: (first, last), between them the staff does not turn round its own length at all. A wheel that goes over into
        a blow from above changes its way by a right angle, and the edge would run after it. home: the frame of a last row that is the stance again."""
        rows, pins = {0: REST, **rows}, {0: EDGE, home: EDGE}
        if calm:
            track = {n: [(f, r[n]) for f, r in sorted(rows.items()) if n in r] for n in ("blade", "tilt")}
            aim = lambda f: way(smooth(track["blade"], f), smooth(track["tilt"], f))
            edge = R.unit(R.sub(aim(calm[1] + 1), aim(calm[1])))
            for f in range(calm[1], calm[0] - 1, -1):
                edge = pins[f] = R.unit(carried(aim(f + 1), aim(f)).turn(edge))
        return self.sweep(rows, pins)

    def guard(self, frame, ease=None, turns=0, **changes):
        """As in Heavy, for a home whose right fist is a CF: ends with whichever edge is nearer."""
        hand, last = self.home["right"], self.tracks["right"][-1][1] if frame else None
        if last:
            over = hand * R.rz(pi)
            changes["right"] = min((hand, over), key=lambda h: R.quat_angle(h.quat(), last.quat()))
        return super().guard(frame, ease, turns, **changes)

    def feet(self, *keys):
        for f, right, left, *ease in keys:
            self.key(f, ease[0] if ease else "inout", right_foot=right, left_foot=left)

    def hands(self, *keys):
        """(frame, where the left fist is on the shaft)"""
        for f, at in keys:
            self.key(f, "inout", grip_at=at)

    def looks(self, *keys):
        for f, up, *ease in keys:
            self.key(f, ease[0] if ease else "inout", head=(up, 0, 0))

    def free(self, f, way, aim, slide=0.3, ease="inout"):
        """The left hand off the staff."""
        self.key(f, ease, grip=0, left=fist("left", way, aim, None, slide))

    def times(self, **marks):
        for name, f in marks.items():
            self.mark(name, f)


def q():
    """Healing Rain: the head draws a slow crescent over the floor, then he stands up under it and holds it to the sky."""
    c = Cast("q", 88)
    c.flow({
        10: dict(yaw=-72, lean=16, side=-5, y=-1.15, z=0.3, arm=20, lift=-42, blade=-62, tilt=-12, slide=0.1),
        19: dict(yaw=-34, lean=22, side=0, y=-1.35, z=0.0, arm=16, lift=-40, blade=-14, tilt=-13, slide=0.2),
        26: dict(yaw=-6, lean=26, y=-1.4, z=-0.2, arm=12, lift=-36, blade=0, tilt=-14, slide=0.3, inn=0),
        28: dict(yaw=-2, lean=18, y=-1.1, lift=-16, tilt=0, slide=0.5, inn=0),
        30: dict(lean=4, y=-0.5, arm=4, lift=26, tilt=42, slide=0.7, inn=4),
        32: dict(yaw=6, lean=-12, y=-0.1, z=-0.6, arm=6, lift=62, tilt=86, slide=0.7, inn=14),
        36: dict(yaw=6, lean=-18, y=-0.05, lift=68, tilt=97),
        54: dict(yaw=2, lean=-14, y=-0.2, z=-0.55, arm=6, lift=68, blade=0, tilt=93, slide=0.6, inn=8)})
    c.key(4, "linear", grip=1)
    c.free(10, (-0.7, -0.35, -0.6), (-0.5, 0, -1), 0.3)
    c.free(18, (-0.9, -0.3, -0.35), (-0.5, 0, -1), 0.3)
    c.free(27, (-0.7, -0.55, -0.5), (-0.5, 0, -1), 0.3)
    c.free(33, (-0.85, 0.55, -0.2), (-0.6, 0.8, -0.2), 0.6)
    c.free(56, (-0.95, 0.35, -0.25), (-0.6, 0.8, -0.2), 0.5)
    c.hands((27, -1.0), (60, -1.0), (84, LEAD))
    c.key(74, "inout", grip=1)
    c.feet((2, RIGHT, LEFT), (10, (1.0, 1.0, 0, -60), (-0.9, -1.2, 0, 0)), (25, (1.0, 1.0, 0, -60), (-0.9, -1.2, 0, 0)),
           (32, (0.75, 0.5, 0, -30), (-0.6, -1.5, 0, 0)), (56, (0.75, 0.5, 0, -30), (-0.6, -1.5, 0, 0)))
    c.looks((24, 6), (33, -26), (56, -20))
    c.times(windup=11, scoop=14, trail_on=28, hit1=32, trail_off=38, recover=54)
    c.guard(88, "inout")
    return c


def e():
    """Bubble Shell: once round to the right low over the floor, folded up small, then the staff is driven into the ground at
    arm's length and the free palm goes out."""
    c = Cast("e", 90)
    c.flow({
        7: dict(yaw=-20, lean=10, y=-0.95, z=0.1, arm=24, lift=-34, blade=34, tilt=4, slide=0.1),
        12: dict(yaw=-70, lean=8, y=-0.5, z=0.0, arm=0, lift=-26, blade=-50, tilt=-8, slide=0.5),
        20: dict(yaw=-250, lean=6, y=-0.45, arm=-10, lift=-18, blade=-250, tilt=-4, slide=0.6),
        25: dict(yaw=-335, lean=16, y=-0.5, arm=20, lift=0, blade=-330, tilt=40, slide=0.1),
        29: dict(yaw=-372, lean=16, y=-0.65, z=0.1, arm=20, lift=34, blade=-360, tilt=84, slide=0.0),
        31: dict(yaw=-376, lean=8, y=-0.55, arm=6, lift=38, blade=-360, tilt=88, slide=0.2),
        34: dict(yaw=-378, lean=8, side=0, y=-1.1, z=-0.5, arm=-28, lift=-14, tilt=90, slide=0.6),
        38: dict(yaw=-380, lean=11, y=-1.3, lift=-8, tilt=90),
        56: dict(yaw=-379, lean=9, x=0, y=-1.22, z=-0.5, arm=-28, lift=-10, blade=-360, tilt=90, slide=0.6, inn=0)})
    c.key(6, "linear", grip=1)
    c.free(12, (-0.95, 0.05, 0.1), (-1, 0, 0), 0.4)
    c.free(20, (-0.95, 0.1, 0.1), (-1, 0, 0), 0.4)
    c.free(28, (0.55, -0.1, -0.85), (0, 0.8, -0.6), -0.2)
    c.free(34, (-0.95, 0.2, -0.4), (0, 1, -0.2), 0.7, "in")
    c.free(56, (-0.95, 0.1, -0.4), (0, 1, -0.2), 0.6)
    c.free(70, (-0.2, -0.2, -0.95), (0, 1, -0.2), 0.3)
    c.key(82, "inout", grip=1)
    c.hands((70, -0.9), (90, LEAD))
    c.feet((2, RIGHT, LEFT), (8, (0.95, 0.8, 0, -50), (-0.8, -1.0, 0, 0)))
    c.key(9, ride=0)
    c.key(13, "inout", ride=1, right_foot=(1.1, 0.7, 0.55, 0), left_foot=(-1.1, -0.7, 0.55, 0))
    c.key(26, ride=1, right_foot=(1.1, 0.5, 0.8, 0), left_foot=(-1.0, -0.8, 0.8, 0))
    c.key(33, "inout", ride=0, right_foot=(1.35, 0.7, 0, -45), left_foot=(-1.1, -1.7, 0, 10))
    c.feet((58, (1.35, 0.7, 0, -45), (-1.1, -1.7, 0, 10)))
    c.looks((28, 12), (34, -2), (56, 0))
    c.times(windup=5, swirl=10, trail_on=27, hit1=34, trail_off=37, recover=56)
    c.guard(90, "inout", turns=-1)
    return c


def r():
    """Undertow: thrown out over the shoulder like a line, stirred, and hauled in with his whole weight hanging on it."""
    c = Cast("r", 96)
    c.flow({
        6: dict(yaw=-52, lean=-4, y=-0.6, z=0.3, arm=30, lift=30, blade=-10, tilt=80, slide=0.0, inn=6),
        12: dict(yaw=-56, lean=-14, y=-0.7, z=0.5, arm=24, lift=74, blade=0, tilt=142, slide=0.1, inn=10),
        14: dict(yaw=-44, lean=-8, z=0.2, lift=72, tilt=138),
        16: dict(yaw=0, lean=12, z=-0.8, arm=12, lift=42, tilt=62, slide=0.6),
        18: dict(yaw=30, lean=24, y=-1.0, z=-1.5, arm=-28, lift=6, tilt=-2, slide=0.7),
        20: dict(yaw=36, lean=27, y=-1.15, z=-1.6, arm=-32, lift=-6, tilt=-14),
        24: dict(yaw=36, blade=26, tilt=-10, lift=-6, arm=-12),
        28: dict(yaw=28, blade=0, tilt=9, lift=10, arm=-28),
        32: dict(yaw=24, blade=-26, tilt=-4, lift=0, arm=-52),
        36: dict(yaw=32, lean=30, y=-1.3, z=-1.7, arm=-32, lift=-10, blade=0, tilt=-16, slide=0.7),
        39: dict(yaw=18, lean=22, y=-1.2, z=-1.2, arm=-18, lift=-10, tilt=-10, slide=0.5),
        41: dict(yaw=-14, lean=2, z=0.0, arm=16, lift=-2, tilt=16),
        43: dict(yaw=-46, lean=-18, y=-0.95, z=0.9, arm=30, lift=16, blade=0, tilt=62, slide=0.2),
        45: dict(yaw=-62, lean=-24, z=1.2, arm=34, lift=30, blade=-10, tilt=104),
        48: dict(yaw=-70, lean=-26, y=-1.1, z=1.3, arm=34, lift=36, blade=-16, tilt=126, slide=0.2),
        62: dict(yaw=-70, lean=-22, side=0, x=0, y=-1.15, z=1.25, arm=34, lift=30, blade=-16, tilt=122, slide=0.2, inn=6)})
    c.hands((3, LEAD), (10, BUTT), (16, BUTT), (30, -0.5), (64, -0.5), (92, LEAD))
    c.key(14, "linear", grip=1)
    c.free(18, (-0.85, 0.15, 0.5), (-1, 0.2, 0.2), 0.4, "linear")
    c.free(34, (-0.9, 0.0, 0.3), (-1, 0.2, 0.2), 0.3)
    c.key(42, "inout", grip=1)
    c.feet((3, RIGHT, LEFT), (11, (0.95, 1.1, 0, -60), (-0.75, -0.9, 0, -5)), (14, (0.95, 1.1, 0, -60), (-0.75, -0.9, 0, -5)),
           (18, (0.95, 0.6, 0, -50), (-0.8, -3.0, 0, 0)), (38, (0.95, 0.6, 0, -50), (-0.8, -3.0, 0, 0)),
           (44, (1.0, 2.3, 0, -60), (-0.7, -1.2, 0, 0)), (64, (1.0, 2.3, 0, -60), (-0.7, -1.2, 0, 0)))
    c.looks((12, 0), (20, 6), (36, 10), (46, 6), (62, 4))
    c.times(windup=9, trail_on=14, hit1=18, whirl=22, hit2=43, trail_off=47, recover=60)
    c.guard(96, "inout")
    return c


def c():
    """Tidal Wave: scooped up from the floor behind him, then the staff is laid across and shoved out with both arms."""
    c = Cast("c", 116)
    c.flow({
        8: dict(yaw=-74, y=-0.8, arm=14, lift=-10, blade=-96, tilt=50, slide=0.6),
        13: dict(yaw=-90, lean=4, side=-4, y=-0.95, z=0.5, arm=20, lift=-18, blade=-148, tilt=6, slide=0.5),
        27: dict(yaw=-104, lean=10, side=-6, y=-1.3, z=0.6, arm=22, lift=-20, blade=-166, tilt=-17, slide=0.4),
        30: dict(yaw=-78, lean=14, y=-1.25, z=0.2, arm=14, lift=-24, blade=-150, tilt=-16, slide=0.5),
        33: dict(yaw=-16, lean=14, side=0, y=-1.0, z=-0.8, arm=-4, lift=-20, blade=-36, tilt=-13, slide=0.7),
        35: dict(yaw=22, lean=4, y=-0.6, z=-1.2, arm=-8, lift=10, blade=0, tilt=18, slide=0.7),
        37: dict(yaw=42, lean=-6, y=-0.4, arm=0, lift=38, blade=44, tilt=50),
        41: dict(yaw=52, lean=-10, y=-0.35, z=-1.2, arm=4, lift=50, blade=76, tilt=58, slide=0.6),
        47: dict(yaw=40, lean=-6, y=-0.5, z=-0.9, arm=10, lift=36, blade=84, tilt=36, slide=0.3),
        55: dict(yaw=4, lean=-10, y=-0.95, z=0.5, arm=10, lift=0, blade=88, tilt=4, slide=-0.3),
        61: dict(yaw=0, lean=-14, y=-1.05, z=0.7, arm=8, lift=-4, blade=90, tilt=0, slide=-0.35),
        63: dict(lean=0, z=0.0, lift=0, slide=-0.1),
        66: dict(yaw=0, lean=30, y=-1.2, z=-1.7, arm=0, lift=8, blade=90, tilt=0, slide=0.7),
        69: dict(yaw=0, lean=34, y=-1.35, z=-1.9, lift=8),
        84: dict(yaw=0, lean=32, side=0, x=0, y=-1.4, z=-1.85, arm=0, lift=5, blade=90, tilt=0, slide=0.65, inn=0)})
    c.key(2, "linear", grip=1)
    c.free(8, (-0.2, -0.1, -0.95), (0, 0.3, -1), 0.2)
    c.key(14, "inout", grip=1)
    c.hands((2, LEAD), (9, BUTT), (36, BUTT), (46, -3.0), (86, -3.0), (108, LEAD))
    c.key(32, "linear", grip=1)
    c.free(36, (-0.95, 0.0, 0.2), (-1, 0.2, 0.2), 0.4, "linear")
    c.free(43, (-0.95, 0.15, 0.1), (-1, 0.2, 0.2), 0.4)
    c.key(54, "inout", grip=1)
    c.feet((4, RIGHT, LEFT), (14, (1.0, 1.2, 0, -75), (-0.8, -1.3, 0, -15)), (27, (1.0, 1.2, 0, -75), (-0.8, -1.3, 0, -15)),
           (34, (0.85, -2.2, 0, 15), (-0.8, 0.2, 0, 30)), (45, (0.85, -2.2, 0, 15), (-0.8, 0.2, 0, 30)),
           (56, (0.9, 1.6, 0, -40), (-0.8, -0.5, 0, 0)), (61, (0.9, 1.6, 0, -40), (-0.8, -0.5, 0, 0)),
           (66, (0.95, 0.6, 0, -30), (-0.8, -3.2, 0, 0)), (86, (0.95, 0.6, 0, -30), (-0.8, -3.2, 0, 0)))
    c.looks((27, 0), (41, -8), (58, 8), (67, 8), (84, 8))
    c.times(windup=13, trail_on=30, hit1=35, gather=47, hit2=66, trail_off=69, recover=82)
    c.guard(116, "inout")
    return c


def x():
    """Moonlit Deluge: the tide is raked in from both sides, lifts him, he holds the staff to the moon, wheels the sea
    together over his head and brings it all down."""
    c = Cast("x", 210)
    c.flow({
        14: dict(yaw=-78, lean=12, side=-5, y=-1.1, z=0.2, arm=0, lift=-30, blade=-88, tilt=-8, slide=0.4),
        20: dict(yaw=-80, lean=14, y=-1.2, arm=-2, blade=-94, tilt=-9),
        36: dict(yaw=50, lean=16, side=5, y=-1.25, z=-0.2, arm=-2, lift=-30, blade=66, tilt=-9, slide=0.4),
        42: dict(yaw=56, lean=16, y=-1.25, arm=2, blade=76, tilt=-8),
        54: dict(yaw=0, lean=28, side=0, y=-1.5, z=0.0, arm=14, lift=0, blade=20, tilt=60, slide=-0.1, inn=10),
        61: dict(yaw=-4, lean=32, y=-1.6, arm=14, lift=8, blade=4, tilt=76, slide=-0.2),
        64: dict(yaw=-6, lean=24, y=-0.8),
        68: dict(yaw=-10, lean=6, y=1.0, arm=8, lift=30, blade=0, tilt=84, slide=0.3, inn=4),
        78: dict(yaw=-16, lean=-14, y=3.7, arm=0, lift=66, tilt=88, slide=0.6, inn=0),
        85: dict(yaw=-20, lean=-20, y=4.2, z=0.0, arm=0, lift=84, blade=0, tilt=90, slide=0.7),
        104: dict(yaw=-20, lean=-20, y=4.5, arm=0, lift=84, tilt=90, slide=0.7),
        112: dict(yaw=-50, lean=-6, y=4.4, arm=-10, lift=44, blade=-50, tilt=46, slide=0.7),
        122: dict(yaw=60, lean=-6, y=4.5, arm=-4, lift=36, blade=70, tilt=34, slide=0.7),
        132: dict(yaw=280, lean=-6, y=4.6, arm=4, lift=40, blade=300, tilt=40, slide=0.6),
        138: dict(yaw=342, lean=-14, y=4.8, arm=8, lift=78, blade=360, tilt=108, slide=0.4, inn=12),
        145: dict(yaw=350, lean=-30, y=5.0, z=0.2, arm=8, lift=114, blade=360, tilt=208, slide=0.25, inn=26),
        150: dict(yaw=350, lean=-32, y=4.9, z=0.2, lift=118, tilt=216, inn=27),
        152: dict(lean=-8, y=3.9, z=-0.3, lift=112, tilt=186, slide=0.4),
        154: dict(lean=28, y=1.3, z=-1.0, lift=72, tilt=88, slide=0.6, inn=16),
        155: dict(lean=40, y=-0.3, arm=4, lift=16, tilt=30, slide=0.7, inn=4),
        156: dict(yaw=364, lean=48, y=-1.35, z=-1.5, arm=8, lift=-42, tilt=-3, slide=0.55, inn=10),
        157: dict(lean=50, y=-1.45, lift=-45, tilt=-3),
        160: dict(yaw=366, lean=51, y=-1.52, z=-1.7, arm=10, lift=-46, tilt=-3, slide=0.35, inn=14),
        166: dict(lean=47, y=-1.45, lift=-42, tilt=0),
        180: dict(yaw=366, lean=50, side=0, x=0, y=-1.5, z=-1.7, arm=10, lift=-46, blade=360, tilt=-3, slide=0.35, inn=14),
        202: {**REST, "yaw": 360 + REST["yaw"], "blade": 360 + REST["blade"]}},
        calm=(108, 151), home=202)
    c.key(3, "linear", grip=1)
    c.free(12, (-0.75, -0.4, -0.6), (-0.6, 0, -1), 0.4)
    c.free(38, (-0.95, -0.15, 0.2), (-1, 0, 0), 0.4)
    c.key(52, "inout", grip=1)
    c.hands((40, -0.7), (72, -0.7), (110, 0.9), (156, 0.9), (166, BUTT), (182, BUTT), (194, LEAD))
    c.key(182, "linear", grip=1)
    c.free(190, (-0.1, -0.3, -0.95), (0, 0.4, -0.9), 0.2)
    c.key(202, "inout", grip=1)
    c.key(57, "linear", grip=1)
    c.free(67, (-0.8, -0.5, -0.4), (-0.6, 0, -1), 0.2)
    c.free(85, (-0.95, 0.0, 0.1), (-1, 0.4, 0), 0.5)
    c.free(106, (-0.95, 0.15, 0.1), (-1, 0.4, 0), 0.5)
    c.free(132, (-0.95, 0.25, 0.1), (-1, 0.4, 0), 0.4)
    c.key(144, "inout", grip=1)
    c.feet((4, RIGHT, LEFT), (13, (1.2, 0.7, 0, -60), (-1.1, -0.9, 0, 0)), (62, (1.2, 0.7, 0, -60), (-1.1, -0.9, 0, 0)))
    c.key(63, ride=0)
    c.key(67, "linear", ride=1, right_foot=(0.7, 0.6, 0.0, -10), left_foot=(-0.7, -0.5, 0.0, 0))
    c.key(85, right_foot=(0.55, 0.7, 0.2, 0), left_foot=(-0.55, -0.5, 1.0, 0))
    c.key(106, right_foot=(0.55, 0.8, 0.3, 0), left_foot=(-0.55, -0.5, 1.1, 0))
    c.key(130, right_foot=(0.7, 0.3, 0.2, 0), left_foot=(-0.7, 0.5, 0.4, 0))
    c.key(149, right_foot=(0.65, 1.2, 0.9, 0), left_foot=(-0.65, 0.8, 1.2, 0))
    c.key(154, ride=1, right_foot=(0.8, 0.4, 0.2, 0), left_foot=(-0.75, -0.6, 0.3, 0))
    c.key(156, "linear", ride=0, right_foot=(0.95, 0.5, 0, -20), left_foot=(-0.85, -2.7, 0, 5))
    c.feet((182, (0.95, 0.5, 0, -20), (-0.85, -2.7, 0, 5)))
    c.looks((20, 0), (58, 14), (85, -24), (106, -22), (124, -8), (146, 10), (158, 14, "linear"), (180, 12))
    c.times(windup=12, trail_on=16, rise=62, hit1=85, wheel=108, fall=150, hit2=156, trail_off=160, recover=178)
    c.guard(210, "inout", turns=1)
    return c


CLIPS = {"q": q, "e": e, "r": r, "c": c, "x": x}
