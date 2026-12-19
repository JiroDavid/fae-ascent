"""Forge homeland kit: dwarven volcano city pieces in the dockside sample style.
Loaded by art/forge_scene.py (preview renders, FBX export, ForgeVibeData.luau).
Blender units, z up, piece origin on the ground, fronts face -Y. Roblox places them at 1.6 studs per unit.
"""
import bpy, bmesh, math, random, os, sys
from mathutils import Vector, Matrix, noise

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "vibe_kit.py")).read())
COLLIDERS = {}
PROPS = {}
exec(open(os.path.join(HERE, "parts", "interiors.py")).read())

# tex "@Name" is a built-in Roblox material, "" is plain colour
MATS.clear()
MATS.update({
    "Stone": ("stone", 9, (128, 112, 108), 0.9),
    "Ashlar": ("stone", 9, (128, 112, 108), 0.9),
    "AshlarDark": ("stone", 9, (110, 99, 98), 0.9),
    "StoneDark": ("stone", 9, (110, 99, 98), 0.9),
    "Cobble": ("cobble", 8, (132, 116, 106), 0.85),
    "Plank": ("plank", 7, (150, 104, 74), 0.75),
    "Timber": ("plank", 5, (120, 86, 66), 0.75),
    "Plaster": ("@Plaster", 0, (140, 100, 72), 0.9),
    "Slate": ("slate", 8, (108, 108, 116), 0.7),
    "SlateRed": ("@Fabric", 0, (140, 38, 30), 0.9),
    "Basalt": ("rock", 12, (84, 80, 92), 0.95),
    "BasaltLight": ("rock", 10, (128, 120, 126), 0.95),
    "Bark": ("bark", 6, (92, 80, 74), 0.95),
    "Moss": ("@Fabric", 0, (110, 42, 32), 1.0),
    "RockFar": ("@Fabric", 0, (58, 48, 66), 1.0),
    "Sail": ("@Fabric", 0, (214, 196, 168), 0.9),
    "Iron": ("@CorrodedMetal", 0, (84, 78, 76), 0.6),
    "Steel": ("@Metal", 0, (176, 178, 186), 0.35),
    "Brass": ("@Metal", 0, (196, 146, 72), 0.4),
    "Gold": ("@Metal", 0, (232, 182, 84), 0.3),
    "Ash": ("@Slate", 0, (44, 40, 42), 1.0),
    "Coals": ("@CrackedLava", 0, (255, 130, 70), 0.8),
    "Cloth": ("@Fabric", 0, (150, 36, 28), 0.9),
    "ClothBlue": ("@Fabric", 0, (40, 74, 150), 0.9),
    "Water": ("@Glass", 0, (40, 70, 78), 0.1),
    "Glow": ("", 0, (255, 150, 60), 0.5),
    "Magma": ("", 0, (255, 96, 24), 0.5),
    "Rune": ("", 0, (170, 110, 255), 0.5),
    "Crystal": ("", 0, (150, 84, 255), 0.3),
})
NEON = {"Glow": 5, "Magma": 9, "Rune": 6, "Crystal": 4}

_vibe_material = material


def material(key):
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    if key in CARDS:
        return _vibe_material(key)
    tex, tile, tint, rough = MATS[key]
    if tex.startswith("@") or tex == "":
        saved = MATS[key]
        MATS[key] = (None, tile, tint, rough)
        m = _vibe_material(key)
        MATS[key] = saved
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        if key in NEON:
            b.inputs["Emission Color"].default_value = [(c / 255) ** 2.2 for c in tint] + [1]
            b.inputs["Emission Strength"].default_value = NEON[key]
        if tex in ("@Metal", "@CorrodedMetal"):
            b.inputs["Metallic"].default_value = 0.85 if tex == "@Metal" else 0.5
        return m
    return _vibe_material(key)


class FPiece(Piece):
    def __init__(self, name):
        super().__init__(name)
        self.fires = []
        self.col = COLLIDERS.setdefault(name, [])
        self.props = PROPS.setdefault(name, [])

    def solid(self, size, pos, rz=0.0, ry=0.0):
        self.col.append(tuple(round(float(v), 4) for v in (*pos, *size, rz, ry)))

    def prop(self, name, x, y, z, rz=0.0):
        self.props.append((name, x, y, z, rz))


def ilantern(p, pos, s=1.0, chain=0.0):
    x, y, z = pos
    p.box("Glow", (0.8 * s, 0.8 * s, 1.1 * s), (x, y, z))
    for dx in (-0.45, 0.45):
        for dy in (-0.45, 0.45):
            p.box("Iron", (0.14 * s, 0.14 * s, 1.25 * s), (x + dx * s, y + dy * s, z))
    p.box("Iron", (1.2 * s, 1.2 * s, 0.18 * s), (x, y, z - 0.65 * s))
    p.box("Iron", (1.3 * s, 1.3 * s, 0.2 * s), (x, y, z + 0.65 * s), bevel=0.05 * s)
    p.box("Iron", (0.7 * s, 0.7 * s, 0.35 * s), (x, y, z + 0.9 * s), bevel=0.08 * s)
    for i in range(int(chain / 0.42)):
        p.box("Iron", (0.26, 0.08, 0.5) if i % 2 else (0.08, 0.26, 0.5), (x, y, z + 1.25 * s + i * 0.42))
    p.lights.append((x, y, z))


# ---------------------------------------------------------------- masonry helpers

def wallrects(L, z0, z1, holes):
    xs = sorted({0.0, L} | {h[0] for h in holes} | {h[1] for h in holes})
    out = []
    for xa, xb in zip(xs, xs[1:]):
        if xb - xa < 1e-3:
            continue
        mid = (xa + xb) / 2
        z = z0
        for c0, c1 in sorted((h[2], h[3]) for h in holes if h[0] <= mid <= h[1]):
            if c0 > z + 1e-3:
                out.append((xa, xb, z, c0))
            z = max(z, c1)
        if z < z1 - 1e-3:
            out.append((xa, xb, z, z1))
    return out


class Wall:
    """straight wall from a to b; for buildings listed counter-clockwise the outside is -n"""

    def __init__(self, a, b):
        self.a = Vector((a[0], a[1], 0))
        d = Vector((b[0], b[1], 0)) - self.a
        self.L = d.length
        self.t = d / self.L
        self.n = Vector((-self.t.y, self.t.x, 0))
        self.ang = math.atan2(d.y, d.x)

    def at(self, u, v=0.0, z=0.0):
        return self.a + self.t * u + self.n * v + Vector((0, 0, z))


def ashlar(p, r, mat, W, z0, z1, thick, holes=(), ch=(1.0, 1.5), bw=(1.6, 3.4), bevel=0.1, collide=True, back=None):
    """coursed blocks along wall W; holes are (u0, u1, z0, z1) openings"""
    bounds = sorted({h[2] for h in holes} | {h[3] for h in holes})
    z = z0
    while z < z1 - 0.05:
        h = min(r.uniform(*ch), z1 - z)
        if z1 - z - h < 0.45:
            h = z1 - z
        for c in bounds:
            if z + 0.2 < c < z + h - 0.01:
                h = c - z
                break
        u = 0.0
        first = True
        while u < W.L - 0.02:
            w = r.uniform(*bw) * (r.uniform(0.35, 0.9) if first else 1.0)
            first = False
            w = min(w, W.L - u)
            if W.L - u - w < 0.5:
                w = W.L - u
            segs = [(u, u + w)]
            for hu0, hu1, hz0, hz1 in holes:
                if z < hz1 - 1e-3 and z + h > hz0 + 1e-3:
                    nxt = []
                    for s0, s1 in segs:
                        if s1 <= hu0 or s0 >= hu1:
                            nxt.append((s0, s1))
                        else:
                            if s0 < hu0:
                                nxt.append((s0, hu0))
                            if s1 > hu1:
                                nxt.append((hu1, s1))
                    segs = nxt
            for s0, s1 in segs:
                if s1 - s0 > 0.25:
                    p.box(mat, (s1 - s0 - 0.07, thick + r.uniform(-0.05, 0.14), h - 0.07),
                          W.at((s0 + s1) / 2, r.uniform(-0.05, 0.05), z + h / 2), rz=W.ang,
                          bevel=min(bevel, (s1 - s0) * 0.2, h * 0.2), jitter=0.035, rng=r)
            u += w
        z += h
    for xa, xb, za, zb in wallrects(W.L, z0, z1, holes):
        if back:
            p.box(back, (xb - xa, thick * 0.7, zb - za), W.at((xa + xb) / 2, 0, (za + zb) / 2), rz=W.ang)
        if collide:
            p.solid((xb - xa, thick + 0.1, zb - za), W.at((xa + xb) / 2, 0, (za + zb) / 2), rz=W.ang)


def opening(p, r, W, u, z0, w, h, mat="StoneDark", pane=None, door=False, hood=True):
    """jambs, sill, heavy lintel and a relieving arch on the outside face of an opening at wall position u"""
    out = -1
    for s in (-1, 1):
        p.box(mat, (0.7, 0.9, h + 0.3), W.at(u + s * (w / 2 + 0.3), out * 0.35, z0 + h / 2), rz=W.ang, bevel=0.1, jitter=0.03, rng=r)
    p.box(mat, (w + 1.9, 1.05, 0.9), W.at(u, out * 0.4, z0 + h + 0.45), rz=W.ang, bevel=0.14, jitter=0.03, rng=r)
    if not door:
        p.box(mat, (w + 1.0, 1.1, 0.35), W.at(u, out * 0.45, z0 - 0.15), rz=W.ang, bevel=0.08)
    if pane:
        p.box(pane, (w, 0.15, h), W.at(u, 0.05, z0 + h / 2), rz=W.ang)
        if not door:
            p.box("Iron", (0.12, 0.25, h), W.at(u, -0.05, z0 + h / 2), rz=W.ang)
            p.box("Iron", (w, 0.25, 0.12), W.at(u, -0.05, z0 + h * 0.55), rz=W.ang)
    if hood:
        n = 7
        rad = w / 2 + 0.9
        base = z0 + h + 0.9
        for k in range(n):
            a = math.pi * (k + 0.5) / n
            x = math.cos(a) * rad
            zz = base + math.sin(a) * rad * 0.62
            tang = math.atan2(math.cos(a) * rad * 0.62, -math.sin(a) * rad)
            p.box(mat, (math.pi * rad / n * 0.9, 0.7, 0.75), W.at(u + x, out * 0.5, zz), rz=W.ang, ry=-tang, bevel=0.08)


def gable(p, mat, fw, fd, z, rise, y=0.0, thick=0.4, ends=(-1, 1)):
    for yy in [y + e * (fd / 2 - thick / 2) for e in ends]:
        v = [(-fw / 2, yy - thick / 2, z), (fw / 2, yy - thick / 2, z), (0, yy - thick / 2, z + rise),
             (-fw / 2, yy + thick / 2, z), (fw / 2, yy + thick / 2, z), (0, yy + thick / 2, z + rise)]
        p.add(mat, v, [[0, 1, 2], [3, 5, 4], [0, 3, 4, 1], [1, 4, 5, 2], [2, 5, 3, 0]])


def big_roof(p, r, mat, w, d, z, rise, slate=(1.6, 2.8), row=1.5, ox=0.0, oy=0.0):
    """gable roof with ridge along Y; slates sized for large buildings"""
    half = w / 2 + 1.0
    slope = math.atan2(rise, half)
    length = math.hypot(half, rise)
    rows = int(length / row) + 1
    for side in (-1, 1):
        for i in range(rows):
            t = (i + 0.5) / rows
            x = side * half * (1 - t)
            zz = z + rise * t
            y = -d / 2 - 1.0
            while y < d / 2 + 0.95:
                s = min(r.uniform(*slate), d / 2 + 1.0 - y)
                p.box(mat, (length / rows * 1.4, s - 0.1, 0.3), (ox + x, oy + y + s / 2, zz + 0.25 + r.uniform(-0.05, 0.08)), ry=side * (slope - 0.06))
                y += s
        p.solid((length, d + 2.0, 0.4), (ox + side * half / 2, oy, z + rise / 2 + 0.2), ry=side * slope)
    p.beam("Iron", (ox, oy - d / 2 - 1.3, z + rise + 0.45), (ox, oy + d / 2 + 1.3, z + rise + 0.45), 0.5)


