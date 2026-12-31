"""Felyn's claws, drawn anew (night 2026-12-31): stance and idle, stalking walk, the five hit combo, two air attacks.

    cd art/combat/r6
    /mnt/e/tools/fae-py/bin/python3 -B flow_gate.py check --module races6/night_claws.py
    /mnt/e/tools/fae-py/bin/python3 -B races6/night_claws_export.py

One idea a hit: a shin high scythe, a tear from the floor to the sky, a flying corkscrew, two slaps reared up and a whirl
on his haunches, the leap and both paws into the ground. The claws are worn: they point where the arm points, here as in
Body6 (WORN), so every arc is drawn with the arm.
"""
import os
import sys
from math import asin, atan2, degrees, pi, radians, sin, cos, tau

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import moves6 as M
import body6 as B
import rigmath as R
from clip6 import Six
from flow6 import Flow, fields
from heavy6 import smooth, way, least_roll
from rigmath import CF, add, sub, mul, dot, size, unit, clamp

WEAPON = "claws"
SR, SL = (1.5, B.SHOULDER, 0), (-1.5, B.SHOULDER, 0)


def euler(rot, near=None):
    out = [degrees(a) for a in R.to_euler(rot)]
    if near:
        out = [a + 360 * round((n - a) / 360) for a, n in zip(out, near)]
    return out


def lean_turn(yaw, lean, side):
    return R.rx(-radians(lean)) * R.rz(radians(side)) * R.ry(radians(yaw))


def held(torso, side, direction, slide, up=(0, 1, 0)):
    """A fist at the end of an arm that points `direction` (root), the claws along it."""
    d = unit(direction)
    joint = torso.point((1.5 * side, B.SHOULDER, 0))
    edge = sub(up, mul(d, dot(up, d)))
    if size(edge) < 0.05:
        edge = sub((0, 0, -1), mul(d, -d[2]))
    return torso.inv() * R.grasp(add(joint, mul(d, B.REACH + slide)), d, mul(unit(edge), -1))


def make_home(yaw, lean, side, x, y, z, r, l):
    hips = (x, y, z, *euler(lean_turn(yaw, lean, side)))
    torso = R.motion(hips)
    return {"hips": hips, "head": (0, 0, 0), "right": held(torso, 1, way(yaw + r[0], r[1]), r[2]),
            "left": held(torso, -1, way(yaw + l[0], l[1]), l[2]),
            "right_foot": (1.05, 0.95, 0, -40), "left_foot": (-0.95, -0.95, 0, 8)}


# low on his haunches: left paw feels ahead just off the floor, right paw cocked out beside the hip
READY = dict(yaw=-24, lean=28, side=3, x=0.05, y=-0.82, z=0.1, r=(-62, -14, 0.25), l=(66, -30, 0.55))
HOME = make_home(**READY)

_rest = None


def rest_parts():
    global _rest
    if _rest is None:
        c = Six("rest", WEAPON, 1, HOME)
        c.guard(0)
        c.guard(1)
        _rest, _ = B.solve(c.sample(0))
    return _rest


def wear(parts):
    """Body6 `armed` for a worn weapon: as seen by the body it is carried along with the arm."""
    rest = rest_parts()
    torso, rtorso = parts["Torso"], rest["Torso"]
    for name, limb in (("RW", "RA"), ("LW", "LA")):
        arm, was = torso.inv() * parts[limb], rtorso.inv() * rest[limb]
        weapon = rest[limb].inv() * rest[name]
        swing = B.carried((0, -1, 0), mul(arm.y, -1)) * B.carried((0, -1, 0), mul(was.y, -1)).inv()
        blade = swing * (was * weapon).rot()
        parts[name] = torso * arm * (arm.rot().inv() * blade).at(weapon.p)
    return parts


