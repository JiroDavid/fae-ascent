"""Movement clips: a Clip whose body really goes somewhere. art/combat/movement.py has the clips, moves.py the commands.

A combat clip stands on its spot and the kit does the travelling. A mantle or a roll only makes sense along its way, so here
everything is keyed in the space the clip starts in (floor at y -3, -z ahead) and `travel` says where the root goes in it.
Export takes the travel out again: the joints are what the body does around its root, the travel is data next to them.

    c = Move("roll", "blade", 34)
    c.go(0, 0, 0, 0); c.go(22, 0, 0, -12, ease="out")     # frame, x, y, z of the root, optional yaw
    c.key(0, hips=..., right_foot=(x, z, height, turn, heel, base))   # base: height of the ground under that foot
    c.key(4, right_tuck=(x, up, z, turn, toes), right_tucked=1)       # a foot held by the body instead of the ground
    c.surface = CF(...); c.key(9, right_wall=(...), right_on=1)       # a foot on another surface, a wall
    c.plant("right", 16, 34)                              # this foot may not move from f16 to f34: checked
    c.hold("left", 6, 14)                                 # nor this hand
    c.window(0, 6, "hand", at=(0, 1.9, -1.1))             # the warp may bend the root until this point is reached at f6
"""
from math import sqrt, pi

import clip as C
import rigmath as R
from rigmath import CF, move

FPS = C.FPS
EXTRA = {"right_wall": (0, 0, 0, 0, 0), "left_wall": (0, 0, 0, 0, 0), "right_on": (0,), "left_on": (0,),
         "right_tuck": (0.5, 0, 0, 0, 0), "left_tuck": (-0.5, 0, 0, 0, 0), "right_tucked": (0,), "left_tucked": (0,),
         "right_bend": (0,), "left_bend": (0,)}        # 1: the elbow follows right_elbow, 0: it goes by itself
BALL, HEEL, SOLE = (0, -0.15, -0.4), (0, -0.15, 0.4), (0, -0.15, 0)
PALM = (0, -0.15, 0)                 # what src/client/Warp.luau puts on the lip
# which weapons each set of clips is checked with; the first one is drawn. The lute is in the left hand and plays the base
# clips mirrored, see src/client/MoveSampler.luau
CLASSES = {"base": ("blade", "rapier", "sword_shield"), "light": ("daggers", "claws"), "long": ("staff", "scythe"),
           "heavy": ("greatsword", "hammer")}
PARTS = {"Root": "LowerTorso", "Waist": "UpperTorso", "Neck": "Head", **{side + joint: side + part for side in ("Right", "Left") for joint, part in (
    ("Shoulder", "UpperArm"), ("Elbow", "LowerArm"), ("Wrist", "Hand"), ("Hip", "UpperLeg"), ("Knee", "LowerLeg"), ("Ankle", "Foot"))}}
MASS = {"LowerTorso": 1.2, "UpperTorso": 3.6, "Head": 1.0, "UpperArm": 0.5, "LowerArm": 0.4, "Hand": 0.15, "UpperLeg": 1.1,
        "LowerLeg": 0.8, "Foot": 0.25}


def foot6(value):
    return tuple(float(c) for c in value) + (0.0,) * (6 - len(value))


