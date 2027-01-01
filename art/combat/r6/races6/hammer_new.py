"""Forgekin's war hammer, bigger, with the weight of the head throwing the body (owner, 2027-01-01).

    cd art/combat/r6; P=/mnt/e/tools/fae-py/bin/python3
    $P -B races6/hammer_new.py check | film | preview | export | skills

The spec is in art/out/work/moves-2027-01-01/hammer.md. One left click chain: tow (chain sweep), round again (rising turn),
wheel vault, crater spring, forge star (double somersault). A row says where the head points over the floor (az from where
he faces, + to his left; el up, past 90 is behind, and it keeps counting round a wheel), the body, and the right fist as an
offset seen by the torso. The fist follows the head. The head is keyed, the body is read two frames late.
"""
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import rigmath as R
import body6 as B
import draw6 as D
import clip as C
import katana_two as K
from clip6 import Six, corners, low
from rigmath import CF

OUT = os.path.join(HERE, "..", "..", "..", "out", "work", "moves-2027-01-01", "hammer")
DATA = os.path.join(HERE, "..", "..", "..", "..", "src", "shared", "Data")

# the fae head: from the right fist to its middle, half sizes (thickness, strike axis, along the haft), the butt
AT, HALF, BUTT = 4.9, (0.85, 1.82, 0.68), 1.4
FLOOR = -3.0
IRON, GOLD, DARK = (150, 156, 170), (214, 160, 66), (74, 54, 44)
D.WEAPONS["hammer"] = [((1.7, 3.65, 1.35), (0, -0.15, -AT), IRON), ((1.86, 0.35, 1.5), (0, 1.35, -AT), GOLD),
                       ((1.86, 0.35, 1.5), (0, -1.65, -AT), GOLD), ((0.45, 0.45, 6.6), (0, 0, -1.9), DARK),
                       ((0.62, 0.62, 0.4), (0, 0, BUTT - 0.2), GOLD), ((0.7, 0.7, 0.5), (0, 0, -3.9), GOLD)]

BASE = dict(az=-70.0, el=-14.0, r=0.5, u=-0.75, f=0.85, ext=0.35, yaw=-24.0, lean=8.0, side=0.0, x=0.0, y=-0.55, z=0.0,
            tumble=0.0, ride=0.0, nod=0.0, grip=1.0, gat=1.0, dig=0.0, plant=0.0, hz=4.0, hy=1.0,
            rx=0.6, rz=-0.7, rl=1.6, lx=-0.6, lz=0.4, ll=1.1)
# the guard: feet wide, the head resting on the floor out to his right where the camera sees it
GUARD = dict(BASE, az=-80.0, el=-13.0, yaw=-22.0, y=-0.55, lean=10.0)
RF, LF = (1.15, 0.6, -34.0), (-0.95, -0.8, 8.0)
LATE = ("yaw", "x", "side", "lean", "nod")


def norm(v):
    return v / max(float(np.linalg.norm(v)), 1e-9)


def away(az, el):
    a, e = np.radians(az), np.radians(el)
    return np.array((-np.sin(a) * np.cos(e), np.sin(e), -np.cos(a) * np.cos(e)))


