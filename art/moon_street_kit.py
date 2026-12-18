"""Moonmere street kit: stair flights, rails, canal bridge, street lamps, paper lanterns, shopfront eaves,
crystals, a well, a shrine, a street gate, a weeping willow and a bench. Built on the vibe kit's Piece class.
Units are kit units (Roblox studs = units * 1.6 * size); front is -Y, up is +Z.
"""
import math, random
from mathutils import Vector

MATS.update({
    "Iron": (None, 0, (46, 44, 56), 0.45),
    "Paper": (None, 0, (255, 206, 150), 0.6),
    "Cloth": (None, 0, (54, 56, 112), 0.9),
    "Crystal": (None, 0, (178, 150, 255), 0.2),
    "Lacquer": (None, 0, (92, 54, 92), 0.5),
})

# Collider tuple: (cx, cy, cz, sx, sy, sz, rz, ry), piece-local Blender units, rotation = Rz @ Ry.
MOON_COLLIDERS = {}

STEP_RISE, STEP_RUN, STEPS = 0.625, 1.25, 6
FLIGHT_W = 8.0


def solid(name, size, pos, rz=0.0, ry=0.0):
    MOON_COLLIDERS.setdefault(name, []).append(tuple(round(float(v), 4) for v in (*pos, *size, rz, ry)))


def paper_lantern(p, x, y, z, s=1.0, light=True):
    prof = [0.18, 0.42, 0.55, 0.58, 0.55, 0.42, 0.18]
    pts = [(x, y, z - 0.6 * s + i * 0.2 * s) for i in range(len(prof))]
    p.tube("Paper", pts, [r * s for r in prof], 12)
    for k in range(4):
        a = k / 4 * math.tau
        for i in range(len(prof) - 1):
            a0 = Vector((x + math.cos(a) * prof[i] * s * 1.03, y + math.sin(a) * prof[i] * s * 1.03, pts[i][2]))
            a1 = Vector((x + math.cos(a) * prof[i + 1] * s * 1.03, y + math.sin(a) * prof[i + 1] * s * 1.03, pts[i + 1][2]))
            p.beam("Timber", a0, a1, 0.05 * s)
    p.tube("Timber", [(x, y, z - 0.72 * s), (x, y, z - 0.6 * s)], [0.26 * s, 0.26 * s], 10)
    p.tube("Timber", [(x, y, z + 0.6 * s), (x, y, z + 0.74 * s)], [0.24 * s, 0.24 * s], 10)
    p.box("Cloth", (0.12 * s, 0.12 * s, 0.5 * s), (x, y, z - 1.0 * s))
    if light:
        p.lights.append((x, y, z))


def flight(name, seed):
    """Six steps climbing toward +Y from a foot at the origin; a solid block under the treads."""
    p = Piece(name)
    r = random.Random(seed)
    for i in range(STEPS):
        top = (i + 1) * STEP_RISE
        y0 = i * STEP_RUN
        x = -FLIGHT_W / 2
        while x < FLIGHT_W / 2 - 0.05:
            w = min(r.uniform(1.4, 2.8), FLIGHT_W / 2 - x)
            if FLIGHT_W / 2 - x - w < 0.7:
                w = FLIGHT_W / 2 - x
            p.box("Cobble", (w - 0.07, STEP_RUN + 0.12, 0.32), (x + w / 2, y0 + STEP_RUN / 2 - 0.06, top - 0.16 + r.uniform(-0.03, 0.02)),
                  rz=r.uniform(-0.01, 0.01), bevel=0.09)
            x += w
        p.box("StoneDark", (FLIGHT_W - 0.08, STEP_RUN, top - 0.3 + 0.9), (0, y0 + STEP_RUN / 2, (top - 0.3 - 0.9) / 2))
    for s in (-1, 1):
        for i in range(STEPS):
            top = (i + 1) * STEP_RISE
            p.box("Stone", (0.5, STEP_RUN + 0.02, 0.36), (s * (FLIGHT_W / 2 + 0.2), i * STEP_RUN + STEP_RUN / 2, top - 0.12), bevel=0.08)
    return p


