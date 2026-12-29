"""The tide staff on the six block body, after the owner's spear film: low wide stance, the whole body goes into the blow,
the left fist runs along the shaft from the head end to the butt end and back, and one blow winds up the next."""
from math import atan2, cos, pi, sin, sqrt

from undra_home import HOME, REST, EDGE, WEAPON, LEAD, stand
from heavy6 import Heavy, smooth, way
from clip6 import fist
import body6 as B
import rigmath as R
from rigmath import clamp

# the left fist behind the right one, for wide swings, and the free arm thrown back off a lunge
BUTT = 1.5
BACK = fist("left", (-0.9, 0.12, 0.25), (-1, 0.2, 0.2), None, 0.35)


def slide(c, *keys):
    """keys: (frame, where the left fist should be on the shaft). It slides on from there to the nearest spot it can reach.
    Needs the sweep before it."""
    found = []
    for f in range(keys[-1][0] + 1):
        pose = c.sample(f)
        torso = R.motion(pose["hips"])
        hold = B.arm(torso, "R", pose["right"])[1]
        joint = hold.back(R.sub(torso.point((-1.5, B.SHOULDER, 0)), hold.p))
        room = sqrt(max(0, 1.999 ** 2 - joint[0] ** 2 - joint[1] ** 2))
        found.append(clamp(clamp(smooth(keys, f), joint[2] - room, joint[2] + room), -3.2, 2.1))
    for f in range(len(found)):
        w = min(2, f, len(found) - 1 - f)
        near = found[f - w:f + w + 1]
        c.key(f, "linear", grip_at=sum(near) / len(near))
    return c


class Tide(Heavy):
    """A Heavy that knows its own rows, so the next blow can begin in exactly the pose this one held."""

    def __init__(self, name, length, before=None, at=0):
        super().__init__(f"undra_{name}", WEAPON, length, HOME)
        if before:
            self.start_from(before, at)
            self.first = before.held(at)
            self.edge_first = R.mul(R.motion(self.first_hips(before, at)).turn(before.sample(at, resolved=False)["right"].y), -1)
        else:
            self.guard(0)
            self.first = dict(REST)
            aim = way(REST["blade"], REST["tilt"])
            self.edge_first = R.unit(R.sub(EDGE, R.mul(aim, R.dot(EDGE, aim))))

    @staticmethod
    def first_hips(before, at):
        return before.sample(at, resolved=False)["hips"]

    def flow(self, rows, turns=0):
        """From the held pose of the blow before through these rows and home."""
        home = {**REST, "yaw": REST["yaw"] + 360 * turns, "blade": REST["blade"] + 360 * turns}
        rows = {0: self.first, **rows, self.length: home}
        self.rows = {n: [(f, r[n]) for f, r in sorted(rows.items()) if n in r] for n in REST}
        self.edge = self.edge_first
        return self.sweep(rows, self.still())

    def still(self):
        """A staff has no edge to lead with: it is only carried along with the way it points, and the little that is
        missing at the end is spread over the whole clip, so it never turns in the fists."""
        aims = [way(smooth(self.rows["blade"], f), smooth(self.rows["tilt"], f)) for f in range(self.length + 1)]
        edges = [self.edge_first]
        for a, b in zip(aims, aims[1:]):
            edges.append(B.carried(a, b).turn(edges[-1]))
        last, aim = R.unit(R.sub(EDGE, R.mul(aims[-1], R.dot(EDGE, aims[-1])))), aims[-1]
        off = atan2(R.dot(last, R.cross(aim, edges[-1])), R.dot(last, edges[-1]))
        off -= pi * round(off / pi)
        out = {}
        for f, (aim, edge) in enumerate(zip(aims, edges)):
            a = off * f / self.length
            out[f] = R.add(R.mul(edge, cos(a)), R.mul(R.cross(aim, edge), sin(a)))
        return out

    def held(self, f):
        row = {n: smooth(track, f) for n, track in self.rows.items()}
        # the same pose with as few whole turns in it as possible
        spare = 360 * round(row["yaw"] / 360)
        row["yaw"] -= spare
        row["blade"] -= spare
        return row

    def hands(self, *keys):
        return slide(self, *keys)

    def feet(self, *keys):
        for f, right, left, *ease in keys:
            self.key(f, ease[0] if ease else "inout", right_foot=right, left_foot=left)
        return self

    def times(self, **marks):
        for name, f in marks.items():
            self.mark(name, f)
        return self


