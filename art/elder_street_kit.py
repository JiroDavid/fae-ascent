"""Elderwood street kit: the street-first pieces for the Elderwood town (living-wood stair flights with rope handrails,
root-stone arch bridges and plank bridges over streams, lantern posts, mossy retaining walls, stone lanterns, shrines,
moss ground cover). New building types live in art/parts/elder_street_buildings.py.
Loaded by art/elder_street_scene.py after art/elder_kit.py, art/forge_street_kit.py and art/parts/forge_buildings.py.
Blender units, z up, origin on the ground, fronts face -Y; Roblox places them at 1.6 studs per unit.
Flight, rail, bridge and wall sizes match the Forge pieces so the street engine's maths carries over.
"""
import math, random
from mathutils import Vector

MATS.update({
    "AshlarDark": ("stone", 9, (168, 164, 140), 0.9),
    "MossStone": ("rock", 10, (118, 150, 92), 1.0),
    "Root": ("bark", 6, (128, 100, 74), 0.95),
})
EB_SIMILAR.update({"AshlarDark": "StoneDark", "MossStone": "Moss", "Root": "Bark"})


def es_slabs(p, r, mat, x0, x1, y, depth, top, thick, joint=0.07, wmin=1.6, wmax=3.2, bevel=0.1):
    x = x0
    while x < x1 - 0.05:
        w = min(r.uniform(wmin, wmax), x1 - x)
        if x1 - x - w < wmin * 0.5:
            w = x1 - x
        p.box(mat, (w - joint, depth - joint, thick), (x + w / 2, y + r.uniform(-0.04, 0.04), top - thick / 2 + r.uniform(-0.02, 0.02)),
              rz=r.uniform(-0.02, 0.02), bevel=bevel, jitter=0.03, rng=r)
        x += w


def es_tuft(p, r, at, rad=0.5):
    """a cushion of moss on a stone edge"""
    x, y, z = at
    p.tube("Moss", [(x, y, z - 0.05), (x, y, z + rad * 0.35), (x, y, z + rad * 0.5)], [rad, rad * 0.8, rad * 0.3], 7)


def es_flight(name, seed):
    """six living-wood steps climbing +Y: pale root-stone treads with a log nosing, moss in the joints, root cheeks"""
    p = EPiece(name)
    r = random.Random(seed)
    W = FLIGHT_W_S
    for i in range(STEPS_S):
        top = (i + 1) * STEP_RISE_S
        y0 = i * STEP_RUN_S
        es_slabs(p, r, "Stone" if i % 2 else "Ashlar", -W / 2 + 0.2, W / 2 - 0.2, y0 + STEP_RUN_S / 2 + 0.12, STEP_RUN_S - 0.2, top, 0.28)
        p.tube("Timber", [(-W / 2 + 0.25, y0 + 0.12, top - 0.2), (0, y0 + 0.1 + r.uniform(-0.04, 0.04), top - 0.17), (W / 2 - 0.25, y0 + 0.12, top - 0.2)],
               [0.2, 0.22, 0.2], 7)
        p.box("StoneDark", (W - 0.1, STEP_RUN_S, top - 0.24 + 0.9), (0, y0 + STEP_RUN_S / 2, (top - 0.24 - 0.9) / 2))
        p.solid((W, STEP_RUN_S, top + 0.9), (0, y0 + STEP_RUN_S / 2, (top - 0.9) / 2))
        for k in range(2):
            if r.random() < 0.6:
                x = r.choice((-1, 1)) * r.uniform(W / 2 - 1.2, W / 2 - 0.4)
                es_tuft(p, r, (x, y0 + STEP_RUN_S * 0.75, top), r.uniform(0.3, 0.5))
    run = STEPS_S * STEP_RUN_S
    for s in (-1, 1):
        x = s * (W / 2 + 0.35)
        pts, rad = [], []
        for k in range(5):
            t = k / 4
            pts.append(Vector((x + s * math.sin(t * 3.0 + seed) * 0.12, -0.2 + t * (run + 0.4), 0.1 + t * STEPS_S * STEP_RISE_S + 0.1)))
            rad.append(0.55 - 0.08 * math.sin(t * math.pi))
        p.tube("Root", pts, rad, 8)
        p.tube("Root", [pts[0] + Vector((0, 0.2, 0)), pts[0] + Vector((s * 0.6, -0.7, -0.4)), pts[0] + Vector((s * 1.1, -1.3, -0.9))], [0.5, 0.35, 0.15], 7)
        for k in range(3):
            q = pts[1 + k]
            es_tuft(p, r, (q.x, q.y, q.z + 0.45), 0.45)
    return p


