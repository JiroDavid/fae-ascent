"""Umbral's katana: the five abilities and both blows of a jump, in the grip and the guard of katana_two.py (2027-01-01).

    cd art/combat/r6; P=/mnt/e/tools/fae-py/bin/python3
    $P -B races6/katana_skills_new.py check | film | beside | video | export  [clips]

Forms: docs/combat/KATANA.md 2, 4, 5, 9. Films: anime-refs/2027-01-01/katana_*.mp4 and E:/oriental sword mocap.mp4.
A row says where the right fist is as the chest sees it (r u f), where the blade points (az from the chest, + to his left;
el over the floor, past 90 it goes on over his head, below -90 on round a wheel) and the body: yaw, lean, side as the chest
bows, wf ws (all of him towards the foe, to his left; 360 is a somersault), x y z the hips. rk kra kre krl (lk ..): a leg
off the floor, how much, where it points and how long. at: where on the handle the left hand is, below 0 on the spine of
the blade. dig: how deep the point may go. out: studs the blade is drawn out of the scabbard while it is in nobody's hand.
The edge is not written down: it goes first wherever the blade moves, `edge` {frame: (az, el)} turns it where it rests.
"""
import io
import os
import re
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import rigmath as R
import body6 as B
import draw6 as D
import hold6 as H
import katana_two as K
from clip6 import Six
from rigmath import CF
from spear_new import turn_about, smooth

ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
OUT = os.path.join(ROOT, "art", "out", "work", "moves-2027-01-01", "katana_skills")
DATA = os.path.join(ROOT, "src", "shared", "Data")
REFS = "/mnt/e/Roblox Games/anime-refs/2027-01-01/katana_%s.mp4"
MOCAP = "/mnt/e/oriental sword mocap.mp4"
TIP, TWO, FLOOR = K.TIP, K.TWO, K.FLOOR
MOST, LEAST = B.REACH + B.SLIDE[1], B.REACH + B.SLIDE[0]
BOXES = ((np.array((0, 0, 0)), np.array((1.0, 1.0, .5))), (np.array((0, 1.6, 0)), np.array((.6, .6, .6))))
# as Data/WeaponTypes hangs it: the edge up, the way a sword is worn for iai
_z = R.unit((0, .3, -.95))
SAYA = CF((-1.15, -.65, -.55), (-1, 0, 0), R.cross(_z, (-1, 0, 0)), _z)
RF, LF = (.62, -.75, -4.), (-.62, .7, 16.)
REACHING = 6
HOME = dict(K.HOME, wf=0., ws=0., at=TWO, dig=0., out=0., gz=1.,
            rk=0., kra=0., kre=-60., krl=1.9, lk=0., kla=0., kle=-60., kll=1.9)