class Heft(Six):
    """rows {frame: fields}. steps: (foot, from, to, (x, z at landing seen from the root, turn), lift). slams: frames that
    are fallen into, faster and faster. travel: (from, to, studs)."""

    def __init__(self, name, length, rows, steps=(), travel=(), hits=(), slams=(), after=None, loop=False, marks=(),
                 home=None, feet=None, holds=()):
        super().__init__("forgekin_" + name, "hammer", length, None, loop=loop)
        self.travels, self.steps, self.slams, self.walkfeet = list(travel), list(steps), set(slams), feet
        self.wheel = name.startswith("air")
        start, self.feet0 = dict(GUARD), (RF, LF)
        if after:
            clip, frame = after
            clip.frames()
            start = dict(clip.seen[frame])
            turn = 360 * round(start["yaw"] / 360)
            start["yaw"] -= turn
            start["az"] -= turn
            start["tumble"] -= 360 * round(start["tumble"] / 360)
            start["el"] -= 360 * round((start["el"] - rows.get(0, {}).get("el", start["el"])) / 360)
            if rows.get("flip"):
                start["az"], start["el"] = start["az"] - 180, 180 - start["el"]
            self.feet0 = tuple((x, z, t) for x, z, t in clip.soles[frame])
        keys = {f: dict(v) for f, v in rows.items() if f != "flip"}
        keys[0] = {**start, **{k: v for k, v in keys.get(0, {}).items() if k not in ("az", "el")}} if after else {**start, **keys.get(0, {})}
        if home is not None:
            keys[length] = {**GUARD, **home}
        self.rows = keys
        self.num = {n: self.track(n, length) for n in BASE}
        for n in LATE:
            f = np.arange(length + 1.0)
            v = np.interp(np.maximum(f - 2, 0), f, self.num[n])
            ramp = np.minimum(1, (length - f) / 6)
            self.num[n] = v * ramp + self.num[n] * (1 - ramp)
        for a, b in holds:
            # a held pose breathes: the body heaves on the haft and the head shifts under it
            f = np.arange(length + 1.0)
            w = np.clip(np.minimum(f - a, b - f) / 8, 0, 1)
            wave = np.sin(2 * np.pi * (f - a) / 30)
            self.num["y"] += -0.13 * w * wave
            self.num["lean"] += 3.5 * w * np.sin(2 * np.pi * (f - a) / 30 - 0.8)
            self.num["el"] += 1.5 * w * np.sin(2 * np.pi * (f - a) / 30 - 1.6)
            self.num["nod"] += 5 * w * wave
        for i, h in enumerate(hits):
            self.mark(f"hit{i + 1}", h)
        for k, f in dict(marks).items():
            self.mark(k, f)

    def track(self, n, length):
        keys = sorted((f, v[n]) for f, v in self.rows.items() if n in v)
        out = K.pchip(keys, length)
        for (a, p), (b, q) in zip(keys, keys[1:]):
            if b in self.slams:
                x = np.linspace(0, 1, b - a + 1)
                out[a:b + 1] = p + (q - p) * x ** 1.9
        return out

    def moved(self, frame):
        def ease(x):
            x = min(1, max(0, x))
            return x * x * (3 - 2 * x)
        return sum(d * ease((frame - a) / max(1, b - a)) for a, b, d in self.travels)

    def ground(self, name, frame):
        """x, z, lift, turn of a foot on the floor, seen from the root at that frame."""
        if self.walkfeet:
            return self.walkfeet(name, frame)
        x, z, turn = self.feet0[0 if name == "right" else 1]
        at = (x, z, turn)
        for foot, a, b, to, lift in sorted(self.steps, key=lambda s: s[1]):
            if foot != name or frame <= a:
                continue
            land = (to[0], to[1] - self.moved(b), to[2])
            if frame >= b:
                at = land
                continue
            k = (frame - a) / (b - a)
            e = k * k * (3 - 2 * k)
            now = [p + (q - p) * e for p, q in zip(at, land)]
            return now[0], now[1] + self.moved(frame), lift * np.sin(np.pi * k), now[2]
        return at[0], at[1] + self.moved(frame), 0.0, at[2]

    def torso(self, f, v):
        t = R.motion((v["x"], v["y"], v["z"], -v["lean"], v["yaw"], v["side"]))
        if v["tumble"]:
            turn = R.ry(np.radians(v["yaw"])) * R.rx(-np.radians(v["tumble"])) * R.ry(-np.radians(v["yaw"]))
            t = (turn * t.rot()).at(t.p)
        if v["plant"] > 0:
            d = away(v["az"], v["el"])
            head = np.array((0.0, FLOOR + v["hy"], -v["hz"] + self.moved(f)))
            mid = np.array(head - d * (AT + 1.45)) - np.array(t.turn((0, 0.5, 0)))
            p = np.array(t.p) * (1 - v["plant"]) + mid * v["plant"]
            t = t.at(tuple(p))
        return t

    def frames(self):
        if getattr(self, "made", None):
            return self.made
        n = self.length
        self.seen = [{k: float(self.num[k][f]) for k in BASE} for f in range(n + 1)]
        torso = [self.torso(f, v) for f, v in enumerate(self.seen)]
        most, least = B.REACH + B.SLIDE[1] - 0.05, B.REACH + B.SLIDE[0] + 0.1
        place, blade = np.zeros((n + 1, 3)), np.zeros((n + 1, 3))
        hold, gat = np.zeros(n + 1), np.zeros(n + 1)
        for f, (v, t) in enumerate(zip(self.seen, torso)):
            d = away(v["az"], v["el"])
            local = np.array(t.back(tuple(d)))
            p = np.array(t.point(tuple(np.array((v["r"], v["u"], -v["f"])) + local * v["ext"])))
            rs, ls = np.array(t.point((1.5, B.SHOULDER, 0))), np.array(t.point((-1.5, B.SHOULDER, 0)))

            def right(p):
                line = p - rs
                far = np.linalg.norm(line)
                return rs + line / max(far, 1e-9) * min(most, max(least, far))
            p = right(p)
            g, want = v["grip"], v["gat"]
            if g > 0:
                # the left hand slides along the haft to where it reaches
                options = np.linspace(0.4, 1.3, 19)
                for _ in range(30):
                    miss = [max(0, np.linalg.norm(p - d * a - ls) - most) + 0.12 * abs(a - want) for a in options]
                    a = options[int(np.argmin(miss))]
                    line = p - d * a - ls
                    far = np.linalg.norm(line)
                    if far <= most:
                        break
                    p = right(p - line / far * (far - most) * 0.5 * g)
                gat[f] = a
                short = max(0, np.linalg.norm(p - d * a - ls) - most)
                hold[f] = g * min(1, max(0, (0.6 - short) / 0.3))
            else:
                gat[f] = want
            place[f], blade[f] = p, d
        soft = np.array([np.mean(hold[max(0, f - 2):f + 3]) for f in range(n + 1)])
        gat = np.array([np.mean(gat[max(0, f - 3):f + 4]) for f in range(n + 1)])

        def sunk(edge):
            """The head may not be lower than the floor, less what a slam digs. Tips the haft up until it is not."""
            done = False
            for f in range(n + 1):
                for _ in range(6):
                    z = -blade[f]
                    y = norm(edge[f] - z * (edge[f] @ z))
                    x = np.cross(y, z)
                    at = place[f] + blade[f] * AT - y * 0.15
                    lowest = at[1] - sum(abs(a[1]) * h for a, h in zip((x, y, z), HALF))
                    under = FLOOR - self.seen[f]["dig"] - lowest
                    if under <= 0.02:
                        break
                    flat = blade[f] * [1, 0, 1]
                    up = min(0.98, blade[f][1] + under / AT)
                    blade[f] = norm(flat) * np.sqrt(1 - up * up) + [0, up, 0]
                    done = True
            return done

        def edges():
            if not self.wheel:
                return K.Cut.edges(self, place, blade)
            side = np.array([t.x for t in torso])
            side[:, 1] = 0
            return np.array([norm(np.cross(norm(s), b)) for s, b in zip(side, blade)])
        edge = edges()
        if sunk(edge):
            edge = edges()
            sunk(edge)

        out, self.soles, self.misses = [], [], []
        before = {}
        for f, (v, t) in enumerate(zip(self.seen, torso)):
            parts = {"Torso": t}
            pose = {"ride": v["ride"], "gaze": max(0, 1 - v["ride"]), "head": (v["nod"], 0, 0)}
            parts["Head"] = B.head(t, pose)
            z = -blade[f]
            y = norm(edge[f] - z * (edge[f] @ z))
            held = CF(tuple(place[f]), tuple(np.cross(y, z)), tuple(y), tuple(z))
            block, held, miss = B.arm(t, "R", held, before.get("R"))
            before["R"] = t.inv() * block
            parts["RA"], parts["RW"] = block, held
            # the free hand goes out against the head
            against = -blade[f] * [1, 0, 1]
            free = np.array(t.point((-1.5, B.SHOULDER, 0))) + norm(norm(against) + np.array(t.turn((-0.8, -0.5, 0)))) * 1.5
            on = np.array(held.point((0, 0, float(gat[f]))))
            goal = free * (1 - soft[f]) + on * soft[f]
            block, lw, lmiss = B.arm(t, "L", R.grasp(tuple(goal), tuple(blade[f]), (0, -1, 0)), before.get("L"))
            before["L"] = t.inv() * block
            parts["LA"], parts["LW"] = block, lw
            soles = []
            ride = min(1, max(0, v["ride"]))
            for name, s, air in (("right", "R", ("rx", "rz", "rl")), ("left", "L", ("lx", "lz", "ll"))):
                gx, gz, lift, turn = self.ground(name, f)
                sole = R.sole((gx, gz, lift, turn, 0), (0, None))
                if ride > 0:
                    high = R.sole((v[air[0]], v[air[1]], v[air[2]], 0, 0), (0, None))
                    sole = R.blend(sole, t * high, ride)
                parts[s + "L"], miss_leg = B.leg(t, s, sole, ride)
                soles.append((gx, gz, turn))
                if ride < 0.3:
                    self.misses.append((f, name, miss_leg))
            self.soles.append(soles)
            parts["hold"] = {"RW": "R", "LW": "L"}
            parts["grip"], parts["grip_at"] = float(soft[f]), float(gat[f])
            out.append(parts)
        self.blade = blade
        self.made = out
        return out


