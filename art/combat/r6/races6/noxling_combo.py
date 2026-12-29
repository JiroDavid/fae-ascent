"""The noxling's combo with the scythe, after the owner's scythe film (2026-12-29): the haft is dragged round behind the hips,
the blade reaches the target last and hooks through it, and its weight pulls him on round until he stands coiled the other
way. Frames of the blows are those of src/shared/Data/Kits/noxling.luau.
"""
from clip6 import fist
from heavy6 import way
from noxling_home import EDGE, GRIP, HOME, REST, Scythe, stand

# the left fist: close beside the right one when the blade is on his left, and up the haft past it when he pulls
SLIDE, AHEAD = -0.3, -1.3
THROWN = fist("left", (-0.95, 0.05, 0.1), (-1, 0, -0.2), None, 0.25)


def home(c, start, end, turns=0, **mid):
    """Back to the stance as a sweep, so the haft goes round him and not through him. mid: what is different half way."""
    v = {n: row[-1] for n, row in c.last.items()}
    ends = {**REST, "yaw": REST["yaw"] + 360 * turns, "blade": REST["blade"] + 360 * round((v["blade"] - REST["blade"]) / 360)}
    ends["blade"] += mid.pop("round", 0) * 360
    half = (start + end) // 2
    rows = {start: v, end: ends}
    if mid:
        rows[half] = mid
    c.sweep(rows, {end: EDGE})
    c.guard(end, "inout", turns=turns)
    return c


class Combo(Scythe):
    def sweep(self, rows, edges=None):
        self.last = {}
        for _, row in sorted(rows.items()):
            for n, v in row.items():
                self.last.setdefault(n, []).append(v)
        return super().sweep(rows, edges)


def idle():
    """He hangs on the haft; the blade over him nods with every breath."""
    c = Scythe("noxling_idle", 168, loop=True)
    c.key(44, "inout", **stand(y=-0.55, lean=12, tilt=71, lift=-33, side=-1), head=(4, 4, 0))
    c.key(86, "inout", **stand(y=-0.42, lean=7, tilt=77, lift=-28, yaw=-29, blade=-78), head=(-2, -5, 3))
    c.key(128, "inout", **stand(y=-0.53, lean=11, tilt=72, lift=-32, yaw=-34, side=1), head=(3, -2, 0))
    c.guard(168, "inout")
    return c


def walk():
    from moves6 import stride
    return stride("noxling_walk", 32, dict(
        weapon="scythe", home=HOME, across=-0.85, height=-0.42,
        duty=0.35, front=-1.2, back=1.35, heel=0.65, lift=0.5, wide=0.42, high=-0.24, bounce=0.1, sway=0.08,
        lean=9, nod=1.2, twist=7, turn=-8, roll=2.5, drag=1.0, dip=0.04, aim=-28, rock=4, tip=60, swing=4.5, grip=0.9, look=5))


def m1_1():
    """Beckon. The haft falls back past his right side, then the hips haul it round level and it curls up behind his left."""
    c = Combo("noxling_m1_1", 80)
    c.sweep({
        0: REST,
        7: dict(yaw=-64, lean=3, side=-3, y=-0.62, z=0.3, arm=36, lift=-16, blade=-104, tilt=46, slide=0.35),
        16: dict(yaw=-92, lean=-5, side=-7, x=0.15, y=-0.82, z=0.5, arm=22, lift=-4, blade=-168, tilt=20, slide=0.45),
        20: dict(yaw=-97, lean=-6, y=-0.88, z=0.52, arm=20, lift=-2, blade=-186, tilt=14, slide=0.45),
        23: dict(yaw=-40, lean=8, y=-0.9, z=-0.1, arm=16, blade=-144, tilt=11, slide=0.5),
        25: dict(yaw=22, lean=18, side=0, z=-0.7, arm=2, lift=2, blade=-50, tilt=5),
        26: dict(yaw=42, lean=22, z=-0.95, arm=4, lift=-2, blade=2, tilt=0, slide=0.65),
        27: dict(yaw=57, arm=16, blade=50),
        29: dict(yaw=77, y=-1.0, arm=34, blade=106, tilt=-3),
        33: dict(yaw=90, lean=24, side=7, x=-0.1, z=-1.1, arm=46, lift=-4, blade=136, tilt=2, slide=0.65),
        48: dict(yaw=93, lean=26, side=8, y=-1.12, z=-1.1, arm=48, lift=-8, blade=143, tilt=4, slide=0.58),
        54: dict(yaw=92, lean=25, side=8, x=-0.1, y=-1.12, z=-1.08, arm=48, lift=-8, blade=143, tilt=5, slide=0.55)})
    c.mark("windup", 14)
    c.key(15, right_foot=(1.0, 0.85, 0, -50), left_foot=(-0.7, -1.0, 0, 0))
    c.key(25, "inout", right_foot=(0.75, -2.5, 0, 22), left_foot=(-0.7, 0.3, 0, 30))
    c.key(31, "out", left_foot=(-0.75, 0.75, 0, 62))
    c.key(54, right_foot=(0.75, -2.5, 0, 22), left_foot=(-0.75, 0.75, 0, 62), head=(6, 0, 0))
    c.key(26, grip_at=GRIP)
    c.key(33, "inout", grip_at=SLIDE)
    c.key(56, grip_at=SLIDE)
    c.key(33, "out", head=(4, 0, 0))
    c.mark("trail_on", 22)
    c.mark("hit1", 26)
    c.mark("trail_off", 33)
    c.mark("recover", 48)
    home(c, 54, 80, y=-0.75, tilt=34, slide=0.6)
    return c


