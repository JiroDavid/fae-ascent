"""Aster tree kit: the city's trees and hedges, built with the Elderwood foliage technique (curving bark tubes that
branch, buttress roots, leaf masses of many alpha cards facing outward, darker inside and lit on top).
1 Blender unit = 1 stud (Studio scales per placement). Species suit a limestone city: street lime, plane, park oak,
Italian cypress, olive-like orchard tree with fruit, clipped standard (topiary ball), weeping willow, clipped hedge.
blender -b --factory-startup --python art/aster_trees.py -- [--render] [--export] [--only A,B]
--render writes art/out/AsterTrees0720e/kit_<n>.png; --export writes art/out/AsterTreeKit.fbx and
src/server/Map/AsterTreeData.luau.
"""
import bpy, sys, os, math, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
exec(open(os.path.join(HERE, "elder_kit.py")).read())

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

MATS.update({
    "BarkLime": ("bark", 6, (118, 96, 76), 0.95),
    "BarkPlane": ("bark", 6, (190, 180, 160), 0.95),
    "BarkOak": ("bark", 6, (104, 84, 66), 0.95),
    "BarkOlive": ("bark", 5, (140, 132, 116), 0.95),
    "BarkDarkA": ("bark", 6, (92, 74, 60), 0.95),
    "Fruit": ("", 0, (222, 138, 69), 0.6),
    "LeafCore": ("", 0, (58, 84, 46), 1.0),
})
# preview tints only; Studio tints the cards itself (AsterTrees.luau)
CARDS.update({"LeavesSun": "leaves", "LeavesSilver": "leaves_fine", "LeavesDark": "leaves_fine"})
CARD_TINT.update({"LeavesSun": (196, 214, 120), "LeavesSilver": (176, 196, 150), "LeavesDark": (90, 132, 82)})

UPV = Vector((0, 0, 1))

# Kit 3 (2026-12-21): flat quads read as paper cards up close, so every leaf card is folded down its middle with the
# outer edges swept back toward the crown, and a share of the outer cards get a second folded card across them, so no
# viewing angle shows a single flat plane or a card edge-on.
FOLD = 0.34
CROSS = {"Leaves": 0.45, "LeavesSun": 0.45, "LeavesFine": 0.3, "LeavesSilver": 0.3, "LeavesGold": 0.45}
_card_rng = random.Random(2112)


def _folded(self, mat, pos, w, h, rz, tilt, roll=0.0):
    m = Matrix.Translation(pos) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(tilt, 4, "X") @ Matrix.Rotation(roll, 4, "Y")
    back = -FOLD * w / 2
    sag = 0.12 * h
    cols = ((-w / 2, back), (0.0, 0.0), (w / 2, back))
    v = []
    for zz, dz in ((-h / 2, sag * 0.5), (h / 2, -sag * 0.2)):
        for xx, yy in cols:
            v.append(m @ Vector((xx, yy - abs(dz) * 0.5, zz)))
    faces = [[0, 1, 4, 3], [1, 2, 5, 4]]
    uvs = [[(0, 0), (0.5, 0), (0.5, 1), (0, 1)], [(0.5, 0), (1, 0), (1, 1), (0.5, 1)]]
    self.add(mat, v, faces, uvs)


def _card3(self, mat, pos, w, h, rz, tilt):
    _folded(self, mat, pos, w, h, rz, tilt)
    if _card_rng.random() < CROSS.get(mat, 0.0):
        _folded(self, mat, pos, w * 0.78, h * 0.78, rz, tilt, roll=math.pi / 2 + _card_rng.uniform(-0.35, 0.35))


EPiece.card = _card3

# Kit 4 (2026-12-21 night): even folded, cards alone still read as paper up close. Every leaf clump now has a solid
# lumpy foliage mass (LeafMass, smooth shaded, LeafyGrass in Studio) and fewer cards, set on its
# surface as a leafy fringe (72 per cent of the old count), so the crown has real volume from every side and lights like a solid.
MATS["LeafMass"] = ("", 0, (58, 88, 46), 1.0)
_blob_seed = [0]


