"""Forge lava channel kit: broken-edge basalt banks, cracked crust floes with ember-lit edges, a molten bed and hot cores.
Replaces the flat MoltenSkin strips in the Forge slag canals (ForgeVibe.Slag).

Pieces (pivot at the channel centre on the molten level z 0, the channel runs along +Y, interior 9 studs wide):
  LavaStraightA  16 long, banks both sides, dense crust with glowing cracks
  LavaStraightB  16 long, wide rubble shelf on one side, thin bank on the other, open molten with drifting floes
  LavaStraightC  16 long, crust jam: big cracked slabs with one zigzag fissure of hot melt
  LavaStraightD  16 long, two-tier bank with a jammed crust raft, the far side open melt with long hot streaks
  LavaBend       arc of 36 degrees on radius 24 (turns toward Blender -X), pivot at the arc middle
  LavaJunction   straight with a branch mouth to +X (branch 6 long)
  LavaPool       channel end: 8 straight then a round basin end toward +Y
  LavaCascade    16 long, upper level z 0 for the first half, a broken lip, lower level z -1.6
Each piece has three objects: <Piece> (basalt banks and crust, baked colour map), <Piece>_Molten (deep orange Neon),
<Piece>_Hot (yellow-orange Neon cores of the open molten).
Orientation (FBX call below, confirmed): Blender (x, y, z) -> Roblox (-x, z, y).

blender.exe -b --factory-startup --python art/forge_lava_kit.py -- [--nobake] [--norender]
"""
import json
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector, noise

ART = r"E:\Roblox Games\anime-fighter\art"
OUT = ART + r"\out\forge_lava"
sys.path.insert(0, ART)

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
DO_BAKE = "--nobake" not in argv
DO_RENDER = "--norender" not in argv

HALF = 4.5          # channel interior half width
TUCK = 0.35         # banks reach this far into the canal walls
GLOW_TOP, GLOW_BOT = 0.2, -0.12   # ember-lit band on bank faces just above the molten

ROCK = ["2E292B", "35302F", "3B3436", "2A2527"]
ROCK_TOP = ["403835", "463C38", "3A3331"]
CRUST = ["262120", "2D2725", "231E1D"]
EMBER = ["E8641E", "F07A28", "D9561A"]
MOLTEN = "FF6A1C"
HOT = "FFB040"


def srgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def lin(c):
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)


MATS = {}


def mat(kind, h, emit=0.0):
    key = "%s_%s%s" % (kind, h, "_e%g" % emit if emit else "")
    if key not in MATS:
        m = bpy.data.materials.new(key)
        m.use_nodes = True
        n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        n.inputs["Base Color"].default_value = (*lin(srgb(h)), 1)
        n.inputs["Roughness"].default_value = 0.92
        if emit:
            n.inputs["Emission Color"].default_value = (*lin(srgb(h)), 1)
            n.inputs["Emission Strength"].default_value = emit
        MATS[key] = m
    return MATS[key]


class Mesh:
    """bmesh plus a material list; faces carry the material index of their colour."""

    def __init__(self):
        self.bm = bmesh.new()
        self.mats = []

    def mi(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def face(self, verts, m):
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return None
        f.material_index = self.mi(m)
        return f

    def finish(self, name):
        bm = self.bm
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4)
        bmesh.ops.triangulate(bm, faces=bm.faces, quad_method="BEAUTY", ngon_method="BEAUTY")
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob


def n1(x, seed, f=1.0):
    return noise.noise(Vector((x * f, seed * 7.31, seed * 3.17)))


# ---------------------------------------------------------------- solids