def es_rail_stair(name):
    """bent-wood posts with a rope handrail following one six-step flight"""
    p = EPiece(name)
    run = STEPS_S * STEP_RUN_S
    tops = []
    for y in (0.4, run / 2, run - 0.4):
        step = min(STEPS_S - 1, int(y / STEP_RUN_S))
        z0 = (step + 1) * STEP_RISE_S
        p.tube("Bark", [(0, y, z0 - 0.1), (0.05, y, z0 + 1.0), (0, y, z0 + 2.2), (-0.1, y, z0 + 2.55)], [0.22, 0.18, 0.17, 0.08], 7)
        p.tube("Timber", [(0, y, z0 + 2.15), (0, y, z0 + 2.4)], [0.24, 0.2], 7)
        tops.append(Vector((0, y, z0 + 2.25)))
    for a, b in zip(tops, tops[1:]):
        mid = (a + b) / 2 - Vector((0, 0, 0.18))
        p.tube("Rope", [a, mid, b], [0.09, 0.09, 0.09], 6)
        p.tube("Rope", [a - Vector((0, 0, 1.0)), mid - Vector((0, 0, 1.08)), b - Vector((0, 0, 1.0))], [0.07, 0.07, 0.07], 6)
    p.solid((0.3, run - 0.4, 2.2), (0, run / 2, STEPS_S * STEP_RISE_S / 2 + 1.25), 0.0)
    return p


def es_rail(name):
    """4-unit wooden rail with a rope run, for drops and stream edges"""
    p = EPiece(name)
    r = random.Random(7)
    for x in (-1.85, 1.85):
        p.box("StoneDark", (0.7, 0.7, 0.4), (x, 0, 0.2), bevel=0.1, jitter=0.04, rng=r)
        p.tube("Bark", [(x, 0, 0.3), (x + 0.04, 0, 1.4), (x, 0, 2.3)], [0.22, 0.19, 0.17], 7)
        p.tube("Timber", [(x, 0, 2.3), (x, 0, 2.5)], [0.25, 0.12], 7)
    p.beam("Timber", (-1.9, 0, 2.2), (1.9, 0, 2.2), 0.24, 0.2)
    p.tube("Rope", [(-1.85, 0, 1.3), (0, 0, 1.12), (1.85, 0, 1.3)], [0.07, 0.07, 0.07], 6)
    es_tuft(p, r, (-1.85, 0, 2.42), 0.25)
    p.solid((4.0, 0.5, 2.5), (0, 0, 1.25))
    return p