class Form(Six):
    """grip, left as in katana_two.Cut. saya: [(from, to)] frames the blade is in the scabbard. lifts: [(from, to)] the sword is only raised, so the edge need not lead. steps: (foot, from, to, x, z,
    turn, lift), where it lands as the root sees it."""

    def __init__(self, name, length, rows, grip, left=(), steps=(), hits=(), marks=(), saya=(), edge=(), turns=0, early=2.5,
                 heaves=(), lifts=()):
        super().__init__("umbral_" + name, "katana", length, None)
        self.travels, self.grips, self.lefts, self.saya = [], grip, left or ((0, K.FRONT),), saya
        self.lifts = lifts
        self.steps, self.edge = sorted(steps, key=lambda s: s[1]), dict(edge)
        keys = {f: dict(v) for f, v in rows.items()}
        keys[0] = {**HOME, **keys.get(0, {})}
        keys[length] = {**HOME, "yaw": HOME["yaw"] + 360 * turns, "wf": self.turned(rows, "wf"), "el": HOME["el"] + self.turned(rows, "el"),
                        **keys.get(length, {})}
        self.num = {n: K.pchip(sorted((f, v[n]) for f, v in keys.items() if n in v), length) for n in HOME}
        f = np.arange(length + 1.)
        for h in hits:
            ahead = early * np.exp(-((f - h + 2) / 3.5) ** 2)
            for n in ("yaw", "z"):
                turned = np.interp(np.minimum(f + ahead, length), f, self.num[n])
                if n == "yaw":
                    self.num["az"] = self.num["az"] - (turned - self.num[n])
                self.num[n] = turned
        for a, b, deep in heaves:
            w = smooth(np.minimum(f - a, b - f) / 5)
            s = 2 * np.pi * (f - a) / 32
            self.num["y"] -= deep * w * np.sin(s)
            self.num["lean"] += 20 * deep * w * np.sin(s - .6)
            self.num["u"] += .4 * deep * w * np.sin(s - .8)
        for i, h in enumerate(hits):
            self.mark(f"hit{i + 1}", h)
        for k, h in dict(marks).items():
            self.mark(k, h)

    @staticmethod
    def turned(rows, name):
        """The whole turns the last row that names it has gone."""
        last = [v[name] for _, v in sorted(rows.items()) if name in v]
        return 360 * round((last[-1] - (HOME[name] if name == "el" else 0)) / 360) if last else 0

    def moved(self, frame):
        return 0.

    def ground(self, name, f):
        at = RF if name == "right" else LF
        for foot, a, b, x, z, turn, lift in self.steps:
            if foot != name or f <= a:
                continue
            if f >= b:
                at = (x, z, turn)
                continue
            e = float(smooth((f - a) / (b - a)))
            now = [p + (q - p) * e for p, q in zip(at, (x, z, turn))]
            return now[0], now[1], lift * np.sin(np.pi * (f - a) / (b - a)), now[2]
        return at[0], at[1], 0., at[2]

    def torso(self, v):
        far = np.radians(np.hypot(v["wf"], v["ws"]))
        t = R.ry(np.radians(v["yaw"])) * R.rx(-np.radians(v["lean"])) * R.rz(np.radians(v["side"]))
        if far > 1e-4:
            t = turn_about((-v["wf"], 0, v["ws"]), far) * t
        # a lean turns about the hips, a somersault about his middle
        over = float(smooth((np.degrees(far) - 50) / 60) * smooth((310 - np.degrees(far)) / 60)) if far < np.radians(361) else 0
        up = np.array(t.y) * (1 - over) + np.array((0, 1, 0)) * over
        return t.at(tuple(np.array((v["x"], -1 + v["y"], v["z"])) + up))

    def sheathed(self, f):
        """1 while the scabbard has the blade."""
        return max([min(1., (f - a + 1) / 4, (b - f + 1) / 4) for a, b in self.saya if a <= f <= b] or [0.])

    def frames(self):
        if getattr(self, "made", None):
            return self.made
        n = self.length
        v = self.num
        seen = [{k: float(s[f]) for k, s in v.items()} for f in range(n + 1)]
        T = [self.torso(s) for s in seen]
        on = np.array([[g for a, g in self.grips if a <= f][-1] for f in range(n + 1)], float)
        # the whole grip while it lasts, and the hand on its way there and back before and after it
        soft = []
        for f in range(n + 1):
            far = 2 if [w for a, w in self.lefts if a <= f][-1] == "saya" else REACHING
            soft.append(smooth(max(on[j] * (1 - abs(f - j) / far) for j in range(max(0, f - far), min(n, f + far) + 1))))
        soft = np.array(soft, float)
        tight = np.array([np.mean(on[max(0, f - 1):f + 2]) for f in range(n + 1)])
        put = np.array([self.sheathed(f) for f in range(n + 1)])
        place = np.array([t.point((s["r"], s["u"], -s["f"])) for s, t in zip(seen, T)])
        blade = K.away(v["yaw"] + v["az"], v["el"])
        joint = np.array([t.point((1.5, B.SHOULDER, 0)) for t in T])
        other = np.array([t.point((-1.5, B.SHOULDER, 0)) for t in T])
        for _ in range(60):
            line = place - joint
            far = np.linalg.norm(line, axis=1, keepdims=True)
            place = joint + line / far * np.clip(far, LEAST, MOST)
            line = place - blade * v["at"][:, None] - other
            far = np.linalg.norm(line, axis=1, keepdims=True)
            place = place - line / far * (np.maximum(0, far - MOST) + np.minimum(0, far - LEAST)) * tight[:, None] * .6
        line = place - joint
        far = np.linalg.norm(line, axis=1, keepdims=True)
        place = joint + line / far * np.clip(far, LEAST, MOST)
        for f in range(n + 1):
            low = (FLOOR - v["dig"][f] - place[f, 1]) / TIP
            if blade[f, 1] < low and put[f] < 1:
                flat = K.norm(blade[f] * [1, 0, 1])
                blade[f] = flat * np.sqrt(1 - low ** 2) + [0, low, 0]
        edge = self.edges(place, blade)
        out, was = [], {"R": None, "L": None}
        self.led = None
        for f, (s, t) in enumerate(zip(seen, T)):
            z, y = -blade[f], edge[f]
            held = CF(tuple(place[f]), tuple(np.cross(y, z)), tuple(y), tuple(z))
            block, held, miss = B.arm(t, "R", held, was["R"])
            was["R"] = t.inv() * block
            p = {"Torso": t, "RA": block, "RW": held, "hold": {"RW": "R", "LW": "L"}, "grip": float(soft[f]), "grip_at": s["at"]}
            if put[f] > 0:
                home = t * SAYA * R.move(0, 0, s["out"])
                w = float(smooth(put[f]))
                p["RW"] = R.from_quat(R.slerp(held.quat(), home.quat(), w), R.add(R.mul(held.p, 1 - w), R.mul(home.p, w)))
                p["hold"]["RW"] = "N"
            p["LA"], p["LW"] = self.free(f, t, p["RW"], float(soft[f]), was, s["at"])
            if s["at"] < 0:
                # the palm is where this clip puts it, the game only knows a hand round the handle
                p["grip"] = 0.
            face = (np.degrees(np.arctan2(t.z[0], t.z[2])) + 180) % 360 - 180
            look = float(smooth((175 - abs(face)) / 50)) * s["gz"] * float(smooth((t.y[1] + .2) / .5))
            p["Head"] = B.head(t, {"ride": 0, "gaze": look, "head": (s["nod"], 0, 0)})
            for name, side, sign, a in (("right", "R", .5, ("rk", "kra", "kre", "krl")), ("left", "L", -.5, ("lk", "kla", "kle", "kll"))):
                gx, gz, lift, toe = self.ground(name, f)
                ride = float(np.clip(s[a[0]], 0, 1))
                sole = R.sole((gx, gz, lift, toe, 0), (0, None))
                if ride > 0:
                    sole = R.blend(sole, t * CF(tuple(np.array((sign, B.HIP, 0)) + K.away(s[a[1]], s[a[2]]) * s[a[3]])), ride)
                p[side + "L"], _ = B.leg(t, side, sole, ride)
            out.append(p)
        self.made = out
        return out

    def free(self, f, t, sword, soft, was, at):
        i = max(k for k, (a, _) in enumerate(self.lefts) if a <= f)
        a, here = self.lefts[i]
        there = self.lefts[max(0, i - 1)][1]
        joint = np.array((-1.5, B.SHOULDER, 0))
        ways = [np.array(SAYA.p) - joint + (.1, 0, 0) if w == "saya" else K.away(w[1], w[2]) * 1.5 for w in (there, here)]
        goal = round_him(*ways, float(smooth((f - a) / 7)))
        on = np.array(t.inv().point(sword.point((0, -.62 * min(1, max(0, -at)), at)))) - joint
        goal = joint + round_him(goal, on, soft)
        block, held, _ = B.arm(t, "L", R.grasp(t.point(tuple(goal)), t.turn((0, 0, -1)), (0, -1, 0)), was["L"])
        was["L"] = t.inv() * block
        return block, held

    def edges(self, place, blade):
        """katana_two.Cut.edges, surest on the blows, and the places where a row of `edge` says where it looks."""
        n = len(place)
        speed = np.gradient(place + blade * TIP, axis=0)
        ref = H.carried(blade)
        down, side = ref[:, :, 0], ref[:, :, 2]
        x, y = (speed * down).sum(1), (speed * side).sum(1)
        w = np.clip(np.hypot(x, y) / .5, 0, 1) ** 2
        sure = 1 + sum(3 * np.exp(-((np.arange(n) - h) / 1.5) ** 2) for k, h in self.marks.items() if k.startswith("hit"))
        for a, b in self.lifts:
            w[a:b + 1] *= .04
        goal = np.arctan2(y, x)
        hang = np.arctan2(-side[:, 1], -down[:, 1])
        flat = np.clip(np.hypot(side[:, 1], down[:, 1]), 0, 1)
        angles = np.arange(-720, 721, 5)
        c = np.radians(angles)
        cost = (12 * (w * sure)[:, None] * np.sin((c - goal[:, None]) / 2) ** 2
                + (.6 * (1 - w) * flat)[:, None] * np.sin((c - hang[:, None]) / 2) ** 2)
        for at, way in self.edge.items():
            for f in range(max(0, at - 8), min(n, at + 9)):
                g = K.away(*map(float, way))
                near = np.exp(-((f - at) / 3) ** 2)
                cost[f] = cost[f] * (1 - .9 * near) + 10 * near * np.sin((c - np.arctan2(side[f] @ g, down[f] @ g)) / 2) ** 2
        cost[0] = cost[0] * 30 + 1e5 * (np.abs(angles) > 180)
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
        for at in (0, n - 1):
            near = np.clip(1 - np.abs(np.arange(n) - at) / 6, 0, 1)
            a += ((hang[at] - a[at] + np.pi) % (2 * np.pi) - np.pi) * near
        a = a[:, None]
        return K.norm(down * np.cos(a) + side * np.sin(a))


