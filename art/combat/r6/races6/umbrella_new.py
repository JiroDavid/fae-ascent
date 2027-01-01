"""Undra's umbrella after the Vernal Umbrella of Where Winds Meet (owner, 2027-01-01).

    cd art/combat/r6; P=/mnt/e/tools/fae-py/bin/python3
    $P -B races6/umbrella_new.py check | film [clips] | beside [clips] | video | export

Reference: docs/combat/motion/umbrella.md and the film, 4:47-5:33. A row of a clip says
    to=(az, el)        where the ferrule points, in the world: az + to her left, 0 at the foe; past el 90 it is over the top
    ra, la=(az, el, far)  where the arms point, from the way her chest faces (level with the floor, however she leans)
    yaw lean side x y z   the body, turning about the hips. nod: + looks up. gz: how much the head keeps to the foe
Directions go round on great circles at a speed without corners, so nothing is ever turned "through" itself. A clip that
goes on from another takes over its speed as well. The canopy turns about its own shaft a whole number of times and that
is the only turn inside the hand.
"""
import os
import re
import sys
import subprocess
from math import radians, sin, cos, pi

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import rigmath as R
import body6 as B
import draw6 as D
import hold6 as H
import night_umbrella as OLD
from katana_two import pchip, norm, away, step, marks
from flow6 import Flow
from clip6 import pack, lua, fist
from rigmath import CF

# hand at 0, ferrule at -Z
TIP, BUTT, RIM_Z, APEX_Z, RADIUS, SPINDLE = 5.6, 2.0, 3.6, 4.9, 3.4, 0.65
TWO, FLOOR = 0.9, -2.95
BEND = (20, 105)
OUT = os.path.join(HERE, "..", "..", "..", "out", "work", "moves-2027-01-01", "umbrella")
DATA = os.path.join(HERE, "..", "..", "..", "..", "src", "shared", "Data")
FILM = "/mnt/e/Roblox Games/anime-refs/2026-12-31/2bNTWL6jE6U.mp4"

NUM = ("yaw", "lean", "side", "x", "y", "z", "nod", "gz", "tr", "wb")
WAYS = ("to", "ra", "la")
FEET = dict(right_foot=(0.5, -0.3, 0, -18), left_foot=(-0.5, 0.35, 0, 22))
# the rest of the film: upright, one hip out, the shaft over the right shoulder and the canopy behind it
HOME = dict(yaw=-24, lean=-2, side=-2, x=.04, y=-.06, z=0, nod=0, gz=1, tr=0, wb=126,
            to=(-128, 64), ra=(4, -24, 1.4), la=(34, -66, 1.45))
STANCE = {"hips": (0, -.06, 0, 2, -24, -2), "head": (0, 0, 0), "right": fist("right", (-.2, -.4, -1), (0, 1, .3)),
          "left": fist("left", (-.6, -1, -.2), (0, 0, -1)), **FEET}


def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def way(az, el, *_):
    return away(np.array(float(az)), np.array(float(el)))


def rounds(keys, last, loop=False, wide=1.1):
    """Unit vectors on every frame from the first key to `last`: great circles from key to key. The speed runs on through a
    key and drops only where the way turns back or a pose is held."""
    f = np.array([k for k, _ in keys], float)
    v = norm(np.array([u for _, u in keys], float))
    n = len(f)
    t = np.arange(f[0], last + 1.0)
    if n < 2:
        return np.repeat(v, len(t), 0)
    h = np.diff(f)
    a = np.arccos(np.clip((v[1:] * v[:-1]).sum(1), -1, 1))
    d = a / h
    m = np.zeros(n)
    for i in range(1, n - 1):
        if min(d[i - 1], d[i]) < 1e-5:
            continue
        come, go = v[i] * (v[i - 1] @ v[i]) - v[i - 1], v[i + 1] - v[i] * (v[i + 1] @ v[i])
        bent = max(0.0, float(norm(come) @ norm(go)))
        p, q = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        m[i] = (p + q) / (p / d[i - 1] + q / d[i]) * bent
    i = np.clip(np.searchsorted(f, t, side="right") - 1, 0, n - 2)
    x = np.clip((t - f[i]) / h[i], 0, 1)
    done = ((x ** 3 - 2 * x ** 2 + x) * h[i] * m[i] + (3 * x ** 2 - 2 * x ** 3) * a[i] + (x ** 3 - x ** 2) * h[i] * m[i + 1])
    share = np.where(a[i] > 1e-6, done / np.maximum(a[i], 1e-6), 0)[:, None]
    ang = a[i][:, None]
    s = np.maximum(np.sin(ang), 1e-6)
    out = np.where(ang > 1e-4, (np.sin((1 - share) * ang) * v[i] + np.sin(share * ang) * v[i + 1]) / s, v[i])
    if not loop:
        out = H.blur(out, wide)
    return norm(out)


def turned(yaw, v):
    """Row by row: turned about the upright."""
    a = np.radians(yaw)
    c, s = np.cos(a), np.sin(a)
    return np.stack([v[:, 0] * c + v[:, 2] * s, v[:, 1], -v[:, 0] * s + v[:, 2] * c], -1)


class U(Flow):
    def __init__(self, name, length, rows, shapes=((0, True),), grip=((0, 0),), after=None, loop=False, home=True, hits=(),
                 canopy=(), fly=None):
        """shapes: (frame, open). canopy: (from, to, whole turns). fly: (release, catch, [(frame, canopy, way)])."""
        super().__init__("undra_" + name, "umbrella", length, STANCE, loop=loop, feel="light")
        self.grips, self.canopy, self.fly = grip, canopy, fly
        rows = {f: dict(r) for f, r in rows.items()}
        before = {}
        if after:
            other, at = after
            round_ = 360 * round(other.num["yaw"][at] / 360)
            for back in (0, 3, 6):
                was = {k: float(other.num[k][at - back]) - (round_ if k == "yaw" else 0) for k in NUM}
                before[-back] = (was, {k: other.dirs[k][at - back] for k in WAYS},
                                 {k: float(other.far[k][at - back]) for k in ("ra", "la")})
        elif not loop or 0 not in rows:
            rows[0] = {**HOME, **rows.get(0, {})}
        if home and not loop:
            turns = 360 * round([r["yaw"] for f, r in sorted(rows.items()) if "yaw" in r and f < length][-1] / 360)
            rows[length] = {**HOME, "yaw": HOME["yaw"] + turns, **rows.get(length, {})}
        pad = -min(before) if before else 0
        self.num, self.dirs, self.far = {}, {}, {}
        for k in NUM:
            # the wrist may only go past 105 in the rest pose
            start = {"wb": BEND[1]}.get(k)
            keys = [(f + pad, b[0][k]) for f, b in sorted(before.items())] + [(f + pad, r[k]) for f, r in sorted(rows.items()) if k in r]
            self.num[k] = pchip(keys, length + pad)[pad:]
        for k in WAYS:
            keys = [(f, b[1][k]) for f, b in sorted(before.items())] + [(f, way(*r[k])) for f, r in sorted(rows.items()) if k in r]
            self.dirs[k] = rounds(keys, length, loop)[pad:]
            if k != "to":
                keys = [(f + pad, b[2][k]) for f, b in sorted(before.items())] + [
                    (f + pad, (*r[k], 1.6)[2]) for f, r in sorted(rows.items()) if k in r]
                self.far[k] = pchip(keys, length + pad)[pad:]
        for f in range(length + 1):
            v = self.values(f)
            self.key(f, "linear", hips=(v["x"], v["y"], v["z"], -v["lean"], v["yaw"], v["side"]), head=(v["nod"], 0, 0),
                     gaze=v["gz"], ride=0)
        if after:
            after[0].frames()
            was = after[0].sample(after[1])
            self.key(0, right_foot=was["right_foot"], left_foot=was["left_foot"])
        for f, state in shapes:
            (self.open if state else self.shut)(f)
        for i, h in enumerate(hits):
            self.mark(f"hit{i + 1}", h)

    def values(self, f):
        return {k: float(v[f]) for k, v in self.num.items()}

    def is_open(self, f):
        return [s for a, s in sorted(self.shapes) if a <= f][-1]

    def turned_about(self, f):
        return sum(2 * pi * n * min(1, max(0, (f - a) / (b - a))) for a, b, n in self.canopy)

    def reach(self, which, torso):
        """Where an arm points in the world: by the way the chest faces, or (tr) as the torso itself has it."""
        flat = turned(self.num["yaw"], self.dirs[which])
        with_ = np.array([t.turn(tuple(d)) for t, d in zip(torso, self.dirs[which])])
        k = np.clip(self.num["tr"], 0, 1)[:, None]
        return norm(flat * (1 - k) + with_ * k)

    def frames(self):
        if getattr(self, "made", None):
            return self.made
        n = self.length
        out = super().frames()
        grip = np.array([[g for a, g in self.grips if a <= f][-1] for f in range(n + 1)], float)
        soft = np.array([np.mean(grip[max(0, f - 4):f + 5]) for f in range(n + 1)])
        torso = [p["Torso"] for p in out]
        joint = np.array([t.point((1.5, B.SHOULDER, 0)) for t in torso])
        other = np.array([t.point((-1.5, B.SHOULDER, 0)) for t in torso])
        most, least = B.REACH + B.SLIDE[1], B.REACH + B.SLIDE[0]
        place = joint + self.reach("ra", torso) * np.clip(self.far["ra"], least, most)[:, None]
        aim = self.dirs["to"].copy()

        def near(place):
            line = place - joint
            far = np.linalg.norm(line, axis=1, keepdims=True)
            return joint + line / far * np.clip(far, least, most)

        for _ in range(40):
            line = place - aim * TWO - other
            far = np.linalg.norm(line, axis=1, keepdims=True)
            place = near(place - line / far * np.maximum(0, far - most) * soft[:, None] * .6)
        self.wrist = self.lift = 0
        for again in range(5):
            arm = norm(place - joint)
            raw = aim.copy()
            for f in range(n + 1):
                bend = np.degrees(np.arccos(float(np.clip(aim[f] @ arm[f], -1, 1))))
                want = min(max(bend, BEND[0]), max(BEND[1], self.num["wb"][f]))
                if abs(want - bend) > .01:
                    self.wrist = max(self.wrist, abs(want - bend)) if not again else self.wrist
                    side = aim[f] - arm[f] * (aim[f] @ arm[f])
                    if np.linalg.norm(side) < 1e-3:
                        side = np.cross(arm[f], [1.0, 0, 0])
                    side = side / np.linalg.norm(side)
                    aim[f] = arm[f] * cos(radians(want)) + side * sin(radians(want))
            aim = norm(H.blur(aim - raw, .8) + raw)
            # never under the floor, neither point, butt nor cloth: first the shaft tips, then the hand comes up
            lift = np.zeros(n + 1)
            raw = aim.copy()
            for f in range(n + 1):
                opened, tries = self.is_open(f), 0
                while self.lowest(place[f] + [0, lift[f], 0], aim[f], opened) < FLOOR and tries < 60:
                    tries += 1
                    butt = place[f, 1] + lift[f] - BUTT * aim[f, 1] < FLOOR and aim[f, 1] > 0
                    if tries < 16 and abs(aim[f, 1]) < .9:
                        aim[f] = norm(aim[f] + np.array([0, -.025 if butt else .025, 0]))
                    else:
                        lift[f] += .04
                self.lift = max(self.lift, tries) if not again else self.lift
            aim = norm(np.where(np.abs(aim - raw).max() > 0, H.blur(aim - raw, 1.2) + raw, aim))
            place[:, 1] += np.maximum(lift, H.blur(lift, 1.5))
            place = near(place)
        for f in range(n + 1):
            for _ in range(60):
                if self.lowest(place[f], aim[f], self.is_open(f)) >= FLOOR - .03:
                    break
                aim[f] = norm(aim[f] + np.array([0, .01, 0]))
        ref = H.carried(aim)
        before = None
        for f, p in enumerate(out):
            z, y = -aim[f], -ref[f, :, 0]
            y = norm(y - z * (y @ z))
            held = CF(tuple(place[f]), tuple(np.cross(y, z)), tuple(y), tuple(z))
            block, held, _ = B.arm(torso[f], "R", held, before)
            before = torso[f].inv() * block
            p["RA"] = block
            p["RW"] = held * R.rz(self.turned_about(f))
            p["grip"], p["grip_at"] = float(soft[f]), TWO
        free = other + self.reach("la", torso) * np.clip(self.far["la"], least, most)[:, None]
        was = None
        for f, p in enumerate(out):
            on = np.array(p["RW"].point((0, 0, TWO)))
            goal = tuple(free[f] * (1 - soft[f]) + on * soft[f])
            block, held, _ = B.arm(torso[f], "L", R.grasp(goal, torso[f].turn((0, 0, -1)), (0, -1, 0)), was)
            was = torso[f].inv() * block
            p["LA"], p["LW"] = block, held
        if self.fly:
            self.send(out)
        self.made = out
        return out

    def lowest(self, place, aim, opened):
        low = min(place[1] + TIP * aim[1], place[1] - BUTT * aim[1])
        flat = np.sqrt(max(0, 1 - aim[1] ** 2))
        if opened:
            return min(low, place[1] + RIM_Z * aim[1] - RADIUS * flat)
        return min(low, place[1] + 3.6 * aim[1] - SPINDLE * flat)

    def send(self, out):
        """The umbrella leaves her hand: the keys place the middle of the canopy, the ends are the fist."""
        a, b, keys = self.fly
        head = RIM_Z
        ends = [(f, out[f]["RW"].point((0, 0, -head)), tuple(-c for c in out[f]["RW"].z)) for f in (a, b)]
        keys = [ends[0], *keys, ends[1]]
        tracks = [pchip([(f, p[i]) for f, p, _ in keys], self.length) for i in range(3)]
        dirs = [pchip([(f, d[i]) for f, _, d in keys], self.length) for i in range(3)]
        spin0, spin1 = self.turned_about(a), self.turned_about(b)
        first = out[a]["RW"] * R.rz(-spin0)
        turn, was = first.rot(), R.unit(ends[0][2])
        for f in range(a + 1, b):
            aim = R.unit(tuple(float(t[f]) for t in dirs))
            turn = B.carried(was, aim) * turn
            was = aim
            at = R.sub(tuple(float(t[f]) for t in tracks), R.mul(aim, head))
            cf = turn.at(at)
            w = max(0.0, ((f - a) / (b - a) - .8) / .2)
            if w:
                last = out[b]["RW"] * R.rz(-spin1)
                cf = R.from_quat(R.slerp(cf.quat(), last.quat(), smooth(w)), cf.p)
            out[f]["RW"] = cf * R.rz(self.turned_about(f))
            out[f]["hold"]["RW"] = "N"


