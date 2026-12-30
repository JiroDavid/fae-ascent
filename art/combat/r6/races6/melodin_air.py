"""Melodin's two blows of a jump. air1: she hangs arched back with the pick hand high behind her, whips forward through the
strings, and the strum throws the bowl out ahead: the note leaves from its tip. air2: the lute wheels down past her left
side and up behind her, both fists close on the neck, she hangs bent like a bow, and brings it down on the stage.
"""
from math import asin, atan2, degrees, radians

import body6 as B
import rigmath as R
from heavy6 import Heavy, smooth, way
from melodin_home import HOME, WEAPON, Lute
from melodin_skills import LIFT, PLAY, START, Song, neck, rest

# the left fist with the bowl thrown ahead
OUT = (-2.0, 0.62, -1.6)
# where the right fist takes the neck
NECK_AT = 0.75
# how the legs hang when nothing asks for them: one a little drawn up, one trailing
HANG = dict(right_foot=(0.6, 0.55, 0.2, -10), left_foot=(-0.6, -0.25, 0.45, 6))


def lay(yaw, lean, side):
    return R.rx(-radians(lean)) * R.rz(radians(side)) * R.ry(radians(yaw))


# the body as the hand goes through the strings
STRUCK = lay(-12, 8, 0)


def lies(aim, place, yaw, lean, side):
    """The neck for a body that stands like this, the bowl pointing to aim seen from the root. The rim goes along from
    where it is as the strings are struck, or the throw would roll the lute."""
    torso = lay(yaw, lean, side)
    a = STRUCK.turn(PLAY[3:6])
    rim = STRUCK.turn(PLAY[6:])
    rim = R.unit(R.sub(rim, R.mul(a, R.dot(rim, a))))
    return neck(*place, *torso.back(aim), torso.back(B.carried(a, aim).turn(rim)))


def aims(pose):
    """The left arm and the lute of a pose in the numbers of a sweep, to go on from it."""
    torso = R.motion(pose["hips"])
    held = pose["left"]
    arm = R.sub(held.p, torso.point((-1.5, B.SHOULDER, 0)))

    def angles(v):
        v = R.unit(v)
        return degrees(atan2(-v[0], -v[2])), degrees(asin(v[1]))
    (turn, lift), (blade, tilt) = angles(arm), angles(R.mul(held.z, -1))
    return dict(arm=turn, lift=lift, blade=blade, tilt=tilt, slide=R.size(arm) - B.REACH, inn=0)


class Fall(Lute):
    """Until this frame there is no floor to keep the bowl out of."""
    FLOOR_FROM = 28

    def sample(self, frame, resolved=True):
        if frame >= self.FLOOR_FROM:
            return super().sample(frame, resolved)
        pose = Heavy.sample(self, frame, resolved)
        share = smooth([(f, s) for f, s, _ in self.joins], frame) if self.joins else 0
        held = pose["left"]
        pose["right"] = R.blend(pose["right"], held.at(held.point((0, 0, NECK_AT))), share)
        return pose


def air1():
    """Grace Note."""
    c = Song("air1", 48)
    c.guard(0, ride=1, **HANG)
    drawn = lay(-51, -34, 10)
    back = lies(drawn.turn(R.unit((0.86, -0.45, 0.12))), (-1.8, 0.8, -0.75), -51, -34, 10)
    c.play({
        0: START,
        5: dict(yaw=-34, lean=-6, side=4, y=0.0, z=0.05, neck=LIFT, turn=118, out=0.3, slide=0.4, own=0),
        11: dict(yaw=-50, lean=-31, side=9, x=0, y=0.2, z=0.3, neck=back, turn=194, out=0.3, slide=0.65),
        13: dict(yaw=-51, lean=-34, side=10, y=0.22, z=0.34, neck=back, turn=202, out=0.25),
        15: dict(yaw=-30, lean=-10, side=2, y=0.1, z=0.0,
                 neck=lies(lay(-30, -10, 2).turn(PLAY[3:6]), PLAY[:3], -30, -10, 2), turn=112,
                 out=-0.2, slide=0.65),
        16: dict(yaw=-12, lean=8, side=0, neck=lies(way(-68, -20), (-1.7, 0.62, -1.15), -12, 8, 0), turn=62, out=-0.5, slide=0.6),
        17: dict(yaw=2, lean=20, side=-2, neck=lies(way(-30, -7), (-1.85, 0.62, -1.35), 2, 20, -2), turn=14, out=-0.1),
        18: dict(yaw=12, lean=27, side=-4, y=-0.1, z=-0.4, neck=lies(way(2, 3), OUT, 12, 27, -4), turn=-28, out=0.5, slide=0.65),
        21: dict(yaw=22, lean=33, side=-8, y=-0.15, z=-0.55, neck=lies(way(14, 7), OUT, 22, 33, -8), turn=-70, out=0.95, slide=0.7),
        30: dict(yaw=21, lean=31, side=-8, y=-0.18, z=-0.5, neck=lies(way(16, 3), OUT, 21, 31, -8), turn=-74, out=0.95, slide=0.6),
        48: rest()})
    c.key(11, "inout", right_foot=(0.65, 1.75, 0.8, 0), left_foot=(-0.6, 1.5, 1.3, 0))
    c.key(13, right_foot=(0.65, 1.8, 0.85, 0), left_foot=(-0.6, 1.55, 1.35, 0))
    c.key(18, "in", right_foot=(0.75, 1.4, 0.3, 0), left_foot=(-0.7, -1.25, 0.95, 0))
    c.key(30, "out", right_foot=(0.8, 1.55, 0.4, 0), left_foot=(-0.7, -1.15, 1.0, 0))
    c.key(48, "inout", ride=1, **HANG)
    c.key(12, head=(-10, 0, 0)).key(19, "linear", head=(6, 0, 0)).key(30, head=(2, 0, 0))
    return c.times(windup=11, trail_on=15, hit1=18, trail_off=21, recover=30)


