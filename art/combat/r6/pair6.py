"""Both bodies of a finisher, the attacker on the six block body. The enemy, the beats, the gap and the way of the root come
from the scene in ../finishers/<race>.py (pairlib.Pair), so both sides always run on one clock. Commands: finish6.py.

    d = Duel("finish_small", pair, home)      the attacker, a Heavy whose length is that of the beats
    d.sweep({...})                            the rows of heavy6 and four fields more:
        on      0 to 1: the blade is in the enemy. It points from the fist at the chest of that frame, wherever body and
                arm carry the fist; blade and tilt only count on the way there and away
        ox, oy  the point beside the chest that is meant, seen by the attacker
        depth   for a weapon that rests on the body: exactly so many studs from the fist to the chest, the body is
                shifted after the fist as far as the arm is too short. 0 (left out): the fist stays where the arm has it
    d.foot("right", first, last, x, z, turn)  stands on a spot of the ground while the root travels: x, z from where he starts
    d.tread("right", first, last, place)      stands on the enemy: place = pair.on(frame, part, x, z)

Spaces: rows and keys are seen from the root of that frame, pair.chest(f) and the spots of foot() from the root at the start."""
import os
import sys
from math import radians, degrees, tan

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import beasts
import body6 as B
import flow6
import clip as C
import clip6
import heavy6
import pairlib as P
import pairs
import rigmath as R
from flow6 import Flow
from heavy6 import Heavy, least_roll, smooth, way
from rigmath import add, sub, mul, move, size, unit

FIELDS = (*heavy6.FIELDS, "on", "depth", "ox", "oy")
# from the fist to the point of the weapon, and how far that has to be behind the middle of the chest
TIPS = {"greatsword": 5.9, "hammer": 4.35, "scythe": 4.6, "rapier": 5.0, "sword_shield": 4.3, "daggers": 2.15, "claws": 2.25, "staff": 5.05,
        "lute": 4.0}
THROUGH = 0.3


class Duel(Heavy):
    def __init__(self, name, pair, home, weapon=None):
        super().__init__(name, weapon or pair.weapon, pair.beats["length"], home)
        self.pair, self.treads, self.stuck = pair, [], []

    def root(self, f):
        """The root of a frame, seen from where it starts. The game goes from key to key like "inout" does."""
        keys = self.pair.way
        if not keys:
            return move(0, 0, 0)
        x, y, z = C._sample([(k[0], k[1:], "inout") for k in keys], f)
        return self.pair.home.inv() * move(x, y + 3, z) * self.pair.home.rot()

    def seen(self, f, point):
        return self.root(f).inv().point(point)

    def chest(self, f):
        return self.seen(f, self.pair.chest(f))

    def nearer(self, f, usual):
        """How much further back than usual he has to stand for the chest of this enemy, for rows and feet."""
        return self.chest(f)[2] - usual

    def sweep(self, rows, edges=None):
        tracks = {n: [(f, r[n]) for f, r in sorted(rows.items()) if n in r] for n in FIELDS}
        first, last, fists = min(rows), max(rows), []
        at = lambda n, f: smooth(tracks[n], f) if tracks[n] else 0
        for f in range(first, last + 1):
            v = {n: at(n, f) for n in FIELDS}
            turn = R.rx(-radians(v["lean"])) * R.rz(radians(v["side"])) * R.ry(radians(v["yaw"]))
            x, y, z = (degrees(a) for a in R.to_euler(turn))
            y += 360 * round((v["yaw"] - y) / 360)
            weight = (v["x"], v["y"], v["z"])
            torso = R.motion((*weight, x, y, z))
            aim = way(v["blade"], v["tilt"])
            go = sub(way(at("blade", f + 0.5), at("tilt", f + 0.5)), way(at("blade", f - 0.5), at("tilt", f - 0.5)))
            arm = unit(add(way(v["yaw"] + v["arm"], v["lift"]), torso.turn((-tan(radians(v["inn"])), 0, 0))))
            joint = torso.point((1.5, B.SHOULDER, 0))
            fist = add(joint, mul(arm, B.REACH + v["slide"]))
            if v["on"] > 0:
                goal = add(self.chest(f), (v["ox"], v["oy"], 0))
                aim = unit(add(mul(aim, 1 - v["on"]), mul(unit(sub(goal, fist)), v["on"])))
                if v["depth"] > 0:
                    fist = add(fist, mul(sub(sub(goal, mul(aim, v["depth"])), fist), v["on"]))
                    far = sub(fist, joint)
                    long = size(far)
                    short = long - max(B.REACH + B.SLIDE[0] + 0.05, min(B.REACH + B.SLIDE[1] - 0.05, long))
                    by = mul(unit(far), short)
                    weight, torso = add(weight, by), torso.at(add(torso.p, by))
                    self.stuck.append((f, short))
            fists.append((f, (*weight, x, y, z), torso, fist, aim, go))
        found = least_roll([(f, aim, go) for f, _, _, _, aim, go in fists], edges, getattr(self, "edge", None))
        for (f, hips, torso, fist, aim, _), edge in zip(fists, found):
            self.key(f, "linear", hips=hips, right=torso.inv() * R.grasp(fist, aim, edge))
        self.edge = edge
        return self

    def foot(self, side, first, last, x, z, turn=0, heel=0, up=0):
        for f in range(first, last + 1):
            p = self.seen(f, (x, up - 3, z))
            self.key(f, "linear", pin=True, **{side + "_foot": (p[0], p[2], max(0, p[1] + 3), turn, heel)})
        return self

    def tread(self, side, first, last, place, turn=0, more=0.0):
        for f in range(first, last + 1):
            p = self.seen(f, self.pair.of(f, place))
            self.key(f, "linear", pin=True, **{side + "_foot": (p[0], p[2], p[1] + 3 + more, turn, 0)})
        self.treads.append((side, first, last, place, more))
        return self

    def placed(self, f):
        """The parts of a frame seen from where he starts."""
        parts, root = self.frames()[f], self.root(f)
        return {n: root * cf for n, cf in parts.items() if isinstance(cf, R.CF)}


