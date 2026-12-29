"""The terran's abilities. The shield does the work and the sword arm is the counterweight:

q a ram with the leading shoulder, e the shield planted on its rim, r the sumo stomp, c the rim ripped up through the
ground, x sword and shield as lever and shovel under a hill that is carried overhead and thrown down.
Times and marks are those of the kit (src/shared/Data/Kits/terran.luau).
"""
from math import asin, atan2, cos, degrees, radians, sin

import body6 as B
import clip as C
import rigmath as R
from clip6 import Six
from heavy6 import Heavy, smooth, way
from rigmath import add, cross, dot, mul, sub, unit
from terran_home import EDGE, HOME, REST, WEAPON

WALL = ("arm", "lift", "slide", "face", "tip", "turn")


def angles(v):
    return degrees(atan2(-v[0], -v[2])), degrees(asin(R.clamp(v[1], -1, 1)))


def turned(v, axis, a):
    a = radians(a)
    return add(mul(v, cos(a)), mul(cross(axis, v), sin(a)))


def stance():
    """The left arm of HOME as a row of wall()."""
    c = Six("rest", WEAPON, 1, HOME)
    c.guard(0)
    pose = c.sample(0)
    torso, hand = R.motion(pose["hips"]), pose["left"]
    far = sub(hand.p, torso.point((-1.5, B.SHOULDER, 0)))
    arm, lift = angles(unit(far))
    face, tip = angles(mul(hand.x, -1))
    top, looks = way(face, tip + 90), way(face, tip)
    turn = degrees(atan2(dot(hand.y, cross(looks, top)), dot(hand.y, top)))
    return dict(arm=arm, lift=lift, slide=R.size(far) - B.REACH, face=face, tip=tip, turn=turn)


GUARD = stance()


class Stone(Heavy):
    def wall(self, rows):
        """The shield arm, written like a sweep and after it. arm, lift: where the arm points, seen from the root. face,
        tip: where the front of the shield looks. turn: how far its top goes round that way."""
        tracks = {n: [(f, r[n]) for f, r in sorted(rows.items()) if n in r] for n in WALL}
        for f in range(min(rows), max(rows) + 1):
            v = {n: smooth(tracks[n], f) if tracks[n] else 0 for n in WALL}
            torso = R.motion(C._sample(self.tracks["hips"], f))
            joint = torso.point((-1.5, B.SHOULDER, 0))
            at = add(joint, mul(way(v["arm"], v["lift"]), B.REACH + v["slide"]))
            looks, top = way(v["face"], v["tip"]), turned(way(v["face"], v["tip"] + 90), way(v["face"], v["tip"]), v["turn"])
            self.key(f, "linear", left=torso.inv() * R.grasp(at, cross(looks, top), mul(top, -1)))
        return self

    def feet(self, rows):
        for f, (right, left, *ease) in rows.items():
            self.key(f, ease[0] if ease else None, right_foot=right, left_foot=left)
        return self


def begin(name, length):
    c = Stone(f"terran_{name}", WEAPON, length, HOME)
    c.guard(0)
    return c


def finish(c, marks):
    c.guard(c.length, "inout")
    for name, f in marks.items():
        c.mark(name, f)
    return c


RF, LF = HOME["right_foot"], HOME["left_foot"]