def feet(c, *rows):
    """(frame, right foot, left foot, ride): ride 1, the feet belong to the body (in the air), 0, to the floor."""
    for f, rf, lf, ride in rows:
        c.key(f, "inout", right_foot=rf, left_foot=lf)
    # the body's keys write a ride on every frame, so it is written on every frame in between too
    at, ride = [r[0] for r in rows], [r[3] for r in rows]
    for f in range(at[0], at[-1] + 1):
        c.key(f, "linear", ride=float(np.interp(f, at, ride)))


def home_feet(c, right=None, left=None):
    if right:
        step(c, ("right", *right, FEET["right_foot"], .25))
    if left:
        step(c, ("left", *left, FEET["left_foot"], .25))


row = dict


# ---------------------------------------------------------------- standing and walking
def idle():
    """The film's rest: open over the shoulder, one hip out, the canopy rocking a beat behind the breath."""
    n = 192
    rows = {}
    for f in range(0, n + 1, 6):
        a = 2 * pi * f / n
        b, late = sin(2 * a), sin(2 * a - .9)
        rows[f] = {**HOME, "y": HOME["y"] + .045 * b, "x": HOME["x"] + .05 * sin(a), "side": -2 + 1.6 * sin(a),
                   "yaw": HOME["yaw"] + 4 * sin(a - .5), "lean": -2 - b, "nod": 2 * sin(a + .8),
                   "to": (HOME["to"][0] + 7 * sin(a - .4), HOME["to"][1] + 3 * late),
                   "ra": (HOME["ra"][0], HOME["ra"][1] + 2.5 * late, 1.45),
                   "la": (HOME["la"][0] + 4 * sin(a - .9), HOME["la"][1] + 4 * b, 1.45)}
    return U("idle", n, rows, loop=True)


def walk():
    """The same guard carried: the canopy dips after every footfall, the free hand swings against the step."""
    old, n = OLD.walk(), 34
    rows = {}
    for f in range(0, n + 1, 2):
        a = 2 * pi * f / n
        bob, sway = cos(2 * a - 2.9), cos(a - .5)
        hips = old.sample(f)["hips"]
        rows[f] = {**HOME, "lean": 5, "yaw": HOME["yaw"] * .5 + 7 * sway, "side": -3 * sway, "x": hips[0], "y": hips[1], "z": hips[2],
                   "to": (HOME["to"][0] + 6 * sway, HOME["to"][1] - 3 * bob), "ra": (0, HOME["ra"][1] - 3 * bob, 1.45),
                   "la": (90 + 70 * sway, -62 - 4 * abs(sway), 1.45)}
    c = U("walk", n, rows, loop=True, home=False)
    for f in range(n + 1):
        pose = old.sample(f)
        c.key(f, "linear", right_foot=pose["right_foot"], left_foot=pose["left_foot"])
    return marks(c, **old.marks)


# ---------------------------------------------------------------- the string
def m1_1():
    """Ebb, the coil thrust. The canopy rolls out over her right shoulder and far behind, her side to the foe and the free
    arm out at him; it shuts before it is between her and the camera, she sinks on the back leg, it comes round low and shoots out with the rear leg in one line,
    blooms on the touch and kicks up."""
    c = U("m1_1", 50, {
        4: row(to=(-104, 42), ra=(-46, 0, 1.7), la=(30, -30, 1.5), yaw=-44, lean=-6, side=-5, y=.02, z=.05, wb=105),
        8: row(to=(-160, 16), ra=(-76, 4, 1.9), la=(72, 2, 1.8), yaw=-74, lean=8, side=-4, y=-.45, z=.25, nod=0),
        12: row(to=(-172, 2), ra=(-88, -14, 1.9), la=(92, 4, 1.9), yaw=-92, lean=20, side=-6, y=-.98, z=.5, nod=2),
        14: row(to=(-140, -4), ra=(-80, -34, 1.7), la=(86, 6, 1.9), yaw=-78, lean=22, y=-1.0, z=.4),
        16: row(to=(-58, 2), ra=(-58, -36, 1.2), la=(100, -6, 1.7), yaw=-18, lean=18, side=0, y=-.85, z=-.1),
        18: row(to=(-3, 4), ra=(-62, 4, 1.95), la=(136, 0, 1.9), yaw=40, lean=17, side=4, y=-.62, z=-.62, nod=2),
        21: row(to=(0, 5), ra=(-68, 7, 2.0), la=(132, 4, 2.0), yaw=50, lean=21, side=3, y=-.66, z=-.76, nod=2),
        28: row(to=(-4, 26), ra=(-52, 16, 1.9), la=(138, -8, 1.9), yaw=40, lean=10, side=3, y=-.52, z=-.62, nod=0),
        36: row(to=(-50, 66), ra=(-20, 14, 1.7), la=(100, -36, 1.7), yaw=6, lean=0, side=-2, y=-.25, z=-.4),
        43: row(to=(-112, 68), ra=(-2, -6, 1.5), la=(56, -58, 1.5), yaw=-18, lean=-4, y=-.08, z=-.1, wb=112)},
        shapes=((0, True), (5, False), (20, True)), hits=(18,), canopy=((0, 5, .5), (20, 44, 2)))
    c.travel(13, 19, 2.0)
    # the left foot is the front one all through: rear heel, hip, shoulder, arm and umbrella are one side and one line
    step(c, ("right", 2, 9, (.5, .8, 0, -50), .2), ("left", 5, 12, (-.5, -.85, 0, 0), .2),
         ("left", 13, 18, (-.5, -1.6, 0, 4), .25), ("right", 14, 21, (.55, 1.12, 0, -36), .05))
    home_feet(c, right=(32, 41), left=(37, 47))
    return marks(c, windup=9, trail_on=13, trail_off=22, cancel=28, recover=33)