class Move(C.Clip):
    def __init__(self, name, weapon, length, loop=False, kind="base", drive="engine"):
        super().__init__(name, weapon, length)
        self.loop, self.kind, self.drive = loop, kind, drive
        self.extra = {n: [] for n in EXTRA}
        self.travel = []
        self.flow = (0, 0, 0)            # studs a frame the ground moves under a loop, for the checks
        self.surface = CF()
        self.contacts, self.windows, self.blocks = [], [], []
        self.leaves = None               # what the root has to do from its last frame on, for the reader of the data
        self.info = {}
        self.fast, self.sharp = 24, 14   # degrees a frame a free limb may turn, and by how much that may change
        self.arms = None                 # the same two numbers for the arms alone, where the body turns fast under a still blade
        self.exact = set()               # frames the clean-up of _spline leaves as they are keyed
        self.along = False               # True: hips are keyed as seen from the travelling root, not from where it started

    # ---- writing
    def key(self, frame, ease=None, path="chest", pin=False, **channels):
        for name in list(channels):
            if name in EXTRA:
                value = channels.pop(name)
                value = tuple(map(float, value)) if isinstance(value, (tuple, list)) else (float(value),)
                value += (0.0,) * (len(EXTRA[name]) - len(value))
                how = (ease.get(name, ease.get("*")) if isinstance(ease, dict) else ease) or ("flow" if name.endswith(("_tuck", "_wall")) else "inout")
                track = self.extra[name]
                track[:] = sorted([k for k in track if k[0] != frame] + [(frame, value, how, True, path)], key=lambda k: k[0])
        super().key(frame, ease, path, pin, **channels)
        for name in C.FEET:
            self.tracks[name] = [(k[0], foot6(k[1]), *k[2:]) for k in self.tracks[name]]
        return self

    def go(self, frame, x, y, z, yaw=0, ease="flow"):
        self.travel = sorted([k for k in self.travel if k[0] != frame] + [(frame, (x, y, z, yaw), ease, True, "chest")],
                             key=lambda k: k[0])
        self.baked = None
        return self

    def way(self, fn, first=0, last=None):
        """The travel as a function of the frame, x y z yaw."""
        for f in range(first, (self.length if last is None else last) + 1):
            self.go(f, *fn(f), ease="linear")
        return self

    def plant(self, side, first, last, on=BALL):
        self.contacts.append({"part": side.capitalize() + "Foot", "first": first, "last": last, "on": on})
        return self

    def hold(self, side, first, last):
        self.contacts.append({"part": side.capitalize() + "Hand", "first": first, "last": last, "on": PALM})
        return self

    def window(self, first, last, target, at, rotate="match"):
        """target hand, foot; at: the point, in the space the clip starts in, that has to lie on the real thing at `last`."""
        self.windows.append({"first": first, "last": last, "target": target, "at": at, "rotate": rotate})
        return self

    # ---- reading
    def _track(self, name):
        keys = super()._track(name)
        if name in C.FEET:
            keys = [(k[0], foot6(k[1]), *k[2:]) for k in keys]
        if name == "hips" and self.along and self.travel:
            out = []
            for f in range(self.length + 1):
                h, at = C._sample(keys, f), self.place(f)
                out.append((f, (*at.point(h[:3]), h[3], h[4] + C._sample(self.travel, f)[3], h[5]), "linear", True, "chest"))
            return out
        return self._round(keys)

    def _round(self, keys):
        """The keys of a loop once more before and after it, so it runs over its seam like over any other key."""
        if not self.loop or len(keys) < 2:
            return keys
        n = self.length
        return [(k[0] - n, *k[1:]) for k in keys if k[0] < n] + keys + [(k[0] + n, *k[1:]) for k in keys if k[0] > 0]

    def _extra(self, name, frame):
        keys = self.extra[name]
        return C._sample(self._round(keys), frame) if keys else EXTRA[name]

    def place(self, frame):
        """Where the root is, in the space the clip starts in."""
        if not self.travel:
            return CF()
        x, y, z, yaw = C._sample(self.travel, frame)
        return CF((x, y, z)) * R.ry(yaw * pi / 180)

    def carried(self, frame):
        """place, and for a loop how far the ground has gone by."""
        at = self.place(frame)
        return at.at(R.add(at.p, R.mul(self.flow, frame)))

    def sample(self, frame, resolved=True):
        tracks = self._resolve()
        pose = {n: C._sample(tracks[n], frame) for n in C.REST if n not in C.HANDS}
        hips = pose["hips"]
        whole = R.motion(hips)
        upper = R.torso(hips, pose["chest"])[1]
        home = self.place(frame).inv()
        for name in C.FEET:
            side = name.split("_")[0]
            still = any(k["part"] == side.capitalize() + "Foot" and k["first"] <= frame <= k["last"] for k in self.contacts)
            spec = pose[name] if still else C._step(tracks[name], frame, pose[name], 0)
            cf = move(0, pose[name][5], 0) * R.sole(spec[:5], (0, CF()))
            on, held = self._extra(side + "_on", frame)[0], self._extra(side + "_tucked", frame)[0]
            if on > 0:
                keys = self._round(self.extra[side + "_wall"])
                wall = C._sample(keys, frame)
                cf = R.blend(cf, self.surface * R.sole((wall if still else C._step(keys, frame, wall, 0))[:5], (0, CF())), on)
            if held > 0:
                x, up, z, turn, toes = self._extra(side + "_tuck", frame)
                cf = R.blend(cf, whole * move(x, R.FLOOR + up, z) * R.ry(turn * pi / 180) * R.rx(-toes * pi / 180), held)
            pose[name] = home * cf if resolved else pose[name]

        def torso_at(f):
            return R.torso(C._sample(tracks["hips"], f), C._sample(tracks["chest"], f))[1]
        for name in C.HANDS:
            cf = C._hand(tracks[name], frame, R.c0("RightShoulder" if name == "right" else "LeftShoulder"), upper, torso_at)
            pose[name] = home * upper * cf if resolved else cf
        if resolved:
            at = home.point(hips[:3])
            yaw = C._sample(self.travel, frame)[3] if self.travel else 0
            pose["hips"] = (*at, hips[3], hips[4] - yaw, hips[5])
            for name in ("gaze", "grip", "grip_at", "ride"):
                pose[name] = pose[name][0]
            pose["holder"] = self.holder
            if self.info.get("ground") != "none" and not self.blocks:
                for side in C.HANDS:
                    if side.capitalize() in C.HELD.get(self.weapon, ("Right",)):
                        pose[side] = self._above_floor(pose[side], side, frame)
            lower, upper = R.torso(pose["hips"], pose["chest"])
            hands = {"right": pose["right"], "left": pose["left"]}
            if pose["grip"] > 0:
                lead, other = ("right", "left") if self.holder == "right" else ("left", "right")
                at = hands[lead].point((0, 0, pose["grip_at"]))
                hands[other] = hands[other].at(R.add(R.mul(hands[other].p, 1 - pose["grip"]), R.mul(at, pose["grip"])))
            for side in ("right", "left"):
                big = side.capitalize()
                arm = carried_pole(side + "_arm", upper.back(R.sub(hands[side].point(R.c1(big + "Wrist")), upper.point(R.c0(big + "Shoulder")))))
                want = pose[side + "_elbow"]
                x = self._extra(side + "_bend", frame)[0]
                pose[side + "_elbow"] = R.add(R.mul(arm, 1 - x), R.mul(R.unit(want), x))
                foot = (pose[side + "_foot"] * R.FOOT).p
                pose[side + "_knee"] = carried_pole(side + "_leg", lower.back(R.sub(foot, lower.point(R.c0(big + "Hip")))))
        return pose

    def _above_floor(self, hand, side, frame):
        """Turns a hand, and lifts it when it has to, until the longest weapon of the class lies on the ground instead of in it."""
        if any(k["part"] == side.capitalize() + "Hand" and k["first"] <= frame <= k["last"] for k in self.contacts):
            return hand
        floor, grip = R.FLOOR + 0.06, CF(R.WEAPON_AT)
        front, back = max(C.blade(w)[1] for w in CLASSES[self.kind]), max(C.butt(w) for w in CLASSES[self.kind])
        aim = R.mul(hand.z, -1)
        high = max((hand * grip).p[1], floor + 0.25)
        low, top = (floor - high) / front, (high - floor) / max(back, 0.05)
        want = min(max(aim[1], low), max(top, low))
        if abs(want - aim[1]) < 1e-3 and high == (hand * grip).p[1]:
            return hand
        flat = sqrt(aim[0] ** 2 + aim[2] ** 2) or 1e-6
        k = sqrt(max(0, 1 - want * want)) / flat
        new = (aim[0] * k, want, aim[2] * k)
        axis, c = R.cross(aim, new), R.dot(aim, new)

        def turn(v):
            return R.add(R.add(R.mul(v, c), R.cross(axis, v)), R.mul(axis, R.dot(axis, v) / (1 + c)))
        out = CF(hand.p, turn(hand.x), turn(hand.y), turn(hand.z))
        return out.at(R.add(hand.p, (0, max(0, high - (out * grip).p[1]), 0)))

    def solve(self):
        sides, frames, misses = {}, [], []
        if self.loop:
            # which way round the arms are solved has to be the same on both ends
            for f in range(self.length - 5, self.length):
                R.solve(self.sample(f), sides)
        for f in range(self.length + 1):
            miss = {}
            frames.append(R.solve(self.sample(f), sides, miss))
            misses.append(miss)
        for _ in range(3):
            self._spline(frames)
            if not self._clear(frames):
                break
        return frames, misses

    def _clear(self, frames):
        """Lifts a foot that is on its way somewhere out of the floor and the stone. True when there was one."""
        found = False
        for side in ("Right", "Left"):
            name = side + "Foot"
            fixed = {0, self.length} | {f for k in self.contacts if k["part"] == name for f in range(k["first"], k["last"] + 1)}
            for f, t in enumerate(frames):
                if f in fixed:
                    continue
                at = self.carried(f)
                body = R.forward(t)
                foot = at * body[name]
                push = (0, 0, 0)
                ground = ground_of(self, name, f) if self.info.get("ground") != "none" else None
                if ground is not None and lowest(foot, name) < ground - 0.02:
                    push = (0, ground - lowest(foot, name), 0)
                for mid, size in self.blocks:
                    deep = [p for p in corners(foot, R.SIZES[name]) if depth(p, (mid, size)) > 0.04]
                    if deep:
                        up = mid[1] + size[1] / 2 - min(p[1] for p in deep)
                        out = mid[2] + size[2] / 2 - min(p[2] for p in deep)
                        on = max(p[2] for p in deep) - (mid[2] - size[2] / 2)
                        push = min(((0, up, 0), (0, 0, out), (0, 0, -on)), key=R.size)
                if R.size(push) < 0.01:
                    continue
                found = True
                foot = body[name].at(R.add(body[name].p, at.back(push)))
                ankle = foot.point(R.c1(side + "Ankle"))
                lower = body["LowerTorso"]
                pole = lower.turn(carried_pole(side.lower() + "_leg", lower.back(R.sub(ankle, lower.point(R.c0(side + "Hip"))))))
                thigh, shin = R.limb({}, lower, side + "Hip", side + "Knee", side + "Ankle", ankle, pole, True)
                t[side + "Hip"] = R.between(lower, side + "Hip", thigh)
                t[side + "Knee"] = R.between(thigh, side + "Knee", shin)
                t[side + "Ankle"] = R.between(shin, side + "Ankle", foot.at(shin.point(R.c0(side + "Ankle"))) * CF(R.mul(R.c1(side + "Ankle"), -1)))
        return found

    def _spline(self, frames):
        """Spreads a turn of a free limb that is too fast over the frames next to it. Where a hand holds on or a foot stands
        nothing is touched, and neither are the first and the last frame, the hips and the chest: contacts stay exact."""
        n = self.length
        for limb, joints in (("Hand", ("Shoulder", "Elbow", "Wrist")), ("Foot", ("Hip", "Knee", "Ankle"))):
            for side in ("Right", "Left"):
                fast, sharp = (self.arms if limb == "Hand" else None) or (self.fast, self.sharp)
                fixed = (set() if self.loop else {0, n}) | self.exact
                for k in self.contacts:
                    if k["part"] == side + limb:
                        fixed |= set(range(k["first"], k["last"] + 1))
                for joint in joints:
                    q = [t[side + joint].quat() for t in frames]
                    for i in range(1, n + 1):
                        if sum(a * b for a, b in zip(q[i - 1], q[i])) < 0:
                            q[i] = tuple(-c for c in q[i])
                    for _ in range(400):
                        step = [R.quat_angle(a, b) for a, b in zip(q, q[1:])]
                        if self.loop:
                            q = q + [near(q[1], q[n])]
                        side_of = lambda i: R.slerp(q[i - 1] if i else near(q[n - 1], q[0]), q[i + 1], 0.5)
                        turn = [R.quat_angle(side_of(i), q[i]) * 2 if self.loop or 0 < i < n else 0 for i in range(n + 1)]
                        bad = {i + d for i, v in enumerate(step) if v > fast for d in (0, 1)}
                        bad |= {i for i, v in enumerate(turn) if v > sharp}
                        bad -= fixed
                        if not bad:
                            break
                        new = list(q)
                        for i in bad:
                            new[i] = R.slerp(q[i], side_of(i), 0.5)
                        if self.loop:
                            new = new[:n] + [near(new[0], new[n - 1])]
                        q = new
                    for t, v in zip(frames, q):
                        t[side + joint] = R.from_quat(v, t[side + joint].p)

    def world(self, frames=None):
        """The body parts of every frame, in the space the clip starts in."""
        frames = frames or self.solve()[0]
        out = []
        for f, t in enumerate(frames):
            at = self.carried(f)
            out.append({name: at * cf for name, cf in R.forward(t).items()})
        return out

    # ---- passes that move the hips so that the body obeys the ground or its own weight
    def _shift(self, offsets):
        """Move the hips of every frame; the free hands and tucked feet ride along, what is planted stays."""
        track = self.tracks["hips"] if self.along else self._resolve()["hips"]
        values = [C._sample(track, f) for f in range(self.length + 1)]
        if self.along:
            offsets = [self.place(f).back(o) for f, o in enumerate(offsets)]
        self.tracks["hips"] = [(f, (*R.add(v[:3], o), *v[3:]), "linear", True, "chest")
                               for f, (v, o) in enumerate(zip(values, offsets))]
        self.lags.pop("hips", None)
        self.baked = None

    def rest_on_floor(self, first, last, ramp=2, sink=0.1, skip=("Hand", "LowerArm"), soft=2, height=None, rounds=2):
        """Between two frames the lowest point of the body lies on the ground: a roll that neither floats nor digs in."""
        for _ in range(rounds):
            off = [0.0] * (self.length + 1)
            for f, body in enumerate(self.world()):
                if first <= f <= last:
                    ground = R.FLOOR + (height(f) if height else 0)
                    low = min(lowest(cf, name) for name, cf in body.items() if name in R.SIZES and not name.endswith(skip))
                    off[f] = ground - sink - low
            for _ in range(soft):
                off = [off[f] if not first < f < last else (off[f - 1] + 2 * off[f] + off[f + 1]) / 4 for f in range(len(off))]
            share = [max(0, min(1, (f - first + 1) / (ramp + 1), (last - f + 1) / (ramp + 1))) for f in range(len(off))]
            self._shift([(0, o * s, 0) for o, s in zip(off, share)])
        return self

    def fly(self, first, last, axes=(1, 1, 1)):
        """Between two frames the middle of the weight goes straight against the root, which itself flies a parabola: a flip
        turns round the belly and not round the hips."""
        for _ in range(2):
            mid = [weight(b) for b in self.world()]
            mid = [self.carried(f).inv().point(p) for f, p in enumerate(mid)]
            off = []
            for f, p in enumerate(mid):
                if first <= f <= last:
                    x = (f - first) / (last - first)
                    want = R.add(R.mul(mid[first], 1 - x), R.mul(mid[last], x))
                    d = R.sub(want, p)
                    off.append(self.place(f).turn(tuple(c * a for c, a in zip(d, axes))))
                else:
                    off.append((0, 0, 0))
            self._shift(off)
        return self


    def within_reach(self, most=0.94, soft=2.0, rounds=6, last=None):
        """Moves the hips, a little and over several frames, until every hand and foot that holds on can do so with the
        joint still bent. The two ends of the clip stay where they are, the clips next to it need them there."""
        n = self.length
        for _ in range(rounds):
            need = [(0, 0, 0)] * (n + 1)
            lines = stretch(self, True)
            # a guard stands with one leg nearly straight, and a clip that ends in it has to get there
            ends = [max([line[f - first][0] for (_, first), line in lines.items() if first <= f < first + len(line)] or [0]) for f in (0, n)]
            for (part, first), line in lines.items():
                for i, (share, way, length) in enumerate(line):
                    f = first + i
                    room = most if self.loop else most + max(0, *((e - most) * max(0, 1 - abs(f - g) / 9) for e, g in zip(ends, (0, n))))
                    if share > room and f <= (n if last is None else last):
                        need[f] = R.add(need[f], R.mul(way, (share - room) * length))
            if max(R.size(v) for v in need) < 0.004:
                break
            off = []
            for f in range(n + 1):
                near = [(R.size(need[g % (n + 1)]) * e, g % (n + 1), e) for g in range(f - 6, f + 7) if self.loop or 0 <= g <= n
                        for e in (2.718 ** -(((f - g) / soft) ** 2),)]
                _, g, e = max(near)
                off.append(self.place(f).turn(R.mul(need[g], e)))
            if not self.loop:
                off[0] = off[n] = (0, 0, 0)
            self._shift(off)
        return self