def spire(p, r, mat, cx, cy, z, rad, height, sides=4, finial=True):
    rows = int(height / 0.9)
    for row in range(rows):
        t = row / rows
        rr = rad * (1 - t) ** 1.1 + 0.15
        n = max(sides, int(rr * 2.6) // sides * sides or sides)
        for k in range(n):
            a = (k + 0.5 * (row % 2)) / n * math.tau + math.pi / sides
            p.box(mat, (math.tau * rr / n + 0.12, 0.3, 1.25), (cx + math.cos(a) * rr, cy + math.sin(a) * rr, z + row * 0.9 + 0.5), rz=a + math.pi / 2, rx=-math.atan2(rad, height) * 1.1)
    if finial:
        p.tube("Iron", [(cx, cy, z + height - 0.5), (cx, cy, z + height + 3.2)], [0.22, 0.1], 6)
        p.box("Gold", (1.4, 0.16, 0.16), (cx, cy, z + height + 1.8))
        p.box("Glow", (0.4, 0.4, 0.4), (cx, cy, z + height + 3.3), rz=0.785)


def sword(p, base, up=Vector((0, 0, 1)), side=Vector((1, 0, 0)), L=10.0, wid=1.0, gem=True):
    """a sword standing on base (point at base) along up; blade width wid"""
    base = Vector(base)
    up = up.normalized()
    side = side.normalized()
    tip = base
    blade_top = base + up * L * 0.72
    p.beam("Steel", tip + up * L * 0.06, blade_top, wid, wid * 0.22)
    p.beam("Steel", tip, tip + up * L * 0.07, wid * 0.45, wid * 0.18)
    p.beam("Gold", blade_top - side * wid * 2.3, blade_top + side * wid * 2.3, wid * 0.5, wid * 0.45)
    p.beam("Timber", blade_top + up * 0.2, blade_top + up * L * 0.2, wid * 0.42, wid * 0.42)
    for k in range(4):
        q = blade_top + up * (L * 0.04 + k * L * 0.045)
        p.beam("Cloth", q, q + up * L * 0.025, wid * 0.5, wid * 0.5)
    p.box("Gold", (wid * 0.8, wid * 0.8, wid * 0.8), blade_top + up * (L * 0.2 + wid * 0.35))
    if gem:
        p.box("Rune", (wid * 0.5, wid * 0.5, wid * 0.5), blade_top + up * L * 0.005 + (side.cross(up)) * wid * 0.18)


# ---------------------------------------------------------------- houses

def forge_house(name, seed, w, d, floors):
    """the enterable vibe house rebuilt in forge stone, with buttresses, a skirt, a smith sign and a second stack"""
    p = house(name, seed, w, d, floors, "Slate")
    p.__class__ = FPiece
    p.fires = []
    p.col = COLLIDERS[name]
    p.props = PROPS.setdefault(name, [])
    r = random.Random(seed * 31 + 5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (w / 2 + 0.25), sy * (d / 2 + 0.25)
            for k, (s, hh) in enumerate(((1.9, 1.8), (1.6, 1.6), (1.3, 1.4))):
                p.box("StoneDark", (s, s, hh), (x, y, -1.0 + sum((1.8, 1.6, 1.4)[:k]) + hh / 2), bevel=0.14, jitter=0.05, rng=r)
            p.solid((1.9, 1.9, 4.8), (x, y, 1.4))
    for (a, b) in (((-w / 2 - 0.4, -d / 2 - 0.4), (w / 2 + 0.4, -d / 2 - 0.4)), ((w / 2 + 0.4, d / 2 + 0.4), (-w / 2 - 0.4, d / 2 + 0.4)),
                   ((w / 2 + 0.4, -d / 2 - 0.4), (w / 2 + 0.4, d / 2 + 0.4)), ((-w / 2 - 0.4, d / 2 + 0.4), (-w / 2 - 0.4, -d / 2 - 0.4))):
        W = Wall(a, b)
        u = 0.0
        while u < W.L - 0.3:
            s = min(r.uniform(1.4, 2.6), W.L - u)
            gap = abs(W.at(u + s / 2).x - (-w / 5)) < 2.2 and a[1] < 0 and b[1] < 0
            if not gap:
                p.box("Stone" if r.random() < 0.6 else "StoneDark", (s - 0.05, 1.3, r.uniform(1.6, 2.6)), W.at(u + s / 2, 0, -1.2 + r.uniform(0, 0.3)), rz=W.ang, bevel=0.15, jitter=0.06, rng=r)
            u += s
    # iron sign over the street, sword for smiths
    sx = w / 2 - 1.2
    p.beam("Iron", (sx, -d / 2 - 0.3, 5.9), (sx, -d / 2 - 3.2, 5.9), 0.2)
    p.beam("Iron", (sx, -d / 2 - 0.3, 4.9), (sx, -d / 2 - 2.2, 5.85), 0.14)
    p.box("Iron", (0.1, 2.2, 1.6), (sx, -d / 2 - 2.2, 4.9), bevel=0.04)
    p.box("Gold" if seed % 2 else "Brass", (0.18, 1.5, 0.22), (sx, -d / 2 - 2.2, 5.0), rx=0.0)
    p.box("Gold" if seed % 2 else "Brass", (0.2, 0.22, 1.1), (sx, -d / 2 - 2.6, 4.9))
    # second chimney on the back wall with an ember mouth
    fw = w + 1.2 - (floors - 1) * 0.2
    z = 5.0 + floors * 4.6
    cx, cy = -fw / 3, d / 2 + 1.0
    k = 0.0
    while k < z + fw * 0.45:
        p.box("StoneDark", (2.1, 1.6, 1.05), (cx + r.uniform(-0.05, 0.05), cy, k + 0.52), bevel=0.14, jitter=0.05, rng=r)
        k += 1.0
    p.box("Stone", (2.6, 2.1, 0.5), (cx, cy, k + 0.25), bevel=0.12)
    p.box("Glow", (1.2, 0.8, 0.2), (cx, cy, k + 0.55))
    p.solid((2.1, 1.6, k), (cx, cy, k / 2))
    p.smoke.append((cx, cy, k + 1.0))
    return p


# ---------------------------------------------------------------- forge buildings

def anvil(p, x, y, z, rz=0.0):
    c, s = math.cos(rz), math.sin(rz)
    def at(a, b, h):
        return (x + a * c - b * s, y + a * s + b * c, z + h)
    p.tube("Bark", [at(0, 0, 0), at(0, 0, 1.6)], [0.85, 0.75], 9)
    p.box("Iron", (1.0, 0.7, 0.5), at(0, 0, 1.85), rz=rz)
    p.box("Iron", (0.6, 0.45, 0.5), at(0, 0, 2.3), rz=rz)
    p.box("Iron", (2.2, 0.8, 0.45), at(0, 0, 2.75), rz=rz, bevel=0.05)
    p.beam("Iron", at(1.1, 0, 2.8), at(1.9, 0, 2.95), 0.4, 0.3)
    p.box("Iron", (0.15, 0.3, 0.12), at(-0.5, 0, 3.05), rz=rz)


def smithy(name, seed):
    p = FPiece(name)
    r = random.Random(seed)
    w, d, H = 18.0, 13.0, 7.0
    p.box("Cobble", (w, d, 0.5), (0, 0, 0.05))
    for i in range(int(w / 2)):
        for j in range(int(d / 2)):
            if r.random() < 0.7:
                p.box("Cobble", (1.9, 1.9, 0.2), (-w / 2 + 1 + i * 2 + r.uniform(-0.05, 0.05), -d / 2 + 1 + j * 2, 0.35), bevel=0.06)
    p.solid((w, d, 0.5), (0, 0, 0.05))
    back = Wall((w / 2, d / 2), (-w / 2, d / 2))
    ashlar(p, r, "Stone", back, 0, H, 1.1)
    left = Wall((-w / 2, d / 2), (-w / 2, -d / 2 + 2))
    ashlar(p, r, "StoneDark", left, 0, 3.2, 1.0)
    # the great hearth against the back wall
    hx = -1.5
    for s in (-1, 1):
        p.box("StoneDark", (1.4, 3.2, 3.6), (hx + s * 2.6, d / 2 - 2.1, 1.8), bevel=0.15, jitter=0.05, rng=r)
    p.box("StoneDark", (6.6, 3.4, 1.3), (hx, d / 2 - 2.1, 4.2), bevel=0.15, jitter=0.05, rng=r)
    p.box("Stone", (3.8, 2.8, 1.2), (hx, d / 2 - 2.0, 0.6), bevel=0.1)
    p.box("Coals", (3.4, 2.4, 0.3), (hx, d / 2 - 2.0, 1.32))
    for k in range(5):
        p.box("Glow", (r.uniform(0.4, 0.9), r.uniform(0.4, 0.9), r.uniform(0.3, 0.8)), (hx + r.uniform(-1.3, 1.3), d / 2 - 2.0 + r.uniform(-0.8, 0.8), 1.6), rz=r.uniform(0, 3), ry=r.uniform(-0.4, 0.4))
    p.box("Glow", (3.6, 0.2, 2.2), (hx, d / 2 - 0.6, 2.3))
    p.fires.append((hx, d / 2 - 2.0, 1.8))
    p.lights.append((hx, d / 2 - 3.6, 2.4))
    z = 4.8
    for k, s in enumerate((6.2, 5.2, 4.2, 3.2)):
        p.box("StoneDark", (s, 3.0 - k * 0.3, 1.0), (hx, d / 2 - 1.9 + k * 0.15, z + k + 0.5), bevel=0.14, jitter=0.04, rng=r)
    k = z + 4
    while k < 16.5:
        p.box("StoneDark", (2.6, 2.4, 1.05), (hx + r.uniform(-0.04, 0.04), d / 2 - 1.3, k + 0.52), bevel=0.15, jitter=0.05, rng=r)
        k += 1.0
    p.box("Stone", (3.2, 3.0, 0.5), (hx, d / 2 - 1.3, k + 0.25), bevel=0.12)
    p.box("Glow", (1.6, 1.4, 0.2), (hx, d / 2 - 1.3, k + 0.55))
    p.smoke.append((hx, d / 2 - 1.3, k + 1.2))
    p.solid((6.6, 3.4, 4.8), (hx, d / 2 - 2.1, 2.4))
    p.solid((2.6, 2.4, k - 4.8), (hx, d / 2 - 1.3, (k + 4.8) / 2))
    # bellows beside the hearth
    p.box("Plank", (1.8, 2.6, 0.25), (hx + 4.2, d / 2 - 2.0, 1.6), ry=0.25)
    p.box("Plank", (1.8, 2.6, 0.25), (hx + 4.2, d / 2 - 2.0, 2.4), ry=-0.1)
    p.box("Timber", (1.5, 2.2, 0.8), (hx + 4.2, d / 2 - 2.0, 2.0))
    p.beam("Brass", (hx + 3.3, d / 2 - 2.0, 2.0), (hx + 2.0, d / 2 - 2.0, 1.4), 0.3)
    # posts, beams and an open gable roof
    for x in (-w / 2 + 0.4, -w / 6, w / 6, w / 2 - 0.4):
        for y in (-d / 2 + 0.4, 0.0):
            if x < -w / 2 + 1 and y < -1:
                continue
            p.box("Timber", (0.75, 0.75, H), (x, y, H / 2), bevel=0.08)
            p.box("StoneDark", (1.2, 1.2, 0.9), (x, y, 0.45), bevel=0.12)
            p.solid((0.8, 0.8, H), (x, y, H / 2))
    for y in (-d / 2 + 0.4, 0.0, d / 2 - 0.5):
        p.box("Timber", (w + 0.6, 0.6, 0.6), (0, y, H + 0.2), bevel=0.06)
    for x in (-w / 2 + 0.4, -w / 6, w / 6, w / 2 - 0.4):
        p.box("Timber", (0.5, d, 0.5), (x, 0, H + 0.6))
    rise = w * 0.34
    big_roof(p, r, "Slate", w, d, H + 0.4, rise, slate=(1.2, 2.2), row=1.1)
    gable(p, "Stone", w, d, H + 0.4, rise, ends=(1,), thick=0.9)
    p.solid((w * 0.7, 0.9, rise * 0.5), (0, d / 2 - 0.45, H + 0.4 + rise * 0.25))
    for s in (-1, 1):
        p.beam("Timber", (s * w / 2, -d / 2 + 0.4, H + 0.6), (0, -d / 2 + 0.4, H + 0.4 + rise), 0.5)
    p.box("Timber", (0.5, 0.5, rise - 0.6), (0, -d / 2 + 0.4, H + 0.4 + rise / 2))
    p.beam("Timber", (-w / 4, -d / 2 + 0.4, H + 0.6 + rise / 2), (w / 4, -d / 2 + 0.4, H + 0.6 + rise / 2), 0.4)
    ilantern(p, (w / 2 - 0.4, -d / 2 - 0.2, H - 1.3), 0.7, 0.6)
    ilantern(p, (-w / 2 + 0.4, -d / 2 - 0.2, H - 1.3), 0.7, 0.6)
    # weapon wall on the back stones
    for i in range(5):
        x = 3.0 + i * 1.1
        sword(p, (x, d / 2 - 0.65, 1.5), Vector((0, 0, 1)), Vector((1, 0, 0)), 4.2 + (i % 2) * 0.6, 0.3, gem=(i == 2))
    p.box("Timber", (6.4, 0.3, 0.3), (5.2, d / 2 - 0.6, 3.6))
    p.tube("Cloth", [(7.8, d / 2 - 0.62, 4.4), (7.8, d / 2 - 0.5, 4.4)], [1.0, 0.95], 10)
    p.tube("Gold", [(7.8, d / 2 - 0.7, 4.4), (7.8, d / 2 - 0.62, 4.4)], [0.4, 0.4], 8)
    p.prop("FAnvil", -1.5, -1.0, 0.4, 0.3)
    p.prop("FAnvil", 3.5, 1.5, 0.4, -0.5)
    p.prop("FTrough", -6.0, 0.5, 0.4, math.pi / 2)
    p.prop("FGrind", 6.5, -3.5, 0.4, 0.8)
    p.prop("FCoal", -7.0, 4.5, 0.4, 0.0)
    p.prop("FBench", 5.5, 4.6, 0.4, 0.0)
    return p


def anvil_piece(name):
    p = FPiece(name)
    anvil(p, 0, 0, 0)
    p.solid((2.4, 1.6, 3.2), (0, 0, 1.6))
    return p


def trough(name):
    p = FPiece(name)
    p.box("Timber", (4.0, 1.8, 1.4), (0, 0, 0.7), bevel=0.08)
    p.box("Water", (3.6, 1.4, 0.1), (0, 0, 1.32))
    for x in (-1.6, 1.6):
        p.box("Iron", (0.15, 1.9, 1.5), (x, 0, 0.72))
    p.beam("Iron", (1.2, 0.3, 1.3), (1.8, 0.6, 2.6), 0.08)
    p.solid((4.0, 1.8, 1.4), (0, 0, 0.7))
    return p


def grind(name):
    p = FPiece(name)
    for x in (-0.8, 0.8):
        p.beam("Timber", (x, -0.8, 0), (x, 0, 2.2), 0.25)
        p.beam("Timber", (x, 0.8, 0), (x, 0, 2.2), 0.25)
    p.tube("StoneDark", [(-0.35, 0, 2.2), (0.35, 0, 2.2)], [1.4, 1.4], 14)
    p.beam("Iron", (-1.0, 0, 2.2), (1.4, 0, 2.2), 0.15)
    p.beam("Iron", (1.4, 0, 2.2), (1.4, 0, 1.5), 0.12)
    p.solid((2.0, 2.0, 3.6), (0, 0, 1.8))
    return p


def coal(name):
    p = FPiece(name)
    r = random.Random(7)
    for i in range(14):
        a = r.uniform(0, math.tau)
        d = r.uniform(0, 1.6)
        p.box("Ash", (r.uniform(0.6, 1.2),) * 2 + (r.uniform(0.5, 1.0),), (math.cos(a) * d, math.sin(a) * d, 0.3 + (1.6 - d) * 0.5), rz=r.uniform(0, 3), rx=r.uniform(-0.4, 0.4))
    for i in range(3):
        p.box("Coals", (0.5, 0.5, 0.4), (r.uniform(-0.8, 0.8), r.uniform(-0.8, 0.8), 0.9), rz=r.uniform(0, 3))
    p.box("Timber", (0.2, 0.2, 3.0), (1.6, 0.4, 1.0), ry=0.4)
    p.box("Iron", (0.8, 0.1, 0.9), (2.1, 0.4, 0.1), ry=0.4)
    return p


def bench(name):
    p = FPiece(name)
    p.box("Plank", (4.4, 1.6, 0.3), (0, 0, 1.6), bevel=0.06)
    for x in (-1.9, 1.9):
        for y in (-0.6, 0.6):
            p.box("Timber", (0.25, 0.25, 1.6), (x, y, 0.8))
    p.box("Plank", (4.0, 1.3, 0.12), (0, 0, 0.5))
    for i, (x, m) in enumerate(((-1.4, "Iron"), (-0.6, "Steel"), (0.4, "Iron"), (1.4, "Brass"))):
        p.box(m, (0.6, 0.3, 0.2), (x, 0.1, 1.85), rz=i * 0.4)
    p.beam("Iron", (-0.2, -0.3, 1.85), (0.9, -0.3, 1.85), 0.12)
    p.box("Iron", (0.45, 0.3, 0.3), (1.0, -0.3, 1.85))
    p.solid((4.4, 1.6, 1.75), (0, 0, 0.88))
    return p


def rack(name):
    p = FPiece(name)
    for x in (-2.0, 2.0):
        p.box("Timber", (0.35, 0.35, 3.6), (x, 0, 1.8), bevel=0.05)
    for z in (0.5, 3.2):
        p.box("Timber", (4.6, 0.4, 0.3), (0, 0, z))
    for i in range(6):
        x = -1.6 + i * 0.64
        if i % 3 == 1:
            p.beam("Timber", (x, 0.1, 0.5), (x, 0.1, 3.6), 0.14)
            p.box("Iron", (0.9, 0.1, 0.8), (x + 0.3, 0.1, 3.3))
        else:
            sword(p, (x, 0.1, 0.55), L=3.4, wid=0.24, gem=False)
    p.solid((4.6, 0.8, 3.6), (0, 0, 1.8))
    return p


def foundry(name, seed):
    p = FPiece(name)
    r = random.Random(seed)
    fx, fy = 0.0, 2.0
    z = 0.0
    rows = 0
    while z < 17:
        t = z / 17
        rad = 5.0 * (1 - t) + 3.2 * t
        n = 14
        h = 1.15
        for k in range(n):
            a = (k + 0.5 * (rows % 2)) / n * math.tau
            front = abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2))) < 0.42 and z < 3.4
            if front:
                continue
            p.box("StoneDark" if rows % 4 else "Stone", (math.tau * rad / n - 0.06, 1.4, h - 0.06), (fx + math.cos(a) * rad, fy + math.sin(a) * rad, z + h / 2), rz=a + math.pi / 2, bevel=0.12, jitter=0.04, rng=r)
        if rows % 3 == 2:
            p.tube("Iron", [(fx, fy, z + h - 0.15), (fx, fy, z + h + 0.15)], [rad + 0.78, rad + 0.78], 16)
        z += h
        rows += 1
    p.tube("StoneDark", [(fx, fy, 0), (fx, fy, z)], [4.6, 2.9], 12)
    p.tube("Iron", [(fx, fy, z), (fx, fy, z + 1.2)], [3.6, 3.4], 14)
    p.tube("Magma", [(fx, fy, z + 1.0), (fx, fy, z + 1.3)], [2.6, 2.6], 12)
    p.fires.append((fx, fy, z + 1.4))
    p.smoke.append((fx, fy, z + 2.5))
    p.lights.append((fx, fy, z + 2.0))
    p.solid((7.6, 7.6, z), (fx, fy, z / 2))
    p.solid((7.6, 7.6, z), (fx, fy, z / 2), rz=math.pi / 4)
    # tap hole and the molten run into the casting floor
    p.box("Magma", (2.0, 0.4, 2.4), (fx, fy - 4.6, 1.5))
    p.box("StoneDark", (3.6, 1.5, 0.9), (fx, fy - 4.9, 3.1), bevel=0.12)
    for s in (-1, 1):
        p.box("StoneDark", (0.9, 1.5, 3.0), (fx + s * 1.5, fy - 4.9, 1.5), bevel=0.1)
    p.box("StoneDark", (1.6, 6.0, 0.8), (fx, fy - 8.3, 0.4), bevel=0.1)
    p.box("Magma", (0.8, 6.0, 0.12), (fx, fy - 8.3, 0.82))
    for k in range(4):
        x = fx - 4.5 + k * 3.0
        p.box("Iron", (2.2, 1.4, 0.6), (x, fy - 11.8, 0.3), bevel=0.06)
        p.box("Magma" if k % 2 == 0 else "Coals", (1.7, 0.9, 0.1), (x, fy - 11.8, 0.62))
    p.box("StoneDark", (12.0, 0.8, 0.8), (fx, fy - 11.0, 0.4))
    p.lights.append((fx, fy - 8.0, 1.6))
    p.solid((1.6, 6.0, 0.9), (fx, fy - 8.3, 0.45))
    p.solid((12.0, 2.4, 0.7), (fx, fy - 11.6, 0.35))
    # blowing house with a brass boiler, pipes and a gear wheel
    hx = 8.6
    hw, hd, hh = 7.0, 8.0, 7.0
    for a, b in (((hx - hw / 2, fy - hd / 2), (hx + hw / 2, fy - hd / 2)), ((hx + hw / 2, fy - hd / 2), (hx + hw / 2, fy + hd / 2)),
                 ((hx + hw / 2, fy + hd / 2), (hx - hw / 2, fy + hd / 2)), ((hx - hw / 2, fy + hd / 2), (hx - hw / 2, fy - hd / 2))):
        W = Wall(a, b)
        holes = [(W.L / 2 - 1.0, W.L / 2 + 1.0, 2.5, 4.6)] if a[1] < fy and b[1] < fy else []
        ashlar(p, r, "Stone", W, 0, hh, 0.9, holes)
        for u0, u1, z0, z1 in holes:
            opening(p, r, W, (u0 + u1) / 2, z0, u1 - u0, z1 - z0, pane="Glow")
    big_roof(p, r, "Slate", hw, hd, hh, 3.4, slate=(1.1, 2.0), row=1.0, ox=hx, oy=fy)
    p.tube("Brass", [(hx - 1.0, fy - 1.0, hh + 1.0), (hx - 1.0, fy - 1.0, hh + 4.2), (fx + 3.6, fy - 1.0, 15.0)], [0.5, 0.5, 0.5], 10)
    p.tube("Brass", [(hx + 1.2, fy + 1.4, hh + 0.8), (hx + 1.2, fy + 1.4, hh + 5.6)], [0.75, 0.6], 10)
    p.tube("Iron", [(hx + 1.2, fy + 1.4, hh + 5.6), (hx + 1.2, fy + 1.4, hh + 6.0)], [0.85, 0.85], 10)
    p.smoke.append((hx + 1.2, fy + 1.4, hh + 6.4))
    gx, gy, gz = hx + hw / 2 + 0.35, fy - 1.2, 3.4
    p.tube("Brass", [(gx, gy, gz), (gx + 0.45, gy, gz)], [2.3, 2.3], 18)
    for k in range(12):
        a = k / 12 * math.tau
        p.box("Brass", (0.5, 0.7, 0.7), (gx + 0.22, gy + math.cos(a) * 2.5, gz + math.sin(a) * 2.5), rx=a)
    p.tube("Iron", [(gx - 0.1, gy, gz), (gx + 0.7, gy, gz)], [0.5, 0.5], 8)
    p.tube("Brass", [(gx, gy + 3.0, gz - 1.4), (gx + 0.4, gy + 3.0, gz - 1.4)], [1.2, 1.2], 12)
    return p


