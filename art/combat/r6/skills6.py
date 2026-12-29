"""The greatsword's abilities for the six block body, made from the same swings as the combo (heavy6.py).

- every blow is one straight path: the blade never turns round its own length and never goes round for show;
- both fists hold the handle while it is swung;
- times and marks are those of the kit (src/shared/Data/Kits/cindren.luau).
"""
from clip6 import fist
from heavy6 import Heavy

# the blade on his shoulder, as angles: over the head and down behind him
HOME = dict(yaw=-30, lean=5, side=0, x=0.05, y=-0.42, z=0.1, arm=0, lift=-30, blade=26, tilt=133, slide=0, inn=0)
OPEN = fist("left", (-0.95, 0.12, 0.1), (-1, 0, -0.2), None, 0.25)


# how the edge lies on the shoulder
EDGE = (0.7, -0.5, 0.2)


def begin(name, length, home):
    c = Heavy(name, "greatsword", length, home)
    c.guard(0)
    c.key(0, grip=0, grip_at=1.0)
    return c


def ember_cleave(home):
    """Q. Low and long: a lunge under a level cut that goes from behind his right side all the way round to his left."""
    c = begin("q", 61, home)
    c.key(7, "inout", grip=1)
    c.sweep({
        0: {**HOME, "blade": -154, "tilt": 47},
        7: dict(yaw=-88, lean=2, side=-6, x=0.15, y=-0.95, z=0.45, arm=28, lift=-8, blade=-190, tilt=14, slide=0.0),
        12: dict(yaw=-94, lean=4, side=-6, y=-1.1, z=0.4, arm=28, lift=-8, blade=-200, tilt=2),
        15: dict(yaw=-26, lean=18, side=0, z=-0.7, arm=8, lift=-2, blade=-142, tilt=0, slide=0.4),
        17: dict(yaw=30, arm=0, blade=-46, tilt=0),
        18: dict(yaw=50, lean=26, x=0, y=-1.25, z=-1.5, arm=2, lift=2, blade=6, tilt=0, slide=0.7),
        19: dict(yaw=64, arm=16, blade=56),
        21: dict(yaw=84, arm=36, blade=112, tilt=2),
        26: dict(yaw=96, lean=24, side=8, y=-1.35, z=-1.6, arm=48, lift=-2, blade=144, tilt=2, slide=0.7),
        36: dict(yaw=97, lean=25, side=8, y=-1.4, z=-1.6, arm=49, lift=-5, blade=148, tilt=-2, slide=0.65),
        46: dict(yaw=40, lean=8, side=0, y=-0.8, z=-0.6, arm=20, lift=10, blade=172, tilt=62, slide=0.1),
        56: {**HOME, "blade": 206, "tilt": 47}}, {0: EDGE, 56: EDGE})
    c.key(2, right_foot=home["right_foot"], left_foot=home["left_foot"])
    c.key(9, right_foot=(1.0, 0.85, 0, -50), left_foot=(-0.7, -1.1, 0, 0))
    c.key(17, "inout", right_foot=(0.8, -3.0, 0, 20), left_foot=(-0.75, 0.6, 0, 50))
    c.key(36, right_foot=(0.8, -3.0, 0, 20), left_foot=(-0.75, 0.6, 0, 60), grip=1)
    c.key(44, "inout", grip=0)
    c.guard(61, "inout")
    for name, f in dict(windup=9, trail_on=12, step=13, hit1=18, trail_off=26, recover=35).items():
        c.mark(name, f)
    return c


