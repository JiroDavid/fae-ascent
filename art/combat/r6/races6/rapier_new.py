"""Zephyrin's rapier after Cha Hae-In, Solo Leveling: Arise (owner, 2027-01-01): guard, five hits, two air attacks, Q E R C X.

    cd art/combat/r6; P=/mnt/e/tools/fae-py/bin/python3
    $P -B races6/rapier_new.py check | film | video | export      (film m1_1 m1_2: only those)

The film's beats, frame by frame, are in art/out/work/moves-2027-01-01/rapier/chahaein.md. She is filmed from behind, so a row
is written the way one reads her off the screen. Every direction is (right, up, ahead) in the world, never in the body:
    yaw   where the chest faces, degrees, + to her left        s   the spine, from the hips to the neck
    at    the middle of the hips: right, height over the floor (2 is standing), ahead
    a     the sword arm, out of its shoulder                   b   the blade          l   the free arm
    R L   a foot on the floor (right, ahead) or in the air (right, ahead, height); Rd Ld a leg as a direction
    g     how far the head looks at the target                 n   the head bent further (pitch, turn, tilt)
    far   the sword arm out of its shoulder, in studs over its length
A row names only what changes there: everything else runs through it. Places count from where the clip began, the root
travels under them (travel). The wrist is a hinge: the arm rolls with the blade, so the handle never turns in the fist.
"""
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import rigmath as R
import body6 as B
import draw6 as D
import katana_two as K
from rigmath import CF

TIP, FLOOR, LOW = 5.0, -3.0, 0.12
OUT = os.path.join(HERE, "..", "..", "..", "out", "work", "moves-2027-01-01", "rapier")
DATA = os.path.join(HERE, "..", "..", "..", "..", "src", "shared", "Data")
VECTORS, NUMBERS = ("s", "a", "b", "l"), ("yaw", "g", "far")
# the body is a little ahead of the sword, the free arm behind it
LEAD = {"yaw": 1.2, "s": 1.0, "at": 0.8, "l": -1.5, "n": -1.0}
NEAR, FAR = 21, 103          # the blade to the forearm, degrees

GUARD = dict(yaw=24, s=(.03, 1, .03), at=(0, 1.93, 0), a=(.42, -.86, .3), b=(.42, -.3, .85), l=(-.4, -.9, -.1), g=1, far=.1,
             n=(0, 0, 0), R=(.42, .55), L=(-.45, -.5))


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def seen(v):
    """(right, up, ahead) as the rig has it."""
    return np.stack([v[..., 0], v[..., 1], -v[..., 2]], -1)


def blur(x, w, sigma):
    k = np.exp(-.5 * (np.arange(-9, 10) / sigma) ** 2)
    n = len(x)
    i = np.clip(np.arange(n)[:, None] + np.arange(-9, 10), 0, n - 1)
    ww = k * w[i]
    return (x[i] * ww).sum(1) / ww.sum(1)


def rolled(ways, wants, sigma=2.0):
    """A direction across every arm, as near to what is wanted as a smooth turn allows."""
    n = len(ways)
    e = np.zeros((n, 3))
    first = wants[0] - ways[0] * (wants[0] @ ways[0])
    e[0] = unit(first) if np.linalg.norm(first) > 1e-3 else unit(np.cross(ways[0], [1, .1, 0]))
    for f in range(1, n):
        turned = B.carried(tuple(ways[f - 1]), tuple(ways[f])).turn(tuple(e[f - 1]))
        e[f] = unit(np.array(turned) - ways[f] * (np.array(turned) @ ways[f]))
    other = np.cross(ways, e)
    x, y = (wants * e).sum(1), (wants * other).sum(1)
    a = np.unwrap(np.arctan2(y, x))
    a = blur(a, np.clip(x * x + y * y, .02, 1), sigma)[:, None]
    return e * np.cos(a) + other * np.sin(a)


class Dance:
    """One clip. rows: {frame: row}. after: (clip, frame) it goes on from."""
    weapon = "rapier"

    def __init__(self, name, length, rows, hits=(), travel=(), after=None, loop=False, home=True, air=False, **marks):
        self.name, self.length, self.loop, self.air, self.travels = name, length, loop, air, [(a, b, d) for a, b, d in travel]
        self.marks = {**marks, **{f"hit{i + 1}": h for i, h in enumerate(hits)}}
        self.hits = tuple(hits)
        rows = {f: dict(r) for f, r in rows.items()}
        if after:
            start = after[0].state(after[1])
            turns = 360 * round(start["yaw"] / 360)
            start["yaw"] -= turns
        else:
            start = dict(GUARD)
        rows[0] = {**start, **rows.get(0, {})}
        if home:
            end, moved = dict(GUARD), self.moved(length)
            end["at"] = (*GUARD["at"][:2], moved)
            end["R"], end["L"] = ((p[0], p[1] + moved) for p in (GUARD["R"], GUARD["L"]))
            last = [r["yaw"] for _, r in sorted(rows.items()) if "yaw" in r][-1]
            end["yaw"] += 360 * round((last - end["yaw"]) / 360)
            rows[length] = {**end, **rows.get(length, {})}
        self.rows = rows

    def moved(self, f):
        out = 0.0
        for a, b, d in self.travels:
            x = min(1, max(0, (f - a) / max(1, b - a)))
            out += d * x * x * (3 - 2 * x)
        return out

    def keys(self, name):
        return [(f, r[name]) for f, r in sorted(self.rows.items()) if name in r]

    def track(self, name):
        n, rows = self.length, self.keys(name)
        if name in NUMBERS:
            out = K.pchip(rows, n)
        else:
            rows = [(f, unit(np.array(v, float)) if name in VECTORS else np.array(v, float)) for f, v in rows]
            out = np.stack([K.pchip([(f, v[k]) for f, v in rows], n) for k in range(3)], -1)
        lead = LEAD.get(name, 0)
        if lead and not self.loop:
            f = np.arange(n + 1.0)
            # nothing is ahead or behind at either end
            at = np.clip(f + lead * np.clip(np.minimum(f, n - f) / 5, 0, 1), 0, n)
            i = np.minimum(at.astype(int), n - 1)
            t = (at - i).reshape((-1,) + (1,) * (out.ndim - 1))
            out = out[i] * (1 - t) + out[i + 1] * t
        return unit(out) if name in VECTORS else out

    def torso(self, f):
        y = tuple(self.spine[f])
        turn = B.carried((0, 1, 0), y) * R.ry(np.radians(self.yaw[f]))
        return turn.at(tuple(self.hip[f] + self.spine[f]))

    def legs(self, side):
        """Where the foot is on every frame, and how high. It stands where it stands, and goes there in an arc."""
        n, keys = self.length, []
        s = .5 if side == "R" else -.5
        for f, r in sorted(self.rows.items()):
            if side in r:
                p = r[side]
                keys.append((f, np.array([p[0], FLOOR + (p[2] if len(p) > 2 else 0), -p[1]], float), len(p) < 3))
            elif side + "d" in r:
                v = seen(np.array(r[side + "d"], float))
                long = min(2.0, np.linalg.norm(v) * 2) if np.linalg.norm(v) < .99 else 2.0
                keys.append((f, np.array(self.torso(f).point((s, -1, 0))) + unit(v) * long, False))
        out = np.stack([K.pchip([(f, p[k]) for f, p, _ in keys], n) for k in range(3)], -1)
        for (a, p, down), (b, q, flat) in zip(keys, keys[1:]):
            far = np.linalg.norm((q - p)[[0, 2]])
            if down and flat and far > .15:
                x = (np.arange(a, b + 1) - a) / (b - a)
                out[a:b + 1, 1] += min(.55, .12 + .16 * far) * np.sin(np.pi * x)
        return out

    def frames(self):
        if getattr(self, "made", None):
            return self.made
        n = self.length
        self.yaw, self.spine = self.track("yaw"), seen(self.track("s"))
        at = self.track("at")
        self.hip = np.stack([at[:, 0], at[:, 1] + FLOOR, -at[:, 2]], -1)
        arm, blade, free = (seen(self.track(k)) for k in "abl")
        gaze, far, nod = self.track("g"), self.track("far"), self.track("n")
        bodies = [self.torso(f) for f in range(n + 1)]
        joint = np.array([t.point((1.5, B.SHOULDER, 0)) for t in bodies])
        fist = joint + arm * (B.REACH + far)[:, None]
        # the point stays over the floor, the blade off the line of the arm but never folded back on it
        for _ in range(4):
            if not self.air:
                low = np.clip((FLOOR + LOW - fist[:, 1]) / TIP, -1, .9)
                deep = blade[:, 1] < low
                flat = unit(blade * [1, 0, 1]) * np.sqrt(1 - low ** 2)[:, None]
                flat[:, 1] = low
                blade = np.where(deep[:, None], flat, blade)
            bend = np.degrees(np.arccos(np.clip((blade * arm).sum(1), -1, 1)))
            goal = np.radians(np.clip(bend, NEAR, FAR))[:, None]
            side = unit(blade - arm * (blade * arm).sum(1)[:, None])
            blade = np.where(((bend < NEAR) | (bend > FAR))[:, None], arm * np.cos(goal) + side * np.sin(goal), blade)
        across = rolled(arm, blade)
        up = np.array([t.z for t in bodies])
        loose = rolled(free, up, 3.0)
        feet = {k: self.legs(k) for k in "RL"}
        self.short = {"R": np.zeros(n + 1), "L": np.zeros(n + 1)}
        out = []
        for f, t in enumerate(bodies):
            p = {"Torso": t, "Head": self.head(t, float(gaze[f]), nod[f])}
            y, z = tuple(-arm[f]), tuple(-across[f])
            block = CF((0, 0, 0), R.cross(y, z), y, z)
            p["RA"] = block.at(tuple(joint[f] + arm[f] * (.5 + far[f])))
            hand = block.back(tuple(blade[f]))
            p["RW"] = (block * B.carried((0, 0, -1), hand)).at(tuple(fist[f]))
            y, z = tuple(-free[f]), tuple(loose[f])
            block = CF((0, 0, 0), R.cross(y, z), y, z)
            left = np.array(t.point((-1.5, B.SHOULDER, 0)))
            p["LA"] = block.at(tuple(left + free[f] * .5))
            p["LW"] = block.at(tuple(left + free[f] * B.REACH))
            for k, name in (("R", "right"), ("L", "left")):
                spot = feet[k][f]
                sole = CF(tuple(spot)) * R.ry(np.radians(self.yaw[f] * .7))
                ride = float(np.clip((spot[1] - FLOOR) / .5, 0, 1))
                block, self.short[k][f] = B.leg(t, k, sole, ride)
                # a tilted leg goes up into the hip instead of down through the floor
                deep = FLOOR - .07 - min(block.point((x, -1, z))[1] for x in (-.5, .5) for z in (-.5, .5))
                if deep > 0 and not self.air:
                    block = block.at(R.add(block.p, R.mul(block.y, min(.45, deep / max(.3, block.y[1])))))
                p[k + "L"] = block
            # the root has gone on under her
            shift = R.move(0, 0, self.moved(f))
            for k in ("Torso", "Head", "RA", "LA", "RL", "LL", "RW", "LW"):
                p[k] = shift * p[k]
            p["hold"] = {"RW": "R", "LW": "L"}
            p["grip"], p["grip_at"] = 0.0, 0.8
            out.append(p)
        self.found = dict(yaw=self.yaw, s=seen(self.spine), at=at, a=seen(arm), b=seen(blade), l=seen(free), g=gaze, far=far, n=nod,
                          R=feet["R"], L=feet["L"])
        self.made = out
        return out

    def head(self, t, gaze, nod):
        x, y, z = R.to_euler(t.rot().inv())
        c = R.clamp
        # with her back to him she lets go of him and finds him again over the other shoulder
        gaze *= c((2.7 - abs(y)) / 1.1, 0, 1)
        turn = (R.ry(c(y * .95, -1.35, 1.35) * gaze + np.radians(nod[1])) * R.rx(c(x * .8, -.8, .8) * gaze + np.radians(nod[0]))
                * R.rz(c(z * .5, -.4, .4) * gaze + np.radians(nod[2])))
        return t * R.move(0, 1, 0) * turn * R.move(0, .5, 0)

    def state(self, f):
        """A row that says how she stands on this frame, counted from the root there."""
        self.frames()
        moved, out = self.moved(f), {}
        for k, v in self.found.items():
            if k in "RL":
                x, y, z = v[f]
                out[k] = (x, -z - moved) if y < FLOOR + .05 else (x, -z - moved, y - FLOOR)
            elif k in NUMBERS:
                out[k] = float(v[f])
            elif k == "at":
                out[k] = (v[f][0], v[f][1], v[f][2] - moved)
            else:
                out[k] = tuple(v[f])
        return out


