"""Felyn, claw gauntlets on both fists: how the big cat stands, and a swing for two arms. The right paw is raised to
strike, the left feels the way low ahead, he sits deep on the back leg.

A gauntlet goes along the arm, so it always aims close to where its arm points. The four claws lie side by side in X, a
rake goes along Y of the fist."""
from math import radians

import body6 as B
import rigmath as R
from clip6 import Six
from heavy6 import Heavy, least_roll, smooth, way
from rigmath import CF, add, mul, sub

WEAPON = "claws"
BODY = ("yaw", "lean", "side", "x", "y", "z")
# r is the right arm, l the left one: a round the body from where the chest looks, l how high it points, s how far it comes
# out of the shoulder, b and u the bend of the wrist round the body and up
ARMS = tuple(s + n for s in "rl" for n in "alsbu")
# where the palm looks in the stance, right and left
EDGE = (-0.35, -0.5, -0.75)
EDGE_LEFT = (0.35, -0.9, 0)


class Claws(Heavy):
    def guard(self, frame, ease=None, turns=0, **changes):
        return Six.guard(self, frame, ease, turns, **changes)

    def rake(self, rows, right=None, left=None):
        """Heavy.sweep for two paws. rows: { frame: { field: value } } with the fields of BODY and ARMS, a field that is left
        out goes on to its next key. right, left: { frame: way } where a palm has to look at a frame."""
        tracks = {n: [(f, r[n]) for f, r in sorted(rows.items()) if n in r] for n in BODY + ARMS}

        def at(n, f):
            return smooth(tracks[n], f) if tracks[n] else 0

        def aim(s, f):
            return way(at("yaw", f) + at(s + "a", f) + at(s + "b", f), at(s + "l", f) + at(s + "u", f))
        frames, hips, torso = range(min(rows), max(rows) + 1), {}, {}
        for f in frames:
            v = {n: at(n, f) for n in BODY}
            turn = R.rx(-radians(v["lean"])) * R.rz(radians(v["side"])) * R.ry(radians(v["yaw"]))
            x, y, z = (a * 57.29577951 for a in R.to_euler(turn))
            y += 360 * round((v["yaw"] - y) / 360)
            hips[f] = (v["x"], v["y"], v["z"], x, y, z)
            torso[f] = R.motion(hips[f])
            self.key(f, "linear", hips=hips[f])
        for s, hand, side, pins in (("r", "right", 1.5, right), ("l", "left", -1.5, left)):
            path = [(f, aim(s, f), sub(aim(s, f + 0.5), aim(s, f - 0.5))) for f in frames]
            pins, first = dict(pins or {}), frames[0]
            if first not in pins:
                held = [k for k in self.tracks[hand] if k[0] == first]
                if held and isinstance(held[0][1], CF):
                    pins[first] = mul((torso[first] * held[0][1]).y, -1)
            for (f, point, _), edge in zip(path, least_roll(path, pins, pins.get(first))):
                joint = torso[f].point((side, B.SHOULDER, 0))
                fist = add(joint, mul(way(at("yaw", f) + at(s + "a", f), at(s + "l", f)), B.REACH + at(s + "s", f)))
                self.key(f, "linear", **{hand: torso[f].inv() * R.grasp(fist, point, edge)})
        return self


REST = dict(yaw=-26, lean=17, side=2, x=0.05, y=-0.78, z=0.2,
            ra=-10, rl=18, rs=0.1, rb=16, ru=40, la=22, ll=-26, ls=0.2, lb=-6, lu=22)


def stand(**changes):
    """The channels of the stance with some angles changed."""
    c = Claws("rest", WEAPON, 2)
    row = {**REST, **changes}
    c.rake({0: row, 1: row}, {0: EDGE, 1: EDGE}, {0: EDGE_LEFT, 1: EDGE_LEFT})
    pose = c.sample(0, resolved=False)
    return {n: pose[n] for n in ("hips", "right", "left")}


HOME = {**stand(), "head": (0, 0, 0), "right_foot": (0.95, 0.95, 0, -38), "left_foot": (-0.75, -1.05, 0, 6)}
