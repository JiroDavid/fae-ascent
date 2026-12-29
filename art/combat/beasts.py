"""Wolf, boar and spitter in the finishers for small enemies. The scene of a race is drawn with a slime (finishers/<race>.py).
Another body plays the same part: its chest goes where the chest of the slime goes, so the blade stays in it, and it
turns, flies and lands when the slime does. How a wolf stands, is hit, struggles, hangs, tumbles and lies there is
written here, once for each kind of body.

    q = beasts.guest(p, "wolf")     a Pair with the attacker of p and the wolf in the other part"""
from math import cos, exp, pi, sin

import clip as C
import pairlib as P
import rigmath as R

KINDS = ("wolf", "boar", "spitter")
PAWS = ("FL", "FR", "BL", "BR")
# lowest: the chest over the ground with the belly on it, lying: on its side, stride: how far a paw stands behind before it steps
BODY = {"wolf": dict(lowest=1.25, lying=1.15, stride=0.85, heavy=1.0, limp=dict(FL=(-.05, .35, .35, 25), FR=(.05, .05, .25, 15), BL=(-.05, -.30, .30, 15), BR=(.05, .05, .15, 10))),
        "boar": dict(lowest=1.60, lying=1.30, stride=0.70, heavy=0.6, limp=dict(FL=(-.05, .25, .30, 25), FR=(.05, .0, .2, 15), BL=(-.05, -.20, .25, 15), BR=(.05, .0, .15, 10))),
        "spitter": dict(lowest=1.35, lying=1.0, stride=0.5, heavy=0.8)}


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def mix(a, b, x):
    return tuple(i + (j - i) * x for i, j in zip(a, b))


def soft(line, wide):
    n = len(line)
    return [sum(line[min(max(i + d, 0), n - 1)] for d in range(-wide, wide + 1)) / (2 * wide + 1) for i in range(n)]


class Part:
    """What the slime does, said so that any body can do it."""

    def __init__(self, p, kind=None):
        b, v, s = p.beats, p.victim, p.seen()
        self.n, self.b = b["length"], b
        n, cut = self.n, b["cut"]
        points = p.rig.points["Body"]
        low = [min(one["parts"]["Body"].point(q)[1] for q in points) * one["squash"][1] * p.rig.scale for one in s]
        self.air = [smooth(h / 0.7) for h in low]
        self.land = max((f for f in range(cut, n + 1) if low[f] > 0.2), default=cut + 8) + 1
        # on the blade its chest counts, in flight its middle
        self.at = []
        for f, one in enumerate(s):
            x, y, z = v.value("at", f)
            free = smooth((f - cut) / 5)
            self.at.append(mix(one["at"]["Top"].p, (x, y + 1.4, z), free))
        turn = [list(v.value("Root", f)) for f in range(n + 1)]
        for i in (0, 1):
            # a long body goes round once where the slime does it twice
            start, end = turn[cut][i], turn[n][i]
            way, less = end - start, end - start
            while abs(less) > 400:
                less -= 360 if less > 0 else -360
            if abs(way) > 1 and less != way:
                for f in range(cut, n + 1):
                    turn[f][i] = start + (turn[f][i] - start) * less / way
        self.turn = turn
        # a scene that is still being written cannot be solved yet, its keys say where the weapon points
        aim = p.points if p.rest else R.mul(p.solved()[1][b["contact"]][p.lead.capitalize() + "Hand"].z, -1)
        self.aim = R.unit(aim)
        # a long body does not always point the way the slime does: p.swing = [(frame, degrees to the left)]
        # or { kind = the same }, for a head that would be in his face
        swing = getattr(p, "swing", None)
        swing = swing.get(kind) if isinstance(swing, dict) else swing
        for f in range(n + 1):
            turn[f][1] += C._sample([(g, (w,), "inout") for g, w in swing], f)[0] if swing else 0
        go = [R.sub(self.at[min(f + 1, n)], self.at[max(f - 1, 0)]) for f in range(n + 1)]
        self.speed = [tuple(c / 2 for c in g) for g in go]


def pulse(f, start, up, down):
    """0 to 1 within up frames, then gone within about down."""
    if f <= start:
        return 0.0
    t = f - start
    return smooth(t / up) * exp(-max(0, t - up) / down)