def m1_2():
    """Heel, the overhead smash: it goes back over her shoulder and shuts, she gathers small, springs with the chest open,
    and the tip runs the whole half circle over the top into the floor. She goes on sinking over the handle after it."""
    c = U("m1_2", 62, {
        5: row(to=(-30, 82), ra=(-24, 50, 1.8), la=(80, -20, 1.7), yaw=6, lean=0, side=0, y=-.5, z=-.5),
        10: row(to=(-172, 46), ra=(-14, 74, 1.5), la=(22, -4, 1.7), yaw=-16, lean=12, side=-2, y=-.72, z=-.3, nod=4),
        15: row(to=(-176, 18), ra=(-30, 84, 1.6), la=(20, 22, 1.8), yaw=-20, lean=-16, side=-4, y=.35, z=-.35, nod=-2),
        18: row(to=(-176, 14), ra=(-30, 86, 1.8), la=(24, 30, 1.9), yaw=-20, lean=-20, y=.72, z=-.45, nod=0),
        21: row(to=(-90, 84), ra=(-8, 66, 2.0), la=(60, 30, 1.9), yaw=-4, lean=2, side=0, y=.3, z=-.65),
        24: row(to=(-26, -32), ra=(-36, 6, 2.0), la=(150, 12, 1.9), yaw=16, lean=30, side=3, y=-.72, z=-1.0, nod=6),
        28: row(to=(-27, -30), ra=(-42, -2, 2.0), la=(152, 34, 2.0), yaw=20, lean=40, side=4, y=-1.0, z=-1.0, nod=4),
        36: row(to=(-29, -28), ra=(-42, -4, 1.95), la=(150, 28, 2.0), yaw=19, lean=36, side=4, y=-.94, z=-.96, nod=6),
        42: row(to=(-34, -18), ra=(-38, -8, 1.8), la=(142, 8, 1.9), yaw=14, lean=27, y=-.82, z=-.85),
        50: row(to=(-60, 44), ra=(-20, 0, 1.7), la=(100, -30, 1.7), yaw=-4, lean=6, side=0, y=-.4, z=-.4, nod=0),
        56: row(to=(-112, 66), ra=(0, -8, 1.5), la=(56, -56, 1.5), yaw=-18, lean=-2, y=-.1, z=-.1, wb=112)},
        shapes=((0, True), (9, False), (50, True)), hits=(24,), canopy=((0, 9, 1), (50, 60, 1)), after=(m1_1(), 28))
    c.travel(13, 25, 2.2)
    step(c, ("right", 1, 9, (.45, -.35, 0, -10), .25), ("left", 4, 11, (-.45, -.7, 0, 10), .15),
         ("right", 12, 24, (.5, -1.75, 0, -4), 1.2), ("left", 13, 25, (-.55, 1.05, 0, 36), 1.0))
    home_feet(c, right=(46, 54), left=(50, 59))
    return marks(c, trail_on=19, trail_off=28, cancel=36, recover=44)


def m1_3():
    """Backwash, the rising sweep: torn out of the floor, a whole wheel back over her shoulder and down past her right
    side, and up through the foe, opening on the way. From the lowest she goes to her tallest, then back into the film's
    guard: wide, leaning away, the canopy behind her and the free hand at the foe."""
    c = U("m1_3", 54, {
        3: row(to=(-22, 40), ra=(-24, 34, 1.9), la=(120, 4, 1.9), yaw=6, lean=18, side=0, y=-.85, z=-.8, nod=2),
        6: row(to=(-160, 62), ra=(-44, 48, 1.8), la=(66, 0, 1.9), yaw=-24, lean=2, side=-5, y=-.62, z=-.5, nod=0),
        9: row(to=(-160, 4), ra=(-88, 10, 1.9), la=(62, 6, 1.9), yaw=-52, lean=2, side=-10, y=-.78, z=-.3),
        12: row(to=(-112, -24), ra=(-80, -36, 1.9), la=(60, 0, 1.9), yaw=-40, lean=16, side=-10, y=-.9, z=-.45),
        14: row(to=(-52, -14), ra=(-46, -30, 1.9), la=(84, -4, 1.9), yaw=-4, lean=14, side=-5, y=-.72, z=-.7),
        16: row(to=(-12, 16), ra=(-34, 10, 1.95), la=(112, -10, 1.9), yaw=30, lean=4, side=0, y=-.35, z=-.8, nod=0),
        20: row(to=(-10, 62), ra=(-40, 58, 2.0), la=(130, -24, 1.9), yaw=42, lean=-10, side=-4, y=.06, z=-.72, nod=-4),
        24: row(to=(-80, 72), ra=(-46, 62, 1.9), la=(104, -12, 1.9), yaw=18, lean=-12, side=-6, y=-.05, z=-.5, nod=0),
        30: row(to=(-132, 50), ra=(-36, 36, 1.75), la=(50, 2, 1.9), yaw=-34, lean=-10, side=-7, y=-.42, z=-.2, nod=2),
        37: row(to=(-136, 47), ra=(-32, 28, 1.7), la=(48, -2, 1.9), yaw=-37, lean=-9, side=-7, y=-.45, z=-.15),
        46: row(to=(-130, 60), ra=(-4, 0, 1.5), la=(42, -44, 1.6), yaw=-28, lean=-4, side=-3, y=-.16, z=0, wb=112)},
        shapes=((0, False), (16, True)), hits=(16,), canopy=((16, 40, 2),), after=(m1_2(), 36))
    c.travel(8, 17, 1.5)
    step(c, ("left", 7, 15, (-.42, -.1, 0, 8), .3), ("right", 21, 28, (.6, 1.0, 0, -50), .25),
         ("left", 24, 30, (-.5, -.75, 0, 6), .12))
    home_feet(c, right=(38, 46), left=(43, 51))
    return marks(c, trail_on=9, trail_off=21, cancel=30, recover=37)


def m1_4():
    """Eddy, the thrown disc: coiled behind her, sent out flat and spinning off a long lunge. It goes round her to the
    left while she turns the other way under it, trunk laid over and the legs split, lands, and takes it out of the air
    with a long step and both arms in one line."""
    flat = (0.0, 1.0, 0.0)
    c = U("m1_4", 76, {
        5: row(to=(-122, 32), ra=(-62, 10, 1.9), la=(70, 2, 1.9), yaw=-56, lean=16, side=-6, y=-.8, z=.1, nod=0),
        8: row(to=(-96, 46), ra=(-60, 12, 1.9), la=(84, -4, 1.9), yaw=-34, lean=20, side=-2, y=-.84, z=-.15),
        11: row(to=(-20, 76), ra=(-34, 8, 1.95), la=(136, -4, 1.9), yaw=28, lean=24, side=4, y=-.74, z=-.7, nod=2),
        14: row(to=(0, 86), ra=(-44, 6, 2.0), la=(136, 6, 2.0), yaw=42, lean=27, side=5, y=-.72, z=-.9, nod=2, gz=1, tr=0),
        18: row(ra=(-70, 8, 1.8), la=(100, 6, 1.9), yaw=-10, lean=38, side=0, y=-.3, z=-.65, gz=.5, tr=.4),
        22: row(ra=(-92, 6, 1.9), la=(92, 6, 1.9), yaw=-105, lean=64, side=0, y=.7, z=-.35, gz=.1, tr=1),
        26: row(ra=(-92, 4, 1.9), la=(92, 4, 1.9), yaw=-195, lean=76, side=0, y=1.0, z=-.1, gz=.1, tr=1),
        30: row(ra=(-92, 0, 1.9), la=(92, 0, 1.9), yaw=-275, lean=54, side=0, y=.5, z=0, gz=.3, tr=.6),
        34: row(to=(-10, 84), ra=(-70, -6, 1.9), la=(96, 0, 1.9), yaw=-325, lean=24, y=-.5, z=0, gz=.8, tr=0),
        38: row(ra=(-52, 2, 1.9), la=(128, 0, 1.95), yaw=-322, lean=10, side=3, y=-.68, z=-.1, gz=1),
        44: row(to=(-30, 76), ra=(-60, 12, 1.95), la=(128, 4, 1.95), yaw=-318, lean=8, side=3, y=-.62, z=-.2),
        48: row(to=(-64, 60), ra=(-64, 24, 1.9), la=(116, -2, 1.9), yaw=-340, lean=2, side=0, y=-.5, z=-.1),
        58: row(to=(-112, 52), ra=(-50, 16, 1.7), la=(70, -24, 1.8), yaw=-376, lean=-4, side=-4, y=-.36, z=0),
        68: row(to=(-128, 62), ra=(-6, -8, 1.5), la=(42, -56, 1.5), yaw=-382, lean=-3, y=-.12, z=0, wb=112)},
        hits=(14, 36), canopy=((0, 11, 1), (11, 44, 5), (44, 64, 1)), after=(m1_3(), 30),
        fly=(12, 44, [(16, (1.2, 2.9, -8.2), flat), (20, (-4.0, 3.0, -8.0), (.1, 1, -.1)), (24, (-6.8, 3.2, -3.0), (.1, 1, .1)),
                      (28, (-3.6, 3.4, 2.6), (0, 1, .1)), (32, (3.4, 3.3, 1.8), (-.1, 1, 0)), (36, (5.6, 2.9, -2.8), flat),
                      (40, (3.6, 2.9, -5.0), flat)]))
    c.mark("toss1", 12)
    c.mark("catch1", 44)
    c.travel(5, 15, 1.4)
    step(c, ("right", 5, 12, (.5, -1.6, 0, -4), .4), ("left", 10, 15, (-.5, 1.15, 0, 36), .1))
    feet(c, (15, (.5, -1.6, 0, -4), (-.5, 1.15, 0, 36), 0), (19, (.5, -.2, .2, 0), (-.55, 1.5, 1.0, 0), 1),
         (23, (.55, -1.2, .8, 0), (-.6, 1.7, 1.6, 0), 1), (27, (.5, -1.3, .9, 0), (-.6, 1.7, 1.7, 0), 1),
         (31, (.5, -.6, .3, 0), (-.55, 1.6, 1.0, 0), 1), (35, (.45, -.5, 0, -10), (-.5, 1.3, .4, 20), 0),
         (40, (.45, -.95, 0, -10), (-.5, 1.35, 0, 36), 0), (58, (.45, -.95, 0, -10), (-.5, 1.35, 0, 36), 0),
         (63, FEET["right_foot"], (-.5, 1.35, 0, 30), 0), (66, FEET["right_foot"], (-.5, 1.1, .1, 30), 0),
         (73, *FEET.values(), 0))
    return marks(c, trail_on=7, trail_off=44, cancel=48, recover=58)


