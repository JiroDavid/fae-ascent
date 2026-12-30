"""The greatsword's two blows of a jump. The code moves the root (it hangs, then dives); here only the body goes round it."""
import skills6
from clip6 import fist
from heavy6 import Heavy
from moves6 import SWORD


def air1():
    """A level haul round him while he lies on the air: coiled up small, then one line from the trailing foot to the tip."""
    c = skills6.begin("air1", 69, SWORD)
    c.key(6, "inout", grip=1)
    c.sweep({
        0: {**skills6.HOME, "blade": -154, "tilt": 47},
        8: dict(yaw=-78, lean=2, side=-8, x=0.1, y=-0.1, z=0.3, arm=22, lift=4, blade=-184, tilt=24, slide=0),
        20: dict(yaw=-106, lean=-6, side=-14, y=0.1, z=0.45, arm=30, lift=6, blade=-212, tilt=8),
        24: dict(yaw=-90, lean=6, side=-8, arm=30, lift=4, blade=-210, tilt=3),
        27: dict(yaw=-22, lean=26, side=0, y=0.15, z=-0.3, arm=8, lift=2, blade=-140, tilt=0, slide=0.4),
        29: dict(yaw=30, arm=0, blade=-48, tilt=-2),
        30: dict(yaw=50, lean=44, side=4, x=0, y=0.2, z=-0.9, arm=2, lift=2, blade=4, tilt=-3, slide=0.7),
        31: dict(yaw=66, arm=16, blade=56),
        33: dict(yaw=88, arm=36, blade=114, tilt=-3),
        37: dict(yaw=102, lean=42, side=12, x=-0.1, y=0.15, z=-0.9, arm=46, lift=0, blade=154, tilt=-1, slide=0.7),
        48: dict(yaw=105, lean=38, side=12, y=0.0, arm=48, lift=-3, blade=162, tilt=-4, slide=0.62),
        57: dict(yaw=44, lean=12, side=2, y=-0.2, z=-0.3, arm=-10, lift=16, blade=168, tilt=40, slide=0.4),
        66: {**skills6.HOME, "blade": 206, "tilt": 47}}, {0: skills6.EDGE, 66: skills6.EDGE})
    c.key(2, ride=0)
    c.key(8, "inout", ride=1, right_foot=(0.7, 0.5, 0.4, 0), left_foot=(-0.6, -0.9, 0.9, 0))
    c.key(20, right_foot=(0.7, 0.9, 0.7, 0), left_foot=(-0.55, -1.2, 1.3, 0))
    c.key(24, right_foot=(0.7, 0.9, 0.7, 0), left_foot=(-0.55, -1.2, 1.3, 0))
    # the legs change over with the hips: the right one tucks up through, the left one is flung out behind
    c.key(31, "inout", right_foot=(0.65, -1.1, 1.2, 0), left_foot=(-0.7, 1.7, 0.9, 0))
    c.key(37, "out", right_foot=(0.65, -1.2, 1.3, 0), left_foot=(-0.75, 1.8, 1.1, 0))
    c.key(48, right_foot=(0.65, -1.0, 1.0, 0), left_foot=(-0.75, 1.6, 0.8, 0), ride=1)
    c.key(37, "out", head=(-8, 0, 0))
    c.key(48, head=(-6, 0, 0), grip=1)
    c.key(57, "inout", grip=0)
    c.key(66, "inout", ride=0)
    c.guard(69, "inout")
    for name, f in dict(windup=16, trail_on=25, hit1=30, trail_off=37, recover=48).items():
        c.mark(name, f)
    return c