class Claws(Flow):
    tucks = ()

    def tuck(self, a, b, right=(0.55, -0.2, 0.2, 0), left=(-0.55, 0.25, 0.1, 0)):
        """Between a and b the legs are the body's (ride 1): without this a clip that travels keeps them on the floor."""
        self.tucks = (*self.tucks, (a, b, right, left))
        return self

    def _plant(self):
        before = getattr(self, "planted", None)
        super()._plant()
        if getattr(self, "planted", None) == before:
            return
        for a, b, right, left in self.tucks:
            for name, spec in (("right_foot", right), ("left_foot", left)):
                track = self.tracks[name]
                for i, (f, value, *rest) in enumerate(track):
                    w = clamp(min((f - a + 4) / 4, (b + 4 - f) / 4), 0, 1)
                    if w > 0:
                        track[i] = (f, tuple(v + (g - v) * w for v, g in zip(value, (*spec, *value[len(spec):]))), *rest)

    def _solve(self, pose, done):
        parts, miss = super()._solve(pose, done)
        return wear(parts), miss


def K(yaw, lean, side, y, z, r, l, x=0.0):
    """One row: the body, then each paw as (round the body from the chest, up, out of the shoulder)."""
    # the travel carries him forward: a body drawn far out ahead of its root leaves its feet behind
    y, z = sunk(y), z * 0.55
    return dict(yaw=yaw, lean=lean, side=side, x=x, y=y, z=z, arm=r[0], lift=r[1], slide=r[2], inn=0, blade=yaw + r[0],
                tilt=r[1], larm=l[0], llift=l[1], lslide=l[2], lblade=yaw + l[0], ltilt=l[1])


def new(name, length, feel="light"):
    c = Claws(name, WEAPON, length, HOME, feel=feel)
    # a paw held after a blow may creep, but not away from where it struck
    c.creep = 0.45
    # the paws are the blade here: the hips have to be well ahead of the fists, not of an unseen edge
    c.lead = (3.5, 1)
    return c


# ---------------------------------------------------------------- the combo
def m1_1():
    """Scythe: he drops and drags the right paw round at shin height, from behind him to past his left knee."""
    c = new("m1_1", 40)
    c.guard(0)
    c.sweep({
        0: {},
        6: K(-78, 24, -10, -1.2, 0.35, (-58, 16, 0.2), (8, -8, 0.1), x=0.2),
        10: K(16, 42, 6, -1.5, -0.85, (-82, -14, 0.7), (96, -6, 0.3), x=0.0),
        14: K(46, 40, 12, -1.52, -0.95, (46, -4, 0.7), (112, 40, 0.5), x=-0.15),
        25: K(54, 34, 10, -1.42, -0.9, (48, 4, 0.55), (98, 52, 0.4), x=-0.15)}, blows=(10,))
    c.step("right_foot", 3, 10, (0.95, -1.15, 0, 6), 0.45)
    c.step("left_foot", 7, 14, (-1.15, 0.45, 0, 34), 0.3)
    c.travel(5, 11, 1.9)
    c.key(9, head=(-6, 0, 0))
    c.key(14, "out", head=(8, 0, 0))
    c.key(22, head=(-2, 0, 0))
    c.mark("recover", 27)
    c.mark("cancel", 17)
    c.guard(40, "inout")
    return c


def m1_2():
    """Skyrip: the left paw scrapes the floor behind him and tears up past the foe's face, he ends stretched on his toes."""
    c = new("m1_2", 44)
    c.start_from(m1_1(), 17)
    c.sweep({
        0: {},
        6: K(74, 50, 6, -1.6, -0.65, (30, -30, 0.1), (78, -48, 0.45), x=-0.15),
        11: K(2, 6, -4, -0.7, -1.0, (-88, -24, 0.5), (26, 16, 0.7), x=0.0),
        15: K(-42, -14, -10, -0.2, -1.05, (-108, -42, 0.5), (34, 72, 0.7), x=0.1),
        21: K(-34, -2, -8, -0.55, -1.0, (-100, -36, 0.4), (30, 62, 0.6), x=0.1),
        28: K(-50, -15, -11, -0.35, -1.0, (-114, -46, 0.3), (40, 80, 0.55), x=0.1)}, blows=(11,))
    c.step("left_foot", 3, 11, (-0.9, -1.2, 0, -12), 0.5)
    c.step("right_foot", 8, 16, (0.95, 0.35, 0, -48), 0.3)
    c.travel(5, 12, 2.5)
    c.key(7, head=(14, 0, 0))
    c.key(15, "out", head=(-14, 0, 0))
    c.key(28, head=(-6, 0, 0))
    c.mark("recover", 30)
    c.mark("cancel", 19)
    c.guard(44, "inout")
    return c