def m1_5():
    """Breaker, the backhand cut: the open canopy is drawn across in front of her and over her left shoulder, shuts there
    with her back half to the foe, and is whipped out flat through him to full reach behind her. One line from the free
    hand through her shoulders to the tip, the head down. Then almost nothing moves, and the tip sinks and drags."""
    c = U("m1_5", 88, {
        7: row(to=(-30, 44), ra=(-34, 18, 1.9), la=(130, -10, 1.9), yaw=6, lean=4, side=0, y=-.5, z=-.1),
        14: row(to=(52, 34), ra=(22, 6, 1.8), la=(150, -12, 1.9), yaw=48, lean=6, side=4, y=-.62, z=.05),
        21: row(to=(124, 20), ra=(44, 4, 1.75), la=(158, -16, 1.9), yaw=78, lean=10, side=6, y=-.84, z=.2, gz=1),
        27: row(to=(150, 14), ra=(50, 4, 1.7), la=(160, -18, 1.9), yaw=90, lean=14, side=6, y=-.95, z=.2),
        30: row(to=(84, 7), ra=(10, 4, 1.9), la=(120, -14, 1.8), yaw=52, lean=20, side=2, y=-.86, z=-.3),
        32: row(to=(-4, 4), ra=(-52, 4, 2.0), la=(96, -12, 1.8), yaw=24, lean=28, side=0, y=-.8, z=-.7, nod=0),
        34: row(to=(-84, 8), ra=(-66, 8, 2.0), la=(56, -14, 1.8), yaw=-18, lean=36, side=-2, y=-.84, z=-.9, nod=-6, gz=.9),
        37: row(to=(-126, 13), ra=(-84, 12, 2.0), la=(54, -18, 1.9), yaw=-32, lean=42, side=-3, y=-.88, z=-.9, nod=-14, gz=.7),
        42: row(to=(-133, 18), ra=(-86, 16, 2.0), la=(55, -20, 1.9), yaw=-37, lean=45, y=-.9, z=-.9, nod=-18, gz=.6),
        56: row(to=(-137, 14), ra=(-88, 12, 2.0), la=(56, -18, 1.9), yaw=-35, lean=42, side=-3, y=-.86, z=-.9, nod=-15, gz=.6),
        66: row(to=(-132, -8), ra=(-86, -8, 1.95), la=(50, -24, 1.8), yaw=-34, lean=32, side=-3, y=-.84, z=-.85, nod=-4, gz=1),
        73: row(to=(-84, 6), ra=(-50, -6, 1.8), la=(46, -36, 1.7), yaw=-26, lean=12, y=-.55, z=-.5, nod=0),
        80: row(to=(-92, 54), ra=(-14, -4, 1.6), la=(40, -56, 1.5), yaw=-22, lean=2, side=-2, y=-.2, z=-.15, wb=110)},
        shapes=((0, True), (24, False), (74, True)), hits=(32,), canopy=((0, 24, 2), (74, 86, 1)), after=(m1_4(), 48))
    c.travel(27, 36, 2.6)
    step(c, ("left", 4, 13, (-.4, .75, 0, 50), .2), ("right", 9, 20, (.5, -.85, 0, 34), .2),
         ("right", 24, 32, (.55, -1.75, 0, -10), .22), ("left", 28, 35, (-.55, .9, 0, 40), .15))
    home_feet(c, right=(70, 78), left=(75, 84))
    return marks(c, windup=20, trail_on=27, trail_off=39, cancel=54, recover=66)