def struggle(f, first, last):
    """How hard it fights: at once, weaker, once more before the end."""
    if not first < f < last:
        return 0.0
    x = (f - first) / (last - first)
    return min(1, (f - first) / 4, (last - f) / 3) * (0.55 + 0.45 * cos(2 * pi * x * 1.3))


# ---------------------------------------------------------------- four legs

def animal(kind, part):
    """Channels of every frame of a wolf or a boar (art/mobs/fourleg.py), all but the place."""
    look, b, n = BODY[kind], part.b, part.n
    c, h, k, land = b["contact"], b["hold"], b["cut"], part.land
    heavy = look["heavy"]
    x, down, z = part.aim[0], max(0, -part.aim[1]), part.aim[2]
    first = min(k + 3, land - 9)        # a short way down: it begins to turn over before it falls
    side = -1 if part.at[n][0] > 0.3 else 1      # it lies with its back to the middle
    hang = 1 - abs(part.aim[1])
    air = soft(part.air, 2)
    out = []
    for f in range(n + 1):
        t = f / 60
        before = smooth((f - 2) / max(c - 6, 1)) * (1 - smooth((f - c + 1) / 2))        # it sees it come
        hit, held = pulse(f, c - 1, 3, 7), smooth((f - c) / 5) * (1 - smooth((f - k + 1) / 3))
        fight = struggle(f, c + 3, h)
        off, fly = pulse(f, k - 2, 4, 9), smooth((f - k) / 5) * (1 - smooth((f - land) / 2))
        over = smooth((f - first) / (land - 2 - first))
        thud = pulse(f, land - 1, 2, 5)
        lies = smooth((f - land + 3) / 4)
        w1, w2, w3 = sin(2 * pi * 4.3 * t), sin(2 * pi * 3.1 * t + 1), sin(2 * pi * 5.7 * t + 2)
        up = air[f] * held
        px, py, pz = part.turn[f]
        roll = -96 * side * over
        ch = {
            "Root": (px + 34 * hang * up + 6 * hit * z + 3 * fight * w2 - 5 * before, py - 10 * x * hit, pz * (1 - over) + roll + 6 * fight * w1 + 8 * thud * side),
            "Spine": (-6 * before + (15 * z - 12 * down) * hit * heavy + 6 * fight * w3 - 14 * up * hang - 12 * off + 10 * fly * sin(t * 13) - 3 * lies, -12 * x * hit + 7 * fight * w1, -5 * x * hit - 4 * side * lies + 5 * fight * w2),
            "Neck": ((-16 * before + (26 * z + 30 * down) * hit + 14 * held + 9 * fight * w2 + 12 * up + 22 * off + 10 * fly * sin(t * 15 + 1)) * (.55 + .45 * heavy) - 12 * lies, 20 * held * side + 14 * fight * w1, (-12 * side - 16 * thud * side) * lies + 8 * fight * w3),
            "Head": ((10 * before + 22 * hit + 10 * held + 10 * fight * w1 + 20 * off - 14 * fly) * (.55 + .45 * heavy) - 4 * lies, 14 * held * side + 12 * fight * w3, -10 * side * lies + 10 * fight * w2 + 9 * held * side),
            "Jaw": (-6 * before - 26 * hit - 16 * held - 10 * fight * w1 - 24 * off - 12 * fly - 13 * lies - 10 * thud, 0, 0),
            "Tail": (-14 * before - 18 * hit + 24 * held + 20 * fight * w3 - 26 * off + 14 * fly * sin(t * 17) + 12 * lies - 20 * thud, 18 * fight * w1 + 12 * fly * w2, 0),
            "spin": (1, 0, 0), "ride": (max(smooth((air[f] - .25) / .5), fly, lies), 0, 0)}
        if kind == "wolf":
            r = -18 * before + 14 * hit + 9 * held + 5 * fight * w3 + 12 * lies
            ch.update(Ridge1=(r * .8, 0, 0), Ridge2=(r, 0, 0), Ridge3=(r * 1.25, 0, 0))
        out.append(ch)
    feet(kind, part, out)
    return out