class Person:
    """An enemy with six blocks of his own (bandit6.py). He plays his part in the scene of the small ones, with a clip written
    as a Six: pose(clip, beats). His root is over the middle of the pair, he looks at the attacker."""
    SIZES = {n: s for n, s in B.SIZES.items()}

    def __init__(self, host, kind, home, write, radius=1.1):
        for n in ("race", "size", "weapon", "gap", "beats"):
            setattr(self, n, getattr(host, n))
        self.made = kind
        self.far = radius + host.gap
        # the game sends the attacker along the travel of the scene here too, further by the difference in radius
        more = host.far - self.far
        self.way = [(f, x, y, z + more) for f, x, y, z in host.way] if host.way else None
        self.home = move(0, 3, -self.far) * R.ry(R.pi)
        self.victim = clip6.Six("victim", "sword", self.beats["length"], home)
        write(self.victim, self.beats)

    def chest(self, f):
        return self.home.inv().point((move(0, 3, 0) * self.victim.frames()[f]["Torso"]).p)

    def boxes(self, f):
        """What he looks like: (name, middle, size, colour), seen from where the attacker starts."""
        parts, to = self.victim.frames()[f], self.home.inv() * move(0, 3, 0)
        for n, s in B.SIZES.items():
            yield n, to * parts[n], s, (214, 178, 140) if n == "Head" else (112, 92, 70)
        yield "Sword", to * parts["RW"] * move(0, 0, -1.8), (.15, .4, 3.6), (200, 204, 214)

    def lua(self, tab="\t\t\t"):
        """The form of Data/MobClips/bandit.luau: turns and places."""
        import bandit6
        raw = clip6.pack(self.victim)
        turns, moves = [], []
        for name, flat in raw["tracks"].items():
            name = bandit6.NAMES.get(name, name)
            q = [n for i in range(0, len(flat), 8) for n in (flat[i], *flat[i + 4:i + 8])]
            p = [n for i in range(0, len(flat), 8) for n in flat[i:i + 4]]
            turns.append(f"\t\t{name} = {{ {', '.join(map(str, q))} }},")
            moves.append(f"\t\t{name} = {{ {', '.join(map(str, p))} }},")
        lines = [f"{self.made} = {{", f"\tlength = {raw['length']},", "\tfps = 60,", "\tmarks = {},", "\tjoints = {", *turns, "\t},",
                 "\tat = {", *moves, "\t},", "},"]
        return [tab + line for line in lines]


def boxes(pair, f):
    if hasattr(pair, "boxes"):
        yield from pair.boxes(f)
        return
    one, to, s = pair.seen()[f], pair.home.inv(), pair.rig.scale
    for n, cf in one["at"].items():
        yield n, to * cf, tuple(a * s * q for a, q in zip(pair.rig.size[n], one["squash"])), tuple(c * 255 for c in pair.rig.colour[n])


