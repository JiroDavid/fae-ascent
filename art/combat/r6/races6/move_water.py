"""In the water, on a ladder and on a seat: what carries the body is not his feet.

Every frame is worked out from the phase, there are no keys. The torso stands in the middle of the root; Body6 turns it into
the way he swims (client/WaterFx) and client/Ladder says how far up the ladder a frame of `climb` is: one cycle is RISE studs,
two rungs of each hand, with the numbers of Rules/Climb."""
from math import sin, cos, pi, tau, radians, atan2, sqrt

import clip6
import body6 as B
import rigmath as R
from rigmath import CF, move, add, sub, mul, unit

# no weapon in these: Body6 puts it on the back
clip6.TRACKS = tuple(t for t in clip6.TRACKS if t not in ("RW", "LW"))

RUNG = 1.4
RISE = 4 * RUNG
# the ladder is this far in front of him, and the hand takes hold of a rung this high over the middle of the body
LADDER, REACH = 1.2, 1.7


def ease(x, a=0.0, b=1.0):
    x = min(1, max(0, (x - a) / (b - a)))
    return x * x * (3 - 2 * x)


def lean(pitch, roll=0.0, side=0.0, at=(0, 0, 0)):
    """The torso: pitch in the direction he looks, then round its own length, then over to a side. Degrees."""
    return move(*at) * R.rx(radians(pitch)) * R.ry(radians(roll)) * R.rz(radians(side))


