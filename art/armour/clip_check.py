"""python3 art/armour/clip_check.py [--at HEAD] [--only astral_knight] [--pairs 6]
Plays every motion of the nine races on the armours (art/out/armour/points.json from build.py) and measures how deep a
piece cuts into another limb with its armour. The motions come from a commit, never from files somebody is working on.

A number is what the armour adds: the depth on the bare blocky body in the same frame, or of the armour in the rest pose,
whichever is more, is taken off, because limbs of a blocky body go through each other at every elbow anyway. A limb with
its armour counts as solid and convex at every height, so what stands off a little, like a horn, is overrated."""
import json
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
# the cloth and plate on two limbs that touch are this thick together
CELL, SEEN = .04, .25
LUNE = shutil.which("lune") or os.path.expanduser("~/.rokit/bin/lune")

GROUPS = {
    "walk, run, sprint": lambda n: n.startswith(("walk_", "run_", "sprint_", "turn_")),
    "roll, dash": lambda n: n.startswith(("roll_", "dash")),
    "standing, idle acts": lambda n: n == "idle" or n.startswith("act_"),
    "combo": lambda n: n.startswith("m1_"),
    "skills": lambda n: n in ("q", "e", "r", "c", "x"),
}


def group(name):
    return next((g for g, f in GROUPS.items() if f(name)), "jump, climb, rest")


def motions(at):
    """clip -> frames of { part: 3x4 }"""
    with tempfile.TemporaryDirectory() as tmp:
        tar = subprocess.run(["git", "archive", at, "src/shared", "art/combat/rigmath.py"], cwd=ROOT, check=True, capture_output=True).stdout
        subprocess.run(["tar", "-x", "-C", tmp], input=tar, check=True)
        shutil.copy(os.path.join(HERE, "clips.luau"), tmp)
        subprocess.run([LUNE, "run", os.path.join(tmp, "clips.luau"), os.path.join(tmp, "all.json")], cwd=ROOT, check=True)
        with open(os.path.join(tmp, "all.json")) as f:
            raw = json.load(f)
        sys.path.insert(0, os.path.join(tmp, "art", "combat"))
        import rigmath as R

    def flat(parts):
        return {n: np.array([[c.x[i], c.y[i], c.z[i], c.p[i]] for i in range(3)]) for n, c in parts.items()}
    out = {}
    for name, frames in raw["clips"].items():
        out[name] = []
        for f in frames:
            t = {}
            for j in R.ORDER:
                q = f[j]
                n = sum(c * c for c in q) ** .5
                t[j] = R.from_quat(tuple(c / n for c in q), tuple(f["root"]) if j == "Root" else (0, 0, 0))
            out[name].append(flat(R.forward(t)))
    for name, one in raw["poses"].items():
        sides, frames = {}, []
        for k in one["keys"]:
            _, upper = R.torso(k["body"], k["chest"])

            def hand(spec, side):
                push = spec[2] if len(spec) > 2 and isinstance(spec[2], list) else R.sub(spec[0], upper.point(R.c0(side + "Shoulder")))
                return R.grasp(tuple(spec[0]), tuple(spec[1]), tuple(push))
            foot = lambda f: tuple(f) + (0,) * (5 - len(f))
            frames.append(flat(R.forward(R.solve({
                "hips": k["body"], "chest": k["chest"], "head": (0, 0, 0), "gaze": 1, "ride": 0,
                "right": hand(k["right"], "Right"), "left": hand(k["left"], "Left"), "grip": k.get("grip") or 0, "grip_at": R.GRIP, "holder": one["holder"],
                "right_foot": foot(k["rightFoot"]), "left_foot": foot(k["leftFoot"]),
                "right_elbow": (.75, -1, .45), "left_elbow": (-.75, -1, .45), "right_knee": (.35, 0, -1), "left_knee": (-.35, 0, -1)}, sides))))
        out[name] = frames
    return out, flat(R.forward({j: R.CF() for j in R.ORDER}))


