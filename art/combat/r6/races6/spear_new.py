"""The shared spear after Where Winds Meet (owner, 2027-01-01): under sweep and thrust, mirrored sweep and chop, bowed wheel
with the shaft across the back, thrust flurry, pole vault into the crescent chop.

    cd art/combat/r6; P=/mnt/e/tools/fae-py/bin/python3
    $P -B races6/spear_new.py check | film [clips] | beside [clips] | video | export

Film: anime-refs/2026-12-31/2bNTWL6jE6U.mp4, the seconds stand with every move. The body and the shaft are keyed apart and
both hands go to the shaft by themselves, sliding along it to where they reach.
Body: yaw (+ to his left), wf ws (lean of all of him towards the foe / to the left of the road, 360 is a somersault),
lean side (bow as the chest sees it), x y z the hips. Shaft: the point k (studs from the grip towards the tip: butt -3,
middle 1.25, tip 5.5) is at r u f as the torso sees it; az el where the tip points on the road, el counts on round a wheel
(0 ahead, 90 up, 180 behind, 270 down); tilt lays the wheel over, + the low side goes out to his right.
gr gl: where on the shaft each hand would like to be. ra re, la le: a free arm. kra kre krl: a leg off the floor.
"""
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
import katana_two as K
from clip6 import Six
from rigmath import CF

OUT = os.path.join(HERE, "..", "..", "..", "out", "work", "moves-2027-01-01", "spear")
DATA = os.path.join(HERE, "..", "..", "..", "..", "src", "shared", "Data")
FILM = "/mnt/e/Roblox Games/anime-refs/2026-12-31/2bNTWL6jE6U.mp4"
TIP, BUTT, MID = 5.5, 3.0, 1.25
FLOOR = -2.92
MOST, LEAST = B.REACH + B.SLIDE[1] - .2, B.REACH + B.SLIDE[0] + .05
GRABS = np.arange(-2.7, 3.91, .1)
SHAFT = np.linspace(-BUTT, TIP, 35)
BOXES = ((np.array((0, 0, 0)), np.array((1.13, 1.1, .63))), (np.array((0, 1.6, 0)), np.array((.72, .74, .74))))
D.WEAPONS["spear"] = [((.22, .22, 7.0), (0, 0, -.5), (120, 40, 44)), ((.12, .75, 1.5), (0, 0, -4.75), (235, 240, 250)),
                      ((.4, .4, .3), (0, 0, -3.95), D.GOLD), ((.32, .32, .35), (0, 0, 2.85), D.GOLD)]

# he stands side on, the tip low ahead, the butt high behind his shoulder (4:37.4)
HOME = dict(yaw=-42., wf=2., ws=0., lean=0., side=0., x=0., y=-.3, z=0., nod=0., gz=1.,
            k=1.0, r=1.15, u=-.25, f=.85, az=8., el=-34., tilt=0., gr=-.3, gl=2.0,
            ra=180., re=-50., rl=1.45, la=160., le=-58., ll=1.4,
            rk=0., kra=0., kre=-60., krl=1.9, lk=0., kla=0., kle=-60., kll=1.9,
            wp=0., wk=-BUTT, wx=0., wy=-2.95, wz=0., dig=0.)
RF, LF = (.55, .95, -50.), (-.45, -.95, -8.)


def turn_about(axis, a):
    """Right handed, radians."""
    x, y, z = R.unit(axis)
    c, s, t = np.cos(a), np.sin(a), 1 - np.cos(a)
    return CF((0, 0, 0), (t * x * x + c, t * x * y + s * z, t * x * z - s * y), (t * x * y - s * z, t * y * y + c, t * y * z + s * x),
              (t * x * z + s * y, t * y * z - s * x, t * z * z + c))


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def wheel(az, el, tilt):
    a, e, t = np.radians(az), np.radians(el), np.radians(tilt)
    ahead, left = np.array((-np.sin(a), 0, -np.cos(a))), np.array((-np.cos(a), 0, np.sin(a)))
    return np.cos(e) * ahead + np.sin(e) * (np.cos(t) * np.array((0, 1, 0)) + np.sin(t) * left)


def norm(v):
    return v / max(float(np.linalg.norm(v)), 1e-9)


def point(t, v):
    return np.array(t.point(tuple(v)))


class Pole(Six):
    """rows {frame: numbers}. hr, hl: [(frame, 1 or 0)] who holds. steps: (foot, from, to, x, z, turn, lift), x and z as the
    root sees them when the foot lands. travel: (from, to, studs). after: (clip, frame)."""

    def __init__(self, name, length, rows, hr=((0, 1),), hl=((0, 1),), steps=(), travel=(), hits=(), marks=(), after=None,
                 loop=False, home=None, feet=None, spin=None, heaves=(), flip=0):
        super().__init__("spear_" + name, "spear", length, None, loop=loop)
        self.travels, self.steps, self.walkfeet, self.spin = list(travel), sorted(steps, key=lambda s: s[1]), feet, spin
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
        if home is not None:
            # a planted shaft stays planted while he lets go of it
            keys[length] = {k: v for k, v in {**HOME, **home}.items() if k[0] != "w" or k in ("wf", "ws", "wp") or not any("wk" in r or "wz" in r for r in rows.values())}
        self.rows = keys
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
                for end in (TIP - MID, -BUTT - MID):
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
        # the shaft is never rolled in the hand: its side is carried along, what is left over is spread over the clip
        y = np.array(self.before["RW"].y) if self.before else np.array((0, 1, 0))
        ys = []
        for f in range(n + 1):
            if f:
                y = np.array(B.carried(tuple(blade[f - 1]), tuple(blade[f])).turn(tuple(y)))
            y = norm(y - blade[f] * (y @ blade[f]))
            ys.append(y)
        end = norm(np.array((0, 1, 0)) - blade[n] * blade[n][1])
        left = np.arctan2(np.cross(ys[n], end) @ blade[n], ys[n] @ end)
        left = (left + np.pi / 2) % np.pi - np.pi / 2
        out, self.soles, self.misses = [], [], []
        before = {s: (self.before["Torso"].inv() * self.before[s + "A"]) if self.before else None for s in "RL"}
        for f, (v, t) in enumerate(zip(seen, torsos)):
            d = blade[f]
            y = np.array(turn_about(tuple(d), left * f / n).turn(tuple(ys[f])))
            z = -d
            weapon = CF(tuple(place[f] - d * MID), tuple(np.cross(y, z)), tuple(y), tuple(z))
            parts = {"Torso": t}
            face = (np.degrees(np.arctan2(t.z[0], t.z[2])) + 180) % 360 - 180
            look = float(smooth((175 - abs(face)) / 50)) * v["gz"] * float(smooth((t.y[1] + .2) / .5))
            parts["Head"] = B.head(t, {"ride": 0, "gaze": look, "head": (v["nod"], 0, 0)})
            for s, sign, az, el, ln in (("R", 1, "ra", "re", "rl"), ("L", -1, "la", "le", "ll")):
                w = float(smooth(self.who[s][f]))
                loose = np.array((1.5 * sign, B.SHOULDER, 0)) + K.away(v[az], v[el]) * v[ln]
                on = np.array(t.inv().point(weapon.point((0, 0, -took[s][f]))))
                goal = loose * (1 - w) + on * w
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


def both(a, b, c, d):
    return [("right", a, b, *RF, .3), ("left", c, d, *LF, .3)]


# ---------------------------------------------------------------- standing and walking
def idle():
    """4:37.0-4:37.8: upright, the shaft slung behind his arm, the tip on the floor ahead. Breathes, shifts his weight, and
    once in a while lets the tip draw a small circle."""
    n, rows = 200, {}
    for f in range(0, n + 1, 5):
        a = 2 * np.pi * f / n
        breath, late, sway = np.sin(3 * a), np.sin(3 * a - .9), np.sin(a)
        ring = float(smooth(min(f - 110, 170 - f) / 15))
        c = 2 * np.pi * (f - 110) / 60
        rows[f] = dict(y=HOME["y"] + .05 * breath - .08 * ring, u=HOME["u"] + .03 * late, x=.07 * sway, yaw=HOME["yaw"] + 4 * np.sin(a - .6) - 6 * ring,
                       wf=2 - 1.2 * breath, el=HOME["el"] + 1.2 * late + ring * (10 + 9 * np.cos(c)), az=HOME["az"] + 2 * sway + ring * 12 * np.sin(c),
                       nod=-1.5 * late, le=-58 + 3 * late, la=160 + 4 * sway)
    return Pole("idle", n, rows, hl=((0, 0),), loop=True)