def strip(M, rows, bot, top_mat, side_mat, inner_band=True):
    """Closed solid from rows of top points (outer -> inner across). The inner face gets an ember band between
    GLOW_TOP and GLOW_BOT (the lit lip above the molten); bottom at z bot."""
    bm = M.bm
    T = [[bm.verts.new(p) for p in r] for r in rows]
    n = len(rows)
    inner = []
    for i, r in enumerate(rows):
        p = r[-1]
        col = [T[i][-1]]
        if inner_band:
            inward = (r[-1] - r[-2]).normalized() if len(r) > 1 else Vector((0, 0, 0))
            inward.z = 0
            col.append(bm.verts.new((p.x + inward.x * 0.05, p.y + inward.y * 0.05, GLOW_TOP)))
            col.append(bm.verts.new((p.x + inward.x * 0.12, p.y + inward.y * 0.12, GLOW_BOT)))
        col.append(bm.verts.new((p.x, p.y, bot)))
        inner.append(col)
    outer_b = [bm.verts.new((r[0].x, r[0].y, bot)) for r in rows]
    for i in range(n - 1):
        m = top_mat[i % len(top_mat)] if isinstance(top_mat, list) else top_mat
        for j in range(len(rows[i]) - 1):
            M.face([T[i][j], T[i + 1][j], T[i + 1][j + 1], T[i][j + 1]], m)
        M.face([T[i][0], outer_b[i], outer_b[i + 1], T[i + 1][0]], side_mat)
        col_a, col_b = inner[i], inner[i + 1]
        for k in range(len(col_a) - 1):
            band = inner_band and k == 1
            M.face([col_a[k], col_a[k + 1], col_b[k + 1], col_b[k]], EMBERM[i % 3] if band else side_mat)
        M.face([outer_b[i], col_a[-1], col_b[-1], outer_b[i + 1]], side_mat)
    for i in (0, n - 1):
        ring = T[i] + inner[i][1:] + [outer_b[i]]
        M.face(ring, side_mat)


def bank(M, path, s0, s1, seed, base_w, jag, step=0.5, cols=(0.0, 0.33, 0.66, 1.0), top=0.55, crack=(2.2, 4.5),
         gap=(0.16, 0.32), profile=None, bot=-1.3):
    """A broken-edge bank along a wall: path(s) -> (wall point, inward unit normal). Split into blocks by cracks."""
    rng = random.Random(seed)
    s = s0
    while s < s1 - 0.6:
        seg = min(rng.uniform(*crack), s1 - s)
        if s1 - (s + seg) < 1.0:
            seg = s1 - s
        e = s + seg
        k = max(2, int(math.ceil(seg / step)))
        rows = []
        lift = rng.uniform(-0.08, 0.12)
        for i in range(k + 1):
            u = s + seg * i / k
            p, nrm = path(u)
            w = base_w + jag * (0.65 * n1(u, seed, 0.33) + 0.35 * n1(u, seed + 9, 1.4))
            if i in (0, k):
                w *= rng.uniform(0.55, 0.85)
            w = max(0.45, min(w, 3.2))
            row = []
            for c in cols:
                d = -TUCK + (w + TUCK) * c
                q = p + nrm * d
                z = top + lift + 0.22 * n1(u * 1.7 + c * 3, seed + 3) - 0.18 * c + rng.uniform(-0.05, 0.05)
                if profile:
                    z += profile(u)
                row.append(Vector((q.x, q.y, max(z, GLOW_TOP + 0.14 + (profile(u) if profile else 0)))))
            rows.append(row)
        strip(M, rows, bot + (profile(s) if profile else 0), [ROCKTOP[(seed + j) % 3] for j in range(3)], ROCKM[seed % 4])
        s = e + rng.uniform(*gap)


def boulder(M, c, r, seed, squash=0.7):
    rng = random.Random(seed)
    t = bmesh.new()
    bmesh.ops.create_icosphere(t, subdivisions=1, radius=1.0)
    off = Vector((rng.uniform(0, 40), rng.uniform(0, 40), rng.uniform(0, 40)))
    sx, sy = rng.uniform(0.8, 1.3), rng.uniform(0.8, 1.3)
    vmap = {}
    for v in t.verts:
        p = v.co.copy()
        p *= 1 + 0.28 * noise.noise(p * 1.3 + off)
        p = Vector((p.x * r * sx, p.y * r * sy, p.z * r * squash))
        if p.z < -r * squash * 0.4:
            p.z = -r * squash * 0.4
        vmap[v] = M.bm.verts.new(c + p)
    m = ROCKTOP[seed % 3]
    for f in t.faces:
        M.face([vmap[v] for v in f.verts], m)
    t.free()