def keyed(keys, x, wrap=False):
    """A smooth line through (x, value, value, ...), closed when wrap."""
    n = len(keys)
    span = 1.0
    i = max(k for k in range(n) if keys[k][0] <= x + 1e-9)

    def at(k):
        if wrap:
            return keys[k % n][0] + span * (k // n), keys[k % n][1:]
        k = min(n - 1, max(0, k))
        return keys[k][0], keys[k][1:]
    (x0, a), (x1, b), (x2, c), (x3, d) = at(i - 1), at(i), at(i + 1), at(i + 2)
    if x2 <= x1:
        return b
    t = (x - x1) / (x2 - x1)
    out = []
    for p, q, r, s in zip(a, b, c, d):
        m0 = (r - p) / (x2 - x0) if x2 > x0 else 0
        m1 = (s - q) / (x3 - x1) if x3 > x1 else 0
        h = x2 - x1
        out.append((2 * t ** 3 - 3 * t ** 2 + 1) * q + (t ** 3 - 2 * t ** 2 + t) * h * m0 + (3 * t ** 2 - 2 * t ** 3) * r + (t ** 3 - t ** 2) * h * m1)
    return tuple(out)


class Drawn:
    """What moves6 wants of a clip, made of one function of the frame: (torso, head, hands, soles)."""
    weapon = None

    def __init__(self, name, length, pose, loop=False, smooth=False):
        self.name, self.length, self.loop, self.marks = "move_" + name, length, loop, {}
        self.made, self.misses = [], []
        for f in range(length + 1):
            torso, face, hands, soles = pose(f % length if loop else f)
            spec = {"torso": torso, "head": face, "gaze": 0, "ride": 1, "grip": 0, "grip_at": 0.8, "hips": (0,) * 6}
            for name, s, hand, sole in (("right", 1, hands[0], soles[0]), ("left", -1, hands[1], soles[1])):
                # the fist lies along the arm, so the block is not turned round its own length
                way = unit(sub(hand, torso.point((1.5 * s, 0.5, 0))))
                spec[name] = R.grasp(hand, way, torso.turn((0, 0, -1)) if abs(R.dot(way, torso.turn((0, 0, -1)))) < 0.9 else torso.turn((0, 1, 0)))
                spec[name + "_foot"] = move(*sole)
            parts, miss = B.solve(spec)
            parts.update(hold={"RW": "R", "LW": "L"}, grip=0, grip_at=0.8)
            self.made.append(parts)
            self.misses.append(miss)
        if smooth:
            for limb in ("RA", "LA"):
                self.untwist(limb)

    def untwist(self, limb):
        """An arm that goes over the head must not spin round its own length there: every frame turns on from the last."""
        ways = [(p["Torso"].inv() * p[limb]) for p in self.made]
        out = [ways[0].rot()]
        for a, b in zip(ways, ways[1:]):
            out.append(B.carried(a.y, b.y) * out[-1])
        if self.loop:
            x = out[-1].back(out[0].x)
            left = atan2(-x[2], x[0])
            out = [B.spun(cf, left * i / self.length) for i, cf in enumerate(out)]
        for p, way, turned in zip(self.made, ways, out):
            p[limb] = p["Torso"] * turned.at(way.p)

    def frames(self):
        return self.made


def hand(torso, side, way, far=B.REACH):
    s = 1 if side == "right" else -1
    way = unit((way[0] * s, way[1], way[2]))
    return torso.point(add((1.5 * s, 0.5, 0), mul(way, far)))


def sole(torso, side, ahead, out=4.0, far=2.0):
    """A leg as the body sees it: degrees to the front, degrees to its own side, how long."""
    s = 1 if side == "right" else -1
    a, o = radians(ahead), radians(out)
    return torso.point(((0.5 + far * sin(o)) * s, -1 - far * cos(a) * cos(o), -far * sin(a) * cos(o)))


def swim():
    """A crawl, face down on the water: one arm lies long in front of him while the other pulls under the chest and is thrown
    over the water. The body rolls into the long arm, the legs beat three times to each arm."""
    n = 60

    def pose(f):
        x = f / n
        a = tau * x
        # right arm in at 0, left arm in at a half
        torso = lean(-83 + 2 * cos(2 * a), 26 * cos(a - 0.35), 4 * sin(a), (0, 0.05 * cos(2 * a), -0.12 * cos(2 * a - 0.8)))
        hands = []
        for side, off in (("right", 0.0), ("left", 0.5)):
            y = (x + off) % 1
            # stays in front, then pulls through faster and faster and comes over quickly
            turn = y - 0.115 * sin(tau * y) - 0.02 * sin(2 * tau * y)
            b = tau * turn
            over = max(0.0, -sin(b))
            way = (0.08 + 0.3 * over ** 1.5 - 0.22 * max(0.0, sin(b)), cos(b), -sin(b))
            hands.append(hand(torso, side, way, 1.32 + 0.42 * max(0.0, cos(b)) ** 2 - 0.15 * over))
        k = [sin(3 * a), sin(3 * a + pi)]
        soles = [sole(torso, side, 4 + 21 * k[i], 4, 2.0 - 0.12 * max(0.0, k[i])) for i, side in enumerate(("right", "left"))]
        # looks where he goes, and turns up to breathe while the right arm comes over
        breath = ease(sin(a - 0.35 * pi - pi / 2) * 0.5 + 0.5, 0.45, 1)
        return torso, (42 - 14 * breath, -34 * breath + 6, 0), hands, soles
    c = Drawn("swim", n, pose, True, True)
    c.marks = {"open": 0}
    return c


def dive():
    """Under water: both arms sweep out and back to the hips, he shoots forward and lies long, then the hands come up past the
    chest and the legs beat once together."""
    n = 78
    # share of the cycle, then the arm as the chest sees it (out, up, ahead) and how long
    arms = [(0.0, 0.1, 0.98, 0.12, 1.85), (0.12, 0.42, 0.9, 0.16, 1.85), (0.26, 0.98, 0.1, 0.22, 1.7), (0.38, 0.55, -0.82, 0.05, 1.5),
            (0.56, 0.2, -0.97, 0.06, 1.35), (0.68, 0.02, -0.45, 0.75, 1.15), (0.8, -0.18, 0.4, 0.85, 1.25), (0.92, 0.02, 0.96, 0.25, 1.75)]
    legs = [(0.0, -2, 5, 2.0), (0.3, 5, 6, 2.0), (0.55, 2, 4, 2.05), (0.7, 34, 14, 1.55), (0.8, 24, 26, 1.75), (0.9, -16, 8, 2.1)]

    def pose(f):
        x = f / n
        a = tau * x
        wave = keyed([(0.0, -5.0), (0.2, 3.0), (0.4, 5.0), (0.62, -1.0), (0.78, 7.0), (0.9, -9.0)], x, True)[0]
        surge = -0.35 * cos(a - 2.4)
        torso = lean(-86 + wave, 5 * sin(a), 0, (0, 0.012 * wave, surge))
        ox, oy, oz, far = keyed(arms, x, True)
        hands = [hand(torso, side, (ox, oy, -oz), far) for side in ("right", "left")]
        ahead, out, long = keyed(legs, x, True)
        # never quite together, or he looks like a toy
        soles = [sole(torso, "right", ahead + 7 * sin(2 * a), out, long), sole(torso, "left", ahead - 7 * sin(2 * a), out, long)]
        return torso, (36 - wave, 5 * sin(a), 0), hands, soles
    c = Drawn("dive", n, pose, True, True)
    c.marks = {"open": 0}
    return c


def tread():
    """Upright in the water: the hands press flat eights beside him, the legs pedal, he sinks a little and is lifted again."""
    n = 100

    def pose(f):
        a = tau * f / n
        torso = lean(-9 + 3 * cos(2 * a), 5 * sin(a), 3 * sin(a), (0.05 * sin(a), 0.1 * cos(2 * a - 0.6), 0))
        hands, soles = [], []
        for side, off in (("right", 0.0), ("left", 0.35)):
            b = 2 * a + off
            hands.append(hand(torso, side, (0.82 + 0.2 * cos(b), -0.34 + 0.16 * sin(2 * b), -0.55 + 0.42 * sin(b)), 1.4))
        for side, off in (("right", 0.0), ("left", pi)):
            b = 2 * a + off
            soles.append(sole(torso, side, 16 + 30 * sin(b), 9 + 5 * cos(b), 1.8 - 0.32 * cos(b)))
        return torso, (6 - 3 * cos(2 * a), 9 * sin(a), 0), hands, soles
    c = Drawn("tread", n, pose, True)
    c.marks = {"open": 0}
    return c


def limb_on(x, hold, top, reach):
    """Height of a hand or foot in a cycle that begins as it takes the rung at `top`: down with the rung for `hold`, then up to
    the next. And how far it is off the rungs meanwhile."""
    if x <= hold:
        return top - RISE * x, 0.0
    u = (x - hold) / (1 - hold)
    low = top - RISE * hold
    return low + (top - low) * ease(u, 0, 0.92) + 0.16 * sin(pi * u) ** 2, reach * sin(pi * u) ** 0.8


def climb():
    """Hand over hand: right hand and left foot, left hand and right foot. A hand that has a rung stays on it."""
    n = 48

    def pose(f):
        x = f / n
        a = tau * x
        # he hangs from the hand that pulls, and the other shoulder goes up with its arm
        torso = lean(-6, 7 * cos(a - 0.6), -5 * cos(a - 0.6), (0.13 * sin(a), 0, 0.06 - 0.05 * cos(2 * a)))
        hands, soles = [], []
        for s, off in ((1, 0.0), (-1, 0.5)):
            y, away = limb_on((x + off) % 1, 0.5, REACH, 0.42)
            hands.append(((0.72 + 0.12 * away) * s, y, -LADDER + away))
            y, away = limb_on((x + 0.482 + off) % 1, 0.321, -1.2, 0.35)
            soles.append((0.52 * s, y, -LADDER + 0.12 + away))
        return torso, (20, -7 * cos(a - 0.6), 0), hands, soles
    c = Drawn("climb", n, pose, True)
    c.marks = {"open": 0}
    return c


def climb_hold(s=1):
    """Rests on a rung: one arm long and one short, both feet on the same rung, he breathes and looks round."""
    n = 240

    def pose(f):
        a = tau * f / n
        breath = sin(2 * a)
        torso = lean(3 + 1.5 * breath, 9 * s, -5 * s, (0.1 * s, 0.03 * breath, 0.22 + 0.04 * breath))
        high, low = (0.74 * s, REACH, -LADDER), (-0.74 * s, REACH - RUNG, -LADDER)
        hands = (high, low) if s > 0 else (low, high)
        y = REACH - 3 * RUNG
        soles = ((0.5, y, -LADDER + 0.15), (-0.5, y, -LADDER + 0.15))
        return torso, (12 + 4 * sin(a), -12 * s + 16 * sin(a), 0), hands, soles
    c = Drawn("climb_hold" if s > 0 else "climb_hold_l", n, pose, True)
    c.marks = {"open": 0}
    return c


def climb_top():
    """Over the edge: both hands go flat on the deck, he presses himself up, a knee comes over and he stands. The root goes
    the way of Climb.over: 4.4 up and 3.2 ahead."""
    n = 26
    edge, ahead = 1.4, 1.95

    def pose(f):
        u = f / n
        up, on = sin(pi / 2 * min(1, u / 0.85)), ease(u, 0.3, 1)
        y, z = edge - 4.4 * up, -ahead + 3.2 * on
        press = ease(u, 0, 0.35) * (1 - ease(u, 0.55, 1))
        torso = lean(-6 - 44 * press, 0, 4 * press, (0, -0.35 * ease(u, 0.35, 0.7) * (1 - ease(u, 0.75, 1)), 0.25 * press))
        free = ease(u, 0.26, 0.6)
        hands, soles = [], []
        for side, s in (("right", 1), ("left", -1)):
            planted = (0.95 * s, y, min(z, -0.35))
            rest = hand(torso, side, (0.3, -0.93, -0.15 * s), 1.3)
            hands.append(add(mul(planted, 1 - free), mul(rest, free)))
        # the right leg over the edge first, the left one is pulled after it
        for s, begins, ends in ((1, 0.22, 0.62), (-1, 0.42, 0.9)):
            hung = sole(torso, "right" if s > 0 else "left", 8 - 20 * press, 5, 1.95)
            stands = (0.55 * s, max(y, -3.0), -0.55 * s * (1 - ease(u, 0.7, 1)) - 0.25 * s)
            k = ease(u, begins, ends)
            at = add(mul(hung, 1 - k), mul(stands, k))
            soles.append(add(at, (0, 0.55 * sin(pi * k), 0)))
        return torso, (22 * (1 - ease(u, 0.5, 1)), 0, 0), hands, soles
    c = Drawn("climb_top", n, pose)
    c.marks = {"open": 20}
    return c


def sit():
    """On a seat: the thighs lie on it, hands on the knees. Every few seconds the weight goes to the other side."""
    n = 300
    keys = [(0.0, 3, 0, 0, 0, 0), (0.25, 4, -5, 1, -2, -18), (0.42, 5, -4, 1, -3, -20), (0.63, -9, 6, -2, -8, 14), (0.8, -6, 6, -2, -1, 16)]

    def pose(f):
        x = f / n
        pitch, turn, side, nod, look = keyed(keys, x, True)
        breath = sin(3 * tau * x)
        torso = lean(pitch + 0.8 * breath, turn, side, (0, 0.02 * breath, 0.1))
        hands = [hand(torso, "right", (-0.16, -0.66, -0.74), 1.38), hand(torso, "left", (-0.1, -0.58, -0.82), 1.42)]
        soles = [(0.62, -1.5, -1.8), (-0.6, -1.62, -1.74)]
        return torso, (nod, look, 0), hands, soles
    c = Drawn("sit", n, pose, True)
    c.marks = {"open": 0}
    return c


def aboard():
    """A passenger who stands: feet wide, the swell goes through him, a fist on the hip, a look over the bow and one back."""
    n = 360
    looks = [(0.0, 8.0), (0.25, 10.0), (0.39, -34.0), (0.58, -38.0), (0.73, 6.0)]

    def pose(f):
        x = f / n
        a = tau * x
        torso = lean(-2 + 2.5 * cos(a), -8, -4.5 * sin(a), (0.14 * sin(a), -0.24 - 0.06 * cos(2 * a), 0.06 * cos(a)))
        hands = [hand(torso, "right", (0.26, -0.95, -0.12 - 0.1 * sin(a)), 1.3), hand(torso, "left", (0.42, -0.86, -0.28), 1.02)]
        return torso, (4 * cos(a), keyed(looks, x, True)[0], 3 * sin(a)), hands, [(0.85, -3, 0.28), (-0.8, -3, -0.2)]
    c = Drawn("aboard", n, pose, True)
    c.marks = {"open": 0}
    return c


def climb_hold_l():
    return climb_hold(-1)


CLIPS = {f.__name__: f for f in (swim, dive, tread, climb, climb_hold, climb_hold_l, climb_top, sit, aboard)}