def round_him(p, q, k):
    """From p to q on a circle round the shoulder, in front of him when they are opposite."""
    a, b = np.linalg.norm(p), np.linalg.norm(q)
    u, v = np.array(p) / a, np.array(q) / b
    if u @ v < -.9:
        v = K.norm(v + (-.25, 0, -.35))
    t = np.arccos(np.clip(u @ v, -1, 1))
    way = u if t < 1e-3 else (np.sin((1 - k) * t) * u + np.sin(k * t) * v) / np.sin(t)
    return way * (a * (1 - k) + b * k) if k < 1 else np.array(q)


def both(a, b, c, d):
    """Back onto the feet of the guard."""
    return [("right", a, b, *RF, .25), ("left", c, d, *LF, .2)]


# ---------------------------------------------------------------- the abilities
def q():
    """Blackglass Rush, iai. Noto in six frames, he sinks onto the hilt and is gone; nukitsuke at the far end, hilt first and
    the scabbard pulled back; held on one long line. Then he stands up, and the guard clicks home."""
    return Form("q", 86, {
        3: dict(r=.2, u=.25, f=1.45, az=52, el=30, yaw=20, lean=10, y=-.6),
        6: dict(r=-.25, u=.05, f=1.45, az=116, el=6, yaw=34, lean=22, y=-1.05, z=.1, out=1.1, nod=4),
        9: dict(r=-.35, u=-.2, f=1.25, az=150, el=-14, yaw=46, lean=34, y=-1.45, z=.3, out=0, nod=10),
        12: dict(r=-.35, u=-.2, f=1.25, yaw=52, lean=38, y=-1.55, z=.3, nod=10),
        14: dict(r=-.1, u=.15, f=1.6, az=128, el=-2, yaw=42, lean=38, y=-1.45, z=-.3, out=1.2),
        16: dict(r=.7, u=.15, f=1.75, az=72, el=0, yaw=14, lean=32, y=-1.4, z=-.6, nod=4),
        18: dict(r=1.5, u=.3, f=1.75, az=18, el=7, yaw=-26, lean=24, y=-1.4, z=-.8, nod=0),
        20: dict(r=2.4, u=.6, f=1.35, az=-26, el=15, yaw=-52, lean=19, side=-3, y=-1.38, z=-.85),
        23: dict(r=2.75, u=.8, f=.95, az=-46, el=20, yaw=-62, lean=17, side=-4, y=-1.36, z=-.85),
        31: dict(r=2.8, u=.85, f=.85, az=-50, el=22, yaw=-65, lean=16, side=-4, y=-1.3, z=-.82),
        36: dict(r=1.5, u=.6, f=1.5, az=10, el=32, yaw=-20, lean=6, side=0, y=-.5, z=-.35),
        40: dict(r=-.1, u=.2, f=1.45, az=92, el=12, yaw=12, lean=0, y=-.1, z=-.05, out=1.3),
        43: dict(r=-.35, u=-.05, f=1.3, az=140, el=-8, yaw=18, lean=-2, y=-.05, z=0, out=1.1, nod=8),
        46: dict(out=.45, nod=14),
        48: dict(r=-.35, u=-.2, f=1.2, az=150, el=-14, yaw=14, lean=2, y=-.14, out=0, nod=18),
        58: dict(r=-.35, u=-.2, f=1.2, az=150, el=-14, yaw=14, lean=0, y=-.1, out=0, nod=14),
        63: dict(r=-.1, u=0, f=1.5, az=118, el=-4, yaw=24, lean=6, y=-.35, out=1.3, nod=4),
        69: dict(r=.55, u=.1, f=1.55, az=40, el=12, yaw=12, lean=8, y=-.4, nod=0),
        76: dict(r=.4, u=-.1, f=1.25, az=-14, el=26, yaw=7),
    }, [(0, 1), (2, 0), (74, 1)], [(0, K.FRONT), (1, "saya"), (16, ("way", 140, -42)), (34, "saya"), (66, K.FRONT)],
        steps=[("right", 3, 8, .75, -1.1, -6, .15), ("left", 4, 9, -.75, 1.0, 40, .05), ("right", 12, 18, .6, -2.4, 0, .5), ("left", 13, 20, -.7, 1.75, 50, .2),
               ("left", 32, 40, -.45, .35, 14, .1), ("right", 32, 42, .45, -.3, -6, .15), *both(60, 68, 62, 72)],
        hits=(18, 48), marks=dict(windup=5, gone=12, trail_on=14, trail_off=23, noto=41, recover=60), saya=((7, 14), (42, 63)))