def plate(M, H, poly, top, seed, hot_poly=None):
    """A crust floe: irregular outline, a lowered rim ring and a lumpy raised core (chunky, not a flat tile), sloped
    ember-lit sides down into the molten."""
    rng = random.Random(seed)
    c = sum(poly, Vector()) / len(poly)
    off = Vector((rng.uniform(0, 50), rng.uniform(0, 50), seed % 97))
    tilt = Vector((rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05)))
    bm = M.bm

    def zt(p, base):
        return base + (p.x - c.x) * tilt.x + (p.y - c.y) * tilt.y + 0.07 * noise.noise(Vector((p.x * 1.3, p.y * 1.3, 0)) + off)
    rim = [bm.verts.new((p.x, p.y, zt(p, top - 0.07))) for p in poly]
    mid_pts = [c + (p - c) * rng.uniform(0.55, 0.72) for p in poly]
    mid = [bm.verts.new((q.x, q.y, zt(q, top + rng.uniform(0.0, 0.08)))) for q in mid_pts]
    bv = [bm.verts.new((c.x + (p.x - c.x) * 0.86, c.y + (p.y - c.y) * 0.86, -0.34)) for p in poly]
    cv = bm.verts.new((c.x, c.y, zt(c, top + rng.uniform(0.06, 0.16))))
    m = CRUSTM[seed % 3]
    n = len(poly)
    for i in range(n):
        j = (i + 1) % n
        M.face([rim[i], rim[j], mid[j], mid[i]], m)
        M.face([mid[i], mid[j], cv], m)
        M.face([rim[i], bv[i], bv[j], rim[j]], EMBERM[(seed + i) % 3])
    M.face(list(reversed(bv)), m)


def jag_poly(corners, rng, shrink, bumps=1, amp=0.18):
    """Polygon shrunk toward its centroid, every edge broken with jittered midpoints."""
    c = sum(corners, Vector()) / len(corners)
    pts = [c + (p - c) * shrink for p in corners]
    out = []
    for i, a in enumerate(pts):
        b = pts[(i + 1) % len(pts)]
        out.append(a)
        e = b - a
        nrm = Vector((e.y, -e.x, 0)).normalized() if e.length > 1e-6 else Vector((0, 0, 0))
        for k in range(bumps):
            t = (k + 1) / (bumps + 1) + rng.uniform(-0.08, 0.08)
            out.append(a + e * t + nrm * rng.uniform(-amp, amp) * min(1.0, e.length / 1.5))
    return [Vector((p.x, p.y, 0)) for p in out]


def clip(poly, a, nrm):
    """Sutherland-Hodgman: keep the part of poly where (p - a) . nrm <= 0 (2D tuples)."""
    out = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        dp = (p[0] - a[0]) * nrm[0] + (p[1] - a[1]) * nrm[1]
        dq = (q[0] - a[0]) * nrm[0] + (q[1] - a[1]) * nrm[1]
        if dp <= 0:
            out.append(p)
        if (dp < 0) != (dq < 0) and dp != dq:
            t = dp / (dp - dq)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def floes(M, H, cellmap, u0, u1, v0, v1, seed, r=1.45, p_open=0.3, top=(0.18, 0.3), keep=None, gap=(0.1, 0.42),
          bank_gap=0.08):
    """Voronoi crust in the (u, v) box, mapped to the plane by cellmap(u, v) -> Vector. Cracks are narrow near the
    banks and open toward the channel middle, where some cells stay open as hot cores on the molten."""
    rng = random.Random(seed)
    sites = []
    tries = 0
    while tries < 4000:
        tries += 1
        s = (rng.uniform(u0, u1), rng.uniform(v0, v1))
        edge = abs(s[1] - (v0 + v1) / 2) / ((v1 - v0) / 2)
        rr = r * rng.uniform(0.75, 1.25) * (0.7 + 0.65 * edge ** 2)
        if all((s[0] - q[0]) ** 2 + (s[1] - q[1]) ** 2 > rr * rr for q in sites):
            sites.append(s)
    vmid = (v0 + v1) / 2
    vhalf = (v1 - v0) / 2
    made = 0
    for i, s in enumerate(sites):
        poly = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        for j, q in enumerate(sites):
            if i == j or (s[0] - q[0]) ** 2 + (s[1] - q[1]) ** 2 > (4 * r) ** 2:
                continue
            poly = clip(poly, ((s[0] + q[0]) / 2, (s[1] + q[1]) / 2), (q[0] - s[0], q[1] - s[1]))
            if len(poly) < 3:
                break
        if len(poly) < 3:
            continue
        if keep and not keep(s[0], s[1]):
            continue
        centre = abs(s[1] - vmid) / vhalf        # 0 middle, 1 at the banks
        g = gap[0] + (gap[1] - gap[0]) * (1 - centre) ** 1.5 + rng.uniform(-0.03, 0.05)
        g = max(bank_gap, g)
        inset = []
        for p in poly:
            d = math.hypot(p[0] - s[0], p[1] - s[1])
            k = max(0.0, 1 - g / max(d, 1e-6))
            inset.append((s[0] + (p[0] - s[0]) * k, s[1] + (p[1] - s[1]) * k))
        area = 0.5 * abs(sum(inset[k][0] * inset[(k + 1) % len(inset)][1] - inset[(k + 1) % len(inset)][0] * inset[k][1]
                             for k in range(len(inset))))
        if area < 0.25:
            continue
        corners = [cellmap(*p) for p in inset]
        if rng.random() < p_open * (1 - centre) ** 2 * 1.6:
            if H is not None:
                hot_patch(H, jag_poly(corners, rng, rng.uniform(0.45, 0.65), bumps=1, amp=0.2), rng)
            continue
        out = jag_poly(corners, rng, 1.0, bumps=1, amp=0.12)
        plate(M, H, out, rng.uniform(*top) + 0.08 * centre, seed * 1000 + made)
        made += 1
    return made


