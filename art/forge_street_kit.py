"""Forge street kit: the street-first pieces for the Forge town (stair flights, rails, slag-channel bridge, lamps,
the clean grand stair) plus the flank dressing (ember trees, vents, scree, basalt columns, roadside shrines).
New building types live in art/parts/forge_buildings.py. Loaded after art/forge_kit.py by art/forge_street_scene.py.
Blender units, z up, origin on the ground, fronts face -Y; Roblox places them at 1.6 studs per unit.
"""
import math, random
from mathutils import Vector

MARKS = {}

MATS.update({
    "Basalt": ("rock", 12, (84, 80, 92), 0.95),
    "Ember": ("", 0, (255, 112, 40), 0.5),
})
NEON["Ember"] = 6


class FSPiece(FPiece):
    """FPiece with named markers: Door (outside the threshold, rz = facing out), Seat, Npc, Counter"""

    def __init__(self, name):
        super().__init__(name)
        self.marks = MARKS.setdefault(name, [])

    def mark(self, kind, x, y, z, rz=0.0):
        self.marks.append((kind, x, y, z, rz))


# flight step, matching the Moonmere street engine: 6 steps of 0.625 rise and 1.25 run, 8 wide
STEP_RISE_S, STEP_RUN_S, STEPS_S = 0.625, 1.25, 6
FLIGHT_W_S = 8.0
# grand stair: one flight of the six is five of these, 6 steps each; 14 studs run and 6.575 studs rise per piece
GRAND_RUN, GRAND_RISE, GRAND_W = 14.0 / 1.6 / 6, 6.575 / 1.6 / 6, 35.6


def slabs(p, r, mat, x0, x1, y, depth, top, thick, joint=0.06, wmin=2.2, wmax=4.2, bevel=0.08):
    """a row of long dressed slabs from x0 to x1 at y, upper face at top"""
    x = x0
    while x < x1 - 0.05:
        w = min(r.uniform(wmin, wmax), x1 - x)
        if x1 - x - w < wmin * 0.5:
            w = x1 - x
        p.box(mat, (w - joint, depth - joint, thick), (x + w / 2, y, top - thick / 2 + r.uniform(-0.012, 0.012)), bevel=bevel)
        x += w


def flight(name, seed):
    """six clean basalt steps climbing +Y from a foot at the origin; dressed slabs, dark risers, stone cheeks"""
    p = FSPiece(name)
    r = random.Random(seed)
    for i in range(STEPS_S):
        top = (i + 1) * STEP_RISE_S
        y0 = i * STEP_RUN_S
        slabs(p, r, "Stone", -FLIGHT_W_S / 2, FLIGHT_W_S / 2, y0 + STEP_RUN_S / 2 - 0.04, STEP_RUN_S + 0.1, top, 0.26, wmin=2.4, wmax=4.0)
        p.box("BasaltLight", (FLIGHT_W_S - 0.1, 0.16, 0.1), (0, y0 + 0.06, top - 0.02))
        p.box("StoneDark", (FLIGHT_W_S - 0.06, STEP_RUN_S, top - 0.22 + 0.9), (0, y0 + STEP_RUN_S / 2, (top - 0.22 - 0.9) / 2))
        p.solid((FLIGHT_W_S, STEP_RUN_S, top + 0.9), (0, y0 + STEP_RUN_S / 2, (top - 0.9) / 2))
    for s in (-1, 1):
        for i in range(STEPS_S):
            top = (i + 1) * STEP_RISE_S
            p.box("Ashlar", (0.55, STEP_RUN_S + 0.02, 0.5), (s * (FLIGHT_W_S / 2 + 0.22), i * STEP_RUN_S + STEP_RUN_S / 2, top - 0.1), bevel=0.08)
    return p


