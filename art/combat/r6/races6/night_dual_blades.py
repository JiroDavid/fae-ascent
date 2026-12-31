"""The two swords, every race (night 2026-12-31): idle, walk, the five hit combo and the two air blows.
Reference: docs/combat/motion/dual_blades.md (the block body film's rhythm: quick, quick, wait, big).

    cd art/combat/r6
    /mnt/e/tools/fae-py/bin/python3 -B flow_gate.py check --module races6/night_dual_blades.py
    /mnt/e/tools/fae-py/bin/python3 -B races6/night_dual_blades_export.py

One idea a hit: the left blade whips down across, both rip up as twin lines, a full turn that ends in a chop over the
top, a two handed overhead bite and then both points stabbed out, and the leap that opens both blades as one great cross.
"""
import os
import sys
from math import sin, cos, pi, tau, radians, degrees, asin, atan2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import moves6 as M
import body6 as B
import rigmath as R
from clip6 import Six, fist
from flow6 import Flow
from heavy6 import smooth, way, least_roll
from rigmath import add, sub, mul, dot, size, unit, clamp

M.TIPS["dual_blades"] = 4.2
W = "dual_blades"
SR, SL = (1.5, B.SHOULDER, 0), (-1.5, B.SHOULDER, 0)

# the right side leads, standing tall with the chest open: the right blade stands out ahead, the left one lies low behind, point out
STANCE = {
    "hips": (0.05, -0.5, 0.05, -8, 24, 0), "head": (0, 0, 0),
    "right": fist("right", (0.6, -0.4, -0.72), way(-8, 34), (0, -0.7, -0.7), 0.2),
    "left": fist("left", (-0.82, -0.5, -0.15), way(122, -18), (-0.3, -0.7, -0.6), 0.2),
    "right_foot": (0.9, -1.05, 0, -8), "left_foot": (-0.95, 0.9, 0, 42)}


# ---------------------------------------------------------------- rows: fists on the body, blades from where the chest looks
def body(yaw, lean, side=0):
    return R.motion((0, 0, 0, *(degrees(a) for a in R.to_euler(
        R.rx(-radians(lean)) * R.rz(radians(side)) * R.ry(radians(yaw))))))


def arm_of(torso, yaw, shoulder, at):
    """arm, lift, slide of a row for a fist at `at`, seen by the torso (+x his right, -z ahead of the chest)."""
    v = sub(at, shoulder)
    d = torso.turn(unit(v))
    az, el = degrees(atan2(-d[0], -d[2])), degrees(asin(clamp(d[1], -1, 1)))
    return (az - yaw + 180) % 360 - 180, el, size(v) - B.REACH


def cut(az, el, far=1.85, bend=12):
    """A contact: shoulder, arm and blade one line. az, el from where the chest looks (+ his left)."""
    return ("cut", az, el, far, bend)


def P(yaw, lean, side, x, y, z, right, left):
    """right, left: (fist on the torso, blade az, blade el), or cut(...)."""
    torso = body(yaw, lean, side)
    row = dict(yaw=yaw, lean=lean, side=side, x=x, y=y, z=z, inn=0)
    for l, shoulder, what in (("", SR, right), ("l", SL, left)):
        if what[0] == "cut":
            _, az, el, far, bend = what
            d = torso.back(way(yaw + az, el))
            out = (1, 0, 0) if not l else (-1, 0, 0)
            aside = unit(sub(out, mul(d, dot(out, d))))
            at = add(shoulder, mul(add(mul(d, cos(radians(bend))), mul(aside, sin(radians(bend)))), far))
        else:
            at, az, el = what
        row[l + "arm"], row[l + "lift"], row[l + "slide"] = arm_of(torso, yaw, shoulder, at)
        row[l + "blade"], row[l + "tilt"] = yaw + az, el
    return row


def follow(previous, frame, name, length):
    """A clip that takes over from the one before at the frame the game lets the next hit through."""
    c = Flow(name, W, length, STANCE, feel="light")
    c.start_from(previous, frame, upright=True)
    return c


def lands(c, at, ease="inout", **keys):
    c.key(at, ease, **keys)


def own_feet(c):
    """A clip that leaves the floor keys its own feet; travel() is then only walked while he is off it."""
    c._plant = lambda: None
    return c