def rail_stair(name):
    p = Piece(name)
    run = STEPS * STEP_RUN
    posts = [0.35, run / 2, run - 0.35]
    tops = []
    for y in posts:
        step = min(STEPS - 1, int(y / STEP_RUN))
        z0 = (step + 1) * STEP_RISE
        p.box("Timber", (0.34, 0.34, 2.35), (0, y, z0 + 1.15), bevel=0.06)
        p.box("Timber", (0.46, 0.46, 0.14), (0, y, z0 + 2.38), bevel=0.04)
        tops.append(Vector((0, y, z0 + 2.2)))
    p.beam("Timber", tops[0], tops[-1], 0.3, 0.24)
    p.beam("Timber", tops[0] - Vector((0, 0, 1.0)), tops[-1] - Vector((0, 0, 1.0)), 0.18, 0.18)
    return p


def rail(name):
    p = Piece(name)
    for x in (-1.9, 1.9):
        p.box("Timber", (0.34, 0.34, 2.4), (x, 0, 1.2), bevel=0.06)
        p.box("Timber", (0.46, 0.46, 0.14), (x, 0, 2.45), bevel=0.04)
    p.box("Timber", (4.1, 0.3, 0.24), (0, 0, 2.25), bevel=0.05)
    p.box("Timber", (3.8, 0.18, 0.18), (0, 0, 1.2))
    solid(name, (4.0, 0.4, 2.5), (0, 0, 1.25))
    return p


def canal_bridge(name, seed):
    """Spans X over a channel 6 units wide; street level is z = 0 at both ends, the deck humps to 0.7."""
    p = Piece(name)
    r = random.Random(seed)
    half, width, crown = 6.0, 6.4, 0.7

    def deck(x):
        t = min(1.0, abs(x) / half)
        return crown * (1 - t * t)

    x = -half
    while x < half - 0.05:
        w = min(r.uniform(0.8, 1.3), half - x)
        xm = x + w / 2
        slope = -2 * crown * xm / (half * half)
        p.box("Cobble", (w - 0.06, width - 0.2, 0.3), (xm, 0, deck(xm) - 0.15), ry=-math.atan(slope), bevel=0.07)
        x += w
    n = 13
    for i in range(n):
        a = (i + 0.5) / n * math.pi
        cx, cz = -math.cos(a) * 3.0, -2.6 + math.sin(a) * 2.1
        for y in (-width / 2 - 0.05, width / 2 + 0.05):
            p.box("StoneDark", (0.62, 0.55, 0.9), (cx, y, cz), ry=a - math.pi / 2, bevel=0.07)
        p.box("StoneDark", (0.6, width - 0.3, 0.3), (-math.cos(a) * 3.2, 0, -2.6 + math.sin(a) * 2.25), ry=a - math.pi / 2)
    for i in range(12):
        x0 = -half + i * 1.0
        x1 = x0 + 1.0
        xm = (x0 + x1) / 2
        under = -2.6 + math.sqrt(max(0.0, 1 - (xm / 3.0) ** 2)) * 2.1 + 0.35 if abs(xm) < 3.0 else -3.2
        top = deck(xm) - 0.3
        if top - under > 0.1:
            for y in (-width / 2, width / 2):
                p.box("Stone", (1.0, 0.5, top - under), (xm, y, (top + under) / 2))
    rail_pts = [-half + 0.3 + i * (2 * half - 0.6) / 8 for i in range(9)]
    for y in (-width / 2 - 0.1, width / 2 + 0.1):
        for a, b in zip(rail_pts, rail_pts[1:]):
            za, zb = deck(a), deck(b)
            p.beam("Stone", (a, y, za + 0.55), (b, y, zb + 0.55), 0.5, 1.1)
            p.beam("StoneDark", (a, y, za + 1.15), (b, y, zb + 1.15), 0.62, 0.2)
        for x in (-half - 0.2, half + 0.2):
            p.box("StoneDark", (0.8, 0.8, 1.6), (x, y, 0.8), bevel=0.1)
            p.box("Stone", (0.95, 0.95, 0.22), (x, y, 1.7), bevel=0.06)
    for x, y in ((-half - 0.2, -width / 2 - 0.1), (half + 0.2, width / 2 + 0.1)):
        p.lantern((x, y, 2.45), 0.6)
    seg = [(-half, -2.0), (-2.0, 2.0), (2.0, half)]
    for a, b in seg:
        za, zb = deck(a), deck(b)
        L = math.hypot(b - a, zb - za)
        ang = math.atan2(zb - za, b - a)
        solid(name, (L + 0.1, width, 0.5), ((a + b) / 2, 0, (za + zb) / 2 - 0.25), 0.0, -ang)
        for y in (-width / 2 - 0.1, width / 2 + 0.1):
            solid(name, (L + 0.1, 0.6, 1.3), ((a + b) / 2, y, (za + zb) / 2 + 0.6), 0.0, -ang)
    return p