def q():
    """Coils with the shield drawn back, one flat leap, and the whole man is behind it when it lands; then it is heaved up."""
    c = begin("q", 70)
    c.sweep({
        0: REST,
        8: dict(yaw=26, lean=12, side=2, x=0.1, y=-0.95, z=0.4, arm=-56, lift=-22, blade=-52, tilt=30, slide=0.1),
        12: dict(yaw=34, lean=20, y=-1.1, z=0.4, arm=-66, lift=-24, blade=-64, tilt=24),
        15: dict(yaw=2, lean=20, side=0, y=0.1, z=-0.2, arm=-84, lift=-20, blade=-100, tilt=14, slide=0.3),
        18: dict(yaw=-52, lean=18, y=0.1, z=-0.9, arm=-100, lift=-14, blade=-146, tilt=4, slide=0.5),
        20: dict(yaw=-84, lean=20, side=0, x=0, y=-0.85, z=-1.5, arm=-98, lift=-10, blade=-176, tilt=-2, slide=0.65),
        23: dict(yaw=-92, lean=23, y=-1.08, z=-1.75, arm=-94, lift=-12, blade=-184, tilt=-4),
        29: dict(yaw=-88, lean=2, y=-0.55, z=-1.6, arm=-92, lift=-36, blade=-182, tilt=-14, slide=0.5),
        44: dict(yaw=-84, lean=5, side=0, x=0, y=-0.72, z=-1.55, arm=-90, lift=-40, blade=-178, tilt=-12, slide=0.4),
        70: REST}, {0: EDGE, 70: EDGE})
    c.wall({
        0: GUARD,
        8: dict(arm=84, lift=-20, slide=0.1, face=16, tip=0, turn=0),
        12: dict(arm=96, lift=-22, slide=0.1, face=14),
        15: dict(arm=78, lift=-14, slide=-0.1, face=6),
        18: dict(arm=30, lift=-6, slide=0.0, face=0),
        20: dict(arm=0, lift=-2, slide=0.7, face=0, tip=0),
        23: dict(arm=-2, lift=-2, slide=0.7, tip=0),
        29: dict(arm=0, lift=34, slide=0.6, tip=24),
        44: dict(arm=0, lift=27, slide=0.5, face=0, tip=17, turn=0),
        70: GUARD})
    c.feet({
        2: (RF, LF),
        8: ((0.9, 1.0, 0, -35), (-0.8, -0.7, 0, 5)),
        12: ((0.9, 1.0, 0, -35), (-0.8, -0.7, 0, 5)),
        16: ((0.7, 1.5, 0.9, -20), (-0.6, -1.7, 1.1, 0), "out"),
        18: ((0.7, 1.4, 0.9, -30), (-0.6, -2.5, 0.8, 0), "linear"),
        20: ((0.8, 0.9, 0, -60), (-0.6, -2.9, 0, 0), "in"),
        46: ((0.8, 0.9, 0, -60), (-0.6, -2.9, 0, 0))})
    return finish(c, dict(windup=7, push=12, trail_on=14, step=20, hit1=20, trail_off=24, heave=28, recover=42))