def ride(c, rows):
    for f, how, right, left in rows:
        c.key(f, "inout", ride=how, right_foot=right, left_foot=left)


def finish(c, hits, on, off, open_at, recover):
    for i, h in enumerate(hits):
        c.marks[f"hit{i + 1}"] = h
    c.marks["trail_on"], c.marks["trail_off"] = on, off
    c.mark("cancel", open_at)
    c.marks["recover"] = recover
    return c


# ---------------------------------------------------------------- the combo
def m1_1():
    """Left Cut: the chest wound right, the left blade flung out backhand, the right one chops in four frames after it."""
    c = Flow("m1_1", W, 46, STANCE, feel="light")
    c.lead = (3, 0.8)
    c.guard(0)
    c.mark("recover", 28)
    c.sweep({
        0: {},
        2: P(-26, 6, -4, 0.05, -0.58, 0.1, ((2.1, -0.3, 0.3), -30, -10), ((-1.6, 0.2, -1.8), 75, 6)),
        6: P(-42, 6, -6, 0.1, -0.6, 0.2, ((2.2, -0.2, 0.7), -125, 0), ((0.2, 0.6, -1.9), -100, 20)),
        8: P(-12, 8, -2, 0.0, -0.65, -0.1, ((2.3, 0.5, 0.7), -105, 30), ((-1.0, 0.8, -2.0), -20, 14)),
        10: P(14, 12, 4, -0.1, -0.72, -0.4, ((2.2, 1.6, 0.5), -80, 62), cut(62, 8, 1.95, 4)),
        12: P(18, 12, 5, -0.1, -0.72, -0.45, ((2.0, 2.1, 0.0), -60, 85), cut(60, 12, 1.95, 4)),
        14: P(22, 14, 2, -0.1, -0.75, -0.5, cut(-74, -4, 1.95, 4), ((-2.6, 0.9, -0.1), 80, 30)),
        18: P(28, 14, -2, -0.1, -0.75, -0.5, ((1.9, -0.5, -1.4), -20, -25), ((-2.4, 1.6, 0.2), 102, 55)),
        28: P(24, 11, -2, -0.05, -0.65, -0.45, ((1.9, -0.55, -1.2), -30, -24), ((-2.35, 1.4, 0.2), 108, 48))},
        blows=(10,))
    c.guard(46, "inout")
    c.step("left_foot", 3, 10, (-0.95, -1.75, 0, 12), 0.65)
    c.travel(4, 12, 1.8)
    return finish(c, [10], 7, 18, 18, 28)


def m1_2():
    """Right Cut: the right blade rips up and out to the left, the left one runs its own line three frames behind."""
    c = follow(m1_1(), 18, "m1_2", 46)
    c.lead = (2.5, 0.6)
    c.mark("recover", 30)
    c.sweep({
        0: {},
        2: P(-10, 14, 2, 0.05, -0.75, -0.3, ((2.3, -0.5, -0.4), -75, -24), ((-1.2, 0.2, -2.0), 20, 10)),
        4: P(-44, 14, 4, 0.1, -0.85, -0.3, ((2.4, -0.5, 0.5), -100, -22), ((-0.2, 0.0, -1.9), -50, -8)),
        8: P(34, 6, -4, 0.0, -0.65, -0.55, cut(34, 22, 1.95, 4), ((-2.3, -0.3, 0.6), 130, -15)),
        10: P(42, 2, -6, 0.0, -0.55, -0.6, cut(30, 34, 1.95, 4), ((-1.6, -0.3, -1.4), 20, -10)),
        11: P(48, 0, -7, 0.0, -0.5, -0.65, ((0.8, 1.6, -1.6), 10, 45), cut(34, -4, 1.95, 4)),
        13: P(52, -4, -8, 0.0, -0.45, -0.7, ((0.8, 1.8, -1.3), 16, 62), cut(40, -8, 1.95, 4)),
        20: P(56, -6, -8, 0.0, -0.5, -0.7, ((0.9, 2.0, -0.9), 18, 72), ((-2.5, -0.3, 0.0), 78, -18)),
        30: P(50, 0, -6, 0.0, -0.65, -0.65, ((1.0, 1.9, -0.9), 24, 68), ((-2.4, -0.4, 0.1), 90, -20))}, blows=(8,))
    c.guard(46, "inout")
    c.step("right_foot", 2, 9, (0.95, -1.9, 0, -12), 0.95)
    c.step("left_foot", 9, 15, (-1.15, 0.55, 0, 40), 0.3)
    c.travel(2, 11, 1.9)
    return finish(c, [8], 5, 14, 20, 30)