def rail_stair(name):
    """iron handrail on stone-footed posts, following one six-step flight"""
    p = FSPiece(name)
    run = STEPS_S * STEP_RUN_S
    posts = [0.4, run / 2, run - 0.4]
    tops = []
    for y in posts:
        step = min(STEPS_S - 1, int(y / STEP_RUN_S))
        z0 = (step + 1) * STEP_RISE_S
        p.box("StoneDark", (0.55, 0.55, 0.45), (0, y, z0 + 0.22), bevel=0.08)
        p.box("Iron", (0.22, 0.22, 2.1), (0, y, z0 + 1.45))
        p.box("Iron", (0.34, 0.34, 0.16), (0, y, z0 + 2.48), bevel=0.04)
        tops.append(Vector((0, y, z0 + 2.4)))
    p.beam("Iron", tops[0], tops[-1], 0.2, 0.16)
    p.beam("Brass", tops[0] + Vector((0, 0, 0.12)), tops[-1] + Vector((0, 0, 0.12)), 0.14, 0.08)
    p.beam("Iron", tops[0] - Vector((0, 0, 1.0)), tops[-1] - Vector((0, 0, 1.0)), 0.12, 0.12)
    return p


def rail(name):
    """4-unit iron railing on two stone posts, for drops and channel edges"""
    p = FSPiece(name)
    for x in (-1.9, 1.9):
        p.box("StoneDark", (0.6, 0.6, 2.4), (x, 0, 1.2), bevel=0.1)
        p.box("Ashlar", (0.75, 0.75, 0.2), (x, 0, 2.5), bevel=0.06)
    p.box("Iron", (3.4, 0.18, 0.18), (0, 0, 2.2))
    p.box("Iron", (3.4, 0.14, 0.14), (0, 0, 1.0))
    for k in range(5):
        p.box("Iron", (0.1, 0.1, 1.3), (-1.2 + k * 0.6, 0, 1.6))
    p.solid((4.0, 0.5, 2.6), (0, 0, 1.3))
    return p


def channel_bridge(name, seed):
    """stone arch over a slag channel 6 wide along Y; street level z = 0 at both ends, deck humps to 0.7"""
    p = FSPiece(name)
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
        p.box("Stone", (w - 0.06, width - 0.2, 0.32), (xm, 0, deck(xm) - 0.16), ry=-math.atan(slope), bevel=0.07)
        x += w
    n = 13
    for i in range(n):
        a = (i + 0.5) / n * math.pi
        cx, cz = -math.cos(a) * 3.0, -2.6 + math.sin(a) * 2.1
        for y in (-width / 2 - 0.05, width / 2 + 0.05):
            p.box("AshlarDark", (0.62, 0.55, 0.9), (cx, y, cz), ry=a - math.pi / 2, bevel=0.07)
        p.box("StoneDark", (0.6, width - 0.3, 0.3), (-math.cos(a) * 3.2, 0, -2.6 + math.sin(a) * 2.25), ry=a - math.pi / 2)
    for i in range(12):
        xm = -half + i + 0.5
        under = -2.6 + math.sqrt(max(0.0, 1 - (xm / 3.0) ** 2)) * 2.1 + 0.35 if abs(xm) < 3.0 else -3.2
        top = deck(xm) - 0.3
        if top - under > 0.1:
            for y in (-width / 2, width / 2):
                p.box("Ashlar", (1.0, 0.5, top - under), (xm, y, (top + under) / 2))
    pts = [-half + 0.3 + i * (2 * half - 0.6) / 8 for i in range(9)]
    for y in (-width / 2 - 0.1, width / 2 + 0.1):
        for a, b in zip(pts, pts[1:]):
            za, zb = deck(a), deck(b)
            p.beam("Ashlar", (a, y, za + 0.55), (b, y, zb + 0.55), 0.5, 1.1)
            p.beam("Iron", (a, y, za + 1.2), (b, y, zb + 1.2), 0.3, 0.14)
        for x in (-half - 0.2, half + 0.2):
            p.box("StoneDark", (0.85, 0.85, 1.7), (x, y, 0.85), bevel=0.1)
            p.box("Ashlar", (1.0, 1.0, 0.22), (x, y, 1.8), bevel=0.06)
    for x, y in ((-half - 0.2, -width / 2 - 0.1), (half + 0.2, width / 2 + 0.1)):
        ilantern(p, (x, y, 2.55), 0.6)
    for a, b in ((-half, -2.0), (-2.0, 2.0), (2.0, half)):
        za, zb = deck(a), deck(b)
        L = math.hypot(b - a, zb - za)
        ang = math.atan2(zb - za, b - a)
        p.solid((L + 0.1, width, 0.5), ((a + b) / 2, 0, (za + zb) / 2 - 0.25), 0.0, -ang)
        for y in (-width / 2 - 0.1, width / 2 + 0.1):
            p.solid((L + 0.1, 0.6, 1.3), ((a + b) / 2, y, (za + zb) / 2 + 0.6), 0.0, -ang)
    return p