def street_lamp(name):
    p = Piece(name)
    p.box("StoneDark", (1.2, 1.2, 0.5), (0, 0, 0.25), bevel=0.12)
    p.box("Stone", (0.9, 0.9, 0.3), (0, 0, 0.62), bevel=0.08)
    p.tube("Iron", [(0, 0, 0.7), (0, 0, 1.4), (0, 0, 6.1)], [0.2, 0.15, 0.12], 8)
    for z in (1.4, 3.6, 6.05):
        p.tube("Iron", [(0, 0, z - 0.08), (0, 0, z + 0.08)], [0.22, 0.22], 8)
    p.box("Iron", (0.7, 0.7, 0.12), (0, 0, 6.2))
    p.box("Glow", (0.62, 0.62, 0.95), (0, 0, 6.78))
    for dx in (-0.36, 0.36):
        for dy in (-0.36, 0.36):
            p.box("Iron", (0.09, 0.09, 1.0), (dx, dy, 6.78))
    p.tube("Iron", [(0, 0, 7.25), (0, 0, 7.75)], [0.62, 0.12], 4)
    p.tube("Iron", [(0, 0, 7.75), (0, 0, 8.05)], [0.08, 0.02], 6)
    p.lights.append((0, 0, 6.78))
    solid(name, (1.2, 1.2, 0.8), (0, 0, 0.4))
    solid(name, (0.4, 0.4, 6.0), (0, 0, 3.8))
    return p


def toro(name, seed):
    p = Piece(name)
    p.tube("Stone", [(0, 0, 0), (0, 0, 0.35)], [0.95, 0.85], 6)
    p.tube("Stone", [(0, 0, 0.35), (0, 0, 1.9)], [0.32, 0.28], 8)
    p.box("Stone", (1.3, 1.3, 0.28), (0, 0, 2.05), bevel=0.08)
    p.box("Paper", (0.9, 0.9, 0.85), (0, 0, 2.62))
    for dx in (-0.42, 0.42):
        for dy in (-0.42, 0.42):
            p.box("Stone", (0.2, 0.2, 0.9), (dx, dy, 2.62))
    p.box("Stone", (1.0, 0.16, 0.12), (0, -0.45, 2.62))
    p.box("Stone", (1.0, 0.16, 0.12), (0, 0.45, 2.62))
    p.tube("StoneDark", [(0, 0, 3.05), (0, 0, 3.2), (0, 0, 3.75)], [1.05, 0.95, 0.15], 4)
    p.tube("StoneDark", [(0, 0, 3.75), (0, 0, 4.05)], [0.18, 0.05], 8)
    p.lights.append((0, 0, 2.62))
    solid(name, (1.3, 1.3, 4.0), (0, 0, 2.0))
    return p


def bracket_lantern(name):
    p = Piece(name)
    p.box("Timber", (0.3, 0.2, 0.9), (0, -0.1, 0.0))
    p.beam("Timber", (0, -0.1, 0.25), (0, -1.35, 0.25), 0.16)
    p.beam("Timber", (0, -0.1, -0.35), (0, -0.9, 0.2), 0.1)
    p.box("Timber", (0.08, 0.08, 0.3), (0, -1.25, 0.05))
    paper_lantern(p, 0, -1.25, -0.85, 0.75)
    return p


