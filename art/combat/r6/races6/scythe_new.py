"""The noxling's scythe, the live set with its parked stretches filled (owner, 2027-01-01, after Maka): the same five
blows on the same frames, and after them the haft goes on: over the nape, a whirl over the head, a twirl behind it,
across the back, a pass from hand to hand behind the back, a wheel about the middle of the haft.

    cd art/combat/r6; P=/mnt/e/tools/fae-py/bin/python3
    $P -B races6/scythe_new.py check | film [m1_1 ..] | preview | export

The clips come from noxling_combo.py (combo) and night_scythe.py (air), which made what was live. A trick is a window of
frames that starts and ends on the pose that was there, so blows, seams and turn counts stay. A row says: R, L the fists
as the torso sees them (right, up, ahead), aim the blade (azimuth from the chest, + to his left, and elevation), s how far
the haft is slid so the fist sits that much nearer the blade (1.7 is the middle), dyaw.. what the body does on top.
"""
import os
import re
import sys
from math import atan2, asin, cos, degrees, radians, sin, pi

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import rigmath as R
import body6 as B
import draw6 as D
import noxling_combo as N
import night_scythe as G
from noxling_home import least_roll
from katana_two import pchip, block as lua_block
from rigmath import CF, add, sub, mul, dot, cross, size, unit

# the silhouette of the mesh that is in the game (8.4 long, the crescent reaching 4 off the haft), for the pictures
D.WEAPONS["scythe"] = [((.3, .3, 8.4), (0, 0, -1.7), (60, 44, 52)), ((.16, 1.3, .9), (0, -.6, -5.3), (205, 210, 225)),
                       ((.14, 1.2, .75), (0, -1.75, -5.05), (205, 210, 225)), ((.12, 1.3, .5), (0, -2.9, -4.6), (225, 228, 240)),
                       ((.1, .9, .28), (0, -3.85, -4.0), (240, 242, 250)), ((.45, .6, .6), (0, 0, -5.4), (150, 40, 60)),
                       ((.36, .36, 1.3), (0, 0, .2), (120, 40, 60))]
TIP_AT = (0, -3.4, -4.3)
BODY = ("dyaw", "dlean", "dside", "dx", "dy", "dz")
UP, AHEAD = (0, 1, 0), (0, 0, 1)


def row(R=None, L=None, aim=None, **rest):
    out = dict(rest)
    for key, value in (("R", R), ("L", L)):
        if value:
            out[key + "r"], out[key + "u"], out[key + "f"] = value
    if aim:
        out["az"], out["el"] = aim
    return out


def way(az, el):
    a, e = radians(az), radians(el)
    return (-sin(a) * cos(e), sin(e), -cos(a) * cos(e))


def turned(v, axis, a):
    k = unit(axis)
    return add(add(mul(v, cos(a)), mul(cross(k, v), sin(a))), mul(k, dot(k, v) * (1 - cos(a))))


def yaw_of(t):
    return degrees(atan2(t.z[0], t.x[0]))


def near(a, b):
    return a + 360 * round((b - a) / 360)


def state(parts):
    """A frame of the clip that is there, as the numbers of a row."""
    t, w = parts["Torso"], parts["RW"]
    aim = mul(w.z, -1)
    out = {}
    for key, at in (("R", w.p), ("L", parts["LA"].point((0, B.FIST, 0)))):
        p = t.inv().point(at)
        out[key + "r"], out[key + "u"], out[key + "f"] = p[0], p[1], -p[2]
    out["az"] = degrees(atan2(-aim[0], -aim[2])) - yaw_of(t)
    out["el"] = degrees(asin(max(-1.0, min(1.0, aim[1]))))
    out["grip"], out["g"], out["s"] = parts["grip"], parts["grip_at"], 0.0
    out.update({k: 0.0 for k in BODY})
    return out