def m1_3():
    """Wheel: knee up and once round with both blades flat at full reach, then one of them over the top and down."""
    c = own_feet(follow(m1_2(), 20, "m1_3", 62))
    c.mark("recover", 40)
    c.lead = (3.1, 0.9)
    wide_r, wide_l = ((2.85, 0.55, 0.0), -90, 0), ((-2.85, 0.55, 0.0), 90, 0)
    c.sweep({
        0: {},
        4: P(80, 16, 0, 0.0, -0.75, -0.1, ((2.2, 0.5, -1.2), -40, 6), ((-2.6, 0.5, 0.3), 110, 0)),
        6: P(40, 22, 4, 0.0, -0.7, -0.2, wide_r, wide_l),
        9: P(-90, 24, 6, 0.0, -0.55, -0.3, wide_r, wide_l),
        12: P(-220, 22, 4, 0.0, -0.5, -0.35, wide_r, wide_l),
        14: P(-320, -4, 0, 0.0, -0.35, -0.35, ((1.6, 2.4, -0.1), -4, 92), wide_l),
        16: P(-362, 4, -2, 0.0, -0.5, -0.4, ((1.6, 2.5, -0.1), -6, 98), wide_l),
        17: P(-386, 30, -6, 0.0, -1.2, -0.55, cut(-28, -14, 1.95, 4), ((-2.75, 0.3, 0.1), 94, 6)),
        19: P(-392, 30, -7, 0.0, -1.25, -0.57, cut(-28, -16, 1.95, 4), ((-2.7, 0.4, 0.1), 95, 8)),
        21: P(-398, 30, -8, 0.0, -1.3, -0.6, ((2.3, -0.6, -1.0), -40, -18), ((-2.6, 0.5, 0.2), 98, 14)),
        27: P(-400, 14, -5, 0.0, -0.8, -0.6, ((2.4, -0.6, -0.6), -60, -18), ((-2.3, 1.4, 0.0), 100, 46)),
        40: P(-398, 10, -4, 0.0, -0.65, -0.55, ((2.3, -0.6, -0.4), -70, -16), ((-2.2, 1.5, 0.1), 105, 52))}, blows=(17,))
    c.guard(62, "inout", turns=-1)
    before = c.sample(0)
    knee = ((0.7, -1.5, 1.7, 0), (-0.55, 0.3, 0.1, 0))
    ride(c, [(3, 0, before["right_foot"], before["left_foot"]),
             (7, 1, *knee),
             (13, 1, *knee),
             (17, 0, (1.0, -1.5, 0, -14), (-1.0, 1.48, 0, 48)),
             (44, 0, (1.0, -1.5, 0, -14), (-1.0, 1.48, 0, 48)),
             (52, 0, STANCE["right_foot"], (-1.0, 1.48, 0, 48)),
             (60, 0, STANCE["right_foot"], STANCE["left_foot"])])
    c.travel(5, 16, 2.2)
    return finish(c, [17], 7, 21, 26, 40)