def e():
    """Night Petals. Waki, and a cut at the shins with the knee on the floor; the blade stays where it went and the body turns
    on under it, jumps, and brings it round level with both hands. He lands on one leg, the point high behind the cut."""
    return Form("e", 72, {
        4: dict(r=1.5, u=-.1, f=1.15, az=-66, el=12, yaw=-34, lean=12, y=-.8, z=.1),
        8: dict(r=2.0, u=-.55, f=.55, az=-96, el=-10, yaw=-62, lean=26, side=-3, y=-1.45, z=.2, nod=-4),
        10: dict(r=1.7, u=-.5, f=1.0, az=-82, el=-11, yaw=-46, lean=28, y=-1.5),
        13: dict(r=.5, u=-.4, f=1.5, az=-18, el=-9, yaw=-12, lean=27, side=2, y=-1.55, z=-.4, nod=0),
        16: dict(r=.8, u=-.3, f=1.75, az=18, el=-6, yaw=68, lean=24, side=5, y=-1.5, z=-.45),
        20: dict(r=1.0, u=-.1, f=1.75, az=18, el=-2, yaw=108, lean=20, side=4, y=-1.4, z=-.3),
        24: dict(r=1.5, u=.0, f=1.5, az=-40, el=2, yaw=176, lean=18, side=0, y=-1.0, z=-.1, rk=0, lk=0),
        28: dict(r=1.9, u=.25, f=1.1, az=-72, el=6, yaw=254, lean=14, y=.7, wf=0, ws=0, rk=.9, lk=.9, kra=-170, kre=-46, krl=2.1, kla=0, kle=-20, kll=1.5),
        32: dict(r=1.8, u=.3, f=1.3, az=-58, el=5, yaw=316, lean=18, wf=6, ws=-14, y=1.45, rk=1, lk=1, kre=-20),
        34: dict(r=1.2, u=.25, f=1.5, az=-46, el=3, yaw=338, wf=10, ws=-16, y=1.5),
        36: dict(r=.55, u=.25, f=1.6, az=-20, el=3, yaw=358, lean=16, wf=10, ws=-12, y=1.35, kra=-160, kre=-14),
        38: dict(r=.7, u=.4, f=1.8, az=4, el=10, yaw=426, lean=6, wf=4, ws=-4, y=.8, rk=.5),
        41: dict(r=.75, u=.85, f=1.7, az=26, el=28, yaw=452, lean=-4, wf=0, ws=8, y=-.2, rk=0, lk=1, kla=-6, kle=-14, kll=1.55),
        45: dict(r=.7, u=1.1, f=1.55, az=34, el=40, yaw=460, lean=-8, ws=9, y=-.3),
        54: dict(r=.7, u=1.15, f=1.5, az=37, el=43, yaw=463, lean=-8, ws=9, y=-.24, lk=1),
        61: dict(r=.6, u=.4, f=1.4, az=0, el=34, yaw=406, lean=4, ws=2, y=-.4, lk=.2),
        65: dict(lk=0),
    }, [(0, 1), (3, 0), (11, 1), (15, 0), (34, 1), (38, 0), (64, 1)],
        [(0, K.FRONT), (3, ("way", -4, -20)), (15, K.REAR), (24, ("way", 100, -6)), (30, ("way", 20, -8)), (38, ("way", 176, -22)), (57, K.FRONT)],
        steps=[("right", 2, 8, .95, -.35, -40, .2), ("left", 3, 9, -.8, 1.3, 20, .1), ("right", 9, 13, .7, -1.7, 0, .25), ("left", 18, 24, -.9, -.6, 120, .3),
               ("right", 20, 27, .2, .2, 160, .3), ("right", 29, 40, .2, -.1, 20, 0), ("left", 30, 42, -.5, -.9, 20, 0), *both(62, 70, 58, 66)],
        hits=(13, 36), turns=1, marks=dict(windup=7, trail_on=9, throw1=13, trail_off=19, leap=25, throw2=36, land=41, recover=54), heaves=[(43, 56, .05)])


def r():
    """Smoke Veil, tsuka-ate. The sword goes up like a stake and the pommel comes down on the bomb, he kneels behind the
    upright blade; then back over his head out of the smoke, and waits in kasumi, the point at their eyes."""
    return Form("r", 72, {
        4: dict(r=.35, u=.45, f=1.15, az=-10, el=62, yaw=0, lean=0, y=-.5),
        9: dict(r=.45, u=1.35, f=1.0, az=-10, el=94, yaw=-4, lean=-14, y=.12, z=.15, nod=-8),
        11: dict(r=.45, u=1.4, f=1.0, el=96, lean=-15, y=.14),
        14: dict(r=.3, u=-.55, f=1.5, az=-20, el=84, yaw=-6, lean=10, y=-1.5, z=-.35, nod=8),
        16: dict(r=.3, u=-.62, f=1.5, el=82, lean=12, y=-1.6, z=-.35, nod=12),
        21: dict(r=.3, u=-.58, f=1.5, el=84, lean=9, y=-1.52, z=-.3, wf=0, nod=8),
        25: dict(r=.3, u=-.1, f=1.25, el=92, lean=2, y=-.2, z=0, wf=-14, rk=.2, lk=.2, nod=-10),
        28: dict(r=.35, u=.0, f=1.2, el=150, lean=14, y=1.3, z=.25, wf=-86, rk=1, lk=1, kra=0, kre=-32, krl=1.5, kla=0, kle=-20, kll=1.45),
        32: dict(r=.35, u=.0, f=1.2, el=240, lean=22, y=2.0, z=.45, wf=-196, kre=-12, kle=-4),
        36: dict(r=.4, u=.1, f=1.25, el=318, lean=12, y=1.2, z=.5, wf=-300, yaw=-8, rk=1, lk=1, nod=0),
        39: dict(r=.5, u=.45, f=1.3, az=-2, el=348, lean=6, y=0, wf=-350, yaw=-18, rk=.3, lk=.3),
        42: dict(r=.55, u=.72, f=1.35, az=12, el=360, yaw=-32, lean=14, y=-1.3, z=.45, wf=-360, rk=0, lk=0, nod=0),
        45: dict(r=.55, u=.78, f=1.35, az=13, el=362, yaw=-36, lean=10, y=-1.1, z=.5),
        55: dict(r=.55, u=.8, f=1.3, az=14, el=362, yaw=-37, lean=9, y=-1.06, z=.5),
        64: dict(r=.4, u=.1, f=1.2, az=-8, el=376, yaw=-8, lean=7, y=-.6, z=.15),
    }, [(0, 1), (8, 0), (12, 1)], [(0, K.FRONT), (7, ("way", -14, 30))],
        steps=[("right", 11, 15, .8, -1.5, -6, .5), ("left", 11, 16, -.75, 1.1, 20, .1), ("right", 24, 41, .75, 1.55, -40, 0), ("left", 24, 41, -.5, -1.15, 0, 0),
               ("right", 55, 64, *RF, .25), ("left", 60, 69, *LF, .2)],
        hits=(14,), marks=dict(windup=8, smash=14, spring=23, land=42, recover=55), edge={45: (0, 88), 52: (0, 88)}, lifts=[(0, 10)], heaves=[(43, 58, .05)])


