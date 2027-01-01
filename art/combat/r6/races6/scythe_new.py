"""The noxling's scythe after Maka (owner, 2027-01-01): the same five blows on the same frames, and between them the
straight shaft wheels, goes over the shoulders and round the waist and changes hands.

    cd art/combat/r6; P=/mnt/e/tools/fae-py/bin/python3
    $P -B races6/scythe_new.py check | film [clips] | beside [clips] | video | export

Films: anime-refs/2027-01-01/scythe/maka.webm (M and a frame number, 23.976 a second) and E:/scythe mocap.mp4 (G.. and the
seconds). The way of writing a move is the one of spear_new.py: body and shaft are keyed apart, both hands go to the
shaft by themselves and slide along it to where they reach.
Body: yaw (+ to his left), wf ws (lean of all of him towards the foe / to the left of the road, 360 is a somersault),
lean side (bow as the chest sees it), x y z the hips. Shaft: the point k (studs from the grip towards the head: butt -2.6,
middle 1.3, head 5.2) is at r u f as the torso sees it; az el where the head points on the road, el counts on round a wheel
(0 ahead, 90 up, 180 behind, 270 down); tilt lays the wheel over, + the low side goes out to his right.
gr gl: where on the shaft each hand would like to be. ra re, la le: a free arm. kra kre krl: a leg off the floor.
wp: the shaft is not in the hands' keeping but where wk is at wx wy wz in the world (planted, or thrown).
The crescent is not written down: its point goes first wherever the head is swung, it keeps out of him and off the floor,
and `edge` {frame: (az, el)} tells it where to hang when nothing moves.
"""
import io
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import rigmath as R
import body6 as B
import draw6 as D
import hold6 as H
import katana_two as K
from clip6 import Six
from rigmath import CF
from spear_new import turn_about, smooth, wheel, norm, point, circled

ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
OUT = os.path.join(ROOT, "art", "out", "work", "moves-2027-01-01", "scythe")
DATA = os.path.join(ROOT, "src", "shared", "Data")
MAKA = "/mnt/e/Roblox Games/anime-refs/2027-01-01/scythe/frames/%04d.jpg"
MOCAP = "/mnt/e/scythe mocap.mp4"
HEAD, BUTT, MID = 5.2, 2.6, 1.3
FLOOR = -2.92
MOST, LEAST = B.REACH + B.SLIDE[1] - .15, B.REACH + B.SLIDE[0] + .05
GRABS = np.arange(-2.3, 4.41, .1)
SHAFT = np.linspace(-BUTT, HEAD + .3, 33)
BOXES = ((np.array((0, 0, 0)), np.array((1.15, 1.12, .67))), (np.array((0, 1.6, 0)), np.array((.78, .78, .78))))
# the crescent of the new mesh (straight_weapons): (y, k) along the back and along the edge, from the head to the point
SPINE = np.array([(.3, 5.5), (-.67, 5.75), (-1.69, 6.0), (-2.82, 5.6), (-3.74, 4.57), (-4.35, 3.34), (-4.5, 2.2)])
EDGE = np.array([(.3, 4.7), (-.5, 4.72), (-1.49, 4.9), (-2.3, 4.62), (-3.23, 3.96), (-3.98, 3.1), (-4.5, 2.2)])
MOON = np.concatenate([SPINE[1:], EDGE[1:-1], (SPINE[2:-1] + EDGE[2:-1]) / 2])

# upright beside the scythe, the butt on the floor by his right foot, the crescent over his head (M314, M205 for the legs)
HOME = dict(yaw=-16., wf=-1., ws=-3., lean=0., side=0., x=.06, y=-.07, z=0., nod=0., gz=1.,
            k=.35, r=2.1, u=.05, f=.72, az=-90., el=86., tilt=0., gr=.35, gl=1.8,
            ra=180., re=-60., rl=1.45, la=70., le=-66., ll=1.45,
            rk=0., kra=0., kre=-60., krl=1.9, lk=0., kla=0., kle=-60., kll=1.9,
            wp=0., wk=-BUTT, wx=0., wy=-2.95, wz=0., dig=0.)
RF, LF = (.55, .2, -28.), (-.55, -.28, 8.)
OVER = (100, 8)          # the crescent at rest: to his left, over the head


def boxed(p, t, grow=0.):
    """How deep points are in his torso and head."""
    local = np.stack([(p - np.array(t.p)) @ np.array(a) for a in (t.x, t.y, t.z)], -1)
    deep = np.full(p.shape[:-1], -9.)
    for mid, half in BOXES:
        deep = np.maximum(deep, (half + grow - np.abs(local - mid)).min(-1))
    return deep


