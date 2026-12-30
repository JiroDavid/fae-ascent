"""The attackers of the zephyrin and melodin finishers, whose bodies hang on their weapon: every row places the body,
and where `on` is 1 the body is moved so that the fist is `depth` behind the chest along the weapon.

Rows go in the root's space, angles as in heavy6.way (yaw 90 is his left, tilt 90 is up):
    x y z           the weight              p w r       hips: pitch (negative is forward), yaw, roll
    ay al s         weapon arm and slide    by bt       where the weapon points
    on depth        held in the enemy       ox oy oz    beside the chest
    level           with on: the arm lifts itself and the body keeps its height
    fy fl fs        the other arm           join at     that hand on the handle instead, at studs behind the fist
A field that is left out goes on to its next key."""
from math import asin, atan2, degrees, sqrt

from heavy6 import smooth, way, least_roll
import body6 as B
import draw6
import pair6
import rigmath as R
from rigmath import add, sub, mul, move, size, unit


def angles(v):
    v = unit(v)
    return degrees(atan2(-v[0], -v[2])), degrees(asin(max(-1, min(1, v[1]))))


def main_hand(d):
    return "left" if d.weapon == "lute" else "right"


def home_row(d, turn=0, flip=0):
    """The guard as a row, so that a scene begins and ends in it."""
    d.guard(0)
    pose = d.sample(0, resolved=False)
    h, torso = pose["hips"], R.motion(pose["hips"])
    lead = main_hand(d)
    row = dict(x=h[0], y=h[1], z=h[2], p=h[3] + flip, w=h[4] + turn, r=h[5], on=0, join=0)
    for hand, names, side in ((lead, ("ay", "al", "s"), 1), ("left" if lead == "right" else "right", ("fy", "fl", "fs"), 0)):
        s = 1.5 if hand == "right" else -1.5
        cf = torso * pose[hand]
        arm = sub(cf.p, torso.point((s, B.SHOULDER, 0)))
        yaw, up = angles(arm)
        row.update({names[0]: yaw + turn, names[1]: up, names[2]: size(arm) - B.REACH})
        if side:
            aim = angles(mul(cf.z, -1))
            row.update(by=aim[0] + turn, bt=aim[1])
    return row


# how much of the left arm points across to the right when both fists hold the lute
INN = 0.72


def near(value, other):
    return value + 360 * round((other - value) / 360)


def draw(d, rows, offset=None, edges=None, keep=None):
    """offset(frame, aim, edge) -> studs from the chest to the fist's line, for a weapon that does not go through.
    keep = (first, last, way, most): from first to last the body backs off along way, softly, until the bowl is no deeper."""
    fields = {n for row in rows.values() for n in row}
    tracks = {n: [(f, row[n]) for f, row in sorted(rows.items()) if n in row] for n in fields}
    at = lambda n, f, usual=0: smooth(tracks[n], f) if n in tracks else usual
    first, last = min(rows), max(rows)
    lead = main_hand(d)
    s = 1.5 if lead == "right" else -1.5
    aims = []
    for f in range(first, last + 1):
        aim = way(at("by", f), at("bt", f))
        go = sub(way(at("by", f + 0.5), at("bt", f + 0.5)), way(at("by", f - 0.5), at("bt", f - 0.5)))
        aims.append((f, aim, go))
    d.guard(0)
    home_edge = mul(d.sample(0)[lead].y, -1)
    pins = {first: home_edge, last: home_edge, **(edges or {})}
    found = least_roll(aims, pins, home_edge)
    if offset:
        offset.aims = {f: (aim, edge) for (f, aim, _), edge in zip(aims, found)}

    def run(push):
        anchor, drawn = None, []
        for (f, aim, _), edge in zip(aims, found):
            while True:
                v = {n: at(n, f) for n in ("x", "y", "z", "p", "w", "r", "ay", "al", "s", "fy", "fl", "fs", "on", "depth", "ox", "oy", "oz", "join", "level")}
                hips = (v["x"], v["y"], v["z"], v["p"], v["w"], v["r"])
                torso = R.motion(hips)
                shoulder = torso.point((s, B.SHOULDER, 0))
                goal = None
                if v["on"] > 0:
                    goal = add(d.chest(f), (v["ox"], v["oy"], v["oz"]))
                    if offset:
                        goal = add(goal, offset(f, aim, edge))
                    goal = add(goal, push.get(f, (0, 0, 0)))
                    goal = sub(goal, mul(aim, v["depth"]))
                lift = v["al"]
                solve = goal and v["level"] > 0 and anchor is not None
                if solve:
                    # in the enemy the body stays where the blow put it and the arm finds the weapon, so that the feet stay put
                    hips = (*add(hips[:3], mul(anchor, v["on"])), *hips[3:])
                    torso = R.motion(hips)
                    shoulder = torso.point((s, B.SHOULDER, 0))
                if goal and v["level"] > 0 and not solve:
                    # the arm points up or down as far as it takes, so that the body keeps its height and the feet their ground
                    need = degrees(asin(max(-0.9, min(0.9, (goal[1] - shoulder[1]) / (B.REACH + v["s"])))))
                    lift += (need - lift) * v["level"] * v["on"]
                arm = way(v["ay"], lift)
                long = v["s"]
                if solve:
                    to = sub(goal, shoulder)
                    # only the height is the arm's to find: what is left over shifts the body along the floor, never up
                    flat = max(0.01, (to[0] ** 2 + to[2] ** 2) ** 0.5)
                    long += (max(-0.5, min(0.9, size(to) - B.REACH)) - long) * v["on"]
                    up = max(-0.97, min(0.97, to[1] / (B.REACH + long)))
                    found_ = (to[0] / flat * sqrt(1 - up * up), up, to[2] / flat * sqrt(1 - up * up))
                    arm = unit(add(mul(arm, 1 - v["on"]), mul(found_, v["on"])))
                if lead == "left" and v["join"] > 0:
                    # both fists on the lute: the left arm comes in across the chest, or the right one cannot reach the neck
                    x, y, z = torso.back(arm)
                    inn = x + (max(x, INN) - x) * min(1, v["join"])
                    rest = sqrt(max(0, 1 - inn * inn)) / max(1e-6, sqrt(y * y + z * z))
                    arm = torso.turn((inn, y * rest, z * rest))
                arm = mul(arm, B.REACH + long)
                fist = add(shoulder, arm)
                if goal:
                    by = mul(sub(goal, fist), v["on"])
                    hips = (*add(hips[:3], by), *hips[3:])
                    torso, fist = R.motion(hips), add(fist, by)
                    if anchor is None and v["level"] > 0 and v["on"] >= 0.999:
                        # the frame that sets it is drawn again like all that follow, or the body hops after it
                        anchor = (by[0], 0, by[2])
                        continue
                break
            weapon = R.grasp(fist, aim, edge)
            other = "left" if lead == "right" else "right"
            way_ = way(v["fy"], v["fl"])
            free = R.grasp(add(torso.point((-s, B.SHOULDER, 0)), mul(way_, B.REACH + v["fs"])), way_, (0, -1, 0.01))
            if v["join"] > 0:
                free = R.blend(free, weapon.at(weapon.point((0, 0, at("at", f, 1.05)))), min(1, v["join"]))
            if lead == "left":
                # the lute fighter's right fist holds nothing of its own: lying square in the arm it costs the clip no keys
                reach = unit(sub(free.p, torso.point((-s, B.SHOULDER, 0))))
                free = (torso.rot() * B.carried((0, -1, 0), torso.back(reach))).at(free.p)
            drawn.append((f, hips, {lead: torso.inv() * weapon, other: torso.inv() * free}, weapon))
        return drawn

    drawn = run({})
    if keep:
        start, end, out, most = keep
        out, need = unit(out), {}
        for f, _, _, weapon in drawn:
            if start <= f <= end:
                centre = weapon.point(BOWL[1])
                need[f] = next((k / 10 for k in range(25) if bitten_at(d, f, add(centre, mul(out, k / 10)), weapon) <= most), 2.4)
        wide = {f: max(need.get(g, 0) for g in range(f - 3, f + 4)) for f, *_ in drawn}
        drawn = run({f: mul(out, sum(wide.get(g, 0) for g in range(f - 3, f + 4)) / 7) for f, *_ in drawn})
    for f, hips, poses, _ in drawn:
        d.key(f, "linear", hips=hips, **poses)
    return d