RIGHT, LEFT = HOME["right_foot"], HOME["left_foot"]


def idle():
    """Waves under a boat: the weight rolls from one leg to the other, the head of the staff follows late."""
    c = Heavy("undra_idle", WEAPON, 168, HOME, loop=True)
    c.guard(0)
    c.key(40, "inout", **stand(x=0.0, y=-0.7, z=0.2, lean=2, side=-1.5, yaw=-51, tilt=17, blade=16, lift=-54), head=(2, 3, 0), grip_at=LEAD - 0.1)
    c.key(84, "inout", **stand(x=0.05, y=-0.57, z=0.08, lean=4, side=0, yaw=-47, tilt=11, blade=12, lift=-51), head=(-2, -2, 0), grip_at=LEAD)
    c.key(126, "inout", **stand(x=0.0, y=-0.7, z=-0.06, lean=7, side=1.5, yaw=-45, tilt=15, blade=10, lift=-53), head=(1, -3, 0), grip_at=LEAD + 0.12)
    c.guard(168, "inout")
    return c


def m1_1():
    """Ebb: the head drops away behind his right heel, he steps through and it comes up from the floor to high left."""
    c = Tide("m1_1", 52)
    c.flow({
        5: dict(yaw=-66, lean=2, y=-0.8, z=0.3, arm=24, lift=-26, blade=-32, tilt=44, slide=0.1),
        9: dict(yaw=-88, lean=2, side=-4, y=-0.95, z=0.4, arm=20, lift=-32, blade=-134, tilt=32),
        12: dict(yaw=-90, lean=10, side=-5, y=-1.05, z=0.3, arm=14, lift=-32, blade=-166, tilt=-6, slide=0.2),
        14: dict(yaw=-44, lean=14, z=-0.2, arm=10, lift=-24, blade=-128, tilt=-13, slide=0.4),
        16: dict(yaw=24, lean=15, side=0, arm=-8, lift=-10, blade=-50, tilt=-9, slide=0.6),
        17: dict(yaw=46, lean=14, y=-0.95, z=-1.15, arm=-16, lift=2, blade=0, tilt=2, slide=0.65),
        18: dict(yaw=56, arm=-4, lift=12, blade=40, tilt=18),
        20: dict(yaw=68, lean=2, arm=24, lift=24, blade=82, tilt=38),
        24: dict(yaw=74, lean=-3, side=6, y=-0.75, z=-1.2, arm=42, lift=29, blade=108, tilt=48, slide=0.5),
        34: dict(yaw=76, lean=0, side=7, x=0, y=-0.9, z=-1.2, arm=44, lift=24, blade=113, tilt=42, slide=0.4, inn=0)})
    c.hands((0, LEAD), (5, -0.9), (10, BUTT), (36, BUTT))
    c.feet((3, RIGHT, LEFT), (9, (0.95, 1.05, 0, -65), (-0.75, -1.3, 0, -10)), (16, (0.75, -2.5, 0, 25), (-0.75, -0.1, 0, 10)),
           (22, (0.75, -2.5, 0, 25), (-0.75, 0.5, 0, 55), "out"), (36, (0.75, -2.5, 0, 25), (-0.75, 0.5, 0, 55)))
    c.times(windup=9, trail_on=13, hit1=17, trail_off=20, recover=30)
    c.guard(52, "inout")
    return c