def trick(c, a, b, rows, spins=(), hands=(), feet=(), edge=()):
    """spins: (from, to, axis as the torso has it (right, up, back), whole turns, + to his left). hands: (frame, "R" or
    "L") who holds it. edge: (frame, way as the torso has it) where the edge is told where to look. feet: (frame, channels) keyed on the clip as they are."""
    c.tricks = getattr(c, "tricks", []) + [(a, b, rows, spins, hands, feet, edge)]
    return c


def solve(c):
    tricks = getattr(c, "tricks", [])
    base = c.frames()
    if not tricks:
        return base
    was = {f: base[f] for f in range(c.length + 1)}
    torsos = {f: c.sample(f)["hips"] for f in range(c.length + 1)}
    plans = []
    for a, b, rows, spins, hands, feet, told in tricks:
        keys = {a: state(was[a]), b: state(was[b])}
        # the ends are read the way that is nearest to the row beside them
        inside = sorted(rows)
        for end, beside in ((a, inside[0]), (b, inside[-1])):
            k, other = keys[end], rows[beside]
            if "dyaw" in other:
                # a whole turn that was made is kept
                k["dyaw"] = near(0.0, other["dyaw"])
            if "az" in other:
                flip = (k["az"] + 180, 180 - k["el"])
                cost = lambda az, el: abs(near(az, other["az"]) - other["az"]) + abs(el - other["el"])
                if cost(*flip) < cost(k["az"], k["el"]):
                    k["az"], k["el"] = flip
                k["az"] = near(k["az"], other["az"])
        keys.update({f: dict(r) for f, r in rows.items()})
        names = set(keys[a])
        num = {}
        for n in names:
            pts = [(f - a, keys[f][n]) for f in sorted(keys) if n in keys[f]]
            num[n] = pchip(pts, b - a)
        plans.append((a, b, num, spins, hands, told))
        for f in range(a, b + 1):
            h = torsos[f]
            turn = R.motion(h)
            yaw = yaw_of(turn)
            lean = -degrees(atan2(turn.y[2], turn.y[1]))
            side = degrees(asin(max(-1.0, min(1.0, -turn.y[0]))))
            i = f - a
            yaw += num["dyaw"][i]
            lean += num["dlean"][i]
            side += num["dside"][i]
            m = R.rx(-radians(lean)) * R.rz(radians(side)) * R.ry(radians(yaw))
            x, y, z = (degrees(v) for v in R.to_euler(m))
            y = near(y, h[4] + num["dyaw"][i])
            c.key(f, "linear", hips=(h[0] + num["dx"][i], h[1] + num["dy"][i], h[2] + num["dz"][i], x, y, z))
        for f, channels in feet:
            c.key(f, **channels)
    c.made = c.baked = None
    out = c.frames()
    for a, b, num, spins, hands, told in plans:
        aims, fists = [], []
        for f in range(a, b + 1):
            i, t = f - a, out[f]["Torso"]
            aim = way(yaw_of(t) + num["az"][i], num["el"][i])
            for start, end, axis, turns in spins:
                if start < f < end:
                    x = (f - start) / (end - start)
                    aim = turned(aim, t.turn(axis), 2 * pi * turns * (x - .45 * sin(2 * pi * x) / (2 * pi)))
            aims.append(aim)
            fists.append({k: t.point((num[k + "r"][i], num[k + "u"][i], -num[k + "f"][i])) for k in "RL"})
        who = [([w for at, w in hands if at <= f] or ["R"])[-1] for f in range(a, b + 1)]
        tips = [add(p[w], mul(v, 4.2)) for p, w, v in zip(fists, who, aims)]
        path = [(f, aims[i], mul(sub(tips[min(i + 1, b - a)], tips[max(i - 1, 0)]), 1 / 8.4))
                for i, f in enumerate(range(a, b + 1))]
        ends = {a: mul(was[a]["RW"].y, -1), b: mul(was[b]["RW"].y, -1)}
        ends.update({f: out[f]["Torso"].turn(e) for f, e in told})
        edges = least_roll(path, ends, ends[a])
        edges = clear(edges, aims, [p[w] for p, w in zip(fists, who)], [float(v) for v in num["s"]])
        before = {k: was[max(0, a - 1)]["Torso"].inv() * was[max(0, a - 1)][k + "A"] for k in "RL"}
        grip = np.clip(num["grip"], 0, 1)
        for i, f in enumerate(range(a, b + 1)):
            p, t, w = out[f], out[f]["Torso"], who[i]
            held_side = w
            free = "L" if w == "R" else "R"
            goal = R.grasp(fists[i][w], aims[i], edges[i])
            part, held, _ = B.arm(t, held_side, goal, before[held_side])
            weapon = held * R.move(0, 0, float(num["s"][i]))
            g = float(num["g"][i])
            want = fists[i][free]
            if grip[i] > 0:
                on = held.p if free == "R" else add(held.p, mul(aims[i], -g))
                want = add(mul(want, 1 - grip[i]), mul(on, float(grip[i])))
            other, loose, _ = B.arm(t, free, R.grasp(want, t.turn((0, 0, -1)), (0, -1, 0)), before[free])
            blocks = {held_side: part, free: other}
            # the last frames go back to how the clip that was there holds its arms
            x = max(0.0, 1 - (b - f) / 4, 1 - (f - a) / 3)
            for k in "RL":
                before[k] = t.inv() * blocks[k]
                if x > 0:
                    mine, theirs = t.inv() * blocks[k], was[f]["Torso"].inv() * was[f][k + "A"]
                    blocks[k] = t * R.from_quat(R.slerp(mine.quat(), theirs.quat(), x),
                                                add(mul(mine.p, 1 - x), mul(theirs.p, x)))
                p[k + "A"] = blocks[k]
            p["RW"] = weapon
            p["hold"] = {"RW": w, "LW": "L"}
            p["LW"] = p["LA"] * R.move(0, B.FIST, 0)
            p["grip"] = float(grip[i]) if w == "R" else 0.0
            p["grip_at"] = g - float(num["s"][i])
        # exactly the poses that were there at both ends
        for f in (a, b):
            for k in ("RA", "LA", "RW", "grip", "grip_at", "hold"):
                out[f][k] = was[f][k]
    c.made = out
    return out