def walk():
    """The same carry on the way: the tip off the floor, the shaft rides the swing of the shoulders."""
    old, n, rows = K.OLD.walk(), 32, {}
    for f in range(0, n + 1, 2):
        a = 2 * np.pi * f / n
        bob, sway = np.cos(2 * a - 2.9), np.cos(a - .5)
        h = old.sample(f)["hips"]
        rows[f] = dict(yaw=-16 + 7 * sway, wf=6, x=h[0], y=h[1] - .05, z=h[2], r=1.3, u=-.3 - .05 * bob, f=.7, az=4 - 3 * sway,
                       el=-27 + 2.5 * bob, la=170 - 60 * np.sin(a - .5), le=-62, ll=1.35)
    c = Pole("walk", n, rows, hl=((0, 0),), loop=True, feet=lambda name, f: tuple(old.sample(f)[name + "_foot"])[:2] + tuple(old.sample(f)[name + "_foot"])[2:4])
    for k, f in old.marks.items():
        c.mark(k, f)
    return c


# ---------------------------------------------------------------- the chain
def m1_1():
    """0:41.37-0:42.45. Steps in deep with the tip low behind, scoops it up off the floor and turns his back with it; it
    goes on over the top into a whole wheel, drops to the chest and out into the long level thrust."""
    return Pole("m1_1", 80, {
        3: dict(el=-105, tilt=55, yaw=-40, y=-.45, k=1.25, r=.9, u=.1, f=1.25, gr=2.4, gl=-.7),
        7: dict(el=-163, tilt=30, yaw=-36, wf=14, y=-.8, z=-.1, r=.45, u=.35, f=1.3, nod=4),
        9: dict(el=-154, tilt=38, yaw=-30, wf=17, y=-.95, z=-.25),
        11: dict(el=-95, tilt=58, yaw=0, wf=12, y=-.9, r=.5, u=.1, f=1.35),
        13: dict(el=-12, tilt=48, yaw=48, wf=4, y=-.75, z=-.35, r=.3, u=.45, f=1.3),
        16: dict(el=40, tilt=16, yaw=78, wf=-8, y=-.6, z=-.3, r=1.0, u=.95, f=1.25, gr=3.2, gl=-.7, nod=-4, az=-10),
        25: dict(el=48, tilt=10, yaw=88, wf=-11, y=-.64, z=-.3, r=1.1, u=1.05, gr=3.3, gl=-.7, az=-12),
        29: dict(el=110, tilt=0, yaw=82, wf=-6, y=-.55, r=.2, u=1.3, f=1.15, az=0),
        32: dict(el=205, tilt=-20, yaw=62, wf=2, y=-.7, k=1.25, r=0, u=.9, f=1.25),
        35: dict(el=318, tilt=-35, yaw=48, wf=-2, y=-.8, z=-.0, k=1.9, r=-.1, u=.6, f=1.2),
        37: dict(el=352, tilt=-10, yaw=46, wf=-8, y=-.85, z=.15, k=2.9, r=-.3, u=.7, f=1.1, gr=1.5, gl=-1.6, az=-6),
        41: dict(el=362, tilt=0, yaw=84, wf=9, y=-.84, z=-.45, x=-.25, k=-.5, r=1.05, u=.95, f=.95, gr=.9, gl=-2.1, nod=0, az=-14),
        44: dict(el=364, yaw=89, wf=13, y=-.9, z=-.6, x=-.3, k=-.7),
        54: dict(el=365, yaw=88, wf=11, y=-.84, z=-.5, k=-.5, r=1.05, u=.95, f=.95, gr=.9, gl=-2.1, az=-14),
        65: dict(el=350, yaw=30, wf=8, y=-.55, z=-.3, x=-.1, k=.8, r=.6, u=.1, gr=.6, gl=1.0, az=0),
    }, hr=((0, 1), (62, 0), (68, 1)), hl=((0, 0), (1, 1), (28, 0), (34, 1), (70, 0)),
        steps=[("right", 1, 11, .2, -2.3, 0, .45), ("left", 6, 14, -.55, 1.6, 60, .1), ("right", 33, 41, .15, -2.95, 0, .4),
               ("left", 36, 44, -.55, 1.75, 60, .05), ("right", 58, 69, *RF, .3), ("left", 62, 74, *LF, .3)],
        travel=[(1, 13, 1.8), (34, 42, 2.4)], hits=(13, 41), heaves=[(17, 28, .05), (44, 58, .06)],
        marks=dict(windup=7, trail_on=10, trail_off=17, wheel=28, cancel=53, recover=57), home=dict(el=326))


def m1_2():
    """0:42.47-0:43.12. Out of the thrust the shaft goes over and behind him, comes up mirrored on the other side, he hops
    on one leg with it upright, changes hands on it and drops into the horse stance with a chop."""
    return Pole("m1_2", 72, {
        5: dict(el=105, tilt=-10, yaw=112, wf=-4, y=-.7, z=-.2, x=0, k=1.25, r=.3, u=1.2, f=1.2, gr=2.4, gl=-.7, az=0),
        8: dict(el=205, tilt=-38, yaw=122, wf=8, y=-.9, z=0, r=.1, u=.55, f=1.3),
        10: dict(el=265, tilt=-58, yaw=96, wf=14, y=-1.0, r=0, u=.15),
        12: dict(el=346, tilt=-44, az=-12, yaw=42, wf=6, y=-.85, z=-.3, r=.2, u=.8, f=1.3),
        15: dict(el=398, tilt=-22, az=-8, yaw=-8, wf=-10, y=-.4, z=-.3, r=0, u=1.0, f=1.25, gr=2.0, gl=-.6, nod=-4),
        19: dict(el=436, tilt=-6, az=0, yaw=-48, wf=-10, y=.3, z=-.2, r=.1, u=1.1, f=1.15, lk=.9, kla=0, kle=-8, kll=1.5, gr=.4, gl=2.4),
        23: dict(el=462, tilt=0, yaw=-76, wf=-12, y=.85, z=-.1, k=1.0, r=.1, u=1.3, f=1.1, lk=1, kla=-20, kle=5, gr=-.5, gl=2.6, rk=.7, kra=30, kre=-80, krl=2.1),
        27: dict(el=366, tilt=0, yaw=-92, wf=4, y=-.75, z=-.25, k=.7, r=0, u=.55, f=1.2, lk=0, rk=0, gr=-1.2, gl=2.7, nod=3, az=-4),
        30: dict(el=359, yaw=-97, wf=7, y=-.95, z=-.3, u=.5),
        42: dict(el=371, yaw=-95, wf=2, y=-.75, z=-.25, k=.7, r=0, u=.65, f=1.2, gr=-1.2, gl=2.7),
    }, hl=((0, 1), (3, 0), (10, 1), (15, 0), (20, 1), (62, 0)),
        steps=[("left", 4, 11, -.5, 1.3, 40, .2), ("left", 14, 27, -.3, -2.15, -20, 0),
               ("right", 17, 28, .3, 1.75, -95, .0), ("right", 50, 62, *RF, .3), ("left", 58, 68, *LF, .3)],
        travel=[(6, 13, 1.0), (17, 28, 1.6)], hits=(12, 27), after=(m1_1(), 53), heaves=[(31, 50, .07)],
        marks=dict(windup=8, trail_on=9, trail_off=18, crane=23, cancel=41, recover=48), home=dict(el=326))