def step(foot, a, b, x, z, turn, lift):
    return (foot, a, b, (x, z, turn), lift)


def home_feet(a, b, c, d):
    return [step("right", a, b, *RF, 0.45), step("left", c, d, *LF, 0.45)]


def recover(az, el=-13.0, **more):
    """The guard, az and el counted up to where the wheel has got to."""
    return dict(GUARD, az=az, el=el, **more)


# ---------------------------------------------------------------- guard and carry
def idle():
    """The head rests on the floor, he breathes on the haft, then hefts it off the floor and lets it drop back."""
    n = 192
    rows = {}
    for f in range(0, n + 1, 6):
        a = 2 * np.pi * f / n
        breath, shift = np.sin(2 * a), np.sin(a)
        rows[f] = dict(GUARD, y=GUARD["y"] + 0.07 * breath, x=0.08 * shift, yaw=-22 + 3 * np.sin(a - 0.5),
                       lean=10 - 2 * breath, nod=-2 * breath)
    for f, up, yaw, y in ((96, 0, 0, 0), (114, -1, 4, -0.2), (132, 22, -10, 0.1), (146, 20, -8, 0.05), (160, -1, 2, -0.22),
                          (174, 2, 0, 0)):
        rows[f] = dict(GUARD, el=-13 + up, az=-80 - up * 0.3, yaw=-22 + yaw, y=GUARD["y"] + y, u=-0.75 + up * 0.012)
    return Heft("idle", n, rows, loop=True)