def furnace_road(home):
    """E. Straight over his head and down into the ground, then he leans on it and shoves the blade on through the earth."""
    c = begin("e", 114, home)
    c.key(12, "inout", grip=1)
    c.sweep({
        0: HOME,
        16: dict(yaw=-16, lean=-12, x=0, y=-0.5, z=0.3, arm=8, lift=96, blade=0, tilt=186, slide=0.3, inn=36),
        32: dict(yaw=-14, lean=-24, y=-0.6, z=0.6, arm=8, lift=116, tilt=226, inn=38),
        38: dict(yaw=-12, lean=-20, y=-0.55, z=0.5, lift=118, tilt=224, inn=38),
        40: dict(yaw=-6, lean=4, z=-0.4, lift=108, tilt=176, slide=0.5),
        41: dict(lean=16, lift=92, tilt=132),
        42: dict(lean=27, y=-0.9, z=-1.1, lift=62, tilt=72, slide=0.7),
        43: dict(yaw=4, lean=35, y=-1.05, z=-1.4, arm=14, lift=20, tilt=10, inn=32),
        44: dict(lean=39, y=-1.1, z=-1.55, lift=-4, tilt=-24),
        46: dict(yaw=5, lean=42, y=-1.15, z=-1.65, arm=15, lift=-14, tilt=-34, slide=0.6, inn=26),
        51: dict(lean=40, y=-1.12, z=-1.7, lift=-14, tilt=-33, slide=0.4),
        60: dict(yaw=5, lean=46, y=-1.3, z=-2.9, lift=-12, tilt=-27, slide=0.7),
        74: dict(yaw=5, lean=47, y=-1.35, z=-2.95, arm=15, lift=-13, blade=0, tilt=-28, slide=0.65, inn=26),
        88: dict(yaw=-6, lean=12, y=-0.8, z=-1.2, arm=6, lift=10, blade=6, tilt=52, slide=0.2, inn=14),
        104: HOME}, {0: EDGE, 104: EDGE})
    c.key(4, right_foot=home["right_foot"], left_foot=home["left_foot"])
    c.key(16, right_foot=(0.95, 1.0, 0, -30), left_foot=(-0.8, -1.0, 0, 0))
    c.key(37, right_foot=(0.95, 1.0, 0, -30), left_foot=(-0.8, -1.0, 0, 0))
    c.key(44, "in", right_foot=(0.9, -2.8, 0, -5), left_foot=(-0.8, 0.1, 0, 15))
    c.key(50, right_foot=(0.9, -2.8, 0, -5), left_foot=(-0.8, 0.3, 0, 20))
    c.key(60, "out", right_foot=(0.9, -3.9, 0, -5), left_foot=(-0.8, -0.5, 0, 20))
    c.key(76, right_foot=(0.9, -3.9, 0, -5), left_foot=(-0.8, -0.5, 0, 20), grip=1)
    c.key(28, head=(-8, 0, 0))
    c.key(47, "linear", head=(16, 0, 0))
    c.key(74, head=(18, 0, 0))
    c.key(92, "inout", grip=0)
    c.guard(114, "inout")
    for name, f in dict(windup=17, scrape=35, trail_on=36, step=37, hit1=44, trail_off=54, recover=66).items():
        c.mark(name, f)
    return c