def m1_3():
    """0:58.57-0:59.90. The tip rips up, he bends back under the level shaft, whirls on one leg, bows with the shaft lying
    over his shoulders and both arms spread on it, two turns like that, and rises on one leg with it whirling overhead."""
    return Pole("m1_3", 88, {
        4: dict(el=52, az=0, yaw=-90, wf=-10, y=-.3, z=.0, r=.1, u=1.1, f=1.2, k=1.0),
        8: dict(el=118, yaw=-84, wf=-42, y=-.05, z=-.1, k=1.25, r=0, u=1.9, f=1.1, lk=.8, kla=0, kle=5, kll=1.6, nod=-14, gr=.1, gl=2.3),
        12: dict(el=178, az=0, yaw=-60, wf=-74, ws=0, y=0, z=-.3, r=0, u=2.0, f=.9, lk=1, kla=0, kle=20, kll=1.7),
        16: dict(el=180, az=14, yaw=50, wf=-30, ws=-48, lean=0, y=0, z=-.1, u=2.2, f=.45, lk=.9, kle=10),
        20: dict(el=176, az=80, yaw=162, wf=0, ws=0, lean=48, y=-.1, z=0, u=1.9, r=0, f=-.25, lk=.5, gr=-.9, gl=3.4, nod=4),
        22: dict(el=174, az=130, yaw=222, lean=70, y=-.15, u=1.0, f=-.8, r=0, lk=.15, gr=-1.2, gl=3.7),
        25: dict(el=186, az=192, yaw=284, lean=80, y=-.2, u=.5, f=-.84, lk=0, gr=-1.2, gl=3.7),
        34: dict(el=172, az=520, yaw=610, lean=80, side=0, y=-.22, u=.5, f=-.84, gr=-1.2, gl=3.7),
        38: dict(el=180, az=632, yaw=706, lean=54, y=-.18, u=.7, f=-.84, rk=0),
        42: dict(el=170, az=730, yaw=778, lean=16, y=-.15, r=.5, u=1.9, f=-.1, k=1.2, rk=.4, gr=1.0, la=100, le=10),
        46: dict(el=166, az=830, yaw=808, lean=-4, wf=-6, y=0, r=.8, u=2.35, f=.2, k=1.2, rk=.9, kra=-10, kre=0, krl=1.5, nod=0),
        51: dict(el=176, az=892, yaw=814, wf=-9, y=.05, r=.9, u=2.35, f=.3, la=70, le=6),
        56: dict(el=180, az=900, yaw=800, wf=-5, y=0, r=.8, u=2.2, f=.35, rk=1),
        66: dict(el=200, az=906, yaw=740, y=-.3, r=1.1, u=1.3, f=.8, rk=.2, la=120, le=-20),
    }, hl=((0, 1), (38, 0)),
        steps=[("right", 2, 9, .2, .25, -40, .25), ("left", 6, 20, -.45, -.6, 0, 0), ("right", 18, 24, .6, 1.2, 0, .2), ("left", 21, 27, -.7, -1.2, 0, .2), ("right", 26, 31, .7, -1.2, 0, .25),
               ("left", 29, 35, -.7, 1.1, 0, .25), ("right", 34, 41, .6, -.6, 0, .2), ("left", 38, 44, -.25, .05, 0, .2),
               ("right", 60, 70, *RF, .2), ("left", 68, 78, *LF, .25)],
        travel=[(18, 40, 2.6)], hits=(25, 35), after=(m1_2(), 41), marks=dict(windup=4, bend=12, trail_on=20, trail_off=38, twirl=42, cancel=53, recover=58),
        home=dict(yaw=678, el=214, az=908))


def m1_4():
    """0:53.45-0:54.20 and 2:20.25-2:21.40. Drops off the one leg into a wide side stance, three thrusts pumped through the
    front fist, a wheel over the top, and the whole man goes out behind one arm, the other thrown back."""
    return Pole("m1_4", 90, {
        0: dict(el=0, az=0),
        5: dict(el=-4, az=-6, yaw=-62, wf=-8, y=-.6, z=.1, k=3.0, r=.2, u=.75, f=1.1, rk=0, gr=-.9, gl=3.3, nod=2),
        9: dict(el=2, az=-8, yaw=-96, wf=11, y=-.72, z=-.3, k=-.1, r=-.5, u=.75, f=1.1, gr=-2.2, gl=1.2),
        11: dict(el=2, yaw=-98, wf=12, z=-.32, k=-.2),
        14: dict(el=8, az=-8, yaw=-64, wf=-6, y=-.6, z=.1, k=3.0, r=.2, u=.6, f=1.1, gr=-.9, gl=3.3),
        17: dict(el=12, az=-10, yaw=-97, wf=8, y=-.65, z=-.35, k=-.2, r=-.5, u=1.0, f=1.1, gr=-2.2, gl=1.2),
        19: dict(el=12, yaw=-99, wf=9, z=-.37, k=-.3),
        22: dict(el=-8, az=-8, yaw=-62, wf=-4, y=-.7, z=.1, k=3.0, r=.2, u=.9, f=1.1, gr=-.9, gl=3.3),
        25: dict(el=-10, az=-6, yaw=-98, wf=17, y=-.88, z=-.4, k=-.2, r=-.5, u=.55, f=1.1, gr=-2.2, gl=1.2),
        27: dict(el=-10, yaw=-99, wf=16, k=-.3),
        32: dict(el=85, az=0, yaw=-70, wf=-6, y=-.6, z=-.1, k=1.25, r=.1, u=1.2, f=1.15, gr=-.4, gl=2.2, la=-60, le=10),
        36: dict(el=215, tilt=12, yaw=-42, wf=-12, y=-.65, z=.15, k=1.25, r=1.2, u=1.1, f=.9, gr=.4),
        40: dict(el=335, tilt=20, yaw=-30, wf=-8, y=-.85, z=.3, k=1.4, r=1.3, u=.55, f=.4, gr=-.4, la=-30, le=8),
        42: dict(el=356, tilt=0, yaw=-24, wf=-4, y=-.9, z=.2, k=.6, r=1.3, u=.6, f=.3, gr=-.9, la=-10, le=4),
        46: dict(el=364, tilt=0, az=-10, yaw=74, wf=11, x=-.3, y=-.86, z=-.5, k=-1.0, r=3.2, u=.75, f=.5, gr=-1.2, la=92, le=-4, ll=1.35),
        49: dict(el=366, yaw=88, wf=14, y=-.94, z=-.65, k=-1.1, r=3.3, u=.8, f=.25, la=90, le=-6),
        64: dict(el=367, yaw=86, wf=12, y=-.87, z=-.55, k=-1.0, r=3.3, u=.8, f=.3, gr=-1.2, la=92, le=-4, ll=1.35, x=-.3),
        76: dict(el=345, yaw=20, wf=8, y=-.55, z=-.3, x=0, k=.4, r=1.5, u=.2, f=1.1, gr=-.6, la=140, le=-30),
    }, hl=((0, 0), (2, 1), (34, 0)),
        steps=[("right", 0, 6, .4, 1.75, -80, 0), ("left", 1, 7, -.4, -1.75, -10, .2), ("right", 35, 46, .15, -3.0, 0, .5), ("left", 40, 49, -.55, 1.8, 60, .05),
               ("right", 66, 78, *RF, .3), ("left", 74, 85, *LF, .3)],
        travel=[(1, 7, .8), (37, 48, 3.2)], hits=(9, 17, 25, 46), after=(m1_3(), 53), heaves=[(50, 66, .06)],
        marks=dict(windup=5, trail_on=7, trail_off=50, wheel=32, cancel=60, recover=66), home=dict(el=326))


