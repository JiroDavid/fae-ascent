"""Two bodies on one clock: the attacker is a Move (movelib.py), the victim a clip of its own rig (art/mobs). The contract
is docs/combat/FINISHERS.md, the clips are in finishers/<race>.py, the commands in pairs.py.

    p = Pair("cindren", "big", "greatsword", "oni", gap=2.2, beats=dict(meet=11, contact=14, hold=48, cut=52, free=69, length=102))
    v = p.victim; v.guard(0); v.key(...)            # the victim first, everything about it is known before the attacker is drawn
    p.stab([(14, aim, depth, roll), (48, ...)])     # the leading hand, so that its line runs through the chest in every frame
    p.a.key(...)                                    # the rest of the attacker, in studs from where his root stands

Attacker space: the root in the middle, floor at y -3, -z towards the victim. Pair space: the ground under the victim, which
looks along -z at the attacker."""
import importlib
import json
import os
import re
import sys
from math import pi, radians

HERE = os.path.dirname(os.path.abspath(__file__))
MOBS = os.path.normpath(os.path.join(HERE, "..", "mobs"))
sys.path[:0] = [HERE]
if MOBS not in sys.path:
    sys.path.append(MOBS)
import clip as C
import movelib as M
import rigmath as R
from rigmath import CF

FPS = 60
# studs of Data/Mobs.luau
KINDS = {"slime": {"radius": 1.7, "height": 3, "stand": 1.5, "rig": "slime", "chest": "Top"},
         "oni": {"radius": 2.4, "height": 8, "stand": 4, "rig": "oni", "chest": "UpperTorso"},
         "wendigo": {"radius": 2.2, "height": 9, "stand": 4.5, "rig": "wendigo", "chest": "UpperTorso"},
         "bramble_witch": {"radius": 2.0, "height": 8.4, "stand": 4.2, "rig": "bramble_witch", "chest": "UpperTorso"},
         "thorn_golem": {"radius": 5, "height": 17, "stand": 8.5, "rig": "thorn_golem", "chest": "Heart"},
         "wolf": {"radius": 1.8, "height": 4, "stand": 2, "rig": "wolf", "chest": "Chest"},
         "boar": {"radius": 2.2, "height": 4.4, "stand": 2.2, "rig": "boar", "chest": "Chest"},
         "spitter": {"radius": 1.6, "height": 5, "stand": 2.5, "rig": "spitter", "chest": "Stem2"}}
# a scene is written for one body of its size. Who else plays the part: name of the written one -> name of the other
CAST = {}
TALL = False        # the scene is drawn for the Wendigo, whose attacker is the one drawn for the oni
GUEST = None        # the beast that will take the place of the victim (pairs.cast), so that a scene can suit it
NEAR, DEEP = 0.25, 0.3       # the blade from the chest, and how much of it has to look out behind the chest's middle


class Rig:
    """What a kind of enemy looks like at rest: skeleton, middles and sizes of its parts, the way it is written."""
    made = {}

    def __new__(cls, kind):
        if kind not in cls.made:
            self = cls.made[kind] = super().__new__(cls)
            self._load(kind)
        return cls.made[kind]

    def _load(self, kind):
        import skeleton as S
        self.kind, self.data = kind, KINDS[kind]
        name = self.data["rig"]
        with open(os.path.join(MOBS, "..", "out", "mobs", name.capitalize() + ".rig.json")) as f:
            card = json.load(f)
        joints = [(j["name"], j["parent"], j["child"], j["pivot"]) for j in card["joints"]]
        self.skeleton = S.Skeleton(joints)
        self.writer, self.clips = importlib.import_module("clips_" + name).make(joints)
        self.scale = card["scale"] * self.data["stand"] / card["rootHeight"]
        with open(os.path.join(MOBS, "work", name + ".points.json")) as f:
            self.points = json.load(f)
        self.middle = {"HumanoidRootPart": (0, card["rootHeight"], 0)}
        for j in card["joints"]:
            self.middle[j["child"]] = R.add(R.sub(self.middle[j["parent"]], j["c1"]), j["c0"])
        self.middle = {n: R.mul(at, 1 / card["scale"]) for n, at in self.middle.items()}
        self.size = {n: R.mul(p["size"], 1 / card["scale"]) for n, p in card["parts"].items()}   # the card has them in studs
        self.colour = {n: tuple(c / 255 for c in p["color"]) for n, p in card["parts"].items()}

    def skinned(self):
        """The triangles of every part (surface.py), read when they are needed."""
        if not hasattr(self, "skin"):
            with open(os.path.join(MOBS, "work", self.data["rig"] + ".skin.json")) as f:
                self.skin = json.load(f)

    def clip(self, name, length):
        if self.kind in ("bramble_witch", "wendigo"):
            return self._other(name, length)
        if self.data["rig"] in ("oni", "wolf", "boar", "thorn_golem"):
            return self.writer.clip(name, length)
        if self.kind == "spitter":
            like = self.clips[0]
            c = type(like)(name, length, like.springs, like.middle)
            c.lowest, c.other = like.lowest, like.other
            return c
        import loose
        import clips_slime
        c = loose.Clip(name, length, clips_slime.SPRINGS, 1.15)
        c.stiff = ("Top", "Core")
        c.lowest = lambda frame: min(self.skeleton.pose(frame)["Body"].point(q)[1] for q in self.points["Body"])
        return c


    def _other(self, name, length):
        """Two legs like the oni, written with the numbers of the oni: hands and feet are moved by the difference in build."""
        import gown
        oni, own = Rig("oni").skeleton.pivot, self.skeleton.pivot
        witch = self.kind == "bramble_witch"
        base = gown.dress(self.writer, self.writer.Clip) if witch else self.writer.Clip
        arm = R.sub(own["RightShoulder"], oni["RightShoulder"])
        reach = R.size(R.sub(own["RightWrist"], own["RightShoulder"])) / R.size(R.sub(oni["RightWrist"], oni["RightShoulder"]))
        apart = own["RightHip"][0] / oni["RightHip"][0]
        joints = {j[0] for j in self.skeleton.joints}

        class Clip(base):
            own = False

            def guard(self, *a, **v):
                self.own = True         # its own stance needs no fitting
                super().guard(*a, **v)
                self.own = False
                return self

            def key(self, frame, ease=None, *more, **v):
                for side, s in () if self.own else (("right", 1), ("left", -1)):
                    if side in v and isinstance(v[side], tuple):
                        at, *rest = v[side]
                        joint = oni["RightShoulder"]
                        joint = (joint[0] * s, joint[1] - 3, joint[2])
                        v[side] = (R.add(R.add(joint, R.mul(R.sub(at, joint), reach)), (arm[0] * s, arm[1], arm[2])), *rest)
                    if side + "_foot" in v:
                        x, *rest = v[side + "_foot"]
                        v[side + "_foot"] = (x * apart, *rest)
                return super().key(frame, ease, *more, **v)

            def extra(self, joint, *more, **v):
                return super().extra(joint, *more, **v) if joint in joints else self
        return Clip(name, length)