def hull(p):
    p = p[np.lexsort((p[:, 1], p[:, 0]))]

    def half(q):
        h = []
        for a in q:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (a[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (a[0] - h[-2][0]) <= 1e-9:
                h.pop()
            h.append(a)
        return h
    return np.array(half(p)[:-1] + half(p[::-1])[:-1])


class Solid:
    """How deep a point is inside, on a grid in the space of the limb."""

    def __init__(self, sets):
        lo = np.min([v.min(0) for v, _ in sets], 0) - CELL
        hi = np.max([v.max(0) for v, _ in sets], 0) + CELL
        self.lo, n = lo, np.ceil((hi - lo) / CELL).astype(int) + 1
        x, z = (lo[i] + CELL * np.arange(n[i]) for i in (0, 2))
        X, Z = np.meshgrid(x, z, indexing="ij")
        d = np.zeros(n)
        for j in range(n[1]):
            y, cut = lo[1] + CELL * j, []
            for v, t in sets:
                for a, b in ((0, 1), (1, 2), (2, 0)):
                    p, q = v[t[:, a]], v[t[:, b]]
                    on = (p[:, 1] - y) * (q[:, 1] - y) < 0
                    if on.any():
                        k = ((y - p[on, 1]) / (q[on, 1] - p[on, 1]))[:, None]
                        cut.append((p[on] + (q[on] - p[on]) * k)[:, [0, 2]])
            if not cut:
                continue
            h = hull(np.concatenate(cut))
            if len(h) < 3:
                continue
            e = np.roll(h, -1, 0) - h
            e /= np.linalg.norm(e, axis=1)[:, None]
            inside = [(X - a[0]) * -w[1] + (Z - a[1]) * w[0] for a, w in zip(h, e)]
            d[:, j] = np.clip(np.min(inside, 0), 0, None)
        # up and down: how far the column goes on
        for way in (1, -1):
            run = np.zeros((n[0], n[2]))
            for j in range(n[1])[::way]:
                run = np.where(d[:, j] > 0, run + CELL, 0)
                d[:, j] = np.minimum(d[:, j], run)
        self.d = d

    def deep(self, p):
        i = np.round((p - self.lo) / CELL).astype(int)
        ok = ((i >= 0) & (i < self.d.shape)).all(-1)
        out = np.zeros(p.shape[:-1])
        j = i[ok]
        out[ok] = self.d[j[:, 0], j[:, 1], j[:, 2]]
        return out


def cube(h):
    v = np.array([[(i & 1) * 2 - 1, (i >> 1 & 1) * 2 - 1, (i >> 2) * 2 - 1] for i in range(8)], float) * h
    q = [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)]
    return v, np.array([t for a, b, c, d in q for t in ((a, b, c), (a, c, d))])


def skin(v, t, step=.2):
    """Points all over a surface."""
    out = [v]
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    n = np.clip(np.ceil(np.max([np.linalg.norm(b - a, axis=1), np.linalg.norm(c - a, axis=1), np.linalg.norm(c - b, axis=1)], 0) / step), 1, 12).astype(int)
    for k in np.unique(n):
        on = n == k
        for i in range(k):
            for j in range(k - i):
                u, w = (i + 1 / 3) / k, (j + 1 / 3) / k
                out.append(a[on] * (1 - u - w) + b[on] * u + c[on] * w)
    p = np.concatenate(out)
    return p[np.unique(np.round(p / (step * .7)).astype(int), axis=0, return_index=True)[1]]


def depths(limbs, solids, frames, rest):
    """(piece, limb) -> depth in every frame, and in the rest pose"""
    names, out = list(limbs), {}
    for b in names:
        B = frames[b]
        for a in names:
            if a == b:
                continue
            p, A = limbs[a], frames[a]
            reach = np.linalg.norm(p, axis=1).max() + np.linalg.norm(np.array(solids[b].d.shape) * CELL) / 2 + .3
            near = np.linalg.norm(A[:, :, 3] - B[:, :, 3], axis=1) < reach
            d = np.zeros(len(A))
            for i in np.array_split(np.flatnonzero(near), max(1, near.sum() // 400)):
                if len(i):
                    w = np.einsum("fij,pj->fpi", A[i, :, :3], p) + A[i, None, :, 3]
                    d[i] = solids[b].deep(np.einsum("fji,fpj->fpi", B[i, :, :3], w - B[i, None, :, 3])).max(1)
            r = solids[b].deep(((rest[a][:, :3] @ p.T).T + rest[a][:, 3] - rest[b][:, 3]) @ rest[b][:, :3]).max()
            out[a, b] = d, r
    return out


def main():
    arg = lambda n, d: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
    with open(os.path.join(ROOT, "art", "out", "armour", "points.json")) as f:
        suits = json.load(f)
    clips, rest = motions(arg("--at", "HEAD"))
    names = [n for n, fs in clips.items() for _ in fs]
    frames = {p: np.array([f[p] for fs in clips.values() for f in fs]) for p in rest}
    print(f"{len(clips)} motions, {len(names)} frames")
    sys.path.insert(0, HERE)
    from sizes import REST
    bare = {p: cube(np.array((h[0], h[2], h[1]))) for p, (_, h) in REST.items()}
    base = depths({p: skin(*s) for p, s in bare.items()}, {p: Solid([s]) for p, s in bare.items()}, frames, rest)
    kinds = np.array([group(n.split(":")[1]) for n in names])
    for suit in arg("--only", ",".join(suits)).split(","):
        worn = {}
        for p, (c, _) in REST.items():
            sets = [bare[p]]
            if p in suits[suit]:
                s = suits[suit][p]
                sets.append((np.array(s["v"]) - (-c[0], c[2], c[1]), np.array(s["t"])))
            worn[p] = sets
        got = depths({p: np.concatenate([skin(*s) for s in sets]) for p, sets in worn.items()}, {p: Solid(sets) for p, sets in worn.items()}, frames, rest)
        pairs = {}
        for (a, b), (d, r) in got.items():
            k = tuple(sorted((a, b)))
            add = np.clip(d - np.maximum(base[a, b][0], r), 0, None)
            pairs[k] = np.maximum(pairs[k], add) if k in pairs else add
        worst = np.max(list(pairs.values()), 0)
        print(f"\n{suit}: deeper than {SEEN} in {(worst > SEEN).mean():.0%} of all frames, deeper than .35 in {(worst > .35).mean():.0%}")
        for g in [*GROUPS, "jump, climb, rest"]:
            on = kinds == g
            i = np.flatnonzero(on)[worst[on].argmax()]
            k = max(pairs, key=lambda q: pairs[q][i])
            print(f"  {g:22} mean {worst[on].mean():.2f}  over {SEEN} {(worst[on] > SEEN).mean():4.0%}  worst {worst[i]:.2f} {names[i]} {k[0]} / {k[1]}")
        for k in sorted(pairs, key=lambda q: -(pairs[q] > SEEN).mean())[:int(arg("--pairs", 6))]:
            d = pairs[k]
            i = d.argmax()
            print(f"    {k[0] + ' / ' + k[1]:32} over {SEEN} {(d > SEEN).mean():4.0%}  worst {d[i]:.2f} {names[i]}")


if __name__ == "__main__":
    main()