COMBO = {"m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}


# ---------------------------------------------------------------- in the air
KNEE = (.55, -1.15, 1.25, 0)         # the raised knee of the float
LONG = (-.45, .25, .05, 0)           # the other leg hanging long, toes down
OUT_ = (1.25, -.95, 1.0, 0)          # the knee opened to the side in the turn
TRAIL = (-.75, 1.15, .45, 0)         # the pointed leg left behind
SLANT = ((.15, .25, .08, 0), (-1.05, .95, .35, 0))   # both legs long in the slanted turn, the left one further
OVER = dict(to=(0, 86), ra=(-20, 78, 2.0))


def air1():
    """Spindrift: she rises hanging under the open canopy, one knee up, lets it down to arm's length and goes once round
    it, leaning away from it with one leg long and the other knee open, and floats again."""
    c = U("air1", 51, {
        7: row(**OVER, la=(76, -30, 1.8), yaw=-44, lean=-8, side=-4, y=.4, nod=-6, wb=105),
        11: row(to=(-130, 58), ra=(-70, 46, 2.0), la=(60, -16, 1.9), yaw=-56, lean=2, side=-2, y=.55, nod=0, gz=.8),
        15: row(to=(-96, 24), ra=(-88, 14, 2.0), la=(84, 10, 2.0), yaw=0, side=10, lean=6, y=.75, gz=.4),
        20: row(to=(14, 20), ra=(-88, 10, 2.0), la=(94, 24, 2.0), yaw=108, side=14, lean=4, y=.9, gz=.2),
        26: row(to=(134, 22), ra=(-88, 12, 2.0), la=(94, 30, 2.0), yaw=228, side=13, lean=2, y=.95, gz=.3),
        32: row(to=(226, 44), ra=(-76, 36, 2.0), la=(84, 10, 1.9), yaw=308, side=4, lean=-2, y=.8, gz=.8),
        39: row(to=(330, 84), ra=(-20, 78, 2.0), la=(76, -30, 1.8), yaw=332, side=-4, lean=-8, y=.55, nod=-6, gz=1),
        45: row(to=(250, 74), ra=(-8, 24, 1.7), la=(54, -52, 1.6), yaw=336, side=-3, lean=-4, y=.2, nod=0)},
        canopy=((0, 48, 3),), hits=(20,))
    feet(c, (0, *FEET.values(), 1), (7, KNEE, LONG, 1), (12, KNEE, (-.5, .7, .25, 0), 1), (18, OUT_, TRAIL, 1), (28, OUT_, TRAIL, 1),
         (37, KNEE, LONG, 1), (51, *FEET.values(), 0))
    return marks(c, spin=10, trail_on=13, trail_off=31, recover=40)


def air2():
    """Downpour: small in the air, the canopy on her back; she whips it overhead and kicks the legs out from under her,
    hangs one long line, drops straight down with the canopy turning, and sits deep under it with both hands on the shaft."""
    c = U("air2", 78, {
        6: row(to=(-176, 44), ra=(-30, 46, 1.6), la=(-14, -10, 1.6), yaw=-20, lean=30, y=.55, nod=-4, wb=112),
        12: row(to=(178, 34), ra=(-30, 52, 1.6), la=(-20, -24, 1.5), yaw=-8, lean=46, y=.8, nod=-8),
        16: row(to=(-176, 66), ra=(-34, 74, 1.9), la=(50, 0, 1.8), yaw=-2, lean=10, y=1.0, nod=0, wb=105),
        20: row(**OVER, la=(84, 22, 2.0), yaw=2, lean=-20, side=-4, y=1.15, nod=4),
        26: row(**OVER, la=(88, 30, 2.0), yaw=4, lean=-5, side=-2, y=1.05, nod=-10),
        31: row(to=(0, 88), ra=(-20, 80, 2.0), la=(88, 48, 2.0), yaw=6, lean=0, side=0, y=.1, nod=-12),
        34: row(to=(-4, 84), ra=(-16, 50, 1.8), la=(70, 18, 1.8), yaw=10, lean=18, y=-.92, z=-.1, nod=-4),
        38: row(to=(-6, 80), ra=(12, 24, 1.6), la=(-26, 4, 1.7), yaw=12, lean=27, y=-1.16, z=-.1, nod=2),
        50: row(to=(-10, 78), ra=(12, 22, 1.6), la=(-26, 4, 1.7), yaw=9, lean=23, y=-1.08, z=-.08, nod=2),
        61: row(to=(-60, 72), ra=(10, 8, 1.5), la=(-14, -14, 1.6), yaw=-8, lean=8, side=0, y=-.62, z=0, nod=0),
        70: row(to=(-116, 66), ra=(4, -10, 1.5), la=(30, -54, 1.5), yaw=-20, lean=0, side=-2, y=-.2, wb=112)},
        canopy=((14, 46, 3), (46, 70, 1)), hits=(34,), grip=((0, 0), (41, 1), (58, 0)))
    land = ((.7, -1.05, 0, -24), (-.65, 1.1, 0, 30))
    ball = ((.45, -1.3, 1.35, 0), (-.45, -1.05, 1.15, 0))
    feet(c, (0, *FEET.values(), 1), (7, *ball, 1), (13, *ball, 1), (19, (.45, -1.35, .75, 0), (-.5, -.8, .5, 0), 1),
         (26, (.3, .15, .02, 0), (-.35, .5, .12, 0), 1), (31, (.35, 0, 0, 0), (-.4, .3, .05, 0), 1),
         (34, *land, 0), (54, *land, 0), (61, (.6, -.6, .2, -20), land[1], 0), (64, FEET["right_foot"], (-.6, 1.0, 0, 28), 0),
         (71, *FEET.values(), 0))
    return marks(c, spin=6, trail_on=24, trail_off=39, recover=60)


CANCELS = (28, 36, 30, 48, 88)
AIRS = {"air1": air1, "air2": air2}


# ---------------------------------------------------------------- the abilities with a toss or a turn in the air
def q():
    """Healing Rain, the film's toss: the canopy raised on a wide step, swung once down behind her and up past her side,
    and let go at the top with a leg flung up behind. She stands up under it with both arms opening and takes it back."""
    up = (0.0, 1.0, 0.0)
    c = U("q", 88, {
        5: row(to=(-50, 82), ra=(-24, 56, 1.9), la=(64, -24, 1.8), yaw=-10, lean=2, side=-3, y=-.2, wb=105),
        10: row(to=(-104, 44), ra=(-60, 28, 2.0), la=(66, -4, 1.9), yaw=-48, lean=4, side=-6, y=-.55, z=.05),
        15: row(to=(-122, 18), ra=(-62, 8, 2.0), la=(74, 4, 1.9), yaw=-72, lean=12, side=-7, y=-.82, z=.15),
        19: row(to=(-92, 14), ra=(-72, 0, 2.0), la=(82, 0, 1.9), yaw=-46, lean=18, side=-6, y=-.84, z=-.1),
        22: row(to=(-48, 20), ra=(-52, 4, 2.0), la=(110, 0, 1.9), yaw=2, lean=22, side=0, y=-.7, z=-.45),
        25: row(to=(-8, 58), ra=(-28, 42, 2.0), la=(138, 6, 2.0), yaw=20, lean=30, side=2, y=-.4, z=-.7, nod=8),
        28: row(to=(0, 80), ra=(-22, 62, 2.0), la=(148, 12, 2.0), yaw=24, lean=38, y=-.26, z=-.8, nod=14),
        32: row(ra=(-20, 72, 2.0), la=(152, 18, 2.0), yaw=26, lean=43, y=-.22, z=-.82, nod=18),
        38: row(ra=(-26, 66, 2.0), la=(146, 12, 2.0), yaw=22, lean=36, y=-.28, z=-.76, nod=16),
        45: row(ra=(-80, 12, 2.0), la=(92, 6, 2.0), yaw=0, lean=2, side=0, y=-.28, z=-.3, nod=10),
        54: row(ra=(-88, 36, 2.0), la=(88, 36, 2.0), yaw=-6, lean=-13, side=2, y=-.05, z=-.05, nod=10),
        60: row(ra=(-50, 62, 2.0), la=(82, 24, 2.0), yaw=-14, lean=-9, side=-2, y=-.02, z=0, nod=8),
        66: row(to=(0, 84), ra=(-22, 74, 2.0), la=(70, -8, 1.9), yaw=-20, lean=-5, side=-4, y=.02, nod=4),
        72: row(to=(-60, 76), ra=(-16, 36, 1.8), la=(54, -34, 1.7), yaw=-24, lean=3, side=-3, y=-.3, nod=0),
        80: row(to=(-118, 66), ra=(0, -12, 1.5), la=(40, -58, 1.5), yaw=-25, lean=0, y=-.16, wb=112)},
        canopy=((4, 27, 1), (27, 66, 6), (66, 84, 1)), hits=(32,),
        fly=(28, 66, [(33, (.9, 6.6, -2.4), (0, 1, -.1)), (40, (.7, 8.3, -1.3), up), (47, (.5, 8.5, -.7), (.1, 1, .05)),
                      (55, (.5, 8.4, -.6), (-.1, 1, -.04)), (61, (.8, 7.4, -.7), up)]))
    c.mark("toss1", 28)
    c.mark("catch1", 66)
    wide = ((.65, .85, 0, -44), (-.6, -.95, 0, 6))
    fore = (.45, -.85, 0, -4)
    feet(c, (2, *FEET.values(), 0), (7, FEET["right_foot"], wide[1], 0), (9, FEET["right_foot"], wide[1], 0), (14, *wide, 0),
         (17, *wide, 0), (22, fore, (-.6, -.5, 0, 6), 0), (24, fore, (-.6, .9, .4, 6), 0), (29, fore, (-.55, 2.1, 1.7, 0), 0),
         (38, fore, (-.55, 2.1, 1.6, 0), 0), (46, fore, (-.5, .1, 0, 16), 0), (48, fore, (-.5, .1, 0, 16), 0),
         (54, (.5, -.1, 0, -14), (-.5, .1, 0, 16), 0), (70, (.5, -.1, 0, -14), (-.5, .1, 0, 16), 0), (78, *FEET.values(), 0))
    return marks(c, windup=11, scoop=14, trail_on=17, trail_off=38, recover=54)


def e():
    """Bubble Shell: off the floor into the film's tilted turn, canopy, arm, trunk and trailing leg one long slanted line,
    down into a ball with the canopy for a lid, then both arms burst wide and it stands out beside her."""
    c = U("e", 90, {
        6: row(to=(-116, 24), ra=(-62, 8, 1.9), la=(64, -6, 1.9), yaw=-66, lean=18, side=-4, y=-.86, z=.1, nod=0, wb=105),
        10: row(to=(-106, 22), ra=(-80, 12, 2.0), la=(84, 6, 2.0), yaw=-36, lean=8, side=-14, y=-.1, gz=.5),
        14: row(to=(-28, 12), ra=(-90, 4, 2.0), la=(92, 8, 2.0), yaw=66, lean=6, side=-36, y=.8, gz=.2, tr=.7),
        18: row(to=(82, 8), ra=(-90, 2, 2.0), la=(92, 6, 2.0), yaw=176, lean=6, side=-46, y=1.0, gz=.2, tr=.7),
        22: row(to=(186, 24), ra=(-86, 10, 2.0), la=(90, 6, 2.0), yaw=278, lean=8, side=-28, y=.5, gz=.5, tr=.4),
        27: row(to=(310, 76), ra=(-30, 34, 1.6), la=(20, -20, 1.5), yaw=346, lean=28, side=0, y=-1.0, z=0, nod=-10, gz=1, tr=0),
        30: row(to=(0, 82), ra=(-16, 26, 1.5), la=(-14, -24, 1.5), yaw=362, lean=36, y=-1.18, nod=-14),
        34: row(to=(-88, 24), ra=(-92, 14, 2.0), la=(90, 16, 2.0), yaw=360, lean=-10, side=0, y=-.34, nod=-2),
        39: row(to=(-92, 36), ra=(-94, 24, 2.0), la=(92, 27, 2.0), yaw=357, lean=-16, y=-.2, nod=-8),
        56: row(to=(-96, 31), ra=(-92, 19, 2.0), la=(90, 20, 2.0), yaw=361, lean=-11, y=-.28, nod=-2),
        68: row(to=(-112, 44), ra=(-56, 2, 1.8), la=(64, -22, 1.8), yaw=348, lean=0, side=-2, y=-.42, nod=0),
        80: row(to=(-126, 62), ra=(-4, -10, 1.5), la=(38, -58, 1.5), yaw=338, lean=-2, y=-.14, wb=112)},
        canopy=((4, 30, 2), (33, 69, 2)), hits=(34,))
    wide = ((1.15, -.3, 0, -40), (-1.1, .35, 0, 34))
    low = ((.75, -1.0, 0, -28), (-.7, .95, 0, 30))
    feet(c, (2, *FEET.values(), 0), (7, (.55, .6, 0, -50), (-.55, -.7, 0, 0), 0), (11, (.6, -.3, .3, 0), (-.6, .7, .3, 0), 1),
         (15, *SLANT, 1), (20, *SLANT, 1), (26, *low, 0),
         (31, *low, 0), (34, *wide, 0), (64, *wide, 0), (70, FEET["right_foot"], wide[1], 0), (73, FEET["right_foot"], wide[1], 0),
         (80, *FEET.values(), 0))
    return marks(c, windup=5, swirl=10, spin=10, trail_on=27, trail_off=37, recover=56)


def x():
    """Moonlit Deluge: a long rake each way with the open canopy, the film's scoop and toss with a leg flung up behind, one
    turn up after it with the arm reaching; she takes it and hangs under the moon, wheels twice in one slanted line, goes
    small, whips it overhead and comes down under it into the splash."""
    up = (0.0, 1.0, 0.0)
    c = U("x", 210, {
        8: row(to=(-60, 80), ra=(-30, 50, 1.9), la=(70, -20, 1.8), yaw=-20, lean=-4, side=-3, y=.02, wb=105),
        16: row(to=(-112, 26), ra=(-66, 10, 2.0), la=(70, 0, 1.9), yaw=-66, lean=12, side=-6, y=-.7, z=.1),
        20: row(to=(-118, 20), ra=(-66, 8, 2.0), la=(76, 2, 1.9), yaw=-72, lean=14, side=-7, y=-.8, z=.12),
        25: row(to=(-36, 18), ra=(-54, 6, 2.0), la=(100, 0, 1.9), yaw=6, lean=14, side=0, y=-.8, z=-.2),
        30: row(to=(54, 20), ra=(-4, 8, 1.9), la=(140, 2, 1.9), yaw=62, lean=10, side=6, y=-.7, z=-.3),
        35: row(to=(76, 26), ra=(8, 10, 1.8), la=(146, 6, 1.9), yaw=74, lean=8, side=8, y=-.68, z=-.28),
        40: row(to=(-26, 20), ra=(-50, 8, 2.0), la=(96, -4, 1.9), yaw=12, lean=14, side=0, y=-.8, z=-.2),
        44: row(to=(-116, 14), ra=(-86, 2, 2.0), la=(74, -8, 1.9), yaw=-38, lean=20, side=-6, y=-.9, z=-.1),
        48: row(to=(-58, 16), ra=(-58, 0, 2.0), la=(110, 0, 1.9), yaw=2, lean=20, side=0, y=-.8, z=-.5),
        52: row(to=(-8, 66), ra=(-26, 52, 2.0), la=(142, 8, 2.0), yaw=20, lean=26, side=2, y=-.35, z=-.7, nod=10),
        57: row(to=(0, 84), ra=(-22, 66, 2.0), la=(150, 16, 2.0), yaw=24, lean=40, y=-.22, z=-.75, nod=14),
        62: row(ra=(-40, 10, 1.8), la=(60, -20, 1.8), yaw=-20, lean=14, side=0, y=-.75, z=-.4, nod=8, gz=1),
        68: row(ra=(-30, 70, 2.0), la=(100, -30, 2.0), yaw=90, lean=-4, side=-6, y=1.0, z=-.2, nod=10, gz=.5),
        74: row(to=(0, 84), ra=(-24, 76, 2.0), la=(104, -40, 2.0), yaw=250, lean=-6, side=-6, y=2.2, z=0, gz=.5),
        80: row(**OVER, la=(96, -26, 2.0), yaw=336, lean=-10, side=-4, y=2.75, nod=10, gz=1),
        85: row(**OVER, la=(90, 0, 2.0), yaw=334, lean=-16, side=-6, y=2.95, nod=12),
        96: row(to=(-6, 84), ra=(-20, 80, 2.0), la=(86, 8, 2.0), yaw=322, lean=-12, side=-3, y=3.12, nod=6),
        106: row(to=(-60, 74), ra=(-40, 66, 2.0), la=(70, -10, 2.0), yaw=306, lean=0, side=-2, y=3.05, nod=0),
        112: row(to=(-110, 26), ra=(-88, 14, 2.0), la=(88, 4, 2.0), yaw=340, lean=4, side=-22, y=3.1, gz=.4, tr=.5),
        118: row(to=(-4, 10), ra=(-90, 4, 2.0), la=(92, 6, 2.0), yaw=450, lean=6, side=-42, y=3.2, gz=.2, tr=.7),
        124: row(to=(116, 8), ra=(-90, 2, 2.0), la=(92, 6, 2.0), yaw=570, lean=6, side=-48, y=3.3),
        130: row(to=(236, 8), ra=(-90, 2, 2.0), la=(92, 6, 2.0), yaw=690, lean=6, side=-48, y=3.3),
        136: row(to=(356, 12), ra=(-90, 4, 2.0), la=(92, 6, 2.0), yaw=810, lean=6, side=-38, y=3.25, gz=.3),
        142: row(to=(486, 38), ra=(-70, 30, 1.9), la=(70, -6, 1.8), yaw=932, lean=20, side=-8, y=3.3, gz=.8, tr=0),
        147: row(to=(570, 50), ra=(-34, 56, 1.6), la=(-10, -20, 1.5), yaw=1030, lean=42, side=0, y=3.35, nod=-6, gz=1),
        151: row(to=(700, 82), ra=(-20, 78, 2.0), la=(84, 30, 2.0), yaw=1068, lean=-12, y=2.9, nod=0),
        154: row(to=(0, 87), ra=(-20, 80, 2.0), la=(88, 46, 2.0), yaw=1084, lean=0, y=.9),
        156: row(to=(-4, 84), ra=(-16, 56, 1.9), la=(80, 30, 1.9), yaw=1088, lean=16, y=-.86, z=-.2),
        162: row(to=(-6, 79), ra=(-14, 24, 1.7), la=(104, 10, 2.0), yaw=1094, lean=32, y=-1.2, z=-.2, nod=-8),
        178: row(to=(-10, 78), ra=(-14, 22, 1.7), la=(100, 6, 2.0), yaw=1091, lean=27, y=-1.1, z=-.16, nod=-4),
        190: row(to=(-70, 70), ra=(-6, 4, 1.6), la=(70, -24, 1.8), yaw=1070, lean=6, side=-1, y=-.5, z=0, nod=0),
        201: row(to=(-122, 65), ra=(5, -12, 1.5), la=(38, -60, 1.5), yaw=1058, lean=-1, side=-2, y=-.14, wb=112)},
        canopy=((2, 46, 2), (52, 80, 5), (84, 108, 2), (110, 148, 4), (150, 186, 3)), hits=(85, 156),
        fly=(53, 79, [(58, (.3, 6.2, -2.2), (0, 1, -.15)), (66, (.6, 8.6, -1.4), (.12, 1, 0)), (73, (.5, 8.6, -.8), up)]))
    c.mark("toss1", 53)
    c.mark("catch1", 79)
    rake = ((.75, -.95, 0, -34), (-.75, 1.0, 0, 26))
    land = ((.75, -1.1, 0, -26), (-.7, 1.15, 0, 32))
    wheel = SLANT
    ball = ((.45, -1.3, 1.35, 0), (-.45, -1.05, 1.15, 0))
    feet(c, (2, *FEET.values(), 0), (8, FEET["right_foot"], (-.75, 1.0, .2, 26), 0), (12, FEET["right_foot"], rake[1], 0),
         (18, *rake, 0), (47, *rake, 0), (51, rake[0], (-.6, 1.6, .6, 10), 0), (56, rake[0], (-.6, 2.2, 1.7, 0), 0),
         (58, rake[0], (-.6, 2.2, 1.7, 0), 0), (61, (.6, -.8, 0, -10), (-.6, .7, 0, 20), 0), (63, (.6, -.8, 0, -10), (-.6, .7, 0, 20), 0),
         (68, (.4, -.2, .1, 0), (-.5, .8, .6, 0), 1), (74, (.4, -.3, .2, 0), (-.5, .9, .8, 0), 1),
         (80, KNEE, LONG, 1), (106, KNEE, LONG, 1), (114, *wheel, 1), (136, *wheel, 1), (143, *ball, 1), (148, *ball, 1),
         (152, (.4, -.6, .3, 0), (-.4, .2, .1, 0), 1), (154, (.35, 0, 0, 0), (-.4, .3, .05, 0), 1),
         (156, *land, 0), (182, *land, 0), (189, FEET["right_foot"], land[1], 0), (192, FEET["right_foot"], land[1], 0),
         (200, *FEET.values(), 0))
    return marks(c, windup=12, trail_on=19, rise=62, trail_off=160, wheel=108, fall=150, recover=178)


def r():
    """Undertow: cast over her shoulder it lands far ahead on its point and spins there. She comes up out of the lunge into
    one slow turn on the standing leg, the arm drawing the pool round, reaches, throws her weight back, and it comes home."""
    def top(f):
        a = 2 * pi * (f - 20) / 14
        aim = R.unit((.24 * sin(a), -1, .24 * cos(a)))
        tip = (.9 * sin(a * .75), -2.85, -11 + .9 * cos(a * .75))
        return f, R.sub(tip, R.mul(aim, TIP - RIM_Z)), aim
    c = U("r", 96, {
        5: row(to=(-112, 58), ra=(-54, 34, 1.9), la=(50, -14, 1.8), yaw=-42, lean=-2, side=-4, y=-.15, wb=105),
        10: row(to=(-170, 46), ra=(-50, 62, 1.9), la=(56, 14, 1.9), yaw=-58, lean=-14, side=-6, y=-.38, z=.25, nod=2),
        14: row(to=(-30, 78), ra=(-26, 50, 2.0), la=(96, 6, 1.9), yaw=4, lean=10, side=0, y=-.5, z=-.35),
        18: row(ra=(-46, 2, 2.0), la=(138, 12, 2.0), yaw=44, lean=29, side=3, y=-.72, z=-.95, nod=4),
        23: row(ra=(-50, 6, 2.0), la=(132, 10, 2.0), yaw=54, lean=22, side=2, y=-.62, z=-.9, gz=.9),
        28: row(ra=(-78, 12, 2.0), la=(96, 16, 2.0), yaw=126, lean=2, side=-8, y=-.1, z=-.72, gz=.15),
        33: row(ra=(-90, 10, 2.0), la=(92, 26, 2.0), yaw=250, lean=0, side=-10, y=.02, z=-.7, gz=.1),
        38: row(ra=(-60, 6, 2.0), la=(66, 6, 2.0), yaw=366, lean=14, side=-2, y=-.4, z=-.8, nod=0, gz=1),
        41: row(ra=(-10, 4, 2.0), la=(10, 2, 2.0), yaw=366, lean=18, side=0, y=-.6, z=-.7),
        44: row(ra=(-52, -14, 1.3), la=(44, -10, 1.3), yaw=338, lean=-16, side=-3, y=-.68, z=.15, nod=0),
        49: row(ra=(-58, -10, 1.3), la=(56, -4, 1.5), yaw=328, lean=-22, side=-4, y=-.72, z=.35),
        54: row(ra=(-34, 46, 1.9), la=(84, -10, 1.9), yaw=342, lean=-8, side=-2, y=-.35, z=.15),
        56: row(to=(-10, 72), ra=(-36, 48, 2.0), la=(92, -8, 1.9), yaw=346, lean=-6, y=-.3, z=.1),
        62: row(to=(-76, 54), ra=(-66, 30, 1.9), la=(84, 4, 1.9), yaw=336, lean=-6, side=-5, y=-.45, z=.05),
        72: row(to=(-116, 54), ra=(-46, 14, 1.7), la=(64, -18, 1.8), yaw=328, lean=-5, side=-4, y=-.35, z=0),
        84: row(to=(-126, 62), ra=(-2, -12, 1.5), la=(40, -58, 1.5), yaw=334, lean=-2, side=-2, y=-.12, wb=112)},
        canopy=((0, 14, 1), (14, 56, 8), (56, 76, 1)), hits=(18, 43),
        fly=(14, 56, [(17, (.8, 2.6, -7.4), (0, .0, -1)), *(top(f) for f in (20, 23, 27, 31, 35, 39)),
                      (43, (.2, .6, -10.2), (0, -.5, -1)), (49, (1.0, 3.4, -5.6), (.1, .7, -1))]))
    c.mark("toss1", 14)
    c.mark("catch1", 56)
    lunge = ((.5, -1.65, 0, -4), (-.55, 1.0, 0, 36))
    feet(c, (2, *FEET.values(), 0), (8, (.5, .55, 0, -40), FEET["left_foot"], 0), (10, (.5, .55, 0, -40), FEET["left_foot"], 0),
         (17, lunge[0], FEET["left_foot"], 0), (20, *lunge, 0), (24, *lunge, 0), (29, (.4, -.75, 0, 20), (-.5, .9, .8, 0), 0),
         (31, (.3, -.75, 0, 90), (.4, -.1, 1.1, 60), 0), (34, (.2, -.75, 0, 190), (.5, -.9, .9, 160), 0),
         (39, (.5, -1.3, 0, 350), (-.5, .3, 0, 380), 0), (42, (.5, -1.3, 0, 350), (-.5, .3, 0, 380), 0),
         (47, (.55, -.7, 0, 340), (-.55, .95, 0, 390), 0), (62, (.55, -.7, 0, 340), (-.55, .95, 0, 390), 0),
         (70, FEET["right_foot"][:2] + (0, 342), (-.55, .95, 0, 390), 0), (78, FEET["right_foot"][:2] + (0, 342), FEET["left_foot"][:2] + (0, 382), 0))
    return marks(c, windup=9, trail_on=12, whirl=22, trail_off=47, recover=60)


def cwave():
    """Tidal Wave: the open canopy drawn far back and heaved up through the first wave until it lifts her off the floor; she
    hangs under it one still moment, and comes down into the longest lunge with the canopy ahead like a wall, and leans on
    it a second time."""
    c = U("c", 116, {
        8: row(to=(-100, 36), ra=(-54, 20, 1.9), la=(64, -4, 1.9), yaw=-50, lean=6, side=-5, y=-.5, z=.1, wb=105),
        17: row(to=(-112, 18), ra=(-50, 8, 2.0), la=(86, 4, 2.0), yaw=-80, lean=14, side=-7, y=-.85, z=.3),
        27: row(to=(-118, 16), ra=(-52, 6, 2.0), la=(92, 8, 2.0), yaw=-88, lean=18, side=-8, y=-.96, z=.4),
        31: row(to=(-84, 15), ra=(-66, 2, 2.0), la=(92, 4, 2.0), yaw=-46, lean=18, side=-5, y=-.85, z=-.15),
        35: row(to=(-26, 17), ra=(-52, 8, 2.0), la=(116, 0, 1.9), yaw=20, lean=12, side=0, y=-.55, z=-.75),
        39: row(to=(-4, 54), ra=(-36, 46, 2.0), la=(122, -14, 1.9), yaw=34, lean=-10, side=-2, y=0, z=-.7, nod=-2),
        44: row(to=(0, 82), ra=(-24, 74, 2.0), la=(100, -20, 1.9), yaw=14, lean=-12, side=-4, y=.7, z=-.55, nod=2),
        50: row(**OVER, la=(84, -8, 2.0), yaw=-10, lean=-10, side=-5, y=1.15, z=-.4, nod=-2),
        56: row(to=(-10, 88), ra=(-22, 74, 2.0), la=(78, 2, 2.0), yaw=-24, lean=-6, side=-5, y=1.1, z=-.4),
        61: row(to=(-24, 58), ra=(-30, 52, 1.6), la=(64, 10, 1.9), yaw=-26, lean=4, side=-2, y=.4, z=-.4, nod=0),
        64: row(to=(-10, 22), ra=(-44, 22, 1.7), la=(96, 6, 1.9), yaw=12, lean=14, side=0, y=-.25, z=-.7),
        66: row(to=(-4, 9), ra=(-60, 8, 2.0), la=(132, 4, 2.0), yaw=40, lean=20, side=3, y=-.58, z=-1.0, nod=2),
        70: row(to=(-4, 8), ra=(-66, 9, 2.0), la=(132, 6, 2.0), yaw=49, lean=24, side=4, y=-.66, z=-1.2),
        77: row(to=(-10, 18), ra=(-44, 12, 1.5), la=(112, -6, 1.8), yaw=22, lean=10, side=0, y=-.48, z=-.8),
        84: row(to=(-4, 9), ra=(-64, 9, 2.0), la=(134, 4, 2.0), yaw=47, lean=22, side=4, y=-.64, z=-1.15),
        94: row(to=(-30, 52), ra=(-36, 22, 1.8), la=(110, -24, 1.8), yaw=14, lean=4, side=0, y=-.35, z=-.5, nod=0),
        106: row(to=(-114, 64), ra=(0, -10, 1.5), la=(50, -56, 1.5), yaw=-20, lean=-2, side=-2, y=-.1, z=-.05, wb=112)},
        canopy=((0, 27, 1), (36, 60, 2), (66, 108, 3)), hits=(35, 66))
    back = ((.55, .85, 0, -56), (-.55, -.8, 0, 2))
    lunge = ((.55, -1.75, 0, -6), (-.55, .95, 0, 36))
    feet(c, (2, *FEET.values(), 0), (8, FEET["right_foot"], back[1], 0), (9, FEET["right_foot"], back[1], 0), (15, *back, 0))
    # the heave steps through, the hang is in the air, the shove lands on the front foot
    feet(c, (29, *back, 0), (35, (.5, -1.0, 0, -10), (-.5, .55, 0, 20), 0), (39, (.5, -1.0, 0, -10), (-.5, .45, .1, 10), 0),
         (45, KNEE, (-.45, .4, .1, 0), 1), (57, KNEE, LONG, 1), (62, (.5, -1.5, .6, 0), (-.5, .6, .2, 0), 1), (66, *lunge, 0),
         (88, *lunge, 0), (96, FEET["right_foot"], lunge[1], 0), (98, FEET["right_foot"], lunge[1], 0), (106, *FEET.values(), 0))
    return marks(c, windup=13, trail_on=28, gather=47, trail_off=69, recover=84)


SKILLS = {"q": q, "r": r, "c": cwave, "e": e, "x": x}
LOOPS = {"idle": idle, "walk": walk}
ALL = {**LOOPS, **COMBO, **AIRS, **SKILLS}


# ---------------------------------------------------------------- measuring
def canopy_points(w, opened):
    """The umbrella as points: the shaft, and the cloth open or shut."""
    ring = np.linspace(0, 2 * pi, 24, endpoint=False)
    pts = [w.point((0, 0, z)) for z in np.linspace(1.25, -RIM_Z + .6, 12)]
    if opened:
        for k in (1, .75, .5, .25, 0):
            z = -(APEX_Z - k * (APEX_Z - RIM_Z))
            pts += [w.point((RADIUS * k * cos(a), RADIUS * k * sin(a), z)) for a in ring]
    else:
        pts += [w.point((SPINDLE * cos(a), SPINDLE * sin(a), z)) for a in ring[::3] for z in np.linspace(-2, -4.6, 8)]
    return pts


def inside(parts, pts):
    for name, grow in (("Torso", -.05), ("Head", -.05)):
        inv, size = parts[name].inv(), B.SIZES[name]
        for p in pts:
            q = inv.point(p)
            if all(abs(q[i]) < size[i] / 2 + grow for i in range(3)):
                return True
    return False


def hidden(parts, opened):
    """How much of torso and head the open canopy covers from the game camera."""
    if not opened:
        return 0.0
    a, el, d = D.VIEWS["game"]
    a, el = radians(a), radians(el)
    eye = np.array((0, -.6, 0)) + d * np.array([sin(a) * cos(el), sin(el), -cos(a) * cos(el)])
    w = parts["RW"]
    normal, centre = np.array(w.z), np.array(w.point((0, 0, -RIM_Z - .4)))
    seen = total = 0
    for name in ("Torso", "Head", "RL", "LL"):
        for x_ in (-.4, 0, .4):
            for y_ in (-.4, 0, .4):
                s = B.SIZES[name]
                p = np.array(parts[name].point((x_ * s[0], y_ * s[1], 0)))
                ray = p - eye
                den = ray @ normal
                total += 1
                if abs(den) > 1e-6:
                    t = ((centre - eye) @ normal) / den
                    if 0 < t < 1 and np.linalg.norm(eye + ray * t - centre) < RADIUS:
                        seen += 1
    return seen / total


def check():
    worst = {}
    for name, make in ALL.items():
        c = make()
        fr = c.frames()
        opened = [c.is_open(f) for f in range(len(fr))]
        held = [p["hold"]["RW"] != "N" for p in fr]
        low, at, through, cover, bends, gaps = 99, 0, [], [], [], []
        for f, p in enumerate(fr):
            w = p["RW"]
            pts = canopy_points(w, opened[f])
            here = min(q[1] for q in pts + [w.point((0, 0, -TIP)), w.point((0, 0, BUTT))])
            low, at = (here, f) if here < low else (low, at)
            if inside(p, pts):
                through.append(f)
            cover.append(hidden(p, opened[f]))
            if held[f]:
                bends.append(np.degrees(np.arccos(np.clip(np.dot(w.z, p["RA"].y), -1, 1))))
            if p["grip"] > .99:
                g = R.size(R.sub(p["LA"].point((0, B.FIST, 0)), w.point((0, 0, TWO))))
                if g > .3:
                    gaps.append((f, round(g, 2)))
        run = best = 0
        for v in cover:
            run = run + 1 if v > .7 else 0
            best = max(best, run)
        # a standing foot: how far the block ends over (+) or under the floor
        feet = [(round(p[k].point((0, -1, 0))[1] + 3, 2), f, k) for f, p in enumerate(fr) for k in ("RL", "LL")
                if c.sample(f)["ride"] == 0 and c.sample(f)[{"RL": "right_foot", "LL": "left_foot"}[k]][2] < .02]
        turns = [n for _, _, n in c.canopy]

        def fastest(get):
            d = [R.quat_angle(get(a), get(b)) for a, b in zip(fr, fr[1:])]
            return f"{max(d):.0f}@{int(np.argmax(d)) + 1}"
        speed = {k: fastest(lambda p: (p["Torso"].inv() * p[k]).quat()) for k in ("Head", "RA", "LA")}
        speed |= {k: fastest(lambda p: p[k].quat()) for k in ("RL", "LL")}
        speed["T"] = fastest(lambda p: p["Torso"].quat())
        where = np.array([np.array(p["RW"].z) for p in fr])
        d = np.degrees(np.arccos(np.clip((where[1:] * where[:-1]).sum(1), -1, 1)))
        speed["aim"] = f"{d.max():.0f}@{int(d.argmax()) + 1}"
        tips = [np.array(p["RW"].point((0, 0, -5))) for p in fr]
        still = [f for f in range(1, len(fr)) if np.linalg.norm(tips[f] - tips[f - 1]) < .015]
        print(f"{name:5} low {low:.2f}@{at} through body {len(through)} {through[:12]} hidden>70% longest {best}f "
              f"bend {min(bends):.0f}-{max(bends):.0f} spins {turns} wrist moved {c.wrist:.0f} floor tries {c.lift} "
              f"fastest {speed} dead frames {len(still)} feet {min(feet)} {max(feet)} left off {gaps[:4]}")


# ---------------------------------------------------------------- pictures
CLOTH, RIB, WOOD = (40, 158, 170), (20, 100, 118), (70, 50, 44)


def umbrella(s, w, opened):
    s.box(w * R.move(0, 0, (BUTT - TIP) / 2), (.2, .2, TIP + BUTT), WOOD)
    s.box(w * R.move(0, 0, BUTT - .15), (.34, .34, .3), (214, 160, 66))
    n = 12
    for i in range(n):
        a, b = 2 * pi * i / n, 2 * pi * (i + 1) / n
        col = CLOTH if i % 2 else (56, 178, 188)
        if i == 0:
            col = (196, 70, 84)
        if opened:
            apex = w.point((0, 0, -APEX_Z))
            mid = [w.point((1.9 * cos(k), 1.9 * sin(k), -4.5)) for k in (a, b)]
            rim = [w.point((RADIUS * cos(k), RADIUS * sin(k), -RIM_Z)) for k in (a, b)]
            s.quad(np.array([apex, mid[0], mid[1], apex]), col)
            s.quad(np.array([mid[0], rim[0], rim[1], mid[1]]), tuple(int(v * .82) for v in col))
        else:
            tip = w.point((0, 0, -5.1))
            fat = [w.point((SPINDLE * cos(k), SPINDLE * sin(k), -3.6)) for k in (a, b)]
            end = [w.point((.15 * cos(k), .15 * sin(k), -1.5)) for k in (a, b)]
            s.quad(np.array([tip, fat[0], fat[1], tip]), col)
            s.quad(np.array([fat[0], end[0], end[1], fat[1]]), tuple(int(v * .8) for v in col))


def shot(c, fr, f, view, px, label):
    s = D.Shot(px, view, look=(0, .2, 0), fov=62)
    s.floor(c.moved(f))
    s.body(fr[f], "none")
    umbrella(s, fr[f]["RW"], c.is_open(f))
    hit = f in [v for k, v in c.marks.items() if k.startswith("hit")]
    return s.done(label, hit)


# which second of the film goes with which frame of ours, and where she is in the picture (middle x, y, width of it)
A, C_ = (.375, .67, .36), (.56, .62, .40)
BESIDE = {
    "idle": (A, [(290.15, 0), (290.45, 48)]),
    "m1_1": (A, [(290.5, 0), (290.63, 4), (290.68, 8), (290.73, 12), (290.80, 15), (290.88, 18), (290.94, 21), (291.0, 28)]),
    "m1_2": (C_, [(295.5, 5), (295.55, 10), (295.56, 15), (295.60, 21), (295.63, 24), (295.72, 28), (295.84, 36)]),
    "m1_3": (C_, [(295.86, 3), (295.93, 6), (296.03, 9), (296.08, 12), (296.13, 14), (296.18, 16), (296.24, 20), (296.56, 30)]),
    "m1_4": ((.52, .6, .5), [(296.58, 0), (296.65, 5), (296.72, 13), (296.85, 18), (296.99, 22), (297.06, 26), (297.19, 32), (297.45, 38), (297.56, 44)]),
    "m1_5": (C_, [(297.85, 7), (298.0, 21), (298.03, 27), (298.08, 32), (298.14, 34), (298.2, 37), (298.6, 54), (299.0, 66), (299.3, 76)]),
    "air1": ((.5, .55, .40), [(301.3, 7), (330.83, 11), (330.92, 15), (331.01, 20), (331.1, 26), (331.28, 32), (302.5, 39)]),
    "air2": ((.48, .6, .40), [(331.38, 6), (331.47, 12), (331.56, 20), (331.65, 26), (331.74, 31), (331.92, 34), (332.02, 38), (332.2, 50), (332.5, 61)]),
    "q": ((.5, .5, .5), [(327.55, 5), (327.68, 10), (327.8, 15), (327.9, 19), (328.0, 22), (328.08, 26), (328.14, 31), (328.3, 45), (328.9, 54)]),
    "e": ((.5, .5, .40), [(304.8, 10), (304.93, 14), (304.97, 18), (305.05, 22), (331.38, 30), (305.2, 34), (305.2, 39)]),
    "x": ((.5, .5, .45), [(327.6, 8), (327.68, 16), (327.9, 44), (328.0, 50), (328.1, 55), (302.5, 85), (304.93, 118), (304.97, 124), (331.38, 147), (331.56, 151), (331.74, 154), (332.02, 162)]),
}


def beside(names=None, px=260):
    """The film over ours from the side over ours from behind."""
    for name in names or BESIDE:
        (x, y, wide), pairs = BESIDE[name]
        high = wide * 16 / 9
        c = ALL[name]()
        fr = c.frames()
        rows = [[], [], []]
        for t, f in pairs:
            ff = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(t), "-i", FILM, "-frames:v", "1", "-vf",
                                 f"crop=iw*{wide}:ih*{high}:iw*{x - wide / 2}:ih*{min(1 - high, y - high / 2)},scale={px}:{px}", "-f", "rawvideo", "-pix_fmt",
                                 "rgb24", "-"], capture_output=True, check=True).stdout
            rows[0].append(Image.frombytes("RGB", (px, px), ff))
            rows[1].append(shot(c, fr, f, "side", px, f"{name} {f}"))
            rows[2].append(shot(c, fr, f, "game", px, f"{name} {f}"))
        D.sheet([im for r in rows for im in r], len(pairs), os.path.join(OUT, f"beside_{name}.jpg"))