def m1_2():
    """Backwash: out of the coil and flat round to the right, as wide as the staff is long."""
    c = Tide("m1_2", 56, m1_1(), 28)
    c.flow({
        8: dict(yaw=98, lean=8, side=4, y=-1.0, z=-0.8, arm=36, lift=6, blade=150, tilt=16, slide=0.4),
        13: dict(yaw=104, lean=12, y=-1.15, z=-0.6, arm=42, lift=-4, blade=168, tilt=2),
        15: dict(yaw=80, lean=14, z=-0.8, arm=44, lift=-4, blade=158, tilt=-1),
        17: dict(yaw=26, lean=14, arm=36, lift=0, blade=84, tilt=-2, slide=0.55),
        19: dict(yaw=-24, lean=12, side=0, y=-1.0, z=-1.2, arm=18, lift=4, blade=0, tilt=1, slide=0.65),
        20: dict(yaw=-42, arm=6, blade=-42, tilt=2),
        22: dict(yaw=-64, arm=-12, blade=-88, tilt=4),
        26: dict(yaw=-80, lean=10, side=-6, y=-1.0, z=-1.3, arm=-26, lift=8, blade=-118, tilt=7, slide=0.65),
        36: dict(yaw=-83, lean=12, side=-7, x=0.05, y=-1.12, z=-1.3, arm=-28, lift=3, blade=-124, tilt=1, slide=0.55, inn=0)})
    c.hands((4, BUTT), (12, -0.75), (17, -0.75))
    c.key(17, "linear", grip=1, left=BACK)
    c.key(21, "inout", grip=0, left=BACK)
    c.key(36, "linear", grip=0, left=fist("left", (-0.95, 0.0, 0.2), (-1, 0.1, 0.2), None, 0.25))
    c.feet((2, (0.75, -2.5, 0, 25), (-0.75, 0.5, 0, 55)), (12, (0.75, -2.0, 0, 30), (-0.75, 0.6, 0, 60)),
           (18, (0.75, -0.2, 0, -20), (-0.75, -2.6, 0, -25)), (24, (0.85, 0.6, 0, -60), (-0.75, -2.6, 0, -25), "out"),
           (38, (0.85, 0.6, 0, -60), (-0.75, -2.6, 0, -25)))
    c.times(windup=8, trail_on=15, hit1=19, trail_off=22, recover=32)
    c.guard(56, "inout")
    return c


def m1_3():
    """Heel: drawn back along the hip with the left fist far up the shaft, then everything is thrown forward behind it and
    the head goes into the floor."""
    c = Tide("m1_3", 58, m1_2(), 30)
    c.flow({
        8: dict(yaw=-86, lean=0, side=0, y=-0.8, z=-0.3, arm=-60, lift=0, blade=-30, tilt=6, slide=0.1),
        15: dict(yaw=-94, lean=-6, y=-0.95, z=0.25, arm=-62, lift=12, blade=0, tilt=-5, slide=0.0),
        17: dict(yaw=-64, lean=4, z=-0.3, arm=-68, lift=8, tilt=-6, slide=-0.3),
        19: dict(yaw=20, lean=20, z=-1.4, arm=-50, lift=-4, tilt=-8, slide=0.3),
        20: dict(yaw=52, lean=28, y=-1.3, z=-1.8, arm=-54, lift=-8, blade=0, tilt=-9, slide=0.7),
        22: dict(yaw=72, lean=30, y=-1.4, z=-2.0, arm=-72, lift=-9, tilt=-9, slide=0.7),
        27: dict(yaw=72, lean=28, z=-1.9, lift=-8, tilt=-8, slide=0.65),
        37: dict(yaw=72, lean=29, side=0, x=0, y=-1.46, z=-1.9, arm=-72, lift=-8, blade=0, tilt=-8, slide=0.6, inn=0),
        46: dict(yaw=10, lean=12, y=-1.0, z=-0.9, arm=-20, lift=-26, blade=4, tilt=1, slide=0.2)})
    c.hands((0, -0.75), (12, -2.3), (18, -0.6, ))
    c.key(6, "inout", grip=0)
    c.key(12, "inout", grip=1)
    c.key(17, "linear", grip=1, left=BACK)
    c.key(20, "linear", grip=0, left=BACK)
    c.key(37, "linear", grip=0, left=BACK)
    c.feet((2, (0.85, 0.6, 0, -60), (-0.75, -2.6, 0, -25)), (9, (0.8, 1.2, 0, -70), (-0.7, -1.6, 0, -15)),
           (14, (0.8, 1.2, 0, -70), (-0.7, -1.6, 0, -15)), (20, (0.65, -3.5, 0, 5), (-0.65, 0.3, 0, 50)),
           (25, (0.65, -3.5, 0, 5), (-0.65, 0.6, 0, 60), "out"), (39, (0.65, -3.5, 0, 5), (-0.65, 0.6, 0, 60)))
    c.times(windup=9, trail_on=15, hit1=20, trail_off=23, recover=33)
    c.guard(58, "inout")
    return c