def boiler(name):
    p = FPiece(name)
    r = random.Random(11)
    p.box("StoneDark", (7.0, 4.0, 1.0), (0, 0, 0.5), bevel=0.12)
    p.tube("Brass", [(-2.8, 0, 2.6), (-2.6, 0, 2.6), (2.6, 0, 2.6), (2.8, 0, 2.6)], [1.4, 1.7, 1.7, 1.4], 16)
    for x in (-1.8, 0, 1.8):
        p.tube("Iron", [(x - 0.1, 0, 2.6), (x + 0.1, 0, 2.6)], [1.8, 1.8], 16)
    for x in (-2.0, 2.0):
        p.box("Iron", (0.5, 3.0, 1.4), (x, 0, 1.4))
    p.tube("Iron", [(1.2, 0, 4.0), (1.2, 0, 8.5)], [0.6, 0.45], 10)
    p.smoke.append((1.2, 0, 9.0))
    p.tube("Brass", [(-1.4, 0, 4.0), (-1.4, 0, 5.2), (-1.4, -1.8, 5.8), (-1.4, -2.4, 1.0)], [0.3, 0.3, 0.3, 0.3], 8)
    p.tube("Steel", [(0, -1.7, 3.4), (0, -1.95, 3.4)], [0.5, 0.5], 12)
    p.box("Glow", (0.9, 0.1, 0.5), (-0.4, -1.72, 1.6))
    p.box("Iron", (1.4, 0.2, 0.9), (-0.4, -1.65, 1.6))
    gx = 3.6
    p.tube("Brass", [(gx, 0, 2.6), (gx + 0.3, 0, 2.6)], [1.6, 1.6], 16)
    for k in range(10):
        a = k / 10 * math.tau
        p.box("Brass", (0.3, 0.5, 0.5), (gx + 0.15, math.cos(a) * 1.75, 2.6 + math.sin(a) * 1.75), rx=a)
    p.solid((7.0, 4.0, 4.4), (0, 0, 2.2))
    return p