# ---------------------------------------------------------------- drawn round the middle of him
BODY = ("turn", "pitch", "roll", "yaw", "cx", "cy", "cz")
PAWS = ("rx", "ry", "rz", "rs", "lx", "ly", "lz", "ls")


def sunk(y):
    """Stiff block legs lie out sideways under a body much lower than this, so the deep crouches are pressed up."""
    return y if y > -0.7 else -0.7 + (y + 0.7) * 0.55


def D(turn, pitch, roll, yaw, cy, cz, r, l, cx=0.0):
    """One row of a whirl: r, l = (x right, y up, z back, out of the shoulder), where a paw points, seen by the torso."""
    return dict(turn=turn, pitch=pitch, roll=roll, yaw=yaw, cx=cx, cy=cy, cz=cz, rx=r[0], ry=r[1], rz=r[2], rs=r[3],
                lx=l[0], ly=l[1], lz=l[2], ls=l[3])


def turned(turn, pitch, roll, yaw):
    return R.ry(radians(turn)) * R.rx(-radians(pitch)) * R.rz(radians(roll)) * R.ry(radians(yaw))


def as_row(pose):
    """The pose of another clip as a row of a whirl, upright rows only."""
    n = fields(pose)
    torso = R.motion(pose["hips"])
    mid = torso.p
    out = {}
    rot = lean_turn(n["yaw"], n["lean"], n["side"])
    for l, k, s in (("r", "right", 1.5), ("l", "left", -1.5)):
        d = torso.back(unit(sub(pose[k].p, torso.point((s, B.SHOULDER, 0)))))
        out[l] = (*d, size(sub(pose[k].p, torso.point((s, B.SHOULDER, 0)))) - B.REACH)
    return D(0, n["lean"], n["side"], n["yaw"], mid[1], mid[2], out["r"], out["l"], cx=mid[0])


def whirl(c, rows, first, last, lag=0):
    """lag: frames the paws come round behind the body, as far as it turns about its own length."""
    tracks = {n: [(f, r[n]) for f, r in sorted(rows.items())] for n in BODY + PAWS}
    frames = list(range(first, last + 1))
    body, near = [], None
    for f in frames:
        v = {n: smooth(tracks[n], f) for n in BODY + PAWS}
        rot = turned(v["turn"], v["pitch"], v["roll"], v["yaw"])
        if near is None:
            start = c.sample(first, resolved=False)["hips"] if c.tracks["hips"] else HOME["hips"]
            near = start[3:]
        near = euler(rot, near)
        off = R.motion((0, 0, 0, *near)).p
        hips = (v["cx"] - off[0], v["cy"] - off[1], v["cz"] - off[2], *near)
        body.append((f, hips, R.motion(hips), v))
    for name, l, s in (("right", "r", 1), ("left", "l", -1)):
        path = []
        for f, hips, torso, v in body:
            back = smooth(tracks["yaw"], f - lag) - v["yaw"] if lag else 0
            d = unit(torso.turn(R.ry(radians(back)).turn((v[l + "x"], v[l + "y"], v[l + "z"]))))
            joint = torso.point((1.5 * s, B.SHOULDER, 0))
            path.append((f, add(joint, mul(d, B.REACH + v[l + "s"])), d, torso))
        go = [(f, d, mul(sub(path[min(i + 1, len(path) - 1)][2], path[max(i - 1, 0)][2]), 0.5))
              for i, (f, _, d, _) in enumerate(path)]
        for (f, hand, d, torso), edge in zip(path, least_roll(go, None, (0, -1, 0))):
            c.key(f, "linear", **{name: torso.inv() * R.grasp(hand, d, edge)})
    for f, hips, _, _ in body:
        c.key(f, "linear", hips=hips)
    return near


def home_turns(c, at):
    """The whole turns the hips have gone when frame at is keyed, for the guard after it."""
    return round((c.sample(at, resolved=False)["hips"][4] - HOME["hips"][4]) / 360)


def rest_guard(c, at, length):
    h = c.sample(at, resolved=False)["hips"]
    home = HOME["hips"]
    turns = [360 * round((a - b) / 360) for a, b in zip(h[3:], home[3:])]
    c.guard(length, "inout", hips=(*home[:3], *(b + t for b, t in zip(home[3:], turns))))