def m1_4():
    """Eddy: down on his haunches and once round with the staff over the floor, then the same swing climbs up out of it."""
    c = Tide("m1_4", 71, m1_3(), 31)
    c.flow({
        6: dict(yaw=-10, lean=14, y=-1.0, z=-1.2, arm=-14, lift=-22, blade=-30, tilt=30, slide=0.3),
        11: dict(yaw=-74, lean=8, side=0, y=-1.15, z=-0.8, arm=16, lift=-30, blade=-136, tilt=28, slide=0.2),
        14: dict(yaw=-76, lean=16, y=-1.05, arm=14, lift=-32, blade=-158, tilt=-4),
        16: dict(yaw=-22, lean=18, arm=6, lift=-30, blade=-104, tilt=-10, slide=0.4),
        18: dict(yaw=32, lean=18, arm=-8, lift=-28, blade=-34, tilt=-6, slide=0.6),
        19: dict(yaw=58, lean=18, y=-1.03, z=-0.8, arm=-12, lift=-27, blade=0, tilt=-6, slide=0.65),
        25: dict(yaw=226, lean=14, y=-1.05, arm=-12, lift=-28, blade=172, tilt=-6),
        29: dict(yaw=348, lean=12, y=-0.95, arm=-14, lift=-16, blade=294, tilt=-7),
        31: dict(yaw=404, lean=4, y=-0.7, z=-1.1, arm=-34, lift=10, blade=360, tilt=10, slide=0.7),
        32: dict(yaw=414, arm=-16, lift=20, blade=396, tilt=26),
        34: dict(yaw=428, lean=-4, arm=8, lift=40, blade=440, tilt=46),
        39: dict(yaw=436, lean=-8, side=7, y=-0.5, z=-1.2, arm=18, lift=52, blade=464, tilt=56, slide=0.7),
        51: dict(yaw=438, lean=-5, side=8, x=0, y=-0.65, z=-1.2, arm=20, lift=46, blade=470, tilt=50, slide=0.6, inn=0)}, turns=1)
    c.key(3, "linear", grip=0, left=BACK)
    c.key(10, "inout", grip=1)
    c.hands((3, BUTT), (31, BUTT))
    c.key(31, "linear", grip=1, left=BACK)
    c.key(35, "out", grip=0, left=BACK)
    c.key(53, "linear", grip=0, left=fist("left", (-0.9, 0.0, 0.25), (-1, 0.2, 0.2), None, 0.3))
    c.feet((2, (0.65, -3.5, 0, 5), (-0.65, 0.6, 0, 60)), (11, (0.95, 0.4, 0, -45), (-0.8, -1.4, 0, 0)), (15, (0.95, 0.4, 0, -45), (-0.8, -1.4, 0, 0)))
    c.key(15, ride=0)
    c.key(19, "inout", ride=1, right_foot=(1.35, -0.7, 1.6, 0), left_foot=(-1.3, 0.7, 1.6, 0))
    c.key(27, ride=1, right_foot=(1.35, -0.7, 1.6, 0), left_foot=(-1.3, 0.7, 1.6, 0))
    c.key(33, "inout", ride=0, right_foot=(0.8, -2.5, 0, 25), left_foot=(-0.8, 0.5, 0, 55))
    c.feet((53, (0.8, -2.5, 0, 25), (-0.8, 0.5, 0, 55)))
    c.times(windup=9, trail_on=15, hit1=19, hit2=31, trail_off=35, recover=47)
    c.guard(71, "inout", turns=1)
    return c


