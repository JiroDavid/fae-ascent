"""Forgekin's war hammer: the weight of the head throws the body (owner, 2027-01-01). Second pass.

    cd art/combat/r6; P=/mnt/e/tools/fae-py/bin/python3
    $P -B races6/hammer_new.py check | film [clips] | beside | preview | export | skills

Reference: art/out/work/moves-2027-01-01/hammer.md and the short itself. A row of a clip says
    to=(az, el)         where the head points over the floor: az from where he faces, + to his left, and it keeps counting;
                        el up, past 90 it is over the top and behind him, and it counts on round a wheel
    arm=(az, el, far)   the right arm as the torso has it: + to the left, up, and how far the fist is from the shoulder
    body=(yaw, lean, side)   hips=(x, y, z)   tumble: a somersault forward   nod: + looks up
    air=(rx, rz, rl, lx, lz, ll)   the feet as the torso has them, when ride is 1
    pivot=(w, x, y, ahead)   w 1: the body is hung on that point of the haft (ps studs from the fist), and orbits it
    dig: how far a slam may bite into the floor
The left hand slides along the haft to where it reaches. The wrist keeps 20 to 105 degrees to the arm: the arm gives way,
the head stays on its path. Right after a hit everything shakes and stands still.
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
import hold6 as H
import katana_two as K
from clip6 import Six, corners, low
from rigmath import CF

OUT = os.path.join(HERE, "..", "..", "..", "out", "work", "moves-2027-01-01", "hammer")
DATA = os.path.join(HERE, "..", "..", "..", "..", "src", "shared", "Data")
FILM = "/mnt/e/Roblox Games/anime-refs/2027-01-01/hammer/short.webm"

# the fae head: from the right fist to its middle, half sizes (thickness, strike axis, along the haft), the butt
AT, HALF, BUTT = 4.9, (0.85, 1.82, 0.68), 1.4
FLOOR = -3.0
BEND = (21.0, 104.0)
IRON, GOLD, DARK = (150, 156, 170), (214, 160, 66), (74, 54, 44)
D.WEAPONS["hammer"] = [((1.7, 3.65, 1.35), (0, -0.15, -AT), IRON), ((1.86, 0.35, 1.5), (0, 1.35, -AT), GOLD),
                       ((1.86, 0.35, 1.5), (0, -1.65, -AT), GOLD), ((0.45, 0.45, 6.6), (0, 0, -1.9), DARK),
                       ((0.62, 0.62, 0.4), (0, 0, BUTT - 0.2), GOLD), ((0.7, 0.7, 0.5), (0, 0, -3.9), GOLD)]

PACK = dict(to=("az", "el"), arm=("aaz", "ael", "far"), body=("yaw", "lean", "side"), hips=("x", "y", "z"),
            air=("rx", "rz", "rl", "lx", "lz", "ll"), pivot=("w", "px", "py", "pz"), free=("faz", "fel", "ffar"))
BASE = dict(az=-80.0, el=-13.0, aaz=24.0, ael=-54.0, far=1.65, yaw=-22.0, lean=10.0, side=0.0, x=0.0, y=-0.55, z=0.0, tumble=0.0,
            ride=0.0, nod=0.0, grip=1.0, gat=1.0, dig=0.0, w=0.0, px=0.0, py=0.0, pz=4.0, ps=AT,
            rx=0.6, rz=-0.3, rl=1.0, lx=-0.6, lz=0.3, ll=0.6, faz=60.0, fel=-30.0, ffar=1.5, stand=0.0)
RF, LF = (1.15, 0.6, -34.0), (-0.95, -0.8, 8.0)


def norm(v):
    return v / max(float(np.linalg.norm(v)), 1e-9)


def away(az, el):
    a, e = np.radians(az), np.radians(el)
    return np.array((-np.sin(a) * np.cos(e), np.sin(e), -np.cos(a) * np.cos(e)))


def turn_flat(az):
    return away(az, 0)


def row(**more):
    """A row with its groups taken apart."""
    out = {}
    for k, v in more.items():
        if k in PACK:
            out.update(zip(PACK[k], v))
        else:
            out[k] = v
    return out


def ball(n):
    i = np.arange(n) + 0.5
    y, a = 1 - 2 * i / n, np.pi * (1 + 5 ** 0.5) * i
    r = np.sqrt(1 - y * y)
    return np.stack([r * np.cos(a), y, r * np.sin(a)], 1)


DIRS = ball(420)


class Heft(Six):
    """rows {frame: fields}. steps: (foot, from, to, (x, z at landing seen from the root, turn), lift). slams: frames that are
    fallen into, faster and faster. face: (from, to) the head stands square on its face. stuck: the pivot is a place on the
    floor, not one that goes along with him."""

    def __init__(self, name, length, rows, steps=(), travel=(), hits=(), slams=(), after=None, loop=False, marks=(),
                 home=None, feet=None, holds=(), face=(), stuck=False, jolts=None, drop=1.9):
        super().__init__("forgekin_" + name, "hammer", length, None, loop=loop)
        self.travels, self.steps, self.slams, self.walkfeet = list(travel), list(steps), set(slams), feet
        self.face, self.stuck, self.drop = list(face), stuck, drop
        start, self.feet0 = dict(BASE), (RF, LF)
        rows = {f: v if f == "flip" else row(**v) for f, v in rows.items()}
        before = None
        if after:
            clip, frame = after
            clip.frames()
            start = dict(clip.seen[frame])
            shift = {"yaw": -360 * np.floor((start["yaw"] + 90) / 360), "tumble": -360 * round(start["tumble"] / 360)}
            shift["az"] = shift["yaw"]
            first = min(f for f, v in rows.items() if f != "flip" and f > 0 and "el" in v)
            flip = rows.get("flip")
            e = 180 - start["el"] if flip else start["el"]
            want = rows.get(0, {}).pop("el", e)
            turns = 360 * round((want - e) / 360)
            before = {}
            for back in (4, 2, 0):
                v = dict(clip.seen[max(0, frame - back)])
                for k, s in shift.items():
                    v[k] += s
                if flip:
                    v["az"], v["el"] = v["az"] - 180, 180 - v["el"]
                v["el"] += turns
                before[-back] = v
            start = before[0]
            self.feet0 = tuple((x, z, t) for x, z, t in clip.soles[frame])
        keys = {f: dict(v) for f, v in rows.items() if f != "flip"}
        keys[0] = {**start, **keys.get(0, {})}
        if home is not None:
            keys[length] = {**BASE, **row(**home)}
        self.rows, self.before = keys, before
        self.num = {n: self.track(n, length) for n in BASE}
        for a, b, *deep in holds:
            # a held pose is never still: he heaves for breath on the haft and the head shifts under it
            f = np.arange(length + 1.0)
            k = (deep or (1.0,))[0] * np.clip(np.minimum(f - a, b - f) / 8, 0, 1)
            wave = np.sin(2 * np.pi * (f - a) / 32)
            self.num["y"] += -0.26 * k * wave
            self.num["lean"] += 7.5 * k * np.sin(2 * np.pi * (f - a) / 32 - 0.8)
            self.num["el"] += 1.5 * k * np.sin(2 * np.pi * (f - a) / 32 - 1.6)
            self.num["nod"] += 7 * k * wave
        for h in hits if jolts is None else jolts:
            # the blow runs back up the haft into him: two quick shakes, dead after nine frames
            f = np.arange(length + 1.0) - h
            big = 1.0 if h in self.slams else 0.6
            ring = np.where(f > 0, np.exp(-np.maximum(f, 0) / 3.2) * np.sin(f * 2 * np.pi / 4.4), 0) * big
            self.num["y"] += 0.3 * ring
            self.num["lean"] -= 7 * ring
            self.num["side"] += 4 * ring
            self.num["nod"] -= 14 * ring
        for i, h in enumerate(hits):
            self.mark(f"hit{i + 1}", h)
        for k, f in dict(marks).items():
            self.mark(k, f)

    def track(self, n, length):
        keys = sorted((f, v[n]) for f, v in self.rows.items() if n in v)
        pad = 0
        if self.before:
            pad = 4
            keys = [(f, v[n]) for f, v in sorted(self.before.items()) if f < 0] + keys
        out = K.pchip([(f + pad, v) for f, v in keys], length + pad)[pad:]
        for (a, p), (b, q) in zip(keys, keys[1:]):
            if b in self.slams and a >= 0:
                x = np.linspace(0, 1, b - a + 1)
                out[a:b + 1] = p + (q - p) * x ** self.drop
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

    def torso(self, v):
        t = R.motion((v["x"], v["y"], v["z"], -v["lean"], v["yaw"], v["side"]))
        if v["tumble"]:
            turn = R.ry(np.radians(v["yaw"])) * R.rx(-np.radians(v["tumble"])) * R.ry(-np.radians(v["yaw"]))
            t = (turn * t.rot()).at(t.p)
        return t

    def solve_hands(self, torso, blade):
        """Where the right arm goes, frame by frame: as near to the keyed arm as both hands on the haft, the wrist and the
        body in the way allow. Everything as the torso has it."""
        most, least = B.REACH + B.SLIDE[1] - 0.05, B.REACH + B.SLIDE[0] + 0.1
        rs, ls = np.array((1.5, B.SHOULDER, 0)), np.array((-1.5, B.SHOULDER, 0))
        n = len(torso)
        slide, along = np.linspace(0.4, 1.3, 10), np.linspace(-BUTT, 4.2, 15)
        spots, costs, want = [], [], np.zeros((n, 3))
        for f, (t, v) in enumerate(zip(torso, self.seen)):
            d = np.array(t.back(tuple(blade[f])))
            want[f] = rs + away(v["aaz"], v["ael"]) * min(most, max(least, v["far"]))
            p = np.concatenate([want[f][None], rs + DIRS[:, None, :].repeat(4, 1).reshape(-1, 3) * np.tile(np.linspace(1.35, most, 4), len(DIRS))[:, None]])
            arm = (p - rs) / np.linalg.norm(p - rs, axis=1, keepdims=True)
            bend = np.degrees(np.arccos(np.clip(arm @ d, -1, 1)))
            cost = ((p - want[f]) ** 2).sum(1) + (np.maximum(0, np.maximum(bend - BEND[1], BEND[0] - bend)) / 4) ** 2
            left = p[:, None] - d * slide[:, None] - ls
            size = np.linalg.norm(left, axis=2)
            miss = np.maximum(0, size - most) + np.maximum(0, least - 0.1 - size)
            cost += min(1, v["grip"]) * (60 * miss ** 2 + 0.15 * (slide - v["gat"]) ** 2).min(1)
            # the haft does not go through him
            q = p[:, None] + d * along[:, None]
            box = np.minimum(1.15 - np.abs(q[..., 0]), np.minimum(1.1 - np.abs(q[..., 1]), 0.68 - np.abs(q[..., 2])))
            top = np.minimum(0.75 - np.abs(q[..., 0]), np.minimum(0.8 - np.abs(q[..., 1] - 1.6), 0.75 - np.abs(q[..., 2])))
            cost += 25 * np.maximum(0, np.maximum(box, top)).max(1) ** 2
            best = np.argsort(cost)[:160]
            spots.append(p[best])
            costs.append(cost[best])
        # the way through the frames that costs least
        total, back = costs[0], []
        for f in range(1, n):
            far = ((spots[f][:, None] - spots[f - 1][None]) ** 2).sum(2)
            # the arm may only be as fast as the keyed one and a little more
            move = total[None] + 3.0 * far
            back.append(move.argmin(1))
            total = move.min(1) + costs[f]
        i, pick = int(total.argmin()), []
        for f in range(n - 1, -1, -1):
            pick.append(spots[f][i])
            if f:
                i = back[f - 1][i]
        place = H.blur(np.array(pick[::-1]), 1.2)
        off = place - rs
        size = np.linalg.norm(off, axis=1, keepdims=True)
        place = rs + off / size * np.clip(size, least, most)
        gat, short = np.zeros(n), np.zeros(n)
        for f, (t, v) in enumerate(zip(torso, self.seen)):
            d = np.array(t.back(tuple(blade[f])))
            fine = np.linspace(0.35, 1.35, 41)
            size = np.linalg.norm(place[f] - d * fine[:, None] - ls, axis=1)
            miss = np.maximum(0, size - most - 0.05)
            k = int((miss + 0.05 * (fine - v["gat"]) ** 2).argmin())
            gat[f], short[f] = fine[k], miss[k]
        return place, gat, short

    def frames(self):
        if getattr(self, "made", None):
            return self.made
        n = self.length
        self.seen = [{k: float(self.num[k][f]) for k in BASE} for f in range(n + 1)]
        torso = [self.torso(v) for v in self.seen]
        blade = np.array([away(v["az"], v["el"]) for v in self.seen])
        edge = None
        for again in range(3):
            arm, gat, short = self.solve_hands(torso, blade)
            place = np.array([t.point(tuple(a)) for t, a in zip(torso, arm)])
            for f, v in enumerate(self.seen):
                if v["w"] > 0:
                    goal = np.array((v["px"], v["py"], -v["pz"] + (self.moved(f) if self.stuck else 0)))
                    off = (goal - (place[f] + blade[f] * v["ps"])) * min(1, v["w"])
                    torso[f] = torso[f].at(tuple(np.array(torso[f].p) + off))
                    place[f] += off
            # in the air nothing has a corner in its path
            was = np.array([x.p for x in torso])
            way = was - np.array([[0, 0, self.moved(f)] for f in range(n + 1)])
            loose = np.array([v["ride"] * (1 - v["w"] if self.stuck else 1) for v in self.seen])
            for h in self.slams:
                loose[max(0, h - 5):h + 2] *= 0
            loose = np.clip(H.blur(loose[:, None], 1.2)[:, 0] * 1.3 - 0.15, 0, 1)
            off = (H.blur(way, 2.2) - way) * loose[:, None]
            torso = [x.at(tuple(p)) for x, p in zip(torso, was + off)]
            place = place + off
            edge = self.edges(place, blade)
            # hung on the haft he goes up with it where the head would be in the floor
            up = np.array([self.under(place[f], blade[f], edge[f], self.seen[f]["dig"]) * min(1, self.seen[f]["w"]) for f in range(n + 1)])
            up = np.maximum(0, H.blur(np.maximum(up, 0)[:, None], 1.5)[:, 0])
            for f in np.nonzero(up > 1e-3)[0]:
                torso[f] = torso[f].at(tuple(np.array(torso[f].p) + [0, up[f], 0]))
                place[f, 1] += up[f]
            if not self.sunk(place, blade, edge):
                break
            blade = np.array([norm(b) for b in blade])
        hold = np.array([v["grip"] * min(1, max(0, (0.6 - s) / 0.3)) for v, s in zip(self.seen, short)])
        soft = np.array([np.mean(hold[max(0, f - 2):f + 3]) for f in range(n + 1)])
        gat = H.blur(gat[:, None], 2)[:, 0]

        out, self.soles, self.misses = [], [], []
        before = {}
        for f, (v, t) in enumerate(zip(self.seen, torso)):
            parts = {"Torso": t}
            pose = {"ride": v["ride"], "gaze": max(0, 1 - v["ride"]), "head": (v["nod"], 0, 0)}
            parts["Head"] = B.head(t, pose)
            z = -blade[f]
            y = norm(edge[f] - z * (edge[f] @ z))
            held = CF(tuple(place[f]), tuple(np.cross(y, z)), tuple(y), tuple(z))
            block, held, _ = B.arm(t, "R", held, before.get("R"))
            before["R"] = t.inv() * block
            parts["RA"], parts["RW"] = block, held
            free = np.array(t.point(tuple(np.array((-1.5, B.SHOULDER, 0)) + away(v["faz"], v["fel"]) * v["ffar"])))
            on = np.array(held.point((0, 0, float(gat[f]))))
            goal = free * (1 - soft[f]) + on * soft[f]
            block, lw, _ = B.arm(t, "L", R.grasp(tuple(goal), tuple(blade[f]), (0, -1, 0)), before.get("L"))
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
        self.blade, self.made = blade, out
        return out

    @staticmethod
    def under(place, blade, edge, dig=0.0):
        """How far the lowest corner of the head is under the floor."""
        z = -blade
        y = norm(edge - z * (edge @ z))
        x = np.cross(y, z)
        at = place + blade * AT - y * 0.15
        return FLOOR - dig - (at[1] - sum(abs(a[1]) * h for a, h in zip((x, y, z), HALF)))

    def sunk(self, place, blade, edge):
        """The head may not be lower than the floor, less what a slam digs: the haft tips up until it is not."""
        done = False
        lift = np.zeros(len(blade))
        for f in range(len(blade)):
            b = blade[f].copy()
            if abs(b[1]) > 0.9:
                continue
            for _ in range(8):
                under = self.under(place[f], b, edge[f], self.seen[f]["dig"])
                if under <= 0.02:
                    break
                up = min(0.98, b[1] + under / AT)
                b = norm(b * [1, 0, 1]) * np.sqrt(1 - up * up) + [0, up, 0]
                done = True
            lift[f] = b[1] - blade[f][1]
        soft = np.maximum(lift, H.blur(lift[:, None], 1.5)[:, 0])
        for f in np.nonzero(soft > 1e-4)[0]:
            up = min(0.98, blade[f][1] + soft[f])
            blade[f] = norm(blade[f] * [1, 0, 1]) * np.sqrt(1 - up * up) + [0, up, 0]
        return done

    def edges(self, place, blade):
        """The strike face: first where the head flies, square on the floor where it stands, slow to turn in between."""
        n = len(place)
        way = place + blade * AT
        way = way - np.array([[0, 0, self.moved(f)] for f in range(n)])
        speed = np.gradient(way, axis=0)
        ref = H.carried(blade)
        down, side = ref[:, :, 0], ref[:, :, 2]
        x, y = (speed * down).sum(1), (speed * side).sum(1)
        w = np.clip(np.hypot(x, y) / 2.2, 0, 1) ** 2
        goal = np.arctan2(y, x)
        # a head that stands on the floor stands square on its face
        high = way[:, 1] - FLOOR
        rest = np.clip(1.3 - np.hypot(x, y) / 0.5, 0, 1) * np.clip((3.2 - high) / 0.6, 0, 1) * (np.abs(blade[:, 1]) < 0.6)
        stand = np.maximum(H.blur(rest[:, None], 1.5)[:, 0], [v["stand"] for v in self.seen])
        floor = np.arctan2(-side[:, 1], -down[:, 1])
        for a, b, *to in self.face:
            stand[a:b + 1] = 1
            if to:
                v = np.array([turn_flat(to[0] + self.seen[f]["yaw"]) for f in range(n)])
                floor[a:b + 1] = np.arctan2((side * v).sum(1), (down * v).sum(1))[a:b + 1]
        w = w * (1 - stand)
        c = np.radians(np.arange(-720, 721, 5))
        cost = 8 * w[:, None] * np.sin((c - goal[:, None]) / 2) ** 2 + 30 * stand[:, None] * np.sin((c - floor[:, None]) / 2) ** 2
        best, back, steps = cost[0].copy(), [], range(-4, 5)
        for f in range(1, n):
            opts = []
            for j in steps:
                t = np.full_like(best, 1e9)
                t[max(j, 0):len(t) + min(j, 0)] = best[max(-j, 0):len(t) - max(j, 0)]
                opts.append(t + .06 * j * j)
            opts = np.array(opts)
            back.append(opts.argmin(0))
            best = opts.min(0) + cost[f]
        i = int(best.argmin())
        roll = [i]
        for pick in reversed(back):
            i -= steps[pick[i]]
            roll.append(i)
        a = H.blur(c[roll[::-1]][:, None], 1.5)
        return np.array([norm(v) for v in down * np.cos(a) + side * np.sin(a)])


def step(foot, a, b, x, z, turn, lift):
    return (foot, a, b, (x, z, turn), lift)


TUCK = (0.55, -0.9, 1.7, -0.55, -0.6, 1.5)
TRAIL = (0.55, 1.1, 0.5, -0.55, 0.7, 0.3)
SPLIT = (0.7, 1.3, 0.9, -0.7, -0.9, 0.9)


KICK = (0.6, 0.0, 0.1, -1.5, 1.7, 1.6)
# hung from the haft: one leg long behind, the other knee drawn up
HANG = (1.5, 1.4, 0.3, -0.9, -1.0, 1.8)
HANG_L = (0.9, -1.0, 1.8, -1.5, 1.4, 0.3)


# ---------------------------------------------------------------- guard and carry
def idle():
    """The head stands on the floor, he hangs on the haft and breathes, then hefts it and lets it drop back."""
    n = 192
    rows = {}
    for f in range(0, n + 1, 6):
        a = 2 * np.pi * f / n
        breath, shift = np.sin(2 * a), np.sin(a)
        rows[f] = dict(y=-0.55 + 0.08 * breath, x=0.1 * shift, yaw=-22 + 4 * np.sin(a - 0.5), lean=10 - 3 * breath,
                       nod=-3 * breath, stand=1)
    for f, up, yaw, y, lean in ((96, 0, 0, 0, 0), (112, -1, 6, -0.3, 8), (130, 24, -14, 0.12, -12), (144, 21, -11, 0.05, -9),
                                (156, -1, 4, -0.35, 8), (162, 2, 2, -0.2, 4), (168, -1, 1, -0.28, 5), (178, 0, 0, 0, 0)):
        rows[f] = dict(el=-13 + up, az=-80 - up * 0.3, yaw=-22 + yaw, y=-0.55 + y, lean=10 + lean, stand=1)
    return Heft("idle", n, rows, loop=True)


def walk():
    """Hauled, not carried: both hands on the haft, the head drags behind his right side, and every step tugs it on."""
    n = 36
    rows = {}
    for f in range(0, n + 1, 3):
        a = 2 * np.pi * f / n
        tug = np.cos(2 * a - 0.9)
        rows[f] = dict(to=(-124 + 4 * np.sin(2 * a - 1.4), -11), arm=(-8, -48, 1.75 + 0.12 * tug), stand=1, gat=1.2, dig=0.05,
                       body=(-46 + 6 * np.sin(a), 20 + 5 * tug, -5 + 4 * np.sin(a)),
                       hips=(0.12 * np.sin(a), -0.55 - 0.16 * np.cos(2 * a), 0), nod=3 * tug)

    def feet(name, f):
        k = (f / n + (0 if name == "right" else 0.5)) % 1
        x = 0.65 if name == "right" else -0.6
        if k < 0.5:
            return x, -1.1 + 4.4 * k, 0.0, 0.0
        s = (k - 0.5) * 2
        return x, 1.1 - 2.2 * (s * s * (3 - 2 * s)), 0.6 * np.sin(np.pi * s), 0.0
    return Heft("walk", n, rows, loop=True, feet=feet)


# ---------------------------------------------------------------- the chain
def m1_1():
    """Tow (film f30-101): the head goes back level behind him, hangs, and comes across so hard that he leans out against it
    and is turned side on behind it."""
    rows = {
        0: {},
        10: dict(to=(-122, -8), arm=(-8, -42, 1.75), body=(-66, 20, -6), hips=(0.3, -1.1, 0.35), nod=4, gat=1.2),
        15: dict(to=(-140, 11), arm=(-12, -12, 1.85), body=(-80, 15, -10), hips=(0.4, -1.2, 0.5)),
        19: dict(to=(-130, 9), body=(-44, 10, -2), hips=(0.1, -1.05, 0.1)),
        24: dict(to=(-20, 4), arm=(12, -10, 1.95), body=(26, -14, 9), hips=(-0.2, -0.95, -0.4), nod=-4),
        28: dict(to=(78, 9), arm=(16, 0, 1.95), body=(74, -16, 12), hips=(-0.4, -1.05, -0.5)),
        34: dict(to=(112, 11), arm=(18, 6, 1.95), body=(98, -4, 16), hips=(-0.5, -1.05, -0.5), gat=1.0),
        46: dict(to=(136, 3), arm=(18, 2, 1.95), body=(112, 8, 15), hips=(-0.45, -1.2, -0.45), nod=0),
        58: dict(to=(172, -12), arm=(20, -35, 1.8), body=(158, 20, 2), hips=(0, -1.25, 0), nod=6),
        74: dict(to=(240, -13), arm=(22, -50, 1.7), body=(268, 16, 0), hips=(0, -0.85, 0)),
    }
    steps = [step("right", 14, 25, 0.7, -2.0, 50, 0.7), step("left", 20, 31, -0.9, 1.35, 88, 0.15),
             step("left", 50, 62, 0.6, 0.9, 190, 0.5), step("right", 60, 74, *RF, 0.6), step("left", 72, 84, *LF, 0.5)]
    return Heft("m1_1", 92, rows, steps, [(14, 28, 3.0)], hits=(24,), home=dict(az=280, yaw=338),
                marks=dict(windup=10, trail_on=18, trail_off=34, recover=60, cancel=46))


def m1_2():
    """Round again (film f102-150): the head drops behind him and scrapes, comes round from behind and up, and takes him off
    the floor with it."""
    rows = {
        0: {},
        7: dict(to=(196, -12), arm=(24, -42, 1.8), body=(166, 24, 2), hips=(0, -1.35, 0.1), nod=7, gat=0.9),
        14: dict(to=(262, -9), body=(276, 16, 0), hips=(0.1, -1.2, 0)),
        19: dict(to=(326, 3), arm=(14, -5, 1.95), body=(350, -6, 14), hips=(-0.1, -0.5, -0.2), ride=0, air=KICK),
        22: dict(to=(378, 16), arm=(12, 8, 1.95), body=(384, -20, 20), hips=(-0.3, 0.2, -0.3), ride=0.95, air=KICK, nod=-8),
        28: dict(to=(446, 36), arm=(14, 40, 1.95), body=(436, -24, 14), hips=(-0.2, 1.9, -0.2), ride=1, air=TUCK),
        34: dict(to=(500, 54), arm=(8, 66, 1.95), body=(440, -18, 4), hips=(0, 1.7, 0)),
        40: dict(to=(536, 60), arm=(6, 76, 1.9), body=(398, -10, 0), hips=(0, -0.9, 0.1), ride=0, nod=2),
        42: dict(to=(540, 60), body=(392, -8, 0), hips=(0, -1.15, 0.1)),
        54: dict(to=(556, 38), arm=(-10, 40, 1.9), body=(350, 0, 0), hips=(0, -1.1, 0)),
        66: dict(to=(594, 0), arm=(-16, -25, 1.8), body=(312, 14, -4), hips=(0.1, -0.95, 0.1)),
        74: dict(to=(614, -12), arm=(0, -45, 1.7), body=(318, 16, 0), hips=(0, -0.95, 0)),
    }
    steps = [step("left", 1, 10, 0.9, 0.7, 180, 0.7), step("right", 6, 18, 0.9, -1.3, 300, 0.9), step("left", 14, 24, -1.1, 0.8, 380, 0.5),
             step("right", 24, 39, 1.1, 0.9, 330, 0.0), step("left", 24, 39, -1.0, -1.3, 375, 0.0),
             step("right", 64, 76, RF[0], RF[1], 326, 0.5), step("left", 72, 84, LF[0], LF[1], 368, 0.45)]
    return Heft("m1_2", 88, rows, steps, [(12, 36, 2.6)], hits=(22,), after=(m1_1(), 46), home=dict(az=640, yaw=338),
                marks=dict(scrape=8, step=14, trail_on=13, trail_off=34, recover=60, cancel=42))


def m1_3():
    """Wheel vault (film f354-430): the head comes over and is planted ahead of him, he goes feet first over the top of it,
    it tears out behind him, hangs, and lands."""
    rows = {
        "flip": True,
        0: {"el": 120},
        5: dict(to=(-12, 80), arm=(18, 74, 1.95), body=(4, 12, 0), hips=(0, -0.75, -0.1)),
        10: dict(to=(-32, -26), arm=(26, 58, 1.95), body=(-32, 30, 0), hips=(0, -0.45, -0.5), dig=0.35, tumble=0, ride=0,
                 pivot=(0, 2.6, -1.25, 5.6), gat=0.6, nod=8, ps=AT, w=0),
        14: dict(to=(-34, -36), tumble=18, w=0.9, py=-1.2, ride=0.5, air=SPLIT, body=(-34, 26, 0)),
        20: dict(to=(-36, -68), arm=(26, 66, 1.95), body=(-36, 12, 0), tumble=92, w=1, py=-1.6, ride=1, air=(0.6, -1.4, 1.1, -0.6, 1.0, 0.2)),
        26: dict(to=(-38, -100), body=(-38, 0, 0), tumble=176, w=1, py=-2.1, air=(0.55, -0.9, 0.3, -0.55, 0.8, 0.0), dig=0.1),
        32: dict(to=(-40, -143), arm=(24, 74, 1.95), body=(-40, -6, 0), tumble=246, w=0.6, py=-1.0, hips=(0.6, 3.4, -0.4), air=TUCK),
        38: dict(to=(-42, -190), arm=(22, 78, 1.95), body=(-42, -14, 0), tumble=330, w=0, hips=(0.3, 4.0, -0.2), air=(0.55, 0.6, 0.9, -0.8, -0.3, 1.2)),
        43: dict(to=(-42, -205), arm=(20, 84, 1.95), body=(-44, -26, -6), tumble=354, hips=(0, 4.1, 0.1), air=HANG, ride=1, nod=-10, dig=0),
        50: dict(to=(-40, -367), arm=(24, 46, 1.95), body=(-44, 54, -8), tumble=360, hips=(-0.7, -1.35, -0.5), ride=0, dig=0.75, nod=14,
                 gat=0.9),
        55: dict(to=(-40, -359), body=(-44, 40, -6), hips=(-0.7, -1.25, -0.3), dig=0.3),
        60: dict(to=(-40, -367), body=(-44, 55, -8), hips=(-0.7, -1.35, -0.45), dig=0.75, nod=16),
        88: dict(to=(-41, -366), body=(-42, 48, -8), hips=(-0.6, -1.35, -0.3), dig=0.6, nod=8),
        104: dict(to=(-66, -370), arm=(14, -30, 1.8), body=(-44, 22, -6), hips=(0.1, -1.1, 0.2), dig=0.05, nod=0),
    }
    steps = [step("right", 0, 9, 0.9, 0.8, -20, 0.3), step("left", 2, 11, -0.8, -1.0, 10, 0.4),
             step("right", 30, 48, 1.1, 1.75, -48, 0), step("left", 30, 48, -1.5, -1.75, 4, 0),
             step("right", 96, 108, *RF, 0.5), step("left", 104, 116, *LF, 0.45)]
    return Heft("m1_3", 118, rows, steps, [(10, 46, 6.5)], hits=(50,), slams=(50,), after=(m1_2(), 42), holds=[(62, 96, 0.7)], stuck=True,
                home=dict(az=-80, el=-373, tumble=360), face=[(49, 118)], jolts=(50,),
                marks=dict(windup=6, step=14, trail_on=12, trail_off=54, recover=90, cancel=66))


def m1_4():
    """Crater spring (film f590-625): he throws himself back to tear it out, loads to the floor, and the scoop goes up so hard
    that he hangs from it."""
    rows = {
        0: {"el": -6},
        6: dict(to=(-66, -6), arm=(-4, -20, 1.9), body=(-60, -4, -8), hips=(0.4, -1.3, 0.8), nod=-4, dig=0.1, gat=1.1),
        12: dict(to=(-122, -11), arm=(-10, -44, 1.8), body=(-78, 26, -6), hips=(0.4, -1.35, 0.4), nod=8, tumble=0),
        16: dict(to=(-98, -14), arm=(0, -35, 1.9), body=(-36, 20, 0), hips=(0.2, -1.35, 0), dig=0.15),
        20: dict(to=(-22, 12), arm=(14, 4, 1.95), body=(10, -8, 6), hips=(0, -0.55, -0.3), ride=0.25, air=TRAIL, gat=0.7),
        24: dict(to=(-10, 58), arm=(18, 50, 1.95), body=(18, -22, 4), hips=(0, 1.1, -0.4), ride=0.9, air=HANG_L, nod=-10),
        30: dict(to=(12, 104), arm=(20, 80, 1.95), body=(30, -32, 10), hips=(0, 3.3, -0.3), ride=1, air=HANG_L),
        38: dict(to=(96, 50), arm=(12, 46, 1.95), body=(96, -22, 20), hips=(0, 3.9, 0), air=TUCK),
        46: dict(to=(196, 38), arm=(8, 34, 1.95), body=(196, -14, 12), hips=(0, 3.7, 0), nod=0),
        56: dict(to=(252, 14), arm=(6, 0, 1.9), body=(270, 8, 0), hips=(0, 1.9, 0), ride=0.9, air=SPLIT),
        65: dict(to=(276, -12), arm=(14, -40, 1.8), body=(312, 34, -6), hips=(0.2, -1.35, 0.1), ride=0, nod=10),
        74: dict(to=(279, -12), body=(326, 18, -3), hips=(0, -1.1, 0.1), nod=0),
    }
    steps = [step("right", 0, 7, 1.3, 1.7, -50, 0.2), step("left", 1, 9, -1.2, -1.5, 10, 0.2),
             step("right", 22, 63, RF[0], RF[1], 326, 0.0), step("left", 22, 63, LF[0], LF[1], 368, 0.0)]
    return Heft("m1_4", 96, rows, steps, [(12, 30, 1.6)], hits=(20,), after=(m1_3(), 66), holds=[(70, 94, 0.5)],
                home=dict(az=280, yaw=338), marks=dict(scrape=12, step=14, trail_on=13, trail_off=34, recover=72, cancel=46))


def m1_5():
    """Forge star (film f1107-1146): out of the float, twice round the haft, a dead stop stretched out at the top, and everything
    comes down at once. The head rings, lifts him, and falls a second time."""
    rows = {
        "flip": True,
        0: {"el": 142},
        8: dict(to=(-28, 74), arm=(18, 76, 1.95), body=(332, 8, 0), tumble=6, hips=(0, 3.9, 0), ride=1, gat=0.6, air=TUCK,
                pivot=(0, 0, 3.4, 0.0), ps=0.8, nod=4),
        13: dict(to=(-36, -20), tumble=86, w=1),
        19: dict(to=(-38, -130), tumble=196, w=1),
        25: dict(to=(-38, -270), tumble=336, w=1),
        31: dict(to=(-38, -430), tumble=498, w=1, py=3.8),
        36: dict(to=(-38, -544), tumble=640, w=0.4, body=(322, 0, 0), hips=(0, 4.6, 0)),
        39: dict(to=(-38, -562), arm=(20, 82, 1.95), tumble=706, w=0, body=(322, -20, -6), hips=(0, 5.0, 0.2), air=HANG_L, ride=1, nod=-12),
        42: dict(to=(-36, -567), tumble=714, body=(324, -26, -6), hips=(0, 5.1, 0.3)),
        48: dict(to=(-21, -727), arm=(26, 52, 1.95), tumble=720, body=(342, 60, 0), hips=(-0.75, -1.35, 0.1), ride=0, dig=0.9, nod=18, gat=0.7),
        53: dict(to=(-21, -704), arm=(24, 30, 1.95), body=(342, 20, 0), hips=(-0.75, -0.3, -0.3), ride=0.6, air=SPLIT, dig=0, nod=-6),
        57: dict(to=(-21, -706), body=(342, 26, 0), hips=(-0.75, -0.4, -0.2)),
        62: dict(to=(-21, -727), arm=(26, 48, 1.95), body=(342, 56, 0), hips=(-0.75, -1.35, 0.1), ride=0, dig=0.9, nod=18),
        92: dict(to=(-22, -726), body=(340, 50, 0), hips=(-0.75, -1.35, 0.1), dig=0.7, nod=8),
        108: dict(to=(-60, -728), arm=(14, -25, 1.8), body=(324, 16, -6), hips=(0.1, -0.9, 0.2), dig=0.05, nod=0),
    }
    steps = [step("right", 28, 46, 1.6, 0.9, 305, 0), step("left", 28, 46, -2.7, 0.1, 400, 0),
             step("right", 100, 112, RF[0], RF[1], 326, 0.5), step("left", 110, 122, LF[0], LF[1], 368, 0.45)]
    return Heft("m1_5", 128, rows, steps, [(4, 46, 3.6)], hits=(48,), slams=(48, 62), after=(m1_4(), 46), holds=[(64, 100)],
                home=dict(az=-80, el=-733, yaw=338, tumble=720), face=[(47, 128)], jolts=(48, 62),
                marks=dict(rack=2, ignite=12, windup=12, trail_on=12, trail_off=54, recover=100, cancel=88))


# ---------------------------------------------------------------- the air
def air1():
    """Propeller: the head drags him out flat and they turn twice round each other like one blade."""
    line = dict(arm=(20, 72, 1.95), ride=1, air=(0.6, 0.2, 0.1, -0.6, 0.0, 0.0), ps=0.9)
    rows = {
        0: dict(ride=1, air=TUCK, arm=(10, -20, 1.9)),
        9: dict(to=(-150, 8), arm=(-6, 0, 1.9), body=(-96, 10, -14), hips=(0, 0.5, 0.1), ride=1, air=TUCK, nod=4),
        17: dict(**line, to=(-92, 4), body=(-60, 48, 0), hips=(0, 0.9, 0), pivot=(0.3, 0, 0.9, 0.8)),
        24: dict(to=(0, 3), body=(14, 68, 0), pivot=(1, 0, 1.0, 1.2)),
        34: dict(to=(190, 6), body=(200, 72, 0), py=1.5, pz=0.6),
        44: dict(to=(372, 10), body=(380, 66, 0), py=1.5, pz=0.6, w=1),
        52: dict(to=(460, 34), arm=(16, 50, 1.95), body=(440, 24, 6), w=0, hips=(0, 0.9, 0), air=SPLIT),
        60: dict(to=(530, 62), arm=(8, 74, 1.95), body=(392, 0, 0), hips=(0, 0.6, 0), air=TUCK),
        66: dict(to=(540, 64), body=(378, -4, 0), hips=(0, 0.3, 0)),
    }
    return Heft("air1", 66, rows, hits=(24,), marks=dict(windup=8, spin=11, trail_on=15, trail_off=46, recover=56, cancel=46))


def air2():
    """Falling star (film f1268-1300): hoisted, twice round the haft, still for a moment at the top, and down behind the head."""
    rows = {
        0: dict(ride=1, air=TUCK, arm=(10, -20, 1.9)),
        9: dict(to=(-40, 62), arm=(12, 70, 1.95), body=(-10, -18, 0), hips=(0, 1.4, 0), pivot=(0, 0, 2.9, 0.2), ps=0.8, nod=-8, air=HANG_L),
        14: dict(to=(20, 64), arm=(18, 76, 1.95), body=(24, 6, 0), tumble=8, hips=(0, 2.0, 0), air=TUCK, w=0.3, gat=0.6),
        20: dict(to=(34, -60), tumble=126, body=(36, 0, 0), w=1),
        26: dict(to=(36, -190), tumble=258, w=1),
        32: dict(to=(36, -206), w=0.3, tumble=330, body=(36, -10, 0), hips=(0, 2.9, 0), air=TUCK),
        37: dict(to=(36, -207), arm=(20, 82, 1.95), w=0, tumble=354, body=(36, -24, 6), hips=(0, 3.3, 0), air=HANG, nod=-12, ride=1),
        41: dict(to=(36, -208), body=(36, -28, 6), hips=(0, 3.3, 0.2), tumble=357, dig=0),
        48: dict(to=(40, -366), arm=(22, 40, 1.95), tumble=360, body=(44, 50, 10), hips=(0.5, -1.35, -0.3), ride=0, dig=0.8, nod=16, gat=1.0),
        53: dict(to=(40, -357), body=(44, 36, 8), hips=(0.5, -1.35, -0.2), dig=0.2),
        59: dict(to=(40, -366), body=(44, 52, 10), hips=(0.5, -1.35, -0.3), dig=0.8, nod=18),
        86: dict(to=(36, -366), body=(40, 44, 8), hips=(0.4, -1.35, -0.1), dig=0.5, nod=6),
        97: dict(to=(-50, -371), arm=(14, -35, 1.8), body=(-12, 20, 0), hips=(0.1, -1, 0.1), dig=0.05, nod=0),
    }
    steps = [step("right", 0, 30, 1.6, -1.55, 12, 0), step("left", 0, 30, -0.5, 1.95, 66, 0),
             step("right", 88, 99, *RF, 0.5), step("left", 96, 107, *LF, 0.45)]
    return Heft("air2", 108, rows, steps, hits=(48,), slams=(48,), holds=[(60, 92, 0.55)], home=dict(el=-373, tumble=360), face=[(47, 108)],
                marks=dict(windup=7, spin=14, trail_on=14, trail_off=53, recover=90))


COMBO = {"m1_1": m1_1, "m1_2": m1_2, "m1_3": m1_3, "m1_4": m1_4, "m1_5": m1_5}
CANCELS = (46, 42, 66, 46)
AIR = {"air1": air1, "air2": air2}


# ---------------------------------------------------------------- the abilities, on the marks of the kit
def q():
    """Anvil Drop: he plants the head, swings up on to it, goes up standing on the hammer like on a lift, once round, and
    rides it down into the floor. Then he tears it out with him as he drops off."""
    on = dict(ride=1, air=(0.95, -0.75, 0.25, -0.95, -0.75, 0.25), ps=AT, w=1)
    rows = {
        0: {},
        6: dict(to=(-50, 42), arm=(10, 45, 1.95), body=(-16, -12, 0), hips=(0, -0.4, 0.2), nod=-6),
        12: dict(to=(0, -50), arm=(24, 30, 1.9), body=(0, 26, 0), hips=(0, -0.9, -0.3), pivot=(0.3, 0, -1.55, 3.6), ps=AT, nod=8, ride=0,
                 dig=0.35, tumble=0),
        18: dict(**{**on, "air": (0.9, 0.6, 1.2, -0.9, 0.2, 1.5)}, to=(0, -84), arm=(24, 14, 1.8), body=(20, 20, 0), py=-2.2, pz=3.2),
        25: dict(**on, to=(0, -87), arm=(24, 30, 1.7), body=(140, 4, 0), py=1.0),
        34: dict(**on, to=(0, -88), arm=(24, 14, 1.8), body=(310, -10, 0), py=3.5, nod=-6, dig=0),
        39: dict(**on, to=(0, -88), arm=(24, 34, 1.7), body=(350, 4, 0), py=3.7),
        42: dict(**on, to=(0, -88), body=(358, 8, 0), py=3.2, nod=10),
        48: dict(**on, to=(0, -88), arm=(24, 40, 1.7), body=(360, 14, 0), py=-2.7, pz=3.2, dig=0.5),
        52: dict(**{**on, "air": (1.35, -0.7, 0.3, -1.35, -0.7, 0.3)}, to=(0, -87), arm=(24, 62, 1.75), body=(360, 24, 0), py=-2.9, pz=3.2, nod=14, dig=0.5),
        57: dict(**on, to=(0, -87), arm=(24, 20, 1.8), body=(358, 2, 0), py=-2.7, pz=3.2, nod=-4, dig=0.5),
        61: dict(to=(-8, -66), arm=(22, 10, 1.9), body=(350, -12, 0), py=-1.6, w=0.5, ride=0.8, air=SPLIT, hips=(0, 1.2, 0.8), dig=0.3),
        67: dict(to=(-34, -9), arm=(18, -6, 1.95), body=(322, 34, -10), hips=(-0.4, -1.3, 0.5), w=0, ride=0, nod=10, dig=0.3),
        76: dict(to=(-40, -10), body=(320, 26, -8), hips=(-0.3, -1.15, 0.5), nod=4, dig=0.2),
        100: dict(to=(-70, -12), arm=(18, -45, 1.7), body=(334, 14, -3), hips=(0, -0.75, 0.1), dig=0, nod=0),
    }
    steps = [step("right", 1, 11, 0.9, 0.5, -20, 0.5), step("left", 20, 60, -1.3, -1.2, 10, 0), step("right", 20, 60, 1.0, 1.9, -44, 0),
             step("right", 84, 96, *RF, 0.45), step("left", 94, 106, *LF, 0.4)]
    return Heft("q", 122, rows, steps, hits=(48,), slams=(48,), jolts=(67,), holds=[(68, 92)], home=dict(yaw=338),
                face=[(18, 58, -90)], drop=1.7, stuck=True,
                marks=dict(windup=5, spring=12, apex=33, fall=39, trail_on=39, trail_off=50, bounce=67, recover=80))


def e():
    """Spark Turret: the core goes up off the left hand while the head stands on the floor; he hauls the hammer up on one leg and
    fells it over his head on to the core to his left, then rides the haft up and down like a pump."""
    nest = dict(w=1, px=-5.5, py=-1.35, pz=1.0, ps=AT)
    rows = {
        0: dict(to=(100, 193)),
        8: dict(body=(-16, 20, 6), hips=(0.1, -1.0, 0), grip=0, free=(-10, -62, 1.5), nod=8),
        15: dict(to=(100, 192), arm=(8, -60, 1.7), body=(2, -12, 4), hips=(0, -0.2, 0), free=(10, 66, 1.8), nod=-22),
        19: dict(grip=0, free=(16, 60, 1.7), body=(-6, -4, 0)),
        28: dict(to=(94, 142), arm=(0, 34, 1.9), body=(-26, -4, -12), hips=(0.4, -0.5, 0.2), grip=1, nod=-10, w=0, gat=0.8),
        34: dict(to=(92, 122), arm=(6, 72, 1.95), body=(-16, -14, -18), hips=(0.6, -0.15, 0.2), px=-5.5, py=-1.35, pz=1.0, ps=AT, w=0),
        43: dict(**{**nest, "w": 0}, to=(84, -6), arm=(22, 22, 1.95), body=(68, 42, 0), hips=(1.25, -1.2, 0.3), nod=14, dig=0.5, gat=0.7),
        47: dict(**nest, to=(84, -3), body=(66, 40, 0), dig=0.5),
        56: dict(**nest, to=(84, -24), arm=(24, -10, 1.9), body=(60, -8, 0), nod=-8, dig=0.5),
        63: dict(**nest, to=(84, -4), arm=(22, 24, 1.95), body=(70, 50, 0), nod=16, dig=0.5),
        70: dict(**nest, to=(84, -26), arm=(24, -12, 1.9), body=(58, -12, 0), nod=-10, dig=0.5),
        77: dict(**nest, to=(84, -4), arm=(22, 24, 1.95), body=(70, 50, 0), nod=16, dig=0.5),
        83: dict(to=(92, -6), w=0.3, body=(84, 32, 0), hips=(0.9, -1.1, 0.1), nod=4, dig=0.2),
        98: dict(to=(200, -13), arm=(22, -45, 1.75), body=(210, 18, 0), hips=(-0.1, -1.0, 0), w=0, dig=0.05),
    }
    steps = [step("left", 27, 42, -0.9, -0.9, 60, 1.3), step("right", 34, 44, 2.0, 1.5, 10, 0.2),
             step("right", 80, 91, 0.5, -0.9, 180, 0.6), step("left", 86, 97, -0.5, 1.0, 190, 0.5), step("right", 95, 104, *RF, 0.5), step("left", 102, 111, *LF, 0.4)]
    return Heft("e", 112, rows, steps, hits=(43,), slams=(43,), home=dict(az=280, yaw=338), face=[(43, 80)], drop=1.7,
                marks=dict(windup=6, throw=15, step=36, trail_on=36, trail_off=45, crank=70, recover=80))


def r():
    """Magnet Core: feet wide, the head straight up over him and everything pulls at it; then it topples, drags him once round
    and he rams it out in one long low line."""
    rod = dict(arm=(28, 78, 1.95), ride=0, gat=0.7)
    rows = {
        0: {},
        10: dict(to=(-112, -11), arm=(6, -42, 1.75), body=(-52, 24, -6), hips=(0.2, -1.2, 0.2), nod=8),
        20: dict(to=(-94, 30), arm=(14, 20, 1.9), body=(-26, 6, -6), hips=(0.1, -0.9, 0.1)),
        28: dict(**rod, to=(-90, 88), body=(-4, -20, 0), hips=(0, -0.55, -0.2), nod=-18),
        33: dict(to=(-90, 80), body=(-10, -8, -10), hips=(0.35, -1.0, 0), nod=-24),
        38: dict(to=(-90, 97), body=(0, -18, 8), hips=(-0.25, -0.7, -0.1), nod=-12),
        43: dict(to=(-90, 82), body=(-8, -10, -9), hips=(0.3, -1.05, 0), nod=-24),
        49: dict(to=(-90, 94), body=(4, -20, 6), hips=(-0.2, -0.65, -0.2), nod=-16),
        54: dict(to=(-60, 62), arm=(18, 52, 1.95), body=(20, -14, 8), hips=(-0.2, -0.6, -0.1), nod=0),
        58: dict(to=(40, 12), arm=(14, 2, 1.95), body=(70, -10, 12), hips=(-0.3, -0.8, 0)),
        62: dict(to=(168, 2), arm=(16, -6, 1.8), body=(206, 4, 4), hips=(0, -1.0, 0.3)),
        65: dict(to=(262, 0), arm=(20, -12, 1.5), body=(306, 14, -4), hips=(0.2, -1.1, 0.7)),
        69: dict(to=(330, 1), arm=(26, 26, 1.95), body=(344, 44, -6), hips=(-0.3, -1.3, -1.5), nod=10, gat=1.1),
        74: dict(to=(332, -2), body=(344, 48, -6), hips=(-0.3, -1.35, -1.7), dig=0.1),
        92: dict(to=(328, -3), body=(342, 40, -6), hips=(-0.3, -1.25, -1.5), nod=4, dig=0.1),
        106: dict(to=(292, -12), arm=(16, -40, 1.8), body=(332, 18, -2), hips=(0, -0.95, -0.3), nod=0),
    }
    steps = [step("right", 2, 12, 1.7, 0.5, -40, 0.4), step("left", 12, 24, -1.7, -0.4, 40, 0.5),
             step("right", 55, 62, 0.6, -1.3, 190, 0.5), step("left", 59, 69, -1.1, -3.3, 4, 0.5), step("right", 62, 72, 1.0, 0.5, -50, 0.2),
             step("left", 94, 106, *LF, 0.5), step("right", 104, 115, *RF, 0.4)]
    return Heft("r", 124, rows, steps, hits=(28, 69), jolts=(69,), holds=[(72, 98)], home=dict(az=280, yaw=338),
                marks=dict(windup=10, strain=33, swap=54, trail_on=56, step=65, trail_off=73, recover=88))


def c_():
    """Iron Plating: the cord is ripped, he curls, the head goes round over him while the plates fly in, and it is driven into
    the floor in front; he leans back on the haft, chest out, all iron."""
    rows = {
        0: {},
        7: dict(body=(-8, 24, 0), hips=(0, -1.0, 0), grip=0, free=(-40, -50, 1.3), nod=14),
        10: dict(grip=0, free=(-40, -50, 1.3)),
        15: dict(body=(-44, -8, 6), hips=(0, -0.35, 0.1), free=(100, 24, 2.0), nod=-14, grip=0),
        19: dict(free=(96, 10, 1.8), grip=0),
        24: dict(to=(-96, -6), arm=(10, -30, 1.7), body=(-58, 34, -6), hips=(0.2, -1.3, 0.2), nod=18, free=(10, -25, 1.5), grip=0.1, gat=0.9),
        27: dict(grip=1),
        28: dict(to=(-40, 18), arm=(20, 55, 1.95), body=(-20, 4, 0), hips=(0, -0.8, 0), nod=-6),
        34: dict(to=(130, 28), arm=(-4, 58, 1.95), body=(14, -10, 8), hips=(0.2, -0.3, 0), nod=-16),
        40: dict(to=(300, 46), arm=(24, 80, 1.95), body=(0, -18, -6), hips=(0, 0.3, 0.2), ride=0),
        42: dict(to=(328, 66), body=(-4, -20, 0), hips=(0, 0.45, 0.2), pivot=(0, 1.9, -1.3, 4.2)),
        47: dict(to=(328, -42), arm=(24, 46, 1.9), body=(-24, 34, 0), hips=(-0.4, -0.9, -0.2), nod=12, dig=0.7, gat=0.8),
        51: dict(to=(328, -40), body=(-24, 40, 0), hips=(-0.4, -1.1, -0.2), dig=0.7),
        62: dict(to=(328, -44), arm=(22, 20, 1.95), body=(-26, -16, 0), hips=(-0.3, -0.25, 0.3), nod=-10, dig=0.7),
        82: dict(to=(328, -43), body=(-26, -12, 0), hips=(-0.3, -0.3, 0.3), nod=-6, dig=0.7),
        95: dict(to=(300, -14), arm=(20, -30, 1.8), body=(-24, 14, 0), hips=(0, -0.8, 0.1), nod=0, dig=0.1),
    }
    steps = [step("right", 22, 32, 1.3, 0.5, -36, 0.4), step("left", 36, 46, -1.5, -0.7, 20, 0.7), step("right", 38, 47, 1.5, 0.7, -40, 0.5),
             step("left", 84, 94, *LF, 0.4), step("right", 92, 102, *RF, 0.35)]
    return Heft("c", 106, rows, steps, hits=(47,), slams=(47,), holds=[(60, 84)], home=dict(az=280), drop=1.7,
                marks=dict(windup=6, cord=15, fold=24, trail_on=40, trail_off=48, recover=72))


def x():
    """Worldsplitter: dragged all the way round behind him and ripped up through the floor; held up under the great hammer until
    it bends him; one leap, one slow turn round the haft, still at the top, and the whole weight at once."""
    rows = {
        0: {},
        16: dict(to=(-132, -11), arm=(-6, -44, 1.8), body=(-82, 26, -6), hips=(0.3, -1.25, 0.4), nod=8, gat=1.2),
        34: dict(to=(-156, -11), arm=(-10, -42, 1.85), body=(-98, 32, -8), hips=(0.45, -1.35, 0.6), nod=10, dig=0.2),
        40: dict(to=(-118, -13), arm=(0, -36, 1.9), body=(-50, 24, -2), hips=(0.1, -1.3, 0.1), dig=0.5),
        46: dict(to=(-16, 2), arm=(14, 0, 1.95), body=(6, -4, 6), hips=(-0.1, -0.85, -0.8), nod=-4, dig=0, gat=0.8),
        50: dict(to=(0, 52), arm=(20, 46, 1.95), body=(18, -18, 4), hips=(0, 0.1, -0.8)),
        58: dict(to=(0, 92), arm=(26, 76, 1.95), body=(6, -22, 0), hips=(0, 0.0, -0.4), nod=-20, gat=0.7),
        68: dict(to=(0, 84), arm=(28, 82, 1.95), body=(0, -12, 0), hips=(0, -0.3, -0.1)),
        76: dict(to=(-5, 97), body=(-10, -18, -9), hips=(0.25, -0.55, 0.1)),
        84: dict(to=(4, 84), body=(6, -6, 7), hips=(-0.2, -0.75, -0.1), nod=-28),
        93: dict(to=(0, 80), arm=(28, 66, 1.8), body=(-8, 4, -7), hips=(0.2, -1.2, 0), nod=-10),
        100: dict(to=(0, 94), arm=(28, 78, 1.9), body=(8, -8, 6), hips=(-0.15, -0.9, 0), nod=-20),
        110: dict(to=(0, 72), arm=(26, 60, 1.8), body=(0, 22, 0), hips=(0, -1.35, 0), nod=8, ride=0, tumble=0),
        117: dict(to=(0, 96), arm=(26, 80, 1.95), body=(0, -20, 0), hips=(0, 2.6, 0), nod=-12, ride=1, air=HANG_L, pivot=(0, 0, 4.4, 0.0), ps=0.8),
        123: dict(to=(22, 60), tumble=18, body=(26, 4, 0), hips=(0, 4.4, 0), air=TUCK, w=0.6),
        130: dict(to=(32, -75), tumble=150, w=1, body=(36, 0, 0)),
        136: dict(to=(34, -186), tumble=282, w=0.9, hips=(0, 5.0, 0)),
        140: dict(to=(36, -206), arm=(26, 82, 1.95), tumble=344, body=(38, -24, 6), hips=(0, 5.2, 0.2), w=0, air=HANG, nod=-12, ride=1),
        142: dict(to=(36, -209), tumble=352, body=(38, -28, 6), hips=(0, 5.2, 0.2), dig=0),
        148: dict(to=(58, -366), arm=(22, 42, 1.95), tumble=360, body=(64, 54, 8), hips=(0.2, -1.35, -0.3), ride=0, nod=16, dig=0.9, gat=0.9),
        163: dict(to=(58, -366), body=(64, 50, 8), hips=(0.2, -1.3, -0.3), dig=0.9),
        171: dict(to=(57, -350), arm=(22, 20, 1.95), body=(62, 16, 6), hips=(0.2, -0.7, -0.2), dig=0, nod=-6),
        177: dict(to=(58, -366), arm=(22, 42, 1.95), body=(64, 54, 8), hips=(0.2, -1.35, -0.3), dig=0.9, nod=18),
        194: dict(to=(56, -366), body=(60, 46, 8), hips=(0.2, -1.25, -0.2), dig=0.6, nod=8),
        210: dict(to=(-30, -371), arm=(16, -35, 1.8), body=(4, 20, 0), hips=(0, -1.0, 0), dig=0.05, nod=0),
    }
    steps = [step("right", 4, 15, 1.3, 1.2, -60, 0.4), step("left", 37, 46, -0.9, -2.6, 20, 0.7), step("right", 46, 58, 1.6, 0.0, -40, 0.6),
             step("left", 58, 70, -1.6, -0.5, 36, 0.5), step("right", 112, 146, 1.7, -1.3, 20, 0), step("left", 112, 146, -0.3, 1.9, 84, 0),
             step("right", 198, 211, *RF, 0.5), step("left", 208, 220, *LF, 0.45)]
    return Heft("x", 226, rows, steps, hits=(46, 148), slams=(148, 177), jolts=(148, 177), holds=[(15, 37, 0.7), (60, 92, 1.3), (152, 168, 0.6), (180, 202)],
                home=dict(el=-373, tumble=360), face=[(147, 226)],
                marks=dict(windup=18, trail_on=38, step=41, reach=76, chain=93, leap=112, fall=136, trail_off=150, bounce=171, recover=186))


SKILLS = {"q": q, "e": e, "r": r, "c": c_, "x": x}
ALL = {"idle": idle, "walk": walk, **COMBO, **AIR, **SKILLS}


# ---------------------------------------------------------------- tools
def box_low(w):
    return min(p[1] for p in corners(w * R.move(0, -0.15, -AT), tuple(2 * h for h in HALF)))


def inside(parts, points=None):
    """How deep the head (or the haft in front of the hands) is in the torso or the head of the body."""
    worst = 0.0
    w = parts["RW"]
    points = points or [(x, y - 0.15, z - AT) for x in (-0.85, 0, 0.85) for y in (-1.8, -0.9, 0, 0.9, 1.8) for z in (-0.68, 0, 0.68)]
    for p in points:
        p = w.point(p)
        for name in ("Torso", "Head"):
            q = parts[name].inv().point(p)
            worst = max(worst, min(s / 2 - abs(a) for s, a in zip(B.SIZES[name], q)))
    return worst


HAFT = [(0, 0, -z / 4) for z in range(2, 17)]


def check(names=None):
    for name, make in ALL.items():
        if names and name not in names:
            continue
        c = make()
        fr = c.frames()
        rw = [p["RW"] for p in fr]
        lows = [box_low(w) for w in rw]
        bad_floor = [(f, round(v - FLOOR, 2)) for f, v in enumerate(lows) if v < FLOOR - c.seen[f]["dig"] - 0.1]
        body = [low(p) - FLOOR for p in fr]
        bend = [np.degrees(np.arccos(np.clip(np.dot(np.array(p["RW"].z), np.array(p["RA"].y)), -1, 1))) for p in fr]
        turn = [R.quat_angle((a["RA"].inv() * a["RW"]).quat(), (b["RA"].inv() * b["RW"]).quat()) for a, b in zip(fr, fr[1:])]
        gap = [R.size(R.sub(p["LA"].point((0, B.FIST, 0)), p["RW"].point((0, 0, p["grip_at"])))) for p in fr]
        bad = [f for f, g in enumerate(gap) if fr[f]["grip"] > 0.95 and g > 0.25]
        deep, haft = [inside(p) for p in fr], [inside(p, HAFT) for p in fr]
        legs = max((m for *_, m in c.misses), default=0)
        jump = [np.linalg.norm(np.array(a["Torso"].p) - np.array(b["Torso"].p)) for a, b in zip(fr, fr[1:])]
        free = [f for f, p in enumerate(fr) if p["grip"] < 0.5]
        out = [f for f, b in enumerate(bend) if not 19 <= b <= 106]
        print(f"{name:5} head low {min(lows) - FLOOR:+.2f}@{int(np.argmin(lows))} over {bad_floor[:4]} body low {min(body):+.2f}@{int(np.argmin(body))} "
              f"in hand {max(turn):.0f}@{int(np.argmax(turn))} wrist {min(bend):.0f}..{max(bend):.0f} out {len(out)}{out[:4]} "
              f"left free {len(free)}{free[:3]} off {len(bad)}{bad[:3]} gap {max(g for g, q in zip(gap, fr) if q["grip"] > 0.5):.2f}, head in body {max(deep):.2f}@{int(np.argmax(deep))} haft "
              f"{max(haft):.2f}@{int(np.argmax(haft))} n{sum(h > 0.3 for h in haft)} legs {legs:.2f} body jump {max(jump):.2f}@{int(np.argmax(jump))}")
        at = np.array([p["RW"].point((0, 0, -AT)) for p in fr])
        run = at.copy()
        run[:, 2] -= [c.moved(i) for i in range(len(fr))]
        speed = np.linalg.norm(np.gradient(run, axis=0), axis=1)
        for k, f in c.marks.items():
            if k.startswith("hit"):
                print(f"      {k} f{f} head {[round(float(a), 1) for a in at[f]]} arm to haft {bend[f]:.0f} speed "
                      f"{[round(float(speed[i]), 1) for i in range(max(0, f - 6), min(len(fr), f + 4))]} top of him {max(p[1] for n in B.PARTS for p in corners(fr[f][n], B.SIZES[n])) - FLOOR:.1f}")


D.VIEWS["play"] = (172, 16, 15)        # the camera of the game: behind him, a little to his right


def shot(c, f, view, px, shift=None, fov=44, label="", look=(0.4, 0.3, -0.8)):
    s = D.Shot(px, view, look=look, fov=fov)
    s.floor(c.moved(f) if shift is None else shift)
    s.body(c.frames()[f], "hammer")
    return s.done(label, f in [v for k, v in c.marks.items() if k.startswith("hit")])


def film(names=None, every=3, views=("play", "side"), px=200, cols=10, to=OUT, last=None):
    os.makedirs(to, exist_ok=True)
    for name, make in ALL.items():
        if names and name not in names:
            continue
        c = make()
        cells = []
        step_ = 12 if name == "idle" else every
        end = last or (CANCELS[list(COMBO).index(name)] if name in list(COMBO)[:4] else c.length)
        for view in views:
            frames = list(range(0, c.length + 1 if not last else end + 1, step_))
            cells += [shot(c, f, view, px, fov=58 if name in ("m1_3", "m1_4", "m1_5", "air2", "q", "x") else 48,
                           look=(0.3, 1.6, -1) if name in ("m1_3", "m1_4", "m1_5", "q", "x") else (0.4, 0.3, -0.8),
                           label=f"{name} f{f} {view}") for f in frames]
            while len(cells) % cols:
                cells.append(cells[-1].copy())
        D.sheet(cells, cols, os.path.join(to, name + ".jpg"))
def preview():
    os.makedirs(OUT, exist_ok=True)
    px = 480
    path = os.path.join(OUT, "preview.mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{px * 2}x{px}", "-r",
                           "60", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "21", path], stdin=subprocess.PIPE)

    def frame(c, f, gone=0.0):
        # the side view stands further off, the hammer is longer than he is
        cells = [shot(c, f, view, px, shift=gone + c.moved(f), fov=fov, look=(0.4, 1.5, -1), label=f"{c.name} f{f} {view}")
                 for view, fov in (("play", 58), ("side", 60))]
        return np.concatenate([np.array(x.convert("RGB")) for x in cells], axis=1).tobytes()

    groups, shots, gone = [], [], 0.0
    for i, name in enumerate(COMBO):
        c = ALL[name]()
        end = CANCELS[i] if i < len(CANCELS) else c.length
        shots += [frame(c, f, gone) for f in range(end)]
        gone += c.moved(end)
    groups.append(shots)
    groups.append([frame(c, f) for c in (ALL[n]() for n in AIR) for f in range(c.length)])
    groups.append([frame(c, f) for c in (ALL[n]() for n in SKILLS) for f in range(c.length)])
    for shots in groups:
        for slow in (1, 4):
            for s in shots:
                for _ in range(slow):
                    ff.stdin.write(s)
    ff.stdin.close()
    ff.wait()
    print(path, [len(g) for g in groups], "frames, each group at full and then at a quarter")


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
    write("Clips6ForgekinSkills.luau", list(SKILLS))

PAIRS = {
    "1_tow": ("m1_1", (36, 44, 50, 53, 55, 58, 68, 88), (5, 12, 18, 21, 24, 27, 33, 45)),
    "2_round": ("m1_2", (106, 112, 116, 118, 120, 122, 126, 134), (4, 8, 13, 17, 20, 22, 26, 36)),
    "3_vault": ("m1_3", (346, 356, 361, 366, 372, 380, 386, 400), (3, 8, 12, 21, 27, 36, 44, 54)),
    "4_spring": ("m1_4", (590, 598, 605, 612, 618, 626, 636, 642), (1, 6, 12, 18, 21, 24, 30, 42)),
    "5_star": ("m1_5", (1116, 1122, 1126, 1130, 1136, 1140, 1146, 1190), (7, 12, 16, 20, 33, 42, 46, 66)),
    "6_slam": ("air2", (1272, 1280, 1288, 1292, 1298, 1306, 1320, 1350), (4, 10, 17, 21, 30, 40, 48, 64)),
}


def beside():
    """The film over ours, pose by pose, from behind."""
    from PIL import Image
    for name, (clip, film_at, ours_at) in PAIRS.items():
        c = ALL[clip]()
        cells = []
        for f in film_at:
            raw = subprocess.run(["ffmpeg", "-v", "fatal", "-ss", f"{f / 60:.4f}", "-i", FILM, "-frames:v", "1", "-vf",
                                  "crop=720:720:0:300,scale=240:240", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            cells.append(Image.frombytes("RGB", (240, 240), raw))
        cells += [shot(c, f, "play", 240, fov=56, look=(0.3, 1.2, -1), label=f"{clip} f{f}") for f in ours_at]
        cells += [shot(c, f, "side", 240, fov=56, look=(0.3, 1.2, -1), label=f"{clip} f{f} side") for f in ours_at]
        D.sheet(cells, 8, os.path.join(OUT, f"beside_{name}.jpg"))


if __name__ == "__main__":
    what, rest = sys.argv[1], sys.argv[2:]
    if what in ("film", "check"):
        {"film": film, "check": check}[what](rest or None)
    else:
        {"preview": preview, "export": export, "beside": beside}[what]()