def walk():
    """Too heavy to carry high: the head drags on the floor behind his right side and every step hauls it."""
    n = 36
    carry = dict(GUARD, az=222, el=-12, r=1.35, u=-0.85, f=0.35, ext=0.1, yaw=-14, grip=0, lean=16, y=-0.45, dig=0.15)
    rows = {}
    for f in range(0, n + 1, 3):
        a = 2 * np.pi * f / n
        rows[f] = dict(carry, y=-0.45 - 0.13 * np.cos(2 * a), yaw=-14 + 8 * np.sin(a), side=3 * np.sin(a),
                       az=222 + 5 * np.sin(2 * a - 1.4), lean=16 + 3 * np.cos(2 * a - 0.6), x=0.1 * np.sin(a))

    def feet(name, f):
        k = (f / n + (0 if name == "right" else 0.5)) % 1
        x = 0.6 if name == "right" else -0.6
        if k < 0.5:
            return x, -1.1 + 4.4 * k, 0.0, 0.0
        s = (k - 0.5) * 2
        return x, 1.1 - 2.2 * (s * s * (3 - 2 * s)), 0.55 * np.sin(np.pi * s), 0.0
    return Heft("walk", n, rows, loop=True, feet=feet)


# ---------------------------------------------------------------- the chain
def m1_1():
    """Tow: the head is hauled back along the floor, then whips across and he leans back against it."""
    rows = {
        0: {},
        12: dict(az=-128, el=-12, yaw=-62, lean=15, y=-1.15, x=0.2, z=0.15, u=-0.85, ext=0.3, gat=1.1, nod=5),
        18: dict(az=-132, el=-10, yaw=-48, lean=12, y=-1.15, x=-0.05, z=-0.2),
        22: dict(az=-88, el=0, yaw=-22, lean=6, y=-1.0, u=-0.5, ext=0.6),
        26: dict(az=-32, el=9, yaw=14, lean=-14, side=8, y=-1.0, z=-0.35, u=-0.3, ext=0.8, gat=0.7, nod=-3),
        32: dict(az=92, el=11, yaw=76, lean=-11, side=9, y=-0.95, x=-0.2, ext=0.75),
        46: dict(az=176, el=17, yaw=136, lean=-2, side=5, y=-0.85, u=-0.15, ext=0.9, nod=0),
        54: dict(az=190, el=-6, yaw=120, lean=9, side=2, y=-1.3, u=-0.5),
        58: dict(az=194, el=-2, yaw=114, lean=2, y=-0.95),
        66: dict(az=206, el=-12, yaw=92, lean=14, y=-1.15, u=-0.7, ext=0.35),
    }
    steps = [step("left", 16, 25, -0.95, -1.7, 40, 0.7), step("right", 18, 32, 1.3, 0.7, -50, 0.5),
             step("right", 66, 78, *RF, 0.5), step("left", 74, 86, *LF, 0.45)]
    return Heft("m1_1", 92, rows, steps, [(15, 30, 3.0)], hits=(26,), home=recover(280, yaw=-22),
                marks=dict(windup=12, trail_on=19, trail_off=36, recover=62, cancel=46))


def m1_2():
    """Round again: the turn goes on with the head scraping, and it comes up so hard that it takes him off the floor."""
    rows = {
        0: {},
        8: dict(az=266, el=-14, yaw=222, lean=17, side=0, y=-1.35, u=-0.7, ext=0.3, nod=7, gat=0.8),
        15: dict(az=316, el=-8, yaw=300, lean=8, y=-1.0),
        22: dict(az=372, el=17, yaw=372, lean=-10, y=0.15, u=0.1, ext=0.8, gat=0.6, ride=0.25, nod=-8),
        30: dict(az=450, el=54, yaw=418, lean=-18, y=1.4, u=0.65, ext=0.75, ride=1, rl=1.5, ll=0.9, rz=-0.9, lz=0.7),
        37: dict(az=505, el=76, yaw=414, lean=-15, y=0.55, ride=0.8, u=0.85, ext=0.6),
        42: dict(az=540, el=68, yaw=398, lean=-12, y=-1.0, ride=0, u=0.75, ext=0.5, nod=2),
        52: dict(az=556, el=44, yaw=384, lean=-4, y=-1.25, u=0.3),
        62: dict(az=580, el=8, yaw=366, lean=12, y=-0.9, u=-0.4),
    }
    steps = [step("right", 0, 13, 0.9, -1.25, -10, 0.8), step("left", 12, 22, -1.25, 0.6, 30, 0.6),
             step("right", 22, 40, 1.0, -1.5, -15, 1.0), step("left", 28, 42, -1.1, 1.0, 35, 1.2),
             step("right", 60, 72, *RF, 0.5), step("left", 68, 80, *LF, 0.45)]
    return Heft("m1_2", 88, rows, steps, [(12, 38, 2.6)], hits=(22,), after=(m1_1(), 46), home=recover(640, -13, yaw=338),
                marks=dict(scrape=8, step=14, trail_on=13, trail_off=34, recover=60, cancel=42))


