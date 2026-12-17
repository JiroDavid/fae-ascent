MATS["Foam"] = (None, 0, (232, 248, 248), 0.6)
MATS["LipWater"] = (None, 0, (78, 188, 196), 0.15)

def _slab(p, mat, x, y, z, sx, sy, sz, r, rz=0.0):
    p.box(mat, (sx, sy, sz), (x, y, z), rz=rz, bevel=min(sx, sy, sz) * 0.2, jitter=min(sx, sy, sz) * 0.08, rng=r)

def foam_ring(name, seed, radius=3.0, count=18):
    p = Piece(name)
    r = random.Random(seed)
    for ring, (scale, keep, h) in enumerate(((1.0, 0.75, 0.13), (1.5, 0.25, 0.07))):
        n = int(count * scale)
        for i in range(n):
            if r.random() > keep:
                continue
            a = i / n * math.tau + r.uniform(-0.1, 0.1)
            d = radius * scale * r.uniform(0.9, 1.1)
            _slab(p, "Foam", math.cos(a) * d, math.sin(a) * d, 0.04 + h / 2 - ring * 0.01,
                  r.uniform(0.18, 0.4), r.uniform(0.6, 1.3), h, r, a)
    return p

def foam_base(name, seed, width=8.0):
    p = Piece(name)
    r = random.Random(seed)
    for i in range(46):
        t = r.uniform(-1, 1)
        x = t * width * 0.65
        y = -r.random() ** 1.6 * 4.5 * (1 - 0.4 * abs(t)) + 0.8
        s = r.uniform(0.5, 1.4) * (1 + y * 0.12)
        h = max(0.12, s * r.uniform(0.25, 0.7) * max(0.15, 1 + y / 3))
        _slab(p, "Foam", x, y, h / 2 - 0.05 + i * 0.0015, s, s * r.uniform(0.6, 1.0), h, r, r.uniform(-0.5, 0.5))
    for i in range(22):
        a = math.pi + i / 21 * math.pi
        d = r.uniform(0.9, 1.1)
        _slab(p, "Foam", math.cos(a) * width * 0.85 * d, math.sin(a) * 6.5 * d, 0.08,
              r.uniform(0.9, 2.0), 0.3, 0.1, r, a + math.pi / 2)
    return p

def fall_lip(name, seed, width=8.0):
    p = Piece(name)
    r = random.Random(seed)
    x = -width / 2 - 1
    while x < width / 2 + 0.9:
        w = min(r.uniform(1.6, 2.8), width / 2 + 1 - x)
        front = r.uniform(-0.6, 0.3)
        _slab(p, "Stone", x + w / 2, (front + 8) / 2, -1.55, w, 8 - front, 2.2, r)
        _slab(p, "StoneDark", x + w / 2, 4.6 + r.uniform(-0.4, 0.4), -3.9, w * 1.1, 6.5, 2.6, r)
        x += w
    p.box("LipWater", (width * 0.92, 7.2, 0.22), (0, 3.9, -0.36))
    for i in range(int(width / 0.9)):
        _slab(p, "Foam", -width * 0.45 + i * 0.9 + r.uniform(-0.2, 0.2), r.uniform(0.1, 0.7), -0.12,
              r.uniform(0.6, 1.0), r.uniform(0.6, 1.3), r.uniform(0.3, 0.6), r, r.uniform(-0.4, 0.4))
    for side in (-1, 1):
        ex = side * (width / 2 + 1.2)
        for k in range(4):
            s = r.uniform(1.8, 3.0)
            y, z = k * 2.1 + r.uniform(-0.4, 0.4), r.uniform(-1.0, 0.4) + k * 0.35
            _slab(p, "StoneDark", ex + side * r.uniform(0, 0.8), y, z, s, s * 1.1, s, r, r.uniform(-0.3, 0.3))
            _slab(p, "Moss", ex + side * r.uniform(0, 0.8), y, z + s / 2 + 0.12, s * 0.9, s * 0.9, 0.45, r, r.uniform(-0.3, 0.3))
    return p

def fall_ledge(name, seed, width=8.0):
    p = Piece(name)
    r = random.Random(seed)
    x = -width * 0.7
    while x < width * 0.7 - 0.1:
        w = min(r.uniform(1.8, 3.2), width * 0.7 - x)
        top = r.uniform(-0.9, -0.2)
        front = r.uniform(-1.6, 0.4)
        _slab(p, "Stone", x + w / 2, (front + 7) / 2, top - 1.0, w, 7 - front, 2.0, r)
        _slab(p, "StoneDark", x + w / 2, 4.5, top - 3.0, w * 1.15, 6.0, 2.4, r)
        _slab(p, "Foam", x + w / 2, front + 0.5, top + 0.12, w * r.uniform(0.6, 0.95), r.uniform(0.8, 1.6), 0.4, r)
        x += w
    for side in (-1, 1):
        _slab(p, "Moss", side * width * 0.72, 2.0, -0.4, 2.2, 3.5, 1.2, r)
        for k in range(3):
            _slab(p, "Rock", side * width * (0.6 - k * 0.14), 3.0 + k * 0.9, -1.8 - k * 2.3,
                  3.2 - k * 0.5, 4.5 - k * 0.7, 3.2, r, r.uniform(-0.4, 0.4))
    for k in range(3):
        _slab(p, "Rock", r.uniform(-1, 1), 4.2 + k * 0.6, -5.0 - k * 2.6, width * (0.7 - k * 0.15), 4.0 - k * 0.6, 3.0, r)
    return p