def m1_4():
    """Twin Bite: both blades up, the right one bites and the left one after it, then both points out, one high one low."""
    c = follow(m1_3(), 26, "m1_4", 66)
    c.lead = (2.5, 0.8)
    c.mark("recover", 44)
    c.sweep({
        0: {},
        5: P(4, -8, 0, 0.0, -0.5, 0.15, ((2.0, 2.1, -0.5), -10, 115), ((-2.1, 1.9, -0.2), 30, 100)),
        8: P(6, -12, 0, 0.0, -0.4, 0.1, ((1.9, 2.3, -0.4), -14, 135), ((-2.0, 2.2, -0.4), 20, 120)),
        11: P(10, 26, 4, 0.0, -1.2, -0.45, cut(-52, -10, 1.95, 4), ((-2.1, 2.1, -0.4), 20, 118)),
        14: P(-10, 24, -4, 0.0, -1.15, -0.45, ((2.3, -0.4, -1.0), -40, -22), cut(52, -10, 1.95, 4)),
        16: P(-8, 8, 0, 0.0, -0.75, -0.2, ((2.3, 0.3, 0.6), -30, 12), ((-2.4, 0.0, -0.6), 45, -14)),
        19: P(12, 15, 0, 0.0, -0.75, -0.8, cut(-55, 18, 1.95, 4), ((-2.2, 0.3, 0.5), 35, 0)),
        21: P(2, 15, 0, 0.0, -0.75, -0.9, cut(-55, 20, 1.95, 4), cut(55, -18, 1.95, 4)),
        31: P(0, 13, 0, 0.0, -0.72, -0.95, cut(-60, 24, 1.95, 4), cut(76, -18, 1.95, 4)),
        38: P(-10, 8, 0, 0.0, -0.65, -0.95, ((1.6, -0.3, -1.6), 10, -10), ((-2.3, 1.4, -0.2), 70, 40)),
        44: P(-14, 8, 0, 0.0, -0.65, -0.9, ((1.2, -0.3, -1.8), 40, -10), ((-2.2, 1.7, 0.1), 80, 55))}, blows=(11, 19))
    c.guard(66, "inout")
    c.step("right_foot", 4, 10, (1.3, -2.05, 0, -10), 0.7)
    c.step("left_foot", 10, 15, (-1.1, 0.9, 0, 40), 0.25)
    c.step("right_foot", 15, 19, (1.05, -2.1, 0, -4), 0.45)
    c.travel(4, 11, 1.6)
    c.travel(13, 20, 1.6)
    return finish(c, [11, 19], 8, 23, 32, 44)


def m1_5():
    """Cross Guard Breaker: a leap with both blades high and out, the right one falls across him, the left one across it."""
    c = own_feet(follow(m1_4(), 32, "m1_5", 68))
    c.mark("recover", 50)
    c.lead = (3, 1)
    c.sweep({
        0: {},
        6: P(10, 15, 0, 0.0, -0.95, -0.1, ((0.3, 0.0, -2.0), 100, -8), ((-0.4, 0.6, -1.9), -100, 2)),
        14: P(-14, -10, -4, 0.0, 0.2, 0.1, ((2.4, 1.7, 0.2), -105, 55), ((-2.4, 1.7, 0.2), 105, 55)),
        18: P(-10, -14, 0, 0.0, 0.55, 0.0, ((2.3, 2.1, 0.3), -75, 70), ((-2.3, 2.1, 0.3), 75, 70)),
        21: P(0, -6, 0, 0.0, 0.4, -0.2, ((2.1, 2.1, -0.6), -30, 55), ((-2.3, 2.1, 0.0), 62, 72)),
        23: P(0, 8, 0, 0.0, -0.3, -0.4, cut(55, 20, 1.95, 4), ((-2.1, 2.1, -0.6), 30, 55)),
        24: P(0, 12, 0, 0.0, -0.55, -0.5, cut(78, 6, 1.95, 4), ((-2.1, 2.1, -0.7), 20, 50)),
        26: P(0, 15, 4, 0.0, -0.75, -0.6, ((0.4, -0.3, -1.85), 112, -28), cut(-78, 8, 1.95, 4)),
        28: P(-8, 15, 0, 0.0, -0.8, -0.65, ((-0.5, -0.1, -1.8), 106, -20), ((0.5, 1.6, -1.8), -108, 14)),
        40: P(-10, 14, 0, 0.0, -0.75, -0.65, ((-0.6, -0.1, -1.75), 108, -18), ((0.6, 1.7, -1.8), -110, 16)),
        48: P(10, 7, 0, 0.0, -0.6, -0.65, ((2.3, -0.3, -0.8), -10, -35), ((-2.4, 0.9, -0.4), 95, 25)),
        56: P(20, 8, 0, 0.0, -0.55, -0.5, ((2.1, -0.4, -0.9), -20, 30), ((-2.3, -0.3, 0.0), 120, -18))}, blows=(24,))
    c.guard(68, "inout")
    before = c.sample(0)
    land = ((1.25, -1.45, 0, -30), (-1.3, 0.9, 0, 36))
    ride(c, [(0, 0, before["right_foot"], before["left_foot"]),
             (8, 0, before["right_foot"], before["left_foot"]),
             (14, 1, (0.6, -1.1, 1.3, 0), (-0.6, 0.9, 0.5, 0)),
             (20, 1, (0.7, -1.0, 1.0, 0), (-0.7, 1.4, 0.8, 0)),
             (24, 0, *land), (48, 0, *land),
             (56, 0, STANCE["right_foot"], land[1]),
             (64, 0, STANCE["right_foot"], STANCE["left_foot"])])
    c.travel(10, 23, 3.8)
    return finish(c, [24], 20, 31, 42, 50)