def m1_3():
    """Wheel vault: the head drops ahead of him and bites, he goes over the top of it, tears it out behind and it comes
    round once more into the floor."""
    rows = {
        "flip": True,
        0: {"el": 108},
        8: dict(az=360, el=-8, yaw=360, lean=28, y=-1.15, u=-0.6, ext=0.8, gat=0.6, nod=8, tumble=0, ride=0, dig=0.25),
        14: dict(el=-34, lean=20, tumble=24, y=-0.5, plant=0.85, hz=4.0, hy=0.75, ride=0.35, ext=1.0, u=0.1, f=0.8, r=0.35),
        20: dict(el=-64, lean=12, tumble=84, plant=1, hz=4.0, hy=0.75, ride=1, rl=1.5, ll=0.5, rz=-1.1, lz=1.0, u=0.5, f=0.6),
        25: dict(el=-98, lean=6, tumble=158, plant=1, hz=4.0, hy=0.85, dig=0, rl=0.7, ll=0.8, rz=-1.0, lz=1.1, u=0.8, f=0.45),
        30: dict(el=-140, tumble=238, plant=0.75, hz=4.2, hy=1.4, y=3.6, rl=1.7, ll=1.4, rz=-0.6, lz=0.3),
        36: dict(el=-205, lean=-8, tumble=316, plant=0, y=3.3, u=0.85, f=0.4, ext=0.8, rl=1.0, ll=0.7, rz=0.4, lz=0.9, nod=-6),
        40: dict(el=-248, lean=-16, tumble=345, y=2.5, z=0, gat=0.6, u=0.75, f=0.6, rl=0.6, ll=0.5, ride=1),
        46: dict(el=-388, az=328, yaw=344, lean=24, tumble=360, y=-1.15, z=-0.4, u=0.85, f=1.2, ext=0.7, ride=0, dig=1.6, r=0.2, nod=10),
        50: dict(el=-373, az=328, lean=10, y=-0.8, u=0.95, dig=0.5, r=0.2),
        56: dict(el=-389, az=328, lean=26, y=-1.25, u=0.75, dig=1.6, nod=11, r=0.2, f=1.2),
        62: dict(el=-387, az=328, lean=24, y=-1.15, dig=1.5, r=0.2, u=0.8, f=1.2),
        80: dict(el=-383, az=328, lean=20, y=-1.0, dig=1.0, yaw=352, u=0.5),
        92: dict(el=-369, az=316, lean=10, y=-0.8, dig=0, yaw=342, u=-0.65, ext=0.35),
    }
    steps = [step("right", 0, 10, 0.9, -0.7, -10, 0.3), step("left", 2, 12, -0.9, 0.7, 20, 0.3),
             step("right", 32, 45, 1.25, 0.9, -30, 0), step("left", 30, 44, -0.95, -1.9, 10, 0),
             step("right", 84, 98, *RF, 0.5), step("left", 94, 108, *LF, 0.45)]
    return Heft("m1_3", 112, rows, steps, [(12, 42, 6.5)], hits=(46,), slams=(46,), after=(m1_2(), 42), holds=[(54, 84)],
                home=recover(280, -373, yaw=338, tumble=360),
                marks=dict(windup=8, step=14, trail_on=10, trail_off=50, recover=82, cancel=62))


def m1_4():
    """Crater spring: torn out backwards, loaded at the right hip, scooped up, and the rising head carries him off."""
    rows = {
        0: {"el": -14},
        8: dict(r=0.25, az=-108, el=-9, yaw=-50, lean=27, y=-1.75, x=0.3, z=0.3, u=-0.7, ext=0.35, gat=0.5, dig=0.15, nod=6, tumble=0),
        13: dict(az=-55, el=-19, yaw=-28, lean=18, y=-1.5, dig=0.35),
        18: dict(az=-2, el=12, yaw=12, lean=-6, y=-0.4, x=0, z=-0.3, u=-0.15, ext=0.9, gat=0.6, dig=0, ride=0),
        23: dict(az=0, el=58, yaw=28, lean=-20, y=1.0, ride=0.5, u=0.5, ext=0.8),
        28: dict(az=-20, el=98, yaw=42, lean=-27, y=2.7, ride=1, u=0.95, ext=0.7, rl=0.5, ll=0.2, rz=0.5, lz=1.0, nod=-10),
        37: dict(az=105, el=34, yaw=80, lean=-16, side=-16, y=3.6, u=0.85, rl=1.7, ll=1.4, rz=-0.6, lz=0.5),
        46: dict(az=232, el=30, yaw=160, lean=-2, side=12, y=3.5, u=0.25, ext=0.55, nod=0),
        56: dict(az=268, el=12, yaw=240, side=0, lean=10, y=1.7, ride=0.9, u=-0.2),
        66: dict(az=272, el=-9, yaw=300, lean=26, y=-1.5, ride=0, u=-0.75, ext=0.35, nod=8, x=0, z=0),
        74: dict(az=278, el=-11, yaw=326, lean=12, y=-0.9),
    }
    steps = [step("left", 0, 8, -0.9, -1.3, 10, 0.25), step("right", 2, 10, 1.15, 1.1, -40, 0.25),
             step("right", 20, 64, *RF, 0.0), step("left", 20, 64, *LF, 0.0)]
    return Heft("m1_4", 96, rows, steps, [(12, 30, 1.6)], hits=(18,), after=(m1_3(), 62), holds=[(74, 94)], home=recover(280, yaw=338),
                marks=dict(scrape=10, step=12, trail_on=11, trail_off=34, recover=72, cancel=46))