def street_lamp(name):
    """stone footing, iron post and a caged ember lantern"""
    p = FSPiece(name)
    p.box("StoneDark", (1.3, 1.3, 0.55), (0, 0, 0.27), bevel=0.12)
    p.box("Ashlar", (0.95, 0.95, 0.3), (0, 0, 0.68), bevel=0.08)
    p.tube("Iron", [(0, 0, 0.75), (0, 0, 1.4), (0, 0, 6.0)], [0.22, 0.16, 0.13], 8)
    for z in (1.4, 3.6):
        p.tube("Iron", [(0, 0, z - 0.08), (0, 0, z + 0.08)], [0.24, 0.24], 8)
    p.box("Iron", (0.8, 0.8, 0.14), (0, 0, 6.05))
    ilantern(p, (0, 0, 6.75), 0.7)
    p.tube("Iron", [(0, 0, 7.45), (0, 0, 7.95)], [0.55, 0.1], 4)
    p.solid((1.3, 1.3, 0.9), (0, 0, 0.45))
    p.solid((0.4, 0.4, 6.4), (0, 0, 3.6))
    return p


def wall_lantern(name):
    """iron bracket for a house front with a hanging caged lantern; origin on the wall face, lantern toward -Y"""
    p = FSPiece(name)
    p.box("Iron", (0.5, 0.16, 1.0), (0, -0.08, 0.0))
    p.beam("Iron", (0, -0.1, 0.35), (0, -1.4, 0.35), 0.14)
    p.beam("Iron", (0, -0.1, -0.35), (0, -0.95, 0.3), 0.09)
    p.box("Iron", (0.06, 0.06, 0.3), (0, -1.3, 0.15))
    ilantern(p, (0, -1.3, -0.55), 0.55)
    return p


def grand_flight(name, seed):
    """six broad steps of the grand stair, climbing +Y from a foot at the origin: long ashlar treads with a pale nosing,
    dark risers, and two brass-topped handrails splitting it into three lanes"""
    p = FSPiece(name)
    r = random.Random(seed)
    W = GRAND_W
    for i in range(6):
        top = (i + 1) * GRAND_RISE
        y0 = i * GRAND_RUN
        slabs(p, r, "Stone", -W / 2, W / 2, y0 + GRAND_RUN / 2 + 0.02, GRAND_RUN - 0.04, top, 0.3, wmin=3.6, wmax=6.4, bevel=0.06)
        p.box("BasaltLight", (W - 0.1, 0.2, 0.12), (0, y0 + 0.1, top - 0.03))
        p.box("StoneDark", (W, GRAND_RUN, top - 0.28 + 1.2), (0, y0 + GRAND_RUN / 2, (top - 0.28 - 1.2) / 2))
        p.solid((W, GRAND_RUN, top + 1.2), (0, y0 + GRAND_RUN / 2, (top - 1.2) / 2))
    run = 6 * GRAND_RUN
    for x in (-W / 6, W / 6):
        tops = []
        for y in (0.45, run / 2, run - 0.45):
            step = min(5, int(y / GRAND_RUN))
            z0 = (step + 1) * GRAND_RISE
            p.box("StoneDark", (0.7, 0.7, 0.5), (x, y, z0 + 0.25), bevel=0.1)
            p.box("Iron", (0.26, 0.26, 2.0), (x, y, z0 + 1.45))
            tops.append(Vector((x, y, z0 + 2.35)))
            p.solid((0.6, 0.6, 2.5), (x, y, z0 + 1.25))
        p.beam("Iron", tops[0] - Vector((0, 0.45, GRAND_RISE * 0.3)), tops[-1] + Vector((0, 0.45, GRAND_RISE * 0.3)), 0.22, 0.18)
        p.beam("Brass", tops[0] - Vector((0, 0.45, GRAND_RISE * 0.3 - 0.14)), tops[-1] + Vector((0, 0.45, GRAND_RISE * 0.3 + 0.14)), 0.16, 0.08)
    return p