# ---------------------------------------------------------------- the lute presses, it does not go through

BOWL = draw6.LEFTS["lute"][0]
BITE = 0.26


def bitten(d, f, centre, aim, edge):
    weapon = R.grasp(sub(centre, mul(aim, -BOWL[1][2])), aim, edge)
    cf = d.root(f) * weapon * move(*BOWL[1])
    worst = 0
    for n, at, dims, _ in pair6.boxes(d.pair, f):
        if n in pair6.TRUNK:
            worst = max(worst, pair6.inside(cf, BOWL[0], at, mul(dims, 0.5)))
    return worst


def bitten_at(d, f, centre, weapon):
    cf = d.root(f) * weapon.rot().at(centre)
    return max((pair6.inside(cf, BOWL[0], at, mul(dims, 0.5)) for n, at, dims, _ in pair6.boxes(d.pair, f) if n in pair6.TRUNK), default=0)


def press(d, back, knots, stop, bite=BITE, most=4.5):
    """For draw(offset=): the bowl comes to the chest from `back` and stops when it is `bite` studs deep in the trunk. The depth
    of the row is where the middle of the bowl is along the weapon. It is asked at the frames of knots only and drawn straight
    between (every jump from one box of the trunk to the next costs keys in a script that may hold 200000 characters).
    stop (first, last, as at): the dead stop, the bowl stays where the body will be at `as at` while the body folds round it."""
    out = unit(back)
    raw = {}

    def at(f, aim, edge):
        first, last, like = stop
        g = like if first <= f <= last else f
        if (g, f == g) not in raw:
            aim, edge = smoothed.aims.get(g, (aim, edge))
            chest = d.chest(g)
            far = next((k / 20 for k in range(90, -1, -1) if k / 20 <= most and bitten(d, g, add(chest, mul(out, k / 20)), aim, edge) >= bite), min(0.3, most))
            raw[(g, f == g)] = mul(out, far)
        # in the stop the chest goes on moving under the bowl, the bowl does not
        return raw[(g, f == g)] if f == g else add(raw[(g, False)], sub(d.chest(g), d.chest(f)))

    def smoothed(f, aim, edge):
        first, last, _ = stop
        if first <= f <= last:
            return at(f, aim, edge)
        a = max((g for g in knots if g <= f), default=knots[0])
        b = min((g for g in knots if g > f), default=a)
        x = (f - a) / (b - a) if b > a else 0
        return add(mul(at(a, aim, edge), 1 - x), mul(at(b, aim, edge), x))
    return smoothed