def feet(kind, part, out):
    """Paws: they stand and step after the body while it is on the ground, kick when it hangs, trail when it flies."""
    look, n, land = BODY[kind], part.n, part.land
    c = part.b["contact"]
    stand = {paw: (0.0, 0.0) for paw in PAWS}
    going, last = {}, -9
    for f in range(n + 1):
        t = f / 60
        ch = out[f]
        want = smooth((f - 2) / max(c - 4, 1))
        bx, by, bz = (v * want for v in part.at[f])
        press = max(0, min(1, (look["lowest"] + .75 - part.at[f][1]) / .75)) * smooth((f - c) / 3)
        ride, lies = ch["ride"][0], smooth((f - land + 3) / 4)
        vx, _, vz = part.speed[f]
        for i, paw in enumerate(PAWS):
            sx, sz = (-1 if paw[1] == "L" else 1), (-1 if paw[0] == "F" else 1)
            home = (bx + sx * .55 * press, bz + sz * .40 * press + .10 * sz)
            if paw in going:
                start, was, to = going[paw]
                s = (f - start) / 5
                at = (*mix(was, to, smooth(s)), .42 * sin(pi * min(s, 1)), 26 * (1 - min(s, 1)))
                if s >= 1:
                    stand[paw] = to
                    del going[paw]
            else:
                d = (home[0] - stand[paw][0], home[1] - stand[paw][1])
                if (d[0] ** 2 + d[1] ** 2) ** .5 > look["stride"] and f - last >= 2 and ride < .3 and len(going) < 2 and f >= c:
                    going[paw], last = (f, stand[paw], (home[0] + vx * 5, home[1] + vz * 5)), f
                at = (*stand[paw], 0, 0)
            phase = 2 * pi * 3.4 * t + (0, 2.6, 3.4, .8)[i]
            calm = 1 - smooth((f - land) / 5)
            kick = (sx * -.02, .15 * sz + (.50 * sin(phase)) * calm, .35 + .25 * cos(phase) * calm, 24 + 18 * sin(phase) * calm)
            free = mix(kick, look["limp"][paw], lies)
            if ride > .6 and f < land:
                stand[paw] = home
                going.pop(paw, None)
            ch[paw] = mix(at, free, ride)


# ---------------------------------------------------------------- the spitter

# degrees for the three pieces of a vine
BACKWARD = (-50, -35, -25)


def plant(part, bend):
    """The spitter: the stem folds under the blow, the pot follows. bend: how far the stem hangs over in each frame."""
    from clips_spitter import mouth, vines
    b, n, land = part.b, part.n, part.land
    c, h, k = b["contact"], b["hold"], b["cut"]
    down, z = max(0, -part.aim[1]), part.aim[2]
    hang, air = 1 - abs(part.aim[1]), soft(part.air, 2)
    first = min(k + 3, land - 9)        # a short way down: it begins to turn over before it falls
    side = -1 if part.at[n][0] > 0.3 else 1
    out, stand, going, last = [], {i: (0.0, 0.0) for i in range(1, 5)}, {}, -9
    for f in range(n + 1):
        t = f / 60
        before = smooth((f - 2) / max(c - 6, 1)) * (1 - smooth((f - c + 1) / 2))
        hit, held = pulse(f, c - 1, 3, 7), smooth((f - c) / 5) * (1 - smooth((f - k + 1) / 3))
        fight = struggle(f, c + 3, h)
        off, fly = pulse(f, k - 2, 4, 9), smooth((f - k) / 5) * (1 - smooth((f - land) / 2))
        over, lies = smooth((f - first) / (land - 2 - first)), smooth((f - land + 3) / 4)
        thud = pulse(f, land - 1, 2, 5)
        w1, w2, w3 = sin(2 * pi * 4.1 * t), sin(2 * pi * 2.9 * t + 1), sin(2 * pi * 5.3 * t + 2)
        up = air[f] * held
        px, py, pz = part.turn[f]
        a = bend[f]
        wave = 14 * fly * sin(t * 16)
        ch = {
            "Root": (px + 20 * hang * up + 7 * hit * z + 3 * fight * w2, py, pz * (1 - over) - 84 * side * over + 7 * fight * w1 + 8 * thud * side),
            "Stem1": (-a * .9 + 8 * before + 6 * fight * w3 + wave - 12 * lies, 0, 5 * held * side + 7 * fight * w1),
            "Stem2": (-a * .8 + 10 * before + 8 * fight * w2 + wave - 24 * lies, 8 * fight * w3, 8 * fight * w1 + 6 * lies),
            "Head": (a * .5 + 6 * before - 30 * hit + 18 * held + 12 * fight * w1 + 28 * off - wave - 24 * lies, 14 * fight * w2, 8 * held * side + 9 * fight * w3),
            "at": (0, 0, 0), "size": (1, 1, 1), "spin": (1, 0, 0)}
        ch.update(mouth(8 + 4 * before + 44 * hit + 20 * held + 14 * fight * w3 + 40 * off + 22 * lies + 20 * thud))
        # both vines are thrown back by the blow and stay there, or they would hang through him
        away = smooth((f - b["meet"] + 6) / 6) * (1 - smooth((f - k - 4) / 8))
        flap = 26 * hit + 24 * fight * w1 + 34 * off + 22 * fly * w2
        one, two, three = (BACK * away for BACK in BACKWARD)
        ch.update(vines((flap - 30 * up - 8 * lies, -22 * hit + 14 * fight * w2 + one, 0), (.7 * flap - 16 * up - 20 * lies, 10 * fight * w3 + two, 0), (.6 * flap - 8 * lies, three, 0),
                        left=((-.6 * flap + 40 * hit + 40 * off - 30 * up - 8 * lies, 18 * fight * w3 + one, 0), (.5 * flap - 16 * up - 20 * lies, two, 0), (.6 * flap, three, 0))))
        ride = max(smooth((air[f] - .25) / .5), fly, lies)
        ch["ride"] = (ride, 0, 0)
        vx, _, vz = part.speed[f]
        out.append(ch)
        ch["feet"] = (ride, vx, vz)
    return out