def clear(edges, aims, fists, slides, floor=-2.9):
    """Rolls the edge up where the crescent would go into the floor: the least and the evenest roll over the window."""
    turns = np.radians(np.arange(-180, 181, 5))
    cost = []
    for e, aim, at, s in zip(edges, aims, fists, slides):
        low = [(R.grasp(at, aim, turned(e, aim, float(d))) * R.move(0, 0, s)).point(TIP_AT)[1] for d in turns]
        cost.append(40 * np.maximum(0, floor - np.array(low)) + .6 * turns ** 2)
    cost[0] = cost[0] + 1e3 * turns ** 2
    cost[-1] = cost[-1] + 1e3 * turns ** 2
    best, back, steps = cost[0], [], range(-8, 9)
    for c in cost[1:]:
        opts = []
        for j in steps:
            t = np.full_like(best, 1e9)
            t[max(j, 0):len(t) + min(j, 0)] = best[max(-j, 0):len(t) - max(j, 0)]
            opts.append(t + .15 * j * j)
        opts = np.array(opts)
        back.append(opts.argmin(0))
        best = opts.min(0) + c
    i = int(best.argmin())
    roll = [i]
    for pick in reversed(back):
        i -= steps[pick[i]]
        roll.append(i)
    return [turned(e, aim, float(turns[i])) for e, aim, i in zip(edges, aims, reversed(roll))]