def m1_3():
    """Corkscrew: he coils, shoots off flat like a thrown spear with both paws ahead, rolls once round and lands low."""
    c = new("m1_3", 58)
    before = m1_2()
    c.start_from(before, 19, carry=False)
    start = as_row(before.sample(19))
    ahead = dict(r=(0.1, 1, -0.3, 0.7), l=(-0.1, 1, -0.3, 0.7))
    land = D(0, 42, 0, 360 - 6, -1.0, -0.5, (0.75, -0.25, -0.62, 0.6), (-0.8, -0.15, -0.58, 0.6))
    whirl(c, {
        0: start,
        4: D(0, 36, -4, -30, -1.0, -0.1, (0.6, -0.5, 0.6, 0.1), (-0.6, -0.5, 0.6, 0.1)),
        7: D(0, 48, 0, -26, -1.02, 0.2, (0.7, -0.35, 0.62, 0.3), (-0.7, -0.35, 0.62, 0.3)),
        10: D(0, 76, 0, -22, -0.5, -0.7, (0.55, 0.5, -0.65, 0.5), (-0.55, 0.5, -0.65, 0.5)),
        13: D(0, 82, 0, -20, -0.1, -1.25, **ahead),
        15: D(0, 86, 0, -8, -0.05, -1.35, **ahead),
        18: D(0, 88, 0, 175, 0.05, -1.45, **ahead),
        21: D(0, 84, 0, 325, -0.2, -1.35, (0.55, 0.8, -0.35, 0.7), (-0.55, 0.8, -0.35, 0.7)),
        26: {**land, "cy": -1.1},
        30: {**land, "pitch": 34, "cy": -0.9, "yaw": 372},
        37: {**land, "pitch": 46, "cy": -1.08, "yaw": 356},
        44: {**land, "pitch": 36, "cy": -0.94, "yaw": 364}}, 0, 44)
    c.key(0, ride=0, gaze=1)
    feet = [(0, before.sample(19)["right_foot"], before.sample(19)["left_foot"])]
    r0, l0 = feet[0][1], feet[0][2]
    c.key(0, right_foot=r0, left_foot=l0)
    c.key(7, "out", ride=0, right_foot=(1.0, 0.9, 0, -30), left_foot=(-0.95, -0.8, 0, 6))
    c.key(11, "out", ride=1, gaze=1, right_foot=(0.55, 0.3, 0.1, 0), left_foot=(-0.55, -0.1, 0.4, 0))
    c.key(22, ride=1, gaze=1, right_foot=(0.55, -0.1, 0.4, 0), left_foot=(-0.55, 0.3, 0.1, 0))
    c.key(26, ride=0, right_foot=(1.15, 0.85, 0, -30), left_foot=(-1.05, -0.95, 0, 14))
    c.key(44, right_foot=(1.15, 0.85, 0, -30), left_foot=(-1.05, -0.95, 0, 14))
    c.key(10, head=(10, 0, 0))
    c.key(14, head=(34, 0, 0))
    c.key(21, head=(30, 0, 0))
    c.key(27, "out", head=(14, 0, 0))
    c.key(33, head=(-6, 0, 0))
    c.key(40, head=(6, 0, 0))
    for name, f in dict(trail_on=9, hit1=13, hit2=21, trail_off=25, land=26, recover=42, cancel=32).items():
        c.mark(name, f)
    rest_guard(c, 44, 58)
    c.travel(8, 27, 5.0)
    c.tuck(12, 22)
    c.step("right_foot", 21, 26, (1.15, 0.55, 0, -30), 0.2)
    c.step("left_foot", 21, 27, (-1.05, -0.9, 0, 14), 0.2)
    return c