# ---------------------------------------------------------------- the air: whole bodies, placed frame by frame
def whirl(c, rows, drag=2.4):
    """rows: {frame: dict(pitch, yaw, roll, y, z, right=(fist on torso, blade on torso), left=..)}. Everything is seen by
    the torso, so he may go head over heels. pitch forwards, yaw to the left."""
    keys = sorted(rows)

    def track(get):
        return [(f, get(rows[f])) for f in keys]
    angles = {n: track(lambda r, n=n: r[n]) for n in ("pitch", "yaw", "roll", "y", "z")}
    hands = {}
    for n in ("right", "left"):
        hands[n] = [[track(lambda r, i=i, j=j, n=n: unit(r[n][1])[j] if i else r[n][0][j]) for j in range(3)] for i in (0, 1)]
    frames = range(keys[0], keys[-1] + 1)
    bodies, paths = [], {"right": [], "left": []}
    for f in frames:
        v = {n: smooth(t, f) for n, t in angles.items()}
        turn = R.rx(-radians(v["pitch"])) * R.ry(radians(v["yaw"])) * R.rz(radians(v["roll"]))
        hips = (0, v["y"], v["z"], *(degrees(a) for a in R.to_euler(turn)))
        torso = R.motion(hips)
        bodies.append((f, hips, torso))
        # the steel is dragged: it points where the body was a moment ago, and catches up where the body stops
        g = max(keys[0], f - drag * min(1, (keys[-1] - f) / 8))
        w = {n: smooth(t, g) for n, t in angles.items()}
        behind = R.motion((0, 0, 0, *(degrees(a) for a in R.to_euler(
            R.rx(-radians(w["pitch"])) * R.ry(radians(w["yaw"])) * R.rz(radians(w["roll"]))))))
        # the fists trail too, less than the steel: shoulder, fist, tip, in that order round the turn
        g = max(keys[0], f - 0.7 * drag * min(1, (keys[-1] - f) / 8))
        w = {n: smooth(t, g) for n, t in angles.items()}
        held = R.motion((0, v["y"], v["z"], *(degrees(a) for a in R.to_euler(
            R.rx(-radians(w["pitch"])) * R.ry(radians(w["yaw"])) * R.rz(radians(w["roll"]))))))
        for n in hands:
            at = tuple(smooth(hands[n][0][j], f) for j in range(3))
            aim = behind.turn(unit(tuple(smooth(hands[n][1][j], f) for j in range(3))))
            paths[n].append((f, aim, held.point(at)))
    for n, path in paths.items():
        goes = [(f, aim, sub(path[min(len(path) - 1, i + 1)][1], path[max(0, i - 1)][1])) for i, (f, aim, _) in enumerate(path)]
        edges = least_roll(goes, {}, None)
        for (f, _, torso), (_, aim, at), edge in zip(bodies, path, edges):
            c.key(f, "linear", **{n: torso.inv() * R.grasp(at, aim, edge)})
    for f, hips, _ in bodies:
        c.key(f, "linear", hips=hips)


def ready_on_torso():
    """The stance as whirl() writes it: where the fists and blades of frame 0 are, seen by the torso."""
    probe = Six("probe", W, 1, STANCE)
    probe.guard(0)
    pose = probe.sample(0)
    torso = R.motion(pose["hips"])
    out = {}
    for n in ("right", "left"):
        local = torso.inv() * pose[n]
        out[n] = (local.p, mul(local.z, -1))
    return out