def eave(name, seed, width=12.0, depth=2.5):
    """Lean-to shopfront roof; the back edge sits on the wall at the origin, the drip edge at -Y."""
    p = Piece(name)
    r = random.Random(seed)
    drop = 0.65
    slope = math.atan2(drop, depth)
    length = math.hypot(depth, drop)
    rows = 3
    for i in range(rows):
        t = (i + 0.5) / rows
        y = -depth * t
        z = 0.75 - drop * t
        x = -width / 2 - 0.3
        while x < width / 2 + 0.25:
            s = min(r.uniform(1.0, 1.9), width / 2 + 0.3 - x)
            p.box("Slate", (s - 0.06, length / rows * 1.5, 0.2), (x + s / 2, y, z + r.uniform(-0.03, 0.04)), rx=-slope + 0.05)
            x += s
    p.beam("Timber", (-width / 2 - 0.3, -depth - 0.1, 0.0), (width / 2 + 0.3, -depth - 0.1, 0.0), 0.32, 0.42)
    p.beam("Timber", (-width / 2 - 0.3, -0.1, 0.62), (width / 2 + 0.3, -0.1, 0.62), 0.3, 0.3)
    for x in (-width / 2, -width / 6, width / 6, width / 2):
        p.beam("Timber", (x, -0.15, -1.1), (x, -depth + 0.1, -0.05), 0.24)
        p.beam("Timber", (x, -0.15, 0.55), (x, -depth + 0.1, 0.0), 0.26, 0.3)
    return p


def noren(name, seed):
    p = Piece(name)
    r = random.Random(seed)
    p.box("Timber", (3.6, 0.16, 0.16), (0, 0, 0))
    for i in range(4):
        x = -1.35 + i * 0.9
        h = 1.55 + r.uniform(-0.05, 0.05)
        p.box("Cloth", (0.84, 0.05, h), (x, 0, -h / 2 - 0.05), rx=r.uniform(-0.04, 0.04))
    p.tube("Paper", [(0, -0.04, -0.62), (0, -0.07, -0.6)], [0.3, 0.3], 14)
    return p


def crystal(name, seed):
    p = Piece(name)
    r = random.Random(seed)
    for i in range(7):
        a = r.uniform(0, math.tau)
        d = 0 if i == 0 else r.uniform(0.25, 0.8)
        base = Vector((math.cos(a) * d, math.sin(a) * d, -0.2))
        tilt = Vector((math.cos(a) * d * 0.9, math.sin(a) * d * 0.9, 1)).normalized()
        h = (2.6 if i == 0 else r.uniform(0.9, 1.9))
        rad = 0.32 if i == 0 else r.uniform(0.14, 0.26)
        tip = base + tilt * h
        p.tube("Crystal", [base, base + tilt * h * 0.78, tip], [rad, rad * 0.92, 0.03], 6)
    for i in range(5):
        a = i / 5 * math.tau + r.uniform(-0.3, 0.3)
        p.box("Rock", (r.uniform(0.5, 0.9), r.uniform(0.5, 0.9), r.uniform(0.3, 0.55)),
              (math.cos(a) * 0.7, math.sin(a) * 0.7, 0.0), rz=r.uniform(0, 3), bevel=0.15, jitter=0.06, rng=r)
    p.lights.append((0, 0, 1.0))
    return p


def well(name, seed):
    p = Piece(name)
    r = random.Random(seed)
    n = 14
    for row in range(2):
        for k in range(n):
            a = (k + 0.5 * row) / n * math.tau
            p.box("Stone", (math.tau * 1.7 / n - 0.06, 0.55, 0.58), (math.cos(a) * 1.7, math.sin(a) * 1.7, 0.3 + row * 0.6),
                  rz=a + math.pi / 2, bevel=0.08, jitter=0.03, rng=r)
    p.tube("StoneDark", [(0, 0, 1.2), (0, 0, 1.38)], [2.05, 2.05], 16)
    p.tube("StoneDark", [(0, 0, 0.2), (0, 0, 0.6)], [1.45, 1.45], 16)
    for x in (-1.75, 1.75):
        p.box("Timber", (0.34, 0.34, 3.4), (x, 0, 2.9), bevel=0.06)
    p.box("Timber", (4.1, 0.3, 0.3), (0, 0, 4.0))
    p.tube("Timber", [(-1.5, 0, 3.4), (1.5, 0, 3.4)], [0.16, 0.16], 8)
    p.box("Timber", (0.05, 0.05, 1.3), (0.3, 0, 2.75))
    p.tube("Plank", [(0.3, 0, 1.7), (0.3, 0, 2.15)], [0.28, 0.32], 9)
    for s in (-1, 1):
        p.box("Slate", (4.6, 1.5, 0.18), (0, s * 0.62, 4.75), rx=s * 0.55)
    p.beam("Timber", (-2.3, 0, 5.1), (2.3, 0, 5.1), 0.22)
    solid(name, (4.1, 4.1, 1.4), (0, 0, 0.7))
    for x in (-1.75, 1.75):
        solid(name, (0.4, 0.4, 3.4), (x, 0, 2.9))
    return p