def blob(p, c, R, flat=0.7, lump=0.3):
    """a lumpy ellipsoid foliage mass: noise-displaced icosphere, flattened underneath"""
    _blob_seed[0] += 1
    off = Vector((_blob_seed[0] * 3.7, _blob_seed[0] * 1.9, _blob_seed[0] * 5.3))
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=2 if R >= 1.6 else 1, radius=1.0)
    c = Vector(c)
    for v in tmp.verts:
        d = v.co.normalized()
        k = 1 + lump * noise.noise(d * 1.8 + off) + lump * 0.45 * noise.noise(d * 4.2 + off)
        z = d.z * flat * (0.82 if d.z < 0 else 1.0)
        v.co = c + Vector((d.x * R * k, d.y * R * k, z * R * k))
    tmp.verts.index_update()
    p.add("LeafMass", [v.co.copy() for v in tmp.verts], [[v.index for v in f.verts] for f in tmp.faces])
    tmp.free()


def en_clump(p, r, c, R, n, flat=0.62, deep="LeavesDeep", mid="Leaves", hi="LeavesGold", hi_frac=0.22, size=(0.5, 0.8), core=True):
    """kit 4 leaf clump: a solid mass at 0.64 R and a fringe of cards over its skin, darker underneath, lit on top"""
    c = Vector(c)
    blob(p, c, R * 0.64, max(0.55, flat))
    for i in range(max(6, int(n * 0.72))):
        u = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1) * 0.8 + 0.25)).normalized()
        dist = R * r.uniform(0.58, 0.96)
        pos = c + Vector((u.x * dist, u.y * dist, u.z * dist * max(0.55, flat)))
        nd = (u + Vector((r.gauss(0, 0.4), r.gauss(0, 0.4), r.gauss(0, 0.35) + 0.2))).normalized()
        nd.z = max(-0.7, min(0.72, nd.z))
        if u.z < -0.35:
            mat = deep if deep != mid else "Leaves"
        elif u.z > 0.25 and r.random() < hi_frac:
            mat = hi
        else:
            mat = mid
        en_card(p, mat, pos, R * r.uniform(*size) * 0.9, nd)


def crown(p, r, tips, base, per, mats, flat=0.66, n0=26, nk=8, size=(0.5, 0.78), lift=0.15, push=0.25, hi=0.28):
    for q, L, d in tips:
        R = base + L * per
        c = q + Vector((d.x, d.y, 0)) * R * push + Vector((0, 0, R * lift))
        en_clump(p, r, c, R, int(n0 + R * nk), flat, mats[0], mats[1], mats[2], hi, size)


def mass(p, r, tips, mats, k=7, frac=0.42, flat=0.62, size=(0.5, 0.8)):
    """big inner leaf masses spread through the crown, so neighbouring clumps join into one full canopy"""
    qs = [t[0] for t in tips]
    c = sum(qs, Vector()) / len(qs)
    rad = max(Vector((q.x - c.x, q.y - c.y, 0)).length for q in qs)
    top = max(q.z for q in qs)
    low = min(q.z for q in qs)
    R = max(2.2, rad * frac)
    a0 = r.uniform(0, math.tau)
    for i in range(k):
        a = a0 + i * 2.399
        d = rad * (0.25 + 0.45 * ((i * 0.618) % 1))
        z = low + (top - low) * (0.35 + 0.5 * ((i * 0.381) % 1))
        en_clump(p, r, (c.x + math.cos(a) * d, c.y + math.sin(a) * d, z), R, int(24 + R * 8), flat, mats[0], mats[1], mats[2], 0.25, size, core=False)


def trunk_col(p, pts, rs, top):
    """box colliders up the trunk to height top only; limbs and leaves never collide"""
    keep = [(a, b) for a, b in zip(pts, rs) if a.z <= top + 1.5]
    en_trunk_solid(p, [a for a, _ in keep], [b for _, b in keep], 1.45)