def roots(part, out, places):
    """The four roots of the spitter, once it is known where the pot is."""
    c, land = part.b["contact"], part.land
    curl = {1: (.10, .10, .30), 2: (-.10, .10, .30), 3: (.10, -.10, .30), 4: (-.10, -.10, .30)}
    stand, going, last = {i: (0.0, 0.0) for i in curl}, {}, -9
    for f, ch in enumerate(out):
        ride, vx, vz = ch["feet"]
        bx, _, bz = places[f]
        for i in curl:
            if i in going:
                start, was, to = going[i]
                s = (f - start) / 5
                at = (*mix(was, to, smooth(s)), .28 * sin(pi * min(s, 1)))
                if s >= 1:
                    stand[i] = to
                    del going[i]
            else:
                far = ((bx - stand[i][0]) ** 2 + (bz - stand[i][1]) ** 2) ** .5
                if far > BODY["spitter"]["stride"] and f - last >= 2 and ride < .3 and len(going) < 2:
                    going[i], last = (f, stand[i], (bx + vx * 5, bz + vz * 5)), f
                at = (*stand[i], 0)
            wriggle = .12 * sin(2 * pi * 4 * f / 60 + i * 1.7) * (1 - smooth((f - land) / 5))
            if ride > .6 and f < land:
                stand[i] = (bx, bz)
                going.pop(i, None)
            ch[f"F{i}"] = mix(at, (curl[i][0], curl[i][1] + wriggle, curl[i][2]), ride)


# ---------------------------------------------------------------- the pair

def legs(kind, part, rows, f):
    """The joints of the legs where the solver has no say: hanging, flying, lying, or spread with the belly on the ground."""
    row, t = rows[f], f / 60
    calm, lies = 1 - smooth((f - part.land) / 6), smooth((f - part.land + 3) / 4)
    out = {}
    if kind == "spitter":
        for i in range(1, 5):
            w = 13 * sin(2 * pi * 3.7 * t + i * 1.9) * calm
            w *= row["wild"]
            out[f"Leg{i}"], out[f"Shin{i}"] = (w, 0, w * .6), (w * .8, 0, -w * .5)
        return out, 1.0
    flat, ride = row["flat"], row["ride"][0]
    for i, paw in enumerate(PAWS):
        name = {"F": "Front", "B": "Back"}[paw[0]] + {"L": "Left", "R": "Right"}[paw[1]]
        s, front = (-1 if paw[1] == "L" else 1), paw[0] == "F"
        phase = 2 * pi * 3.3 * t + (0, 2.6, 3.4, .8)[i]
        kick = sin(phase) * calm
        air = ((26 if front else -24) + 24 * kick, 0, 6 * s), ((-22 if front else 20) + 16 * sin(phase - .9) * calm, 0, 0), (-10 + 14 * sin(phase - 1.6) * calm, 0, 0)
        down = ((30, 12, -8, 26)[i], 0, 0), ((-34, -14, 26, 14)[i], 0, 0), ((-16, 8, -10, 6)[i], 0, 0)
        belly = ((34 if front else -30) + 7 * kick, 0, 62 * s), (0, 0, -8 * s), (0, 0, 0)
        for joint, a, d, b in zip(("Upper", "Lower", "Foot"), air, down, belly):
            free = mix(a, d, lies)
            out[name + joint] = mix(b, free, ride)
    return out, max(ride, flat)


