"""The two blows of a jump for the war hammer (forgekin). Stance and combo: hammer6.py, onto() and the abilities: forgekin_skills.py.

- air1: the head hangs low behind his right hip, comes up and round level, and then it has him: it runs on past the
  target and pulls arm, shoulder and last of all the legs after it to his left.
- air2: out of there it is hauled up until it stands straight over him like the ram of a drop forge; he falls under it,
  it lags behind him, and it lands flat in front of him. It does not bounce, he leans on it until it lets go.
"""
import rigmath as R
from clip6 import fist
from forgekin_skills import DOWN, EDGE, LF, RF, begin, marks, onto
from hammer6 import HAMMER, REST, SLIDE
from heavy6 import Heavy

# where the hammer has pulled him to when air2 may begin
PULLED = dict(yaw=112, lean=8, side=10, x=-0.35, y=-0.1, z=-0.1, arm=42, lift=-6, blade=162, tilt=-6, slide=0.6, inn=0)


def home(c, frame):
    """Into the stance with the head the way round it is: turned over it looks the same."""
    right = HAMMER["right"]
    c.guard(frame, "inout", right=right if R.dot(c.edge, EDGE) > 0 else right * R.rz(R.pi))


def rivet():
    c = begin("air1", 72)
    c.sweep({
        0: REST,
        9: dict(yaw=-58, lean=14, side=-5, x=0.1, y=-0.15, z=0.1, arm=36, lift=-46, blade=-128, tilt=-14, slide=0.2),
        19: dict(yaw=-86, lean=16, side=-8, x=0.15, y=-0.1, z=0.25, arm=26, lift=-40, blade=-166, tilt=-22, slide=0.3),
        24: dict(yaw=-84, lean=12, y=0.0, arm=20, lift=-38, blade=-164, tilt=-24, slide=0.4),
        28: dict(yaw=-44, lean=2, side=-2, y=0.2, z=0.0, arm=14, lift=-26, blade=-112, tilt=-20, slide=0.55),
        31: dict(yaw=0, lean=-10, side=4, y=0.3, z=-0.2, arm=8, lift=-6, blade=-40, tilt=-4, slide=0.7),
        33: dict(yaw=24, lean=-16, side=8, x=0, y=0.3, z=-0.3, arm=0, lift=4, blade=8, tilt=4, slide=0.7),
        35: dict(yaw=46, arm=16, blade=54, tilt=7),
        39: dict(yaw=80, lean=-8, side=14, x=-0.3, y=0.2, z=-0.25, arm=34, lift=8, blade=116, tilt=9, slide=0.7),
        45: dict(yaw=104, lean=0, side=16, x=-0.4, y=0.05, arm=42, lift=4, blade=150, tilt=4),
        53: PULLED,
        60: dict(yaw=74, lean=10, side=4, x=-0.1, y=-0.25, z=0, arm=30, lift=-34, blade=104, tilt=-14, slide=0.4),
        71: REST}, {0: EDGE, **dict.fromkeys(range(53, 68), DOWN), 71: EDGE})
    c.key(33, "linear", grip=1, grip_at=1.25)
    c.key(41, "inout", grip_at=SLIDE)
    c.key(53, grip_at=SLIDE)
    c.key(64, "inout", grip_at=1.25)
    # the legs trail, whip through against the shoulders, and are pulled round last
    c.key(7, "out", ride=1, right_foot=(0.6, 0.5, 0.3, 0), left_foot=(-0.6, -0.5, 0.6, 0))
    c.key(20, right_foot=(0.75, -0.9, 0.9, 0), left_foot=(-0.6, 1.5, 0.7, 0))
    c.key(26, right_foot=(0.75, -0.9, 0.9, 0), left_foot=(-0.6, 1.5, 0.7, 0))
    c.key(34, "inout", right_foot=(0.8, 1.3, 0.3, 0), left_foot=(-0.6, -1.5, 1.0, 0))
    c.key(45, right_foot=(1.2, 1.4, 0.5, 0), left_foot=(-0.5, -0.9, 0.9, 0))
    c.key(54, ride=1, right_foot=(1.0, 0.9, 0.3, 0), left_foot=(-0.5, -0.6, 0.6, 0))
    c.key(22, head=(4, 10, 0))
    c.key(33, head=(2, 0, 0))
    c.key(53, head=(4, -14, 0))
    marks(c, windup=8, trail_on=26, hit1=33, trail_off=40, recover=54)
    home(c, 72)
    return c