def air_row(pitch, yaw, roll, y, z, right, left):
    return dict(pitch=pitch, yaw=yaw, roll=roll, y=y, z=z, right=right, left=left)


def air1():
    """Crosswind: tucked, then twice round on a tilted axis, the right blade high and the left low all the way."""
    c = Flow("air1", W, 38, STANCE, feel="light")
    c.standing = True
    r = ready_on_torso()
    tuck_r, tuck_l = ((1.9, 0.2, -1.1), (0.75, 0.3, 0.6)), ((-1.9, 0.0, -1.0), (-0.75, 0.1, 0.65))
    high = ((2.6, 1.3, 0.0), (1, 0.34, -0.1))
    low = ((-2.6, -0.1, 0.0), (-1, -0.34, 0.1))
    rows = {0: air_row(8, 24, 0, -0.5, 0.05, r["right"], r["left"]),
            5: air_row(15, -40, 8, -0.2, 0, tuck_r, tuck_l),
            8: air_row(12, 70, 20, 0.1, 0, high, low),
            11: air_row(14, 225, 24, 0.35, -0.1, high, low),
            14: air_row(12, 370, 22, 0.2, -0.1, high, low),
            17: air_row(8, 500, 18, 0.2, -0.1, high, low),
            22: air_row(12, 690, 20, 0.35, -0.1, high, low),
            27: air_row(14, 748, 4, -0.2, -0.1, ((2.4, 1.6, 0.2), (0.7, 0.65, 0.3)), ((-2.5, -0.3, 0.3), (-0.8, -0.35, 0.45))),
            32: air_row(15, 752, 0, -0.85, 0, ((2.4, 1.2, 0.2), (0.75, 0.5, 0.35)), ((-2.5, -0.4, 0.3), (-0.85, -0.25, 0.4))),
            38: air_row(8, 744, 0, -0.5, 0.05, r["right"], r["left"])}
    whirl(c, rows)
    ride(c, [(0, 0, STANCE["right_foot"], STANCE["left_foot"]),
             (5, 1, (0.55, -0.4, 1.3, 0), (-0.55, 0.5, 1.4, 0)),
             (11, 1, (0.6, -0.5, 1.2, 0), (-0.6, 0.6, 1.1, 0)),
             (19, 1, (0.7, -1.4, 0.7, 0), (-0.7, 1.4, 0.4, 0)),
             (26, 1, (0.75, -1.0, 0.6, 0), (-0.75, 1.0, 0.5, 0)),
             (30, 0, (1.0, -1.0, 0, -8), (-1.0, 0.9, 0, 42)),
             (38, 0, STANCE["right_foot"], STANCE["left_foot"])])
    return finish(c, [14, 22], 8, 26, 24, 31)


