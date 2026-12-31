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

# the right side leads, the knees deep: the right blade stands out ahead, the left one lies low behind, point out
STANCE = {
    "hips": (0.05, -0.62, 0.05, -14, 24, 0), "head": (0, 0, 0),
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
    """Left Cut: coiled far to the left, the left blade whips down across him while the right one trails behind."""
    c = Flow("m1_1", W, 46, STANCE, feel="light")
    c.lead = (3, 1.5)
    c.guard(0)
    c.mark("recover", 28)
    c.sweep({
        0: {},
        6: P(82, 6, -8, 0.15, -0.55, 0.25, ((1.7, -0.5, -0.8), -30, -8), ((-2.1, 1.35, 0.1), 40, 48)),
        8: P(58, 10, -3, 0.0, -0.75, 0.0, ((1.8, -0.4, -0.3), -40, 0), ((-2.1, 1.35, -0.6), 64, 40)),
        10: P(-30, 24, 6, -0.1, -1.15, -0.5, ((2.3, 0.1, 0.7), -120, 14), cut(104, 22, 1.95, 8)),
        13: P(-66, 26, 9, -0.1, -1.25, -0.55, ((2.2, -0.3, 0.6), -105, -12), ((-0.3, -0.15, -1.8), -4, -16)),
        20: P(-72, 23, 7, -0.1, -1.18, -0.55, ((2.0, -0.6, 0.5), -100, -22), ((-0.2, -0.3, -1.75), -16, -24)),
        28: P(-68, 21, 5, -0.05, -1.05, -0.5, ((1.9, -0.55, 0.5), -96, -20), ((-0.35, -0.3, -1.75), -8, -18))}, blows=(10,))
    c.guard(46, "inout")
    c.step("left_foot", 3, 10, (-0.75, -1.75, 0, 12), 0.65)
    c.travel(4, 12, 1.8)
    return finish(c, [10], 7, 14, 18, 28)


def m1_2():
    """Right Cut: from low behind on the right both blades rip up to the left, two lines side by side, off the ground."""
    c = follow(m1_1(), 18, "m1_2", 46)
    c.mark("recover", 30)
    c.sweep({
        0: {},
        4: P(-88, 30, 4, 0.1, -1.45, -0.3, ((2.3, -0.6, 0.6), -85, -24), ((0.0, -0.3, -1.7), -55, -18)),
        8: P(10, 10, -2, 0.0, -0.75, -0.6, cut(-38, 8), ((-0.6, 1.0, -1.9), -34, 32)),
        11: P(62, -8, -8, 0.0, -0.25, -0.7, ((1.0, 1.6, -1.55), 5, 52), ((-2.3, 1.25, -0.1), 62, 44)),
        19: P(76, -12, -10, 0.0, -0.35, -0.7, ((0.7, 1.85, -1.2), 28, 66), ((-2.4, 1.1, 0.3), 95, 50)),
        30: P(72, -6, -8, 0.0, -0.65, -0.65, ((0.6, 1.75, -1.2), 34, 70), ((-2.4, 0.9, 0.3), 105, 40))}, blows=(8,))
    c.guard(46, "inout")
    c.step("right_foot", 2, 9, (0.85, -1.9, 0, -12), 0.95)
    c.step("left_foot", 9, 15, (-1.05, 0.55, 0, 40), 0.3)
    c.travel(2, 11, 1.9)
    return finish(c, [8], 5, 12, 20, 30)


def m1_3():
    """Wheel: knee up and once round to the right, both blades flat and wide, then over the top and down into a split."""
    c = own_feet(follow(m1_2(), 20, "m1_3", 62))
    c.mark("recover", 40)
    c.lead = (4, 2)
    wide_r, wide_l = ((2.65, 0.3, 0.1), -106, -6), ((-2.9, 1.3, -0.35), 80, 6)
    c.sweep({
        0: {},
        5: P(104, 22, 0, 0.0, -1.1, -0.1, ((0.3, 0.2, -1.6), -12, 4), ((-2.3, -0.1, 0.3), 140, -6)),
        8: P(40, 18, 8, 0.0, -1.0, -0.2, wide_r, wide_l),
        11: P(-105, 14, 10, 0.0, -0.75, -0.3, wide_r, wide_l),
        14: P(-245, 0, 4, 0.0, -0.45, -0.35, ((1.6, 2.1, 0.2), -6, 112), ((-2.6, 0.4, 0.0), 92, 4)),
        17: P(-388, 30, -6, 0.0, -1.25, -0.55, cut(-22, -4), ((-2.6, -0.2, 0.0), 96, 2)),
        20: P(-402, 34, -8, 0.0, -1.4, -0.6, ((2.0, -0.75, -0.9), -34, -18), ((-1.9, -0.3, -0.9), 100, 0)),
        28: P(-406, 30, -6, 0.0, -1.32, -0.6, ((2.15, -0.75, -0.7), -52, -18), ((-0.9, -0.45, -1.45), 92, 2)),
        40: P(-404, 27, -5, 0.0, -1.2, -0.55, ((2.1, -0.75, -0.6), -58, -14), ((-0.9, -0.45, -1.45), 88, 4))}, blows=(17,))
    c.guard(62, "inout", turns=-1)
    before = c.sample(0)
    ride(c, [(4, 0, before["right_foot"], before["left_foot"]),
             (8, 1, (0.75, -0.7, 1.15, 0), (-0.55, 0.25, 0.15, 0)),
             (13, 1, (0.75, -0.8, 1.35, 0), (-0.55, 0.45, 0.45, 0)),
             (17, 0, (1.0, -1.5, 0, -14), (-1.0, 1.25, 0, 48)),
             (44, 0, (1.0, -1.5, 0, -14), (-1.0, 1.25, 0, 48)),
             (52, 0, STANCE["right_foot"], (-1.0, 1.25, 0, 48)),
             (60, 0, STANCE["right_foot"], STANCE["left_foot"])])
    c.travel(5, 16, 2.2)
    return finish(c, [17], 7, 21, 26, 40)


def m1_4():
    """Twin Bite: both blades up behind his head and down to one knee, drawn to the hips, both points stabbed out."""
    c = follow(m1_3(), 26, "m1_4", 66)
    c.mark("recover", 44)
    c.sweep({
        0: {},
        5: P(4, -8, 0, 0.0, -0.55, 0.15, ((2.0, 2.0, -0.5), -8, 118), ((-2.0, 2.0, -0.5), 8, 118)),
        8: P(0, -16, 0, 0.0, -0.3, 0.1, ((1.9, 2.3, -0.5), -10, 142), ((-1.9, 2.3, -0.5), 10, 142)),
        11: P(0, 32, 0, 0.0, -1.35, -0.45, cut(-40, -8, 1.9), cut(40, -8, 1.9)),
        14: P(0, 12, 0, 0.0, -1.0, -0.2, ((1.9, -0.5, 0.55), -16, 6), ((-1.9, -0.5, 0.55), 16, 6)),
        16: P(-6, 10, 0, 0.0, -0.95, -0.15, ((1.95, -0.35, 0.65), -20, 8), ((-1.95, -0.35, 0.65), 20, 8)),
        19: P(8, 46, 0, 0.0, -1.3, -0.85, cut(-40, 14, 1.95, 10), cut(34, 8, 1.95, 8)),
        23: P(10, 49, 0, 0.0, -1.38, -0.95, cut(-44, 17, 1.95, 10), cut(38, 6, 1.95, 8)),
        31: P(9, 44, 0, 0.0, -1.28, -0.95, cut(-50, 8, 1.9, 12), cut(46, -2, 1.9, 10)),
        44: P(8, 36, 0, 0.0, -1.05, -0.9, cut(-62, -10, 1.8, 14), cut(56, -20, 1.8, 14))}, blows=(11, 19))
    c.guard(66, "inout")
    c.step("right_foot", 4, 10, (0.9, -1.9, 0, -10), 0.7)
    c.step("left_foot", 10, 15, (-1.0, 0.9, 0, 40), 0.25)
    c.step("right_foot", 15, 19, (0.95, -2.1, 0, -4), 0.45)
    c.travel(4, 11, 1.6)
    c.travel(13, 20, 1.6)
    return finish(c, [11, 19], 8, 22, 32, 44)


def m1_5():
    """Cross Guard Breaker: wrapped up so far that both blades point behind him, a leap, and both thrown open at once."""
    c = own_feet(follow(m1_4(), 32, "m1_5", 84))
    c.mark("recover", 62)
    c.lead = (3, 1.9)
    c.sweep({
        0: {},
        9: P(12, 30, 0, 0.0, -1.3, -0.1, ((0.3, -0.3, -1.85), 108, -8), ((-0.3, 0.1, -1.7), -108, 2)),
        16: P(-30, 4, -6, 0.0, 0.25, 0.1, ((-0.3, 1.1, -1.65), 124, 34), ((0.5, -0.3, -1.85), -112, -22)),
        20: P(-22, -12, -4, 0.0, 0.6, 0.0, ((-0.4, 1.6, -1.55), 130, 42), ((1.0, -0.6, -1.9), -104, -28)),
        22: P(-6, 8, 0, 0.0, 0.2, -0.3, ((1.3, 2.0, -1.3), 34, 58), ((-1.3, 1.6, -1.5), -34, 52)),
        24: P(0, 26, 0, 0.0, -0.95, -0.6, cut(-46, 16, 1.95, 6), cut(46, 12, 1.95, 6)),
        28: P(6, 38, 6, 0.0, -1.35, -0.7, cut(-108, 26, 1.95, 4), cut(104, -30, 1.95, 4)),
        34: P(10, 42, 8, 0.0, -1.45, -0.7, ((2.4, 1.0, 0.8), -140, 34), ((-2.35, -0.8, 0.7), 128, -30)),
        46: P(8, 35, 6, 0.0, -1.22, -0.7, ((2.35, 1.15, 0.8), -146, 42), ((-2.3, -0.75, 0.7), 134, -22)),
        62: P(10, 30, 4, 0.0, -1.1, -0.65, ((2.3, 0.6, 0.7), -132, 18), ((-2.3, -0.8, 0.5), 124, -34))}, blows=(24,))
    c.guard(84, "inout")
    before = c.sample(0)
    land = ((1.25, -1.45, 0, -30), (-1.3, 0.9, 0, 36))
    ride(c, [(0, 0, before["right_foot"], before["left_foot"]),
             (9, 0, before["right_foot"], before["left_foot"]),
             (15, 1, (0.6, -1.1, 1.3, 0), (-0.6, 0.9, 0.5, 0)),
             (21, 1, (0.7, -1.0, 1.0, 0), (-0.7, 1.4, 0.8, 0)),
             (24, 0, *land), (64, 0, *land),
             (72, 0, STANCE["right_foot"], land[1]),
             (80, 0, STANCE["right_foot"], STANCE["left_foot"])])
    c.travel(12, 23, 3.8)
    return finish(c, [24], 19, 29, 46, 62)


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
    """Crosswind: tucked, then twice round on a tilted axis, one blade high and one low, so they draw two rings."""
    c = Flow("air1", W, 46, STANCE, feel="light")
    c.standing = True
    r = ready_on_torso()
    tuck_r, tuck_l = ((1.7, -0.1, -1.1), (0.75, 0.15, 0.65)), ((-1.7, 0.2, -1.0), (-0.75, 0.25, 0.6))
    high = ((2.6, 1.1, 0.0), (1, 0.28, -0.1))
    low = ((-2.6, 0.0, 0.0), (-1, -0.3, 0.1))
    rows = {0: air_row(14, 24, 0, -0.62, 0.05, r["right"], r["left"]),
            5: air_row(30, -40, 8, -0.2, 0, tuck_r, tuck_l),
            8: air_row(18, 70, 20, 0.1, 0, high, low),
            11: air_row(16, 225, 24, 0.35, -0.1, high, low),
            14: air_row(12, 370, 22, 0.15, -0.1, high, low),
            17: air_row(8, 500, -18, 0.2, -0.1, ((2.6, 0.0, 0.0), (1, -0.35, -0.1)), ((-2.6, 1.1, 0.0), (-1, 0.3, 0.1))),
            21: air_row(14, 660, -24, 0.45, -0.1, ((2.6, 0.0, 0.0), (1, -0.35, -0.3)), ((-2.6, 1.1, 0.0), (-1, 0.3, -0.3))),
            26: air_row(24, 735, -10, 0.2, -0.1, ((2.3, 0.4, 0.6), (0.6, 0.3, 0.75)), ((-2.3, 0.4, 0.6), (-0.6, 0.3, 0.75))),
            34: air_row(16, 752, -4, 0.0, 0, ((2.2, 0.1, 0.5), (0.7, 0.1, 0.7)), ((-2.2, 0.1, 0.5), (-0.7, 0.1, 0.7))),
            46: air_row(14, 744, 0, -0.62, 0.05, r["right"], r["left"])}
    whirl(c, rows)
    ride(c, [(0, 0, STANCE["right_foot"], STANCE["left_foot"]),
             (5, 1, (0.55, -0.4, 1.3, 0), (-0.55, 0.5, 1.4, 0)),
             (11, 1, (0.6, -0.5, 1.2, 0), (-0.6, 0.6, 1.1, 0)),
             (19, 1, (0.7, -1.4, 0.7, 0), (-0.7, 1.4, 0.4, 0)),
             (28, 1, (0.75, -1.0, 0.9, 0), (-0.75, 1.0, 0.7, 0)),
             (37, 0, (0.9, -1.0, 0, -8), (-0.95, 0.9, 0, 42)),
             (46, 0, STANCE["right_foot"], STANCE["left_foot"])])
    return finish(c, [14, 22], 8, 26, 24, 30)


def air2():
    """Twin Fall: arched back with both blades over his head, a whole somersault, and both driven into the floor."""
    c = Flow("air2", W, 64, STANCE, feel="light")
    c.standing = True
    r = ready_on_torso()
    up_r, up_l = ((1.7, 2.3, 0.2), (-0.25, 0.75, 0.65)), ((-1.7, 2.3, 0.2), (0.25, 0.75, 0.65))
    fwd_r, fwd_l = ((2.1, 1.7, -0.7), (0.15, 0.95, -0.25)), ((-2.1, 1.7, -0.7), (-0.15, 0.95, -0.25))
    down_r, down_l = ((2.3, 0.15, -0.9), (0.8, 0.2, -0.56)), ((-2.3, 0.15, -0.9), (-0.8, 0.2, -0.56))
    out_r, out_l = ((2.5, -0.5, 0.35), (0.85, -0.3, 0.45)), ((-2.5, -0.5, 0.35), (-0.85, -0.3, 0.45))
    rows = {0: air_row(14, 24, 0, -0.62, 0.05, r["right"], r["left"]),
            5: air_row(-30, 0, 0, 0.3, 0.1, up_r, up_l),
            8: air_row(-22, 0, 0, 0.55, 0.1, up_r, up_l),
            11: air_row(60, 0, 0, 0.6, 0, fwd_r, fwd_l),
            14: air_row(170, 0, 0, 0.65, -0.1, fwd_r, fwd_l),
            17: air_row(280, 0, 0, 0.5, -0.2, up_r, up_l),
            20: air_row(345, 0, 0, 0.55, -0.3, up_r, up_l),
            22: air_row(380, 0, 0, 0.0, -0.4, fwd_r, fwd_l),
            24: air_row(398, 0, 0, -1.2, -0.55, down_r, down_l),
            28: air_row(404, 0, 0, -1.35, -0.55, down_r, down_l),
            33: air_row(393, 0, 0, -1.2, -0.55, out_r, out_l),
            39: air_row(384, 4, 0, -1.02, -0.5, ((2.55, -0.2, 0.4), (0.85, -0.05, 0.45)), ((-2.55, -0.2, 0.4), (-0.85, -0.05, 0.45))),
            46: air_row(390, 6, 0, -1.18, -0.5, out_r, out_l),
            64: air_row(374, 24, 0, -0.62, 0.05, r["right"], r["left"])}
    whirl(c, rows, 3.2)
    kneel = ((1.05, -1.6, 0, -14), (-0.9, 1.6, 0, 20))
    ride(c, [(0, 0, STANCE["right_foot"], STANCE["left_foot"]),
             (5, 1, (0.6, 0.7, 0.5, 0), (-0.6, 1.1, 0.7, 0)),
             (11, 1, (0.6, -0.8, 1.4, 0), (-0.6, -0.4, 1.3, 0)),
             (17, 1, (0.6, -0.9, 1.4, 0), (-0.6, -0.3, 1.3, 0)),
             (21, 1, (0.7, -0.9, 0.8, 0), (-0.7, 1.2, 0.7, 0)),
             (24, 0, *kneel), (46, 0, *kneel),
             (54, 0, STANCE["right_foot"], kneel[1]),
             (62, 0, STANCE["right_foot"], STANCE["left_foot"])])
    finish(c, [24], 9, 28, 41, 46)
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
        c.key(f, "linear", hips=(0.05 + 0.1 * shift, -0.62 + 0.08 * breath, 0.05, -14 + 2.5 * breath, 24 + 3.5 * sin(a - 0.4), 2 * shift),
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