def m1_4():
    """Frenzy: reared up like an angry cat, right slap, left slap, then he drops on to his haunches and whirls once round."""
    c = new("m1_4", 66)
    # the kit plays the whirl half as fast again as it is drawn: the hips have to lead by that much more here
    c.lead = (3.8, 0.3)
    c.start_from(m1_3(), 32, carry=False)
    c.sweep({
        0: {},
        5: K(-44, 2, -10, -0.45, -0.3, (-42, 62, 0.45), (34, -20, 0.2)),
        9: K(30, 26, 8, -0.95, -0.75, (-80, -8, 0.7), (64, 58, 0.45)),
        12: K(46, 24, 10, -0.9, -0.8, (-30, -30, 0.5), (66, 68, 0.5)),
        16: K(-36, 28, -8, -1.0, -0.9, (-66, 46, 0.45), (26, -6, 0.7)),
        23: K(48, 38, 6, -1.5, -0.85, (-20, 4, 0.0), (96, 18, 0.4)),
        32: K(-118, 30, -10, -1.3, -0.9, (-78, -8, 0.7), (88, 10, 0.6)),
        38: K(-270, 34, -6, -1.4, -0.95, (-84, -12, 0.7), (92, -8, 0.6)),
        45: K(-372, 40, -4, -1.55, -0.95, (-76, -18, 0.6), (58, -22, 0.55)),
        52: K(-384, 36, -3, -1.4, -0.9, (-84, -12, 0.45), (48, -26, 0.45))}, blows=(9, 16, 31))
    c.step("right_foot", 2, 9, (0.95, -1.1, 0, 4), 0.35)
    c.step("left_foot", 6, 12, (-1.0, 0.35, 0, 24), 0.2)
    c.step("left_foot", 13, 17, (-0.9, -1.0, 0, -8), 0.35)
    c.step("right_foot", 17, 23, (1.05, 0.45, 0, -30), 0.2)
    c.step("left_foot", 27, 41, (-1.05, -0.8, 0, 14), 0.9)
    c.step("right_foot", 28, 42, (1.15, 0.55, 0, -30), 0.9)
    c.tuck(30, 37, (0.9, 0.6, 0.6, 0), (-0.9, -0.6, 0.3, 0))
    c.travel(4, 9, 1.6)
    c.travel(11, 16, 0.9)
    c.travel(27, 38, 1.2)
    c.key(25, ride=0, gaze=1)
    c.key(29, "inout", ride=1, gaze=0)
    c.key(37, ride=1, gaze=0)
    c.key(43, "inout", ride=0, gaze=1)
    c.key(9, "out", head=(10, 0, 6))
    c.key(16, "out", head=(10, 0, -6))
    c.key(26, head=(-4, 0, 0))
    c.key(46, head=(8, 0, 0))
    c.mark("recover", 52)
    c.mark("cancel", 43)
    c.guard(66, "inout", turns=-1)
    return c


def m1_5():
    """Maul: flat to the floor, up in a great arch with both paws over his head, and all of him comes down on them."""
    c = new("m1_5", 82, "medium")
    before = m1_4()
    c.start_from(before, 43, carry=False)
    c.sweep({
        0: {},
        9: K(-18, 56, 0, -1.65, -0.35, (-138, -12, 0.2), (138, -12, 0.2)),
        15: K(-20, 14, 0, 0.0, -0.6, (-96, 26, 0.55), (96, 26, 0.55)),
        20: K(-22, -24, 0, 1.55, -0.9, (-30, 108, 0.65), (30, 108, 0.65)),
        23: K(-24, -20, 0, 1.6, -1.0, (-36, 104, 0.7), (36, 104, 0.7)),
        28: K(-20, 56, 0, -1.45, -1.3, (-52, -20, 0.7), (52, -20, 0.7)),
        33: K(-22, 64, 2, -1.62, -1.3, (-48, -20, 0.55), (64, -22, 0.55)),
        39: K(-22, 60, 2, -1.55, -1.25, (-44, -24, 0.5), (56, -24, 0.5)),
        46: K(-24, 26, 0, -0.85, -1.0, (-112, 14, 0.7), (112, 10, 0.7)),
        55: K(-30, 32, -2, -1.0, -1.0, (-124, -2, 0.6), (120, -6, 0.6)),
        66: K(-22, 40, 2, -1.2, -1.0, (-96, -16, 0.45), (84, -24, 0.45))}, blows=(28,))
    c.step("left_foot", 3, 9, (-1.1, -0.7, 0, 20), 0.25)
    c.step("right_foot", 13, 27, (1.45, -0.75, 0, -36), 1.5)
    c.step("left_foot", 14, 28, (-1.45, -0.75, 0, 36), 1.7)
    c.tuck(18, 23, (0.9, 0.7, 0.7, 0), (-0.9, 0.1, 1.0, 0))
    c.travel(12, 28, 4.4)
    c.key(12, ride=0, gaze=1)
    c.key(17, "inout", ride=1)
    c.key(23, ride=1)
    c.key(27, "in", ride=0)
    c.key(10, head=(-20, 0, 0))
    c.key(23, head=(-14, 0, 0))
    c.key(29, "out", head=(14, 0, 0))
    c.key(36, head=(-8, 0, 0))
    c.key(46, "out", head=(-20, 0, 0))
    c.key(58, head=(-12, 0, 6))
    c.key(68, head=(4, 0, 0))
    c.mark("windup", 12)
    c.mark("trail_on", 22)
    c.mark("trail_off", 34)
    c.mark("land", 28)
    c.mark("recover", 66)
    c.mark("cancel", 46)
    c.guard(82, "inout")
    return c


