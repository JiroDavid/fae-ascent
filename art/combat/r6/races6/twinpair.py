"""pair6.Duel.sweep for two weapons (daggers, claws): the rows of Duel.sweep for the right hand and the same with an l in
front for the left one. Used by umbral_finish.py and felyn_finish.py.

    on      0 to 1: the weapon points at the chest of that frame
    reach   0 to 1: the arm does too, so arm and weapon are one line
    depth   right hand: exactly so many studs from the fist to the chest, the body is shifted after it (needs on)
            left hand: the arm slides towards it
    ox oy oz    the point beside the chest that is meant, in the root's space"""
from math import atan2, asin, degrees, radians

import body6 as B
import pair6
import rigmath as R
from heavy6 import least_roll, smooth, way
from rigmath import add, sub, mul, size, unit

BODY = ("yaw", "lean", "side", "x", "y", "z")
HAND = ("arm", "lift", "slide", "blade", "tilt", "on", "reach", "depth", "ox", "oy", "oz")


def angles(v):
    return degrees(atan2(-v[0], -v[2])), degrees(asin(max(-1, min(1, v[1]))))


def mix(a, b, w):
    return add(mul(a, 1 - w), mul(b, w))


def standing(d, claws=False):
    """The row of the stance, for the first and the last frame of a sweep."""
    pose = d.sample(0)
    torso = R.motion(pose["hips"])
    out = dict(zip(("x", "y", "z"), pose["hips"]))
    out["side"] = degrees(asin(max(-1, min(1, -torso.y[0]))))
    out["lean"] = -degrees(atan2(torso.y[2], torso.y[1]))
    yaw = out["yaw"] = degrees(atan2(torso.z[0], torso.x[0]))
    for name, l, s in (("right", "", 1), ("left", "l", -1)):
        v = sub(pose[name].p, torso.point((1.5 * s, B.SHOULDER, 0)))
        a, out[l + "lift"] = angles(unit(v))
        out[l + "arm"] = (a - yaw + 180) % 360 - 180
        out[l + "slide"] = size(v) - B.REACH
        out[l + "blade"], out[l + "tilt"] = angles(mul(pose[name].z, -1))
        if claws:
            out[l + "blade"] = (out[l + "blade"] - yaw - out[l + "arm"] + 180) % 360 - 180
            out[l + "tilt"] -= out[l + "lift"]
        for n in ("on", "reach", "depth", "ox", "oy", "oz"):
            out[l + n] = 0
    return out


def turned(row, turns, claws=False):
    """The same stance after so many whole turns to the left."""
    out = dict(row, yaw=row["yaw"] + 360 * turns)
    if not claws:
        out["blade"] += 360 * turns
        out["lblade"] += 360 * turns
    return out