def air2():
    """Crash Chord."""
    c = Fall("melodin_air2", WEAPON, 78, HOME)
    c.start_from(air1(), 28)
    first = c.sample(0)
    c.edge = first["left"].turn((0, -1, 0))
    for f, share in ((0, 0), (8, 0), (16, 1), (48, 1), (62, 0)):
        c.join(f, share, NECK_AT)
    row = dict(yaw=20.4, lean=29.4, side=-6, x=0, y=-0.17, z=-0.43)
    now = aims(first)
    row.update(now, arm=now["arm"] - row["yaw"])
    c.sweep({
        0: row,
        5: dict(yaw=40, lean=12, side=0, y=0.1, z=-0.1, arm=0, lift=-75, blade=0, tilt=-62, slide=0.35),
        10: dict(yaw=36, lean=-4, side=4, y=0.3, z=0.15, arm=6, lift=-175, tilt=-120, slide=0.45, inn=0),
        15: dict(yaw=14, lean=-20, side=2, y=0.42, z=0.3, arm=-8, lift=-250, blade=0, tilt=-150, slide=0.65, inn=28),
        22: dict(yaw=10, lean=-29, side=0, y=0.5, z=0.35, lift=-253, tilt=-156, slide=0.7, inn=30),
        25: dict(lean=-26, y=0.42, z=0.25, lift=-254, tilt=-162),
        28: dict(yaw=6, lean=4, y=0.0, z=-0.3, lift=-262, tilt=-198, slide=0.7),
        30: dict(lean=26, y=-0.45, z=-0.9, lift=-292, tilt=-268),
        31: dict(lean=34, y=-0.75, lift=-330, tilt=-320),
        32: dict(yaw=2, lean=40, y=-0.95, z=-1.2, arm=-10, lift=-384, blade=-6, tilt=-376, slide=0.7, inn=20),
        34: dict(yaw=0, lean=46, side=0, y=-1.15, z=-1.35, lift=-390, tilt=-376),
        38: dict(yaw=-1, lean=39, y=-1.02, z=-1.3, lift=-382, tilt=-368),
        48: dict(yaw=-2, lean=43, side=-3, y=-1.16, z=-1.32, arm=-10, lift=-388, blade=-8, tilt=-374, slide=0.65, inn=20)})
    c.key(0, ride=1).key(27, ride=1).key(31, "linear", ride=0)
    c.key(12, "inout", right_foot=(0.7, 0.9, 0.7, 0), left_foot=(-0.7, 0.3, 0.6, 0))
    c.key(22, "out", right_foot=(0.75, 1.95, 1.4, 0), left_foot=(-0.75, 1.9, 1.05, 0))
    c.key(25, right_foot=(0.75, 1.95, 1.4, 0), left_foot=(-0.75, 1.9, 1.05, 0))
    c.key(31, "in", right_foot=(1.65, 0.35, 0, -45), left_foot=(-1.45, -2.2, 0, 14))
    c.key(48, right_foot=(1.65, 0.35, 0, -45), left_foot=(-1.45, -2.2, 0, 14))
    c.key(20, head=(-12, 0, 0)).key(32, "linear", head=(4, 0, 0)).key(35, "out", head=(-26, 0, 0)).key(48, head=(16, 0, 0))
    c.guard(78, "inout")
    for name, f in dict(windup=22, trail_on=25, hit1=32, trail_off=35, recover=48).items():
        c.mark(name, f)
    return c


CLIPS = {"air1": air1, "air2": air2}