def hot_patch(H, poly, rng, z=0.035):
    bm = H.bm
    c = sum(poly, Vector()) / len(poly)
    tv = [bm.verts.new((p.x, p.y, z)) for p in poly]
    bv = [bm.verts.new((p.x, p.y, z - 0.1)) for p in poly]
    cv = bm.verts.new((c.x, c.y, z + 0.01))
    n = len(poly)
    for i in range(n):
        j = (i + 1) % n
        H.face([tv[i], tv[j], cv], HOTM)
        H.face([tv[i], bv[i], bv[j], tv[j]], HOTM)
    H.face(list(reversed(bv)), HOTM)


def sheet(Mo, rows_xy, zfun, bot=-0.45):
    """Molten bed: rows of across points (x, y), a gently rippled closed slab."""
    rows = [[Vector((p.x, p.y, zfun(p))) for p in r] for r in rows_xy]
    strip(Mo, rows, bot, MOLTENM, MOLTENM, inner_band=False)


# ---------------------------------------------------------------- paths

def straight_path(side, L):
    """Wall point and inward normal for side -1 (Blender -X wall) or +1, s in [-L/2, L/2]."""
    def f(s):
        return Vector((side * (HALF), s, 0)), Vector((-side, 0, 0))
    return f


def arc_point(s, v, R):
    a = s / R
    c = Vector((-R, 0, 0))
    return c + Vector((math.cos(a), math.sin(a), 0)) * (R + v)


def bend_path(side, R):
    def f(s):
        a = s / R
        return arc_point(s, side * HALF, R), Vector((-side * math.cos(a), -side * math.sin(a), 0))
    return f


def ripple(seed):
    return lambda p: 0.035 * noise.noise(Vector((p.x * 0.5, p.y * 0.5, seed)))


def bed_rows(L, step=1.0, profile=None, xmap=None, ys=None):
    rows = []
    ys = ys or [(-L / 2 + L * i / max(1, round(L / step))) for i in range(round(L / step) + 1)]
    for y in ys:
        row = []
        for t in (-1, -0.5, 0, 0.5, 1):
            v = t * (HALF + TUCK)
            row.append(xmap(y, v) if xmap else Vector((v, y, 0)))
        rows.append(row)
    return rows


# ---------------------------------------------------------------- pieces

def piece_straight_a():
    L = 16
    M, Mo, H = Mesh(), Mesh(), Mesh()
    bank(M, straight_path(-1, L), -L / 2, L / 2, 11, 1.4, 0.6)
    bank(M, straight_path(1, L), -L / 2, L / 2, 12, 1.2, 0.7)
    floes(M, H, lambda u, v: Vector((v, u, 0)), -L / 2, L / 2, -HALF + 1.0, HALF - 0.9, 13, p_open=0.2)
    boulder(M, Vector((-HALF + 0.9, -3.0, 0.55)), 0.75, 14)
    boulder(M, Vector((HALF - 0.7, 4.5, 0.5)), 0.6, 15)
    sheet(Mo, bed_rows(L), ripple(1))
    return M, Mo, H


def piece_straight_b():
    L = 16
    M, Mo, H = Mesh(), Mesh(), Mesh()
    bank(M, straight_path(-1, L), -L / 2, L / 2, 21, 2.3, 0.8, crack=(3.0, 5.5), top=0.65,
         cols=(0.0, 0.25, 0.5, 0.75, 1.0))
    bank(M, straight_path(1, L), -L / 2, L / 2, 22, 0.7, 0.3, crack=(1.6, 3.0), top=0.45)
    for k, (x, y, r) in enumerate([(-HALF + 1.2, -5.5, 0.9), (-HALF + 0.8, -4.2, 0.55), (-HALF + 1.5, 1.2, 0.7),
                                   (-HALF + 0.9, 5.8, 1.0), (-1.2, 2.6, 0.55)]):
        boulder(M, Vector((x, y, 0.55 if k < 4 else 0.12)), r, 23 + k)
    floes(M, H, lambda u, v: Vector((v, u, 0)), -L / 2, L / 2, -HALF + 2.4, HALF - 0.6, 24, p_open=0.55, r=1.9,
          top=(0.14, 0.24), gap=(0.2, 0.7))
    sheet(Mo, bed_rows(L), ripple(2))
    return M, Mo, H


