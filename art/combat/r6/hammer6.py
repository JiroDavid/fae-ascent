"""The war hammer (forgekin) on the six block body, after the owner's film of a two handed hammer set (2026-12-29):

- both fists on the haft, at rest it lies level across the hips with the head out to his right;
- the head is always late: the hips drag it, it hangs behind him, and then it comes over or round all at once;
- it stops dead in the ground or runs on round him, and he is bent over it until he can lift it again.

The frames of the blows are those of the kit (src/shared/Data/Kits/forgekin.luau), the effects hang on them.
"""
from heavy6 import Heavy, smooth, way
from clip6 import fist

# where the left fist slides to along the haft when the head is on his left: past the right one
SLIDE = -0.7
REST = dict(yaw=-24, lean=5, side=0, x=0.05, y=-0.42, z=0.05, arm=66, lift=-52, blade=-78, tilt=9, slide=0.1, inn=0)


def stand(**changes):
    c = Heavy("rest", "hammer", 2)
    c.sweep({0: {**REST, **changes}, 1: {**REST, **changes}})
    pose = c.sample(0, resolved=False)
    return dict(hips=pose["hips"], right=pose["right"])


HAMMER = {**stand(), "head": (0, 0, 0), "grip": 1, "grip_at": 1.25,
          "left": fist("left", (0.4, -0.7, -0.6), (0.1, 0.6, -0.8)),
          "right_foot": (1.05, 0.7, 0, -38), "left_foot": (-0.85, -0.85, 0, 6)}


THROWN = fist("left", (-0.9, -0.35, 0.25), (-1, -0.4, 0.1), None, 0.25)


def hammer_idle():
    """The weight of the head pulls at him: it sinks, he takes it up again."""
    c = Heavy("forgekin_idle", "hammer", 180, HAMMER, loop=True)
    c.guard(0)
    c.key(48, "inout", **stand(y=-0.52, lean=8, tilt=4, lift=-55, side=-1), head=(3, 3, 0))
    c.key(92, "inout", **stand(y=-0.4, lean=3, tilt=11, lift=-50, yaw=-21), head=(-1, -4, 0))
    c.key(138, "inout", **stand(y=-0.5, lean=7, tilt=5, lift=-54, yaw=-26, side=1), head=(3, -2, 0))
    c.guard(180, "inout")
    return c


def hammer_1():
    """Up over the head until it hangs down his back, then all of him goes down with it, into the floor."""
    c = Heavy("forgekin_m1_1", "hammer", 94, HAMMER)
    c.guard(0)
    c.sweep({
        0: REST,
        8: dict(yaw=-46, lean=6, y=-0.8, z=0.2, arm=44, lift=-28, blade=-66, tilt=48),
        16: dict(yaw=-24, lean=-10, y=-0.4, z=0.3, arm=12, lift=70, blade=-10, tilt=128, slide=0.3, inn=30),
        26: dict(yaw=-14, lean=-24, y=-0.45, z=0.55, arm=8, lift=114, blade=0, tilt=212, slide=0.3, inn=38),
        30: dict(yaw=-10, lean=-14, y=-0.45, z=0.2, arm=8, lift=117, tilt=212, inn=38),
        33: dict(lean=14, y=-0.8, z=-0.8, lift=100, tilt=150, slide=0.65),
        34: dict(lean=28, lift=66, tilt=90),
        35: dict(yaw=4, lean=40, side=0, y=-1.2, z=-1.3, arm=14, lift=16, tilt=28, slide=0.7),
        36: dict(lean=46, y=-1.35, lift=-20, tilt=4),
        39: dict(yaw=6, lean=48, y=-1.4, z=-1.55, arm=16, lift=-26, tilt=2, slide=0.6, inn=24),
        43: dict(lean=43, y=-1.28, z=-1.5, lift=-21, tilt=9),
        48: dict(lean=47, y=-1.38, lift=-26, tilt=2),
        64: dict(yaw=6, lean=48, x=0, y=-1.4, z=-1.55, arm=16, lift=-26, blade=0, tilt=2, slide=0.6, inn=24)})
    c.key(20, head=(-8, 0, 0))
    c.key(39, "linear", head=(14, 0, 0))
    c.key(64, head=(12, 0, 0))
    c.key(24, right_foot=(1.05, 0.7, 0, -38), left_foot=(-0.85, -0.85, 0, 6))
    c.key(35, "in", right_foot=(0.9, -2.9, 0, -5), left_foot=(-0.8, 0.0, 0, 15))
    c.key(40, "out", left_foot=(-0.8, 0.4, 0, 20))
    c.key(66, right_foot=(0.9, -2.9, 0, -5), left_foot=(-0.8, 0.4, 0, 20))
    c.mark("hit1", 36)
    c.guard(94, "inout")
    return c