class Pair:
    def __init__(self, race, size, weapon, made, gap, beats, both=False, blows=(0.4, 0.6), lead="right"):
        made = CAST.get(made, made)
        self.race, self.size, self.weapon, self.made, self.gap = race, size, weapon, made, gap
        self.beats, self.both, self.blows, self.lead = beats, both, blows, lead
        self.rig = Rig(made)
        self.far = self.rig.data["radius"] + gap
        self.home = R.move(0, 3, -self.far) * R.ry(pi)
        C.RACE = race
        M.CLASSES[race] = (weapon,)
        self.a = M.Move("attacker", weapon, beats["length"], kind=race)
        self.victim = self.rig.clip("victim", beats["length"])
        if self.made == "bramble_witch":
            self.whip()
        self.way = None             # keys of the travel { frame, x, y, z } in pair space, y above standing
        self._seen = None
        self.stabs, self.treads = [], []
        self.tall = TALL or self.made == "wendigo"
        self.guest = GUEST or self.made
        self.rest = 0               # studs from the middle of the chest to the middle of a blunt head that lies on it
        self.blunt = weapon in ("hammer", "staff", "lute")      # presses on the chest instead of going through

    def late(self, after, by):
        """Everything that is written from here on for a frame behind `after` happens `by` frames later: a longer pull back
        without new numbers. beats are given as they are in the end."""
        def shown(f):
            return f + by if f > after and not self._real else f

        def wrap(thing, name, places):
            does = getattr(thing, name)

            def call(*args, **more):
                return does(*(shown(x) if i in places else x for i, x in enumerate(args)), **more)
            setattr(thing, name, call)
        self._real = False
        for thing, name, places in ((self.victim, "key", (0,)), (self.victim, "extra", (1,)), (self.a, "key", (0,)), (self.a, "plant", (1, 2))):
            if hasattr(thing, name):
                wrap(thing, name, places)
        stab = self.stab

        def later(keys, *args, **more):
            keys = [(shown(k[0]), *k[1:]) for k in keys]
            self._real = True
            stab(keys, *args, **more)
            self._real = False
            return self
        self.stab = later
        return self

    # ---- the victim
    def whip(self):
        """What the whip of the Witch does when nobody says otherwise: thrown up by the first blow, limp while she hangs there, thrown again by the last."""
        from gown import ring, trail
        b, v = self.beats, self.victim
        limp = [(y, -12) for y, _ in ring(0, 26, -50)]
        v.whips.clear()
        v.whip(0, limp).whip(b["contact"], limp).whip(b["contact"] + 9, [(-60 - 6 * i, 34 - 11 * i) for i in range(10)], "out", 0.6)
        v.whip(b["hold"] - 8, trail(0, 10, 200), "inout", 0.9).whip(b["cut"], trail(0, 10, 200)).whip(b["cut"] + 12, [(-120 - 8 * i, 48 - 13 * i) for i in range(10)], "out", 0.7)
        v.whip(b["length"] - 14, limp, "inout", 0.8)

    def seen(self):
        """What the game draws of the victim: for every frame joint turns, squash and its parts in pair space."""
        if self._seen is None:
            import skeleton as S
            frames = self.victim.frames()
            squash = self.victim.squash() if hasattr(self.victim, "squash") else None
            self.raw = S.store("victim", frames, {}, squash)
            s, self._seen = self.rig.scale, []
            for f in range(self.beats["length"] + 1):
                turns, size = S.replay(self.raw, f, self.rig.skeleton.names)
                parts = self.rig.skeleton.pose(turns)
                self._seen.append({"turns": turns, "squash": size, "parts": parts, "at": {
                    n: parts[n].at(tuple(a * b * s for a, b in zip(parts[n].point(self.rig.middle[n]), size))) for n in self.rig.size}})
        return self._seen

    def chest(self, f, part=None):
        """The middle of the chest, seen by the attacker from where his root starts."""
        return self.home.inv().point(self.seen()[f]["at"][part or self.rig.data["chest"]].p)

    def aimed(self, f):
        """Where the chest is that a weapon rests on: that of the beast, if one stands in for the slime."""
        if self.rest and self.guest != self.made:
            import beasts
            if not hasattr(self, "stand_in"):
                self.stand_in = beasts.Guest(self, self.guest)       # it only looks at the victim of the scene
            return self.stand_in.chest(f)
        return self.chest(f)

    def by(self, f, x, y, z):
        """A point this far from the chest of a frame, seen by the attacker."""
        return R.add(self.chest(f), (x, y, z))

    def spot(self, x, y, z):
        """A point of the pair, seen by the attacker."""
        return self.home.inv().point((x, y, z))

    def aside(self, **kinds):
        """A long body does not keep its head in his face: kind = (degrees it turns to its left, studs it lies further out along the weapon)."""
        b = self.beats
        self.swing = {k: [(1, 0), (b["meet"] + 1, turn), (b["hold"], turn * .9), (b["cut"] + 9, 0)] for k, (turn, _) in kinds.items()}
        self.carry = {k: out for k, (_, out) in kinds.items()}
        return self

    def foot(self, x, z, *more):
        """The key of a foot on the ground at a point of the pair: height, turn, heel follow."""
        q = self.spot(x, 0, z)
        return (q[0], q[2], *more)

    # ---- the attacker
    def go(self, *keys):
        """The way of the root in pair space, y 0 is standing. The game eases between the keys like "inout" does."""
        first = keys[0][3]
        assert abs(first + self.far) < 0.5, f"he starts at {-self.far:.2f}, not at {first}"
        # the first frame is where the game puts him, to the hair; so is every key that says the same
        keys = [(f, x, y, -self.far if z == first else z) for f, x, y, z in keys]
        self.way = keys
        for f, x, y, z in keys:
            at = self.home.inv().point((x, y + 3, z))
            self.a.go(f, *at, 0, ease="inout")
        return self

    def guard(self, frame, ease=None, **changes):
        """The guard where the root is by then."""
        self.a.guard(frame, ease, **changes)
        d = self.a.place(frame).p
        if R.size(d) > 1e-6:
            for name in ("hips", "right", "left", "right_foot", "left_foot"):
                track = self.a.tracks[name]
                i = next(i for i, k in enumerate(track) if k[0] == frame)
                k = track[i]
                v = k[1]
                if name == "hips":
                    v = (*R.add(v[:3], d), *v[3:])
                elif name in C.HANDS:
                    v = (R.add(v[0], d), *v[1:])
                else:
                    v = (v[0] + d[0], v[1] + d[2], *v[2:])
                track[i] = (k[0], v, *k[2:])
        self.a.baked = None
        return self

    def stab(self, keys, push=(0, -1, 0), side=None, reach=True, only=None):
        """keys: (frame, way the blade points, studs from the hand to the chest, twist in degrees, optional shift of the point).
        Between the first and the last the hand goes with the chest."""
        side = side or self.lead
        full = [(k[0], (*R.unit(k[1]), k[2], k[3] if len(k) > 3 else 0, *(k[4] if len(k) > 4 else (0, 0, 0))), "flow") for k in keys]
        first, last = keys[0][0], keys[-1][0]
        self.points, self.aims = R.unit(keys[0][1]), {}
        for f in range(first, last + 1):
            v = C._sample(full, f)
            aim = self.aims[f] = R.unit(v[:3])
            up = R.sub(push, R.mul(aim, R.dot(push, aim)))
            a = radians(v[4])
            up = R.add(R.mul(R.unit(up), R.cos(a)), R.mul(R.cross(aim, R.unit(up)), R.sin(a)))
            at = R.sub(R.sub(R.add(self.aimed(f), v[5:8]), R.mul(aim, v[3])), R.mul(up, self.rest))
            self.a.key(f, "linear", pin=True, **{side: (at, aim, up)})
        if reach:
            self.a.hold(side, first, last)
        self.stabs.append((side, first, last))
        return self

    def hand(self, frame, aim, depth, twist=0, off=(0, 0, 0), push=(0, -1, 0)):
        """One value for a hand key that points at the chest of that frame, for the frames just before and after."""
        aim = R.unit(aim)
        up = R.unit(R.sub(push, R.mul(aim, R.dot(push, aim))))
        a = radians(twist)
        up = R.add(R.mul(up, R.cos(a)), R.mul(R.cross(aim, up), R.sin(a)))
        return (R.sub(R.sub(R.add(self.aimed(frame), off), R.mul(aim, depth)), R.mul(up, self.rest)), aim, up)

    def point(self, keys, push=(0, -1, 0), side=None):
        """The hand held out towards the chest without touching it, after the keys of the body. keys: (frame, reach from the shoulder, shift of the hand)."""
        side = side or self.lead
        full = [(k[0], (k[1], *(k[2] if len(k) > 2 else (0, 0, 0))), "flow") for k in keys]
        first, last, joint = keys[0][0], keys[-1][0], R.c0(side.capitalize() + "Shoulder")
        put = []
        for f in range(first, last + 1):
            pose, v = self.a.sample(f), C._sample(full, f)
            shoulder = self.a.place(f).point(R.torso(pose["hips"], pose["chest"])[1].point(joint))
            way = R.add(R.mul(R.unit(R.sub(self.chest(f), shoulder)), v[0]), v[1:4])
            if R.size(way) > 1.5:
                way = R.mul(R.unit(way), 1.5)
            at = R.add(shoulder, way)
            put.append((f, at, R.unit(R.sub(self.chest(f), at))))
        for f, at, aim in put:
            self.a.key(f, "linear", pin=True, **{side: (at, aim, push)})
        self.a.hold(side, first, last)
        self.stabs.append((side, first, last))
        return self

    def behind(self, frame, turn=(0, 0, 0), chest=(0, 0, 0), arm=(0, 0, -1.3), ease="inout", side=None, **more):
        """Hips so that the shoulder lies exactly one arm (from the shoulder to the hand, seen by the attacker) behind a hand that has a key here."""
        side = side or self.lead
        hand = next(k[1][0] for k in self.a.tracks[side] if k[0] == frame)
        shoulder = R.torso((0, 0, 0, *turn), chest)[1].point(R.c0(side.capitalize() + "Shoulder"))
        self.a.key(frame, ease, hips=(*R.sub(R.sub(hand, arm), shoulder), *turn), chest=chest, **more)
        return self

    def settle(self, right, left, turns=0, flips=0):
        """The guard at the end, the feet on its marks from right and left on. turns, flips: whole turns to the left and backwards made by then."""
        end, a = self.beats["length"], self.a
        self.guard(end, "inout", turns=turns)
        for name, f in (("right_foot", right), ("left_foot", left)):
            k = a.tracks[name][-1][1]
            k = (*k[:3], k[3] + 360 * turns, *k[4:])
            a.key(end, **{name: k}).key(f, **{name: k})
            a.plant(name.split("_")[0], f, end)
        if flips:
            h = a.tracks["hips"][-1][1]
            a.key(end, "inout", hips=(*h[:3], h[3] + 360 * flips, *h[4:]))
        return self

    def dry(self, most=0.29, wide=5, rounds=4):
        """Lifts the hips, softly before and after, wherever a knee or a shin would be deeper in the floor than a bevel hides."""
        n = self.a.length
        for _ in range(rounds):
            world = self.a.world()
            need = [max(0, R.FLOOR - most - min(M.lowest(b[s + q], s + q) for s in ("Right", "Left") for q in ("UpperLeg", "LowerLeg"))) for b in world]
            if max(need) < 0.01:
                break
            lift = [max(need[g] * 1.1 * (0.5 + 0.5 * R.cos(pi * (g - f) / wide)) for g in range(max(0, f - wide + 1), min(n, f + wide - 1) + 1)) for f in range(n + 1)]
            # the guard at both ends stays what it is
            self.a._shift([(0, v * min(1, f / 3, (n - f) / 3), 0) for f, v in enumerate(lift)])

    def solved(self):
        """The attacker as the game plays him: turns, and parts in pair space."""
        if getattr(self, "_solved", None) is None:
            self.dry()
            frames, self.misses = self.a.solve()
            on = lambda s, w: [any(k["part"] == s + w and k["first"] <= f <= k["last"] for k in self.a.contacts) for f in range(self.a.length + 1)]
            self.packed = C.pack(self.a, frames, {s: on(s, "Foot") for s in ("Right", "Left")}, {s: on(s, "Hand") for s in ("Right", "Left")})
            turns = [C.replay(self.packed, f) for f in range(self.a.length + 1)]
            self._solved = turns, [{n: self.home * cf for n, cf in b.items()} for b in self.a.world(turns)]
        return self._solved


    # ---- the attacker on the victim: a stone knee is a floor that moves
    def on(self, f, part, x, z):
        """The top of a part of the victim under a point of the pair, as a place in that part (surface.py)."""
        s, cf = self.rig.scale, self.seen()[f]["parts"][part]
        self.rig.skinned()
        px, pz, best, near = x / s, z / s, None, []
        for t in self.rig.skin[part]:
            (ax, ay, az), (bx, by, bz), (cx, cy, cz) = (cf.point(t[i:i + 3]) for i in (0, 3, 6))
            near.append((ax * s, az * s))
            d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz)
            if abs(d) < 1e-9:
                continue
            u, v = ((bz - cz) * (px - cx) + (cx - bx) * (pz - cz)) / d, ((cz - az) * (px - cx) + (ax - cx) * (pz - cz)) / d
            if u >= 0 and v >= 0 and u + v <= 1:
                y = u * ay + v * by + (1 - u - v) * cy
                best = y if best is None else max(best, y)
        assert best is not None, f"{part} is not under {x} {z} at f{f}: x {min(near)[0]:.1f} {max(near)[0]:.1f}, z {min(n[1] for n in near):.1f} {max(n[1] for n in near):.1f}"
        return part, cf.inv().point((px, best, pz))

    def near(self, f, part, x, y, z):
        """The point of the skin of a part of the victim that is nearest to a point of the pair, as a place in that part."""
        s, cf = self.rig.scale, self.seen()[f]["parts"][part]
        self.rig.skinned()
        q = cf.inv().point((x / s, y / s, z / s))
        points = {tuple(t[i:i + 3]) for t in self.rig.skin[part] for i in (0, 3, 6)}
        return part, min(points, key=lambda c: R.size(R.sub(c, q)))

    def of(self, f, place):
        """Where such a place is in a frame, seen by the attacker."""
        part, q = place
        return self.home.inv().point(R.mul(self.seen()[f]["parts"][part].point(q), self.rig.scale))

    def tread(self, side, first, last, place, turn=0, heel=0, more=0):
        """This foot stands on a place of the victim (on) and goes with it. more: studs over it, for a sloping top."""
        for f in range(first, last + 1):
            x, y, z = self.of(f, place)
            self.a.key(f, "linear", pin=True, **{side + "_foot": (x, z, 0, turn, heel, y + 3 + more)})
        self.a.plant(side, first, last)
        self.treads.append((side, first, last, place, "Foot"))
        return self

    def grab(self, side, first, last, place, aim, push=(0, -1, 0), off=(0, 0, 0)):
        """This hand holds on to a place of the victim and goes with it."""
        for f in range(first, last + 1):
            self.a.key(f, "linear", pin=True, **{side: (R.add(self.of(f, place), off), aim, push)})
        self.a.hold(side, first, last)
        self.treads.append((side, first, last, place, "Hand"))
        return self