def shoal(name, seed, spread=5.0):
    p = Piece(name)
    r = random.Random(seed)
    for i in range(14):
        a, d = r.uniform(0, math.tau), r.random() ** 0.6 * spread
        s = r.uniform(0.8, 2.6) * (1.15 - 0.4 * d / spread)
        h = s * r.uniform(0.6, 1.0)
        top = -0.35 - d / spread * r.uniform(0.6, 2.6)
        x, y, rz = math.cos(a) * d, math.sin(a) * d, r.uniform(0, math.tau)
        _slab(p, "Stone" if i % 3 else "StoneDark", x, y, top - h / 2, s, s * r.uniform(0.8, 1.3), h, r, rz)
        if i % 4 == 0:
            _slab(p, "Moss", x, y, top + 0.06, s * 0.75, s * 0.75, 0.2, r, rz)
    return p

def surf_rocks(name, seed):
    p = Piece(name)
    r = random.Random(seed)
    for x, y, s, z in ((0, 0, 2.4, 0.1), (1.7, 0.8, 1.4, -0.15), (-1.3, -1.1, 1.1, -0.1), (-0.9, 1.6, 0.8, -0.05)):
        rz = r.uniform(0, math.tau)
        _slab(p, "StoneDark", x, y, z - 0.4, s, s * 1.1, s * 0.9 + 0.8, r, rz)
        _slab(p, "Moss", x, y, z + s * 0.45 + 0.06, s * 0.7, s * 0.75, 0.22, r, rz)
    return p

def weeds(name, seed, count=22):
    p = Piece(name)
    r = random.Random(seed)
    for i in range(count):
        x, y = r.uniform(-3, 3), r.uniform(-3, 3)
        top = r.uniform(-1.8, -0.4)
        lean = Vector((r.uniform(-0.8, 0.8), r.uniform(-0.8, 0.8), 0))
        base = Vector((x, y, -7))
        tip = Vector((x, y, top)) + lean
        mid = base.lerp(tip, 0.55) - lean * 0.4
        p.tube("Moss", [base, mid, tip], [0.16, 0.22, 0.03], 4)
    return p

EXTRA_PIECES = [
    foam_ring("FoamRingS", 1, 1.0, 10), foam_ring("FoamRingL", 2, 3.0, 20),
    foam_base("FoamBase", 3), fall_lip("FallLip", 4), fall_ledge("FallLedge", 5),
    shoal("ShoalA", 6), shoal("ShoalB", 7, 4.0), surf_rocks("SurfRocks", 8),
    weeds("WeedsA", 9), weeds("WeedsB", 10, 14),
]

EXTRA_PLACED = []

def _place(name, x, y, z=0.0, rz=0.0, s=(1, 1, 1)):
    EXTRA_PLACED.append((name, (x, y, z), rz, s))

_WFALLS = globals().get("FALLS") or [((-18, 90, 49), 8), ((35, 92, 38), 10), ((52, 92, 39), 5), ((9, 143, 32), 11), ((-27, 58, 28), 5), ((66, 62, 26), 5)]

for (_x, _y, _z), _w in _WFALLS:
    _s = (_w / 8, 1, 1)
    _place("FallLip", _x, _y, _z, 0.0, _s)
    _place("FoamBase", _x, _y - 3.5, 0.0, 0.0, _s)
    # ledge height and offset must match TIER in VibeWater.luau
    if _z >= 30:
        _place("FallLedge", _x, _y - 3.0, _z * 0.45, 0.0, _s)

for _i, (_x, _y) in enumerate(((-9, -24), (-7, 4), (20, -28), (27, -20), (-19, 42), (24, 60), (-13, 68), (30, 22), (-6, -40), (15, 2), (24, 12), (-12, 20))):
    _place("ShoalA" if _i % 2 else "ShoalB", _x, _y, 0.0, _i * 1.7, (1, 1, 1))
    _place("WeedsA" if _i % 3 else "WeedsB", _x + (3.5 if _x < 0 else -3.5), _y + 3, 0.0, _i * 2.3, (0.9, 0.9, 1))

for _i, (_x, _y, _sc) in enumerate(((-6, 6, 0.8), (18, -26, 1.0), (-11, 46, 1.2), (21, 66, 1.0), (13, -6, 0.6), (2, 82, 1.3))):
    _place("SurfRocks", _x, _y, 0.0, _i * 1.3, (_sc, _sc, _sc))
    _place("FoamRingL", _x, _y, 0.0, _i * 0.7, (_sc * 0.85, _sc * 0.85, 1))

for _x, _y in ((-9.6, -12), (-9.6, -4), (24.8, 26), (24.8, 42), (-18.4, -16), (4, -14)):
    _place("FoamRingS", _x, _y, 0.0, _x + _y, (0.9, 0.9, 1))