def m1_5():
    """4:37.83-4:39.20. The butt is planted ahead, he runs past it and swings round it with a straight kick, tears the spear
    loose in the air, it whirls down, back and up behind him over one tucked knee, and comes down in front of him."""
    return Pole("m1_5", 112, {
        5: dict(el=52, az=0, tilt=0, yaw=52, wf=-2, y=-.6, z=-.2, x=-.2, k=1.0, r=.7, u=1.15, f=1.1, gr=1.2, gl=2.0, wz=-2.4, wx=.35, wp=0, la=40, le=0),
        9: dict(el=90, yaw=30, wf=4, y=-.75, z=-.1, x=-.4, wp=1, gr=1.9, la=150, le=-10),
        13: dict(el=92, yaw=40, wf=14, y=-.4, z=-.3, x=-.5, wp=1, gr=2.2, la=160, le=-4),
        17: dict(el=97, yaw=20, wf=-4, y=.1, z=-.2, x=-.5, wp=1, gr=2.4, rk=.7, kra=10, kre=-20, krl=2.0, la=150, le=20),
        21: dict(el=100, yaw=-6, wf=-26, y=.45, z=-.1, x=-.4, wp=.9, gr=2.2, rk=1, kra=4, kre=14, krl=2.2, lk=0, nod=-4, la=120, le=10),
        24: dict(el=82, yaw=-24, wf=-22, y=.7, z=0, wp=.3, k=1.0, r=1.0, u=.9, f=.9, rk=1, kra=4, kre=18, lk=.5, kla=150, kle=-70, kll=2.0),
        28: dict(el=8, tilt=10, yaw=-10, wf=-6, y=1.1, x=-.2, wp=0, k=1.25, r=.7, u=.9, f=1.5, rk=1, kra=0, kre=-30, krl=1.6, lk=1, kla=170, kle=-70, gr=.2, gl=2.0),
        32: dict(el=-95, tilt=25, yaw=60, wf=6, y=1.5, x=0, k=1.25, r=.9, u=.8, f=1.2, kre=-20, krl=1.5),
        36: dict(el=-162, tilt=10, yaw=170, wf=4, y=1.6, r=.3, u=1.3, f=1.1, kre=-5),
        40: dict(el=-208, tilt=0, yaw=270, wf=-12, y=1.5, z=.1, r=.1, u=1.7, f=1.0, k=1.0, kra=-10, kre=5, krl=1.5, gr=-.9, gl=1.8, nod=-4),
        45: dict(el=-216, yaw=282, wf=-16, y=1.35, z=.1, r=.1, u=1.75, f=1.0, k=1.0),
        48: dict(el=-262, yaw=300, wf=4, y=.6, z=-.1, r=0, u=1.7, f=1.1, k=.6, rk=.4, lk=.4),
        52: dict(el=-354, yaw=332, wf=40, y=-.6, z=-.1, r=.15, u=.6, f=1.5, k=-.2, rk=0, lk=0, gr=-1.1, gl=1.3, nod=10, az=-8),
        55: dict(el=-371, yaw=334, wf=52, y=-.85, z=-.2, u=.5, f=1.55, k=-.2, az=-10),
        58: dict(el=-366, yaw=334, wf=46, y=-.72, z=-.15, u=.55),
        78: dict(el=-367, yaw=332, wf=43, y=-.68, z=-.12, r=.15, u=.55, f=1.5, k=-.2, gr=-1.1, gl=1.3, nod=8, az=-9),
        89: dict(el=-292, yaw=316, wf=14, y=-.45, z=-.15, r=.5, u=.8, f=1.15, k=1.0, nod=0, az=0, gr=.6, gl=2.2),
        96: dict(el=-170, tilt=10, yaw=300, wf=-3, y=-.25, r=.9, u=1.0, f=1.1, k=1.25, gr=.9),
        103: dict(el=-62, tilt=18, yaw=304, wf=0, y=-.3, r=1.1, u=.4, f=1.0, k=1.1, gr=.2),
    }, hr=((0, 1), (95, 0), (101, 1)), hl=((0, 0), (25, 1), (30, 0), (36, 1), (102, 0)),
        steps=[("left", 1, 9, -.5, -1.0, 0, .3), ("right", 4, 13, .5, -1.5, 0, .4), ("left", 11, 19, -.35, -.35, 0, .5), ("right", 24, 51, .6, -1.95, 0, 0),
               ("left", 24, 51, -.6, 1.6, 30, 0), ("left", 82, 93, *LF, .35), ("right", 90, 102, *RF, .3)],
        travel=[(3, 20, 4.2), (38, 52, 1.8)], hits=(52,), after=(m1_4(), 60), heaves=[(58, 84, .06)],
        marks=dict(plant=9, kick=21, windup=40, trail_on=28, trail_off=56, cancel=72, recover=80), home=dict(yaw=318, el=-34))


# ---------------------------------------------------------------- in the air
def whirled(frame, hit=20):
    """What Rules/AirAttack.spin adds to air1 in the game: one turn to the right."""
    x = float(smooth((frame / 60 - .04) / max(hit / 60 - .04, .26)))
    return -2 * np.pi * x


def air1():
    """1:11.07-1:11.50, the twirl with one knee tucked. The game turns him once, so the shaft is only held out into the
    turn here: it trails, lashes round level at the hit and goes on into a wheel over his head."""
    return Pole("air1", 51, {
        0: dict(y=-.1),
        5: dict(el=-16, az=52, yaw=-10, wf=12, y=.15, k=.9, r=1.0, u=.3, f=1.1, rk=1, kra=0, kre=-10, krl=1.5, lk=1, kla=170, kle=-62, kll=2.1, la=100, le=10, gr=-.2),
        12: dict(el=-8, az=70, yaw=20, wf=18, ws=-10, y=.35, k=.4, r=.9, u=.5, f=1.3, kre=6, kla=175, kle=-45),
        16: dict(el=0, az=44, yaw=14, wf=12, k=.1, r=1.1, u=.55, f=1.45),
        20: dict(el=4, az=-4, yaw=-28, wf=4, ws=-6, y=.4, k=-.2, r=1.5, u=.55, f=1.45, la=150, le=12, kre=4, kla=178, kle=-35, gr=-.6),
        25: dict(el=6, az=-66, yaw=-66, wf=-4, y=.35, k=.0, r=1.7, u=.6, f=1.5, la=140, le=20),
        32: dict(el=14, az=-150, yaw=-66, wf=-8, y=.3, k=.8, r=1.2, u=1.7, f=.7, kre=-20, kla=170, kle=-60),
        38: dict(el=16, az=-270, yaw=-52, wf=-6, y=.2, k=1.1, r=.9, u=2.2, f=.4, la=120, le=0, gr=1.0),
        44: dict(el=4, az=-340, yaw=-44, wf=0, y=.0, k=1.1, r=1.2, u=1.1, f=.9, rk=.6, lk=.6, kre=-50, gr=.2),
    }, hr=((0, 1), (30, 0), (36, 1)), hl=((0, 0), (28, 1), (37, 0)), steps=[], hits=(20,), marks=dict(spin=8, trail_on=12, trail_off=27, whirl=32, cancel=26, recover=42),
        home=dict(az=-352, y=-.25), spin=whirled)


def air2():
    """1:10.35-1:12.90. Head over heels with the shaft along him, a half turn, both fists high over one tucked knee, then
    the point goes down and he falls behind it onto one knee and stays there, head bowed."""
    return Pole("air2", 78, {
        0: dict(y=.1),
        5: dict(el=-70, tilt=10, yaw=-20, wf=60, y=.7, k=1.2, r=.9, u=.3, f=1.05, rk=1, kra=0, kre=0, krl=1.4, lk=1, kla=0, kle=-20, kll=1.4, gr=.2, gl=2.0),
        11: dict(el=-215, tilt=10, yaw=-10, wf=200, y=1.3, kre=5, kle=0),
        17: dict(el=-345, tilt=0, yaw=-30, wf=345, y=1.5, u=1.0, kre=-10, krl=1.6, kla=170, kle=-50, kll=2.0),
        22: dict(el=-420, yaw=-58, wf=338, y=1.7, z=.1, k=-.6, r=.3, u=2.0, f=.9, gr=-1.2, gl=.6, kra=0, kre=12, krl=1.5, kla=180, kle=-62, nod=-4),
        27: dict(el=-424, yaw=-62, wf=332, y=1.75, z=.1, k=-.6, r=.3, u=2.1, f=.85),
        31: dict(rk=1, lk=1, dig=0, el=-442, yaw=-40, wf=366, y=1.0, k=-.4, r=.1, u=1.3, f=1.0, kre=-10, wp=0, wk=TIP, wx=.1, wy=-3.5, wz=-1.55, gr=-1.0, gl=.4),
        32: dict(dig=.9),
        34: dict(el=-447, yaw=-28, wf=386, y=-1.05, z=.1, wp=1, rk=0, lk=0, gr=-.6, gl=.9, nod=14, dig=.9),
        38: dict(el=-447, yaw=-26, wf=396, y=-1.3, z=.1, nod=22),
        58: dict(el=-447, yaw=-26, wf=392, y=-1.22, z=.1, wp=1, gr=-.6, gl=.9, nod=18, dig=.9),
        65: dict(el=-440, yaw=-34, wf=372, y=-.7, wp=.2, k=.4, r=.6, u=.4, f=1.1, nod=4, dig=.9),
        71: dict(el=-400, wf=364, y=-.45, wp=0, dig=0),
    }, hl=((0, 0), (3, 1), (9, 0), (14, 1), (68, 0)), steps=[("left", 10, 34, -.55, -1.0, 0, 0), ("right", 10, 34, .6, 1.5, -40, 0), ("right", 62, 72, *RF, .25), ("left", 66, 76, *LF, .2)],
        hits=(34,), marks=dict(spin=5, hang=22, trail_on=28, trail_off=38, cancel=42, recover=58), home=dict(el=-394, wf=362))


