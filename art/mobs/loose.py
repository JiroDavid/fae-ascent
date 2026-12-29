"""Clips for bodies without limbs: keys for the whole body, its joints and its squash, and springs for whatever hangs on.

Angles are degrees about the clip axes: x+ leans back, y+ turns to its left, z+ leans to its left. Places are studs from
where it stands: x its right, y up, z back. size is (wide, tall, deep) against the resting body."""
import skeleton as S
from skeleton import CF, R

EASE = {"linear": lambda t: t, "in": lambda t: t ** 2.4, "out": lambda t: 1 - (1 - t) ** 2.4, "inout": lambda t: t * t * (3 - 2 * t),
        "snap": lambda t: 1 - (1 - t) ** 5, "hold": lambda t: 0}
LOOPS = ("idle", "walk", "run", "downed", "pinned")
REST = {"at": (0, 0, 0), "size": (1, 1, 1)}


def flat(tall, deep=1.0):
    """The volume stays: lower is wider. deep over 1 stretches it front to back."""
    side = tall ** -0.5
    return (side / deep ** 0.5, tall, side * deep ** 0.5)


def swing(stride, share, x):
    """Where a foot is on its way forward, x 0..1. It leaves and meets the ground at the ground's own speed, so it never
    scuffs. share: how much of the loop it is on the ground."""
    half, v = stride * share / 2, stride * (1 - share)
    a, b = x * x * (3 - 2 * x), x * (1 - x)
    return half - 2 * half * a + v * (b * (1 - x) - b * x)


class Clip:
    def __init__(self, name, length, springs=(), middle=0.0):
        self.name, self.length, self.keys, self.marks = name, length, {}, {}
        self.springs, self.middle, self.fn, self.shakes = springs, middle, None, []
        self.stiff, self.lowest, self.other = (), None, ()

    def key(self, frame, ease="inout", **channels):
        for n, v in channels.items():
            self.keys.setdefault(n, []).append((frame, ease, v))
        return self

    def mark(self, name, frame):
        self.marks[name] = frame
        return self

    def shake(self, frame, amount, hz=5.0, calm=6.0, side=0.0):
        """The body rings after a blow: tall and wide in turn."""
        self.shakes.append((frame, amount, hz, calm, side))
        return self

    def value(self, name, f):
        if self.fn:
            got = self.fn(f)
            if name in got:
                return got[name]
        keys = self.keys.get(name)
        if not keys:
            return REST.get(name, (0, 0, 0))
        if f <= keys[0][0]:
            return keys[0][2]
        for a, b in zip(keys, keys[1:]):
            if f <= b[0]:
                t = EASE[b[1]]((f - a[0]) / max(b[0] - a[0], 1e-6))
                return tuple(p + (q - p) * t for p, q in zip(a[2], b[2]))
        return keys[-1][2]

    def frames(self):
        from math import exp, pi, sin
        n, loop = self.length + 1, self.name in LOOPS
        names = {k for k in self.keys if k not in REST and k not in self.other} | ({k for k in self.fn(0) if k not in REST and k not in self.other} if self.fn else set())
        names |= {s[0] for s in self.springs} | {"Root"}
        size = []
        for f in range(n):
            v = list(self.value("size", f))
            for start, amount, hz, calm, side in self.shakes:
                if f > start:
                    t = (f - start) / 60
                    e = amount * exp(-calm * t) * sin(2 * pi * hz * t)
                    v = [v[0] * (1 - e * .5 + e * side), v[1] * (1 + e), v[2] * (1 - e * .5 - e * side)]
            size.append(tuple(v))
        self.sizes = size
        turns = {j: [list(self.value(j, f)) for f in range(n)] for j in sorted(names)}
        # what hangs on is late: it feels the push of the place and of the lean under it
        for joint, under, hz, damp, push, most in self.springs:
            w, dt = 2 * pi * hz, 1 / 60
            at = [self.value("at", f) for f in range(n)]
            lean = [[sum(turns[u][f][i] for u in under) for i in (0, 2)] for f in range(n)]
            e, v = [0, 0], [0, 0]
            last = n - 1
            for lap in range(4 if loop else 1):
                for f in range(n):
                    if loop:
                        a, b, c = (f - 1) % last, f % last, (f + 1) % last
                    else:
                        a, b, c = max(f - 1, 0), f, min(f + 1, last)
                    for k, (axis, sign) in enumerate(((2, 1), (0, 1))):
                        acc = (at[a][axis] - 2 * at[b][axis] + at[c][axis]) / dt / dt
                        turn = (lean[a][k] - 2 * lean[b][k] + lean[c][k]) / dt / dt
                        acc, turn = max(-400, min(400, acc)), max(-20000, min(20000, turn))
                        # pushed forward (-z) it falls back (+x)
                        force = -acc * push * (1 if k == 0 else -1) - turn * .55
                        v[k] += (force - w * w * e[k] - 2 * damp * w * v[k]) * dt
                        e[k] += v[k] * dt
                        if abs(e[k]) > most:
                            e[k], v[k] = (most if e[k] > 0 else -most), v[k] * -.2
                    if lap == (3 if loop else 0) or not loop:
                        turns[joint][f][0] += e[0]
                        turns[joint][f][2] += e[1]
            if loop:
                turns[joint][last] = list(turns[joint][0])
        out = []
        for f in range(n):
            frame = {j: R.euler(t[f]) for j, t in turns.items()}
            if "tremble" in frame:
                frame["Top"] = frame["Top"] * frame.pop("tremble")
            for joint in self.stiff:
                # parts are squeezed along their own axes, so a flat body can hardly bend without coming apart
                frame[joint] = R.blend(CF(), frame[joint], min(1, (size[f][1] / .9) ** 1.6))
            x, y, z = self.value("at", f)
            tall = size[f][1]
            # turned about its middle and not about the point on the ground
            m = self.middle if isinstance(self.middle, tuple) else (0, self.middle, 0)
            swing = R.sub(m, frame["Root"].turn(m)) if self.value("spin", f)[0] else (0, 0, 0)
            frame["Root"] = frame["Root"].at((x / size[f][0] + swing[0], y / tall + swing[1], z / size[f][2] + swing[2]))
            frame.pop("spin", None)
            if self.lowest:
                under = -self.lowest(frame)
                if under > .10:
                    frame["Root"] = frame["Root"].at(R.add(frame["Root"].p, (0, under - .10, 0)))
            out.append(frame)
        return out

    def squash(self):
        return self.sizes