def phoenix_breath(home):
    """R. The blade is planted before him and he kneels to it; then he tears it out and opens both arms like wings."""
    c = begin("r", 113, home)
    c.key(10, "inout", grip=1)
    c.sweep({
        0: HOME,
        9: dict(yaw=-14, lean=-6, x=0, y=-0.4, z=0.1, arm=4, lift=50, blade=0, tilt=60, slide=0.2, inn=26),
        15: dict(yaw=-4, lean=14, y=-0.8, z=0.0, arm=10, lift=12, tilt=-50, inn=26),
        18: dict(yaw=0, lean=18, y=-1.15, z=0.0, arm=12, lift=4, tilt=-84, slide=0.3, inn=26),
        33: dict(yaw=0, lean=22, y=-1.25, z=0.05, arm=12, lift=0, blade=-30, tilt=-86, slide=0.3, inn=26),
        37: dict(yaw=-6, lean=10, y=-0.9, arm=0, lift=6, blade=-80, tilt=-74, inn=10),
        40: dict(yaw=-8, lean=-6, y=0.0, arm=-50, lift=8, blade=-84, tilt=-30, slide=0.5, inn=0),
        42: dict(yaw=-8, lean=-14, y=0.9, z=-0.1, arm=-74, lift=24, blade=-86, tilt=12, slide=0.7),
        46: dict(lean=-20, y=1.4, arm=-84, lift=34, tilt=36),
        54: dict(yaw=-6, lean=-20, y=1.55, z=-0.1, arm=-86, lift=36, blade=-88, tilt=42, slide=0.7),
        66: dict(yaw=-8, lean=-12, y=1.3, arm=-80, lift=26, blade=-94, tilt=36, slide=0.5),
        77: dict(yaw=-14, lean=6, y=-0.35, arm=-56, lift=0, blade=-110, tilt=28, slide=0.2),
        84: dict(yaw=-20, lean=16, y=-1.1, z=0.0, arm=-40, lift=-14, blade=-124, tilt=30, slide=0.1),
        102: {**HOME, "blade": -154, "tilt": 47}}, {0: EDGE, 102: EDGE})
    c.key(31, "linear", grip=1)
    c.key(36, "inout", grip=0)
    c.key(34, left=fist("left", (0.3, 0.0, -1), (0, 0.4, -0.9)))
    c.key(42, "in", left=fist("left", (-0.95, 0.42, 0.1), (-1, 0.4, 0), None, 0.5))
    c.key(54, "out", left=fist("left", (-0.9, 0.58, 0.15), (-1, 0.5, 0), None, 0.5))
    c.key(66, left=fist("left", (-0.95, 0.4, 0.1), (-1, 0.4, 0), None, 0.35))
    c.key(82, left=fist("left", (-0.8, -0.3, -0.4), (-0.6, 0, -1)))
    c.key(3, right_foot=home["right_foot"], left_foot=home["left_foot"])
    c.key(15, right_foot=(0.75, 1.0, 0, -8), left_foot=(-0.75, -1.3, 0, 4))
    c.key(37, right_foot=(0.75, 1.0, 0, -8), left_foot=(-0.75, -1.3, 0, 4), ride=0)
    c.key(41, "linear", ride=1, right_foot=(0.65, 0.4, 0.1, -8), left_foot=(-0.65, -0.6, 0.2, 0))
    c.key(54, right_foot=(0.6, 0.9, 0.5, -8), left_foot=(-0.6, -0.5, 0.9, 0))
    c.key(68, ride=1, right_foot=(0.7, 0.7, 0.3, -15), left_foot=(-0.7, -0.6, 0.4, 0))
    c.key(76, "linear", ride=0, right_foot=(1.0, 0.8, 0, -30), left_foot=(-0.75, -0.95, 0, 6))
    c.key(20, head=(14, 0, 0))
    c.key(35, head=(16, 0, 0))
    c.key(43, "out", head=(-18, 0, 0))
    c.key(64, head=(-14, 0, 0))
    c.key(82, head=(6, 0, 0))
    c.guard(113, "inout")
    for name, f in dict(windup=20, trail_on=36, hit1=42, trail_off=54, recover=66, land=77).items():
        c.mark(name, f)
    return c