def tower(name, seed, w=8.0, height=26.0, roof="Slate"):
    p = FPiece(name)
    r = random.Random(seed)
    corners = [(-w / 2, -w / 2), (w / 2, -w / 2), (w / 2, w / 2), (-w / 2, w / 2)]
    for i in range(4):
        W = Wall(corners[i], corners[(i + 1) % 4])
        holes = []
        for z0 in (5.0, 11.0, 17.0):
            if z0 + 3 < height - 4:
                holes.append((W.L / 2 - 0.7, W.L / 2 + 0.7, z0, z0 + 2.4))
        if i == 0:
            holes.append((W.L / 2 - 1.6, W.L / 2 + 1.6, 0.0, 4.6))
        ashlar(p, r, "StoneDark" if i % 2 else "Stone", W, -2.0, height, 1.2, holes, ch=(1.1, 1.6), bw=(1.8, 3.2))
        for u0, u1, z0, z1 in holes:
            opening(p, r, W, (u0 + u1) / 2, z0, u1 - u0, z1 - z0, pane="Glow" if z0 > 0 else "Plank", door=z0 <= 0, hood=z0 <= 0 or r.random() < 0.5)
        for k in range(int(W.L / 1.6)):
            u = 0.8 + k * 1.6
            p.box("StoneDark", (0.9, 1.4, 1.2), W.at(u, -0.9, height + 0.4), rz=W.ang, bevel=0.1)
        for k in range(int(W.L / 2.2) + 1):
            u = 0.4 + k * 2.2
            if u < W.L:
                p.box("Stone", (1.2, 1.4, 1.5), W.at(u, -0.95, height + 1.7), rz=W.ang, bevel=0.12, jitter=0.04, rng=r)
        p.box("StoneDark", (W.L + 1.8, 1.8, 0.8), W.at(W.L / 2, -0.9, height - 0.3), rz=W.ang, bevel=0.12)
    p.box("Timber", (w - 1.4, w - 1.4, 0.4), (0, 0, height - 0.2))
    p.box("Plank", (w - 1.6, w - 1.6, 0.4), (0, 0, 0.1))
    p.solid((3.2, 0.4, 4.6), (0, -w / 2, 2.3))
    spire(p, r, roof, 0, 0, height + 0.8, w * 0.55, w * 1.4, sides=4)
    ilantern(p, (1.6 + 0.2, -w / 2 - 1.2, 4.0), 0.8)
    p.beam("Iron", (1.8, -w / 2 - 0.4, 5.3), (1.8, -w / 2 - 1.2, 5.3), 0.15)
    return p


def chimney(name, seed):
    p = FPiece(name)
    r = random.Random(seed)
    for a, b in (((-3, -3), (3, -3)), ((3, -3), (3, 3)), ((3, 3), (-3, 3)), ((-3, 3), (-3, -3))):
        W = Wall(a, b)
        holes = [(2.0, 4.0, 0.0, 2.6)] if a[1] < 0 and b[1] < 0 else []
        ashlar(p, r, "StoneDark", W, -2, 5.0, 1.0, holes)
        p.box("Stone", (W.L + 1.2, 1.5, 0.6), W.at(W.L / 2, -0.25, 5.2), rz=W.ang, bevel=0.1)
    p.box("Glow", (1.8, 0.2, 2.2), (0, -2.6, 1.2))
    p.box("Coals", (1.6, 1.4, 0.3), (0, -2.0, 0.2))
    p.lights.append((0, -3.6, 1.5))
    z = 5.4
    rows = 0
    while z < 36:
        t = (z - 5.4) / 31
        rad = 2.3 * (1 - t) + 1.6 * t
        n = 10
        for k in range(n):
            a = (k + 0.5 * (rows % 2)) / n * math.tau
            p.box("Stone" if rows % 6 else "StoneDark", (math.tau * rad / n - 0.04, 0.9, 0.95), (math.cos(a) * rad, math.sin(a) * rad, z + 0.5), rz=a + math.pi / 2, bevel=0.08)
        if rows % 7 == 3:
            p.tube("Iron", [(0, 0, z + 0.3), (0, 0, z + 0.7)], [rad + 0.5, rad + 0.5], 12)
        z += 1.0
        rows += 1
    p.tube("StoneDark", [(0, 0, 5), (0, 0, z)], [2.0, 1.3], 10)
    p.tube("Iron", [(0, 0, z), (0, 0, z + 0.9)], [2.3, 2.3], 12)
    p.tube("Glow", [(0, 0, z + 0.6), (0, 0, z + 1.0)], [1.4, 1.4], 10)
    p.smoke.append((0, 0, z + 1.6))
    p.solid((6.6, 6.6, 7.4), (0, 0, 1.7))
    p.solid((4.2, 4.2, z - 5), (0, 0, (z + 5) / 2))
    return p


def hall(name, seed):
    """great forge hall, enterable: nave with columns, long tables, throne dais and hearth"""
    p = FPiece(name)
    r = random.Random(seed)
    w, d, H = 26.0, 44.0, 18.0
    door_w, door_h = 6.0, 10.5
    corners = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    mats = ["Ashlar", "Stone", "Ashlar", "Stone"]
    walls = []
    for i in range(4):
        W = Wall(corners[i], corners[(i + 1) % 4])
        walls.append(W)
        holes = []
        if i == 0:
            holes.append((W.L / 2 - door_w / 2, W.L / 2 + door_w / 2, 0.0, door_h))
            holes.append((W.L / 2 - 1.6, W.L / 2 + 1.6, 12.5, 16.0))
        elif i in (1, 3):
            for k in range(5):
                u = 6.5 + k * 7.6
                holes.append((u - 1.1, u + 1.1, 5.0, 12.5))
        ashlar(p, r, mats[i], W, -1.5, H, 1.6, holes, ch=(1.4, 2.0), bw=(2.6, 4.2), back="StoneDark")
        for u0, u1, z0, z1 in holes:
            if z0 <= 0:
                opening(p, r, W, (u0 + u1) / 2, z0, u1 - u0, z1 - z0, mat="StoneDark", door=True)
            else:
                opening(p, r, W, (u0 + u1) / 2, z0, u1 - u0, z1 - z0, mat="StoneDark", pane="Glow", hood=True)
        if i in (1, 3):
            for k in range(6):
                u = 2.7 + k * 7.6
                for j, (s, hh) in enumerate(((2.6, 6.0), (2.2, 6.0), (1.8, 5.0))):
                    p.box("StoneDark", (s, s, hh), W.at(u, -1.0 - s / 2 + 0.3, -1.5 + sum((6.0, 6.0, 5.0)[:j]) + hh / 2), rz=W.ang, bevel=0.15, jitter=0.05, rng=r)
                p.solid((2.6, 2.6, 17.0), W.at(u, -2.0, 7.0), rz=W.ang)
        p.box("StoneDark", (W.L + 2.4, 2.4, 1.0), W.at(W.L / 2, -0.4, H + 0.2), rz=W.ang, bevel=0.15)
    gable(p, "Ashlar", w, d, H + 0.6, w * 0.7, thick=1.6)
    big_roof(p, r, "Slate", w, d, H + 0.6, w * 0.7)
    for y in (-d / 2 + 0.8, d / 2 - 0.8):
        p.solid((w * 0.7, 1.6, w * 0.35 * 0.8), (0, y, H + 0.6 + w * 0.35 * 0.4))
    # front towers with spires
    for s in (-1, 1):
        tx, ty, tw = s * (w / 2 + 1.5), -d / 2 + 2.5, 7.0
        cs = [(tx - tw / 2, ty - tw / 2), (tx + tw / 2, ty - tw / 2), (tx + tw / 2, ty + tw / 2), (tx - tw / 2, ty + tw / 2)]
        for i in range(4):
            W = Wall(cs[i], cs[(i + 1) % 4])
            holes = [(W.L / 2 - 0.6, W.L / 2 + 0.6, z0, z0 + 2.6) for z0 in (8.0, 15.0, 22.0)]
            ashlar(p, r, "AshlarDark", W, -1.5, 28.0, 1.3, holes, ch=(1.8, 2.5), bw=(2.8, 4.2))
            for u0, u1, z0, z1 in holes:
                p.box("Glow", (u1 - u0, 0.2, z1 - z0), W.at((u0 + u1) / 2, 0.1, (z0 + z1) / 2), rz=W.ang)
            for k in range(4):
                p.box("Stone", (1.3, 1.6, 1.5), W.at(0.6 + k * 2.0, -0.1, 28.75), rz=W.ang, bevel=0.12)
        p.solid((tw, tw, 29.5), (tx, ty, 13.25))
        spire(p, r, "Slate", tx, ty, 28.0, tw * 0.62, 14.0, sides=8)
        p.box("StoneDark", (tw + 1.6, tw + 1.6, 1.0), (tx, ty, 28.0), bevel=0.15)
    # the great sword over the door and the rune rose window
    sword(p, (0, -d / 2 - 1.15, 11.4), Vector((0, 0, 1)), Vector((1, 0, 0)), 8.0, 0.8, gem=True)
    for k in range(10):
        a = k / 10 * math.tau
        p.box("Rune", (0.5, 0.2, 0.5), (math.cos(a) * 2.3, -d / 2 - 0.85, 14.25 + math.sin(a) * 2.3), ry=-a)
    # steps up to the door
    for k in range(3):
        p.box("Cobble", (door_w + 5 - k * 1.2, 1.6, 0.5), (0, -d / 2 - 2.6 + k * 1.0, -0.75 + k * 0.5), bevel=0.1, jitter=0.03, rng=r)
        p.solid((door_w + 5 - k * 1.2, 1.6, 0.5), (0, -d / 2 - 2.6 + k * 1.0, -0.75 + k * 0.5))
    p.box("Timber", (2.4, 0.4, door_h - 0.3), (-door_w / 2 - 0.7, -d / 2 + 2.0, door_h / 2), rz=1.1)
    p.box("Timber", (2.4, 0.4, door_h - 0.3), (door_w / 2 + 0.7, -d / 2 + 2.0, door_h / 2), rz=-1.1)
    # interior
    ix, iy = w / 2 - 0.8, d / 2 - 0.8
    for i in range(int(2 * ix / 2.4)):
        for j in range(int(2 * iy / 2.4)):
            p.box("Cobble", (2.34, 2.34, 0.3), (-ix + 1.2 + i * 2.4, -iy + 1.2 + j * 2.4, 0.15 + r.uniform(-0.02, 0.02)), bevel=0.05)
    p.box("StoneDark", (2 * ix, 2 * iy, 0.2), (0, 0, 0.0))
    p.solid((2 * ix, 2 * iy, 0.3), (0, 0, 0.15))
    p.box("Cloth", (4.0, 2 * iy - 10, 0.06), (0, -2.0, 0.33))
    for s in (-1, 1):
        for k in range(5):
            y = -iy + 6.5 + k * 7.6
            x = s * 6.2
            p.tube("StoneDark", [(x, y, 0.3), (x, y, 1.0), (x, y, 13.5), (x, y, 14.4)], [1.2, 0.95, 0.85, 1.3], 8)
            p.box("Stone", (2.6, 2.6, 0.6), (x, y, 0.5), bevel=0.12)
            p.solid((1.9, 1.9, 14.0), (x, y, 7.3))
            if k < 4:
                p.box("Cloth" if (k + (s > 0)) % 2 else "ClothBlue", (2.4, 0.12, 4.2), (x, y + 3.8, 9.5))
                p.box("Gold", (2.6, 0.25, 0.25), (x, y + 3.8, 11.7))
        for k in range(5):
            y = -iy + 6.5 + k * 7.6
            p.beam("Timber", (s * 6.2, y, 14.2), (s * ix, y, H - 0.6), 0.6)
    for k in range(5):
        y = -iy + 6.5 + k * 7.6
        p.beam("Timber", (-ix, y, H - 0.4), (ix, y, H - 0.4), 0.8)
    for s in (-1, 1):
        x = s * 9.9
        p.box("Plank", (2.4, 22.0, 0.25), (x, -3.0, 1.5), bevel=0.06)
        for y in (-12.5, -3.0, 6.5):
            for xx in (-0.8, 0.8):
                p.box("Timber", (0.3, 0.3, 1.4), (x + xx, y, 0.95))
        p.solid((2.4, 22.0, 1.4), (x, -3.0, 0.95))
        for xx in (-1.7, 1.7):
            p.box("Plank", (0.9, 22.0, 0.22), (x + xx, -3.0, 1.05), bevel=0.04)
            p.box("Timber", (0.5, 22.0, 0.7), (x + xx, -3.0, 0.65))
            p.solid((0.9, 22.0, 0.8), (x + xx, -3.0, 0.7))
        for k in range(7):
            y = -13.0 + k * 3.4 + r.uniform(-0.4, 0.4)
            p.tube("Brass", [(x + r.uniform(-0.6, 0.6), y, 1.62), (x, y, 2.1)], [0.2, 0.25], 8)
            p.tube("Plank", [(x - 0.4, y + 1.2, 1.62), (x - 0.4, y + 1.2, 1.75)], [0.5, 0.55], 10)
    # dais, throne and the forge hearth behind it
    p.box("StoneDark", (14.0, 7.0, 1.2), (0, iy - 3.5, 0.6), bevel=0.15)
    p.box("Cobble", (10.0, 5.0, 0.6), (0, iy - 3.0, 1.5), bevel=0.12)
    p.solid((14.0, 7.0, 1.2), (0, iy - 3.5, 0.6))
    p.solid((10.0, 5.0, 0.6), (0, iy - 3.0, 1.5))
    for k in range(2):
        p.box("Cobble", (6.0, 1.0, 0.6), (0, iy - 7.4 + k * 0.9, 0.3 + k * 0.6), bevel=0.08)
        p.solid((6.0, 1.0, 0.6), (0, iy - 7.4 + k * 0.9, 0.3 + k * 0.6))
    ty = iy - 2.6
    p.box("Iron", (3.2, 2.4, 1.6), (0, ty, 2.6), bevel=0.1)
    p.box("Iron", (3.4, 0.6, 5.5), (0, ty + 1.0, 4.5), bevel=0.1)
    for s in (-1, 1):
        p.box("Gold", (0.5, 2.4, 0.4), (s * 1.5, ty, 3.6))
        sword(p, (s * 1.7, ty + 1.1, 2.0), L=6.6, wid=0.35, gem=True)
    p.box("Cloth", (2.6, 1.8, 0.2), (0, ty - 0.2, 3.45))
    p.box("Rune", (0.6, 0.2, 0.6), (0, ty + 0.65, 6.6), ry=0.785)
    p.solid((3.4, 2.6, 2.6), (0, ty, 3.1))
    for s in (-1, 1):
        p.box("StoneDark", (2.0, 2.6, 6.0), (s * 4.8, iy - 0.9, 3.0), bevel=0.15)
    p.box("StoneDark", (11.6, 2.6, 2.0), (0, iy - 0.9, 7.0), bevel=0.15)
    p.box("Coals", (7.0, 1.6, 0.4), (0, iy - 1.0, 1.4))
    p.box("Glow", (7.2, 0.2, 4.0), (0, iy - 0.2, 3.6))
    p.fires.append((0, iy - 1.0, 2.2))
    for x in (-3.0, 0, 3.0):
        p.lights.append((x, iy - 3.0, 3.0))
    for k in range(4):
        y = -iy + 6.5 + k * 9.0
        p.tube("Iron", [(0, y, 12.0), (0, y, 12.3)], [2.4, 2.4], 14)
        p.box("Iron", (0.12, 0.12, H - 12.6), (0, y, (H + 12.0) / 2))
        for a in range(4):
            q = (math.cos(a * 1.57) * 2.3, y + math.sin(a * 1.57) * 2.3, 12.6)
            p.box("Glow", (0.5, 0.5, 0.7), q)
        p.lights.append((0, y, 11.5))
    p.prop("FBrazier", -3.6, -d / 2 + 4.0, 0.3, 0.0)
    p.prop("FBrazier", 3.6, -d / 2 + 4.0, 0.3, 0.0)
    p.prop("FRack", -ix + 0.6, 4.0, 0.3, math.pi / 2)
    p.prop("FRack", ix - 0.6, 4.0, 0.3, -math.pi / 2)
    p.prop("FBrazierLow", -5.5, iy - 5.0, 1.2, 0.0)
    p.prop("FBrazierLow", 5.5, iy - 5.0, 1.2, 0.0)
    return p