class Reaper(Six):
    """rows {frame: numbers}. hr, hl: [(frame, 1 or 0)] who holds. steps: (foot, from, to, x, z, turn, lift), x and z as the
    root sees them when the foot lands. travel: (from, to, studs). after: (clip, frame)."""

    def __init__(self, name, length, rows, hr=((0, 1),), hl=((0, 1),), steps=(), travel=(), hits=(), marks=(), after=None,
                 loop=False, home=None, feet=None, heaves=(), edge=(), flip=0):
        super().__init__("noxling_" + name, "scythe", length, None, loop=loop)
        self.travels, self.steps, self.walkfeet = list(travel), sorted(steps, key=lambda s: s[1]), feet
        start, self.feet0, self.before = dict(HOME), (RF, LF), None
        if after:
            clip, frame = after
            clip.frames()
            start = {k: float(v[frame]) for k, v in clip.num.items()}
            for a in ("yaw", "az", "el", "wf"):
                start[a] = (start[a] + 180) % 360 - 180
            start.update({k: float(clip.took[frame][k]) for k in ("gr", "gl")})
            self.feet0, self.before = tuple(clip.soles[frame]), clip.made[frame]
        start["el"] += 360 * flip
        keys = {f: dict(v) for f, v in rows.items()}
        keys[0] = {**start, **keys.get(0, {})}
        self.edge = dict(edge)
        if home is not None:
            thrown = any("wk" in r or "wz" in r for r in rows.values())
            keys[length] = {k: v for k, v in {**HOME, **home}.items() if k[0] != "w" or k in ("wf", "ws", "wp") or not thrown}
        if home is not None or loop:
            self.edge.setdefault(length, OVER)
        if not after:
            self.edge.setdefault(0, OVER)
        self.num = {n: K.pchip(sorted((f, v[n]) for f, v in keys.items() if n in v), length) for n in HOME}
        f = np.arange(length + 1.)
        # the hips go a little before the hands
        for h in hits:
            early = 2 * np.exp(-((f - h + 2) / 3.5) ** 2)
            for n in ("yaw", "z"):
                self.num[n] = np.interp(np.minimum(f + early, length), f, self.num[n])
        for a, b, deep in heaves:
            w = smooth(np.minimum(f - a, b - f) / 6)
            s = 2 * np.pi * (f - a) / 34
            self.num["y"] -= deep * w * np.sin(s)
            self.num["u"] += .5 * deep * w * np.sin(s - .7)
            self.num["yaw"] += 14 * deep * w * np.sin(s / 2)
            self.num["el"] += 10 * deep * w * np.sin(s - 1.2)
        self.who = {}
        for side, runs in (("R", hr), ("L", hl)):
            on = np.array([[g for a, g in runs if a <= q][-1] for q in range(length + 1)], float)
            self.who[side] = np.array([np.mean(on[max(0, q - 2):q + 3]) for q in range(length + 1)])
        for i, h in enumerate(hits):
            self.mark(f"hit{i + 1}", h)
        for k, h in dict(marks).items():
            self.mark(k, h)

    def moved(self, frame):
        return sum(d * float(smooth((frame - a) / max(1, b - a))) for a, b, d in self.travels)

    def ground(self, name, frame):
        if self.walkfeet:
            return self.walkfeet(name, frame)
        at = tuple(self.feet0[0 if name == "right" else 1])[:3]
        for foot, a, b, x, z, turn, lift in self.steps:
            if foot != name or frame <= a:
                continue
            land = (x, z - self.moved(b), turn)
            if frame >= b:
                at = land
                continue
            e = float(smooth((frame - a) / (b - a)))
            now = [p + (q - p) * e for p, q in zip(at, land)]
            return now[0], now[1] + self.moved(frame), lift * np.sin(np.pi * (frame - a) / (b - a)), now[2]
        return at[0], at[1] + self.moved(frame), 0., at[2]

    def torso(self, v):
        """He leans from the hips, and goes head over heels round his middle."""
        far = np.radians(np.hypot(v["wf"], v["ws"]))
        t = R.ry(np.radians(v["yaw"])) * R.rx(-np.radians(v["lean"])) * R.rz(np.radians(v["side"]))
        if far > 1e-4:
            t = turn_about((-v["wf"], 0, v["ws"]), far) * t
        over = float(smooth((np.degrees(far) - 75) / 60))
        up = np.array(t.y) * (1 - over) + np.array((0, 1, 0)) * over
        return t.at(tuple(np.array((v["x"], -1 + v["y"], v["z"])) + up))

    def frames(self):
        if getattr(self, "made", None):
            return self.made
        n = self.length
        seen = [{k: float(s[f]) for k, s in self.num.items()} for f in range(n + 1)]
        torsos = [self.torso(v) for v in seen]
        place, blade = np.zeros((n + 1, 3)), np.zeros((n + 1, 3))
        want = {"R": self.num["gr"].copy(), "L": self.num["gl"].copy()}
        took = {"R": want["R"].copy(), "L": want["L"].copy()}
        shift = np.zeros((n + 1, 3))
        for f, (v, t) in enumerate(zip(seen, torsos)):
            d = wheel(v["az"], v["el"], v["tilt"])
            own = point(t, (v["r"], v["u"], -v["f"])) + d * (MID - v["k"])
            if v["wp"] > 0:
                stuck = np.array((v["wx"], v["wy"], v["wz"] + self.moved(f))) + d * (MID - v["wk"])
                own = own * (1 - v["wp"]) + stuck * v["wp"]
            p = own.copy()
            for _ in range(28):
                for side, s in (("R", 1.5), ("L", -1.5)):
                    w = self.who[side][f]
                    if w < .3:
                        continue
                    joint = point(t, (s, B.SHOULDER, 0))
                    line = p + d * (GRABS - MID)[:, None] - joint
                    far = np.linalg.norm(line, axis=1)
                    off = np.maximum(0, far - MOST) + np.maximum(0, LEAST - far)
                    i = int(np.argmin(off * 8 + .35 * np.abs(GRABS - want[side][f])))
                    took[side][f] = GRABS[i]
                    if off[i] > .01:
                        pull = line[i] / far[i] * (far[i] - np.clip(far[i], LEAST, MOST)) * .5 * w
                        if v["wp"] > .5:
                            t = t.at(tuple(np.array(t.p) + pull))
                        else:
                            p = p - pull
                # out of the head and the body
                line = p + d * (SHAFT - MID)[:, None]
                local = np.stack([(line - np.array(t.p)) @ np.array(a) for a in (t.x, t.y, t.z)], 1)
                worst, way = 0, None
                for mid, half in BOXES:
                    q = local - mid
                    deep = half - np.abs(q)
                    inside = deep.min(1)
                    i = int(np.argmax(inside))
                    if inside[i] > worst:
                        sign = -1. if (v["f"] >= 0) else 1.
                        room = half[2] - sign * q[i][2]
                        worst, way = inside[i], np.array((0, 0, sign * min(room, .5)))
                if way is not None and v["wp"] < .5:
                    p = p + np.array(t.turn(tuple(way * .6)))
                # and out of the floor
                for end in (HEAD + .3 - MID, -BUTT - MID):
                    under = FLOOR - v["dig"] - (p + d * end)[1]
                    if under > 0 and v["wp"] < .5:
                        p[1] += min(under, .12)
                        under = FLOOR - v["dig"] - (p + d * end)[1]
                        if under > 0:
                            flat, way_y = d * [1, 0, 1], (d[1] * end + under) / end
                            way_y = np.clip(way_y, -.99, .99)
                            d = norm(flat) * np.sqrt(1 - way_y ** 2) + [0, way_y, 0]
            torsos[f] = t
            place[f], blade[f], shift[f] = p, d, p - own
        # what was pushed is evened out over the neighbours
        mill = np.array((1, 3, 4, 3, 1)) / 12

        def even(a):
            pad = np.concatenate([a[:1]] * 2 + [a] + [a[-1:]] * 2)
            return np.stack([np.convolve(pad[:, i], mill, "valid") for i in range(a.shape[1])], 1)
        place = place - shift + even(shift)
        for s in "RL":
            took[s] = even(took[s][:, None])[:, 0]
        self.took = [{"gr": took["R"][f], "gl": took["L"][f]} for f in range(n + 1)]
        ys = self.crescent(place, blade, torsos)
        out, self.soles, self.misses = [], [], []
        before = {s: (self.before["Torso"].inv() * self.before[s + "A"]) if self.before else None for s in "RL"}
        for f, (v, t) in enumerate(zip(seen, torsos)):
            d, y = blade[f], ys[f]
            z = -d
            weapon = CF(tuple(place[f] - d * MID), tuple(np.cross(y, z)), tuple(y), tuple(z))
            parts = {"Torso": t}
            face = (np.degrees(np.arctan2(t.z[0], t.z[2])) + 180) % 360 - 180
            look = float(smooth((175 - abs(face)) / 50)) * v["gz"] * float(smooth((t.y[1] + .2) / .5))
            parts["Head"] = B.head(t, {"ride": 0, "gaze": look, "head": (v["nod"], 0, 0)})
            for s, sign, az, el, ln in (("R", 1, "ra", "re", "rl"), ("L", -1, "la", "le", "ll")):
                w = float(smooth(self.who[s][f]))
                joint = np.array((1.5 * sign, B.SHOULDER, 0))
                on = np.array(t.inv().point(weapon.point((0, 0, -took[s][f]))))
                free = K.away(v[az], v[el])
                # from the shaft to where the free arm points round the shoulder, never through it
                line = on - joint
                far = float(np.linalg.norm(line))
                mix = norm(norm(line) * w + free * (1 - w) + 1e-6)
                goal = joint + mix * (far * w + v[ln] * (1 - w))
                block, fist, miss = B.arm(t, s, CF(tuple(t.point(tuple(goal))), weapon.x, weapon.y, weapon.z), before[s])
                before[s] = t.inv() * block
                parts[s + "A"] = block
                if s == "L":
                    parts["LW"] = fist
                if w > .95:
                    self.misses.append((f, s, miss))
            parts["RW"] = weapon
            r, l = self.who["R"][f], self.who["L"][f]
            parts["hold"] = {"RW": "R" if r >= .5 else "L" if l >= .5 else "N", "LW": "L"}
            both = float(smooth((l - .8) / .2)) if r >= .5 else 0.
            parts["grip"], parts["grip_at"] = both, -float(took["L"][f])
            soles = []
            for name, s, sign, up, az, el, ln in (("right", "R", .5, "rk", "kra", "kre", "krl"), ("left", "L", -.5, "lk", "kla", "kle", "kll")):
                gx, gz, lift, toe = self.ground(name, f)
                ride = float(np.clip(v[up], 0, 1))
                sole = R.sole((gx, gz, lift, toe, 0), (0, None))
                if ride > 0:
                    high = t * CF(tuple(np.array((sign, B.HIP, 0)) + K.away(v[az], v[el]) * v[ln]))
                    sole = R.blend(sole, high, ride)
                parts[s + "L"], far = B.leg(t, s, sole, ride)
                if ride < .1 and far > .25:
                    self.misses.append((f, name, far))
                soles.append((gx, gz, toe))
            self.soles.append(soles)
            out.append(parts)
        self.blade, self.place = blade, place
        self.made = out
        return out

    def crescent(self, place, blade, torsos):
        """Which side of the shaft the crescent is on: y of the weapon, frame by frame."""
        n = len(place)
        head = place + blade * (HEAD - MID)
        run = head.copy()
        run[:, 2] -= [self.moved(f) for f in range(n)]
        speed = np.gradient(run, axis=0)
        ref = H.carried(blade)
        down, side = ref[:, :, 0], ref[:, :, 2]
        angles = np.arange(-720, 721, 5)
        c = np.radians(angles)
        few = np.radians(np.arange(0, 360, 5))
        cost = np.zeros((n, len(c)))
        x, y = (speed * down).sum(1), (speed * side).sum(1)
        w = np.clip(np.hypot(x, y) / .6, 0, 1) ** 2
        for f in range(n):
            ways = down[f] * np.cos(few)[:, None] + side[f] * np.sin(few)[:, None]
            pts = place[f] + blade[f] * (MOON[:, 1] - MID)[:, None] - ways[:, None, :] * MOON[:, 0][None, :, None]
            one = 5 * w[f] * np.sin((few - np.arctan2(y[f], x[f])) / 2) ** 2
            one += 30 * np.maximum(0, FLOOR - self.num["dig"][f] - pts[:, :, 1].min(1)) ** 2
            one += 30 * np.maximum(0, boxed(pts, torsos[f], .12).max(1)) ** 2
            for at, way in self.edge.items():
                near = np.exp(-((f - at) / 4) ** 2)
                if near > .02:
                    goal = K.away(*map(float, way))
                    goal = norm(goal - blade[f] * (goal @ blade[f]))
                    one += 10 * near * (1 - ways @ goal) / 2
            cost[f] = np.tile(one, 21)[:len(c)]
        if self.before:
            was = -np.array(self.before["RW"].y)
            ways = down[0] * np.cos(c)[:, None] + side[0] * np.sin(c)[:, None]
            cost[0] += 400 * (1 - ways @ was)
        else:
            cost[0] *= 30
        # only one turn of the first frame, or the same answer stands there four times over
        cost[0] += 1e5 * (np.abs(angles) > 180)
        if self.loop or n - 1 in self.edge:
            cost[-1] *= 30
        best, back, steps = cost[0], [], range(-5, 6)
        for f in range(1, n):
            opts = []
            for j in steps:
                t = np.full_like(best, 1e9)
                t[max(j, 0):len(t) + min(j, 0)] = best[max(-j, 0):len(t) - max(j, 0)]
                opts.append(t + .05 * j * j)
            opts = np.array(opts)
            back.append(opts.argmin(0))
            best = opts.min(0) + cost[f]
        i = int(best.argmin())
        roll = [i]
        for pick in reversed(back):
            i -= steps[pick[i]]
            roll.append(i)
        a = H.blur(c[roll[::-1]], 1.5)
        if self.before:
            ways = down[0] * np.cos(c)[:, None] + side[0] * np.sin(c)[:, None]
            exact = np.arctan2(was @ side[0], was @ down[0])
            a += ((exact - a[0] + np.pi) % (2 * np.pi) - np.pi) * np.clip(1 - np.arange(n) / 5, 0, 1)
        for at, sure in ((0, not self.before), (n - 1, self.loop or n - 1 in self.edge)):
            if sure:
                goal = K.away(*map(float, self.edge[at]))
                exact = np.arctan2(goal @ side[at], goal @ down[at])
                near = np.clip(1 - np.abs(np.arange(n) - at) / 6, 0, 1)
                a += ((exact - a[at] + np.pi) % (2 * np.pi) - np.pi) * near
        a = a[:, None]
        self.led = np.degrees(np.arccos(np.clip(((down * np.cos(a) + side * np.sin(a)) * speed).sum(1) / np.maximum(np.hypot(x, y), 1e-6), -1, 1)))
        return -(down * np.cos(a) + side * np.sin(a))


def smoothly(x):
    return float(smooth(x))


def both(a, b, c, d):
    return [("right", a, b, *RF, .3), ("left", c, d, *LF, .3)]


# ---------------------------------------------------------------- standing and walking
def idle():
    """M205, M314: on his feet, one hip out, a hand on the upright shaft. Breathes, leans a little on it, and the crescent
    turns slowly over his head and back, once the free hand goes to his hip."""
    n, rows, edge = 240, {}, {}
    for f in range(0, n + 1, 5):
        a = 2 * np.pi * f / n
        breath, late, sway = np.sin(3 * a), np.sin(3 * a - .9), np.sin(a)
        rows[f] = dict(y=HOME["y"] + .04 * breath, x=HOME["x"] + .09 * sway, ws=HOME["ws"] + 3 * sway, yaw=HOME["yaw"] + 6 * np.sin(a - .6), wf=-1 - 1.3 * breath,
                       u=HOME["u"] + .03 * late, el=86 + 2 * np.sin(a - .4), nod=-2 * late, le=-66 + 3 * late, la=70 - 14 * sway)
    for f in range(0, n + 1, 12):
        edge[f] = (100 + 34 * np.sin(2 * np.pi * f / n - .3) + 34 * np.sin(.3), 8)
    return Reaper("idle", n, rows, hl=((0, 0),), loop=True, edge=edge)


def walk():
    """M66-M76: upright, long even steps, the head quiet. The shaft leans back on the right shoulder and the crescent
    trails behind him and nods after every footfall, the free arm swings wide."""
    old, n, rows, edge = K.OLD.walk(), 32, {}, {}
    for f in range(0, n + 1, 2):
        a = 2 * np.pi * f / n
        bob, sway = np.cos(2 * a - 2.9), np.cos(a - .5)
        h = old.sample(f)["hips"]
        rows[f] = dict(yaw=-6 + 6 * sway, wf=4, ws=-1.5 * sway, x=h[0], y=h[1] + .03, z=h[2], k=.1, r=1.45, u=.12 - .05 * bob, f=1.12, az=14 + 3 * sway, el=128 + 2.5 * np.cos(2 * a - 3.8),
                       gr=.1, la=95 + 75 * np.sin(a - .5), le=-62 + 6 * abs(sway), ll=1.4)
        edge[f] = (120 + 4 * sway, 0)
    c = Reaper("walk", n, rows, hl=((0, 0),), loop=True, edge=edge,
               feet=lambda name, f: tuple(old.sample(f)[name + "_foot"])[:2] + tuple(old.sample(f)[name + "_foot"])[2:4])
    for k, f in old.marks.items():
        c.mark(k, f)
    return c