# ---------------------------------------------------------------- the abilities
def circled(a, b, turns, wide, start, **more):
    """He goes round the planted shaft, facing it: where the hips are and how he is turned."""
    out = {}
    for i in range(0, 9):
        f = a + (b - a) * i / 8
        t = 2 * np.pi * turns * i / 8
        out[int(round(f))] = dict(x=start[0] + wide * np.sin(t), z=start[1] + wide * np.cos(t), yaw=more["yaw"] + 360 * turns * i / 8)
    return out


def q():
    """4:37.92-4:38.35, the whole way round, and 1:03.60-1:03.97. Plants the butt, runs off the floor and flies once round
    the shaft legs out, lands, tears it free and reaps a ring at the knee from one knee."""
    rows = {
        4: dict(el=60, yaw=-20, wf=0, y=-.4, k=1.0, r=.6, u=1.1, f=1.2, gr=1.6, gl=.4, wx=0, wz=-1.5, wp=0),
        8: dict(el=90, yaw=0, wf=8, y=-.75, wp=1, gr=2.0, gl=.7),
        11: dict(el=90, wp=1, y=-.1, lean=0),
        14: dict(y=.75, lean=-34, rk=1, lk=1, kra=-12, kre=-50, krl=2.1, kla=12, kle=-62, kll=2.1, gr=2.8, gl=1.4),
        18: dict(y=1.0, lean=-46, kre=-30, kle=-48),
        22: dict(y=.5, lean=-30, wp=1, gr=2.6, gl=1.2, el=90),
        25: dict(el=70, az=100, tilt=0, wp=.1, yaw=392, x=0, z=.1, y=-.5, lean=8, k=1.2, r=.2, u=.6, f=1.2, rk=0, lk=0, gr=-.6, gl=2.0),
        28: dict(el=-8, az=118, yaw=404, lean=12, y=-1.05, r=.2, u=-.1, f=1.3, k=.6, wp=0, gr=-1.0, gl=1.6),
        32: dict(el=-7, az=4, yaw=318, lean=12, y=-1.15, k=.1, r=.4, u=-.1, f=1.45, gr=-1.2, gl=1.0),
        37: dict(el=-6, az=-170, yaw=150, y=-1.1, k=.0, r=.5),
        41: dict(el=-6, az=-300, yaw=20, y=-1.1, k=.1, r=.5, lean=8),
        45: dict(el=-4, az=-366, yaw=-50, y=-1.05, lean=2, k=-.2, r=.9, u=.2, f=1.2),
        62: dict(el=-2, az=-372, yaw=-62, y=-.98, lean=0, k=-.2, r=.9, u=.25, f=1.2, gr=-1.2, gl=1.0),
        74: dict(el=-22, az=-356, yaw=-50, y=-.5, k=.8, r=1.0, u=0, f=1.0, gr=-.4),
    }
    for f, r in circled(10, 24, 1, 1.55, (0, -1.5), yaw=0).items():
        rows[f] = {**rows.get(f, {}), **r}
    rows[25].pop("x"), rows[25].pop("z")
    return Pole("q", 88, rows, hl=((0, 0), (1, 1), (66, 0)),
                steps=[("left", 1, 7, -.5, -1.3, 0, .25), ("right", 1, 6, .5, 1.5, -20, .1), ("left", 14, 26, -.7, -1.2, 0, 0), ("right", 14, 26, .7, 1.3, 0, 0),
                       ("left", 29, 36, -.8, 1.3, 0, .1), ("right", 30, 38, .8, -1.0, 0, .1), ("right", 37, 44, .5, 1.7, -50, .2), ("left", 38, 45, -.5, -1.5, 0, .1),
                       ("right", 66, 76, *RF, .25), ("left", 72, 83, *LF, .25)],
                hits=(32,), marks=dict(windup=6, plant=8, trail_on=26, trail_off=42, recover=66), home=dict(az=-352), heaves=[(46, 68, .06)])


def e():
    """4:34.05-4:35.30. The shaft climbs off the floor and whirls twice overhead on his toes, he sinks onto one knee under it,
    and bursts up with it pushed out level in both hands, into a wide stance with the tip high."""
    return Pole("e", 90, {
        5: dict(el=52, yaw=-60, wf=-4, y=-.3, k=1.25, r=.3, u=1.0, f=1.2, gr=.2, gl=2.2),
        9: dict(el=92, yaw=-30, wf=-8, y=.05, r=.3, u=1.7, f=.8, rk=.6, kra=0, kre=-10, krl=1.5, gr=.6, gl=1.9),
        13: dict(el=158, az=0, yaw=20, wf=-6, y=.15, r=.5, u=2.3, f=.35, rk=.9, gr=1.0, la=70, le=10),
        19: dict(el=170, az=250, yaw=100, y=.2, r=.4, u=2.4, f=.25),
        24: dict(el=176, az=470, yaw=215, y=-.2, r=.3, u=2.35, f=.3, rk=.3, la=60, le=30),
        29: dict(el=180, az=620, yaw=325, wf=14, y=-1.1, r=0, u=1.3, f=1.15, rk=0, gr=-.3, gl=2.9, nod=12),
        31: dict(el=180, az=630, yaw=345, wf=20, y=-1.3, r=0, u=.5, f=1.1, nod=14, gr=-.4, gl=2.9),
        34: dict(el=180, az=630, yaw=360, wf=18, y=-.6, z=-.5, r=0, u=.95, f=1.85, gr=-.2, gl=2.7, nod=-8),
        37: dict(el=180, az=632, yaw=362, wf=24, y=-.75, z=-.6, u=1.05, f=1.85),
        41: dict(el=178, az=628, yaw=358, wf=16, y=-.65, z=-.5, u=1.05, f=1.8),
        46: dict(el=150, az=586, yaw=322, wf=3, y=-.75, z=-.25, k=1.0, r=0, u=.55, f=1.2, gr=-.6, gl=2.3, nod=0),
        50: dict(el=145, az=556, yaw=306, wf=2, y=-.85),
        66: dict(el=146, az=552, yaw=302, wf=0, y=-.8, k=1.0, r=0, u=.6, f=1.2, gr=-.6, gl=2.3),
        78: dict(el=190, az=548, yaw=312, y=-.45, r=.9, u=0, f=1.0, gr=-.3),
    }, hr=((0, 1), (17, 0), (21, 1)), hl=((0, 0), (1, 1), (11, 0), (15, 1), (22, 0), (26, 1), (70, 0)),
        steps=[("left", 2, 8, -.3, -.4, 0, .2), ("right", 16, 28, .8, 1.3, 0, 0), ("left", 20, 28, -.7, -1.0, 0, .2), ("right", 31, 34, .6, 1.5, -20, .05), ("left", 29, 34, -.5, -2.1, 0, .35),
               ("right", 41, 48, .5, 1.5, -60, .15), ("left", 42, 50, -.4, -1.6, 0, .2), ("right", 68, 78, *RF, .25), ("left", 74, 85, *LF, .25)],
        hits=(34,), marks=dict(windup=8, swirl=12, trail_on=14, trail_off=28, recover=68), home=dict(yaw=318, el=214, az=548), heaves=[(50, 70, .06)])


