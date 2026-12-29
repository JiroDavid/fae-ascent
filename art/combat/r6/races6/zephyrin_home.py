"""The rapier (zephyrin): the stance and the tools both of her files use.

REST is the stance as the angles of a sweep, HOME the same as a pose, EDGE how the edge lies in it.
Fencer is a Heavy whose sweep also takes the left arm, as seen from the root: la (180 is behind him), lu (up), ls (slide).
"""
from math import degrees, radians

from clip6 import fist
from heavy6 import Heavy, FIELDS, smooth, way
import body6 as B
import rigmath as R

WEAPON = "rapier"
EDGE = (0, -1, 0)
LEFT = ("la", "lu", "ls")

# en garde: side on, the point leads at the height of a throat, the free arm hangs high behind
REST = dict(yaw=52, lean=1, side=0, x=0, y=-0.5, z=0.15, arm=-58, lift=-20, blade=3, tilt=13, slide=-0.28, inn=0,
            la=168, lu=42, ls=-0.15)
FEET = {"right_foot": (0.32, -1.0, 0, -2), "left_foot": (-0.36, 1.15, 0, 72)}


def stand(**changes):
    """hips, right and left of REST with some angles changed, for key()."""
    v = {**REST, **changes}
    turn = R.rx(-radians(v["lean"])) * R.rz(radians(v["side"])) * R.ry(radians(v["yaw"]))
    x, y, z = (degrees(a) for a in R.to_euler(turn))
    hips = (v["x"], v["y"], v["z"], x, y, z)
    torso = R.motion(hips)
    free = way(v["la"], v["lu"])
    return dict(hips=hips,
                right=fist("right", torso.back(way(v["yaw"] + v["arm"], v["lift"])), way(v["blade"], v["tilt"]), EDGE, v["slide"]),
                left=fist("left", torso.back(free), free, None, v["ls"]))


HOME = {**stand(), "head": (0, 0, 0), **FEET}


class Fencer(Heavy):
    def __init__(self, name, length, home=HOME, loop=False):
        super().__init__(name, WEAPON, length, home, loop)
        self.rows, self.first, self.lies = {}, None, None

    def angles(self, f):
        """Every field of the sweep at a frame."""
        out = {}
        for n in FIELDS + LEFT:
            keys = [(k, r[n]) for k, r in sorted(self.rows.items()) if n in r]
            out[n] = smooth(keys, f) if keys else 0
        return out

    def follow(self, other, frame):
        """Begins in the pose another Fencer has at that frame; the sweep needs no row 0 then."""
        self.start_from(other, frame)
        self.first = other.angles(frame)
        self.lies = R.mul(other.sample(frame)["right"].y, -1)
        return self

    def sweep(self, rows, edges=None):
        rows, edges = dict(rows), dict(edges or {})
        if self.first:
            rows[0] = {**self.first, **rows.get(0, {})}
            edges.setdefault(0, self.lies)
        self.rows = rows
        super().sweep(rows, edges)
        hips = {k[0]: k[1] for k in self.tracks["hips"]}
        for f in range(min(rows), max(rows) + 1):
            v = self.angles(f)
            torso, free = R.motion(hips[f]), way(v["la"], v["lu"])
            at = R.add(torso.point((-1.5, B.SHOULDER, 0)), R.mul(free, B.REACH + v["ls"]))
            self.key(f, "linear", left=torso.inv() * R.grasp(at, free, (0, -1, 0)))
        return self