# ---------------------------------------------------------------- the chain
def m1_1():
    """Beckon. G07: the blade goes up and far back over the right shoulder and he sinks under it with his side to the foe;
    flat reap all the way round, hips first, the left hand lets go and the free arm is thrown against it: one line from the
    hand to the head behind him, in a deep lunge. Left alone, it rolls up over his shoulders (M300-M307) and off again."""
    return Reaper("m1_1", 80, {
        5: dict(az=-112, el=62, yaw=-44, wf=-5, y=.06, k=.6, r=1.0, u=.8, f=1.15, gr=1.7, gl=-.7, nod=-2),
        11: dict(az=-146, el=34, yaw=-88, wf=2, ws=-4, lean=6, y=-0.3, z=0.15, r=0.6, u=1.0, f=1.15, gr=1.4, gl=-1.1),
        17: dict(az=-166, el=24, yaw=-108, wf=10, ws=0, lean=8, y=-0.62, z=0.3, k=0.5, r=0.5, u=0.85, f=1.15, nod=4),
        20: dict(az=-158, el=18, yaw=-100, wf=12, y=-0.68, z=0.2),
        23: dict(az=-112, el=6, yaw=-50, wf=12, y=-0.7, z=-0.2, k=0.1, r=0.5, u=0.5, f=1.3, gr=0.4, gl=-1.6),
        26: dict(az=-32, el=0, yaw=16, wf=12, lean=4, y=-0.68, z=-0.5, k=-0.5, r=0.8, u=0.35, f=1.5, gr=-0.6, gl=-1.8, nod=0),
        29: dict(az=74, el=3, yaw=76, wf=10, lean=10, y=-0.55, z=-0.6, k=-1.2, r=0.5, u=0.35, f=1.5, gr=-1.2, la=-150, le=8, ll=1.6),
        32: dict(az=128, el=8, yaw=100, wf=10, lean=10, y=-0.3, z=-0.6, k=-1.3, r=0.4, u=0.4, f=1.55, la=-165, le=14),
        41: dict(az=139, el=18, yaw=106, wf=4, lean=6, y=-0.04, z=-0.55, k=-1.2, r=0.4, u=0.45, f=1.5, gr=-1.2, la=-168, le=18),
        49: dict(az=158, el=24, yaw=88, lean=4, wf=2, y=-0.06, z=-0.4, k=0.8, r=0.6, u=1.5, f=1.0, gr=1.2, la=120, le=10),
        54: dict(az=136, el=12, yaw=54, lean=10, wf=6, y=-.3, z=-.1, k=1.3, r=.3, u=2.5, f=.1, gr=1.0),
        59: dict(az=116, el=6, yaw=24, lean=16, wf=4, y=-.2, k=1.3, r=.2, u=1.25, f=-.84, gr=-.9, gl=3.0, nod=6, la=110, le=10),
        65: dict(az=100, el=5, yaw=8, lean=10, wf=2, y=-.15, z=0, k=1.3, r=.1, u=1.2, f=-.84, gr=-.9, gl=3.0, nod=2),
        72: dict(az=100, el=52, yaw=-10, lean=0, wf=0, y=-.1, k=.4, r=2.0, u=.6, f=.1, gr=.2, la=90, le=-40, nod=0),
        76: dict(az=100, el=80, k=.35, r=2.1, u=.2, f=.66),
    }, hl=((0, 0), (1, 1), (27, 0), (57, 1), (67, 0)),
        steps=[("right", 3, 12, .55, 1.0, -50, .25), ("left", 5, 13, -.5, -.9, 0, .25), ("left", 19, 26, -.45, -1.25, 0, .3), ("right", 20, 28, .55, .95, -70, .05),
               ("right", 31, 40, .45, -.3, -60, .2), ("right", 48, 56, .55, .6, -40, .2), ("left", 52, 61, -.5, -.5, 10, .2), ("right", 64, 72, *RF, .15), ("left", 70, 78, *LF, .12)],
        travel=[(19, 27, 2.2)], hits=(26,), heaves=[(38, 47, .04)], home=dict(az=90, el=94),
        edge={56: (116, 80), 60: (116, 70), 66: (100, 75)},
        marks=dict(windup=14, trail_on=22, trail_off=33, cancel=45, recover=48))


def m1_2():
    """Exhume. T5 and T6 (M172-M188): from behind him the blade is rolled up into a whole wheel about the middle of the
    shaft, hands trading, goes down behind again and is ripped up off the floor through the foe; G02: from the deepest to
    the tallest, both heels off the ground, one line from the toe to the crescent."""
    return Reaper("m1_2", 80, {
        0: dict(az=-41, el=-166),
        4: dict(az=-36, el=-132, tilt=-36, yaw=102, lean=10, wf=8, y=-0.3, z=-0.4, k=0.9, r=0.2, u=0.35, f=1.35, gr=1.6, gl=-0.8, la=-120, le=-10),
        8: dict(az=-18, el=-56, tilt=-46, yaw=84, lean=4, wf=4, y=-0.25, z=-0.3, k=1.3, r=0.2, u=0.75, f=1.3, gr=2.0, gl=0.2),
        12: dict(az=-8, el=34, tilt=-36, yaw=70, lean=-4, wf=-5, y=-0.08, z=-0.2, k=1.3, r=0.2, u=1.2, f=1.2, gr=1.6, gl=0.6, nod=-4),
        16: dict(az=-4, el=126, tilt=-28, yaw=80, lean=0, wf=-2, y=-0.15, z=-0.05, k=1.3, r=0.1, u=1.2, f=1.15, gr=1.9, gl=-0.2),
        20: dict(az=-4, el=208, tilt=-44, yaw=102, lean=10, wf=12, y=-0.72, z=0.1, k=1.1, r=0.0, u=0.65, f=1.3, gr=1.8, gl=-0.8, nod=3),
        23: dict(az=-4, el=284, tilt=-50, yaw=76, lean=8, wf=12, y=-0.8, z=-0.25, k=0.6, r=0.1, u=0.35, f=1.4, gr=0.8, gl=-1.4),
        25: dict(az=-26, el=352, tilt=-26, yaw=26, lean=4, wf=6, y=-0.5, z=-0.5, k=0.0, r=0.8, u=0.6, f=1.45, gr=-0.1, gl=-1.8),
        28: dict(az=-22, el=414, tilt=-4, yaw=-18, lean=0, wf=-8, ws=4, y=.05, z=-.55, k=-.3, r=1.3, u=1.8, f=.95, gr=-.3, la=130, le=-10, nod=-10),
        31: dict(az=-20, el=432, tilt=18, yaw=-36, wf=-12, ws=8, y=.22, z=-.5, k=-.3, r=1.7, u=2.05, f=.6, gr=-.3, la=150, le=-28, nod=-12),
        36: dict(az=-14, el=450, tilt=24, yaw=-40, wf=-13, ws=10, y=.22, z=-.48, k=-.2, r=1.7, u=2.1, f=.5, gr=-.2, la=140, le=-20),
        41: dict(az=0, el=502, tilt=18, yaw=-44, wf=-10, ws=8, y=.05, k=.4, r=1.3, u=2.2, f=.4, gr=.4, la=60, le=6, nod=-4),
        45: dict(az=0, el=548, tilt=16, yaw=-46, wf=-7, ws=6, y=-.15, z=-.3, k=1.2, r=1.4, u=2.0, f=.35, gr=1.2, la=45, le=8),
        51: dict(az=-4, el=620, tilt=34, yaw=-40, wf=-2, ws=2, y=-.3, z=-.15, k=1.3, r=1.7, u=1.3, f=.9, gr=1.3, la=60, le=-10, nod=0),
        58: dict(az=-10, el=716, tilt=36, yaw=-30, wf=2, ws=-2, y=-.3, z=0, k=1.3, r=1.7, u=.9, f=1.0, gr=1.3, la=80, le=-36),
        66: dict(az=-40, el=790, tilt=10, yaw=-20, wf=0, y=-.1, k=.8, r=1.9, u=.5, f=.85, gr=.8, la=80, le=-56),
        73: dict(az=-90, el=806, tilt=0, yaw=-16, y=-.02, k=.4, r=2.1, u=.2, f=.7),
    }, hl=((0, 0), (4, 1), (27, 0)),
        steps=[("left", 4, 12, -.5, .2, 30, .2), ("right", 12, 20, .5, 1.1, -40, .2), ("left", 17, 25, -.5, -1.2, 0, .3), ("right", 24, 31, .35, .9, -30, .05),
               ("right", 44, 53, .6, .9, -40, .2), ("left", 48, 58, -.55, -.6, 0, .2), ("right", 62, 70, *RF, .2), ("left", 67, 76, *LF, .15)],
        travel=[(14, 26, 1.9)], hits=(25,), after=(m1_1(), 45), heaves=[], home=dict(az=-90, el=806),
        marks=dict(windup=14, trail_on=21, trail_off=33, cancel=45, recover=48))


def m1_3():
    """Harrow. G06 and M300: one whirl flat over his head on one hand while the claw points at the foe, a hop with the chest
    thrown open and the crescent under his heels, and the chop: folded over the buried blade. Then the haul: he throws himself
    back and the shaft is drawn through both fists and on round his hip until it lies across the small of his back (M268)."""
    return Reaper("m1_3", 104, {
        0: dict(az=180, el=-8, tilt=0),
        4: dict(az=252, el=4, yaw=-38, wf=-6, ws=6, y=-.1, z=-.2, k=1.3, r=1.2, u=2.35, f=.3, gr=1.3, la=38, le=8),
        9: dict(az=392, el=8, yaw=-26, wf=-8, ws=8, y=.05, z=-.1, k=1.3, r=1.1, u=2.4, f=.2, la=26, le=8, nod=-3),
        15: dict(az=532, el=-4, yaw=-22, wf=-10, ws=4, y=-.45, z=.05, k=1.0, r=1.3, u=2.2, f=.1, gr=1.0, la=22, le=14),
        20: dict(az=540, el=-34, yaw=-16, wf=-24, ws=0, y=.75, z=0, k=.1, r=1.35, u=2.15, f=.25, gr=.1, la=14, le=22, ll=1.7, nod=-8, rk=.9, kra=190, kre=-30, krl=1.9, lk=.9, kla=0, kle=-18, kll=1.6),
        23: dict(az=540, el=-30, yaw=-14, wf=-28, y=1.15, z=-.05, k=0, r=1.35, u=2.15, f=.2, gr=0, la=10, le=24, rk=1, lk=1),
        26: dict(az=534, el=50, yaw=-8, wf=-4, y=.75, z=-.3, k=0, r=1.0, u=2.1, f=.9, gl=-1.0, rk=.8, lk=.8, nod=0),
        30: dict(az=512, el=168, yaw=-10, wf=38, y=-.7, z=-.2, k=-.1, r=.5, u=.6, f=1.5, gr=.6, gl=-1.1, rk=0, lk=0, nod=6, wp=0, wk=HEAD, wx=0, wy=.1, wz=-6.0, dig=1.2),
        33: dict(az=511, el=163, yaw=-10, wf=52, y=-.85, z=-.1, u=.75, nod=12, dig=1.2),
        38: dict(az=512, el=164, yaw=-14, wf=44, y=-.85, z=.05, k=.15, r=.5, u=.7, f=1.5, gr=.9, gl=-1.0, nod=8),
        45: dict(az=522, el=172, yaw=-24, wf=26, y=-.95, z=.2, k=.6, r=.4, u=.5, f=1.45, gr=1.2, gl=-1.0, dig=1.2, nod=6),
        50: dict(az=536, el=176, yaw=-66, wf=-16, y=-.7, z=.75, k=2.6, r=.3, u=.3, f=1.35, gr=2.7, gl=-.4, dig=0, nod=0),
        54: dict(az=500, el=178, yaw=-64, wf=-20, y=-.55, z=.75, k=2.6, r=1.3, u=.1, f=1.0, gr=2.8, gl=-1.0, la=100, le=0),
        58: dict(az=458, el=172, yaw=-34, wf=-10, y=-.35, z=.5, k=2.5, r=2.2, u=-.1, f=-.3, gr=2.6, la=100, le=-8),
        62: dict(az=437, el=168, yaw=-14, wf=-4, ws=4, y=-.3, z=.35, k=1.3, r=.2, u=-.2, f=-.95, gr=2.7, gl=-.9, la=120, le=-40),
        66: dict(az=430, el=168, yaw=-20, wf=-3, ws=5, y=-.36, z=.3, k=1.3, r=.2, u=-.2, f=-.95, gr=2.7, gl=-.9, nod=0),
        76: dict(az=430, el=166, yaw=-16, wf=-2, ws=4, y=-.28, z=.2, k=1.3, r=.2, u=-.2, f=-.95, gr=2.6, gl=-.9),
        84: dict(az=430, el=146, yaw=-10, y=-.15, k=1.9, r=2.2, u=.1, f=-.3, gr=2.0),
        93: dict(az=440, el=110, yaw=-16, y=-.05, k=.9, r=2.15, u=.25, f=.5, gr=.9),
    }, hl=((0, 0), (28, 1), (53, 0), (60, 1), (78, 0)),
        steps=[("left", 2, 10, -.5, -.7, 0, .25), ("right", 8, 16, .55, .5, -30, .15), ("left", 17, 29, -.7, -1.15, 0, 0), ("right", 17, 30, .75, .95, -40, 0),
               ("left", 43, 51, -.45, -.9, 0, .15), ("right", 43, 50, .6, 2.1, -70, .2), ("right", 76, 86, *RF, .2), ("left", 84, 94, *LF, .2)],
        travel=[(17, 30, 2.2), (44, 51, -.8)], hits=(30, 50), after=(m1_2(), 45), heaves=[(62, 76, .06)], home=dict(az=450, el=94),
        edge={30: (0, -88), 36: (0, -88), 42: (0, -88), 48: (0, -88), 63: (70, 88), 70: (70, 88), 80: (80, 88)},
        marks=dict(windup=14, trail_on=25, bite=30, trail_off=57, cancel=66, recover=68))