def r():
    """2:20.20-2:21.40, then our own haul. A wheel up to the shoulder, one long lunge behind one arm with the other thrown
    back, the head is twisted in, and his whole weight goes back and turns away with the shaft drawn through both fists."""
    return Pole("r", 96, {
        4: dict(el=62, yaw=-60, wf=-4, y=-.45, z=.1, k=1.0, r=.9, u=.9, f=1.0, gr=.4, la=-30, le=10),
        9: dict(el=200, tilt=14, yaw=-44, wf=-10, y=-.65, z=.25, k=1.25, r=1.3, u=1.0, f=.8, gr=.2, la=-30, le=8),
        13: dict(el=334, tilt=14, yaw=-34, wf=-10, y=-.9, z=.35, k=1.0, r=1.4, u=.6, f=.2, gr=-.9, la=-18, le=6),
        14: dict(el=348, yaw=-30, wf=-8, z=.35),
        18: dict(el=362, tilt=0, az=-8, yaw=78, wf=12, x=-.3, y=-.86, z=-.5, k=-1.5, r=3.2, u=.8, f=.45, gr=-1.7, la=92, le=-4, ll=1.35),
        21: dict(el=363, yaw=89, wf=15, y=-.94, z=-.65, k=-1.6, r=3.3, u=.85, f=.25),
        30: dict(el=362, yaw=88, wf=13, y=-.87, z=-.55, k=-1.5, r=3.3, u=.85, f=.3, gr=-1.7, la=92, le=0),
        33: dict(el=369, az=-2, yaw=80, wf=14, k=-1.2, la=60, le=-10),
        36: dict(el=356, az=-12, yaw=70, wf=16, y=-1.05, z=-.5, k=-.9, r=2.0, u=.6, f=.9, gr=-1.2, gl=.4, la=10, le=-8),
        39: dict(el=362, az=-8, yaw=60, wf=10, z=-.1, k=0, r=1.2, u=.6, f=1.1, gr=-.9, gl=1.2),
        43: dict(el=384, az=6, yaw=-62, wf=-28, y=-.65, z=.75, x=0, k=3.0, r=0, u=.8, f=1.15, gr=.9, gl=3.0, nod=6),
        47: dict(el=392, az=10, yaw=-92, wf=-36, y=-.78, z=.9, k=3.3, r=.1, u=.85, f=1.15, gr=1.2, gl=3.3),
        62: dict(el=390, az=8, yaw=-90, wf=-28, y=-.7, z=.8, k=3.2, r=.1, u=.85, f=1.15, gr=1.1, gl=3.2),
        76: dict(el=372, az=0, yaw=-60, wf=-4, y=-.5, z=.3, k=1.4, r=.7, u=.3, f=1.0, gr=0, gl=2.2, nod=0),
    }, hl=((0, 0), (2, 1), (8, 0), (34, 1), (80, 0)),
        steps=[("right", 8, 18, .15, -3.0, 0, .5), ("left", 11, 20, -.55, 1.8, 60, .05), ("left", 35, 42, -.4, -1.2, 0, .25), ("right", 34, 43, .5, 2.35, -80, .45),
               ("right", 66, 78, *RF, .25), ("left", 74, 86, *LF, .25)],
        travel=[(9, 20, 3.0), (37, 44, -1.2)], hits=(18, 43), marks=dict(windup=9, trail_on=12, trail_off=49, twist=33, recover=66), home=dict(el=326), heaves=[(48, 66, .06)])


def c():
    """0:43.15-0:44.20, then 4:32.20-4:33.10. Turns his back, leaps with a wheel overhead and chops; a low bowed turn
    with the tip skimming the floor, and it is thrown up in front of him with both feet off the ground."""
    return Pole("c", 116, {
        4: dict(el=-10, yaw=-70, y=-.6, wf=4, k=1.25, r=.1, u=.3, f=1.2, gr=-.6, gl=2.2),
        9: dict(el=-130, tilt=40, yaw=40, wf=10, y=-.9, z=.1, r=.4, u=.4, f=1.3, gr=2.2, gl=-.6),
        14: dict(el=-160, tilt=20, yaw=88, wf=6, y=-.95, z=.15, r=.2, u=.6, f=1.2),
        19: dict(el=-250, tilt=0, yaw=100, wf=-10, y=.3, z=0, r=.1, u=1.6, f=1.1, rk=.7, kra=0, kre=0, krl=1.5, gr=1.9, gl=-.4),
        23: dict(el=-400, yaw=150, wf=-4, y=1.3, r=.2, u=1.9, f=1.0, rk=1, kre=0, lk=.9, kla=180, kle=-60, kll=2.0),
        27: dict(el=-555, yaw=250, wf=-10, y=1.7, r=.1, u=1.9, f=.9, k=1.0, gr=-.8, gl=1.9),
        30: dict(el=-585, yaw=282, wf=-16, y=1.5, u=1.85, k=.9, rk=1, lk=.9),
        35: dict(el=-716, yaw=322, wf=36, y=-.65, z=-.1, r=.1, u=.5, f=1.5, k=0, rk=0, lk=0, nod=8, az=-8, gr=-1.1, gl=1.4),
        38: dict(el=-730, yaw=326, wf=46, y=-.9, z=-.2, r=.1, u=.45, f=1.5, k=0),
        48: dict(el=-726, yaw=324, wf=38, y=-.75, z=-.12, r=.1, u=.5, f=1.5, k=0, gr=-1.1, gl=1.4),
        53: dict(el=-740, az=70, yaw=412, wf=14, lean=20, y=-.9, z=-.1, r=.2, u=.1, f=1.4, k=.3, nod=0),
        58: dict(el=-738, az=196, yaw=540, wf=0, lean=46, y=-.7, z=0, r=.3, u=.1, f=1.4, k=.3, gr=-.8, gl=1.6),
        62: dict(el=-742, az=304, yaw=646, lean=36, y=-.85, r=.3, u=-.1, f=1.45, k=.1),
        66: dict(el=-710, az=352, yaw=704, wf=0, lean=4, y=-.6, z=-.3, r=.3, u=.5, f=1.5, k=-.1, gr=-1.1, gl=1.2),
        70: dict(el=-652, az=360, yaw=742, wf=-16, lean=0, y=.5, z=-.2, r=.4, u=1.2, f=1.2, k=.1, rk=.8, kra=0, kre=-20, krl=1.7, lk=.6, kla=180, kle=-50, nod=-6),
        74: dict(el=-636, yaw=752, wf=-20, y=.7, u=1.35, rk=1, lk=.8),
        80: dict(el=-642, yaw=744, wf=-10, y=-.65, rk=0, lk=0, u=1.1),
        92: dict(el=-646, yaw=738, wf=-8, y=-.6, z=-.2, r=.4, u=1.0, f=1.2, k=.1, gr=-.9, gl=1.4),
        104: dict(el=-730, yaw=700, wf=2, y=-.45, r=.9, u=.1, f=1.0, k=.8, gr=-.3, nod=0),
    }, hr=((0, 1), (5, 0), (9, 1)), hl=((0, 0), (1, 1), (20, 0), (26, 1), (98, 0)),
        steps=[("left", 2, 9, -.5, -1.4, 30, .3), ("right", 5, 13, .5, 1.5, -40, .2), ("right", 16, 34, .6, -1.9, 0, 0), ("left", 18, 34, -.6, 1.65, 30, 0),
               ("left", 48, 56, -.6, -1.2, 0, .3), ("right", 52, 60, .7, 1.1, 0, .3), ("left", 57, 64, -.6, -1.5, 0, .2), ("right", 60, 66, .6, 1.3, -30, .2),
               ("left", 66, 80, -.5, 1.4, 30, 0), ("right", 66, 80, .5, -1.5, 0, 0), ("left", 96, 106, *LF, .25), ("right", 102, 113, *RF, .25)],
        travel=[(16, 35, 3.4), (50, 68, 3.6)], hits=(35, 66), heaves=[(38, 50, .05), (80, 96, .05)],
        marks=dict(windup=14, trail_on=24, trail_off=72, turn=50, recover=94), home=dict(yaw=678, el=-754, az=368))


