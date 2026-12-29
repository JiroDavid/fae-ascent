"""The stance of the umbral race: LOW of moves6.py number for number, so dagger_idle, dagger_flip and dagger_swap go on from it.

His right side leads (yaw 24, right foot ahead), the knees are deep. The right blade stands up in front of the face, its
edge ahead and down; the left one lies back along his forearm side, pointing out to the left and behind him.
"""
from math import asin, atan2, degrees, radians

import body6 as B
import rigmath as R
from clip6 import Six, fist
from heavy6 import Heavy, least_roll, smooth, way
from rigmath import CF, add, sub, mul, dot, cross, size, unit

WEAPON = "daggers"
HOME = {
    "hips": (0.05, -0.62, 0.05, -20, 24, 0), "head": (0, 0, 0),
    "right": fist("right", (0.6, -0.35, -0.75), (0.42, 0.8, -0.42), None, 0.12),
    "left": fist("left", (-0.62, -0.5, -0.55), (-0.88, 0.12, 0.42), (-0.2, -0.6, -0.6), 0.12),
    "right_foot": (0.8, -1.05, 0, -6), "left_foot": (-0.95, 0.85, 0, 42)}

BODY = ("yaw", "lean", "side", "x", "y", "z")
ARM = ("arm", "lift", "blade", "tilt", "slide")
FIELDS = BODY + ARM + tuple("l" + n for n in ARM)


def _angles(v):
    return degrees(atan2(-v[0], -v[2])), degrees(asin(max(-1, min(1, v[1]))))


class Fangs(Heavy):
    """Heavy.sweep for two daggers: the same plain angles, and larm, llift, lblade, ltilt, lslide for the left arm.
    What the first row of a sweep leaves out is taken from the pose the clip has there, so it can start with {0: {}}."""

    def start_from(self, other, frame):
        """As in Clip, but the whole turns he has made by then are taken off."""
        super().start_from(other, frame)
        h = other.sample(frame, resolved=False)["hips"]
        return self.key(0, pin=True, hips=(*h[:4], h[4] - 360 * round(h[4] / 360), h[5]))

    def angles(self, frame):
        pose = self.sample(frame)
        torso = R.motion(pose["hips"])
        out = dict(zip(("x", "y", "z"), pose["hips"]))
        out["side"] = degrees(asin(max(-1, min(1, -torso.y[0]))))
        out["lean"] = -degrees(atan2(torso.y[2], torso.y[1]))
        yaw = degrees(atan2(torso.z[0], torso.x[0]))
        out["yaw"] = yaw + 360 * round((pose["hips"][4] - yaw) / 360)
        for name, l, s in (("right", "", 1), ("left", "l", -1)):
            reach = sub(pose[name].p, torso.point((1.5 * s, B.SHOULDER, 0)))
            a, out[l + "lift"] = _angles(unit(reach))
            out[l + "arm"] = (a - yaw + 180) % 360 - 180
            out[l + "slide"] = size(reach) - B.REACH
            out[l + "blade"], out[l + "tilt"] = _angles(mul(pose[name].z, -1))
        return out, pose["right"].y, pose["left"].y

    def sweep(self, rows, edges=None, ledges=None):
        first, last = min(rows), max(rows)
        now, right, left = self.angles(first)
        rows = {f: dict(r) for f, r in rows.items()}
        for n in FIELDS:
            if n not in rows[first]:
                after = next((r[n] for f, r in sorted(rows.items()) if n in r), now[n])
                near = 360 * round((after - now[n]) / 360) if n in ("yaw", "arm", "larm", "blade", "lblade") else 0
                rows[first][n] = now[n] + near
        tracks = {n: [(f, r[n]) for f, r in sorted(rows.items()) if n in r] for n in FIELDS}
        at = lambda n, f: smooth(tracks[n], f)
        bodies, paths = [], {"": [], "l": []}
        for f in range(first, last + 1):
            v = {n: at(n, f) for n in FIELDS}
            turn = R.rx(-radians(v["lean"])) * R.rz(radians(v["side"])) * R.ry(radians(v["yaw"]))
            x, y, z = (degrees(a) for a in R.to_euler(turn))
            y += 360 * round((v["yaw"] - y) / 360)
            hips = (v["x"], v["y"], v["z"], x, y, z)
            torso = R.motion(hips)
            bodies.append((f, hips, torso))
            for l, s in (("", 1), ("l", -1)):
                go = sub(way(at(l + "blade", f + 0.5), at(l + "tilt", f + 0.5)), way(at(l + "blade", f - 0.5), at(l + "tilt", f - 0.5)))
                fist = add(torso.point((1.5 * s, B.SHOULDER, 0)), mul(way(v["yaw"] + v[l + "arm"], v[l + "lift"]), B.REACH + v[l + "slide"]))
                paths[l].append((f, way(v[l + "blade"], v[l + "tilt"]), go, fist))
        for l, name, edge, pins in (("", "right", right, edges), ("l", "left", left, ledges)):
            found = least_roll([p[:3] for p in paths[l]], {first: edge, **(pins or {})}, edge)
            for (f, _, torso), (_, aim, _, fist), y in zip(bodies, paths[l], found):
                self.key(f, "linear", **{name: torso.inv() * R.grasp(fist, aim, y)})
        for f, hips, _ in bodies:
            self.key(f, "linear", hips=hips)
        return self

    def guard(self, frame, ease=None, turns=0, **changes):
        """Back to the stance, each blade with whichever edge is nearer (a dagger turned over looks the same)."""
        if frame and self.tracks["right"]:
            self.baked = None
            before = max(k[0] for n in ("right", "left") for k in self.tracks[n] if k[0] < frame)
            pose = self.sample(before)
            for name in ("right", "left"):
                hand = self.home[name]
                if name in changes or isinstance(hand, CF):
                    continue
                goal = R.grasp((0, 0, 0), hand[1], hand[2])
                z, up = pose[name].z, pose[name].y
                axis = cross(z, goal.z)
                if size(axis) > 1e-6:
                    k, c, s = unit(axis), dot(z, goal.z), size(axis)
                    up = add(add(mul(up, c), mul(cross(k, up), s)), mul(k, dot(k, up) * (1 - c)))
                if dot(up, goal.y) < 0:
                    changes[name] = (hand[0], hand[1], mul(hand[2], -1), *hand[3:])
        return Six.guard(self, frame, ease, turns, **changes)