def slid(c, keys):
    """Only the haft slid through the fist: keys [(frame, studs)]."""
    out = c.frames()
    a, b = keys[0][0], keys[-1][0]
    num = pchip([(f - a, s) for f, s in keys], b - a)
    for f in range(a, b + 1):
        s = float(num[f - a])
        out[f]["RW"] = out[f]["RW"] * R.move(0, 0, s)
        out[f]["grip_at"] = out[f]["grip_at"] - s
    return c


# ---------------------------------------------------------------- the five blows
def m1_1():
    """The reap runs on up over the nape: his back to the camera, the haft lying across his shoulders, then it rolls off."""
    c = N.m1_1()
    trick(c, 30, 52, {
        34: row(R=(1.9, 1.0, .9), L=(-2.5, .0, .8), aim=(70, 12), s=.9, grip=0, g=1.1, dyaw=-30, dlean=-8, dy=.2),
        38: row(R=(1.5, 1.7, -.55), L=(-2.8, .1, .5), aim=(96, 8), s=1.6, grip=0, dyaw=-74, dlean=-20, dy=.45, dside=-4),
        41: row(R=(1.4, 1.7, -.65), L=(-2.8, .2, .4), aim=(99, 5), s=1.6, grip=0, dyaw=-86, dlean=-22, dy=.45, dside=-5),
        46: row(R=(2.2, .8, .6), L=(-1.8, -.2, 1.2), aim=(72, 8), s=.9, grip=0, dyaw=-30, dlean=-6, dy=.15)},
        edge=[(f, (0, -1, 0)) for f in (37, 40, 43)])
    return c


def m1_2():
    """The rip does not stop at the top: the fist stays over his head and the whole scythe goes once round above it."""
    c = N.m1_2()
    over = dict(R=(1.55, 2.35, .25), L=(-2.8, -.2, .5))
    trick(c, 28, 52, {
        33: row(**over, aim=(-40, 16), s=1.7, grip=0, dside=12, dlean=-4, dy=.3),
        40: row(**over, aim=(-55, 10), s=1.7, grip=0, dside=18, dlean=-6, dy=.4),
        45: row(R=(1.7, 2.3, .4), L=(-2.8, -.2, .4), aim=(-50, 20), s=1.5, grip=0, dside=10, dy=.2),
        48: row(R=(2.4, 1.7, .8), L=(-3.0, .4, -.1), aim=(-48, 38), s=.5, grip=0, dy=-.08)},
        spins=[(30, 46, (.3, .95, 0), -1)])
    return c


def m1_3():
    """Two of them. On the way up a whirl behind his head with the claw left on the man; after the yank the haft swings on
    round and lies across his back while he looks over his shoulder."""
    c = N.m1_3()
    crown = dict(R=(1.0, 2.35, -.35), L=(-1.6, .8, 1.7))
    trick(c, 5, 25, {
        9: row(**crown, aim=(-100, 20), s=1.7, grip=0, g=1.1, dlean=-6, dside=6),
        15: row(**crown, aim=(-125, 10), s=1.7, grip=0, dlean=-8, dside=10),
        20: row(**crown, aim=(-145, 4), s=1.5, grip=0, dlean=-3, dside=4),
        23: row(R=(.9, 2.1, -.1), L=(.1, 1.4, .8), aim=(-158, -8), s=.4, grip=1)},
        spins=[(8, 22, (.25, .97, 0), -1)])
    trick(c, 52, 72, {
        57: row(R=(2.3, -.1, .1), L=(-1.6, .1, 1.5), aim=(30, 6), s=1.2, grip=0, g=1.1, dyaw=45, dlean=8, dy=.15),
        61: row(R=(.7, .1, -1.0), L=(-.6, -.3, -.9), aim=(-80, 32), s=1.6, grip=1, g=1.1, dyaw=90, dlean=-6, dy=.15),
        66: row(R=(.6, .15, -1.0), L=(-.6, -.35, -.9), aim=(-84, 38), s=1.7, grip=1, g=1.1, dyaw=94, dlean=-4, dy=.05),
        69: row(R=(2.2, -.2, .1), L=(-1.2, -.2, 1.3), aim=(20, 22), s=1.0, grip=0, g=.2, dyaw=40, dlean=8)})
    return c