def gate(name, seed):
    p = FPiece(name)
    r = random.Random(seed)
    ow, oh, depth = 26.0, 22.0, 10.0
    tw = 10.0
    span = ow + 2 * tw
    for s in (-1, 1):
        cx = s * (ow / 2 + tw / 2)
        cs = [(cx - tw / 2, -depth / 2), (cx + tw / 2, -depth / 2), (cx + tw / 2, depth / 2), (cx - tw / 2, depth / 2)]
        for i in range(4):
            W = Wall(cs[i], cs[(i + 1) % 4])
            holes = [(W.L / 2 - 0.7, W.L / 2 + 0.7, z0, z0 + 3.0) for z0 in (14.0, 24.0)] if i % 2 == 0 else []
            ashlar(p, r, "Ashlar" if s < 0 else "Stone", W, -4.0, 40.0, 1.4, holes, ch=(1.6, 2.4), bw=(2.6, 4.2))
            for u0, u1, z0, z1 in holes:
                opening(p, r, W, (u0 + u1) / 2, z0, u1 - u0, z1 - z0, pane="Glow", hood=False)
            for k in range(int(W.L / 2.4) + 1):
                u = 0.5 + k * 2.4
                if u < W.L:
                    p.box("StoneDark", (1.4, 1.6, 2.0), W.at(u, -0.2, 41.0), rz=W.ang, bevel=0.14, jitter=0.04, rng=r)
            p.box("StoneDark", (W.L + 2.4, 2.4, 1.2), W.at(W.L / 2, -0.5, 39.6), rz=W.ang, bevel=0.15)
            for z in (8.0, 20.0):
                p.box("StoneDark", (W.L + 1.2, 1.8, 0.9), W.at(W.L / 2, -0.25, z), rz=W.ang, bevel=0.12)
        p.solid((tw + 0.4, depth + 0.4, 44.0), (cx, 0, 18.0))
        p.fires.append((cx, -depth / 2 - 0.5, 43.0))
        p.tube("Iron", [(cx, -depth / 2 - 1.2, 41.6), (cx, -depth / 2 - 1.2, 42.4), (cx, -depth / 2 - 1.2, 43.2)], [0.8, 1.6, 1.9], 10)
        p.box("Coals", (2.6, 2.6, 0.4), (cx, -depth / 2 - 1.2, 43.0), rz=0.785)
        p.lights.append((cx, -depth / 2 - 1.2, 44.0))
        p.solid((2.0, 2.0, 3.0), (cx, -depth / 2 - 1.2, 42.0))
    # the arch and the wall above it
    top = 34.0
    for face, mat in ((-1, "StoneDark"), (1, "StoneDark")):
        y = face * (depth / 2)
        n = 15
        for k in range(n):
            a = math.pi * (k + 0.5) / n
            x = math.cos(a) * (ow / 2 + 0.9)
            zz = oh - ow / 2 * 0.62 + math.sin(a) * (ow / 2 + 0.9) * 0.9
            tang = math.atan2(math.cos(a) * 0.9, -math.sin(a))
            p.box(mat, (math.pi * (ow / 2 + 0.9) / n * 0.92, 1.6, 2.0), (x, y, zz), ry=-tang, bevel=0.12)
        p.box("Gold", (2.0, 0.6, 2.6), (0, y + face * 0.4, oh - ow / 2 * 0.62 + (ow / 2 + 0.9) * 0.9 + 0.2), bevel=0.1)
    z = oh - ow / 2 * 0.62
    for k in range(26):
        x = -ow / 2 + (k + 0.5) * ow / 26
        under = z + math.sqrt(max(0, 1 - (x / (ow / 2)) ** 2)) * (ow / 2) * 0.9
        p.box("Ashlar", (ow / 26 + 0.02, depth - 0.2, top - under), (x, 0, (top + under) / 2))
    p.solid((ow, depth, top - oh - 2.0), (0, 0, (top + oh + 2.0) / 2))
    for face in (-1, 1):
        Wf = Wall((-ow / 2, face * depth / 2), (ow / 2, face * depth / 2))
        ashlar(p, r, "Ashlar", Wf, 27.8, top, 1.2, (), ch=(1.6, 2.2), bw=(2.6, 4.0), collide=False)
        for k in range(int(ow / 2.4) + 1):
            u = 0.6 + k * 2.4
            if u < ow:
                p.box("StoneDark", (1.4, 1.6, 2.0), Wf.at(u, 0, top + 1.0), rz=Wf.ang, bevel=0.14, jitter=0.04, rng=r)
        p.box("StoneDark", (ow + 0.4, 2.0, 1.0), Wf.at(ow / 2, 0, top - 0.4), rz=Wf.ang, bevel=0.12)
    # crossed swords and the rune ring over the arch
    for s in (-1, 1):
        sword(p, (s * 4.6, -depth / 2 - 1.3, 26.6), Vector((-s * 0.55, 0, 1)), Vector((1, 0, s * 0.55)), 11.0, 0.9, gem=False)
    for k in range(14):
        a = k / 14 * math.tau
        p.box("Rune", (0.6, 0.25, 0.6), (math.cos(a) * 2.8, -depth / 2 - 1.9, 31.0 + math.sin(a) * 2.8), ry=-a)
    p.tube("StoneDark", [(0, -depth / 2 - 0.3, 31.0), (0, -depth / 2 - 1.7, 31.0)], [2.3, 2.3], 16)
    p.tube("Rune", [(0, -depth / 2 - 1.7, 31.0), (0, -depth / 2 - 1.85, 31.0)], [1.2, 1.2], 12)
    # raised portcullis in its slot
    for k in range(9):
        x = -8.0 + k * 2.0
        p.box("Iron", (0.4, 0.5, 6.0), (x, 0, oh + 1.4))
        p.box("Iron", (0.7, 0.6, 0.9), (x, 0, oh - 1.6))
    for z in (oh - 0.6, oh + 1.9, oh + 4.0):
        p.box("Iron", (17.0, 0.5, 0.4), (0, 0, z))
    for s in (-1, 1):
        p.lights.append((s * (ow / 2 - 1.5), -depth / 2 - 1.0, 9.0))
        ilantern(p, (s * (ow / 2 - 1.2), -depth / 2 - 1.4, 9.0), 1.4)
        p.beam("Iron", (s * (ow / 2 - 1.2), -depth / 2 + 0.2, 10.6), (s * (ow / 2 - 1.2), -depth / 2 - 1.4, 10.6), 0.25)
    return p


def bridge(name, seed, span=40.0, width=11.0):
    p = FPiece(name)
    r = random.Random(seed)
    rad = span / 2
    top = rad * 0.62 + 2.4
    n = 24
    for face in (-1, 1):
        y = face * (width / 2 - 0.6)
        for k in range(n):
            a = math.pi * (k + 0.5) / n
            x = math.cos(a) * rad
            zz = math.sin(a) * rad * 0.62
            tang = math.atan2(math.cos(a) * 0.62, -math.sin(a))
            p.box("StoneDark", (math.pi * rad / n * 0.92, 1.4, 1.7), (x, y, zz), ry=-tang, bevel=0.12)
        Wf = Wall((-rad - 3, y), (rad + 3, y))
        for k in range(int((span + 6) / 0.6)):
            x = -rad - 3 + (k + 0.5) * 0.6
            under = math.sqrt(max(0.0, 1 - (x / rad) ** 2)) * rad * 0.62 + 0.8 if abs(x) < rad else -6
            if top - 0.6 - under > 0.3:
                p.box("Stone", (0.62, 1.2, top - 0.6 - under), (x, y, (top - 0.6 + under) / 2))
    for k in range(n):
        a = math.pi * (k + 0.5) / n
        x = math.cos(a) * rad
        zz = math.sin(a) * rad * 0.62 - 0.6
        tang = math.atan2(math.cos(a) * 0.62, -math.sin(a))
        p.box("StoneDark", (math.pi * rad / n + 0.05, width - 1.6, 0.6), (x, 0, zz), ry=-tang)
    x = -rad - 4
    while x < rad + 3.9:
        s = min(r.uniform(2.0, 3.2), rad + 4 - x)
        p.box("Cobble", (s - 0.08, width, 1.0), (x + s / 2, 0, top - 0.5 + r.uniform(-0.04, 0.04)), bevel=0.12, jitter=0.04, rng=r)
        x += s
    p.solid((span + 8, width, 1.0), (0, 0, top - 0.5))
    for face in (-1, 1):
        y = face * (width / 2 + 0.2)
        x = -rad - 4
        while x < rad + 3.9:
            s = min(r.uniform(1.6, 2.6), rad + 4 - x)
            p.box("Stone", (s - 0.08, 0.9, 1.9), (x + s / 2, y, top + 0.95), bevel=0.12, jitter=0.04, rng=r)
            p.box("StoneDark", (s, 1.2, 0.4), (x + s / 2, y, top + 2.1))
            x += s
        p.solid((span + 8, 0.9, 2.3), (0, y, top + 1.15))
        for x in (-rad - 2, -rad / 2, 0.0, rad / 2, rad + 2):
            p.box("StoneDark", (1.6, 1.6, 3.4), (x, y, top + 1.7), bevel=0.14)
        for x in (-rad / 2, rad / 2):
            p.tube("Iron", [(x, y, top + 3.4), (x, y, top + 7.0)], [0.2, 0.15], 6)
            p.beam("Iron", (x, y, top + 6.8), (x, y - face * 1.2, top + 6.8), 0.15)
            ilantern(p, (x, y - face * 1.2, top + 5.6), 0.8)
    for s in (-1, 1):
        cs = [(s * (rad + 1.0) - 3, -width / 2 - 1), (s * (rad + 1.0) + 3, -width / 2 - 1), (s * (rad + 1.0) + 3, width / 2 + 1), (s * (rad + 1.0) - 3, width / 2 + 1)]
        for i in range(4):
            ashlar(p, r, "AshlarDark", Wall(cs[i], cs[(i + 1) % 4]), -14.0, top - 1.0, 1.2, collide=False, ch=(1.6, 2.4), bw=(2.6, 4.0))
        p.solid((6.0, width + 2, top + 13.0), (s * (rad + 1.0), 0, (top - 1.0 - 14.0) / 2))
    return p


