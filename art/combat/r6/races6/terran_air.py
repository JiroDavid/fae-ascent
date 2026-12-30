"""The two blows of a jump of the terran: a cut from high on his right with the shield thrown back against it, and then the
stone falls: the shield is pulled in under him and he comes down on its rim with all he weighs.

The code moves the root (docs/combat/BLOCK_AIR.md), here the body only turns and folds round it."""
from terran_combo import READY, Stone
from terran_home import EDGE, HOME, REST

# he hangs: the legs of HOME a little off the ground
RIGHT, LEFT = (0.85, 0.7, 0.35, -25), (-0.75, -0.45, 0.3, 4)


def air1():
    """Up behind the shoulder with the shield before him, then the hips whip round and the shield flies back."""
    c = Stone("terran_air1", 42)
    c.rows[0] = {**REST, **READY}
    c.swing({
        8: dict(yaw=-66, lean=-12, side=-6, x=0.1, y=-0.1, z=0.3, arm=14, lift=52, blade=-6, tilt=128, slide=0.3,
                gate=62, rise=6, face=4, out=0.2),
        11: dict(yaw=-72, lean=-15, y=0.05, z=0.35, arm=14, lift=60, blade=2, tilt=142, slide=0.4),
        13: dict(yaw=-38, lean=-2, side=-3, z=0.0, arm=10, lift=54, blade=-10, tilt=116, slide=0.5, gate=68, rise=8, face=30),
        15: dict(yaw=16, lean=17, z=-0.4, arm=-6, lift=24, blade=-10, tilt=44, slide=0.7),
        16: dict(yaw=40, lean=24, side=2, y=0.0, z=-0.6, arm=-26, lift=4, blade=0, tilt=2, gate=92, rise=14, face=105, out=0.5),
        17: dict(yaw=54, arm=-20, lift=-12, blade=20, tilt=-22),
        20: dict(yaw=70, lean=31, side=6, y=-0.1, z=-0.75, arm=6, lift=-30, blade=72, tilt=-30, slide=0.6,
                 gate=104, rise=22, face=150, out=0.6),
        27: dict(yaw=73, lean=30, side=6, y=-0.18, z=-0.7, arm=8, lift=-34, blade=80, tilt=-27, slide=0.5,
                 gate=106, rise=14, face=154, out=0.5),
        41: {**REST, **READY}}, {41: EDGE})
    c.key(0, pin=True, right_foot=RIGHT, left_foot=LEFT)
    c.key(9, right_foot=(0.7, -0.9, 1.5, -10), left_foot=(-0.7, 0.9, 0.5, 0))
    c.key(12, right_foot=(0.7, -0.9, 1.5, -10), left_foot=(-0.7, 0.9, 0.5, 0))
    c.key(17, "out", right_foot=(0.8, 1.6, 0.9, 0), left_foot=(-0.6, -1.4, 1.35, 0))
    c.key(27, right_foot=(0.8, 1.5, 0.8, 0), left_foot=(-0.6, -1.3, 1.2, 0), head=(4, 0, 0))
    c.guard(42, "inout", right_foot=RIGHT, left_foot=LEFT)
    return c.when(windup=8, trail_on=12, hit1=16, trail_off=20, recover=27)


def air2():
    """Opens up wide with the shield over his head, tucks it under him as he drops, and lands on its rim."""
    c = Stone("terran_air2", 75).begin(air1(), 26)
    c.swing({
        9: dict(yaw=24, lean=0, side=0, x=0, y=0.2, z=0.1, arm=-50, lift=6, blade=-50, tilt=30, slide=0.4,
                gate=10, rise=50, face=30, tip=10, out=0.5, bank=0),
        18: dict(yaw=14, lean=-16, side=0, y=0.4, z=0.3, arm=-64, lift=34, blade=-80, tilt=60, slide=0.6,
                 gate=-6, rise=82, face=24, tip=20, out=0.7),
        23: dict(yaw=8, lean=8, y=0.35, z=0.1, arm=-80, lift=46, blade=-110, tilt=60, gate=-10, rise=24, face=36, tip=0, out=0, bank=4),
        26: dict(yaw=0, lean=24, y=0.1, z=0.0, arm=-94, lift=48, blade=-140, tilt=58, gate=-18, rise=-34, face=48, out=-0.1, bank=18),
        30: dict(yaw=-16, lean=36, side=4, y=-0.8, z=-0.5, arm=-104, lift=44, blade=-162, tilt=48, slide=0.7,
                 gate=-2, rise=-44, face=58, tip=0, out=0.45, bank=26),
        35: dict(yaw=-18, lean=42, y=-1.02, arm=-106, lift=36, blade=-168, tilt=33, rise=-40, out=0.45),
        48: dict(yaw=-18, lean=40, side=4, y=-1.0, z=-0.5, arm=-102, lift=27, blade=-162, tilt=22, slide=0.55,
                 gate=-2, rise=-42, face=58, tip=0, out=0.4, bank=26),
        60: dict(yaw=-24, lean=16, side=2, y=-0.9, z=-0.1, arm=-50, lift=-8, blade=-90, tilt=34, slide=0.2,
                 gate=0, rise=-28, face=24, out=0.1, bank=6),
        74: {**REST, **READY}}, {74: EDGE})
    c.key(9, right_foot=(0.7, 0.6, 0.9, 0), left_foot=(-0.7, 0.2, 1.1, 0))
    c.key(19, right_foot=(0.8, 1.2, 1.0, 0), left_foot=(-0.8, 0.2, 1.5, 0))
    c.key(26, right_foot=(0.7, -0.6, 1.0, -10), left_foot=(-0.75, -1.3, 1.5, 0))
    c.key(30, "in", right_foot=(1.2, 1.1, 0, -35), left_foot=(-1.15, -1.5, 0, 20))
    c.key(50, right_foot=(1.2, 1.1, 0, -35), left_foot=(-1.15, -1.5, 0, 20), head=(12, 0, 0))
    c.key(20, head=(-12, 0, 0))
    c.key(31, "linear", head=(4, 0, 0))
    c.guard(75, "inout")
    return c.when(windup=18, trail_on=22, hit1=30, trail_off=35, recover=50)


CLIPS = {"air1": air1, "air2": air2}