def m1_5():
    """Forge star: out of the float, two somersaults with the head as the rim, dead stop stretched out, and all of it
    comes down in one line."""
    rows = {
        "flip": True,
        0: {"el": 150},
        8: dict(az=360, el=72, yaw=360, lean=12, tumble=14, y=3.8, u=0.5, ext=0.7, ride=1, gat=0.6, rl=1.8, ll=1.6, rz=-0.9,
                lz=-0.4, x=0, z=0, nod=4),
        18: dict(el=-105, tumble=182, y=4.3, u=0.95, ext=0.8, lean=8),
        28: dict(el=-455, tumble=540, y=4.5, rl=1.6, ll=1.4),
        35: dict(ride=1, el=-585, lean=-20, tumble=690, y=4.9, u=1.0, f=0.4, rl=0.2, ll=0.4, rz=1.1, lz=0.7, nod=-10),
        38: dict(el=-596, ride=1, lean=-24, tumble=698, y=5.0, rl=0.15, ll=0.35),
        44: dict(el=-749, az=330, yaw=346, lean=26, tumble=720, y=-1.2, z=-0.5, u=0.85, f=1.2, ext=0.7, ride=0, dig=1.7, r=0.2, nod=12, gat=0.6),
        47: dict(el=-722, az=330, lean=20, y=-0.75, u=0, dig=0.2, ride=0.35, rl=0.5, ll=0.5, rz=-0.6, lz=0.8),
        53: dict(el=-724, az=330, lean=14, y=-0.9, ride=0.1, u=0.2, r=0.2),
        60: dict(el=-749, az=330, lean=28, y=-1.3, u=0.75, ride=0, dig=1.7, r=0.2, nod=13, f=1.2),
        72: dict(el=-747, az=330, lean=24, y=-1.2, nod=8, r=0.2, u=0.8, f=1.2, dig=1.6),
        82: dict(el=-746, az=330, lean=26, y=-1.25, dig=1.5, nod=10, r=0.2, u=0.75, f=1.2),
        100: dict(el=-690, az=335, lean=6, y=-0.75, yaw=352, u=0.0, ext=0.45, dig=0, nod=0, z=0),
        109: dict(el=-712, az=305, lean=8, y=-0.75, yaw=342, u=-0.4),
    }
    steps = [step("right", 28, 43, 1.35, 0.9, -30, 0), step("left", 28, 43, -1.0, -1.7, 10, 0),
             step("right", 96, 108, *RF, 0.5), step("left", 106, 118, *LF, 0.45)]
    return Heft("m1_5", 128, rows, steps, [(4, 44, 3.6)], hits=(44,), slams=(44,), after=(m1_4(), 46), holds=[(60, 98)],
                home=recover(280, -733, yaw=338, tumble=720),
                marks=dict(rack=2, ignite=10, windup=12, trail_on=12, trail_off=50, recover=100, cancel=84))


# ---------------------------------------------------------------- the air
FLOAT = dict(ride=1, y=0.2, lean=0, u=0.3, ext=0.7, f=0.8, r=0.35, gat=0.6, yaw=0.0, az=-30.0, rl=1.7, ll=1.3, rz=-0.7, lz=0.3, dig=3.5)


def air1():
    """Pendulum: the head goes down behind him, swings under, and carries him over backwards."""
    rows = {
        0: {},
        8: dict(FLOAT, el=128, lean=-20, y=0.5, rl=1.9, ll=1.6, nod=-6),
        16: dict(el=192, lean=-6, y=1.2, u=-0.1, ext=0.9),
        24: dict(el=328, lean=30, y=1.4, z=-0.7, u=-0.35, ext=0.95, rl=0.6, ll=0.4, rz=0.7, lz=1.2, nod=6),
        31: dict(el=400, lean=-4, tumble=-60, y=1.3, u=0.4, ext=0.8),
        39: dict(el=550, lean=-18, tumble=-230, y=1.8, u=0.85, rl=1.8, ll=1.5, rz=-0.8, lz=-0.2),
        47: dict(el=690, lean=-6, tumble=-345, y=1.2, nod=0),
        56: dict(el=790, lean=4, tumble=-360, y=0.4, u=0.8, ext=0.6, rl=1.2, ll=0.8, rz=-0.3, lz=0.5),
        66: dict(el=810, az=-20, y=0.3),
    }
    return Heft("air1", 66, rows, hits=(24,), marks=dict(windup=8, spin=11, trail_on=13, trail_off=42, recover=54, cancel=46))


