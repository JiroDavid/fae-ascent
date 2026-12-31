"""The six block body (R6) in plain Python, and how a pose becomes it. The same rules run in src/client/Body6.luau.

A pose says where the fists, the feet and the weight are (the format of clip.py). Here an arm is one stiff block: it turns
round its shoulder until the fist is on the spot, and slides a little out of the shoulder or into it for the rest. A leg
does the same, what it is too long goes up into the torso where nobody sees it. The weapon is a part of its own: it sits in
a fist, or it flies.
"""
import os
import sys
from math import sqrt, radians, atan2, cos, sin, pi

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import rigmath as R
from rigmath import CF, move, add, sub, mul, dot, cross, size, unit, clamp

SIZES = {"Torso": (2, 2, 1), "Head": (1.2, 1.2, 1.2), "RA": (1, 2, 1), "LA": (1, 2, 1), "RL": (1, 2, 1), "LL": (1, 2, 1)}
PARTS = ("Torso", "Head", "RA", "LA", "RL", "LL")
SHOULDER, HIP = 0.5, -1.0
# where the middle of the handle is in the arm block, and how far that is from the shoulder
FIST = -0.8
REACH = 0.5 - FIST
SLIDE = (-0.35, 0.7)            # how far an arm may go into its shoulder, and out of it
LEG = (-0.75, 0.2)
SINK = 0.1                      # a corner of a tilted leg may be this deep in the floor


def carried(rest, now):
    """The shortest turn that takes one direction to another, as a CF."""
    a, b = unit(rest), unit(now)
    w, c = cross(a, b), dot(a, b)
    if c < -0.9995:
        return R.rx(pi)
    k = 1 / (1 + c)

    def t(v):
        u = cross(w, v)
        return add(add(v, u), mul(cross(w, u), k))
    return CF((0, 0, 0), t((1, 0, 0)), t((0, 1, 0)), t((0, 0, 1)))


def spun(cf, a):
    return cf * R.ry(a)


def arm(torso, side, goal, before=None, turn=radians(12)):
    """goal: where the fist should be, turned like the weapon. The block, the fist, and how far it missed.
    before: the block of the frame before, in torso space. With it the block is carried on from there and only creeps
    (turn radians at most) to the nearest side of the fist, so it never snaps a quarter round."""
    s = 1 if side == "R" else -1
    joint = torso.point((1.5 * s, SHOULDER, 0))
    way = sub(goal.p, joint)
    far = size(way)
    way = unit(way) if far > 0.05 else torso.turn((0, -1, 0))
    slide = clamp(far - REACH, *SLIDE)
    if before is not None:
        was = torso.rot() * before.rot()
        cf = carried(was.turn((0, -1, 0)), way) * was
        h = cf.back(goal.z)
        flat = sqrt(h[0] ** 2 + h[2] ** 2)
        a = (atan2(h[0], h[2]) + pi / 4) % (pi / 2) - pi / 4
        cf = spun(cf, clamp(a * clamp((flat - 0.3) / 0.3, 0, 1), -turn, turn))
        mid = add(joint, mul(way, slide + 0.5))
        fist = add(joint, mul(way, slide + REACH))
        return cf.at(mid), goal.at(fist), size(sub(fist, goal.p))
    cf = torso.rot() * carried((0, -1, 0), torso.back(way))
    # the block turns round its own length until a side of the fist lies along the handle, never more than an eighth
    h = cf.back(goal.z)
    flat = sqrt(h[0] ** 2 + h[2] ** 2)
    if flat > 0.3:
        a = atan2(h[0], h[2])
        a = (a + pi / 4) % (pi / 2) - pi / 4
        cf = spun(cf, a * clamp((flat - 0.3) / 0.3, 0, 1))
    mid = add(joint, mul(way, slide + 0.5))
    fist = add(joint, mul(way, slide + REACH))
    return cf.at(mid), goal.at(fist), size(sub(fist, goal.p))