def m1_4():
    """Widow's Turn. T12 (M266-M272) and G13: he spins up on his toes with the shaft locked across his back, it comes off his
    hip and runs out to the very end of the shaft, body laid nearly flat against it. As it dies the left hand takes it over
    and he sinks into a lunge with that arm straight out behind him (M311-M315)."""
    return Reaper("m1_4", 100, {
        0: dict(az=-110, el=12),
        5: dict(az=-148, el=7, yaw=-58, lean=10, ws=0, y=-0.3, z=0.1, u=-0.15, f=-0.95, r=0.2, k=1.3, gr=2.7, gl=-0.9, nod=3),
        11: dict(az=-50, el=6, yaw=40, lean=4, wf=0, y=0.04, z=-0.1, rk=0.5, kra=180, kre=-70),
        17: dict(az=110, el=6, yaw=200, lean=4, y=0.1, z=-0.2, u=-0.1, f=-0.95, r=0.2, rk=0.7, kra=180, kre=-50, krl=2.0),
        22: dict(az=206, el=4, yaw=304, lean=10, y=0, k=1.9, r=1.6, u=-0.1, f=-0.7, gr=2.2, gl=-0.9, rk=0.2),
        27: dict(az=244, el=-2, yaw=350, lean=14, y=-0.55, z=-0.1, k=1.2, r=2.7, u=0.2, f=-0.5, gr=1.2, la=30, le=0, nod=2),
        32: dict(az=262, el=-4, yaw=366, lean=16, ws=4, y=-0.85, z=-0.25, k=0.2, r=3.0, u=0.4, f=-0.1, gr=0.2, la=60, le=6),
        35: dict(az=290, el=-3, yaw=386, lean=18, ws=10, y=-0.8, z=-0.45, k=-0.8, r=3.0, u=0.6, f=0.6, gr=-0.8, la=100, le=10),
        38: dict(az=334, el=0, yaw=410, lean=16, ws=24, y=-0.6, z=-0.5, k=-1.3, r=2.3, u=0.6, f=1.5, gr=-1.3, la=130, le=14),
        41: dict(az=424, el=5, yaw=450, lean=14, ws=24, y=-0.5, z=-0.45, k=-1.2, r=1.0, u=0.6, f=1.7, gr=-1.2, la=150, le=14),
        46: dict(az=494, el=8, yaw=440, lean=12, ws=8, y=-0.45, z=-0.25, k=0.3, r=-1.0, u=0.6, f=1.45, gr=-0.5, gl=0.9, la=80, le=0),
        51: dict(az=524, el=4, yaw=384, lean=14, ws=0, wf=6, y=-0.62, z=-0.2, k=0.6, r=-2.9, u=0.55, f=-0.35, gl=0.6, ra=-20, re=0, rl=1.5),
        55: dict(az=530, el=2, yaw=376, lean=16, wf=8, y=-0.72, z=-0.25, k=0.5, r=-3.0, u=0.6, f=-0.5, gl=0.5, ra=-16, re=4),
        61: dict(az=546, el=3, yaw=384, lean=12, wf=2, ws=-6, y=-0.5, z=-0.1, k=0.5, r=-3.0, u=0.6, f=-0.5, gl=0.5, ra=-34, re=-2, rl=1.7),
        67: dict(az=556, el=8, yaw=374, lean=8, wf=-2, ws=-4, y=-0.38, z=0, k=0.6, r=-2.9, u=0.5, f=-0.6, gl=0.6, ra=-50, re=-12),
        74: dict(az=570, el=4, yaw=356, lean=4, wf=2, y=-.5, z=-.1, k=1.0, r=-2.4, u=.1, f=-.6, gl=.9, ra=-60, re=-30),
        79: dict(az=616, el=2, yaw=348, lean=2, y=-.3, k=1.3, r=0, u=-.2, f=-1.0, gl=.8, gr=1.6),
        85: dict(az=650, el=18, yaw=344, lean=0, y=-.15, k=1.4, r=2.2, u=-.1, f=-.2, gr=1.4, la=90, le=-50),
        93: dict(az=630, el=70, y=-.05, k=.6, r=2.1, u=.2, f=.6, gr=.6),
    }, hr=((0, 1), (47, 0), (77, 1)), hl=((0, 1), (19, 0), (45, 1), (81, 0)),
        steps=[("left", 1, 7, -.5, -.6, 20, .15), ("right", 7, 22, .5, -.5, 0, 0), ("left", 18, 26, -.6, -1.3, 10, .2), ("right", 22, 29, .9, 1.1, -40, .15),
               ("left", 31, 37, -.6, -1.4, 20, .2), ("right", 34, 44, .7, 1.3, -50, .15), ("right", 68, 78, *RF, .25), ("left", 74, 86, *LF, .25)],
        travel=[(24, 38, 1.8)], hits=(38,), after=(m1_3(), 66), heaves=[(50, 70, .1)], home=dict(yaw=344, az=630),
        edge={2: (70, 88), 10: (130, 88), 16: (280, 88), 54: (890, 88), 64: (890, 88), 74: (930, 88), 80: (976, 88)},
        marks=dict(windup=8, trail_on=24, trail_off=45, cancel=60, recover=62))


def m1_5():
    """Last Rites. G09 and G06: the blade is wound in under him until he is a ball round it, M172-M185 rolls it up through a
    whole wheel as he steps, he leaves the floor and hangs bent back with the crescent at his heels, and comes down through
    it: buried, held, his whole weight on the shaft. Then it is torn out, wheels beside him, goes round behind his back from
    hand to hand (M209-M214) and the butt is set down."""
    return Reaper("m1_5", 126, {
        0: dict(az=-10, el=-182),
        6: dict(az=-14, el=-150, tilt=-30, yaw=60, lean=20, wf=10, y=-0.8, z=-0.1, k=0.9, r=-0.3, u=0.25, f=1.35, gr=-0.5, gl=1.5, nod=8, ra=40, re=-10),
        12: dict(az=-8, el=-84, tilt=-52, yaw=82, lean=24, wf=10, y=-0.8, z=0, k=1.3, r=0, u=0.4, f=1.35, gr=0.3, gl=2.0, nod=12),
        17: dict(az=-4, el=-6, tilt=-40, yaw=66, lean=6, wf=2, y=-0.4, z=-0.2, k=1.3, r=0.1, u=0.9, f=1.3, gr=2.0, gl=0.6, nod=0),
        22: dict(az=0, el=86, tilt=-20, yaw=34, lean=0, wf=-4, y=-.3, z=-.3, k=1.2, r=1.0, u=1.5, f=1.1, gr=1.3, gl=-.2, nod=-4, la=30, le=0),
        27: dict(az=0, el=170, tilt=-6, yaw=4, wf=-4, y=-.35, z=-.2, k=.8, r=1.35, u=2.1, f=.4, gr=.8, la=16, le=18, ll=1.7),
        33: dict(az=0, el=208, tilt=0, yaw=-8, wf=-26, y=1.3, z=-.2, k=.1, r=1.3, u=2.15, f=.15, gr=.1, la=12, le=26, nod=-8, rk=1, kra=190, kre=-20, krl=1.9, lk=1, kla=170, kle=-45, kll=1.9),
        39: dict(az=0, el=216, yaw=-10, wf=-36, y=1.9, z=-.15, k=0, r=1.3, u=2.15, f=.05, gr=0, kre=-8, kle=-30),
        42: dict(az=-10, el=150, yaw=-20, wf=-10, y=1.5, z=-.3, r=1.2, u=2.2, f=.6, gl=-1.2, rk=.9, lk=.9, nod=0),
        46: dict(az=-28, el=16, yaw=-44, wf=30, y=-1.1, z=-.4, k=-.2, r=.0, u=.7, f=1.5, gr=.5, gl=-1.2, rk=0, lk=0, nod=8, dig=1.4),
        50: dict(az=-30, el=21, yaw=-50, wf=40, y=-1.42, z=-.35, u=.65, nod=16, dig=1.4),
        57: dict(az=-30, el=20, yaw=-50, wf=37, y=-1.34, z=-.28, k=-.1, r=.0, u=.7, f=1.5, gr=.6, gl=-1.1, nod=8, dig=1.4),
        65: dict(az=-31, el=23, yaw=-54, wf=10, y=-1.15, z=.15, k=.45, r=.0, u=.55, f=1.45, gr=1.1, gl=-.7, nod=0, dig=1.4),
        72: dict(az=-30, el=26, yaw=-58, wf=-10, y=-1.05, z=.55, k=1.0, r=.0, u=.45, f=1.4, gr=1.6, gl=-.3, nod=0, dig=1.4),
        78: dict(az=-20, el=42, yaw=-18, wf=8, y=-.9, z=.1, k=.4, r=.4, u=.9, f=1.4, gr=1.0, gl=-.8, nod=0, dig=.9),
        83: dict(az=0, el=100, tilt=10, yaw=-50, wf=-12, y=-.2, z=.2, k=1.1, r=.9, u=1.7, f=.9, gr=1.2, dig=0, la=60, le=0, nod=-6),
        88: dict(az=0, el=186, tilt=30, yaw=-66, wf=-6, y=-.2, z=.1, k=1.3, r=.9, u=1.4, f=1.2, gr=1.3, la=70, le=6),
        94: dict(az=0, el=300, tilt=42, yaw=-54, wf=0, y=-.3, z=0, k=1.3, r=.9, u=1.1, f=1.3, gr=1.3, la=60, le=0, nod=0),
        99: dict(az=0, el=392, tilt=50, yaw=-20, wf=0, y=-.25, k=1.3, r=1.5, u=.7, f=1.1, gr=1.3, la=90, le=-20),
        103: dict(az=-40, el=366, tilt=20, yaw=20, y=-.2, k=1.4, r=2.3, u=.1, f=.1, gr=1.5, gl=-.4),
        107: dict(az=-62, el=360, tilt=0, yaw=34, lean=4, y=-.25, k=1.2, r=.3, u=-.2, f=-1.05, gr=2.3, gl=-.6),
        111: dict(az=-46, el=356, yaw=14, lean=4, y=-.25, k=.6, r=-2.2, u=.1, f=-.75, gl=.6, ra=-50, re=-30),
        115: dict(az=-30, el=400, yaw=0, lean=0, y=-.15, k=.6, r=-.9, u=.5, f=1.3, gr=-.1, gl=.9),
        119: dict(az=-78, el=438, yaw=-14, y=-.02, k=.4, r=1.3, u=.4, f=1.2, gr=.4, gl=1.3),
        123: dict(az=-90, el=446, yaw=-17, y=-.1, k=.35, r=2.1, u=.05, f=.74),
    }, hr=((0, 0), (5, 1), (109, 0), (114, 1)), hl=((0, 1), (20, 0), (44, 1), (80, 0), (105, 1), (118, 0)),
        steps=[("left", 4, 11, -.45, -.2, 30, .15), ("right", 13, 22, .5, -.9, 0, .25), ("left", 20, 28, -.5, .1, 10, .2), ("right", 27, 46, .8, 1.55, -70, 0), ("left", 28, 46, -.6, -1.75, 0, 0),
               ("left", 76, 84, -.5, -.9, 0, .2), ("right", 80, 88, .6, 1.0, -50, .2), ("right", 98, 106, .55, .5, -20, .2), ("left", 103, 111, -.55, -.5, 10, .15),
               ("right", 110, 118, *RF, .15), ("left", 115, 123, *LF, .12)],
        travel=[(13, 24, 1.0), (28, 46, 2.4)], hits=(46,), after=(m1_4(), 60), heaves=[(50, 60, .05)], home=dict(az=-90, el=446),
        edge={46: (0, -88), 52: (0, -88), 60: (0, -88), 68: (0, -88), 74: (0, -88), 106: (-62, 88), 110: (-20, 88)},
        marks=dict(windup=27, trail_on=41, trail_off=55, cancel=71, recover=76))