def air2():
    """Falling star: the hammer lifts him, two somersaults, dead still at the top, and down behind it."""
    start = air1()
    rows = {
        0: {"el": 810},
        12: dict(el=925, az=-30, lean=-22, y=1.5, u=0.2, ext=0.7, rl=1.9, ll=1.5, ride=1, tumble=-360, z=0, gat=0.6),
        20: dict(el=640, lean=6, tumble=-200, y=1.9, u=0.9, ext=0.8, rl=1.8, ll=1.6, rz=-0.9, lz=-0.4),
        28: dict(el=300, tumble=100, y=2.0),
        34: dict(el=145, lean=-20, tumble=330, y=2.4, u=1.0, f=0.4, rl=0.2, ll=0.4, rz=1.1, lz=0.7, nod=-10),
        40: dict(ride=1, el=124, lean=-26, tumble=338, y=2.6, rl=0.15, ll=0.35),
        43: dict(dig=3.5),
        48: dict(el=-29, az=-30, yaw=-14, lean=26, tumble=360, y=-1.2, z=-0.5, u=0.85, f=1.2, ext=0.7, ride=0, dig=1.7, nod=12, r=0.2),
        52: dict(el=-4, lean=24, y=-0.85, u=0.15, dig=0.3, r=0.2),
        58: dict(el=-28, lean=28, y=-1.3, u=0.75, gat=0.45, dig=1.7, f=1.2),
        70: dict(el=-27, lean=26, y=-1.25, u=0.75, f=1.2, dig=1.6),
        84: dict(el=-26, lean=26, y=-1.25, nod=10, u=0.6, f=1.2, dig=1.4),
        94: dict(el=36, az=-30, lean=8, y=-0.8, yaw=-14, u=0.0, ext=0.45, dig=0),
    }
    steps = [step("right", 0, 30, 1.35, 0.8, -30, 0), step("left", 0, 30, -1.05, -1.6, 10, 0),
             step("right", 86, 98, *RF, 0.5), step("left", 94, 106, *LF, 0.45)]
    return Heft("air2", 108, rows, steps, hits=(48,), slams=(48,), after=(start, 46), holds=[(58, 90)], home=recover(-80, -13, tumble=360, yaw=-22),
                marks=dict(windup=7, spin=12, trail_on=12, trail_off=53, recover=90))


