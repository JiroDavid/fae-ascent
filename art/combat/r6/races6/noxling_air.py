"""The noxling's two blows out of a jump. He does not fall like the others, he hangs there: laid out flat behind a long level
reap that lets the dark fly off its hook, and then under the scythe that hangs behind his head, until it takes him down.
Times are those of src/shared/Data/Kits/noxling.luau.
"""
from clip6 import fist
from heavy6 import way
from noxling_combo import SLIDE, THROWN, Combo
from noxling_home import EDGE, GRIP, REST
from noxling_skills import carry


def air1():
    """Hanging Moon. Coiled over a tucked knee, then hips, arm and haft whip round level and he lies in the air behind them."""
    c = Combo("noxling_air1", 57)
    rows = {
        0: REST,
        6: dict(yaw=-66, lean=2, side=-3, x=0.05, y=-0.2, z=0.25, arm=42, lift=-8, blade=-108, tilt=42, slide=0.35),
        13: dict(yaw=-96, lean=-8, side=-8, x=0.1, y=0.05, z=0.35, arm=18, lift=4, blade=-172, tilt=17, slide=0.5),
        17: dict(yaw=-100, lean=-8, side=-8, y=0.1, z=0.35, arm=14, lift=6, blade=-190, tilt=12, slide=0.5),
        19: dict(yaw=-46, lean=10, side=-2, z=-0.1, arm=12, lift=6, blade=-148, tilt=9, slide=0.6),
        21: dict(yaw=22, lean=38, side=0, y=0.15, z=-0.7, arm=0, lift=4, blade=-52, tilt=4),
        22: dict(yaw=44, lean=46, z=-0.9, arm=2, lift=2, blade=2, tilt=0, slide=0.7),
        23: dict(yaw=60, arm=14, blade=48),
        25: dict(yaw=80, lean=50, arm=32, lift=2, blade=100, tilt=-2),
        29: dict(yaw=94, lean=47, side=8, x=-0.1, y=0.12, z=-0.9, arm=44, lift=2, blade=132, tilt=2, slide=0.7),
        37: dict(yaw=97, lean=42, side=8, y=0.0, z=-0.8, arm=47, lift=0, blade=140, tilt=5, slide=0.62),
        40: dict(yaw=96, lean=40, side=8, x=-0.1, y=-0.04, z=-0.75, arm=47, lift=-1, blade=141, tilt=6, slide=0.6),
        48: dict(yaw=30, lean=16, side=2, y=-0.15, z=-0.3, arm=14, lift=8, blade=42, tilt=40, slide=0.7),
        53: dict(yaw=-14, lean=10, side=0, y=-0.35, z=0, arm=36, lift=-14, blade=-40, tilt=66, slide=0.45),
        57: REST}
    c.sweep(rows, carry(rows, 38, 57, way(231, 0), EDGE))
    c.key(3, ride=0)
    c.key(8, "inout", ride=1)
    c.key(15, right_foot=(0.7, 0.7, 1.0, -20), left_foot=(-0.6, -0.7, 1.4, 0))
    c.key(18, right_foot=(0.7, 0.7, 1.0, -20), left_foot=(-0.6, -0.7, 1.4, 0))
    c.key(23, "inout", right_foot=(0.65, -0.9, 1.6, 10), left_foot=(-0.6, 2.3, 1.4, 20))
    c.key(40, right_foot=(0.65, -0.7, 1.4, 10), left_foot=(-0.6, 2.1, 1.2, 20), ride=1)
    c.key(22, grip_at=GRIP)
    c.key(29, "inout", grip_at=SLIDE)
    c.key(40, grip_at=SLIDE)
    c.key(41, "linear", grip=1, left=THROWN)
    c.key(45, "inout", grip=0, left=THROWN)
    c.key(49, "linear", grip=0, grip_at=GRIP, left=THROWN)
    c.key(17, head=(0, 0, 0))
    c.key(23, "out", head=(-10, 0, 0))
    c.key(40, head=(-6, 0, 0))
    c.mark("windup", 12)
    c.mark("trail_on", 17)
    c.mark("hit1", 22)
    c.mark("trail_off", 29)
    c.mark("recover", 37)
    c.guard(57, "inout")
    return c