def grand_landing(name, seed, depth=12.4):
    """flat paving for half a landing of the grand stair, extending +Y from the origin; big flags with a border course"""
    p = FSPiece(name)
    r = random.Random(seed)
    W = GRAND_W
    y = 0.0
    while y < depth - 0.05:
        d = min(r.uniform(2.2, 3.4), depth - y)
        if depth - y - d < 1.0:
            d = depth - y
        slabs(p, r, "Stone", -W / 2 + 1.2, W / 2 - 1.2, y + d / 2, d, 0.0, 0.3, wmin=3.0, wmax=5.6, bevel=0.06)
        y += d
    for s in (-1, 1):
        p.box("BasaltLight", (1.2, depth - 0.05, 0.32), (s * (W / 2 - 0.6), depth / 2, -0.15), bevel=0.06)
    p.box("StoneDark", (W, depth, 2.4), (0, depth / 2, -1.5))
    p.solid((W, depth, 2.4), (0, depth / 2, -1.2))
    return p


def ember_tree(name, seed, height):
    """a charred volcanic tree with ember-red foliage clumps"""
    p = FSPiece(name)
    r = random.Random(seed)
    lean = Vector((r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.6), 0))
    trunk = [Vector((0, 0, -0.8)), Vector((0, 0, height * 0.3)) + lean * 0.3, Vector((0, 0, height * 0.6)) + lean * 0.8, Vector((0, 0, height * 0.85)) + lean]
    p.tube("Bark", trunk, [0.8, 0.6, 0.45, 0.28], 9)
    for k in range(4):
        a = k / 4 * math.tau + r.uniform(-0.4, 0.4)
        p.tube("Bark", [Vector((0, 0, 0)), Vector((math.cos(a) * 1.4, math.sin(a) * 1.4, -0.5))], [0.45, 0.15], 6)
    clumps = []
    for i in range(10):
        a = i / 10 * math.tau * 1.6 + r.uniform(-0.3, 0.3)
        start = trunk[1 + i % 3]
        out = Vector((math.cos(a), math.sin(a), 0))
        tip = start + out * height * r.uniform(0.22, 0.42) + Vector((0, 0, height * r.uniform(0.08, 0.28)))
        p.tube("Bark", [start, start.lerp(tip, 0.5) + Vector((0, 0, 0.4)), tip], [0.26, 0.16, 0.06], 6)
        clumps.append(tip)
    clumps.append(trunk[3] + Vector((0, 0, 0.6)))
    clumps.append(trunk[3] + lean * 0.4 + Vector((0, 0, 1.6)))
    # dense crowns: many overlapping cards per clump so the canopy reads as a mass, not single leaves
    for c in clumps:
        for k in range(12):
            d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 0.6))).normalized() * r.uniform(0.2, 2.0)
            size = r.uniform(2.2, 3.2)
            p.card("Blossom" if k % 4 else "LeavesFine", c + d, size, size, r.uniform(0, math.tau), r.uniform(-1.2, 0.4))
    for k in range(8):
        c = clumps[k % len(clumps)]
        p.box("Ember", (0.18, 0.18, 0.18), c + Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-0.8, 0.4))), rz=r.uniform(0, 3))
    p.solid((1.2, 1.2, height * 0.6), (0, 0, height * 0.3))
    return p


def vent(name, seed):
    """a steaming fumarole: a ring of broken basalt round a glowing throat"""
    p = FSPiece(name)
    r = random.Random(seed)
    for k in range(11):
        a = k / 11 * math.tau + r.uniform(-0.15, 0.15)
        d = r.uniform(1.6, 2.2)
        p.box("Basalt", (r.uniform(0.9, 1.6), r.uniform(0.8, 1.3), r.uniform(0.6, 1.5)), (math.cos(a) * d, math.sin(a) * d, 0.3),
              rz=a + r.uniform(-0.3, 0.3), rx=r.uniform(-0.3, 0.3), bevel=0.18, jitter=0.12, rng=r)
    for k in range(6):
        a = r.uniform(0, math.tau)
        p.box("Ash", (r.uniform(0.8, 1.5), r.uniform(0.8, 1.5), 0.25), (math.cos(a) * 3.0, math.sin(a) * 3.0, 0.05), rz=r.uniform(0, 3), bevel=0.1)
    p.tube("Magma", [(0, 0, -0.4), (0, 0, 0.05)], [1.1, 0.9], 10)
    p.tube("Coals", [(0, 0, 0.05), (0, 0, 0.2)], [1.3, 1.2], 10)
    p.smoke.append((0, 0, 0.8))
    p.lights.append((0, 0, 1.0))
    p.solid((4.4, 4.4, 1.0), (0, 0, 0.3))
    return p