def c():
    """Mirror of Night. Both hands drive the point down into his own shadow; it holds, he hauls, and kiri-age tears it out
    of the ground to the sky, from the knee to the tips of his toes. Jodan, and the long slow way down."""
    rows = {
        4: dict(r=.5, u=1.0, f=1.15, az=-12, el=38, yaw=0, lean=-4, y=-.15),
        8: dict(r=.35, u=1.2, f=1.6, az=-14, el=-32, yaw=-8, lean=-12, y=.14, z=.1, dig=0, nod=-4),
        9: dict(dig=1.7),
        12: dict(r=.4, u=.4, f=1.5, az=-20, el=-54, yaw=-20, lean=24, y=-1.05, z=-.35, dig=1.7, nod=8),
        26: dict(r=.55, u=-.35, f=1.35, az=-12, el=-36, yaw=-8, lean=16, y=-1.4, z=.05, dig=.5, nod=4),
        28: dict(r=.55, u=-.1, f=1.5, az=-16, el=-20, yaw=-4, lean=10, y=-1.0, dig=0),
        30: dict(r=.5, u=.45, f=1.6, az=-20, el=12, yaw=-2, lean=0, y=-.35, z=-.3, nod=-4),
        32: dict(r=.85, u=1.3, f=1.35, az=-14, el=54, yaw=-8, lean=-10, y=.0, z=-.3, nod=-12),
        35: dict(r=1.1, u=1.85, f=.85, az=-16, el=97, yaw=-16, lean=-17, side=-4, y=.14, z=-.25, nod=-16),
        48: dict(r=1.1, u=1.9, f=.75, az=-16, el=104, yaw=-18, lean=-18, side=-4, y=.1, z=-.22, nod=-14),
        58: dict(r=.55, u=1.0, f=1.3, az=-16, el=64, yaw=-4, lean=-2, side=0, y=-.1, z=0, nod=0),
    }
    for i, f in enumerate((15, 18, 21, 24)):
        rows[f] = dict(r=.3, u=.38 - .05 * i, f=1.35 - .03 * i, az=-20 + 4 * (i % 2), el=-54 + 2 * i, yaw=(-12, -24, -10, -16)[i], lean=20 - 5 * i,
                       y=-1.05 - .08 * i, z=-.3 + .1 * i, dig=1.6 - .15 * i)
    return Form("c", 78, rows, [(0, 1), (32, 0), (57, 1)], [(0, K.FRONT), (31, ("way", 150, -50)), (50, K.FRONT)],
                steps=[("right", 7, 12, .85, -1.4, -10, .45), ("left", 8, 13, -.8, 1.25, 30, .1), ("left", 27, 32, -.5, .5, 10, .1), ("right", 28, 33, .55, -.55, -6, .1),
                       *both(56, 64, 60, 69)],
                hits=(30,), marks=dict(windup=7, stab=12, trail_on=27, trail_off=36, recover=48), lifts=[(0, 7)], heaves=[(36, 54, .04)])