def m1_2():
    """Exhume. He sinks behind his left heel, turns the edge over and rips it up out of the ground, round and over to the right."""
    c = Combo("noxling_m1_2", 80)
    c.start_from(m1_1(), 48)
    c.sweep({
        0: dict(yaw=93, lean=26, side=8, x=-0.1, y=-1.12, z=-1.1, arm=48, lift=-8, blade=143, tilt=4, slide=0.58),
        9: dict(yaw=104, lean=24, side=7, y=-1.25, z=-0.75, arm=46, lift=-18, blade=158, tilt=2, slide=0.45),
        17: dict(yaw=110, lean=23, side=5, y=-1.35, z=-0.6, arm=44, lift=-24, blade=168, tilt=-4, slide=0.4),
        20: dict(yaw=92, lean=22, y=-1.3, arm=46, lift=-24, blade=164, tilt=-9),
        22: dict(yaw=52, lean=16, z=-0.8, arm=42, lift=-20, blade=124, tilt=-12, slide=0.5),
        24: dict(yaw=0, lean=8, side=0, y=-0.95, arm=18, lift=-4, blade=38, tilt=-4),
        25: dict(yaw=-24, lean=4, y=-0.75, z=-1.1, arm=6, lift=8, blade=-6, tilt=10, slide=0.65),
        26: dict(yaw=-42, arm=-10, lift=17, blade=-46, tilt=25),
        28: dict(yaw=-68, y=-0.6, arm=-30, lift=28, blade=-94, tilt=42),
        33: dict(yaw=-86, lean=-2, side=-7, x=0.1, y=-0.6, z=-1.15, arm=-40, lift=36, blade=-124, tilt=48, slide=0.68),
        48: dict(yaw=-90, lean=0, side=-8, y=-0.74, z=-1.15, arm=-43, lift=31, blade=-132, tilt=42, slide=0.6),
        54: dict(yaw=-90, lean=0, side=-8, x=0.1, y=-0.74, z=-1.15, arm=-43, lift=30, blade=-132, tilt=41, slide=0.58)}, {13: (0, 1, 0)})
    c.key(22, "linear", grip=1, left=THROWN)
    c.key(27, "inout", grip=0, left=THROWN)
    c.key(54, "linear", grip=0, left=fist("left", (-0.95, -0.08, 0.1), (-1, -0.1, -0.2), None, 0.18))
    c.key(30, grip_at=SLIDE)
    c.key(40, "inout", grip_at=GRIP)
    c.key(68, "inout", grip=1)
    c.key(15, right_foot=(0.75, -2.5, 0, 22), left_foot=(-0.75, 0.75, 0, 62))
    c.key(25, "inout", left_foot=(-0.75, -2.5, 0, -22), right_foot=(0.75, 0.2, 0, -30))
    c.key(31, "out", right_foot=(0.8, 0.7, 0, -62))
    c.key(54, left_foot=(-0.75, -2.5, 0, -22), right_foot=(0.8, 0.7, 0, -62))
    c.mark("windup", 14)
    c.mark("trail_on", 21)
    c.mark("hit1", 25)
    c.mark("trail_off", 33)
    c.mark("recover", 48)
    home(c, 54, 80)
    return c