def film(names=None, views=("game", "side"), px=250):
    os.makedirs(OUT, exist_ok=True)
    for name in names or ALL:
        c = ALL[name]()
        fr = c.frames()
        every = 16 if name == "idle" else 4 if name == "walk" else 6 if name == "x" else 3
        for view in views:
            cells = [shot(c, fr, f, view, px, f"{name} {f}") for f in range(0, c.length + 1, every)]
            D.sheet(cells, 6, os.path.join(OUT, f"{name}_{view}.jpg"))


def chain(px=170, every=3):
    """The five hits as they cancel into each other, one strip from behind and one from the side."""
    for view in ("game", "side"):
        cells = []
        for (name, make), end in zip(COMBO.items(), CANCELS):
            c = make()
            fr = c.frames()
            cells += [shot(c, fr, f, view, px, f"{name} {f}") for f in range(0, end, every)]
        D.sheet(cells, 12, os.path.join(OUT, f"chain_{view}.jpg"))


def video(px=300):
    """The chain as it cancels, then the air attacks, then the abilities: full speed, then a quarter."""
    os.makedirs(OUT, exist_ok=True)
    plan = []
    for (name, make), end in zip(COMBO.items(), CANCELS):
        plan.append((name, make(), end))
    for name, make in {**AIRS, **SKILLS}.items():
        c = make()
        plan.append((name, c, c.length))
    cells = []
    air, skill = len(COMBO), len(COMBO) + len(AIRS)
    for name, c, end in plan:
        fr = c.frames()
        got = []
        for f in range(0, end + 1):
            pair = Image.new("RGB", (px * 2, px))
            for i, view in enumerate(("game", "side")):
                pair.paste(shot(c, fr, f, view, px, f"{name} {f} {view}"), (i * px, 0))
            got.append(pair)
        cells.append(got)
    pipe = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                             f"{px * 2}x{px}", "-r", "60", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
                             os.path.join(OUT, "preview.mp4")], stdin=subprocess.PIPE)
    for a, b in ((0, air), (air, skill), (skill, len(cells))):
        frames = [im for got in cells[a:b] for im in got]
        frames += [frames[-1]] * 30
        for slow in (1, 4):
            for im in frames:
                for _ in range(slow):
                    pipe.stdin.write(im.tobytes())
    pipe.stdin.close()
    assert pipe.wait() == 0