# ---------------------------------------------------------------- what more than one race needs

# the golem on one knee, looking at the one who comes, in his own units: 2.8 studs
STONE = dict(hips=(.03, -1.06, .30, -6, -6, 2), chest=(-18, -4, 3), head=(-2, 6, 4), right=((1.95, -1.90, -.95), (.1, -.1, -1)), left=((-1.85, -1.75, -.85), (-.1, -.05, -1)),
             right_foot=(.82, 1.12, .10, -8, 58), left_foot=(-.84, -.62, 0, 12, 0))
STONE_BEATEN = dict(hips=(.03, -1.08, .32, -14, -6, 3), chest=(-32, -4, 5), head=(-30, 6, 10), right=((1.95, -2.10, -1.35), (.1, -.2, -1)), left=((-1.85, -2.0, -1.15), (-.1, -.2, -1)))


def gate(v, *keys):
    """The two leaves of the golem's gate: (frame, left, right, ease). The bolt falls as soon as they are further open than ajar."""
    for f, left, right, *ease in keys:
        v.extra("ChestLeft", f, (0, left, 0), *(ease or ("inout",)))
        v.extra("ChestRight", f, (0, -right, 0), *(ease or ("inout",)))
    wide = next((f for f, left, right, *_ in keys if left > 40), 0)
    v.extra("Bolt", max(0, wide - 3), (0, 0, 0 if wide else -84)).extra("Bolt", wide + 5, (0, 0, -84), "in")