def e():
    """Rings it with the flat of the sword, raises both to the sky, and kneels behind the shield as its rim goes into the ground."""
    c = begin("e", 112)
    c.sweep({
        0: REST,
        7: dict(yaw=-52, lean=0, y=-0.6, z=0.15, arm=-14, lift=0, blade=-70, tilt=34, slide=0.1),
        11: dict(yaw=-30, arm=6, lift=2, blade=10, tilt=20, slide=0.3),
        13: dict(yaw=-12, lean=6, y=-0.68, z=0, arm=6, lift=2, blade=76, tilt=14, slide=0.7),
        16: dict(yaw=-16, arm=-6, lift=16, blade=36, tilt=36, slide=0.5),
        25: dict(yaw=-18, lean=-8, side=0, x=0, y=0.0, z=0.05, arm=-12, lift=78, blade=-24, tilt=84, slide=0.5),
        33: dict(yaw=-20, lean=-13, y=0.12, z=0.1, arm=-16, lift=84, blade=-40, tilt=92, slide=0.65),
        36: dict(yaw=-22, lean=-2, y=-0.1, z=-0.3, arm=-40, lift=60, blade=-80, tilt=66),
        38: dict(yaw=-25, lean=8, y=-0.55, z=-0.6, arm=-64, lift=20, blade=-110, tilt=26),
        40: dict(yaw=-28, lean=16, x=0.35, y=-0.95, z=-0.8, arm=-84, lift=-10, blade=-140, tilt=-2, slide=0.7),
        44: dict(yaw=-30, lean=21, y=-1.12, z=-0.85, arm=-96, lift=-14, blade=-152, tilt=-6),
        50: dict(lean=17, y=-1.0, arm=-94, lift=-12, blade=-150, tilt=-4),
        68: dict(yaw=-30, lean=20, side=0, x=0.35, y=-1.1, z=-0.85, arm=-90, lift=-20, blade=-146, tilt=-8, slide=0.5),
        84: dict(yaw=-32, lean=10, y=-0.8, z=-0.4, arm=-40, lift=-24, blade=-90, tilt=22, slide=0.2),
        112: REST}, {0: EDGE, 112: EDGE})
    c.wall({
        0: GUARD,
        7: dict(arm=8, lift=-8, slide=-0.2, face=0, tip=0, turn=0),
        13: dict(arm=6, lift=-4, slide=-0.35, face=-8),
        16: dict(arm=10, lift=0, slide=-0.35, face=0),
        25: dict(arm=4, lift=62, slide=0.5, face=0, tip=0),
        33: dict(arm=2, lift=72, slide=0.7, tip=8),
        36: dict(arm=6, lift=56, slide=0.7, tip=4),
        38: dict(arm=12, lift=16, slide=0.7, tip=0),
        40: dict(arm=22, lift=-30, slide=0.5, face=4, tip=-3),
        44: dict(arm=22, lift=-24, slide=0.4),
        50: dict(lift=-29),
        68: dict(arm=22, lift=-25, slide=0.4, face=4, tip=-3, turn=0),
        84: dict(arm=2, lift=-16, slide=0.3, tip=0),
        112: GUARD})
    c.feet({
        18: (RF, LF),
        26: ((0.8, 0.5, 0, -25), (-0.75, -0.4, 0, 0)),
        34: ((0.8, 0.5, 0, -25), (-0.75, -0.4, 0, 0)),
        40: ((0.95, 0.9, 0, -25), (-0.6, -2.0, 0, 0), "in"),
        70: ((0.95, 0.9, 0, -25), (-0.6, -2.0, 0, 0))})
    c.key(10, head=(0, 0, 0))
    c.key(28, head=(16, 0, 0))
    c.key(36, head=(8, 0, 0))
    c.key(42, "linear", head=(-10, 0, 0))
    c.key(68, head=(6, 0, 0))
    return finish(c, dict(clang=13, windup=24, trail_on=34, step=39, hit1=40, trail_off=45, recover=66))


def r():
    """The wrestler: all his weight over the left leg, the right one hangs out high at the side, and then the hill comes down."""
    c = begin("r", 112)
    c.sweep({
        0: REST,
        9: dict(yaw=-4, lean=16, side=-6, x=0.25, y=-0.9, z=0, arm=-30, lift=-36, blade=-44, tilt=20, slide=0.1),
        20: dict(yaw=-2, lean=-2, side=26, x=-0.7, y=-0.25, z=0, arm=-78, lift=30, blade=-80, tilt=66, slide=0.4),
        32: dict(yaw=0, lean=-8, side=36, x=-0.95, y=-0.2, z=0.1, arm=-84, lift=48, blade=-84, tilt=90, slide=0.6),
        35: dict(yaw=0, lean=2, side=20, x=-0.5, y=-0.1, arm=-76, lift=36, blade=-80, tilt=62, slide=0.7),
        37: dict(lean=14, side=2, x=0.0, y=-0.5, arm=-66, lift=0, blade=-74, tilt=16),
        38: dict(yaw=0, lean=24, side=-5, x=0.2, y=-0.95, z=-0.3, arm=-60, lift=-20, blade=-70, tilt=-4, slide=0.7),
        42: dict(lean=32, side=-6, y=-1.15, lift=-30, blade=-68, tilt=-7),
        48: dict(lean=26, y=-1.0, lift=-24, tilt=-5),
        64: dict(yaw=0, lean=31, side=-5, x=0.2, y=-1.12, z=-0.3, arm=-60, lift=-28, blade=-68, tilt=-7, slide=0.55),
        82: dict(yaw=-14, lean=10, side=0, y=-0.85, z=-0.1, arm=-30, lift=-26, blade=-50, tilt=26, slide=0.2),
        112: REST}, {0: EDGE, 112: EDGE})
    c.wall({
        0: GUARD,
        9: dict(arm=26, lift=-30, slide=0.2, face=20, tip=0, turn=0),
        20: dict(arm=76, lift=0, slide=0.3, face=50, tip=6),
        32: dict(arm=84, lift=6, slide=0.5, face=62, tip=10),
        35: dict(arm=76, lift=16, slide=0.6, face=58),
        37: dict(arm=66, lift=0, slide=0.6, face=52, tip=0),
        38: dict(arm=62, lift=-16, slide=0.6, face=48, tip=-6),
        42: dict(arm=60, lift=-12, slide=0.6),
        48: dict(lift=-14),
        64: dict(arm=60, lift=-12, slide=0.5, face=48, tip=-6, turn=0),
        82: dict(arm=26, lift=-20, slide=0.2, face=20, tip=0),
        112: GUARD})
    c.feet({
        2: (RF, LF),
        9: ((1.2, 0.0, 0, -20), (-0.85, -0.2, 0, 12)),
        12: ((1.2, 0.0, 0, -20), (-0.85, -0.2, 0, 12)),
        20: ((1.6, -0.7, 1.3, -20), (-0.85, -0.2, 0, 12), "out"),
        32: ((1.75, -0.8, 1.95, -20), (-0.85, -0.2, 0, 12), "linear"),
        37: ((1.9, -1.1, 0.7, -28), (-0.85, -0.2, 0, 12), "in"),
        38: ((1.75, -1.1, 0, -28), (-1.1, 0.1, 0.1, 28), "linear"),
        41: ((1.75, -1.1, 0, -28), (-1.45, 0.3, 0, 28), "out"),
        66: ((1.75, -1.1, 0, -28), (-1.45, 0.3, 0, 28))})
    c.key(30, head=(6, 0, 0))
    c.key(42, "linear", head=(12, 0, 0))
    c.key(64, head=(14, 0, 0))
    return finish(c, dict(windup=20, trail_on=32, step=38, hit1=38, trail_off=42, recover=64))


