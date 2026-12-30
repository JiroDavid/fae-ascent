"""The two blows of a jump with the tide staff. The code moves the root, here is only the body round it.
Times are those of the kit (src/shared/Data/Kits/undra.luau)."""
from undra_combo import Tide, BACK, BUTT, LEAD
from clip6 import fist


def air1():
    """Spindrift: coiled behind the right shoulder, whipped round at full stretch and stopped dead ahead, so the water flies on."""
    c = Tide("air1", 51)
    c.flow({
        5: dict(yaw=-68, lean=0, y=-0.2, arm=20, lift=-4, blade=-46, tilt=52, slide=0.3),
        10: dict(yaw=-96, lean=-8, side=-6, y=0.15, z=0.2, arm=14, lift=24, blade=-128, tilt=46, slide=0.7),
        14: dict(yaw=-104, lean=-12, side=-8, y=0.25, z=0.25, arm=10, lift=30, blade=-152, tilt=32, slide=0.7),
        16: dict(yaw=-70, lean=-4, z=0.1, arm=4, lift=26, blade=-138, tilt=25, slide=0.7),
        18: dict(yaw=6, lean=10, side=0, arm=-24, lift=16, blade=-74, tilt=13, slide=0.6),
        20: dict(yaw=62, lean=18, y=0.2, z=-0.6, arm=-62, lift=6, blade=0, tilt=2, slide=0.7),
        22: dict(yaw=70, lean=20, arm=-68, lift=4, blade=3, tilt=0),
        24: dict(blade=0, tilt=1),
        35: dict(yaw=66, lean=16, side=0, x=0, y=0.05, z=-0.5, arm=-68, lift=1, blade=0, tilt=-3, slide=0.6, inn=0)})
    # the free palm is held out at the foe and torn back as the staff comes round
    c.key(1, "linear", grip=1)
    c.key(5, "inout", grip=0, left=fist("left", (0.1, -0.1, -1), (0, 0.3, -1), None, 0.2))
    c.key(11, "inout", left=fist("left", (-0.15, 0.1, -1), (0, 0.8, -0.6), None, 0.4))
    c.key(15, left=fist("left", (-0.15, 0.1, -1), (0, 0.8, -0.6), None, 0.4))
    c.key(19, "inout", left=BACK)
    c.key(42, "inout", grip=0, left=fist("left", (-0.2, -0.4, -0.9), (0.1, 0.6, -0.8)))
    c.key(35, "linear", grip=0, left=fist("left", (-0.9, 0.05, 0.3), (-1, 0.2, 0.2), None, 0.3))
    c.key(1, ride=0)
    c.key(7, "inout", ride=1, right_foot=(0.65, 0.5, 0.5, 0), left_foot=(-0.65, -0.5, 0.7, 0))
    c.key(14, "inout", right_foot=(0.7, 1.0, 0.5, 0), left_foot=(-0.65, -1.0, 1.1, 0))
    c.key(21, "inout", right_foot=(0.65, -1.5, 1.5, 0), left_foot=(-0.7, 2.1, 0.9, 0))
    c.key(35, "inout", right_foot=(0.65, -1.1, 1.1, 0), left_foot=(-0.7, 1.7, 0.7, 0))
    c.key(48, "inout", ride=0)
    c.times(hit1=20)
    c.guard(51, "inout")
    return c


def air2():
    """Shorebreak: hung on the staff high over the head, then body and staff fold down and the head breaks on the ground."""
    c = Tide("air2", 78, air1(), 34)
    c.flow({
        6: dict(yaw=36, lean=6, y=0.1, z=-0.3, arm=-30, lift=48, blade=0, tilt=60, slide=0.7, inn=0),
        13: dict(yaw=-14, lean=-14, y=0.35, z=0.0, arm=6, lift=76, tilt=106, slide=0.7, inn=26),
        20: dict(yaw=-24, lean=-26, side=-3, y=0.45, z=0.2, arm=8, lift=80, tilt=136, slide=0.7, inn=38),
        25: dict(yaw=-24, lean=-28, y=0.45, z=0.2, lift=82, tilt=141),
        28: dict(yaw=-14, lean=-6, y=0.2, z=-0.2, lift=76, tilt=126, slide=0.7),
        31: dict(yaw=0, lean=24, side=0, y=-0.5, z=-0.9, arm=6, lift=48, tilt=72, inn=16),
        34: dict(yaw=14, lean=38, y=-1.2, z=-1.3, arm=2, lift=-28, tilt=-3, slide=0.7, inn=3),
        35: dict(lean=42, y=-1.32, lift=-32, tilt=-5),
        38: dict(yaw=16, lean=44, y=-1.4, lift=-34, tilt=-5, slide=0.7),
        54: dict(yaw=16, lean=41, side=0, x=0, y=-1.34, z=-1.35, arm=2, lift=-32, blade=0, tilt=-5, slide=0.68, inn=3)})
    c.key(3, "linear", grip=0)
    c.key(12, "inout", grip=1)
    c.hands((0, 0.95), (29, 0.95), (36, BUTT), (56, BUTT), (72, LEAD))
    c.key(56, "linear", grip=1)
    c.key(62, "inout", grip=0, left=fist("left", (0.0, -0.5, -0.9), (0.1, 0.6, -0.8)))
    c.key(73, "inout", grip=1)
    c.key(13, "inout", ride=1, right_foot=(0.65, 0.9, 0.5, 0), left_foot=(-0.65, 0.5, 1.2, 0))
    c.key(25, "inout", right_foot=(0.7, 2.0, 0.9, 0), left_foot=(-0.7, 1.4, 1.5, 0))
    c.key(30, "inout", ride=1, right_foot=(0.85, 0.5, 0.2, 0), left_foot=(-0.85, -0.7, 0.4, 0))
    c.key(33, "linear", ride=0, right_foot=(1.35, 0.9, 0, -40), left_foot=(-1.2, -2.3, 0, 10))
    c.key(56, right_foot=(1.35, 0.9, 0, -40), left_foot=(-1.2, -2.3, 0, 10))
    c.key(13, "inout", head=(-6, 0, 0))
    c.key(26, "inout", head=(4, 0, 0))
    c.key(56, head=(10, 0, 0))
    c.times(hit1=34)
    c.guard(78, "inout")
    return c


CLIPS = {"air1": air1, "air2": air2}