def cinderfall(home):
    """C. Off the ground with the blade over his head, bent back like a bow at the top, and straight down through the floor."""
    c = begin("c", 116, home)
    c.key(8, "inout", grip=1)
    c.sweep({
        0: HOME,
        10: dict(yaw=-24, lean=24, x=0, y=-1.35, z=0.1, arm=6, lift=-10, blade=14, tilt=128, slide=0, inn=16),
        14: dict(yaw=-22, lean=22, y=-1.4, lift=0, tilt=126),
        17: dict(yaw=-16, lean=2, y=0.1, z=-0.1, lift=50, tilt=136, inn=26),
        24: dict(yaw=-10, lean=-10, y=3.7, arm=8, lift=102, blade=0, tilt=176, slide=0.3, inn=36),
        34: dict(yaw=-8, lean=-28, y=5.7, z=0, lift=120, tilt=226, inn=38),
        41: dict(yaw=-8, lean=-32, y=5.9, lift=124, tilt=236, slide=0.3, inn=38),
        43: dict(lean=-18, y=5.5, lift=118, tilt=214),
        45: dict(lean=14, y=3.6, z=-0.4, lift=100, tilt=150, slide=0.6),
        46: dict(lean=26, y=2.3, lift=80, tilt=104),
        47: dict(lean=38, y=0.6, lift=48, tilt=50, slide=0.7),
        48: dict(yaw=4, lean=44, y=-1.1, z=-0.9, arm=14, lift=2, tilt=-26, inn=30),
        49: dict(y=-1.3, lift=-10, tilt=-40),
        51: dict(yaw=5, lean=46, y=-1.4, z=-1.0, arm=15, lift=-15, tilt=-44, slide=0.6, inn=26),
        57: dict(lean=42, y=-1.26, lift=-15, tilt=-44),
        74: dict(yaw=5, lean=44, y=-1.35, z=-1.0, arm=15, lift=-16, blade=0, tilt=-44, slide=0.55, inn=26),
        88: dict(yaw=-8, lean=12, y=-0.75, z=-0.4, arm=6, lift=10, blade=6, tilt=48, slide=0.2, inn=14),
        104: HOME}, {0: EDGE, 104: EDGE})
    c.key(3, right_foot=home["right_foot"], left_foot=home["left_foot"])
    c.key(9, right_foot=(0.9, 0.6, 0, -25), left_foot=(-0.75, -0.8, 0, 6))
    c.key(15, right_foot=(0.9, 0.6, 0, -25), left_foot=(-0.75, -0.8, 0, 6), ride=0)
    c.key(18, "linear", ride=1, right_foot=(0.75, 0.6, 0.0, -10), left_foot=(-0.7, -0.5, 0.0, 0))
    c.key(34, right_foot=(0.65, 1.1, 0.8, 0), left_foot=(-0.65, 0.7, 1.1, 0))
    c.key(42, right_foot=(0.65, 1.2, 0.9, 0), left_foot=(-0.65, 0.8, 1.2, 0))
    c.key(46, ride=1, right_foot=(0.8, 0.5, 0.2, 0), left_foot=(-0.75, -0.6, 0.3, 0))
    c.key(48, "linear", ride=0, right_foot=(0.95, 0.9, 0, -20), left_foot=(-0.85, -2.0, 0, 5))
    c.key(76, right_foot=(0.95, 0.9, 0, -20), left_foot=(-0.85, -2.0, 0, 5), grip=1)
    c.key(30, head=(-6, 0, 0))
    c.key(42, head=(14, 0, 0))
    c.key(74, head=(14, 0, 0))
    c.key(92, "inout", grip=0)
    c.guard(116, "inout")
    for name, f in dict(windup=9, leap=16, apex=39, trail_on=42, hit1=48, trail_off=52, recover=72).items():
        c.mark(name, f)
    return c