# ---------------------------------------------------------------- the guard
def idle():
    """Standing tall and easy, the point low ahead of her, drawing a small slow ring."""
    n, rows = 150, {}
    for f in range(0, n + 1, 5):
        w = 2 * np.pi * f / n
        b, late = np.sin(2 * w), np.sin(2 * w - .9)
        g = GUARD
        rows[f] = dict(yaw=24 + 2.5 * np.sin(w), s=(.03 + .012 * np.sin(w), 1, .03 - .015 * b), at=(.05 * np.sin(w), 1.91 + .035 * b, 0),
                       a=(.42, -.86 + .025 * late, .3 + .02 * late), b=(.42 + .05 * np.cos(w), -.3 + .05 * np.sin(w), .85),
                       l=(-.4 - .02 * late, -.9, -.1 + .03 * np.sin(w)), g=1, far=.1, n=(1.5 * b, 0, 0), R=g["R"], L=g["L"])
    return Dance("idle", n, rows, loop=True, home=False)


# ---------------------------------------------------------------- the combo
# at the end of a row: the film frame it is read off (run 1 f0-210, run 2 f284-500)
def m1_1():
    """The fall and the level line. She winds to her right, stands into it with the sword arm flung out, falls over her left knee
    behind the cut, and comes up through a level backhand onto straight legs, both arms wide."""
    return Dance("m1_1", 58, {
        3: dict(yaw=-38, s=(.36, .92, .14), at=(.15, 1.64, .05), a=(.35, -.55, .75), b=(.95, .1, .3), l=(.35, -.5, .8), L=(-.45, -.5),
                R=(.42, .55)),                                                                                              # 286
        5: dict(yaw=-36, s=(.42, .88, .16), at=(.35, 1.5, .15), a=(.62, .05, .78), b=(.6, .72, .2), R=(1.55, .7)),            # 288
        8: dict(yaw=2, s=(.05, 1, -.05), at=(.25, 1.68, .35), a=(.97, .24, -.1), b=(-.1, .95, -.3), l=(-.8, -.45, .35)),      # 292
        9: dict(yaw=12, s=(-.1, .99, .05), a=(.9, .42, .1), b=(.1, .97, -.2), l=(-.9, -.3, .1), L=(-.45, -.5), R=(1.55, .7)),  # 293
        11: dict(yaw=36, s=(-.45, .86, .22), at=(-.1, 1.5, .55), a=(.25, .3, .92), b=(.02, .5, .86), far=.5, l=(-.3, .3, -.9)),
        13: dict(yaw=66, s=(-.76, .56, .33), at=(-.35, 1.26, .7), a=(-.86, -.36, .36), b=(-.93, -.34, -.12), far=.65, l=(.35, .75, -.55), g=.6,
                 L=(-1.45, 1.0)),                                                                                           # 297
        17: dict(yaw=68, s=(-.82, .45, .36), at=(-.4, 1.18, .75), a=(-.84, -.46, .3), b=(-.95, -.2, -.25), far=.6, l=(.5, .8, -.3), g=.5,
                 L=(-1.45, 1.0), R=(1.55, .7)),                                                                             # 301
        20: dict(yaw=58, s=(-.58, .8, .2), at=(-.3, 1.55, .8), a=(-.75, -.2, .62), b=(-.97, -.05, .1), l=(.1, .45, -.88), g=.8),  # 305
        23: dict(yaw=14, s=(-.34, .94, .1), at=(-.15, 1.85, .9), a=(.2, .12, .97), b=(.1, .34, .93), far=.4, l=(-.7, -.25, -.5), g=1,
                 R=(.5, .8)),                                                                                               # 307
        25: dict(yaw=-14, s=(-.3, .95, .02), at=(-.15, 1.95, .95), a=(.95, .2, .1), b=(.9, .42, -.2), far=.45, l=(-.9, -.2, .3),
                 L=(-.7, 1.15)),                                                                                            # 309
        32: dict(yaw=-22, s=(-.25, .97, 0), at=(-.1, 1.97, .95), a=(.97, .12, -.12), b=(.86, .36, -.42), far=.35, l=(-.95, -.16, .24),
                 L=(-.7, 1.15), R=(.5, .8)),                                                                                 # 314
        45: dict(yaw=8, s=(0, 1, .02), at=(0, 1.9, .95), a=(.62, -.72, .2), b=(.72, .0, .6), far=.1, l=(-.6, -.78, 0)),
    }, hits=(11, 23), travel=((5, 12, .5), (19, 25, .5)), windup=5, trail_on=9, trail_off=27, recover=38)


def m1_2():
    """The low fan and the hop. The point drops and sweeps a fan off the floor round her, she grows tall out of it, springs with
    one knee drawn up, cuts from low right to high left in the air, and lands along it in a long side lunge."""
    return Dance("m1_2", 58, {
        2: dict(yaw=-20, s=(.25, .96, .1), at=(.05, 1.75, 0), a=(.75, -.55, .3), b=(.85, -.42, .3)),                          # 316
        5: dict(yaw=6, s=(.55, .8, .24), at=(.2, 1.48, .05), a=(.3, -.88, .4), b=(.0, -.33, .94), l=(-.85, .15, -.3)),          # 317
        7: dict(yaw=14, s=(.6, .77, .24), at=(.22, 1.45, .05), a=(.05, -.93, .36), b=(-.8, -.45, .35), l=(-.9, .25, -.2)),       # 318
        10: dict(yaw=4, s=(.42, .9, .15), at=(.15, 1.62, .05), a=(.3, -.95, .05), b=(-.05, -.75, -.65), l=(-.97, .1, .0)),      # 322
        13: dict(yaw=4, s=(.12, 1, 0), at=(0, 1.95, .1), a=(.6, -.78, -.05), b=(.78, -.48, -.35), l=(-.98, .06, .2),
                 L=(-.7, .18), R=(.5, -.2)),                                                                                 # 328
        16: dict(yaw=52, s=(-.06, 1, 0), at=(-.1, 2.5, .4), a=(.65, -.74, .1), b=(.76, -.55, -.2), l=(-.95, -.05, -.2),
                 Ld=(-.75, -.6, .25), Rd=(.45, -.88, -.1)),                                                                  # 331
        19: dict(yaw=66, s=(-.12, .98, .1), at=(-.3, 2.9, .8), a=(.02, .15, .98), b=(.05, .42, .9), far=.5, l=(-.35, -.05, -.93),
                 Ld=(-.85, -.35, .2), Rd=(.76, -.62, -.1)),                                                                  # 334
        21: dict(yaw=72, s=(-.2, .96, .12), at=(-.5, 2.75, 1.0), a=(-.45, .8, .4), b=(-.1, .97, .0), l=(.1, .3, -.95)),        # 336
        24: dict(yaw=84, s=(-.3, .94, .12), at=(-.7, 2.0, 1.2), a=(-.78, .5, .36), b=(-.45, .85, -.2), far=.5, l=(.3, .65, -.7), g=.9,
                 L=(-1.95, 1.35), Rd=(.76, -.58, -.1)),                                                                      # 338
        28: dict(yaw=78, s=(-.38, .91, .14), at=(-.8, 1.38, 1.25), a=(-.95, .02, .3), b=(-.9, -.38, -.05), far=.65, l=(.42, .82, -.4),
                 R=(.85, .95)),                                                                                             # 342
        32: dict(yaw=78, s=(-.4, .9, .14), at=(-.82, 1.34, 1.25), a=(-.95, -.05, .3), b=(-.92, -.36, -.1), far=.6, l=(.46, .83, -.32),
                 L=(-1.95, 1.35), R=(.85, .95)),
        44: dict(yaw=40, s=(-.05, 1, .05), at=(-.1, 1.85, 1.2), a=(.25, -.9, .4), b=(.3, -.3, .9), far=.1, l=(-.4, -.85, -.3)),
    }, hits=(5, 19), travel=((14, 24, 1.2),), after=(m1_1(), 31), windup=3, trail_on=3, trail_off=23, recover=36)