def drop_forge():
    c = Heavy("forgekin_air2", "hammer", 114, HAMMER)
    before = rivet()
    c.start_from(before, 53)
    c.edge = R.mul(before.sample(53)["right"].y, -1)
    low = dict(yaw=-32, lean=39, side=0, x=0.2, y=-1.1, z=-0.8, arm=14, lift=-24, blade=0, tilt=0, slide=0.3, inn=28)
    down = onto(1.5, -5.9, **low)
    sunk = onto(1.5, -5.9, 0.4, **{**low, "lean": 45, "y": -1.36})
    # the pose of air1 with its angles counted over the head, so that the haul goes up and not round him
    c.sweep({
        0: {**PULLED, "blade": PULLED["blade"] - 180, "tilt": 180 - PULLED["tilt"]},
        6: dict(yaw=96, lean=8, side=8, x=-0.3, y=-0.25, z=0.0, arm=34, lift=6, blade=-16, tilt=184, slide=0.6, inn=0),
        12: dict(yaw=62, lean=-4, side=2, x=-0.1, y=-0.1, z=0.15, arm=22, lift=62, blade=-12, tilt=164, slide=0.7, inn=6),
        17: dict(yaw=20, lean=-12, side=0, x=0, y=0.15, z=0.2, arm=12, lift=88, blade=-4, tilt=136, slide=0.7, inn=14),
        24: dict(yaw=-10, lean=-14, y=0.4, z=0.2, arm=8, lift=96, blade=0, tilt=104, slide=0.7, inn=18),
        32: dict(yaw=-14, lean=-10, y=0.5, z=0.15, lift=95, tilt=96, slide=0.7),
        38: dict(yaw=-14, lean=4, y=0.35, z=0.1, lift=98, tilt=118, slide=0.7),
        42: dict(lean=20, y=-0.2, z=0.0, lift=92, tilt=122, slide=0.7, inn=18),
        44: dict(yaw=-18, lean=33, y=-0.8, z=-0.35, inn=18, lift=64, tilt=84),
        45: dict(yaw=-26, lean=40, y=-1.05, z=-0.6, arm=12, inn=26, lift=24, tilt=44),
        46: down,
        49: sunk,
        56: onto(1.5, -5.9, 0.35, **{**low, "lean": 40, "y": -1.18}),
        68: onto(1.5, -5.9, 0.35, **{**low, "lean": 43, "y": -1.28}),
        80: dict(yaw=-34, lean=26, x=0, y=-1.1, z=-0.2, arm=20, lift=-38, blade=-30, tilt=4, slide=0.35, inn=10),
        104: REST}, dict.fromkeys((44, 46, 49, 56, 68), DOWN))
    c.key(4, "linear", grip=1, grip_at=SLIDE)
    # the left fist lets go in the haul, takes the end of the haft up there and slides to the head as it comes down
    reach = fist("left", (-0.7, 0.75, -0.35), (0.1, 0.5, -0.85), None, 0.2)
    c.key(7, "linear", grip=1, left=reach)
    c.key(12, "inout", grip=0, left=reach)
    c.key(15, "linear", grip=0, left=reach, grip_at=SLIDE)
    c.key(16, "linear", grip_at=1.25)
    c.key(22, "inout", grip=1)
    c.key(44, grip_at=1.25)
    c.key(48, "inout", grip_at=SLIDE)
    c.key(74, grip_at=SLIDE)
    c.key(92, "inout", grip_at=1.25)
    c.key(12, ride=1, right_foot=(0.65, 0.3, 0.4, 0), left_foot=(-0.6, 0.2, 0.7, 0))
    c.key(24, right_foot=(0.7, 1.4, 0.9, 0), left_foot=(-0.65, 0.9, 1.1, 0))
    c.key(33, right_foot=(0.7, 1.6, 1.0, 0), left_foot=(-0.65, 1.1, 1.2, 0))
    c.key(42, "inout", ride=1, right_foot=(0.9, 0.5, 0.7, 0), left_foot=(-0.9, -1.2, 0.8, 0))
    c.key(45, "linear", ride=0, right_foot=(1.25, 0.6, 0, -35), left_foot=(-1.25, -2.4, 0, 12))
    c.key(76, right_foot=(1.25, 0.6, 0, -35), left_foot=(-1.25, -2.4, 0, 12))
    c.key(86, "inout", left_foot=(-1.05, -1.4, 0, 8))
    c.key(96, "inout", left_foot=LF)
    c.key(90, right_foot=(1.25, 0.6, 0, -35))
    c.key(102, "inout", right_foot=RF)
    c.key(20, head=(-4, 0, 0))
    c.key(34, head=(-14, 0, 0))
    c.key(47, "linear", head=(14, 0, 0))
    c.key(70, head=(10, 0, 0))
    marks(c, windup=8, hang=24, fall=34, trail_on=38, hit1=46, trail_off=50, recover=70)
    home(c, 114)
    return c


CLIPS = {"air1": rivet, "air2": drop_forge}
