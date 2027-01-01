"""The two daggers after Sung Jinwoo, Solo Leveling: Arise (owner, 2027-01-01): idle, walk, five hits, two air attacks, Q E R C X.

    cd art/combat/r6; P=/mnt/e/tools/fae-py/bin/python3
    $P -B races6/daggers_new.py check | film [clip ..] | beside | video | export

Beats of the film: art/out/work/moves-2027-01-01/daggers/jinwoo.md. Method of katana_two.py, for two weapons and a body that may
go head over heels. A row is the whole pose on one frame: the torso (yaw + to his left, lean towards the target, tip
over to his left, all may pass 360), and for each hand the way the arm points and the way the blade points as (azimuth,
elevation), azimuth + to his left. Three spaces: W the world, 0 is the target. Y as the chest looks, upright. B the torso
itself, for a body that tumbles. Everything is kept as the torso sees it, so the arms go along with the body.

The grip is the film's, for each hand by itself (table in jinwoo.md). Forward is the rule: the blade comes out of the thumb's side
and goes on from the arm, up to 60 degrees off its line. Backhanded (fold): out of the little finger's side and back along
the forearm, 125 to 140 degrees from the arm, opening to about 90 in a cut; more would put the blade inside the square arm. Going from one
to the other the dagger swings round in the fist over four frames or more, never on a hit. Sharp edge: +Y of the right dagger, -Y of the left one (the left mesh is the mirrored one).
"""
import os
import re
import subprocess
import sys
from math import asin, atan2, cos, degrees, pi, radians, sin

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import rigmath as R
import body6 as B
import draw6 as D
import katana_two as K
from rigmath import CF

TIP, POMMEL, FLOOR = 2.55, 0.75, -2.9
WRIST, BACK = 60, (88, 150)     # forward: at most so far off the line of the arm. backhanded: between these
SPRING = 0.3                    # how much of a swing runs on past the row it ends on before it settles
STEEL, EDGE, GOLD, DARK = (150, 34, 46), (255, 244, 236), (206, 160, 70), (52, 40, 44)


def belly(i):
    """The middle of the curved blade, i studs from the hand, towards the sharp edge: full in the lower half, the tip swept to the spine."""
    return .1 * sin(pi * min(1, max(0, (i - .45) / 1.3))) - .43 * max(0, (i - 1.2) / 1.35) ** 1.7


CUTS = np.linspace(.5, TIP, 12)
D.WEAPONS["dual_blades"] = ([((.1, .1 + .36 * (1 - ((i - .5) / 2.3) ** 2.2), .2), (0, belly(i), -i), STEEL) for i in CUTS]
                            + [((.14, .1, .2), (0, belly(i) + .02 + .18 * (1 - ((i - .5) / 2.3) ** 2.2), -i), EDGE) for i in CUTS]
                            + [((.2, .8, .14), (0, 0, -.43), GOLD), ((.2, .22, 1.0), (0, 0, .12), DARK), ((.24, .3, .16), (0, -.04, .67), GOLD)])
D.LEFTS["dual_blades"] = [(s, (x, -y, z), c) for s, (x, y, z), c in D.WEAPONS["dual_blades"]]
D.VIEWS["film"] = (172, 30, 15)
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
OUT = os.path.join(ROOT, "art", "out", "work", "moves-2027-01-01", "daggers")
DATA = os.path.join(ROOT, "src", "shared", "Data")
BODY = ("yaw", "lean", "tip", "x", "y", "z", "mid", "gaze", "nod", "look")
REST = dict(yaw=0, lean=0, tip=0, x=0, y=0, z=0, mid=0, gaze=.7, nod=0, look=0)


def turned(yaw, lean, tip):
    return R.rx(-radians(lean)) * R.rz(radians(tip)) * R.ry(radians(yaw))


def aim(az, el):
    return np.array(K.away(np.float64(az), np.float64(el)))


def W(az, el):
    return ("W", az, el)


def Y(az, el):
    return ("Y", az, el)


def T(az, el):
    return ("B", az, el)


def fold(bend, space, az, el):
    """The blade so many degrees from the arm, leaning to that side of it. From 88 on it is the backhanded grip."""
    return ("F", bend, (space, az, el))


def natural(arm, steel):
    """A forward wrist: half as bent as it was drawn."""
    off = np.arccos(np.clip(arm @ steel, -1, 1))
    flat = steel - arm * (steel @ arm)
    if np.linalg.norm(flat) < 1e-6:
        return steel
    goal = min(.5 * off + radians(3), off, radians(WRIST - 4))
    return arm * cos(goal) + K.norm(flat) * sin(goal)


def P(yaw, lean, tip, y, right, left, z=0.0, x=0.0, **more):
    """right, left: (arm, blade) or (arm, blade, studs from shoulder to fist)."""
    t = turned(yaw, lean, tip)
    row = {**REST, "yaw": yaw, "lean": lean, "tip": tip, "x": x, "y": y, "z": z, **more}
    def seen(space, az, el):
        v = aim(az + (yaw if space == "Y" else 0), el)
        return v if space == "B" else np.array(t.back(tuple(v)))
    for s, what in (("R", right), ("L", left)):
        arm = row[s + "a"] = seen(*what[0])
        if what[1][0] == "F":
            lean_to, bend = seen(*what[1][2]), radians(what[1][1])
            row[s + "b"] = arm * cos(bend) + K.norm(lean_to - arm * (lean_to @ arm)) * sin(bend)
            row[s + "g"] = float(what[1][1] >= BACK[0])
        else:
            row[s + "b"], row[s + "g"] = natural(arm, seen(*what[1])), 0.0
        row[s + "f"] = what[2] if len(what) > 2 else 1.6
    return row


def curve(keys, n, spring=0.0):
    """Through every key. spring: that much of an easy tangent, so a swing runs on a little and comes back."""
    x, y = np.array([a for a, _ in keys], float), np.array([b for _, b in keys], float)
    f = np.arange(n + 1.0)
    if len(x) < 2:
        return np.full(n + 1, y[0])
    h, d = np.diff(x), np.diff(y) / np.diff(x)
    m = np.zeros(len(x))
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (a + b) / (a / d[i - 1] + b / d[i])
        m[i] += spring * ((d[i - 1] * h[i] + d[i] * h[i - 1]) / (h[i] + h[i - 1]) - m[i]) * min(1, 9 / h[i])
    i = np.clip(np.searchsorted(x, f, side="right") - 1, 0, len(h) - 1)
    t = np.clip((f - x[i]) / h[i], 0, 1)
    return ((2 * t ** 3 - 3 * t ** 2 + 1) * y[i] + (t ** 3 - 2 * t ** 2 + t) * h[i] * m[i]
            + (-2 * t ** 3 + 3 * t ** 2) * y[i + 1] + (t ** 3 - t ** 2) * h[i] * m[i + 1])


def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