def piece_straight_c():
    """Crust jam: the channel almost skinned over, big cracked slabs, one zigzag fissure of hot melt across it."""
    L = 16
    M, Mo, H = Mesh(), Mesh(), Mesh()
    bank(M, straight_path(-1, L), -L / 2, L / 2, 71, 0.9, 0.5, crack=(1.2, 2.2), top=0.5)
    bank(M, straight_path(1, L), -L / 2, L / 2, 72, 1.9, 0.7, crack=(2.6, 4.8), top=0.7,
         cols=(0.0, 0.25, 0.5, 0.75, 1.0))
    for k, (x, y, r) in enumerate([(HALF - 1.3, -2.0, 1.05), (HALF - 0.9, 3.6, 0.7), (HALF - 1.6, 6.4, 0.5)]):
        boulder(M, Vector((x, y, 0.6)), r, 73 + k)
    floes(M, H, lambda u, v: Vector((v, u, 0)), -L / 2, L / 2, -HALF + 0.9, HALF - 1.7, 74, p_open=0.05, r=2.1,
          top=(0.22, 0.36), gap=(0.08, 0.22))
    rng = random.Random(75)
    pts = []
    y = -L / 2
    x = rng.uniform(-1.5, 1.5)
    while y < L / 2:
        pts.append(Vector((x, y, 0)))
        y += rng.uniform(1.4, 2.4)
        x = max(-2.8, min(2.4, x + rng.uniform(-1.6, 1.6)))
    pts.append(Vector((x, L / 2, 0)))
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        d = (b - a)
        n = Vector((-d.y, d.x, 0)).normalized() * rng.uniform(0.25, 0.45)
        hot_patch(H, [a - n, b - n * 0.8, b + n * 0.8, a + n], rng, z=0.035 + 0.012 * (k % 3))
    sheet(Mo, bed_rows(L), ripple(7))
    return M, Mo, H


def piece_straight_d():
    """Open run: a raft of crust jammed against a two-tier bank, the far side open melt with long hot streaks."""
    L = 16
    M, Mo, H = Mesh(), Mesh(), Mesh()
    left = straight_path(-1, L)
    bank(M, left, -L / 2, L / 2, 81, 1.2, 0.4, crack=(2.4, 4.0), top=0.9)
    inner = lambda s: (Vector((-HALF + 1.4, s, 0)), Vector((1, 0, 0)))
    bank(M, inner, -L / 2 + 0.6, L / 2 - 0.6, 82, 1.3, 0.6, crack=(1.6, 3.2), top=0.36, bot=-1.05)
    bank(M, straight_path(1, L), -L / 2, L / 2, 83, 0.6, 0.25, crack=(2.0, 3.6), top=0.42)
    floes(M, H, lambda u, v: Vector((v, u, 0)), -L / 2, L / 2, -HALF + 2.6, 0.4, 84, p_open=0.15, r=1.5,
          top=(0.16, 0.28), gap=(0.1, 0.3))
    rng = random.Random(85)
    for k in range(5):
        x = rng.uniform(1.0, HALF - 1.2)
        y0 = rng.uniform(-L / 2 + 0.5, L / 2 - 5)
        ln = rng.uniform(2.5, 4.5)
        w = rng.uniform(0.2, 0.4)
        poly = [Vector((x - w, y0, 0)), Vector((x + w * 0.4, y0 + ln * 0.5, 0)), Vector((x - w * 0.2, y0 + ln, 0)),
                Vector((x - w * 1.3, y0 + ln * 0.5, 0))]
        hot_patch(H, poly, rng, z=0.035 + 0.012 * k)
    for k, (x, y, r) in enumerate([(2.2, -3.4, 0.45), (3.0, 4.1, 0.38)]):
        boulder(M, Vector((x, y, 0.08)), r, 86 + k)
    sheet(Mo, bed_rows(L), ripple(8))
    return M, Mo, H


BEND_R, BEND_A = 24.0, math.radians(36)