def hammer_2():
    """Torn out of the ground and back along his right side, then swung up from beside his heel, over his left shoulder."""
    c = Heavy("forgekin_m1_2", "hammer", 90, HAMMER)
    c.start_from(hammer_1(), 58)
    c.sweep({
        0: dict(yaw=6, lean=48, side=0, x=0, y=-1.4, z=-1.55, arm=16, lift=-26, blade=0, tilt=2, slide=0.6, inn=24),
        6: dict(yaw=-30, lean=36, y=-1.2, z=-1.1, arm=14, lift=-34, blade=-50, tilt=-2, slide=0.4),
        14: dict(yaw=-78, lean=22, side=-4, y=-1.15, z=-0.5, arm=22, lift=-46, blade=-138, tilt=-5, slide=0.2, inn=0),
        21: dict(yaw=-92, lean=18, y=-1.3, z=-0.3, arm=26, lift=-46, blade=-164, tilt=-5, slide=0.2),
        24: dict(yaw=-62, lean=20, z=-0.6, arm=20, lift=-44, blade=-150, tilt=-9),
        26: dict(yaw=-24, lean=16, side=0, y=-1.0, arm=14, lift=-36, blade=-104, tilt=-10, slide=0.4),
        28: dict(yaw=16, lean=4, arm=8, lift=-16, blade=-32, tilt=-7),
        29: dict(yaw=34, lean=-3, y=-0.55, z=-1.0, arm=6, lift=2, blade=6, tilt=4, slide=0.6),
        30: dict(yaw=50, lift=22, blade=42, tilt=26),
        32: dict(yaw=70, lift=44, blade=84, tilt=50),
        36: dict(yaw=84, lean=-12, side=6, y=-0.4, z=-1.0, arm=12, lift=58, blade=112, tilt=62, slide=0.6),
        60: dict(yaw=86, lean=-8, side=6, y=-0.58, z=-1.0, arm=14, lift=50, blade=120, tilt=52, slide=0.5)})
    c.key(29, "inout", head=(-6, 0, 0), grip=1, left=THROWN)
    c.key(34, "out", grip=0, left=THROWN)
    c.key(4, right_foot=(0.9, -2.9, 0, -5), left_foot=(-0.8, 0.4, 0, 20))
    c.key(14, "inout", right_foot=(1.0, 0.7, 0, -60), left_foot=(-0.8, -1.2, 0, -10))
    c.key(22, right_foot=(1.0, 0.7, 0, -60), left_foot=(-0.8, -1.2, 0, -10))
    c.key(29, "inout", right_foot=(0.8, -2.2, 0, 25), left_foot=(-0.8, 0.0, 0, 20))
    c.key(35, "out", left_foot=(-0.8, 0.3, 0, 55))
    c.key(62, right_foot=(0.8, -2.2, 0, 25), left_foot=(-0.8, 0.3, 0, 55), head=(-4, 0, 0), grip=0,
          left=fist("left", (-0.95, -0.2, 0.05), (-1, -0.3, 0), None, 0.1))
    c.key(76, "inout", grip=1)
    c.mark("hit1", 29)
    c.guard(90, "inout")
    return c


