"""Swings of long, heavy weapons for the six block body, from the owner's films of 2026-12-29 (greatsword, hammer, scythe):

- the hips turn first, the arms come after them, the blade is dragged behind both and overtakes them at the blow;
- the body goes from one shoulder in front to the other, about 180 degrees, and the blade almost once round him;
- from the blow on, shoulder, arm and blade are one line, as long as he can make it;
- the foot under the leading shoulder is in front, so every swing is a step through;
- nothing stops at the blow: it runs on, slows down, and then the weight pulls the tip down while the pose stands.

A sweep is drawn with plain angles and not between poses, so a blade can go further than half way round.
"""
from math import sin, cos, tan, atan2, pi, radians, degrees

from clip6 import Six
import body6 as B
import rigmath as R
from rigmath import CF, add, sub, mul, dot, cross, size, unit

FIELDS = ("yaw", "lean", "side", "x", "y", "z", "arm", "lift", "blade", "tilt", "slide", "inn")


def way(yaw, up):
    """0 is ahead, 90 to the left, -90 to the right; up over 90 is over the head and down behind him."""
    a, e = radians(yaw), radians(up)
    return (-sin(a) * cos(e), sin(e), -cos(a) * cos(e))


def smooth(keys, f):
    """Through every key without ever running past one (monotone cubic)."""
    if f <= keys[0][0]:
        return keys[0][1]
    if f >= keys[-1][0]:
        return keys[-1][1]
    i = next(i for i in range(len(keys) - 1) if keys[i][0] <= f <= keys[i + 1][0])
    h = [b[0] - a[0] for a, b in zip(keys, keys[1:])]
    d = [(b[1] - a[1]) / w for a, b, w in zip(keys, keys[1:], h)]

    def slope(j):
        if j == 0 or j == len(d):
            return 0
        a, b = d[j - 1], d[j]
        if a * b <= 0:
            return 0
        p, q = 2 * h[j] + h[j - 1], h[j] + 2 * h[j - 1]
        return (p + q) / (p / a + q / b)
    x, w = (f - keys[i][0]) / h[i], h[i]
    a, b, m, n = keys[i][1], keys[i + 1][1], slope(i) * w, slope(i + 1) * w
    return a + x * (m + x * (3 * (b - a) - 2 * m - n + x * (2 * (a - b) + m + n)))


def least_roll(path, edges=None, start=None):
    """path: [(frame, aim, go)] for every frame, where the weapon points and where it is going (not of length one, its
    length is how fast). Gives the way of the edge for every frame. edges: { frame: way } where it has to look at a frame.

    The edge leads, and a blade has two of them. What counts is how far it turns round its own length: ref goes along with
    the blade without ever doing that, and the angle from ref to the edge is what is chosen: only fast frames ask for one,
    so the edge turns to where a blow will go while the weapon is still slow."""
    ref, before, turns, seen = None, None, [], []
    for f, aim, go in path:
        if ref is None:
            ref = start or unit(cross(aim, (0.3, 0.9, 0.1)))
        else:
            axis = cross(before, aim)
            if size(axis) > 1e-7:
                k, c, s = unit(axis), dot(before, aim), size(axis)
                ref = add(add(mul(ref, c), mul(cross(k, ref), s)), mul(k, dot(k, ref) * (1 - c)))
        ref = unit(sub(ref, mul(aim, dot(ref, aim))))
        before = aim
        seen.append(ref)
        pinned = (edges or {}).get(f)
        new, w = pinned or go, 1e3 if pinned else min(1, size(go) / 0.35) ** 3
        if w > 0.02:
            a = atan2(dot(new, cross(aim, ref)), dot(new, ref))
            a -= pi * round((a - (turns[-1][1] if turns else 0)) / pi)
            turns.append((f, a, w))
    first = path[0][0]
    if not turns:
        aim, ref = path[0][1], seen[0]
        turns.append((first, atan2(dot((0, -1, 0), cross(aim, ref)), dot((0, -1, 0), ref)), 1))
    # as near to the edges of the fast frames as it goes with as little turning as possible (a tridiagonal system)
    n, stiff = len(path), 25
    want = {f - first: (a, w) for f, a, w in turns}
    diag = [want.get(i, (0, 0))[1] + stiff * ((i > 0) + (i < n - 1)) for i in range(n)]
    right = [want[i][0] * want[i][1] if i in want else 0 for i in range(n)]
    for i in range(1, n):
        k = -stiff / diag[i - 1]
        diag[i] += k * stiff
        right[i] -= k * right[i - 1]
    best = [0] * n
    for i in reversed(range(n)):
        best[i] = (right[i] + (stiff * best[i + 1] if i < n - 1 else 0)) / diag[i]
    return [add(mul(ref, cos(a)), mul(cross(aim, ref), sin(a))) for (_, aim, _), ref, a in zip(path, seen, best)]


class Heavy(Six):
    def guard(self, frame, ease=None, turns=0, **changes):
        """Back to the stance with whichever edge is nearer: turned over it looks the same, and Body6 goes on from there."""
        edge, hand = getattr(self, "edge", None), self.home["right"]
        if frame and edge and "right" not in changes:
            if not isinstance(hand, CF) and dot(hand[2], edge) < 0:
                changes["right"] = (hand[0], hand[1], mul(hand[2], -1), *hand[3:])
        return super().guard(frame, ease, turns, **changes)

    def sweep(self, rows, edges=None):
        """rows: { frame: { field: value } }, a field that is left out goes on to its next key.
        yaw: the torso. lean, side: it tips ahead and to the left, seen from the root. x, y, z: the weight.
        arm: the right arm round the body, counted from where the chest looks. lift: how high it points.
        blade, tilt: where the blade points, seen from the root. slide: how far the arm comes out of the shoulder. inn: the arm leans over to the left, for two fists over the head.
        edges: { frame: way }, where the edge has to look at a frame, as in the pose a move begins or ends with."""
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
            joint = torso.point((1.5, B.SHOULDER, 0))
            arm = unit(add(way(v["yaw"] + v["arm"], v["lift"]), torso.turn((-tan(radians(v["inn"])), 0, 0))))
            fist = add(joint, mul(arm, B.REACH + v["slide"]))
            fists.append((f, hips, torso, fist, aim, go))
        found = least_roll([(f, aim, go) for f, _, _, _, aim, go in fists], edges, getattr(self, "edge", None))
        for (f, hips, torso, fist, aim, _), edge in zip(fists, found):
            self.key(f, "linear", hips=hips, right=torso.inv() * R.grasp(fist, aim, edge))
        self.edge = edge
        return self