def m1_3():
    """Harrow. Over the head and the point into the ground as far ahead as he gets it, then he throws himself back and
    tears it home to his hip."""
    c = Combo("noxling_m1_3", 104)
    c.start_from(m1_2(), 48)
    c.key(12, "inout", grip=1)
    c.key(43, grip_at=GRIP)
    c.key(50, "inout", grip_at=AHEAD)
    c.key(78, grip_at=AHEAD)
    down = (0, -1, 0)
    c.sweep({
        0: dict(yaw=-90, lean=0, side=-8, x=0.1, y=-0.74, z=-1.15, arm=-43, lift=31, blade=48, tilt=138, slide=0.6, inn=0),
        10: dict(yaw=-46, lean=-8, side=-3, y=-0.45, z=-0.4, arm=-6, lift=72, blade=20, tilt=146, slide=0.35, inn=4),
        18: dict(yaw=-20, lean=-19, side=0, x=0, y=-0.42, z=0.25, arm=8, lift=108, blade=2, tilt=176, slide=0.3, inn=22),
        24: dict(yaw=-16, lean=-25, y=-0.5, z=0.4, lift=116, blade=0, tilt=192, slide=0.3, inn=22),
        26: dict(lean=-12, z=0.0, lift=114, tilt=180, slide=0.5),
        28: dict(lean=16, y=-0.7, z=-0.9, lift=88, tilt=112, slide=0.7),
        29: dict(lean=28, lift=56, tilt=58),
        30: dict(yaw=4, lean=36, y=-1.0, z=-1.6, arm=14, lift=14, tilt=6, slide=0.7),
        33: dict(yaw=6, lean=42, y=-1.2, z=-1.75, arm=16, lift=9, tilt=1, slide=0.65, inn=8),
        41: dict(yaw=4, lean=44, y=-1.28, z=-1.7, arm=14, lift=8, tilt=1, slide=0.7),
        45: dict(yaw=-12, lean=32, y=-1.25, z=-1.1, arm=12, lift=7, tilt=0, slide=0.4, inn=10),
        48: dict(yaw=-48, lean=10, y=-1.0, z=0.0, arm=16, lift=-10, blade=-4, tilt=1, slide=0.1, inn=0),
        50: dict(yaw=-76, lean=-10, side=-4, y=-0.9, z=0.6, arm=10, lift=-26, blade=-10, tilt=8, slide=0.2),
        55: dict(yaw=-90, lean=-19, side=-6, y=-0.88, z=0.85, arm=4, lift=-34, blade=-16, tilt=22, slide=0.2),
        68: dict(yaw=-92, lean=-15, side=-6, y=-1.0, z=0.82, arm=4, lift=-36, blade=-18, tilt=17, slide=0.2),
        74: dict(yaw=-91, lean=-14, side=-6, x=0, y=-1.0, z=0.8, arm=4, lift=-36, blade=-18, tilt=17, slide=0.2, inn=0)},
        {24: (0, 1, 0), 30: down, 41: down, 50: down, 60: down, 74: down})
    c.key(20, head=(-8, 0, 0))
    c.key(33, "linear", head=(12, 0, 0))
    c.key(45, head=(8, 0, 0))
    c.key(55, head=(-4, 0, 0))
    c.key(74, head=(0, 0, 0))
    c.key(4, left_foot=(-0.75, -2.5, 0, -22), right_foot=(0.8, 0.7, 0, -62))
    c.key(15, left_foot=(-0.8, -1.3, 0, 0), right_foot=(0.9, 0.9, 0, -40))
    c.key(22, left_foot=(-0.8, -1.3, 0, 0), right_foot=(0.9, 0.9, 0, -40))
    c.key(29, "in", right_foot=(0.85, -3.0, 0, -5))
    c.key(30, "inout", left_foot=(-0.8, 0.1, 0, 18))
    c.key(43, right_foot=(0.85, -3.0, 0, -5), left_foot=(-0.8, 0.1, 0, 18))
    c.key(50, "inout", right_foot=(0.9, 1.5, 0, -62), left_foot=(-0.8, -1.0, 0, -8))
    c.key(74, right_foot=(0.9, 1.5, 0, -62), left_foot=(-0.8, -1.0, 0, -8))
    c.mark("windup", 14)
    c.mark("trail_on", 25)
    c.mark("hit1", 30)
    c.mark("bite", 30)
    c.mark("hit2", 50)
    c.mark("trail_off", 57)
    c.mark("recover", 68)
    home(c, 74, 104, arm=34, slide=0.4)
    return c