# ---------------------------------------------------------------- in the air
def air1():
    """Hanging Moon. air_spin_01 of the mocap: two whole turns of the body with the scythe out at the end of one arm, the
    other arm against it and the legs split; M187-M190: the second turn goes up over his head about the middle of the shaft."""
    return Reaper("air1", 57, {
        0: dict(y=0),
        4: dict(az=-120, el=36, yaw=-40, lean=8, ws=-6, y=.1, k=.5, r=1.0, u=.7, f=1.15, gr=.5, rk=1, kra=10, kre=-24, krl=1.7, lk=1, kla=180, kle=-50, kll=2.0, la=40, le=0),
        9: dict(az=-170, el=12, yaw=-84, lean=14, ws=-10, y=.3, k=.1, r=1.2, u=.7, f=1.2, gr=.1, la=60, le=10),
        15: dict(az=40, el=-8, yaw=116, lean=16, ws=-14, y=.5, k=-.7, r=2.7, u=.6, f=.5, gr=-.7, kre=-10, kle=-32, la=95, le=12),
        22: dict(az=332, el=0, yaw=398, lean=16, ws=12, y=.6, k=-1.2, r=2.6, u=.55, f=1.0, gr=-1.2, la=110, le=16, kra=0, kre=-4, kla=180, kle=-26),
        27: dict(az=470, el=10, yaw=520, lean=10, ws=14, y=.55, k=-.4, r=2.5, u=1.0, f=.7, gr=-.3, la=110, le=10),
        32: dict(az=640, el=14, yaw=620, lean=0, ws=6, y=.45, k=1.3, r=1.4, u=2.3, f=.3, gr=1.3, la=80, le=-10, kra=180, kre=-40, kla=0, kle=-30),
        39: dict(az=880, el=10, yaw=690, lean=-4, ws=8, y=.25, k=1.3, r=1.3, u=2.35, f=.2, la=70, le=-16, kre=-55, kle=-45),
        46: dict(az=988, el=44, yaw=712, lean=0, ws=2, y=0, k=.9, r=1.8, u=1.2, f=.7, gr=.9, rk=.5, lk=.5, la=70, le=-40),
        52: dict(az=994, el=78, yaw=706, y=-.1, k=.45, r=2.1, u=.25, f=.72, rk=0, lk=0),
    }, hl=((0, 0),), hits=(22,), home=dict(yaw=704, az=990), marks=dict(windup=8, spin=9, trail_on=9, trail_off=42, cancel=28, recover=44))


def air2():
    """Gravefall. Fly_Down (117.6-120.0 s): forward over his own head with the shaft wheeling round him, a dead stop bent
    back like a bow with the free claw on the foe, then the fall, and he sits on his heels behind the sunken blade with one
    fist on the shaft and the other on the floor."""
    return Reaper("air2", 81, {
        0: dict(az=0, el=88, y=.1),
        5: dict(el=34, tilt=8, yaw=-12, wf=56, y=1.2, k=1.2, r=0.7, u=0.6, f=1.1, gr=1.5, gl=0.3, rk=1, kra=0, kre=-4, krl=1.45, lk=1, kla=0, kle=-26, kll=1.45),
        11: dict(el=-128, tilt=10, yaw=-10, wf=205, y=2.2, k=1.2, r=0.7, u=0.6, f=1.3, gr=1.5, gl=0.4),
        17: dict(el=-344, tilt=4, yaw=-16, wf=338, y=1.95, k=0.8, r=0.9, u=1.3, f=1.0, gr=0.8, kra=180, kre=-50, krl=1.9, kla=0, kle=-20, la=20, le=20),
        22: dict(el=-496, tilt=0, yaw=-22, wf=326, y=1.8, z=.1, k=0, r=1.35, u=2.15, f=.3, gr=0, kra=180, kre=-24, kla=180, kle=-50, kll=1.8, la=10, le=24, ll=1.75, nod=-6),
        27: dict(el=-508, yaw=-24, wf=321, y=1.85, z=.1, r=1.35, u=2.15, f=.2, kre=-14),
        31: dict(el=-610, az=-16, yaw=-14, wf=366, y=.9, z=-.2, r=1.2, u=2.0, f=.9, rk=.8, lk=.8, nod=0),
        34: dict(el=-698, az=-22, yaw=-18, wf=414, y=-0.72, z=-0.2, k=-0.3, r=1.1, u=1.3, f=1.35, gr=-0.3, rk=0, lk=0, la=36, le=-20, ll=1.9, nod=6, dig=1.3),
        38: dict(el=-694, yaw=-20, wf=428, y=-0.85, z=-0.1, u=1.5, f=1.25, la=24, le=-8, ll=1.9, nod=-8, dig=1.3),
        46: dict(el=-694, az=-22, yaw=-20, wf=412, y=-0.8, z=0, k=0.1, r=1.0, u=1.35, f=1.3, gr=0.1, la=30, le=-14, nod=-6, dig=1.3),
        53: dict(el=-688, az=-24, yaw=-30, wf=354, y=-1.0, z=.45, k=.8, r=.9, u=.7, f=1.35, gr=.8, la=70, le=-10, nod=0, dig=1.3),
        59: dict(el=-600, az=-30, yaw=-34, wf=350, y=-0.1, z=0.2, k=1.2, r=1.4, u=1.8, f=0.9, gr=1.2, la=80, le=6, dig=0),
        66: dict(el=-446, az=-40, yaw=-30, wf=358, y=0.0, z=0, k=1.3, r=2.0, u=1.9, f=0.9, gr=1.3, la=80, le=-16),
        71: dict(el=-330, az=-70, yaw=-20, y=-0.12, k=1.0, r=2.3, u=1.2, f=1.0, gr=1.0, la=70, le=-44),
        76: dict(el=-278, az=-86, y=-.1, k=.45, r=2.05, u=.2, f=.8),
    }, hl=((0, 0), (3, 1), (13, 0)), steps=[("left", 20, 34, -.6, -1.2, 10, 0), ("right", 20, 34, .7, 1.1, -40, 0), ("left", 51, 60, *LF, .2), ("right", 57, 67, *RF, .2)],
        hits=(34,), home=dict(wf=359, az=-90, el=-274), edge={34: (-22, -88), 40: (-22, -88), 48: (-22, -88)},
        marks=dict(spin=4, trail_on=6, windup=16, trail_off=40, cancel=42, recover=56))


# ---------------------------------------------------------------- the abilities
def q():
    """Widow's Crescent. M187-M189: the scythe goes round over his head on one straight arm, the trunk bent away under it;
    M228-M239: it sinks behind him, feet together, and is ripped up across the foe with the legs thrown wide, and the edge
    flies off. M190-M208: what is left of the swing leaves his hand, turns once in front of the raised claw and is caught."""
    return Reaper("q", 90, {
        5: dict(az=-60, el=48, yaw=-34, ws=8, y=-.05, k=1.1, r=1.3, u=1.7, f=.7, gr=1.1, la=60, le=-10, nod=-3),
        9: dict(az=60, el=26, yaw=-14, ws=22, wf=-8, y=0.08, k=1.3, r=1.35, u=2.25, f=0.3, gr=1.3, la=100, le=-34),
        14: dict(az=230, el=-16, yaw=6, ws=24, wf=-8, y=0.12, r=1.3, u=2.3, f=0.25, la=110, le=-40),
        19: dict(az=420, el=20, yaw=-16, ws=16, wf=-2, y=-0.1, k=1.0, r=1.35, u=2.2, f=0.3, gr=1.0, gl=-0.8),
        24: dict(az=556, el=-12, yaw=-96, ws=0, wf=8, lean=10, y=-0.55, z=0.25, k=0.5, r=0.5, u=0.5, f=1.25, gr=1.2, gl=-1.1, nod=4),
        26: dict(az=590, el=-14, yaw=-84, y=-0.65, z=0.15, k=0.3, gr=0.8, gl=-1.3),
        30: dict(az=700, el=8, yaw=24, wf=4, lean=2, y=-0.42, z=-0.5, k=-0.8, r=1.0, u=0.75, f=1.55, gr=-0.8, gl=-2, nod=0),
        34: dict(az=826, el=44, yaw=76, wf=-10, ws=-10, lean=0, y=-0.15, z=-0.5, k=-1.0, r=0.6, u=1.35, f=1.4, gr=-1.0, la=-150, le=-24, ll=1.7, nod=-6),
        38: dict(az=850, el=58, yaw=82, wf=-12, ws=-12, y=-0.15, k=-0.3, r=0.7, u=1.6, f=1.2, gr=-0.3, la=-155, le=-28),
        42: dict(az=880, el=84, yaw=50, wf=-6, ws=-4, y=-0.22, z=-0.4, k=0.9, r=1.3, u=1.8, f=1.0, gr=0.9, wp=0, wk=1.3, wx=0.6, wy=2.4, wz=-2.0, la=-170, le=-30, lk=0),
        45: dict(az=900, el=110, wp=1, wx=0.7, wy=3.2, wz=-2.3, lk=0.4, kla=0, kle=-45, kll=1.7, y=0),
        51: dict(az=900, el=250, yaw=10, wf=-4, ws=8, y=0.06, z=-0.2, wp=1, wx=0.9, wy=3.6, wz=-2.1, ra=-10, re=44, rl=1.7, la=100, le=-10, nod=-10, lk=0.7, kla=10, kle=-38, kll=1.7),
        57: dict(az=900, el=390, yaw=-10, wp=1, wx=1.3, wy=2.7, wz=-1.8, ra=-6, re=34, rl=1.75, lk=0.5, y=0.04),
        60: dict(az=900, el=430, yaw=-14, wp=0, k=1.2, r=1.7, u=1.1, f=1.2, gr=1.2, y=-0.05, wf=0, la=90, le=-30, nod=-4, lk=0.15),
        66: dict(az=880, el=462, yaw=-22, wf=2, ws=-4, y=-0.12, k=1.1, r=1.9, u=0.6, f=1.1, gr=1.1, la=80, le=-50, nod=0, lk=0),
        76: dict(az=990, el=452, yaw=-16, y=-.08, z=0, k=.5, r=2.1, u=.2, f=.75, gr=.5),
    }, hr=((0, 1), (43, 0), (60, 1)), hl=((0, 0), (21, 1), (31, 0)),
        steps=[("left", 6, 13, -.4, -.2, 0, .15), ("right", 17, 24, .35, .5, -50, .2), ("left", 23, 30, -.45, -1.1, 0, .3), ("right", 26, 33, .55, .75, -60, .05),
               ("right", 42, 51, .6, .9, -40, .2), ("left", 44, 64, *LF, 0), ("right", 68, 78, *RF, .2)],
        travel=[(24, 31, 1.6)], hits=(30,), marks=dict(windup=11, trail_on=12, trail_off=38, toss=44, catch=60, recover=52), home=dict(az=990, el=446))