# which way elbows and knees point. A fixed direction flips the joint over when the limb itself points that way, which a
# trailing arm and a high knee do all the time. This one is carried along by the limb: right for one way of holding it, and
# turned with it from there. The one direction where it is undefined is up behind the head for an arm, straight up for a leg
def carried_pole(limb, way):
    side = 1 if limb.startswith("right") else -1
    if limb.endswith("arm"):
        d0, p0 = R.unit((0.4 * side, -0.7, -0.6)), (0.5 * side, -0.35, 0.75)
    else:
        d0, p0 = (0, -1, 0), (0.22 * side, 0, -1)
    p0 = R.unit(R.sub(p0, R.mul(d0, R.dot(p0, d0))))
    d = R.unit(way)
    axis, c = R.cross(d0, d), R.dot(d0, d)
    # Rodrigues for the shortest turn from d0 to d
    k = 1 / max(1 + c, 1e-3)
    return R.add(R.add(R.mul(p0, c), R.cross(axis, p0)), R.mul(axis, R.dot(axis, p0) * k))


def near(q, other):
    return q if sum(a * b for a, b in zip(q, other)) >= 0 else tuple(-c for c in q)


def lowest(cf, part):
    w, h, d = R.SIZES[part]
    return cf.p[1] - (abs(cf.x[1]) * w + abs(cf.y[1]) * h + abs(cf.z[1]) * d) / 2