def shrine(name, seed):
    """Small moon shrine on a stone plinth; steps at the front (-Y)."""
    p = Piece(name)
    r = random.Random(seed)
    W, D, H = 7.0, 5.6, 0.9
    p.box("Stone", (W, D, H), (0, 0, H / 2), bevel=0.12)
    for i in range(3):
        p.box("Stone", (3.2, 0.6, H * (i + 1) / 3), (0, -D / 2 - 0.3 - (2 - i) * 0.6, H * (i + 1) / 6), bevel=0.05)
    hx, hy = 2.4, 1.8
    for x in (-hx, hx):
        for y in (-hy, hy):
            p.box("Lacquer", (0.38, 0.38, 3.0), (x, y, H + 1.5), bevel=0.05)
    p.box("Timber", (2 * hx, 0.2, 2.7), (0, hy, H + 1.35))
    for x in (-hx, hx):
        p.box("Timber", (0.2, 2 * hy, 2.7), (x, 0, H + 1.35))
    for i in range(7):
        p.box("Timber", (0.12, 0.12, 2.2), (-1.5 + i * 0.5, -hy + 0.05, H + 1.6))
    p.box("Timber", (3.4, 0.2, 0.2), (0, -hy + 0.05, H + 2.7))
    p.box("Timber", (3.4, 0.2, 0.2), (0, -hy + 0.05, H + 0.5))
    p.box("Plank", (1.6, 0.8, 0.7), (0, -hy - 0.8, H + 0.35), bevel=0.05)
    p.box("Lacquer", (2 * hx + 0.8, 2 * hy + 0.8, 0.3), (0, 0, H + 3.1))
    rise, half = 1.7, hx + 1.6
    slope = math.atan2(rise, half)
    for s in (-1, 1):
        for i in range(4):
            t = (i + 0.5) / 4
            x = s * half * (1 - t)
            z = H + 3.25 + rise * t - 0.25 * math.sin(t * math.pi)
            p.box("Slate", (math.hypot(half, rise) / 4 * 1.4, 2 * hy + 2.4, 0.22), (x, 0, z), ry=s * (slope - 0.1))
    p.beam("Timber", (0, -hy - 1.2, H + 3.25 + rise + 0.1), (0, hy + 1.2, H + 3.25 + rise + 0.1), 0.4)
    p.tube("Iron", [(0, -hy - 0.5, H + 4.0), (0, -hy - 0.5, H + 3.5)], [0.25, 0.32], 10)
    for x in (-hx, hx):
        paper_lantern(p, x, -hy - 0.5, H + 2.4, 0.7)
    solid(name, (W, D, H), (0, 0, H / 2))
    solid(name, (2 * hx + 0.4, 2 * hy + 0.4, 3.0), (0, 0, H + 1.5))
    solid(name, (3.2, 1.8, H * 0.66), (0, -D / 2 - 0.9, H * 0.33))
    return p


def gate(name, seed):
    """Timber street gate; clear width 8.4 units between the posts along X."""
    p = Piece(name)
    r = random.Random(seed)
    for x in (-4.4, 4.4):
        p.box("StoneDark", (1.1, 1.1, 0.6), (x, 0, 0.3), bevel=0.1)
        p.box("Lacquer", (0.5, 0.5, 5.6), (x, 0, 3.4), bevel=0.06)
    p.box("Lacquer", (10.4, 0.4, 0.45), (0, 0, 4.6), bevel=0.05)
    p.box("Lacquer", (11.6, 0.55, 0.6), (0, 0, 5.8), bevel=0.06)
    p.box("Plank", (1.8, 0.15, 1.0), (0, -0.28, 5.15), bevel=0.04)
    for s in (-1, 1):
        for i in range(3):
            t = (i + 0.5) / 3
            p.box("Slate", (12.6, 0.9, 0.18), (0, s * (0.2 + t * 0.9), 6.25 + 0.55 * (1 - t)), rx=s * 0.5)
    p.beam("Timber", (-6.4, 0, 6.85), (6.4, 0, 6.85), 0.26)
    for x in (-2.4, 2.4):
        p.box("Timber", (0.06, 0.06, 0.4), (x, 0, 4.2))
        paper_lantern(p, x, 0, 3.3, 0.65)
    for x in (-4.4, 4.4):
        solid(name, (0.7, 0.7, 6.0), (x, 0, 3.0))
    return p