def hammer_3():
    """It falls down behind his left side, scrapes the ground and comes round level to the right, as wide as he can make it."""
    c = Heavy("forgekin_m1_3", "hammer", 92, HAMMER)
    c.start_from(hammer_2(), 54)
    c.sweep({
        0: dict(yaw=86, lean=-8, side=6, x=0, y=-0.57, z=-1.0, arm=14, lift=51, blade=119, tilt=54, slide=0.5, inn=0),
        9: dict(yaw=98, lean=8, y=-0.8, z=-0.8, arm=30, lift=14, blade=150, tilt=24, slide=0.4),
        18: dict(yaw=108, lean=24, side=6, y=-1.3, z=-0.6, arm=40, lift=-26, blade=176, tilt=3, slide=0.35),
        23: dict(yaw=106, lean=24, y=-1.3, arm=42, lift=-28, blade=182, tilt=1),
        26: dict(yaw=74, lean=20, y=-1.2, z=-0.8, arm=40, lift=-20, blade=160, tilt=-2, slide=0.45),
        29: dict(yaw=22, arm=32, lift=-8, blade=66, tilt=-3),
        31: dict(yaw=-18, lean=10, side=0, y=-0.95, z=-1.1, arm=12, lift=0, blade=0, tilt=0, slide=0.65),
        32: dict(yaw=-36, arm=-4, blade=-36),
        34: dict(yaw=-64, arm=-26, blade=-88, tilt=6),
        38: dict(yaw=-90, lean=8, side=-6, y=-0.95, z=-1.2, arm=-44, lift=6, blade=-134, tilt=8, slide=0.65),
        60: dict(yaw=-95, lean=10, side=-8, x=0.1, y=-1.1, z=-1.2, arm=-48, lift=-4, blade=-146, tilt=-4, slide=0.6)})
    off = fist("left", (-0.95, 0.1, -0.2), (-1, 0, -0.2), None, 0.25)
    c.key(0, grip_at=SLIDE)
    c.key(12, "inout", grip=1, grip_at=SLIDE)
    c.key(29, "linear", grip=1, left=off, grip_at=SLIDE)
    c.key(34, "inout", grip=0, left=off)
    c.key(60, "linear", left=fist("left", (-0.95, -0.02, -0.2), (-1, -0.1, -0.2), None, 0.2), grip=0)
    c.key(4, right_foot=(0.8, -2.2, 0, 25), left_foot=(-0.8, 0.3, 0, 55))
    c.key(20, right_foot=(0.8, -2.2, 0, 25), left_foot=(-0.8, 0.3, 0, 55))
    c.key(30, "inout", left_foot=(-0.8, -2.6, 0, -25), right_foot=(0.8, 0.2, 0, -30))
    c.key(37, "out", right_foot=(0.85, 0.8, 0, -65))
    c.key(62, left_foot=(-0.8, -2.6, 0, -25), right_foot=(0.85, 0.8, 0, -65))
    c.mark("hit1", 31)
    c.guard(92, "inout")
    return c


def hammer_4():
    """The hammer throw: he leans away from it, and it takes him round, twice past the front."""
    c = Heavy("forgekin_m1_4", "hammer", 100, HAMMER)
    c.start_from(hammer_3(), 54)
    c.key(0, grip_at=1.25)
    c.key(8, "inout", grip=1)
    c.key(40, grip_at=1.25)
    c.key(48, "inout", grip_at=SLIDE)
    c.key(70, grip_at=SLIDE)
    c.sweep({
        0: dict(yaw=-95, lean=10, side=-8, x=0.1, y=-1.08, z=-1.2, arm=-48, lift=-3, blade=-144, tilt=-3, slide=0.6, inn=0),
        8: dict(yaw=-108, lean=8, side=-4, y=-1.1, z=-0.8, arm=2, lift=-14, blade=-160, tilt=-6, slide=0.3),
        14: dict(yaw=-104, lean=4, side=0, y=-1.0, z=-0.7, arm=12, lift=-12, blade=-164, tilt=-6, slide=0.3),
        18: dict(yaw=-40, lean=-4, y=-0.5, z=-0.6, arm=10, lift=-6, blade=-98, tilt=-2, slide=0.55),
        22: dict(yaw=32, lean=-9, y=-0.12, z=-0.6, arm=10, lift=2, blade=0, tilt=4, slide=0.7),
        28: dict(yaw=146, blade=112, arm=12, tilt=6),
        35: dict(yaw=284, lean=-9, y=-0.1, blade=250, arm=12, lift=2, tilt=2),
        41: dict(yaw=394, lean=0, y=-0.25, z=-0.8, arm=14, lift=-6, blade=360, tilt=-6, slide=0.7),
        43: dict(yaw=424, arm=22, blade=414),
        46: dict(yaw=446, lean=16, side=6, y=-1.2, z=-1.0, arm=38, lift=-12, blade=474, tilt=-6, slide=0.65),
        50: dict(yaw=453, lean=20, side=8, y=-1.35, arm=44, lift=-14, blade=492, tilt=-5),
        68: dict(yaw=455, lean=22, side=8, x=-0.1, y=-1.42, z=-1.0, arm=46, lift=-16, blade=498, tilt=-5, slide=0.5)})
    c.key(2, left_foot=(-0.8, -2.6, 0, -25), right_foot=(0.85, 0.8, 0, -65))
    c.key(15, left_foot=(-0.8, -1.4, 0, 0), right_foot=(0.95, 0.6, 0, -50), ride=0)
    c.key(21, "inout", ride=1, right_foot=(1.0, -0.3, 0, 0), left_foot=(-1.0, 0.3, 0, 0))
    c.key(40, ride=1, right_foot=(1.0, 0.3, 0, 0), left_foot=(-1.0, -0.3, 0, 0))
    c.key(45, "inout", ride=0, right_foot=(0.85, -2.6, 0, 22), left_foot=(-0.85, 0.5, 0, 60))
    c.key(70, right_foot=(0.85, -2.6, 0, 22), left_foot=(-0.85, 0.5, 0, 60), grip=1)
    c.mark("hit1", 22)
    c.mark("hit2", 41)
    c.guard(100, "inout", turns=1)
    return c