def weight(body):
    at, all_ = (0, 0, 0), 0
    for name, cf in body.items():
        kind = name.replace("Right", "").replace("Left", "")
        if kind in MASS:
            at, all_ = R.add(at, R.mul(cf.p, MASS[kind])), all_ + MASS[kind]
    return R.mul(at, 1 / all_)


# ---------------------------------------------------------------- export

def export(c):
    def on(side, what):
        return [any(k["part"] == side + what and k["first"] <= f <= k["last"] for k in c.contacts) for f in range(c.length + 1)]
    frames, _ = c.solve()
    raw = C.pack(c, frames, {s: on(s, "Foot") for s in ("Right", "Left")}, {s: on(s, "Hand") for s in ("Right", "Left")})
    if c.travel:
        path = [C._sample(c.travel, f) for f in range(c.length + 1)]
        keep = C._thin(path, lambda a, b, x: tuple(p + (q - p) * x for p, q in zip(a, b)),
                       lambda a, b: max(R.size(R.sub(a[:3], b[:3])) / 0.004, abs(a[3] - b[3]) / 0.2), lambda a, b: False)
        raw["travel"] = [(f / FPS, *path[f]) for f in keep]
    raw["windows"] = []
    for w in c.windows:
        at = c.place(w["last"]).inv().point(w["at"])
        raw["windows"].append({"from": w["first"] / FPS, "to": w["last"] / FPS, "target": w["target"], "rotate": w["rotate"], "at": at})
    raw["contacts"] = []
    world = c.world()
    for k in c.contacts:
        at = c.place(k["first"]).inv().point(world[k["first"]][k["part"]].point(k["on"])) if not any(c.flow) else None
        raw["contacts"].append({"part": k["part"], "from": k["first"] / FPS, "to": k["last"] / FPS, "at": at})
    return raw


