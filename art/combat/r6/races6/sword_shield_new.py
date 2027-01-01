"""Terran's sword and shield, a little faster and more varied (owner, 2027-01-01: 8 out of 10, keep the character).

    cd art/combat/r6; P=/mnt/e/tools/fae-py/bin/python3
    $P -B races6/sword_shield_new.py old [clips] | check [clips] | film [clips] | beside | preview | export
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
import hold6 as H
from clip6 import lua, pack
from heavy6 import way
from rigmath import CF
from terran_combo import READY, Stone
from terran_home import EDGE, HOME, REST, WEAPON

ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
OUT = os.path.join(ROOT, "art", "out", "work", "moves-2027-01-01", "sword_shield")
DATA = os.path.join(ROOT, "src", "shared", "Data")
FILES = ("Clips6Terran.luau", "Clips6TerranAir.luau", "Clips6TerranSkills.luau")
# the last commit before this script: what the owner scored
BEFORE = "9babaa1"
TIP, FLOOR = 4.3, -3.0


def text_of(file):
    return subprocess.run(["git", "-C", ROOT, "show", f"{BEFORE}:src/shared/Data/{file}"], capture_output=True, text=True,
                          check=True).stdout


class Played:
    """A clip as it is written in Data, every frame as the game puts it together."""

    def __init__(self, name, text):
        b = re.search(r"\n\t%s = \{\n(.*?)\n\t\}," % name, text, re.S).group(1)
        self.name, self.body = name, b
        self.length = int(round(float(re.search(r"length = ([\d.]+)", b).group(1)) * 60))
        self.marks = {k: round(float(v) * 60) for k, v in re.findall(r"(\w+) = ([\d.]+)", re.search(r"marks = \{(.*?)\}", b).group(1))}
        T = {k: H.track([float(x) for x in v.split(",") if x.strip()], self.length + 1)
             for k, v in re.findall(r"\n\t\t\t(\w+) = \{([^{}]*)\}", b)}
        assert not re.search(r'"N"', b), name

        def cf(k, f):
            p, m = T[k][0][f], T[k][1][f]
            return CF(tuple(p), tuple(m[:, 0]), tuple(m[:, 1]), tuple(m[:, 2]))
        self.made = []
        for f in range(self.length + 1):
            t = cf("Torso", f)
            parts = {"Torso": t, **{k: t * cf(k, f) for k in ("Head", "RA", "LA", "RL", "LL")}}
            parts["RW"], parts["LW"] = parts["RA"] * cf("RW", f), parts["LA"] * cf("LW", f)
            self.made.append(parts)

    def frames(self):
        return self.made


def old():
    out = {}
    for file in FILES:
        text = text_of(file)
        for name in re.findall(r"\n\tterran_(\w+) = \{", text):
            out[name] = Played("terran_" + name, text)
    return out


def angle(a, b):
    return float(np.degrees(np.arccos(np.clip(np.dot(R.unit(a), R.unit(b)), -1, 1))))


def inside(part, size, points):
    most = 0
    for q in points:
        loc = np.abs(np.array(part.inv().point(tuple(q))))
        most = max(most, float((np.array(size) / 2 - loc).min()))
    return most


def runs(rows, most=9):
    """[(frame, value)] as first-last:worst"""
    out = []
    for f, v in rows:
        if out and f - out[-1][1] <= 1:
            out[-1][1], out[-1][2] = f, max(out[-1][2], v, key=abs)
        else:
            out.append([f, f, v])
    return " ".join(f"{a}-{b}:{v:g}" for a, b, v in out[:most]) or "-"


def check(name, c):
    fr = c.frames()
    wrist, body, legs, under, shield, slide, wall = [], [], [], [], [], [], []
    tips = [np.array(p["RW"].point((0, 0, -TIP))) for p in fr]
    hands = [np.array(p["RW"].p) for p in fr]
    inhand, left = [], []
    for f, p in enumerate(fr):
        w = p["RW"]
        bend = angle(R.mul(w.z, -1), R.mul(p["RA"].y, -1))
        if not 19.5 <= bend <= 105.5:
            wrist.append((f, round(bend)))
        line = [w.point((0, 0, -k)) for k in np.linspace(.9, TIP, 16)]
        deep = max(inside(p[k], B.SIZES[k], line) for k in ("Torso", "Head"))
        if deep > .04:
            body.append((f, round(deep, 2)))
        deep = max(inside(p[k], B.SIZES[k], line) for k in ("RL", "LL", "LA"))
        if deep > .1:
            legs.append((f, round(deep, 2)))
        low = min(q[1] for q in line)
        if low < FLOOR - .03:
            under.append((f, round(low - FLOOR, 2)))
        grid = [p["LW"].point((x, y, z)) for x in (-.55, -.25) for y in np.linspace(-1.55, 1.7, 7) for z in np.linspace(-1.1, 1.1, 5)]
        low = min(q[1] for q in grid)
        if low < FLOOR - .05:
            shield.append((f, round(low - FLOOR, 2)))
        deep = max(inside(p[k], B.SIZES[k], grid) for k in ("Torso", "Head", "RA"))
        if deep > .12:
            wall.append((f, round(deep, 2)))
        inhand.append(p["RA"].inv() * w)
        left.append(p["LA"].inv() * p["LW"])
    for leg in ("RL", "LL"):
        was = None
        for f, p in enumerate(fr):
            sole = np.array(p[leg].point((0, -1, 0)))
            if sole[1] < FLOOR + .22 and was is not None and was[1] < FLOOR + .22:
                # a whole cm of ground a frame under a standing foot
                d = float(np.hypot(*(sole - was)[[0, 2]]))
                if d > .12:
                    slide.append((f, round(d, 2)))
            was = sole
    turn = sum(R.quat_angle(a.quat(), b.quat()) for a, b in zip(inhand, inhand[1:]))
    lturn = sum(R.quat_angle(a.quat(), b.quat()) for a, b in zip(left, left[1:]))
    print(f"{name:5} {len(fr) - 1}f  sword turns in the fist {turn:.0f} deg, shield {lturn:.0f}")
    print(f"      wrist outside {runs(wrist)} | sword in body {runs(body)} | in limbs {runs(legs)} | under floor {runs(under)}")
    print(f"      shield under floor {runs(shield)} | shield in body {runs(wall)} | feet slide {runs(slide)}")
    v = np.gradient(np.array(tips), axis=0)
    u = np.gradient(np.array([p["LW"].p for p in fr]), axis=0)
    for k, h in c.marks.items():
        if k.startswith("hit"):
            lead = []
            for g in range(max(0, h - 3), h + 2):
                w = fr[g]["RW"]
                across = np.array(v[g]) - np.array(w.z) * np.dot(v[g], w.z)
                lead.append(round(angle(across, w.y)) if np.linalg.norm(across) > .2 else "-")
            print(f"      {k} f{h} edge off the cut {lead} tip speed {[round(float(np.linalg.norm(v[g])), 1) for g in range(h - 4, h + 4)]}"
                  f" shield {[round(float(np.linalg.norm(u[g])), 1) for g in range(h - 4, h + 4)]} tip {tuple(round(float(q), 1) for q in tips[h])}")


def moved(c, f):
    return c.moved(f) if hasattr(c, "moved") else 0.


def cell(c, f, view, px, label, mark=False):
    p = c.frames()[f]
    s = D.Shot(px, view, look=(0, -.3 + max(0, p["Torso"].p[1] - .6) * .7, 0), fov=44)
    s.floor(moved(c, f))
    s.body(p, "sword_shield")
    return s.done(label, mark)


def strip(names, clips, folder, step=2, px=220):
    os.makedirs(folder, exist_ok=True)
    for name in names:
        c = clips[name]
        st = 3 if c.length > 100 else step
        hits = [v for k, v in c.marks.items() if k.startswith("hit")]
        cells = [cell(c, f, view, px, f"{name} f{f} {view}", any(-st / 2 < f - h <= st / 2 for h in hits))
                 for view in ("game", "side") for f in range(0, c.length + 1, st)]
        # both views begin on a row of their own
        n = len(cells) // 2
        fill = [cells[0].copy() for _ in range(-n % 10)]
        for im in fill:
            im.paste((60, 60, 66), (0, 0, *im.size))
        D.sheet(cells[:n] + fill + cells[n:] + fill, 10, os.path.join(folder, name + ".jpg"))


# ---------------------------------------------------------------- the weapons in the fists
def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def mat(cf):
    return np.stack([np.array(cf.x), np.array(cf.y), np.array(cf.z)], 1)


def made(p, m):
    return CF(tuple(p), tuple(m[:, 0]), tuple(m[:, 1]), tuple(m[:, 2]))


def about(axis, a):
    """Right handed, degrees."""
    x, y, z = unit(np.array(axis, float))
    c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + s * k + (1 - c) * k @ k


def edges(tip, blade, arm, first, last, cuts):
    """The sharp edge (+Y) goes first in the cuts. It is counted from the plane of arm and blade, the plane the wrist bends
    in, so as long as that angle stands still the handle does not roll in the palm."""
    n = len(blade)
    speed = np.gradient(tip, axis=0)
    down = unit(arm - blade * (arm * blade).sum(1, keepdims=True))
    side = np.cross(blade, down)
    x, y = (speed * down).sum(1), (speed * side).sum(1)
    f = np.arange(n)
    near = np.max([np.clip(np.minimum(f - h + 6, h + 4 - f) / 2, 0, 1) for h in cuts] + [0 * f], 0)
    w = np.clip(np.hypot(x, y) / 1.4, 0, 1) ** 2 * near
    goal = np.arctan2(y, x)
    c = np.radians(np.arange(-720, 721, 5))
    cost = 10 * w[:, None] * np.sin((c - goal[:, None]) / 2) ** 2
    for f, pin in ((0, first), (n - 1, last)):
        cost[f] = 400 * np.sin((c - np.arctan2(pin @ side[f], pin @ down[f])) / 2) ** 2
    cost[0] = cost[0] + 1e3 * (np.abs(c) > np.pi)
    best, back, steps = cost[0], [], range(-6, 7)
    for f in range(1, n):
        opts = []
        for j in steps:
            t = np.full_like(best, 1e9)
            t[max(j, 0):len(t) + min(j, 0)] = best[max(-j, 0):len(t) - max(j, 0)]
            opts.append(t + .035 * j * j)
        opts = np.array(opts)
        back.append(opts.argmin(0))
        best = opts.min(0) + cost[f]
    i = int(best.argmin())
    roll = [i]
    for pick in reversed(back):
        i -= steps[pick[i]]
        roll.append(i)
    a = H.blur(c[roll[::-1]], 1.2)[:, None]
    out = unit(down * np.cos(a) + side * np.sin(a))
    # exactly as the neighbours have it at both ends
    for f0, pin, go in ((0, first, 1), (n - 1, last, -1)):
        off = np.arctan2(np.cross(out[f0], pin) @ blade[f0], out[f0] @ pin)
        for k in range(8):
            f = f0 + go * k
            b = off * (1 - k / 8) ** 2
            out[f] = out[f] * np.cos(b) + np.cross(blade[f], out[f]) * np.sin(b)
    return out


def rolled_arm(axis, W, first, last, lazy=.15):
    """The arm rolls about its own length with the weapon, so that the weapon stands still in the fist."""
    n = len(axis)
    A = H.carried(axis)
    M = np.einsum("nji,njk->nik", A, W)
    c = np.arange(-720, 721, 4)
    steps = np.arange(-11, 12)
    Y = H.ry(np.radians(steps * 4.))

    def start(f, pin):
        a = np.degrees(np.arctan2(pin[:, 2] @ A[f][:, 0], pin[:, 2] @ A[f][:, 2]))
        return 50 * np.sin(np.radians(c - a) / 2) ** 2 * 400
    best = start(0, first) + 1e6 * (np.abs(c) > 180)
    back = []
    for f in range(1, n):
        # in the fist: Ry(-a) M. From a to b it turns by M0' Ry(a - b) M1
        tr = np.einsum("ji,kjl,li->k", M[f - 1], np.swapaxes(Y, 1, 2), M[f])
        turn = np.degrees(np.arccos(np.clip((tr - 1) / 2, -1, 1)))
        opts = []
        for j, g in zip(steps, turn):
            t = np.full(len(c), 1e9)
            t[max(j, 0):len(t) + min(j, 0)] = best[max(-j, 0):len(t) - max(j, 0)]
            opts.append(t + g ** 2 + lazy * (4. * j) ** 2)
        opts = np.array(opts)
        back.append(opts.argmin(0))
        best = opts.min(0)
    best = best + start(n - 1, last)
    i = int(best.argmin())
    roll = [i]
    for pick in reversed(back):
        i -= steps[pick[i]]
        roll.append(i)
    a = H.blur(c[roll[::-1]].astype(float), 1.5)
    return A @ H.ry(np.radians(a))


def stands():
    """Frame 0 of the stance, which is where every clip comes home to."""
    global STANCE
    if STANCE is None:
        STANCE = idle().frames()[0]
    return STANCE


STANCE = None


class Turned:
    """The earlier clip with the sword turned over in the fist: until now the spine looked ahead in the stance."""

    def __init__(self, name):
        was = Played("terran_" + name, text_of(FILES[0]))
        self.name, self.length, self.marks, self.loop = was.name, was.length, was.marks, True
        self.made = [{**p, "RW": p["RW"] * R.rz(np.pi)} for p in was.made]

    def frames(self):
        return self.made


def idle():
    return Turned("idle")


def walk():
    return Turned("walk")


def steady(arm, blade, low):
    """Where the blade lies almost along the arm it used to jump from one side of it to the other. It goes round slowly."""
    n = len(arm)
    ref = H.carried(-arm)
    x, z = (blade * ref[:, :, 0]).sum(1), (blade * ref[:, :, 2]).sum(1)
    bend = np.arccos(np.clip((blade * arm).sum(1), -1, 1))
    a = np.unwrap(np.arctan2(x, z))
    w = np.clip((np.degrees(bend) - 16) / 16, .01, 1) ** 2 * 8
    k = 6.
    M = np.diag(w + k * ((np.arange(n) > 0) * 1. + (np.arange(n) < n - 1)))
    i = np.arange(n - 1)
    M[i, i + 1] = M[i + 1, i] = -k
    M[0, 0] += 1e3
    M[-1, -1] += 1e3
    b = w * a
    b[0] += 1e3 * a[0]
    b[-1] += 1e3 * a[-1]
    s = np.linalg.solve(M, b)
    bend = np.maximum(bend, np.radians(low) * np.clip(np.abs(s - a) * 4, 0, 1))
    return arm * np.cos(bend)[:, None] + (ref[:, :, 0] * np.sin(s)[:, None] + ref[:, :, 2] * np.cos(s)[:, None]) * np.sin(bend)[:, None]


def held(fr, cuts, before=None, after=None, floor=0, low=22.5, high=104.):
    """Torso, legs, and where the fists are, stay as drawn. The blade keeps 20 to 105 degrees to the arm and stays over the
    floor, its edge goes first, and both arms roll so that sword and shield sit still in the fists."""
    before, after = before or stands(), after or stands()
    n = len(fr)
    T = np.array([mat(p["Torso"]) for p in fr])
    fist = np.array([p["RW"].p for p in fr])
    joint = np.array([p["Torso"].point((1.5, B.SHOULDER, 0)) for p in fr])
    arm = unit(fist - joint)
    blade = np.array([R.mul(p["RW"].z, -1) for p in fr])
    blade = steady(arm, blade, low)
    for f, wide in [(f, w) for w in (1., .6) for f in range(n)]:
        if f == 0:
            fix = np.zeros((n, 3))
        d = blade[f].copy()
        for _ in range(6):
            a = np.degrees(np.arccos(np.clip(d @ arm[f], -1, 1)))
            if not low <= a <= high:
                axis = np.cross(arm[f], d)
                d = about(axis if np.linalg.norm(axis) > 1e-4 else (0, 1, 0), np.clip(a, low, high) - a) @ d
            least = (FLOOR + .06 - fist[f][1]) / TIP
            if f >= floor and d[1] < least:
                d = unit(d * [1, 0, 1]) * np.sqrt(1 - least ** 2) + [0, least, 0]
        fix[f] = d - blade[f]
        if f == n - 1:
            blade = unit(blade + H.blur(fix, wide))
    for f0, pin, go in ((0, before, 1), (n - 1, after, -1)):
        want = T[f0] @ mat(pin["Torso"]).T @ -np.array(pin["RW"].z)
        off = want - blade[f0]
        for k in range(min(8, n)):
            blade[f0 + go * k] = unit(blade[f0 + go * k] + off * (1 - k / 8) ** 2)
    first, last = (unit(q - b * (q @ b)) for q, b in ((np.array(before["RW"].y), blade[0]), (np.array(after["RW"].y), blade[-1])))
    edge = edges(fist + blade * TIP, blade, arm, first, last, cuts)
    W = np.stack([np.cross(edge, -blade), edge, -blade], -1)
    out = [dict(p) for p in fr]
    for s, w in (("R", W), ("L", np.array([mat(p["LW"]) for p in fr]))):
        axis = np.einsum("nji,nj->ni", T, np.array([p[s + "A"].y for p in fr]))
        ends = [mat(p["Torso"]).T @ mat(p[s + "A"]) for p in (before, after)]
        A = T @ rolled_arm(unit(axis), np.swapaxes(T, 1, 2) @ w, *ends)
        for f in range(n):
            out[f][s + "A"] = made(fr[f][s + "A"].p, A[f])
            out[f][s + "W"] = made(fr[f][s + "W"].p, w[f])
    return out


# ---------------------------------------------------------------- the combo
class Blow(Stone):
    """A clip of the earlier set, only that the weapons go through held()."""
    after, cuts = None, None

    def begin(self, other, frame):
        super().begin(other, frame)
        self.after = (other, frame)
        return self

    def frames(self):
        if not getattr(self, "done", None):
            cuts = [f for k, f in self.marks.items() if k.startswith("hit")] if self.cuts is None else self.cuts
            self.done = held(super().frames(), cuts, self.after and self.after[0].frames()[self.after[1]])
        return self.done


ONCE = {}


def once(make):
    def get():
        if make.__name__ not in ONCE:
            ONCE[make.__name__] = make()
        return ONCE[make.__name__]
    get.__name__, get.__doc__ = make.__name__, make.__doc__
    return get


# when the next blow may begin, which is where it goes on from
OPEN = {"m1_1": 23, "m1_2": 24, "m1_3": 27, "m1_4": 38, "m1_5": 40}


@once
def m1_1():
    """Hew, from above: up behind the shoulder behind the shield, the front foot stamps, and all of it falls over the rim."""
    c = Blow("terran_m1_1", 42)
    c.rows[0] = {**REST, **READY}
    c.swing({
        6: dict(yaw=-70, lean=-8, side=-3, x=0.12, y=-0.5, z=0.4, arm=18, lift=46, blade=8, tilt=134, slide=0.1,
                gate=58, rise=-8, face=4, out=0.2),
        8: dict(yaw=-72, lean=-9, y=-0.55, z=0.42, arm=20, lift=54, blade=18, tilt=150),
        10: dict(yaw=-34, lean=4, y=-0.75, z=-0.1, arm=16, lift=52, blade=16, tilt=132, gate=56, face=20),
        12: dict(yaw=22, lean=20, side=0, z=-0.8, arm=2, lift=18, blade=6, tilt=44, slide=0.5),
        13: dict(yaw=44, lean=27, y=-0.85, z=-1.05, arm=-22, lift=-1, blade=4, tilt=3, slide=0.7, gate=80, rise=-10, face=88),
        14: dict(yaw=54, arm=-18, lift=-12, blade=16, tilt=-10),
        17: dict(yaw=68, lean=31, side=4, y=-0.98, z=-1.25, arm=4, lift=-28, blade=62, tilt=-12, slide=0.6,
                 gate=92, rise=-2, face=128, out=0.35),
        25: dict(yaw=70, lean=32, side=4, y=-1.07, z=-1.25, arm=6, lift=-31, blade=66, tilt=-8, slide=0.55,
                 gate=94, rise=-8, face=132, out=0.3),
        39: {**REST, **READY}}, {39: EDGE})
    c.key(5, right_foot=(1.0, 0.85, 0, -50), left_foot=(-0.85, -0.85, 0, 6))
    c.key(7, left_foot=(-0.85, -1.5, 0.45, 4))
    c.key(10, "in", left_foot=(-0.85, -2.5, 0, 0))
    c.key(10, right_foot=(1.0, 0.85, 0, -50))
    c.key(16, "out", right_foot=(0.95, 0.5, 0, -10))
    c.key(26, right_foot=(0.95, 0.5, 0, -10), left_foot=(-0.85, -2.5, 0, 0), head=(6, 0, 0))
    c.key(8, head=(-4, 0, 0))
    c.key(15, "linear", head=(8, 0, 0))
    c.guard(42, "inout")
    return c.when(windup=7, step=10, trail_on=10, hit1=13, trail_off=18, recover=25)


@once
def m1_2():
    """Gate, level: the shield, left behind on his left, is swung shut like a door with the hips and the front foot behind it."""
    c = Blow("terran_m1_2", 44).begin(m1_1(), OPEN["m1_1"])
    c.swing({
        7: dict(yaw=84, lean=14, side=5, y=-1.1, z=-0.7, arm=0, lift=-24, blade=58, tilt=-9, slide=0.4,
                gate=100, rise=-4, face=60, out=0.3),
        9: dict(yaw=58, lean=16, y=-1.05, z=-0.9, arm=-20, lift=-24, blade=20, tilt=-10, gate=88, rise=0, face=30),
        11: dict(yaw=4, lean=18, z=-1.3, arm=-24, lift=-22, blade=-45, tilt=-11, gate=60, face=10),
        13: dict(yaw=-52, lean=20, side=0, y=-0.8, z=-1.75, arm=-36, lift=-16, blade=-118, tilt=-10, slide=0.4,
                 gate=60, rise=10, face=-4, out=0.7),
        15: dict(yaw=-72, arm=-42, blade=-146, gate=56, face=-20, rise=9),
        18: dict(yaw=-80, lean=19, side=-4, y=-0.9, z=-1.8, arm=-46, lift=-6, blade=-160, tilt=-2, slide=0.5,
                 gate=56, rise=6, face=-28, out=0.65),
        26: dict(yaw=-82, lean=20, side=-4, y=-1.0, z=-1.8, arm=-46, lift=-10, blade=-162, tilt=-6, slide=0.45,
                 gate=56, rise=2, face=-30, out=0.55),
        41: {**REST, **READY}}, {41: EDGE})
    c.key(2, left_foot=(-0.85, -2.5, 0, 0), right_foot=(0.95, 0.5, 0, -10))
    c.key(6, "inout", left_foot=(-0.85, -1.7, 0.15, 10))
    c.key(9, right_foot=(0.95, 0.5, 0, -10))
    c.key(10, "in", left_foot=(-0.7, -3.1, 0, 0))
    c.key(16, "out", right_foot=(0.95, 0.0, 0, -50))
    c.key(28, right_foot=(0.95, 0.0, 0, -50), left_foot=(-0.7, -3.1, 0, 0), head=(3, 0, 0))
    c.guard(44, "inout")
    return c.when(windup=6, step=9, trail_on=9, hit1=13, trail_off=17, recover=25)


@once
def m1_3():
    """Delve, the point: the sword is drawn back level beside him, then the shield goes up over his head like a roof and the
    point goes through under it."""
    c = Blow("terran_m1_3", 49).begin(m1_2(), OPEN["m1_2"])
    c.swing({
        3: dict(blade=-122, tilt=38, arm=-36, lift=-8),
        7: dict(yaw=-76, lean=4, side=0, y=-0.95, z=-0.7, arm=-26, lift=-4, blade=-30, tilt=14, slide=0.0,
                gate=72, rise=-6, face=-4, out=0.0),
        11: dict(yaw=-80, lean=1, y=-1.05, z=-0.4, arm=-26, lift=-4, blade=0, tilt=4, slide=-0.1, gate=76, rise=0, face=2),
        13: dict(yaw=-44, lean=8, z=-1.0, arm=-46, lift=-10, blade=2, tilt=8, slide=0, gate=62, rise=22, face=10, tip=14),
        15: dict(yaw=36, lean=20, z=-1.8, arm=-40, lift=-15, blade=2, tilt=9, slide=0.4, gate=24, rise=52, face=34, tip=44),
        16: dict(yaw=58, lean=22, y=-0.95, z=-2.1, arm=-60, lift=-15, blade=2, tilt=8, slide=0.7, gate=4, rise=60, face=40, tip=56, out=0.2),
        18: dict(yaw=68, lean=24, y=-1.02, z=-2.35, arm=-70, lift=-14, tilt=9, slide=0.7, gate=-2, rise=62, face=42, tip=60, out=0.3),
        21: dict(yaw=67, lean=22, y=-0.98, z=-2.25, arm=-69, lift=-15, slide=0.6),
        28: dict(yaw=66, lean=23, y=-1.06, z=-2.2, arm=-68, lift=-18, blade=2, tilt=6, slide=0.55, gate=-2, rise=57, face=42, tip=54, out=0.2),
        37: dict(yaw=8, lean=8, y=-0.7, z=-0.6, arm=-20, lift=-14, blade=-14, tilt=36, slide=0.1, gate=8, rise=4, face=20, tip=10),
        46: {**REST, **READY}}, {46: EDGE})
    c.key(2, left_foot=(-0.7, -3.1, 0, 0), right_foot=(0.95, 0.0, 0, -50))
    c.key(5, "inout", left_foot=(-0.72, -2.5, 0.25, 0), right_foot=(0.95, 0.45, 0.2, -55))
    c.key(8, left_foot=(-0.75, -2.0, 0, 0), right_foot=(0.95, 0.9, 0, -60))
    c.key(10, "out", left_foot=(-0.75, -2.7, 0.35, 0))
    c.key(13, "in", left_foot=(-0.7, -3.5, 0, 0), right_foot=(0.95, 0.9, 0, -60))
    c.key(18, "out", right_foot=(0.9, -0.4, 0, 10))
    c.key(29, right_foot=(0.9, -0.4, 0, 10), left_foot=(-0.7, -3.5, 0, 0), head=(3, 0, 0))
    c.guard(49, "inout")
    c.cuts = ()
    return c.when(windup=8, step=13, trail_on=12, hit1=16, trail_off=19, recover=27)


@once
def m1_4():
    """Breach, a cross from below: the sword is ripped up from his left to his right, and out of that turn the shield comes
    up the other way, lying on its side, and its rim tears the guard open."""
    c = Blow("terran_m1_4", 61).begin(m1_3(), OPEN["m1_3"])
    c.swing({
        6: dict(yaw=92, lean=16, side=5, y=-1.15, z=-1.4, arm=18, lift=-16, blade=122, tilt=-10, slide=0.3,
                gate=40, rise=10, face=110, tip=10, out=0.2),
        8: dict(yaw=90, y=-1.15, arm=22, blade=130, tilt=-12, gate=60, rise=-8, face=126, tip=0),
        10: dict(yaw=52, lean=14, arm=22, lift=-10, blade=104, tilt=-7, slide=0.5),
        12: dict(yaw=-6, arm=12, lift=4, blade=30, tilt=4),
        13: dict(yaw=-28, lean=8, side=0, y=-0.8, z=-1.5, arm=2, lift=9, blade=-14, tilt=10, slide=0.7,
                 gate=50, rise=-14, face=10, bank=0),
        14: dict(yaw=-44, arm=-12, blade=-52, tilt=15),
        17: dict(yaw=-70, lean=8, side=-2, y=-0.75, z=-1.3, arm=-38, lift=20, blade=-112, tilt=22, slide=0.6,
                 gate=2, rise=-16, face=-52, tip=-14, bank=-20, out=0.1),
        19: dict(yaw=-72, lean=13, side=-2, y=-1.0, z=-1.35, arm=-42, lift=14, blade=-124, tilt=12, gate=-14, rise=-11, face=-64, tip=-18, bank=-50),
        20: dict(yaw=-66, lean=13, y=-0.98, z=-1.5, arm=-48, lift=10, blade=-126, tilt=8, gate=-20, rise=-10, face=-64, tip=-14, bank=-64, out=0.2),
        23: dict(yaw=2, lean=6, side=0, x=-0.1, y=-0.5, z=-2.1, arm=-98, lift=-6, blade=-134, tilt=-8, gate=2, rise=12, face=8, tip=6, bank=-88, out=0.7),
        24: dict(yaw=22, lean=2, gate=20, rise=27, face=42, tip=14),
        26: dict(yaw=40, lean=-4, side=4, x=-0.1, y=-0.35, z=-2.2, arm=-118, lift=-16, blade=-136, tilt=-16, slide=0.5,
                 gate=36, rise=38, face=72, tip=22, bank=-84, out=0.65),
        32: dict(yaw=42, lean=-1, y=-0.5, z=-2.15, arm=-120, lift=-20, gate=38, rise=34, face=76, out=0.5),
        38: dict(yaw=36, lean=6, side=2, y=-0.75, z=-2.0, arm=-114, lift=-22, blade=-132, tilt=-14, slide=0.4,
                 gate=36, rise=22, face=66, tip=14, bank=-66, out=0.35),
        56: {**REST, **READY}}, {56: EDGE})
    left, right = (-0.7, -3.5, 0, 0), (0.9, -0.4, 0, 10)
    c.key(2, left_foot=left, right_foot=right)
    c.key(6, "inout", left_foot=(-0.65, -2.7, 0.25, 3), right_foot=right)
    c.key(10, left_foot=(-0.6, -1.9, 0, 5), right_foot=right)
    c.key(14, "inout", right_foot=(0.95, -0.05, 0.0, -40))
    c.key(17, left_foot=(-0.6, -1.9, 0, 5), right_foot=(0.95, -0.05, 0, -40))
    c.key(19, "out", left_foot=(-0.65, -2.4, 0.5, 0))
    c.key(22, "in", left_foot=(-0.75, -3.5, 0, 10), right_foot=(0.95, -0.05, 0, -40))
    c.key(28, "out", right_foot=(0.95, -0.25, 0, -10))
    c.key(40, right_foot=(0.95, -0.25, 0, -10), left_foot=(-0.75, -3.5, 0, 10), head=(0, 0, 0))
    c.key(26, "out", head=(8, 0, 0))
    c.guard(61, "inout")
    c.cuts = (13,)
    return c.when(windup=6, trail_on=9, hit1=13, trail_off=17, step=22, hit2=23, recover=38)


@once
def m1_5():
    """Millstone, the turn: coils to the right, leaves the ground, goes round once with sword and shield out like a wheel, and
    the shield comes down in front of him with all of him behind it."""
    c = Blow("terran_m1_5", 70).begin(m1_4(), OPEN["m1_4"])
    c.swing({
        7: dict(yaw=-72, lean=8, side=-4, y=-1.1, z=-1.2, arm=-16, lift=-10, blade=-128, tilt=-4, slide=0.3,
                gate=20, rise=-8, face=-10, tip=0, out=0, bank=0),
        12: dict(yaw=-92, lean=6, y=-1.25, z=-0.9, arm=-14, lift=-8, blade=-138, tilt=-6, gate=14, rise=-10, face=-14),
        15: dict(yaw=-34, lean=0, side=0, y=-0.45, arm=-26, lift=0, blade=-84, tilt=0, slide=0.6, gate=50, rise=4, face=60, out=0.4),
        18: dict(yaw=72, y=0.3, z=-1.0, arm=-40, lift=3, blade=10, gate=58, rise=14, face=166),
        22: dict(yaw=224, lean=0, y=0.35, z=-1.2, arm=-60, lift=6, blade=144, tilt=4, slide=0.6, gate=62, rise=34, face=318, out=0.5),
        25: dict(yaw=340, lean=30, side=0, y=-0.85, z=-1.6, arm=-82, lift=16, blade=240, tilt=18, gate=32, rise=-20, face=384, out=0.65),
        28: dict(yaw=368, lean=36, y=-1.05, z=-1.75, arm=-94, lift=26, blade=252, tilt=30, gate=14, rise=-17, face=396, out=0.5),
        32: dict(yaw=366, lean=32, y=-0.92, lift=22, tilt=26, rise=-14),
        42: dict(yaw=368, lean=36, y=-1.06, z=-1.7, arm=-96, lift=16, blade=254, tilt=18, gate=14, rise=-17, face=396, out=0.45),
        65: {**REST, **READY, "yaw": 330, "blade": 330, "face": 368}}, {65: EDGE})
    c.key(2, right_foot=(0.95, -0.25, 0, -10), left_foot=(-0.75, -3.5, 0, 10))
    c.key(6, "inout", right_foot=(0.95, -0.25, 0, -30), left_foot=(-0.8, -2.7, 0.25, 5))
    c.key(10, right_foot=(1.0, -0.2, 0, -50), left_foot=(-0.85, -1.9, 0, 0))
    c.key(13, right_foot=(1.0, -0.2, 0, -50), left_foot=(-0.85, -1.9, 0, 0), ride=0)
    c.key(14, right_foot=(1.0, -0.2, 0.25, -50), left_foot=(-0.85, -1.9, 0.25, 0), ride=0)
    c.key(17, "inout", ride=1, right_foot=(1.0, -0.1, 0.5, 0), left_foot=(-1.0, 0.1, 0.5, 0))
    c.key(21, ride=1, right_foot=(0.95, 0.3, 0.75, 0), left_foot=(-0.95, -0.4, 0.85, 0))
    c.key(25, "in", ride=0, left_foot=(-0.9, -2.7, 0, 0), right_foot=(0.95, 0.5, 0, -20))
    c.key(44, left_foot=(-0.9, -2.7, 0, 0), right_foot=(0.95, 0.5, 0, -20), head=(12, 0, 0))
    c.guard(70, "inout", turns=1)
    return c.when(windup=10, trail_on=12, hit1=25, step=25, trail_off=29, recover=40)


# ---------------------------------------------------------------- the air and the abilities, only put right
def mixed(a, b, w):
    return R.from_quat(R.slerp(a.quat(), b.quat(), w), R.add(R.mul(a.p, 1 - w), R.mul(b.p, w)))


def moved_fist(p, side, goal):
    """The same frame with one fist somewhere else, seen from the root. What it holds keeps its way."""
    p = dict(p)
    block, fist, _ = B.arm(p["Torso"], side, p[side + "W"].at(tuple(goal)))
    p[side + "A"], p[side + "W"] = block, fist
    return p


def low_rim(p):
    return min(p["LW"].point((x, y, z))[1] for x in (-.55, -.25) for y in (-1.55, 1.7) for z in (-1.1, 1.1))


class Kept:
    """A clip as it was, its weapons through held(). home: frames in which the body comes out of the stance and goes back
    to it. rim: how deep the shield may go into the floor. out: (from, to, studs) the shield further out and to his left."""

    def __init__(self, name, cuts=(), home=None, rim=None, out=None, floor=999, legs=True, before=None):
        was = EARLIER()[name]
        self.name, self.length, self.marks, self.loop = was.name, was.length, was.marks, False
        fr = [dict(p) for p in was.made]
        n = self.length
        if home:
            s = stands()
            for f, p in enumerate(fr):
                w = max(np.clip(1 - f / home[0], 0, 1) if home[0] else 0, np.clip((f - home[1]) / (n - home[1]), 0, 1))
                w = float(w * w * (3 - 2 * w))
                if w <= 0:
                    continue
                q = {k: mixed(p[k], s[k], w) for k in ("Torso", "RW", "LW")}
                for k in ("Head", "RL", "LL"):
                    a, b = p["Torso"].inv() * p[k], s["Torso"].inv() * s[k]
                    q[k] = q["Torso"] * (mixed(a, b, w) if legs or k == "Head" else a)
                for side in "RL":
                    q[side + "A"] = p[side + "A"]
                    q = moved_fist(q, side, q["Torso"].point(R.add(R.mul(p["Torso"].inv().point(p[side + "W"].p), 1 - w),
                                                                   R.mul(s["Torso"].inv().point(s[side + "W"].p), w))))
                fr[f] = q
        if out:
            a, b, far = out
            for f in range(a, b + 1):
                k = min(1, (f - a) / 3, (b - f) / 3)
                t = fr[f]["Torso"]
                fr[f] = moved_fist(fr[f], "L", R.add(fr[f]["LW"].p, R.add(R.mul(t.x, -far * k), R.mul(t.z, -far * k))))
        if rim is not None:
            for _ in range(3):
                need = np.array([max(0, FLOOR - rim - low_rim(p)) if p["Torso"].p[1] < .3 else 0 for p in fr])
                wide = np.array([need[max(0, f - 1):f + 2].max() for f in range(n + 1)])
                need = H.blur(wide, 1.)
                fr = [moved_fist(p, "L", R.add(p["LW"].p, (0, float(u), 0))) if u > .01 else p for p, u in zip(fr, need)]
        self.made = held(fr, cuts, before and before[0].made[before[1]], floor=floor)

    def frames(self):
        return self.made


def EARLIER(kept={}):
    if not kept:
        kept.update(old())
    return kept


@once
def air1():
    return Kept("air1", (16,), (4, 30), out=(5, 16, 1.), legs=False)


@once
def air2():
    return Kept("air2", (30,), (0, 54), rim=.1, floor=27, before=(air1(), 22))


def ability(name, cuts, floor=999):
    def make():
        return Kept(name, cuts, floor=floor)
    make.__name__ = name
    return once(make)


AIRS = {"air1": air1, "air2": air2}
SKILLS = {"q": ability("q", ()), "e": ability("e", (40,)), "r": ability("r", (38,)), "c": ability("c", ()), "x": ability("x", (156,), 150)}
LOOPS = {"idle": idle, "walk": walk}
COMBO = {"m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
ALL = {**LOOPS, **COMBO, **AIRS, **SKILLS}



# ---------------------------------------------------------------- pictures and the files of the game
PAIRS = {  # the same moments of the earlier and the new clip: wind-up, on the way, the blow, after it, the next one may begin
    "m1_1": ((0, 0), (6, 5), (10, 8), (12, 10), (14, 12), (15, 13), (19, 17), (26, 23)),
    "m1_2": ((3, 3), (8, 7), (11, 9), (13, 11), (15, 13), (17, 15), (20, 18), (28, 24)),
    "m1_3": ((3, 3), (8, 7), (13, 11), (15, 13), (17, 15), (18, 16), (22, 19), (31, 27)),
    "m1_4": ((8, 7), (13, 11), (15, 13), (19, 17), (23, 20), (26, 23), (30, 26), (43, 38)),
    "m1_5": ((8, 7), (14, 12), (18, 15), (21, 18), (25, 22), (28, 25), (34, 30), (46, 40))}
SAY = {"m1_1": "1 Hew", "m1_2": "2 Gate", "m1_3": "3 Delve", "m1_4": "4 Breach", "m1_5": "5 Millstone"}


def beside():
    was, cells = old(), []
    for name, pairs in PAIRS.items():
        new = ALL[name]()
        for view in ("game", "side"):
            cells += [cell(was[name], a, view, 220, f"OLD {SAY[name]} f{a}", a in [v for k, v in was[name].marks.items() if k[:3] == "hit"]) for a, _ in pairs]
            cells += [cell(new, b, view, 220, f"NEW {SAY[name]} f{b}", b in [v for k, v in new.marks.items() if k[:3] == "hit"]) for _, b in pairs]
    D.sheet(cells, 8, os.path.join(OUT, "old_beside_new.jpg"))


PICKED = {}


def shot(job):
    i, parts, folder = job
    from PIL import Image
    im = Image.new("RGB", (540 * len(parts), 540))
    for k, (which, name, f, view, label) in enumerate(parts):
        if which not in PICKED:
            PICKED[which] = old() if which == "old" else {n: make() for n, make in ALL.items()}
        im.paste(cell(PICKED[which][name], f, view, 540, label).convert("RGB"), (540 * k, 0))
    im.save(os.path.join(folder, f"{i:05d}.png"))


def chain(opens, which, clips):
    """The five blows one after the other as fast as they may be clicked, then home."""
    out = [(which, "idle", f, "") for f in range(20)]
    for n in ("m1_1", "m1_2", "m1_3", "m1_4"):
        out += [(which, n, f, SAY[n]) for f in range(opens[n])]
    return out + [(which, "m1_5", f, SAY["m1_5"]) for f in range(clips["m1_5"].length + 1)]


def preview():
    import multiprocessing
    import tempfile
    was, now = old(), {n: make() for n, make in ALL.items()}
    a = chain({"m1_1": 26, "m1_2": 28, "m1_3": 31, "m1_4": 43}, "old", was)
    b = chain(OPEN, "new", now)
    jobs = []
    for f in range(max(len(a), len(b))):
        jobs.append([(w, n, g, "game", f"{w.upper()} {s}") for w, n, g, s in (a[min(f, len(a) - 1)], b[min(f, len(b) - 1)])])
    both = [[(w, n, g, v, s if v == "game" else "side") for v in ("game", "side")] for w, n, g, s in b]
    jobs += both + [j for j in both for _ in range(3)]
    for n in ("air1", "air2", "q", "e", "r", "c", "x"):
        jobs += [[("new", n, f, v, n if v == "game" else "side") for v in ("game", "side")] for f in range(now[n].length + 1)]
    with tempfile.TemporaryDirectory() as folder:
        with multiprocessing.Pool(6) as pool:
            pool.map(shot, [(i, j, folder) for i, j in enumerate(jobs)], 20)
        out = os.path.join(OUT, "preview.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "60", "-i", os.path.join(folder, "%05d.png"), "-c:v", "libx264",
                        "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], check=True)
    print(out, len(jobs), "frames")


class Written:
    def __init__(self, c):
        self.length, self.marks, self.weapon, self.loop = c.length, c.marks, WEAPON, bool(getattr(c, "loop", False))
        self.made = [{**p, "hold": {"RW": "R", "LW": "L"}, "grip": 0, "grip_at": 0.8} for p in c.frames()]

    def frames(self):
        return self.made


def export():
    head = ("--!strict\n-- generated by art/combat/r6/races6/sword_shield_new.py export, never edited by hand: clips for the six\n"
            "-- block body (client/Body6.luau). a track is flat { frame, x, y, z (studs x 1000), qx, qy, qz, qw (x 10000), ... }\n")
    for file, clips in zip(FILES, ({**LOOPS, **COMBO}, AIRS, SKILLS)):
        text = head + "return {\n" + "\n".join(lua("terran_" + n, pack(Written(make()))) for n, make in clips.items()) + "\n} :: { [string]: any }\n"
        assert len(text) < 200000, (file, len(text))
        with open(os.path.join(DATA, file), "w", newline="\n") as out:
            out.write(text)
        print(file, len(text))


if __name__ == "__main__":
    what, names = sys.argv[1], sys.argv[2:]
    if what == "old":
        was = old()
        for n in names or list(was):
            check(n, was[n])
        strip(names or list(was), was, os.path.join(OUT, "old"))
    elif what in ("check", "film"):
        every = {n: make() for n, make in ALL.items() if not names or n in names}
        for n, c in every.items():
            check(n, c)
        if what == "film":
            strip(list(every), every, OUT)
    else:
        {"beside": beside, "preview": preview, "export": export}[what]()