def hammer_5():
    """Round and up while he crouches, off the ground with it hanging behind him, and down with everything he weighs."""
    c = Heavy("forgekin_m1_5", "hammer", 128, HAMMER)
    c.start_from(hammer_4(), 60)
    c.key(4, "linear", grip_at=SLIDE)
    c.key(16, "inout", grip_at=1.25)
    c.sweep({
        0: dict(yaw=95, lean=22, side=8, x=-0.1, y=-1.4, z=-1.0, arm=45, lift=-15, blade=136, tilt=-5, slide=0.5, inn=0),
        12: dict(yaw=56, lean=8, side=2, y=-1.0, z=-0.6, arm=24, lift=26, blade=74, tilt=50, slide=0.35, inn=14),
        22: dict(yaw=-4, lean=-6, side=0, x=0, y=-0.75, z=-0.2, arm=8, lift=88, blade=6, tilt=136, slide=0.3, inn=34),
        30: dict(yaw=-12, lean=-10, y=-0.95, z=0.0, lift=108, blade=0, tilt=190, inn=38),
        36: dict(lean=-18, y=0.5, z=-0.2, lift=116, tilt=214),
        42: dict(yaw=-10, lean=-26, y=1.5, z=-0.4, arm=8, lift=119, tilt=226, slide=0.35, inn=38),
        46: dict(yaw=-6, lean=-10, y=1.3, z=-0.7, lift=118, tilt=212),
        49: dict(lean=18, y=0.4, z=-1.1, lift=98, tilt=144, slide=0.7),
        50: dict(lean=32, y=-0.3, lift=64, tilt=86),
        51: dict(yaw=4, lean=44, y=-1.0, z=-1.5, arm=14, lift=14, tilt=24, slide=0.7),
        52: dict(lean=50, y=-1.4, lift=-22, tilt=4),
        55: dict(yaw=6, lean=52, y=-1.5, z=-1.7, arm=16, lift=-28, tilt=3, slide=0.6, inn=24),
        60: dict(lean=45, y=-1.3, z=-1.65, lift=-21, tilt=12),
        66: dict(lean=51, y=-1.48, lift=-28, tilt=3),
        86: dict(yaw=6, lean=52, y=-1.5, z=-1.7, arm=16, lift=-28, blade=0, tilt=3, slide=0.6, inn=24)})
    c.key(26, head=(-10, 0, 0))
    c.key(44, "inout", head=(12, 0, 0))
    c.key(55, "linear", head=(14, 0, 0))
    c.key(86, head=(12, 0, 0))
    c.key(4, right_foot=(0.85, -2.6, 0, 22), left_foot=(-0.85, 0.5, 0, 60))
    c.key(16, right_foot=(0.95, 0.4, 0, -20), left_foot=(-0.9, 0.4, 0, 40))
    c.key(24, left_foot=(-0.9, -0.5, 0, 0), right_foot=(0.95, 0.4, 0, -20))
    c.key(32, left_foot=(-0.9, -0.5, 0, 0), right_foot=(0.95, 0.4, 0, -20))
    c.key(42, "inout", left_foot=(-0.8, 0.9, 2.3, 0), right_foot=(0.85, 0.2, 2.1, 0))
    c.key(47, "in", left_foot=(-0.8, 0.6, 1.8, 0), right_foot=(0.85, -1.2, 1.7, 0))
    c.key(51, "in", right_foot=(0.95, -3.0, 0, -5), left_foot=(-0.85, 0.1, 0, 15))
    c.key(88, right_foot=(0.95, -3.0, 0, -5), left_foot=(-0.85, 0.1, 0, 15))
    c.mark("hit1", 52)
    c.guard(128, "inout")
    return c