def c():
    """The rim is stabbed into the ground behind him, dragged through it with a long step, and ripped out up to the sky."""
    k = begin("c", 116)
    k.sweep({
        0: REST,
        8: dict(yaw=20, lean=-4, side=-4, y=-0.35, z=0.2, arm=-18, lift=10, blade=-6, tilt=44, slide=0.2),
        14: dict(yaw=38, lean=14, side=4, x=0, y=-1.1, z=0.3, arm=-30, lift=4, blade=6, tilt=16, slide=0.5),
        25: dict(yaw=46, lean=22, side=4, y=-1.2, z=0.0, arm=-36, lift=2, blade=8, tilt=10, slide=0.5),
        28: dict(y=-0.7),
        30: dict(yaw=22, lean=20, side=2, y=-0.68, z=-0.6, arm=-50, lift=-14, blade=-40, tilt=4),
        33: dict(yaw=-18, lean=12, side=0, y=-0.6, z=-1.2, arm=-80, lift=-34, blade=-108, tilt=-6),
        36: dict(yaw=-60, lean=-4, y=-0.35, z=-1.5, arm=-106, lift=-40, blade=-164, tilt=-14, slide=0.6),
        40: dict(yaw=-76, lean=-13, side=-6, y=-0.2, z=-1.5, arm=-104, lift=-36, blade=-184, tilt=-12),
        62: dict(yaw=-78, lean=-9, side=-6, x=0, y=-0.42, z=-1.45, arm=-102, lift=-42, blade=-186, tilt=-14, slide=0.5),
        82: dict(yaw=-50, lean=2, side=0, y=-0.6, z=-0.6, arm=-50, lift=-32, blade=-100, tilt=16, slide=0.2),
        116: REST}, {0: EDGE, 116: EDGE})
    k.wall({
        0: GUARD,
        8: dict(arm=70, lift=-8, slide=0.3, face=60, tip=0, turn=0),
        14: dict(arm=150, lift=-58, slide=0.0, face=66, tip=0, turn=34),
        25: dict(arm=156, lift=-54, slide=0.2, face=70, turn=38),
        30: dict(arm=150, lift=-80, slide=0.3, face=74, turn=2),
        33: dict(arm=172, lift=-148, slide=0.2, face=70, turn=-58),
        36: dict(arm=180, lift=-222, slide=0.7, face=60, turn=-132),
        40: dict(arm=180, lift=-246, slide=0.7, face=48, turn=-158),
        62: dict(arm=180, lift=-240, slide=0.6, face=48, tip=0, turn=-154),
        82: dict(arm=184, lift=-190, slide=0.3, face=30, turn=-60),
        116: {**GUARD, "arm": GUARD["arm"] + 180, "lift": -180 - GUARD["lift"]}})
    k.feet({
        2: (RF, LF),
        12: ((0.85, -0.9, 0, 5), (-0.8, 0.9, 0, 35)),
        25: ((0.85, -0.9, 0, 5), (-0.8, 0.9, 0, 35)),
        29: ((0.85, -0.5, 0, -10), (-0.45, -0.7, 0.5, 0), "in"),
        34: ((0.85, 0.2, 0, -20), (-0.7, -2.9, 0, 0), "out"),
        64: ((0.85, 0.2, 0, -20), (-0.7, -2.9, 0, 0))})
    k.key(25, head=(0, 0, 0))
    k.key(40, head=(10, 0, 0))
    k.key(62, head=(4, 0, 0))
    return finish(k, dict(dig=14, windup=15, step=25, trail_on=26, hit1=36, trail_off=42, recover=60))