def x():
    """0:51.60-0:52.80 the charge with the spear across the back, 0:58.57-0:59.50 the bowed wheel, 4:38.10 the vault up, and
    1:11.10-1:12.90 the two turns in the air over one tucked knee, the hang, the plunge and the long kneel."""
    return Pole("x", 210, {
        10: dict(el=160, az=0, tilt=0, yaw=-70, wf=6, y=-.9, k=1.25, r=.2, u=.9, f=-.6, gr=-1.0, gl=3.4, nod=6),
        18: dict(el=200, az=40, yaw=-60, wf=10, lean=12, y=-1.0, r=0, u=.6, f=-.84, gr=-1.2, gl=3.7, nod=12),
        32: dict(el=204, az=34, yaw=-66, wf=12, lean=16, y=-1.15, r=0, u=.55, f=-.84, gr=-1.2, gl=3.7, nod=16),
        38: dict(el=184, az=110, yaw=20, wf=0, lean=66, y=-.25, u=.5, nod=4),
        48: dict(el=172, az=480, yaw=390, lean=80, y=-.2, u=.5, f=-.84),
        57: dict(el=186, az=840, yaw=740, lean=76, y=-.22, u=.55, f=-.84, gr=-1.2, gl=3.7),
        63: dict(el=180, az=960, yaw=830, lean=20, y=-.25, r=.6, u=1.9, f=0, k=1.2, gr=.8, gl=2.4),
        69: dict(el=205, az=1080, tilt=-20, yaw=850, lean=0, wf=4, y=-.6, r=.6, u=1.1, f=1.1, gr=1.8, gl=-.5),
        76: dict(el=262, tilt=-55, yaw=832, wf=14, y=-1.1, z=0, r=.4, u=.1, f=1.35, gr=2.2, gl=-.6),
        81: dict(el=290, tilt=-50, yaw=790, wf=12, y=-1.15, r=.3, u=.1),
        85: dict(el=372, tilt=-25, yaw=716, wf=-8, y=.4, z=-.3, r=.2, u=.9, f=1.3, rk=.7, kra=0, kre=-10, krl=1.6, lk=.7, kla=175, kle=-60, kll=2.1, nod=-6),
        92: dict(el=440, tilt=0, yaw=672, wf=-18, y=2.9, r=.2, u=1.5, f=1.1, rk=1, lk=1, gr=1.6, gl=-.4),
        102: dict(el=560, tilt=20, yaw=780, wf=-4, y=4.0, r=.5, u=1.0, f=1.1, kre=8, krl=1.5),
        112: dict(el=690, tilt=34, yaw=960, wf=8, ws=8, y=4.3, r=.6, u=.7, f=1.2, kle=-50),
        122: dict(el=840, tilt=30, yaw=1160, wf=16, ws=0, y=4.4, r=.5, u=.8, f=1.2, gr=.6, gl=1.9),
        132: dict(el=985, tilt=8, yaw=1360, wf=-10, y=4.5, r=.3, u=1.7, f=1.0, k=.2, gr=-.8, gl=1.2),
        138: dict(el=1018, tilt=0, yaw=1384, wf=-26, y=4.6, k=-.6, r=.3, u=2.05, f=.9, gr=-1.2, gl=.6, kre=16, kle=-66, nod=-6),
        145: dict(el=1016, yaw=1380, wf=-30, y=4.55, k=-.6, r=.3, u=2.1, f=.85),
        150: dict(rk=1, lk=1, dig=0, el=1000, yaw=1400, wf=6, y=2.9, k=-.4, r=.1, u=1.3, f=1.0, kre=-10, wp=0, wk=TIP, wx=.1, wy=-3.6, wz=-4.55, gr=-1.0, gl=.4),
        152: dict(dig=1.0),
        156: dict(el=993, yaw=1412, wf=26, y=-1.05, z=.1, wp=1, rk=0, lk=0, gr=-.6, gl=.9, nod=14, dig=1.0),
        161: dict(el=993, yaw=1414, wf=36, y=-1.3, z=.1, nod=24),
        188: dict(el=993, yaw=1414, wf=32, y=-1.22, z=.1, wp=1, gr=-.6, gl=.9, nod=18, dig=1.0),
        196: dict(el=1000, yaw=1404, wf=12, y=-.7, wp=.2, k=.4, r=.6, u=.4, f=1.1, nod=4, dig=.9),
        203: dict(el=1040, wf=4, y=-.45, wp=0, dig=0, r=1.0, u=-.1, f=.95),
    }, hr=((0, 1), (104, 0), (110, 1)), hl=((0, 0), (8, 1), (60, 0), (67, 1), (94, 0), (101, 1), (111, 0), (118, 1), (198, 0)),
        steps=[("left", 2, 10, -.6, -1.4, 10, .25), ("right", 6, 15, .6, 1.5, -50, .2), ("left", 34, 41, -.7, -1.1, 0, .2), ("right", 38, 45, .7, 1.0, 0, .2), ("left", 43, 50, -.7, 1.0, 0, .2),
               ("right", 47, 54, .7, -1.1, 0, .2), ("left", 52, 59, -.7, -1.0, 0, .2), ("right", 57, 64, .6, 1.0, 0, .2), ("left", 64, 73, -.5, -1.6, 20, .3), ("right", 68, 76, .6, 1.4, -40, .2),
               ("left", 84, 156, -.55, -1.0, 0, 0), ("right", 84, 156, .6, 1.5, -40, 0), ("right", 192, 203, *RF, .25), ("left", 197, 208, *LF, .2)],
        travel=[(66, 90, 3.0)], hits=(85, 156), marks=dict(windup=22, trail_on=40, rise=78, wheel=105, hang=138, trail_off=162, recover=190),
        home=dict(yaw=1398, wf=2, az=1088, el=1046))


