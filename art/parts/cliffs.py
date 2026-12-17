# the rock texture is warm brown, so tints lean blue to read as cool grey stone
MATS.update({
    "Rock": ("rock", 14, (158, 192, 242), 0.95),
    "RockLight": ("rock", 11, (205, 244, 255), 0.95),
    "RockDark": ("rock", 14, (112, 138, 190), 0.95),
    "Moss": ("rock", 9, (150, 236, 84), 1.0),
    "RockFar": (None, 0, (70, 86, 122), 1.0),
    "RockFarLight": (None, 0, (100, 114, 146), 1.0),
    "PineFar": (None, 0, (48, 80, 82), 1.0),
    "Snow": (None, 0, (246, 248, 255), 0.8),
})

def _column(p, r, mat, cx, cy, radius, z0, z1, strata):
    sides = r.randint(6, 7)
    turn = r.uniform(0, math.tau)
    shape = [(turn + (k + r.uniform(-0.28, 0.28)) / sides * math.tau, r.uniform(0.78, 1.22)) for k in range(sides)]
    lean = Vector((cx, cy, 0)) * r.uniform(-0.04, 0.09)
    levels = [(z0, 0.62)]
    for z, bulge in strata:
        if z0 + 0.7 < z < z1 - 0.7:
            w = bulge * r.uniform(0.92, 1.08)
            levels += [(z - 0.22, levels[-1][1] * 0.94), (z + 0.08, w)]
    levels += [(z1 - 0.4, levels[-1][1] * 0.96), (z1, levels[-1][1] * 0.78)]
    tx, ty = r.uniform(-0.18, 0.18), r.uniform(-0.18, 0.18)
    verts = []
    for i, (z, f) in enumerate(levels):
        t = (z - z0) / (z1 - z0)
        for a, k in shape:
            rr = radius * f * k * r.uniform(0.87, 1.13)
            dx, dy = math.cos(a) * rr, math.sin(a) * rr
            tilt = (dx * tx + dy * ty) if i >= len(levels) - 2 else r.uniform(-0.25, 0.25)
            verts.append(Vector((cx + dx, cy + dy, z + tilt)) + lean * t)
    faces = [list(range(sides - 1, -1, -1))]
    for i in range(len(levels) - 1):
        for k in range(sides):
            n = (k + 1) % sides
            faces.append([i * sides + k, i * sides + n, (i + 1) * sides + n, (i + 1) * sides + k])
    faces.append([(len(levels) - 1) * sides + k for k in range(sides)])
    p.add(mat, verts, faces)
    return verts[-sides:]

def _moss(p, r, top):
    c = sum(top, Vector()) / len(top)
    ring = []
    for i, v in enumerate(top):
        ring += [v, (v + top[(i + 1) % len(top)]) / 2]
    m = len(ring)
    skirt, lip = [], []
    for i, v in enumerate(ring):
        out = Vector((v.x - c.x, v.y - c.y, 0))
        drop = r.uniform(0.7, 2.0) if i % 2 and r.random() < 0.5 else r.uniform(0.05, 0.3)
        skirt.append(Vector((c.x, c.y, v.z - drop)) + out * r.uniform(1.06, 1.16))
        lip.append(Vector((c.x, c.y, v.z + r.uniform(0.05, 0.2))) + out * r.uniform(0.9, 1.06))
    verts = skirt + lip + [c + Vector((r.uniform(-0.3, 0.3), r.uniform(-0.3, 0.3), r.uniform(0.3, 0.7))), c - Vector((0, 0, 0.3))]
    faces = []
    for k in range(m):
        n = (k + 1) % m
        faces += [[k, n, m + n, m + k], [m + k, m + n, 2 * m], [n, k, 2 * m + 1]]
    p.add("Moss", verts, faces)