def x():
    """Stamps his feet in, drives lever and shovel under the hill, four pulls, up with it; it nearly breaks him; and down."""
    k = begin("x", 226)
    pulls = {}
    for i, f in enumerate((33, 42, 52, 62)):
        pulls[f] = dict(yaw=-2, lean=36 - i * 4, y=-0.78 + i * 0.05, z=-0.15, lift=-33 + i * 2, tilt=-16 + i * 2)
        pulls[f + 4] = dict(lean=46 - i * 4, y=-1.02 + i * 0.04, z=-0.4, lift=-33 + i * 2, tilt=-19 + i * 2)
    k.sweep({
        0: REST,
        10: dict(yaw=-10, lean=-4, side=10, x=-0.35, y=-0.3, z=0.05, arm=-20, lift=20, blade=-22, tilt=50, slide=0.2),
        20: dict(yaw=-4, lean=-10, side=0, x=0, y=-0.7, z=0.1, arm=-8, lift=76, blade=-6, tilt=64, slide=0.3),
        23: dict(lean=-12, y=-0.72, lift=82, tilt=66),
        26: dict(lean=20, y=-1.0, lift=30, blade=0, tilt=20, slide=0.5),
        28: dict(yaw=-2, lean=46, y=-1.05, z=-0.4, arm=-4, lift=-33, blade=0, tilt=-20, slide=0.6),
        **pulls,
        70: dict(lean=30, y=-0.85, z=-0.2, lift=-10, blade=-4, tilt=-4),
        73: dict(lean=8, y=-0.4, z=0, lift=40, blade=-14, tilt=20),
        76: dict(yaw=0, lean=-15, side=0, x=0, y=0.0, z=0.15, arm=-24, lift=74, blade=-34, tilt=48, slide=0.7),
        81: dict(lean=-20, y=0.05, z=0.25, lift=80, blade=-44, tilt=56),
        90: dict(lean=-10, side=4, x=-0.1, y=-0.15, lift=78, blade=-48, tilt=46),
        102: dict(yaw=4, lean=-8, side=12, x=-0.5, y=-0.2, lift=78, blade=-48, tilt=48, slide=0.5),
        110: dict(yaw=-2, lean=4, side=-4, x=0.15, y=-0.85, z=0, lift=74, tilt=30, slide=0.0),
        116: dict(lean=10, side=-4, y=-1.05, lift=74, tilt=26, slide=-0.15),
        130: dict(yaw=0, lean=-6, side=0, x=0, y=-0.45, z=0.1, arm=-18, lift=88, blade=-36, tilt=44, slide=0.4),
        140: dict(lean=-26, y=-0.12, z=0.4, arm=-10, lift=116, blade=-16, tilt=62, slide=0.7),
        149: dict(yaw=0, lean=-34, y=-0.1, z=0.5, lift=126, blade=-10, tilt=74),
        152: dict(lean=-10, y=-0.2, z=0, lift=100, tilt=60),
        154: dict(lean=22, y=-0.5, z=-0.7, lift=44, tilt=26),
        156: dict(lean=48, y=-0.95, z=-1.1, arm=-18, lift=-32, blade=-14, tilt=-14, slide=0.7),
        160: dict(lean=56, y=-1.1, z=-1.2, lift=-36, tilt=-14),
        167: dict(lean=50, y=-0.98, lift=-33, tilt=-13),
        190: dict(yaw=0, lean=55, side=0, x=0, y=-1.08, z=-1.2, arm=-18, lift=-36, blade=-14, tilt=-13, slide=0.55),
        206: dict(yaw=-14, lean=18, y=-0.95, z=-0.4, arm=-4, lift=-26, blade=-14, tilt=16, slide=0.2),
        226: REST}, {0: EDGE, 226: EDGE})
    drag = {}
    for i, f in enumerate((33, 42, 52, 62)):
        drag[f] = dict(lift=-31 + i * 2, tip=66 + i * 2)
        drag[f + 4] = dict(lift=-34 + i * 2, tip=62 + i * 2)
    k.wall({
        0: GUARD,
        10: dict(arm=30, lift=8, slide=0.2, face=14, tip=0, turn=0),
        20: dict(arm=14, lift=66, slide=0.5, face=0, tip=20),
        23: dict(arm=12, lift=70, slide=0.6, tip=24),
        26: dict(arm=16, lift=24, tip=44),
        28: dict(arm=30, lift=-34, slide=0.7, face=40, tip=62),
        **drag,
        70: dict(lift=-8, tip=74),
        73: dict(arm=16, lift=42, face=24, tip=84),
        76: dict(arm=6, lift=86, slide=0.7, face=0, tip=90),
        81: dict(lift=92, tip=94),
        102: dict(lift=88, slide=0.6, tip=90),
        110: dict(lift=88, slide=0.3, tip=90),
        116: dict(lift=88, slide=0.25, tip=88),
        130: dict(lift=94, slide=0.5, tip=92),
        140: dict(arm=6, lift=116, slide=0.7, tip=104),
        149: dict(lift=122, tip=108),
        152: dict(lift=98, tip=70),
        154: dict(lift=42, tip=-10),
        156: dict(arm=20, lift=-34, slide=0.7, tip=-82),
        160: dict(lift=-34, tip=-90),
        167: dict(lift=-30, tip=-90),
        190: dict(arm=20, lift=-36, slide=0.6, face=8, tip=-90, turn=0),
        206: dict(arm=10, lift=-24, slide=0.3, tip=-20),
        226: GUARD})
    k.feet({
        2: (RF, LF),
        11: ((1.5, 0.0, 1.4, -20), LF, "out"),
        20: ((1.3, 0.1, 0, -25), LF, "in"),
        21: ((1.3, 0.1, 0, -25), LF),
        28: ((1.3, 0.1, 0, -25), (-1.3, -0.5, 0, 20), "in"),
        94: ((1.3, 0.1, 0, -25), (-1.3, -0.5, 0, 20)),
        102: ((1.7, -0.5, 1.0, -20), (-1.3, -0.5, 0, 20), "out"),
        110: ((1.4, -0.7, 0, -20), (-1.3, -0.5, 0, 20), "in"),
        146: ((1.4, -0.7, 0, -20), (-1.3, -0.5, 0, 20)),
        156: ((1.15, -2.3, 0, -8), (-1.2, 0.5, 0, 20), "in"),
        192: ((1.15, -2.3, 0, -8), (-1.2, 0.5, 0, 20))})
    k.key(20, head=(8, 0, 0))
    k.key(28, "linear", head=(8, 0, 0))
    k.key(64, head=(16, 0, 0))
    k.key(78, head=(18, 0, 0))
    k.key(112, head=(-8, 0, 0))
    k.key(136, head=(14, 0, 0))
    k.key(156, "linear", head=(10, 0, 0))
    k.key(190, head=(16, 0, 0))
    return finish(k, dict(step=20, stamp=28, windup=28, trail_on=66, hit1=76, trail_off=84, load=110, fall=140, hit2=156, recover=188))


CLIPS = {"q": q, "e": e, "r": r, "c": c, "x": x}