def m1_4():
    """As the turn dies the haft goes behind his back, changes hands there, comes out on the left and is handed back."""
    c = N.m1_4()
    behind = (.15, -.25, -1.0)
    trick(c, 40, 66, {
        44: row(R=(2.3, -.2, .5), L=(-2.4, -.1, .9), aim=(140, 0), s=1.3, grip=0, g=1.1, dyaw=-26, dlean=-8, dy=.25),
        47: row(R=(1.9, -.3, -.6), L=(-1.9, -.3, .1), aim=(172, -2), s=1.6, grip=0, dyaw=-66, dlean=-18, dy=.4),
        49: row(R=behind, L=behind, aim=(112, 2), s=1.7, grip=0, dyaw=-88, dlean=-22, dy=.45),
        52: row(R=behind, L=behind, aim=(94, 4), s=1.7, grip=0, dyaw=-94, dlean=-22, dy=.45),
        54: row(R=(1.9, -.2, -.3), L=(-2.4, -.3, -.2), aim=(52, 2), s=1.7, grip=0, dyaw=-66, dlean=-16, dy=.35),
        55: row(R=(2.5, .2, .4), L=(-2.3, -.2, .8), aim=(6, -2), s=1.6, grip=0, dyaw=-32, dlean=-9, dy=.2),
        57: row(R=(.1, -.3, 1.35), L=(.1, -.3, 1.35), aim=(40, 2), s=.9, grip=0, dyaw=-6, dlean=-2),
        59: row(R=(.4, -.3, 1.35), L=(-.3, -.25, 1.25), aim=(44, 4), s=.4, grip=1, g=-.3)},
        hands=[(40, "R"), (50, "L"), (57, "R")], edge=[(f, (0, 1, 0)) for f in (47, 50, 52, 54, 55, 57)])
    return c


def m1_5():
    """Last Rites, and when no other blow follows: he rips it out, wheels it about the middle of the haft, turns once with
    it changing hands behind his back and settles into the guard."""
    c = N.m1_5()
    front = dict(R=(1.7, 1.25, 1.35), L=(-2.8, .3, .2))
    behind = (.15, -.25, -1.0)
    trick(c, 50, 76, {
        55: row(dlean=12, dy=-.22, grip=1),
        61: row(dlean=-16, dy=.32, grip=1),
        69: row(dlean=4, dy=-.08, grip=1)})
    trick(c, 77, 126, {
        82: row(R=(1.2, 1.7, 1.3), L=(-1.4, .2, 1.2), aim=(-40, 55), s=1.0, grip=0, g=1.1, dyaw=-30, dlean=-28, dy=.8),
        86: row(**front, aim=(-75, 40), s=1.7, grip=0, dyaw=-55, dlean=-36, dy=1.0),
        94: row(**front, aim=(-80, 35), s=1.7, grip=0, dyaw=-55, dlean=-36, dy=1.05),
        101: row(**front, aim=(-90, 10), s=1.7, grip=0, dyaw=-30, dlean=-30, dy=.9),
        106: row(R=(2.4, -.1, .4), L=(-2.3, -.2, .6), aim=(-185, -2), s=1.6, grip=0, dyaw=140, dlean=-30, dy=.75),
        110: row(R=behind, L=behind, aim=(-255, 2), s=1.7, grip=0, dyaw=320, dlean=-27, dy=.6),
        113: row(R=behind, L=behind, aim=(-266, 4), s=1.7, grip=0, dyaw=360, dlean=-26, dy=.55),
        117: row(R=(2.4, .1, .2), L=(-2.4, -.2, .5), aim=(-350, 2), s=1.5, grip=0, dyaw=366, dlean=-18, dy=.4),
        121: row(R=(.15, -.2, 1.35), L=(.15, -.2, 1.35), aim=(-400, 30), s=.8, grip=0, dyaw=362, dlean=-6, dy=.05),
        123: row(R=(.3, -.1, 1.15), L=(-.1, -.5, 1.0), aim=(-405, 58), s=.35, grip=1, g=1.1, dyaw=360, dy=-.22)},
        spins=[(84, 101, (0, .5, -.87), 1)], hands=[(77, "R"), (111, "L"), (121, "R")], edge=[(f, (0, 1, 0)) for f in (108, 111, 113, 116)],
        feet=[(84, dict(ride=0)), (99, dict(ride=0, right_foot=(.85, -3.2, 0, 8), left_foot=(-.8, .45, 0, 48))),
              (103, dict(ride=1, right_foot=(.65, -.35, .35, 0), left_foot=(-.65, .45, 0, 0))),
              (116, dict(ride=1, right_foot=(.65, .3, 0, 0), left_foot=(-.65, -.4, .45, 0))),
              (122, dict(ride=0, right_foot=(.95, .75, 0, -40), left_foot=(-.75, -.9, 0, 6)))])
    return c