def m1_3():
    """The split cut and the bow. A level backhand opens her from the lunge into the widest stance, both arms out, back to us;
    then the whole body goes over her left knee behind the diagonal and the sword wipes low to her right."""
    wide = dict(L=(-1.95, .15), R=(1.35, -.15))
    return Dance("m1_3", 62, {
        0: dict(R=(.85, -.25)),
        2: dict(yaw=80, s=(-.38, .91, .16), at=(-.75, 1.42, 0), a=(-.9, .0, .4), b=(-.98, .05, -.15), l=(.3, .7, -.65)),
        5: dict(yaw=40, s=(-.16, .98, .1), at=(-.5, 1.55, 0), a=(.15, .1, .98), b=(.02, .36, .93), far=.45, l=(-.1, -.1, -1)),           # 345
        7: dict(yaw=2, s=(-.08, 1, .04), at=(-.35, 1.5, 0), a=(.95, .05, .2), b=(.9, .42, -.05), l=(-.88, -.3, -.2), **wide),   # 348
        11: dict(yaw=-12, s=(.03, 1, .06), at=(-.3, 1.26, 0), a=(.97, -.08, -.05), b=(.9, .27, -.35), far=.4, l=(-.99, .02, .1), **wide),  # 351
        13: dict(yaw=2, s=(.02, 1, .04), at=(-.28, 1.36, .02), a=(.88, .42, -.2), b=(.5, .8, -.3), l=(-.97, .05, .2)),            # 353
        15: dict(yaw=26, s=(-.15, .98, .1), at=(-.42, 1.45, .1), a=(.5, .84, -.1), b=(.2, .8, -.55), l=(-.95, -.1, .1)),          # 355
        18: dict(yaw=48, s=(-.62, .72, .32), at=(-.7, 1.3, .2), a=(-.05, .15, .98), b=(-.05, .48, .87), far=.5, l=(-.6, -.3, -.7), g=.8),
        20: dict(yaw=54, s=(-.8, .48, .36), at=(-.8, 1.18, .25), a=(-.78, -.54, .32), b=(-.94, -.3, -.05), far=.6, l=(-.2, -.9, -.35), g=.5,
                 n=(-10, 0, 0)),                                                                                              # 357
        23: dict(yaw=46, s=(-.83, .42, .37), at=(-.84, 1.15, .28), a=(.35, -.84, .42), b=(.5, -.28, .82), l=(-.3, -.93, .05), g=.4,
                 n=(-14, 0, 0)),                                                                                              # 359
        25: dict(yaw=42, s=(-.84, .39, .38), at=(-.86, 1.14, .28), a=(.8, -.55, .2), b=(.96, -.15, .2), l=(-.34, -.92, .15)),      # 361
        34: dict(yaw=40, s=(-.85, .35, .4), at=(-.9, 1.12, .28), a=(.84, -.5, .12), b=(.97, -.1, .05), far=.35, l=(-.38, -.9, .2), g=.35,
                 n=(-18, 0, 0), **wide),                                                                                       # 367
        48: dict(yaw=30, s=(-.1, .99, .08), at=(-.2, 1.8, .25), a=(.5, -.84, .2), b=(.7, -.25, .65), far=.1, l=(-.45, -.88, -.1), g=1, n=(0, 0, 0)),
    }, hits=(5, 18), travel=((15, 20, .3),), after=(m1_2(), 29), windup=2, trail_on=3, trail_off=26, recover=40)


def m1_4():
    """The flying turn and the plunge. Out of the bow she swings round to face us and leaves the floor lying on the air, one leg
    flung out behind her and the sword hanging under her, unwinds, and drops behind the cut into the bow again."""
    down = dict(L=(-1.65, 1.75), R=(1.1, 1.3))
    return Dance("m1_4", 72, {
        2: dict(yaw=72, s=(-.68, .72, .12), at=(-.75, 1.45, 0), a=(.25, -.96, .1), b=(.5, -.6, -.6), l=(.2, -.6, -.75), g=.3, n=(-8, 0, 0)),  # 86
        4: dict(yaw=118, s=(-.5, .86, -.05), at=(-.5, 1.85, .05), a=(-.35, -.93, -.1), b=(-.2, -.6, -.76), l=(.85, .0, -.5), g=.1,
                n=(0, 0, 0), L=(-1.0, .0), R=(.5, -.2)),                                                                               # 88
        7: dict(yaw=166, s=(-.45, .88, -.12), at=(-.2, 2.6, .3), a=(-.62, -.76, -.2), b=(-.68, -.66, -.3), l=(.86, .5, -.1), g=0,
                Rd=(.1, -1, 0), Ld=(.72, -.68, .1)),                                                                                  # 91
        10: dict(yaw=158, s=(-.76, .64, -.1), at=(-.05, 3.25, .6), a=(-.5, -.86, -.1), b=(-.66, -.74, -.1), l=(.45, .88, .1),
                 Rd=(.12, -1, 0), Ld=(.92, -.36, .15)),                                                                                # 94
        13: dict(yaw=112, s=(-.95, .3, .0), at=(0, 3.55, .85), a=(-.42, -.9, .0), b=(-.72, -.68, .1), l=(-.1, .98, .15),
                 Rd=(.2, -.97, 0), Ld=(.97, -.1, .1)),                                                                                 # 97
        16: dict(yaw=90, s=(-.97, .22, .05), at=(0, 3.6, 1.05), a=(-.68, -.68, .25), b=(-.95, -.25, .2), l=(-.95, .25, .1),
                 Rd=(.4, -.9, 0), Ld=(.9, -.4, .1)),                                                                                   # 100
        18: dict(yaw=66, s=(-.92, .38, .08), a=(-.72, .5, .45), b=(-.97, .25, .1), l=(-.9, -.35, .05), g=.3),                             # 102
        20: dict(yaw=40, s=(-.8, .58, .1), at=(-.1, 3.25, 1.3), a=(-.1, .97, .2), b=(-.7, .65, -.3), l=(-.8, -.55, -.1), g=.5,
                 Rd=(.45, -.88, -.1), Ld=(.35, -.93, .1)),                                                                             # 104
        22: dict(yaw=22, s=(-.6, .79, .1), at=(-.2, 2.75, 1.4), a=(.55, .83, 0), b=(.35, .85, -.35), l=(-.9, -.3, .2), g=.8,
                 Rd=(.4, -.9, -.1), Ld=(-.1, -1, .1)),                                                                                 # 106
        25: dict(yaw=42, s=(-.66, .68, .32), at=(-.4, 1.8, 1.5), a=(.12, .22, .97), b=(.02, .5, .86), far=.5, l=(-.65, -.35, -.65), g=.7, **down),  # 109
        27: dict(yaw=52, s=(-.81, .46, .36), at=(-.6, 1.22, 1.55), a=(-.78, -.54, .32), b=(-.94, -.3, -.05), far=.6, l=(-.2, -.9, -.35), g=.5,
                 n=(-10, 0, 0)),                                                                                                      # 111
        30: dict(yaw=45, s=(-.84, .4, .37), at=(-.66, 1.14, 1.56), a=(.35, -.84, .42), b=(.4, -.28, .87), l=(-.3, -.93, .05), g=.4,
                 n=(-14, 0, 0)),                                                                                                      # 113
        32: dict(yaw=42, s=(-.85, .37, .38), at=(-.68, 1.13, 1.56), a=(.8, -.55, .2), b=(.96, -.15, .2), l=(-.34, -.92, .15)),
        46: dict(yaw=39, s=(-.86, .33, .4), at=(-.72, 1.11, 1.56), a=(.85, -.5, .1), b=(.97, -.1, .0), far=.35, l=(-.4, -.9, .2), g=.35,
                 n=(-18, 0, 0), **down),                                                                                              # 150
        60: dict(yaw=30, s=(-.1, .99, .08), at=(-.15, 1.8, 1.55), a=(.5, -.84, .2), b=(.7, -.25, .65), far=.1, l=(-.45, -.88, -.1), g=1, n=(0, 0, 0)),
    }, hits=(25, 30), travel=((4, 26, 1.55),), after=(m1_3(), 32), windup=4, trail_on=19, trail_off=33, recover=48)