def es_bridge(name, seed):
    """root-stone arch over a stream 6 wide along Y; street level z = 0 at both ends, deck humps to 0.7; roots grip the sides"""
    p = EPiece(name)
    r = random.Random(seed)
    half, width, crown = 6.0, 6.4, 0.7

    def deck(x):
        t = min(1.0, abs(x) / half)
        return crown * (1 - t * t)

    x = -half
    while x < half - 0.05:
        w = min(r.uniform(0.9, 1.4), half - x)
        xm = x + w / 2
        slope = -2 * crown * xm / (half * half)
        p.box("Stone" if r.random() < 0.6 else "Ashlar", (w - 0.07, width - 0.3, 0.32), (xm, r.uniform(-0.05, 0.05), deck(xm) - 0.16),
              ry=-math.atan(slope), bevel=0.08, jitter=0.03, rng=r)
        x += w
    n = 13
    for i in range(n):
        a = (i + 0.5) / n * math.pi
        cx, cz = -math.cos(a) * 3.0, -2.6 + math.sin(a) * 2.1
        for y in (-width / 2 - 0.05, width / 2 + 0.05):
            p.box("AshlarDark" if i % 3 else "MossStone", (0.62, 0.55, 0.9), (cx, y, cz), ry=a - math.pi / 2, bevel=0.08)
        p.box("StoneDark", (0.6, width - 0.3, 0.3), (-math.cos(a) * 3.2, 0, -2.6 + math.sin(a) * 2.25), ry=a - math.pi / 2)
    for i in range(12):
        xm = -half + i + 0.5
        under = -2.6 + math.sqrt(max(0.0, 1 - (xm / 3.0) ** 2)) * 2.1 + 0.35 if abs(xm) < 3.0 else -3.2
        top = deck(xm) - 0.3
        if top - under > 0.1:
            for y in (-width / 2, width / 2):
                p.box("Stone" if i % 2 else "StoneDark", (1.0, 0.5, top - under), (xm, y, (top + under) / 2), bevel=0.06)
    # living roots wrap the spandrels and climb into the parapet posts
    for y, s in ((-width / 2 - 0.35, -1), (width / 2 + 0.35, 1)):
        for k in range(2):
            x0 = (-1 if k == 0 else 1) * half * 0.95
            pts = [Vector((x0, y, -3.4)), Vector((x0 * 0.75, y + s * 0.1, -1.8)), Vector((x0 * 0.45, y + s * 0.15, -0.6)), Vector((x0 * 0.1, y, 0.1))]
            p.tube("Root", pts, [0.5, 0.42, 0.3, 0.14], 7)
        es_tuft(p, r, (-2.2, y, 0.2), 0.4)
        es_tuft(p, r, (2.6, y, 0.1), 0.35)
    pts = [-half + 0.3 + i * (2 * half - 0.6) / 8 for i in range(9)]
    for y in (-width / 2 - 0.1, width / 2 + 0.1):
        for a, b in zip(pts, pts[1:]):
            za, zb = deck(a), deck(b)
            p.beam("AshlarDark", (a, y, za + 0.45), (b, y, zb + 0.45), 0.5, 0.9)
            p.beam("Timber", (a, y, za + 1.25), (b, y, zb + 1.25), 0.3, 0.22)
        for xx in (-half - 0.2, half + 0.2):
            p.box("StoneDark", (0.85, 0.85, 1.7), (xx, y, 0.85), bevel=0.12, jitter=0.04, rng=r)
            p.box("Ashlar", (1.0, 1.0, 0.22), (xx, y, 1.8), bevel=0.06)
    for xx, y in ((-half - 0.2, -width / 2 - 0.1), (half + 0.2, width / 2 + 0.1)):
        elantern(p, (xx, y, 2.65), 0.6)
    for a, b in ((-half, -2.0), (-2.0, 2.0), (2.0, half)):
        za, zb = deck(a), deck(b)
        L = math.hypot(b - a, zb - za)
        ang = math.atan2(zb - za, b - a)
        p.solid((L + 0.1, width, 0.5), ((a + b) / 2, 0, (za + zb) / 2 - 0.25), 0.0, -ang)
        for y in (-width / 2 - 0.1, width / 2 + 0.1):
            p.solid((L + 0.1, 0.6, 1.3), ((a + b) / 2, y, (za + zb) / 2 + 0.6), 0.0, -ang)
    return p


def es_plank(name, seed):
    """plank footbridge on two log stringers over the same 12-unit span; rope rails on bent posts"""
    p = EPiece(name)
    r = random.Random(seed)
    half, width, crown = 6.0, 5.4, 0.45

    def deck(x):
        t = min(1.0, abs(x) / half)
        return crown * (1 - t * t)

    x = -half
    while x < half - 0.05:
        w = min(r.uniform(0.55, 0.8), half - x)
        xm = x + w / 2
        slope = -2 * crown * xm / (half * half)
        p.box("Plank", (w - 0.06, width + r.uniform(-0.3, 0.1), 0.22), (xm, r.uniform(-0.08, 0.08), deck(xm) - 0.11), ry=-math.atan(slope),
              rz=r.uniform(-0.03, 0.03), bevel=0.03)
        x += w
    for y in (-width / 2 + 0.7, width / 2 - 0.7):
        p.tube("Bark", [(-half - 0.6, y, -0.5), (-half * 0.5, y, deck(half * 0.5) - 0.45), (0, y, crown - 0.45), (half * 0.5, y, deck(half * 0.5) - 0.45), (half + 0.6, y, -0.5)],
               [0.42, 0.4, 0.4, 0.4, 0.42], 8)
    for y in (-width / 2 - 0.1, width / 2 + 0.1):
        tops = []
        for xx in (-half + 0.3, -half / 3, half / 3, half - 0.3):
            z0 = deck(xx)
            p.tube("Bark", [(xx, y, z0 - 0.3), (xx, y, z0 + 1.2), (xx + 0.05, y, z0 + 2.3)], [0.18, 0.16, 0.14], 6)
            tops.append(Vector((xx, y, z0 + 2.15)))
        for a, b in zip(tops, tops[1:]):
            p.tube("Rope", [a, (a + b) / 2 - Vector((0, 0, 0.2)), b], [0.08, 0.08, 0.08], 6)
    elantern(p, (-half + 0.3, -width / 2 - 0.1, 2.9), 0.5)
    for a, b in ((-half, -2.0), (-2.0, 2.0), (2.0, half)):
        za, zb = deck(a), deck(b)
        L = math.hypot(b - a, zb - za)
        ang = math.atan2(zb - za, b - a)
        p.solid((L + 0.1, width, 0.4), ((a + b) / 2, 0, (za + zb) / 2 - 0.2), 0.0, -ang)
        for y in (-width / 2 - 0.1, width / 2 + 0.1):
            p.solid((L + 0.1, 0.4, 2.0), ((a + b) / 2, y, (za + zb) / 2 + 1.0), 0.0, -ang)
    return p