def num(x):
    out = f"{x:.4f}".rstrip("0").rstrip(".")
    return "0" if out in ("-0", "") else out


def lua(c, raw, tab):
    def point(p): return "{ " + ", ".join(num(round(v, 3)) for v in p) + " }"
    out = [f"{c.name} = {{", f"\tlength = {raw['length']},", f"\tfps = {raw['fps']},"]
    if c.loop:
        out.append("\tloop = true,")
    out.append(f'\tdrive = "{c.drive}",')
    for name, value in c.info.items():
        out.append(f"\t{name} = " + (f'"{value}"' if isinstance(value, str) else num(value)) + ",")
    out.append("\tmarks = { " + ", ".join(f"{n} = {t}" for n, t in raw["marks"].items()) + " },")
    if raw["windows"]:
        out.append("\twindows = {")
        out += [f"\t\t{{ from = {num(w['from'])}, to = {num(w['to'])}, target = \"{w['target']}\", rotate = \"{w['rotate']}\", at = {point(w['at'])} }},"
                for w in raw["windows"]]
        out.append("\t},")
    if raw["contacts"]:
        out.append("\tcontacts = {")
        out += [f"\t\t{{ part = \"{k['part']}\", from = {num(k['from'])}, to = {num(k['to'])}" + (f", at = {point(k['at'])}" if k["at"] else "") + " },"
                for k in raw["contacts"]]
        out.append("\t},")
    if raw.get("travel"):
        out.append("\ttravel = {")
        out += ["\t\t{ " + ", ".join(num(v) for v in key) + " }," for key in raw["travel"]]
        out.append("\t},")
    out.append("\tjoints = {")
    out += [f'\t\t{joint} = "{C.text(flat, 4)}",' for joint, flat in raw["joints"].items()]
    out += ["\t},", f'\troot = "{C.text(raw["root"], 3)}",', "},"]
    return [tab + line for line in out]