def twin(d, rows, claws=False):
    """claws: blade and tilt are the bend of the wrist away from the arm, not a direction."""
    tracks = {n: [(f, r[n]) for f, r in sorted(rows.items()) if n in r] for n in BODY + HAND + tuple("l" + n for n in HAND)}
    at = lambda n, f: smooth(tracks[n], f) if tracks[n] else 0
    first, last = min(rows), max(rows)
    before = d.sample(first)
    bodies, paths = [], {"": [], "l": []}

    def direction(l, f):
        if claws:
            return way(at("yaw", f) + at(l + "arm", f) + at(l + "blade", f), at(l + "lift", f) + at(l + "tilt", f))
        return way(at(l + "blade", f), at(l + "tilt", f))

    def hand(l, s, f, torso):
        joint = torso.point((1.5 * s, B.SHOULDER, 0))
        goal = add(d.chest(f), (at(l + "ox", f), at(l + "oy", f), at(l + "oz", f)))
        arm = way(at("yaw", f) + at(l + "arm", f), at(l + "lift", f))
        to = unit(sub(goal, joint))
        arm = unit(mix(arm, to, at(l + "reach", f)))
        aim = unit(mix(direction(l, f), to, at(l + "reach", f) if claws else 0))
        fist = add(joint, mul(arm, B.REACH + at(l + "slide", f)))
        on = at(l + "on", f)
        if on > 0:
            aim = unit(mix(aim, unit(sub(goal, fist)), on))
        return joint, goal, arm, aim, fist, on

    for f in range(first, last + 1):
        v = {n: at(n, f) for n in BODY}
        turn = R.rx(-radians(v["lean"])) * R.rz(radians(v["side"])) * R.ry(radians(v["yaw"]))
        x, y, z = (degrees(a) for a in R.to_euler(turn))
        y += 360 * round((v["yaw"] - y) / 360)
        weight = (v["x"], v["y"], v["z"])
        torso = R.motion((*weight, x, y, z))
        joint, goal, _, aim, fist, on = hand("", 1, f, torso)
        depth = at("depth", f)
        if depth > 0 and on > 0:
            fist = add(fist, mul(sub(sub(goal, mul(aim, depth)), fist), on))
            far = sub(fist, joint)
            short = size(far) - max(B.REACH + B.SLIDE[0] + 0.05, min(B.REACH + B.SLIDE[1] - 0.05, size(far)))
            by = mul(unit(far), short)
            weight, torso = add(weight, by), torso.at(add(torso.p, by))
            d.stuck.append((f, short))
        bodies.append((f, (*weight, x, y, z), torso))
        joint, goal, arm, laim, lfist, lon = hand("l", -1, f, torso)
        ldepth = at("ldepth", f)
        if ldepth > 0 and lon > 0:
            want = max(B.SLIDE[0], min(B.SLIDE[1], size(sub(goal, joint)) - ldepth - B.REACH))
            slide = at("lslide", f) * (1 - lon) + want * lon
            lfist = add(joint, mul(arm, B.REACH + slide))
            laim = unit(mix(laim, unit(sub(goal, lfist)), lon))
        paths[""].append((f, aim, fist))
        paths["l"].append((f, laim, lfist))
    for l, name in (("", "right"), ("l", "left")):
        aims = [p[1] for p in paths[l]]
        go = [sub(aims[min(i + 1, len(aims) - 1)], aims[max(i - 1, 0)]) for i in range(len(aims))]
        edge = before[name].y
        found = least_roll([(p[0], p[1], g) for p, g in zip(paths[l], go)], {first: edge}, edge)
        for (f, _, torso), (_, aim, fist), y in zip(bodies, paths[l], found):
            d.key(f, "linear", **{name: torso.inv() * R.grasp(fist, aim, y)})
    for f, hips, _ in bodies:
        d.key(f, "linear", hips=hips)
    d.edge = None
    return d


def step(d, side, first, last, x, z, turn=0, heel=0):
    """A foot on the ground where the root is at `first`, studs from it; it stays there while the root goes on."""
    r = d.root(first).p
    return d.foot(side, first, last, r[0] + x, r[2] + z, turn, heel)


def slides(d, most=0.14):
    """Frames where a sole on the ground moves: (side, frame, studs)."""
    out = []
    for name in ("RL", "LL"):
        last = None
        for f in range(d.length + 1):
            q = d.root(f).inv().point((0, 0, 0))
            p = d.placed(f)[name].point((0, -1, 0))
            if last and p[1] < -2.75 and last[1] < -2.75:
                gone = ((p[0] - last[0]) ** 2 + (p[2] - last[2]) ** 2) ** .5
                if gone > most:
                    out.append((name, f, round(gone, 2)))
            last = p
    return out


def follow(d):
    """The bandit goes the travel of the slime's scene too, in the game: further or less far by the difference in radius."""
    if d.kind == "bandit":
        made = pair6.host(d.pair.race, "small")
        more = made.rig.data["radius"] - (d.pair.far - d.pair.gap)
        d.pair.way = [(f, x, y, z + more) for f, x, y, z in made.way]