class Guest(P.Pair):
    def __init__(self, p, kind):
        self.meet(p, kind)
        self.perform()

    def meet(self, p, kind):
        self.host, self.made = p, kind
        for n in ("race", "size", "weapon", "gap", "beats", "both", "blows", "lead", "a", "stabs", "blunt", "rest"):
            setattr(self, n, getattr(p, n))
        self.rig = P.Rig(kind)
        self.far = self.rig.data["radius"] + p.gap
        self.home = R.move(0, 3, -self.far) * R.ry(pi)
        self.wider = self.rig.data["radius"] - p.rig.data["radius"]
        self.way = p.way and [(*k[:3], k[3] - self.wider) for k in p.way]
        self._seen, self.part = None, Part(p, kind)

    def along(self, f):
        """Which way the weapon points in a frame, for him."""
        aims = getattr(self.host, "aims", None) or {self.beats["contact"]: self.host.points}
        return aims[min(max(f, min(aims)), max(aims))]

    def goal(self, f):
        """Where its chest has to be."""
        look, part, b = BODY[self.made], self.part, self.beats
        rest = R.mul(self.rig.middle[self.rig.data["chest"]], self.rig.scale)
        x, y, z = part.at[f]
        floor = look["lowest"] + (look["lying"] - look["lowest"]) * smooth((f - part.land + 4) / 4)
        came = smooth((f - 1) / (b["contact"] - 2))
        # a thicker body lies further out along the weapon that carries it
        out = getattr(self.host, "carry", {}).get(self.made, 0) * smooth((f - b["contact"] + 7) / 7) * (1 - smooth((f - b["cut"]) / 10))
        x, y, z = R.add((x, y, z), R.mul(self.home.turn(self.along(f)), out)) if out else (x, y, z)
        return (x * came, rest[1] + (max(y, floor) - rest[1]) * smooth((f - b["contact"] + 7) / 7), z * came if self.made != "spitter" else rest[2] * (1 - came) + z * came)

    def perform(self):
        kind, part, n = self.made, self.part, self.beats["length"]
        clip = self.victim = self.rig.clip("victim", n)
        chest, points = self.rig.data["chest"], self.rig.middle
        goals = [self.goal(f) for f in range(n + 1)]
        if kind == "spitter":
            k, land = self.beats["cut"], part.land
            tall = R.mul(points[chest], self.rig.scale)[1]
            # the lower the blade, the deeper the stem hangs over
            bend = [min(58, max(0, (tall - g[1]) * 30)) * smooth((f - 3) / max(self.beats["contact"] - 3, 1)) * (1 - part.air[f] * .75) * (1 - .8 * smooth((f - k) / 5)) for f, g in enumerate(goals)]
            rows = plant(part, soft(bend, 1))
        else:
            rows = animal(kind, part)
            clip.lies = True
            clip.springs = tuple(clip.springs) + (("Neck", ("Root",), 3.0, .30, .09, 16), ("Head", ("Root", "Neck"), 3.6, .26, .10, 14))
        rest = R.mul(points[chest], self.rig.scale)
        places = [R.sub(g, rest) for g in goals]
        # its own height says when it hangs: legs that no longer reach the ground let go of it
        k, land = self.beats["cut"], part.land
        ride = [max(smooth((g[1] - rest[1] - .10) / .45), smooth((f - k) / 4)) for f, g in enumerate(goals)]
        ride = soft(soft(ride, 2), 1)
        # from the moment the legs could not fold any further they lie beside it
        flat = soft(soft([smooth((rest[1] - .10 - g[1]) / .35) for g in goals], 1), 1)
        for f, row in enumerate(rows):
            # still on its own feet: nothing but the solver
            row["ride"], row["flat"] = (ride[f], 0, 0), flat[f] * (1 - ride[f])
            row["wild"] = max(ride[f], smooth((f - self.beats["contact"]) / 4) * .5)
        clip.fn = lambda f: {k: v for k, v in rows[f].items() if k not in ("flat", "feet", "wild")}
        solve = clip.frames
        skip = ("Vine", "Petal", "Ridge", "Tail", "Jaw")
        body = [q for q in self.rig.points if not any(w in q for w in skip)]

        def frames():
            made, lift = solve(), []
            for f, frame in enumerate(made):
                turns, share = legs(kind, part, rows, f)
                for joint, a in turns.items():
                    frame[joint] = R.blend(frame[joint], R.euler(a), share) if share < 1 else R.euler(a)
                pose = self.rig.skeleton.pose(frame)
                # the bark on the back of the boar gives way when it lies on it
                deep = -.10 - (.30 * smooth((f - land + 3) / 4) if kind == "boar" else 0)
                lift.append(max(0, deep - min(pose[q].point(c)[1] for q in body for c in self.rig.points[q])) if share > .02 or kind == "boar" else 0)
            for frame, up in zip(made, [max(a, b) for a, b in zip(lift, soft(lift, 2))]):
                frame["Root"] = frame["Root"].at(R.add(frame["Root"].p, (0, up, 0)))
            calm(made, [n for n in self.rig.skeleton.names if n != "Root" and n in made[0]], [row["ride"][0] + row["flat"] for row in rows])
            return made
        clip.frames = frames
        for lap in range(5):
            for f, row in enumerate(rows):
                row["at"] = places[f]
            if kind == "spitter":
                roots(part, rows, places)
            got = clip.frames()
            off = []
            for f, turns in enumerate(got):
                at = self.rig.skeleton.pose(turns)[chest].point(points[chest])
                off.append(R.sub(goals[f], R.mul(at, self.rig.scale)))
            if max(R.size(o) for o in off) < .02:
                break
            places = [R.add(q, R.mul(o, .9)) for q, o in zip(places, off)]
            if lap == 3:
                break
        self._seen = None

        clip.got = got
        clip.frames = lambda: got

    def go(self, *_):
        raise AssertionError("a guest does what the scene says")

    def solved(self):
        """The attacker as the game draws him in front of this body: further off by the difference in width, the blade led to its chest."""
        if getattr(self, "_solved", None) is None:
            turns, world = self.host.solved()
            self.packed, self.misses = self.host.packed, self.host.misses
            seen, b, self.led = self.seen(), self.beats, []
            out = []
            for f, body in enumerate(world):
                body = {n: R.move(0, 0, -self.wider) * cf for n, cf in body.items()}
                w = min(smooth((f - b["contact"] + 2.4) / 2.4), 1 - smooth((f - b["hold"]) / (b["cut"] - b["hold"])))
                if w > 0:
                    hand = body["RightHand"]
                    aim = R.mul(hand.z, -1)
                    to = R.sub(R.add(seen[f]["at"][self.rig.data["chest"]].p, R.mul(hand.y, self.rest)), hand.p)
                    off = R.sub(to, R.mul(aim, R.dot(to, aim)))
                    if f >= b["contact"] and f <= b["hold"]:
                        self.led.append((R.size(off), f))
                    if R.size(off) > 1.6:
                        off = R.mul(R.unit(off), 1.6)
                    for side in ("Right", "Left") if self.both else ("Right",):
                        shift(body, side, R.mul(off, w))
                out.append(body)
            self._solved = turns, out
        return self._solved


