"""Felyn's two blows of a jump: a pinwheel of both paws, and a pounce that lands on all fours.

The code moves the root (he hangs, then falls), here is only the body round it."""
from felyn_home import EDGE, EDGE_LEFT, HOME, REST, WEAPON, Claws

OPEN = 28
# how the pinwheel leaves him, open and with the left paw high: the pounce goes on from here
SPREAD = dict(yaw=352, lean=-10, side=8, x=0, y=0.15, z=-0.35, ra=-84, rl=-22, rs=0.4, rb=0, ru=0, la=52, ll=52, ls=0.6, lb=0, lu=0)


def air1():
    """Pinwheel: the right paw rakes down across him, he goes on round behind it, and the left one tears up out of the turn."""
    c = Claws("felyn_air1", WEAPON, 43, HOME)
    c.guard(0)
    c.rake({
        0: REST,
        7: dict(yaw=-66, lean=-4, side=-10, x=0, y=0.05, z=0.15, ra=-30, rl=62, rs=0.3, rb=-6, ru=12, la=48, ll=-14, ls=0.3, lb=0, lu=4),
        9: dict(yaw=-48, lean=6, ra=-34, rl=54, rs=0.45),
        11: dict(yaw=-4, lean=18, side=0, y=0.1, z=-0.4, ra=-32, rl=32, rs=0.65, rb=0, ru=0, la=64, ll=-18, ls=0.2, lu=0),
        13: dict(yaw=44, lean=24, side=6, z=-0.55, ra=-34, rl=-4, rs=0.7, la=74, ll=-24),
        15: dict(yaw=94, lean=20, side=8, z=-0.4, ra=-22, rl=-32, rs=0.6, la=78, ll=-34, ls=0.2),
        18: dict(yaw=178, lean=10, side=4, z=-0.2, ra=-30, rl=-38, rs=0.3, la=76, ll=-40, ls=0.4),
        20: dict(yaw=236, lean=8, side=0, z=-0.3, ra=-50, rl=-34, rs=0.2, la=76, ll=-28, ls=0.65),
        22: dict(yaw=292, lean=4, side=0, z=-0.45, ra=-70, rl=-28, rs=0.3, la=66, ll=4, ls=0.7),
        24: dict(yaw=330, lean=-4, side=4, z=-0.45, ra=-80, rl=-24, rs=0.4, la=58, ll=36, ls=0.7),
        OPEN: SPREAD},
        {0: EDGE}, {0: EDGE_LEFT})
    c.key(0, ride=0)
    c.key(4, "linear", ride=1)
    c.key(7, "out", right_foot=(0.6, 1.3, 0.6, 0), left_foot=(-0.6, -1.1, 1.0, 0))
    c.key(13, "inout", right_foot=(0.65, -1.3, 1.2, 0), left_foot=(-0.65, 1.8, 0.5, 0))
    c.key(18, right_foot=(0.55, -1.0, 1.3, 0), left_foot=(-0.55, 1.2, 0.8, 0))
    c.key(23, "inout", right_foot=(0.7, 1.9, 0.6, 0), left_foot=(-0.65, -1.2, 1.2, 0))
    c.key(OPEN, right_foot=(0.7, 2.0, 0.6, 0), left_foot=(-0.65, -1.1, 1.1, 0), ride=1)
    c.key(13, head=(6, 0, 0))
    c.key(OPEN, head=(0, 0, 0))
    c.mark("hit1", 13)
    c.mark("hit2", 22)
    c.key(38, "linear", ride=0)
    c.guard(43, "inout", turns=1)
    return c


def air2():
    """Pounce: he hangs bent back like a bow with both claws behind his head, folds, and is down on all fours, the claws in the ground."""
    c = Claws("felyn_air2", WEAPON, 61, HOME)
    c.start_from(air1(), OPEN)
    c.rake({
        0: {**SPREAD, "yaw": -8},
        5: dict(yaw=-4, lean=-8, side=2, y=0.3, z=0, ra=-50, rl=50, rs=0.3, la=34, ll=84, ls=0.5),
        10: dict(yaw=0, lean=-26, side=0, y=0.45, z=-0.1, ra=-12, rl=128, rs=0.5, ru=8, la=12, ll=128, ls=0.5, lu=8),
        16: dict(yaw=0, lean=-34, y=0.5, z=-0.05, ra=-10, rl=144, rs=0.6, ru=12, la=10, ll=144, ls=0.6, lu=12),
        18: dict(lean=-14, y=0.45, rl=138, ll=138),
        20: dict(lean=22, y=0.2, z=-0.5, rl=106, ll=108, rs=0.7, ls=0.7, ru=0, lu=0),
        22: dict(lean=48, y=-0.35, z=-0.9, ra=-6, rl=46, la=6, ll=50),
        24: dict(yaw=0, lean=70, y=-0.8, z=-1.2, ra=-12, rl=-31, rs=0.7, la=12, ll=-31, ls=0.7),
        26: dict(lean=80, y=-1.0, z=-1.25, ra=-20, rl=-29, la=20, ll=-29),
        33: dict(lean=84, y=-1.02, z=-1.0, ra=-50, rl=-28, rs=0.4, la=50, ll=-28, ls=0.4),
        44: dict(yaw=0, lean=81, side=0, x=0, y=-1.0, z=-0.95, ra=-56, rl=-30, rs=0.3, rb=0, ru=0, la=56, ll=-30, ls=0.3, lb=0, lu=0)})
    c.key(0, ride=1)
    c.key(10, "inout", right_foot=(0.6, 1.7, 0.6, 0), left_foot=(-0.6, 1.5, 0.9, 0))
    c.key(16, right_foot=(0.65, 2.1, 0.8, 0), left_foot=(-0.65, 1.8, 1.1, 0), ride=1)
    c.key(20, "linear", right_foot=(0.8, -0.4, 1.0, 0), left_foot=(-0.8, -0.8, 1.2, 0), ride=1)
    c.key(24, "linear", right_foot=(0.95, 0.75, 0, -20), left_foot=(-0.95, -0.15, 0, 20), ride=0)
    c.key(44, right_foot=(0.95, 0.75, 0, -20), left_foot=(-0.95, -0.15, 0, 20), ride=0)
    c.key(16, head=(-6, 0, 0))
    c.key(24, "linear", head=(18, 0, 0))
    c.key(44, head=(22, 0, 0))
    c.mark("hit1", 24)
    c.guard(61, "inout")
    return c


CLIPS = {"air1": air1, "air2": air2}