def es_lamp(name):
    """lantern post: a mossy stone foot, a crooked living-wood post that bends into a hook, an elven lantern hanging from it"""
    p = EPiece(name)
    r = random.Random(31)
    p.box("StoneDark", (1.3, 1.3, 0.5), (0, 0, 0.25), bevel=0.15, jitter=0.05, rng=r)
    es_tuft(p, r, (0.35, -0.3, 0.5), 0.35)
    pts = [(0, 0, 0.3), (0.05, 0.02, 2.0), (-0.08, 0.05, 4.0), (0.0, -0.1, 5.8), (0.0, -0.7, 6.6), (0.0, -1.35, 6.5)]
    p.tube("Bark", pts, [0.26, 0.21, 0.19, 0.16, 0.12, 0.08], 8)
    p.tube("Bark", [(0, 0.02, 4.6), (0.4, 0.3, 5.2), (0.7, 0.5, 5.5)], [0.09, 0.06, 0.03], 5)
    p.card("Vine", (0.15, 0.05, 3.2), 0.9, 1.6, 0.4, 0)
    p.box("Iron", (0.06, 0.06, 0.45), (0, -1.35, 6.25))
    elantern(p, (0, -1.35, 5.4), 0.62)
    p.solid((1.2, 1.2, 0.6), (0, 0, 0.3))
    p.solid((0.45, 0.45, 5.6), (0, 0, 3.0))
    return p


def es_wall_lantern(name):
    """carved wooden bracket for a house front with a hanging elven lantern; origin on the wall face, lantern toward -Y"""
    p = EPiece(name)
    p.box("Timber", (0.5, 0.18, 1.1), (0, -0.09, 0.0))
    p.tube("Timber", [(0, -0.1, 0.4), (0, -0.8, 0.5), (0, -1.35, 0.42)], [0.13, 0.1, 0.07], 6)
    p.beam("Timber", (0, -0.1, -0.35), (0, -0.9, 0.42), 0.08)
    p.box("Gold", (0.05, 0.05, 0.3), (0, -1.3, 0.25))
    elantern(p, (0, -1.3, -0.45), 0.5)
    return p