def m1_5():
    """Her end. She springs round side-on with the blade upright before her face, sinks, and is still; whips it over her shoulder;
    down, back round low, up over her head, back across, each from where the last one ended; one tall breath, the last long
    diagonal, held; then the sword is wheeled at her side and put away."""
    plant = dict(L=(-.95, .25), R=(1.55, .55))
    tall = dict(L=(-.7, .35), R=(1.0, .2))
    last = dict(L=(-.8, .35), R=(1.85, .55))
    return Dance("m1_5", 118, {
        4: dict(yaw=-10, s=(-.2, .97, .1), at=(-.3, 1.75, .05), a=(.6, -.66, .45), b=(.78, .2, .6), l=(-.1, -.4, .9), g=.8, n=(0, 0, 0)),     # 369
        8: dict(yaw=-76, s=(.16, .98, .08), at=(.0, 2.2, .2), a=(.86, -.28, .42), b=(.45, .88, .1), l=(.9, -.3, .1), g=1,
                Rd=(.8, -.5, .25), Ld=(-.3, -.92, -.1)),                                                                                  # 371
        13: dict(yaw=-80, s=(.14, .99, .05), at=(.1, 1.45, .3), a=(.84, -.22, .5), b=(.1, .98, .12), l=(.93, -.2, .1), **plant),                # 375
        18: dict(yaw=-78, s=(.16, .99, .05), at=(.12, 1.36, .3), a=(.84, -.16, .52), b=(.02, .99, .05), l=(.94, -.14, .1), **plant),            # 378
        21: dict(yaw=-52, s=(.1, .99, .0), at=(.15, 1.55, .3), a=(.6, .5, .6), b=(-.6, .7, -.2), l=(.5, -.3, .8)),                           # 380
        23: dict(yaw=-16, s=(.1, .99, -.08), at=(.18, 1.75, .32), a=(.9, .4, .05), b=(-.25, .8, -.55), l=(-.5, -.3, .8)),                   # 382
        25: dict(yaw=6, s=(.04, .99, -.07), at=(.15, 1.82, .36), a=(.86, .48, -.15), b=(.35, .86, -.35), l=(-.85, -.2, .45)),                 # 384
        27: dict(yaw=30, s=(-.18, .96, .18), at=(.05, 1.66, .45), a=(.15, .2, .97), b=(.0, .45, .88), far=.5, l=(-.85, .0, -.4), **plant),              # 385
        29: dict(yaw=46, s=(-.42, .85, .3), at=(-.1, 1.48, .5), a=(-.82, -.36, .44), b=(-.95, -.3, .0), far=.6, l=(-.25, .7, -.68)),                 # 387
        31: dict(yaw=46, s=(-.36, .88, .3), at=(-.1, 1.48, .5), a=(-.8, -.45, .4), b=(-.96, -.2, -.12), l=(-.1, .72, -.68)),
        34: dict(yaw=12, s=(.1, .96, .24), at=(.05, 1.5, .55), a=(.12, -.5, .86), b=(.02, -.05, 1), l=(-.7, .2, -.65)),                       # 391
        36: dict(yaw=-16, s=(.36, .92, .12), at=(.15, 1.52, .55), a=(.86, -.48, .12), b=(.92, -.3, -.15), l=(-.93, .35, .1)),                   # 395
        38: dict(yaw=-8, s=(.28, .95, .1), at=(.15, 1.6, .55), a=(.78, -.6, .1), b=(.85, -.5, -.1), L=(-.95, .25), R=(1.55, .55)),
        41: dict(yaw=26, s=(.02, 1, .05), at=(-.05, 1.88, .55), a=(.1, .3, .94), b=(.1, .6, .8), l=(-.85, -.3, -.3), **tall),                   # 398
        43: dict(yaw=42, s=(-.08, 1, -.02), at=(-.1, 2.02, .55), a=(-.3, .92, .25), b=(.02, .98, -.2), l=(-.5, -.75, -.4)),                   # 401
        46: dict(yaw=48, s=(-.14, .98, .03), at=(-.1, 1.95, .55), a=(-.72, .55, .42), b=(-.6, .75, -.28), l=(-.1, -.8, -.55)),                 # 403
        48: dict(yaw=46, s=(-.16, .97, .1), at=(-.1, 1.84, .55), a=(-.86, .1, .5), b=(-.98, .05, -.15), far=.6, l=(-.05, -.7, -.7)),                   # 405
        51: dict(yaw=12, s=(-.12, .99, .06), at=(.0, 1.72, .6), a=(.15, .2, .96), b=(.05, .45, .88), l=(-.7, -.5, -.45), **tall),               # 407
        53: dict(yaw=-14, s=(-.14, .99, -.02), at=(.1, 1.62, .6), a=(.86, .48, .12), b=(.72, .66, -.2), l=(-.88, -.35, .25),
                 L=(-.7, .35), R=(1.85, .55)),                                                                                            # 408
        57: dict(yaw=-18, s=(-.04, .99, -.1), at=(.1, 1.7, .6), a=(.45, .88, .0), b=(-.35, .8, -.48), l=(-.95, -.1, .2)),                     # 413
        61: dict(yaw=-24, s=(.1, .97, -.2), at=(.12, 1.82, .62), a=(.66, .74, -.1), b=(.45, .8, -.4), l=(-.92, .15, .3)),                      # 419
        63: dict(yaw=-16, s=(.08, .98, -.14), at=(.1, 1.8, .65), a=(.72, .66, -.05), b=(.45, .84, -.3), l=(-.92, .15, .3)),                     # 423
        66: dict(yaw=24, s=(-.16, .96, .2), at=(-.05, 1.6, .75), a=(.14, .2, .97), b=(.0, .48, .87), far=.55, l=(-.75, -.35, -.5)),                      # 425
        69: dict(yaw=50, s=(-.42, .88, .2), at=(-.25, 1.36, .8), a=(-.9, -.34, .28), b=(-.95, -.3, -.05), far=.68, l=(-.3, .3, -.9), **last),                # 431
        76: dict(yaw=54, s=(-.3, .94, .18), at=(-.2, 1.5, .8), a=(-.92, -.34, .18), b=(-.95, -.28, -.12), far=.68, l=(.18, .86, -.48)),
        88: dict(yaw=52, s=(-.2, .97, .13), at=(-.14, 1.62, .8), a=(-.92, -.36, .15), b=(-.95, -.27, -.16), far=.66, l=(.22, .88, -.42), **last),            # 456
        93: dict(yaw=36, s=(.0, 1, .02), at=(.0, 1.84, .8), a=(-.35, -.75, .56), b=(-.85, -.5, .0), l=(-.55, .1, -.8)),                         # 466
        96: dict(yaw=12, l=(-.75, -.55, -.35), a=(.45, -.3, .84), b=(-.62, -.7, -.3)),
        99: dict(yaw=2, s=(.06, 1, -.03), at=(.05, 1.93, .8), a=(.84, .5, .2), b=(-.3, -.25, -.92), far=.3, l=(-.45, -.88, -.1), L=(-.65, .3), R=(.95, .75)),  # 471
        102: dict(yaw=0, s=(.05, 1, -.03), a=(.8, .58, .15), b=(-.25, .85, .45)),                                                                # 476
        105: dict(yaw=2, a=(.9, .2, .35), b=(.05, .75, -.65), l=(-.42, -.9, -.05)),                                                             # 479
        108: dict(yaw=8, a=(.78, -.55, .2), b=(.5, .1, -.85)),                                                                                # 484
        111: dict(yaw=14, s=(.04, 1, .0), at=(.02, 1.93, .8), a=(.66, -.74, .1), b=(.9, -.42, .2), far=.2, l=(-.42, -.9, -.05)),                         # 488
    }, hits=(27, 34, 41, 51, 66), travel=((2, 10, .25), (24, 28, .2), (62, 68, .35)), after=(m1_4(), 40), windup=10, trail_on=24,
        trail_off=70, flick=111, recover=90)