def rock(name, seed, flat=1.0):
    p = Piece(name)
    r = random.Random(seed * 101 + 7)
    strata = [(z * flat, b) for z, b in ((-3.4, 1.08), (-1.3, 0.86), (0.5, 1.12), (2.4, 0.9), (3.6, 1.04))]
    cols = [(r.uniform(-0.6, 0.6), r.uniform(-0.2, 0.9), 2.9, -5.6, 4.6, "Rock")]
    for i in range(5):
        a = i / 5 * math.tau + r.uniform(-0.3, 0.3)
        d = r.uniform(2.5, 3.2)
        cols.append((math.cos(a) * d, math.sin(a) * d, r.uniform(1.6, 2.1), r.uniform(-5.4, -3.8), r.choice([-0.6, 0.8, 2.2, 3.4]) + r.uniform(-0.4, 0.4),
                     ("RockLight", "Rock", "RockDark", "Rock", "RockLight")[i]))
    for i in range(6):
        a = i / 6 * math.tau + r.uniform(-0.3, 0.3)
        d = r.uniform(3.7, 4.4)
        z = r.uniform(-4.2, 0.2)
        cols.append((math.cos(a) * d, math.sin(a) * d, r.uniform(0.8, 1.25), z - r.uniform(1.4, 3.0), z + r.uniform(0.4, 2.0),
                     r.choice(["Rock", "RockDark", "RockLight"])))
    for i, (x, y, rad, z0, z1, mat) in enumerate(cols):
        top = _column(p, r, mat, x, y, rad, z0 * flat, z1 * flat, strata)
        if i < 6 and (i == 0 or r.random() < 0.85) or i >= 6 and r.random() < 0.35:
            _moss(p, r, top)
        if 0 < i < 6:
            a = math.atan2(y, x) + r.uniform(-0.5, 0.5)
            pos = Vector((x + math.cos(a) * rad * 1.05, y + math.sin(a) * rad * 1.05, z1 * flat))
            for j in range(2):
                s = r.uniform(1.1, 1.9)
                p.card("LeavesFine", pos + Vector((r.uniform(-0.7, 0.7), r.uniform(-0.7, 0.7), 0.3)), s, s, r.uniform(0, math.tau), r.uniform(-1.1, -0.2))
    for i in range(2):
        a = r.uniform(0, math.tau)
        h = r.uniform(3.0, 4.6)
        p.card("Vine", (math.cos(a) * 4.5, math.sin(a) * 4.5, 1.2 - h / 2), h * 0.55, h, a + math.pi / 2, 0.08)
    return p

class _Terrain(Piece):
    # the kit recalculates normals, which turns open terrain patches inside out and Roblox culls backfaces
    def objects(self, coll):
        out = super().objects(coll)
        for _, ob, _, _ in out:
            me = ob.data
            for poly in me.polygons:
                if poly.normal.z < 0:
                    poly.flip()
            me.update()
        return out