# ---------------------------------------------------------------- stair kit

STEP_RISE, STEP_RUN = 1.097 / 1.6, 2.333 / 1.6


def stairs(name, seed, steps=6, width=12.0):
    """steps climb toward +Y from y = 0; tops at (i + 1) * STEP_RISE"""
    p = FPiece(name)
    r = random.Random(seed)
    for i in range(steps):
        top = (i + 1) * STEP_RISE
        x = -width / 2
        while x < width / 2 - 0.05:
            s = min(r.uniform(2.2, 4.2), width / 2 - x)
            if width / 2 - x - s < 1.0:
                s = width / 2 - x
            mat = "StoneDark" if r.random() < 0.45 else "Cobble"
            p.box(mat, (s - 0.1, STEP_RUN + 0.25, 1.1), (x + s / 2, i * STEP_RUN + STEP_RUN / 2 + 0.1, top - 0.55 + r.uniform(-0.04, 0.02)), rz=r.uniform(-0.012, 0.012), bevel=0.16, jitter=0.04, rng=r)
            if r.random() < 0.18:
                p.box("Glow", (0.12, STEP_RUN * 0.8, 0.12), (x + s - 0.05, i * STEP_RUN + STEP_RUN / 2, top - 0.1))
            x += s
        p.box("StoneDark", (width - 0.2, STEP_RUN, top + 3.0), (0, i * STEP_RUN + STEP_RUN / 2, (top - 1.1 - 3.0) / 2 + 0.0), )
        p.solid((width, STEP_RUN + 0.02, top + 3.1), (0, i * STEP_RUN + STEP_RUN / 2, (top - 3.1) / 2))
    return p


def landing(name, seed, width=12.0, depth=12.0):
    p = FPiece(name)
    r = random.Random(seed)
    y = 0.0
    while y < depth - 0.05:
        s = min(r.uniform(2.0, 3.4), depth - y)
        x = -width / 2
        while x < width / 2 - 0.05:
            w = min(r.uniform(2.0, 3.6), width / 2 - x)
            if width / 2 - x - w < 0.9:
                w = width / 2 - x
            p.box("StoneDark" if r.random() < 0.35 else "Cobble", (w - 0.1, s - 0.1, 0.8), (x + w / 2, y + s / 2, -0.4 + r.uniform(-0.03, 0.02)), bevel=0.14, jitter=0.03, rng=r)
            if r.random() < 0.12:
                p.box("Glow", (w * 0.7, 0.1, 0.1), (x + w / 2, y + s - 0.03, -0.05))
            x += w
        y += s
    p.box("StoneDark", (width - 0.2, depth - 0.2, 3.0), (0, depth / 2, -2.2))
    p.solid((width, depth, 3.6), (0, depth / 2, -1.8))
    return p


def parapet(name, seed, length, rise):
    """side wall for a stair segment of the given length that climbs rise toward +Y"""
    p = FPiece(name)
    r = random.Random(seed)
    k = max(1, round(length / 2.9))
    for i in range(k):
        y0 = i * length / k
        z0 = (i + 0.5) / k * rise
        p.box("Stone", (1.4, length / k - 0.08, 6.9), (0, y0 + length / k / 2, z0 - 0.05), bevel=0.14, jitter=0.05, rng=r)
        p.box("StoneDark", (1.8, length / k + 0.1, 0.5), (0, y0 + length / k / 2, z0 + 3.6), bevel=0.1)
        p.solid((1.4, length / k, 4.0), (0, y0 + length / k / 2, z0 + 1.6))
    return p


# ---------------------------------------------------------------- props and landmarks

def brazier(name, tall=True):
    p = FPiece(name)
    r = random.Random(len(name))
    if tall:
        p.box("StoneDark", (2.6, 2.6, 0.7), (0, 0, 0.35), bevel=0.15)
        p.box("Stone", (1.7, 1.7, 3.4), (0, 0, 2.4), bevel=0.12, jitter=0.03, rng=r)
        p.box("StoneDark", (2.2, 2.2, 0.45), (0, 0, 4.3), bevel=0.12)
        for a in range(4):
            ang = a * math.pi / 2
            p.box("Rune", (0.16, 0.08, 2.0), (math.cos(ang) * 0.88, math.sin(ang) * 0.88, 2.5), rz=ang + math.pi / 2)
        top = 4.5
        p.solid((2.6, 2.6, 4.5), (0, 0, 2.25))
    else:
        for a in range(3):
            ang = a / 3 * math.tau
            p.beam("Iron", (math.cos(ang) * 1.2, math.sin(ang) * 1.2, 0), (math.cos(ang) * 0.4, math.sin(ang) * 0.4, 2.4), 0.16)
        top = 2.3
        p.solid((1.6, 1.6, 2.6), (0, 0, 1.3))
    p.tube("Iron", [(0, 0, top), (0, 0, top + 0.45), (0, 0, top + 1.05)], [0.55, 1.15, 1.45], 10)
    p.tube("Coals", [(0, 0, top + 0.8), (0, 0, top + 1.0)], [1.3, 1.1], 10)
    for k in range(4):
        p.box("Glow", (r.uniform(0.3, 0.6),) * 2 + (r.uniform(0.3, 0.5),), (r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.6), top + 1.15), rz=r.uniform(0, 3), rx=r.uniform(-0.4, 0.4))
    p.fires.append((0, 0, top + 1.2))
    p.lights.append((0, 0, top + 2.2))
    return p


def lamp(name):
    p = FPiece(name)
    p.box("StoneDark", (1.5, 1.5, 0.9), (0, 0, 0.45), bevel=0.14)
    p.tube("Iron", [(0, 0, 0.9), (0, 0, 1.4), (0, 0, 7.2)], [0.42, 0.26, 0.2], 8)
    p.beam("Iron", (0, 0, 7.0), (1.6, 0, 7.0), 0.18)
    p.beam("Iron", (0, 0, 5.8), (1.2, 0, 6.95), 0.12)
    p.box("Iron", (0.5, 0.5, 0.3), (0, 0, 7.3))
    ilantern(p, (1.6, 0, 5.9), 0.75, 0.5)
    p.solid((0.6, 0.6, 7.3), (0, 0, 3.65))
    return p


def cart(name):
    p = FPiece(name)
    r = random.Random(4)
    for y in (-0.75, 0.75):
        p.box("Iron", (7.6, 0.22, 0.3), (0, y, 0.15))
    for k in range(5):
        p.box("Timber", (0.6, 2.4, 0.2), (-3.2 + k * 1.6, 0, 0.0))
    for x in (-1.0, 1.0):
        for y in (-0.8, 0.8):
            p.tube("Iron", [(x, y - 0.1, 0.75), (x, y + 0.1, 0.75)], [0.45, 0.45], 10)
    p.box("Iron", (3.2, 2.2, 0.2), (0, 0, 1.0))
    for (sx, sy, x, y) in ((3.4, 0.15, 0, -1.1), (3.4, 0.15, 0, 1.1), (0.15, 2.2, -1.6, 0), (0.15, 2.2, 1.6, 0)):
        p.box("Plank", (sx, sy, 1.4), (x, y, 1.7))
    for x in (-1.6, 1.6):
        for y in (-1.1, 1.1):
            p.box("Iron", (0.25, 0.25, 1.5), (x, y, 1.7))
    for k in range(9):
        p.box("Ash" if k % 3 else "Coals", (0.6, 0.6, 0.5), (r.uniform(-1.1, 1.1), r.uniform(-0.7, 0.7), 2.3 + r.uniform(0, 0.25)), rz=r.uniform(0, 3), rx=r.uniform(-0.5, 0.5))
    p.box("Crystal", (0.4, 0.4, 0.9), (0.6, 0.2, 2.6), rx=0.4)
    p.solid((3.4, 2.4, 2.5), (0, 0, 1.25))
    return p