def es_wall(name, seed):
    """mossy dry-stone retaining wall 12 long, 6.5 tall, 1.2 thick, centred on y = 0, face toward -Y; moss and ferns along the cap"""
    p = EPiece(name)
    r = random.Random(seed)
    L, H, T = 12.0, 6.5, 1.2
    z = 0.0
    row = 0
    while z < H - 0.6:
        h = min(r.uniform(0.75, 1.15), H - 0.6 - z)
        x = -L / 2 + (0.0 if row % 2 else -r.uniform(0.3, 0.8))
        x = max(-L / 2, x)
        while x < L / 2 - 0.05:
            w = min(r.uniform(1.0, 2.2), L / 2 - x)
            if L / 2 - x - w < 0.5:
                w = L / 2 - x
            mat = "MossStone" if r.random() < 0.22 + z / H * 0.2 else ("Stone" if r.random() < 0.55 else "StoneDark")
            p.box(mat, (w - 0.08, T + r.uniform(-0.05, 0.15), h - 0.08), (x + w / 2, r.uniform(-0.06, 0.04), z + h / 2),
                  rz=r.uniform(-0.02, 0.02), bevel=0.14, jitter=0.06, rng=r)
            x += w
        z += h
        row += 1
    x = -L / 2
    while x < L / 2 - 0.05:
        w = min(r.uniform(1.4, 2.4), L / 2 - x)
        p.box("Ashlar", (w - 0.06, T + 0.25, 0.55), (x + w / 2, 0, H - 0.3), bevel=0.12, jitter=0.04, rng=r)
        x += w
    p.box("StoneDark", (L, T - 0.3, H - 0.6), (0, 0.15, (H - 0.6) / 2))
    for k in range(9):
        xx = -L / 2 + 0.6 + k * (L - 1.2) / 8 + r.uniform(-0.3, 0.3)
        es_tuft(p, r, (xx, r.uniform(-0.3, 0.3), H), r.uniform(0.35, 0.6))
    for k in range(6):
        xx = r.uniform(-L / 2 + 0.8, L / 2 - 0.8)
        hh = r.uniform(1.2, 2.6)
        p.card("Vine", (xx, -T / 2 - 0.08, H - hh / 2), hh * 0.5, hh, 0.0, 0.0)
    for k in range(3):
        xx = r.uniform(-L / 2 + 1, L / 2 - 1)
        p.card("Fern", (xx, -0.2, H + 0.4), 1.2, 1.0, r.uniform(0, 3), math.pi / 2 - 0.5)
    p.solid((L, T + 0.2, H), (0, 0, H / 2))
    return p


def es_stone_lantern(name, seed):
    """mossy stone lantern for squares and stair landings: footing, shaft, firebox with a lit window, a leaf-curled cap"""
    p = EPiece(name)
    r = random.Random(seed)
    p.box("StoneDark", (2.0, 2.0, 0.45), (0, 0, 0.22), bevel=0.14, jitter=0.05, rng=r)
    p.tube("Stone", [(0, 0, 0.45), (0, 0, 0.7), (0, 0, 2.2), (0, 0, 2.4)], [0.75, 0.48, 0.42, 0.62], 8)
    p.box("Stone", (1.6, 1.6, 0.35), (0, 0, 2.55), bevel=0.1)
    for s in (-1, 1):
        for t in (-1, 1):
            p.box("Stone", (0.32, 0.32, 1.2), (s * 0.55, t * 0.55, 3.3), bevel=0.05)
    p.box("Glow", (0.85, 0.85, 0.9), (0, 0, 3.25))
    p.lights.append((0, 0, 3.25))
    p.box("Stone", (2.1, 2.1, 0.3), (0, 0, 4.05), bevel=0.08)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        p.tube("Stone", [(0, 0, 4.15), (math.cos(a) * 1.05, math.sin(a) * 1.05, 4.25), (math.cos(a) * 1.35, math.sin(a) * 1.35, 4.55)], [0.35, 0.2, 0.08], 6)
    p.tube("Stone", [(0, 0, 4.2), (0, 0, 4.7), (0, 0, 5.2)], [0.95, 0.5, 0.1], 8)
    p.tube("Stone", [(0, 0, 5.2), (0, 0, 5.45), (0, 0, 5.7)], [0.18, 0.24, 0.05], 6)
    for k in range(4):
        a = r.uniform(0, math.tau)
        es_tuft(p, r, (math.cos(a) * 0.6, math.sin(a) * 0.6, 4.35), r.uniform(0.25, 0.45))
    es_tuft(p, r, (0.6, -0.6, 0.45), 0.5)
    p.solid((1.9, 1.9, 0.5), (0, 0, 0.25))
    p.solid((1.0, 1.0, 5.2), (0, 0, 2.8))
    return p


