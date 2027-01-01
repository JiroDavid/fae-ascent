"""Umbral's katana in two hands (owner, 2027-01-01): chudan, kesa, gyaku kesa, yoko, kiri-age and tsuki, shomen and chiburi.

    cd art/combat/r6; P=/mnt/e/tools/fae-py/bin/python3
    $P -B races6/katana_two.py check | film | export

The spec is in docs/combat/KATANA.md. A row says where the right fist is as the torso sees it (right, up, ahead), where
the blade points (azimuth from the chest, + to his left, and elevation over the floor) and the body. The edge is never
written down: it goes first wherever the blade moves, and hangs down where it rests. The arm rolls with the edge, so the
handle hardly turns in the fist. Hits fall on the frames of Data/Kits/umbral.luau.
"""
import os
import re
import sys
from math import radians, degrees

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import rigmath as R
import body6 as B
import draw6 as D
import hold6 as H
import night_katana as OLD
from flow6 import Flow
from clip6 import pack, lua, fist
from rigmath import CF

TIP, TWO, FLOOR = 5.1, 0.75, -2.85
D.WEAPONS["katana"][1] = ((.12, .34, 1.5), (0, -.07, -3.0), OLD.STEEL)
D.WEAPONS["katana"][2] = ((.1, .3, 1.4), (0, -.2, -4.4), OLD.EDGE_WHITE)
SCABBARD = OLD.SCABBARD
SAYA = fist("left", OLD.MOUTH_WAY, (0, -0.3, 0.95), (0, -1, 0), OLD.MOUTH_SLIDE)
BACK = ("way", 150, -38)       # the free arm thrown back, the line against the blade
FRONT = ("way", -12, -8)       # in front of the chest, on its way to the handle
# r u f: the fist. az el: the blade. yaw lean side: the torso. x y z: the hips
NUM = ("r", "u", "f", "az", "el", "yaw", "lean", "side", "x", "y", "z", "nod")
FEET = dict(right_foot=(0.62, -0.75, 0, -4), left_foot=(-0.62, 0.7, 0, 16))
HOME = dict(r=.3, u=-.2, f=1.12, az=-22, el=27, yaw=6, lean=6, side=0, x=0, y=-.32, z=0, nod=0)
STANCE = {"hips": (0, -.32, 0, -6, 6, 0), "head": (0, 0, 0), "right": fist("right", (-.9, -.5, -1), (0, .4, -1)),
          "left": SAYA, **FEET}


def pchip(rows, n):
    """Through every key without ever going past one."""
    x, y = np.array([a for a, _ in rows], float), np.array([b for _, b in rows], float)
    f = np.arange(n + 1.0)
    if len(x) < 2:
        return np.full(n + 1, y[0])
    h, d = np.diff(x), np.diff(y) / np.diff(x)
    m = np.zeros(len(x))
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    i = np.clip(np.searchsorted(x, f, side="right") - 1, 0, len(h) - 1)
    t = np.clip((f - x[i]) / h[i], 0, 1)
    return ((2 * t ** 3 - 3 * t ** 2 + 1) * y[i] + (t ** 3 - 2 * t ** 2 + t) * h[i] * m[i]
            + (-2 * t ** 3 + 3 * t ** 2) * y[i + 1] + (t ** 3 - t ** 2) * h[i] * m[i + 1])


