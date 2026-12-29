"""Melodin's stance and her way to swing. The neck of the lute is in the LEFT fist, the bowl lies across in front of her right
hip as if she were about to play, the pick hand rests on it. One hip out, left heel up, half way into a dance step.

How the edge lies: Y of the fist is the rim of the bowl, X its flat face. In HOME the rim is up and down, the strings look
ahead. In a swing the rim leads (least_roll does that by itself).

`Lute` is Heavy with the sweep in the left hand: the same rows, only that arm is the LEFT arm (positive is still to her left)
and inn leans it over to the right. The right hand is keyed as usual with right=..., and join() puts it on the neck.
The bowl never goes into the floor (above), so a low swing may be drawn a little too deep: it then lies on the ground.
"""
from math import tan, radians, degrees, atan2, sin, cos

from clip6 import fist
from heavy6 import Heavy, FIELDS, way, smooth, least_roll
import body6 as B
import rigmath as R
from rigmath import CF, add, sub, mul, dot, cross, size, unit

WEAPON = "lute"
EDGE = (0, 1, 0.1)
# where the right fist sits on the neck: behind the left one, between it and the pegs
NECK = 1.05
BOWL = [(x, y, z) for x in (-0.33, 0.33) for y in (-0.9, 0.9) for z in (-1.4, -4.0)]

# the same stance as a row of the sweep, for a first or last key
REST = dict(yaw=-20, lean=3, side=-5, x=0.16, y=-0.3, z=0.05, arm=-12, lift=-32, blade=-84, tilt=-12, slide=0.15, inn=0)
PICK = fist("right", (-0.12, -0.42, -0.9), (-0.75, -0.1, -0.4), (-0.5, -0.8, -0.2), 0.1, "chest")


def above(held, deep=0.12):
    """The bowl lies on the floor and not in it: the fist stays where it is, the lute tips up on it."""
    side = cross(mul(held.z, -1), (0, 1, 0))
    if size(side) < 0.05:
        return held

    def low(cf):
        return min(cf.point(p)[1] for p in BOWL)
    if low(held) >= R.FLOOR - deep:
        return held
    axis, a, b = unit(side), 0.0, 1.2

    def tipped(t):
        def v(p):
            return add(add(mul(p, cos(t)), mul(cross(axis, p), sin(t))), mul(axis, dot(axis, p) * (1 - cos(t))))
        return CF(held.p, v(held.x), v(held.y), v(held.z))
    for _ in range(18):
        t = (a + b) / 2
        a, b = (a, t) if low(tipped(t)) >= R.FLOOR - deep else (t, b)
    return tipped(b)


class Lute(Heavy):
    def __init__(self, *args, **more):
        self.joins = []
        super().__init__(*args, **more)

    def join(self, frame, share, at=NECK):
        """How much the right hand is on the neck from here on (0 to 1), and where."""
        self.joins = sorted([j for j in self.joins if j[0] != frame] + [(frame, share, at)])
        return self

    def sample(self, frame, resolved=True):
        pose = super().sample(frame, resolved)
        body = CF() if resolved else R.motion(pose["hips"])
        pose["left"] = body.inv() * above(body * pose["left"])
        if self.joins:
            share = smooth([(f, s) for f, s, _ in self.joins], frame)
            at = smooth([(f, a) for f, _, a in self.joins], frame)
            held = pose["left"]
            pose["right"] = R.blend(pose["right"], held.at(held.point((0, 0, at))), share)
        return pose

    def settle(self, rows, share):
        """{ last frame: edge } for sweep(): while the pose stands the lute already rolls this share of the way back to how it
        lies in HOME, or the short recovery would have to spin it."""
        start, last = getattr(self, "edge", None), max(rows)
        self.sweep(rows)
        now, home = self.sample(last)["left"], self.home["left"]
        rest = R.motion(self.home["hips"]) * home
        want = B.carried(rest.z, now.z).turn(rest.y)
        a = atan2(dot(want, cross(now.z, now.y)), dot(want, now.y)) * share
        self.edge = start
        return {last: mul(add(mul(now.y, cos(a)), mul(cross(now.z, now.y), sin(a))), -1)}

    def sweep(self, rows, edges=None):
        tracks = {n: [(f, r[n]) for f, r in sorted(rows.items()) if n in r] for n in FIELDS}
        first, last = min(rows), max(rows)
        at = lambda n, f: smooth(tracks[n], f) if tracks[n] else 0
        fists = []
        for f in range(first, last + 1):
            v = {n: at(n, f) for n in FIELDS}
            turn = R.rx(-radians(v["lean"])) * R.rz(radians(v["side"])) * R.ry(radians(v["yaw"]))
            x, y, z = (degrees(a) for a in R.to_euler(turn))
            y += 360 * round((v["yaw"] - y) / 360)
            hips = (v["x"], v["y"], v["z"], x, y, z)
            torso = R.motion(hips)
            aim = way(v["blade"], v["tilt"])
            go = sub(way(at("blade", f + 0.5), at("tilt", f + 0.5)), way(at("blade", f - 0.5), at("tilt", f - 0.5)))
            arm = unit(add(way(v["yaw"] + v["arm"], v["lift"]), torso.turn((tan(radians(v["inn"])), 0, 0))))
            fists.append((f, hips, torso, add(torso.point((-1.5, B.SHOULDER, 0)), mul(arm, B.REACH + v["slide"])), aim, go))
        found = least_roll([(f, aim, go) for f, *_, aim, go in fists], edges, getattr(self, "edge", None))
        for (f, hips, torso, hand, aim, _), edge in zip(fists, found):
            self.key(f, "linear", hips=hips, left=torso.inv() * R.grasp(hand, aim, edge))
        self.edge = edge
        return self


def stand(**changes):
    """hips and left of the stance with some numbers of REST changed."""
    c = Lute("rest", WEAPON, 2)
    c.edge = EDGE
    row = {**REST, **changes}
    c.sweep({0: row, 1: row}, {0: EDGE, 1: EDGE})
    pose = c.sample(0, resolved=False)
    return dict(hips=pose["hips"], left=pose["left"])


HOME = {**stand(), "head": (0, 6, 4), "right": PICK,
        "right_foot": (0.75, 0.35, 0, -30), "left_foot": (-0.75, -0.75, 0, 14, 24)}