class Double(Guest):
    """The Wendigo does what the oni does (pairlib.CAST), the attacker is the one drawn for the oni."""

    def __init__(self, p, own):
        self.host, self.made = p, own.made
        for n in ("race", "size", "weapon", "gap", "beats", "both", "blows", "lead", "a", "stabs", "blunt", "rest"):
            setattr(self, n, getattr(p, n))
        self.rest = own.rest
        self.rig, self.victim, self.home, self.far = own.rig, own.victim, own.home, own.far
        self.wider = self.rig.data["radius"] - p.rig.data["radius"]
        self.way = p.way and [(*k[:3], k[3] - self.wider) for k in p.way]
        self.part = type("Part", (), dict(land=p.beats["free"]))
        self._seen = None
        solve, scale = self.victim.frames, self.rig.scale
        body = [q for q in self.rig.points if q in ("UpperTorso", "LowerTorso", "Head")]
        made = solve()
        low = [min(pose[q].point(c)[1] for q in body for c in self.rig.points[q]) * scale for pose in map(self.rig.skeleton.pose, made)]
        # its back is thicker than that of the oni
        up = [max(0, -.12 - y) for y in low]
        up = [max(a, b) for a, b in zip(up, soft(soft(up, 2), 2))]
        for frame, y in zip(made, up):
            frame["Root"] = frame["Root"].at(R.add(frame["Root"].p, (0, y / scale, 0)))
        self.victim.frames = lambda: made