# ---------------------------------------------------------------- the air
TUCK = ((0.55, -0.5, 1.5, 0), (-0.55, -0.1, 1.2, 0))
OUT_R, OUT_L = (1, 0.12, -0.15, 0.7), (-1, -0.12, -0.15, 0.7)
AIR1_END = 30


def air1():
    """Pinwheel: both paws flung out, he goes twice round like a thrown star, tipped so the two claws cut two rings."""
    c = new("air1", 44)
    c.guard(0)
    ready = as_row(c.sample(0))
    spun = D(0, 14, 0, 720 + 40, 0.15, -0.3, (1, -0.35, -0.3, 0.6), (-0.85, 0.5, -0.2, 0.6))
    whirl(c, {
        0: ready,
        5: D(0, 26, -12, -84, -0.2, 0.0, (0.4, -0.2, 0.9, 0.3), (-0.3, -0.1, -0.95, 0.2)),
        10: D(0, 18, 18, 40, 0.25, -0.3, OUT_R, OUT_L),
        13: D(0, 20, 22, 190, 0.35, -0.45, OUT_R, OUT_L),
        18: D(0, 12, 0, 400, 0.45, -0.45, (1, -0.1, -0.2, 0.7), (-1, 0.1, -0.2, 0.7)),
        22: D(0, 20, -22, 580, 0.35, -0.45, OUT_R, OUT_L),
        26: D(0, 16, -10, 700, 0.25, -0.35, OUT_R, OUT_L),
        AIR1_END: spun,
        38: {**spun, "yaw": 720 - 4, "pitch": 24, "cy": -0.5}}, 0, 38, lag=3.9)
    c.standing = True
    c.key(0, ride=0, gaze=1, right_foot=HOME["right_foot"], left_foot=HOME["left_foot"])
    c.key(6, "out", ride=1, gaze=0, right_foot=TUCK[0], left_foot=TUCK[1])
    c.key(17, ride=1, gaze=0, right_foot=TUCK[0], left_foot=TUCK[1])
    c.key(22, ride=1, gaze=0, right_foot=(1.0, -0.6, 0.8, 0), left_foot=(-1.0, 0.9, 0.7, 0))
    c.key(AIR1_END, ride=1, gaze=1, right_foot=(0.9, 0.8, 0.7, 0), left_foot=(-0.8, -0.7, 1.0, 0))
    c.key(38, ride=0.4, right_foot=(1.05, 0.95, 0.2, -30), left_foot=(-0.95, -0.95, 0.2, 8))
    for name, f in dict(trail_on=9, hit1=16, hit2=24, trail_off=28, recover=38).items():
        c.mark(name, f)
    rest_guard(c, 38, 44)
    return c