def heartbeat(v, *keys):
    """(frame, how strong, turn): it throws itself about in there."""
    for f, strong, turn in keys:
        v.extra("Heart", f, (7 * strong, turn, 9 * strong), "out")


# the boss on one knee, before and after
KNEEL = dict(hips=(0, -0.98, 0.20, 2, -4, 2), chest=(-14, 4, 3), head=(-6, 6, 4), right=((1.75, -1.15, -0.70), (0.70, -0.40, -0.45)),
             left=((-1.35, -1.30, -0.95), (0.1, -0.5, -1)), right_foot=(0.70, 1.30, 0.10, -10, 58), left_foot=(-0.80, -0.75, 0, 14, 0))
BEATEN = {"chest": (-28, 4, 3), "head": (-24, 6, 6)}


def lands(v, f, x, z, yaw=0, arms=True, up=1.0):
    """An oni comes down on its back at f, bounces and lies there by f + 13. x, z of the hips in its own units."""
    v.key(f, "in", hips=(x, -1.05, z, 88, yaw, 0), chest=(-6, 0, 0), head=(-22, 8, 0), ride=1, gaze=0, right_foot=(0.85, -0.8, 0.5, -26, 0), left_foot=(-0.72, -0.5, 0.3, 24, 0))
    if arms:
        v.key(f + 2, "out", right=((2.25, 0.5, -0.4), (0.85, 0.1, 0.1), "hips"), left=((-2.1, 0.6, -0.5), (-0.4, 0.7, -0.5), "hips"))
    v.key(f + 6, "out", hips=(x, -1.05 + 0.15 * up, z + 0.12, 90, yaw, 1), chest=(-16, 0, 0))
    v.key(f + 13, "in", hips=(x, -1.22, z + 0.2, 86, yaw, 0), chest=(-11, 0, 0), head=(-32, 12, 0), right_foot=(0.85, -0.5, 0.2, -30, 0), left_foot=(-0.72, -0.2, 0, 26, 0))
    v.key(f + 13, "inout", right=((2.2, 0.05, -0.30), (0.88, -0.35, 0.32), "hips"), left=((-2.15, 0.25, -0.35), (-0.3, 0.6, -0.7), "hips"))