def a_lime(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    lean = Vector((r.uniform(-1, 1), r.uniform(-1, 1), 0)).normalized()
    zs = [-0.6, 0.6, 2.5, 5.0, 8.0, 11.0, 14.5, 18.0, 21.5, 25.0]
    rs = [1.55, 1.12, 0.98, 0.92, 0.86, 0.78, 0.64, 0.48, 0.32, 0.16]
    pts = [Vector((0, 0, z)) + lean * (0.35 * math.sin(z * 0.25)) for z in zs]
    en_tube(p, "BarkLime", pts, rs, 12, 0.1, 6, 0.4, 0.12, seed)
    trunk_col(p, pts, rs, 7.0)
    for k in range(5):
        en_root(p, r, 0.3, k / 5 * math.tau + r.uniform(-0.3, 0.3), r.uniform(1.4, 1.9), r.uniform(1.8, 2.6), 0.62, 1.35, "BarkLime", 7, 5, solid=False)
    tips = []
    az = r.uniform(0, math.tau)
    for z, L, n in ((10.5, 4.6, 3), (13.0, 5.0, 3), (15.5, 4.8, 3), (18.0, 4.0, 3), (20.5, 3.2, 3), (22.8, 2.4, 2)):
        for j in range(n):
            az += math.tau / n + r.uniform(-0.4, 0.4) + 0.7
            q, rq = en_lerp(pts, rs, (z + 0.6) / 25.6)
            el = r.uniform(0.75, 1.05)
            d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
            en_limb(p, r, "BarkLime", q, d, L * r.uniform(0.85, 1.1), rq * 0.5, 1, tips, up=0.12, spread=0.38, kids=(2, 2), sides=6, segs=4, wob=0.15)
    tips.append((pts[-1] + Vector((0, 0, 0.4)), 3.5, UPV))
    crown(p, r, tips, 2.0, 0.34, ("LeavesDeep", "Leaves", "LeavesSun"), 0.78, 22, 8, (0.55, 0.85), 0.2, 0.2, 0.3)
    en_fill(p, r, tips, 0.34, ("LeavesDeep", "Leaves", "LeavesSun"), 4.0, 2.0, 0.55)
    mass(p, r, tips, ("LeavesDeep", "Leaves", "LeavesSun"), 6, 0.55, 0.9)
    return p


def a_plane(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    lean = Vector((r.uniform(-1, 1), r.uniform(-1, 1), 0)).normalized()
    zs = [-0.6, 0.6, 2.4, 4.6, 6.8, 8.8, 10.4]
    rs = [2.1, 1.5, 1.28, 1.18, 1.14, 1.2, 1.05]
    pts = [Vector((0, 0, z)) + lean * (0.5 * math.sin(z * 0.2) + 0.04 * z) for z in zs]
    en_tube(p, "BarkPlane", pts, rs, 14, 0.07, 7, 0.3, 0.16, seed)
    trunk_col(p, pts, rs, 7.0)
    for k in range(5):
        en_root(p, r, 0.4, k / 5 * math.tau + r.uniform(-0.3, 0.3), r.uniform(1.8, 2.4), r.uniform(2.4, 3.4), 0.85, 1.35, "BarkPlane", 8, 5, solid=False)
    tips = []
    top = pts[-1]
    az0 = r.uniform(0, math.tau)
    for k in range(5):
        az = az0 + k * math.tau / 5 + r.uniform(-0.35, 0.35)
        el = r.uniform(0.55, 0.85)
        d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
        en_limb(p, r, "BarkPlane", top + Vector((0, 0, -r.uniform(0.3, 2.0))), d, r.uniform(8.0, 10.0), 0.8, 2, tips, up=0.14, spread=0.58, kids=(2, 2), sides=7, segs=5, ridge=0.06)
    en_limb(p, r, "BarkPlane", top, Vector((r.uniform(-0.2, 0.2), r.uniform(-0.2, 0.2), 1)), 8.0, 0.8, 2, tips, up=0.2, spread=0.5, kids=(2, 2), sides=7, segs=4)
    crown(p, r, tips, 2.2, 0.36, ("LeavesDeep", "Leaves", "LeavesSun"), 0.64, 22, 7, (0.55, 0.85))
    en_fill(p, r, tips, 0.36, ("LeavesDeep", "Leaves", "LeavesSun"), 3.6, 2.2, 0.55)
    mass(p, r, tips, ("LeavesDeep", "Leaves", "LeavesSun"), 7, 0.4)
    return p


def a_oak(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    lean = Vector((r.uniform(-1, 1), r.uniform(-1, 1), 0)).normalized()
    zs = [-0.6, 0.6, 2.4, 4.4, 6.4, 8.2, 9.8]
    rs = [3.0, 2.3, 1.9, 1.72, 1.66, 1.78, 1.6]
    pts = [Vector((0, 0, z)) + lean * (0.7 * math.sin(z * 0.24) + 0.03 * z) for z in zs]
    en_tube(p, "BarkOak", pts, rs, 16, 0.15, 8, 0.45, 0.2, seed)
    trunk_col(p, pts, rs, 7.0)
    for k in range(6):
        ang = k / 6 * math.tau + r.uniform(-0.35, 0.35)
        en_root(p, r, 0.4, ang, r.uniform(2.6, 3.4), r.uniform(3.6, 5.0), r.uniform(1.05, 1.3), 1.45, "BarkOak", 9, 6, solid=False)
    tips = []
    top = pts[-1]
    az0 = r.uniform(0, math.tau)
    for k in range(4):
        az = az0 + k * math.tau / 4 + r.uniform(-0.4, 0.4)
        el = r.uniform(0.4, 0.68)
        d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
        en_limb(p, r, "BarkOak", top + Vector((0, 0, -r.uniform(0.5, 2.5))), d, r.uniform(9.5, 11.5), 1.1, 2, tips, up=0.12, spread=0.62, kids=(2, 3), sides=8, segs=6, ridge=0.1)
    en_limb(p, r, "BarkOak", top, Vector((r.uniform(-0.2, 0.2), r.uniform(-0.2, 0.2), 1)), 8.5, 1.05, 2, tips, up=0.25, spread=0.55, kids=(2, 2), sides=8, segs=5)
    crown(p, r, tips, 2.3, 0.4, ("LeavesDeep", "Leaves", "LeavesSun"), 0.62, 22, 7, (0.5, 0.8), 0.15, 0.25, 0.3)
    en_fill(p, r, tips, 0.4, ("LeavesDeep", "Leaves", "LeavesSun"), 3.4, 2.3, 0.5)
    mass(p, r, tips, ("LeavesDeep", "Leaves", "LeavesSun"), 8, 0.38)
    return p


def spindle(z, H, W):
    """cypress outline: full a third of the way up, closing to a point"""
    t = max(0.0, min(1.0, z / H))
    if t < 0.3:
        return W * (0.72 + 0.28 * math.sin(t / 0.3 * math.pi / 2))
    return W * max(0.0, math.cos((t - 0.3) / 0.7 * math.pi / 2)) ** 0.85


def a_cypress(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    H, W = 25.0 + r.uniform(-1, 1), 2.7
    zs = [-0.5, 0.6, 2.0, 5.0, 10.0, 15.0, 20.0, H - 1.0]
    rs = [0.95, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.06]
    pts = [Vector((0.08 * math.sin(z * 0.3), 0.06 * math.cos(z * 0.2), z)) for z in zs]
    en_tube(p, "BarkDarkA", pts, rs, 8, 0.12, 4, 0.3, 0.1, seed)
    trunk_col(p, pts, rs, 4.0)
    for k in range(3):
        en_root(p, r, 0.2, k / 3 * math.tau + r.uniform(-0.3, 0.3), 0.9, r.uniform(1.2, 1.7), 0.42, 1.3, "BarkDarkA", 6, 4, solid=False)
    # a dark core so no gap shows sky through the column
    cz = [1.6 + i * (H - 2.6) / 10 for i in range(11)]
    p.tube("LeafCore", [(0, 0, z) for z in cz], [max(0.08, spindle(z, H, W) * 0.7) for z in cz], 10)
    z = 1.4
    while z < H - 0.6:
        w = spindle(z, H, W)
        n = max(5, int(w * 4.2))
        a0 = r.uniform(0, math.tau)
        for k in range(n):
            a = a0 + k / n * math.tau + r.uniform(-0.2, 0.2)
            out = Vector((math.cos(a), math.sin(a), 0))
            base = Vector((0, 0, z)) + out * w * 0.35
            tip = Vector((0, 0, z + w * 0.9 + 0.9)) + out * w * r.uniform(0.95, 1.15)
            mat = "LeavesDark" if r.random() < 0.55 else ("LeavesDeep" if z < H * 0.6 or r.random() < 0.5 else "Leaves")
            en_strip(p, mat, base, tip, w * 0.75 + 0.5, w * 0.6 + 0.4, r.uniform(-0.5, 0.5))
        for k in range(max(4, int(w * 3))):
            a = r.uniform(0, math.tau)
            out = Vector((math.cos(a), math.sin(a), r.uniform(-0.1, 0.35)))
            q = Vector((0, 0, z + r.uniform(0, 0.8))) + Vector((out.x, out.y, 0)) * w * r.uniform(0.85, 1.05)
            en_card(p, "LeavesDark" if r.random() < 0.5 else "Leaves", q, w * 0.5 + 0.7, out)
        z += 0.85 + r.uniform(-0.1, 0.1)
    for k in range(4):
        a = k / 4 * math.tau
        q = Vector((0, 0, H - 1.2))
        en_strip(p, "LeavesDark", q, q + Vector((math.cos(a) * 0.3, math.sin(a) * 0.3, 1.8)), 0.9, 0.3, r.uniform(-0.4, 0.4))
    return p


def a_olive(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    tips = []
    a0 = r.uniform(0, math.tau)
    stems = []
    for k in range(2):
        a = a0 + k * math.pi + r.uniform(-0.3, 0.3)
        out = Vector((math.cos(a), math.sin(a), 0))
        side = Vector((-out.y, out.x, 0))
        pts = [Vector((0, 0, -0.5)) + out * 0.1]
        for i, z in enumerate((0.8, 2.0, 3.2, 4.4, 5.4)):
            pts.append(Vector((0, 0, z)) + out * (0.25 + z * 0.22) + side * 0.35 * math.sin(z * 1.3 + k * 2))
        rs = [1.0, 0.78, 0.66, 0.58, 0.5, 0.42]
        en_tube(p, "BarkOlive", pts, rs, 10, 0.2, 5, 0.9, 0.35, seed + k)
        stems.append((pts, rs))
        trunk_col(p, pts, rs, 4.0)
        for j in range(3):
            az = a + (j - 1) * 1.1 + r.uniform(-0.3, 0.3)
            el = r.uniform(0.3, 0.6)
            d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
            en_limb(p, r, "BarkOlive", pts[-1], d, r.uniform(3.8, 4.8), 0.38, 1, tips, up=0.08, spread=0.6, kids=(2, 2), sides=6, segs=4, wob=0.3)
    for k in range(4):
        en_root(p, r, 0.3, k / 4 * math.tau + r.uniform(-0.3, 0.3), 1.0, r.uniform(1.4, 2.0), 0.55, 1.3, "BarkOlive", 7, 4, solid=False)
    crown(p, r, tips, 1.7, 0.32, ("LeavesDeep", "LeavesSilver", "LeavesFine"), 0.6, 20, 9, (0.5, 0.8), 0.18, 0.2, 0.35)
    en_fill(p, r, tips, 0.32, ("LeavesDeep", "LeavesSilver", "LeavesFine"), 4.5, 1.7, 0.5)
    mass(p, r, tips, ("LeavesDeep", "LeavesSilver", "LeavesFine"), 5, 0.4, 0.55)
    for q, L, d in tips:
        R = 1.7 + L * 0.32
        for j in range(r.randint(1, 3)):
            u = Vector((r.gauss(0, 1), r.gauss(0, 1), -abs(r.gauss(0, 1)) - 0.3)).normalized()
            c = q + Vector((0, 0, R * 0.18)) + u * R * r.uniform(0.75, 0.95)
            s = r.uniform(0.28, 0.36)
            p.tube("Fruit", [c - Vector((0, 0, s)), c - Vector((0, 0, s * 0.6)), c, c + Vector((0, 0, s * 0.6)), c + Vector((0, 0, s * 0.9))], [0.02, s * 0.8, s, s * 0.8, 0.05], 7)
    return p


def a_standard(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    stem = [(0, 0, -0.4), (0, 0, 1.0), (0.05, 0, 3.0), (0, 0.04, 5.2)]
    rs = [0.5, 0.34, 0.3, 0.26]
    en_tube(p, "BarkOak", stem, rs, 8, 0.1, 4, 0.2, 0.08, seed)
    p.solid((0.7, 0.7, 5.4), (0, 0, 2.5))
    for k in range(3):
        en_root(p, r, 0.1, k / 3 * math.tau + 0.3, 0.6, 1.0, 0.3, 1.3, "BarkOak", 6, 4, solid=False)
    c = Vector((0, 0, 7.6))
    R = 2.7
    blob(p, c, R * 0.9, 1.0, 0.08)
    for i in range(100):
        u = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
        q = c + u * R * r.uniform(0.88, 1.0)
        mat = "LeavesSun" if u.z > 0.5 and r.random() < 0.4 else ("LeavesDeep" if u.z < -0.3 else ("Leaves" if r.random() < 0.6 else "LeavesFine"))
        en_card(p, mat, q, r.uniform(1.1, 1.5), u)
    for k in range(5):
        a = k / 5 * math.tau
        en_strip(p, "LeavesDeep", (0, 0, 5.0), (math.cos(a) * 0.6, math.sin(a) * 0.6, 5.6), 0.5, 0.3, a)
    return p


def a_willow(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    zs = [-0.6, 0.8, 3.0, 5.5, 7.5]
    lean = Vector((r.uniform(-1, 1), r.uniform(-1, 1), 0)).normalized() * 0.5
    pts = [Vector((0, 0, z)) + lean * z * 0.12 for z in zs]
    rs = [2.4, 1.75, 1.5, 1.42, 1.55]
    en_tube(p, "BarkOak", pts, rs, 14, 0.16, 7, 0.6, 0.22, seed)
    trunk_col(p, pts, rs, 7.0)
    for k in range(5):
        en_root(p, r, 0.4, k / 5 * math.tau + r.uniform(-0.4, 0.4), r.uniform(2.0, 2.6), r.uniform(3.0, 4.2), r.uniform(0.85, 1.1), 1.4, "BarkOak", 8, 5, solid=False)
    top = pts[-1]
    cen = Vector((0, 0, 12.5))
    D = 8.0
    clumps = []
    az0 = r.uniform(0, math.tau)
    for k in range(11):
        az = az0 + k * 2.399
        el = 0.35 + 1.0 * ((k * 0.618) % 1)
        c = cen + Vector((math.cos(az) * math.cos(el) * D, math.sin(az) * math.cos(el) * D, math.sin(el) * D * 0.95))
        start = top + Vector((r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.6), -r.uniform(0, 1.2)))
        mid = start.lerp(c, 0.5) + Vector((0, 0, 2.2)) + Vector((c.x, c.y, 0)) * -0.12
        path = [start, start.lerp(mid, 0.5) + Vector((0, 0, 0.6)), mid, mid.lerp(c, 0.5) + Vector((0, 0, 0.8)), c]
        en_tube(p, "BarkOak", path, [0.8, 0.62, 0.46, 0.32, 0.18], 7, 0.08, None, 0.3)
        clumps.append(c)
    for c in clumps:
        R = 3.2 + r.uniform(-0.3, 0.4)
        en_clump(p, r, c, R, int(26 + R * 7), 0.55, "LeavesDeep", "LeavesFine", "Leaves", 0.3, (0.5, 0.75))
    for ring, (el0, count, lo) in enumerate(((0.12, 44, 1.8), (0.55, 30, 4.5), (0.95, 18, 7.5))):
        for k in range(count):
            az = k / count * math.tau + r.uniform(-0.05, 0.05) + ring * 0.37
            el = el0 + r.uniform(-0.12, 0.12)
            rr = (D + 2.2) * math.cos(el) * r.uniform(0.94, 1.04)
            top_ = cen + Vector((math.cos(az) * rr, math.sin(az) * rr, math.sin(el) * (D + 1.0) - 0.6))
            L = top_.z - lo - r.uniform(0.0, 2.5)
            nseg = max(1, int(L / 3.0 + 0.5))
            out = Vector((math.cos(az), math.sin(az), 0))
            for j in range(nseg):
                q0 = top_ + Vector((0, 0, -j * L / nseg)) + out * j * 0.18
                q1 = top_ + Vector((0, 0, -(j + 1) * L / nseg - 0.35)) + out * (j + 1) * 0.18
                w = 1.8 * (1 - 0.35 * j / nseg)
                en_strip(p, "Vine", q1, q0, w, w, math.pi / 2 + r.uniform(-0.4, 0.4))
    return p


def a_hedge(name, seed):
    """a clipped hedge run 8 long (x), 2.6 deep, 3.6 tall: a dark core under many outward cards, lumpy top"""
    p = EPiece(name)
    r = random.Random(seed)
    L, D, H = 8.0, 2.6, 3.6
    p.box("LeafCore", (L - 0.1, D - 0.7, H - 0.5), (0, 0, (H - 0.5) / 2), bevel=0.35)
    def card(q, n, s):
        n = (Vector(n) + Vector((r.gauss(0, 0.25), r.gauss(0, 0.25), r.gauss(0, 0.2) + 0.1))).normalized()
        u = Vector(n)
        mat = "LeavesDeep" if q[2] < 1.1 or r.random() < 0.3 else "Leaves"
        en_card(p, mat, q, s, n)
    for sy in (-1, 1):
        x = -L / 2 + 0.3
        while x < L / 2 - 0.2:
            z = 0.35
            while z < H - 0.3:
                card((x + r.uniform(-0.2, 0.2), sy * (D / 2 - r.uniform(0.0, 0.25)), z + r.uniform(-0.15, 0.15)), (0, sy, 0.05), r.uniform(1.0, 1.35))
                z += 0.7
            x += 0.75
    for sx in (-1, 1):
        for y in (-0.7, 0.0, 0.7):
            z = 0.4
            while z < H - 0.3:
                card((sx * (L / 2 - r.uniform(0.0, 0.2)), y + r.uniform(-0.15, 0.15), z + r.uniform(-0.15, 0.15)), (sx, 0, 0.05), r.uniform(1.0, 1.3))
                z += 0.75
    x = -L / 2 + 0.3
    while x < L / 2 - 0.2:
        for y in (-0.75, 0.0, 0.75):
            card((x + r.uniform(-0.25, 0.25), y + r.uniform(-0.2, 0.2), H - r.uniform(0.0, 0.3)), (0, y * 0.4, 1), r.uniform(1.1, 1.45))
        x += 0.8
    return p


PIECES = [a_lime("AStreetLime", 3), a_lime("AStreetLimeB", 17), a_plane("APlane", 5), a_plane("APlaneB", 29),
          a_oak("AParkOak", 11), a_oak("AParkOakB", 41), a_cypress("ACypress", 7), a_cypress("ACypressB", 19),
          a_olive("AOrchard", 13), a_olive("AOrchardB", 31), a_standard("ATopiary", 23), a_willow("AWillow", 9),
          a_hedge("AHedge", 2), a_hedge("AHedgeB", 8)]

ONLY = ARGS[ARGS.index("--only") + 1].split(",") if "--only" in ARGS else None
if ONLY:
    PIECES = [p for p in PIECES if p.name in ONLY]
kit = bpy.data.collections.new("kit")
scene.collection.children.link(kit)
PARTS = {p.name: (p.objects(kit), p) for p in PIECES}
for _parts, _p in PARTS.values():
    for _mat, _ob, _c, _t in _parts:
        if _mat == "LeafMass":
            for _poly in _ob.data.polygons:
                _poly.use_smooth = True
for n, (parts, p) in PARTS.items():
    print("  ", n, sum(t for _, _, _, t in parts), "tris", len(parts), "meshes", len(COLLIDERS.get(n, [])), "colliders")

if "--render" in ARGS:
    OUT = os.path.join(HERE, "out", "AsterTrees1221k4")
    os.makedirs(OUT, exist_ok=True)
    view = bpy.data.collections.new("view")
    scene.collection.children.link(view)
    x = 0.0
    for n, (parts, p) in PARTS.items():
        lo = min((o.matrix_world @ Vector(c)).x for _, o, _, _ in parts for c in o.bound_box)
        hi = max((o.matrix_world @ Vector(c)).x for _, o, _, _ in parts for c in o.bound_box)
        x += -lo + 2
        for mat, ob, centre, tris in parts:
            o = bpy.data.objects.new(ob.name + "_i", ob.data)
            o.location = (x, 0, 0)
            view.objects.link(o)
        x += hi + 2
    bpy.context.view_layer.layer_collection.children["kit"].exclude = True
    bpy.ops.mesh.primitive_plane_add(size=2000, location=(x / 2, 0, -0.05))
    gm = bpy.data.materials.new("ground")
    gm.use_nodes = True
    gb = next(nd for nd in gm.node_tree.nodes if nd.type == "BSDF_PRINCIPLED")
    gb.inputs["Base Color"].default_value = (0.55, 0.5, 0.42, 1)
    bpy.context.object.data.materials.append(gm)
    world = bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    bg = next(nd for nd in world.node_tree.nodes if nd.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.5, 0.62, 0.8, 1)
    bg.inputs["Strength"].default_value = 0.8
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 3.4
    sun.color = (1.0, 0.92, 0.8)
    so = bpy.data.objects.new("sun", sun)
    so.rotation_euler = Vector((-0.5, 0.6, -0.6)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(so)
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("OPTIX", "CUDA", "HIP"):
            try:
                prefs.compute_device_type = kind
                prefs.get_devices()
                if any(d.type == kind for d in prefs.devices):
                    for d in prefs.devices:
                        d.use = d.type == kind
                    scene.cycles.device = "GPU"
                    break
            except TypeError:
                pass
    except KeyError:
        pass
    scene.view_settings.view_transform = "AgX"
    scene.render.resolution_x, scene.render.resolution_y = 1800, 700
    cam = bpy.data.cameras.new("cam")
    cam.clip_end = 5000
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    mid = x / 2
    d = max(x * 0.95, 60)
    views = [((mid, -d, 12), (mid, 0, 11), 50), ((mid + d * 0.3, d * 0.8, d * 0.45), (mid, 0, 9), 50)]
    if ONLY and len(ONLY) <= 2:
        views.append(((6, -14, 3.0), (10, 0, 9), 80))
    for i, (pos, look, fov) in enumerate(views):
        cam.angle = math.radians(fov)
        co.location = pos
        co.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(OUT, "kit_%s_%d.png" % ("_".join(ONLY) if ONLY else "all", i))
        bpy.ops.render.render(write_still=True)

if "--export" in ARGS:
    bpy.ops.object.select_all(action="DESELECT")
    for o in kit.objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = next(iter(kit.objects))
    bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, "out", "AsterTreeKit.fbx"), use_selection=True, object_types={"MESH"},
        global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
        bake_space_transform=True, mesh_smooth_type="FACE", use_triangles=True, add_leaf_bones=False, bake_anim=False)

    def rb(v):
        return (-v[0], v[2], v[1])

    def fmt(v):
        return ", ".join(f"{a:.3f}".rstrip("0").rstrip(".") for a in v)

    out = ["-- generated by art/aster_trees.py: per piece, meshes { material, centre, size } and trunk colliders, in studs", "return {", "\tpieces = {"]
    for n, (parts, p) in PARTS.items():
        ms = ", ".join(f'{{ "{m}", {fmt(rb(c))}, {fmt((o.dimensions.x, o.dimensions.z, o.dimensions.y))} }}' for m, o, c, t in parts)
        out.append(f"\t\t{n} = {{ {ms} }},")
    out += ["\t},", "\tcolliders = {"]
    for n, boxes in COLLIDERS.items():
        if not boxes or n not in PARTS:
            continue
        rows = [f"{{ {fmt(rb((cx, cy, cz)))}, {fmt((sx, sz, sy))}, {rz:.4f}, {ry:.4f} }}" for cx, cy, cz, sx, sy, sz, rz, ry in boxes]
        out.append(f"\t\t{n} = {{ {', '.join(rows)} }},")
    out += ["\t},", "}"]
    open(os.path.join(HERE, "..", "src", "server", "Map", "AsterTreeData.luau"), "w").write("\n".join(out) + "\n")
    print("EXPORTED")