def air1():
    """The second turn goes about the middle of the haft."""
    c = G.air1()
    return slid(c, [(24, 0), (30, 1.7), (38, 1.7), (46, 0)])


def air2():
    c = G.air2()
    return slid(c, [(6, 0), (12, 1.4), (20, 1.4), (27, 0)])


COMBO = {"m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
AIR = {"air1": air1, "air2": air2}
CLIPS = {**COMBO, **AIR}
PLAIN = {**{n: getattr(N, n) for n in COMBO}, "air1": G.air1, "air2": G.air2}
BLOWS = {"m1_1": (26,), "m1_2": (25,), "m1_3": (30, 50), "m1_4": (38,), "m1_5": (46,), "air1": (22,), "air2": (34,)}
# the frame the next blow takes over at, from Data/Kits/noxling.luau
CANCELS = {"m1_1": 45, "m1_2": 45, "m1_3": 66, "m1_4": 60, "m1_5": 71}
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
OUT = os.path.join(ROOT, "art", "out", "work", "moves-2027-01-01", "scythe")


def made(name):
    c = CLIPS[name]()
    if not getattr(c, "done", False):
        solve(c)
        c.done = True
    return c


def check():
    for name in CLIPS:
        c, old = made(name), PLAIN[name]()
        fr, ref = c.frames(), old.frames()
        off = 0
        for h in BLOWS[name]:
            for f in range(h - 3, h + 3):
                for k in ("Torso", "RA", "LA", "RL", "LL", "RW"):
                    off = max(off, size(sub(fr[f][k].p, ref[f][k].p)), radians(R.quat_angle(fr[f][k].quat(), ref[f][k].quat())))
        tip = [p["RW"].point(TIP_AT)[1] for p in fr]
        butt = [p["RW"].point((0, 0, 2.4 + 0))[1] for p in fr]
        spin = np.array([R.quat_angle((a["RA" if a["hold"]["RW"] == "R" else "LA"].inv() * a["RW"]).quat(),
                                      (b["RA" if b["hold"]["RW"] == "R" else "LA"].inv() * b["RW"]).quat())
                         for a, b in zip(fr, fr[1:])])
        gap = [size(sub(p["LA"].point((0, B.FIST, 0)), p["RW"].point((0, 0, p["grip_at"])))) for p in fr]
        two = sum(p["grip"] > .99 for p in fr)
        worst = max([(round(g, 2), f) for f, (g, p) in enumerate(zip(gap, fr)) if p["grip"] > .99] or [(0, 0)])
        swaps = []
        for f in range(1, len(fr)):
            a, b = fr[f - 1]["hold"]["RW"], fr[f]["hold"]["RW"]
            if a != b:
                L = fr[f]["LA"].point((0, B.FIST, 0))
                Rr = fr[f]["RA"].point((0, B.FIST, 0))
                swaps.append((f, b, round(size(sub(L, Rr)), 2)))
        marks = {k: v for k, v in c.marks.items() if k.startswith("hit")}
        print(f"{name:5} len {c.length} {marks} off at blows {off:.3f}  low blade {min(tip):.2f} butt {min(butt):.2f} "
              f"(floor -3; before {min(p['RW'].point(TIP_AT)[1] for p in ref):.2f}) fastest in hand {spin.max():.0f} deg@{int(spin.argmax())} "
              f"both fists {two}/{len(fr)} gap {worst} swaps(fists apart) {swaps}")


def shot(px, view, c, fr, f, label, mark=False):
    s = D.Shot(px, view, fov=58, look=(0, -.4, 0))
    s.floor(c.moved(f) if hasattr(c, "moved") else 0.0)
    s.body(fr[f], "scythe")
    return s.done(label, mark)


def film(names, views=("game", "side"), step=2):
    os.makedirs(OUT, exist_ok=True)
    for name in names or CLIPS:
        c = made(name)
        fr = c.frames()
        for view in views:
            cells = [shot(200, view, c, fr, f, f"{name} f{f}", f in BLOWS[name]) for f in range(0, c.length + 1, step)]
            D.sheet(cells, 9, os.path.join(OUT, f"{name}_{view}.jpg"))
            print(os.path.join(OUT, f"{name}_{view}.jpg"))


def preview():
    import subprocess
    os.makedirs(OUT, exist_ok=True)
    clips = {n: made(n) for n in COMBO}
    # the chain as it is pressed, then every blow to its end
    order = [(n, CANCELS[n] if n != "m1_5" else clips[n].length) for n in COMBO] + [(n, clips[n].length) for n in COMBO]
    frames = []
    for i, (n, last) in enumerate(order):
        c, fr = clips[n], clips[n].frames()
        for f in range(last + 1):
            tag = f"{'chain' if i < 5 else 'alone'} {n} f{f}"
            a, b = (shot(360, v, c, fr, f, tag, f in BLOWS[n]) for v in ("game", "side"))
            both = D.Image.new("RGB", (720, 360))
            both.paste(a, (0, 0))
            both.paste(b, (360, 0))
            frames.append(both)
    slow = [x for x in frames for _ in range(4)]
    path = os.path.join(OUT, "preview.mp4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "720x360", "-r", "60", "-i", "-",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", path], stdin=subprocess.PIPE)
    for im in frames + slow:
        p.stdin.write(im.tobytes())
    p.stdin.close()
    assert p.wait() == 0
    print(path, len(frames), "frames at full speed, then quarter")


def export():
    data = os.path.join(ROOT, "src", "shared", "Data")
    for file, names in (("Clips6Noxling.luau", COMBO), ("Clips6NoxlingAir.luau", AIR)):
        path = os.path.join(data, file)
        with open(path, newline="") as f:
            text = f.read().replace("\r", "")
        for name in names:
            c = made(name)
            c.travels = getattr(c, "travels", [])
            if name in CANCELS:
                c.mark("cancel", CANCELS[name])
            new = lua_block("noxling_" + name, c)
            text, n = re.subn(r"\n\tnoxling_%s = \{\n.*?\n\t\}," % name, lambda _: "\n" + new, text, flags=re.S)
            assert n == 1, name
        who = "races6/scythe_new.py export (combo and air; idle and walk from moves6.py)"
        text = re.sub(r"-- generated by [^\n]*?,( never edited by hand)", rf"-- generated by art/combat/r6/{who},\1", text, count=1)
        assert len(text) < 200000, (file, len(text))
        with open(path, "w", newline="\n") as f:
            f.write(text)
        print(file, len(text))


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "film":
        film(sys.argv[2:])
    else:
        {"check": check, "preview": preview, "export": export}[what]()