def jaw(v, *keys):
    for f, w in keys:
        v.extra("Jaw", f, (w, 0, 0))


SHUT, SQUINT, WIDE = (-130, 0, 0), (-34, 0, 0), (18, 0, 0)


def eyes(v, *keys):
    for f, e in keys:
        v.key(f, "linear", RightEye=e, LeftEye=e)


# ---------------------------------------------------------------- export

def victim_lua(raw, tab, marks=None):
    words = ", ".join(f"{k} = {round(v, 3)}" for k, v in (marks or {}).items())
    out = [f"length = {raw['length']},", f"fps = {raw['fps']},", f"marks = {{ {words} }}," if words else "marks = {},", "joints = {"]
    out += [f'\t{joint} = "{C.text(flat, 4)}",' for joint, flat in raw["joints"].items()]
    out += ["},", f'root = "{C.text(raw["root"], 3)}",']
    if raw.get("scale"):
        out.append("scale = { " + ", ".join(map(str, raw["scale"])) + " },")
    return [tab + line for line in out]


def attacker_lua(p, tab):
    p.solved()
    raw = p.packed
    out = [f"length = {raw['length']},", "fps = 60,", "marks = {},", "joints = {"]
    out += [f'\t{joint} = "{C.text(flat, 4)}",' for joint, flat in raw["joints"].items()]
    return [tab + line for line in out + ["},", f'root = "{C.text(raw["root"], 3)}",']]