def x():
    """Thousand Shadows. The blade goes home and the night lifts him, turning, his hand beside the hilt; folded, then the
    draw that opens him from hand to toe and the needles fall. Kesa out of the dark on one side, kiri-age on the other that
    carries him to the sky, jodan against the moon, and one somersault with the blade for a wheel into the ground. Chiburi, noto, click."""
    return Form("x", 196, {
        4: dict(r=.2, u=.25, f=1.45, az=60, el=28, yaw=16, lean=8, y=-.55),
        8: dict(r=-.25, u=.05, f=1.45, az=118, el=6, yaw=26, lean=14, y=-.9, out=1.1, nod=6),
        12: dict(r=-.35, u=-.2, f=1.25, az=150, el=-14, yaw=32, lean=22, y=-1.15, out=0, nod=12),
        18: dict(yaw=40, lean=20, y=-1.0, nod=14, rk=0, lk=0),
        26: dict(yaw=90, lean=6, y=.1, nod=12, rk=.8, kra=0, kre=-30, krl=1.6, lk=.9, kla=170, kle=-72, kll=2.1),
        36: dict(yaw=200, lean=2, y=1.3, nod=10, rk=1, lk=1),
        46: dict(yaw=320, lean=0, y=2.2, nod=8, kre=-34),
        54: dict(yaw=390, lean=4, y=2.7, nod=4, kre=-20),
        61: dict(r=-.35, u=-.2, f=1.25, az=150, el=-14, yaw=416, lean=40, y=2.45, nod=14, out=0, kre=6, krl=1.4, kla=0, kle=-14, kll=1.45),
        65: dict(yaw=424, lean=46, y=2.4, nod=16, out=0),
        67: dict(r=.1, u=.15, f=1.7, az=112, el=6, yaw=404, lean=34, y=2.5, out=1.3, nod=4),
        70: dict(r=1.7, u=.75, f=1.55, az=14, el=26, yaw=342, lean=0, y=2.75, nod=-6, kra=-10, kre=-58, krl=2.2, kla=176, kle=-50, kll=2.2),
        73: dict(r=2.7, u=1.25, f=.65, az=-44, el=42, yaw=316, lean=-18, side=-10, y=2.95, kre=-40, kle=-30, nod=-12),
        81: dict(r=2.75, u=1.3, f=.55, az=-48, el=45, yaw=312, lean=-20, side=-11, y=2.85, x=0, rk=1, lk=1, nod=-12),
        # out of the dark on his left: kesa
        85: dict(r=1.05, u=1.1, f=.85, az=-120, el=58, yaw=318, lean=-4, side=-4, x=-1.3, y=-.25, z=.3, rk=0, lk=0, nod=0),
        88: dict(r=1.3, u=1.0, f=.9, az=-112, el=48, yaw=322, lean=0, x=-1.3, y=-.4),
        91: dict(r=.35, u=.15, f=1.5, az=-18, el=6, yaw=342, lean=16, side=2, x=-1.3, y=-1.05, z=-.4, nod=4),
        96: dict(r=.9, u=-.35, f=1.75, az=22, el=-16, yaw=434, lean=24, side=7, x=-1.3, y=-1.4, z=-.55, nod=6),
        # and on his right: low, and up
        101: dict(r=.3, u=-.45, f=1.35, az=72, el=-20, yaw=420, lean=28, side=6, x=1.3, y=-1.5, z=-.1, nod=6),
        103: dict(r=.3, u=-.4, f=1.4, az=62, el=-16, yaw=406, lean=24, x=1.3, y=-1.4),
        106: dict(r=.45, u=.3, f=1.55, az=-22, el=10, yaw=358, lean=2, side=0, x=1.3, y=-.5, z=-.4, nod=-4, rk=0, lk=0),
        110: dict(r=1.5, u=1.5, f=1.15, az=-28, el=62, yaw=330, lean=-14, side=-6, x=1.1, y=1.0, nod=-14, rk=1, kra=0, kre=-22, krl=1.5, lk=1, kla=178, kle=-64, kll=2.2),
        120: dict(r=.8, u=1.6, f=.75, az=-20, el=128, yaw=352, lean=-20, side=0, x=.3, y=4.1, z=0, nod=-12, wf=0, kle=-52),
        127: dict(r=1.15, u=1.65, f=.7, az=-20, el=142, yaw=354, lean=-22, x=0, y=4.4, z=.1, nod=-10, wf=0),
        130: dict(r=1.3, u=1.1, f=1.2, az=-16, el=40, yaw=358, lean=14, y=4.3, wf=70, kre=-8, kla=0, kle=-20, kll=1.5, nod=0),
        133: dict(r=1.9, u=.9, f=1.3, az=-16, el=-110, yaw=362, lean=22, y=3.5, z=0, wf=210, rk=1, lk=1),
        136: dict(r=1.95, u=.95, f=1.35, az=-20, el=-262, yaw=366, lean=18, y=1.1, z=-.3, wf=330, rk=.5, lk=.5),
        138: dict(r=.7, u=.15, f=1.55, az=-40, el=-370, yaw=366, lean=20, y=-1.0, z=-.4, wf=360, rk=0, lk=0, nod=4, dig=1.6),
        141: dict(r=.8, u=-.05, f=1.5, az=-50, el=-384, yaw=366, lean=26, y=-1.5, z=-.35, nod=22, dig=1.6),
        156: dict(r=.8, u=0, f=1.5, az=-50, el=-382, yaw=366, lean=22, y=-1.42, z=-.3, nod=24, dig=1.6),
        162: dict(r=1.3, u=.7, f=1.4, az=-34, el=-326, yaw=356, lean=8, y=-.7, z=-.3, nod=2, dig=0),
        166: dict(r=2.1, u=-.45, f=1.2, az=-54, el=-378, yaw=344, lean=6, y=-.45, z=-.05, nod=2),
        169: dict(r=1.1, u=.2, f=1.55, az=10, el=-354, yaw=358, lean=2, y=-.25, z=0),
        172: dict(r=-.15, u=.05, f=1.4, az=112, el=-362, yaw=374, lean=0, y=-.12, out=1.2, nod=8),
        174: dict(r=-.35, u=-.1, f=1.25, az=145, el=-372, yaw=376, out=.8, nod=12),
        176: dict(r=-.35, u=-.2, f=1.2, az=150, el=-374, yaw=375, lean=2, y=-.16, out=0, nod=18),
        182: dict(r=-.35, u=-.2, f=1.2, az=150, el=-374, yaw=375, lean=0, y=-.12, out=0, nod=12),
        185: dict(r=0, u=0, f=1.5, az=112, el=-362, yaw=380, lean=6, y=-.3, out=1.3, nod=4),
        190: dict(r=.5, u=.05, f=1.45, az=22, el=-342, yaw=370, y=-.35, nod=0),
    }, [(0, 1), (2, 0), (89, 1), (93, 0), (99, 1), (108, 0), (137, 1), (159, 0), (191, 1)],
        [(0, K.FRONT), (1, "saya"), (68, ("way", 120, -30)), (84, K.FRONT), (93, K.REAR), (98, K.FRONT), (108, K.BACK), (119, ("way", -16, 30)), (160, "saya"), (187, K.FRONT)],
        steps=[("right", 5, 11, .75, -1.0, -6, .15), ("left", 6, 12, -.75, .9, 35, .1),
               ("right", 70, 82, -.6, -1.9, 0, 0), ("left", 70, 82, -2.05, 1.5, 40, 0), ("right", 95, 99, 2.0, .9, -20, 0), ("left", 95, 99, .6, -1.5, 0, 0),
               ("right", 112, 136, .85, -1.75, -6, 0), ("left", 112, 136, -.75, 1.3, 20, 0), ("left", 157, 166, -.45, .3, 12, .2), ("right", 158, 168, .45, -.25, -4, .2),
               *both(183, 191, 185, 193)],
        hits=(70, 91, 106, 138), turns=1, marks=dict(lift=16, fold=57, trail_on=67, peak=120, trail_off=142, flick=164, noto=171, recover=160),
        saya=((9, 67), (173, 185)), heaves=[(142, 158, .06)], lifts=[(113, 128)])


# ---------------------------------------------------------------- in the air
def air1():
    """Nightwing, tsubame-gaeshi: straight down with the body folded over the blade, the edge turned over at the bottom, and up
    the same line, thrown open like a wing."""
    return Form("air1", 40, {
        1: dict(dig=8),
        4: dict(r=.5, u=1.2, f=1.05, az=-18, el=104, yaw=-4, lean=-16, y=.15, rk=1, kra=0, kre=-42, krl=1.7, lk=1, kla=180, kle=-50, kll=2.0, nod=-4),
        6: dict(r=.55, u=1.35, f=.95, az=-18, el=122, lean=-20, y=.22),
        8: dict(r=.5, u=.95, f=1.35, az=-18, el=70, lean=0),
        10: dict(r=.5, u=.25, f=1.6, az=-22, el=0, yaw=2, lean=28, y=.2, z=-.2, kra=180, kre=-50, krl=2.1, nod=-6),
        12: dict(r=.45, u=-.35, f=1.4, az=-10, el=-62, yaw=12, lean=52, y=.25, z=-.1, kre=-24, kle=-20, nod=-14),
        14: dict(r=.4, u=-.4, f=1.35, az=36, el=-80, yaw=16, lean=54, y=.28),
        16: dict(r=.45, u=0, f=1.5, az=0, el=-44, yaw=8, lean=30, kra=0, kre=-70, krl=2.0),
        18: dict(r=.55, u=.45, f=1.6, az=-22, el=8, yaw=-4, lean=-2, y=.32, z=-.1, kra=0, kre=-30, krl=1.9, nod=0),
        20: dict(r=1.2, u=1.4, f=1.25, az=-26, el=62, yaw=-16, lean=-22, side=-5, y=.4, kre=-8, kle=-38, nod=-8),
        23: dict(r=1.5, u=1.85, f=.75, az=-28, el=104, yaw=-24, lean=-30, side=-8, y=.42, kre=-2, kle=-46, nod=-10),
        29: dict(r=1.5, u=1.85, f=.75, az=-28, el=112, yaw=-25, dig=8, lean=-29, side=-8, y=.35, rk=1, lk=1),
    }, [(0, 1), (4, 0), (8, 1), (20, 0), (35, 1)], [(0, K.FRONT), (3, ("way", -14, 30)), (18, ("way", 130, -30)), (30, K.FRONT)],
        hits=(10, 18), marks=dict(trail_on=7, trail_off=22, recover=29), lifts=[(0, 5)])


