"""Heavy with the things that make a swing flow, all on by default: docs/combat/FLOW6.md.

You write rows as in Heavy.sweep, every field of a pose on the same frame. Flow pulls them apart: the hips run ahead, the
fist after them, the blade last; after the blow they overshoot, come back and never stand still. Heavy is not changed, a
clip opts in by being a Flow.
"""
from math import asin, atan2, degrees, radians, exp, sin, cos, tan, pi

import clip as C
import rigmath as R
import body6 as B
from clip6 import Six
from heavy6 import Heavy, least_roll, smooth, way
from rigmath import CF, add, sub, mul, dot, cross, size, unit, clamp

BODY = ("yaw", "lean", "side", "x", "y", "z")
FIST = ("arm", "lift", "slide", "inn", "larm", "llift", "lslide")
BLADE = ("blade", "tilt", "lblade", "ltilt")
RIGHT = ("arm", "lift", "blade", "tilt", "slide", "inn")
LEFT = ("larm", "llift", "lblade", "ltilt", "lslide")
FIELDS = BODY + RIGHT + LEFT
ANGLES = ("yaw", "arm", "larm", "blade", "lblade")
TWO_HANDED = ("greatsword", "hammer", "scythe", "spear")

# lead: frames the hips and the fist run ahead of the blade before the blow. lag: how far fist and blade trail after it.
# over: how far past the key at H+4..6, in degrees (y in studs, down). back: the share of it that comes back the other
# way. strike: frames of the fast part. creep: degrees a frame it never goes slower than in a hold or a wind-up
FEEL = {
    "light": dict(lead=(2, 1), lag=(-1, -2), over=dict(yaw=4, arm=2, blade=9, y=0.1), back=0.6, strike=4, creep=0.65),
    "medium": dict(lead=(3, 1.5), lag=(-1.5, -2.5), over=dict(yaw=6, arm=3, blade=12, y=0.12), back=0.65, strike=5, creep=0.65),
    "heavy": dict(lead=(4, 2), lag=(-2, -3), over=dict(yaw=8, arm=3, blade=15, y=0.15), back=0.65, strike=7, creep=0.65),
}
PEAK = {"hips": 4, "fist": 5, "blade": 6}
FEET_TUCKED = ((1.0, -0.3, 0, 0), (-1.0, 0.3, 0, 0))


def ease(x):
    x = clamp(x, 0, 1)
    return x * x * (3 - 2 * x)


def _angles(v):
    return degrees(atan2(-v[0], -v[2])), degrees(asin(clamp(v[1], -1, 1)))


def fields(pose):
    """The numbers of a sweep row read back out of a pose, so a clip can go on from any other."""
    torso = R.motion(pose["hips"])
    out = dict(zip(("x", "y", "z"), pose["hips"]))
    out["side"] = degrees(asin(clamp(-torso.y[0], -1, 1)))
    out["lean"] = -degrees(atan2(torso.y[2], torso.y[1]))
    yaw = degrees(atan2(torso.z[0], torso.x[0]))
    out["yaw"] = yaw + 360 * round((pose["hips"][4] - yaw) / 360)
    out["inn"] = 0
    for name, l, s in (("right", "", 1), ("left", "l", -1)):
        reach = sub(pose[name].p, torso.point((1.5 * s, B.SHOULDER, 0)))
        a, out[l + "lift"] = _angles(unit(reach))
        out[l + "arm"] = (a - yaw + 180) % 360 - 180
        out[l + "slide"] = size(reach) - B.REACH
        out[l + "blade"], out[l + "tilt"] = _angles(mul(pose[name].z, -1))
    return out


def near(a, b):
    """a, by whole turns as close to b as it goes."""
    return a + 360 * round((b - a) / 360)