def leg(torso, side, foot, ride=0.0):
    """foot: the sole on the ground as a CF."""
    s = 1 if side == "R" else -1
    joint = torso.point((0.5 * s, HIP, 0))
    aim = foot.p
    for _ in range(3):
        way = unit(sub(aim, joint))
        tilt = sqrt(max(0, 1 - way[1] ** 2))
        up = max(0, 0.5 * tilt - SINK) * (1 - ride)
        aim = add(foot.p, (0, up, 0))
    far = size(sub(aim, joint))
    way = unit(sub(aim, joint))
    slide = clamp(far - 2, *LEG)
    cf = torso.rot() * carried((0, -1, 0), torso.back(way))
    # toes: the turn of the foot round the leg, as far as a stiff leg can show it
    x = cf.back(foot.z)
    a = atan2(x[0], x[2])
    a = clamp(a, -0.8, 0.8) * (1 - ride)
    cf = spun(cf, a)
    return cf.at(add(joint, mul(way, slide + 1))), abs(far - 2 - slide)


def head(torso, pose):
    share, gaze, h = pose["ride"], pose["gaze"], pose["head"]
    face = R.blend(CF(), torso.rot(), share)
    x, y, z = R.to_euler(torso.rot().inv() * face)
    turn = (R.ry(clamp(y * 0.95, -1.35, 1.35) * gaze + radians(h[1])) * R.rx(clamp(x * 0.8, -0.8, 0.8) * gaze + radians(h[0]))
            * R.rz(clamp(z * 0.5, -0.4, 0.4) * gaze + radians(h[2])))
    return torso * move(0, 1, 0) * turn * move(0, 0.5, 0)


def solve(pose, before=None, turn=radians(12)):
    """Parts in the space of the root: the six blocks, and RW and LW, what is in the right and the left fist."""
    out, miss = {}, {}
    torso = pose.get("torso") or R.motion(pose["hips"])
    out["Torso"], out["Head"] = torso, head(torso, pose)
    before = before or {}
    out["RA"], out["RW"], miss["RA"] = arm(torso, "R", pose["right"], before.get("RA"), turn)
    left = pose["left"]
    if pose["grip"] > 0:
        at = out["RW"].point((0, 0, pose["grip_at"]))
        left = R.blend(left, out["RW"].at(at), pose["grip"])
    out["LA"], out["LW"], miss["LA"] = arm(torso, "L", left, before.get("LA"), turn)
    whole = torso * move(0, 0, 0)
    for side, name in (("R", "right_foot"), ("L", "left_foot")):
        sole = R.sole(pose[name], (pose["ride"], whole))
        out[side + "L"], miss[side + "L"] = leg(torso, side, sole, pose["ride"])
    return out, miss


def from15(parts, grip=0):
    """The same out of the fifteen parts of an old clip (rigmath.forward): what the game does with everything that has no
    clip of its own for the six blocks."""
    low, up = parts["LowerTorso"], parts["UpperTorso"]
    bottom, top = low.point((0, -0.2, 0)), up.point((0, 0.8, 0))
    y = unit(sub(top, bottom))
    z = R.from_quat(R.slerp(low.quat(), up.quat(), 0.7)).z
    z = unit(sub(z, mul(y, dot(z, y))))
    torso = CF(add(bottom, y), cross(y, z), y, z)
    out = {"Torso": torso, "Head": parts["Head"].at(add(torso.point((0, 1, 0)), parts["Head"].turn((0, 0.5, 0))))}
    miss = {}
    for s, side in (("R", "Right"), ("L", "Left")):
        out[s + "A"], out[s + "W"], miss[s + "A"] = arm(torso, s, parts[side + "Hand"])
        foot = parts[side + "Foot"] * move(0, -0.15, 0)
        air = clamp((foot.p[1] - R.FLOOR) / 0.6, 0, 1)
        out[s + "L"], miss[s + "L"] = leg(torso, s, foot, air)
    return out, miss