def air2():
    """Guillotine, soete: the blade lies across the sky over his head, the left palm on its back; it hangs, and the whole man
    comes down behind the edge, onto one knee."""
    bar = dict(at=-1.9)
    return Form("air2", 57, {
        0: dict(at=TWO),
        4: dict(r=1.2, u=.9, f=1.6, az=36, el=36, yaw=0, lean=-4, y=.1, at=-1.0, rk=.9, kra=0, kre=-36, krl=1.6, lk=.9, kla=0, kle=-50, kll=1.7),
        9: dict(r=1.3, u=1.65, f=1.1, az=84, el=12, yaw=4, lean=-18, y=.4, z=.1, rk=1, lk=1, kre=-24, kla=180, kle=-50, kll=2.0, nod=-6, **bar),
        15: dict(r=1.3, u=1.75, f=1.0, az=87, el=12, lean=-26, y=.5, z=.15, nod=-4, **bar),
        18: dict(r=1.3, u=1.6, f=1.2, az=88, el=12, lean=-12, y=.4, z=0),
        21: dict(r=1.3, u=.55, f=1.6, az=86, el=12, lean=14, y=-.4, z=-.3, rk=.6, lk=.6, nod=0),
        23: dict(r=1.3, u=-.35, f=1.5, az=82, el=12, yaw=-4, lean=26, y=-1.2, z=-.55, rk=0, lk=0, nod=-4, **bar),
        26: dict(r=1.3, u=-.55, f=1.4, az=80, el=11, lean=32, y=-1.5, z=-.65, nod=-8),
        38: dict(r=1.3, u=-.5, f=1.4, az=80, el=12, lean=29, y=-1.44, z=-.62, nod=-6, **bar),
        45: dict(r=.95, u=.2, f=1.65, az=36, el=18, lean=16, y=-.9, z=-.3, nod=0, at=-.9),
    }, [(0, 1), (3, 0), (7, 1), (39, 0), (50, 1)], [(0, K.FRONT), (2, ("way", -10, 12)), (40, K.FRONT)],
        steps=[("right", 10, 23, .9, -1.7, -6, 0), ("left", 10, 23, -.8, 1.45, 25, 0), *both(42, 52, 46, 55)],
        hits=(23,), early=0, marks=dict(windup=8, trail_on=17, land=23, trail_off=28, recover=38), heaves=[(26, 40, .05)])


SKILLS = {"q": q, "e": e, "r": r, "c": c, "x": x}
AIR = {"air1": air1, "air2": air2}
ALL = {**SKILLS, **AIR}
MADE = {}


def get(name):
    if name not in MADE:
        MADE[name] = (ALL.get(name) or K.ALL[name])()
        MADE[name].frames()
    return MADE[name]


def many(fn, jobs, chunk=4):
    with Pool(12) as pool:
        return pool.map(fn, jobs, chunk)


# ---------------------------------------------------------------- measuring and looking
def check(names):
    for name in names:
        c = get(name)
        fr = c.frames()
        put = [c.sheathed(f) for f in range(len(fr))]
        rw = [p["RW"] for p in fr]
        y, z, at = (np.array([getattr(w, k) for w in rw]) for k in ("y", "z", "p"))
        tip = at - z * TIP
        v = np.gradient(tip, axis=0)
        across = v + z * -(v * z).sum(1)[:, None]
        lead = np.degrees(np.arccos(np.clip((K.norm(across) * y).sum(1), -1, 1)))
        bend = np.degrees(np.arccos(np.clip((z * np.array([p["RA"].y for p in fr])).sum(1), -1, 1)))
        fast = np.linalg.norm(across, axis=1)
        inhand = [(p["RA"].inv() * p["RW"]).quat() for p in fr]
        turn = [0 if put[f] or put[f + 1] else R.quat_angle(a, b) for f, (a, b) in enumerate(zip(inhand, inhand[1:]))]
        line = lambda w: np.array([w.point((0, 0, -k)) for k in np.linspace(.6, TIP, 32)])
        inside = {}
        for part in ("Torso", "Head", "LA", "RL", "LL"):
            half = np.array(B.SIZES[part]) / 2
            deep = [(f, max((half - np.abs(np.array([p[part].inv().point(tuple(q)) for q in line(p["RW"])]))).min(1))) for f, p in enumerate(fr) if not put[f]]
            inside[part] = [(f, round(float(d), 2)) for f, d in deep if d > .06]
        gap = [R.size(R.sub(p["LA"].point((0, B.FIST, 0)), p["RW"].point((0, 0, p["grip_at"])))) for p in fr]
        feet = []
        for f, p in enumerate(fr):
            for side in "RL":
                low = min(q[1] for q in __import__("clip6").corners(p[side + "L"], B.SIZES["RL"]))
                if low < -3.25:
                    feet.append((f, side, round(low, 2)))
        print(f"{name:5} tip lowest {tip[:, 1][np.array(put) < .9].min():.2f}; spine first (over 90, moving) {[(f, int(lead[f])) for f in range(len(fr)) if fast[f] > .8 and lead[f] > 90 and not put[f]]}\n"
              f"      wrist outside 20-105 {[(f, round(bend[f])) for f in range(len(fr)) if not put[f] and not 20 <= bend[f] <= 105]}\n"
              f"      blade in him { {k: v for k, v in inside.items() if v} }\n"
              f"      left off the handle {[(f, round(g, 2)) for f, g in enumerate(gap) if fr[f]['grip'] > .99 and g > .25]} two hands {100 * np.mean([p['grip'] > .9 for p in fr]):.0f}% turn in hand {sum(turn):.0f} most {max(turn):.0f}@{int(np.argmax(turn))} legs under {feet[:5]}")
        for k, f in sorted(c.marks.items(), key=lambda m: m[1]):
            if k.startswith("hit"):
                print(f"      {k} f{f} edge off {[int(lead[g]) for g in range(f - 3, f + 2)]} wrist {bend[f]:.0f} speed {[round(float(np.linalg.norm(v[g])), 1) for g in range(f - 5, min(f + 5, len(fr)))]}")


LIFT = .8


def shot(c, f, view, px, text="", mark=False, fov=50):
    p = c.frames()[f]
    rise = max(0, p["Torso"].p[1] - .8) * LIFT
    s = D.Shot(px, view, look=(0, -.3 + rise, 0), fov=fov)
    s.floor(c.moved(f))
    s.body(p, "katana")
    # the sharp side, so a picture shows which way round he has it
    s.box(p["RW"] * R.move(0, .17, -2.9), (.13, .07, 4.2), (235, 60, 50))
    return s.done(text, mark)