# ---------------------------------------------------------------- checks

SLIDE, HAND, POP, SINK, DIG = 0.05, 0.05, 25, 0.1, 0.35
SNAP = 48                            # degrees a frame for a limb in the frame it lands or lets go
# limbs are a stud thick, so a corner of a tilted shin is in the floor long before the leg is (that is DIG), and a knee
# against a wall and a forearm across the chest overlap by this much before it shows
STONE, INTO = 0.4, 0.45


def replayed(c, raw=None):
    """What the game will show: the exported data, back in the space the clip starts in."""
    raw = raw or export(c)
    turns = [C.replay(raw, f) for f in range(c.length + 1)]
    return turns, c.world(turns)


def corners(cf, size, steps=(-1, 0, 1)):
    return [cf.point((size[0] / 2 * a, size[1] / 2 * b, size[2] / 2 * d)) for a in steps for b in steps for d in steps]


def depth(p, block):
    """How far a point is inside a box (middle, size), 0 outside."""
    return max(0, min(s / 2 - abs(v - m) for v, m, s in zip(p, *block)))


def slide(c, world):
    """Per contact how far the point that should stand still went, and how far it is from where it was keyed."""
    keyed = c.world()
    out = []
    for k in c.contacts:
        line = [world[f][k["part"]].point(k["on"]) for f in range(k["first"], k["last"] + 1)]
        want = keyed[k["first"]][k["part"]].point(k["on"])
        mid = [(max(p[i] for p in line) + min(p[i] for p in line)) / 2 for i in range(3)]
        out.append({**k, "slide": max(R.size(R.sub(p, line[0])) for p in line), "wander": max(R.size(R.sub(p, mid)) for p in line),
                    "miss": R.size(R.sub(line[0], want))})
    return out


def impacts(c, joint):
    """The frames in which this joint may be fast: its own hand or foot arrives, gives under the weight, or lets go."""
    limb = {"Shoulder": "Hand", "Elbow": "Hand", "Wrist": "Hand", "Hip": "Foot", "Knee": "Foot", "Ankle": "Foot"}
    part = next((joint.replace(j, l) for j, l in limb.items() if joint.endswith(j)), None)
    out = set()
    for k in c.contacts:
        if k["part"] == part:
            for f in (*range(k["first"] - 1, k["first"] + 3), *range(k["last"], k["last"] + 3)):
                out.add(f % c.length if c.loop else f)
    return out


def pops(c, turns):
    """The largest turn of every joint between two frames, and the largest change of that turn."""
    out = {}
    for name in R.ORDER:
        quats = [t[name].quat() for t in turns]
        step = [R.quat_angle(a, b) for a, b in zip(quats, quats[1:])]
        jerk = []
        for a, b, d in zip(turns, turns[1:], turns[2:]):
            one, two = a[name].rot().inv() * b[name].rot(), b[name].rot().inv() * d[name].rot()
            jerk.append(R.quat_angle(one.quat(), two.quat()))
        top = max(range(len(step)), key=lambda f: step[f])
        worst = max(range(len(jerk)), key=lambda f: jerk[f]) if jerk else 0
        out[name] = (step[top], top + 1, jerk[worst] if jerk else 0, worst + 1)
    return out


def ground_of(c, name, f):
    """Height of the floor under a foot; nothing when it is on a wall or tucked."""
    side = name.replace("Foot", "").lower()
    if c._extra(side + "_on", f)[0] > 0.5 or c._extra(side + "_tucked", f)[0] > 0.5:
        return None
    if c.blocks and not any(k["part"] == name and k["first"] <= f <= k["last"] for k in c.contacts):
        return R.FLOOR                   # on its way over the edge: what is stone there is looked at as stone
    return R.FLOOR + C._sample(c._resolve()[side + "_foot"], f)[5]