TRUNK = ("UpperTorso", "LowerTorso", "Head", "Top", "Body", "Torso", "Chest", "Spine")


def inside(cf, dims, at, half):
    """How deep the corners, edges and faces of one box are in another one."""
    worst = 0
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                q = at.back(sub(cf.point((dims[0] * a / 2, dims[1] * b / 2, dims[2] * c / 2)), at.p))
                worst = max(worst, min(h - abs(v) for v, h in zip(q, half)))
    return worst


def report(d):
    """The numbers of one attacker with one enemy, lines with !! are wrong."""
    p, b, frames = d.pair, d.pair.beats, d.frames()
    tip, out = TIPS[d.weapon], [f"{d.name} on {p.made}: {b['length']} frames, " + " ".join(f"{n} {f}" for n, f in b.items())]
    short = b["contact"] + b["free"] - b["hold"]
    if not 78 <= b["length"] <= (156 if p.size in ("boss", "giant") else 114) or not 27 <= b["hold"] - b["contact"] <= 36 or b["meet"] > 12 \
            or not 2 <= b["cut"] - b["hold"] <= 7 or p.size in ("small", "big") and short > 48:
        out.append(f"!! the beats are outside of the contract (the short one takes {short})")
    held, blunt = range(b["contact"], b["hold"] + 1), d.weapon in ("hammer", "staff", "lute")
    # the lute is in the left fist
    fist = "LW" if d.weapon == "lute" else "RW"
    lines = []
    for f in held:
        rw = frames[f][fist]
        to, aim = sub(d.chest(f), rw.p), mul(rw.z, -1)
        along = R.dot(to, aim)
        lines.append((size(sub(to, mul(aim, along))), along, f))
    off, deep = max(lines), (min(x[1] for x in lines), max(x[1] for x in lines))
    if not blunt:
        out.append(f"{'!! ' if off[0] > 0.25 or deep[1] > tip - THROUGH or deep[0] < 1.2 else ''}blade to the chest {off[0]:.2f} (f{off[2]}), "
                   f"chest {deep[0]:.2f} to {deep[1]:.2f} along it, tip at {tip}")
    else:
        # the head of the weapon as a box against every box of the enemy
        import draw6
        block = max((w for w in draw6.WEAPONS.get(d.weapon) or draw6.LEFTS[d.weapon]), key=lambda w: w[0][0] * w[0][1] * w[0][2])
        rest = []
        for f in held:
            cf = d.placed(f)[fist] * move(*block[1])
            rest.append((max(inside(cf, block[0], at, mul(s, .5)) for n, at, s, _ in boxes(p, f) if n in TRUNK), f))
        out.append(f"{'!! ' if max(rest)[0] > .35 else ''}the head of the weapon is {max(rest)[0]:.2f} in the body (f{max(rest)[1]}), {min(rest)[0]:.2f} at least")
    for name in ("RA", "LA", "RL", "LL"):
        far = max((m[name], f) for f, m in enumerate(d.misses))
        if far[0] > (0.5 if name == "LA" else 0.35):
            word = "off"
            if name == "LA":
                one = frames[far[1]]
                word = "too short" if size(sub(one["RW"].point((0, 0, one["grip_at"])), one["Torso"].point((-1.5, B.SHOULDER, 0)))) > B.REACH else "too long"
            out.append(f"!! {name} is {far[0]:.2f} {word} at f{far[1]}: {C._runs([f for f, m in enumerate(d.misses) if m[name] > 0.2])}")
    low = min((min(q[1] for n in B.PARTS for q in clip6.corners(d.placed(f)[n], B.SIZES[n])) + 3, f) for f in range(b["length"] + 1))
    if low[0] < -0.4:
        out.append(f"!! he is {-low[0]:.2f} in the floor at f{low[1]}")
    tips = [d.placed(f)[fist].point((0, 0, -tip)) for f in range(b["length"] + 1)]
    speed = [0] + [size(sub(y, x)) for x, y in zip(tips, tips[1:])]
    out.append("tip " + " ".join(f"{s:.1f}" for s in speed))
    for name in ("contact", "cut"):
        f = b[name]
        top = max(range(max(1, f - 8), min(len(speed), f + 6)), key=lambda g: speed[g])
        out.append(f"{name} f{f}: fastest at f{top} ({top - f:+d}) with {speed[top]:.2f}")
    still, run = 0, 0
    for f in held:
        run = run + 1 if speed[f] < 0.012 else 0
        still = max(still, run)
    if still > 6:
        out.append(f"!! the hold is frozen for {still} frames")
    push = [s for f, s in d.stuck if f in held]
    if push:
        out.append(f"the body is shifted by {min(push):+.2f} to {max(push):+.2f} during the hold")
    hits = {}
    for f in range(0, b["length"] + 1, 1):
        mine = d.placed(f)
        for n, at, s, _ in boxes(p, f):
            if n in TRUNK:
                for part in ("Head", "Torso"):
                    deep = inside(mine[part], mul(B.SIZES[part], .9), at, mul(s, .36))
                    if deep > 0.1:
                        hits.setdefault((part, n), []).append((deep, f))
    for (part, n), all_ in hits.items():
        out.append(f"!! his {part} is in its {n}: {C._runs([f for _, f in all_])}, deepest {max(all_)[0]:.2f}")
    for side, first, last, place, more in d.treads:
        gone = 0
        for f in range(first, last + 1):
            leg = d.placed(f)[side[0].upper() + "L"].point((0, -1, 0))
            gone = max(gone, size(sub(leg, add(p.of(f, place), (0, more, 0)))))
        out.append(f"{'!! ' if gone > .45 else ''}{side} foot on its {place[0]} f{first}-f{last}: {gone:.2f} off at most")
    hips = [f["Torso"].p for f in frames]
    out.append(f"torso against the root: {max(max(abs(h[0]), abs(h[2])) for h in hips):.2f} to a side, {max(h[1] for h in hips):+.2f} up, {min(h[1] for h in hips):+.2f} down")
    return out