def pair_lua(pairs, people=()):
    """pairs of one size: the first one gives the attacker, and a body that needs one of its own brings it (rest).
    people: enemies with six blocks (r6/pair6.Person), only for an attacker who has them too."""
    p = pairs[0]
    out = [f"\t{p.size} = {{", "\t\tattacker = {", *attacker_lua(p, "\t\t\t"), "\t\t},"]
    own = [q for q in pairs[1:] if q.rest and hasattr(q, "host")]
    if own:
        out.append("\t\tattackers = {")
        for q in own:
            out += [f"\t\t\t{q.made} = {{", *attacker_lua(q, "\t\t\t\t"), "\t\t\t},"]
        out.append("\t\t},")
    out.append("\t\tvictims = {")
    for q in pairs:
        if not q.rig.data.get("stands_in"):
            q.seen()
            marks = {**({"rest": q.rest} if q.rest else {}), **({"own": 0} if q.made == "thorn_golem" else {})}
            out += [f"\t\t\t{q.made} = {{", *victim_lua(q.raw, "\t\t\t\t", marks), "\t\t\t},"]
    for q in people:
        out += q.lua("\t\t\t")
    return out + ["\t\t},", "\t},"]


def angles_xyz(cf):
    """The three numbers of CFrame.Angles, degrees."""
    from math import asin, atan2, degrees
    x, y, z = cf.x, cf.y, cf.z
    return tuple(degrees(a) for a in (atan2(-z[1], z[2]), asin(R.clamp(z[0], -1, 1)), atan2(-y[0], x[0])))


def stand_in(p, count=11):
    """Few keys that come close to the drawn victim, for the kinds that have no clip of their own."""
    s, stand = p.rig.scale, p.rig.data["stand"]
    names = [j for j in ("Waist", "Neck", "RightShoulder", "LeftShoulder", "RightElbow", "LeftElbow", "RightHip", "LeftHip", "RightKnee",
                         "LeftKnee", "RightAnkle", "LeftAnkle") if j in p.rig.skeleton.names]
    lines, last = [], None
    for f, one in enumerate(p.seen()):
        body = one["parts"][p.rig.skeleton.joints[0][2]]
        mid = (0, stand / s, 0)
        at = R.sub(R.mul(body.point(mid), s), R.mul(mid, s))
        v = [*at, *(c * 180 / pi for c in R.to_euler(body)), *(max(0.72, min(1.3, c)) for c in one["squash"])]
        for n in names:
            v += angles_xyz(one["turns"][n])
        if last:
            # the same turn can be said in two ways, the one that goes on from the frame before is meant
            for i in (3, *range(9, len(v), 3)):
                mid = i if i == 3 else i + 1
                other = [180 - c if j == mid else c + 180 for j, c in enumerate(v[i:i + 3], i)]
                ways = [[c + 360 * round((o - c) / 360) for c, o in zip(w, last[i:i + 3])] for w in (v[i:i + 3], other)]
                v[i:i + 3] = min(ways, key=lambda w: sum(abs(c - o) for c, o in zip(w, last[i:i + 3])))
        lines.append(v)
        last = v
    weight = [8] * 3 + [0.35] * 3 + [30] * 3 + [0.12] * (3 * len(names))
    keep = {0, p.beats["contact"], p.beats["hold"], p.beats["cut"], len(lines) - 1}

    def between(f, ks):
        a, b = max(k for k in ks if k <= f), min(k for k in ks if k >= f)
        x = (f - a) / (b - a) if b > a else 0
        x = x * x * (3 - 2 * x)
        return [i + (j - i) * x for i, j in zip(lines[a], lines[b])]
    while len(keep) < count:
        def off(f):
            return sum(((a - b) * w) ** 2 for a, b, w in zip(lines[f], between(f, keep), weight))
        keep.add(max((f for f in range(len(lines)) if all(abs(f - k) > 2 for k in keep)), key=off))
    out = []
    say = lambda v, d: "{ " + ", ".join(M.num(round(c, d)) for c in v) + " }"
    for f in sorted(keep):
        v = lines[f]
        parts = [f"t = {M.num(f / FPS)}", f"at = {say(v[:3], 2)}", f"turn = {say(v[3:6], 0)}"]
        if any(abs(c - 1) > 0.02 for l in lines for c in l[6:9]):
            parts.append(f"squash = {say(v[6:9], 2)}")
        if names:
            parts.append("joints = { " + ", ".join(f"{n} = {say(v[9 + 3 * i:12 + 3 * i], 0)}" for i, n in enumerate(names)) + " }")
        out.append("{ " + ", ".join(parts) + " },")
    return out


