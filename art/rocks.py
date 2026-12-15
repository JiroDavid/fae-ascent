"""The cliff and boulder family for the floor-1 landmass. Every rock is its own hand-tuned mesh: a faceted hull with
rounded edges, strata bands that read as layered stone, mossy tops where it suits. Origin at the centre of the base."""
import math
import random

ART = r"E:\Roblox Games\anime-fighter\art"
LIB = True
exec(open(ART + r"\city.py").read(), globals())

GREYS = tints("A19D96", "948F8A", "B1ADA4", "86827F", "9C968B", "ADA89E")
UNDER = tints("6E6B6A", "7A7673", "645F5E")
WARM = tints("B8AE9C", "A89E8E", "C2B8A4")
MOSS = tints("7F8F55", "6F8250", "8E9A5C", "72884F")
DRY = tints("A9985A", "B7A468")


def hull(rng, dims, count, jag, flat=0.55, taper=0.0, strata=0.0):
    """Dense sphere pulled in by random planes, so the stone has big flat facets with soft chamfered edges between them."""
    from mathutils import noise
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    planes = []
    for n in (Vector((1, 0, 0)), Vector((-1, 0, 0)), Vector((0, 1, 0)), Vector((0, -1, 0)), Vector((0, 0, 1)), Vector((0, 0, -1))):
        n = (n + Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3)))).normalized()
        planes.append((n, rng.uniform(0.78, 0.98)))
    for _ in range(max(6, count // 2)):
        n = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1) * 0.8)).normalized()
        planes.append((n, rng.uniform(0.72 - jag * 0.6, 0.92 - jag * 0.8)))
    off = Vector((rng.uniform(-50, 50), rng.uniform(-50, 50), rng.uniform(-50, 50)))
    for v in bm.verts:
        d = v.co.normalized()
        r = 1.6
        for n, o in planes:
            k = d.dot(n)
            if k > 0.05:
                r = min(r, o / k)
        z = d.z * r * dims[2]
        if strata:
            r *= 1 + 0.022 * (1 if math.sin(z / strata * math.pi) > 0 else -1)
        scale = 1 - taper * max(0.0, (d.z * r + 1) / 2)
        v.co = Vector((d.x * r * dims[0] * scale, d.y * r * dims[1] * scale, max(d.z * r * dims[2], -dims[2] * flat)))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.01)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(11), verts=bm.verts, edges=bm.edges)
    span = min(dims)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=span * 0.03)
    bmesh.ops.dissolve_degenerate(bm, dist=span * 0.02, edges=bm.edges)
    bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.35, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def rock(a, seed, dims, count=18, jag=0.22, moss=0.0, flat=0.55, taper=0.0, bevel=0.05, bands=0.0, warm=0.0, m=None, measure=False, log=None):
    rng = random.Random(seed)
    bm = hull(rng, dims, count, jag, flat, taper, bands)
    size = min(dims)
    if measure:
        zs = [v.co.z for v in bm.verts]
        xs = [v.co.x for v in bm.verts]
        ys = [v.co.y for v in bm.verts]
        out = (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))
        bm.free()
        return out
    if bevel:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=size * bevel, segments=1, affect="EDGES", profile=0.5)
    band_h = bands or 0
    low = min(v.co.z for v in bm.verts)
    for f in bm.faces:
        n = f.normal
        c = f.calc_center_median()
        base = GREYS[int(abs(c.x * 0.13 + c.y * 0.07)) % len(GREYS)] if rng.random() < 0.7 else rng.choice(WARM if rng.random() < warm else GREYS)
        if band_h:
            k = int((c.z - low) / band_h)
            tone = 0.9 + 0.1 * ((k * 7919) % 5) / 4 - (0.06 if k % 2 else 0)
            base = Color((base[0] * tone, base[1] * tone, base[2] * tone, 1)) if False else tuple(min(1, v * tone) for v in base[:3]) + (1.0,)
        if n.z < -0.25:
            col = rng.choice(UNDER)
        elif n.z > 0.55 and moss and rng.random() < min(1.0, moss * 1.3):
            col = MOSS[int(abs(c.x * 0.05 + c.y * 0.05)) % len(MOSS)]
        else:
            lift = 0.06 * max(0.0, n.z)
            col = tuple(min(1, v + lift) for v in base[:3]) + (1.0,)
        verts = [tuple(m @ v.co) if m else tuple(v.co) for v in f.verts]
        a.stonework.add(verts, [tuple(range(len(verts)))], col)
        if log is not None:
            nn = (m.to_3x3() @ n).normalized() if m else n
            log.append((Vector(verts[0]) * 0 + (sum((Vector(v) for v in verts), Vector()) / len(verts)), nn, seed))
    bm.free()