def es_shrine(name, seed):
    """roadside spirit shrine: a stepped mossy plinth, a carved stone with a rune and a blade driven into it, spirit lamps"""
    p = EPiece(name)
    r = random.Random(seed)
    p.box("StoneDark", (4.4, 3.4, 0.5), (0, 0, 0.25), bevel=0.12, jitter=0.04, rng=r)
    p.box("Ashlar", (3.6, 2.6, 0.45), (0, 0.2, 0.72), bevel=0.1)
    p.box("MossStone", (1.7, 0.7, 3.2), (0, 0.8, 2.5), bevel=0.2, jitter=0.06, rng=r)
    p.box("Rune", (0.9, 0.08, 1.6), (0, 0.43, 2.6))
    p.box("Ashlar", (2.1, 0.9, 0.3), (0, 0.8, 4.2), bevel=0.08)
    for s in (-1, 1):
        p.tube("Timber", [(s * 1.05, 0.8, 4.35), (s * 1.3, 0.8, 4.55), (s * 1.45, 0.8, 4.9)], [0.2, 0.15, 0.06], 6)
    sword(p, (0, 0.2, 0.95), Vector((0, 0, 1)), Vector((1, 0, 0)), 3.2, 0.32)
    for x in (-1.4, 1.4):
        p.tube("Stone", [(x, -0.6, 0.95), (x, -0.6, 1.3), (x, -0.6, 1.6)], [0.25, 0.2, 0.42], 8)
        p.tube("Spirit", [(x, -0.6, 1.6), (x, -0.6, 1.72)], [0.34, 0.3], 8)
        p.spirit((x, -0.6, 2.0))
    for k in range(5):
        es_tuft(p, r, (r.uniform(-2, 2), r.uniform(-1.4, 1.4), 0.5), r.uniform(0.3, 0.5))
    p.solid((4.4, 3.4, 1.0), (0, 0, 0.5))
    p.solid((1.8, 0.8, 4.4), (0, 0.8, 2.2))
    return p


def es_moss(name, seed, rad):
    """a low patch of moss mounds, clover and tiny flowers that covers bare earth round houses and under trees"""
    p = EPiece(name)
    r = random.Random(seed)
    for k in range(int(rad * rad * 1.4) + 4):
        a = r.uniform(0, math.tau)
        d = rad * math.sqrt(r.random())
        x, y = math.cos(a) * d, math.sin(a) * d
        rr = r.uniform(0.5, 1.2) * (1.1 - d / rad * 0.5)
        p.tube("Moss", [(x, y, -0.15), (x, y, rr * 0.22), (x, y, rr * 0.34)], [rr, rr * 0.7, rr * 0.2], 7)
    for k in range(int(rad * 3)):
        a = r.uniform(0, math.tau)
        d = rad * math.sqrt(r.random()) * 0.9
        p.card(r.choice(("FlowerPink", "FlowerWhite", "Fern", "Fern")), (math.cos(a) * d, math.sin(a) * d, 0.35), r.uniform(0.7, 1.2), r.uniform(0.5, 0.9),
               r.uniform(0, 3), math.pi / 2 - r.uniform(0.2, 0.7))
    return p


def es_glow_cluster(name, seed):
    """a cluster of tall glowing elf-cap mushrooms: a visible light source for dark corners"""
    p = EPiece(name)
    r = random.Random(seed)
    for k in range(5):
        a = r.uniform(0, math.tau)
        d = r.uniform(0, 0.9) if k else 0
        x, y = math.cos(a) * d, math.sin(a) * d
        h = r.uniform(0.9, 2.2) * (1.3 if k == 0 else 1)
        lean = Vector((r.uniform(-0.2, 0.2), r.uniform(-0.2, 0.2), 0))
        top = Vector((x, y, h)) + lean
        p.tube("BarkPale", [Vector((x, y, -0.1)), Vector((x, y, h * 0.5)) + lean * 0.5, top], [0.18, 0.14, 0.12], 6)
        cap = r.uniform(0.45, 0.8) * (1.3 if k == 0 else 1)
        p.tube("Spirit", [top - Vector((0, 0, 0.05)), top + Vector((0, 0, cap * 0.3)), top + Vector((0, 0, cap * 0.55))], [cap, cap * 0.75, 0.05], 9)
    p.spirit((0, 0, 1.4))
    return p


def build_streets():
    return [
        es_flight("ESFlight", 1), es_rail_stair("ESRailStair"), es_rail("ESRail"), es_bridge("ESBridge", 2), es_plank("ESPlank", 3),
        es_lamp("ESLamp"), es_wall_lantern("ESWallLantern"), es_wall("ESWall", 4), es_stone_lantern("ESStoneLantern", 5),
        es_shrine("ESShrine", 6), es_moss("ESMoss", 7, 3.0), es_moss("ESMossB", 8, 1.8), es_glow_cluster("ESGlowCaps", 9),
    ]