def host(race, size_, kind=""):
    return pairs.load(f"{race}:{size_}" + (f":{kind}" if kind else ""))[0][0]


# ---------------------------------------------------------------- boss finishers by weapon kit (docs/combat/FINISH_GUIDE.md)
# A Cut is the attacker alone. Where the boss is drawn is worked out in the game from the path of the wound (lock), so one
# clip fits every boss: client/Finishers and Rules/FinisherShot.
flow6.FEEL["cut"] = dict(lead=(3, 1.5), lag=(-1, -2), over=dict(yaw=0, arm=0, blade=0, y=0.1), back=0.5, strike=6,
                         creep=0.0)
# frames of 60
BEATS = ("meet", "contact", "hold", "cut", "free", "length")


class Cut(Flow):
    def __init__(self, kit, version, size, weapon, home, tip, beats, parts=(0.4, 0.6)):
        """kit: the weapon type, version "break" or "kill", size "person", "big" or "giant". tip: studs from the fist to
        the point. beats: frames by name. hold is the frame the weapon starts to leave the body, cut the second blow."""
        super().__init__(f"finishcut_{kit}_{version}_{size}", weapon, beats["length"], home, feel="cut", free=False)
        self.kit, self.version, self.size, self.tip, self.beats, self.parts = kit, version, size, tip, beats, parts
        # frame: studs of blade inside the body
        self.depth = []
        # frame: turn of the boss while the blade has it (lean: its top towards the attacker), head and chest joints
        self.boss_held = []
        # after the release: frame, at (x, z beside where it was let go, y above standing), turn, home (0..1 back to where
        # it knelt)
        self.boss_free = []
        # frame, from, look in the space of the attacker's root; cut: the picture jumps here instead of travelling
        self.camera = []
        self.events = []
        for n in BEATS:
            self.mark(n, beats[n])

    def held(self, frame, lean=0, yaw=0, roll=0, head=0, chest=0):
        self.boss_held.append((frame, dict(lean=lean, yaw=yaw, roll=roll, head=head, chest=chest)))

    def freed(self, frame, at=(0, 0, 0), lean=0, yaw=0, roll=0, head=0, chest=0, home=0):
        self.boss_free.append((frame, dict(x=at[0], y=at[1], z=at[2], lean=lean, yaw=yaw, roll=roll, head=head,
                                           chest=chest, home=home)))

    def lens(self, frame, at, look, cut=False):
        self.camera.append((frame, at, look, cut))

    def event(self, frame, what):
        self.events.append((frame, what))

    def point(self, f):
        """Where in the body the blade says the wound is at a frame, seen from the root."""
        return self.frames()[f]["RW"].point((0, 0, -(self.tip - smooth(self.depth, f))))

    def lock(self, step=2):
        """[(frame, offset of the wound from where it was at contact)] while the blade has it."""
        a, z = self.beats["contact"], self.beats["hold"]
        base = self.point(a)
        frames = sorted({*range(a, z + 1, step), z})
        return base, [(f, sub(self.point(f), base)) for f in frames]