def shift(body, side, by):
    """Moves a hand, the arm follows (client/Warp.shift)."""
    upper, hand = body["UpperTorso"], body[side + "Hand"]
    shoulder, elbow = upper.point(R.c0(side + "Shoulder")), body[side + "UpperArm"].point(R.c0(side + "Elbow"))
    hand = hand.at(R.add(hand.p, by))
    arm, fore = R.limb({}, upper, side + "Shoulder", side + "Elbow", side + "Wrist", hand.point(R.c1(side + "Wrist")), R.sub(elbow, shoulder), False)
    body[side + "UpperArm"], body[side + "LowerArm"] = arm, fore
    body[side + "Hand"] = hand.at(fore.point(R.c0(side + "Wrist"))) * R.CF(R.mul(R.c1(side + "Wrist"), -1))


def calm(made, joints, loose, most=38):
    """A joint that jumps while the paws do not carry it (loose > 0) is given the frames around it to get there."""
    n = len(made)
    for joint in joints:
        for _ in range(12):
            quats = [m[joint].quat() for m in made]
            step = [R.quat_angle(a, b) for a, b in zip(quats, quats[1:])]
            bad = {g for f, s in enumerate(step) if s > most and max(loose[f], loose[f + 1]) > .02 for g in range(f - 1, f + 3) if 0 < g < n - 1}
            if not bad:
                break
            old = [m[joint] for m in made]
            for f in bad:
                made[f][joint] = R.blend(old[f], R.blend(old[f - 1], old[f + 1], .5), .6)


def guest(p, kind):
    return Guest(p, kind)


def report(q):
    """What can be measured: how far the blade is led, the ground, limbs that jump, the body in him."""
    q.solved()
    seen, out = q.seen(), [f"{q.race} {q.made}: lands f{q.part.land}"]
    far = max(q.led)
    out.append(f"{'!! ' if far[0] > 1.0 else ''}the blade is led by {far[0]:.2f} at most (f{far[1]})")
    skip = ("Vine", "Petal", "Ridge")
    low = [min(cf.point(p)[1] for n, cf in one["parts"].items() if n in q.rig.points and not any(w in n for w in skip) for p in q.rig.points[n]) * q.rig.scale for one in seen]
    out.append(f"{'!! ' if min(low) < -.35 else ''}lowest {min(low):.2f} at f{low.index(min(low))}, at the end {low[-1]:.2f}")
    for n in q.rig.skeleton.names:
        turn = [one["turns"][n].quat() for one in seen]
        step = [R.quat_angle(a, b) for a, b in zip(turn, turn[1:])]
        if max(step) > 45 and not any(w in n for w in skip + ("Tail",)):
            out.append(f"!  {n} turns {max(step):.0f} degrees into f{step.index(max(step)) + 1}")
    body = "Body" if q.made == "spitter" else q.rig.data["chest"]
    jump = [R.size(R.sub(a["at"][body].p, b["at"][body].p)) for a, b in zip(seen, seen[1:])]
    out.append(f"fastest {max(jump):.2f} studs a frame at f{jump.index(max(jump)) + 1}")
    return out