def air2():
    """Gravefall. The haft swings up on his left and falls over behind his head, where it hangs and bends him back; then
    he folds shut round it, and the point goes into the ground in front of his feet."""
    c = Combo("noxling_air2", 81)
    c.start_from(air1(), 37)
    down = (0, -1, 0)
    rows = {
        0: dict(yaw=97, lean=42, side=8, x=-0.1, y=0.0, z=-0.8, arm=47, lift=0, blade=-40, tilt=175, slide=0.62, inn=0),
        8: dict(yaw=46, lean=6, side=3, y=0.15, z=-0.3, arm=24, lift=52, blade=-24, tilt=140, slide=0.4, inn=8),
        16: dict(yaw=2, lean=-20, side=0, x=0, y=0.35, z=0.2, arm=8, lift=104, blade=-4, tilt=178, slide=0.45, inn=22),
        23: dict(yaw=-10, lean=-30, y=0.45, z=0.35, lift=112, blade=0, tilt=204, slide=0.5, inn=22),
        27: dict(yaw=-10, lean=-32, y=0.45, z=0.35, lift=114, tilt=208, slide=0.5, inn=22),
        30: dict(yaw=-6, lean=-4, y=0.1, z=-0.2, lift=104, tilt=164, slide=0.65),
        32: dict(yaw=-2, lean=24, y=-0.4, z=-0.7, lift=74, tilt=88, slide=0.7),
        33: dict(lean=34, y=-0.75, lift=48, tilt=42),
        34: dict(yaw=2, lean=40, y=-0.85, z=-1.1, arm=7, lift=14, tilt=2, slide=0.7, inn=12),
        36: dict(lean=43, y=-1.02, z=-1.15, lift=11, tilt=-2),
        52: dict(yaw=3, lean=46, y=-1.12, z=-1.15, arm=7, lift=11, tilt=-2, slide=0.65),
        57: dict(yaw=2, lean=44, x=0, y=-1.08, z=-1.1, arm=7, lift=11, tilt=-1, slide=0.7, inn=8),
        66: dict(yaw=-10, lean=20, y=-0.85, z=-0.4, arm=8, lift=22, blade=-6, tilt=38, slide=0.7, inn=2),
        73: dict(yaw=-24, lean=11, side=0, y=-0.6, z=0.0, arm=32, lift=-10, blade=-40, tilt=66, slide=0.4, inn=0),
        81: REST}
    c.sweep(rows, {23: (0, 1, 0), 27: (0, 1, 0), 34: down, 45: down, **carry(rows, 57, 81, down, EDGE)})
    # one hand throws it over, the other one is already waiting for the haft up there
    c.key(3, "linear", grip=1, grip_at=SLIDE, left=THROWN)
    c.key(8, "inout", grip=0, left=THROWN)
    c.key(12, "linear", grip=0, grip_at=0.6, left=THROWN)
    c.key(19, "inout", grip=1, left=fist("left", (0.1, 1, -0.3), (0, 0.2, -1)))
    c.key(28, grip_at=0.6)
    c.key(34, "inout", grip_at=GRIP)
    c.key(57, grip_at=GRIP)
    c.key(24, ride=1, right_foot=(0.65, 1.5, 1.4, -5), left_foot=(-0.65, 1.1, 1.8, 0))
    c.key(28, right_foot=(0.65, 1.5, 1.4, -5), left_foot=(-0.65, 1.1, 1.8, 0), ride=1)
    c.key(33, "in", ride=0, right_foot=(1.15, -2.7, 0, -10), left_foot=(-1.15, 0.8, 0, 25))
    c.key(58, right_foot=(1.15, -2.7, 0, -10), left_foot=(-1.15, 0.8, 0, 25))
    c.key(24, head=(-12, 0, 0))
    c.key(28, head=(6, 0, 0))
    c.key(35, "out", head=(14, 0, 0))
    c.key(57, head=(10, 0, 0))
    c.mark("windup", 16)
    c.mark("trail_on", 28)
    c.mark("hit1", 34)
    c.mark("trail_off", 39)
    c.mark("recover", 52)
    c.guard(81, "inout")
    return c


CLIPS = {"air1": air1, "air2": air2}