def air2():
    """The haul runs on up over his head until the blade hangs down his back; then it goes straight down and stays in the earth."""
    c = Heavy("air2", "greatsword", 105, SWORD)
    c.start_from(air1(), 48)
    c.key(0, grip=1, grip_at=1.0)
    c.sweep({
        0: dict(yaw=105, lean=38, side=12, x=-0.1, y=0.0, z=-0.9, arm=48, lift=-3, blade=-18, tilt=184, slide=0.62, inn=0),
        8: dict(yaw=62, lean=14, side=6, y=0.15, z=-0.4, arm=12, lift=48, blade=-14, tilt=160, slide=0.5, inn=0),
        12: dict(yaw=32, lean=-2, arm=6, lift=84, tilt=168, inn=4),
        17: dict(yaw=0, lean=-16, side=0, x=0, y=0.4, z=0.1, arm=8, lift=104, blade=0, tilt=186, slide=0.4, inn=36),
        30: dict(yaw=-10, lean=-32, y=0.5, z=0.3, lift=122, tilt=230, slide=0.4, inn=38),
        36: dict(yaw=-10, lean=-30, y=0.45, z=0.25, lift=122, tilt=228, inn=38),
        38: dict(yaw=-6, lean=-10, y=0.2, z=-0.1, lift=116, tilt=204),
        40: dict(lean=20, y=-0.4, z=-0.7, lift=94, tilt=136, slide=0.7),
        41: dict(lean=32, lift=66, tilt=86),
        42: dict(yaw=2, lean=42, y=-1.0, z=-1.2, lift=30, tilt=28),
        43: dict(yaw=4, lean=48, y=-1.25, z=-1.4, arm=14, lift=0, tilt=-17, slide=0.7, inn=30),
        44: dict(lift=-8, tilt=-25),
        46: dict(yaw=5, lean=48, y=-1.4, z=-1.55, arm=15, lift=-12, tilt=-29, slide=0.6, inn=26),
        52: dict(lean=44, y=-1.3, z=-1.5, lift=-11, tilt=-28),
        68: dict(yaw=5, lean=47, y=-1.4, z=-1.5, arm=15, lift=-13, blade=0, tilt=-29, slide=0.55, inn=26),
        82: dict(yaw=-8, lean=14, y=-0.85, z=-0.6, arm=6, lift=8, blade=6, tilt=48, slide=0.2, inn=14),
        97: skills6.HOME}, {97: skills6.EDGE})
    # the left fist lets go while the right one passes his head, and takes the handle again up there
    c.key(2, grip=1)
    c.key(6, "inout", grip=0)
    c.key(9, left=fist("left", (-0.3, 0.5, -0.9), (0, 0.8, -0.5)))
    c.key(12, grip=0)
    c.key(18, "inout", grip=1)
    c.key(16, "inout", right_foot=(0.65, 0.9, 0.7, 0), left_foot=(-0.65, 0.5, 0.5, 0))
    c.key(30, right_foot=(0.7, 1.4, 1.3, 0), left_foot=(-0.65, 0.9, 0.9, 0))
    c.key(36, right_foot=(0.7, 1.4, 1.3, 0), left_foot=(-0.65, 0.9, 0.9, 0), ride=1)
    c.key(40, "linear", ride=0.6, right_foot=(0.8, 0.9, 0.5, 0), left_foot=(-0.75, -1.2, 0.5, 0))
    c.key(42, "linear", ride=0, right_foot=(0.95, 0.4, 0.1, -15), left_foot=(-0.85, -2.9, 0, 5))
    c.key(46, "out", right_foot=(1.0, 0.7, 0, -25))
    c.key(70, right_foot=(1.0, 0.7, 0, -25), left_foot=(-0.85, -2.9, 0, 5), grip=1)
    c.key(17, head=(-4, 0, 0))
    c.key(34, head=(12, 0, 0))
    c.key(45, "linear", head=(10, 0, 0))
    c.key(68, head=(14, 0, 0))
    c.key(86, "inout", grip=0)
    c.guard(105, "inout")
    for name, f in dict(windup=18, trail_on=37, hit1=43, trail_off=48, recover=68).items():
        c.mark(name, f)
    return c


CLIPS = {"air1": air1, "air2": air2}