def report(c, others=()):
    raw = export(c)
    turns, world = replayed(c, raw)
    _, misses = c.solve()
    out = [f"{c.name} [{c.kind}]  {c.length} frames = {c.length / FPS:.3f} s" + ("  loop" if c.loop else "") + f"  driven by {c.drive}",
           "marks  " + "  ".join(f"{n} f{f} ({f / FPS:.3f})" for n, f in sorted(c.marks.items(), key=lambda m: m[1]))]
    numbers = {"slide": 0, "hand": 0, "pop": 0, "hit": 0, "jerk": 0}
    for k in slide(c, world):
        hand = k["part"].endswith("Hand")
        numbers["hand" if hand else "slide"] = max(numbers["hand" if hand else "slide"], k["slide"], k["miss"] if hand else 0)
        bad = max(k["slide"], k["miss"]) > (HAND if hand else SLIDE)
        out.append(f"{'!! ' if bad else ''}{k['part']} holds f{k['first']}-f{k['last']}: moves {k['slide']:.3f}, off its key {k['miss']:.3f}")
    for f, m in enumerate(misses):
        for k in c.contacts:
            side = k["part"].replace("Hand", "")
            if k["first"] <= f <= k["last"] and m[side] > 0.03:
                out.append(f"!! {k['part']} cannot reach its place at f{f}: {m[side]:.2f}")
    for (part, first), line in stretch(c).items():
        if max(line) > 0.985:
            out.append(f"!  {part} from f{first} is stretched: " + " ".join(f"{v:.2f}" for v in line[:12]))
    seen = [R.forward(t) for t in turns]
    turn = pops(c, turns)
    for name, (step, at, jerk, where) in turn.items():
        numbers["jerk"] = max(numbers["jerk"], jerk)
        hits = impacts(c, name)
        quats = [t[name].quat() for t in turns]
        for f in range(1, c.length + 1):
            # a hand that keeps the blade still while the body rolls turns fast in its joint and is seen to stand still
            part = PARTS[name]
            v = min(R.quat_angle(quats[f - 1], quats[f]), R.quat_angle(seen[f - 1][part].quat(), seen[f][part].quat()))
            hit = (f % c.length if c.loop else f) in hits
            numbers["hit" if hit else "pop"] = max(numbers["hit" if hit else "pop"], v)
            if v > (SNAP if hit else POP) + 0.5:
                out.append(f"!! {name} turns {v:.0f} degrees into f{f}" + (" where it lands or lets go" if hit else ""))
        if jerk > 20:
            out.append(f"!  {name} changes its turn by {jerk:.0f} degrees at f{where}")
    top = max(turn, key=lambda n: turn[n][0])
    out.append(f"fastest joint {top} {turn[top][0]:.1f} degrees a frame at f{turn[top][1]}")
    first = {n: R.quat_angle(turns[0][n].quat(), turns[min(2, c.length)][n].quat()) for n in R.ORDER}
    out.append(f"by f2 the body has turned {max(first.values()):.0f} degrees ({max(first, key=first.get)})")
    # feet: skating without a declared contact, and digging in
    for side in ("Right", "Left"):
        name = side + "Foot"
        declared = {f for k in c.contacts if k["part"] == name for f in range(k["first"], k["last"] + 1)}
        skate, dig, legs = [], [], []
        for f in range(c.length + 1):
            ground = ground_of(c, name, f)
            if ground is None:
                continue
            low = lowest(world[f][name], name)
            if low < ground - SINK:
                dig.append((ground - low, f))
            leg = min(lowest(world[f][side + p], side + p) for p in ("UpperLeg", "LowerLeg"))
            if leg < ground - DIG:
                legs.append((ground - leg, f))
            if f and f not in declared and f - 1 not in declared and low < ground + 0.04:
                a, b = (world[g][name].point(BALL) for g in (f - 1, f))
                # the last two frames before a step and the first after it are the step
                step = f >= c.length - 1 or any(g in declared for g in (f + 1, f + 2, f - 2))
                if not step and sqrt((a[0] - b[0]) ** 2 + (a[2] - b[2]) ** 2) > 0.1:
                    skate.append(f)
        if skate:
            out.append(f"!! {name} brushes the floor while it moves: {C._runs(skate)}")
        if dig:
            out.append(f"!! {name} is in the floor: {C._runs([f for _, f in dig])}, deepest {max(dig)[0]:.2f}")
        if legs:
            out.append(f"!! the {side.lower()} leg is in the floor: {C._runs([f for _, f in legs])}, deepest {max(legs)[0]:.2f}")
    trunk = [(R.FLOOR - min(lowest(b[p], p) for p in ("Head", "UpperTorso", "LowerTorso")), f) for f, b in enumerate(world)]
    if not c.blocks and c.info.get("ground") != "none" and max(trunk)[0] > 0.2:
        out.append(f"!! head or trunk in the floor: {C._runs([f for d, f in trunk if d > 0.2])}, deepest {max(trunk)[0]:.2f}")
    if c.blocks:
        worst = {}
        for f, body in enumerate(world):
            for part, size in R.SIZES.items():
                if part.endswith("Hand"):
                    continue
                d = max(depth(p, block) for p in corners(body[part], size) for block in c.blocks)
                if d > (STONE if part[0] in "RL" and part != "LowerTorso" else 0.15):
                    worst.setdefault(part, []).append((d, f))
        for part, hits in worst.items():
            out.append(f"!! {part} is in the stone: {C._runs([f for _, f in hits])}, deepest {max(hits)[0]:.2f}")
    for name in ("Head", "UpperTorso"):
        size = tuple(s - 0.1 for s in R.SIZES[name])
        for part in ("RightLowerArm", "LeftLowerArm", "RightHand", "LeftHand", "RightLowerLeg", "LeftLowerLeg"):
            hits = []
            for f, body in enumerate(world):
                d = max(depth(body[name].back(R.sub(p, body[name].p)), ((0, 0, 0), size)) for p in corners(body[part], tuple(s * 0.9 for s in R.SIZES[part])))
                if d > 0.3:
                    hits.append((d, f))
            if hits:
                out.append(f"{'!!' if max(hits)[0] > INTO else '! '} {part} is in the {name}: {C._runs([f for _, f in hits])}, deepest {max(hits)[0]:.2f}")
    for weapon in CLASSES[c.kind]:
        for side in C.HELD.get(weapon, ("Right",)):
            inside = C._through(world, weapon, side)
            if inside:
                out.append(f"!  {weapon} ({side.lower()}) runs through the body: {C._runs(inside)}")
            low, stone = [], []
            for f, body in enumerate(world):
                hand = body[side + "Hand"] * CF(R.WEAPON_AT)
                near, far = -C.butt(weapon), C.blade(weapon)[1]
                line = [hand.point((0, 0, -(near + (far - near) * i / 12))) for i in range(13)]
                if min(p[1] for p in line) < R.FLOOR - 0.12 and c.info.get("ground") != "none":
                    low.append((R.FLOOR - min(p[1] for p in line), f))
                d = max((depth(p, b) for p in line for b in c.blocks), default=0)
                if d > 0.15:
                    stone.append((d, f))
            if low and not c.blocks:
                out.append(f"!  {weapon} ({side.lower()}) is in the floor: {C._runs([f for _, f in low])}, deepest {max(low)[0]:.2f}")
            if stone:
                out.append(f"!  {weapon} ({side.lower()}) is in the stone: {C._runs([f for _, f in stone])}, deepest {max(stone)[0]:.2f}")
    if c.loop:
        seam = max(R.quat_angle(turns[0][n].quat(), turns[-1][n].quat()) for n in R.ORDER)
        a = {n: turns[-2][n].rot().inv() * turns[-1][n].rot() for n in R.ORDER}
        b = {n: turns[0][n].rot().inv() * turns[1][n].rot() for n in R.ORDER}
        kick = max(R.quat_angle(a[n].quat(), b[n].quat()) for n in R.ORDER)
        gap = R.size(R.sub(turns[0]["Root"].p, turns[-1]["Root"].p))
        bad = seam > 1 or kick > max(4, numbers["jerk"]) or gap > 0.02
        numbers["seam"] = seam
        out.append(f"{'!! ' if bad else ''}loop seam: {seam:.2f} degrees, {gap:.3f} studs apart, speed changes by {kick:.1f} degrees a frame")
    if c.travel:
        p = [c.place(f).p for f in range(c.length + 1)]
        v = [R.sub(b, a) for a, b in zip(p, p[1:])]
        jolt = max((R.size(R.sub(b, a)), f + 1) for f, (a, b) in enumerate(zip(v, v[1:])))
        far = R.sub(p[-1], p[0])
        numbers["travel"] = R.size(far)
        out.append(f"root goes {far[0]:+.2f} {far[1]:+.2f} {far[2]:+.2f} studs, top speed {max(map(R.size, v)) * FPS:.0f} studs/s, "
                   f"sharpest change {jolt[0] * FPS:.0f} studs/s at f{jolt[1]}")
    places = [t["Root"].p for t in turns]
    hop = max((R.size(R.sub(b, a)), f + 1) for f, (a, b) in enumerate(zip(places, places[1:])))
    out.append(f"hips against the root: up to {max(map(R.size, places)):.2f} studs, fastest {hop[0]:.2f} a frame at f{hop[1]}")
    for w in raw["windows"]:
        out.append(f"window {w['target']} {w['from']:.3f}-{w['to']:.3f} s, at " + " ".join(f"{v:+.2f}" for v in w["at"]) + " from the root")
    c.numbers = numbers
    return out