COMBO = {"m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
CANCELS = (31, 29, 32, 40, 84)


# ---------------------------------------------------------------- the air
TUCK = dict(Rd=(.35, -.9, .25), Ld=(-.3, -.8, -.5))


def air1():
    """Her hop cuts, without the floor: down across her, back out, up across, and once round with the sword flung out."""
    return Dance("air1", 42, {
        0: dict(at=(0, 2.05, 0), **TUCK),
        4: dict(yaw=-18, s=(.1, .98, -.12), at=(.05, 2.3, 0), a=(.85, .5, -.15), b=(.4, .85, -.35), l=(-.85, -.1, .5),
                Rd=(.45, -.6, .65), Ld=(-.2, -.9, -.4)),
        8: dict(yaw=34, s=(-.3, .9, .32), at=(0, 2.3, .1), a=(.12, .15, .98), b=(0, .46, .89), far=.5, l=(-.75, .1, -.65),
                Rd=(.5, -.75, .3), Ld=(-.35, -.75, -.55)),
        10: dict(yaw=52, s=(-.42, .86, .3), at=(-.05, 2.2, .1), a=(-.82, -.3, .45), b=(-.95, -.25, .05), far=.6, l=(-.1, .5, -.86)),
        13: dict(yaw=14, s=(-.15, .97, .15), at=(0, 2.35, .1), a=(.12, .08, .98), b=(.04, .38, .92), far=.5, l=(-.75, -.1, -.6),
                 Rd=(.4, -.9, -.1), Ld=(-.45, -.75, .45)),
        15: dict(yaw=-16, s=(.12, .98, .05), at=(.05, 2.45, .1), a=(.93, -.3, .15), b=(.9, -.3, -.25), l=(-.95, .15, .15), far=.35,
                 Rd=(.5, -.85, -.1), Ld=(-.45, -.55, .65)),
        18: dict(yaw=50, s=(-.1, .98, .1), at=(0, 2.65, .1), a=(.02, .15, .98), b=(.05, .45, .9), far=.5, l=(-.6, -.1, -.8),
                 Rd=(.65, -.75, -.1), Ld=(-.7, -.5, .3)),
        20: dict(yaw=108, s=(-.12, .98, .0), at=(0, 2.75, .1), a=(-.62, .6, .5), b=(-.4, .85, .3), l=(.35, .1, -.93)),
        22: dict(yaw=172, s=(-.1, .98, -.1), at=(0, 2.8, .1), a=(-.98, .2, .0), b=(-.85, .3, .42), l=(.98, .1, -.15),
                 Rd=(.0, -.95, -.3), Ld=(.55, -.75, .3)),
        24: dict(yaw=244, s=(.0, .98, -.14), at=(0, 2.75, .1), a=(-.4, .12, -.9), b=(-.8, .25, -.55), l=(.5, .1, .86)),
        26: dict(yaw=316, s=(.1, .98, .0), at=(0, 2.65, .1), a=(.82, .15, -.55), b=(.45, .3, -.84), l=(-.75, .1, .65),
                 Rd=(.3, -.95, .1), Ld=(-.55, -.8, .1)),
        28: dict(yaw=384, s=(-.1, .95, .28), at=(0, 2.45, .1), a=(.25, .1, .96), b=(.2, .45, .87), far=.55, l=(-.85, .1, -.5),
                 Rd=(.5, -.75, .4), Ld=(-.3, -.75, -.6)),
        31: dict(yaw=412, s=(-.36, .88, .3), at=(-.05, 2.1, .1), a=(-.88, -.2, .42), b=(-.95, -.25, -.08), far=.6, l=(.0, .55, -.83),
                 Rd=(.5, -.8, .2), Ld=(-.3, -.85, -.4)),
        35: dict(yaw=410, s=(-.3, .92, .25), at=(0, 1.85, .05), a=(-.8, -.45, .4), b=(-.9, -.4, .1), l=(-.3, .1, -.93)),
    }, hits=(8, 13, 18, 28), air=True, trail_on=5, trail_off=31, recover=34)


def air2():
    """The flying turn and the plunge of her fourth hit, begun in the air."""
    down = dict(L=(-1.65, .25), R=(1.1, -.2))
    return Dance("air2", 63, {
        0: dict(at=(0, 2.05, 0), **TUCK),
        4: dict(yaw=92, s=(-.4, .9, -.05), at=(-.05, 2.2, 0), a=(-.1, -.97, .1), b=(.1, -.65, -.75), l=(.4, .0, -.9), g=.3,
                Rd=(.2, -.97, 0), Ld=(.2, -.9, .2)),
        7: dict(yaw=160, s=(-.48, .87, -.12), at=(0, 2.45, 0), a=(-.6, -.78, -.2), b=(-.66, -.68, -.3), l=(.86, .5, -.1), g=0,
                Rd=(.1, -1, 0), Ld=(.72, -.68, .1)),
        10: dict(yaw=158, s=(-.76, .64, -.1), at=(.05, 2.7, 0), a=(-.5, -.86, -.1), b=(-.66, -.74, -.1), l=(.45, .88, .1),
                 Rd=(.12, -1, 0), Ld=(.92, -.36, .15)),
        13: dict(yaw=116, s=(-.95, .3, .0), at=(.1, 2.85, 0), a=(-.42, -.9, .0), b=(-.72, -.68, .1), l=(-.1, .98, .15),
                 Rd=(.2, -.97, 0), Ld=(.97, -.1, .1)),
        17: dict(yaw=78, s=(-.95, .3, .06), at=(.1, 2.8, 0), a=(-.72, -.45, .4), b=(-.97, .05, .15), l=(-.95, .0, .1), g=.2,
                 Rd=(.4, -.9, 0), Ld=(.9, -.4, .1)),
        20: dict(yaw=42, s=(-.8, .58, .1), at=(0, 2.5, .05), a=(-.1, .97, .2), b=(-.7, .65, -.3), l=(-.8, -.55, -.1), g=.5,
                 Rd=(.45, -.88, -.1), Ld=(.35, -.93, .1)),
        22: dict(yaw=22, s=(-.6, .79, .1), at=(-.05, 2.2, .05), a=(.55, .83, 0), b=(.35, .85, -.35), l=(-.9, -.3, .2), g=.8,
                 Rd=(.4, -.9, -.1), Ld=(-.1, -1, .1)),
        25: dict(yaw=42, s=(-.66, .68, .32), at=(-.3, 1.6, .05), a=(.12, .2, .97), b=(.02, .44, .9), far=.5, l=(-.65, -.35, -.65), g=.7, **down),
        27: dict(yaw=52, s=(-.81, .46, .36), at=(-.55, 1.22, .05), a=(-.78, -.54, .32), b=(-.94, -.3, -.05), far=.6, l=(-.2, -.9, -.35), g=.5,
                 n=(-10, 0, 0)),
        30: dict(yaw=45, s=(-.84, .4, .37), at=(-.62, 1.15, .05), a=(.35, -.84, .42), b=(.4, -.28, .87), l=(-.3, -.93, .05), g=.4, n=(-14, 0, 0)),
        32: dict(yaw=42, s=(-.85, .37, .38), at=(-.64, 1.14, .05), a=(.8, -.55, .2), b=(.96, -.15, .2), l=(-.34, -.92, .15)),
        41: dict(yaw=39, s=(-.84, .36, .4), at=(-.64, 1.15, .05), a=(.85, -.5, .1), b=(.97, -.1, .0), far=.35, l=(-.4, -.9, .2), g=.35,
                 n=(-18, 0, 0), **down),
        53: dict(yaw=30, s=(-.1, .99, .08), at=(-.15, 1.8, .03), a=(.5, -.84, .2), b=(.7, -.25, .65), far=.1, l=(-.45, -.88, -.1), g=1, n=(0, 0, 0)),
    }, hits=(25,), windup=10, dive=17, trail_on=17, trail_off=30, recover=46)


AIRS = {"air1": air1, "air2": air2}


# ---------------------------------------------------------------- Q E R C X
def q():
    """The charge and the dash. Blade up before the face, a long low stance with the sword drawn high behind her, the point comes
    down on him, and she is one line across the field; then the sword is swept out to her side as she grows tall."""
    low = dict(L=(-.55, .95), R=(.85, -1.1))
    line = dict(R=(.4, 2.35), L=(-.5, -.75))
    return Dance("q", 65, {
        4: dict(yaw=-14, s=(.05, 1, -.03), at=(.05, 1.9, .0), a=(.25, -.2, .95), b=(-.05, 1, .1), l=(-.5, -.8, .3)),
        9: dict(yaw=-50, s=(.06, .97, .22), at=(.05, 1.5, -.05), a=(.72, .6, -.35), b=(.4, .88, -.25), l=(-.45, .1, .9), far=.2, **low),   # z 162
        13: dict(yaw=-48, s=(.05, .97, .22), at=(.08, 1.36, -.1), a=(.88, .42, -.2), b=(.1, .5, .86), l=(-.35, .05, .94), **low),           # z 198
        15: dict(yaw=-36, s=(.05, .96, .28), at=(.05, 1.4, .05), a=(.9, .4, -.05), b=(.0, .1, .99), l=(-.4, -.05, .9), L=(-.55, .95),
                 R=(.85, -1.1)),
        19: dict(yaw=62, s=(-.03, .74, .67), at=(.0, 1.5, .95), a=(.02, -.12, .99), b=(.1, .24, .97), far=.65, l=(-.25, .22, -.94), **line),  # z 204
        24: dict(yaw=72, s=(-.03, .7, .71), at=(.0, 1.44, 1.0), a=(.02, -.12, .99), b=(.1, .24, .97), far=.6, l=(-.2, .34, -.92)),
        30: dict(yaw=70, s=(-.03, .76, .65), at=(.0, 1.46, 1.0), a=(.02, -.12, .99), b=(.1, .24, .97), far=.5, l=(-.24, .3, -.92), **line),
        36: dict(yaw=14, s=(-.1, .97, .2), at=(.0, 1.66, .95), a=(.86, .1, .5), b=(.9, .35, .25), far=.35, l=(-.85, -.05, -.5)),
        41: dict(yaw=-10, s=(-.12, .99, .03), at=(-.05, 1.78, .85), a=(.97, -.15, -.1), b=(.85, -.1, -.5), far=.3, l=(-.96, -.2, .1),
                 R=(.55, 1.5)),
        52: dict(yaw=10, s=(0, 1, .02), at=(.0, 1.88, .4), a=(.66, -.74, .1), b=(.85, -.35, .35), far=.15, l=(-.5, -.86, .0), L=(-.5, -.5), R=(.55, 1.5)),
        60: dict(R=(.42, .55)),
    }, hits=(19,), trail_on=15, trail_off=29, recover=49)


def e():
    """Waltz of the Sword. Side-on, the blade beside her face; a cut, a backhand, a cut out of a hop, once round on one foot with
    the sword out, a backhand up; side-on again, still; and the long last diagonal. Her after-images are the effect's work."""
    return Dance("e", 98, {
        4: dict(yaw=-70, s=(.12, .99, .04), at=(.05, 1.75, .05), a=(.84, -.15, .52), b=(.15, .98, .1), l=(.85, -.3, .4),
                Rd=(.75, -.6, .25), Ld=(-.2, -.97, -.1)),                                                                             # s 38
        8: dict(yaw=-44, s=(.14, .98, -.05), at=(.1, 1.7, .15), a=(.85, .45, .1), b=(.0, .88, -.45), l=(.1, -.3, .95), L=(-.55, -.3), R=(1.2, .9)),
        12: dict(yaw=32, s=(-.25, .93, .26), at=(0, 1.62, .6), a=(.15, .2, .97), b=(0, .5, .87), far=.5, l=(-.8, .0, -.55), R=(1.2, .9)),     # s 50
        14: dict(yaw=52, s=(-.5, .82, .28), at=(-.15, 1.45, .75), a=(-.84, -.35, .42), b=(-.95, -.28, .0), far=.6, l=(-.1, .6, -.78), L=(-1.0, 1.0)),
        17: dict(yaw=52, s=(-.45, .86, .22), at=(-.15, 1.5, .8), a=(-.86, -.2, .45), b=(-.97, -.05, .05), l=(.0, .5, -.86)),
        20: dict(yaw=14, s=(-.2, .97, .1), at=(-.05, 1.8, .9), a=(.15, .1, .98), b=(.08, .36, .93), far=.5, l=(-.75, -.1, -.6), L=(-1.0, 1.0), R=(.6, 1.1)),
        22: dict(yaw=-16, s=(-.14, .98, -.05), at=(.05, 1.95, .95), a=(.9, .38, .1), b=(.78, .55, -.3), far=.3, l=(-.92, -.1, .3)),
        25: dict(yaw=-14, s=(.0, .99, -.12), at=(.05, 2.3, 1.15), a=(.72, .68, -.1), b=(.1, .85, -.5), l=(-.9, .1, .35),
                 Rd=(.45, -.88, .1), Ld=(-.5, -.55, .6)),                                                                             # s 58
        28: dict(yaw=42, s=(-.25, .94, .22), at=(0, 2.5, 1.55), a=(.13, .2, .97), b=(0, .48, .88), far=.5, l=(-.8, .05, -.55),
                 Rd=(.55, -.8, -.15), Ld=(-.55, -.7, .4)),
        30: dict(yaw=108, s=(-.25, .96, .1), at=(-.05, 2.2, 1.75), a=(-.84, .05, .5), b=(-.9, .2, .35), far=.4, l=(.15, .2, -.96),
                 L=(-.5, 2.0), Rd=(.5, -.75, -.3)),
        32: dict(yaw=194, s=(-.06, 1, -.08), at=(-.1, 2.0, 1.8), a=(-.88, .12, -.45), b=(-.97, .22, .05), l=(.95, .15, .2), g=.3,
                 Rd=(-.15, -.75, -.6)),                                                                                              # s 62
        34: dict(yaw=280, s=(.1, 1, -.05), at=(-.05, 1.98, 1.85), a=(.5, .12, -.85), b=(.0, .25, -.97), l=(-.35, .1, .93), g=.5,
                 L=(-.5, 2.0), Rd=(.3, -.8, -.5)),
        36: dict(yaw=362, s=(-.06, .98, .18), at=(.0, 1.85, 1.95), a=(.35, .1, .93), b=(.5, .4, .77), far=.5, l=(-.9, .1, -.4), g=1, R=(1.0, 2.3)),
        38: dict(yaw=404, s=(-.3, .92, .25), at=(-.1, 1.65, 2.0), a=(-.84, -.15, .5), b=(-.95, -.15, .05), far=.55, l=(-.3, .35, -.88)),
        41: dict(yaw=406, s=(-.34, .92, .2), at=(-.1, 1.6, 2.1), a=(-.72, -.6, .35), b=(-.9, -.4, .1), l=(-.15, .3, -.94), L=(-.8, 2.1), R=(1.0, 2.3)),
        44: dict(yaw=368, s=(-.1, .99, .1), at=(0, 1.85, 2.3), a=(.12, .2, .97), b=(.1, .55, .83), far=.5, l=(-.75, -.3, -.55), L=(-.8, 2.1)),
        46: dict(yaw=342, s=(-.02, 1, -.1), at=(.05, 2.0, 2.4), a=(.7, .7, .1), b=(.45, .85, -.25), far=.3, l=(-.9, -.35, .15)),
        49: dict(yaw=308, s=(.1, .99, -.05), at=(.1, 1.85, 2.45), a=(.72, .6, .3), b=(-.2, .92, -.35), l=(-.1, -.3, .95), L=(-.75, 2.0), R=(1.45, 2.6)),
        53: dict(yaw=284, s=(.16, .98, .06), at=(.15, 1.42, 2.45), a=(.85, -.1, .5), b=(.05, .99, .05), l=(.9, -.15, .35), L=(-.75, 2.0), R=(1.45, 2.6)),  # s 134
        57: dict(yaw=290, s=(.17, .98, .03), at=(.17, 1.36, 2.5), a=(.9, .1, .4), b=(-.1, .95, -.25), l=(.8, -.1, .55), L=(-.75, 2.0)),
        60: dict(yaw=350, s=(.05, .99, -.05), at=(.1, 1.75, 3.1), a=(.88, .45, .0), b=(.3, .85, -.4), l=(-.8, -.1, .6), R=(1.45, 2.6)),
        62: dict(yaw=392, s=(-.3, .88, .36), at=(-.1, 1.6, 3.8), a=(.15, .2, .97), b=(0, .5, .87), far=.55, l=(-.6, .2, -.77),
                 L=(-1.5, 4.7), R=(1.25, 3.9)),                                                                                      # s 142
        65: dict(yaw=418, s=(-.66, .66, .33), at=(-.45, 1.25, 4.1), a=(-.88, -.36, .3), b=(-.94, -.32, -.08), far=.66, l=(-.1, .6, -.8), g=.7),
        74: dict(yaw=416, s=(-.6, .72, .32), at=(-.42, 1.32, 4.1), a=(-.9, -.36, .24), b=(-.94, -.3, -.14), far=.64, l=(.1, .8, -.6), L=(-1.5, 4.7), R=(1.25, 3.9)),
        84: dict(yaw=384, s=(-.05, 1, .03), at=(-.05, 1.85, 4.0), a=(.3, -.85, .45), b=(.35, -.3, .88), far=.1, l=(-.5, -.8, -.25)),
    }, hits=(12, 20, 28, 36, 44, 62), travel=((8, 13, .9), (24, 29, .9), (40, 45, .6), (57, 63, 1.6)), windup=51, trail_on=9, trail_off=68,
        recover=78)


def r():
    """Sidelong and low with the blade level beside her face; tall, the sword wheeling over her head; the low ring that shuts the
    knot; up off the floor with her arms wide and the blade straight overhead, and down with it into the ground."""
    wide = dict(L=(-1.15, .1), R=(1.45, .25))
    fall = dict(L=(-.75, -.6), R=(.75, 1.25))
    return Dance("r", 88, {
        5: dict(yaw=-72, s=(.1, .99, .05), at=(.1, 1.45, .1), a=(.62, .3, .72), b=(.96, .22, -.15), l=(.75, -.1, .65), **wide),               # s 436
        10: dict(yaw=-50, s=(.0, 1, .0), at=(.1, 1.75, .1), a=(.45, .87, .2), b=(-.1, .6, .8), l=(-.1, -.3, .95), **wide),                    # s 456
        13: dict(yaw=-38, s=(-.05, 1, -.03), at=(.05, 1.9, .1), a=(.3, .95, .1), b=(-.88, .45, .1), l=(-.6, -.2, .75)),
        16: dict(yaw=-34, s=(-.04, 1, -.08), at=(.05, 1.92, .1), a=(.35, .93, -.1), b=(-.2, .45, -.87), l=(-.85, -.1, .5)),
        20: dict(yaw=-44, s=(.15, .98, -.05), at=(.15, 1.75, .1), a=(.9, .35, -.25), b=(.72, .3, -.63), l=(-.7, -.1, .7)),
        23: dict(yaw=-20, s=(.1, .95, .25), at=(.1, 1.4, .15), a=(.95, -.25, .15), b=(.85, .05, -.5), far=.35, l=(-.95, .1, .3), **wide),       # s 488
        26: dict(yaw=36, s=(-.15, .86, .48), at=(-.05, 1.25, .2), a=(.15, -.2, .97), b=(.25, .16, .95), far=.55, l=(-.7, .25, -.67)),           # s 490
        28: dict(yaw=58, s=(-.3, .85, .42), at=(-.15, 1.25, .2), a=(-.86, -.25, .45), b=(-.97, .0, .0), far=.55, l=(-.1, .5, -.86), **wide),
        32: dict(yaw=46, s=(-.15, .97, .12), at=(-.05, 1.75, .2), a=(-.85, .25, .46), b=(-.85, .5, -.05), far=.3, l=(-.5, -.3, -.8), **wide),     # s 500
        36: dict(yaw=10, s=(-.05, 1, -.1), at=(.0, 2.7, .3), a=(-.15, .97, .2), b=(-.25, .9, -.35), l=(-.97, -.05, .1),
                 Rd=(.25, -.97, -.1), Ld=(-.45, -.5, .7)),                                                                            # s 520
        40: dict(yaw=-8, s=(.0, 1, -.16), at=(.0, 3.25, .4), a=(.35, .93, -.1), b=(-.02, .99, -.12), l=(-.96, .25, .1),
                 Rd=(.2, -.95, -.3), Ld=(-.4, -.55, .7)),                                                                            # s 530
        43: dict(yaw=-4, s=(.0, .99, -.12), at=(.0, 3.0, .45), a=(.3, .93, -.2), b=(-.02, .8, -.6), l=(-.93, .35, .1),
                 Rd=(.25, -.9, .2), Ld=(-.3, -.85, -.3)),
        46: dict(yaw=26, s=(-.05, .75, .65), at=(.0, 1.75, .45), a=(.05, .05, 1), b=(.0, .42, .9), far=.55, l=(-.7, .3, -.65), g=.9, **fall),      # s 540
        48: dict(yaw=34, s=(-.08, .62, .78), at=(.0, 1.35, .35), a=(-.05, -.66, .75), b=(-.02, -.25, .97), far=.5, l=(-.5, .55, -.67), g=.7),
        58: dict(yaw=34, s=(-.08, .66, .75), at=(.0, 1.32, .35), a=(-.03, -.7, .71), b=(.0, -.27, .96), far=.45, l=(-.42, .65, -.63), g=.7, **fall),
        72: dict(yaw=26, s=(.0, 1, .05), at=(.0, 1.85, .2), a=(.55, -.8, .2), b=(.75, -.28, .6), far=.1, l=(-.5, -.86, .0), g=1),
    }, hits=(26, 46), open=5, trail_on=6, shut=26, trail_off=51, recover=68)


def c_():
    """The sword over her head while she turns once under it, tall, on the balls of her feet; then she is set, the blade behind
    her, and it comes over and stops dead on him: the storm goes off the point."""
    return Dance("c", 81, {
        4: dict(yaw=-26, s=(.14, .98, .1), at=(.1, 1.65, .0), a=(.85, -.5, .1), b=(.85, -.3, -.4), l=(-.5, -.4, .75), L=(-.5, -.45), R=(.95, .5)),
        8: dict(yaw=10, s=(-.02, 1, -.06), at=(.05, 1.95, .05), a=(.7, .7, .1), b=(.8, .55, .25), l=(-.9, .05, .4), R=(.95, .5)),              # 413
        12: dict(yaw=90, s=(-.06, 1, -.08), at=(.1, 2.1, .1), a=(.0, .93, .35), b=(-.25, .5, .83), l=(-.35, .1, -.93), L=(-.3, .5), R=(.95, .5)),
        16: dict(yaw=180, s=(-.05, 1, -.05), at=(.1, 2.12, .1), a=(-.35, .93, .0), b=(-.85, .5, -.1), l=(.95, .1, .0), L=(-.3, .5),
                 R=(-.05, .0, .3)),
        20: dict(yaw=272, s=(.03, 1, -.06), at=(.1, 2.08, .1), a=(.05, .93, -.35), b=(.1, .5, -.86), l=(-.1, .1, .99), L=(-.3, .5), R=(.9, -.1)),
        23: dict(yaw=326, s=(.1, .99, -.08), at=(.15, 1.9, .1), a=(.72, .68, -.15), b=(.75, .5, -.43), l=(-.8, .1, .6), R=(1.0, -.25)),           # 419
        27: dict(yaw=318, s=(.14, .97, -.18), at=(.2, 1.62, .0), a=(.82, .5, -.25), b=(.1, .7, -.7), far=.2, l=(-.5, .2, .84), L=(-.4, .9), R=(1.0, -.25)),
        33: dict(yaw=424, s=(-.06, .8, .6), at=(.0, 1.52, 1.95), a=(.02, -.12, .99), b=(.1, .24, .97), far=.6, l=(-.35, .3, -.88),
                 L=(-.5, .6), R=(.5, 3.3)),
        38: dict(yaw=428, s=(-.06, .77, .63), at=(.0, 1.46, 2.0), a=(.02, -.12, .99), b=(.1, .24, .97), far=.55, l=(-.28, .42, -.86)),
        46: dict(yaw=424, s=(-.06, .8, .6), at=(.0, 1.5, 2.0), a=(.02, -.12, .99), b=(.1, .24, .97), far=.5, l=(-.32, .36, -.87), L=(-.5, .6), R=(.5, 3.3)),
        54: dict(yaw=368, s=(-.1, .98, .12), at=(-.02, 1.7, 1.8), a=(.88, -.05, .45), b=(.9, .2, .1), far=.3, l=(-.88, -.1, -.35)),
        66: dict(yaw=372, s=(0, 1, .02), at=(.0, 1.88, 1.5), a=(.66, -.74, .1), b=(.85, -.35, .35), far=.15, l=(-.5, -.86, .0), L=(-.45, .9), R=(.5, 3.3)),
        75: dict(R=(.42, 1.95)),
    }, hits=(33,), travel=((28, 34, 1.4),), windup=6, trail_on=8, off=37, trail_off=37, recover=59)


def x():
    """One chance. The blade before her face; drawn back level in the widest, lowest stance; up turning, arms wide, the sword
    straight overhead; down with it; one cut across, the body over her knee; back out of it into the split; drawn level again,
    still; the last line, and she stands with her back to it all, both arms out."""
    low = dict(L=(-1.5, .25), R=(1.55, -.1))
    split = dict(L=(-1.95, .65), R=(1.4, .25))
    line = dict(R=(.45, 2.65), L=(-.55, -.5))
    return Dance("x", 214, {
        7: dict(yaw=-8, s=(.02, 1, -.03), at=(0, 1.96, 0), a=(.25, -.25, .94), b=(-.05, 1, .1), l=(-.55, -.83, .1)),                          # s 660
        20: dict(yaw=-10, s=(.02, 1, -.05), at=(0, 1.97, 0), a=(.25, -.18, .95), b=(-.05, 1, .05), l=(-.6, -.8, .0), L=(-.45, -.5), R=(.42, .55)),
        30: dict(yaw=-64, s=(.08, .99, .1), at=(.05, 1.35, .0), a=(.86, .28, .4), b=(.1, .15, .98), l=(-.1, .0, 1), **low),                   # s 690
        40: dict(yaw=-70, s=(.1, .98, .14), at=(.08, 1.16, -.02), a=(.93, .25, .25), b=(.05, .05, 1), l=(-.1, .05, 1), **low),                 # s 810
        45: dict(yaw=-20, s=(.05, 1, -.02), at=(.05, 1.8, .05), a=(.93, .05, -.3), b=(.75, .1, -.65), l=(-.8, .1, .6), **low),
        50: dict(yaw=70, s=(-.05, 1, .0), at=(0, 2.8, .1), a=(.35, .2, .92), b=(.75, .2, .62), l=(-.35, .15, -.93),
                 Rd=(.3, -.9, .1), Ld=(-.3, -.7, .6)),
        55: dict(yaw=170, s=(-.05, 1, -.05), at=(0, 3.5, .1), a=(-.95, .25, .15), b=(-.7, .3, .65), l=(.98, .1, -.1),
                 Rd=(-.1, -.98, .1), Ld=(.5, -.75, .2)),
        60: dict(yaw=265, s=(.05, 1, -.05), at=(0, 4.0, .1), a=(-.15, .45, -.88), b=(-.65, .45, -.6), l=(-.1, .1, .99), Rd=(.1, -.98, -.1), Ld=(-.2, -.85, -.3)),
        66: dict(yaw=338, s=(.05, 1, -.1), at=(0, 4.45, .1), a=(.75, .65, -.25), b=(.35, .85, -.4), l=(-.85, .15, .5), Rd=(.25, -.95, -.1), Ld=(-.45, -.55, .6)),
        72: dict(yaw=352, s=(.0, 1, -.16), at=(0, 4.7, .15), a=(.35, .93, -.1), b=(-.02, .99, -.12), l=(-.96, .25, .1),
                 Rd=(.2, -.95, -.3), Ld=(-.4, -.55, .7)),                                                                            # s 530
        81: dict(yaw=350, s=(.0, .98, -.22), at=(0, 4.75, .2), a=(.36, .92, -.16), b=(-.02, .96, -.3), l=(-.94, .34, .08),
                 Rd=(.2, -.9, -.45), Ld=(-.4, -.6, .6)),
        88: dict(yaw=364, s=(-.02, .9, .4), at=(0, 3.6, .5), a=(.3, .95, .15), b=(.0, .85, -.5), l=(-.9, .45, -.1), Rd=(.25, -.85, .4), Ld=(-.3, -.85, -.45)),
        94: dict(yaw=386, s=(-.05, .72, .68), at=(0, 1.6, .6), a=(.05, .0, 1), b=(.0, .38, .92), far=.55, l=(-.7, .3, -.65), g=.9,
                 L=(-.75, -.4), R=(.75, 1.45)),                                                                                     # s 540
        97: dict(yaw=394, s=(-.08, .6, .8), at=(.0, 1.3, .5), a=(-.05, -.66, .75), b=(-.02, -.25, .97), far=.5, l=(-.5, .55, -.67), g=.7),
        104: dict(yaw=392, s=(-.08, .64, .77), at=(.0, 1.3, .5), a=(.0, -.68, .73), b=(.05, -.27, .96), far=.45, l=(-.45, .6, -.66), g=.7,
                  L=(-.75, -.4), R=(.75, 1.45)),
        110: dict(yaw=340, s=(.08, .98, -.1), at=(.1, 1.75, .45), a=(.86, .48, -.15), b=(.35, .86, -.35), l=(-.85, -.2, .45), g=1, R=(1.4, .25)),
        112: dict(yaw=344, s=(.05, .98, -.06), at=(.05, 1.75, .45), a=(.84, .52, .05), b=(.3, .9, -.3), L=(-.75, -.4)),
        116: dict(yaw=396, s=(-.45, .84, .3), at=(-.35, 1.5, .45), a=(.12, .18, .97), b=(.0, .48, .88), far=.55, l=(-.65, .2, -.73), L=(-1.95, .65)),
        118: dict(yaw=416, s=(-.72, .6, .34), at=(-.65, 1.24, .45), a=(-.84, -.42, .35), b=(-.94, -.33, -.05), far=.65, l=(-.05, .7, -.7), g=.6),
        124: dict(yaw=418, s=(-.74, .57, .35), at=(-.68, 1.2, .45), a=(-.86, -.4, .3), b=(-.95, -.28, -.12), far=.6, l=(.1, .75, -.65), g=.6, **split),
        128: dict(yaw=412, s=(-.5, .84, .2), at=(-.5, 1.45, .45), a=(-.85, -.25, .46), b=(-.97, -.1, .05), l=(.0, .4, -.9), g=.8),
        132: dict(yaw=372, s=(-.15, .98, .1), at=(-.35, 1.6, .45), a=(.15, .12, .98), b=(.06, .42, .9), far=.5, l=(-.7, -.1, -.7), g=1),          # s 500
        134: dict(yaw=346, s=(-.02, 1, .02), at=(-.28, 1.45, .45), a=(.95, .2, .15), b=(.85, .45, -.2), far=.45, l=(-.95, -.1, .2), **split),
        142: dict(yaw=340, s=(.03, 1, .03), at=(-.25, 1.24, .45), a=(.97, .05, -.1), b=(.88, .33, -.35), far=.4, l=(-.98, .05, .15), **split),
        150: dict(yaw=314, s=(.06, .99, .1), at=(.0, 1.45, .2), a=(.88, .33, .2), b=(.3, .5, .8), l=(-.5, .0, .87), L=(-1.0, .95), R=(1.2, -.9)),
        156: dict(yaw=304, s=(.07, .98, .18), at=(.05, 1.2, .1), a=(.93, .27, .15), b=(.02, .05, 1), l=(-.15, .05, .99), L=(-1.0, .95), R=(1.2, -.9)),    # s 870
        161: dict(yaw=306, s=(.07, .97, .22), at=(.05, 1.16, .1), a=(.94, .28, .1), b=(.02, .05, 1), l=(-.15, .05, .99), L=(-1.0, .95), R=(1.2, -.9)),
        166: dict(yaw=422, s=(-.03, .68, .73), at=(.0, 1.46, 1.25), a=(.02, -.12, .99), b=(.1, .24, .97), far=.68, l=(-.25, .22, -.94), **line),         # s 883
        174: dict(yaw=430, s=(-.03, .66, .75), at=(.0, 1.42, 1.3), a=(.02, -.12, .99), b=(.1, .24, .97), far=.62, l=(-.2, .32, -.92), **line),
        180: dict(yaw=380, s=(-.1, .95, .25), at=(-.1, 1.5, 1.15), a=(.84, .1, .55), b=(.9, .3, .3), far=.4, l=(-.9, .0, -.4)),
        184: dict(yaw=352, s=(-.12, .98, .1), at=(-.25, 1.46, 1.1), a=(.97, -.05, .0), b=(.9, .2, -.35), far=.35, l=(-.97, .05, .15),
                  L=(-1.5, 1.0), R=(1.5, .7)),                                                                                     # s 905
        193: dict(yaw=350, s=(-.1, .99, .06), at=(-.22, 1.5, 1.05), a=(.97, -.1, -.05), b=(.88, .12, -.45), far=.3, l=(-.97, .0, .2), L=(-1.5, 1.0), R=(1.5, .7)),
        206: dict(yaw=376, s=(.0, 1, .03), at=(0, 1.86, .3), a=(.6, -.78, .15), b=(.75, -.33, .55), far=.15, l=(-.5, -.86, .0), L=(-.45, -.5), R=(1.5, .7)),
    }, hits=(94, 116, 132, 166), salute=5, lift=40, trail_on=42, peak=68, still=158, trail_off=171, recover=192)


SKILLS = {"q": q, "e": e, "r": r, "c": c_, "x": x}


# ---------------------------------------------------------------- numbers, pictures, export
def everything():
    return {"idle": idle, **COMBO, **AIRS, **SKILLS}


def check(only=None):
    for name, make in everything().items():
        if only and name not in only:
            continue
        c = make()
        fr = c.frames()
        z = np.array([p["RW"].z for p in fr])
        at = np.array([p["RW"].p for p in fr])
        tip = at - z * TIP
        arm = np.array([p["RA"].y for p in fr])
        bend = np.degrees(np.arccos(np.clip((z * arm).sum(1), -1, 1)))
        inhand = [(p["RA"].inv() * p["RW"]).quat() for p in fr]
        most = lambda k: max((R.quat_angle(a[k].quat(), b[k].quat()), f) for f, (a, b) in enumerate(zip(fr, fr[1:])))
        turn = [R.quat_angle(a, b) for a, b in zip(inhand, inhand[1:])]
        low = {k: [min(p[k].point((sx, sy, sz))[1] for sx in (-.5, .5) for sy in (-1, 1) for sz in (-.5, .5)) for p in fr]
               for k in ("RL", "LL")}
        lost = {k: [(f, round(float(v), 2)) for f, v in enumerate(c.short[k]) if v > .12] for k in "RL"}
        say = lambda k: "%s %.0f@%d" % (k, *most(k))
        print(f"{name:5} tip low {tip[:, 1].min():.2f} blade to arm {bend.min():.0f}-{bend.max():.0f} in hand sum {sum(turn):.0f}"
              f" most {max(turn):.0f} | a frame: {say('Torso')} {say('RA')} {say('LA')} {say('RL')} {say('LL')} {say('Head')}")
        print(f"      feet low {min(low['RL']):.2f}@{int(np.argmin(low['RL']))} {min(low['LL']):.2f}@{int(np.argmin(low['LL']))}"
              f" leg off by {lost}")
        for k in VECTORS:
            keys = [(f, unit(np.array(v, float))) for f, v in c.keys(k)]
            far = [(f, g, round(float(np.degrees(np.arccos(np.clip(p @ q, -1, 1)))))) for (f, p), (g, q) in zip(keys, keys[1:]) if p @ q < -.77]
            if far:
                print("      too far apart", k, far)
        for h in c.hits:
            d = -z[h]
            print(f"      hit f{h} bend {bend[h]:.0f} az {np.degrees(np.arctan2(-d[0], -d[2])):.0f} el {np.degrees(np.arcsin(d[1])):.0f}"
                  f" tip y {tip[h, 1]:.1f} tip a frame {[round(float(np.linalg.norm(tip[g] - tip[g - 1])), 1) for g in range(max(1, h - 4), min(h + 6, c.length))]}")


SHOTS = {"game": dict(fov=42, look=(0, -.6, -.9)), "side": dict(fov=46, look=(0, -.6, -.9)), "back": dict(fov=40, look=(0, -.7, 0))}


def shot(c, f, view, px, label="", mark=False, trail=True, black=False):
    """One picture, with the way of the outer blade over the last frames like the game draws it."""
    s = D.Shot(px, view, **{**SHOTS[view], **(dict(fov=62, look=(0, .6, -.9)) if c.name == "x" else {})})
    fr = c.frames()
    s.floor(c.moved(f))
    a, b = c.marks.get("trail_on", 999), c.marks.get("trail_off", -1)
    if trail and a <= f <= b + 3:
        for g in range(max(a, f - 4), min(f, b)):
            quad = []
            for h, k in ((g, 3.2), (g, TIP), (g + 1, TIP), (g + 1, 3.2)):
                w = fr[h]["RW"]
                p = np.array(w.point((0, 0, -k)))
                p[2] += c.moved(f) - c.moved(h)
                quad.append(p)
            x = (g - f + 5) / 5
            s.quad(np.array(quad), (150 + 60 * x, 190 + 55 * x, 160 + 40 * x))
    s.body(fr[f], "rapier", black)
    return s.done(label, mark)


def film(only=None, step=2, px=230, views=("game", "side", "back")):
    os.makedirs(OUT, exist_ok=True)
    for name, make in everything().items():
        if only and name not in only:
            continue
        c = make()
        for view in views:
            frames = sorted(set(range(0, c.length + 1, 15 if name == "idle" else step)) | set(c.hits))
            D.sheet([shot(c, f, view, px, f"{name} f{f} {view}", f in c.hits) for f in frames], 8, os.path.join(OUT, f"{name}_{view}.jpg"))


def chain():
    """(clip, frame, name) of the guard, the combo at its cancel frames, the air and the abilities."""
    c = idle()
    seq = [(c, f, "guard") for f in range(30)]
    for i, (n, make) in enumerate(COMBO.items()):
        c = make()
        seq += [(c, f, n) for f in range(CANCELS[i] if i < 4 else c.length)]
    for n, make in {**AIRS, **SKILLS}.items():
        c = make()
        seq += [(c, f, n) for f in range(c.length)]
    return seq


def video(only=None, out="preview.mp4"):
    """Everything in a row, game and side view, at full speed and then at a quarter."""
    from multiprocessing import Pool
    tmp = os.path.join(OUT, "frames")
    os.makedirs(tmp, exist_ok=True)
    total = len(chain())
    with Pool(8) as pool:
        pool.map(picture, [(k, tmp) for k in range(8)])
    out = os.path.join(OUT, out)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "60", "-i", os.path.join(tmp, "%04d.png"),
                    "-filter_complex", "[0]split[a][b];[b]setpts=4*PTS[c];[a][c]concat=n=2:v=1,fps=60", "-c:v", "libx264",
                    "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], check=True)
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    os.rmdir(tmp)
    print(out, os.path.getsize(out), total, "frames")


def picture(job):
    from PIL import Image
    k, tmp = job
    for i, (c, f, label) in enumerate(chain()):
        if i % 8 == k:
            im = Image.new("RGB", (960, 480))
            for j, view in enumerate(("game", "side")):
                im.paste(shot(c, f, view, 480, f"{label} f{f}" if j == 0 else "side").convert("RGB"), (480 * j, 0))
            im.save(os.path.join(tmp, f"{i:04d}.png"))


def export():
    """Replaces the blocks of these clips and leaves the others (walk) as they are; may be run as often as one likes."""
    for file, clips in (("Clips6Zephyrin.luau", {"idle": idle, **COMBO}), ("Clips6ZephyrinAir.luau", AIRS), ("Clips6ZephyrinSkills.luau", SKILLS)):
        path = os.path.join(DATA, file)
        with open(path) as f:
            text = f.read()
        for name, make in clips.items():
            text, n = re.subn(r"\n\tzephyrin_%s = \{\n.*?\n\t\}," % name,
                              lambda _: "\n" + K.block("zephyrin_" + name, make()), text, flags=re.S)
            assert n == 1, name
        text = re.sub(r"-- generated by [^\n]*", "-- generated by art/combat/r6/races6/rapier_new.py export (Clips6Zephyrin walk: moves6.py), "
                      "never edited by hand: clips for the six block", text, count=1)
        assert len(text) < 200000, (file, len(text))
        with open(path, "w", newline="\n") as f:
            f.write(text)
        print(file, len(text))


if __name__ == "__main__":
    if sys.argv[1] in ("film", "check"):
        {"film": film, "check": check}[sys.argv[1]](sys.argv[2:] or None)
    else:
        {"video": video, "export": export}[sys.argv[1]]()