def willow(name, seed, height=11.0):
    p = Piece(name)
    r = random.Random(seed)
    lean = Vector((r.uniform(-0.8, 0.8), r.uniform(-0.8, 0.8), 0))
    trunk = [Vector((0, 0, -1)), Vector((0, 0, height * 0.3)) + lean * 0.4, Vector((0, 0, height * 0.6)) + lean, Vector((0, 0, height * 0.8)) + lean * 1.2]
    p.tube("Bark", trunk, [0.75, 0.6, 0.48, 0.34], 9)
    tips = []
    for i in range(6):
        a = i / 6 * math.tau + r.uniform(-0.3, 0.3)
        start = trunk[2 + i % 2]
        out = Vector((math.cos(a), math.sin(a), 0))
        mid = start + out * height * 0.24 + Vector((0, 0, height * 0.2))
        tip = start + out * height * 0.46 + Vector((0, 0, height * 0.12))
        p.tube("Bark", [start, mid, tip], [0.28, 0.18, 0.08], 6)
        tips.append((start, mid, tip, out))
    for start, mid, tip, out in tips:
        for k in range(12):
            t = r.uniform(0.35, 1.0)
            at = mid.lerp(tip, (t - 0.5) * 2) if t > 0.5 else start.lerp(mid, t * 2)
            at = at + Vector((r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.6), r.uniform(0, 0.4)))
            h = r.uniform(3.0, 5.0) * (0.7 + 0.5 * t)
            p.card("Vine", at + Vector((0, 0, -h / 2 + 0.3)), h * 0.26, h, math.atan2(out.y, out.x) + math.pi / 2 + r.uniform(-0.6, 0.6), r.uniform(-0.12, 0.12))
    for k in range(26):
        d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 0.4))).normalized() * height * 0.3 * r.random() ** 0.5
        p.card("LeavesFine", trunk[3] + d + Vector((0, 0, height * 0.06)), 2.6, 2.6, r.uniform(0, math.tau), r.uniform(-1.2, 0.2))
    solid(name, (1.4, 1.4, height * 0.7), (0, 0, height * 0.35))
    return p


def bench(name, seed):
    p = Piece(name)
    for x in (-1.3, 1.3):
        p.box("Stone", (0.5, 1.0, 0.85), (x, 0, 0.42), bevel=0.08)
    p.box("Plank", (3.4, 1.1, 0.22), (0, 0, 0.95), bevel=0.05)
    solid(name, (3.4, 1.1, 1.05), (0, 0, 0.52))
    return p


def flower_box(name, seed):
    p = Piece(name)
    r = random.Random(seed)
    p.box("Plank", (2.6, 0.9, 0.7), (0, 0, 0.35), bevel=0.06)
    for i in range(6):
        p.card(r.choice(["FlowerPink", "FlowerWhite", "LeavesFine", "FlowerPink"]), (-1.0 + i * 0.4, r.uniform(-0.2, 0.2), 1.0), 1.1, 1.1, r.uniform(0, 3), r.uniform(-0.4, 0.2))
    return p


def build_moon():
    return [flight("MFlight", 1), rail_stair("MRailStair"), rail("MRail"), canal_bridge("MBridge", 2),
            street_lamp("MLamp"), toro("MToro", 3), bracket_lantern("MPaper"), eave("MEave", 4), noren("MNoren", 5),
            crystal("MCrystal", 6), crystal("MCrystalB", 9), well("MWell", 7), shrine("MShrine", 8), gate("MGate", 10),
            willow("MWillow", 11), willow("MWillowB", 12, 9.0), bench("MBench", 13), flower_box("MFlowerBox", 14)]