def m1_4():
    """Widow's Turn. The blade swings out behind him and its weight takes him once round, level at the height of a neck."""
    c = Combo("noxling_m1_4", 100)
    c.start_from(m1_3(), 68)
    c.sweep({
        0: dict(yaw=-92, lean=-15, side=-6, x=0, y=-1.0, z=0.82, arm=4, lift=-36, blade=-18, tilt=17, slide=0.2, inn=0),
        9: dict(yaw=-104, lean=0, side=-5, y=-1.05, z=0.5, arm=30, lift=-22, blade=-90, tilt=16, slide=0),
        18: dict(yaw=-112, lean=4, side=-3, y=-1.12, z=0.3, arm=20, lift=-6, blade=-184, tilt=9, slide=0.4),
        21: dict(yaw=-104, lean=2, y=-0.9, z=0.1, arm=20, lift=0, blade=-194, tilt=8, slide=0.5),
        25: dict(yaw=-30, lean=-6, side=0, y=-0.15, z=-0.5, arm=16, lift=9, blade=-112, tilt=5, slide=0.65),
        29: dict(yaw=80, lean=-8, y=-0.05, z=-0.7, arm=14, lift=12, blade=34, tilt=5, slide=0.7),
        34: dict(yaw=250, lean=-8, y=-0.1, arm=14, lift=12, blade=216, tilt=5),
        38: dict(yaw=392, lean=2, y=-0.3, z=-0.9, arm=10, lift=6, blade=362, tilt=2, slide=0.7),
        40: dict(yaw=426, lean=10, arm=26, lift=0, blade=430, tilt=-2),
        43: dict(yaw=448, lean=20, side=7, y=-1.2, z=-1.1, arm=42, lift=-6, blade=484, tilt=-1, slide=0.65),
        48: dict(yaw=455, lean=24, side=8, y=-1.38, arm=47, lift=-9, blade=498, tilt=3, slide=0.6),
        64: dict(yaw=456, lean=26, side=8, y=-1.46, z=-1.1, arm=48, lift=-11, blade=500, tilt=5, slide=0.55),
        70: dict(yaw=455, lean=25, side=8, x=-0.1, y=-1.44, z=-1.08, arm=48, lift=-11, blade=500, tilt=5, slide=0.55, inn=0)})
    c.key(4, grip_at=AHEAD)
    c.key(12, "inout", grip_at=GRIP)
    c.key(38, grip_at=GRIP)
    c.key(45, "inout", grip_at=SLIDE)
    c.key(70, grip_at=SLIDE, head=(6, 0, 0))
    c.key(38, head=(0, 0, 0))
    c.key(2, right_foot=(0.9, 1.5, 0, -62), left_foot=(-0.8, -1.0, 0, -8))
    c.key(20, right_foot=(0.95, 1.1, 0, -62), left_foot=(-0.8, -1.1, 0, -8), ride=0)
    c.key(25, "inout", ride=1, right_foot=(1.0, -0.3, 0, 0), left_foot=(-0.9, 0.35, 0.5, 0))
    c.key(37, ride=1, right_foot=(1.0, 0.3, 0.1, 0), left_foot=(-0.95, -0.2, 0.4, 0))
    c.key(42, "inout", ride=0, right_foot=(0.85, -2.7, 0, 20), left_foot=(-0.85, 0.6, 0, 60))
    c.key(70, right_foot=(0.85, -2.7, 0, 20), left_foot=(-0.85, 0.6, 0, 60))
    c.mark("windup", 8)
    c.mark("trail_on", 24)
    c.mark("hit1", 38)
    c.mark("trail_off", 45)
    c.mark("recover", 62)
    home(c, 70, 100, turns=1, y=-0.8, tilt=36, slide=0.6)
    return c


