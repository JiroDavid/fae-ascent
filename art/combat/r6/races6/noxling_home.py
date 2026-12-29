"""How the noxling stands with the scythe: both fists on the haft at his right side, the blade hangs over him.

The blade hangs off ONE side of the haft (-Y of the fist, and that is the `push`/edge of a key). Use Scythe and not Heavy:
Heavy takes a blade turned half way round for the same one, which would show the back of a scythe.

    c = Scythe("noxling_q", 90)     # begins in HOME, grip and edge are already right
    c.sweep({0: REST, 12: dict(yaw=.., blade=..), ...}, edges={frame: (x, y, z)})

The edge follows where the blade is going, by itself. edges pins it on a frame, in the root's space: (0, -1, 0) hangs down,
way(90, 0) hooks to his left, way(180, 0) hooks back to him."""
from math import atan2, cos, pi, sin

from clip6 import fist
from heavy6 import Heavy, way
from rigmath import CF, add, cross, dot, mul, size, sub, unit
import heavy6

WEAPON = "scythe"
GRIP = 1.1          # the left fist, down the haft from the right one
REST = dict(yaw=-32, lean=9, side=0, x=0.05, y=-0.45, z=0.1, arm=50, lift=-30, blade=-84, tilt=74, slide=0.2, inn=0)
EDGE = way(48, 0)


def least_roll(path, edges=None, start=None):
    """heavy6.least_roll for a blade with one edge: which way round it is comes from the first frame and from the pins."""
    ref, before, turns, seen = None, None, [], []
    for f, aim, go in path:
        if ref is None:
            ref = start or cross(aim, (0.3, 0.9, 0.1))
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
            a -= 2 * pi * round((a - (turns[-1][1] if turns else 0)) / (2 * pi))
            turns.append((f, a, w))
    if not turns:
        turns.append((path[0][0], 0, 1))
    first, n, stiff = path[0][0], len(path), 25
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


def one_edge(sweep, rows, edges):
    plain, heavy6.least_roll = heavy6.least_roll, least_roll
    try:
        return sweep(rows, edges)
    finally:
        heavy6.least_roll = plain


class Scythe(Heavy):
    def __init__(self, name, length, home=None, loop=False):
        super().__init__(name, WEAPON, length, home or HOME, loop)
        self.guard(0)

    def guard(self, frame, ease=None, turns=0, **changes):
        self.edge = None                    # no turning over to the nearer edge, there is only one
        return super().guard(frame, ease, turns, **changes)

    def sweep(self, rows, edges=None):
        """As in Heavy. The first frame keeps the edge that is there already."""
        first = min(rows)
        edges = dict(edges or {})
        if first not in edges:
            edges[first] = mul(self.sample(first)["right"].y, -1)
        self.edge = edges[first]
        return one_edge(super().sweep, rows, edges)


def stand(edge=EDGE, **changes):
    """HOME with other angles, as hips and right of a key: for breathing."""
    c = Heavy("rest", WEAPON, 2)
    c.edge = edge
    one_edge(c.sweep, {0: {**REST, **changes}, 1: {**REST, **changes}}, {0: edge, 1: edge})
    pose = c.sample(0, resolved=False)
    return dict(hips=pose["hips"], right=pose["right"])


HOME = {**stand(), "head": (0, 0, 0), "grip": 1, "grip_at": GRIP,
        "left": fist("left", (0.4, -0.7, -0.6), (0.1, 0.6, -0.8)),
        "right_foot": (0.95, 0.75, 0, -40), "left_foot": (-0.75, -0.9, 0, 6)}