def air2():
    """Nine Lives: he arches back, rolls head over heels with both claws stretched out and drives them into the floor."""
    c = new("air2", 62)
    before = air1()
    start = as_row(before.sample(28))
    c.start_from(before, 28, carry=False)
    start["yaw"] -= 720
    up = dict(r=(0.35, 1, 0.1, 0.7), l=(-0.35, 1, 0.1, 0.7))
    land = D(0, 55, 0, -6, -1.05, -0.9, (0.8, 0.4, -0.55, 0.55), (-0.82, 0.4, -0.52, 0.55))
    c.standing = True
    whirl(c, {
        0: start,
        7: D(0, -34, 0, 0, 0.55, 0.1, (0.6, 0.85, 0.5, 0.6), (-0.6, 0.85, 0.5, 0.6)),
        11: D(0, 30, 0, 0, 0.95, -0.2, **up),
        15: D(0, 165, 0, 0, 1.15, -0.5, **up),
        19: D(0, 290, 0, 0, 0.7, -0.8, **up),
        22: D(0, 384, 0, 0, -0.45, -1.0, (0.4, 0.5, -0.8, 0.7), (-0.4, 0.5, -0.8, 0.7)),
        24: {**land, "pitch": 432},
        29: {**land, "pitch": 438, "cy": -1.2},
        37: {**land, "pitch": 390, "cy": -0.7, "rx": 0.95, "ry": 0.1, "rz": -0.2, "lx": -0.95, "ly": 0.1, "lz": -0.2},
        46: {**land, "pitch": 412, "cy": -0.95, "rx": 0.9, "ry": -0.1, "rz": -0.4, "lx": -0.9, "ly": -0.1, "lz": -0.4}}, 0, 46)
    c.key(0, ride=1, gaze=1, right_foot=(0.9, 0.8, 0.7, 0), left_foot=(-0.8, -0.7, 1.0, 0))
    c.key(7, ride=1, gaze=1, right_foot=(0.7, 1.6, 0.7, 0), left_foot=(-0.7, 1.2, 1.1, 0))
    c.key(12, ride=1, gaze=0, right_foot=TUCK[0], left_foot=TUCK[1])
    c.key(18, ride=1, gaze=0, right_foot=TUCK[0], left_foot=TUCK[1])
    c.key(24, "linear", ride=0, gaze=1, right_foot=(1.3, 0.95, 0, -30), left_foot=(-1.2, -0.3, 0, 26))
    c.key(46, ride=0, right_foot=(1.3, 0.95, 0, -30), left_foot=(-1.2, -0.3, 0, 26))
    c.key(7, head=(-18, 0, 0))
    c.key(16, head=(20, 0, 0))
    c.key(25, "out", head=(22, 0, 0))
    c.key(37, "out", head=(-22, 0, 0))
    c.key(46, head=(-4, 0, 6))
    for name, f in dict(spin=10, trail_on=10, hit1=24, trail_off=29, land=24, recover=46).items():
        c.mark(name, f)
    rest_guard(c, 46, 62)
    return c


# ---------------------------------------------------------------- standing and stalking
def pose(c, f, ease=None, head=(0, 0, 0), feet=None, **changes):
    row = {**READY, **changes}
    p = make_home(**row)
    rf, lf = feet or (HOME["right_foot"], HOME["left_foot"])
    c.key(f, ease, hips=p["hips"], right=p["right"], left=p["left"], head=head, right_foot=rf, left_foot=lf)


class Still(Six):
    def _solve(self, pose, done):
        parts, miss = super()._solve(pose, done)
        return wear(parts), miss


def idle():
    """The hunter waits: flanks heave, the weight creeps over the front paw and back, the cocked paw flexes."""
    n = 168
    c = Still("idle", WEAPON, n, HOME, loop=True)
    for f in range(0, n + 1, 3):
        a = tau * f / n
        breath, shift, slow = sin(3 * a), sin(a), sin(a - 0.8)
        flick = smooth([(0, 0), (96, 0), (104, 1), (112, -0.3), (122, 0), (n, 0)], f)
        pose(c, f, "linear", head=(2 - 2 * breath, 9 * sin(a + 0.7), 3 * flick),
             yaw=-24 + 7 * shift, lean=28 + 3 * breath, side=3 + 3 * slow, x=0.05 + 0.18 * slow,
             y=-0.82 + 0.08 * breath - 0.07 * abs(shift), z=0.1 - 0.22 * shift,
             r=(-62 - 8 * shift, -14 + 6 * sin(3 * a - 1) + 22 * flick, 0.25 + 0.15 * flick),
             l=(66 + 9 * slow, -30 + 5 * sin(3 * a - 1.6), 0.45 + 0.1 * slow))
    return c