COMBO = {"m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
SKILLS = {"q": q, "e": e, "r": r, "c": c, "x": x}
ALL = {"idle": idle, "walk": walk, **COMBO, "air1": air1, "air2": air2, **SKILLS}
SEAMS = {"m1_1": 53, "m1_2": 41, "m1_3": 53, "m1_4": 60, "m1_5": 72}
# which frames of ours go with which seconds of the film
BESIDE = {"m1_1": [(0, 41.37), (7, 41.47), (11, 41.60), (13, 41.67), (16, 41.73), (24, 41.87), (28, 41.97), (32, 42.03), (37, 42.10), (41, 42.18), (44, 42.27), (53, 42.43)],
          "m1_2": [(0, 42.45), (5, 42.53), (8, 42.57), (10, 42.60), (12, 42.65), (15, 42.72), (19, 42.83), (23, 42.90), (27, 42.95), (30, 43.00), (41, 43.10)],
          "m1_3": [(0, 58.57), (4, 58.60), (8, 58.65), (12, 58.70), (16, 58.80), (20, 58.90), (23, 59.00), (25, 59.05), (30, 59.20), (35, 59.37), (38, 59.50), (42, 59.57), (46, 59.67), (53, 59.80)],
          "m1_4": [(0, 59.80), (5, 53.73), (9, 53.87), (14, 53.93), (17, 54.07), (22, 54.13), (25, 54.22), (32, 140.25), (36, 140.3), (42, 140.40), (46, 140.47), (49, 140.57), (55, 140.8), (60, 141.0)],
          "m1_5": [(0, 277.67), (5, 277.83), (9, 277.97), (13, 278.13), (17, 278.18), (21, 278.27), (24, 278.30), (28, 278.37), (32, 278.47), (36, 278.55), (43, 278.60), (48, 278.68), (52, 278.77), (70, 278.95)],
          "air1": [(0, 71.07), (5, 71.13), (12, 71.20), (16, 71.27), (20, 71.33), (25, 71.43), (32, 71.5)],
          "air2": [(5, 70.45), (11, 70.65), (17, 70.9), (22, 71.8), (27, 71.93), (31, 72.0), (34, 72.1), (38, 72.2), (50, 72.5)],
          "q": [(8, 277.97), (11, 278.13), (14, 278.20), (18, 278.27), (22, 278.33), (28, 63.70), (32, 63.80), (37, 63.87), (41, 63.97), (50, 64.1)],
          "e": [(0, 274.0), (5, 274.1), (9, 274.15), (13, 274.25), (19, 274.3), (24, 274.35), (29, 274.45), (31, 274.55), (34, 274.62), (40, 274.7), (50, 274.9), (60, 275.3)],
          "r": [(0, 140.15), (4, 140.25), (9, 140.3), (13, 140.40), (18, 140.47), (21, 140.57), (30, 141.0)],
          "c": [(4, 43.17), (9, 43.23), (14, 43.33), (19, 43.47), (23, 43.53), (27, 43.57), (30, 43.63), (35, 43.77), (38, 43.8), (53, 272.3), (58, 272.45), (62, 272.6), (66, 272.7)],
          "x": [(18, 52.4), (38, 58.95), (48, 59.2), (57, 59.4), (85, 278.27), (92, 70.45), (102, 71.17), (112, 71.3), (122, 71.5), (132, 71.7), (142, 71.9), (150, 72.0), (156, 72.1), (170, 72.5)]}


def check(names):
    for name in names:
        c = ALL[name]()
        fr = c.frames()
        low, deep, legs = [], [], []
        for f, p in enumerate(fr):
            w = p["RW"]
            ends = min(w.point((0, 0, -TIP))[1], w.point((0, 0, BUTT))[1])
            if ends < -3.03:
                low.append((f, round(ends, 2)))
            worst = 0
            for k in SHAFT:
                q = np.array(w.point((0, 0, -k)))
                for part in ("Torso", "Head"):
                    loc = np.abs(np.array(p[part].inv().point(tuple(q))))
                    worst = max(worst, (np.array(B.SIZES[part]) / 2 - loc).min())
            if worst > .05:
                deep.append((f, round(worst, 2)))
            worst = 0
            for k in SHAFT:
                q = w.point((0, 0, -k))
                for part in ("RL", "LL"):
                    loc = np.abs(np.array(p[part].inv().point(q)))
                    worst = max(worst, (np.array(B.SIZES[part]) / 2 - loc).min())
            if worst > .15:
                legs.append(f)
        grab = [m for m in c.misses if m[1] in "RL" and m[2] > .15]
        foot = [(a, b, round(m, 2)) for a, b, m in c.misses if b not in "RL"]
        # how far the shaft goes round in a fist that holds it alone
        alone, most, run = 0, 0, None
        for a, b in zip(fr, fr[1:]):
            one = a["grip"] < .5 and a["hold"]["RW"] != "N" and a["hold"]["RW"] == b["hold"]["RW"]
            arm = a["hold"]["RW"] + "A" if one else None
            if not one or run != arm:
                alone = 0
            run = arm
            if one:
                alone += np.degrees(np.arccos(np.clip(np.dot((a[arm].inv() * a["RW"]).z, (b[arm].inv() * b["RW"]).z), -1, 1)))
                most = max(most, alone)
        print(f"{name:6} floor {low[:6]} body {deep[:10]} legs {legs}\n       hands off {[(a, b, round(m, 2)) for a, b, m in grab][:10]} feet off {foot[:10]} alone in a fist {most:.0f} deg")
        for k, h in c.marks.items():
            if k.startswith("hit"):
                t = fr[h]["RW"].point((0, 0, -TIP))
                print(f"       {k} f{h} tip {tuple(round(v, 1) for v in t)}")


def cell(c, f, view, px, label, mark=False, rise=0):
    rise = rise or max(0, c.frames()[f]["Torso"].p[1] - 1.3) * .85
    s = D.Shot(px, view, look=(0, -.1 + rise, 0), fov=48)
    s.floor(c.moved(f))
    p = c.frames()[f]
    if c.spin:
        turn = R.ry(c.spin(f))
        p = {k: turn * v if isinstance(v, CF) else v for k, v in p.items()}
    s.body(p, "spear")
    return s.done(label, mark)


def film(names, step=2, px=230):
    os.makedirs(OUT, exist_ok=True)
    for name in names:
        c = ALL[name]()
        st = {"idle": 12, "walk": 3}.get(name, 3 if c.length > 110 else step)
        hits = [v for k, v in c.marks.items() if k.startswith("hit")]
        cells = [cell(c, f, view, px, f"{name} f{f} {view}", any(abs(f - h) < st / 2 + .1 for h in hits))
                 for view in ("game", "side") for f in range(0, c.length + 1, st)]
        D.sheet(cells, 10, os.path.join(OUT, name + ".jpg"))


def beside(names, px=250):
    """Ours under the film, moment by moment."""
    for name in names:
        c, pairs = ALL[name](), BESIDE[name]
        rows = []
        for a in range(0, len(pairs), 7):
            part = pairs[a:a + 7]
            top, mid, low = [], [], []
            for f, t in part:
                raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", FILM, "-frames:v", "1", "-vf",
                                      f"crop=760:640:{CROP.get(name, 560)}:340,scale={px}:-2", "-f", "image2pipe", "-vcodec", "png", "-"],
                                     capture_output=True, check=True).stdout
                import io
                im = Image.open(io.BytesIO(raw)).convert("RGB")
                box = Image.new("RGB", (px, px))
                box.paste(im, (0, (px - im.height) // 2))
                top.append(box)
                mid.append(cell(c, f, "side", px, f"{name} f{f} = {t}"))
                low.append(cell(c, f, "game", px, ""))
            for r in (top, mid, low):
                rows += r + [Image.new("RGB", (px, px))] * (7 - len(r))
        D.sheet(rows, 7, os.path.join(OUT, "beside_" + name + ".jpg"))


CROP = {}


def one(job):
    """One picture of the film strip: game and side next to each other."""
    i, name, f, base, text, folder = job
    c = MADE.setdefault(name, None) or MADE.__setitem__(name, ALL[name]()) or MADE[name]
    im = Image.new("RGB", (1080, 540))
    rise = max(0, c.frames()[f]["Torso"].p[1] - 1.3) * .85
    p = c.frames()[f]
    if c.spin:
        p = {k: R.ry(c.spin(f)) * v if isinstance(v, CF) else v for k, v in p.items()}
    for k, view in enumerate(("game", "side")):
        s = D.Shot(540, view, look=(0, -.1 + rise, 0), fov=50)
        s.floor(base + c.moved(f))
        s.body(p, "spear")
        im.paste(s.done(text if k == 0 else "side").convert("RGB"), (540 * k, 0))
    im.save(os.path.join(folder, f"{i:05d}.png"))


MADE = {}
SAY = {"m1_1": "1 Scoop and Thrust", "m1_2": "2 Crane Chop", "m1_3": "3 Bowed Wheel", "m1_4": "4 Three and the Lunge", "m1_5": "5 Vault",
       "air1": "air 1", "air2": "air 2"}


def video(_):
    """The chain through its seams, the air attacks and the abilities, at full and then at quarter speed."""
    import multiprocessing
    import tempfile
    runs = [("idle", 0, 60), ("walk", 0, 32), ("walk", 0, 32)] + [(n, 0, SEAMS[n]) for n in list(COMBO)[:4]] + [("m1_5", 0, 112)]
    runs += [(n, 0, ALL[n]().length) for n in ("air1", "air2", *SKILLS)]
    with tempfile.TemporaryDirectory() as folder:
        jobs, base = [], 0
        for name, a, b in runs:
            c = ALL[name]()
            for f in range(a, b):
                jobs.append((len(jobs), name, f, base, SAY.get(name, name), folder))
            base += c.moved(b)
        with multiprocessing.Pool(6) as pool:
            pool.map(one, jobs, 20)
        out = os.path.join(OUT, "preview.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "60", "-i", os.path.join(folder, "%05d.png"), "-filter_complex",
                        "[0]split[a][b];[b]setpts=4*PTS[c];[a][c]concat=n=2:v=1,fps=60", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p",
                        "-movflags", "+faststart", out], check=True)
        print(out, len(jobs), "frames", os.path.getsize(out))


def export(_):
    head = "--!strict\n-- generated by art/combat/r6/races6/spear_new.py, never edited by hand\n"
    for file, names in (("Clips6Spear.luau", ["idle", "walk", *COMBO, "air1", "air2"]), ("Clips6SpearSkills.luau", list(SKILLS))):
        text = head + "return {\n" + "".join(K.block("spear_" + n, ALL[n]()) for n in names) + "}\n"
        assert len(text) < 200000, (file, len(text))
        with open(os.path.join(DATA, file), "w", newline="\n") as out:
            out.write(text)
        print(file, len(text))

if __name__ == "__main__":
    names = sys.argv[2:] or list(ALL)
    {"check": check, "film": film, "beside": beside, "video": video, "export": export}[sys.argv[1]](names)