def scree(name, seed, radius):
    """a fan of broken basalt rubble"""
    p = FSPiece(name)
    r = random.Random(seed)
    for k in range(int(radius * radius * 2.2)):
        a = r.uniform(0, math.tau)
        d = radius * math.sqrt(r.random())
        s = r.uniform(0.35, 1.1) * (1.2 - d / radius * 0.6)
        p.box("Basalt" if k % 3 else "BasaltLight", (s * r.uniform(0.8, 1.5), s, s * r.uniform(0.5, 0.9)),
              (math.cos(a) * d, math.sin(a) * d, s * 0.25 + (radius - d) * 0.12), rz=r.uniform(0, 3), rx=r.uniform(-0.5, 0.5), bevel=0.1, jitter=0.08, rng=r)
    return p


def columns(name, seed, count, hmax):
    """a cluster of hexagonal basalt columns, tallest in the middle"""
    p = FSPiece(name)
    r = random.Random(seed)
    rad = 0.95
    placed = []
    for k in range(count):
        for _ in range(30):
            ring = int(math.sqrt(k) * 1.2)
            a = r.uniform(0, math.tau)
            c = Vector((math.cos(a), math.sin(a), 0)) * ring * rad * 1.7
            if all((c - q).length > rad * 1.72 for q in placed):
                placed.append(c)
                break
    for c in placed:
        h = max(1.0, hmax * (1 - c.length / (rad * 1.7 * (math.sqrt(count) * 1.2 + 1))) * r.uniform(0.7, 1.05))
        p.tube("Basalt", [c - Vector((0, 0, 1.5)), c + Vector((0, 0, h - 0.25))], [rad, rad], 6)
        p.tube("BasaltLight", [c + Vector((0, 0, h - 0.25)), c + Vector((0, 0, h))], [rad * 0.98, rad * 0.9], 6)
        p.solid((rad * 1.7, rad * 1.7, h + 1.5), (c.x, c.y, (h - 1.5) / 2))
    return p


def roadside_shrine(name, seed):
    """small flank shrine: a stepped plinth, a rune tablet and an iron fire bowl"""
    p = FSPiece(name)
    r = random.Random(seed)
    p.box("StoneDark", (4.4, 3.4, 0.5), (0, 0, 0.25), bevel=0.1)
    p.box("Ashlar", (3.6, 2.6, 0.45), (0, 0.2, 0.72), bevel=0.08)
    p.box("Basalt", (1.6, 0.6, 3.2), (0, 0.8, 2.5), bevel=0.15, jitter=0.05, rng=r)
    p.box("Rune", (0.9, 0.08, 1.6), (0, 0.48, 2.6))
    p.box("Ashlar", (2.0, 0.8, 0.3), (0, 0.8, 4.2), bevel=0.06)
    sword(p, (0, 0.2, 0.95), Vector((0, 0, 1)), Vector((1, 0, 0)), 3.2, 0.32)
    for x in (-1.4, 1.4):
        p.tube("Iron", [(x, -0.6, 0.95), (x, -0.6, 1.5), (x, -0.6, 1.9)], [0.12, 0.45, 0.55], 8)
        p.tube("Coals", [(x, -0.6, 1.75), (x, -0.6, 1.85)], [0.48, 0.42], 8)
        p.fires.append((x, -0.6, 2.0))
    p.lights.append((0, -0.6, 2.6))
    p.solid((4.4, 3.4, 1.0), (0, 0, 0.5))
    p.solid((1.8, 0.8, 4.4), (0, 0.8, 2.2))
    return p


def build_streets():
    return [
        flight("FSFlight", 1), rail_stair("FSRailStair"), rail("FSRail"), channel_bridge("FSBridge", 2),
        street_lamp("FSLamp"), wall_lantern("FSWallLantern"), grand_flight("FSGrand", 3), grand_landing("FSGrandLanding", 4),
        ember_tree("FSEmberTree", 5, 13.0), ember_tree("FSEmberTreeB", 6, 9.5), vent("FSVent", 7), scree("FSScree", 8, 4.0),
        columns("FSColumns", 9, 9, 7.0), columns("FSColumnsB", 10, 5, 4.0), roadside_shrine("FSShrine", 11),
    ]
