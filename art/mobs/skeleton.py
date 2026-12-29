"""Forward kinematics of any creature from its rig card, and the way a clip is stored. No Blender and no numpy.

Space is the one of the clips: design units, +x the creature's right, +y up, -z forward. 0 is the floor."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "combat"))
import clip as C  # noqa: E402
import rigmath as R  # noqa: E402
from rigmath import CF  # noqa: E402


LOOPS = ("idle", "walk", "run", "downed", "pinned")


def loops(name):
    """home_: what it does at home, until somebody comes."""
    return name in LOOPS or name.startswith("home_")


class Skeleton:
    def __init__(self, joints):
        """joints: (name, parent, child, pivot in Blender space), parents first."""
        self.joints = [(n, p, c, (-v[0], v[2], v[1])) for n, p, c, v in joints]
        self.names = [j[0] for j in self.joints]
        self.pivot = {j[0]: j[3] for j in self.joints}

    def pose(self, turns):
        """Part -> how it has moved from the resting body."""
        out = {"HumanoidRootPart": CF()}
        for name, parent, child, pivot in self.joints:
            t = turns.get(name)
            at = out[parent] * CF(pivot)
            out[child] = (at * t if t else at) * CF(R.mul(pivot, -1))
        return out


LOOSE = {"Root": 0.08, "Spine": 0.15, "Waist": 0.2}


def store(name, frames, marks, scale=None, planted=None):
    """frames: a list of joint -> CF, one for every frame at 60. planted: frame -> True keeps the legs exact."""
    raw = {"length": round((len(frames) - 1) / C.FPS, 4), "fps": C.FPS,
           "marks": {n: round(f / C.FPS, 4) if n != "stride" else f for n, f in marks.items()}, "joints": {}}
    names = []
    for f in frames:
        names += [n for n in f if n not in names]
    for n in names:
        quats = []
        for f in frames:
            q = f[n].quat()
            if quats and sum(i * j for i, j in zip(quats[-1], q)) < 0:
                q = tuple(-c for c in q)
            quats.append(q)
        leg = any(k in n for k in ("Hip", "Knee", "Ankle", "Front", "Back", "Leg", "Shin"))
        room = LOOSE.get(n, 0.12 if leg else 2.2 if n.startswith("Whip") else 1.5 if n.startswith("Skirt") else 0.35)
        keep = C._thin(quats, R.slerp, R.quat_angle, lambda a, b: R.quat_angle(a, b) > C.WIDEST, [room] * len(quats))
        if len(keep) == 1 and R.quat_angle(quats[0], (0, 0, 0, 1)) < 0.1:
            continue
        raw["joints"][n] = [v for i in keep for v in [i] + [round(c * C.QUAT) for c in quats[i]]]
    places = [f["Root"].p for f in frames]
    keep = C._thin(places, lambda a, b, x: R.add(R.mul(a, 1 - x), R.mul(b, x)),
                   lambda a, b: R.size(R.sub(a, b)) / 0.004, lambda a, b: False)
    raw["root"] = [v for i in keep for v in [i] + [round(c * C.STUDS) for c in places[i]]]
    if scale:
        keep = C._thin(scale, lambda a, b, x: R.add(R.mul(a, 1 - x), R.mul(b, x)),
                       lambda a, b: R.size(R.sub(a, b)) / 0.006, lambda a, b: False)
        raw["scale"] = [v for i in keep for v in [i] + [round(c * 1000) for c in scale[i]]]
    return raw


def about(axis, a):
    """A turn by a radians about a unit axis."""
    from math import cos, sin
    x, y, z = axis
    c, s, t = cos(a), sin(a), 1 - cos(a)
    return CF((0, 0, 0), (t * x * x + c, t * x * y + s * z, t * x * z - s * y), (t * x * y - s * z, t * y * y + c, t * y * z + s * x),
              (t * x * z + s * y, t * y * z - s * x, t * z * z + c))


def prop(skeleton, points, frames, joint, parts, floor=-.05, most=1.2, loop=False):
    """What lies on tusks, antlers or petals is held up by them: the joint gives until the parts are out of the ground."""
    up = next(p for n, p, _, _ in skeleton.joints if n == joint)
    n, need, ways = len(frames), [], []

    def turned(f, axis, a):
        over = skeleton.pose(f)[up].rot()
        return {**f, joint: (over.inv() * about(axis, a) * over * f[joint].rot()).at(f[joint].p)}

    def deepest(f):
        pose = skeleton.pose(f)
        return min((pose[p].point(q) for p in parts for q in points[p]), key=lambda q: q[1])
    for f in frames:
        q, a, axis = deepest(f), 0, None
        if q[1] < floor:
            arm = R.sub(q, skeleton.pose(f)[up].point(skeleton.pivot[joint]))
            axis = R.unit(R.cross((arm[0], 0, arm[2]), (0, 1, 0)))
            lo, hi = 0, most
            for _ in range(10):
                a = (lo + hi) / 2
                lo, hi = (a, hi) if deepest(turned(f, axis, a))[1] < floor else (lo, a)
            a = hi
        need.append(a)
        ways.append(axis)
    if not any(need):
        return
    # frames next to the ones that need it borrow their axis, so it comes and goes softly
    at = (lambda i: i % (n - 1)) if loop else (lambda i: min(max(i, 0), n - 1))
    wide = [max(need[at(i + d)] for d in range(-3, 4)) for i in range(n)]
    for i in range(n):
        a = max(sum(wide[at(i + d)] for d in range(-3, 4)) / 7, need[i])
        if a > .002:
            axis = ways[i] or next(ways[at(i + d * s)] for d in range(1, n) for s in (1, -1) if ways[at(i + d * s)])
            frames[i][joint] = turned(frames[i], axis, a)[joint]


def replay(raw, frame, names):
    """What the game draws at a frame: joint -> CF, and the squash."""
    out = {}
    for n in names:
        flat = raw["joints"].get(n)
        if not flat:
            out[n] = CF()
            continue
        a, b, x = C._flat(flat, 5, frame)
        out[n] = R.from_quat(R.slerp(flat[a + 1:a + 5], flat[b + 1:b + 5], x) if x else flat[a + 1:a + 5])

    def line(flat):
        a, b, x = C._flat(flat, 4, frame)
        return tuple((p + (q - p) * x) / 1000 for p, q in zip(flat[a + 1:a + 4], flat[b + 1:b + 4]))
    out["Root"] = out["Root"].at(line(raw["root"]))
    return out, line(raw["scale"]) if raw.get("scale") else (1, 1, 1)


WHOLE = 150000      # characters in one script file, Roblox stops at 200,000


def files(kind, clips):
    """File name -> text. What does not fit in one script goes into <kind>_2, <kind>_3, which the first one joins."""
    names, n = list(clips), 1
    weight = {k: sum(map(len, raw["joints"].values())) + len(raw["root"]) for k, raw in clips.items()}
    while True:
        groups, part, full = [[] for _ in range(n)], 0, 0
        for k in names:
            if full + weight[k] / 2 > sum(weight.values()) / n and part < n - 1:
                part, full = part + 1, 0
            groups[part].append(k)
            full += weight[k]
        more = [f"{kind}_{i + 1}" for i in range(1, n)]
        out = {name: lua(kind, {k: clips[k] for k in g}, more if not i else ()) for i, (name, g) in enumerate(zip([kind] + more, groups))}
        if max(map(len, out.values())) <= WHOLE:
            return out
        n += 1
        assert n <= len(names), f"{kind}: one clip alone is too long for a script"


def lua(kind, clips, more=()):
    out = ["--!strict", f"-- generated by art/mobs/animate.py from art/mobs/clips_{kind}.py, do not edit", "return {"]
    # joints that move alike in many clips (the plaited whip) are written once
    seen, shared = {}, {}
    for raw in clips.values():
        for flat in raw["joints"].values():
            t = C.text(flat, 4)
            seen[t] = seen.get(t, 0) + 1
    for t, n in seen.items():
        if n > 1 and len(t) > 24:
            shared[t] = len(shared) + 1
    if shared:
        out[-1:] = ["local same = {", *(f'\t"{t}",' for t in shared), "}", "return {"]
    for name, raw in clips.items():
        out += [f"\t{name} = {{", f"\t\tlength = {raw['length']},", f"\t\tfps = {raw['fps']},",
                "\t\tmarks = { " + ", ".join(f"{n} = {t}" for n, t in raw["marks"].items()) + " }," if raw["marks"] else "\t\tmarks = {},",
                "\t\tjoints = {"]
        out += [f"\t\t\t{joint} = same[{shared[t]}]," if t in shared else f'\t\t\t{joint} = "{t}",' for joint, t in ((j, C.text(flat, 4)) for j, flat in raw["joints"].items())]
        out += ["\t\t},", f'\t\troot = "{C.text(raw["root"], 3)}",']
        if raw.get("scale"):
            out.append("\t\tscale = { " + ", ".join(map(str, raw["scale"])) + " },")
        out.append("\t},")
    out.append("}")
    if more:
        out[out.index("return {")] = "local clips: { [string]: any } = {"
        out += ["for _, part in { " + ", ".join(f'require("./{m}") :: any' for m in more) + " } do", "\tfor name, clip in part do", "\t\tclips[name] = clip", "\tend", "end", "return clips"]
    return "\n".join(out) + "\n"