COMBO = {"m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
CANCELS = (46, 42, 62, 46)
AIR = {"air1": air1, "air2": air2}
ALL = {"idle": idle, "walk": walk, **COMBO, **AIR}


# ---------------------------------------------------------------- tools
def box_low(w, dig=0):
    return min(p[1] for p in corners(w * R.move(0, -0.15, -AT), tuple(2 * h for h in HALF)))


def inside(parts):
    """How deep the middle parts of the head are in the torso or the head of the body."""
    worst = 0.0
    w = parts["RW"]
    for x in (-0.85, 0, 0.85):
        for y in (-1.8, -0.9, 0, 0.9, 1.8):
            for z in (-0.68, 0, 0.68):
                p = w.point((x, y - 0.15, z - AT))
                for name in ("Torso", "Head"):
                    box, size = parts[name], B.SIZES[name]
                    q = box.inv().point(p)
                    worst = max(worst, min(s / 2 - abs(a) for s, a in zip(size, q)))
    return worst


def check():
    for name, make in ALL.items():
        c = make()
        fr = c.frames()
        rw = [p["RW"] for p in fr]
        lows = [box_low(w) for w in rw]
        bad_floor = [(f, round(v - FLOOR, 2)) for f, v in enumerate(lows) if v < FLOOR - c.seen[f]["dig"] - 0.1]
        body = min(low(p) for p in fr)
        bend = [np.degrees(np.arccos(np.clip(np.dot(np.array(p["RW"].z), np.array(p["RA"].y)), -1, 1))) for p in fr]
        turn = [R.quat_angle((a["RA"].inv() * a["RW"]).quat(), (b["RA"].inv() * b["RW"]).quat()) for a, b in zip(fr, fr[1:])]
        gap = [R.size(R.sub(p["LA"].point((0, B.FIST, 0)), p["RW"].point((0, 0, p["grip_at"])))) for p in fr]
        bad = [f for f, g in enumerate(gap) if fr[f]["grip"] > 0.95 and g > 0.25]
        deep = [inside(p) for p in fr]
        legs = max((m for *_, m in c.misses), default=0)
        print(f"{name:5} head low {min(lows) - FLOOR:+.2f} (dig over allowance {bad_floor[:6]}) body low {body - FLOOR:+.2f} "
              f"turn in hand max {max(turn):.0f}@{int(np.argmax(turn))} wrist {min(bend):.0f}..{max(bend):.0f} "
              f"outside 20-105 {sum(1 for b in bend if not 19 <= b <= 106)}f, left free {sum(1 for p in fr if p['grip'] < 0.5)}f "
              f"off {bad[:6]}, head in body {max(deep):.2f}@{int(np.argmax(deep))} legs miss {legs:.2f}")
        for k, f in c.marks.items():
            if k.startswith("hit"):
                at = np.array([p["RW"].point((0, 0, -AT)) for p in fr])
                run = at.copy()
                run[:, 2] -= [c.moved(i) for i in range(len(fr))]
                speed = np.linalg.norm(np.gradient(run, axis=0), axis=1)
                print(f"      hit f{f} head h {at[f][1] - FLOOR:.2f} arm to haft {bend[f]:.0f} speed "
                      f"{[round(float(speed[i]), 1) for i in range(max(0, f - 5), min(len(fr), f + 3))]} hips y {c.seen[f]['y']:.2f}")


def shot(c, f, view, px, shift=None, fov=72, label="", look=(0, 1.1, 0)):
    s = D.Shot(px, view, look=look, fov=fov)
    s.floor(c.moved(f) if shift is None else shift)
    s.body(c.frames()[f], "hammer")
    return s.done(label, f in [v for k, v in c.marks.items() if k.startswith("hit")])


def film(names=None, every=3, views=("game", "side")):
    os.makedirs(OUT, exist_ok=True)
    for name, make in ALL.items():
        if names and name not in names:
            continue
        c = make()
        cells = []
        step_ = 16 if name == "idle" else every
        for view in views:
            frames = list(range(0, c.length + 1, step_))
            cells += [shot(c, f, view, 200, label=f"{name} f{f} {view}") for f in frames]
            while len(cells) % 8:
                cells.append(cells[-1].copy())
        D.sheet(cells, 8, os.path.join(OUT, name + ".jpg"))


def preview():
    os.makedirs(OUT, exist_ok=True)
    px = 360
    path = os.path.join(OUT, "preview.mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{px * 2}x{px}", "-r",
                           "60", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22", path], stdin=subprocess.PIPE)
    shots, gone = [], 0.0
    names = list(COMBO)
    for i, name in enumerate(names):
        c = COMBO[name]()
        end = CANCELS[i] if i < len(CANCELS) else c.length
        for f in range(0, end):
            cells = [shot(c, f, view, px, shift=gone + c.moved(f), label=f"{name} f{f} {view}") for view in ("game", "side")]
            shots.append(np.concatenate([np.array(x.convert("RGB")) for x in cells], axis=1).tobytes())
        gone += c.moved(end)
    for slow in (1, 4):
        for s in shots:
            for _ in range(slow):
                ff.stdin.write(s)
    ff.stdin.close()
    ff.wait()
    print(path, len(shots), "frames at full, then a quarter")


def write(file, names):
    head = ["--!strict",
            "-- generated by art/combat/r6/races6/hammer_new.py export, never edited by hand: clips for the six block",
            "-- body (client/Body6.luau). a track is flat { frame, x, y, z (studs x 1000), qx, qy, qz, qw (x 10000), ... }",
            "return {"]
    blocks = []
    for name in names:
        c = ALL[name]()
        c.marks.pop("cancel", None)
        blocks.append(K.block(c.name, c))
    text = "\n".join(head + blocks + ["} :: { [string]: any }", ""])
    assert len(text) < 200000, (file, len(text))
    with open(os.path.join(DATA, file), "w", newline="\n") as f:
        f.write(text)
    print(file, len(text))


def export():
    write("Clips6Forgekin.luau", ["idle", "walk", *COMBO])
    write("Clips6ForgekinAir.luau", list(AIR))


def skills():
    """Measures the ability clips as they are in the game with the bigger head. Changes nothing."""
    import re
    import hold6 as H
    for file in ("Clips6ForgekinSkills.luau", "Clips6ForgekinFinish.luau"):
        text = open(os.path.join(DATA, file)).read()
        for name, body in re.findall(r"\n\t(\w+) = \{\n(.*?)\n\t\},", text, re.S):
            n = int(round(float(re.search(r"length = ([\d.]+)", body).group(1)) * 60)) + 1
            tracks = {}
            for t in ("Torso", "RA", "RW", "Head"):
                m = re.search(r"\n\t\t\t%s = \{([^{}]*)\}" % t, "\n" + body)
                if m:
                    tracks[t] = H.track([float(x) for x in m.group(1).split(",") if x.strip()], n)
            if "RW" not in tracks:
                continue
            runs = [(int(f), w) for f, w in re.findall(r'\{ (\d+), "(\w)" \}', re.search(r"RW = (\{ \{.*?\} \})", body).group(1))]

            def cf(t, f):
                P, M = tracks[t]
                return CF(tuple(P[f]), tuple(M[f][:, 0]), tuple(M[f][:, 1]), tuple(M[f][:, 2]))
            lows, deep = [], []
            for f in range(n):
                who = [w for a, w in runs if a <= f][-1]
                if who == "R":
                    torso = cf("Torso", f)
                    w = torso * cf("RA", f) * cf("RW", f)
                elif who == "N":
                    torso, w = cf("Torso", f), cf("RW", f)
                else:
                    continue
                parts = {"Torso": torso, "Head": torso * cf("Head", f), "RW": w}
                lows.append((box_low(w) - FLOOR, f))
                deep.append((inside(parts), f))
            under = [f for v, f in lows if v < -0.3]
            worst = min(lows)
            print(f"{name:28} head {worst[0]:+.2f}@{worst[1]} frames under -0.3: {len(under):3d} in body {max(deep)[0]:.2f}@{max(deep)[1]}")


if __name__ == "__main__":
    what, rest = sys.argv[1], sys.argv[2:]
    if what == "film":
        film(rest or None)
    else:
        {"check": check, "preview": preview, "export": export, "skills": skills}[what]()