def falling_sun(home):
    """X. A cut from the ground straight up that takes him with it, the point thrust at the sky, and all of it brought down."""
    c = begin("x", 218, home)
    c.key(12, "inout", grip=1)
    c.sweep({
        0: {**HOME, "blade": 206, "tilt": 47},
        14: dict(yaw=-46, lean=18, x=0.1, y=-1.2, z=0.3, arm=14, lift=-40, blade=182, tilt=6, slide=0.1),
        25: dict(yaw=-50, lean=24, y=-1.45, z=0.35, arm=14, lift=-46, blade=180, tilt=-8),
        29: dict(yaw=-34, lean=20, y=-1.2, z=0.1, arm=12, lift=-40, blade=180, tilt=-34, slide=0.3),
        32: dict(yaw=-10, lean=6, y=-0.2, z=-0.3, arm=8, lift=-14, blade=180, tilt=-120, slide=0.6, inn=14),
        34: dict(yaw=2, lean=-4, y=0.7, arm=8, lift=30, tilt=-192, slide=0.7, inn=24),
        36: dict(yaw=8, lean=-12, y=1.4, z=-0.4, lift=72, tilt=-242, inn=30),
        40: dict(yaw=10, lean=-16, y=2.1, lift=96, tilt=-276, slide=0.6, inn=34),
        52: dict(yaw=2, lean=-4, y=2.6, z=-0.2, lift=66, tilt=-268, slide=-0.2, inn=34),
        61: dict(yaw=-2, lean=4, y=2.5, lift=58, tilt=-268, slide=-0.3, inn=30),
        67: dict(yaw=-14, lean=-8, y=3.1, z=0, arm=0, lift=86, tilt=-270, slide=0.7, inn=0),
        76: dict(yaw=-16, lean=-14, y=3.6, lift=88, tilt=-272, slide=0.7),
        100: dict(yaw=-14, lean=-16, y=4.05, arm=2, lift=88, tilt=-272, slide=0.65, inn=4),
        116: dict(yaw=-10, lean=-28, y=4.1, z=0.2, arm=8, lift=116, tilt=-222, slide=0.3, inn=36),
        129: dict(yaw=-10, lean=-34, y=4.2, z=0.3, lift=124, tilt=-206, inn=38),
        132: dict(yaw=-8, lean=-22, y=4.0, z=0.2, lift=120, tilt=-222),
        135: dict(lean=12, y=2.4, z=-0.4, lift=96, tilt=-290, slide=0.7),
        136: dict(lean=26, y=1.4, lift=74, tilt=-322),
        137: dict(lean=38, y=0.2, lift=42, tilt=-352),
        138: dict(yaw=4, lean=44, y=-1.1, z=-1.2, arm=14, lift=0, tilt=-386, slide=0.7, inn=28),
        139: dict(y=-1.3, lift=-10, tilt=-394),
        141: dict(yaw=5, lean=46, y=-1.4, z=-1.4, arm=15, lift=-15, tilt=-397, slide=0.6, inn=26),
        150: dict(lean=42, y=-1.26, lift=-15, tilt=-396),
        172: dict(yaw=5, lean=45, y=-1.38, z=-1.4, arm=15, lift=-16, blade=180, tilt=-396, slide=0.55, inn=26),
        190: dict(yaw=-8, lean=12, y=-0.75, z=-0.5, arm=6, lift=10, blade=186, tilt=-310, slide=0.2, inn=14),
        206: {**HOME, "blade": 206, "tilt": -227}}, {0: EDGE, 206: EDGE})
    c.key(61, "linear", grip=1)
    c.key(66, "inout", grip=0)
    c.key(56, left=OPEN)
    c.key(67, "in", left=fist("left", (-0.95, 0.1, 0.1), (-1, 0.2, 0), None, 0.5))
    c.key(100, left=fist("left", (-0.95, 0.25, 0.1), (-1, 0.2, 0), None, 0.5), grip=0)
    c.key(113, "inout", grip=1)
    c.key(4, right_foot=home["right_foot"], left_foot=home["left_foot"])
    c.key(14, right_foot=(1.0, 0.9, 0, -45), left_foot=(-0.8, -1.0, 0, 0))
    c.key(30, right_foot=(1.0, 0.9, 0, -45), left_foot=(-0.8, -1.0, 0, 0), ride=0)
    c.key(34, "linear", ride=1, right_foot=(0.75, 0.8, 0.0, -15), left_foot=(-0.7, -0.5, 0.0, 0))
    c.key(48, right_foot=(0.65, 0.4, 0.3, -5), left_foot=(-0.6, -0.5, 1.0, 0))
    c.key(67, right_foot=(0.6, 0.5, 0.2, -5), left_foot=(-0.6, -0.5, 0.9, 0))
    c.key(100, right_foot=(0.6, 0.6, 0.3, -5), left_foot=(-0.6, -0.5, 1.0, 0))
    c.key(128, right_foot=(0.65, 1.2, 0.9, 0), left_foot=(-0.65, 0.8, 1.2, 0))
    c.key(135, ride=1, right_foot=(0.8, 0.5, 0.2, 0), left_foot=(-0.75, -0.6, 0.3, 0))
    c.key(138, "linear", ride=0, right_foot=(0.95, 0.7, 0, -20), left_foot=(-0.85, -2.3, 0, 5))
    c.key(174, right_foot=(0.95, 0.7, 0, -20), left_foot=(-0.85, -2.3, 0, 5), grip=1)
    c.key(24, head=(4, 0, 0))
    c.key(40, head=(-16, 0, 0))
    c.key(67, head=(-22, 0, 0))
    c.key(104, head=(-20, 0, 0))
    c.key(126, head=(10, 0, 0))
    c.key(172, head=(16, 0, 0))
    c.key(194, "inout", grip=0)
    c.guard(218, "inout")
    for name, f in dict(windup=16, trail_on=28, hit1=67, fall=112, hit2=138, trail_off=146, recover=172).items():
        c.mark(name, f)
    return c