def norm(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def away(az, el):
    a, e = np.radians(az), np.radians(el)
    return np.stack([-np.sin(a) * np.cos(e), np.sin(e), -np.cos(a) * np.cos(e)], -1)


class Cut(Flow):
    def __init__(self, name, length, rows, grip, left=(), after=None, loop=False, hits=(), sheathed=None, home=True):
        """grip: [(frame, 1 or 0)]. left: [(frame, what the free hand does)]. after: (clip, frame) this one goes on from."""
        super().__init__("umbral_" + name, "katana", length, STANCE, loop=loop, feel="light")
        self.cut_rows, self.grips, self.lefts, self.saya = dict(rows), grip, left, sheathed
        if after:
            at = after[0].values(after[1])
            at["az"] += at["yaw"] - ((at["yaw"] + 180) % 360 - 180)
            at["az"], at["yaw"] = (at["az"] + 180) % 360 - 180, (at["yaw"] + 180) % 360 - 180
            self.cut_rows[0] = {**at, **rows.get(0, {})}
        else:
            self.cut_rows[0] = {**HOME, **rows.get(0, {})}
        if home:
            self.cut_rows[length] = {**HOME, **rows.get(length, {})}
        self.num = {k: pchip([(f, r[k]) for f, r in sorted(self.cut_rows.items()) if k in r], length) for k in NUM}
        # the hips run ahead of the hands into every blow
        for h in hits:
            f = np.arange(length + 1.0)
            ahead = 2.5 * np.exp(-((f - h + 2) / 3.5) ** 2)
            for k in ("yaw", "z"):
                turned = np.interp(np.minimum(f + ahead, length), f, self.num[k])
                if k == "yaw":
                    self.num["az"] = self.num["az"] - (turned - self.num[k])
                self.num[k] = turned
        for f in range(length + 1):
            v = self.values(f)
            self.key(f, "linear", hips=(v["x"], v["y"], v["z"], -v["lean"], v["yaw"], v["side"]), head=(v["nod"], 0, 0),
                     gaze=1, ride=0)
        for i, h in enumerate(hits):
            self.mark(f"hit{i + 1}", h)

    def values(self, f):
        return {k: float(v[f]) for k, v in self.num.items()}

    def frames(self):
        if getattr(self, "made", None):
            return self.made
        n = self.length
        out = super().frames()
        grip = np.zeros(n + 1)
        for f in range(n + 1):
            grip[f] = [g for a, g in self.grips if a <= f][-1]
        # over in three frames, never half way for longer
        soft = np.array([np.mean(grip[max(0, f - 1):f + 2]) for f in range(n + 1)])
        torso = [p["Torso"] for p in out]
        T = np.array([np.stack([t.x, t.y, t.z], 1) for t in torso])
        v = self.num
        place = np.array([t.point((v["r"][f], v["u"][f], -v["f"][f])) for f, t in enumerate(torso)])
        blade = away(v["yaw"] + v["az"], v["el"])
        joint = np.array([t.point((1.5, B.SHOULDER, 0)) for t in torso])
        other = np.array([t.point((-1.5, B.SHOULDER, 0)) for t in torso])
        most, least = B.REACH + B.SLIDE[1], B.REACH + B.SLIDE[0]
        self.short = np.zeros(n + 1)
        for _ in range(60):
            # the fist is where both arms reach, and the point stays over the floor
            line = place - joint
            far = np.linalg.norm(line, axis=1, keepdims=True)
            place = joint + line / far * np.clip(far, least, most)
            line = place - blade * TWO - other
            far = np.linalg.norm(line, axis=1, keepdims=True)
            self.short = np.maximum(0, far[:, 0] - most) * (soft > .5)
            place = place - line / far * np.maximum(0, far - most) * soft[:, None] * .6
        line = place - joint
        far = np.linalg.norm(line, axis=1, keepdims=True)
        place = joint + line / far * np.clip(far, least, most)
        low = (FLOOR - place[:, 1]) / TIP
        for f in range(n + 1):
            if blade[f, 1] < low[f]:
                flat = norm(blade[f] * [1, 0, 1])
                blade[f] = flat * np.sqrt(1 - low[f] ** 2) + [0, low[f], 0]
        edge = self.edges(place, blade)
        before = None
        for f, p in enumerate(out):
            z, y = -blade[f], edge[f]
            held = CF(tuple(place[f]), tuple(np.cross(y, z)), tuple(y), tuple(z))
            block, held, _ = B.arm(torso[f], "R", held, before)
            before = torso[f].inv() * block
            p["RA"] = block
            p["RW"] = held
            p["grip"], p["grip_at"] = float(soft[f]), TWO
        if self.saya:
            a, z = self.saya
            for f in range(a, z + 1):
                w = min(1.0, (f - a + 1) / 3, (z - f + 1) / 3)
                home = out[f]["Torso"] * SCABBARD
                held = out[f]["RW"]
                out[f]["RW"] = R.from_quat(R.slerp(held.quat(), home.quat(), w), R.add(R.mul(held.p, 1 - w), R.mul(home.p, w)))
                out[f]["hold"]["RW"] = "N"
        # the free hand, and both of them on the handle
        was = None
        for f, p in enumerate(out):
            t = p["Torso"]
            shoulder = t.point((-1.5, B.SHOULDER, 0))
            goals = []
            keys = self.lefts or ((0, FRONT),)
            i = max(k for k, (a, _) in enumerate(keys) if a <= f)
            a, here = keys[i]
            _, there = keys[max(0, i - 1)]
            for what in (there, here):
                if what == "saya":
                    goals.append(R.mul(SCABBARD.p, 1))
                else:
                    goals.append(R.add((-1.5, B.SHOULDER, 0), R.mul(tuple(away(what[1], what[2])), 1.5)))
            k = min(1, (f - a) / 5)
            k = k * k * (3 - 2 * k)
            goal = R.add(R.mul(goals[0], 1 - k), R.mul(goals[1], k))
            on = t.inv().point(p["RW"].point((0, 0, TWO)))
            goal = R.add(R.mul(goal, 1 - soft[f]), R.mul(on, float(soft[f])))
            block, held, _ = B.arm(t, "L", R.grasp(t.point(goal), t.turn((0, 0, -1)), (0, -1, 0)), was)
            was = t.inv() * block
            p["LA"], p["LW"] = block, held
        self.made = out
        return out

    def edges(self, place, blade):
        """The edge: first where the blade travels across itself, hanging down where it rests. Least work over the clip."""
        n = len(place)
        way = np.array([0, 0, 0]) + place + blade * TIP
        way[:, 2] -= [self.moved(f) for f in range(n)]
        speed = np.gradient(way, axis=0)
        # measured from a direction that is carried along with the blade, so nothing flips where it stands upright
        ref = H.carried(blade)
        down, side = ref[:, :, 0], ref[:, :, 2]
        x, y = (speed * down).sum(1), (speed * side).sum(1)
        w = np.clip(np.hypot(x, y) / .5, 0, 1) ** 2
        goal = np.arctan2(y, x)
        hang = np.arctan2(-side[:, 1], -down[:, 1])
        flat = np.clip(np.hypot(side[:, 1], down[:, 1]), 0, 1)
        c = np.radians(np.arange(-540, 541, 5))
        cost = 12 * w[:, None] * np.sin((c - goal[:, None]) / 2) ** 2 + (.6 * (1 - w) * flat)[:, None] * np.sin((c - hang[:, None]) / 2) ** 2
        best, back, steps = cost[0] * (1 if self.loop else 30), [], range(-5, 6)
        cost[-1] *= 30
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
        a = H.blur(c[roll[::-1]], 1.5)[:, None]
        return norm(down * np.cos(a) + side * np.sin(a))


def step(c, *steps):
    for foot, a, b, to, lift in steps:
        c.step(foot + "_foot", a, b, to, lift)


def marks(c, **m):
    for k, f in m.items():
        c.mark(k, f)
    return c


def idle():
    """Chudan: the point at his throat, breathing."""
    n = 180
    rows = {}
    for f in range(0, n + 1, 6):
        a = 2 * np.pi * f / n
        b, late = np.sin(2 * a), np.sin(2 * a - .8)
        rows[f] = {**HOME, "y": HOME["y"] + .05 * b, "u": HOME["u"] + .03 * late, "el": HOME["el"] + 1.6 * late,
                   "az": HOME["az"] + 1.5 * np.sin(a), "yaw": HOME["yaw"] + 1.5 * np.sin(a - .5), "lean": 6 - b,
                   "x": .04 * np.sin(a)}
    return Cut("idle", n, rows, [(0, 1)], loop=True)


def m1_1():
    """Kesa: over the right shoulder and down across him to the left hip."""
    c = Cut("m1_1", 34, {
        3: dict(r=.75, u=.55, f=1.1, az=-70, el=68, yaw=-16, lean=1, y=-.3),
        6: dict(r=1.0, u=.95, f=.85, az=-142, el=52, yaw=-40, lean=-3, side=-3, y=-.38, z=.1),
        7: dict(r=1.0, u=.95, f=.9, az=-138, el=48, yaw=-38),
        8: dict(r=.8, u=.65, f=1.2, az=-88, el=40, yaw=-24),
        10: dict(r=.25, u=.15, f=1.4, az=-12, el=4, yaw=8, lean=14, side=2, y=-.75, z=-.3, nod=4),
        12: dict(r=.05, u=-.25, f=1.15, az=38, el=-16, yaw=34, lean=19, side=5, y=-.95, z=-.42),
        14: dict(r=0, u=-.3, f=1.05, az=50, el=-20, yaw=42, lean=20, side=6, y=-1.0, z=-.45, nod=6),
        22: dict(r=0, u=-.28, f=1.05, az=52, el=-19, yaw=44, lean=18, y=-.95, z=-.42, nod=5)},
        [(0, 1), (4, 0), (9, 1)], [(0, FRONT)], hits=(10,))
    c.travel(5, 11, 2.2)
    step(c, ("right", 5, 10, (.6, -1.6, 0, 0), .35), ("left", 22, 30, (*FEET["left_foot"][:2], 0, 16), .15),
         ("right", 24, 33, (*FEET["right_foot"][:2], 0, -4), .2))
    return marks(c, trail_on=8, trail_off=15, recover=22)


def m1_2():
    """Gyaku kesa: back up the line it came down, and he stands up into it."""
    c = Cut("m1_2", 38, {
        4: dict(r=-.05, u=-.4, f=.95, az=66, el=-22, yaw=56, lean=23, side=6, y=-1.15, z=-.4, nod=8),
        6: dict(r=0, u=-.4, f=1.0, az=72, el=-24, yaw=54, lean=22, y=-1.18),
        11: dict(r=.4, u=.25, f=1.45, az=14, el=6, yaw=4, lean=6, side=0, y=-.55, z=-.4, nod=0),
        13: dict(r=1.1, u=.95, f=1.1, az=-46, el=34, yaw=-34, lean=-3, side=-4, y=-.25),
        16: dict(r=1.25, u=1.1, f=1.0, az=-66, el=42, yaw=-48, lean=-6, side=-6, y=-.15, z=-.4, nod=-5),
        25: dict(r=1.25, u=1.1, f=1.0, az=-70, el=44, yaw=-51, lean=-7, y=-.18, z=-.38)},
        [(0, 1), (11, 0), (30, 1)], [(0, FRONT), (11, BACK), (26, FRONT)], after=(m1_1(), 17), hits=(11,))
    c.key(0, right_foot=(.6, -1.6, 0, 0), left_foot=(-.62, 1.9, 0, 30))
    c.travel(4, 12, 1.9)
    step(c, ("left", 4, 11, (-.6, -1.2, 0, 6), .35), ("right", 9, 15, (.75, .75, .1, -35), .15),
         ("left", 25, 32, (*FEET["left_foot"][:2], 0, 16), .2), ("right", 29, 37, (*FEET["right_foot"][:2], 0, -4), .25))
    return marks(c, trail_on=9, trail_off=15, recover=25)


def m1_3():
    """Yoko: from the high right the hands fall to his side, and the blade goes level through everything at the belt."""
    c = Cut("m1_3", 50, {
        5: dict(r=1.3, u=.5, f=.85, az=-96, el=30, yaw=-66, lean=4, side=-4, y=-.6, z=-.2, nod=2),
        9: dict(r=1.15, u=-.05, f=.95, az=-86, el=6, yaw=-84, lean=12, side=-3, y=-1.1, z=-.1, nod=5),
        11: dict(r=1.1, u=-.1, f=1.05, az=-82, el=2, yaw=-78, lean=13, y=-1.15),
        13: dict(r=.8, u=-.05, f=1.3, az=-50, el=1, yaw=-40),
        15: dict(r=.25, u=0, f=1.4, az=-16, el=1, yaw=2, lean=13, side=0, y=-1.2, z=-.45),
        18: dict(r=-.05, u=-.05, f=1.1, az=46, el=0, yaw=62, lean=14, side=4, y=-1.22, z=-.5),
        21: dict(r=-.1, u=-.05, f=1.0, az=58, el=-1, yaw=74, lean=15, side=5, y=-1.24),
        32: dict(r=-.1, u=-.05, f=1.0, az=60, el=-3, yaw=77, lean=14, y=-1.18, z=-.48, nod=4)},
        [(0, 0), (13, 1)], [(0, BACK), (4, FRONT)], after=(m1_2(), 19), hits=(15,))
    c.key(0, right_foot=(.75, .75, .1, -35), left_foot=(-.6, -1.2, 0, 6))
    c.travel(7, 16, 2.6)
    step(c, ("right", 5, 15, (.95, -1.5, 0, 12), .45), ("left", 11, 18, (-1.0, 1.35, 0, 62), .15),
         ("left", 33, 42, (*FEET["left_foot"][:2], 0, 16), .2), ("right", 38, 48, (*FEET["right_foot"][:2], 0, -4), .25))
    return marks(c, trail_on=12, trail_off=20, recover=32)


def m1_4():
    """Kiri-age and tsuki: a short cut back up across him, the hilt is drawn to the hip, one still moment, and the point."""
    c = Cut("m1_4", 56, {
        4: dict(r=-.1, u=-.35, f=.95, az=70, el=-16, yaw=70, lean=18, y=-1.25),
        6: dict(r=0, u=-.3, f=1.05, az=70, el=-15, yaw=64, lean=18, y=-1.22),
        10: dict(r=.35, u=.15, f=1.4, az=10, el=8, yaw=14, lean=8, side=0, y=-.8, z=-.3),
        12: dict(r=.7, u=.45, f=1.15, az=-32, el=24, yaw=-14, lean=2, y=-.6),
        17: dict(r=.95, u=-.15, f=.7, az=10, el=4, yaw=-40, lean=8, side=-3, y=-.95, z=.15),
        20: dict(r=.98, u=-.18, f=.62, az=12, el=3, yaw=-43, lean=10, y=-1.02, z=.2),
        23: dict(r=.55, u=.3, f=1.72, az=-34, el=1, yaw=14, lean=20, side=2, y=-1.1, z=-.75, nod=4),
        26: dict(r=.5, u=.3, f=1.76, az=-37, el=1, yaw=17, lean=23, y=-1.16, z=-.85),
        40: dict(r=.5, u=.28, f=1.68, az=-37, el=0, yaw=16, lean=21, y=-1.12, z=-.8, nod=5)},
        [(0, 1)], after=(m1_3(), 24), hits=(10, 23))
    c.key(0, right_foot=(.95, -1.5, 0, 12), left_foot=(-1.0, 1.35, 0, 62))
    c.travel(3, 11, 2.2)
    c.travel(20, 25, 3.2)
    step(c, ("left", 3, 10, (-.75, .9, 0, 40), .2), ("right", 11, 16, (.7, -.3, 0, -10), .2),
         ("right", 19, 23, (.55, -2.0, 0, 0), .3), ("left", 42, 50, (*FEET["left_foot"][:2], 0, 16), .2),
         ("right", 46, 55, (*FEET["right_foot"][:2], 0, -4), .25))
    return marks(c, trail_on=7, trail_off=27, recover=40)


def m1_5():
    """Shomen and chiburi: all the way over his head, a breath, the cut that drops him, and the blade is flicked clean."""
    c = Cut("m1_5", 74, {
        7: dict(r=.55, u=.75, f=1.3, az=-28, el=66, yaw=2, lean=2, y=-.5, z=-.3, nod=-2),
        13: dict(r=.75, u=1.45, f=.8, az=-28, el=128, yaw=-8, lean=-9, y=-.05, z=.15, nod=-8),
        20: dict(r=.75, u=1.5, f=.75, az=-28, el=142, yaw=-10, lean=-11, y=0, z=.2, nod=-8),
        24: dict(r=.5, u=.3, f=1.5, az=-38, el=6, yaw=6, lean=22, y=-1.05, z=-.6, nod=6),
        26: dict(r=.5, u=-.1, f=1.25, az=-40, el=-14, yaw=10, lean=27, y=-1.4, z=-.75, nod=8),
        43: dict(r=.5, u=-.1, f=1.22, az=-40, el=-12, yaw=11, lean=25, y=-1.34, z=-.7, nod=8),
        49: dict(r=.85, u=.55, f=1.2, az=-34, el=42, yaw=4, lean=10, y=-.75, z=-.35, nod=0),
        54: dict(r=1.25, u=-.2, f=.95, az=-72, el=-20, yaw=-8, lean=9, y=-.6, z=-.15, nod=2),
        61: dict(r=1.25, u=-.22, f=.95, az=-74, el=-21, yaw=-9, lean=8, y=-.5, z=-.1, nod=2)},
        [(0, 1), (9, 0), (23, 1), (46, 0), (69, 1)], [(0, FRONT), (47, "saya"), (62, FRONT)],
        after=(m1_4(), 30), hits=(24,))
    c.key(0, right_foot=(.55, -2.0, 0, 0), left_foot=(-.75, 3.6, 0, 40))
    c.travel(18, 25, 1.6)
    step(c, ("left", 3, 11, (-.65, .9, 0, 25), .3), ("right", 18, 24, (.7, -1.75, 0, 0), .6),
         ("left", 43, 51, (*FEET["left_foot"][:2], 0, 16), .2), ("right", 47, 56, (*FEET["right_foot"][:2], 0, -4), .2))
    return marks(c, windup=10, trail_on=20, trail_off=30, flick=52, recover=61)


COMBO = {"m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
CANCELS = (17, 19, 24, 30, 42)
ALL = {"idle": idle, **COMBO}
OUT = os.path.join(HERE, "..", "..", "..", "out", "work", "moves-2027-01-01", "katana")
DATA = os.path.join(HERE, "..", "..", "..", "..", "src", "shared", "Data", "Clips6Umbral.luau")


def check():
    for name, make in ALL.items():
        c = make()
        fr = c.frames()
        rw = [p["RW"] for p in fr]
        y = np.array([w.y for w in rw])
        z = np.array([w.z for w in rw])
        at = np.array([w.p for w in rw])
        tip = at - z * TIP
        low = tip[:, 1].min()
        run = tip.copy()
        run[:, 2] -= [c.moved(f) for f in range(len(fr))]
        v = np.gradient(run, axis=0)
        across = v + z * -(v * z).sum(1)[:, None]
        lead = np.degrees(np.arccos(np.clip((norm(across) * y).sum(1), -1, 1)))
        arm = np.array([p["RA"].y for p in fr])
        bend = np.degrees(np.arccos(np.clip((z * arm).sum(1), -1, 1)))
        inhand = [(p["RA"].inv() * p["RW"]).quat() for p in fr]
        turn = [min(R.quat_angle(a, (R.from_quat(b) * R.ry(0)).quat()) for _ in (0,)) for a, b in zip(inhand, inhand[1:])]
        gap = [R.size(R.sub(p["LA"].point((0, B.FIST, 0)), p["RW"].point((0, 0, TWO)))) for p in fr]
        bad = [(f, round(g, 2)) for f, g in enumerate(gap) if fr[f]["grip"] > .99 and g > .25]
        out = [f for f in range(len(fr)) if fr[f]["hold"]["RW"] != "N" and not 19 <= bend[f] <= 106]
        print(f"{name:5} tip {low:.2f} turn in hand {sum(turn):.0f} most {max(turn):.0f}@{int(np.argmax(turn))} arm to blade outside 20-105: {[(f, round(bend[f])) for f in out]}"
              f"\n      left fist off: {bad}")
        for k, f in c.marks.items():
            if k.startswith("hit"):
                print(f"      {k} f{f} edge off the swing {[int(lead[g]) for g in range(f - 3, f + 2)]} arm to blade {bend[f]:.0f} speed "
                      f"{[round(float(np.linalg.norm(v[g])), 1) for g in range(f - 4, f + 4)]}")


def film(step=2, views=("game", "side"), px=230):
    os.makedirs(OUT, exist_ok=True)
    for name, make in ALL.items():
        c = make()
        fr = c.frames()
        cells = []
        for view in views:
            for f in range(0, min(c.length, 20 if name == "idle" else 999) + 1, 10 if name == "idle" else step):
                s = D.Shot(px, view, fov=54)
                s.floor(c.moved(f))
                s.body(fr[f], "katana")
                cells.append(s.done(f"{name} f{f} {view}", f in [v for k, v in c.marks.items() if k.startswith("hit")]))
        D.sheet(cells, 8, os.path.join(OUT, name + ".jpg"))


def block(name, c):
    raw = pack(c)
    raw.pop("travel", None)
    text = lua(name, raw)
    if c.travels:
        last, flat = min(c.length - 1, max(b for _, b, _ in c.travels) + 2), []
        for f in range(0, int(last) + 2, 2):
            flat += [f, 0, -round(c.moved(f) * 1000)]
        text = text[:-4] + "\n\t\ttravel = { " + ", ".join(map(str, flat)) + " },\n\t},"
    return text


def rolled(text, names):
    """The clips that are not redrawn yet had the sword upside down in the fist: half a turn of the handle while he holds it,
    none where it flies or hangs in the scabbard, and eight frames from one to the other."""
    for name in names:
        m = re.search(r"\n\t%s = \{\n(.*?)\n\t\}," % name, text, re.S)
        b = m.group(1)
        n = int(round(float(re.search(r"length = ([\d.]+)", b).group(1)) * 60)) + 1
        flat = [float(x) for x in re.search(r"\n\t\t\tRW = \{([^{}]*)\}", "\n" + b).group(1).split(",") if x.strip()]
        runs = [(int(f), w) for f, w in re.findall(r'\{ (\d+), "(\w)" \}', re.search(r"RW = (\{ \{.*?\} \})", b).group(1))]
        who = [[w for a, w in runs if a <= f][-1] for f in range(n)]
        free = [f for f in range(n) if who[f] != "R"]
        P, W = H.track(flat, n)
        gap = np.array([min([abs(f - g) for g in free] or [99]) for f in range(n)])
        W = W @ H.rz(np.pi * np.clip(gap / 8, 0, 1))
        new = ", ".join(map(str, H.flat(P, W)))
        b = re.sub(r"(\n\t\t\tRW = )\{[^{}]*\}", lambda g: g.group(1) + "{ " + new + " }", "\n" + b)[1:]
        text = text[:m.start(1)] + b + text[m.end(1):]
    return text


def export():
    """From the clips before the first regrip (be64eb1~1), so it may be run as often as one likes."""
    import subprocess
    root = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))

    def old(file):
        return subprocess.run(["git", "-C", root, "show", f"be64eb1~1:src/shared/Data/{file}"], capture_output=True, text=True,
                              check=True).stdout
    text = rolled(old("Clips6Umbral.luau"), ["umbral_walk"])
    for name, make in ALL.items():
        text, n = re.subn(r"\n\tumbral_%s = \{\n.*?\n\t\}," % name, lambda _: "\n" + block("umbral_" + name, make()), text, flags=re.S)
        assert n == 1, name
    text = re.sub(r"-- generated by [^\n]*", "-- generated by art/combat/r6/races6/katana_two.py export, never edited by hand: clips for the six block", text, count=1)
    done = {"Clips6Umbral.luau": text}
    for file, names in (("Clips6UmbralSkills.luau", "qecx"), ("Clips6UmbralAir.luau", ("air1", "air2"))):
        now = open(os.path.join(os.path.dirname(DATA), file)).read()
        assert now.replace("\r", "") in (old(file), rolled(old(file), ["umbral_" + k for k in names])), file + " was changed by something else"
        done[file] = rolled(old(file), ["umbral_" + k for k in names])
    for file, text in done.items():
        assert len(text) < 200000, (file, len(text))
        with open(os.path.join(os.path.dirname(DATA), file), "w", newline="\n") as f:
            f.write(text)
        print(file, len(text))


if __name__ == "__main__":
    {"check": check, "film": film, "export": export}[sys.argv[1]]()