def piece_bend():
    R = BEND_R
    L = R * BEND_A
    M, Mo, H = Mesh(), Mesh(), Mesh()
    bank(M, bend_path(-1, R), -L / 2, L / 2, 31, 1.5, 0.7)
    bank(M, bend_path(1, R), -L / 2, L / 2, 32, 1.0, 0.6, crack=(1.8, 3.2))
    floes(M, H, lambda u, v: arc_point(u, v, R), -L / 2, L / 2, -HALF + 1.1, HALF - 0.8, 33, p_open=0.3)
    boulder(M, arc_point(-2.3, -HALF + 0.95, R) + Vector((0, 0, 0.62)), 0.7, 34)
    boulder(M, arc_point(4.0, HALF - 0.6, R) + Vector((0, 0, 0.45)), 0.55, 35)
    sheet(Mo, bed_rows(L, xmap=lambda y, v: arc_point(y, v, R)), ripple(3))
    return M, Mo, H


def piece_junction():
    L, B = 16, 6.0
    M, Mo, H = Mesh(), Mesh(), Mesh()
    bank(M, straight_path(-1, L), -L / 2, L / 2, 41, 1.3, 0.6)
    right = straight_path(1, L)
    bank(M, right, -L / 2, -HALF - 0.2, 42, 1.0, 0.5)
    bank(M, right, HALF + 0.2, L / 2, 43, 1.0, 0.5)
    # branch walls run along +X at y = -HALF (inward +Y) and y = +HALF (inward -Y)
    bank(M, lambda s: (Vector((s, -HALF, 0)), Vector((0, 1, 0))), HALF + 0.9, HALF + B, 44, 1.0, 0.5)
    bank(M, lambda s: (Vector((s, HALF, 0)), Vector((0, -1, 0))), HALF + 0.9, HALF + B, 45, 1.1, 0.5)
    for k, (x, y) in enumerate([(HALF + 0.3, -HALF + 0.5), (HALF + 0.4, HALF - 0.4)]):
        boulder(M, Vector((x, y, 0.5)), 0.85, 46 + k)
    floes(M, H, lambda u, v: Vector((v, u, 0)), -L / 2, L / 2, -HALF + 1.0, HALF - 0.3, 47, p_open=0.35)
    floes(M, H, lambda u, v: Vector((u, v, 0)), HALF + 0.4, HALF + B, -HALF + 1.1, HALF - 1.1, 48, p_open=0.4, r=1.3)
    sheet(Mo, bed_rows(L), ripple(4))
    sheet(Mo, [[Vector((x, t * (HALF + TUCK), 0)) for t in (-1, -0.5, 0, 0.5, 1)] for x in (HALF - 0.5, HALF + 2, HALF + 4, HALF + B)],
          lambda p: ripple(4)(p) - 0.05, bot=-0.55)
    return M, Mo, H


def piece_pool():
    S = 8.0  # straight run from y -S to 0, then a round end of radius HALF around (0, 0)
    M, Mo, H = Mesh(), Mesh(), Mesh()
    arc_len = math.pi * HALF

    def u_path(s):
        # left wall up, round end, right wall down; inward normal points into the basin
        if s < S:
            return Vector((-HALF, -S + s, 0)), Vector((1, 0, 0))
        if s < S + arc_len:
            a = math.pi - (s - S) / HALF
            p = Vector((math.cos(a), math.sin(a), 0)) * HALF
            return p, -Vector((math.cos(a), math.sin(a), 0))
        return Vector((HALF, -(s - S - arc_len), 0)), Vector((-1, 0, 0))

    bank(M, u_path, 0, 2 * S + arc_len, 51, 1.5, 0.75, crack=(2.0, 3.6), top=0.6)
    boulder(M, Vector((0.6, HALF - 0.7, 0.6)), 1.0, 52)
    boulder(M, Vector((-2.4, HALF - 1.7, 0.5)), 0.6, 53)
    inside = lambda u, v: (u < 0 and abs(v) < HALF - 1.1) or (u >= 0 and math.hypot(u, v) < HALF - 1.4)
    floes(M, H, lambda u, v: Vector((v, u, 0)), -S, HALF - 1.0, -HALF + 1.1, HALF - 1.1, 54, p_open=0.35, keep=inside)
    ys = [-S + i for i in range(int(S) + 1)] + [HALF * math.sin(math.radians(a)) for a in (20, 40, 60, 75, 88)]

    def xm(y, v):
        w = HALF + TUCK if y <= 0 else max(0.25, math.sqrt(max(0.0, (HALF + TUCK) ** 2 - y * y)))
        return Vector((v / (HALF + TUCK) * w, y, 0))
    sheet(Mo, bed_rows(S, xmap=xm, ys=ys), ripple(5))
    return M, Mo, H


