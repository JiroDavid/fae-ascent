"""Stone pieces shared by the Assayer and its Witnesses: carved drapery, dressed blocks, stone hands, chains, coins and
candles. Everything returns (verts, faces) in Blender space: x the creature's left, -y its front, z up."""
import math
import random

import numpy as np
from mathutils import Matrix, Vector

import parts_kit as K
from shapes import at, curve, join, lathe, turned

TAU = math.tau


def folds(theta, t, count, phase, lean, seed=0.0):
    """Carved cloth: round ridges with narrow deep valleys, leaning and wandering as they fall. -1 valley .. 1 crest."""
    a = theta * count * .5 + phase + lean * t + .55 * math.sin(theta * 3 + t * 2.3 + seed)
    ridge = abs(math.sin(a)) ** .55
    big = math.sin(theta * 2.0 + seed * 1.7 + t * 1.4)
    return (ridge - .62) * (1.5 + .5 * big)


def drape(rings, seg=44, count=14, phase=0.0, lean=2.0, seed=0.0, hem=0.0, turn=(0.0, TAU)):
    """rings, bottom up: (z, cx, cy, rx, ry, depth). depth is how far the folds stand out, in studs. hem: the first ring
    hangs unevenly by so many studs. A closed solid."""
    rnd = random.Random(int(seed * 100) + 7)
    drop = [rnd.uniform(-1, 1) for _ in range(seg)]
    verts, ids = [], []
    for k, (z, cx, cy, rx, ry, depth) in enumerate(rings):
        t = k / max(len(rings) - 1, 1)
        row = []
        for i in range(seg):
            th = TAU * i / seg
            f = folds(th, t, count, phase, lean, seed) * depth
            row.append(len(verts))
            zz = z
            if k == 0 and hem:
                zz += hem * (.6 * drop[i] + .4 * math.sin(th * 5 + seed))
            verts.append((cx + math.cos(th) * (rx + f), cy + math.sin(th) * (ry + f), zz))
        ids.append(row)
    faces = []
    for a, b in zip(ids, ids[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            faces.append((a[i], a[j], b[j], b[i]))
    for row, ring, flip in ((ids[0], rings[0], True), (ids[-1], rings[-1], False)):
        mid = len(verts)
        verts.append((ring[1], ring[2], ring[0] + (.15 if flip and hem else 0)))
        for i in range(seg):
            j = (i + 1) % seg
            faces.append((row[j], row[i], mid) if flip else (row[i], row[j], mid))
    return verts, faces


def sleeve(points, radii, seg=20, count=8, depth=.14, phase=0.0, lean=2.5, flat=1.0, steps=9):
    """A robed limb: a folded tube along a smooth line. radii are spread over its length."""
    path = [Vector(p) for p in curve(points, steps)]
    verts, ids, side = [], [], None
    for k, p in enumerate(path):
        t = k / (steps - 1)
        d = (path[min(k + 1, steps - 1)] - path[max(k - 1, 0)]).normalized()
        if side is None:
            side = d.cross(Vector((0, 0, 1) if abs(d.z) < .9 else (0, -1, 0))).normalized()
        side = (side - d * side.dot(d)).normalized()
        other = d.cross(side)
        r = float(np.interp(t, np.linspace(0, 1, len(radii)), radii))
        row = []
        for i in range(seg):
            th = TAU * i / seg
            rr = r + folds(th, t, count, phase, lean) * depth * min(1, r)
            row.append(len(verts))
            verts.append(tuple(p + side * math.cos(th) * rr + other * math.sin(th) * rr * flat))
        ids.append(row)
    faces = []
    for a, b in zip(ids, ids[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            faces.append((a[i], a[j], b[j], b[i]))
    for row, p, flip in ((ids[0], path[0], True), (ids[-1], path[-1], False)):
        mid = len(verts)
        verts.append(tuple(p))
        for i in range(seg):
            j = (i + 1) % seg
            faces.append((row[j], row[i], mid) if flip else (row[i], row[j], mid))
    return verts, faces


def block(centre, half, seed=0, chamfer=.14, jitter=.035):
    """A dressed stone: chamfered, a little out of true."""
    rnd = random.Random(seed)
    cx, cy, cz = centre
    hx, hy, hz = half
    path, secs = [], []
    edge = min(chamfer / hz, .3)
    for t, k in ((-1, 1 - chamfer / max(hx, hy)), (-1 + edge, 1.0), (1 - edge, .995), (1.0, 1 - chamfer / max(hx, hy))):
        path.append((cx, cy, cz + hz * t))
        ring = K.rect(2 * hx * k, 2 * hy * k, chamfer)
        secs.append([(x + rnd.uniform(-jitter, jitter), y + rnd.uniform(-jitter, jitter)) for x, y in ring])
    return K.loft(path, secs, up=(0, 1, 0))


def torus(centre, major, minor, turn=None, seg=12, side=5, stretch=1.0):
    verts, faces = [], []
    for i in range(seg):
        a = TAU * i / seg
        out = Vector((math.cos(a), math.sin(a), 0))
        p = Vector((out.x * major * stretch, out.y * major, 0))
        for j in range(side):
            b = TAU * j / side
            verts.append(tuple(p + out * math.cos(b) * minor + Vector((0, 0, math.sin(b) * minor))))
    for i in range(seg):
        for j in range(side):
            a, b = i * side + j, i * side + (j + 1) % side
            c, d = (i + 1) % seg * side + (j + 1) % side, (i + 1) % seg * side + j
            faces.append((a, d, c, b))
    return turned((verts, faces), at(*centre, turn))


def chain(a, b, link=.62, wire=.12, seg=7, side=3):
    """Links from a to b, every other one turned a quarter."""
    a, b = Vector(a), Vector(b)
    d = b - a
    step = link * .68
    n = max(2, int(d.length / step))
    step = d.length / n
    m = d.to_track_quat("X", "Z").to_matrix().to_4x4()
    out = []
    for i in range(n):
        p = a + d * ((i + .5) / n)
        roll = Matrix.Rotation(math.pi / 2 * (i % 2) + .2, 4, "X")
        out.append(torus(tuple(p), link * .28, wire, m @ roll, seg, side, step * 1.3 / (2 * link * .28)))
    return join(*out)


def coin(p, r, tilt=0.0, spin=0.0):
    c = lathe([(0, -.04), (r, -.04), (r, .04), (0, .05)], 7)
    return turned(c, at(*p, Matrix.Rotation(spin, 4, "Z") @ Matrix.Rotation(tilt, 4, "X")))


def candle(p, r, h, seed=0):
    """A burnt down stub in its own spilt wax."""
    rnd = random.Random(seed)
    spill = lathe([(0, 0), (r * 2.4 * rnd.uniform(.8, 1.3), .0), (r * 1.6, .07), (r * 1.05, .14), (r, h * .8), (r * .9, h), (r * .5, h * .93), (0, h * .9)], 8, rnd.uniform(0, 1), rnd.uniform(.7, 1.3))
    wick = lathe([(0, h * .88), (r * .12, h * .9), (r * .08, h + r * .5), (0, h + r * .55)], 4)
    return turned(join(spill, wick), at(*p))


def finger(root, way, curl_to, lengths, r, bend):
    """Three stone bones, each turned further towards curl_to. bend: degrees at each knuckle."""
    p, d = Vector(root), Vector(way).normalized()
    c = Vector(curl_to)
    c = (c - d * c.dot(d)).normalized()
    pts, ws = [p.copy()], [r * 1.05]
    angle = 0.0
    for k, (ln, more) in enumerate(zip(lengths, bend)):
        angle += math.radians(more)
        way_ = d * math.cos(angle) + c * math.sin(angle)
        pts.append(p + way_ * ln * .5)
        ws.append(r * (.86 - .08 * k))
        p = p + way_ * ln
        pts.append(p.copy())
        ws.append(r * (1.04 - .12 * k) if k < 2 else r * .55)
    side = d.cross(c).normalized()
    return K.taper(pts, ws, K.rect(2.0, 1.8, .55), up=tuple(side), tip=False)


def hand(wrist, along, palm, size, bend=(20, 30, 30), thumb_side=1.0, spread=.0):
    """along: wrist to knuckles. palm: the way the palm faces, fingers curl to it. thumb_side: 1 or -1."""
    w, d, n = Vector(wrist), Vector(along).normalized(), Vector(palm)
    n = (n - d * n.dot(d)).normalized()
    s = d.cross(n).normalized() * thumb_side
    z = size
    out = [K.loft([w - d * z * .1, w + d * z * .35, w + d * z * .80, w + d * z * 1.0],
                  [K.rect(.78 * z, .48 * z, .16 * z), K.rect(1.02 * z, .50 * z, .17 * z), K.rect(1.10 * z, .40 * z, .13 * z), K.rect(.98 * z, .26 * z, .09 * z)],
                  up=tuple(n))]
    for i in range(4):
        u = (i - 1.5)
        root = w + d * z * (.95 - .05 * abs(u)) + s * z * u * .27
        long = z * (1.0 - .09 * abs(u - .3))
        way = d + s * u * spread
        out.append(finger(root, way, n, (.46 * long, .36 * long, .30 * long), .135 * z, bend))
    root = w + d * z * .25 + s * z * .48 + n * z * .08
    out.append(finger(root, d * .8 + s * .55 + n * .1, n - s * .7, (.44 * z, .36 * z, .28 * z), .16 * z, (bend[0] * .5, bend[1] * .6, bend[2] * .6)))
    return join(*out)


def segments(u, v, line):
    """Distance in two dimensions from the points (u, v) to a polyline."""
    far = np.full(len(u), 9e9)
    for a, b in zip(line, line[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = np.clip(((u - a[0]) * dx + (v - a[1]) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
        far = np.minimum(far, np.hypot(u - a[0] - t * dx, v - a[1] - t * dy))
    return far


def crack_line(points, seed, amp=.16, step=.35):
    """The points joined by a zigzag."""
    rnd = random.Random(seed)
    out = [points[0]]
    for a, b in zip(points, points[1:]):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
        for i in range(1, n):
            t = i / n
            out.append((a[0] + (b[0] - a[0]) * t + rnd.uniform(-amp, amp), a[1] + (b[1] - a[1]) * t + rnd.uniform(-amp, amp)))
        out.append(b)
    return out


def ramp(v, a, b):
    return np.clip((v - a) / (b - a), 0, 1)


# ---------------------------------------------------------------- the stone

def surfaces():
    """Carved limestone: short chisel marks that turn every way, and a polished one for faces. Pits, cracks and the
    bedding of the rock are added to the height pbr.py reads its normal map from."""
    import sys

    import pbr
    for module in (pbr, sys.modules.get("__main__")):
        if not hasattr(module, "SURFACES"):
            continue
        module.SURFACES["chisel"] = dict(rough=.86, metal=0, locks=(6, .20, .060, .012, .035, .0, 1), speck=.03)
        module.SURFACES["polish"] = dict(rough=.66, metal=0, locks=None, speck=.012)
        if not getattr(module.locks, "stone", False):
            module.locks = stony(module.locks)


def stony(lay_locks):
    def locks(c, obs, names, P, N, F, K, W, rng):
        height, grad, shade, tip = lay_locks(c, obs, names, P, N, F, K, W, rng)
        weights = dict(chisel=1.0, polish=.35)
        share = np.array([weights.get(c.colour[m][0], 0.0) for m in c.colour])[K]
        on = np.nonzero(share)[0]
        h, g = relief(c, standing(P[on]))
        height[on] += h * share[on]
        grad[on] += g * share[on][:, None]
        return height, grad, shade, tip
    locks.stone = True
    return locks


HIDE = 20.8                                 # how far below the floor the standing robe waits


def standing(P):
    """Where the hidden robe and rubble will be seen: the rock's markings are read there."""
    out = P.copy()
    out[out[:, 2] < -.6, 2] += HIDE
    return out


def pits(P, cell, chance, r0, r1, seed):
    """Round holes scattered through the rock: depth 0..1, slope, and how far inside one."""
    deep, slope, inside = np.zeros(len(P)), np.zeros((len(P), 3)), np.zeros(len(P))
    base = np.floor(P / cell).astype(np.int64)

    def rand(q, k):
        h = (q[:, 0] * 73856093 ^ q[:, 1] * 19349663 ^ q[:, 2] * 83492791 ^ (seed * 131 + k) * 2654435761) & 0x7fffffff
        h = ((h ^ (h >> 13)) * 1274126177) & 0x7fffffff
        return ((h ^ (h >> 16)) & 0xffff) / 65535.0
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                q = base + np.array((dx, dy, dz))
                use = np.nonzero(rand(q, 0) < chance)[0]
                if not len(use):
                    continue
                q = q[use]
                mid = (q + np.stack([rand(q, 1), rand(q, 2), rand(q, 3)], 1)) * cell
                r = r0 + (r1 - r0) * rand(q, 4) ** 2
                d = P[use] - mid
                s = (d ** 2).sum(1) / r ** 2
                hit = s < 1
                i = use[hit]
                depth = r[hit] * .5
                deep[i] += -depth * (1 - s[hit])
                slope[i] += (2 * depth / r[hit] ** 2)[:, None] * d[hit]
                inside[i] = np.maximum(inside[i], 1 - s[hit])
    return deep, slope, inside


def noise(P, scale, seed=0, octaves=3):
    import kit
    return kit.noise(P, scale, seed, octaves)


def cracks(P):
    n = noise(P * np.array((1.0, 1.0, 1.5)), .55, 77, 4)
    return np.exp(-((n - .5) / .007) ** 2) * ramp(noise(P, .40, 78, 2), .50, .62)


def bedding(P):
    """The layers the rock was laid down in, level through the whole figure: (distance to a seam, layer number)."""
    z = P[:, 2] + .09 * P[:, 0] - .04 * P[:, 1] + (noise(P, .30, 80, 2) - .5) * .55
    t = z / 1.35 + .28 * np.sin(z * 1.1) + .15 * np.sin(z * 2.7 + 1.0)
    return (t - np.round(t)) * 1.35, np.floor(t)


def relief(c, P):
    beds = getattr(c, "beds", 1.0)

    def soft(Q):
        return (noise(Q, 1.3, 82, 2) - .5) * .085 - .030 * beds * cracks(Q)
    e = .025
    height = soft(P)
    grad = np.zeros((len(P), 3))
    for i in range(3):
        d = np.zeros(3)
        d[i] = e
        grad[:, i] = (soft(P + d) - soft(P - d)) / (2 * e)
    dist, _ = bedding(P)
    seen = ramp(noise(P, .6, 81, 2), .40, .60)
    groove = -.028 * beds * np.exp(-(dist / .055) ** 2) * seen
    height += groove
    grad += np.array((.09, -.04, 1.0)) * (-2 * dist / .055 ** 2 * groove)[:, None]
    for cell, chance, r0, r1, seed in ((.34, .30, .055, .13, 3), (.15, .22, .030, .055, 4)):
        h, g, _ = pits(P, cell, chance, r0, r1, seed)
        height += h
        grad += g
    for part_breaks in getattr(c, "breaks", ()):
        centre, normal, radius = [np.array(v, float) for v in part_breaks]
        normal /= np.linalg.norm(normal)
        near = np.nonzero((np.linalg.norm(P - centre, axis=1) < radius) & (np.abs((P - centre) @ normal) < .2))[0]
        if not len(near):
            continue
        Q = P[near]
        for i in range(3):
            d = np.zeros(3)
            d[i] = e
            grad[near, i] += .22 * (noise(Q + d, 4.0, 72, 3) - noise(Q - d, 4.0, 72, 3)) / (2 * e)
    return height, grad


def patchy(P, *_):
    """The chisel turns: one direction for each hand's breadth of stone, none of it shared by the next."""
    q = np.floor(P / .55 + .35 * np.sin(P[:, (1, 2, 0)] * 2.1)).astype(np.int64)
    h = (q[:, 0] * 73856093 ^ q[:, 1] * 19349663 ^ q[:, 2] * 83492791) & 0x7fffffff
    a = (h % 1000) / 1000 * TAU
    b = (h // 1000 % 1000) / 1000 * 2 - 1
    s = np.sqrt(1 - b * b)
    return np.stack([np.cos(a) * s, np.sin(a) * s, b], 1)


def along(path):
    """The flow of a carved piece. A mason cuts every way, so the line the piece follows does not steer it."""
    return patchy


def arrises(c, mats, angle=26):
    """Every sharp outward edge of the stone pieces, as segments: where age rubs it pale and knocks it off."""
    out = []
    for pieces in c.parts.values():
        for p in pieces:
            if p["mat"] not in mats:
                continue
            V = np.array(p["shape"][0], float)
            F = p["shape"][1]
            normals, mids, edges, volume = [], [], {}, 0.0
            for i, f in enumerate(F):
                q = V[list(f)]
                m = q.mean(0)
                n = np.cross(q - m, np.roll(q, -1, 0) - m).sum(0)
                volume += float(n @ m) / 6
                normals.append(n / max(np.linalg.norm(n), 1e-9))
                mids.append(m)
                for a, b in zip(f, list(f[1:]) + [f[0]]):
                    edges.setdefault((min(a, b), max(a, b)), []).append(i)
            sign = 1.0 if volume >= 0 else -1.0
            for (a, b), two in edges.items():
                if len(two) != 2:
                    continue
                i, j = two
                turn = math.acos(max(-1.0, min(1.0, float(normals[i] @ normals[j]))))
                if turn > math.radians(angle) and sign * float(normals[i] @ (mids[j] - mids[i])) < 0:
                    out.append((V[a], V[b]))
    return out


def near_edges(P, edges, reach):
    """How far each point is from the closest of the edges, up to reach."""
    cell = .9
    keys = np.floor(P / cell).astype(np.int64)
    code = keys[:, 0] * 1000003 + keys[:, 1] * 1009 + keys[:, 2]
    order = np.argsort(code)
    sorted_ = code[order]
    uniq, start = np.unique(sorted_, return_index=True)
    table = {int(u): (int(a), int(b)) for u, a, b in zip(uniq, start, list(start[1:]) + [len(sorted_)])}
    far = np.full(len(P), reach)
    for a, b in edges:
        lo = np.floor((np.minimum(a, b) - reach) / cell).astype(int)
        hi = np.floor((np.maximum(a, b) + reach) / cell).astype(int)
        got = [order[slice(*table[k])] for x in range(lo[0], hi[0] + 1) for y in range(lo[1], hi[1] + 1) for z in range(lo[2], hi[2] + 1)
               if (k := x * 1000003 + y * 1009 + z) in table]
        if not got:
            continue
        j = np.concatenate(got)
        d = b - a
        t = np.clip((P[j] - a) @ d / max(float(d @ d), 1e-9), 0, 1)
        dist = np.linalg.norm(P[j] - a - t[:, None] * d, axis=1)
        far[j] = np.minimum(far[j], dist)
    return far


def weather(c, lay, stone, edges, seed=0, chips=60, scale=1.0, low=9.0):
    """Mottled limestone. Large soft patches and smaller flecks, open pores, fine cracks, the seams of its beds; dark in
    the hollows, pale on the rubbed edges, a little water on the faces, dust and moss only on what faces the sky, and a
    few pieces knocked off the edges that show the fresher stone inside."""
    P, N, z = standing(c.P), c.N, c.z
    broad = c.noise(c.P, .75, 3, 3) - .5
    c.colour[stone] = (c.colour / (1 + broad * .15)[:, None])[stone]        # pbr.py adds broad patches: these are stone's
    patch = c.noise(P, .42, 90 + seed, 3)
    fleck = c.noise(P, 2.3, 91 + seed, 3)
    c.colour[stone] *= (1 + (patch - .5) * .34 + (fleck - .5) * .16)[stone][:, None]
    lay((186, 166, 130), ramp(c.noise(P, .62, 92 + seed, 3), .53, .68) * .30, stone)
    lay((120, 124, 126), ramp(c.noise(P, .80, 93 + seed, 3), .54, .68) * .30, stone)
    lay((196, 188, 170), ramp(c.noise(P, 1.7, 94 + seed, 3), .60, .70) * .35, stone)
    dist, layer = bedding(P)
    big = min(1.0, scale) ** 3                                             # the small clerks show less of the rock's beds
    c.colour[stone] *= (1 + .05 * big * np.sin(layer * 2.4))[stone][:, None]
    lay((88, 80, 66), np.exp(-(dist / .050) ** 2) * ramp(c.noise(P, .6, 81, 2), .40, .60) * .55 * big, stone)
    split = cracks(P)
    lay((52, 45, 36), split * .85 * big, stone)
    for cell, chance, r0, r1, s in ((.34, .30, .055, .13, 3), (.15, .22, .030, .055, 4)):
        _, _, hole = pits(P, cell, chance, r0, r1, s)
        lay((60, 50, 38), ramp(hole, .05, .55) * .72 * (.4 + .6 * big), stone)
    grain = c.noise(P, 11.0, 5 + seed, 2)
    lay((206, 198, 180), ramp(grain, .66, .74) * .35, stone)
    wall = ramp(-np.abs(N[:, 2]), -.75, -.45)
    run = c.noise(P * np.array((2.2, 2.2, .10)) / scale, 1.0, 8 + seed, 2)
    thin = c.noise(P * np.array((6.0, 6.0, .22)) / scale, 1.0, 18 + seed, 2)
    lay((64, 60, 54), (ramp(run, .50, .78) * .06 + ramp(thin, .60, .82) * .035) * wall, stone)
    lay((30, 27, 25), ramp(.88 - c.ao, 0, .40) * .85 + ramp(.80 - c.tight, 0, .35) * .55, stone)
    idx = np.nonzero(stone)[0]
    far = np.full(len(P), 9.0)
    far[idx] = near_edges(c.P[idx], edges, .16 * scale)
    lay((198, 188, 166), ramp(-far, -.11 * scale, -.025 * scale) * (.35 + .45 * ramp(grain, .35, .65)), stone)
    rnd = random.Random(seed + 5)
    long = [e for e in edges if np.linalg.norm(e[1] - e[0]) > .25 * scale and e[0][2] > 1.0]
    jag = c.noise(c.P, 2.2 / scale, 41 + seed, 2) - .5
    for a, b in rnd.sample(long, min(chips, len(long))):
        mid = a + (b - a) * rnd.random()
        r = rnd.uniform(.12, .30) * scale
        box = np.nonzero(stone & (np.abs(c.P - mid) < r * 1.6).all(1))[0]
        if not len(box):
            continue
        ways = np.array([[rnd.gauss(0, 1) for _ in range(3)] for _ in range(5)])
        ways /= np.linalg.norm(ways, axis=1, keepdims=True)
        d = np.abs((c.P[box] - mid) @ ways.T).max(1) * 1.15 + jag[box] * r * .5
        inside = box[d < r]
        rim = box[(d >= r) & (d < r + .07 * scale)]
        c.colour[inside] = c.colour[inside] * .25 + np.array((188, 176, 152)) / 255 * .75 * (.55 + .45 * c.ao[inside])[:, None]
        c.colour[rim] *= .86
    top = ramp(N[:, 2], .62, .90)
    lay((170, 158, 132), top * (.40 + .20 * ramp(grain, .4, .6)), stone)
    damp = c.noise(P, 1.5 / scale, 51 + seed, 3) + (grain - .5) * .35
    moss = top * ramp(damp + .10 * (1 - c.ao) - ramp(P[:, 2], low, low * 2.2) * .12, .54, .60)
    lay((80, 90, 52), moss * .92, stone)
    lay((112, 118, 72), moss * ramp(grain, .55, .66) * .8, stone)
    c.rough[stone] = (.84 + (grain - .5) * .14 + (patch - .5) * .26 + (fleck - .5) * .12 + split * .1)[stone]


# ---------------------------------------------------------------- heads

def revolve_y(profile, seg, shape):
    """A closed solid turned about the line that runs front to back. profile: (y, radius), a radius of 0 at both ends.
    shape(theta, y, radius) -> (x, y, z), theta 0 to the creature's left and a quarter turn straight up."""
    verts, rings = [], []
    for y, r in profile:
        if r < 1e-6:
            rings.append([len(verts)])
            verts.append(shape(math.pi / 2, y, 0.0))
            continue
        rings.append(list(range(len(verts), len(verts) + seg)))
        verts += [shape(TAU * i / seg + math.pi / seg, y, r) for i in range(seg)]
    faces = []
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            if len(a) == 1:
                faces.append((a[0], b[j], b[i]))
            elif len(b) == 1:
                faces.append((a[i], a[j], b[0]))
            else:
                faces.append((a[i], a[j], b[j], b[i]))
    return verts, faces


def cowl(centre, size, cols=36, seed=0.0):
    """A hood as a carved veil: over the head from shoulder to shoulder, deep behind, open below so the chin is clear."""
    from shapes import sheet
    cx, cy, cz = centre
    grid = []
    vs = (0.0, .08, .20, .36, .54, .72, .88, 1.0)
    for v in vs:
        row = []
        for k in range(cols):
            a = math.radians(-48 + 276 * k / (cols - 1))
            c, s = math.cos(a), math.sin(a)
            r = float(np.interp(v, (0, .2, .5, .75, .9, 1), (1.06, 1.20, 1.22, .98, .62, .30)))
            r += .10 * (abs(math.sin(a * 5.0 + v * 2.2 * (1 if c > 0 else -1) + seed)) ** .5 - .6) * min(1, v * 4 + .25)
            up, down = max(0.0, s), max(0.0, -s)
            x = c * r * .96 * (1 + down * .35)
            z = s * r * 1.14 + .34 * up ** 8 * (1 - v * .7) - down * .80
            y = -.66 + v * 2.05 - .34 * up ** 2 * (1 - v) ** 3 + .30 * (1 - abs(s)) * (1 - v) + down * .25
            row.append((cx + x * size, cy + y * size, cz + z * size))
        grid.append(row)
    verts, faces = sheet(grid, .17 * size)
    verts, faces = list(verts), list(faces)
    m = len(grid) * cols                                       # the back of the head is closed
    ends = [list(range(m - cols, m)), list(range(2 * m - cols, 2 * m))]
    last = set(ends[0] + ends[1])
    faces = [f for f in faces if not set(f) <= last]
    for row in ends:
        mid = len(verts)
        verts.append(tuple(np.array([verts[i] for i in row]).mean(0) + np.array((0, .12 * size, 0))))
        faces += [(a, b_, mid) for a, b_ in zip(row, row[1:] + row[:1])]
    faces.append((ends[0][0], ends[0][-1], ends[1][-1], ends[1][0]))
    return verts, faces


class Face:
    """A calm mask: long nose, a brow, closed eyes, a still mouth, one deep crack. x and z run -1..1 over the face."""

    def __init__(self, centre, half, crack=None):
        self.centre, self.half, self.crack = centre, half, crack

    def out(self, x, z):
        """How far forward of the plain egg the carving stands, in half depths."""
        g = math.exp
        out = .19 * g(-((z - .30 + .10 * x * x) / .11) ** 2 - (x / .70) ** 6)                      # the brow
        nose = min(1.0, max(0.0, (.36 - z) / .55)) * min(1.0, max(0.0, (z + .30) / .09))
        out += .31 * g(-(x / (.085 + .05 * max(0, -z))) ** 2) * nose
        for sx in (1, -1):
            out -= .15 * g(-((x - sx * .40) / .23) ** 2 - ((z - .13) / .12) ** 2)                  # the sockets
            out += .09 * g(-((x - sx * .40) / .17) ** 2 - ((z - .09) / .065) ** 2)                 # the closed lids
            out += .04 * g(-((x - sx * .50) / .20) ** 2 - ((z + .12) / .16) ** 2)                  # the cheek
        out += .055 * g(-((z + .47) / .04) ** 2 - (x / .26) ** 4) + .045 * g(-((z + .57) / .04) ** 2 - (x / .20) ** 4)
        out -= .05 * g(-((z + .52) / .018) ** 2 - (x / .28) ** 6)                                    # the lips, shut
        out += .07 * g(-((z + .80) / .11) ** 2 - (x / .24) ** 2)                                   # the chin
        if self.crack:
            d = float(segments(np.array([x]), np.array([z]), self.crack)[0])
            out -= .11 * g(-(d / .06) ** 2)
        return out

    def point(self, x, y, z):
        cx, cy, cz = self.centre
        hx, hy, hz = self.half
        narrow = 1 - .30 * max(0.0, -z) ** 2
        forward = self.out(x, z) if y < 0 else 0.0
        return (cx + x * narrow * hx, cy + (y - forward) * hy, cz + z * hz)

    def mesh(self, cols=23, rows=29):
        """A grid of the front of the egg, closest together down the middle where the features are, closed behind."""
        verts = []
        for r in range(rows):
            phi = math.radians(-88 + 176 * r / (rows - 1))
            for k in range(cols):
                t = 2 * k / (cols - 1) - 1
                lam = math.radians(98) * (t * .5 + t ** 3 * .5)
                x, z, y = math.cos(phi) * math.sin(lam), math.sin(phi), -math.cos(phi) * math.cos(lam)
                verts.append(self.point(x, y if y < 0 else y, z))
        faces = []
        for r in range(rows - 1):
            for k in range(cols - 1):
                a = r * cols + k
                faces.append((a, a + 1, a + cols + 1, a + cols))
        rim = list(range(cols)) + [r * cols + cols - 1 for r in range(1, rows)] + \
              [(rows - 1) * cols + k for k in range(cols - 2, -1, -1)] + [r * cols for r in range(rows - 2, 0, -1)]
        back = len(verts)
        cx, cy, cz = self.centre
        verts.append((cx, cy + self.half[1] * .55, cz))
        faces += [(b_, a, back) for a, b_ in zip(rim, rim[1:] + rim[:1])]
        return verts, faces

    def band(self, low, high, lift=.10, cols=23, seed=3):
        """A strip that follows the face from temple to temple: the gold leaf over its eyes."""
        from shapes import sheet
        rnd = random.Random(seed)
        jag = [(rnd.uniform(-.025, .025), rnd.uniform(-.025, .025)) for _ in range(cols)]
        grid = []
        for r in range(4):
            row = []
            for k in range(cols):
                x = -.94 + 1.88 * k / (cols - 1)
                z = low + (high - low) * r / 3 + (jag[k][0] if r == 0 else jag[k][1] if r == 3 else 0)
                y = -math.sqrt(max(1 - x * x - z * z, .02))
                p = self.point(x, y, z)
                row.append((p[0], p[1] - lift, p[2]))
            grid.append(row)
        return sheet(grid, lift * 1.3)


def hanging(u0, u1, top, y0, hem, folds, depth=.55, rows=8, seed=1, thick=.34):
    """A carved panel of robe that falls in a few long deep folds from y0, top to a ragged hem."""
    rnd = random.Random(seed)
    cols = folds * 6 + 1
    ends = [hem + rnd.uniform(-.14, .14) for _ in range(folds + 1)]
    deep = [rnd.uniform(.75, 1.2) for _ in range(folds + 1)]
    front = []
    for r in range(rows):
        v = (0, .07, .17, .32, .50, .68, .85, 1.0)[r] if rows == 8 else r / (rows - 1)
        for k in range(cols):
            t = k / (cols - 1)
            u = u0 + (u1 - u0) * t
            mid = (u0 + u1) / 2
            u = mid + (u - mid) * (.90 + .16 * v)
            n = min(folds, k // 6)
            z = top[2] + (ends[n] - top[2]) * v
            ridge = abs(math.sin(k * math.pi / 6)) ** .6 - .62
            y = y0 - min(1.0, v * 5) * .55 - ridge * depth * deep[n] * min(1.0, .2 + v * 1.6) + .45 * (2 * t - 1) ** 2 * min(1, v * 4)
            front.append((u, y if r else y0, z))
    m = len(front)
    verts = front + [(x, y + thick, z) for x, y, z in front]
    faces = []
    for r in range(rows - 1):
        for k in range(cols - 1):
            a, b_, d, e = r * cols + k, r * cols + k + 1, (r + 1) * cols + k + 1, (r + 1) * cols + k
            faces += [(a, e, d, b_), (m + a, m + b_, m + d, m + e)]
    rim = list(range(cols)) + [r * cols + cols - 1 for r in range(1, rows)] + \
          [(rows - 1) * cols + k for k in range(cols - 2, -1, -1)] + [r * cols for r in range(rows - 2, 0, -1)]
    faces += [(a, b_, m + b_, m + a) for a, b_ in zip(rim, rim[1:] + rim[:1])]
    return verts, faces


def bite(c, part, centre, normal, radius, seed=0, keep=None):
    """A lump broken off: what of the part stands outside the plane is pressed back to a rough flat break. The corners
    that give the part its size stay where they were, so the broken mesh hangs on the same joints."""
    n = np.array(normal, float)
    n /= np.linalg.norm(n)
    c0 = np.array(centre, float)
    every = np.concatenate([np.array(p["shape"][0], float) for p in c.parts[part]])
    lo, hi = every.min(0), every.max(0)
    rnd = random.Random(seed)
    for p in c.parts[part]:
        V = np.array(p["shape"][0], float)
        d = (V - c0) @ n
        hit = (d > 0) & (np.linalg.norm(V - c0, axis=1) < radius) & (np.minimum(V - lo, hi - V).min(1) > 4e-3)
        for i in np.nonzero(hit)[0]:
            V[i] -= n * (d[i] * .93 + rnd.uniform(-.07, .07))
        p["shape"] = ([tuple(v) for v in V], p["shape"][1])