def m1_5():
    """Breaker: up on the crest with the staff behind his back, both fists over his head, then the wave falls."""
    c = Tide("m1_5", 84, m1_4(), 44)
    c.flow({
        8: dict(yaw=44, lean=6, side=2, y=-1.0, z=-0.6, arm=14, lift=70, blade=70, tilt=104, slide=0.3, inn=16),
        14: dict(yaw=2, lean=2, side=0, y=-1.05, z=-0.3, arm=8, lift=100, blade=8, tilt=160, slide=0.3, inn=36),
        18: dict(yaw=-10, lean=-14, y=0.6, z=-0.4, lift=112, blade=0, tilt=200),
        23: dict(yaw=-14, lean=-24, y=1.7, z=-0.6, arm=8, lift=118, tilt=218, slide=0.35, inn=38),
        26: dict(yaw=-10, lean=-12, y=1.5, z=-0.9, lift=117, tilt=208),
        28: dict(lean=12, y=0.7, z=-1.3, lift=102, tilt=160, slide=0.7),
        29: dict(lean=22, y=0.2, lift=78, tilt=112),
        30: dict(lean=36, y=-0.6, lift=36, tilt=54),
        31: dict(yaw=4, lean=50, y=-0.95, z=-1.7, arm=14, lift=-22, tilt=2, slide=0.7),
        32: dict(lean=58, y=-1.12, lift=-38, tilt=-3),
        35: dict(yaw=6, lean=62, y=-1.22, z=-1.9, arm=16, lift=-42, tilt=-3, slide=0.6, inn=24),
        39: dict(lean=57, y=-1.1, lift=-38, tilt=-2),
        44: dict(lean=61, y=-1.2, lift=-42, tilt=-3),
        55: dict(yaw=6, lean=62, side=0, x=0, y=-1.22, z=-1.9, arm=16, lift=-42, blade=0, tilt=-3, slide=0.6, inn=24)})
    c.key(9, "inout", grip=1)
    c.hands((4, BUTT), (55, BUTT))
    c.key(55, grip=1)
    c.feet((3, (0.8, -2.5, 0, 25), (-0.8, 0.5, 0, 55)), (11, (0.9, 0.3, 0, -10), (-0.8, 0.3, 0, 20)), (15, (0.9, 0.3, 0, -10), (-0.8, 0.3, 0, 20)),
           (23, (0.75, -0.5, 2.6, 0), (-0.75, 0.9, 2.3, 0)), (27, (0.8, -1.6, 2.0, 0), (-0.75, 0.8, 1.7, 0), "in"),
           (31, (0.9, -3.2, 0, -5), (-0.8, 0.3, 0, 20), "in"), (57, (0.9, -3.2, 0, -5), (-0.8, 0.3, 0, 20)))
    c.key(14, head=(-8, 0, 0))
    c.key(25, "inout", head=(14, 0, 0))
    c.key(35, "linear", head=(14, 0, 0))
    c.key(55, head=(10, 0, 0))
    c.times(windup=18, trail_on=26, hit1=31, trail_off=34, recover=48)
    c.guard(84, "inout")
    return c


def walk():
    """The film's walk: low and level across the hips, the head of the staff ahead of him."""
    from moves6 import stride
    c = stride("undra_walk", 32, dict(
        weapon=WEAPON, home=HOME, across=-0.6, height=-0.85,
        duty=0.36, front=-1.2, back=1.35, heel=0.65, lift=0.5, wide=0.45, high=-0.26, bounce=0.1, sway=0.08,
        lean=6, nod=1, twist=7, turn=-32, roll=2, drag=0.9, dip=0.04, aim=16, rock=3, tip=14, swing=3, grip=LEAD, look=3))
    return slide(c, (0, LEAD), (32, LEAD))


CLIPS = {"idle": idle, "walk": walk, "m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