DROP = 1.6


def cascade_profile(s):
    if s < -0.6:
        return 0.0
    if s > 1.4:
        return -DROP
    t = (s + 0.6) / 2.0
    return -DROP * (t * t * (3 - 2 * t))


def piece_cascade():
    L = 16
    M, Mo, H = Mesh(), Mesh(), Mesh()
    for side, seed in ((-1, 61), (1, 62)):
        path = straight_path(side, L)
        bank(M, path, -L / 2, -1.2, seed, 1.4, 0.6, top=0.6)
        bank(M, path, -1.0, 1.8, seed + 10, 1.9, 0.4, top=0.75, step=0.3, profile=cascade_profile)
        bank(M, path, 1.9, L / 2, seed + 20, 1.2, 0.6, profile=lambda s: -DROP)
    # broken lip stones across the fall, molten pours between them
    for k, (x, y, r) in enumerate(((-2.7, -0.3, 0.85), (-0.3, 0.1, 0.6), (1.8, -0.4, 0.95), (3.2, 0.4, 0.5))):
        boulder(M, Vector((x, y, cascade_profile(y) + 0.1)), r, 63 + k, squash=0.75)
    boulder(M, Vector((0.9, 3.2, -DROP + 0.1)), 0.55, 67)
    floes(M, H, lambda u, v: Vector((v, u, 0)), -L / 2, -1.2, -HALF + 1.0, HALF - 0.9, 68, p_open=0.25)
    nlow, hlow = Mesh(), Mesh()
    floes(nlow, hlow, lambda u, v: Vector((v, u, 0)), 2.4, L / 2, -HALF + 1.0, HALF - 0.9, 69, p_open=0.35)
    for v in list(nlow.bm.verts) + list(hlow.bm.verts):
        v.co.z -= DROP
    shift_into(M, nlow)
    shift_into(H, hlow)
    ys = [-8, -6, -4, -2, -1, -0.6, -0.2, 0.2, 0.6, 1.0, 1.4, 2, 4, 6, 8]
    sheet(Mo, bed_rows(L, ys=ys), lambda p: cascade_profile(p.y) + 0.03 * noise.noise(Vector((p.x * 0.5, p.y * 0.5, 6))),
          bot=-DROP - 0.45)
    # a bright sheet down the fall face
    for x0, x1, y0 in ((-3.4, -1.1, -0.9), (-0.6, 1.3, -0.8), (1.7, 3.5, -0.7)):
        fall = [[Vector((x, y, cascade_profile(y) + 0.06 + 0.04 * math.sin(x * 5 + y * 3))) for x in (x0, (x0 + x1) / 2, x1)]
                for y in (y0, -0.4, 0.0, 0.4, 0.8, 1.2, 1.6, 2.1)]
        strip(H, fall, -DROP - 0.1, HOTM, HOTM, inner_band=False)
    return M, Mo, H


def shift_into(M, other):
    bm = M.bm
    vm = {v: bm.verts.new(v.co) for v in other.bm.verts}
    for f in other.bm.faces:
        M.face([vm[v] for v in f.verts], other.mats[f.material_index])
    other.bm.free()


PIECES = {
    "LavaStraightA": piece_straight_a,
    "LavaStraightB": piece_straight_b,
    "LavaStraightC": piece_straight_c,
    "LavaStraightD": piece_straight_d,
    "LavaBend": piece_bend,
    "LavaJunction": piece_junction,
    "LavaPool": piece_pool,
    "LavaCascade": piece_cascade,
}


def clear():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)


def init_mats():
    global ROCKM, ROCKTOP, CRUSTM, EMBERM, MOLTENM, HOTM
    ROCKM = [mat("rock", h) for h in ROCK]
    ROCKTOP = [mat("rock", h) for h in ROCK_TOP]
    CRUSTM = [mat("crust", h) for h in CRUST]
    EMBERM = [mat("glow", h) for h in EMBER]
    MOLTENM = mat("molten", MOLTEN, emit=6.0)
    HOTM = mat("hot", HOT, emit=10.0)


def build():
    init_mats()
    objs = {}
    for name, fn in PIECES.items():
        M, Mo, H = fn()
        objs[name] = (M.finish(name), Mo.finish(name + "_Molten"), H.finish(name + "_Hot"))
    return objs