def cell(job):
    name, f, view, px, text, mark = job
    return shot(get(name), f, view, px, text, mark)


def film(names, px=230):
    os.makedirs(OUT, exist_ok=True)
    for name in names:
        c = get(name)
        st = 3 if c.length > 110 else 2
        hits = [v for k, v in c.marks.items() if k.startswith("hit")]
        for view in ("game", "side"):
            jobs = [(name, f, view, px, f"{name} f{f}", any(abs(f - h) < st / 2 + .1 for h in hits)) for f in range(0, c.length + 1, st)]
            D.sheet(many(cell, jobs), 8 if c.length < 100 else 11, os.path.join(OUT, f"{name}_{view}.jpg"))


# (frame of ours, film, second): the same moment of the form
BESIDE = {
    "q": [(6, "HErQRdeOBi0", 11.0), (11, "e4eowxKpNlA", 5.0), (16, "e4eowxKpNlA", 40.0), (20, "e4eowxKpNlA", 41.0), (28, "U9KztTgoKXI", 7.6), (40, "e4eowxKpNlA", 24.5), (48, "e4eowxKpNlA", 29.0)],
    "e": [(8, "e4eowxKpNlA", 13.0), (13, MOCAP, 10.5), (17, MOCAP, 10.75), (24, MOCAP, 7.0), (32, MOCAP, 5.25), (36, MOCAP, 8.0), (46, "e4eowxKpNlA", 15.0)],
    "r": [(10, "wk-ThuWZpaE", 0.0), (14, MOCAP, 10.0), (18, MOCAP, 9.75), (30, MOCAP, 4.75), (46, "wk-ThuWZpaE", 4.2), (54, "wk-ThuWZpaE", 9.2)],
    "c": [(8, "wk-ThuWZpaE", 5.9), (14, MOCAP, 10.5), (26, MOCAP, 7.0), (30, "e4eowxKpNlA", 41.0), (33, MOCAP, 7.5), (40, "e4eowxKpNlA", 42.0), (48, "HErQRdeOBi0", 12.25)],
    "x": [(64, "e4eowxKpNlA", 39.0), (70, "e4eowxKpNlA", 41.0), (78, "U9KztTgoKXI", 7.6), (87, "e4eowxKpNlA", 44.0), (92, MOCAP, 8.0), (96, MOCAP, 5.5), (102, MOCAP, 7.25), (106, MOCAP, 9.5), (122, MOCAP, 7.5), (138, "e4eowxKpNlA", 13.0), (150, MOCAP, 6.75), (176, "e4eowxKpNlA", 29.0)],
    "air1": [(6, MOCAP, 7.5), (10, MOCAP, 8.0), (13, MOCAP, 10.75), (18, MOCAP, 9.5), (24, "e4eowxKpNlA", 46.0)],
    "air2": [(14, MOCAP, 7.75), (20, "wk-ThuWZpaE", 11.0), (23, MOCAP, 10.0), (32, MOCAP, 5.25)]}


def still(ref, px):
    film, t = ref
    path = film if "/" in film else REFS % film
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
                         capture_output=True, check=True).stdout
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    side = im.height
    x = im.width / 2
    if film == MOCAP:
        im = im.crop((int(im.width * .22), int(im.height * .2), int(im.width * .22 + im.height * .8), im.height))
    else:
        im = im.crop((int(max(0, x - side / 2)), 0, int(min(im.width, x + side / 2)), side))
    im = im.resize((px, px), Image.LANCZOS)
    ImageDraw.Draw(im).text((5, 3), ("mocap" if film == MOCAP else film[:5]) + f" {t:.2f} s", fill=(255, 230, 60))
    return im


def beside(names, px=240):
    for name in names:
        rows = BESIDE[name]
        out = []
        for a in range(0, len(rows), 7):
            part = rows[a:a + 7]
            void = [Image.new("RGB", (px, px))] * (7 - len(part))
            out += [still((film, t), px) for _, film, t in part] + void
            for view in ("side", "game"):
                out += [shot(get(name), f, view, px, f"{name} f{f} {view}") for f, _, _ in part] + void
        D.sheet(out, 7, os.path.join(OUT, f"beside_{name}.jpg"))


SAY = {"q": "Q Blackglass Rush", "e": "E Night Petals", "r": "R Smoke Veil", "c": "C Mirror of Night", "x": "X Thousand Shadows", "air1": "air 1 Nightwing",
       "air2": "air 2 Guillotine"}


def one(job):
    i, name, f, folder = job
    im = Image.new("RGB", (1080, 540))
    for k, view in enumerate(("game", "side")):
        im.paste(shot(get(name), f, view, 540, SAY.get(name, name) if k == 0 else "side").convert("RGB"), (540 * k, 0))
    im.save(os.path.join(folder, f"{i:05d}.png"))


def video(_):
    """The guard, every move at full speed with a breath of guard between, then all again at a quarter."""
    import tempfile
    runs = [f for name in ALL for f in [("idle", g) for g in range(24)] + [(name, g) for g in range(get(name).length)]]
    with tempfile.TemporaryDirectory() as folder:
        many(one, [(i, n, f, folder) for i, (n, f) in enumerate(runs)], 20)
        out = os.path.join(OUT, "preview.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "60", "-i", os.path.join(folder, "%05d.png"), "-filter_complex",
                        "[0]split[a][b];[b]setpts=4*PTS[c];[a][c]concat=n=2:v=1,fps=60", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p",
                        "-movflags", "+faststart", out], check=True)
        print(out, len(runs), "frames")


def export(_):
    head = "--!strict\n-- generated by art/combat/r6/races6/katana_skills_new.py export, never edited by hand\n"
    for file, names in (("Clips6UmbralSkills.luau", SKILLS), ("Clips6UmbralAir.luau", AIR)):
        text = head + "return {\n" + "".join(K.block("umbral_" + n, get(n)) + "\n" for n in names) + "}\n"
        assert len(text) < 200000, (file, len(text))
        with open(os.path.join(DATA, file), "w", newline="\n") as out:
            out.write(text)
        print(file, len(text))


def main():
    names = sys.argv[2:] or list(ALL)
    {"check": check, "film": film, "beside": beside, "video": video, "export": export}[sys.argv[1]](names)


if __name__ == "__main__":
    main()
