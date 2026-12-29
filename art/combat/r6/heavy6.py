"""Swings of long, heavy weapons for the six block body, from the owner's films of 2026-12-29 (greatsword, hammer, scythe):

- the hips turn first, the arms come after them, the blade is dragged behind both and overtakes them at the blow;
- the body goes from one shoulder in front to the other, about 180 degrees, and the blade almost once round him;
- from the blow on, shoulder, arm and blade are one line, as long as he can make it;
- the foot under the leading shoulder is in front, so every swing is a step through;
- nothing stops at the blow: it runs on, slows down, and then the weight pulls the tip down while the pose stands.

A sweep is drawn with plain angles and not between poses, so a blade can go further than half way round.
"""
from math import sin, cos, tan, radians, degrees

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


class Heavy(Six):
    def sweep(self, rows):
        """rows: { frame: { field: value } }, a field that is left out goes on to its next key.
        yaw: the torso. lean, side: it tips ahead and to the left, seen from the root. x, y, z: the weight.
        arm: the right arm round the body, counted from where the chest looks. lift: how high it points.
        blade, tilt: where the blade points, seen from the root. slide: how far the arm comes out of the shoulder. inn: the arm leans over to the left, for two fists over the head."""
        tracks = {n: [(f, r[n]) for f, r in sorted(rows.items()) if n in r] for n in FIELDS}
        first, last = min(rows), max(rows)
        at = lambda n, f: smooth(tracks[n], f) if tracks[n] else 0
        edge = None
        for f in range(first, last + 1):
            v = {n: at(n, f) for n in FIELDS}
            turn = R.rx(-radians(v["lean"])) * R.rz(radians(v["side"])) * R.ry(radians(v["yaw"]))
            x, y, z = (degrees(a) for a in R.to_euler(turn))
            y += 360 * round((v["yaw"] - y) / 360)
            hips = (v["x"], v["y"], v["z"], x, y, z)
            torso = R.motion(hips)
            aim = way(v["blade"], v["tilt"])
            # the edge leads; a blade has two of them, so it never turns over between two swings
            go = sub(way(at("blade", f + 0.5), at("tilt", f + 0.5)), way(at("blade", f - 0.5), at("tilt", f - 0.5)))
            old = edge or getattr(self, "edge", None)
            if size(go) > 0.05 or not old:
                new = unit(go) if size(go) > 1e-4 else (0, -1, 0)
                edge = mul(new, -1) if old and dot(new, old) < 0 else new
                if old:
                    share = min(1, size(go) / 0.35)
                    edge = unit(add(mul(old, 1 - share), mul(edge, share)))
            else:
                edge = old
            joint = torso.point((1.5, B.SHOULDER, 0))
            arm = unit(add(way(v["yaw"] + v["arm"], v["lift"]), torso.turn((-tan(radians(v["inn"])), 0, 0))))
            fist = add(joint, mul(arm, B.REACH + v["slide"]))
            self.key(f, "linear", hips=hips, right=torso.inv() * R.grasp(fist, aim, edge))
        self.edge = edge
        return self