def checks(objs):
    import kit_check
    rep = {}
    for name, trio in objs.items():
        for o in trio:
            kit_check.degenerate(o, fix=True)
            r = kit_check.report(o, grounded=False, alone=False)
            if r["coplanar_pairs"]:
                print("COPLANAR", o.name, r["coplanar_top"][:3])
            rep[o.name] = {k: r[k] for k in r if k in ("ok", "tris", "inside_out", "coplanar_pairs", "zero_area_faces", "zero_length_edges", "warnings")}
    return rep


def bake_all(objs):
    import kit_bake
    kit_bake.FX["rock"] = (0.85, 0.06, (3.2, 4.0, 0.26))
    kit_bake.FX["glow"] = (0.12, 0.0, (2.0, 2.0, 0.12))
    kit_bake.FX["crust"] = (0.7, 0.05, (4.0, 4.0, 0.22))
    info = {}
    for name, (rim, _, _) in objs.items():
        info[name] = kit_bake.bake(rim, OUT + "\\" + name + ".png", res=1024, ao_distance=1.2, bevel_radius=0.08)
    return info


def export(objs):
    for o in bpy.data.objects:
        o.select_set(False)
    for trio in objs.values():
        for o in trio:
            o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=OUT + r"\ForgeLavaKit.fbx", use_selection=True, object_types={'MESH'},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS',
                             axis_forward='-Z', axis_up='Y', bake_space_transform=True, use_mesh_modifiers=True,
                             mesh_smooth_type='FACE', use_triangles=True, colors_type='NONE', add_leaf_bones=False,
                             bake_anim=False, path_mode='COPY', embed_textures=True)


def render(objs):
    sc = bpy.context.scene
    # lay out for the contact sheet: two rows of three
    order = list(objs)
    for i, name in enumerate(order):
        off = Vector(((i % 4) * 16 - 24, (i // 4) * -22, 0))
        for o in objs[name]:
            o.location = off
    for o in objs.values():
        for p in o[1:]:
            p.data.materials.clear()
    for name, (rim, mo, hot) in objs.items():
        mo.data.materials.append(mat("molten", MOLTEN, emit=2.2))
        hot.data.materials.append(mat("hot", HOT, emit=3.5))
    # canal walls and street either side, so the channel reads in context
    wall = mat("rock", "4A4040")
    for i, name in enumerate(order):
        off = Vector(((i % 4) * 16 - 24, (i // 4) * -22, 0))
        for side in (-1, 1):
            bpy.ops.mesh.primitive_cube_add(size=1, location=off + Vector((side * (HALF + 1.6), 0, -0.2)))
            w = bpy.context.object
            w.scale = (3.2, 17, 4.4)
            w.data.materials.append(wall)
    bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, -3.0))
    bpy.context.object.data.materials.append(mat("rock", "1E1A1B"))
    world = bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.03, 0.025, 0.03, 1)
    bg.inputs["Strength"].default_value = 1.0
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(50), math.radians(10), math.radians(30)))
    bpy.context.object.data.energy = 1.6
    bpy.context.object.data.color = (1.0, 0.85, 0.7)
    try:
        sc.render.engine = "CYCLES"
    except TypeError:
        pass
    sc.cycles.samples = 32
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.view_settings.view_transform = "Standard"
    cam_d = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    def shot(fname, loc, target, lens=35):
        cam.location = loc
        cam_d.lens = lens
        d = Vector(target) - Vector(loc)
        cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = OUT + "\\" + fname
        bpy.ops.render.render(write_still=True)

    shot("sheet.png", (0, -64, 58), (0, -11, 0), 30)
    for i, name in enumerate(order):
        off = Vector(((i % 4) * 16 - 24, (i // 4) * -22, 0))
        shot("close_" + name + ".png", off + Vector((9, -14, 9)), off + Vector((0, 0, -0.3)), 30)


def main():
    os.makedirs(OUT, exist_ok=True)
    clear()
    sc = bpy.context.scene
    sc.unit_settings.system = "NONE"
    objs = build()
    rep = checks(objs)
    info = bake_all(objs) if DO_BAKE else {}
    export(objs)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + r"\forge_lava_kit.blend")
    meta = {"checks": rep, "bake": info,
            "sizes": {o.name: [round(v, 2) for v in o.dimensions] for t in objs.values() for o in t}}
    with open(OUT + r"\meta.json", "w") as f:
        json.dump(meta, f, indent=1)
    print("META", json.dumps(rep))
    if DO_RENDER:
        render(objs)


if __name__ == "__main__":
    main()