def stretch(c, ways=False):
    """How far every limb that holds something is stretched, 1 is straight. Close to 1 a knee snaps, over it the contact breaks."""
    out = {}
    for k in c.contacts:
        side, foot = ("Right" if k["part"][0] == "R" else "Left"), k["part"].endswith("Foot")
        socket, hinge, tip = (side + n for n in (("Hip", "Knee", "Ankle") if foot else ("Shoulder", "Elbow", "Wrist")))
        first, second = R.sub(R.c0(hinge), R.c1(socket)), R.size(R.sub(R.c0(tip), R.c1(hinge)))
        most = sqrt(first[0] ** 2 + (abs(first[1]) + second) ** 2)
        line = []
        for f in range(k["first"], k["last"] + 1):
            pose = c.sample(f)
            lower, upper = R.torso(pose["hips"], pose["chest"])
            goal = (pose[side.lower() + "_foot"] * R.FOOT).p if foot else pose[side.lower()].point(R.c1(tip))
            way = R.sub(goal, (lower if foot else upper).point(R.c0(socket)))
            line.append((R.size(way) / most, R.unit(way), most) if ways else R.size(way) / most)
        out[k["part"], k["first"]] = line
    return out


def gap(a, frame_a, b, frame_b):
    """The largest joint difference between a frame of one clip and a frame of another, degrees and joint."""
    p, q = a.solve()[0][frame_a], b.solve()[0][frame_b]
    return max((R.quat_angle(p[n].quat(), q[n].quat()), n) for n in R.ORDER)