def entry_lua(p, about):
    b, t = p.beats, lambda f: M.num(f / FPS)
    rough = stand_in(p)
    if p.size == "giant":
        # there is one of these and it has its clip, so three keys are enough
        rough = [rough[0], rough[len(rough) // 2], rough[-1]]
    out = [f"\t\t-- {about}", f"\t\t{p.size} = {{", "\t\t\tbeats = {"]
    out += [f"\t\t\t\t{n} = {t(b[n])}," for n in ("meet", "contact", "hold", "cut", "free", "length")]
    out += [f"\t\t\t\tblows = {{ {{ at = {t(b['contact'])}, part = {p.blows[0]} }}, {{ at = {t(b['cut'])}, part = {p.blows[1]} }} }},", "\t\t\t},",
            f"\t\t\tgap = {M.num(p.gap)},", f'\t\t\tmade = "{p.made}",']
    if p.both:
        out.append("\t\t\tboth = true,")
    if p.way:
        out += ["\t\t\ttravel = {"] + ["\t\t\t\t{ " + ", ".join(M.num(round(v, 3)) for v in (k[0] / FPS, *k[1:])) + " }," for k in p.way] + ["\t\t\t},"]
    out += [f"\t\t\tattacker = still({t(b['length'])}),", "\t\t\tvictim = {"] + ["\t\t\t\t" + line for line in rough] + ["\t\t\t},", "\t\t},"]
    return out


# ---------------------------------------------------------------- checks

def off_line(hand, point):
    """How far a point is from the line a hand points along, and how far along it."""
    aim = R.mul(hand.z, -1)
    to = R.sub(point, hand.p)
    along = R.dot(to, aim)
    return R.size(R.sub(to, R.mul(aim, along))), along


def report(p):
    b = p.beats
    turns, world = p.solved()
    seen = p.seen()
    out = [f"{p.race} {p.size}: {b['length']} frames = {b['length'] / FPS:.2f} s, " + " ".join(f"{n} {f}" for n, f in b.items())]
    if not (84 - 6 <= b["length"] <= (156 if p.size in ("boss", "giant") else 114)) or not 27 <= b["hold"] - b["contact"] <= 36 or not 2 <= b["cut"] - b["hold"] <= 7 or b["meet"] > 12:
        out.append("!! the beats are outside of the contract")
    part = p.rig.data["chest"]
    lead = p.lead.capitalize() + "Hand"
    near, tip = C.blade(p.weapon)
    lines = [off_line(world[f][lead], R.add(seen[f]["at"][part].p, R.mul(world[f][lead].y, p.rest))) for f in range(b["length"] + 1)]
    held = range(b["contact"], b["hold"] + 1)
    worst = max((lines[f][0], f) for f in held)
    depth = [lines[f][1] for f in held]
    bad = worst[0] > NEAR
    out.append(f"{'!! ' if bad else ''}{lead} line to the chest: {worst[0]:.3f} at most (f{worst[1]}), chest {min(depth):.2f} to {max(depth):.2f} along it, tip at {tip:.2f}")
    if p.blunt:
        out.append(f"a blunt weapon: its end is {min(depth) - tip:.2f} to {max(depth) - tip:.2f} in front of the middle of the chest")
    elif max(depth) > tip - DEEP:
        out.append(f"!! the tip only just reaches the chest: {tip - max(depth):.2f} behind its middle")
    out.append("chest seen by the attacker " + "  ".join(f"f{f} " + " ".join(f"{c:.1f}" for c in p.chest(f)) for f in sorted({0, *held[::6], b["contact"], b["hold"], b["cut"]})))
    if "--keys" in sys.argv:
        ask = [p.a.sample(f) for f in range(b["length"] + 1)]
        for f in sorted({*range(max(0, b["contact"] - 3), b["hold"] + 1, 4), b["contact"], b["hold"]}):
            h, s = ask[f][side.lower() if (side := p.lead) else ""].p, R.torso(ask[f]["hips"], ask[f]["chest"])[1].point(R.c0(p.lead.capitalize() + "Shoulder"))
            out.append(f"   f{f} hand " + " ".join(f"{c:+.2f}" for c in h) + "  shoulder " + " ".join(f"{c:+.2f}" for c in s) + f"  apart {R.size(R.sub(h, s)):.2f}")
    # how the held contact moves
    drift = [R.size(R.sub(world[f + 1][lead].p, world[f][lead].p)) for f in held if f < b["hold"]]
    still = max((sum(1 for _ in run) for run in _still(drift)), default=0)
    if still > 6:
        out.append(f"!! the hold is frozen for {still} frames")
    side = "Right" if lead[0] == "R" else "Left"
    tips = [p.home.inv().point((w[side + "Hand"] * CF(R.WEAPON_AT)).point((0, 0, -tip))) for w in world]
    speed = [0] + [R.size(R.sub(y, x)) for x, y in zip(tips, tips[1:])]
    out.append("tip speed " + " ".join(f"{s:.1f}" for s in speed))
    for name in ("contact", "cut"):
        f = b[name]
        window = range(max(1, f - 8), min(len(speed), f + 5))
        top = max(window, key=lambda g: speed[g])
        out.append(f"{name} f{f}: fastest at f{top} ({top - f:+d}) with {speed[top]:.2f} studs a frame")
    hips = [t["Root"].p for t in turns]
    side_, up = max(max(abs(h[0]), abs(h[2])) for h in hips), max(h[1] for h in hips)
    out.append(f"{'!! ' if side_ > 2.5 or up > 6 else ''}hips against the root: {side_:.2f} to a side, {up:+.2f} up, {min(h[1] for h in hips):+.2f} down")
    ground = lambda f: min(min(c.point(q)[1] for q in p.rig.points[n]) for n, c in seen[f]["parts"].items() if n in p.rig.points and n != "Club" and not n.startswith(("Whip", "Sword", "Skirt"))) * seen[f]["squash"][1] * p.rig.scale
    low = [ground(f) for f in range(b["length"] + 1)]
    if min(low) < -0.35:
        out.append(f"!! the victim is {-min(low):.2f} in the floor at f{low.index(min(low))}")
    out.append(f"victim: lowest {min(low):.2f}, highest off the floor {max(low):.2f} at f{low.index(max(low))}, {low[-1]:.2f} at the end")
    if p.rig.data["rig"] in ("oni", "wendigo") and p.size not in ("boss", "giant"):
        front = R.mul(seen[-1]["at"]["UpperTorso"].z, -1)
        if front[1] < 0.6:
            out.append(f"!! the victim does not end on its back: its chest looks {front[1]:.2f} up")
    for n in p.rig.skeleton.names:
        q = [one["turns"][n].quat() for one in seen]
        step = [R.quat_angle(i, j) for i, j in zip(q, q[1:])]
        if max(step) > 40 and n not in ("RightEye", "LeftEye", "Jaw") and not n.startswith(("Whip", "Skirt", "Sword")):
            out.append(f"!  victim {n} turns {max(step):.0f} degrees into f{step.index(max(step)) + 1}")
    # bodies in each other. Limbs are blocks a stud thick, so only what is deep in the trunk counts
    trunk = [n for n in ("UpperTorso", "LowerTorso", "Head", "Top", "Body") if n in p.rig.size]
    worst = {}
    for f in range(b["length"] + 1):
        for mine, size in R.SIZES.items():
            if mine.endswith("Hand"):
                continue
            pts = M.corners(world[f][mine], tuple(s * 0.8 for s in size))
            for other in trunk:
                box = seen[f]["at"][other]
                dims = tuple(s * p.rig.scale * q * 0.72 for s, q in zip(p.rig.size[other], seen[f]["squash"]))
                d = max(M.depth(box.back(R.sub(q, box.p)), ((0, 0, 0), dims)) for q in pts)
                if d > 0.3:
                    worst.setdefault((mine, other), []).append((d, f))
    for (mine, other), hits in worst.items():
        out.append(f"!  {mine} is in its {other}: {C._runs([f for _, f in hits])}, deepest {max(hits)[0]:.2f}")
    missed = [(m[side], f) for f, m in enumerate(p.misses) if f in held and m[side] > 0.05]
    if missed:
        out.append(f"!! the hand is {max(missed)[0]:.2f} short of its place: {C._runs([f for _, f in missed])}")
    for side, first, last, place, limb in p.treads:
        name, spot = side.capitalize() + limb, M.SOLE if limb == "Foot" else (0, 0, 0)
        at = [R.sub(p.home.inv().point(world[f][name].point(spot)), p.of(f, place)) for f in range(first, last + 1)]
        mid = R.mul(R.add(at[0], at[-1]), 0.5) if len(at) < 3 else sorted(at)[len(at) // 2]
        gone = max((R.size(R.sub(q, mid)), first + i) for i, q in enumerate(at))
        out.append(f"{'!! ' if gone[0] > 0.1 else ''}{name} on its {place[0]} f{first}-f{last}: slides {gone[0]:.3f} at most (f{gone[1]})")
    if p.treads:
        # movelib takes the height of the next step for the floor on the way there; only the real one counts here
        for part in ("Foot", "LowerLeg", "UpperLeg", "UpperTorso", "Head"):
            for side in (("Right", "Left") if part.endswith(("Foot", "Leg")) else ("",)):
                deep = [(-M.lowest(w[side + part], side + part), f) for f, w in enumerate(world)]
                if max(deep)[0] > (0.12 if part == "Foot" else 0.3):
                    out.append(f"!! {side + part} is {max(deep)[0]:.2f} in the ground at f{max(deep)[1]}")
    for line in M.report(p.a):
        if p.treads and ("in the floor" in line or "brushes the floor" in line):
            continue
        if re.search(r"(\w+) holds f(\d+)-f(\d+)", line) and (m := re.search(r"(Left|Right)(Foot|Hand) holds f(\d+)-f(\d+)", line)) and any(
                (m[1].lower(), int(m[3]), int(m[4]), m[2]) == (s, a, b, l) for s, a, b, _, l in p.treads):
            continue
        if "cannot reach its place at" in line and "Hand" in line:
            continue
        turn = re.search(r"turns (\d+) degrees into f(\d+)", line)
        if turn:
            # the strike and the way out are meant to be over before they are seen
            f, near_ = int(turn[2]), 45
            quick = any(b[n] - 5 <= f <= b[n] + 3 for n in ("contact", "cut"))
            if int(turn[1]) <= (near_ if quick else 28):
                continue
        if line.startswith("!!") and not ("Hand holds" in line) and "in the floor: " not in line or line.startswith("!!") and "in the floor" in line:
            out.append(line)
        elif "runs through the body" in line or "(right) is in the floor" in line or "is stretched" in line:
            out.append(line)
    return out


def air(q, step=2):
    """How much room there is between his head and trunk and the skin of the victim: {his part: (studs, below 0 is inside, frame, part of the victim)},
    from the moment they meet to the cut."""
    world, seen, s, out = q.solved()[1], q.seen(), q.rig.scale, {}
    q.rig.skinned()
    if not hasattr(q.rig, "bare"):
        q.rig.bare = {n: list({tuple(t[i:i + 3]) for t in tri for i in (0, 3, 6)})[::2] for n, tri in q.rig.skin.items()}
    for f in range(q.beats["meet"], q.beats["cut"] + 1, step):
        one = seen[f]
        for mine in ("Head", "UpperTorso"):
            box, half = world[f][mine], R.mul(R.SIZES[mine], 0.5)
            for part, points in q.rig.bare.items():
                cf, mid, sq = one["parts"][part], one["at"][part].p, one["squash"]
                if R.size(R.sub(mid, box.p)) > 5 + max(q.rig.size[part]) * s:
                    continue
                for v in points:
                    w = R.mul(cf.point(v), s)
                    p = box.back(R.sub((w[0] * sq[0], w[1] * sq[1], w[2] * sq[2]), box.p))
                    over = [abs(c) - h for c, h in zip(p, half)]
                    gap = max(over) if max(over) < 0 else sum(max(0, c) ** 2 for c in over) ** .5
                    if gap < out.get(mine, (9,))[0]:
                        out[mine] = (round(gap, 2), f, part)
    return out


def _still(drift):
    run = []
    for d in drift:
        if d < 0.004:
            run.append(d)
        elif run:
            yield run
            run = []
    if run:
        yield run