def e():
    """Gravepull. The butt is stamped in and the scythe stands by itself and turns; he goes down behind it with both claws in
    the ground and tears them up over his head (M199-M205 for the empty hands). He snatches it on the turn, one whole reap low
    round him, and as it comes past the foe he throws himself back and the shaft runs in through his fists."""
    return Reaper("e", 110, {
        4: dict(az=-60, el=84, yaw=-20, y=.08, k=.6, r=1.5, u=.9, f=1.1, gr=.6, gl=-.4, wx=.9, wz=-1.9, wy=-2.2, wp=0),
        10: dict(az=-60, el=90, yaw=-10, wf=8, y=-.55, wp=1, wy=-3.25, dig=.4, gr=1.0, gl=-.3, nod=4),
        13: dict(wp=1, wf=10, y=-.5, gr=1.0),
        18: dict(wp=1, yaw=4, wf=34, y=-.95, z=.45, ra=-8, re=-62, rl=1.9, la=8, le=-62, ll=1.9, nod=14),
        25: dict(wp=1, yaw=4, wf=38, y=-1.15, z=.45, ra=-6, re=-70, rl=1.9, la=6, le=-70, ll=1.9, nod=16),
        30: dict(wp=1, yaw=2, wf=-10, y=-.1, z=.35, ra=-34, re=52, rl=1.85, la=34, le=52, ll=1.85, nod=-10),
        34: dict(wp=1, wf=-16, y=.06, z=.4, ra=-44, re=58, la=44, le=58, nod=-14),
        41: dict(wp=1, wf=-14, y=0, z=.35, ra=-40, re=54, la=40, le=54, nod=-12),
        47: dict(wp=.9, az=-90, el=86, yaw=-40, wf=0, y=-.4, z=.1, k=1.4, r=1.3, u=.7, f=1.2, gr=1.5, gl=-.6, la=20, le=0, nod=0, dig=.3),
        51: dict(wp=0, az=-150, el=34, yaw=-92, wf=6, lean=8, y=-0.5, z=0.3, k=0.9, r=0.6, u=0.8, f=1.2, gr=1.3, gl=-0.9, dig=0),
        55: dict(az=-178, el=7, yaw=-112, wf=8, lean=14, y=-0.8, z=0.3, k=0.4, r=0.5, u=0.4, f=1.3, gr=1.0, gl=-1.2),
        58: dict(az=-128, el=-4, yaw=-70, lean=16, y=-0.82, z=0, k=-0.2, r=0.8, u=0.3, f=1.45, gr=0.2, gl=-1.7),
        62: dict(az=-26, el=-3, yaw=22, wf=10, lean=10, y=-0.8, z=-0.5, k=-1.1, r=1.0, u=0.3, f=1.6, gr=-1.1, la=-170, le=10, ll=1.7),
        66: dict(az=70, el=0, yaw=92, wf=0, lean=8, y=-0.65, z=-0.2, k=-0.2, r=0.8, u=0.3, f=1.5, gr=-0.1, gl=-1.0, la=150, le=0),
        71: dict(az=212, el=4, yaw=196, wf=-4, lean=8, y=-0.35, z=0.2, k=1.4, r=0.5, u=0.4, f=1.2, gr=1.8, gl=-0.6),
        77: dict(az=296, el=12, yaw=296, wf=-14, lean=-8, y=-0.4, z=0.6, k=2.2, r=0.8, u=0.5, f=1.25, gr=2.6, gl=0.2, nod=2),
        84: dict(az=306, el=16, yaw=310, wf=-12, lean=-9, y=-0.34, z=0.65, k=2.2, r=0.9, u=0.5, f=1.25, gr=2.6, gl=0.2, nod=-4),
        94: dict(az=290, el=50, yaw=338, wf=-4, lean=0, y=-0.2, z=0.2, k=1.2, r=1.6, u=0.5, f=1.1, gr=1.2, la=70, le=-40, nod=0),
        102: dict(az=272, el=80, yaw=343, wf=-1, y=-.1, z=0, k=.5, r=2.1, u=.15, f=.75, gr=.5),
    }, hr=((0, 1), (13, 0), (46, 1)), hl=((0, 0), (2, 1), (12, 0), (49, 1), (60, 0), (69, 1), (88, 0)),
        steps=[("right", 3, 10, .6, .5, -30, .2), ("left", 12, 19, -.8, .1, 20, .2), ("right", 12, 20, .9, .9, -30, .2), ("right", 44, 52, .6, 1.1, -60, .2), ("left", 50, 56, -.5, -.7, 0, .15),
               ("left", 56, 62, -.5, -1.3, 0, .25), ("right", 60, 68, 1.0, .8, 20, .2), ("left", 66, 73, -1.0, .6, 0, .2), ("right", 70, 77, .8, 1.5, -50, .25), ("left", 74, 80, -.6, -1.2, 0, .1),
               ("left", 88, 97, *LF, .2), ("right", 92, 102, *RF, .2)],
        hits=(30, 62), heaves=[(77, 90, .07)], home=dict(yaw=344, az=270, el=86),
        edge={10: (100, 0), 16: (150, 0), 22: (215, 0), 28: (290, 0), 34: (370, 0), 40: (430, 0), 46: (460, 0), 78: (60, 80), 84: (60, 80)},
        marks=dict(stamp=10, windup=15, trail_on=56, trail_off=69, recover=80))


def r():
    """Withering Hex. The scythe is swung up and the butt driven in with his weight on it. He leaves the floor and flies once
    round the shaft at the end of one arm with the other claw in the dust; lands behind it, and with both fists pulls it and
    the hex up over his head, on his toes."""
    rows = {
        5: dict(az=-66, el=16, yaw=-20, y=0.2, k=1.1, r=2.0, u=1.6, f=1.1, gr=1.1, wp=0, wx=0, wy=-1.0, wz=-1.6, nod=-3, la=60, le=-10),
        9: dict(az=-60, el=-92, yaw=-22, wf=-4, y=0.6, k=1.3, r=1.9, u=1.8, f=1.0, gr=1.3, la=70, le=10, rk=0.3, kra=180, kre=-60, krl=2.0, lk=0.2, kla=0, kle=-50, kll=1.9),
        13: dict(az=-60, el=-196, yaw=-16, wf=-8, y=0.65, k=0.9, r=1.5, u=2.0, f=0.9, gr=0.9, la=30, le=20, rk=0.7, kre=-50, lk=0.6, kle=-30),
        17: dict(az=-60, el=-262, yaw=-8, wf=-10, y=.6, k=.2, r=.4, u=2.1, f=.9, gr=.8, gl=-.6),
        24: dict(az=-60, el=-270, yaw=0, wf=26, y=-0.9, z=0, wp=1, wy=-3.5, rk=0, lk=0, gr=1.9, gl=0.6, dig=0.7, nod=8),
        28: dict(wp=1, y=-1.0, wf=26, lean=0, gr=1.9, gl=0.6, dig=0.7),
        31: dict(wp=1, y=-0.2, wf=0, lean=-20, rk=0.6, lk=0.6, kra=-90, kre=-60, krl=2.1, kla=-80, kle=-64, kll=2.1, gr=1.6, la=150, le=-50, ll=1.9, nod=0),
        36: dict(wp=1, y=0.1, lean=-52, side=14, rk=1, lk=1, kre=-18, kle=-34, gr=1.5, la=165, le=-38, ll=2.0, x=0, kra=-104, kla=-84),
        44: dict(wp=1, y=0.2, lean=-58, side=12, kre=-6, kle=-26, gr=1.5, kra=-110, kla=-84),
        52: dict(wp=1, y=0.0, lean=-40, side=6, kre=-34, kle=-50, gr=1.4, la=160, le=-44, kra=-110, kla=-90),
        57: dict(wp=1, az=-60, el=-270, yaw=360, wf=10, lean=0, side=0, x=0, z=0.1, y=-0.75, rk=0, lk=0, gr=1.0, gl=-0.5, dig=0.7, nod=8),
        61: dict(wp=1, wf=20, y=-0.95, z=0.05, gr=0.8, gl=-0.9, wy=-3.5, dig=0.7, nod=12),
        66: dict(wp=0, az=-60, el=-272, yaw=356, wf=-10, y=0.18, z=0.2, k=-0.2, r=0.3, u=2.1, f=0.75, gr=0.3, gl=-1.2, dig=0, nod=-14, wy=-1.0),
        70: dict(az=-60, el=-273, yaw=354, wf=-14, y=0.24, k=-0.3, r=0.3, u=2.2, f=0.65, gr=0.2, gl=-1.3, nod=-16),
        75: dict(az=-50, el=-290, yaw=350, wf=-12, y=0.16, z=0.2, k=0.4, r=1.45, u=2.25, f=1.0, gr=0.4, la=30, le=30, nod=-10),
        81: dict(az=70, el=-336, yaw=338, wf=-6, ws=10, y=-0.05, z=0.15, k=1.3, r=1.5, u=2.35, f=0.3, gr=1.3, la=80, le=-14, nod=-4),
        88: dict(az=230, el=-352, yaw=322, wf=-2, ws=12, y=-0.2, z=0.1, k=1.3, r=1.55, u=2.5, f=0.25, la=100, le=-30, nod=0),
        95: dict(az=390, el=-350, yaw=336, ws=4, y=-0.14, z=0.05, k=1.2, r=1.5, u=2.45, f=0.4, gr=1.2, la=90, le=-40),
        103: dict(az=580, el=-318, yaw=348, wf=-1, ws=0, y=-0.08, z=0, k=0.9, r=1.9, u=1.1, f=0.7, gr=0.9, la=70, le=-46),
        111: dict(az=628, el=-280, yaw=344, y=-0.08, z=0, k=0.45, r=2.1, u=0.2, f=0.75, gr=0.45),
    }
    for f, v in circled(30, 56, 1, 1.6, (0, -1.6), yaw=0).items():
        rows[f] = {**rows.get(f, {}), **v}
    return Reaper("r", 118, rows, hl=((0, 0), (15, 1), (30, 0), (56, 1), (72, 0)),
                  steps=[("left", 12, 24, -.7, -.9, 10, 0), ("right", 12, 24, .7, 1.0, -30, 0), ("left", 34, 56, -.6, -.5, 10, 0), ("right", 34, 57, .6, .9, -30, 0),
                         ("right", 62, 67, .5, .6, -30, .05), ("right", 88, 97, .6, .6, -40, .2), ("left", 92, 101, *LF, .2), ("right", 102, 111, *RF, .15)],
                  hits=(24, 66), home=dict(yaw=344, az=630, el=-274),
                  edge={0: OVER, 20: (100, 0), 30: (180, 0), 36: (262, 0), 42: (344, 0), 48: (428, 0), 54: (480, 0), 62: (460, 0), 70: (462, 0)},
                  marks=dict(windup=8, circle=30, trail_on=32, trail_off=57, windup2=58, recover=84))