def make(name, **kw):
    a = City(name, 512)
    rock(a, **kw)
    return a


FAMILY = [
    # big base boulders: anchor the island, heavy and rounded
    ("RockBaseA", dict(seed=101, dims=(60, 52, 46), count=22, jag=0.2, moss=0.0, bevel=0.07, bands=14, taper=0.1)),
    ("RockBaseB", dict(seed=102, dims=(70, 48, 40), count=20, jag=0.26, moss=0.0, bevel=0.06, bands=12, taper=0.15)),
    ("RockBaseC", dict(seed=103, dims=(54, 58, 52), count=24, jag=0.18, moss=0.0, bevel=0.08, bands=15, taper=0.05)),
    ("RockBaseD", dict(seed=104, dims=(64, 44, 56), count=19, jag=0.3, moss=0.0, bevel=0.05, bands=13, taper=0.25)),
    # layered slabs: stack into cliff faces
    ("RockSlabA", dict(seed=201, dims=(78, 54, 18), count=20, jag=0.14, moss=0.35, bevel=0.1, bands=7, flat=0.7)),
    ("RockSlabB", dict(seed=202, dims=(66, 60, 22), count=22, jag=0.16, moss=0.5, bevel=0.09, bands=8, flat=0.7, warm=0.3)),
    ("RockSlabC", dict(seed=203, dims=(90, 44, 16), count=18, jag=0.12, moss=0.3, bevel=0.1, bands=6, flat=0.75)),
    ("RockSlabD", dict(seed=204, dims=(58, 58, 24), count=21, jag=0.2, moss=0.45, bevel=0.08, bands=9, flat=0.7, warm=0.2)),
    # tall chunks: headlands and cliff corners
    ("RockCliffA", dict(seed=301, dims=(34, 32, 70), count=22, jag=0.2, moss=0.3, bevel=0.06, bands=12, taper=0.35, flat=0.8)),
    ("RockCliffB", dict(seed=302, dims=(40, 28, 64), count=20, jag=0.24, moss=0.2, bevel=0.06, bands=11, taper=0.3, flat=0.8)),
    ("RockCliffC", dict(seed=303, dims=(30, 36, 78), count=24, jag=0.18, moss=0.25, bevel=0.05, bands=13, taper=0.4, flat=0.85)),
    # mossy ledges and shore stones
    ("RockLedgeA", dict(seed=401, dims=(46, 34, 20), count=18, jag=0.22, moss=0.85, bevel=0.1, bands=8, flat=0.7)),
    ("RockLedgeB", dict(seed=402, dims=(38, 40, 18), count=17, jag=0.24, moss=0.9, bevel=0.1, bands=8, flat=0.7, warm=0.2)),
    ("RockShoreA", dict(seed=501, dims=(18, 15, 12), count=15, jag=0.26, moss=0.15, bevel=0.1, bands=0, flat=0.6, warm=0.4)),
    ("RockShoreB", dict(seed=502, dims=(14, 17, 10), count=14, jag=0.28, moss=0.1, bevel=0.12, bands=0, flat=0.6, warm=0.5)),
    ("RockShoreC", dict(seed=503, dims=(22, 13, 11), count=15, jag=0.24, moss=0.2, bevel=0.1, bands=0, flat=0.6, warm=0.3)),
]

if __name__ in ("rocks", "rocksheet"):
    ASSETS = [make(n, **kw) for n, kw in FAMILY]
    SOLIDS = publish(ASSETS, 130)