# ---------------------------------------------------------------- export
def block(name, c):
    raw = pack(c)
    raw.pop("travel", None)
    # the game opens the canopy on marks spread, spread2 (`open` means something else to the kit)
    raw["marks"] = {("spread" + ("" if k == "open1" else k[4:]) if k.startswith("open") else k): v
                    for k, v in raw["marks"].items()}
    text = lua(name, raw)
    if c.travels:
        last, flat = min(c.length, max(b for _, b, _ in c.travels) + 2), []
        for f in range(0, last + 1, 2):
            flat += [f, 0, -round(c.moved(f) * 1000)]
        text = text[:-4] + "\n\t\ttravel = { " + ", ".join(map(str, flat)) + " },\n\t},"
    return text


def export():
    """Every clip of the umbrella: idle, walk, the string, both air attacks and the five abilities."""
    for file, clips in (("Clips6Undra.luau", {**LOOPS, **COMBO}), ("Clips6UndraAir.luau", AIRS), ("Clips6UndraSkills.luau", SKILLS)):
        body = "\n".join(["--!strict", "-- generated by art/combat/r6/races6/umbrella_new.py export, never edited by hand: clips for the six block",
                          "-- body (client/Body6.luau). a track is flat { frame, x, y, z (studs x 1000), qx, qy, qz, qw (x 10000), ... }",
                          "return {", *(block("undra_" + n, make()) for n, make in clips.items()), "} :: { [string]: any }", ""])
        assert len(body) < 200000, (file, len(body))
        with open(os.path.join(DATA, file), "w", newline="\n") as f:
            f.write(body)
        print(file, len(body))


if __name__ == "__main__":
    if sys.argv[1] in ("film", "beside"):
        {"film": film, "beside": beside}[sys.argv[1]](sys.argv[2:])
    else:
        {"check": check, "video": video, "chain": chain, "export": export}[sys.argv[1]]()