def air2():
    """Twin Fall: arms and blades one long line through a whole somersault, and both thrown wide on the landing."""
    c = Flow("air2", W, 54, STANCE, feel="light")
    c.standing = True
    r = ready_on_torso()
    up_r, up_l = ((2.0, 2.3, 0.1), (0.1, 0.9, 0.42)), ((-2.0, 2.3, 0.1), (-0.1, 0.9, 0.42))
    fwd_r, fwd_l = ((2.8, 1.8, -0.8), (0.7, 0.6, -0.4)), ((-2.8, 1.8, -0.8), (-0.7, 0.6, -0.4))
    out_r, out_l = ((2.6, -0.1, -0.5), (0.85, -0.5, -0.18)), ((-2.6, -0.1, -0.5), (-0.85, -0.5, -0.18))
    rows = {0: air_row(8, 24, 0, -0.5, 0.05, r["right"], r["left"]),
            5: air_row(-28, 0, 0, 0.3, 0.1, up_r, up_l),
            8: air_row(-20, 0, 0, 0.55, 0.1, up_r, up_l),
            11: air_row(55, 0, 0, 1.4, 0, fwd_r, fwd_l),
            14: air_row(160, 0, 0, 2.8, -0.1, fwd_r, fwd_l),
            17: air_row(265, 0, 0, 2.6, -0.2, up_r, up_l),
            20: air_row(335, 0, 0, 1.6, -0.3, up_r, up_l),
            22: air_row(365, 0, 0, 0.1, -0.4, fwd_r, fwd_l),
            24: air_row(378, 0, 0, -1.1, -0.55, out_r, out_l),
            28: air_row(380, 0, 0, -1.15, -0.55, out_r, out_l),
            36: air_row(374, 0, 0, -0.95, -0.5, out_r, out_l),
            42: air_row(368, 10, 0, -0.65, -0.3, ((2.4, 0.0, -0.4), (0.8, -0.4, -0.3)), ((-2.4, 1.0, -0.2), (-0.8, 0.45, -0.2))),
            48: air_row(368, 24, 0, -0.5, 0.0, r["right"], r["left"]),
            54: air_row(368, 24, 0, -0.5, 0.05, r["right"], r["left"])}
    whirl(c, rows, 1.0)
    kneel = ((1.3, -1.4, 0, -14), (-1.1, 1.4, 0, 20))
    ride(c, [(0, 0, STANCE["right_foot"], STANCE["left_foot"]),
             (5, 1, (0.6, 0.7, 0.5, 0), (-0.6, 1.1, 0.7, 0)),
             (11, 1, (0.6, -0.8, 1.4, 0), (-0.6, -0.4, 1.3, 0)),
             (17, 1, (0.6, -0.9, 1.4, 0), (-0.6, -0.3, 1.3, 0)),
             (21, 1, (0.7, -0.9, 0.8, 0), (-0.7, 1.2, 0.7, 0)),
             (24, 0, *kneel), (36, 0, *kneel),
             (44, 0, STANCE["right_foot"], kneel[1]),
             (52, 0, STANCE["right_foot"], STANCE["left_foot"])])
    finish(c, [24], 9, 28, 34, 40)
    c.mark("land", 24)
    return c


# ---------------------------------------------------------------- standing and walking
def idle():
    """Breathing low, the two blades never still together: the front one circles, the back one answers half a beat on."""
    n = 168
    c = Six("idle", W, n, STANCE, loop=True)
    for f in range(0, n + 1, 3):
        a = tau * f / n
        breath, late, shift = sin(2 * a), sin(2 * a - 1.0), sin(a)
        c.key(f, "linear", hips=(0.05 + 0.1 * shift, -0.5 + 0.08 * breath, 0.05, -8 + 2.5 * breath, 24 + 3.5 * sin(a - 0.4), 2 * shift),
              head=(2 - 2 * breath, 6 * sin(a + 0.7), 0),
              right_foot=STANCE["right_foot"], left_foot=STANCE["left_foot"],
              right=fist("right", (0.6, -0.4 + 0.07 * late, -0.72), way(-8 + 5 * sin(a), 34 + 7 * late), (0, -0.7, -0.7), 0.2),
              left=fist("left", (-0.82, -0.5 - 0.06 * late, -0.15), way(122 + 6 * sin(a - 1.6), -18 - 6 * sin(2 * a - 2.2)),
                        (-0.3, -0.7, -0.6), 0.2))
    return c


def walk():
    """A prowl: long low steps, chest forward, both blades carried out and back, each dipping as the other one rises."""
    n = 34
    c = M.stride("walk", n, dict(
        weapon=W, home=STANCE, free=1.0, duty=0.38, front=-1.35, back=1.55, heel=0.8, lift=0.7, wide=0.45, high=-0.42,
        bounce=0.15, sway=0.09, lean=17, nod=2.5, twist=11, turn=0, roll=3, look=9))
    for f in range(n + 1):
        a = tau * f / n
        ahead, dip = cos(a), cos(2 * a - 1.2)
        c.key(f, "linear",
              right=fist("right", (0.85, -0.42 - 0.05 * dip, 0.05 - 0.4 * ahead), way(-148 + 14 * ahead, -6 - 9 * dip),
                         (0, -1, 0), 0.25),
              left=fist("left", (-0.85, -0.42 - 0.05 * dip, 0.05 + 0.4 * ahead), way(148 + 14 * ahead, -6 + 9 * dip),
                        (0, -1, 0), 0.25))
    return c


COMBO = {"m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
CLIPS = {**COMBO, "air1": air1, "air2": air2}