class Dance:
    """A clip: rows of the body and the hands, keys of the feet, and then every frame of it."""
    weapon = "dual_blades"
    travels = ()

    def __init__(self, name, length, rows, feet, after=None, loop=False, hits=(), travel=(), home=True, toss=(), **marks):
        """feet: {"R": [(frame, x, z, height, toes)], ..} on the floor as seen from the root on that frame, or
        (frame, (right, up, ahead)) as the torso sees the sole. after: (clip, frame) this one goes on from."""
        self.name, self.length, self.loop, self.travels, self.toss = name, length, loop, list(travel), toss
        self.marks = dict(marks)
        for i, h in enumerate(hits):
            self.marks[f"hit{i + 1}"] = h
        self.hits = hits
        rows = {f: dict(r) for f, r in rows.items()}
        self.feet = {s: list(k) for s, k in feet.items()}
        if after:
            c, at = after
            c.frames()
            first = {k: float(v[at]) for k, v in c.num.items()}
            first["yaw"] -= 360 * round(first["yaw"] / 360)
            for k in ("Ra", "Rb", "La", "Lb"):
                first[k] = c.way[k][at]
            for k in ("lean", "tip"):
                first[k] -= 360 * round(first[k] / 360)
            rows[0] = {**first, **rows.get(0, {})}
            for s in "RL":
                p, toe = c.soles[s][at]
                self.feet[s].insert(0, (0, p[0], p[2], p[1] + 3, toe))
        else:
            rows.setdefault(0, READY)
            for s in "RL":
                if self.feet[s][0][0] != 0:
                    self.feet[s].insert(0, (0, *STAND[s]))
        if home:
            last = rows[max(rows)]
            turns = {k: 360 * round(last[k] / 360) for k in ("yaw", "lean", "tip")}
            rows[length] = {**READY, **{k: READY[k] + v for k, v in turns.items()}}
            for s in "RL":
                if len(self.feet[s][-1]) == 2 or self.feet[s][-1][1:5] != STAND[s]:
                    a = length - (6 if s == "R" else 12)
                    self.feet[s] += [(a - 8, "stay"), (a, *STAND[s])]
        self.rows = rows
        self.num = {}
        keys = sorted(rows)
        for k in BODY + ("Rf", "Lf", "Rg", "Lg"):
            self.num[k] = curve([(f, rows[f][k]) for f in keys if k in rows[f]], length, SPRING if k in ("yaw", "lean", "tip", "y") else 0)
        self.way = {}
        for k in ("Ra", "Rb", "La", "Lb"):
            got = [(f, rows[f][k]) for f in keys if k in rows[f]]
            for (a, u), (b, v) in zip(got, got[1:]):
                off = degrees(np.arccos(np.clip(u @ v, -1, 1)))
                if off > 150:
                    print(f"   {name} {k} f{a}-{b}: {off:.0f} degrees between two rows")
            # a long way round is cut into short ones, so the steel never blinks through the middle
            short = []
            for (a, u), (b, w) in zip(got, got[1:]):
                off = np.arccos(np.clip(u @ w, -1, 1))
                steps = min(b - a, 1 + int(degrees(off) // 40))
                for i in range(steps):
                    t = i / steps
                    t = .5 * t + .5 * ease(t)
                    short.append((a + (b - a) * i / steps, (sin((1 - t) * off) * u + sin(t * off) * w) / sin(off) if off > .01 else u))
            got = short + [got[-1]]
            self.way[k] = K.norm(np.stack([curve([(f, v[i]) for f, v in got], length, SPRING) for i in range(3)], 1))
        self.made = None

    def moved(self, f):
        return sum(d * ease((f - a) / max(1, b - a)) for a, b, d in self.travels)

    def mark(self, k, f):
        self.marks[k] = f
        return self

    def sole(self, s, torsos):
        """Where each sole is on every frame, how far it goes with the body, and the toes."""
        keys, n = self.feet[s], self.length
        fixed = []
        for i, k in enumerate(keys):
            if k[1] == "stay":
                k = (k[0], *fixed[-1][1:])
                if len(k) > 2:
                    k = (k[0], k[1], k[2] + self.moved(k[0]) - self.moved(fixed[-1][0]), *k[3:])
            fixed.append(k)

        def at(k, f):
            if len(k) == 2:
                return np.array(torsos[f].point((k[1][0], k[1][1], -k[1][2]))), 1.0, 0.0
            _, x, z, h, toe = k
            return np.array([x, R.FLOOR + h, z + self.moved(f) - self.moved(k[0])]), 0.0, toe
        out = []
        for f in range(n + 1):
            i = max(j for j, k in enumerate(fixed) if k[0] <= f)
            a, b = fixed[i], fixed[min(i + 1, len(fixed) - 1)]
            p, ride, toe = at(a, f)
            if b is not a:
                q, ride2, toe2 = at(b, f)
                u = ease((f - a[0]) / (b[0] - a[0]))
                both = len(a) > 2 and len(b) > 2
                far = np.linalg.norm(q - p) if both else 0
                toe2 = toe2 + 360 * round((toe - toe2) / 360) if both else (toe2 or toe)
                p, ride, toe = p + (q - p) * u, ride + (ride2 - ride) * u, toe + (toe2 - toe) * u
                p[1] += sin(pi * u) * min(.7, .28 * far)
            out.append((p, ride, toe))
        return out

    def rolled(self, edge, blade, torsos, most=32):
        """The same for the roll of the blade about its own length: the edge comes round over several frames."""
        back = lambda what: np.array([t.back(tuple(w)) for t, w in zip(torsos, what)])
        e, b = back(edge), back(blade)
        e = K.norm(e - b * (e * b).sum(1, keepdims=True))
        carried, roll = [e[0]], [0.0]
        for f in range(1, len(b)):
            v, w = carried[-1], b[f - 1] + b[f]
            # carried along without rolling: two mirrors, across the middle of the two directions
            v = v - 2 * b[f - 1] * (v @ b[f - 1])
            v = v - 2 * w * (v @ w) / max(1e-9, w @ w)
            v = K.norm(v - b[f] * (v @ b[f]))
            carried.append(v)
            angle = degrees(np.arctan2(np.cross(v, e[f]) @ b[f], v @ e[f]))
            roll.append(angle + 360 * round((roll[-1] - angle) / 360))
        still = {0, len(b) - 1, *self.hits}
        for _ in range(400):
            worst = 0
            for f in range(1, len(roll)):
                off = roll[f] - roll[f - 1]
                worst = max(worst, abs(off))
                if abs(off) > most:
                    share = .5 * (abs(off) - most) * (1 if off > 0 else -1)
                    if f - 1 not in still:
                        roll[f - 1] += share
                    if f not in still:
                        roll[f] -= share
            if worst < most + 1:
                break
        out = [v * cos(radians(r)) + np.cross(w, v) * sin(radians(r)) for v, w, r in zip(carried, b, roll)]
        return np.array([t.turn(tuple(v)) for t, v in zip(torsos, out)])

    def spread(self, blade, torsos, most=46):
        """No blade turns faster than this in one frame, as the body sees it: a quick turn is shared with the frames around
        it. The contact frames stay where they are drawn."""
        seen = np.array([t.back(tuple(b)) for t, b in zip(torsos, blade)])
        still = {0, len(seen) - 1, *self.hits}
        for _ in range(400):
            worst = 0
            for f in range(1, len(seen)):
                off = degrees(np.arccos(np.clip(seen[f - 1] @ seen[f], -1, 1)))
                worst = max(worst, off)
                if off > most:
                    share, a, b = .5 * (off - most) / off, seen[f - 1].copy(), seen[f].copy()
                    if off > 170:
                        b = K.norm(b + [0, .2, 0])
                    if f - 1 not in still:
                        seen[f - 1] = K.norm(a + (b - a) * share)
                    if f not in still:
                        seen[f] = K.norm(b + (a - b) * share)
            if worst < most + 1:
                break
        for f, t in enumerate(torsos):
            blade[f] = t.turn(tuple(seen[f]))

    def frames(self):
        if self.made:
            return self.made
        n, v = self.length, self.num
        torsos = []
        for f in range(n + 1):
            t = turned(v["yaw"][f], v["lean"][f], v["tip"][f])
            up = R.mul(R.sub(t.y, (0, 1, 0)), 1 - v["mid"][f])
            t = t.at(R.add((v["x"][f], v["y"][f], v["z"][f]), up))
            # however low he gets, his hips stay off the floor
            deepest = min(t.point((a, -1, b))[1] for a in (-1, 1) for b in (-.5, .5))
            torsos.append(t.at(R.add(t.p, (0, max(0, FLOOR + .05 - deepest), 0))))
        out = [{"Torso": t, "hold": {"RW": "R", "LW": "L"}, "grip": 0.0, "grip_at": 0.8} for t in torsos]
        for f, p in enumerate(out):
            p["Head"] = B.head(torsos[f], dict(ride=0.0, gaze=float(v["gaze"][f]), head=(v["nod"][f], v["look"][f], 0)))
        self.soles = {}
        self.miss = []
        for s in "RL":
            got = self.sole(s, torsos)
            self.soles[s] = [(p, toe) for p, _, toe in got]
            for f, (p, ride, toe) in enumerate(got):
                t = torsos[f]
                # a foot on the floor turns with its toes, one in the air with the body
                flat = R.ry(radians(toe))
                turn = R.from_quat(R.slerp(flat.quat(), t.rot().quat(), ride))
                # a foot the leg cannot reach is dragged along, it does not hang over the floor
                hip = np.array(t.point((.5 if s == "R" else -.5, B.HIP, 0)))
                far = np.linalg.norm(p - hip)
                if far > 2.15 or far < 1.75 and ride < .5:
                    want = 2.15 if far > 2.15 else 1.75
                    down = min(0, p[1] - hip[1])
                    flat_way = (p - hip) * [1, 0, 1]
                    span = np.sqrt(max(0, want ** 2 - min(down ** 2, want ** 2)))
                    p = hip + [0, down, 0] + flat_way * (span / max(1e-6, np.linalg.norm(flat_way)))
                    self.soles[s][f] = (p, toe)
                p = p + [0, .2 * (1 - ride), 0]
                p[1] = max(p[1], FLOOR + .2 + .45 * ride)
                out[f][s + "L"], miss = B.leg(t, s, turn.at(tuple(p)), ride)
                if miss > .3:
                    self.miss.append((s, f, round(miss, 1)))
        for s, side in (("R", 1), ("L", -1)):
            place, blade = np.zeros((n + 1, 3)), np.zeros((n + 1, 3))
            self.bend = getattr(self, "bend", {})
            self.bend[s] = np.zeros(n + 1)
            for f, t in enumerate(torsos):
                arm = np.array(t.turn(tuple(self.way[s + "a"][f])))
                steel = np.array(t.turn(tuple(self.way[s + "b"][f])))
                joint = np.array(t.point((1.5 * side, B.SHOULDER, 0)))
                place[f] = joint + arm * np.clip(v[s + "f"][f], B.REACH + B.SLIDE[0], B.REACH + B.SLIDE[1])
                off = degrees(np.arccos(np.clip(arm @ steel, -1, 1)))
                self.bend[s][f] = off
                held = v[s + "g"][f]
                goal = min(WRIST, off) if held < .02 else min(BACK[1], max(BACK[0], off)) if held > .98 else off
                if goal != off:
                    flat = K.norm(steel - arm * (steel @ arm))
                    steel = arm * cos(radians(goal)) + flat * sin(radians(goal))
                # the fist and the point stay over the floor
                place[f, 1] = max(place[f, 1], FLOOR + .35)
                low = (FLOOR - place[f, 1]) / TIP
                if steel[1] < low:
                    flat = K.norm(steel * [1, 0, 1])
                    steel = flat * np.sqrt(1 - low ** 2) + [0, low, 0]
                blade[f] = steel
            self.spread(blade, torsos)
            edge = K.Cut.edges(self, place, blade)
            edge = self.rolled(np.array(edge), blade, torsos)
            before = None
            for f, p in enumerate(out):
                z, y = -blade[f], edge[f] * side
                held = CF(tuple(place[f]), tuple(np.cross(y, z)), tuple(y), tuple(z))
                block, held, _ = B.arm(torsos[f], s, held, before, radians(26))
                before = torsos[f].inv() * block
                p[s + "A"], p[s + "W"] = block, held
        # a flip in the fist, or thrown up and caught by the same hand: whole turns about the handle's middle
        for s, a, b, turns, high in self.toss:
            key = s + "W"
            go, back = out[a][key], out[b][key]
            for f in range(a + 1, b):
                u = (f - a) / (b - a)
                turn = R.rx(2 * pi * turns * u)
                if high:
                    at = R.add(R.add(R.mul(go.p, 1 - u), R.mul(back.p, u)), (0, 4 * high * u * (1 - u), 0))
                    out[f][key] = R.from_quat(R.slerp(go.quat(), back.quat(), u), at) * turn
                    out[f]["hold"][key] = "N"
                else:
                    out[f][key] = out[f][key] * R.rx(2 * pi * turns * ease(u))
        self.made = out
        return out


# ---------------------------------------------------------------- how he stands
# nearly upright, the weight on the right leg, the left shoulder forward: the right dagger low by the thigh, the left one
# loosely in front, its point up and out to the left where it is seen from behind (film 11.15 and 15.0)
READY = P(-24, 9, -5, -.3, (Y(-112, -62), Y(-80, 0), 1.45), (Y(82, -36), Y(74, 50), 1.5), x=.16, z=.05, look=6)
STAND = {"R": (.8, .6, 0, -46), "L": (-.9, -.8, 0, 14)}



def idle():
    """Hardly moving: the weight sinks into the right leg and comes back, the breath lifts the chest, the left dagger tips over once
    as if he were bored."""
    n, rows = 120, {}
    for f in range(0, n + 1, 5):
        a = 2 * pi * f / n
        b, late, s = sin(2 * a), sin(2 * a - .9), sin(a)
        rows[f] = P(-24 + 4 * s, 9 + 1.6 * b, -5 - 2.5 * s, -.32 + .05 * b,
                    (Y(-112 + 5 * sin(a - .7), -62 + 3 * late), Y(-80 + 12 * sin(a - 1.2), -10 * late), 1.45),
                    (Y(82 - 5 * sin(a - .5), -36 - 5 * late), Y(74 + 16 * sin(a - 1), 50 + 18 * sin(a - .6)), 1.5), x=.16 + .1 * s, z=.05, look=6 - 4 * s)
    return Dance("idle", n, rows, {"R": [(0, *STAND["R"])], "L": [(0, *STAND["L"])]}, loop=True, home=False)


def walk():
    """A prowl: the legs as they were; over them a quiet body with the left shoulder ahead, the right dagger low by the thigh, the left
    one in front, and only a little swing."""
    import night_dual_blades as OLD
    old, n, rows = OLD.walk(), 34, {}
    for f in range(0, n + 1):
        a = 2 * pi * f / n
        ahead, dip = cos(a), cos(2 * a - 1.2)
        h = old.sample(f)["hips"]
        rows[f] = P(h[4] * .8 - 12, 15 + 1.5 * dip, -2 * ahead, h[1] + .12,
                    (Y(-120 + 16 * ahead, -62 - 3 * dip), Y(-92 + 8 * ahead, -2 - 8 * dip), 1.45),
                    (Y(78 + 12 * ahead, -36 - 4 * dip), Y(76 + 8 * ahead, 44 - 12 * dip), 1.5), z=h[2] + .05, x=h[0], look=3)
    c = Dance("walk", n, rows, {"R": [(0, *STAND["R"])], "L": [(0, *STAND["L"])]}, loop=True, home=False)
    fr, legs = c.frames(), old.frames()
    for p, q in zip(fr, legs):
        for s, side in (("RL", 1), ("LL", -1)):
            # the same sole as before, from the new hip
            sole = q[s].point((0, -1, 0))
            p[s], _ = B.leg(p["Torso"], s[0], q[s].rot().at(sole), 1.0)
    c.marks = dict(old.marks)
    return c


# ---------------------------------------------------------------- the five hits
def m1_1():
    """Coiled low to his right, then out of it: the left dagger rips up backhand through the target and on to high left, one
    line from the right foot to the left fist."""
    coil = P(-86, 46, -16, -1.25, (Y(-128, -22), Y(160, 14), 1.6), (Y(-30, -44), Y(-112, -2), 1.5), z=.1)
    return Dance("m1_1", 46, {
        4: coil, 6: {**coil, "y": -1.34, "yaw": -90},
        8: P(-40, 34, -6, -1.05, (Y(-110, -30), Y(-170, 0), 1.7), (W(-36, -22), W(-112, -12), 1.9), z=-.25),
        10: P(8, 22, 8, -.8, (Y(-105, -36), Y(-165, 0), 1.7), (W(14, 12), W(-50, 18), 2.0), z=-.5),
        12: P(40, 18, 20, -.85, (Y(-130, -50), Y(-162, 4), 1.75), (W(64, 40), W(24, 78), 2.0), z=-.5),
        15: P(54, 20, 26, -1.05, (Y(-146, -56), Y(-158, 2), 1.7), (W(90, 44), W(140, 76), 2.0), z=-.45),
        25: P(56, 22, 25, -1.12, (Y(-148, -58), Y(-160, 0), 1.65), (W(94, 38), W(146, 70), 1.95), z=-.4)},
        {"R": [(4, *STAND["R"]), (11, 1.85, .75, 0, -60)], "L": [(4, *STAND["L"]), (10, -1.45, -1.5, 0, 30)]},
        hits=(10,), travel=[(5, 12, 1.8)], trail_on=7, trail_off=15, cancel=18, recover=26)


def through(row, at):
    """The same row with both blades pointing through one place (right, up, ahead of the root)."""
    t = turned(row["yaw"], row["lean"], row["tip"])
    up = R.mul(R.sub(t.y, (0, 1, 0)), 1 - row["mid"])
    t = t.at(R.add((row["x"], row["y"], row["z"]), up))
    row = dict(row)
    for s, side in (("R", 1), ("L", -1)):
        fist = np.array(t.point((1.5 * side, B.SHOULDER, 0))) + np.array(t.turn(tuple(row[s + "a"]))) * row[s + "f"]
        row[s + "b"] = np.array(t.back(tuple(K.norm(np.array([at[0], at[1], -at[2]]) - fist))))
        row[s + "g"] = float(row[s + "a"] @ row[s + "b"] < cos(radians(80)))
    return row


def arms(az, el):
    """Both fists the same way in front of him, drawn in over each other's side."""
    return (W(az, el), W(90, 0), 2.0), (W(-az, el), W(-90, 0), 2.0)


def meet(row, up, ahead):
    """Both blades through one point in front of his middle."""
    return through(row, (0, up, ahead))


def m1_2():
    """He drops away to his left under his own arms, and both blades come in from outside and cross at the target's chest, past his
    right shoulder. Then turned away: the left arm wrapped across his chest, the right one trailing low behind."""
    point, later = (1.1, .2, 4.4), (1.1, .05, 4.3)
    low, high = (W(10, -2), W(40, 20), 2.0), (W(-27, 24), W(-80, 10), 2.0)
    return Dance("m1_2", 46, {
        4: P(8, 36, 10, -1.3, (Y(-104, -14), Y(-164, -6), 1.9), (Y(96, 30), Y(140, 60), 1.9), z=.1, x=-.1),
        6: P(6, 37, 8, -1.2, (W(-50, -24), W(-104, -6), 1.95), (W(30, 48), W(84, 62), 1.95), z=-.4),
        8: through(P(0, 36, 4, -1.1, low, high, z=-.75, x=.2), point),
        9: through(P(-3, 37, 4, -1.12, (W(14, 2), W(40, 20), 2.0), (W(-30, 20), W(-80, 10), 2.0), z=-.78, x=.2), later),
        11: P(-26, 34, 0, -1.1, (W(-34, -16), W(-20, 20), 1.95), (W(-50, 16), W(-84, 50), 1.8), z=-.7, x=.05),
        12: P(-38, 31, -3, -1.12, (W(-96, -32), W(-90, 0), 1.95), (W(-62, 12), W(-84, 62), 1.65), z=-.65, x=-.1),
        14: P(-50, 28, -6, -1.15, (Y(-160, -26), Y(-200, 4), 1.95), (Y(-24, 8), Y(-30, 72), 1.5), z=-.55, x=-.3),
        26: P(-54, 31, -7, -1.22, (Y(-164, -28), Y(-204, 2), 1.9), (Y(-26, 4), Y(-34, 66), 1.45), z=-.5, x=-.3)},
        {"R": [(1, "stay"), (7, 1.0, -1.4, 0, -14)], "L": [(4, "stay"), (11, -1.5, .95, 0, 50)]},
        after=(m1_1(), 17), hits=(8,), travel=[(2, 9, 1.9)], trail_on=4, trail_off=15, cancel=20, recover=28)


def m1_3():
    """A dip with one hand near the floor, off the ground, and once round on a slanted axis with the legs flying: two
    slanted rings, the right dagger comes through last, one leg still in the air."""
    def fly(yaw, lean, tip, y, **more):
        return P(yaw, lean, tip, y, (T(-88, 10), T(-148, 10), 2.0), (T(88, -8), T(148, -8), 2.0), z=-.5, mid=1, gaze=0, **more)
    return Dance("m1_3", 62, {
        4: P(-58, 52, 12, -1.45, (Y(-96, 40), Y(-165, 40), 1.9), (Y(24, -50), Y(100, -14), 1.75), z=-.1),
        6: P(-50, 44, 16, -1.3, (Y(-100, 42), Y(-168, 36), 1.95), (Y(44, -38), Y(114, -8), 1.85), z=-.2),
        9: fly(60, 46, 42, .45), 12: fly(175, 52, 48, .95), 14: fly(258, 46, 42, .85),
        17: P(385, 30, 24, .0, (W(12, 4), W(-44, 22), 2.0), (Y(104, 22), Y(162, 26), 1.95), z=-.6, mid=.6, gaze=.5),
        19: P(408, 40, 20, -1.1, (W(44, -24), W(-14, -30), 1.95), (Y(114, 34), Y(172, 30), 1.95), z=-.6),
        21: P(416, 50, 20, -1.45, (W(82, -26), W(28, -8), 1.95), (Y(118, 42), Y(178, 34), 1.95), z=-.55),
        34: P(412, 47, 18, -1.35, (W(80, -28), W(26, -8), 1.9), (Y(118, 38), Y(178, 32), 1.9), z=-.5)},
        {"R": [(5, "stay"), (9, (.9, -2.5, -1.0)), (14, (1.3, -2.5, -1.1)), (17, (2.1, -2.1, .2)), (21, 1.8, .7, 0, -45)],
         "L": [(6, "stay"), (10, (-.95, -2.9, -.2)), (14, (-.9, -2.5, .7)), (18, -1.0, -1.35, 0, 24)]},
        after=(m1_2(), 19), hits=(17,), travel=[(5, 18, 2.2)], trail_on=7, trail_off=21, cancel=26, recover=36)


def m1_4():
    """Up out of the landing with a leg flying, the right dagger chops down across; he goes on round, low, and the left
    one comes out of the turn and crosses that cut. Down on one hand like a cat."""
    return Dance("m1_4", 66, {
        4: P(-14, 10, -10, -.6, (Y(-86, 40), Y(-144, 44), 1.9), (Y(96, 12), Y(154, 24), 1.9), z=-.2),
        7: P(-48, -10, -16, .25, (Y(-62, 62), Y(178, 52), 2.0), (Y(84, 24), Y(140, 50), 1.9), z=-.2),
        9: P(-22, 12, -4, -.1, (W(-32, 48), W(-104, 52), 2.0), (Y(100, 20), Y(160, 22), 1.95), z=-.4),
        11: P(26, 40, 12, -.85, (W(10, 6), W(-34, 42), 2.0), (Y(108, 14), Y(110, 72), 1.95), z=-.65),
        13: P(104, 46, 16, -1.25, (Y(-34, -34), Y(-94, -20), 1.95), (Y(96, 4), Y(44, 22), 2.0), z=-.5),
        16: P(244, 44, 6, -1.35, (Y(-64, -30), Y(-128, -8), 1.9), (Y(84, 2), Y(26, 6), 2.0), z=-.4),
        19: P(352, 42, -8, -1.25, (Y(-106, 0), Y(-166, 4), 1.9), (W(0, 2), W(-50, 36), 2.0), z=-.7),
        21: P(400, 50, 4, -1.45, (Y(-84, 10), Y(-130, 40), 1.6), (W(64, -34), W(60, 26), 1.95), z=-.7),
        24: P(414, 54, 16, -1.5, (Y(-34, 0), Y(-84, 46), 1.15), (W(84, -46), W(144, -14), 1.9), z=-.65),
        42: P(410, 51, 15, -1.44, (Y(-36, -4), Y(-86, 42), 1.15), (W(82, -44), W(142, -12), 1.85), z=-.6)},
        {"R": [(3, "stay"), (8, (1.3, -2.0, 1.4)), (12, 1.3, -1.35, 0, -10), (14, "stay"), (20, 1.9, .8, 0, -50)],
         "L": [(9, "stay"), (17, -1.1, -1.5, 0, 24)]},
        after=(m1_3(), 25), hits=(11, 19), travel=[(3, 11, 1.6), (13, 20, 1.6)], trail_on=8, trail_off=23, cancel=32, recover=44)


def m1_5():
    """Over the top: a somersault out of the crouch, laid out flat with the arms open like wings, both daggers fall into one
    cross on the target and tear it open. A long low lunge, and one clean flip of the right dagger."""
    def tuck(lean, y):
        return P(0, lean, 0, y, (T(-46, -24), T(-120, -10), 1.4), (T(46, -24), T(120, -10), 1.4), z=-.2, mid=1, gaze=0)
    return Dance("m1_5", 68, {
        4: P(30, 62, 6, -1.6, (Y(-120, 10), Y(-178, 12), 1.8), (Y(116, 0), Y(176, 6), 1.8), z=.1),
        7: P(0, 74, 0, -.5, (T(-60, 40), T(-120, 40), 1.9), (T(60, 40), T(120, 40), 1.9), z=-.1, mid=.5, gaze=0),
        9: tuck(150, .9), 12: tuck(275, 1.5),
        15: P(-6, 398, -4, 1.5, (T(-92, 20), T(-146, 12), 2.0), (T(92, 20), T(146, 12), 2.0), z=-.2, mid=1, gaze=.5),
        20: P(-16, 420, -8, 1.0, (T(-100, 28), T(-154, 18), 2.0), (T(100, 28), T(154, 18), 2.0), z=-.3, mid=.6),
        22: P(-6, 418, -4, .15, (W(-44, 58), W(-64, 4), 2.0), (W(44, 58), W(64, 4), 2.0), z=-.5),
        23: P(0, 414, 0, -.6, (W(-16, 52), W(60, 66), 2.0), (W(16, 52), W(-60, 66), 2.0), z=-.7),
        24: meet(P(0, 411, 0, -1.15, *arms(17, 45), z=-.85), 1.3, 3.6),
        26: meet(P(0, 413, 0, -1.3, *arms(28, 36), z=-.9), .55, 3.6),
        28: P(6, 415, 4, -1.35, (W(-18, 26), W(-20, 86), 2.0), (W(36, 6), W(40, 68), 2.0), z=-.9),
        31: P(16, 416, 10, -1.42, (W(-40, 38), W(-98, 50), 2.0), (W(96, 8), W(152, 12), 2.0), z=-.9),
        34: P(20, 418, 12, -1.48, (W(-44, 42), W(-104, 54), 2.0), (W(106, 12), W(162, 14), 2.0), z=-.9),
        46: P(20, 416, 11, -1.4, (W(-46, 38), W(-106, 52), 1.95), (W(108, 8), W(164, 12), 1.95), z=-.85),
        56: P(-14, 378, 0, -.9, (Y(-70, -10), Y(-130, 24), 1.7), (Y(60, -30), Y(118, 8), 1.6), z=-.1)},
        {"R": [(5, "stay"), (9, (.55, -1.5, .9)), (15, (.8, -2.3, .9)), (20, (1.0, -1.9, 1.5)), (24, 1.25, -1.7, 0, -16)],
         "L": [(6, "stay"), (10, (-.55, -1.5, .9)), (15, (-.8, -2.9, -.4)), (20, (-1.2, -2.9, -.5)), (25, -1.6, 1.25, 0, 40)]},
        after=(m1_4(), 31), hits=(24,), travel=[(6, 24, 3.8)], toss=[("R", 50, 62, 1, 0)], trail_on=20, trail_off=31, cancel=42, recover=46)


COMBO = {"m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
CANCELS = (17, 19, 25, 31, 42)


# ---------------------------------------------------------------- the air
def spread(yaw, lean, tip, y, up=10, back=58, **more):
    """Both arms straight out to the sides as the torso sees it, one a little high and one a little low."""
    return P(yaw, lean, tip, y, (T(-88, up), T(-88 - back, up), 2.0), (T(88, -up), T(88 + back, -up), 2.0), **{"mid": 1, "gaze": 0, "z": -.3, **more})


TUCK = ((.6, -1.5, .9), (-.6, -1.5, .9))


def air1():
    """A corkscrew: once round on a slanted axis with the arms wide, laid out flat, and both daggers meet in a cross."""
    return Dance("air1", 38, {
        3: P(-64, 34, -10, -.35, (Y(-110, 20), Y(-172, 20), 1.9), (Y(-10, -30), Y(-84, -4), 1.7), mid=.5),
        6: spread(10, 40, 30, .1), 9: spread(130, 48, 44, .4), 12: spread(262, 44, 36, .45),
        14: P(345, 34, 18, .35, (W(-18, 8), W(-76, 14), 2.0), (Y(100, 6), Y(160, 8), 2.0), z=-.4, mid=1, gaze=.3),
        16: P(392, 30, 8, .3, (W(52, -10), W(-8, -6), 1.95), (Y(104, 20), Y(162, 20), 2.0), z=-.4, mid=1, gaze=.5),
        19: P(364, 34, 0, .5, (W(-62, 50), W(-86, 0), 2.0), (W(62, 50), W(86, 0), 2.0), z=-.3, mid=1),
        21: P(360, 46, 0, .2, (W(-12, 40), W(60, 50), 2.0), (W(12, 40), W(-60, 50), 2.0), z=-.5, mid=1),
        22: meet(P(360, 50, 0, .0, *arms(21, 14), z=-.6, mid=1), 1.6, 3.35),
        24: meet(P(360, 50, 0, -.1, *arms(30, 4), z=-.6, mid=1), .85, 3.3),
        26: P(346, 40, -3, -.3, (W(-40, -24), W(-20, 20), 1.95), (W(-6, 0), W(-50, 30), 1.95), z=-.45, mid=.7),
        28: P(326, 26, -6, -.5, (Y(-140, -42), Y(-104, 10), 1.8), (Y(-26, -40), Y(-84, -4), 1.8), z=-.3, mid=.4),
        32: P(318, 30, -8, -.95, (Y(-146, -46), Y(-108, 4), 1.75), (Y(-30, -46), Y(-88, -8), 1.75), z=-.15)},
        {"R": [(5, (.8, -2.5, -.9)), (10, (1.0, -2.5, -1.0)), (14, (1.1, -2.2, .6)), (19, (.8, -2.0, 1.2)), (23, (.9, -2.4, -.9)), (31, 1.4, .8, 0, -50)],
         "L": [(5, (-.6, -1.6, .8)), (10, (-.9, -2.7, -.4)), (14, (-.9, -2.7, -.7)), (19, (-.9, -2.7, -.9)), (23, (-.9, -2.5, .9)), (31, -1.1, -1.1, 0, 20)]},
        hits=(14, 22), trail_on=7, trail_off=26, cancel=24, recover=31)


def air2():
    """Straight up with one arm high, over in a tight ball, hanging laid out over the target with the arms back like wings,
    and down behind both daggers. He lands on one hand like a cat, the other arm flung up behind him."""
    def ball(lean, y):
        return P(0, lean, 0, y, (T(-46, -24), fold(128, "B", -120, 30), 1.4), (T(46, -24), fold(128, "B", 120, 30), 1.4), mid=1, gaze=0)
    return Dance("air2", 54, {
        2: P(4, 20, 3, .1, (W(-50, -50), W(-60, 0), 1.9), (W(10, 30), fold(95, "W", 90, 20), 1.9), mid=1, gaze=.5),
        4: P(10, -14, 6, .7, (Y(-110, -40), Y(-168, -10), 1.8), (Y(30, 74), fold(128, "Y", 110, -20), 2.0), mid=1, gaze=.5),
        6: P(6, -4, 4, 1.3, (Y(-104, -10), fold(110, "Y", -150, -60), 1.8), (Y(40, 76), fold(128, "Y", 110, -20), 2.0), mid=1, gaze=.3),
        9: ball(120, 1.8), 12: ball(265, 1.95),
        15: P(-4, 412, 0, 1.75, (T(-100, 26), fold(112, "W", 0, -85), 2.0), (T(100, 26), fold(112, "W", 0, -85), 2.0), mid=1, gaze=.5),
        19: P(-10, 428, -4, 1.1, (T(-106, 36), fold(112, "W", 0, -85), 2.0), (T(106, 36), fold(112, "W", 0, -85), 2.0), mid=1, gaze=.5, z=-.1),
        22: P(-2, 424, 0, -.1, (W(-4, 66), fold(104, "W", 0, -60), 2.0), (W(4, 66), fold(104, "W", 0, -60), 2.0), mid=.6, z=-.3),
        24: meet(P(2, 420, 0, -1.25, *arms(23, 49), z=-.5), -1, 3),
        26: P(10, 422, 6, -1.5, (W(-44, 26), fold(106, "W", -90, -60), 2.0), (W(50, 6), fold(104, "W", 90, -40), 1.95), z=-.6),
        29: P(34, 424, 16, -1.62, (Y(-120, 42), fold(112, "W", 0, -80), 2.0), (W(66, -36), fold(104, "W", 0, -10), 1.9), z=-.6),
        40: P(32, 421, 15, -1.52, (Y(-118, 38), fold(112, "W", 0, -80), 1.95), (W(64, -34), fold(104, "W", 0, -8), 1.85), z=-.5)},
        {"R": [(4, (.6, -2.9, -.5)), (9, TUCK[0]), (12, TUCK[0]), (16, (.8, -2.0, -1.0)), (20, (.9, -2.1, -.9)), (24, 1.6, -.9, 0, -40), (28, 1.95, .55, 0, -50)],
         "L": [(4, (-.7, -1.7, 1.1)), (9, TUCK[1]), (12, TUCK[1]), (16, (-.8, -2.4, -.6)), (20, (-.9, -1.9, 1.0)), (24, -1.2, -1.5, 0, 24)]},
        after=(air1(), 24), hits=(24,), trail_on=9, trail_off=28, land=24, cancel=34, recover=42)


AIRS = {"air1": air1, "air2": air2}


# ---------------------------------------------------------------- the abilities
def q():
    """Passing Star: sunk low with the daggers wrapped round his hip, gone as one flat line, a low slide past them with his back to it.
    Still. Then the arms cross and tear apart, and what he passed comes open."""
    return Dance("q", 74, {
        2: P(-50, 26, -8, -.8, (Y(-40, -50), Y(-30, 0), 1.45), (Y(40, -36), Y(20, 10), 1.5), z=.1),
        5: P(-78, 50, -12, -1.35, (Y(46, 4), fold(130, "Y", -20, -60), 1.4), (Y(-16, -36), Y(-92, -4), 1.6), z=.15),
        9: P(-86, 56, -14, -1.5, (Y(50, 8), fold(130, "Y", -20, -60), 1.4), (Y(-20, -38), Y(-96, -6), 1.6), z=.25),
        10: P(-60, 66, -8, -1.15, (Y(20, 6), fold(118, "Y", -30, -60), 1.7), (Y(14, -26), Y(-14, 52), 1.8), z=0),
        12: P(-10, 78, 0, -.75, (T(-56, 12), fold(100, "B", 0, -50), 1.95), (T(100, 10), T(156, 4), 2.0), z=-.5, gaze=.9),
        17: P(0, 82, 0, -.7, (T(-94, 6), fold(92, "B", 0, -20), 2.0), (T(94, 6), T(148, 2), 2.0), z=-.6, gaze=.9),
        19: P(40, 62, 8, -1.1, (Y(-90, 10), fold(110, "Y", 0, -50), 1.9), (Y(56, -8), Y(112, 2), 2.0), z=-.5),
        21: P(62, 52, 10, -1.35, (Y(-24, 8), fold(120, "Y", -60, -60), 1.75), (Y(28, -24), Y(84, -2), 2.0), z=-.4, look=12),
        23: P(78, 44, 12, -1.5, (Y(44, 14), fold(130, "Y", -50, -50), 1.45), (Y(6, -34), Y(60, -8), 1.95), z=-.3, look=20),
        35: P(74, 41, 11, -1.44, (Y(46, 10), fold(130, "Y", -50, -50), 1.4), (Y(8, -34), Y(62, -8), 1.9), z=-.25, look=16),
        39: P(44, 30, 4, -1.2, (Y(48, 12), Y(-16, 46), 1.8), (Y(-48, 24), Y(16, 56), 1.8), z=-.2),
        41: P(36, 20, 2, -.9, (Y(52, 16), Y(-16, 46), 1.9), (Y(-52, 28), Y(16, 56), 1.9), z=-.2),
        43: P(16, 2, -2, -.5, (Y(-30, 20), Y(-84, 40), 2.0), (Y(30, 20), Y(84, 40), 2.0), z=-.2),
        46: P(-4, -12, -4, -.45, (Y(-98, 14), Y(-80, 68), 2.0), (Y(98, 26), Y(154, 36), 2.0), z=-.1, nod=-8),
        52: P(-16, 0, -6, -.32, (Y(-108, -58), Y(-88, 6), 1.6), (Y(86, -52), Y(120, 8), 1.5), z=-.05, nod=-4),
        58: P(-26, 6, -6, -.3, (Y(-114, -68), Y(-90, 0), 1.45), (Y(40, -48), Y(92, 8), 1.35), nod=-2)},
        {"R": [(4, 1.3, .9, 0, -60), (9, 1.3, .9, 0, -60), (12, (.7, -2.7, -.5)), (17, (.7, -2.8, -.3)), (22, 1.7, .95, 0, 40), (36, "stay"), (41, 1.25, .9, 0, -30)],
         "L": [(4, -1.1, -1.0, 0, -20), (10, "stay"), (13, (-.7, -2.8, .1)), (17, (-.7, -2.8, .3)), (22, -1.35, -1.1, 0, 60), (37, "stay"), (42, -1.15, -.7, 0, 20)]},
        hits=(17, 43), trail_on=11, trail_off=47, windup=5, gone=11, step=13, recover=56)


def e():
    """Flying Edges: once round low with both daggers out flat, a backflip out of it, and a cross thrown down the lane."""
    def ball(lean, y):
        return P(360, lean, 0, y, (T(-60, 10), T(-120, 10), 1.6), (T(60, 10), T(120, 10), 1.6), mid=1, gaze=0, z=.2)
    return Dance("e", 72, {
        5: P(-74, 44, -10, -1.3, (Y(-108, 8), Y(-168, 10), 1.9), (Y(-14, -28), Y(-84, 0), 1.7), z=.1),
        7: P(-80, 46, -10, -1.35, (Y(-110, 10), Y(-170, 10), 1.95), (Y(10, -16), Y(-56, 4), 1.8), z=.1),
        10: P(70, 38, 6, -1.3, (Y(-90, 0), Y(-146, 4), 2.0), (Y(88, 4), Y(32, 8), 2.0)),
        13: P(255, 36, 6, -1.2, (Y(-90, 6), Y(-146, 10), 2.0), (Y(90, 2), Y(34, 6), 2.0), z=-.1),
        16: P(384, 36, 4, -1.25, (W(-40, 4), W(-96, 8), 2.0), (Y(98, 8), Y(44, 18), 2.0), z=-.3),
        19: P(410, 44, 8, -1.45, (W(30, -14), W(-28, -10), 2.0), (Y(112, 24), Y(112, 84), 2.0), z=-.3),
        22: P(376, 4, 0, -.7, (Y(-60, 62), Y(-150, 40), 2.0), (Y(60, 62), Y(150, 40), 2.0), z=.1, gaze=.3),
        25: ball(-120, 1.2), 28: ball(-240, 1.5),
        31: P(360, -326, 0, 1.2, (T(-88, 40), T(-136, 24), 2.0), (T(88, 40), T(136, 24), 2.0), mid=1, gaze=.5, z=.1),
        33: P(360, -316, 0, .7, (W(-46, 58), W(-64, 4), 2.0), (W(46, 58), W(64, 4), 2.0), mid=.7, z=-.1),
        35: P(360, -310, 0, -.55, (W(-12, 40), W(60, 50), 2.0), (W(12, 40), W(-60, 50), 2.0), z=-.5),
        36: meet(P(360, -309, 0, -1.1, *arms(13, 26), z=-.7), .8, 4.1),
        38: meet(P(360, -307, 0, -1.3, *arms(24, 18), z=-.75), .1, 4.0),
        40: P(368, -312, -4, -1.3, (W(14, 4), W(20, 60), 1.95), (W(40, 20), W(50, 82), 2.0), z=-.75),
        43: P(392, -318, -12, -1.35, (Y(0, -34), Y(-82, 4), 1.9), (Y(140, 24), Y(120, 82), 1.95), z=-.65),
        54: P(394, -321, -11, -1.26, (Y(2, -36), Y(-80, 2), 1.85), (Y(142, 20), Y(122, 78), 1.9), z=-.6)},
        {"R": [(6, 1.25, .8, 0, -60), (11, (1.0, -1.9, .3)), (14, (1.2, -2.0, .2)), (18, 1.55, .8, 0, -50), (21, "stay"), (25, TUCK[0]), (29, (.8, -2.3, .9)), (33, (1.0, -2.0, 1.2)), (36, 1.2, -1.6, 0, -14)],
         "L": [(6, -1.0, -1.0, 0, -10), (17, -1.1, -1.4, 0, 20), (22, "stay"), (26, TUCK[1]), (30, (-.8, -2.8, -.2)), (34, (-1.0, -2.6, -.8)), (37, -1.5, 1.15, 0, 40)]},
        hits=(13, 36), trail_on=8, trail_off=40, leap=23, land=36, recover=55)


def r():
    """Ring of Steel: wound up tight, a low sweep round on one hand's height, rising without a break into a slanted wheel in the air,
    and dead still in a wide split."""
    return Dance("r", 72, {
        5: P(-70, 44, -8, -1.3, (Y(-122, 4), Y(178, 8), 1.8), (Y(-34, 6), fold(130, "Y", 40, -60), 1.55), z=.1),
        9: P(-96, 52, -12, -1.5, (Y(-126, 10), Y(174, 12), 1.8), (Y(-30, 6), Y(-60, 40), 1.7), z=.1),
        7: {**P(-84, 48, -10, -1.42, (Y(-125, 8), Y(176, 11), 1.8), (Y(-36, 8), fold(130, "Y", 40, -60), 1.55), z=.1)},
        12: P(30, 40, 4, -1.5, (Y(-90, -14), Y(-146, -8), 2.0), (Y(90, -10), Y(34, -4), 2.0)),
        16: P(215, 36, 10, -1.45, (Y(-90, -10), Y(-146, -4), 2.0), (Y(90, -6), Y(34, 0), 2.0)),
        19: P(345, 30, 20, -.9, (Y(-90, 4), Y(-146, 8), 2.0), (Y(90, 0), Y(34, 4), 2.0), gaze=.2, mid=.3),
        22: P(480, 38, 34, .0, (T(-88, 8), T(-144, 8), 2.0), (T(88, -6), T(36, -6), 2.0), mid=.8, gaze=0),
        26: P(640, 44, 40, .9, (T(-88, 10), T(-144, 8), 2.0), (T(88, -6), T(36, -6), 2.0), mid=1, gaze=0),
        30: P(790, 36, 26, .5, (T(-88, 10), T(-144, 10), 2.0), (T(88, -4), T(40, 20), 2.0), mid=1, gaze=0),
        34: P(742, 24, 8, -1.1, (Y(-40, 6), Y(-30, 64), 1.8), (Y(40, 4), Y(30, 66), 1.8)),
        38: meet(P(722, 10, 2, -.75, (Y(26, 24), Y(90, 0), 1.6), (Y(-26, 20), Y(-90, 0), 1.6), nod=8), 1.3, 1.75),
        50: meet(P(720, 8, 2, -.68, (Y(26, 22), Y(90, 0), 1.6), (Y(-26, 18), Y(-90, 0), 1.6), nod=6), 1.35, 1.7)},
        {"R": [(6, 1.3, .9, 0, -60), (10, "stay"), (13, (1.9, -1.5, .4)), (18, (2.0, -1.7, .4)), (23, (1.2, -2.5, -.9)), (29, (1.3, -2.5, -.8)), (34, 1.25, .35, 0, -40)],
         "L": [(5, -1.0, -1.0, 0, 0), (11, -.9, -.9, 0, 60), (18, (-.9, -2.4, .3)), (23, (-1.0, -2.6, .6)), (29, (-1.2, -2.5, .8)), (34, -1.1, -.7, 0, 20)]},
        hits=(22,), trail_on=11, trail_off=38, windup=8, recover=54)


def c():
    """Starburst: five cuts, left and right in turn, every one through the same point, the hips going round each time and the feet with
    them. Folded small, both daggers ripped up and apart, and a backward somersault laid out over it."""
    up = lambda s: (Y(112 * s, 44), Y(170 * s, 30), 1.95)
    low = lambda s: (Y(112 * s, -24), Y(170 * s, 2), 1.9)
    return Dance("c", 88, {
        4: P(-62, 34, -8, -1.1, up(-1), (Y(-10, 20), Y(-80, 34), 1.8)),
        7: P(6, 30, 4, -1.0, low(-1), (W(0, 8), W(-54, 24), 2.0), z=-.3),
        9: P(50, 30, 12, -1.15, (Y(-96, 30), Y(-156, 34), 1.95), (W(72, -24), W(16, -6), 2.0), z=-.4),
        13: P(-6, 36, 0, -1.0, (W(0, 8), W(54, 28), 2.0), (Y(108, -10), Y(166, 8), 1.95), z=-.45),
        15: P(-50, 38, -12, -1.3, (W(-70, -26), W(-16, -4), 2.0), (Y(40, 30), Y(106, 44), 1.9), z=-.45),
        19: P(6, 24, 4, -.7, (Y(-104, 10), Y(-162, 20), 1.95), (W(0, 10), W(50, -20), 2.0), z=-.5),
        21: P(48, 14, 14, -.5, (Y(-70, -30), Y(-130, -6), 1.9), (W(70, 46), W(120, 20), 2.0), z=-.5),
        25: P(-6, 34, 0, -1.0, (W(0, 6), W(-50, -26), 2.0), (Y(106, 30), Y(164, 30), 1.95), z=-.55),
        27: P(-52, 22, -14, -.8, (W(-72, 44), W(-124, 18), 2.0), (Y(20, -20), Y(-44, 6), 1.85), z=-.55),
        31: P(4, 40, 4, -1.3, (Y(-108, 36), Y(-166, 34), 2.0), (W(0, 0), W(-54, 18), 2.0), z=-.6),
        33: P(54, 42, 16, -1.45, (Y(-112, 40), Y(-170, 34), 2.0), (W(76, -26), W(20, -8), 2.0), z=-.6),
        38: P(0, 58, 0, -1.65, (Y(30, -34), Y(-36, -8), 1.8), (Y(-30, -30), Y(36, -4), 1.8), z=-.4),
        41: P(0, 60, 0, -1.72, (Y(34, -36), Y(-32, -8), 1.8), (Y(-34, -32), Y(32, -4), 1.8), z=-.4),
        45: P(0, 10, 0, -.1, (W(-14, 34), W(-62, 62), 2.0), (W(14, 34), W(62, 62), 2.0), z=-.4, gaze=.6),
        48: P(0, -34, 0, 1.5, (Y(-76, 56), Y(-140, 40), 2.0), (Y(76, 56), Y(140, 40), 2.0), z=-.2, mid=.7, gaze=.2),
        52: P(0, -130, 0, 2.3, (T(-88, 24), T(-140, 10), 2.0), (T(88, 24), T(140, 10), 2.0), mid=1, gaze=0),
        57: P(0, -245, 0, 2.3, (T(-88, 20), T(-140, 10), 2.0), (T(88, 20), T(140, 10), 2.0), mid=1, gaze=0),
        62: P(0, -338, 0, 1.2, (T(-90, 30), T(-144, 16), 2.0), (T(90, 30), T(144, 16), 2.0), mid=1, gaze=.3),
        68: P(-28, -350, -8, -1.3, (Y(-40, 76), Y(-110, 30), 2.0), (Y(146, -46), Y(106, 4), 1.9), z=-.1),
        76: P(-30, -351, -8, -1.22, (Y(-44, 74), Y(-112, 28), 2.0), (Y(144, -48), Y(104, 2), 1.85), z=-.1)},
        {"R": [(3, 1.25, .9, 0, -50), (6, "stay"), (12, 1.2, -1.2, 0, -20), (23, "stay"), (30, 1.5, .8, 0, -50), (42, "stay"), (46, (.7, -2.9, -.3)), (52, (.8, -2.0, 1.2)), (58, (.8, -1.9, 1.3)), (63, (.8, -2.6, .3)), (68, 1.6, .7, 0, -50)],
         "L": [(1, "stay"), (6, -1.2, -1.3, 0, 20), (12, "stay"), (18, -1.3, .7, 0, 50), (26, "stay"), (30, -1.2, -1.5, 0, 24), (42, "stay"), (46, (-.7, -2.9, -.3)), (52, (-.8, -2.5, -.3)), (58, (-.8, -2.5, .2)), (63, (-.8, -2.6, .3)), (68, -1.3, -1.1, 0, 24)]},
        hits=(45,), trail_on=5, trail_off=64, windup=38, leap=43, apex=56, land=68, recover=77)


def x():
    """Sixteen Stars: a cross in front of him, chest to the sky and both daggers thrown up and caught, down on one hand like a cat. In
    with left, right and the cross; round low, round in the air; up over everybody, hanging laid out, and the cross driven down."""
    def hang(y, lean=424):
        return P(720, lean, 0, y, (T(-104, 32), fold(112, "W", 0, -85), 2.0), (T(104, 32), fold(112, "W", 0, -85), 2.0), mid=1, gaze=.5, z=-.6)
    return Dance("x", 196, {
        9: P(-8, 40, 0, -1.3, (Y(52, 2), Y(-14, 36), 1.85), (Y(-52, 14), Y(14, 46), 1.85), z=.1),
        14: P(-8, 44, 0, -1.4, (Y(56, 2), Y(-12, 36), 1.85), (Y(-56, 14), Y(12, 46), 1.85), z=.1),
        19: P(-4, -18, 0, -.45, (Y(-92, 6), Y(-140, 50), 2.0), (Y(92, 6), Y(140, 50), 2.0), z=.1, nod=-10),
        22: P(-4, -24, 0, -.3, (Y(-88, 34), Y(-88, 88), 2.0), (Y(88, 34), Y(88, 88), 2.0), z=.1, nod=-14),
        34: P(-4, -22, 0, -.35, (Y(-96, 20), Y(-130, 78), 2.0), (Y(96, 20), Y(130, 78), 2.0), z=.1, nod=-14),
        38: P(-10, -4, -2, -.7, (Y(-104, 2), Y(-160, 20), 1.95), (Y(100, 2), Y(158, 20), 1.95), z=.1),
        46: P(50, 60, 12, -1.65, (Y(-116, 42), fold(122, "W", 0, -85), 2.0), (Y(34, -46), Y(96, -16), 1.85), z=.05),
        52: P(54, 62, 13, -1.72, (Y(-112, 46), fold(122, "W", 0, -85), 2.0), (Y(30, -46), Y(92, -16), 1.85), z=.15),
        57: P(-4, 34, 0, -.9, (Y(-106, 10), Y(-164, 18), 1.95), (W(0, 10), W(54, 24), 2.0), z=-.4),
        59: P(-40, 28, -12, -.95, (Y(-90, 24), Y(-146, 30), 1.95), (W(-44, 24), W(6, 46), 2.0), z=-.45),
        63: P(4, 38, 0, -1.1, (W(0, 6), W(-54, 26), 2.0), (Y(100, 20), Y(156, 26), 1.95), z=-.5),
        65: P(30, 36, 8, -1.1, (W(34, 4), W(-18, 38), 2.0), (Y(84, 30), Y(140, 36), 1.95), z=-.5),
        67: P(-14, 42, -2, -1.05, (W(-46, 34), W(-58, 86), 2.0), (W(46, 38), W(58, 90), 2.0), z=-.5),
        70: meet(P(0, 48, 0, -1.15, *arms(16, 41), z=-.75), 1.3, 3.6),
        72: meet(P(0, 50, 0, -1.3, *arms(28, 32), z=-.8), .55, 3.6),
        76: P(-40, 40, -6, -1.3, (Y(-98, 16), Y(-156, 22), 2.0), (Y(70, 0), Y(128, 10), 1.95), z=-.6),
        80: P(-78, 46, -8, -1.45, (Y(-100, -4), Y(-156, 2), 2.0), (Y(84, -8), Y(28, -2), 2.0), z=-.4),
        85: P(110, 40, 6, -1.45, (Y(-90, -12), Y(-146, -6), 2.0), (Y(90, -10), Y(34, -4), 2.0), z=-.4),
        91: P(372, 34, 4, -1.2, (W(14, 2), W(-42, 8), 2.0), (Y(96, 4), Y(44, 14), 2.0), z=-.5),
        94: P(420, 40, 16, -1.3, (W(66, -20), W(8, -16), 1.95), (Y(108, 24), Y(160, 30), 2.0), z=-.5),
        98: spread(480, 44, 40, .5, z=-.5), 102: spread(620, 50, 46, .95, z=-.5),
        106: P(742, 34, 22, .1, (W(12, 4), W(-44, 20), 2.0), (Y(104, 20), Y(162, 24), 1.95), z=-.6, mid=.6, gaze=.5),
        109: P(770, 46, 20, -1.3, (W(60, -34), W(4, -40), 1.9), (Y(114, 38), Y(174, 32), 1.95), z=-.5),
        115: P(752, 64, 8, -1.75, (Y(-118, 14), Y(-178, 16), 1.85), (Y(114, 24), Y(174, 24), 1.9), z=-.3),
        119: P(716, 10, -4, .6, (Y(-30, 74), Y(-150, 50), 2.0), (Y(110, -40), Y(168, -10), 1.8), z=-.4, mid=.7, gaze=.5),
        122: P(720, 100, 0, 2.2, (T(-46, -24), fold(128, "B", -120, 30), 1.4), (T(46, -24), fold(128, "B", 120, 30), 1.4), z=-.5, mid=1, gaze=0),
        126: P(720, 270, 0, 2.9, (T(-46, -24), fold(128, "B", -120, 30), 1.4), (T(46, -24), fold(128, "B", 120, 30), 1.4), z=-.5, mid=1, gaze=0),
        130: hang(2.9, 414), 134: hang(2.3),
        136: P(720, 420, 0, .6, (W(-4, 66), fold(104, "W", 0, -60), 2.0), (W(4, 66), fold(104, "W", 0, -60), 2.0), z=-.7, mid=.6),
        138: meet(P(720, 417, 0, -1.15, *arms(16, 25), z=-.9), -1.5, 3.8),
        141: P(722, 421, 0, -1.5, (W(-30, 22), fold(104, "W", -90, -60), 2.0), (W(34, 10), fold(104, "W", 90, -50), 2.0), z=-.95),
        145: P(738, 420, 10, -1.6, (W(-62, 34), fold(108, "W", -60, -80), 2.0), (W(60, -14), fold(104, "W", 60, -40), 1.95), z=-.9),
        150: P(752, 422, 16, -1.66, (Y(-116, 46), fold(112, "W", 0, -80), 2.0), (W(66, -36), fold(104, "W", 0, -10), 1.9), z=-.85),
        170: P(750, 419, 15, -1.56, (Y(-118, 38), fold(112, "W", 0, -80), 1.95), (W(64, -34), fold(104, "W", 0, -8), 1.85), z=-.8),
        182: P(704, 380, 0, -.85, (Y(-88, -6), Y(-146, 20), 1.7), (Y(60, -26), Y(118, 10), 1.65), z=-.1)},
        {"R": [(7, 1.25, .9, 0, -50), (53, "stay"), (62, 1.2, -1.3, 0, -20), (76, "stay"), (83, (1.9, -1.6, .4)), (89, 1.7, .6, 0, -40), (94, "stay"), (98, (1.0, -2.5, -1.0)), (102, (1.3, -2.5, -1.1)), (106, (2.1, -2.1, .2)), (110, 1.8, .7, 0, -45), (117, "stay"),
                 (120, (.6, -2.9, -.4)), (123, TUCK[0]), (127, TUCK[0]), (131, (.9, -2.0, -1.0)), (135, (1.0, -1.9, 1.4)), (138, 1.3, -1.5, 0, -16), (144, "stay"), (150, 1.9, .5, 0, -50)],
         "L": [(7, -1.1, -.8, 0, 20), (51, "stay"), (56, -1.2, -1.4, 0, 16), (64, "stay"), (70, -1.5, 1.05, 0, 40), (78, "stay"), (82, -.9, -.9, 0, 60), (90, -1.1, -1.3, 0, 24), (95, "stay"), (98, (-.95, -2.9, -.2)), (102, (-.9, -2.5, .7)), (107, -1.0, -1.35, 0, 24), (117, "stay"),
                 (120, (-.7, -1.7, 1.1)), (123, TUCK[1]), (127, TUCK[1]), (131, (-.9, -2.4, -.6)), (135, (-1.0, -2.6, -.9)), (139, -1.5, 1.2, 0, 40), (144, "stay"), (150, -1.2, -1.35, 0, 24)]},
        hits=(70, 91, 106, 138), travel=[(51, 57, 1.8), (62, 70, 2.2)], toss=[("R", 22, 34, 2, 2.6), ("L", 22, 34, 2, 2.6), ("R", 172, 186, 1, 0)],
        trail_on=52, trail_off=144, lift=14, fold=44, step=54, peak=126, land=138, recover=174)


SKILLS = {"q": q, "e": e, "r": r, "c": c, "x": x}


def clips():
    return {"idle": idle, "walk": walk, **COMBO, **AIRS, **SKILLS}


# ---------------------------------------------------------------- looking at it
def crossing(p):
    """Where the two blades come closest to each other, and how close."""
    best = (9, None)
    for i in np.linspace(.5, TIP, 30):
        a = np.array(p["RW"].point((0, belly(i), -i)))
        for j in np.linspace(.5, TIP, 30):
            b = np.array(p["LW"].point((0, -belly(j), -j)))
            d = np.linalg.norm(a - b)
            if d < best[0]:
                best = (d, (a + b) / 2)
    return best


def deep(p):
    """How far the blades are inside his own body."""
    out = []
    for s in "RL":
        for i in np.linspace(.6, TIP, 12):
            at = p[s + "W"].point((0, belly(i) * (1 if s == "R" else -1), -i))
            # the fist sits in the middle of a square arm: a folded blade is free of its own arm a little way past the guard
            for name in ("Torso", "Head", "RL", "LL", "LA" if s == "R" else "RA") + (("RA" if s == "R" else "LA",) if i > .8 else ()):
                q = p[name].inv().point(at)
                d = min(h / 2 - abs(c) for h, c in zip(B.SIZES.get(name, (1, 2, 1)), q))
                if d > .12:
                    out.append((s, name, round(d, 1)))
    return max(out, key=lambda o: o[2]) if out else None


def check(only=None):
    from clip6 import low
    for name, make in clips().items():
        if only and name not in only:
            continue
        c = make()
        fr = c.frames()
        line = []
        for s in "RL":
            b = c.bend[s]
            g = c.num[s + "g"]
            back = [f for f in range(len(fr)) if g[f] > .98]
            out = [f for f in range(len(fr)) if g[f] < .02 and b[f] > WRIST + 15]
            turn = [R.quat_angle((a[s + "A"].inv() * a[s + "W"]).quat(), (q[s + "A"].inv() * q[s + "W"]).quat()) for a, q in zip(fr, fr[1:])]
            line.append(f"{s} forward {b[g < .02].min():.0f}-{min(WRIST, b[g < .02].max()):.0f} back f{back[:1] + back[-1:]} {b[back].min() if back else 0:.0f}-{b[back].max() if back else 0:.0f} off at {out[:1] + out[-1:]} ({len(out)}) in hand {sum(turn):.0f} most {max(turn):.0f}@{int(np.argmax(turn))}")
        ys = [p["Torso"].p[1] for p in fr]
        floor = [(f, round(low(p), 1)) for f, p in enumerate(fr) if low(p) < -3.25]
        inside = {}
        for f, p in enumerate(fr):
            d = deep(p)
            if d:
                inside[f] = d
        print(f"{name:5} y {min(ys):.2f}..{max(ys):.2f} | " + " | ".join(line))
        print(f"      under the floor {floor[:3]}{len(floor)} leg too short {c.miss[:4]}{len(c.miss)} blade in body {len(inside)}: {list(inside.items())[:5]}")
        for s in "RL":
            # how fast the blade turns as the body sees it: over 75 degrees in one frame it blinks instead of moving
            d = np.array([p["Torso"].back(p[s + "W"].z) for p in fr])
            quick = np.degrees(np.arccos(np.clip((d[1:] * d[:-1]).sum(1), -1, 1)))
            if quick.max() > 60:
                print(f"      {s} blade turns {[(int(f), round(float(quick[f]))) for f in np.argsort(-quick)[:4]]} a frame")
        for h in c.hits:
            p = fr[h]
            near, at = crossing(p)
            tips = [tuple(np.round(p[s + "W"].point((0, -.43 if s == "R" else .43, -TIP)), 1).tolist()) for s in "RL"]
            fist = [np.linalg.norm(np.array(fr[h][s + "W"].p) - np.array(fr[h - 2][s + "W"].p)) / 2 for s in "RL"]
            print(f"      hit f{h} tips R {tips[0]} L {tips[1]} blades {near:.2f} apart at {np.round(at, 1).tolist()} fists {fist[0]:.1f} {fist[1]:.1f} a frame"
                  f" bend {c.bend['R'][h]:.0f} {c.bend['L'][h]:.0f}")


SHOTS = {"game": dict(fov=44, look=(0, -.7, -.8)), "side": dict(fov=46, look=(0, -.7, -1.2)), "film": dict(fov=40, look=(0, -1.0, -.6))}


def shot(p, view, px, shift, label, mark):
    s = D.Shot(px, view, **SHOTS[view])
    s.floor(shift)
    s.body(p, "dual_blades")
    return s.done(label, mark)


def film(only=None, step=2, px=230):
    os.makedirs(OUT, exist_ok=True)
    for name, make in clips().items():
        if only and name not in only:
            continue
        c = make()
        fr = c.frames()
        every = 15 if name == "idle" else 4 if name == "walk" else step
        pick = sorted(set(range(0, c.length + 1, every)) | set(c.hits))
        for view in ("game", "side"):
            D.sheet([shot(fr[f], view, px, c.moved(f), f"{name} f{f}", f in c.hits) for f in pick], 8, os.path.join(OUT, f"{name}_{view}.jpg"))


# the film's second, the frame of ours that stands for it
FILM = {
    "m1_1": ("330:330:790:500", [(10.45, 2), (10.50, 5), (10.53, 8), (10.55, 10), (10.57, 12), (10.60, 14), (10.65, 17)]),
    "m1_2": ("330:330:790:500", [(10.70, 1), (10.75, 3), (10.785, 5), (10.817, 8), (10.835, 10), (10.87, 13), (10.95, 18)]),
    "m1_3": ("360:360:770:470", [(11.15, 1), (11.217, 4), (11.317, 7), (11.385, 10), (11.45, 12), (11.55, 14), (11.617, 17), (11.65, 19)]),
    "m1_4": ("330:330:790:520", [(11.20, 4), (11.60, 7), (11.635, 9), (11.667, 11), (11.717, 14), (11.77, 19), (11.85, 22), (11.95, 28)]),
    "air1": ("360:360:770:470", [(11.25, 3), (11.35, 6), (11.385, 9), (11.45, 11), (11.55, 14), (11.617, 16)]),
    "r": ("700:700:610:200", [(20.90, 6), (20.933, 9), (20.967, 14), (21.0, 20), (21.033, 22), (21.067, 26)]),
    "c": ("700:700:610:200", [(16.58, 7), (16.67, 13), (16.75, 19), (16.83, 25), (16.95, 31), (17.15, 40), (17.35, 45)]),
    "x": ("700:700:610:200", [(12.93, 65), (13.00, 70), (13.65, 91), (21.73, 115), (21.80, 119), (22.43, 132), (22.47, 138), (22.50, 150)]),
    "air2": ("700:700:610:200", [(21.73, 2), (21.80, 4), (21.90, 7), (22.20, 16), (22.43, 19), (22.47, 22), (22.50, 25), (22.60, 30)]),
    "q": ("700:700:610:200", [(19.07, 6), (19.13, 12), (19.20, 17), (19.27, 22), (19.35, 28)]),
    "e": ("700:700:610:200", [(12.93, 6), (12.97, 34), (13.00, 36), (13.05, 40), (13.15, 46)]),
    "m1_5": ("360:360:770:490", [(12.15, 3), (12.167, 17), (12.20, 20), (12.217, 22), (12.25, 24), (12.30, 26), (12.35, 30), (12.45, 36)]),
}


def beside(only=None, px=330):
    """The film above, ours below, from about the film's camera."""
    from PIL import Image
    video = "/mnt/e/Roblox Games/anime-refs/2027-01-01/daggers/jinwoo.mp4"
    for name, (crop, pairs) in FILM.items():
        if only and name not in only:
            continue
        c = clips()[name]()
        fr, cells = c.frames(), []
        for t, _ in pairs:
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", video, "-frames:v", "1", "-vf",
                                  f"crop={crop},scale={px}:{px},eq=brightness=0.06:contrast=1.1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                 capture_output=True, check=True).stdout
            cells.append(Image.frombytes("RGB", (px, px), raw))
        for view in ("film", "game"):
            cells += [shot(fr[f], view, px, c.moved(f), f"{name} f{f} {view}", f in c.hits) for _, f in pairs]
        D.sheet(cells, len(pairs), os.path.join(OUT, f"beside_{name}.jpg"))


def chain():
    """(clip, frame, label) in a row: the stance, the walk, the five hits as fast as they cancel, the air, the abilities."""
    out = []
    def add(name, till=None, start=0):
        c = clips()[name]()
        out.extend((c, f, name) for f in range(start, (till or c.length) + (0 if till else 1)))
    add("idle", 60); add("walk"); add("idle", 20)
    for name, till in zip(COMBO, CANCELS):
        add(name, till)
    add("m1_5", None, CANCELS[-1])
    add("air1", 24); add("air2")
    for name in SKILLS:
        add(name)
        add("idle", 15)
    return out


def frames(job):
    from PIL import Image
    k, tmp = job
    rows = chain()
    poses = {id(c): None for c, _, _ in rows}
    for i, (c, f, label) in enumerate(rows):
        if i % 8 != k:
            continue
        if poses[id(c)] is None:
            poses[id(c)] = c.frames()
        im = Image.new("RGB", (960, 480))
        for j, view in enumerate(("game", "side")):
            im.paste(shot(poses[id(c)][f], view, 480, c.moved(f), f"{label} f{f}" if j == 0 else "side", False).convert("RGB"), (480 * j, 0))
        im.save(os.path.join(tmp, f"{i:04d}.png"))


def video(only=None):
    """Everything in a row, game and side view, at full speed and then at a quarter."""
    from multiprocessing import Pool
    import shutil
    tmp, out = os.path.join(OUT, "frames"), os.path.join(OUT, "preview.mp4")
    os.makedirs(tmp, exist_ok=True)
    with Pool(8) as pool:
        pool.map(frames, [(k, tmp) for k in range(8)])
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "60", "-i", os.path.join(tmp, "%04d.png"),
                    "-filter_complex", "[0]split[a][b];[b]setpts=4*PTS[c];[a][c]concat=n=2:v=1,fps=60", "-c:v", "libx264",
                    "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], check=True)
    shutil.rmtree(tmp)
    print(out, os.path.getsize(out))


def export(only=None):
    for file, some in (("Clips6DualBlades.luau", {"idle": idle, "walk": walk, **COMBO, **AIRS}), ("Clips6DualBladesSkills.luau", SKILLS)):
        text = "\n".join(["--!strict",
                          "-- generated by art/combat/r6/races6/daggers_new.py export, never edited by hand: clips for the six block",
                          "-- body (client/Body6.luau). a track is flat { frame, x, y, z (studs x 1000), qx, qy, qz, qw (x 10000), ... }",
                          "return {"] + [K.block("dual_blades_" + name, make()) for name, make in some.items()] + ["} :: { [string]: any }", ""])
        assert len(text) < 200000, (file, len(text))
        with open(os.path.join(DATA, file), "w", newline="\n") as f:
            f.write(text)
        print(file, len(text))


if __name__ == "__main__":
    what, rest = sys.argv[1], sys.argv[2:]
    {"check": check, "film": film, "beside": beside, "video": video, "export": export}[what](rest or None)