def c():
    """Soul Sip. Wound up to his left with his back half turned (M219-M220), one backhand as far as arm and shaft reach, the
    body opening after it until he is one line from the trailing claw to the crescent; it rolls on over the nape of his neck
    (M300-M311) and lies there, head thrown back, the claw with what it opened at his mouth."""
    return Reaper("c", 104, {
        5: dict(az=-40, el=76, yaw=10, wf=-2, y=0, k=.7, r=.8, u=1.1, f=1.2, gr=1.3, gl=-.6),
        10: dict(az=110, el=44, yaw=72, wf=2, lean=6, y=-0.3, z=0.1, k=0.6, r=0.0, u=0.9, f=1.25, gr=1.2, gl=-1.0),
        17: dict(az=158, el=12, yaw=112, wf=8, lean=14, y=-0.68, z=0.25, k=0.4, r=-0.2, u=0.6, f=1.3, gr=0.9, gl=-1.2, nod=4),
        21: dict(az=166, el=8, yaw=116, wf=9, lean=16, y=-0.74, z=0.25),
        25: dict(az=96, el=2, yaw=52, lean=12, y=-0.72, z=-0.2, k=-0.3, r=0.8, u=0.5, f=1.5, gr=-0.3, gl=-1.6),
        28: dict(az=22, el=2, yaw=-8, wf=10, lean=6, y=-0.62, z=-0.5, k=-1.2, r=1.4, u=0.55, f=1.7, gr=-1.2, la=110, le=8, ll=1.7, nod=0),
        32: dict(az=-84, el=10, yaw=-62, wf=6, ws=-10, lean=2, y=-0.5, z=-0.5, k=-1.3, r=2.5, u=0.7, f=1.4, gr=-1.3, la=128, le=12),
        36: dict(az=-116, el=20, yaw=-74, wf=2, ws=-10, y=-0.36, z=-0.4, k=-0.9, r=2.5, u=0.9, f=1.3, gr=-0.9, la=130, le=8),
        41: dict(az=-122, el=18, yaw=-44, wf=-2, ws=0, y=-0.3, z=-0.2, k=1.2, r=1.45, u=2.35, f=0.1, gr=1.2, la=60, le=0),
        46: dict(az=-98, el=8, yaw=-8, wf=34, y=-0.28, z=0, k=1.3, r=0.1, u=1.22, f=-0.86, gr=3.1, gl=-0.8, la=40, le=-10, ll=1.8, nod=16),
        52: dict(az=-92, el=7, yaw=-4, wf=-2, y=-0.06, r=0.1, u=1.2, f=-0.86, gr=3.1, la=10, le=26, ll=1.2, nod=10),
        58: dict(az=-104, el=12, yaw=-14, wf=-17, ws=-5, y=0.05, k=1.3, r=0.1, u=1.2, f=-0.86, gr=3.0, la=4, le=42, ll=1.05, nod=28),
        65: dict(az=-96, el=3, yaw=-6, wf=-8, ws=3, y=-.06, k=1.35, r=.3, u=1.22, f=-.86, gr=2.9, la=10, le=30, ll=1.15, nod=8),
        71: dict(az=-98, el=-4, yaw=-22, wf=-2, ws=6, y=-.16, k=1.6, r=2.2, u=1.3, f=-.2, gr=1.7, la=60, le=-10, ll=1.8, nod=0),
        78: dict(az=-74, el=-84, yaw=-28, ws=4, y=-0.16, k=1.3, r=2.2, u=1.75, f=0.9, gr=1.3, la=80, le=-10),
        85: dict(az=-70, el=-190, yaw=-22, ws=0, y=-.12, k=1.2, r=2.0, u=1.3, f=1.0, gr=1.2, la=76, le=-36),
        94: dict(az=-88, el=-270, yaw=-17, y=-.06, k=.45, r=2.1, u=.12, f=.72, gr=.45),
    }, hl=((0, 0), (3, 1), (27, 0)),
        steps=[("left", 4, 12, -.5, .7, 50, .2), ("right", 7, 16, .5, -.7, 20, .2), ("right", 22, 28, .5, -1.35, -10, .3), ("left", 23, 31, -.55, 1.1, 50, .05), ("right", 36, 44, .5, -.1, -20, .2),
               ("left", 38, 46, -.5, .4, 20, .15), ("left", 70, 79, *LF, .15), ("right", 76, 85, *RF, .12)],
        travel=[(21, 29, 1.9)], hits=(28,), home=dict(el=-274), edge={46: (100, 84), 54: (100, 84), 64: (100, 84)},
        marks=dict(windup=14, trail_on=23, trail_off=40, drink=44, recover=62))


def x():
    """Black Eclipse. M476-M492: the scythe goes round over him in an even windmill from one hand to the other and lifts him off
    the floor; it stops dead with the crescent over his head. M190-M208: thrown, it turns by itself out over the foe and hooks,
    and he waits with empty hands; it comes back into the fist, he goes over with it and falls behind the blade (Fly_Down)."""
    return Reaper("x", 218, {
        6: dict(az=-120, el=44, yaw=-44, wf=10, y=-0.55, k=0.9, r=1.0, u=0.7, f=1.2, gr=1.3, gl=-0.5, nod=6),
        16: dict(az=-20, el=84, yaw=-6, wf=-8, y=0.15, k=1.0, r=0.6, u=2.0, f=1.1, gr=1.5, gl=0.3, nod=-10),
        20: dict(az=6, el=60, r=1.5, u=2.1, f=1.1),
        24: dict(az=40, el=34, yaw=10, wf=-8, y=.2, k=1.3, r=1.0, u=2.35, f=.3, gr=1.3, la=70, le=-10, nod=-8),
        30: dict(az=190, el=12, yaw=20, y=.3, r=1.2, u=2.35, f=.2, ws=8, la=80, le=-24),
        38: dict(az=400, el=8, yaw=40, y=0.8, r=0.3, u=2.45, f=0.2, gr=1.5, gl=1.0, ws=0, rk=0.8, kra=0, kre=-45, krl=1.8, lk=0.8, kla=180, kle=-60, kll=2.0),
        46: dict(az=630, el=3, yaw=70, y=1.5, r=-1.1, u=2.45, f=0.2, gl=1.3, ws=-8, ra=-80, re=-24, rk=1, lk=1, kre=-22, kle=-26, kra=0, kla=180),
        54: dict(az=860, el=3, yaw=110, y=2.1, r=0.2, u=2.5, f=0.2, gr=1.6, gl=1.1, ws=0, kra=0, kre=-10, kla=180, kle=-14),
        62: dict(az=1100, el=3, yaw=170, y=2.6, r=1.3, u=2.5, f=0.2, gr=1.3, ws=8, la=80, le=-20, kra=10, kre=-26, kla=180, kle=-30),
        70: dict(az=1330, el=20, yaw=280, y=2.9, r=1.4, u=2.5, f=0.2, gr=1.2, kre=-55, kle=-60),
        76: dict(az=1420, el=86, yaw=354, wf=-10, ws=0, y=3.0, k=.3, r=.9, u=2.25, f=.5, gr=.3, la=70, le=24, ll=1.7, kra=-20, kre=-66, kla=20, kle=-62, nod=-14),
        82: dict(az=1420, el=92, yaw=358, wf=-14, y=3.1, k=.2, gr=.2, la=78, le=30),
        90: dict(az=1424, el=100, yaw=350, wf=-18, y=3.2, k=.1, r=1.1, u=2.2, f=.35, gr=.1, la=70, le=34, kre=-50, kle=-70, nod=-10),
        96: dict(az=1426, el=130, yaw=336, wf=-20, y=3.1, k=.2, r=.9, u=2.25, f=.5, gr=.2, la=74, le=24, nod=-8),
        103: dict(az=1430, el=196, yaw=310, wf=-22, y=2.9, z=.2, k=-.2, r=1.5, u=1.8, f=.1, gr=-.2, la=20, le=16, ll=1.8, kra=180, kre=-30, kla=0, kle=-40, nod=0),
        106: dict(az=1434, el=180, yaw=318, wf=-14, k=-.2, r=1.5, u=2.0, f=.4, wp=0, wk=1.3, wx=.8, wy=4.6, wz=-1.5),
        108: dict(az=1438, el=110, yaw=345, wf=4, z=-.1, r=1.4, u=1.7, f=1.1, wp=0, wx=.7, wy=5.2, wz=-3.5),
        110: dict(az=1440, el=30, wp=1, wx=.5, wy=4.4, wz=-5.5, yaw=372, wf=18, ra=-6, re=6, rl=1.95, la=140, le=10),
        118: dict(az=1440, el=-264, wp=1, wx=0, wy=1.8, wz=-10.5, yaw=376, wf=20, y=2.8, ra=-4, re=-4, rl=1.95, la=150, le=14),
        122: dict(az=1440, el=-420, wp=1, wx=0, wy=2.0, wz=-9.5, wf=8, ra=-8, re=10, kra=180, kre=-50, kla=0, kle=-60),
        129: dict(az=1440, el=-710, wp=1, wx=.7, wy=4.6, wz=-3.4, yaw=356, wf=-10, y=3.0, ra=-10, re=40, rl=1.8, la=30, le=10),
        132: dict(az=1440, el=-810, wp=0, k=.9, r=1.4, u=1.9, f=.9, gr=.9, yaw=350, wf=-16, y=3.2),
        138: dict(az=1440, el=-878, yaw=340, wf=-38, y=3.6, z=.1, k=0, r=1.35, u=2.15, f=.2, gr=0, la=12, le=26, ll=1.75, kra=180, kre=-14, kla=180, kle=-44, kll=1.8, nod=-8),
        142: dict(az=1436, el=-872, yaw=340, wf=-36, y=3.3, r=1.35, u=2.15, f=.2, gl=-1.0),
        147: dict(az=1426, el=-960, yaw=336, wf=10, y=.9, z=-.3, r=1.1, u=2.0, f=.9, rk=.9, lk=.9, nod=0),
        150: dict(az=1414, el=-1048, yaw=322, wf=40, y=-1.15, z=-.4, k=-.2, r=.3, u=.75, f=1.5, gr=.5, gl=-1.2, rk=0, lk=0, nod=10, dig=1.6),
        155: dict(az=1412, el=-1038, yaw=318, wf=50, y=-1.48, z=-.3, u=.8, nod=20, dig=1.6),
        166: dict(az=1412, el=-1040, yaw=320, wf=46, y=-1.4, z=-.25, k=-.1, r=.3, u=.8, f=1.5, gr=.5, gl=-1.1, nod=16, dig=1.6),
        175: dict(az=1411, el=-1052, yaw=306, wf=14, y=-1.15, z=.15, k=.4, r=.3, u=.65, f=1.45, gr=.9, gl=-.8, nod=2, dig=1.6),
        181: dict(az=1411, el=-1050, yaw=300, wf=-10, y=-1.0, z=.6, k=1.0, r=.3, u=.5, f=1.4, gr=1.4, gl=-.3, nod=-2, dig=1.6),
        187: dict(az=1414, el=-1000, yaw=312, wf=-8, y=-.5, z=.3, k=1.1, r=1.0, u=1.3, f=1.2, gr=1.1, nod=0, la=60, le=-10, dig=.9),
        193: dict(az=1420, el=-930, yaw=310, wf=-6, y=-.25, z=.1, k=1.2, r=1.5, u=1.5, f=.9, gr=1.2, la=60, le=6, dig=0),
        200: dict(az=1420, el=-790, tilt=34, yaw=306, wf=-2, y=-.25, k=1.3, r=1.6, u=1.3, f=1.1, gr=1.3),
        207: dict(az=1400, el=-690, tilt=20, yaw=326, wf=0, y=-.15, z=0, k=1.0, r=1.9, u=.6, f=1.0, gr=1.0, la=80, le=-44),
        213: dict(az=1355, el=-640, tilt=0, yaw=342, y=-.07, k=.45, r=2.1, u=.15, f=.74, gr=.45),
    }, hr=((0, 1), (40, 0), (54, 1), (108, 0), (131, 1)), hl=((0, 0), (3, 1), (17, 0), (36, 1), (57, 0), (148, 1), (186, 0)),
        steps=[("right", 2, 8, .7, .6, -40, .15), ("left", 10, 18, -.3, -.2, 0, .1), ("right", 11, 19, .3, .1, -10, .1), ("left", 120, 150, -.6, -1.5, 0, 0), ("right", 120, 150, .8, 1.5, -60, 0),
               ("left", 184, 193, -.5, -.8, 0, .2), ("right", 188, 197, .6, .9, -40, .2), ("left", 200, 208, *LF, .15), ("right", 205, 213, *RF, .15)],
        hits=(76, 118, 150), home=dict(yaw=344, az=1350, el=-634), heaves=[(78, 92, .08), (155, 166, .05)],
        edge={80: (90, 0), 90: (90, 0), 150: (-26, -88), 156: (-26, -88), 164: (-26, -88), 172: (-26, -88), 178: (-26, -88)},
        marks=dict(windup=6, rise=16, ring=24, trail_on=24, hook=108, fall=138, trail_off=156, recover=180))