def mountain(name, seed):
    p = _Terrain(name)
    r = random.Random(seed * 977 + 3)
    n = 104
    peaks = [(r.uniform(-0.08, 0.08), r.uniform(-0.08, 0.08), 1.0, 0.98)]
    a0 = r.uniform(0, math.tau)
    for i in range(6):
        a = a0 + i / 6 * math.tau + r.uniform(-0.35, 0.35)
        d = r.uniform(0.3, 0.6)
        peaks.append((math.cos(a) * d, math.sin(a) * d, r.uniform(0.5, 0.82), r.uniform(0.38, 0.55)))

    def ridged(x, y, freq, z):
        return 1 - abs(noise.noise(Vector((x * freq, y * freq, z))))

    def height(x, y):
        wx = x + 0.07 * noise.noise(Vector((x * 4, y * 4, seed + 11.3)))
        wy = y + 0.07 * noise.noise(Vector((x * 4, y * 4, seed + 27.9)))
        best = 0.0
        for i, (px, py, h, rad) in enumerate(peaks):
            dx, dy = wx - px, wy - py
            d = math.hypot(dx, dy) / rad
            if d >= 1:
                continue
            a = math.atan2(dy, dx)
            arms = 4 + (i + seed) % 3
            spur = abs(math.sin(a * arms / 2 + i * 1.7 + 2.2 * noise.noise(Vector((d * 2.5, i * 3.1, seed + 0.5))))) ** 0.7
            reach = 0.42 + 0.58 * spur
            k = max(0.0, 1 - d / (reach * 1.25))
            best = max(best, h * (0.55 * k ** 1.9 + 0.45 * k))
        fade = min(1.0, max(0.0, (1 - max(abs(x), abs(y))) * 4))
        rough = ridged(x, y, 4.5, seed + 2.2) ** 3 * 0.14 + ridged(x, y, 9, seed + 7.7) ** 3 * 0.05 + 0.014 * noise.noise(Vector((x * 24, y * 24, seed)))
        foot = 0.09 * ridged(x, y, 3.3, seed + 4.4) ** 2
        return (best * (0.84 + rough * 0.8) + (rough - 0.11) * min(1, best * 3) * 0.45 + foot) * fade

    pts, raw = [], []
    for i in range(n + 1):
        for k in range(n + 1):
            x, y = i / n * 2 - 1, k / n * 2 - 1
            if 0 < i < n and 0 < k < n:
                x += r.uniform(-0.4, 0.4) / n
                y += r.uniform(-0.4, 0.4) / n
            pts.append((x * 120, y * 120))
            raw.append(height(x, y))
    scale = 150 / max(raw)
    verts = [Vector((x, y, h * scale - 4)) for (x, y), h in zip(pts, raw)]

    groups = {"RockFar": [], "RockFarLight": [], "Snow": []}
    trees = []
    for i in range(n):
        for k in range(n):
            a = i * (n + 1) + k
            q = [a, a + n + 1, a + n + 2, a + 1]
            if abs(verts[q[0]].z - verts[q[2]].z) < abs(verts[q[1]].z - verts[q[3]].z):
                tris = ([q[0], q[1], q[2]], [q[0], q[2], q[3]])
            else:
                tris = ([q[0], q[1], q[3]], [q[1], q[2], q[3]])
            for tri in tris:
                u, v, w = (verts[j] for j in tri)
                c = (u + v + w) / 3
                nz = (v - u).cross(w - u).normalized().z
                wob = noise.noise(Vector((c.x / 19, c.y / 19, seed + 5.0)))
                streak = noise.noise(Vector((c.x / 6, c.y / 6, c.z / 40 + seed)))
                snowline = 66 + 16 * wob + 12 * streak
                if c.z > snowline and nz > 0.36 + 0.14 * streak - max(0, c.z - 105) * 0.007:
                    groups["Snow"].append(tri)
                else:
                    band = noise.noise(Vector((c.x / 45, c.y / 45, c.z / 7 + seed)))
                    groups["RockFarLight" if band + 0.6 * streak > 0.12 else "RockFar"].append(tri)
                if 3 < c.z < 52 + 14 * wob and nz > 0.45 and noise.noise(Vector((c.x / 24, c.y / 24, seed + 8.0))) > -0.05:
                    trees.append(c)
    for mat, fs in groups.items():
        used = sorted({j for f in fs for j in f})
        idx = {j: m for m, j in enumerate(used)}
        if fs:
            p.add(mat, [verts[j] for j in used], [[idx[j] for j in f] for f in fs])

    for c in r.sample(trees, min(1500, len(trees))):
        h, w, t = r.uniform(4.5, 8.5), r.uniform(1.4, 2.4), r.uniform(0, math.tau)
        base = [c + Vector((math.cos(t + j * math.tau / 5) * w, math.sin(t + j * math.tau / 5) * w, -0.6)) for j in range(5)]
        p.add("PineFar", base + [c + Vector((0, 0, h))], [[j, (j + 1) % 5, 5] for j in range(5)])
    return p