def m1_5():
    """Last Rites. He rises off the ground with the scythe hung back over his shoulder, waits there, and comes down with it:
    from high on the right through to low on the left, until the point is in the ground."""
    c = Combo("noxling_m1_5", 126)
    c.start_from(m1_4(), 62)
    c.key(10, grip_at=SLIDE)
    c.key(20, "inout", grip_at=GRIP)
    c.sweep({
        0: dict(yaw=96, lean=26, side=8, x=-0.1, y=-1.46, z=-1.1, arm=48, lift=-11, blade=140, tilt=5, slide=0.55, inn=0),
        11: dict(yaw=46, lean=8, side=2, y=-0.95, z=-0.6, arm=26, lift=34, blade=168, tilt=32, slide=0.05, inn=17),
        14: dict(yaw=20, arm=0, lift=66, blade=190, slide=0.05),
        20: dict(yaw=-16, lean=-10, side=-2, x=0, y=-0.7, z=0.0, arm=-4, lift=84, blade=196, tilt=38, slide=0.1, inn=12),
        27: dict(yaw=-38, lean=-16, side=-4, y=0.3, z=0.1, arm=-8, lift=98, blade=208, tilt=36, slide=0.35, inn=4),
        35: dict(yaw=-46, lean=-20, y=1.15, z=0.0, lift=104, blade=213, tilt=28),
        40: dict(yaw=-50, lean=-23, side=-5, y=1.3, z=-0.1, lift=106, blade=215, tilt=22, slide=0.35, inn=4),
        42: dict(yaw=-36, lean=-12, y=1.1, z=-0.5, lift=100, blade=226, tilt=40),
        44: dict(yaw=0, lean=16, side=0, y=0.1, z=-1.2, arm=2, lift=66, blade=284, tilt=62, slide=0.65, inn=10),
        45: dict(yaw=22, lean=28, y=-0.55, arm=2, lift=32, blade=338, tilt=38),
        46: dict(yaw=40, lean=34, y=-1.05, z=-1.7, arm=0, lift=8, blade=368, tilt=2, slide=0.7, inn=0),
        47: dict(yaw=54, lean=38, y=-1.25, arm=12, lift=2, blade=396, tilt=-4),
        50: dict(yaw=74, lean=40, side=6, y=-1.4, z=-1.85, arm=26, lift=-1, blade=426, tilt=0, slide=0.65),
        56: dict(yaw=74, lean=37, side=6, y=-1.34, z=-1.8, arm=27, lift=1, blade=428, tilt=2),
        78: dict(yaw=75, lean=41, side=7, y=-1.46, z=-1.8, arm=27, lift=-1, blade=429, tilt=1, slide=0.6),
        84: dict(yaw=74, lean=40, side=7, x=0, y=-1.44, z=-1.78, arm=27, lift=-1, blade=429, tilt=1, slide=0.6, inn=0)})
    c.key(20, head=(-6, 0, 0))
    c.key(40, head=(10, 0, 0))
    c.key(50, "linear", head=(12, 0, 0))
    c.key(84, head=(12, 0, 0))
    c.key(3, right_foot=(0.85, -2.7, 0, 20), left_foot=(-0.85, 0.6, 0, 60))
    c.key(17, right_foot=(0.9, 0.3, 0, -30), left_foot=(-0.85, -0.6, 0, 10))
    c.key(21, right_foot=(0.9, 0.3, 0, -30), left_foot=(-0.85, -0.6, 0, 10))
    c.key(38, "inout", right_foot=(0.6, 0.9, 1.6, -20), left_foot=(-0.55, 0.2, 2.1, 0))
    c.key(42, right_foot=(0.7, 0.2, 1.7, -10), left_foot=(-0.6, 0.6, 1.8, 0))
    c.key(46, "in", right_foot=(0.85, -3.2, 0, 8), left_foot=(-0.8, 0.0, 0, 30))
    c.key(51, "out", left_foot=(-0.8, 0.45, 0, 48))
    c.key(86, right_foot=(0.85, -3.2, 0, 8), left_foot=(-0.8, 0.45, 0, 48))
    c.mark("windup", 27)
    c.mark("trail_on", 41)
    c.mark("hit1", 46)
    c.mark("trail_off", 55)
    c.mark("recover", 76)
    home(c, 84, 126, y=-0.8, tilt=36, slide=0.5)
    return c


CLIPS = {"idle": idle, "walk": walk, "m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