def walk():
    """He stalks: hips low, shoulders rolling against them, the paws reaching in turn almost to the floor."""
    n = 34
    c = M.stride("walk", n, dict(
        weapon=WEAPON, home=HOME, duty=0.34, front=-1.4, back=1.45, heel=0.75, lift=0.55, wide=0.55, high=-0.35,
        bounce=0.11, sway=0.14, lean=30, nod=2, twist=13, turn=-4, roll=5, drag=0.8, dip=0, aim=0, rock=0, tip=0,
        swing=0, grip=0, look=8))
    c.__class__ = Still
    for f in range(n + 1):
        a = tau * f / n
        ahead = cos(a - 0.3)
        hips = c.sample(f, resolved=False)["hips"]
        torso = R.motion(hips)
        yaw = fields(c.sample(f))["yaw"] if False else degrees(atan2(torso.z[0], torso.x[0]))
        c.key(f, "linear", hips=hips, grip=0,
              right=held(torso, 1, way(yaw - 22 + 14 * ahead, -36 + 24 * ahead), 0.3 + 0.25 * ahead),
              left=held(torso, -1, way(yaw + 22 + 14 * ahead, -36 - 24 * ahead), 0.3 - 0.25 * ahead))
    c.made = c.baked = None
    return c


# ---------------------------------------------------------------- on to the kit's clock
class Timed:
    """A drawn clip played on the times of the kit. They have to stay the ones of the 15 joint clips in Data/Clips
    (tests/kits.spec), so the drawing is stretched between its blows. knots: (frame played, frame drawn)."""

    def __init__(self, source, knots):
        self.src, self.knots = source, knots
        self.name, self.weapon, self.length, self.loop = source.name, source.weapon, knots[-1][0], False
        self.feel, self.standing, self.seam = source.feel, getattr(source, "standing", False), source.seam
        self.marks = {n: int(round(self.played(f))) for n, f in source.marks.items()}
        self.travels = [(self.played(a), self.played(b), d) for a, b, d in source.travels]
        self.made = None

    def drawn(self, f):
        return self._map(f, 0, 1)

    def played(self, f):
        return self._map(f, 1, 0)

    def _map(self, f, a, b):
        for p, q in zip(self.knots, self.knots[1:]):
            if f <= q[a]:
                return p[b] + (f - p[a]) * (q[b] - p[b]) / (q[a] - p[a])
        return self.knots[-1][b]

    def moved(self, f):
        return self.src.moved(self.drawn(f))

    def sample(self, f, resolved=True):
        return self.src.sample(self.drawn(f), resolved)

    def frames(self):
        if self.made:
            return self.made
        drawn, self.made = self.src.frames(), []
        for f in range(self.length + 1):
            t = self.drawn(f)
            i = int(t)
            x, a, b = t - i, drawn[i], drawn[min(i + 1, len(drawn) - 1)]
            out = dict(a if x < 0.5 else b)
            for k in (*B.PARTS, "RW", "LW"):
                out[k] = R.from_quat(R.slerp(a[k].quat(), b[k].quat(), x), add(mul(a[k].p, 1 - x), mul(b[k].p, x)))
            self.made.append(out)
        return self.made


def timed(draw, *knots):
    return lambda: Timed(draw(), knots)


COMBO = {
    "m1_1": timed(m1_1, (0, 0), (9, 10), (16, 17), (34, 40)),
    "m1_2": timed(m1_2, (0, 0), (10, 11), (18, 19), (38, 44)),
    "m1_3": timed(m1_3, (0, 0), (14, 13), (17, 15.3), (21, 21), (30, 32), (56, 58)),
    "m1_4": timed(m1_4, (0, 0), (7, 9), (12, 16), (21, 30), (30, 43), (52, 66)),
    "m1_5": timed(m1_5, (0, 0), (27, 28), (45, 46), (78, 82)),
}
AIR = {"air1": timed(air1, (0, 0), (13, 16), (22, 24), (28, 28), (43, 44)), "air2": timed(air2, (0, 0), (24, 24), (61, 62))}
OTHERS = {"idle": idle, "walk": walk, **AIR}
CLIPS = COMBO