def ingots(name):
    p = FPiece(name)
    p.box("Plank", (3.0, 2.2, 0.35), (0, 0, 0.2), bevel=0.05)
    for layer in range(4):
        for k in range(4 - layer // 2):
            m = "Gold" if (k + layer) % 3 == 0 else ("Steel" if layer % 2 else "Iron")
            if layer % 2 == 0:
                p.box(m, (2.4, 0.42, 0.3), (0, -0.75 + k * 0.5, 0.52 + layer * 0.32), bevel=0.05)
            else:
                p.box(m, (0.42, 1.8, 0.3), (-1.0 + k * 0.62, 0, 0.52 + layer * 0.32), bevel=0.05)
    p.solid((3.0, 2.2, 1.7), (0, 0, 0.85))
    return p


def crane(name, seed):
    p = FPiece(name)
    r = random.Random(seed)
    H = 20.0
    for x in (-1.6, 1.6):
        for y in (-1.6, 1.6):
            p.box("Timber", (0.6, 0.6, H), (x, y, H / 2), bevel=0.06)
    for z in range(2, int(H), 4):
        for (a, b) in (((-1.6, -1.6), (1.6, -1.6)), ((1.6, -1.6), (1.6, 1.6)), ((1.6, 1.6), (-1.6, 1.6)), ((-1.6, 1.6), (-1.6, -1.6))):
            p.beam("Timber", (a[0], a[1], z), (b[0], b[1], z + 4), 0.3)
            p.beam("Timber", (a[0], a[1], z), (b[0], b[1], z), 0.35)
    p.box("StoneDark", (5.0, 5.0, 1.4), (0, 0, 0.3), bevel=0.15)
    p.box("Plank", (4.2, 4.2, 0.4), (0, 0, H))
    p.beam("Timber", (-5.0, 0, H + 1.2), (16.0, 0, H + 1.2), 0.8)
    p.beam("Timber", (0, 0, H + 6.0), (15.0, 0, H + 1.6), 0.35)
    p.beam("Timber", (0, 0, H + 6.0), (-5.0, 0, H + 1.6), 0.35)
    p.box("Timber", (0.7, 0.7, 6.0), (0, 0, H + 3.0))
    p.box("StoneDark", (2.6, 2.4, 2.6), (-4.4, 0, H - 0.2), bevel=0.15)
    p.tube("Iron", [(0, -0.4, H + 1.2), (0, 0.4, H + 1.2)], [1.2, 1.2], 12)
    p.box("Iron", (0.1, 0.1, 12.0), (15.0, 0, H - 5.0))
    p.box("Iron", (0.6, 0.6, 0.6), (15.0, 0, H - 11.0))
    p.beam("Iron", (15.0, 0, H - 11.3), (14.4, 0, H - 12.2), 0.15)
    p.box("Plank", (2.6, 2.6, 1.8), (15.0, 0, H - 13.2), bevel=0.06)
    p.solid((5.0, 5.0, H), (0, 0, H / 2))
    return p


def monument(name, seed):
    p = FPiece(name)
    r = random.Random(seed)
    z = 0.0
    for k, (rad, h) in enumerate(((9.0, 1.2), (7.2, 1.2), (5.6, 1.4))):
        n = 8
        for i in range(n):
            a = (i + 0.5) / n * math.tau
            p.box("Stone" if k % 2 else "StoneDark", (math.tau * rad / n + 0.3, rad * 0.55, h), (math.cos(a) * rad * 0.72, math.sin(a) * rad * 0.72, z + h / 2), rz=a + math.pi / 2, bevel=0.15, jitter=0.04, rng=r)
        p.tube("StoneDark", [(0, 0, z), (0, 0, z + h - 0.05)], [rad * 0.9, rad * 0.9], 8)
        p.solid((rad * 1.6, rad * 1.6, h), (0, 0, z + h / 2))
        p.solid((rad * 1.6, rad * 1.6, h), (0, 0, z + h / 2), rz=math.pi / 4)
        z += h
    for i in range(7):
        a = r.uniform(0, math.tau)
        d = r.uniform(0.5, 2.6)
        p.box("Basalt", (r.uniform(1.4, 2.6),) * 2 + (r.uniform(1.2, 2.6),), (math.cos(a) * d, math.sin(a) * d, z + 0.6), rz=r.uniform(0, 3), rx=r.uniform(-0.3, 0.3), ry=r.uniform(-0.3, 0.3), bevel=0.25)
    sword(p, (0, 0, z - 1.0), Vector((0.05, 0.03, 1)), Vector((1, 0, 0)), 26.0, 1.6, gem=True)
    p.solid((3.0, 1.2, 20.0), (0, 0, z + 9.0))
    for i in range(8):
        a = i / 8 * math.tau
        x, y = math.cos(a) * 7.6, math.sin(a) * 7.6
        p.box("Basalt", (1.2, 0.6, 2.6), (x, y, 1.2 + 1.3), rz=a + math.pi / 2, bevel=0.15)
        p.box("Rune", (0.5, 0.1, 1.2), (math.cos(a) * 7.28, math.sin(a) * 7.28, 2.7), rz=a + math.pi / 2)
    p.lights.append((0, -3.0, 5.0))
    p.lights.append((0, 3.0, 5.0))
    return p


def runestone(name, seed):
    p = FPiece(name)
    r = random.Random(seed)
    p.box("StoneDark", (3.4, 3.4, 0.8), (0, 0, 0.4), bevel=0.15)
    p.box("Basalt", (2.0, 1.6, 9.0), (0, 0, 5.2), bevel=0.3, jitter=0.12, rng=r)
    p.box("Basalt", (1.4, 1.1, 1.8), (0, 0, 10.4), rz=0.3, bevel=0.25)
    for k in range(7):
        z = 2.0 + k * 1.15
        w = r.uniform(0.4, 1.1)
        p.box("Rune", (w, 0.1, 0.18), (r.uniform(-0.4, 0.4), -0.82, z))
        if r.random() < 0.6:
            p.box("Rune", (0.16, 0.1, r.uniform(0.4, 0.9)), (r.uniform(-0.6, 0.6), -0.82, z + 0.3))
    p.lights.append((0, -1.6, 5.0))
    p.solid((2.0, 1.6, 10.0), (0, 0, 5.0))
    return p


def banner(name, mat, magic):
    p = FPiece(name)
    p.box("StoneDark", (1.6, 1.6, 0.8), (0, 0, 0.4), bevel=0.14)
    p.tube("Iron", [(0, 0, 0.8), (0, 0, 13.5)], [0.22, 0.16], 8)
    p.box("Gold", (0.5, 0.5, 0.5), (0, 0, 13.7), rz=0.785, ry=0.6)
    p.beam("Iron", (-2.0, 0, 12.6), (2.0, 0, 12.6), 0.16)
    verts, faces = [], []
    for i in range(9):
        z = 12.4 - i * 1.0
        sway = math.sin(i * 0.7) * 0.18
        for k in range(5):
            x = -1.8 + k * 0.9
            verts.append((x, sway + math.sin(k * 1.2 + i) * 0.06, z if i < 8 else z + (0.6 if k in (0, 4) else (-0.6 if k == 2 else 0.0))))
    for i in range(8):
        for k in range(4):
            a = i * 5 + k
            faces.append([a, a + 1, a + 6, a + 5])
    p.add(mat, verts, faces)
    p.add(mat, [(x, y + 0.04, z) for x, y, z in verts], [f[::-1] for f in faces])
    if magic:
        for k in range(8):
            a = k / 8 * math.tau
            p.box("Sail", (0.25, 0.1, 1.4 if k % 2 == 0 else 0.7), (math.sin(a) * 0.0, -0.22, 8.6), ry=a)
        p.box("Rune", (0.5, 0.1, 0.5), (0, -0.25, 8.6), ry=0.785)
    else:
        p.box("Gold", (0.32, 0.1, 4.0), (0, -0.22, 8.2))
        p.box("Gold", (1.6, 0.1, 0.3), (0, -0.22, 9.4))
        p.box("Gold", (0.4, 0.1, 0.4), (0, -0.22, 10.4), ry=0.785)
    p.solid((0.5, 0.5, 13.5), (0, 0, 6.75))
    return p


def wall_section(name, seed, length=12.0, height=5.0):
    p = FPiece(name)
    r = random.Random(seed)
    W = Wall((-length / 2, 0), (length / 2, 0))
    ashlar(p, r, "Stone" if seed % 2 else "StoneDark", W, -3.0, height, 1.8, ch=(1.0, 1.5), bw=(1.6, 3.0))
    p.box("StoneDark", (length + 0.2, 2.3, 0.5), (0, 0, height + 0.2), bevel=0.12)
    for k in range(int(length / 2.4)):
        x = -length / 2 + 1.2 + k * 2.4
        if k % 2 == 0:
            p.box("Stone", (1.5, 1.8, 1.6), (x, 0, height + 1.2), bevel=0.14, jitter=0.04, rng=r)
    p.solid((length, 2.3, 2.0), (0, 0, height + 0.5))
    return p


def stall(name, seed):
    p = FPiece(name)
    r = random.Random(seed)
    for x in (-3.2, 3.2):
        for y in (-2.0, 2.0):
            p.box("Timber", (0.45, 0.45, 6.0 if y > 0 else 5.0), (x, y, 3.0 if y > 0 else 2.5), bevel=0.06)
    for i in range(8):
        p.box("Cloth" if i % 2 else "Sail", (0.95, 5.4, 0.16), (-3.35 + i * 0.95, 0, 5.6), rx=0.18)
    p.box("Plank", (6.6, 1.6, 1.9), (0, -1.6, 0.95), bevel=0.1)
    for k in range(4):
        x = -2.4 + k * 1.6
        if k % 2:
            p.box("Gold" if k == 1 else "Steel", (1.0, 0.4, 0.25), (x, -1.6, 2.05), rz=0.2, bevel=0.04)
            p.box("Iron", (1.0, 0.4, 0.25), (x + 0.1, -1.5, 2.3), rz=-0.1, bevel=0.04)
        else:
            sword(p, (x, -1.9, 1.95), Vector((0.0, 0.25, 1)).normalized(), Vector((1, 0, 0)), 2.8, 0.22, gem=k == 2)
    for x in (-2.0, 2.0):
        p.box("Plank", (1.6, 1.6, 1.6), (x, 1.2, 0.8), rz=r.uniform(-0.3, 0.3), bevel=0.06)
    ilantern(p, (-2.4, -2.5, 4.3), 0.6, 0.4)
    ilantern(p, (2.4, -2.5, 4.3), 0.6, 0.4)
    p.solid((6.6, 1.6, 1.9), (0, -1.6, 0.95))
    for x in (-3.2, 3.2):
        for y in (-2.0, 2.0):
            p.solid((0.5, 0.5, 5.0), (x, y, 2.5))
    return p


def shrine(name, seed):
    """rune shrine: four columns, verdigris dome and a hovering crystal"""
    p = FPiece(name)
    r = random.Random(seed)
    p.box("StoneDark", (11.0, 11.0, 1.0), (0, 0, 0.0), bevel=0.2)
    p.box("Cobble", (9.6, 9.6, 0.5), (0, 0, 0.7), bevel=0.12)
    p.solid((11.0, 11.0, 1.0), (0, 0, 0.0))
    p.solid((9.6, 9.6, 0.5), (0, 0, 0.7))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 3.8, sy * 3.8
            p.box("Stone", (1.6, 1.6, 0.6), (x, y, 1.2), bevel=0.12)
            p.tube("StoneDark", [(x, y, 1.4), (x, y, 7.6)], [0.6, 0.5], 8)
            p.box("Stone", (1.5, 1.5, 0.5), (x, y, 7.9), bevel=0.12)
            p.solid((1.3, 1.3, 7.0), (x, y, 4.5))
    p.box("StoneDark", (10.0, 10.0, 0.9), (0, 0, 8.5), bevel=0.15)
    for row in range(8):
        t = row / 8
        rad = 5.0 * math.cos(t * math.pi / 2) + 0.3
        n = max(6, int(rad * 3.0))
        for k in range(n):
            a = (k + 0.5 * (row % 2)) / n * math.tau
            p.box("Slate", (math.tau * rad / n + 0.1, 0.3, 1.0), (math.cos(a) * rad, math.sin(a) * rad, 9.2 + math.sin(t * math.pi / 2) * 4.0), rz=a + math.pi / 2, rx=-(t * math.pi / 2) - 0.1)
    p.tube("Iron", [(0, 0, 13.0), (0, 0, 15.5)], [0.2, 0.1], 6)
    p.box("Gold", (0.5, 0.5, 0.5), (0, 0, 15.6), rz=0.785, ry=0.6)
    p.box("StoneDark", (2.2, 2.2, 1.6), (0, 0, 1.75), bevel=0.15)
    for k, (s, z) in enumerate(((0.9, 3.9), (0.6, 4.9), (0.35, 5.6))):
        p.box("Crystal", (s * 1.2, s * 1.2, s * 2.2), (0, 0, z), rz=k * 0.6, rx=0.3 * k)
    p.box("Crystal", (0.9, 0.9, 2.4), (0, 0, 3.4), rz=0.785)
    for k in range(8):
        a = k / 8 * math.tau
        p.box("Rune", (0.6, 0.1, 0.12), (math.cos(a) * 1.2, math.sin(a) * 1.2, 2.6), rz=a + math.pi / 2)
    p.lights.append((0, 0, 4.5))
    p.solid((2.2, 2.2, 3.0), (0, 0, 2.0))
    return p


# ---------------------------------------------------------------- rock, crystal, lava, trees

def basalt(name, seed, radius, hmax, count):
    """hexagonal basalt columns packed together, tallest near the middle"""
    p = Piece(name)
    r = random.Random(seed)
    cells = []
    step = 1.75
    for i in range(-8, 9):
        for j in range(-8, 9):
            x = (i + 0.5 * (j % 2)) * step
            y = j * step * 0.866
            d = math.hypot(x, y)
            if d < radius * (0.8 + 0.3 * noise.noise(Vector((x * 0.2, y * 0.2, seed)))):
                cells.append((x, y, d))
    r.shuffle(cells)
    cells = sorted(cells[:count], key=lambda c: c[2])
    for x, y, d in cells:
        rad = step * 0.56 * r.uniform(0.92, 1.0)
        h = max(1.2, hmax * (1 - d / radius) ** 0.8 * r.uniform(0.55, 1.05) + noise.noise(Vector((x * 0.3, y * 0.3, seed + 3))) * 2.0)
        z0 = -4.0
        tilt = r.uniform(-0.25, 0.25)
        pts = []
        for k in range(6):
            a = k / 6 * math.tau + 0.52
            pts.append((x + math.cos(a) * rad, y + math.sin(a) * rad))
        verts = [Vector((px, py, z0)) for px, py in pts]
        verts += [Vector((px, py, h + (px - x) * tilt * 0.4 + (py - y) * tilt * 0.3)) for px, py in pts]
        faces = [[5, 4, 3, 2, 1, 0], [6, 7, 8, 9, 10, 11]]
        for k in range(6):
            n = (k + 1) % 6
            faces.append([k, n, 6 + n, 6 + k])
        p.add("Basalt" if r.random() < 0.7 else "BasaltLight", verts, faces)
        if h > 3 and r.random() < 0.35:
            cut = r.uniform(1.2, h - 0.8)
            p.box("StoneDark", (rad * 1.9, rad * 1.9, 0.12), (x, y, cut), rz=r.uniform(0, 1))
    for k in range(max(1, count // 10)):
        a = r.uniform(0, math.tau)
        d = radius * r.uniform(0.7, 1.0)
        p.box("Magma", (r.uniform(1.0, 2.4), 0.25, 0.2), (math.cos(a) * d, math.sin(a) * d, 0.0), rz=a + math.pi / 2 + r.uniform(-0.4, 0.4))
    return p


def crystals(name, seed, count, size):
    p = Piece(name)
    r = random.Random(seed)
    for k in range(5):
        a = r.uniform(0, math.tau)
        d = r.uniform(0, size * 0.5)
        p.box("Basalt", (size * r.uniform(0.5, 0.9),) * 2 + (size * 0.5,), (math.cos(a) * d, math.sin(a) * d, -0.1), rz=r.uniform(0, 3), rx=r.uniform(-0.3, 0.3), bevel=0.2)
    for k in range(count):
        a = r.uniform(0, math.tau)
        lean = r.uniform(0.1, 0.7) * (k > 0)
        L = size * r.uniform(1.0, 2.6) * (1.4 if k == 0 else 1.0)
        rad = size * r.uniform(0.16, 0.3)
        base = Vector((math.cos(a) * r.uniform(0, size * 0.4), math.sin(a) * r.uniform(0, size * 0.4), 0.0))
        axis = Vector((math.cos(a) * math.sin(lean), math.sin(a) * math.sin(lean), math.cos(lean)))
        side = axis.orthogonal().normalized()
        other = axis.cross(side)
        ring0, ring1 = [], []
        for j in range(6):
            t = j / 6 * math.tau
            off = side * math.cos(t) + other * math.sin(t)
            ring0.append(base + off * rad * 0.8)
            ring1.append(base + axis * L * 0.78 + off * rad)
        tip = base + axis * L
        verts = ring0 + ring1 + [tip]
        faces = [[5, 4, 3, 2, 1, 0]]
        for j in range(6):
            n = (j + 1) % 6
            faces.append([j, n, 6 + n, 6 + j])
            faces.append([6 + j, 6 + n, 12])
        p.add("Crystal", verts, faces)
    p.lights.append((0, 0, size * 1.2))
    return p


def lavafall(name, seed, height=30.0, width=6.0):
    """molten stream down a cliff: glowing core with dark crust edges, curving out at the foot"""
    p = Piece(name)
    r = random.Random(seed)
    rows = 24
    core, crust = [], []
    for i in range(rows + 1):
        t = i / rows
        z = height * (1 - t)
        out = -(t ** 2.2) * height * 0.35 - 0.6
        wob = noise.noise(Vector((t * 4, seed, 0))) * 0.9
        ww = width * (0.55 + 0.45 * t) * (1 + 0.15 * noise.noise(Vector((t * 6, seed, 1))))
        for k in range(5):
            u = (k / 4 - 0.5) * ww
            core.append(Vector((u + wob, out - 0.2 * math.cos((k / 4 - 0.5) * math.pi), z)))
        for k in (0, 1):
            u = (k - 0.5) * (ww + 1.2)
            crust.append(Vector((u + wob, out + 0.15, z)))
    f_core = []
    for i in range(rows):
        for k in range(4):
            a = i * 5 + k
            f_core.append([a, a + 5, a + 6, a + 1])
    p.add("Magma", core, f_core)
    edge_l, edge_r = [], []
    for i in range(rows + 1):
        c0, c4, k0, k1 = core[i * 5], core[i * 5 + 4], crust[i * 2], crust[i * 2 + 1]
        edge_l += [k0, c0 + Vector((0, 0.12, 0))]
        edge_r += [c4 + Vector((0, 0.12, 0)), k1]
    for edge in (edge_l, edge_r):
        fs = [[i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1] for i in range(rows)]
        p.add("Ash", edge, fs)
    for k in range(10):
        t = r.uniform(0, 1)
        z = height * (1 - t)
        p.box("Ash", (r.uniform(0.6, 1.4), 0.4, r.uniform(0.4, 1.0)), (r.uniform(-1.5, 1.5), -(t ** 2.2) * height * 0.35 - 0.7, z), rz=r.uniform(-0.4, 0.4))
    p.smoke.append((0, -height * 0.35 - 1.5, 0.5))
    p.lights.append((0, -height * 0.18, height * 0.5))
    p.lights.append((0, -height * 0.33, 2.0))
    return p


def dead_tree(name, seed, height):
    p = Piece(name)
    r = random.Random(seed)
    pts = [Vector((0, 0, -1.0))]
    for i in range(1, 6):
        pts.append(pts[-1] + Vector((r.uniform(-0.9, 0.9), r.uniform(-0.9, 0.9), height / 5)))
    p.tube("Bark", pts, [height * 0.07, height * 0.055, height * 0.045, height * 0.035, height * 0.025, height * 0.012], 8)
    for i in range(7):
        a = pts[r.randint(2, 4)]
        ang = r.uniform(0, math.tau)
        tip = a + Vector((math.cos(ang) * height * 0.32, math.sin(ang) * height * 0.32, height * r.uniform(0.05, 0.3)))
        mid = a.lerp(tip, 0.5) + Vector((0, 0, height * 0.05))
        p.tube("Bark", [a, mid, tip], [height * 0.022, height * 0.014, height * 0.004], 6)
        for j in range(2):
            twig = tip + Vector((r.uniform(-1, 1) * height * 0.08, r.uniform(-1, 1) * height * 0.08, r.uniform(0.02, 0.1) * height))
            p.tube("Bark", [mid.lerp(tip, 0.6), twig], [height * 0.008, height * 0.002], 5)
    for k in range(3):
        b = pts[0].lerp(pts[1], 0.3)
        ang = k / 3 * math.tau + r.uniform(-0.3, 0.3)
        p.tube("Bark", [b, b + Vector((math.cos(ang) * height * 0.12, math.sin(ang) * height * 0.12, -height * 0.06))], [height * 0.04, height * 0.01], 6)
    return p


def pine(name, seed, height):
    p = Piece(name)
    r = random.Random(seed)
    p.tube("Bark", [(0, 0, -1), (0, 0, height * 0.6), (0, 0, height)], [height * 0.05, height * 0.03, height * 0.008], 7)
    tiers = 6
    for t in range(tiers):
        f = t / tiers
        z = height * (0.22 + 0.72 * f)
        rad = height * 0.3 * (1 - f) + height * 0.05
        n = int(10 * (1 - f)) + 4
        for k in range(n):
            a = k / n * math.tau + r.uniform(-0.2, 0.2) + t
            d = rad * r.uniform(0.35, 0.9)
            s = rad * r.uniform(0.9, 1.3)
            p.card("LeavesFine", (math.cos(a) * d, math.sin(a) * d, z - s * 0.1), s, s * 0.8, a + math.pi / 2, r.uniform(-1.2, -0.5))
    return p


def archway(name, seed, span=12.0, depth=3.0):
    """street arch over a lane with a hanging lantern"""
    p = FPiece(name)
    r = random.Random(seed)
    rad = span / 2
    spring = 7.0
    for sx in (-1, 1):
        x = sx * (rad + 1.2)
        k = 0.0
        while k < spring + rad * 0.7 + 1.0:
            hh = r.uniform(1.0, 1.5)
            p.box("Stone" if r.random() < 0.6 else "StoneDark", (2.4, depth + r.uniform(-0.1, 0.15), hh - 0.06), (x + r.uniform(-0.05, 0.05), 0, k + hh / 2), bevel=0.12, jitter=0.04, rng=r)
            k += hh
        p.box("StoneDark", (3.0, depth + 0.6, 0.8), (x, 0, 0.4), bevel=0.14)
        p.solid((2.4, depth, k), (x, 0, k / 2))
    n = 11
    for i in range(n):
        a = math.pi * (i + 0.5) / n
        x = math.cos(a) * (rad + 0.6)
        zz = spring + math.sin(a) * (rad + 0.6) * 0.7
        tang = math.atan2(math.cos(a) * 0.7, -math.sin(a))
        p.box("StoneDark", (math.pi * (rad + 0.6) / n * 0.92, depth + 0.3, 1.3), (x, 0, zz), ry=-tang, bevel=0.1)
    top = spring + rad * 0.7 + 1.6
    for k in range(16):
        x = -rad - 0.4 + (k + 0.5) * (span + 0.8) / 16
        under = spring + math.sqrt(max(0, 1 - (x / (rad + 0.6)) ** 2)) * (rad + 0.6) * 0.7 + 0.5
        if top - under > 0.2:
            p.box("Stone", ((span + 0.8) / 16 + 0.02, depth - 0.2, top - under), (x, 0, (top + under) / 2))
    p.box("StoneDark", (span + 6.0, depth + 0.8, 0.8), (0, 0, top + 0.4), bevel=0.14)
    for k in range(int((span + 5) / 2.2)):
        if k % 2 == 0:
            p.box("Stone", (1.4, depth + 0.4, 1.2), (-span / 2 - 2.0 + 0.7 + k * 2.2, 0, top + 1.4), bevel=0.12, jitter=0.04, rng=r)
    p.solid((span + 6.0, depth, top - spring - rad * 0.5), (0, 0, (top + spring + rad * 0.5) / 2))
    p.box("Gold", (1.2, 0.3, 1.6), (0, -depth / 2 - 0.2, spring + rad * 0.7 + 0.6), ry=0.0, bevel=0.08)
    p.box("Iron", (0.15, 0.15, 1.6), (0, 0, spring + rad * 0.7 - 1.0))
    ilantern(p, (0, 0, spring + rad * 0.7 - 2.3), 1.0)
    return p


def aqueduct(name, seed, length=16.0):
    """slag aqueduct: a stone channel of molten slag carried on two arches"""
    p = FPiece(name)
    r = random.Random(seed)
    H = 9.0
    for x in (-length / 2 + 1.2, 0.0, length / 2 - 1.2):
        k = -3.0
        while k < H:
            hh = r.uniform(1.0, 1.5)
            p.box("StoneDark", (2.2, 3.0, hh - 0.06), (x, 0, k + hh / 2), bevel=0.12, jitter=0.04, rng=r)
            k += hh
        p.solid((2.2, 3.0, H + 3.0), (x, 0, (H - 3.0) / 2))
    for x0 in (-length / 4, length / 4):
        rad = length / 4 - 1.2
        n = 9
        for i in range(n):
            a = math.pi * (i + 0.5) / n
            p.box("Stone", (math.pi * rad / n * 0.9, 3.1, 0.9), (x0 + math.cos(a) * rad, 0, H - rad - 0.2 + math.sin(a) * rad), ry=-math.atan2(math.cos(a), -math.sin(a)), bevel=0.08)
    p.box("Stone", (length, 3.2, 1.4), (0, 0, H + 0.7), bevel=0.12)
    for s in (-1, 1):
        p.box("StoneDark", (length, 0.7, 1.2), (0, s * 1.3, H + 1.9), bevel=0.1)
    p.box("Magma", (length, 1.9, 0.2), (0, 0, H + 1.9))
    for k in range(5):
        p.box("Ash", (r.uniform(0.8, 2.0), r.uniform(0.5, 1.2), 0.25), (r.uniform(-length / 2 + 1, length / 2 - 1), r.uniform(-0.4, 0.4), H + 2.0), rz=r.uniform(0, 3))
    for x in (-length / 3, length / 3):
        p.lights.append((x, 0, H + 3.0))
    p.smoke.append((0, 0, H + 2.6))
    p.solid((length, 3.2, 3.2), (0, 0, H + 1.6))
    return p


def rail(name, length=8.0):
    p = FPiece(name)
    for x in (-length / 2, 0.0, length / 2):
        p.box("StoneDark", (0.9, 0.9, 3.4), (x, 0, 1.4), bevel=0.1)
        p.box("Iron", (0.6, 0.6, 0.4), (x, 0, 3.3), bevel=0.05)
    for z in (1.5, 2.9):
        p.box("Iron", (length, 0.2, 0.2), (0, 0, z))
    for k in range(int(length / 0.8)):
        x = -length / 2 + 0.4 + k * 0.8
        p.box("Iron", (0.12, 0.12, 1.6), (x, 0, 2.2))
        if k % 2 == 0:
            p.box("Iron", (0.3, 0.1, 0.3), (x, 0, 3.15), ry=0.785)
    p.solid((length + 0.9, 0.9, 3.4), (0, 0, 1.4))
    return p


ALL = None


def build_all():
    return [
        forge_house("FHouseA", 11, 14, 11, 2), forge_house("FHouseB", 12, 11, 9, 1), forge_house("FHouseC", 13, 12, 12, 1),
        forge_house("FHouseD", 14, 16, 11, 2),
        smithy("FSmithy", 1), foundry("FFoundry", 2), hall("FHall", 3), gate("FGate", 4), tower("FTower", 5), chimney("FChimney", 6),
        bridge("FBridge", 7), bridge("FBridgeS", 19, 24.0, 9.0), stairs("FStairs", 8), stairs("FStairsB", 9), landing("FLanding", 10), parapet("FParapet", 11, 6 * STEP_RUN, 6 * STEP_RISE),
        parapet("FParapetFlat", 12, 12.0, 0.0),
        brazier("FBrazier", True), brazier("FBrazierLow", False), lamp("FLamp"), anvil_piece("FAnvil"), trough("FTrough"), grind("FGrind"),
        coal("FCoal"), bench("FBench"), rack("FRack"), boiler("FBoiler"), cart("FCart"), ingots("FIngots"), crane("FCrane", 13),
        monument("FMonument", 14), runestone("FRuneStone", 15), banner("FBannerS", "Cloth", False), banner("FBannerM", "ClothBlue", True),
        wall_section("FWall", 16), stall("FStall", 17), shrine("FShrine", 18),
        basalt("FBasaltA", 1, 9.0, 16.0, 60), basalt("FBasaltB", 2, 6.0, 10.0, 30), basalt("FBasaltC", 3, 4.5, 4.5, 18),
        crystals("FCrystalA", 1, 9, 1.6), crystals("FCrystalB", 2, 5, 1.0),
        archway("FArchway", 21), aqueduct("FAqueduct", 22), rail("FRail"),
        lavafall("FLavaFall", 1), dead_tree("FDeadTree", 1, 16), dead_tree("FDeadTreeB", 2, 11), pine("FPine", 1, 20), pine("FPineB", 2, 14),
    ]