COMBO = {"m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
AIR = {"air1": air1, "air2": air2}
SKILLS = {"q": q, "e": e, "r": r, "c": c, "x": x}
ALL = {"idle": idle, "walk": walk, **COMBO, **AIR, **SKILLS}
CANCELS = {"m1_1": 45, "m1_2": 45, "m1_3": 66, "m1_4": 60, "m1_5": 71}
BESIDE = {
    "walk": [(0, 66), (8, 68), (16, 72), (24, 76)],
    "m1_1": [(4, 218), (12, 220), (20, 222), (26, 224), (30, 226), (34, 228), (39, 299), (45, 303)],
    "m1_2": [(0, 307), (7, 172), (13, 176), (19, 180), (25, 184), (31, 187), (37, 188), (45, 189)],
    "m1_3": [(4, 187), (9, 188), (15, 189), (21, 289.9), (27, 290.2), (30, 290.4), (50, 290.9), (62, 268)],
    "m1_4": [(5, 266), (11, 268), (17, 270), (22, 272), (32, 332.3), (38, 332.6), (46, 311), (55, 315)],
    "m1_5": [(6, 172), (17, 178), (27, 184), (36, 307.4), (42, 307.7), (46, 307.9), (50, 308.2), (88, 207), (94, 209), (103, 211), (107, 213), (111, 217)],
    "air1": [(4, 79.9), (9, 80.2), (13, 80.4), (18, 80.6), (22, 80.8), (27, 81.0), (32, 187), (39, 189)],
    "air2": [(5, 117.8), (9, 118.0), (14, 118.2), (22, 118.4), (27, 118.6), (31, 118.8), (34, 119.0), (46, 119.4)],
    "q": [(9, 187), (14, 188), (19, 189), (24, 228), (30, 236), (45, 190), (51, 198), (60, 207)],
    "e": [(18, 199), (30, 202), (40, 205), (51, 218), (55, 220), (62, 224), (72, 270), (82, 262)],
    "r": [(12, 236), (24, 290.4), (36, 133.9), (44, 134.3), (52, 134.7), (66, 232), (81, 187), (88, 189)],
    "c": [(12, 218), (20, 220), (28, 224), (34, 228), (41, 299), (46, 303), (52, 307), (78, 481)],
    "x": [(28, 477), (38, 481), (46, 485), (54, 489), (62, 491), (110, 190), (118, 198), (126, 205), (132, 207), (138, 118.5), (147, 118.8), (150, 119.0), (166, 119.5)],
}



# ---------------------------------------------------------------- looking at it
def quads():
    """The crescent as flat pieces: dark along the back, bright along the edge."""
    mid = SPINE * .38 + EDGE * .62
    out = []
    for a, b, colour in ((SPINE, mid, (64, 62, 78)), (mid, EDGE, (226, 230, 242))):
        for i in range(len(a) - 1):
            for x in (-.07, .07):
                out.append((np.array([(x, a[i][0], -a[i][1]), (x, a[i + 1][0], -a[i + 1][1]), (x, b[i + 1][0], -b[i + 1][1]), (x, b[i][0], -b[i][1])]), colour))
    for line, colour in ((SPINE, (40, 38, 52)), (EDGE, (240, 242, 250))):
        for i in range(len(line) - 1):
            p, q = line[i], line[i + 1]
            out.append((np.array([(-.07, p[0], -p[1]), (.07, p[0], -p[1]), (.07, q[0], -q[1]), (-.07, q[0], -q[1])]), colour))
    return out


QUADS = quads()
D.WEAPONS["scythe"] = [((.2, .2, 7.7), (0, 0, -1.3), (112, 74, 48)), ((.26, .26, 2.0), (0, 0, -.1), (128, 36, 48)), ((.34, .55, .9), (0, 0, -5.15), (70, 70, 84)),
                       ((.12, .9, .25), (0, .7, -5.1), (170, 174, 190)), ((.26, .26, .3), (0, 0, 2.5), (70, 70, 84))]


def shot(c, f, view, px, label="", mark=False, base=0.):
    p = c.frames()[f]
    rise = max(0, p["Torso"].p[1] - 1.3) * .85
    s = D.Shot(px, view, look=(0, .5 + rise, 0), fov=64)
    s.floor(base + c.moved(f))
    s.body(p, "scythe")
    rot, at = D.frame(p["RW"])
    for q, colour in QUADS:
        w = q @ rot.T + at
        n = np.cross(w[1] - w[0], w[3] - w[0])
        n = n / max(np.linalg.norm(n), 1e-9)
        if n @ (s.eye - w[0]) < 0:
            n = -n
        s.quad(w, np.clip(np.array(colour) * (.62 + .38 * max(0, n @ s.sun)), 0, 255))
    return s.done(label, mark)


MADE = {}


def get(name):
    if name not in MADE:
        MADE[name] = ALL[name]()
        MADE[name].frames()
    return MADE[name]


def cell(job):
    name, f, view, px, label, mark = job
    return shot(get(name), f, view, px, label, mark)


def many(work, jobs, chunk=4):
    import multiprocessing
    with multiprocessing.Pool(7) as pool:
        return pool.map(work, jobs, chunk)


def film(names, px=210):
    os.makedirs(OUT, exist_ok=True)
    for name in names:
        c = get(name)
        st = {"idle": 20, "walk": 4}.get(name, 4 if c.length > 130 else 3)
        hits = [v for k, v in c.marks.items() if k.startswith("hit")]
        fs = list(range(0, c.length + 1, st))
        for h in hits:
            fs[min(range(len(fs)), key=lambda i: abs(fs[i] - h))] = h
        jobs = []
        for a in range(0, len(fs), 11):
            row = fs[a:a + 11]
            for view in ("game", "side"):
                jobs += [(name, f, view, px, f"{name} f{f}", f in hits) for f in row] + [None] * (11 - len(row))
        cells = many(cell, [j for j in jobs if j], 3)
        it = iter(cells)
        D.sheet([next(it) if j else Image.new("RGB", (px, px)) for j in jobs], 11, os.path.join(OUT, name + ".jpg"))


def check(names):
    for name in names:
        c = get(name)
        fr = c.frames()
        low, butt, deep, moon, legs, head = [], [], [], [], [], []
        for f, p in enumerate(fr):
            w = p["RW"]
            dig = float(c.num["dig"][f])
            pts = np.array([w.point((0, y, -k)) for y, k in MOON])
            shaft = np.array([w.point((0, 0, -k)) for k in SHAFT])
            head.append(shaft[-2] + [0, 0, -c.moved(f)])
            if pts[:, 1].min() < -3.06 - dig:
                low.append((f, round(float(pts[:, 1].min()), 2)))
            if shaft[:, 1].min() < -3.06 - dig:
                butt.append((f, round(float(shaft[:, 1].min()), 2)))
            for pile, where in ((shaft, deep), (pts, moon)):
                worst = max((np.array(B.SIZES[part]) / 2 - np.abs(np.array([p[part].inv().point(tuple(q)) for q in pile]))).min(1).max() for part in ("Torso", "Head"))
                if worst > .05:
                    where.append((f, round(float(worst), 2)))
            if max((np.array(B.SIZES[part]) / 2 - np.abs(np.array([p[part].inv().point(tuple(q)) for q in np.concatenate([shaft, pts])]))).min(1).max() for part in ("RL", "LL")) > .15:
                legs.append(f)
        grab = [m for m in c.misses if m[1] in "RL" and m[2] > .15]
        foot = [(a, b, round(m, 2)) for a, b, m in c.misses if b not in "RL"]
        v = np.linalg.norm(np.diff(np.array(head), axis=0), axis=1)
        slow = np.convolve(v, np.ones(8) / 8, "valid")
        quiet = [int(f) for f in np.nonzero(slow < .12)[0]]
        spin = [R.quat_angle(a["RW"].quat(), b["RW"].quat()) for a, b in zip(fr, fr[1:])]
        print(f"{name:5} moon under floor {low[:8]} shaft {butt[:6]} shaft in him {deep[:10]} moon in him {moon[:10]} legs {legs}\n"
              f"      hands off {[(a, b, round(m, 2)) for a, b, m in grab][:10]} feet off {foot[:8]} still from {quiet[:1]} {len(quiet)} f, turns {sum(spin):.0f} deg, most {max(spin):.0f}@{int(np.argmax(spin))}")
        for k, h in sorted(c.marks.items()):
            if k.startswith("hit") or k == "cancel":
                print(f"      {k} f{h} head at {tuple(round(float(a), 1) for a in fr[h]['RW'].point((0, 0, -HEAD)))} crescent off the way {c.led[h]:.0f} deg, head speed {v[max(0, h - 1)]:.2f}, hips {c.num['y'][h]:.2f}")


def still(ref, px):
    if isinstance(ref, int):
        im = Image.open(MAKA % ref).convert("RGB")
    else:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{ref:.3f}", "-i", MOCAP, "-frames:v", "1", "-vf", "crop=300:300:190:40", "-f", "image2pipe", "-vcodec", "png", "-"],
                             capture_output=True, check=True).stdout
        im = Image.open(io.BytesIO(raw)).convert("RGB")
    if isinstance(ref, int):
        side = im.height
        mid = {range(66, 91): .48, range(110, 135): .32, range(160, 283): .5, range(476, 495): .5}
        x = next((v for k, v in mid.items() if ref in k), .5)
        a = int(min(max(0, im.width * x - side / 2), im.width - side))
        im = im.crop((a, 0, a + side, side))
    im = im.resize((px, px), Image.LANCZOS)
    from PIL import ImageDraw
    ImageDraw.Draw(im).text((5, 3), f"Maka {ref}" if isinstance(ref, int) else f"mocap {ref:.2f} s", fill=(255, 240, 60))
    return im


def beside(names, px=240):
    """Ours under the film, moment by moment."""
    for name in names:
        pairs, rows = BESIDE[name], []
        cells = many(cell, [(name, f, view, px, f"{name} f{f} {view}", False) for f, _ in pairs for view in ("side", "game")], 2)
        for a in range(0, len(pairs), 8):
            part = pairs[a:a + 8]
            void = [Image.new("RGB", (px, px))] * (8 - len(part))
            rows += [still(t, px) for _, t in part] + void
            rows += cells[2 * a:2 * a + 2 * len(part)][::2] + void + cells[2 * a:2 * a + 2 * len(part)][1::2] + void
        D.sheet(rows, 8, os.path.join(OUT, "beside_" + name + ".jpg"))


SAY = {"m1_1": "1 Beckon", "m1_2": "2 Exhume", "m1_3": "3 Harrow", "m1_4": "4 Widow's Turn", "m1_5": "5 Last Rites", "air1": "air 1 Hanging Moon", "air2": "air 2 Gravefall",
       "q": "Q Widow's Crescent", "e": "E Gravepull", "r": "R Withering Hex", "c": "C Soul Sip", "x": "X Black Eclipse"}


def one(job):
    i, name, f, base, text, folder = job
    im = Image.new("RGB", (1080, 540))
    for k, view in enumerate(("game", "side")):
        im.paste(shot(get(name), f, view, 540, text if k == 0 else "side", base=base).convert("RGB"), (540 * k, 0))
    im.save(os.path.join(folder, f"{i:05d}.png"))


def video(_):
    """The chain through its seams, every blow to its end, the air attacks and the abilities, full and then quarter speed."""
    import tempfile
    runs = [("idle", 0, 90), ("walk", 0, 32), ("walk", 0, 32)] + [(n, 0, CANCELS[n]) for n in list(COMBO)[:4]] + [("m1_5", 0, get("m1_5").length)]
    runs += [(n, 0, get(n).length) for n in ("m1_1", "m1_2", "m1_3", "m1_4", *AIR, *SKILLS)]
    with tempfile.TemporaryDirectory() as folder:
        jobs, base = [], 0
        for name, a, b in runs:
            c = get(name)
            for f in range(a, b):
                jobs.append((len(jobs), name, f, base, SAY.get(name, name), folder))
            base += c.moved(b)
        many(one, jobs, 20)
        out = os.path.join(OUT, "preview.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "60", "-i", os.path.join(folder, "%05d.png"), "-filter_complex",
                        "[0]split[a][b];[b]setpts=4*PTS[c];[a][c]concat=n=2:v=1,fps=60", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p",
                        "-movflags", "+faststart", out], check=True)
        print(out, len(jobs), "frames", os.path.getsize(out))


def export(_):
    head = "--!strict\n-- generated by art/combat/r6/races6/scythe_new.py, never edited by hand\n"
    for file, names in (("Clips6Noxling.luau", ["idle", "walk", *COMBO]), ("Clips6NoxlingAir.luau", list(AIR)), ("Clips6NoxlingSkills.luau", list(SKILLS))):
        text = head + "return {\n" + "".join(K.block("noxling_" + n, get(n)) + "\n" for n in names) + "}\n"
        assert len(text) < 200000, (file, len(text))
        with open(os.path.join(DATA, file), "w", newline="\n") as out:
            out.write(text)
        print(file, len(text))


if __name__ == "__main__":
    names = sys.argv[2:] or list(ALL)
    {"check": check, "film": film, "beside": beside, "video": video, "export": export}[sys.argv[1]](names)