class Flow(Heavy):
    def __init__(self, name, weapon, length, home, loop=False, feel="medium", free=True):
        super().__init__(name, weapon, length, home, loop)
        self.feel, self.free = feel, free
        self.state, self.seam, self.carry, self.first_blocks = {}, None, {}, None
        self.blows, self.spinlist, self.travels, self.steps, self.shapes = [], [], [], [], []
        self.turned, self.turn_after = 0, 0
        # one clip's own numbers in place of its FEEL row: lead (hips, fist) in frames, creep in degrees a frame (0.15
        # where a hold may not slide the blade off the line of the blow). Never write into FEEL: every clip shares it
        self.lead, self.creep = None, None

    # ---------------------------------------------------------------- chaining
    def start_from(self, other, frame, carry=True, upright=False):
        """Begins where the other clip is at that frame (use its cancel frame) and carries its motion on for a few frames.
        upright: a blade handed over as 'behind, gone over the top' (tilt past 90) is counted from the front instead, so
        rows with a tilt under 90 do not take it the long way round."""
        pose = other.sample(frame, resolved=False)
        before = other.sample(max(0, frame - 2), resolved=False)
        for name, value in pose.items():
            if name in C.REST:
                self.key(0, pin=True, **{name: value})
        mine = getattr(other, "state", None)
        if mine and frame in mine:
            now, was = dict(mine[frame]), mine.get(max(0, frame - 2), mine[frame])
        else:
            a, b = other.sample(frame), other.sample(max(0, frame - 2))
            now, was = fields(a), fields(b)
        speed = {n: (now[n] - (near(was[n], now[n]) if n in ANGLES else was[n])) / 2 for n in now}
        turns = 360 * round(now["yaw"] / 360)
        for n in ("yaw", "blade", "lblade"):
            now[n] -= turns
        h = pose["hips"]
        self.key(0, pin=True, hips=(*h[:4], h[4] - 360 * round(h[4] / 360), h[5]))
        if upright:
            for l in ("", "l"):
                if now[l + "tilt"] > 90:
                    now[l + "blade"], now[l + "tilt"] = now[l + "blade"] + 180, 180 - now[l + "tilt"]
                    speed[l + "tilt"] = -speed[l + "tilt"]
                now[l + "blade"] -= 360 * round(now[l + "blade"] / 360)
        self.seam = now
        blows = getattr(other, "blows", None)
        last = blows[-1][1] if blows else {}
        hit = other.marks.get("hit1")
        if not blows and hit and 4 <= hit <= other.length - 2:
            a, b = fields(other.sample(hit - 4)), fields(other.sample(hit + 2))
            last = {n: 1 if near(b[n], a[n]) > a[n] else -1 for n in ("yaw", "blade") if abs(near(b[n], a[n]) - a[n]) > 12}
        if carry:
            for n in ("yaw", "blade", "lblade", "tilt"):
                sign = 1 if speed[n] > 0.3 else -1 if speed[n] < -0.3 else last.get(n, 0)
                if sign and not (n == "tilt" and abs(speed[n]) < 1):
                    self.carry[n] = sign * clamp(abs(speed[n]), 3.5, 6)
        world = other.sample(frame)
        self.edge, self.ledge = world["right"].y, world["left"].y
        parts = other.frames()[frame]
        if parts["grip"] > 0:
            # the left arm was on the handle: it lets go from there, not from where its own channel was
            self.key(0, pin=True, left=parts["Torso"].inv() * parts["LW"])
        self.first_blocks = {k: parts["Torso"].inv() * parts[k] for k in ("RA", "LA")}
        return self

    def guard(self, frame, ease=None, turns=0, **changes):
        """As Heavy.guard; the whole turns of spin() are added by themselves."""
        if frame > self.turn_after:
            turns += self.turned
        hold = self.marks.get("recover")
        keys = [k for k in self.tracks["grip"] if k[0] < frame]
        if hold and keys and keys[-1][0] < hold < frame:
            # both fists stay as they are until he recovers
            self.key(hold, "linear", grip=keys[-1][1])
        ledge = getattr(self, "ledge", None)
        hand = self.home["left"]
        if frame and ledge and "left" not in changes and not isinstance(hand, CF) and self.weapon == "dual_blades":
            if dot(hand[2], ledge) < 0:
                changes["left"] = (hand[0], hand[1], mul(hand[2], -1), *hand[3:])
        return super().guard(frame, ease, turns, **changes)

    # ---------------------------------------------------------------- hands, shapes, spins, legs
    def hands(self, frame, both, at=0.8, over=4):
        """both: True puts the left fist on the handle, at studs behind the right one. False lets it go."""
        if frame >= over:
            keys = self.tracks["grip"]
            now = C._sample(self._track("grip"), frame - over)[0] if keys else (0 if both else 1)
            self.key(frame - over, "linear", grip=now)
        return self.key(frame, "inout", grip=1 if both else 0, grip_at=at)

    def open(self, frame):
        return self._shape(frame, True, "open")

    def shut(self, frame):
        return self._shape(frame, False, "shut")

    def _shape(self, frame, state, word):
        """Umbrella and fan: a mark open1, shut1, .. and what the pictures show from there on."""
        n = 1 + sum(1 for m in self.marks if m.startswith(word))
        self.shapes.append((frame, state))
        self.made = None
        return self.mark(f"{word}{n}", frame)

    def spin(self, start, end, turns=1, arm=-70, lift=0, air=0.0, feet=FEET_TUCKED, land=None):
        """The whole body goes round, turns times (negative: to the right), arm and blade locked in one line out to the
        side (arm, lift as in a row). air: studs it rises. land: (right foot, left foot) afterwards, default as before.
        Call it before sweep, rows are written as if there were no spin. Key no feet from start-4 to end+5."""
        assert start >= 4 and end + 5 <= self.length, f"{self.name}: a spin needs 4 frames before it and 5 after"
        self.spinlist.append((start, end, turns, arm, lift, air))
        self.turned += turns
        self.turn_after = end
        rf, lf = land or (self.home["right_foot"], self.home["left_foot"])
        before = (self.sample(start - 4)["right_foot"], self.sample(start - 4)["left_foot"]) if self.tracks["right_foot"] else (rf, lf)
        self.key(start - 4, ride=0, gaze=1, right_foot=before[0], left_foot=before[1])
        self.key(start, "inout", ride=1, gaze=0, right_foot=feet[0], left_foot=feet[1])
        self.key(end, ride=1, gaze=0, right_foot=feet[0], left_foot=feet[1])
        return self.key(end + 5, "inout", ride=0, gaze=1, right_foot=rf, left_foot=lf)

    def travel(self, start, end, studs):
        """The root itself goes forward. Feet stay where they stand on the floor unless step() moves them. The game has to
        move the character by the exported `travel` rows: docs/combat/FLOW6.md."""
        self.travels.append((start, end, studs))
        self.baked = self.made = None
        return self

    def step(self, foot, start, end, to, lift=0.4):
        """foot "right_foot" or "left_foot" leaves at start and lands at end on `to` (x, z, lift, yaw as in a key, seen from
        the root at that moment). Between steps it is planted, also while the root travels."""
        self.steps.append((foot, start, end, C._foot(to), lift))
        self.baked = self.made = None
        return self

    def moved(self, frame):
        return sum(d * ease((frame - a) / max(1, b - a)) for a, b, d in self.travels)

    def _plant(self):
        """Writes the feet of a clip with steps or travel, one key a frame."""
        if not (self.steps or self.travels) or getattr(self, "planted", None) == (len(self.steps), len(self.travels)):
            return
        if not hasattr(self, "authored"):
            self.authored = {n: list(self.tracks[n]) for n in C.FEET}
        for name in C.FEET:
            keys = self.authored[name]
            start = keys[0][1] if keys and keys[0][0] == 0 else C._foot(self.home[name])
            goal = keys[-1][1] if keys and keys[-1][0] == self.length else None
            mine = sorted((s for s in self.steps if s[0] == name), key=lambda s: s[1])
            end = (mine[-1][3] if mine else (start[0], start[1] + self.moved(self.length), *start[2:]))
            if goal and (abs(end[0] - goal[0]) > 0.05 or abs(end[1] - goal[1]) > 0.05):
                # it has to be home at the end: it steps there, it does not slide
                a = self.length - (18 if name == "right_foot" else 9)
                a = max(a, mine[-1][2] if mine else 0)
                mine = mine + [(name, a, min(self.length, a + 9), goal, 0.3)]
            # in the world: x, z (forward is minus), and the rest of the spec
            at = (start[0], start[1], *start[2:])
            out, todo = [], list(mine)
            for f in range(self.length + 1):
                spec = None
                if todo and f > todo[0][1]:
                    _, a, b, to, lift = todo[0]
                    land = (to[0], to[1] - self.moved(b), *to[2:])
                    x = (f - a) / max(1, b - a)
                    now = tuple(p + (q - p) * ease(x) for p, q in zip(at, land))
                    spec = (now[0], now[1], now[2] + lift * sin(pi * clamp(x, 0, 1)), *now[3:])
                    if f >= b:
                        at, spec = land, land
                        todo.pop(0)
                spec = spec or at
                out.append((f, (spec[0], spec[1] + self.moved(f), *spec[2:]), "linear", True, "chest"))
            self.tracks[name] = out
        self.planted = (len(self.steps), len(self.travels))

    def _resolve(self):
        if not self.baked:
            self._plant()
        return super()._resolve()

    # ---------------------------------------------------------------- the swing
    def sweep(self, rows, edges=None, ledges=None, blows=()):
        """rows as in Heavy.sweep, with larm, llift, lblade, ltilt, lslide for the left arm (a second weapon).
        blows: the frames of the hits. They get the marks hit1.., trail_on and trail_off."""
        rows = {f: dict(r) for f, r in rows.items()}
        first, last = min(rows), max(rows)
        used = {n for r in rows.values() for n in r}
        assert not used - set(FIELDS), f"{self.name}: no field {used - set(FIELDS)}"
        left = bool(used & set(LEFT)) or self.weapon == "dual_blades"
        if self.seam:
            start = self.seam
        else:
            start = fields(self.sample(first)) if self.tracks["right"] else fields(self._home())
        for n in FIELDS:
            if n not in rows[first]:
                after = next((r[n] for f, r in sorted(rows.items()) if n in r), start[n])
                rows[first][n] = near(start[n], after) if n in ANGLES else start[n]
        tracks = {n: [(f, r[n]) for f, r in sorted(rows.items()) if n in r] for n in FIELDS}
        feel = dict(FEEL[self.feel])
        feel["lead"] = self.lead or feel["lead"]
        if self.creep is not None:
            feel["creep"] = self.creep
        blows = sorted(blows)
        frames = range(first, last + 1)

        def shift(group, f):
            if group == "blade":
                lead, lag = 0, feel["lag"][1]
            else:
                i = 0 if group == "hips" else 1
                lead, lag = feel["lead"][i], (0 if group == "hips" else feel["lag"][0])
            s = lead
            for n, h in enumerate(blows):
                if f > h:
                    s = lead + (lag - lead) * min(1, (f - h) / 10)
                    after = blows[n + 1] if n + 1 < len(blows) else None
                    if after:
                        s += (lead - s) * clamp((f - (after - 16)) / 8, 0, 1)
            if s > 0:
                s *= min(1, (f - first) / (2 * s))
            # nothing is ahead of or behind the last row
            if s:
                s *= min(1, (last - f) / (2 * abs(s)))
            return s

        group = {n: "hips" if n in BODY else "fist" if n in FIST else "blade" for n in FIELDS}
        v = {f: {n: smooth(tracks[n], f + shift(group[n], f)) for n in FIELDS} for f in frames}

        # which way every blow goes
        ways = []
        for h in blows:
            a, b = max(first, h - 4), min(last, h + 2)
            d = {n: smooth(tracks[n], b) - smooth(tracks[n], a) for n in FIELDS}
            ways.append((h, {n: (1 if d[n] > 0 else -1) for n in FIELDS if n not in ("y", "x", "z", "slide", "lslide") and abs(d[n]) > 12}))
        self.blows = ways

        for n_blow, (h, sense) in enumerate(ways):
            # overshoot and recoil
            for n, sign in sense.items():
                amp = feel["over"].get("yaw" if n in ("yaw",) else "arm" if n in ("arm", "larm", "lift", "llift") else
                                       "blade" if n in BLADE else "", 0)
                peak = PEAK[group[n]]
                env = [(0, 0), (peak, 1), (peak + 5, -feel["back"]), (peak + 14, 0)]
                for f in frames:
                    if h < f < h + peak + 14:
                        v[f][n] += sign * amp * smooth(env, f - h)
            for f in frames:
                if h < f < h + 18:
                    v[f]["y"] -= feel["over"]["y"] * smooth([(0, 0), (4, 1), (9, -0.4), (18, 0)], f - h)
        # never standing still: a slow creep on where the keys themselves hardly move
        for n_blow, (h, sense) in enumerate(ways):
            after = ways[n_blow + 1][0] - feel["strike"] - 6 if n_blow + 1 < len(ways) else last
            swing = "blade" if "blade" in sense or "tilt" not in sense else "tilt"
            spans = [(h + 12, after, 1)]
            if n_blow == 0:
                spans.append((first + 1, h - feel["strike"], -1))
            for a, b, side in spans:
                for n in ("yaw", swing):
                    sign = side * sense.get(n, sense.get("yaw", 1))
                    extra, was = 0, None
                    for f in range(max(first, a - 1), min(last, b) + 1):
                        if was is not None:
                            extra += sign * max(0, feel["creep"] - abs(v[f][n] - was))
                            extra = clamp(extra, -25, 25)
                        was = v[f][n]
                        v[f][n] += extra
                    # a wind up's creep is gone when the blow lands, a hold's stays
                    tail = range(min(last, b) + 1, (h if side < 0 else last) + 1)
                    for f in tail:
                        v[f][n] += extra * (clamp((h - f) / max(1, h - b), 0, 1) if side < 0 else 1)
        # the motion of the clip before it goes on
        for n, speed in self.carry.items():
            for f in frames:
                v[f][n] += speed * (f - first) * exp(-(f - first) / 4)
        # spins: the body and the blade go round together
        for a, b, turns, arm, lift, air in self.spinlist:
            for f in frames:
                x = clamp((f - a) / (b - a), 0, 1)
                extra = 360 * turns * (x - 0.6 * sin(2 * pi * x) / (2 * pi))
                for n in ("yaw", "blade", "lblade"):
                    v[f][n] += extra
                if a < f < b:
                    v[f]["y"] += air * sin(pi * x)

        def yaw_at(f):
            f = clamp(f, first, last)
            i = int(f)
            return v[i]["yaw"] + (v[min(last, i + 1)]["yaw"] - v[i]["yaw"]) * (f - i)

        # the arms go by where the chest was when they set off, later than the chest itself
        chest = {f: yaw_at(f + shift("fist", f) - shift("hips", f)) for f in frames}
        for a, b, turns, arm, lift, air in self.spinlist:
            for f in frames:
                w = ease(min((f - a + 4) / 4, (b + 4 - f) / 4))
                if w <= 0:
                    continue
                r = v[f]
                line = dict(arm=near(arm, r["arm"]), lift=lift, tilt=lift, slide=0.6, inn=0)
                line["blade"] = near(chest[f] + line["arm"], r["blade"])
                for n, goal in line.items():
                    r[n] += (goal - r[n]) * w

        drive_left = left or (self.free and self.weapon not in TWO_HANDED and not self.tracks["grip"] and not self.tracks["left"][1:])
        auto = drive_left and not left
        if auto:
            # the free arm is flung out as the chest goes round, against the sword
            turn = [chest[f] for f in frames]
            lo, hi = min(turn), max(turn)
            sign = next((s.get("yaw", 1) for _, s in ways), 1)
            for f in frames:
                p = 0.5 if hi - lo < 20 else (chest[f] - lo) / (hi - lo) if sign > 0 else (hi - chest[f]) / (hi - lo)
                w = ease((f - first) / 6)
                for n, goal in (("larm", 30 + 80 * p), ("llift", -32 + 24 * p), ("lslide", 0.2)):
                    v[f][n] = v[f][n] + (goal - v[f][n]) * w

        def hips_of(r):
            turn = R.rx(-radians(r["lean"])) * R.rz(radians(r["side"])) * R.ry(radians(r["yaw"]))
            x, y, z = (degrees(a) for a in R.to_euler(turn))
            y += 360 * round((r["yaw"] - y) / 360)
            return (r["x"], r["y"], r["z"], x, y, z)

        bodies = [(f, hips_of(v[f])) for f in frames]
        sides = [("", "right", 1, getattr(self, "edge", None), edges)]
        if drive_left:
            sides.append(("l", "left", -1, getattr(self, "ledge", None), ledges))
        for l, name, s, edge, pins in sides:
            path = []
            for f, hips in bodies:
                r = v[f]
                p, q = v[max(first, f - 1)], v[min(last, f + 1)]
                go = mul(sub(way(q[l + "blade"], q[l + "tilt"]), way(p[l + "blade"], p[l + "tilt"])),
                         1 / max(1, min(last, f + 1) - max(first, f - 1)))
                torso = R.motion(hips)
                joint = torso.point((1.5 * s, B.SHOULDER, 0))
                reach = way(chest[f] + r[l + "arm"], r[l + "lift"])
                if not l:
                    reach = unit(add(reach, torso.turn((-tan(radians(r["inn"])), 0, 0))))
                path.append((f, way(r[l + "blade"], r[l + "tilt"]), go, add(joint, mul(reach, B.REACH + r[l + "slide"])), torso))
            pins = dict(pins or {})
            if self.seam and edge:
                pins.setdefault(first, edge)
            found = least_roll([p[:3] for p in path], pins, edge)
            for (f, aim, _, fist, torso), y in zip(path, found):
                self.key(f, "linear", **{name: torso.inv() * R.grasp(fist, aim, y)})
            if l:
                self.ledge = found[-1]
            else:
                self.edge = found[-1]
        for f, hips in bodies:
            self.key(f, "linear", hips=hips)
        for f in frames:
            r = dict(v[f])
            # as a next hit reads them: the arms from where the chest is now
            for n in ("arm", "larm"):
                r[n] += chest[f] - r["yaw"]
            self.state[f] = r
        self.carry = {}
        for h in blows:
            n = 1 + sum(1 for m, at in self.marks.items() if m.startswith("hit") and at < h)
            self.mark(f"hit{n}", h)
        if blows:
            self.marks.setdefault("trail_on", max(0, blows[0] - 2 - feel["strike"] // 2))
            self.marks.setdefault("trail_off", min(self.length, blows[-1] + 4))
        return self

    def _home(self):
        probe = Six("home", self.weapon, 1, self.home)
        probe.guard(0)
        return probe.sample(0)

    # ---------------------------------------------------------------- the arms
    def _solve(self, pose, done):
        before = self.first_blocks
        if done:
            last = done[-1]
            before = {k: last["Torso"].inv() * last[k] for k in ("RA", "LA")}
        f = len(done)
        going_home = f > self.marks.get("recover", self.length - 20)
        parts, miss = B.solve(pose, before, 0 if going_home else radians(12))
        # back to how every other clip holds the arm before this one is over
        if going_home:
            plain, _ = B.solve(pose)
            for k in ("RA", "LA"):
                off = R.quat_angle(parts[k].quat(), plain[k].quat())
                if off > 0.1:
                    x = min(1, max(9 / off, 1 / (self.length - f + 1)))
                    parts[k] = R.from_quat(R.slerp(parts[k].quat(), plain[k].quat(), x), parts[k].p)
        for at, state in sorted(self.shapes):
            if f >= at:
                parts["open"] = state
        return parts, miss
