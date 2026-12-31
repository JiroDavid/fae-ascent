"""The sword stays in the fist. Takes a clip as it is written in Data/Clips6* and gives the arm and the weapon anew:

The weapon sits in the palm and turns about ONE axis only, the wrist's (x of the fist), between two angles. What the blade
does beyond that the arm has to do by rolling about its own length. Before this the arm and the weapon were placed apart
from each other, so a sword turned 500 to 1100 degrees inside the hand in one swing.

angle: 0 is the blade in line with the arm, 90 is across the fist (how a sword is held), 180 along the forearm.
"""
import re
import numpy as np

FLOOR = -2.92


def norm(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def mat(q):
    x, y, z, w = norm(np.array(q, float))
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def quat(m):
    t = np.trace(m)
    k = np.array([t, m[0, 0], m[1, 1], m[2, 2]])
    i = int(np.argmax(k))
    if i == 0:
        q = [m[2, 1] - m[1, 2], m[0, 2] - m[2, 0], m[1, 0] - m[0, 1], 1 + t]
    elif i == 1:
        q = [1 + m[0, 0] - m[1, 1] - m[2, 2], m[0, 1] + m[1, 0], m[0, 2] + m[2, 0], m[2, 1] - m[1, 2]]
    elif i == 2:
        q = [m[0, 1] + m[1, 0], 1 - m[0, 0] + m[1, 1] - m[2, 2], m[1, 2] + m[2, 1], m[0, 2] - m[2, 0]]
    else:
        q = [m[0, 2] + m[2, 0], m[1, 2] + m[2, 1], 1 - m[0, 0] - m[1, 1] + m[2, 2], m[1, 0] - m[0, 1]]
    return norm(np.array(q, float))


def track(flat, n):
    """Every frame of a track as (positions, matrices)."""
    k = np.array(flat, float).reshape(-1, 8)
    P, M = [], []
    for f in range(n):
        i = int(np.searchsorted(k[:, 0], f, side="right")) - 1
        a, b = k[max(i, 0)], k[min(i + 1, len(k) - 1)]
        u = 0 if b[0] <= a[0] else min(max((f - a[0]) / (b[0] - a[0]), 0), 1)
        p, q = norm(a[4:]), norm(b[4:])
        q = -q if p @ q < 0 else q
        P.append((a[1:4] + (b[1:4] - a[1:4]) * u) / 1000)
        w = np.arccos(min(p @ q, 1))
        M.append(mat(p + (q - p) * u if w < 1e-4 else (np.sin((1 - u) * w) * p + np.sin(u * w) * q) / np.sin(w)))
    return np.array(P), np.array(M)


def rx(a):
    c, s, o, i = np.cos(a), np.sin(a), np.zeros_like(a), np.ones_like(a)
    return np.stack([np.stack([i, o, o], -1), np.stack([o, c, -s], -1), np.stack([o, s, c], -1)], -2)


def ry(a):
    c, s, o, i = np.cos(a), np.sin(a), np.zeros_like(a), np.ones_like(a)
    return np.stack([np.stack([c, o, s], -1), np.stack([o, i, o], -1), np.stack([-s, o, c], -1)], -2)


def carried(axes):
    """Frames along the arm that never roll by themselves: y is the arm (upwards), carried from frame to frame."""
    y = norm(axes)
    x = norm(np.cross(y[0], [0, 0, 1.0]) if abs(y[0][2]) < .9 else np.cross(y[0], [1.0, 0, 0]))
    out = []
    for f in range(len(y)):
        if f:
            v, c = np.cross(y[f - 1], y[f]), y[f - 1] @ y[f]
            x = x + np.cross(v, x) + np.cross(v, np.cross(v, x)) / (1 + max(c, -.999))
            x = norm(x - y[f] * (x @ y[f]))
        out.append(np.stack([x, y[f], np.cross(x, y[f])], 1))
    return np.array(out)


def blur(v, wide=1.6):
    r = int(wide * 3) + 1
    k = np.exp(-.5 * (np.arange(-r, r + 1) / wide) ** 2)
    v = np.asarray(v, float)
    pad = np.pad(v, [(r, r)] + [(0, 0)] * (v.ndim - 1), mode="edge")
    return np.apply_along_axis(lambda c: np.convolve(c, k / k.sum(), "valid"), 0, pad)


def rolled(W, tip, length, like, most=90, pace=5):
    """How far the handle rolls in the fist so that the edge goes first: slowly, during the wind-up, and back after it.
    like: both edges are the same."""
    n = len(W)
    v = np.gradient(tip, axis=0)
    # the edge only matters where the blade cuts, not where it moves along itself
    x, y = (v * W[:, :, 0]).sum(1), (v * W[:, :, 1]).sum(1)
    w = np.clip(np.hypot(x, y) / (length * .12), 0, 1) ** 2
    way = np.arctan2(-x, y) if like else np.arctan2(x, -y)
    c = np.radians(np.arange(-most, most + 1, 5))
    gap = c - way[:, None]
    cost = w[:, None] * (np.sin(gap) ** 2 if like else np.sin(gap / 2) ** 2) * 10 + .25 * (1 - w)[:, None] * (c / 1.57) ** 2
    cost[0] += 20 * c ** 2
    cost[-1] += 20 * c ** 2
    best, back, steps = cost[0], [], range(-(pace // 5) - 1, pace // 5 + 2)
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
    out = [i]
    for pick in reversed(back):
        i -= steps[pick[i]]
        out.append(i)
    return blur(c[out[::-1]], 2)


def rz(a):
    c, s, o, i = np.cos(a), np.sin(a), np.zeros_like(a), np.ones_like(a)
    return np.stack([np.stack([c, -s, o], -1), np.stack([s, c, o], -1), np.stack([o, o, i], -1)], -2)


SHOULDER, REACH, IN, OUT, PALM = 0.5, 1.3, -0.35, 0.7, 0.8     # as in Body6.luau
BOXES = (((0, 0, 0), (1.05, 1.05, .6)), ((0, 1.5, 0), (.65, .65, .65)))


def angles(tp, tm, fist, A, blade, hits, low, high, rest, follow, easy, length, roll, bend, trail, edge, grip, sure):
    """The roll of the arm and the angle of the wrist, every frame, found together over the whole clip."""
    n = len(fist)
    ph, th = np.radians(np.arange(0, 360, 5)), np.radians(np.arange(low, high + 1, 5))
    d = np.stack([np.sin(ph)[:, None] * -np.sin(th), np.broadcast_to(-np.cos(th), (len(ph), len(th))),
                  np.cos(ph)[:, None] * -np.sin(th)], -1)
    way = np.einsum("nij,ptj->npti", A, d)
    near = np.min(np.abs(np.arange(n)[:, None] - np.array(hits or [-99])), 1)
    want = follow * (1 + 2.5 * np.exp(-(near / 5.0) ** 2))
    tip = fist + blade * length
    speed = np.gradient(tip, axis=0) if n > 1 else np.zeros_like(tip)
    if trail:
        # held the other way round: the blade is left behind by the hand
        run = np.gradient(blur(fist, 2), axis=0) if n > 1 else np.zeros_like(fist)
        share = np.clip(np.linalg.norm(run, axis=1) / .45, 0, 1)[:, None] * trail
        blade = norm(blade * (1 - share) - norm(run) * share + 1e-6)
    off = np.degrees(np.arccos(np.clip(np.einsum("npti,ni->npt", way, blade), -1, 1)))
    cost = want[:, None, None] * (off / 10) ** 2 + easy * ((np.degrees(th) - rest) / 10) ** 2
    cost = cost + 40 * np.maximum(0, FLOOR - (fist[:, None, None, 1] + way[..., 1] * length)) ** 2
    # not through his own body
    for far in (1.3, 2.1, 3.0):
        at = np.einsum("nji,nptj->npti", tm, fist[:, None, None] + way * far - tp[:, None, None])
        for mid, half in BOXES:
            deep = np.min(np.array(half) - np.abs(at - np.array(mid)), -1)
            cost = cost + 25 * np.clip(deep, 0, .4) / .4
    # which side of the fist it comes out of. The thumb is ahead of a hanging arm and on top of one held out
    if grip:
        down = -np.einsum("nji,nj->ni", tm, A[:, :, 1])
        thumb = np.stack([0 * down[:, 0], -down[:, 2], down[:, 1]], -1)
        thumb = thumb - down * (thumb * down).sum(1, keepdims=True)
        clear = np.linalg.norm(thumb, axis=1)
        out = np.stack([-np.sin(ph), 0 * ph, -np.cos(ph)], -1)
        lies = np.einsum("nij,pj,ni->np", A, out, np.einsum("nij,nj->ni", tm, norm(thumb))) * grip
        cost = cost + (clear[:, None] * sure * np.maximum(0, .5 - lies) ** 2)[:, :, None] * np.sin(th)
    # the edge goes first, not the flat of the blade
    fast = np.clip(np.linalg.norm(speed, axis=1) / (length * .12), 0, 1)
    flat_side = np.stack([np.cos(ph), 0 * ph, -np.sin(ph)], -1)
    side = np.einsum("nij,pj,ni->np", A, flat_side, norm(speed))
    cost = cost + edge * (fast[:, None] * side ** 2)[:, :, None]
    best, back = cost[0], []
    moves = [(i, j) for i in range(-4, 5) for j in range(-3, 4)]
    for f in range(1, n):
        opts = []
        for i, j in moves:
            s = np.roll(best, i, 0)
            if j:
                t = np.full_like(s, 1e9)
                if j > 0:
                    t[:, j:] = s[:, :-j]
                else:
                    t[:, :j] = s[:, -j:]
                s = t
            opts.append(s + roll * i * i + bend * j * j)
        opts = np.array(opts)
        pick = opts.argmin(0)
        back.append(pick)
        best = opts.min(0) + cost[f]
    p, t = np.unravel_index(best.argmin(), best.shape)
    P, Q = [p], [t]
    for pick in reversed(back):
        i, j = moves[pick[p % len(ph), t]]
        p, t = p - i, t - j
        P.append(p)
        Q.append(t)
    return blur(np.radians(np.array(P[::-1]) * 5.0)), blur(np.radians(low + np.array(Q[::-1]) * 5.0))


def solve(tp, tm, ap, am, wp, wm, hits, low=20, high=105, rest=70, follow=1.0, easy=.12, length=7.0, roll=.35, bend=.6,
          trail=0, edge=6, two=0, like=True, grip=0, sure=60, side=1):
    """low, high: how far the wrist goes. rest: where it likes to be. follow: how much the drawn blade counts, easy: how
    much the rest does. grip: 1 the usual way, -1 backhanded, 0 either. trail: held the other way round. two: the left hand holds on this far down the handle.
    Returns arm (position, matrix) in the torso, weapon matrix in the arm and how well the left hand reaches (0 to 1)."""
    how = (low, high, rest, follow, easy, length, roll, bend, trail, edge, grip, sure)
    arm = tm @ am
    blade = -(arm @ wm)[:, :, 2]
    fist0 = ap + np.einsum("nij,nj->ni", am, wp)                # in the torso
    fist, up, mid, miss = fist0, am[:, :, 1], ap, None
    for turn in range(4 if two else 1):
        A = carried(np.einsum("nij,nj->ni", tm, up))
        world = tp + np.einsum("nij,nj->ni", tm, fist)
        P, Q = angles(tp, tm, world, A, blade, hits, *how)
        won, arm2 = rx(Q - np.pi / 2), A @ ry(P)
        if not two:
            break
        along = np.einsum("nji,nj->ni", tm, -(arm2 @ won)[:, :, 2])
        line = fist - along * two - np.array([-1.5, SHOULDER, 0])
        miss = np.maximum(0, np.linalg.norm(line, axis=1) - (REACH + OUT))
        if turn == 3:
            break
        # both hands on it: the right one comes over only as far as the left arm is too short
        pull = (fist - fist0) - norm(line) * (miss * 1.15)[:, None]
        far = np.linalg.norm(pull, axis=1, keepdims=True)
        fist = fist0 + blur(pull * np.minimum(1, 1.9 / np.maximum(far, 1e-6)), 2.2)
        line = fist - np.array([1.5 * side, SHOULDER, 0])
        slide = np.clip(np.linalg.norm(line, axis=1) - REACH, IN, OUT)[:, None]
        up, mid = -norm(line), np.array([1.5 * side, SHOULDER, 0]) + norm(line) * (slide + .5)
        fist = np.array([1.5 * side, SHOULDER, 0]) + norm(line) * (slide + REACH)
    if not trail:
        W = arm2 @ won
        world = tp + np.einsum("nij,nj->ni", tm, fist)
        won = won @ rz(rolled(W, world - W[:, :, 2] * length, length, like))
    reach = None if miss is None else blur(np.clip(1 - (miss - .15) / .35, 0, 1), 2)
    return mid, np.swapaxes(tm, 1, 2) @ arm2, won, reach


def between(a, b, u):
    p, q = quat(a), quat(b)
    q = -q if p @ q < 0 else q
    return mat(p + (q - p) * u)


def flat(p, m):
    out, last = [], None
    for f in range(len(m)):
        q = quat(m[f])
        q = -q if last is not None and q @ last < 0 else q
        last = q
        out += [f] + [round(c * 1000) for c in p[f]] + [round(c * 10000) for c in q]
    return out


CLIP = r"\n\t(%s) = \{\n(.*?)\n\t\},"


def redo(text, name, limbs=(("RA", "RW"),), **how):
    m = re.search(CLIP % re.escape(name), text, re.S)
    b = m.group(2)
    T = {k: [float(x) for x in v.split(",") if x.strip()] for k, v in re.findall(r"\n\t\t\t(\w+) = \{([^{}]*)\}", b)}
    n = int(round(float(re.search(r"length = ([\d.]+)", b).group(1)) * 60)) + 1
    marks = dict(re.findall(r"(\w+) = ([\d.]+)", re.search(r"marks = \{(.*?)\}", b).group(1)))
    hits = [round(float(v) * 60) for k, v in marks.items() if re.fullmatch(r"hit\d+", k)]
    line = re.search(r"\n\t\thold = \{(.*)\},", b).group(1)
    tp, tm = track(T["Torso"], n)
    for limb, held in limbs:
        if held not in T:
            continue
        own = held[0]
        runs = [(int(f), w) for f, w in re.findall(r'\{ (\d+), "(\w)" \}', re.search(held + r" = \{(.*?\}) \}", line).group(1))]
        runs.append((n, None))
        (ap, am), (wp, wm) = track(T[limb], n), track(T[held], n)
        grip = np.zeros(n)
        for (a, who), (z, _) in zip(runs, runs[1:]):
            if who != own or z - a < 6:
                continue
            c = slice(a, z)
            mid, arm, won, reach = solve(tp[c], tm[c], ap[c], am[c], wp[c], wm[c], [h - a for h in hits if a <= h < z],
                                         side=1 if own == "R" else -1, **how)
            keep_a, keep_z = 5 if a > 0 else 0, 5 if z < n else 0
            for i in range(z - a):
                # where it leaves the hand or comes back to it, it is where it was
                u = min(1, i / keep_a if keep_a else 1, (z - a - 1 - i) / keep_z if keep_z else 1)
                f = a + i
                if u >= 1:
                    ap[f], am[f], wm[f] = mid[i], arm[i], won[i]
                elif u > 0:
                    ap[f] = ap[f] + (mid[i] - ap[f]) * u
                    am[f], wm[f] = between(am[f], arm[i], u), between(wm[f], won[i], u)
                if reach is not None:
                    grip[f] = reach[i] * u
        for key, val in ((limb, flat(ap, am)), (held, flat(wp, wm))):
            b = re.sub(r"(\n\t\t\t%s = )\{[^{}]*\}" % key, lambda g: g.group(1) + "{ " + ", ".join(map(str, val)) + " }", b)
        if how.get("two") and own == "R":
            rows, last = [], None
            for f, g in enumerate(np.round(grip, 2)):
                if g != last:
                    rows.append("{ %d, %g, %g }" % (f, g, how["two"]))
                    last = g
            b = re.sub(r"(\n\t\tgrip = )\{.*\},", lambda g: g.group(1) + "{ " + ", ".join(rows) + " },", b)
    return text[:m.start(2)] + b + text[m.end(2):]
